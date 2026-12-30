"""Invoice router: upload, list, detail, field correction, rematch, post."""

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, File, Header, Query, Request, UploadFile
from fastapi.responses import FileResponse, PlainTextResponse, Response
from pydantic import BaseModel

from ap_invoice.api.deps import (
    ApiError,
    RequestContext,
    get_context,
    page_response,
    parse_pagination,
    rate_limiter,
    require_roles,
)
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.logging import get_logger
from ap_invoice.services import audit_log, erp_posting, repo
from ap_invoice.services import invoices as invoice_service
from ap_invoice.services.invoices import (
    MAX_UPLOAD_BYTES,
    CorrectionError,
    CreditNoteError,
    DuplicateFileError,
    InvoiceStatusError,
    RematchError,
    StorageUploadError,
    UploadError,
)
from ap_invoice.storage import (
    StorageError,
    SupabaseStorage,
    is_supabase_path,
    key_from_storage_path,
    media_type_for,
)

logger = get_logger(__name__)

router = APIRouter(prefix="/invoices", tags=["invoices"])

CLERK_ROLES = require_roles("ap_clerk", "approver", "admin")
APPROVER_ROLES = require_roles("approver", "admin")


class InvoiceLinePatch(BaseModel):
    """One corrected invoice line."""

    line_no: int
    sku: str | None = None
    description: str | None = None
    qty: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal | None = None
    tax_rate: Decimal | None = None


class PatchFieldsRequest(BaseModel):
    """Correctable extracted fields (partial; re-runs the match)."""

    invoice_number: str | None = None
    invoice_date: date | None = None
    po_number: str | None = None
    currency: str | None = None
    subtotal: Decimal | None = None
    tax_total: Decimal | None = None
    total: Decimal | None = None
    vendor_id: UUID | None = None
    lines: list[InvoiceLinePatch] | None = None


class LinkOriginalRequest(BaseModel):
    """Link a credit note to its original invoice (FR-07)."""

    original_invoice_id: UUID


# Multipart overhead allowance for the Content-Length pre-check: the
# header covers the whole body (boundaries + part headers), not just
# the file, so a file exactly at the limit legitimately reports a
# slightly larger length. 64 KiB covers one file part's framing.
_MULTIPART_SLACK_BYTES = 64 * 1024
_READ_CHUNK_BYTES = 1024 * 1024


def _read_upload_capped(upload_file: object, limit: int = MAX_UPLOAD_BYTES) -> bytes:
    """Read an uploaded file, aborting past ``limit`` (C-15).

    Reads in 1 MiB chunks and raises 400 ``FILE_TOO_LARGE`` as soon
    as the total exceeds the limit — so a missing or lying
    ``Content-Length`` cannot smuggle a huge body into memory. Peak
    buffering is ``limit`` + one chunk. The service-side length
    check stays as defence in depth.
    """
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = upload_file.read(_READ_CHUNK_BYTES)  # type: ignore[attr-defined]
        if not chunk:
            break
        total += len(chunk)
        if total > limit:
            raise ApiError("FILE_TOO_LARGE", "File exceeds the 10 MB limit.", 400)
        chunks.append(chunk)
    return b"".join(chunks)


@router.post("", status_code=202)
def upload_invoice(
    request: Request,
    ctx: Annotated[RequestContext, Depends(CLERK_ROLES)],
    file: Annotated[UploadFile, File(...)],
) -> dict[str, object]:
    """Upload an invoice file (multipart ``file``, ≤ 10 MB)."""
    if ctx.is_trial:
        raise ApiError(
            "TRIAL_SAMPLES_ONLY", "Use the approved practice invoices in this trial.", 403
        )
    rate_limiter.check(f"upload:{ctx.user.id}", 10, 60)
    # C-15 pre-check: reject a request whose declared body is
    # already over the limit + multipart slack before reading
    # anything. A malformed length falls through to the capped
    # reader, which enforces the limit regardless.
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > MAX_UPLOAD_BYTES + _MULTIPART_SLACK_BYTES:
                raise ApiError("FILE_TOO_LARGE", "File exceeds the 10 MB limit.", 400)
        except ValueError:
            pass
    content = _read_upload_capped(file.file)
    try:
        # N-04: process_upload borrows its own connections per phase
        # and holds none during extraction; the route holds none.
        result = invoice_service.process_upload(
            ctx.tenant_id,
            ctx.user.id,
            file.filename or "invoice",
            content,
        )
    except DuplicateFileError as exc:
        raise ApiError(
            "DUPLICATE_FILE",
            exc.message,
            409,
            details={"duplicate_of": str(exc.duplicate_of)},
        ) from exc
    except StorageUploadError as exc:
        # The upload's transaction rolled back (no invoice row); the
        # failure still gets its audit event on its own connection.
        invoice_service.record_storage_upload_failure(
            exc.tenant_id, exc.user_id, exc.invoice_id, exc.file_sha, exc.message
        )
        raise ApiError(exc.code, exc.message, exc.status) from exc
    except UploadError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    # IDs + file size only — never the filename (it can name a vendor),
    # money values, or extracted fields.
    logger.info(
        "invoice uploaded",
        extra={
            "event": "invoice_uploaded",
            "invoice_id": str(result.get("id")),
            "status": str(result.get("status")),
            "file_bytes": len(content),
        },
    )
    return result


@router.get("/export", response_class=PlainTextResponse)
def export_invoices(
    ctx: Annotated[RequestContext, Depends(get_context)],
    format: Annotated[Literal["csv"], Query()] = "csv",
) -> str:
    """CSV export of the tenant's invoices (PRD scope)."""
    if format != "csv":
        raise ApiError("VALIDATION_ERROR", "Only format=csv is supported.")
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        csv_text, row_count = invoice_service.export_invoices_csv(conn, ctx.tenant_id)
        # C-06: invoice data leaves the system — record who took it.
        # Same connection/transaction as the export read, so the event
        # and the rows it describes cannot drift apart.
        audit_log.write_audit(
            conn,
            ctx.tenant_id,
            ctx.user.id,
            "invoices_exported",
            "invoice",
            None,
            {"format": "csv", "row_count": row_count},
        )
    return csv_text


@router.get("")
def list_invoices(
    ctx: Annotated[RequestContext, Depends(get_context)],
    status: Annotated[str | None, Query()] = None,
    vendor_id: Annotated[UUID | None, Query()] = None,
    date_from: Annotated[date | None, Query()] = None,
    date_to: Annotated[date | None, Query()] = None,
    q: Annotated[str | None, Query()] = None,
    sort: Annotated[Literal["created_at", "-created_at"], Query()] = "-created_at",
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """List invoices (filter/sort/paginate, API.md §7)."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = invoice_service.list_invoices(
            conn,
            ctx.tenant_id,
            page_limit,
            offset,
            status=status,
            vendor_id=vendor_id,
            date_from=date_from,
            date_to=date_to,
            q=q,
            oldest_first=sort == "created_at",
        )
    return page_response(items, total, page_limit, offset)


@router.get("/{invoice_id}")
def get_invoice(
    invoice_id: UUID, ctx: Annotated[RequestContext, Depends(get_context)]
) -> dict[str, object]:
    """Invoice detail: lines, extraction, match, exceptions."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        detail = invoice_service.get_invoice_detail(conn, ctx.tenant_id, invoice_id)
    if detail is None:
        raise ApiError("NOT_FOUND", "Invoice not found.", 404)
    return detail


@router.get("/{invoice_id}/file")
def download_invoice_file(
    invoice_id: UUID, ctx: Annotated[RequestContext, Depends(get_context)]
) -> Response:
    """Download the stored original document (tenant-scoped)."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        invoice = repo.get_invoice_with_lines(conn, ctx.tenant_id, invoice_id)
    if invoice is None or not invoice.get("storage_path"):
        raise ApiError("NOT_FOUND", "Invoice file not found.", 404)
    stored_path = str(invoice["storage_path"])
    if stored_path == "sample:v1":
        from ap_invoice.services.trial_seed import sample_original

        if not ctx.is_trial:
            raise ApiError("NOT_FOUND", "Invoice file not found.", 404)
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            content = sample_original(conn, ctx.tenant_id, invoice_id, invoice["file_sha256"])
        if content is None:
            raise ApiError("NOT_FOUND", "Practice document unavailable.", 404)
        _record_download(ctx, invoice_id)
        return Response(
            content=content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="practice-invoice.pdf"',
                "Cache-Control": "private, no-store",
            },
        )
    if is_supabase_path(stored_path):
        return _download_from_bucket(stored_path, ctx, invoice_id)
    path = Path(stored_path)
    try:
        resolved = path.resolve()
        resolved.relative_to(Path(settings.storage_dir).resolve())
    except (ValueError, RuntimeError):
        # Stored path escapes the storage dir; treat as missing.
        raise ApiError("NOT_FOUND", "Invoice file not found.", 404) from None
    if not resolved.is_file():
        raise ApiError("NOT_FOUND", "Invoice file not found.", 404)
    _record_download(ctx, invoice_id)
    media_types = {
        ".pdf": "application/pdf",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".txt": "text/plain",
    }
    return FileResponse(
        resolved,
        media_type=media_types.get(resolved.suffix.lower(), "application/octet-stream"),
        filename=resolved.name,
    )


@router.get(
    "/{invoice_id}/preview",
    response_class=Response,
    responses={200: {"content": {"image/png": {}}}},
)
def preview_invoice_field(
    invoice_id: UUID,
    field: Annotated[str, Query(max_length=64)],
    ctx: Annotated[RequestContext, Depends(get_context)],
) -> Response:
    """Render only a stored evidence location, using the original download checks."""
    from ap_invoice.extraction.preview import render_preview

    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        detail = invoice_service.get_invoice_detail(conn, ctx.tenant_id, invoice_id)
    extraction = (detail or {}).get("extraction") or {}
    box = (extraction.get("field_bbox") or {}).get(field)
    if not box:
        raise ApiError("NOT_FOUND", "No source location for this field.", 404)
    original = download_invoice_file(invoice_id, ctx)
    try:
        content = (
            Path(original.path).read_bytes()
            if isinstance(original, FileResponse)
            else bytes(original.body)
        )
        png = render_preview(
            content, box, extraction.get("method") == "ocr", extraction.get("rotated_180", False)
        )
    except (ValueError, KeyError, IndexError, TypeError, RuntimeError, OSError, OverflowError):
        raise ApiError(
            "PREVIEW_UNAVAILABLE", "Use the original document to review this field.", 422
        ) from None
    return Response(
        content=png, media_type="image/png", headers={"Cache-Control": "private, no-store"}
    )


def _record_download(ctx: RequestContext, invoice_id: UUID) -> None:
    """Write one ``invoice_downloaded`` audit event (C-06).

    Only the invoice id and the actor: no file content, no filename
    (a filename can name a vendor). Called only after the file was
    confirmed servable, so a 404 writes no event. Never masks the
    download itself: if the audit write fails, the download still
    proceeds and the failure is logged.
    """
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            audit_log.write_audit(
                conn,
                ctx.tenant_id,
                ctx.user.id,
                "invoice_downloaded",
                "invoice",
                invoice_id,
                {"invoice_id": str(invoice_id)},
            )
    except Exception:  # noqa: BLE001 -- audit must never block the download
        logger.warning(
            "invoice download audit failed",
            extra={"event": "invoice_download_audit_failed"},
        )


def _download_from_bucket(stored_path: str, ctx: RequestContext, invoice_id: UUID) -> Response:
    """Fetch a bucket-backed original (tenant already checked by RLS).

    The bucket is private and never exposed via a public URL; the
    bytes come back through this endpoint only.
    """
    key = key_from_storage_path(stored_path)
    filename = key.rsplit("/", 1)[-1]
    try:
        content = SupabaseStorage.from_settings().download(key)
    except StorageError as exc:
        if exc.not_found:
            raise ApiError("NOT_FOUND", "Invoice file not found.", 404) from exc
        raise ApiError("STORAGE_UNAVAILABLE", "Invoice storage is unavailable.", 502) from exc
    _record_download(ctx, invoice_id)
    return Response(
        content=content,
        media_type=media_type_for(Path(filename).suffix),
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{invoice_id}/link-original")
def link_original(
    ctx: Annotated[RequestContext, Depends(CLERK_ROLES)],
    invoice_id: UUID,
    body: "LinkOriginalRequest",
) -> dict[str, object]:
    """Link a credit note to its original invoice (FR-07).

    The link is immutable once set; amount, vendor, currency and
    original-status validation runs in the service. Debit notes
    cannot be linked — they are deferred, not a document type.
    """
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            detail = invoice_service.link_credit_note(
                conn, ctx.tenant_id, ctx.user.id, invoice_id, body.original_invoice_id
            )
    except CreditNoteError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    if detail is None:
        raise ApiError("NOT_FOUND", "Invoice not found.", 404)
    return detail


@router.post("/{invoice_id}/dispute")
def dispute(
    ctx: Annotated[RequestContext, Depends(APPROVER_ROLES)],
    invoice_id: UUID,
) -> dict[str, object]:
    """Mark an invoice disputed (FR-08): posting and decisions block
    while the dispute stands."""
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            detail = invoice_service.dispute_invoice(conn, ctx.tenant_id, ctx.user.id, invoice_id)
    except InvoiceStatusError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    if detail is None:
        raise ApiError("NOT_FOUND", "Invoice not found.", 404)
    return detail


@router.post("/{invoice_id}/void")
def void(
    ctx: Annotated[RequestContext, Depends(APPROVER_ROLES)],
    invoice_id: UUID,
) -> dict[str, object]:
    """Void an invoice (FR-08): terminal, releases reserved
    quantities. A posted invoice cannot be voided here."""
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            detail = invoice_service.void_invoice(conn, ctx.tenant_id, ctx.user.id, invoice_id)
    except InvoiceStatusError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    if detail is None:
        raise ApiError("NOT_FOUND", "Invoice not found.", 404)
    return detail


@router.patch("/{invoice_id}/fields")
def patch_fields(
    ctx: Annotated[RequestContext, Depends(CLERK_ROLES)],
    invoice_id: UUID,
    body: PatchFieldsRequest,
) -> dict[str, object]:
    """Correct extracted fields; re-runs the match."""
    fields = body.model_dump(exclude_unset=True)
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            detail = invoice_service.patch_invoice_fields(
                conn, ctx.tenant_id, ctx.user.id, invoice_id, fields
            )
    except CorrectionError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    if detail is None:
        raise ApiError("NOT_FOUND", "Invoice not found.", 404)
    return detail


@router.post("/{invoice_id}/rematch")
def rematch(
    invoice_id: UUID, ctx: Annotated[RequestContext, Depends(CLERK_ROLES)]
) -> dict[str, object]:
    """Re-run the match on the stored fields.

    Terminal invoices (approved, rejected, posted) are refused with
    409 INVOICE_TERMINAL.
    """
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            detail = invoice_service.rematch_invoice(conn, ctx.tenant_id, ctx.user.id, invoice_id)
    except RematchError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    if detail is None:
        raise ApiError("NOT_FOUND", "Invoice not found.", 404)
    return detail


@router.post("/{invoice_id}/post")
def post_invoice(
    ctx: Annotated[RequestContext, Depends(APPROVER_ROLES)],
    invoice_id: UUID,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> dict[str, object]:
    """Post an approved invoice as a draft to the ERP adapter."""
    if not idempotency_key or not idempotency_key.strip():
        raise ApiError("VALIDATION_ERROR", "Idempotency-Key header is required.", 400)
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            posted = erp_posting.post_invoice(
                conn, ctx.tenant_id, ctx.user.id, invoice_id, idempotency_key
            )
    except erp_posting.PostingError as exc:
        if exc.adapter_error is not None:
            # The posting transaction has rolled back (its invoice
            # row lock is released); the failure still gets its
            # failed row + audit event on its own connection. Same
            # pattern as record_storage_upload_failure in the upload
            # route — recording inside the service would deadlock
            # on the row lock (see services/erp_posting.py).
            erp_posting.record_posting_failure(
                ctx.tenant_id, ctx.user.id, invoice_id, idempotency_key, exc.adapter_error
            )
        raise ApiError(exc.code, exc.message, exc.status) from exc
    logger.info(
        "invoice posted",
        extra={
            "event": "invoice_posted",
            "invoice_id": str(invoice_id),
            "status": str(posted.get("status")),
        },
    )
    return posted
