"""Unit tests for PDF extraction (text layer).

Generates a small deterministic frozen-style set in a tmp dir and
verifies every fault type extracts correctly, plus error paths
(garbage / blank / missing files) and provenance (bbox + confidence).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
from eval.generator import generate_dataset
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.pdf import extract_invoice_pdf


@pytest.fixture(scope="module")
def small_dataset(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("frozen_small")
    generate_dataset(out, total=16, seed=7)
    return out


def _labels(dataset: Path) -> list[dict]:
    import json

    return json.loads((dataset / "labels.json").read_text())["cases"]


def test_all_fault_types_extract_fields(small_dataset: Path) -> None:
    for case in _labels(small_dataset):
        ext = extract_invoice_pdf(small_dataset / case["file"])
        assert ext.vendor_name == case["vendor"]["name"]
        assert ext.invoice_number == case["invoice_number"]
        assert ext.invoice_date is not None
        assert ext.invoice_date.isoformat() == case["invoice_date"]
        assert ext.total == Decimal(case["total"])
        assert ext.tax_total == Decimal(case["tax_total"])
        assert ext.subtotal == Decimal(case["subtotal"])
        assert ext.currency == "PKR"
        assert len(ext.lines) == len(case["lines"])
        for truth in case["lines"]:
            line = next(ln for ln in ext.lines if ln.line_no == truth["line_no"])
            assert line.sku == truth["sku"]
            assert line.qty == Decimal(truth["qty"])
            assert line.unit_price == Decimal(truth["unit_price"])
            assert line.amount == Decimal(truth["amount"])
            assert line.tax_rate == Decimal("0.18")


def test_confidence_exact_patterns(small_dataset: Path) -> None:
    case = next(c for c in _labels(small_dataset) if c["fault"] == "clean")
    ext = extract_invoice_pdf(small_dataset / case["file"])
    for field in (
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "po_number",
        "currency",
        "subtotal",
        "tax_total",
        "total",
    ):
        assert ext.field_confidence[field] == 0.99, field
    assert ext.field_confidence["lines.1.sku"] == 0.99


def test_missing_po_field_is_zero_confidence(small_dataset: Path) -> None:
    case = next(c for c in _labels(small_dataset) if c["fault"] == "unknown-vendor")
    ext = extract_invoice_pdf(small_dataset / case["file"])
    assert ext.po_number is None
    assert ext.field_confidence["po_number"] == 0.0


def test_bboxes_present(small_dataset: Path) -> None:
    case = next(c for c in _labels(small_dataset) if c["fault"] == "clean")
    ext = extract_invoice_pdf(small_dataset / case["file"])
    for field in ("vendor_name", "invoice_number", "total"):
        bbox = ext.field_bbox.get(field)
        assert bbox is not None, field
        assert bbox["page"] == 0
        assert bbox["x0"] < bbox["x1"] and bbox["y0"] < bbox["y1"]
    assert ext.lines[0].bbox is not None
    assert ext.lines[0].bbox["x0"] < ext.lines[0].bbox["x1"]


def test_method_is_text_layer(small_dataset: Path) -> None:
    case = _labels(small_dataset)[0]
    ext = extract_invoice_pdf(small_dataset / case["file"])
    assert ext.method == "text_layer"
    assert "TAX INVOICE" in ext.raw_text


def _write_pdf(path: Path, lines: list[str]) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Courier", 10)
    y = A4[1] - 48
    for line in lines:
        c.drawString(48, y, line)
        y -= 14
    c.showPage()
    c.save()


def test_rotated_pdf_falls_back_to_pymupdf_text(
    small_dataset: Path, tmp_path: Path
) -> None:
    """A 180-degree-rotated page defeats pdfplumber: it returns the
    text character-reversed ("83.2120901 :latoT"), so the parse finds
    no invoice fields. PyMuPDF reads the same page correctly
    (it honours /Rotate). The extractor must try the next text
    engine when the first parse finds nothing, instead of failing
    outright — this is what the RW set's rotated-031..036 cases hit.
    """
    import pymupdf

    case = next(c for c in _labels(small_dataset) if c["fault"] == "clean")
    rotated = tmp_path / "rotated.pdf"
    with pymupdf.open(small_dataset / case["file"]) as doc:
        for page in doc:
            page.set_rotation((page.rotation + 180) % 360)
        doc.save(rotated)
    ext = extract_invoice_pdf(rotated)
    assert ext.method == "text_layer"
    assert ext.vendor_name == case["vendor"]["name"]
    assert ext.invoice_number == case["invoice_number"]
    assert ext.total == Decimal(case["total"])
    assert ext.tax_total == Decimal(case["tax_total"])
    assert len(ext.lines) == len(case["lines"])
    assert ext.lines[0].sku == case["lines"][0]["sku"]


def test_garbage_pdf_raises_extraction_error(tmp_path: Path) -> None:
    pdf = tmp_path / "garbage.pdf"
    _write_pdf(
        pdf,
        ["hello world", "lorem ipsum dolor sit amet", "nothing to see here"],
    )
    with pytest.raises(ExtractionError, match="no invoice fields"):
        extract_invoice_pdf(pdf)


def test_blank_pdf_raises_extraction_error(tmp_path: Path) -> None:
    pdf = tmp_path / "blank.pdf"
    c = canvas.Canvas(str(pdf), pagesize=A4)
    c.showPage()
    c.save()
    with pytest.raises(ExtractionError, match="no readable text"):
        extract_invoice_pdf(pdf)


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        extract_invoice_pdf(tmp_path / "does-not-exist.pdf")


def test_credit_note_negative_amounts_parse(tmp_path: Path) -> None:
    """Credit-note amounts carry a minus sign; the parser must keep it.

    Without the sign a credit note parses as a normal invoice and can
    auto-clear against the PO — a false auto-approval vector.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    pdf = tmp_path / "credit.pdf"
    c = canvas.Canvas(str(pdf), pagesize=A4)
    c.setFont("Courier", 10)
    y = 750
    for row in [
        "TAX INVOICE",
        "Vendor: Alpha Steel Ltd",
        "Invoice Number: AS-1001",
        "Invoice Date: 2026-10-26",
        "PO Number: PO-2026-0001",
        "Currency: PKR",
        "SKU | Description | Qty | Unit Price | Amount | Tax%",
        "RB-100 | Rebar 10mm | 10 | -1000.00 | -10000.00 | 18%",
        "Subtotal: -10000.00",
        "Tax (18%): -1800.00",
        "Total: -11800.00",
    ]:
        c.drawString(48, y, row)
        y -= 14
    c.showPage()
    c.save()
    ext = extract_invoice_pdf(pdf)
    assert ext.total == Decimal("-11800.00")
    assert ext.subtotal == Decimal("-10000.00")
    assert ext.tax_total == Decimal("-1800.00")
    assert len(ext.lines) == 1
    assert ext.lines[0].unit_price == Decimal("-1000.00")
    assert ext.lines[0].amount == Decimal("-10000.00")
