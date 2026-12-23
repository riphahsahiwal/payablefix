"""Unit tests for plain-text extraction and parser fallbacks."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.text import extract_invoice_txt


@pytest.mark.parametrize("header", ["GST (18%):", "Sales Tax (18%):", "Tax @ 18%:"])
def test_tax_alias_is_read_but_requires_confirmation(header: str) -> None:
    from ap_invoice.extraction._parse import parse_invoice_text

    invoice = parse_invoice_text([f"{header} 180.00"], None, method="text_layer")
    assert invoice.tax_total == Decimal(180)
    assert 0 < invoice.field_confidence["tax_total"] < 0.70
    mixed = parse_invoice_text([f"Tax (5%): 50.00\n{header} 180.00"], None, method="ocr")
    assert mixed.multi_tax
    assert mixed.tax_total == Decimal(50)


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


MULTI_TAX_TXT = """TAX INVOICE
Vendor: Alpha Steel Ltd
Invoice Number: AS-2292
Invoice Date: 2026-11-02
PO Number: PO-2026-0142
Currency: PKR
SKU | Description | Qty | Unit Price | Amount | Tax%
RB-12MM | Rebar 12mm | 100 | 12500.00 | 1250000.00 | 18%
Subtotal: 1250000.00
Tax (18%): 225000.00
Tax (5%): 62500.00
Total: 1537500.00
"""


def test_second_tax_line_sets_multi_tax_flag() -> None:
    """FR-06/FR-08: a second header Tax line at a different rate (GST +
    WHT on one invoice) is detected — the first Tax line still wins
    tax_total, but the invoice is flagged for manual review."""
    from ap_invoice.extraction._parse import parse_invoice_text

    ext = parse_invoice_text([MULTI_TAX_TXT], None, method="text_layer")
    assert ext.multi_tax is True
    assert ext.tax_total == Decimal("225000.0000")


def test_single_tax_line_is_not_multi_tax() -> None:
    """FR-06: one Tax line — even repeated identically — is not
    multi-tax."""
    from ap_invoice.extraction._parse import parse_invoice_text

    ext = parse_invoice_text([SAMPLE_TXT], None, method="text_layer")
    assert ext.multi_tax is False
    repeated = SAMPLE_TXT.replace(
        "Tax (18%): 225000.00\n", "Tax (18%): 225000.00\nTax (18%): 225000.00\n"
    )
    ext2 = parse_invoice_text([repeated], None, method="text_layer")
    assert ext2.multi_tax is False


def test_repeated_sku_has_distinct_evidence_across_pages():
    from ap_invoice.extraction._parse import parse_invoice_text

    pages = [
        "SKU | Description | Qty | Unit price | Amount | Tax\nA1 | Steel | 2 | 10 | 20 | 18%",
        "SKU | Description | Qty | Unit price | Amount | Tax\nA1 | Steel | 1 | 10 | 10 | 18%",
    ]
    words = [[{"text": "A1", "x0": 1, "x1": 8, "y0": 2, "y1": 12}]] * 2
    result = parse_invoice_text(pages, words, method="text_layer")
    assert [row.bbox["page"] for row in result.lines] == [0, 1]
    assert result.field_bbox["lines.2.sku"]["page"] == 1
