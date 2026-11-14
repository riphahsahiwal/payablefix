"""Document extraction package.

Text-layer first (pdfplumber, PyMuPDF fallback); OCR is a separate,
explicit step (PaddleOCR runtime + token) and is NOT part of the MVP
text path. PNG/JPG and scanned image PDFs raise :class:`ExtractionError`
and go to manual entry.
"""

from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.pdf import extract_invoice_pdf
from ap_invoice.extraction.schemas import ExtractedLine, InvoiceExtraction
from ap_invoice.extraction.text import extract_invoice_txt

__all__ = [
    "ExtractedLine",
    "ExtractionError",
    "InvoiceExtraction",
    "extract_invoice_pdf",
    "extract_invoice_txt",
]
