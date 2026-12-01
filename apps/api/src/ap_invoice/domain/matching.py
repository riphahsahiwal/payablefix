"""Deterministic four-leg match engine (pure domain).

Compares an extracted invoice against its purchase order, goods receipts,
contract prices, tax/total arithmetic and duplicate candidates, and emits
one finding per failed check with the canonical reason codes from
PRD §7 / contract §3.

No I/O, no clock, no LLM, no randomness. Money is ``Decimal`` throughout.
An invoice is auto-clearable only when the result has zero findings —
the service layer enforces that; this module only reports.

Credit notes (negative lines/totals) are matched on absolute values for
the per-line price/quantity checks; totals are recomputed with signed
arithmetic, so a credit note still needs its arithmetic to balance.
"""

from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel

ENGINE_VERSION = "0.5.0"
RULES_VERSION = "2026.11.25"

REASON_DUPLICATE = "DUPLICATE_INVOICE"
REASON_VENDOR_UNKNOWN = "VENDOR_UNKNOWN"
REASON_PO_NOT_FOUND = "PO_NOT_FOUND"
REASON_PO_CLOSED = "PO_CLOSED"
REASON_QTY_EXCEEDS_GRN = "QTY_EXCEEDS_GRN"
REASON_PRICE_ABOVE_PO = "PRICE_ABOVE_PO"
REASON_PRICE_ABOVE_CONTRACT = "PRICE_ABOVE_CONTRACT"
REASON_TAX_MISMATCH = "TAX_MISMATCH"
REASON_TOTAL_MISMATCH = "TOTAL_MISMATCH"
REASON_CURRENCY_MISMATCH = "CURRENCY_MISMATCH"
REASON_VENDOR_MISMATCH = "VENDOR_MISMATCH"
REASON_LOW_CONFIDENCE = "LOW_CONFIDENCE_FIELD"
# Service-emitted only (Phase 5, FR-07): a credit note whose arithmetic
# reconciles still never auto-clears — the service forces this finding
# so the invoice goes to the separate approver + admin chain.
# match_invoice itself never emits it.
REASON_CREDIT_NOTE_REVIEW = "CREDIT_NOTE_REVIEW"

SEVERITY: dict[str, str] = {
    REASON_DUPLICATE: "high",
    REASON_TOTAL_MISMATCH: "high",
    REASON_TAX_MISMATCH: "high",
    REASON_PRICE_ABOVE_CONTRACT: "high",
    REASON_QTY_EXCEEDS_GRN: "high",
    REASON_PRICE_ABOVE_PO: "medium",
    REASON_PO_NOT_FOUND: "medium",
    REASON_VENDOR_UNKNOWN: "medium",
    REASON_CURRENCY_MISMATCH: "medium",
    REASON_VENDOR_MISMATCH: "medium",
    REASON_CREDIT_NOTE_REVIEW: "medium",
    REASON_PO_CLOSED: "medium",
    REASON_LOW_CONFIDENCE: "low",
}

FOUR_DP = Decimal("0.0001")


class InvoiceLineInput(BaseModel):
    """One extracted invoice line (amounts may be None if unextracted)."""

    line_no: int
    sku: str | None = None
    description: str | None = None
    qty: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal | None = None
    tax_rate: Decimal | None = None


class InvoiceInput(BaseModel):
    """Extracted invoice as the match engine sees it."""

    vendor_id: UUID | None = None
    invoice_number: str
    invoice_date: date | None = None
    currency: str | None = None
    subtotal: Decimal | None = None
    tax_total: Decimal | None = None
    total: Decimal | None = None
    lines: list[InvoiceLineInput] = []
    field_confidence: dict[str, float] = {}
    # FR-06/FR-08: a second header Tax line (e.g. GST + WHT) seen at
    # extraction. Multi-tax is not modelled: the invoice must go to
    # manual review, never auto-clear.
    multi_tax: bool = False
    # FR-33: True when the PO number was repaired from an OCR misread
    # ('P0-…' → 'PO-…') at extraction. Carried through to the result
    # so match evidence shows verbatim vs repaired auditable.
    po_number_repaired: bool = False


class POLineInput(BaseModel):
    """One purchase-order line."""

    id: UUID | None = None
    line_no: int
    sku: str | None = None
    qty: Decimal
    unit_price: Decimal
    tax_rate: Decimal | None = None


class POInput(BaseModel):
    """Purchase order the invoice claims to fulfil."""

    id: UUID
    po_number: str
    vendor_id: UUID
    currency: str
    status: str
    lines: list[POLineInput] = []


class GRNLineInput(BaseModel):
    """One received quantity against a PO line."""

    po_line_id: UUID | None = None
    po_line_no: int | None = None
    qty_received: Decimal


class GRNInput(BaseModel):
    """One goods receipt against a PO."""

    po_id: UUID
    lines: list[GRNLineInput] = []


class ContractPriceInput(BaseModel):
    """Agreed unit price for a SKU, with its validity window."""

    sku: str
    agreed_unit_price: Decimal
    valid_from: date | None = None
    valid_to: date | None = None
    clause_ref: str | None = None
    contract_no: str = ""


class Tolerances(BaseModel):
    """Matching tolerances (defaults: PRD §6 US-2)."""

    price_tolerance_pct: Decimal = Decimal(0)
    qty_tolerance_pct: Decimal = Decimal("0.02")
    amount_tolerance: Decimal = Decimal("0.01")
    confidence_threshold: float = 0.70


class Finding(BaseModel):
    """One failed check, with evidence for the human reviewer."""

    reason_code: str
    severity: str
    variance_amount: Decimal | None = None
    evidence: dict[str, object] = {}


class MatchResult(BaseModel):
    """Outcome of a full four-leg match."""

    outcome: str  # "clear" | "exception"
    findings: list[Finding] = []
    engine_version: str = ENGINE_VERSION
    rules_version: str = RULES_VERSION
    # FR-33: True when the PO number that matched was repaired from an
    # OCR misread at extraction (verbatim value in the evidence).
    po_number_repaired: bool = False


def _finding(reason: str, evidence: dict[str, object], variance: Decimal | None = None) -> Finding:
    return Finding(
        reason_code=reason,
        severity=SEVERITY[reason],
        variance_amount=variance,
        evidence=evidence,
    )


def _within(value: Decimal, limit: Decimal, tolerance_pct: Decimal) -> bool:
    """True when ``value`` does not exceed ``limit`` plus tolerance."""
    return value <= limit * (Decimal(1) + tolerance_pct)


def _contract_for(
    prices: list[ContractPriceInput], sku: str | None, on_date: date | None
) -> ContractPriceInput | None:
    """Latest contract price for a SKU valid on ``on_date`` (None = unbounded)."""
    if sku is None:
        return None
    valid = [
        p
        for p in prices
        if p.sku == sku
        and (p.valid_from is None or on_date is None or p.valid_from <= on_date)
        and (p.valid_to is None or on_date is None or on_date <= p.valid_to)
    ]
    if not valid:
        return None
    valid.sort(key=lambda p: (p.valid_from is not None, p.valid_from or date.min))
    return valid[-1]


def match_invoice(
    invoice: InvoiceInput,
    po: POInput | None,
    grns: list[GRNInput],
    contract_prices: list[ContractPriceInput],
    duplicate_candidates: list[dict[str, object]],
    tolerances: Tolerances,
    prior_invoiced: dict[str, Decimal] | None = None,
) -> MatchResult:
    """Run the four-leg match. Returns findings; empty means clear.

    ``prior_invoiced`` maps PO line id → quantity already invoiced
    against that line by other invoices of the same tenant (the
    service layer supplies it; the eval harness leaves it empty).
    The GRN check is cumulative: this invoice's quantity plus the
    prior invoiced quantity must not exceed what was received, so
    several invoices cannot together overbill the same PO line.
    Within one invoice the quantity is likewise aggregated per PO
    line first: the same SKU repeated on several lines (a split or
    duplicated line) is checked on its summed quantity, not line by
    line — otherwise 60 + 60 against 100 received cleared, because
    each line alone was within receipts (A3, 2026-12-01).
    Prior invoices in any non-terminal state count (matched, approved,
    posted, and open exceptions — the conservative choice: an open
    exception may yet be approved, so its quantity is reserved until
    it is rejected, after which a re-match releases it). Rejected and
    failed invoices do not consume quantity.
    """
    findings: list[Finding] = []
    prior = prior_invoiced or {}

    if duplicate_candidates:
        findings.append(
            _finding(
                REASON_DUPLICATE,
                {"candidates": duplicate_candidates},
            )
        )

    if invoice.vendor_id is None:
        findings.append(_finding(REASON_VENDOR_UNKNOWN, {"invoice_number": invoice.invoice_number}))

    if po is None:
        findings.append(
            _finding(
                REASON_PO_NOT_FOUND,
                {"invoice_number": invoice.invoice_number},
            )
        )
    else:
        if po.status == "closed":
            findings.append(
                _finding(
                    REASON_PO_CLOSED,
                    {"po_number": po.po_number, "status": po.status},
                )
            )
        # FR-32: vendor consistency — the PO must belong to the invoice's
        # vendor. A wrong-PO clear used to need no vendor agreement at all.
        if invoice.vendor_id is not None and po.vendor_id != invoice.vendor_id:
            findings.append(
                _finding(
                    REASON_VENDOR_MISMATCH,
                    {
                        "invoice_vendor_id": str(invoice.vendor_id),
                        "po_vendor_id": str(po.vendor_id),
                        "po_number": po.po_number,
                    },
                )
            )
    # FR-06 (PKR-only pilot): the platform authorizes amounts in PKR only
    # and performs no currency conversion. A non-PKR invoice is a
    # CURRENCY_MISMATCH even when the PO is in the same foreign currency
    # (the old check only compared invoice vs PO, so a USD invoice
    # against a USD PO used to clear). A missing currency stays a
    # LOW_CONFIDENCE finding, not a currency finding.
    # FR-14: INV-2026-207 (USD 342,694.42, seeded synthetic) is the
    # standing guard-test artifact for this rule — it stays open and
    # undecided under the policy, never approved, rejected, posted or
    # deleted. It is synthetic seed data, not a real invoice.
    if invoice.currency is not None and (
        invoice.currency != "PKR" or (po is not None and invoice.currency != po.currency)
    ):
        findings.append(
            _finding(
                REASON_CURRENCY_MISMATCH,
                {
                    "invoice_currency": invoice.currency,
                    "po_currency": po.currency if po is not None else None,
                    "po_number": po.po_number if po is not None else None,
                    "supported_currency": "PKR",
                },
            )
        )

    # Received quantity per PO line, summed across all GRNs for this PO.
    received: dict[str, Decimal] = {}
    for grn in grns:
        for grn_line in grn.lines:
            key = str(grn_line.po_line_id) if grn_line.po_line_id else f"no:{grn_line.po_line_no}"
            received[key] = received.get(key, Decimal(0)) + grn_line.qty_received

    po_lines_by_sku: dict[str, POLineInput] = {}
    po_lines_by_no: dict[int, POLineInput] = {}
    if po is not None:
        for pl in po.lines:
            if pl.sku is not None:
                po_lines_by_sku.setdefault(pl.sku, pl)
            po_lines_by_no.setdefault(pl.line_no, pl)

    # A3: aggregate this invoice's own quantity per PO line, using the
    # same PO-line resolution as _check_line (SKU first, then line_no).
    # A repeated SKU's lines share one PO line, so their quantities
    # must be summed before the GRN check; the finding is emitted once
    # per PO line (on its first invoice line) with the contributing
    # line numbers in the evidence.
    invoice_qty_by_po_line: dict[str, Decimal] = {}
    invoice_lines_by_po_line: dict[str, list[int]] = {}
    for line in invoice.lines:
        po_line = _resolve_po_line(line, po_lines_by_sku, po_lines_by_no)
        if po_line is None or line.qty is None:
            continue
        key = str(po_line.id) if po_line.id is not None else f"no:{po_line.line_no}"
        invoice_qty_by_po_line[key] = invoice_qty_by_po_line.get(key, Decimal(0)) + abs(line.qty)
        invoice_lines_by_po_line.setdefault(key, []).append(line.line_no)
    grn_checked: set[str] = set()

    for line in invoice.lines:
        _check_line(
            line,
            invoice,
            po,
            po_lines_by_sku,
            po_lines_by_no,
            received,
            prior,
            contract_prices,
            tolerances,
            findings,
            invoice_qty_by_po_line,
            invoice_lines_by_po_line,
            grn_checked,
        )

    _check_totals(invoice, po, po_lines_by_sku, tolerances, findings)
    _check_confidence(invoice, tolerances, findings)
    _check_multi_tax(invoice, findings)

    # Empty-line guard (2026-11-15, found live via OCR): an invoice with
    # NO parsed line items must never match "clear". Without lines, no
    # qty/price check runs and the header totals can be internally
    # consistent while nothing was verified — exactly the uncertain
    # extraction that must force human review, never auto-approval.
    if not invoice.lines:
        findings.append(
            _finding(
                REASON_LOW_CONFIDENCE,
                {
                    "field": "lines",
                    "detail": "no line items extracted",
                },
            )
        )

    outcome = "clear" if not findings else "exception"
    return MatchResult(
        outcome=outcome,
        findings=findings,
        po_number_repaired=invoice.po_number_repaired,
    )


def _check_multi_tax(invoice: InvoiceInput, findings: list[Finding]) -> None:
    """FR-06/FR-08: multi-tax invoices go to manual review.

    Multi-tax is not modelled: either the header carried a second Tax
    line (``multi_tax``, set at extraction) or the lines carry more than
    one distinct tax rate. One TAX_MISMATCH finding either way — the
    invoice must never auto-clear on a tax model the engine does not
    understand. A single rate (including no rate at all) is unaffected.
    """
    rates = {str(line.tax_rate) for line in invoice.lines if line.tax_rate is not None}
    if invoice.multi_tax or len(rates) > 1:
        findings.append(
            _finding(
                REASON_TAX_MISMATCH,
                {
                    "detail": (
                        "multiple tax rates on one invoice — multi-tax"
                        " is not modelled; manual review"
                    ),
                    "tax_rates": sorted(rates),
                },
            )
        )


def _resolve_po_line(
    line: InvoiceLineInput,
    by_sku: dict[str, POLineInput],
    by_no: dict[int, POLineInput],
) -> POLineInput | None:
    """Resolve an invoice line to its PO line (SKU first, then line_no)."""
    po_line = None
    if line.sku is not None:
        po_line = by_sku.get(line.sku)
    if po_line is None:
        po_line = by_no.get(line.line_no)
    return po_line


def _check_line(
    line: InvoiceLineInput,
    invoice: InvoiceInput,
    po: POInput | None,
    by_sku: dict[str, POLineInput],
    by_no: dict[int, POLineInput],
    received: dict[str, Decimal],
    prior_invoiced: dict[str, Decimal],
    contract_prices: list[ContractPriceInput],
    tolerances: Tolerances,
    findings: list[Finding],
    invoice_qty_by_po_line: dict[str, Decimal] | None = None,
    invoice_lines_by_po_line: dict[str, list[int]] | None = None,
    grn_checked: set[str] | None = None,
) -> None:
    """Price/quantity checks for one invoice line (absolute values)."""
    po_line = _resolve_po_line(line, by_sku, by_no)

    if line.qty is not None and po_line is not None and po_line.id is not None:
        qty_received = received.get(str(po_line.id), Decimal(0))
        # Cumulative check: prior invoiced + THIS invoice's total for
        # the PO line (summed across repeated lines) must not exceed
        # receipts. One finding per PO line, on its first invoice line.
        key = str(po_line.id)
        prior_qty = prior_invoiced.get(key, Decimal(0))
        invoice_qty = (
            invoice_qty_by_po_line.get(key, abs(line.qty))
            if invoice_qty_by_po_line is not None
            else abs(line.qty)
        )
        cumulative_qty = prior_qty + invoice_qty
        if grn_checked is not None and key in grn_checked:
            pass
        elif not _within(cumulative_qty, qty_received, tolerances.qty_tolerance_pct):
            if grn_checked is not None:
                grn_checked.add(key)
            findings.append(
                _finding(
                    REASON_QTY_EXCEEDS_GRN,
                    {
                        "invoice_line": line.line_no,
                        "invoice_lines": (
                            invoice_lines_by_po_line.get(key, [line.line_no])
                            if invoice_lines_by_po_line is not None
                            else [line.line_no]
                        ),
                        "sku": line.sku,
                        "invoice_qty": str(invoice_qty),
                        "qty_received": str(qty_received),
                        "prior_invoiced_qty": str(prior_qty),
                        "cumulative_qty": str(cumulative_qty),
                        "po_number": po.po_number if po else None,
                    },
                    variance=cumulative_qty - qty_received,
                )
            )

    if (
        line.unit_price is not None
        and po_line is not None
        and not _within(abs(line.unit_price), po_line.unit_price, tolerances.price_tolerance_pct)
    ):
        variance = (abs(line.unit_price) - po_line.unit_price) * abs(line.qty or Decimal(0))
        findings.append(
            _finding(
                REASON_PRICE_ABOVE_PO,
                {
                    "invoice_line": line.line_no,
                    "sku": line.sku,
                    "invoice_unit_price": str(line.unit_price),
                    "po_unit_price": str(po_line.unit_price),
                    "po_number": po.po_number if po else None,
                },
                variance=variance,
            )
        )

    if line.unit_price is not None:
        contract = _contract_for(contract_prices, line.sku, invoice.invoice_date)
        if contract is not None and not _within(
            abs(line.unit_price),
            contract.agreed_unit_price,
            tolerances.price_tolerance_pct,
        ):
            pct = (
                (abs(line.unit_price) - contract.agreed_unit_price)
                / contract.agreed_unit_price
                * Decimal(100)
                if contract.agreed_unit_price != 0
                else Decimal(0)
            )
            variance = (abs(line.unit_price) - contract.agreed_unit_price) * abs(
                line.qty or Decimal(0)
            )
            findings.append(
                _finding(
                    REASON_PRICE_ABOVE_CONTRACT,
                    {
                        "invoice_line": line.line_no,
                        "sku": line.sku,
                        "invoice_unit_price": str(line.unit_price),
                        "contract_price": str(contract.agreed_unit_price),
                        "contract_ref": contract.clause_ref,
                        "contract_no": contract.contract_no,
                        "valid_from": (
                            contract.valid_from.isoformat() if contract.valid_from else None
                        ),
                        "valid_to": (contract.valid_to.isoformat() if contract.valid_to else None),
                        "variance_pct": str(pct.quantize(FOUR_DP)),
                    },
                    variance=variance,
                )
            )


def _check_totals(
    invoice: InvoiceInput,
    po: POInput | None,
    by_sku: dict[str, POLineInput],
    tolerances: Tolerances,
    findings: list[Finding],
) -> None:
    """Recompute line amounts, subtotal, tax and total from Decimal inputs."""
    tol = tolerances.amount_tolerance
    line_amounts: list[Decimal] = []
    tax_recomputed = Decimal(0)
    tax_known = False

    for line in invoice.lines:
        if line.qty is not None and line.unit_price is not None:
            expected = (line.qty * line.unit_price).quantize(FOUR_DP)
            line_amounts.append(expected)
            if line.amount is not None and abs(line.amount - expected) > tol:
                findings.append(
                    _finding(
                        REASON_TOTAL_MISMATCH,
                        {
                            "invoice_line": line.line_no,
                            "expected_amount": str(expected),
                            "invoice_amount": str(line.amount),
                        },
                        variance=line.amount - expected,
                    )
                )
            rate = line.tax_rate
            if rate is None and line.sku is not None and line.sku in by_sku:
                rate = by_sku[line.sku].tax_rate
            if rate is not None:
                tax_known = True
                tax_recomputed += (expected * rate).quantize(FOUR_DP)

    if line_amounts and invoice.subtotal is not None:
        expected_subtotal = sum(line_amounts, Decimal(0)).quantize(FOUR_DP)
        if abs(invoice.subtotal - expected_subtotal) > tol:
            findings.append(
                _finding(
                    REASON_TOTAL_MISMATCH,
                    {
                        "expected_subtotal": str(expected_subtotal),
                        "invoice_subtotal": str(invoice.subtotal),
                    },
                    variance=invoice.subtotal - expected_subtotal,
                )
            )

    if (
        tax_known
        and invoice.tax_total is not None
        and abs(invoice.tax_total - tax_recomputed) > tol
    ):
        findings.append(
            _finding(
                REASON_TAX_MISMATCH,
                {
                    "expected_tax": str(tax_recomputed),
                    "invoice_tax": str(invoice.tax_total),
                },
                variance=invoice.tax_total - tax_recomputed,
            )
        )

    if invoice.subtotal is not None and invoice.tax_total is not None and invoice.total is not None:
        expected_total = (invoice.subtotal + invoice.tax_total).quantize(FOUR_DP)
        if abs(invoice.total - expected_total) > tol:
            findings.append(
                _finding(
                    REASON_TOTAL_MISMATCH,
                    {
                        "expected_total": str(expected_total),
                        "invoice_total": str(invoice.total),
                    },
                    variance=invoice.total - expected_total,
                )
            )


def _check_confidence(
    invoice: InvoiceInput, tolerances: Tolerances, findings: list[Finding]
) -> None:
    """Any required field below the confidence threshold forces review."""
    required: dict[str, object | None] = {
        "invoice_number": invoice.invoice_number,
        "invoice_date": invoice.invoice_date,
        "currency": invoice.currency,
        "subtotal": invoice.subtotal,
        "tax_total": invoice.tax_total,
        "total": invoice.total,
    }
    for field, value in required.items():
        conf = invoice.field_confidence.get(field, 1.0 if value is not None else 0.0)
        if value is None or conf < tolerances.confidence_threshold:
            findings.append(
                _finding(
                    REASON_LOW_CONFIDENCE,
                    {"field": field, "confidence": conf},
                )
            )
    for line in invoice.lines:
        for field, value in (
            ("qty", line.qty),
            ("unit_price", line.unit_price),
            ("amount", line.amount),
        ):
            if value is None:
                findings.append(
                    _finding(
                        REASON_LOW_CONFIDENCE,
                        {
                            "field": f"lines.{line.line_no}.{field}",
                            "confidence": 0.0,
                        },
                    )
                )
