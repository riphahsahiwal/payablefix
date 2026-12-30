"""Invoice service: upload → extract → validate → match → exceptions.

The upload pipeline runs synchronously in one database transaction
(MVP: no background worker). Extraction and explanation are imported
defensively — the Document AI and AI/MCP agents own those modules and
may land after this service; a missing module degrades to the
EXTRACTION_FAILED / template-explanation path instead of crashing.
"""

import hashlib
import time
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import psycopg

from ap_invoice.config import settings
from ap_invoice.db import get_conn, jsonb, set_rls_context
from ap_invoice.domain.matching import (
    REASON_CREDIT_NOTE_REVIEW,
    SEVERITY,
    ContractPriceInput,
    Finding,
    GRNInput,
    GRNLineInput,
    InvoiceInput,
    InvoiceLineInput,
    MatchResult,
    POInput,
    POLineInput,
    Tolerances,
    match_invoice,
)
from ap_invoice.domain.settings import tolerances_from_row
from ap_invoice.services import audit_log, repo
from ap_invoice.storage import (
    StorageError,
    SupabaseStorage,
    media_type_for,
    object_key,
    supabase_storage_path,
)

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".txt"}

# Longest an extractor may block the upload request (seconds). A hung
# engine fails the upload into the manual-entry path instead of
# hanging the request thread (see _extract_file).
EXTRACTION_TIMEOUT_SECONDS = 120

# Largest CSV export (rows). The export builds the whole response in
# memory, so an uncapped tenant could exhaust it (see
# export_invoices_csv).
CSV_EXPORT_MAX_ROWS = 10000
MAGIC_BYTES: dict[str, bytes] = {
    ".pdf": b"%PDF",
    ".png": b"\x89PNG\r\n\x1a\n",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
}


class UploadError(Exception):
    """Upload rejected; carries the API error code."""

    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


class DuplicateFileError(UploadError):
    """Same SHA-256 already stored for this tenant (409)."""

    def __init__(self, duplicate_of: UUID) -> None:
        super().__init__("DUPLICATE_FILE", "This file was already uploaded.", status=409)
        self.duplicate_of = duplicate_of


class StorageUploadError(UploadError):
    """The bucket upload failed; the whole upload aborts, no invoice row.

    Carries the ids the endpoint needs to audit the failed attempt on
    a separate connection (the upload's own transaction rolls back).
    """

    def __init__(
        self,
        tenant_id: UUID,
        user_id: UUID,
        invoice_id: UUID,
        file_sha: str,
        message: str,
    ) -> None:
        super().__init__("STORAGE_UPLOAD_FAILED", message, status=502)
        self.tenant_id = tenant_id
        self.user_id = user_id
        self.invoice_id = invoice_id
        self.file_sha = file_sha


def record_storage_upload_failure(
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
    file_sha: str,
    error: str,
) -> None:
    """Audit a bucket-upload failure on its own committed connection.

    The upload's transaction rolls back, so the audit event cannot
    live in it — this is the only record that the upload was attempted
    and why it failed. The invoice id was generated but never inserted
    (``audit_events.entity_id`` has no FK, so it needs no invoice row).
    """
    with get_conn() as conn:
        set_rls_context(conn, user_id)
        audit_log.write_audit(
            conn,
            tenant_id,
            user_id,
            "invoice_upload_failed",
            "invoice",
            invoice_id,
            {"file_sha256": file_sha, "error": error},
        )


class CorrectionError(UploadError):
    """Field correction rejected (e.g. invoice already posted)."""


class RematchError(UploadError):
    """Re-match rejected (e.g. invoice is terminal)."""


class CreditNoteError(UploadError):
    """Credit-note linking rejected (FR-07)."""


class InvoiceStatusError(UploadError):
    """Dispute / void rejected (FR-08)."""


def _change_value(value: Any) -> str | None:
    """Render an audited old/new value as a plain string (or None).

    Decimals render without trailing zeros (``1150.0000`` → ``1150``)
    so a value read back from the database compares equal to the same
    value as sent in the correction.
    """
    if value is None:
        return None
    if isinstance(value, Decimal):
        text = format(value, "f")
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _dec(value: Any) -> Decimal | None:
    """Convert an extracted number to Decimal via its string form."""
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


# Largest absolute value a corrected amount may hold: the money
# columns are numeric(18,4), i.e. |value| < 10**14. Anything at or
# above that overflows the column and surfaces as an unhandled 500.
_MAX_NUMERIC_18_4 = Decimal(100000000000000)


def _validate_correction_amount(value: Any, field: str) -> None:
    """Fail-closed validation for one corrected numeric value.

    Raises CorrectionError (400) when the value is not a finite,
    non-negative number that fits numeric(18,4). The finiteness
    check runs before any comparison: Decimal comparisons on NaN
    raise InvalidOperation (an unhandled 500), and Postgres numeric
    accepts NaN, so an unchecked value would either crash the
    request or store an amount no approval guard can authorize.
    Negative amounts are credit notes / adjustments and need the
    separately specified workflow — they are not payable
    corrections. Unparseable values (e.g. a boolean) fail the same
    way instead of raising InvalidOperation out of _dec.
    """
    try:
        amount = _dec(value)
    except (InvalidOperation, ValueError) as exc:
        raise CorrectionError(
            "VALIDATION_ERROR", f"{field} must be a valid number.", status=400
        ) from exc
    if amount is None:
        return
    if not amount.is_finite() or amount < 0 or abs(amount) >= _MAX_NUMERIC_18_4:
        raise CorrectionError(
            "VALIDATION_ERROR",
            f"{field} must be a finite, non-negative amount that fits numeric(18,4).",
            status=400,
        )


def _run_extractor(path: Path, ext: str) -> dict[str, Any]:
    """Run the extraction module for a file; returns a plain dict.

    Returns the extractor's model dump when it is a Pydantic model, so
    this service does not depend on the extraction schema module existing
    at import time. Raises ``ExtractionError``-shaped ``RuntimeError``
    when no extractor is available or the file is unreadable.
    """
    try:
        if ext == ".txt":
            from ap_invoice.extraction.text import extract_invoice_txt

            result = extract_invoice_txt(path)
        elif ext in (".png", ".jpg", ".jpeg"):
            from ap_invoice.extraction.image import extract_invoice_image

            result = extract_invoice_image(path)
        else:
            from ap_invoice.extraction.pdf import extract_invoice_pdf

            result = extract_invoice_pdf(path)
    except ImportError as exc:
        raise RuntimeError("extraction module unavailable") from exc
    if hasattr(result, "model_dump"):
        return dict(result.model_dump(mode="json"))
    return dict(result)


def _extract_file(path: Path, ext: str) -> dict[str, Any]:
    """Run the extraction module for a file, bounded by a timeout.

    Extractors run in-process (RapidOCR/ONNX, pdfplumber) or as a
    subprocess (tesseract) and have no deadline of their own, so a
    hung engine would block the upload request forever. The call runs
    on a single daemon worker thread; on
    ``EXTRACTION_TIMEOUT_SECONDS`` it raises ``ExtractionError`` and
    the upload path marks the invoice 'failed' (manual-entry path).
    The timed-out worker keeps running in the background until it
    finishes or the process exits — the timeout bounds the *request*,
    it cannot interrupt an in-process engine. A subprocess worker is
    the real fix for that; it is out of scope for this change.
    """
    import concurrent.futures

    from ap_invoice.extraction.errors import ExtractionError

    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="ap-extract")
    try:
        future = executor.submit(_run_extractor, path, ext)
        return future.result(timeout=EXTRACTION_TIMEOUT_SECONDS)
    except concurrent.futures.TimeoutError as exc:
        raise ExtractionError(
            f"extraction timed out after {EXTRACTION_TIMEOUT_SECONDS}s;"
            " the file needs manual entry",
        ) from exc
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


def _explainer_evidence(finding: Finding, top: dict[str, Any]) -> dict[str, Any]:
    """Adapt one finding to the explainer graph's flat evidence shape.

    The graph expects ``{"invoice_number", "vendor_name", "currency",
    "findings": [{reason_code, evidence, variance_amount}]}`` and its
    sentence builder cites specific evidence keys, so the engine's keys
    are mapped where they differ (``contract_ref`` → ``clause_ref``,
    ``invoice_tax`` → ``tax_total``, ``invoice_currency`` → ``currency``)
    and invoice-level facts are attached at the top level. The stored
    exception evidence keeps the engine's original keys (API.md §5).
    """
    ev: dict[str, Any] = dict(finding.evidence)
    if finding.reason_code == "PRICE_ABOVE_CONTRACT":
        ev["clause_ref"] = ev.get("contract_ref")
    elif finding.reason_code == "TAX_MISMATCH":
        ev["tax_total"] = ev.get("invoice_tax")
    elif finding.reason_code == "TOTAL_MISMATCH":
        ev["total"] = ev.get("invoice_total", top.get("total"))
    elif finding.reason_code == "CURRENCY_MISMATCH":
        ev["currency"] = ev.get("invoice_currency")
    elif finding.reason_code == "DUPLICATE_INVOICE":
        ev["total"] = top.get("total")
    if "po_number" not in ev and top.get("po_number"):
        ev["po_number"] = top["po_number"]
    # FR-33: a repaired PO number is evidence, not just a confidence
    # value — the exception carries the flag and the verbatim value.
    if top.get("po_number_repaired"):
        ev["po_number_repaired"] = True
        ev["po_number_raw"] = top.get("po_number_raw")
    ev["variance_amount"] = (
        str(finding.variance_amount) if finding.variance_amount is not None else None
    )
    return {
        "invoice_number": top.get("invoice_number"),
        "vendor_name": top.get("vendor_name"),
        "currency": top.get("currency"),
        "total": top.get("total"),
        "po_number": top.get("po_number"),
        "findings": [
            {
                "reason_code": finding.reason_code,
                "evidence": ev,
                "variance_amount": ev["variance_amount"],
            }
        ],
    }


def _explain(
    exception_id: str, finding: Finding, tenant_id: UUID, top: dict[str, Any]
) -> tuple[str, str, str]:
    """Explain one finding via the LangGraph agent.

    Runs the graph (gather → draft → human checkpoint), confirms the
    explanation draft at the checkpoint, and returns ``(explanation,
    proposed_action, source)``. There is no local template fallback in
    this path: the graph itself drafts from templates when
    ``LLM_PROVIDER=none``, and a failure here is a visible pipeline
    failure, not a silent downgrade. (Confirming the *explanation
    draft* is not an invoice approval — the invoice still needs a human
    approver via the decision endpoint.)
    """
    from ap_invoice.agent.explainer import confirm_explanation, explain_exception

    evidence = _explainer_evidence(finding, top)
    result = explain_exception(exception_id, evidence, str(tenant_id))
    try:
        final = confirm_explanation(exception_id, True)
    except ValueError:
        # Graph already completed without a waiting checkpoint; the
        # draft from explain_exception is the final text.
        final = result
    explanation = str(final.get("explanation") or result.get("explanation") or "")
    action = str(final.get("proposed_action") or result.get("proposed_action") or "")
    source = str(final.get("source") or result.get("source") or "template")
    if not explanation:
        raise RuntimeError("explainer returned an empty explanation")
    return explanation, action, source


def _serialise_invoice(row: dict[str, Any]) -> dict[str, Any]:
    """Convert an invoice DB row to API JSON (money as strings)."""
    out: dict[str, Any] = {}
    for key, value in row.items():
        if key == "lines":
            continue
        if isinstance(value, Decimal):
            out[key] = str(value)
        elif isinstance(value, date):
            out[key] = value.isoformat()
        elif isinstance(value, UUID):
            out[key] = str(value)
        else:
            out[key] = value
    if "lines" in row:
        out["lines"] = [_serialise_line(line) for line in row["lines"]]
    return out


def _serialise_line(line: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in line.items():
        if isinstance(value, Decimal):
            out[key] = str(value)
        elif isinstance(value, date):
            out[key] = value.isoformat()
        elif isinstance(value, UUID):
            out[key] = str(value)
        else:
            out[key] = value
    return out


def _load_match_inputs(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    invoice: dict[str, Any],
    lines: list[dict[str, Any]],
) -> tuple[
    InvoiceInput, POInput | None, list[GRNInput], list[ContractPriceInput], dict[str, Decimal]
]:
    """Assemble engine inputs from stored invoice + master data."""
    vendor_id = invoice.get("vendor_id")
    po = None
    po_row = repo.get_po_by_number(conn, tenant_id, invoice.get("po_number"))
    po_lines: list[POLineInput] = []
    grns: list[GRNInput] = []
    prior_invoiced: dict[str, Decimal] = {}
    if po_row is not None:
        po_lines = [
            POLineInput(
                id=r["id"],
                line_no=r["line_no"],
                sku=r.get("sku"),
                qty=Decimal(str(r["qty"])),
                unit_price=Decimal(str(r["unit_price"])),
                tax_rate=_dec(r.get("tax_rate")),
            )
            for r in repo.get_po_lines(conn, tenant_id, po_row["id"])
        ]
        po = POInput(
            id=po_row["id"],
            po_number=po_row["po_number"],
            vendor_id=po_row["vendor_id"],
            currency=po_row["currency"],
            status=po_row["status"],
            lines=po_lines,
        )
        grns = [
            GRNInput(
                po_id=po_row["id"],
                lines=[
                    GRNLineInput(
                        po_line_id=g["po_line_id"],
                        po_line_no=g.get("po_line_no"),
                        qty_received=Decimal(str(g["qty_received"])),
                    )
                    for g in grn["lines"]
                ],
            )
            for grn in repo.get_grns_for_po(conn, tenant_id, po_row["id"])
        ]
        prior_invoiced = repo.get_prior_invoiced_qty(
            conn, tenant_id, po_row["id"], po_row["po_number"], invoice["id"]
        )
    contracts: list[ContractPriceInput] = []
    if vendor_id is not None:
        for r in repo.get_contract_prices(conn, tenant_id, vendor_id):
            contracts.append(
                ContractPriceInput(
                    sku=r["sku"],
                    agreed_unit_price=Decimal(str(r["agreed_unit_price"])),
                    valid_from=repo.parse_date(r.get("valid_from")),
                    valid_to=repo.parse_date(r.get("valid_to")),
                    clause_ref=r.get("clause_ref"),
                    contract_no=r.get("contract_no", ""),
                )
            )
    invoice_input = InvoiceInput(
        vendor_id=vendor_id,
        invoice_number=invoice["invoice_number"],
        invoice_date=repo.parse_date(invoice.get("invoice_date")),
        currency=invoice.get("currency"),
        subtotal=_dec(invoice.get("subtotal")),
        tax_total=_dec(invoice.get("tax_total")),
        total=_dec(invoice.get("total")),
        lines=[
            InvoiceLineInput(
                line_no=line["line_no"],
                sku=line.get("sku"),
                description=line.get("description"),
                qty=_dec(line.get("qty")),
                unit_price=_dec(line.get("unit_price")),
                amount=_dec(line.get("amount")),
                tax_rate=_dec(line.get("tax_rate")),
            )
            for line in lines
        ],
        field_confidence=invoice.get("field_confidence") or {},
        # FR-06/FR-33: extraction flags travel with the stored dict
        # (upload and rematch both inject them — see
        # _record_extraction_and_match / _latest_extraction_flags).
        multi_tax=bool(invoice.get("multi_tax")),
        po_number_repaired=bool(invoice.get("po_number_repaired")),
    )
    return invoice_input, po, grns, contracts, prior_invoiced


def _run_match_and_store(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    actor_id: UUID,
    invoice: dict[str, Any],
    lines: list[dict[str, Any]],
    tolerances: Tolerances,
) -> tuple[MatchResult, str]:
    """Run the engine, store the result + exceptions, return outcome status."""
    # Use the same transaction lock as audit writes, before reading prior
    # reservations. Concurrent matching in one tenant must see the winner's
    # committed quantities and duplicate candidates under READ COMMITTED.
    conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (str(tenant_id),))
    invoice_input, po, grns, contracts, prior_invoiced = _load_match_inputs(
        conn, tenant_id, invoice, lines
    )
    duplicates = repo.find_duplicate_candidates(
        conn,
        tenant_id,
        invoice_input.vendor_id,
        invoice_input.invoice_number,
        invoice_input.total,
        exclude_id=invoice["id"],
        invoice_date=invoice_input.invoice_date,
        currency=invoice_input.currency,
    )
    result = match_invoice(
        invoice_input, po, grns, contracts, duplicates, tolerances, prior_invoiced
    )
    # FR-07: a credit note never auto-clears, even when its arithmetic
    # reconciles. The engine matches credit notes on absolute values
    # (correct — a credit still needs its arithmetic to balance), but
    # a clear outcome here would make the credit payable without any
    # human decision. Force an exception with the dedicated reason so
    # the invoice goes to the separate approver + admin chain in
    # services/exceptions.py. An invoice that already has findings
    # is in exception anyway and needs no extra row.
    total = _dec(invoice.get("total"))
    # The total-sign fallback applies here (unlike decide time): at
    # match time it can only force an exception, never an approval.
    # is_finite() first — a NaN total must not 500 on the comparison.
    is_credit_note = invoice.get("document_type") == "credit_note" or (
        total is not None and total.is_finite() and total < 0
    )
    if is_credit_note and result.outcome == "clear":
        result = result.model_copy(
            update={
                "outcome": "exception",
                "findings": [
                    *result.findings,
                    Finding(
                        reason_code=REASON_CREDIT_NOTE_REVIEW,
                        severity=SEVERITY[REASON_CREDIT_NOTE_REVIEW],
                        evidence={
                            "invoice_number": invoice.get("invoice_number"),
                            "invoice_total": (str(total) if total is not None else None),
                            "original_invoice_id": (
                                str(invoice["original_invoice_id"])
                                if invoice.get("original_invoice_id")
                                else None
                            ),
                            "detail": (
                                "credit note — separate approver + admin"
                                " approval required; never auto-clears"
                            ),
                        },
                    ),
                ],
            }
        )
    # Invoice-level facts for the explainer's flat evidence shape.
    vendor_name: str | None = None
    if invoice.get("vendor_id") is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT name FROM public.vendors WHERE tenant_id = %s AND id = %s",
                (tenant_id, invoice["vendor_id"]),
            )
            vendor_row = cur.fetchone()
            vendor_name = vendor_row["name"] if vendor_row else None
    top: dict[str, Any] = {
        "invoice_number": invoice.get("invoice_number"),
        "vendor_name": vendor_name,
        "currency": invoice.get("currency"),
        "total": (str(invoice["total"]) if invoice.get("total") is not None else None),
        "po_number": invoice.get("po_number"),
        # FR-33: the repaired-PO signal rides into exception evidence
        # with the match result, so a repaired clear is auditable.
        "po_number_repaired": bool(invoice.get("po_number_repaired")),
        "po_number_raw": invoice.get("po_number_raw"),
    }
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.match_results"
            " (tenant_id, invoice_id, engine_version, rules_version,"
            "  outcome, details) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
            (
                tenant_id,
                invoice["id"],
                result.engine_version,
                result.rules_version,
                result.outcome,
                jsonb(result.model_dump()),
            ),
        )
        match_row = cur.fetchone()
        assert match_row is not None
        match_id = match_row["id"]
    # The caller cannot opt a real tenant into inference with a field on
    # an invoice or an invite. Read the tenant flag under the active RLS context.
    allow_summary = False
    if result.findings and settings.llm_provider == "groq" and settings.groq_api_key:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT is_synthetic FROM public.tenants WHERE id = %s"
                " AND is_trial AND trial_expires_at > now()",
                (tenant_id,),
            )
            tenant = cur.fetchone()
            allow_summary = tenant is not None and tenant["is_synthetic"] is True
    for finding in result.findings:
        # The explainer graph is keyed by exception id, so the row is
        # inserted first (explanation NULL), explained, then updated.
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.exceptions"
                " (tenant_id, invoice_id, match_result_id, reason_code,"
                "  severity, variance_amount, evidence, agent_explanation,"
                "  proposed_action, status)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s, NULL, NULL, 'open')"
                " RETURNING id",
                (
                    tenant_id,
                    invoice["id"],
                    match_id,
                    finding.reason_code,
                    finding.severity,
                    finding.variance_amount,
                    jsonb(finding.evidence),
                ),
            )
            exc_row = cur.fetchone()
            assert exc_row is not None
        explanation, action, source = _explain(str(exc_row["id"]), finding, tenant_id, top)
        if allow_summary:
            from ap_invoice.integrations.groq import groq

            summary = groq.summary(
                str(tenant_id),
                finding.reason_code,
                synthetic=allow_summary,
                key=settings.groq_api_key.get_secret_value(),
                cap=settings.llm_daily_call_cap,
            )
            if summary:
                explanation = f"{summary} {explanation}"
                source = "llm"
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE public.exceptions"
                " SET agent_explanation = %s, proposed_action = %s,"
                "     explanation_source = %s"
                " WHERE id = %s",
                (explanation, action, source, exc_row["id"]),
            )
        audit_log.write_audit(
            conn,
            tenant_id,
            actor_id,
            "exception_created",
            "exception",
            exc_row["id"],
            {
                "reason_code": finding.reason_code,
                "invoice_id": str(invoice["id"]),
                "explanation_source": source,
            },
        )
    audit_log.write_audit(
        conn,
        tenant_id,
        actor_id,
        "match_completed",
        "invoice",
        invoice["id"],
        {"outcome": result.outcome, "findings": len(result.findings)},
    )
    status = "matched" if result.outcome == "clear" else "exception"
    return result, status


def process_upload(
    tenant_id: UUID,
    user_id: UUID,
    filename: str,
    content: bytes,
    *,
    storage_client: SupabaseStorage | None = None,
) -> dict[str, Any]:
    """Validate, store, extract and match one uploaded invoice file.

    N-04: the upload holds a pooled DB connection ONLY for the two
    fast DB phases — (1) duplicate check + insert the 'uploaded' row
    and (2) record the extraction + match. Extraction itself (up to
    120 s) runs with NO connection held, so a slow extraction can
    neither exhaust the 5-connection pool nor hold the per-tenant
    audit advisory lock across the wait (previously both: every
    other audited write in the tenant queued behind an extracting
    upload). Each phase commits on exit; the file is stored
    immutably under its SHA-256 before phase 1 commits. With
    STORAGE_BACKEND=supabase the same bytes are also uploaded to the
    private bucket (tenant-scoped key) before the invoice row is
    inserted; a bucket failure aborts the whole upload via
    StorageUploadError — no invoice row is left behind. The local file
    is always written first: it is the extraction source either way.
    """
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UploadError(
            "UNSUPPORTED_FILE_TYPE",
            f"File type {ext or 'unknown'} is not accepted. Use PDF, PNG, JPG or TXT.",
        )
    if len(content) > MAX_UPLOAD_BYTES:
        raise UploadError("FILE_TOO_LARGE", "File exceeds the 10 MB limit.", status=400)
    magic = MAGIC_BYTES.get(ext)
    if magic is not None and not content.startswith(magic):
        raise UploadError(
            "VALIDATION_ERROR",
            "File contents do not match the declared file type.",
        )
    file_sha = hashlib.sha256(content).hexdigest()

    invoice_id = uuid4()
    storage_dir = Path(settings.storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)
    storage_path = storage_dir / f"{file_sha}{ext}"
    if not storage_path.exists():
        storage_path.write_bytes(content)

    # Phase 1: duplicate check + bucket upload + insert the
    # 'uploaded' row + audit. Commits on exit, releasing the
    # connection (and the audit advisory lock) before extraction.
    stored_path = str(storage_path)
    with get_conn() as conn:
        set_rls_context(conn, user_id)
        existing = repo.find_invoice_by_sha(conn, tenant_id, file_sha)
        if existing is not None:
            raise DuplicateFileError(existing["id"])
        if settings.storage_backend == "supabase":
            client = storage_client or SupabaseStorage.from_settings()
            key = object_key(tenant_id, invoice_id, file_sha, ext)
            try:
                client.upload(key, content, media_type_for(ext))
            except StorageError as exc:
                raise StorageUploadError(
                    tenant_id, user_id, invoice_id, file_sha, exc.message
                ) from exc
            stored_path = supabase_storage_path(tenant_id, invoice_id, file_sha, ext)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.invoices"
                " (id, tenant_id, invoice_number, status, file_sha256,"
                "  storage_path, uploaded_by)"
                " VALUES (%s, %s, %s, 'uploaded', %s, %s, %s)"
                " ON CONFLICT (tenant_id, file_sha256) DO NOTHING RETURNING id",
                (
                    invoice_id,
                    tenant_id,
                    "PENDING-EXTRACTION",
                    file_sha,
                    stored_path,
                    user_id,
                ),
            )
            if cur.fetchone() is None:
                # A concurrent upload of the same file won the race.
                existing = repo.find_invoice_by_sha(conn, tenant_id, file_sha)
                raise DuplicateFileError(existing["id"] if existing else invoice_id)
        audit_log.write_audit(
            conn,
            tenant_id,
            user_id,
            "invoice_uploaded",
            "invoice",
            invoice_id,
            {"file_sha256": file_sha, "filename": filename},
        )

    # Extraction (synchronous, MVP). Any failure → status 'failed',
    # clerk corrects fields manually (PATCH /invoices/{id}/fields).
    # NO connection is held here (N-04).
    extraction: dict[str, Any] = {}
    extraction_error: str | None = None
    method = "text_layer"
    started = time.monotonic()
    try:
        extraction = _extract_file(storage_path, ext)
        method = str(extraction.get("method") or method)
    except Exception as exc:  # noqa: BLE001 -- any extractor failure is an extraction failure, not a 500
        extraction_error = str(exc)[:500]
    latency_ms = int((time.monotonic() - started) * 1000)

    # Phase 2: record the extraction outcome + match, on its own
    # connection. On an unexpected error the invoice is marked
    # 'failed' (best effort) instead of being left 'uploaded'
    # forever, and the error still propagates.
    try:
        with get_conn() as conn:
            set_rls_context(conn, user_id)
            return _record_extraction_and_match(
                conn,
                tenant_id,
                user_id,
                invoice_id,
                file_sha,
                extraction,
                extraction_error,
                method,
                latency_ms,
            )
    except Exception:
        _mark_upload_failed(tenant_id, user_id, invoice_id)
        raise


def _mark_upload_failed(tenant_id: UUID, user_id: UUID, invoice_id: UUID) -> None:
    """Best-effort: mark an invoice 'failed' after a phase-2 error.

    Phase 1 already committed the 'uploaded' row, so an unexpected
    phase-2 failure must not leave it stuck there — the manual-entry
    path ('failed') is the honest state. Never raises.
    """
    try:
        with get_conn() as conn:
            set_rls_context(conn, user_id)
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE public.invoices SET status = 'failed', updated_at = now()"
                    " WHERE tenant_id = %s AND id = %s",
                    (tenant_id, invoice_id),
                )
            audit_log.write_audit(
                conn,
                tenant_id,
                user_id,
                "extraction_failed",
                "invoice",
                invoice_id,
                {"error": "upload processing failed"},
            )
    except Exception:  # noqa: BLE001, S110 -- never mask the original error
        # Silent by design: this is a last-resort cleanup and the
        # original exception is what the caller reports.
        pass


def _record_extraction_and_match(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
    file_sha: str,
    extraction: dict[str, Any],
    extraction_error: str | None,
    method: str,
    latency_ms: int,
) -> dict[str, Any]:
    """Phase 2 of an upload: store the extraction outcome + match.

    Runs on the phase-2 connection (borrowed by ``process_upload``).
    Unchanged behaviour from the old single-transaction upload: an
    extraction failure (or a missing invoice number) records a
    failed run and returns status 'failed'; otherwise the invoice
    is updated, lines stored, and the match is run and stored.
    """
    if extraction_error is not None or not extraction.get("invoice_number"):
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.extraction_runs"
                " (tenant_id, invoice_id, method, raw_output, schema_valid,"
                "  latency_ms, error) VALUES (%s, %s, %s, %s, false, %s, %s)",
                (
                    tenant_id,
                    invoice_id,
                    method,
                    jsonb({}),
                    latency_ms,
                    extraction_error or "invoice_number could not be extracted",
                ),
            )
            cur.execute(
                "UPDATE public.invoices SET status = 'failed', updated_at = now() WHERE id = %s",
                (invoice_id,),
            )
        audit_log.write_audit(
            conn,
            tenant_id,
            user_id,
            "extraction_failed",
            "invoice",
            invoice_id,
            {"error": extraction_error or "invoice_number missing"},
        )
        return {
            "id": str(invoice_id),
            "status": "failed",
            "file_sha256": file_sha,
            "duplicate_of": None,
            "error": extraction_error or "invoice_number could not be extracted",
        }

    vendor = repo.find_vendor_by_name(conn, tenant_id, extraction.get("vendor_name"))
    lines: list[dict[str, Any]] = []
    for raw in extraction.get("lines") or []:
        lines.append(
            {
                "line_no": int(raw.get("line_no") or len(lines) + 1),
                "sku": raw.get("sku"),
                "description": raw.get("description"),
                "qty": _dec(raw.get("qty")),
                "unit_price": _dec(raw.get("unit_price")),
                "amount": _dec(raw.get("amount")),
                "tax_rate": _dec(raw.get("tax_rate")),
                "bbox": raw.get("bbox"),
                "field_confidence": {
                    k: extraction["field_confidence"][f"lines.{raw.get('line_no')}.{k}"]
                    for k in ("sku", "qty", "unit_price", "amount")
                    if f"lines.{raw.get('line_no')}.{k}"
                    in (extraction.get("field_confidence") or {})
                },
            }
        )
    field_confidence = {k: float(v) for k, v in (extraction.get("field_confidence") or {}).items()}
    confidence_min = min(field_confidence.values()) if field_confidence else None
    invoice_date = extraction.get("invoice_date")
    if isinstance(invoice_date, str):
        invoice_date = repo.parse_date(invoice_date)

    # FR-07: a negative total is a credit note, typed at extraction so
    # the match step can force it into the separate approval chain
    # instead of auto-clearing it.
    total_dec = _dec(extraction.get("total"))
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET vendor_id = %s, invoice_number = %s,"
            " invoice_date = %s, currency = %s, subtotal = %s, tax_total = %s,"
            " total = %s, confidence_min = %s, status = 'extracted',"
            " document_type = %s,"
            " updated_at = now() WHERE id = %s",
            (
                vendor["id"] if vendor else None,
                extraction["invoice_number"],
                invoice_date,
                extraction.get("currency"),
                _dec(extraction.get("subtotal")),
                _dec(extraction.get("tax_total")),
                total_dec,
                confidence_min,
                (
                    "credit_note"
                    if total_dec is not None and total_dec.is_finite() and total_dec < 0
                    else "invoice"
                ),
                invoice_id,
            ),
        )
        cur.execute(
            "INSERT INTO public.extraction_runs"
            " (tenant_id, invoice_id, method, raw_output, schema_valid,"
            "  latency_ms, error) VALUES (%s, %s, %s, %s, true, %s, NULL)",
            (
                tenant_id,
                invoice_id,
                method,
                # Store the full extraction dict including raw_text: the
                # frontend displays it and re-checking it against the
                # file is a read, not a log (RULES.md forbids logging
                # document contents, not storing them).
                jsonb(extraction),
                latency_ms,
            ),
        )
    repo.insert_invoice_lines(conn, tenant_id, invoice_id, lines)
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "extraction_completed",
        "invoice",
        invoice_id,
        {"method": method, "lines": len(lines)},
    )

    stored = repo.get_invoice_with_lines(conn, tenant_id, invoice_id)
    assert stored is not None
    stored["po_number"] = extraction.get("po_number")
    stored["field_confidence"] = field_confidence
    # FR-06/FR-33: extraction flags the match engine needs.
    stored["multi_tax"] = extraction.get("multi_tax", False)
    stored["po_number_repaired"] = extraction.get("po_number_repaired", False)
    stored["po_number_raw"] = extraction.get("po_number_raw")
    tolerances = tolerances_from_row(repo.get_tenant_settings_row(conn, tenant_id))
    _result, status = _run_match_and_store(conn, tenant_id, user_id, stored, lines, tolerances)
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = %s, updated_at = now() WHERE id = %s",
            (status, invoice_id),
        )
    return {
        "id": str(invoice_id),
        "status": status,
        "file_sha256": file_sha,
        "duplicate_of": None,
    }


def get_invoice_detail(
    conn: psycopg.Connection[Any], tenant_id: UUID, invoice_id: UUID
) -> dict[str, Any] | None:
    """Invoice + lines + latest match + exceptions + vendor."""
    invoice = repo.get_invoice_with_lines(conn, tenant_id, invoice_id)
    if invoice is None:
        return None
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.match_results WHERE tenant_id = %s"
            " AND invoice_id = %s ORDER BY created_at DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        match = cur.fetchone()
        cur.execute(
            "SELECT * FROM public.exceptions WHERE tenant_id = %s"
            " AND invoice_id = %s ORDER BY created_at",
            (tenant_id, invoice_id),
        )
        exceptions = [dict(r) for r in cur.fetchall()]
        cur.execute(
            "SELECT * FROM public.extraction_runs WHERE tenant_id = %s"
            " AND invoice_id = %s ORDER BY created_at DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        extraction_run = cur.fetchone()
        # FR-30: the latest posting row carries the stored idempotency
        # key, so the UI can retry a failed post with the SAME key
        # instead of minting a fresh one. Keys stay in erp_postings;
        # no new table.
        cur.execute(
            "SELECT status, idempotency_key, response FROM public.erp_postings"
            " WHERE tenant_id = %s AND invoice_id = %s"
            " ORDER BY created_at DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        posting_row = cur.fetchone()
        vendor = None
        if invoice.get("vendor_id"):
            cur.execute(
                "SELECT * FROM public.vendors WHERE tenant_id = %s AND id = %s",
                (tenant_id, invoice["vendor_id"]),
            )
            row = cur.fetchone()
            vendor = dict(row) if row else None
    detail = _serialise_invoice(invoice)
    # po_number is not a column on invoices; it lives in the latest
    # extraction run's raw_output — expose it on the detail so the UI
    # and PATCH callers can read the corrected reference back.
    detail["po_number"] = (
        (extraction_run["raw_output"] or {}).get("po_number") if extraction_run else None
    )
    detail["vendor"] = _serialise_line(vendor) if vendor else None
    detail["match"] = (
        {
            "outcome": match["outcome"],
            "engine_version": match["engine_version"],
            "rules_version": match["rules_version"],
            "findings": (match["details"] or {}).get("findings", []),
            "details": match["details"],
        }
        if match
        else None
    )
    detail["exceptions"] = [_serialise_line(exc) for exc in exceptions]
    raw_output = (extraction_run["raw_output"] or {}) if extraction_run else {}
    detail["extraction"] = (
        {
            "method": extraction_run["method"],
            "error": extraction_run["error"],
            "field_bbox": raw_output.get("field_bbox", {}),
            "rotated_180": bool(raw_output.get("rotated_180")),
            "field_confidence": raw_output.get("field_confidence", {}),
            "raw_text": raw_output.get("raw_text", ""),
            # FR-33: verbatim vs repaired PO number, auditable.
            "po_number_repaired": raw_output.get("po_number_repaired", False),
            "po_number_raw": raw_output.get("po_number_raw"),
        }
        if extraction_run
        else None
    )
    if posting_row is not None:
        response = posting_row.get("response") or {}
        detail["latest_posting"] = {
            "status": posting_row.get("status"),
            "idempotency_key": posting_row.get("idempotency_key"),
            "attempts": response.get("attempts"),
            "transient": response.get("transient"),
            "error": response.get("error"),
        }
    else:
        detail["latest_posting"] = None
    return detail


def list_invoices(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    limit: int,
    offset: int,
    status: str | None = None,
    vendor_id: UUID | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    q: str | None = None,
    oldest_first: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    """Filtered invoice list + total count (for cursor pagination)."""
    where = ["tenant_id = %s"]
    params: list[Any] = [tenant_id]
    if status:
        where.append("status = %s")
        params.append(status)
    if vendor_id:
        where.append("vendor_id = %s")
        params.append(vendor_id)
    if date_from:
        where.append("invoice_date >= %s")
        params.append(date_from)
    if date_to:
        where.append("invoice_date <= %s")
        params.append(date_to)
    if q:
        where.append("invoice_number ILIKE %s")
        params.append(f"%{q}%")
    clause = " AND ".join(where)
    # Synthetic imports can share one creation time. Keep page boundaries deterministic.
    order = "created_at ASC, id ASC" if oldest_first else "created_at DESC, id DESC"
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT count(*) AS n FROM public.invoices WHERE {clause}",
            tuple(params),
        )
        total = int((cur.fetchone() or {"n": 0})["n"])
        cur.execute(
            f"SELECT * FROM public.invoices WHERE {clause} ORDER BY {order} LIMIT %s OFFSET %s",
            tuple(params) + (limit, offset),
        )
        rows = [dict(r) for r in cur.fetchall()]
    return [_serialise_invoice(r) for r in rows], total


def patch_invoice_fields(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
    fields: dict[str, Any],
) -> dict[str, Any] | None:
    """Correct extracted fields, then re-run the match.

    Replaces lines wholesale when ``lines`` is present. Only open
    exceptions are regenerated; decided exceptions are history. Every
    correction is written to the audit trail as an
    ``invoice_fields_updated`` event carrying the old → new value of
    each changed field (and of each changed line field), so a reviewer
    can see exactly what a clerk changed and re-run the match on the
    corrected values. Posted, rejected, and approved invoices are
    terminal and cannot be corrected: an approved invoice's approval
    is a point-in-time decision, and re-matching would silently
    overwrite the approved status while the approval rows stayed
    (same rule as rematch). The invoice row is locked for the
    transaction, so two concurrent corrections serialize instead of
    interleaving their line DELETE + INSERT.
    """
    invoice = repo.get_invoice_with_lines(conn, tenant_id, invoice_id, for_update=True)
    if invoice is None:
        return None
    # OPEN-1, Option A (DECIDED 2026-11-22, ADR-0008): an approved
    # invoice is TERMINAL for direct correction. The approval is a
    # point-in-time decision on the figures as they stood; changing
    # them underneath it would leave the approval rows standing for
    # figures nobody approved. There is no role bypass here by
    # design — this service takes no role, and the terminal check
    # runs for every caller including admin. A genuinely wrong
    # approved invoice needs the separate un-approve / re-approval
    # workflow (not yet specified); it must explicitly invalidate
    # the prior approval, preserve the audit history, and require
    # fresh authorization. Rejected alternatives: correctable-with-
    # re-approval (silent reopen of the approval) and silent reopen.
    if invoice.get("status") in ("posted", "rejected", "approved", "voided"):
        raise CorrectionError(
            "INVOICE_TERMINAL",
            f"Invoice in status '{invoice.get('status')}' cannot be corrected.",
            status=409,
        )
    # Snapshot the pre-correction values for the audit trail.
    old_po_number = _latest_po_number(conn, tenant_id, invoice_id)
    old_lines = {int(ln.get("line_no") or 0): ln for ln in invoice.get("lines") or []}
    # Fail-closed correction validation (SEC, 24% program). Runs
    # before any write, so a refused correction leaves the invoice,
    # its lines and the audit trail untouched. Header money fields
    # must be finite, non-negative and fit numeric(18,4); currency
    # is char(3); a corrected vendor must exist in this tenant
    # (otherwise the FK rejects the UPDATE with an unhandled 500);
    # line qty / unit price / amount follow the same amount rule,
    # and the tax rate is a fraction (the engine multiplies by it
    # directly; 0.18 in every fixture) in 0..1 — the old 0..100
    # bound contradicted both the column (numeric(5,4), max < 10)
    # and the engine, so a rate of 50 was an unhandled DB-overflow
    # 500. Zero stays storable: a zero total is a representable
    # amount, and approval of it stays blocked at the decision
    # guard (F1) instead.
    for column in ("subtotal", "tax_total", "total"):
        if column in fields and fields[column] is not None:
            _validate_correction_amount(fields[column], column)
    if "currency" in fields and fields["currency"] is not None:
        currency = fields["currency"]
        if not isinstance(currency, str) or not (1 <= len(currency) <= 3):
            raise CorrectionError(
                "VALIDATION_ERROR",
                "Currency must be a 1–3 character code.",
                status=400,
            )
    if "vendor_id" in fields and fields["vendor_id"] is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM public.vendors WHERE tenant_id = %s AND id = %s",
                (tenant_id, fields["vendor_id"]),
            )
            if cur.fetchone() is None:
                raise CorrectionError(
                    "VALIDATION_ERROR",
                    "Unknown vendor for this tenant.",
                    status=400,
                )
    if "lines" in fields and fields["lines"] is not None:
        for raw in fields["lines"]:
            _validate_correction_amount(raw.get("qty"), "Line quantity")
            _validate_correction_amount(raw.get("unit_price"), "Line unit price")
            _validate_correction_amount(raw.get("amount"), "Line amount")
            try:
                tax_rate = _dec(raw.get("tax_rate"))
            except (InvalidOperation, ValueError) as exc:
                raise CorrectionError(
                    "VALIDATION_ERROR",
                    "Line tax rate must be a valid number.",
                    status=400,
                ) from exc
            if tax_rate is not None and (not tax_rate.is_finite() or not (0 <= tax_rate <= 1)):
                raise CorrectionError(
                    "VALIDATION_ERROR",
                    "Line tax rate must be a fraction between 0 and 1.",
                    status=400,
                )
    changes: list[dict[str, Any]] = []

    def _record(field: str, old: Any, new: Any) -> None:
        old_s, new_s = _change_value(old), _change_value(new)
        if old_s != new_s:
            changes.append({"field": field, "old": old_s, "new": new_s})

    for column in (
        "invoice_number",
        "invoice_date",
        "currency",
        "subtotal",
        "tax_total",
        "total",
        "vendor_id",
    ):
        if column in fields and fields[column] is not None:
            _record(column, invoice.get(column), fields[column])
    if "po_number" in fields and fields["po_number"] is not None:
        _record("po_number", old_po_number, fields["po_number"])
    if "lines" in fields and fields["lines"] is not None:
        new_lines = {int(raw.get("line_no") or 0): raw for raw in fields["lines"]}
        for line_no, raw in new_lines.items():
            old = old_lines.get(line_no)
            if old is None:
                changes.append({"field": f"lines[{line_no}]", "old": None, "new": "line added"})
                continue
            for name in ("sku", "description", "qty", "unit_price", "amount", "tax_rate"):
                _record(f"lines[{line_no}].{name}", old.get(name), raw.get(name))
        for line_no in old_lines:
            if line_no not in new_lines:
                changes.append({"field": f"lines[{line_no}]", "old": "line removed", "new": None})
    sets: list[str] = []
    params: list[Any] = []
    for column in (
        "invoice_number",
        "invoice_date",
        "currency",
        "subtotal",
        "tax_total",
        "total",
        "vendor_id",
    ):
        if column in fields and fields[column] is not None:
            sets.append(f"{column} = %s")
            value = fields[column]
            if column == "invoice_date" and isinstance(value, str):
                value = repo.parse_date(value)
            params.append(value)
    if sets:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE public.invoices SET {', '.join(sets)},"
                " updated_at = now() WHERE tenant_id = %s AND id = %s",
                tuple(params) + (tenant_id, invoice_id),
            )
    if "po_number" in fields and fields["po_number"] is not None:
        # po_number is not a column on invoices: it lives in the latest
        # extraction run's raw_output. A corrected PO reference updates
        # the stored extraction so the re-match below picks it up.
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE public.extraction_runs SET raw_output ="
                " jsonb_set(COALESCE(raw_output, '{}'::jsonb),"
                " '{po_number}', to_jsonb(%s::text))"
                " WHERE id = (SELECT id FROM public.extraction_runs"
                " WHERE tenant_id = %s AND invoice_id = %s"
                " ORDER BY created_at DESC LIMIT 1)",
                (fields["po_number"], tenant_id, invoice_id),
            )
    if "lines" in fields and fields["lines"] is not None:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM public.invoice_lines WHERE tenant_id = %s AND invoice_id = %s",
                (tenant_id, invoice_id),
            )
        insert_lines: list[dict[str, Any]] = []
        for raw in fields["lines"]:
            insert_lines.append(
                {
                    "line_no": int(raw.get("line_no") or len(insert_lines) + 1),
                    "sku": raw.get("sku"),
                    "description": raw.get("description"),
                    "qty": _dec(raw.get("qty")),
                    "unit_price": _dec(raw.get("unit_price")),
                    "amount": _dec(raw.get("amount")),
                    "tax_rate": _dec(raw.get("tax_rate")),
                    "bbox": raw.get("bbox"),
                    "field_confidence": raw.get("field_confidence") or {},
                }
            )
        repo.insert_invoice_lines(conn, tenant_id, invoice_id, insert_lines)
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "invoice_fields_updated",
        "invoice",
        invoice_id,
        {
            "fields": sorted(fields.keys()),
            "changes": changes,
            "reviewed": sorted(key for key, value in fields.items() if value is not None),
        },
    )
    repo.delete_open_exceptions_and_matches(conn, tenant_id, invoice_id)
    stored = repo.get_invoice_with_lines(conn, tenant_id, invoice_id)
    assert stored is not None
    # po_number is not stored on the invoice row; re-derive from the
    # latest extraction run, if any.
    stored["po_number"] = _latest_po_number(conn, tenant_id, invoice_id)
    # FR-06/FR-33: re-derive the extraction flags too, or a rematch
    # would silently drop the multi-tax / repaired-PO signals.
    stored.update(_latest_extraction_flags(conn, tenant_id, invoice_id))
    tolerances = tolerances_from_row(repo.get_tenant_settings_row(conn, tenant_id))
    _result, status = _run_match_and_store(
        conn, tenant_id, user_id, stored, stored["lines"], tolerances
    )
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = %s, updated_at = now() WHERE id = %s",
            (status, invoice_id),
        )
    return get_invoice_detail(conn, tenant_id, invoice_id)


def _latest_po_number(
    conn: psycopg.Connection[Any], tenant_id: UUID, invoice_id: UUID
) -> str | None:
    """PO number from the latest extraction run (it lives there, not on the invoice row)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT raw_output FROM public.extraction_runs"
            " WHERE tenant_id = %s AND invoice_id = %s"
            " ORDER BY created_at DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        run = cur.fetchone()
    return (run["raw_output"] or {}).get("po_number") if run else None


def _latest_extraction_flags(
    conn: psycopg.Connection[Any], tenant_id: UUID, invoice_id: UUID
) -> dict[str, Any]:
    """Multi-tax / repaired-PO flags from the latest extraction run.

    The flags live in the extraction's raw_output, not on the invoice
    row — a rematch that re-derives only the PO number would lose
    them, and the invoice could then auto-clear on a multi-tax or
    repaired-PO case the first match had flagged.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT raw_output FROM public.extraction_runs"
            " WHERE tenant_id = %s AND invoice_id = %s"
            " ORDER BY created_at DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        run = cur.fetchone()
    raw = (run["raw_output"] or {}) if run else {}
    # A rematch is not a human correction. Keep original scores in the
    # extraction and discount only the specific values a clerk reviewed.
    scores = dict(raw.get("field_confidence") or {})
    if scores:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT payload->'reviewed' AS reviewed FROM public.audit_events"
                " WHERE tenant_id=%s AND entity_id=%s AND entity_type='invoice'"
                " AND event_type='invoice_fields_updated'",
                (tenant_id, invoice_id),
            )
            reviewed = {key for row in cur.fetchall() for key in row["reviewed"] or []}
        scores = {k: v for k, v in scores.items() if k.split(".", 1)[0] not in reviewed}
    return {
        "field_confidence": scores,
        "multi_tax": bool(raw.get("multi_tax", False)),
        "po_number_repaired": bool(raw.get("po_number_repaired", False)),
        "po_number_raw": raw.get("po_number_raw"),
    }


def rematch_invoice(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
) -> dict[str, Any] | None:
    """Re-run the match on the stored fields.

    Terminal invoices (approved, rejected, posted) are history: their
    decisions — and, for posted invoices, the ERP draft — must not be
    silently undone by re-matching. Re-matching an approved invoice
    used to delete its (decided) exceptions' cover and overwrite the
    status with the match outcome, un-approving it with no audit
    trail of the reversal. The invoice row is locked for the
    transaction, so two concurrent rematches serialize.
    """
    invoice = repo.get_invoice_with_lines(conn, tenant_id, invoice_id, for_update=True)
    if invoice is None:
        return None
    # OPEN-1, Option A (DECIDED 2026-11-22, ADR-0008): same terminal
    # rule as patch_invoice_fields — an approved invoice cannot be
    # rematched back into the queue. See the comment at the
    # correction guard for the rationale and the rejected
    # alternatives.
    # FR-08: voided is terminal like rejected (see patch guard).
    if invoice.get("status") in ("approved", "rejected", "posted", "voided"):
        raise RematchError(
            "INVOICE_TERMINAL",
            f"Invoice in status '{invoice.get('status')}' is terminal and cannot be rematched.",
            status=409,
        )
    repo.delete_open_exceptions_and_matches(conn, tenant_id, invoice_id)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT raw_output FROM public.extraction_runs"
            " WHERE tenant_id = %s AND invoice_id = %s"
            " ORDER BY created_at DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        run = cur.fetchone()
    invoice["po_number"] = (run["raw_output"] or {}).get("po_number") if run else None
    # FR-06/FR-33: same flags as the patch path — a rematch must not
    # lose the multi-tax / repaired-PO signals.
    invoice.update(_latest_extraction_flags(conn, tenant_id, invoice_id))
    tolerances = tolerances_from_row(repo.get_tenant_settings_row(conn, tenant_id))
    _result, status = _run_match_and_store(
        conn, tenant_id, user_id, invoice, invoice["lines"], tolerances
    )
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = %s, updated_at = now() WHERE id = %s",
            (status, invoice_id),
        )
    audit_log.write_audit(conn, tenant_id, user_id, "invoice_rematched", "invoice", invoice_id, {})
    return get_invoice_detail(conn, tenant_id, invoice_id)


def link_credit_note(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    credit_note_id: UUID,
    original_invoice_id: UUID,
) -> dict[str, Any] | None:
    """Link a credit note to the original invoice it credits (FR-07).

    Validations, all fail-closed before any write:
    - the credit note exists, is typed ``credit_note`` (or has a
      negative total), is not terminal, and is not already linked;
    - the original exists in the same tenant, is a normal invoice
      with a positive total, belongs to the same vendor, and is
      ``approved`` or ``posted`` (a credit against an undecided
      invoice has nothing to credit);
    - the credit amount does not exceed the original total
      (|credit| <= original total, Decimal);
    - the same credit-note number is not already linked to this
      original (service check; the partial unique index in migration
      20261125120000 is the DB backstop).
    The link is immutable: a wrong link is corrected by rejecting
    the credit note, never by re-linking. Writes the link and a
    ``credit_note_linked`` audit event in the same transaction.
    Debit notes are deferred (FR-07) and cannot be linked here —
    they are not a document_type.
    """
    credit = repo.get_invoice_with_lines(conn, tenant_id, credit_note_id, for_update=True)
    if credit is None:
        return None
    total = _dec(credit.get("total"))
    if credit.get("document_type") != "credit_note" and not (
        total is not None and total.is_finite() and total < 0
    ):
        raise CreditNoteError(
            "NOT_A_CREDIT_NOTE",
            "Only a credit note (negative total) can be linked to an original invoice.",
            status=400,
        )
    if credit.get("status") in ("approved", "posted", "rejected", "voided"):
        raise CreditNoteError(
            "INVOICE_TERMINAL",
            f"A credit note in status '{credit.get('status')}' cannot be linked.",
            status=409,
        )
    if credit.get("original_invoice_id") is not None:
        raise CreditNoteError(
            "CREDIT_NOTE_ALREADY_LINKED",
            "This credit note is already linked to an original invoice; the link is immutable.",
            status=409,
        )
    original = repo.get_invoice_with_lines(conn, tenant_id, original_invoice_id)
    if original is None:
        raise CreditNoteError(
            "ORIGINAL_NOT_FOUND", "Original invoice not found in this tenant.", status=404
        )
    if original.get("document_type") == "credit_note":
        raise CreditNoteError(
            "ORIGINAL_IS_CREDIT_NOTE",
            "A credit note cannot credit another credit note.",
            status=400,
        )
    if original.get("vendor_id") != credit.get("vendor_id"):
        raise CreditNoteError(
            "VENDOR_MISMATCH",
            "The credit note and the original invoice belong to different vendors.",
            status=400,
        )
    if original.get("status") not in ("approved", "posted"):
        raise CreditNoteError(
            "ORIGINAL_NOT_APPROVED",
            f"The original invoice is '{original.get('status')}', not approved or posted.",
            status=409,
        )
    original_total = _dec(original.get("total"))
    if (
        total is None
        or not total.is_finite()
        or total >= 0
        or original_total is None
        or not original_total.is_finite()
        or original_total <= 0
        or abs(total) > original_total
    ):
        raise CreditNoteError(
            "CREDIT_NOTE_AMOUNT_EXCEEDS_ORIGINAL",
            "The credit amount must be negative and no larger than the original invoice total.",
            status=400,
        )
    if credit.get("currency") != "PKR" or original.get("currency") != "PKR":
        raise CreditNoteError(
            "CURRENCY_NOT_SUPPORTED",
            "Credit notes are PKR-only, like the invoices they credit.",
            status=400,
        )
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM public.invoices WHERE tenant_id = %s"
            " AND document_type = 'credit_note' AND original_invoice_id = %s"
            " AND invoice_number = %s AND id <> %s",
            (
                tenant_id,
                original_invoice_id,
                credit.get("invoice_number"),
                credit_note_id,
            ),
        )
        if cur.fetchone() is not None:
            raise CreditNoteError(
                "CREDIT_NOTE_DUPLICATE",
                "A credit note with this number is already linked to this original invoice.",
                status=409,
            )
        cur.execute(
            "UPDATE public.invoices SET original_invoice_id = %s, updated_at = now()"
            " WHERE tenant_id = %s AND id = %s",
            (original_invoice_id, tenant_id, credit_note_id),
        )
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "credit_note_linked",
        "invoice",
        credit_note_id,
        {
            "original_invoice_id": str(original_invoice_id),
            "original_invoice_number": original.get("invoice_number"),
            "credit_total": str(total),
            "original_total": str(original_total),
            "currency": credit.get("currency"),
        },
    )
    return get_invoice_detail(conn, tenant_id, credit_note_id)


def _set_invoice_status(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
    new_status: str,
    event_type: str,
    allowed_from: tuple[str, ...],
) -> dict[str, Any] | None:
    """Shared disputed/voided transition (FR-08).

    One status flip + one audit event in the same transaction. The
    caller names the allowed source statuses; anything else (including
    terminal 'posted'/'rejected'/'voided') is a 409. Disputed blocks
    posting and decisions (enforced in erp_posting / decide_exception);
    voided is terminal and releases reserved quantities
    (repo.get_prior_invoiced_qty excludes it).
    """
    invoice = repo.get_invoice_with_lines(conn, tenant_id, invoice_id, for_update=True)
    if invoice is None:
        return None
    status = invoice.get("status")
    if status not in allowed_from:
        raise InvoiceStatusError(
            "INVOICE_STATUS_TRANSITION",
            f"Invoice in status '{status}' cannot move to '{new_status}'.",
            status=409,
        )
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = %s, updated_at = now()"
            " WHERE tenant_id = %s AND id = %s",
            (new_status, tenant_id, invoice_id),
        )
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        event_type,
        "invoice",
        invoice_id,
        {"from_status": status, "status": new_status},
    )
    return get_invoice_detail(conn, tenant_id, invoice_id)


def dispute_invoice(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
) -> dict[str, Any] | None:
    """Mark an invoice disputed (FR-08): posting and decisions block
    until the dispute is resolved (by rejection — there is no
    un-dispute; a disputed invoice that turns out payable is rejected
    and re-entered, so the dispute stays on the audit trail)."""
    return _set_invoice_status(
        conn,
        tenant_id,
        user_id,
        invoice_id,
        "disputed",
        "invoice_disputed",
        ("uploaded", "extracting", "extracted", "matched", "cleared", "exception", "approved"),
    )


def void_invoice(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
) -> dict[str, Any] | None:
    """Void an invoice (FR-08): terminal, releases reserved quantities,
    blocks posting and further decisions. A posted invoice cannot be
    voided here — it already has an ERP draft, and voiding it needs
    the (not yet specified) posted-invoice correction workflow."""
    return _set_invoice_status(
        conn,
        tenant_id,
        user_id,
        invoice_id,
        "voided",
        "invoice_voided",
        (
            "uploaded",
            "extracting",
            "extracted",
            "matched",
            "cleared",
            "exception",
            "approved",
            "disputed",
        ),
    )


def export_invoices_csv(conn: psycopg.Connection[Any], tenant_id: UUID) -> tuple[str, int]:
    """CSV export of the tenant's invoices (PRD scope).

    Capped at ``CSV_EXPORT_MAX_ROWS`` rows (newest first): the whole
    response is built in memory, so an uncapped export on a large
    tenant could exhaust it. The cap is a safety bound, not a page —
    callers needing the full history should page the list endpoint.

    Returns ``(csv_text, row_count)``: the count is the number of
    data rows (excluding the header), for the ``invoices_exported``
    audit event (C-06).
    """
    import csv
    import io

    with conn.cursor() as cur:
        cur.execute(
            "SELECT i.invoice_number, i.invoice_date, v.name AS vendor,"
            " i.currency, i.subtotal, i.tax_total, i.total, i.status"
            " FROM public.invoices i LEFT JOIN public.vendors v"
            " ON v.id = i.vendor_id WHERE i.tenant_id = %s"
            " ORDER BY i.created_at DESC LIMIT %s",
            (tenant_id, CSV_EXPORT_MAX_ROWS),
        )
        rows = cur.fetchall()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "invoice_number",
            "invoice_date",
            "vendor",
            "currency",
            "subtotal",
            "tax_total",
            "total",
            "status",
        ]
    )
    for r in rows:
        writer.writerow(
            [
                r["invoice_number"],
                r["invoice_date"].isoformat() if r["invoice_date"] else "",
                r["vendor"] or "",
                r["currency"] or "",
                r["subtotal"],
                r["tax_total"],
                r["total"],
                r["status"],
            ]
        )
    return buf.getvalue(), len(rows)
