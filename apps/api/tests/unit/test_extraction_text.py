"""Unit tests for plain-text extraction and parser fallbacks."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.text import extract_invoice_txt

SAMPLE_TXT = """TAX INVOICE
Vendor: Alpha Steel Ltd
Invoice Number: AS-2291
Invoice Date: 2026-11-02
PO Number: PO-2026-0142
Currency: PKR
SKU | Description | Qty | Unit Price | Amount | Tax%
RB-12MM | Rebar 12mm | 100 | 12500.00 | 1250000.00 | 18%
Subtotal: 1250000.00
Tax (18%): 225000.00
Total: 1475000.00
"""

WS_LINES_TXT = """TAX INVOICE
Vendor: BuildMart Traders
Invoice Number: BM-1001
Invoice Date: 03/11/2026
PO Number: PO-2026-0007
Currency: PKR
SKU Description Qty Unit Price Amount
CMT-BAG Cement 50kg 200 1150.00 230000.00
Subtotal: 230000.00
Tax (18%): 41400.00
Total: 271400.00
"""

FALLBACK_TXT = """Supplier: TechSupply (Pvt) Ltd
Inv # TS-555
Date: 2026-11-05
Total amount payable in PKR: 100000.00
Subtotal: 84745.76
Tax (18%): 15254.24
Total: 100000.00
"""


def _write(tmp_path: Path, name: str, content: str) -> Path:
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return path


def test_txt_sample_parses(tmp_path: Path) -> None:
    ext = extract_invoice_txt(_write(tmp_path, "inv.txt", SAMPLE_TXT))
    assert ext.vendor_name == "Alpha Steel Ltd"
    assert ext.invoice_number == "AS-2291"
    assert ext.invoice_date is not None
    assert ext.invoice_date.isoformat() == "2026-11-02"
    assert ext.po_number == "PO-2026-0142"
    assert ext.total == Decimal("1475000.0000")
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "RB-12MM"
    assert ext.lines[0].qty == Decimal(100)
    assert ext.method == "text_layer"


def test_whitespace_columns_and_dmy_date(tmp_path: Path) -> None:
    ext = extract_invoice_txt(_write(tmp_path, "ws.txt", WS_LINES_TXT))
    assert ext.vendor_name == "BuildMart Traders"
    assert ext.invoice_date is not None
    assert ext.invoice_date.isoformat() == "2026-11-03"
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "CMT-BAG"
    assert ext.lines[0].description == "Cement 50kg"
    assert ext.lines[0].amount == Decimal("230000.0000")
    # Whitespace-column rows are a fallback pattern (0.85).
    assert ext.field_confidence["lines.1.sku"] == 0.85


def test_fallback_patterns_have_lower_confidence(tmp_path: Path) -> None:
    ext = extract_invoice_txt(_write(tmp_path, "fb.txt", FALLBACK_TXT))
    assert ext.vendor_name == "TechSupply (Pvt) Ltd"
    assert ext.field_confidence["vendor_name"] == 0.85
    assert ext.invoice_number == "TS-555"
    assert ext.field_confidence["invoice_number"] == 0.85
    assert ext.currency == "PKR"
    assert ext.field_confidence["currency"] == 0.85


def test_garbage_txt_raises(tmp_path: Path) -> None:
    with pytest.raises(ExtractionError):
        extract_invoice_txt(_write(tmp_path, "g.txt", "just some random words\nno invoice here\n"))


def test_empty_txt_raises(tmp_path: Path) -> None:
    with pytest.raises(ExtractionError):
        extract_invoice_txt(_write(tmp_path, "e.txt", ""))
