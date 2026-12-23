"""Extraction schema (contract §4).

Strict Pydantic models for structured invoice extraction. Extraction never
decides approval, amounts or permissions — it only reports what was read,
with per-field confidence and source coordinates (provenance). Money is
``Decimal`` only, constructed from strings.
"""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class ExtractedLine(BaseModel):
    """One invoice line item as extracted from the document."""

    line_no: int
    sku: str | None = None
    description: str | None = None
    qty: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal | None = None
    tax_rate: Decimal | None = None
    bbox: dict[str, float | int] | None = None  # {"page": n, "x0":..,"y0":..,"x1":..,"y1":..}


class InvoiceExtraction(BaseModel):
    """Structured extraction of one invoice document.

    ``field_confidence`` keys are header field names (``vendor_name``,
    ``invoice_number``, ``invoice_date``, ``po_number``, ``currency``,
    ``subtotal``, ``tax_total``, ``total``) and per-line keys of the form
    ``lines.<line_no>.<field>``. ``field_bbox`` uses the same keys.
    Confidence scale (contract §4): 0.99 exact pattern, 0.85 fallback
    pattern, 0.5 guessed, 0.0 missing.
    """

    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    po_number: str | None = None
    currency: str | None = None
    subtotal: Decimal | None = None
    tax_total: Decimal | None = None
    total: Decimal | None = None
    lines: list[ExtractedLine] = Field(default_factory=list)
    field_confidence: dict[str, float] = Field(default_factory=dict)
    field_bbox: dict[str, dict[str, float | int]] = Field(default_factory=dict)
    method: str  # "text_layer" | "ocr" | "manual"
    raw_text: str = ""
    rotated_180: bool = False
    # FR-33: True when the PO number was repaired from an OCR misread
    # ('P0-…' → 'PO-…'); po_number_raw is the verbatim printed value,
    # so verbatim vs repaired stays auditable in match evidence.
    po_number_repaired: bool = False
    po_number_raw: str | None = None
    # FR-06/FR-08: True when a second header Tax line at a different
    # rate/amount was seen (e.g. GST + WHT). Multi-tax is not modelled:
    # matching flags TAX_MISMATCH and the invoice goes to manual review.
    multi_tax: bool = False
