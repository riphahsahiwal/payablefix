"""Unit tests for OCR extraction (scanned PDFs / images).

The OCR engine is stubbed (``ocr_pages`` monkeypatched) for the fast
tests so they run without models. The real-engine test at the end is
skipped when ``paddleocr`` is not installed; it renders a generated
clean PDF to an image-only PDF and proves the full path end to end.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest

from ap_invoice.domain.matching import (
    InvoiceInput,
    InvoiceLineInput,
    Tolerances,
    match_invoice,
)
from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.image import extract_invoice_image
from ap_invoice.extraction.ocr import (
    _split_line_to_words,
    apply_ocr_confidence,
    extract_invoice_ocr,
)
from ap_invoice.extraction.pdf import extract_invoice_pdf

LINES = [
    "Vendor: Alpha Steel Ltd",
    "Invoice No: INV-2026-0001",
    "PO No: PO-2026-0001",
    "Date: 2026-11-02",
    "Currency: PKR",
    "SKU | Description | Qty | Unit Price | Amount | Tax%",
    "RB-100 | Rebar 10mm | 10 | 1000.00 | 10000.00 | 18%",
    "Subtotal: 10000.00",
    "Tax (18%): 1800.00",
    "Total: 11800.00",
]


def _words_for(lines: list[str], score: float) -> list[list[dict]]:
    """Fake word entries: one per token, boxes laid out left to right."""
    page: list[dict] = []
    for row, line in enumerate(lines):
        x = 10.0
        for token in line.split():
            page.append(
                {
                    "text": token,
                    "x0": x,
                    "y0": float(row * 12),
                    "x1": x + len(token) * 6.0,
                    "y1": float(row * 12 + 10),
                    "score": score,
                }
            )
            x += len(token) * 6.0 + 6.0
    return [page]


@pytest.fixture
def ocr_stub(monkeypatch: pytest.MonkeyPatch):
    """Return a helper that stubs ocr_pages with canned text/scores."""

    def _stub(score: float = 0.98) -> None:
        import ap_invoice.extraction.ocr as ocr_mod

        monkeypatch.setattr(
            ocr_mod,
            "ocr_pages",
            lambda path: (["\n".join(LINES)], _words_for(LINES, score)),
        )

    return _stub


def test_ocr_clean_scan_parses_fields(ocr_stub, tmp_path: Path) -> None:
    ocr_stub(score=0.98)
    scan = tmp_path / "scan.pdf"
    scan.touch()
    ext = extract_invoice_ocr(scan)
    assert ext.method == "ocr"
    assert ext.vendor_name == "Alpha Steel Ltd"
    assert ext.invoice_number == "INV-2026-0001"
    assert ext.po_number == "PO-2026-0001"
    assert ext.total == Decimal("11800.00")
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "RB-100"
    # Confident OCR keeps fields above the 0.70 matching threshold.
    assert ext.field_confidence["total"] >= 0.70


def test_ocr_low_scores_cap_confidence_below_threshold(ocr_stub, tmp_path: Path) -> None:
    ocr_stub(score=0.5)
    scan = tmp_path / "scan.pdf"
    scan.touch()
    ext = extract_invoice_ocr(scan)
    # 0.99 (EXACT parse) * 0.5 (OCR score) = 0.495 < 0.70.
    assert ext.field_confidence["total"] == pytest.approx(0.495)
    # ... and the deterministic matcher then forces human review.
    invoice = InvoiceInput(
        vendor_id=uuid4(),
        invoice_number=ext.invoice_number,
        invoice_date=date(2026, 11, 2),
        currency="PKR",
        subtotal=Decimal("10000.00"),
        tax_total=Decimal("1800.00"),
        total=Decimal("11800.00"),
        lines=[
            InvoiceLineInput(
                line_no=1,
                sku="RB-100",
                qty=Decimal(10),
                unit_price=Decimal(1000),
                amount=Decimal("10000.00"),
                tax_rate=Decimal("0.18"),
            )
        ],
        field_confidence=dict(ext.field_confidence),
    )
    result = match_invoice(invoice, None, [], [], [], Tolerances())
    assert "LOW_CONFIDENCE_FIELD" in [f.reason_code for f in result.findings]


def test_ocr_confidence_scaling_uses_word_scores() -> None:
    from ap_invoice.extraction._parse import parse_invoice_text

    extraction = parse_invoice_text(["\n".join(LINES)], _words_for(LINES, 0.98))
    assert extraction.field_confidence["total"] == pytest.approx(0.99)
    capped = apply_ocr_confidence(extraction, _words_for(LINES, 0.6))
    assert capped.field_confidence["total"] == pytest.approx(0.99 * 0.6, abs=0.01)


def test_ocr_confidence_scaling_caps_line_item_fields() -> None:
    """Line-item confidences are capped by OCR word scores too.

    The parser keys line confidences ``lines.<line_no>.<field>`` with
    1-based line numbers; the cap must address the same keys, or
    uncertain OCR on a line silently keeps its 0.99 parse confidence.
    """
    from ap_invoice.extraction._parse import parse_invoice_text

    extraction = parse_invoice_text(["\n".join(LINES)], _words_for(LINES, 0.98))
    assert extraction.field_confidence["lines.1.qty"] == pytest.approx(0.99)
    capped = apply_ocr_confidence(extraction, _words_for(LINES, 0.6))
    assert capped.field_confidence["lines.1.qty"] == pytest.approx(0.99 * 0.6, abs=0.01)
    assert capped.field_confidence["lines.1.amount"] == pytest.approx(0.99 * 0.6, abs=0.01)


def test_split_line_to_words_covers_line_box() -> None:
    words = _split_line_to_words(
        "Alpha Steel Ltd", [[10.0, 20.0], [130.0, 20.0], [130.0, 32.0], [10.0, 32.0]], 0.9
    )
    assert [w["text"] for w in words] == ["Alpha", "Steel", "Ltd"]
    assert words[0]["x0"] == pytest.approx(10.0)
    assert words[-1]["x1"] == pytest.approx(130.0)
    assert all(w["score"] == 0.9 for w in words)


def _make_image_only_pdf(source_pdf: Path, out: Path) -> None:
    """Re-render a text PDF as an image-only PDF (no text layer)."""
    import pymupdf

    with pymupdf.open(source_pdf) as doc:
        new = pymupdf.open()
        for page in doc:
            pix = page.get_pixmap(dpi=150)
            p = new.new_page(width=page.rect.width, height=page.rect.height)
            p.insert_image(page.rect, pixmap=pix)
        new.save(out)


def test_scanned_pdf_falls_back_to_ocr(ocr_stub, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    import json

    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    _make_image_only_pdf(dataset / case["file"], scanned)
    # Sanity: the image-only PDF really has no text layer.
    import pymupdf

    with pymupdf.open(scanned) as doc:
        assert not any(page.get_text().strip() for page in doc)

    ocr_stub(score=0.98)
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "paddleocr")
    ext = extract_invoice_pdf(scanned)
    assert ext.method == "ocr"
    # The stub returns the canned invoice text, not the generated case.
    assert ext.vendor_name == "Alpha Steel Ltd"


def test_scanned_pdf_without_ocr_raises(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    import json

    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    _make_image_only_pdf(dataset / case["file"], scanned)
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "text_layer")
    with pytest.raises(ExtractionError, match="OCR is not enabled"):
        extract_invoice_pdf(scanned)


def test_image_extraction_uses_ocr(ocr_stub, tmp_path: Path) -> None:
    ocr_stub(score=0.98)
    img = tmp_path / "invoice.png"
    img.touch()
    ext = extract_invoice_image(img)
    assert ext.method == "ocr"
    assert ext.invoice_number == "INV-2026-0001"


def test_real_paddleocr_on_rendered_scan(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Real PaddleOCR engine, real scan: generated PDF -> image-only PDF.

    SKIPPED on this VM: PaddlePaddle 3.3.1 fails at inference
    (OneDNN/PIR NotImplementedError). The test still runs where the
    PaddlePaddle runtime works; RapidOCR (same PP-OCR models via ONNX)
    is the verified engine here — see test_real_rapidocr below.
    """
    pytest.importorskip("paddleocr", reason="paddleocr not installed")
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    import json

    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    _make_image_only_pdf(dataset / case["file"], scanned)
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "paddleocr")
    try:
        ext = extract_invoice_pdf(scanned)
    except (NotImplementedError, RuntimeError) as exc:
        if any(k in str(exc) for k in ("onednn", "PIR", "paddle")):
            pytest.skip(f"paddleocr runtime unusable here: {exc}")
        raise
    assert ext.method == "ocr"
    assert ext.vendor_name == case["vendor"]["name"]
    assert ext.invoice_number == case["invoice_number"]
    assert ext.total is not None and ext.total > 0


def test_real_rapidocr_on_rendered_scan(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Real RapidOCR engine, real scan: generated PDF -> image-only PDF.

    The working local OCR path: PP-OCR models via ONNX Runtime. Vendor
    is compared space-insensitively — OCR merges word spacing
    ("AlphaSteelLtd" for "Alpha Steel Ltd"); the characters are right.
    """
    pytest.importorskip("rapidocr_onnxruntime", reason="rapidocr not installed")
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    import json

    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    _make_image_only_pdf(dataset / case["file"], scanned)
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "rapidocr")
    ext = extract_invoice_pdf(scanned)
    assert ext.method == "ocr"
    assert ext.vendor_name.replace(" ", "") == case["vendor"]["name"].replace(" ", "")
    assert ext.invoice_number == case["invoice_number"]
    # "Tota1" (L read as 1) is a fuzzy label: the VALUE is right, but the
    # confidence is GUESSED, so the total forces human review.
    assert ext.total == Decimal("222430.00")
    assert ext.field_confidence.get("total", 1) < 0.70
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "KBD-WL"
    assert ext.lines[0].qty == 29


def test_real_tesseract_on_rendered_scan(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Real Tesseract engine, real scan: generated PDF -> image-only PDF.

    The lightest local OCR path (system binary, no model download).
    Same generated case as the RapidOCR test so the two engines are
    comparable; vendor is compared space-insensitively for the same
    OCR spacing-loss reason.
    """
    import shutil

    if shutil.which("tesseract") is None:
        pytest.skip("tesseract binary not installed")
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    import json

    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    _make_image_only_pdf(dataset / case["file"], scanned)
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "tesseract")
    ext = extract_invoice_pdf(scanned)
    assert ext.method == "ocr"
    assert ext.vendor_name.replace(" ", "") == case["vendor"]["name"].replace(" ", "")
    assert ext.invoice_number == case["invoice_number"]
    assert ext.total is not None and ext.total > 0
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "KBD-WL"
    assert ext.lines[0].qty == 29


def test_tesseract_words_to_text_groups_lines() -> None:
    """Word boxes cluster into lines by vertical centre, left to right
    within a line; a word far below the line starts a new line."""
    from ap_invoice.extraction.ocr import _tesseract_words_to_text

    words = [
        {"text": "Total:", "x0": 10.0, "y0": 100.0, "x1": 60.0, "y1": 112.0},
        {"text": "11800.00", "x0": 70.0, "y0": 101.0, "x1": 130.0, "y1": 113.0},
        {"text": "Vendor:", "x0": 10.0, "y0": 50.0, "x1": 60.0, "y1": 62.0},
        {"text": "Alpha", "x0": 70.0, "y0": 51.0, "x1": 110.0, "y1": 63.0},
    ]
    assert _tesseract_words_to_text(words) == "Vendor: Alpha\nTotal: 11800.00"
    assert _tesseract_words_to_text([]) == ""


def test_join_split_rows_merges_bare_sku_with_pipe_continuation() -> None:
    """OCR splits a row's first cell onto its own line; the rest of the
    row carries the pipes. The pair is re-joined before parsing."""
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "TAX INVOICE\nVendor:Office Depot PK\nSKU |Description |Qty| Unit Price | Amount |Tax%\n"
                "PAP-A4\nPaperA4ream |166|950.00|157700.00|18%\nSubtotal:2182700.00\nTotal: 2575586.00"
            )
        ]
    )
    assert "PAP-A4 PaperA4ream |166|950.00|157700.00|18%" in pages[0]
    # Label lines are never merged.
    assert "Vendor:Office Depot PK" in pages[0]


def test_join_split_rows_merges_trailing_pipe_fragment() -> None:
    """A row cut mid-cell ends with "|" and its amount + tax% land on
    the next line (scan-012: MS-PLT row split as
    ``MS-PLT MS Plate10mm|71|8500.00|`` / ``603500.00 |18%``). The
    pair is re-joined; label lines and complete rows are untouched."""
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "TAX INVOICE\nVendor:Alpha Steel Ltd\n"
                "SKU | Description | Qty | Unit Price | Amount | Tax%\n"
                "MS-PLT MS Plate10mm|71|8500.00|\n"
                "603500.00 |18%\n"
                "RB-16MM |Rebar 16mm | 157 |13500.00 | 2119500.00 | 18%\n"
                "Subtotal:2723000.00\nTotal: 3213140.00"
            )
        ]
    )
    assert "MS-PLT MS Plate10mm|71|8500.00| 603500.00 |18%" in pages[0]
    assert "Subtotal:2723000.00" in pages[0]
    assert "RB-16MM |Rebar 16mm | 157 |13500.00 | 2119500.00 | 18%" in pages[0]


def test_join_split_rows_leaves_bare_sku_header_alone() -> None:
    """A bare "SKU" line is the table header's orphaned first cell, not
    a data row's SKU (ocr-errors-052: merging it with the first data
    row made the row look like a header, so the parser skipped it and
    the invoice lost a line). It stays separate; the data rows parse."""
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "TAX INVOICE\nVendor:Office Depot PK\n"
                "SKU\n"
                "PAP-A4 Paper A4 ream | 73 | 950.00 | 69350.00 | 18%\n"
                "CHR-EX Chair executive | 72 | 38000.00 | 2736000.00 | 18%\n"
                "Subtotal:2805350.00\nTotal: 3310313.00"
            )
        ]
    )
    assert "SKU PAP-A4" not in pages[0]
    assert "PAP-A4 Paper A4 ream | 73 | 950.00 | 69350.00 | 18%" in pages[0]

    from ap_invoice.extraction._parse import parse_invoice_text

    ext = parse_invoice_text(pages, [[]], method="ocr")
    assert len(ext.lines) == 2
    assert ext.lines[0].sku == "PAP-A4"
    assert ext.lines[1].sku == "CHR-EX"


def test_ocr_split_row_parses_after_trailing_pipe_join() -> None:
    """End to end for the scan-012 shape: after the join, both rows
    parse and the line subtotal reconciles with the header."""
    from ap_invoice.extraction._parse import parse_invoice_text

    pages = [
        (
            "TAX INVOICE\nVendor:Alpha Steel Ltd\nInvoice Number:AS-4376\n"
            "Invoice Date:2026-11-13\nPO Number:PO-2026-7629\nCurrency:PKR\n"
            "SKU | Description | Qty | Unit Price | Amount | Tax%\n"
            "MS-PLT MS Plate10mm|71|8500.00|\n"
            "603500.00 |18%\n"
            "RB-16MM |Rebar 16mm | 157 |13500.00 | 2119500.00 | 18%\n"
            "Subtotal:2723000.00\nTax (18%):490140.00\nTotal: 3213140.00"
        )
    ]
    from ap_invoice.extraction.ocr import _join_split_rows

    ext = parse_invoice_text(_join_split_rows(pages), [[]], method="ocr")
    assert len(ext.lines) == 2
    assert ext.lines[0].sku == "MS-PLT"
    assert ext.lines[0].qty == 71
    assert ext.lines[0].amount == Decimal("603500.00")
    assert ext.lines[1].sku == "RB-16MM"


def test_ocr_row_with_merged_sku_cell_parses() -> None:
    """The 5-part '%' row variant: SKU+description merged in the first
    cell, tax rate last — parses to the right SKU, qty and amounts."""
    from ap_invoice.extraction._parse import parse_invoice_text

    pages = [
        (
            "TAX INVOICE\nVendor:Office Depot PK\nInvoice Number:OD-8629\n"
            "Invoice Date:2026-10-29\nPO Number:PO-2026-9320\nCurrency:PKR\n"
            "SKU |Description |Qty| Unit Price | Amount |Tax%\n"
            "PAP-A4 PaperA4ream |166|950.00|157700.00|18%\n"
            "INK-BK Ink cartridge black | 162 | 12500.00 | 2025000.00 | 18%\n"
            "Subtotal:2182700.00\nTax (18%):392886.00\nTotal: 2575586.00"
        )
    ]
    ext = parse_invoice_text(pages, [[]], method="ocr")
    assert len(ext.lines) == 2
    assert ext.lines[0].sku == "PAP-A4"
    assert ext.lines[0].description == "PaperA4ream"
    assert ext.lines[0].qty == 166
    assert ext.lines[0].amount == Decimal("157700.00")
    assert ext.lines[1].sku == "INK-BK"
    assert ext.total == Decimal("2575586.00")
