"""Shared line parser for invoice text (PDF text layer and .txt files).

The parser is deliberately deterministic: regex patterns over ``Label: value``
lines plus a table parser for the line-items section. It never guesses
amounts — a field it cannot find is ``None`` with confidence 0.0, and the
caller decides whether the document is invoice-like at all.

Confidence scale (contract §4): 0.99 exact pattern, 0.85 fallback pattern,
0.5 guessed, 0.0 missing.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from ap_invoice.domain.money import to_money
from ap_invoice.extraction.schemas import ExtractedLine, InvoiceExtraction

EXACT = 0.99
FALLBACK = 0.85
GUESSED = 0.5
MISSING = 0.0

# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------

_VENDOR_LABEL = re.compile(r"^Vendor\s*:\s*(.+?)\s*$", re.IGNORECASE)
_VENDOR_ALT = re.compile(r"^(?:Supplier|From|Seller)\s*:\s*(.+?)\s*$", re.IGNORECASE)
_INVOICE_NO = re.compile(
    r"Invoice\s*(?:No\.?|Number|#)\s*[:#]?\s*([A-Za-z0-9][A-Za-z0-9\-/]{2,})",
    re.IGNORECASE,
)
_INVOICE_NO_ALT = re.compile(
    r"\bInv(?:oice)?\s*#?\s*([A-Za-z0-9][A-Za-z0-9\-/]{3,})", re.IGNORECASE
)
_PO_NO = re.compile(
    r"\bP\.?\s*O\.?\s*(?:No\.?|Number|#)?\s*[:#]?\s*([A-Za-z0-9][A-Za-z0-9\-/]{2,})",
    re.IGNORECASE,
)
# OCR misread of the PO prefix: the letter "O" read as the digit "0".
# Evidence (RW RapidOCR eval 2026-11-22, frozen_test_rw-v1, seed 43):
# all 15 po_number misses are exactly this one single-character
# confusion — extracted 'P0-2026-XXXX' vs expected 'PO-2026-XXXX'
# (tp 83, fp 15, fn 15, F1 0.8469); 10 are the ocr-errors variant
# (the generator renders 'P0-' to simulate the confusion) and 5 are
# genuine RapidOCR misreads (scan-013/017/019/020, scan-poor-025).
# Scope is deliberately narrow, and the repair lives ONLY in the OCR
# extraction path (``method == "ocr"``), never for text-layer or
# user-typed values:
# - only a leading 'P0-' (uppercase, exact) followed by the system's
#   PO-number shape, year + 4-digit sequence ('P0-YYYY-NNNN');
# - short forms ('P0-1') and off-shape values are left verbatim —
#   there is no evidence for them and a genuine external PO could
#   plausibly start 'P0-';
# - no genuine 'P0-' PO exists in this system: seed and generated
#   POs are all 'PO-…' ('PO-1', 'PO-2026-NNNN'), so the repair
#   cannot rewrite a real PO number issued here.
# The repaired value is reported at FALLBACK confidence (0.85), not
# EXACT: it was repaired, not read verbatim. The exact PO lookup in
# matching stays exact — this repair happens before lookup, at
# extraction — so a misread that escapes the guard still fails safe
# to PO_NOT_FOUND (see test_build_match_inputs_p0_po_number_…).
_PO_OCR_MISREAD = re.compile(r"^P0-(\d{4}-\d{4})$")


def _repair_ocr_po_number(value: str) -> str | None:
    """Repair 'P0-YYYY-NNNN' → 'PO-YYYY-NNNN'; None if not that shape."""
    match = _PO_OCR_MISREAD.match(value)
    if match is None:
        return None
    return f"PO-{match.group(1)}"


_DATE_ISO = re.compile(r"(\d{4}-\d{2}-\d{2})")
_DATE_DMY = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
_DATE_LABEL = re.compile(r"^(?:Invoice\s*|Issue\s*)?Date\s*:", re.IGNORECASE)
_OTHER_DATE = re.compile(
    r"\b(?:due|delivery|dispatch|payment|order|expiry|shipping|service|receipt)\s*(?:date)?\b",
    re.IGNORECASE,
)
_CURRENCY_LABEL = re.compile(r"Currency\s*:\s*([A-Za-z]{3})\b", re.IGNORECASE)
_CURRENCY_ANY = re.compile(r"\b(PKR|USD|EUR|GBP|AED|INR)\b")
# Never accept a numeric prefix of a damaged total. Commas group three digits.
_NUMBER = r"(-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,4})?)"
_AMOUNT = _NUMBER + r"\s*$"
_SUBTOTAL = re.compile(r"^Sub\s*total\s*:\s*" + _AMOUNT, re.IGNORECASE)
# OCR-tolerant label variants: lowercase L read as digit 1 ("Tota1").
# Used only when the strict label finds nothing; see the GUESSED
# confidence rule in the amount sections below.
_SUBTOTAL_FUZZY = re.compile(r"^Subtota[l1]\s*:\s*" + _AMOUNT, re.IGNORECASE)
_TAX = re.compile(r"^Tax(?:\s*\(\s*(\d+(?:\.\d+)?)\s*%\s*\))?\s*:\s*" + _AMOUNT, re.IGNORECASE)
# Prefill common tax labels for review. Keep the score conservative
# because a GST line may be only one component of the total tax.
_TAX_ALIAS = re.compile(
    r"^(?:(?:GST|Sales\s+Tax)\s*\(\s*(\d+(?:\.\d+)?)\s*%\s*\)"
    r"|Tax\s*@\s*(\d+(?:\.\d+)?)\s*%)\s*:\s*" + _AMOUNT,
    re.IGNORECASE,
)
_TOTAL = re.compile(r"^(?:Grand\s+)?Total\s*:\s*" + _AMOUNT, re.IGNORECASE)
_ALTERNATE_LABEL = r"^(?:(?:Grand|Invoice)\s*)?Total(?:\s*Amount)?\s*:\s*"
_TOTAL_ALIAS = re.compile(_ALTERNATE_LABEL + r"(?:PKR\s*)?" + _AMOUNT, re.IGNORECASE)
_TOTAL_PKR = re.compile(_ALTERNATE_LABEL + _NUMBER + r"\s*PKR$", re.IGNORECASE)
_TOTAL_FUZZY = re.compile(r"^(?:Grand\s+)?Tota[l1]\s*:\s*" + _AMOUNT, re.IGNORECASE)
_TABLE_HEADER = re.compile(r"SKU(?![A-Za-z])", re.IGNORECASE)
# Fallback header signature: the column labels themselves. OCR may
# misread the header's "SKU |" as "SKUI" (the pipe becomes an "I" and
# the space is lost), so the SKU token never matches — but the rest
# of the header line still carries the column names, and that is
# enough to recognise the table.
_TABLE_HEADER_COLUMNS = re.compile(r"Description.*\bQty\b.*Unit\s*Price", re.IGNORECASE)
_TABLE_END = re.compile(
    r"^(Subtotal|Tax|GST|Sales\s+Tax|Total|Grand\s+Total|Amount\s+Due|Balance)\b", re.IGNORECASE
)
_LINE_WS = re.compile(
    r"^(-?\S+)\s+(.+?)\s+(-?[\d,]+(?:\.\d+)?)\s+(-?[\d,]+\.\d{2})\s+(-?[\d,]+\.\d{2})"
    r"(?:\s+(\d+(?:\.\d+)?)\s*%?)?\s*$"
)
_COMPANY_SUFFIX = re.compile(
    r"\b(Ltd|Limited|Pvt|Private|Inc|LLC|Co\.?|Corporation|Company)\b",
    re.IGNORECASE,
)

# Fields that must be present for a document to count as an invoice at all.
_CORE_FIELDS = ("invoice_number", "vendor_name", "total")


def _num(text: str) -> Decimal | None:
    """Parse a money/quantity token into Decimal; None if unparseable."""
    try:
        return Decimal(text.replace(",", "").strip())
    except InvalidOperation:
        return None


def _money(text: str) -> Decimal | None:
    """Parse a money token into a 4dp Decimal; None if unparseable."""
    value = _num(text)
    if value is None:
        return None
    return to_money(value)


def _parse_date(text: str) -> date | None:
    match = _DATE_ISO.search(text)
    if match:
        try:
            return date.fromisoformat(match.group(1))
        except ValueError:
            return None
    match = _DATE_DMY.search(text)
    if match:
        try:
            return datetime.strptime(match.group(0), "%d/%m/%Y").date()
        except ValueError:
            return None
    return None


def _find_bbox(
    words: list[dict[str, Any]], value: str, page_no: int
) -> dict[str, float | int] | None:
    """Find the bounding box of ``value`` among pdfplumber/PyMuPDF words.

    Words are dicts with ``text``/``x0``/``y0``/``x1``/``y1`` keys (y0 is
    the top edge in both libraries). Matching is token-wise and tolerant
    of commas and case, so ``1,250,000.00`` matches the rendered tokens.
    Returns None when the value cannot be located.
    """
    if not words or not value:
        return None
    tokens = [t.replace(",", "") for t in value.split()]
    if not tokens:
        return None
    norm = [w["text"].replace(",", "").lower() for w in words]
    for i in range(len(words) - len(tokens) + 1):
        if all(norm[i + j] == tokens[j].lower() for j in range(len(tokens))):
            span = words[i : i + len(tokens)]
            return {
                "page": page_no,
                "x0": round(min(w["x0"] for w in span), 2),
                "y0": round(min(w["y0"] for w in span), 2),
                "x1": round(max(w["x1"] for w in span), 2),
                "y1": round(max(w["y1"] for w in span), 2),
            }
    return None


def _parse_line_row(text: str, line_no: int) -> ExtractedLine | None:
    """Parse one line-item row (pipe-delimited or whitespace columns)."""
    parts = [p.strip() for p in text.split("|")]
    if len(parts) == 5 and parts[4].rstrip().endswith("%"):
        # OCR variant: the separator between SKU and description was
        # lost, so the first cell holds both ("PAP-A4 PaperA4ream
        # |166|950.00|157700.00|18%") and the last cell is the tax rate,
        # not an amount. Split the first cell on whitespace: first
        # token is the SKU, the rest is the description. If the first
        # cell is a single token the amount is genuinely missing — fall
        # through to the standard branch, which rejects the row.
        head = parts[0].split(None, 1)
        if len(head) == 2:
            sku, description = head[0], head[1]
            qty = _num(parts[1])
            unit_price = _money(parts[2])
            amount = _money(parts[3])
            tax_rate = None
            rate = _num(parts[4].rstrip("%"))
            if rate is not None:
                tax_rate = (rate / Decimal(100)).quantize(Decimal("0.0001"))
            if qty is None or unit_price is None or amount is None or not sku:
                return None
            return ExtractedLine(
                line_no=line_no,
                sku=sku,
                description=description or None,
                qty=qty,
                unit_price=unit_price,
                amount=amount,
                tax_rate=tax_rate,
            )
    if len(parts) == 4:
        # OCR dropped the pipe between amount and tax rate, so the last
        # cell holds both ("93038.40 18%" — ocr-errors-056 row 2). The
        # first cell still holds SKU + description merged. A 4-part row
        # without a trailing rate stays unparsed (current behaviour).
        tail = parts[3].split()
        if len(tail) == 2 and tail[1].endswith("%"):
            head = parts[0].split(None, 1)
            if len(head) == 2:
                sku, description = head
                qty = _num(parts[1])
                unit_price = _money(parts[2])
                amount = _money(tail[0])
                tax_rate = None
                rate = _num(tail[1].rstrip("%"))
                if rate is not None:
                    tax_rate = (rate / Decimal(100)).quantize(Decimal("0.0001"))
                if qty is None or unit_price is None or amount is None or not sku:
                    return None
                return ExtractedLine(
                    line_no=line_no,
                    sku=sku,
                    description=description or None,
                    qty=qty,
                    unit_price=unit_price,
                    amount=amount,
                    tax_rate=tax_rate,
                )
    if len(parts) >= 5:
        sku, description = parts[0], parts[1]
        qty = _num(parts[2])
        unit_price = _money(parts[3])
        amount = _money(parts[4])
        tax_rate = None
        if len(parts) >= 6 and parts[5]:
            rate = _num(parts[5].rstrip("%"))
            if rate is not None:
                tax_rate = (rate / Decimal(100)).quantize(Decimal("0.0001"))
        if qty is None or unit_price is None or amount is None or not sku:
            return None
        return ExtractedLine(
            line_no=line_no,
            sku=sku,
            description=description or None,
            qty=qty,
            unit_price=unit_price,
            amount=amount,
            tax_rate=tax_rate,
        )
    match = _LINE_WS.match(text)
    if not match:
        return None
    qty = _num(match.group(3))
    unit_price = _money(match.group(4))
    amount = _money(match.group(5))
    if qty is None or unit_price is None or amount is None:
        return None
    tax_rate = None
    if match.group(6):
        rate = _num(match.group(6))
        if rate is not None:
            tax_rate = (rate / Decimal(100)).quantize(Decimal("0.0001"))
    return ExtractedLine(
        line_no=line_no,
        sku=match.group(1),
        description=match.group(2).strip() or None,
        qty=qty,
        unit_price=unit_price,
        amount=amount,
        tax_rate=tax_rate,
    )


def parse_invoice_text(
    pages: list[str],
    words_by_page: list[list[dict[str, Any]]] | None = None,
    method: str = "text_layer",
) -> InvoiceExtraction:
    """Parse invoice text (one string per page) into an InvoiceExtraction.

    ``words_by_page`` optionally supplies word coordinates per page for
    ``field_bbox``; entries are dicts with ``text``/``x0``/``y0``/``x1``/``y1``.
    """
    raw_text = "\n".join(pages)
    lines = [ln.strip() for page in pages for ln in page.splitlines()]
    extraction = InvoiceExtraction(method=method, raw_text=raw_text)
    confidence: dict[str, float] = {}
    bbox: dict[str, dict[str, float | int]] = {}

    def set_field(name: str, value: object, conf: float, bbox_text: str | None = None) -> None:
        setattr(extraction, name, value)
        confidence[name] = conf
        lookup = bbox_text if bbox_text is not None else value
        if words_by_page and isinstance(lookup, str):
            for page_no, words in enumerate(words_by_page):
                found = _find_bbox(words, lookup, page_no)
                if found is not None:
                    bbox[name] = found
                    break

    # --- Header fields -----------------------------------------------------
    vendor_found = False
    for line in lines:
        match = _VENDOR_LABEL.match(line)
        if match:
            set_field("vendor_name", match.group(1), EXACT)
            vendor_found = True
            break
    if not vendor_found:
        for line in lines:
            match = _VENDOR_ALT.match(line)
            if match:
                set_field("vendor_name", match.group(1), FALLBACK)
                vendor_found = True
                break
    if not vendor_found:
        for line in lines:
            if line and _COMPANY_SUFFIX.search(line):
                set_field("vendor_name", line, GUESSED)
                vendor_found = True
                break
    if not vendor_found:
        confidence["vendor_name"] = MISSING

    for line in lines:
        match = _INVOICE_NO.search(line)
        if match:
            set_field("invoice_number", match.group(1), EXACT)
            break
    else:
        for line in lines:
            match = _INVOICE_NO_ALT.search(line)
            # The fallback must yield a number-like token: bare prose such
            # as "no invoice here" must not produce invoice_number="here".
            if match and any(ch.isdigit() for ch in match.group(1)):
                set_field("invoice_number", match.group(1), FALLBACK)
                break
        else:
            confidence["invoice_number"] = MISSING

    for line in lines:
        match = _PO_NO.search(line)
        if match:
            raw_po = match.group(1)
            repaired = _repair_ocr_po_number(raw_po) if method == "ocr" else None
            if repaired is not None:
                # bbox_text=raw_po: the printed token is the misread
                # form, so the bbox lookup must use it, not the repair.
                # FR-33: record the repair + verbatim value explicitly —
                # confidence alone (0.85) is not auditable evidence.
                set_field("po_number", repaired, FALLBACK, bbox_text=raw_po)
                extraction.po_number_repaired = True
                extraction.po_number_raw = raw_po
            else:
                set_field("po_number", raw_po, EXACT)
            break
    else:
        confidence["po_number"] = MISSING

    for line in lines:
        if _DATE_LABEL.match(line):
            parsed = _parse_date(line)
            if parsed is not None:
                match = _DATE_ISO.search(line) or _DATE_DMY.search(line)
                set_field(
                    "invoice_date",
                    parsed,
                    EXACT,
                    bbox_text=match.group(0) if match else None,
                )
                break
    else:
        for line in lines:
            if _OTHER_DATE.search(line):
                continue
            parsed = _parse_date(line)
            if parsed is not None:
                set_field("invoice_date", parsed, FALLBACK)
                break
        else:
            confidence["invoice_date"] = MISSING

    for line in lines:
        match = _CURRENCY_LABEL.search(line)
        if match:
            set_field("currency", match.group(1).upper(), EXACT)
            break
    else:
        for line in lines:
            match = _CURRENCY_ANY.search(line)
            if match:
                set_field("currency", match.group(1).upper(), FALLBACK)
                break
        else:
            confidence["currency"] = MISSING

    invoice_tax_rate: Decimal | None = None
    for line in lines:
        match = _SUBTOTAL.match(line)
        if match:
            value = _money(match.group(1))
            if value is not None:
                set_field("subtotal", value, EXACT, bbox_text=match.group(1))
            break
    else:
        # Fuzzy label ("Subtota1"): GUESSED, never EXACT — the engine
        # struggled with that line, so the amount forces human review
        # (0.5 < 0.70 threshold) instead of auto-matching.
        for line in lines:
            match = _SUBTOTAL_FUZZY.match(line)
            if match:
                value = _money(match.group(1))
                if value is not None:
                    set_field("subtotal", value, GUESSED, bbox_text=match.group(1))
                break
        else:
            confidence["subtotal"] = MISSING
    # FR-06/FR-08: scan EVERY Tax line, not just the first. The first
    # still wins tax_total (the parser models one tax); a second Tax
    # line at a different rate or amount (e.g. GST + WHT) sets
    # multi_tax, so matching routes the invoice to manual review
    # instead of silently ignoring the second tax. An identical repeat
    # of the same Tax line is not multi-tax.
    _tax_seen: tuple[str, Decimal | None, Decimal] | None = None
    for line in lines:
        match = _TAX.match(line)
        if match:
            rate_text, amount_text = match.groups()
            score = EXACT
        else:
            alias = _TAX_ALIAS.match(line)
            if not alias:
                continue
            rate_text = alias.group(1) or alias.group(2)
            amount_text = alias.group(3)
            score = GUESSED
        value = _money(amount_text)
        if value is None:
            continue
        label = line.split("(", 1)[0].split("@", 1)[0].split(":", 1)[0]
        signature = ("".join(label.lower().split()), _num(rate_text) if rate_text else None, value)
        if _tax_seen is None:
            _tax_seen = signature
            set_field("tax_total", value, score, bbox_text=amount_text)
            if rate_text:
                rate = _num(rate_text)
                if rate is not None:
                    invoice_tax_rate = (rate / Decimal(100)).quantize(Decimal("0.0001"))
        elif signature != _tax_seen:
            extraction.multi_tax = True
    if _tax_seen is None:
        confidence["tax_total"] = MISSING
    # Conflicting printed totals must be reconciled by a person. Alternative
    # labels and OCR repairs are suggestions even when the arithmetic agrees.
    totals: dict[Decimal, tuple[str, float]] = {}
    for line in lines:
        exact = _TOTAL.match(line)
        match = (
            exact or _TOTAL_ALIAS.match(line) or _TOTAL_PKR.match(line) or _TOTAL_FUZZY.match(line)
        )
        if match:
            value = _money(match.group(1))
            if value is not None and (value not in totals or exact):
                totals[value] = (match.group(1), EXACT if exact else GUESSED)
    if len(totals) == 1:
        total, (printed, certainty) = next(iter(totals.items()))
        set_field("total", total, certainty, bbox_text=printed)
    else:
        confidence["total"] = MISSING

    # --- Line items --------------------------------------------------------
    in_table = False
    line_no = 0
    next_word: dict[int, int] = {}
    for page_no, line in (
        (i, s.strip()) for i, page in enumerate(pages) for s in page.splitlines()
    ):
        if not in_table:
            if _TABLE_HEADER.search(line) or _TABLE_HEADER_COLUMNS.search(line):
                in_table = True
            continue
        if not line or set(line) <= {"-", "="}:
            continue
        if _TABLE_END.match(line):
            break
        row = _parse_line_row(line, line_no + 1)
        if row is None:
            continue
        line_no += 1
        row.line_no = line_no
        if row.tax_rate is None:
            row.tax_rate = invoice_tax_rate
        extraction.lines.append(row)
        key_prefix = f"lines.{line_no}"
        row_conf = EXACT if "|" in line else FALLBACK
        for field in ("sku", "qty", "unit_price", "amount"):
            confidence[f"{key_prefix}.{field}"] = row_conf
        if words_by_page and page_no < len(words_by_page) and row.sku:
            words = words_by_page[page_no]
            # Never reuse an earlier occurrence of a split SKU or a previous page.
            start = next_word.get(page_no, 0)
            found = _find_bbox(words[start:], row.sku, page_no)
            if found is not None:
                row.bbox = found
                bbox[f"{key_prefix}.sku"] = found
                next_word[page_no] = next(
                    (
                        i + 1
                        for i in range(start, len(words))
                        if round(words[i]["x0"], 2) == found["x0"]
                        and round(words[i]["y0"], 2) == found["y0"]
                    ),
                    start,
                )

    extraction.field_confidence = confidence
    extraction.field_bbox = bbox
    return extraction


def assert_invoice_like(extraction: InvoiceExtraction) -> None:
    """Raise ExtractionError unless the document looks like an invoice.

    A document with none of the core fields (invoice number, vendor,
    total) is garbage as far as extraction is concerned; the caller maps
    this to ``EXTRACTION_FAILED`` and the manual-entry path.
    """
    from ap_invoice.extraction.errors import ExtractionError

    found = [field for field in _CORE_FIELDS if getattr(extraction, field) is not None]
    if not found:
        raise ExtractionError("no invoice fields found (invoice number, vendor, total all missing)")
