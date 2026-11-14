"""Image invoice extraction (PNG/JPG) via OCR.

Images have no text layer, so they always go through the configured
OCR engine. Raises ExtractionError when OCR is disabled or finds
nothing — the service maps that to the manual-entry path.
"""

from __future__ import annotations

from pathlib import Path

from ap_invoice.extraction.ocr import extract_invoice_ocr
from ap_invoice.extraction.schemas import InvoiceExtraction


def extract_invoice_image(path: Path | str) -> InvoiceExtraction:
    """Extract structured fields from a PNG/JPG invoice image via OCR."""
    return extract_invoice_ocr(Path(path))
