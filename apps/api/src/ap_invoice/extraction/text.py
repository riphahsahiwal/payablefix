"""Plain-text invoice extraction (dev/test path).

Parses a ``.txt`` file with the same deterministic line parser as the
PDF text layer. Used by tests and by clerks pasting/attaching a text
copy of an invoice; production uploads are PDF/PNG/JPG.
"""

from __future__ import annotations

from pathlib import Path

from ap_invoice.extraction._parse import assert_invoice_like, parse_invoice_text
from ap_invoice.extraction.schemas import InvoiceExtraction


def extract_invoice_txt(path: Path | str) -> InvoiceExtraction:
    """Extract structured fields from a plain-text invoice file.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        ExtractionError: if the file contains no invoice fields.
    """
    txt_path = Path(path)
    if not txt_path.exists():
        raise FileNotFoundError(f"invoice file not found: {txt_path}")
    text = txt_path.read_text(encoding="utf-8", errors="replace")
    extraction = parse_invoice_text([text], None, method="text_layer")
    assert_invoice_like(extraction)
    return extraction
