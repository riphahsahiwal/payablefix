"""PDF invoice extraction via the text layer, with OCR fallback.

Primary engine: pdfplumber (``extract_text`` + ``extract_words`` for
bounding boxes). Fallback: PyMuPDF (``get_text`` + ``get_text("words")``).
A PDF with no readable text (scanned image) falls back to the configured
OCR engine (``OCR_ENGINE=paddleocr``); with the default ``text_layer``
engine it raises :class:`ExtractionError` — the manual-entry path.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pdfplumber
import pymupdf

from ap_invoice.extraction._parse import assert_invoice_like, parse_invoice_text
from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.schemas import InvoiceExtraction


def _pdfplumber_pages(path: Path) -> tuple[list[str], list[list[dict[str, Any]]]]:
    pages: list[str] = []
    words_by_page: list[list[dict[str, Any]]] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            pages.append(text)
            words = page.extract_words() or []
            words_by_page.append(
                [
                    {
                        "text": w["text"],
                        "x0": float(w["x0"]),
                        "y0": float(w["top"]),
                        "x1": float(w["x1"]),
                        "y1": float(w["bottom"]),
                    }
                    for w in words
                ]
            )
    return pages, words_by_page


def _pymupdf_pages(path: Path) -> tuple[list[str], list[list[dict[str, Any]]]]:
    pages: list[str] = []
    words_by_page: list[list[dict[str, Any]]] = []
    with pymupdf.open(path) as doc:  # type: ignore[no-untyped-call]
        for page in doc:
            pages.append(page.get_text() or "")
            words = page.get_text("words") or []
            words_by_page.append(
                [
                    {
                        "text": w[4],
                        "x0": float(w[0]),
                        "y0": float(w[1]),
                        "x1": float(w[2]),
                        "y1": float(w[3]),
                    }
                    for w in words
                ]
            )
    return pages, words_by_page


def _parse_text_layer(
    pages: list[str], words_by_page: list[list[dict[str, Any]]] | None
) -> InvoiceExtraction:
    """Parse one text-layer candidate.

    Raises ExtractionError when the pages hold no invoice fields — the
    caller then tries the next engine instead of failing outright.
    """
    extraction = parse_invoice_text(pages, words_by_page, method="text_layer")
    assert_invoice_like(extraction)
    return extraction


def extract_invoice_pdf(path: Path | str) -> InvoiceExtraction:
    """Extract structured fields from a PDF invoice's text layer.

    Engines are tried in order until one yields an invoice-like
    parse: pdfplumber, then PyMuPDF, then (only when the PDF has no
    readable text at all) the configured OCR engine. The PyMuPDF step
    matters because pdfplumber returns a 180-degree-rotated page's
    text character-reversed, while PyMuPDF honours /Rotate — without
    it, rotated invoices failed outright (RW set rotated-031..036).
    A document whose text layer exists but parses to no invoice fields
    in either engine still raises ExtractionError; OCR is not run on
    it, so a non-invoice upload fails fast instead of paying for an
    OCR pass that cannot rescue garbled text.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        ExtractionError: if the PDF has no readable text, is not a
            valid PDF, or contains no invoice fields.
    """
    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"invoice file not found: {pdf_path}")

    saw_text = False
    last_error: ExtractionError | None = None
    try:
        pages, words_by_page = _pdfplumber_pages(pdf_path)
    except Exception:  # noqa: BLE001 - pdfplumber/pdfminer raise many
        # exception types; any failure falls back to the PyMuPDF engine.
        pages, words_by_page = [], None
    if any(page.strip() for page in pages):
        saw_text = True
        try:
            return _parse_text_layer(pages, words_by_page)
        except ExtractionError as exc:
            # Unusable text (e.g. a rotated page): try the next engine.
            last_error = exc
    try:
        pages, words_by_page = _pymupdf_pages(pdf_path)
    except Exception as exc:
        raise ExtractionError(f"could not read PDF text layer: {exc}") from exc
    if any(page.strip() for page in pages):
        saw_text = True
        try:
            return _parse_text_layer(pages, words_by_page)
        except ExtractionError as exc:
            last_error = exc
    if not saw_text:
        # No text layer: scanned PDF. OCR fallback when an engine is
        # configured; otherwise the same ExtractionError as before, which
        # the service maps to the manual-entry path.
        from ap_invoice.config import settings
        from ap_invoice.extraction.ocr import extract_invoice_ocr

        if settings.ocr_engine.strip().lower() not in ("", "text_layer", "none"):
            return extract_invoice_ocr(pdf_path)
        raise ExtractionError(
            "no readable text in PDF (scanned image? OCR is not enabled in the MVP text-layer path)"
        )
    if last_error is not None:
        raise last_error
    raise ExtractionError("no invoice fields found (invoice number, vendor, total all missing)")
