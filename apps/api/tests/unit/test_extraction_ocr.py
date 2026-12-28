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
    ContractPriceInput,
    GRNInput,
    GRNLineInput,
    InvoiceInput,
    InvoiceLineInput,
    POInput,
    POLineInput,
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
            lambda path, rotate_180=False: (
                ["\n".join(LINES)],
                _words_for(LINES, score),
            ),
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


def test_fuzzy_total_requires_review_even_with_high_ocr_scores() -> None:
    from ap_invoice.extraction.ocr import _parse_ocr_pages

    lines = [*LINES[:-1], "Tota1: 11800.00"]
    ext = _parse_ocr_pages(["\n".join(lines)], _words_for(lines, 1.0))
    assert ext.total == Decimal("11800.00")
    assert 0 < ext.field_confidence["total"] <= 0.5


def test_ocr_p0_po_number_normalized_to_po() -> None:
    """C-11(e) guard: OCR reads 'O' as '0' in the PO number
    ('P0-2026-1849' for 'PO-2026-1849'). Evidence: RW RapidOCR eval
    2026-11-22 — all 15 po_number misses are exactly this one
    single-character confusion (tp 83, fp 15, fn 15, F1 0.8469).
    The OCR path repairs the leading 'P0-' to 'PO-' when the value
    matches the system's PO-number shape; confidence is FALLBACK,
    not EXACT, because the value was repaired, not read verbatim.
    """
    from ap_invoice.extraction._parse import parse_invoice_text

    lines = [ln.replace("PO-2026-0001", "P0-2026-1849") for ln in LINES]
    ext = parse_invoice_text(["\n".join(lines)], None, method="ocr")
    assert ext.po_number == "PO-2026-1849"
    assert ext.field_confidence["po_number"] == pytest.approx(0.85)


def test_text_layer_p0_po_number_left_untouched() -> None:
    """The guard is OCR-only: a digital PDF whose text layer really
    says 'P0-…' must be reported verbatim — rewriting it would
    corrupt a genuine value."""
    from ap_invoice.extraction._parse import parse_invoice_text

    lines = [ln.replace("PO-2026-0001", "P0-2026-1849") for ln in LINES]
    ext = parse_invoice_text(["\n".join(lines)], None, method="text_layer")
    assert ext.po_number == "P0-2026-1849"
    assert ext.field_confidence["po_number"] == pytest.approx(0.99)


def test_ocr_genuine_po_number_unchanged() -> None:
    """A correctly read PO number is untouched by the guard."""
    from ap_invoice.extraction._parse import parse_invoice_text

    ext = parse_invoice_text(["\n".join(LINES)], None, method="ocr")
    assert ext.po_number == "PO-2026-0001"
    assert ext.field_confidence["po_number"] == pytest.approx(0.99)


def test_ocr_short_p0_number_not_normalized() -> None:
    """No evidence covers short PO numbers: 'P0-1' has no
    year-sequence shape, so the guard leaves it alone rather than
    guessing it is a misread 'PO-1'."""
    from ap_invoice.extraction._parse import parse_invoice_text

    lines = [ln.replace("PO-2026-0001", "P0-1") for ln in LINES]
    ext = parse_invoice_text(["\n".join(lines)], None, method="ocr")
    assert ext.po_number == "P0-1"


def test_ocr_p0_wrong_shape_not_normalized() -> None:
    """Only the exact 'P0-YYYY-NNNN' shape is repaired: a 3-digit
    sequence (or anything else off-shape) stays verbatim."""
    from ap_invoice.extraction._parse import parse_invoice_text

    lines = [ln.replace("PO-2026-0001", "P0-2026-184") for ln in LINES]
    ext = parse_invoice_text(["\n".join(lines)], None, method="ocr")
    assert ext.po_number == "P0-2026-184"
    lines = [ln.replace("PO-2026-0001", "P0-2026-18499") for ln in LINES]
    ext = parse_invoice_text(["\n".join(lines)], None, method="ocr")
    assert ext.po_number == "P0-2026-18499"


def test_repaired_p0_po_number_clears_when_all_legs_agree() -> None:
    """Six-check §6 pin (Phase 6): a repaired PO that matches a real PO
    lets the four-leg match run — and clear when every leg agrees —
    instead of failing safe to PO_NOT_FOUND. The control (text_layer,
    no repair) still yields PO_NOT_FOUND, so the test discriminates
    the repair itself: it fails if the repair is removed or widened
    to the text layer.

    This is the designed behaviour, not a bug: the repair is exact
    (one prefix, one shape), the lookup stays exact, and a clear
    outcome is 'matched', not payable — there is no auto-approval
    anywhere, and posting additionally needs an approval record plus
    'approved' status, which a clear outcome never creates.
    """
    from ap_invoice.extraction._parse import parse_invoice_text

    vendor_id = uuid4()
    po_id = uuid4()
    po_line_id = uuid4()
    lines = [ln.replace("PO-2026-0001", "P0-2026-1849") for ln in LINES]

    # OCR path: the misread is repaired before lookup.
    ext = parse_invoice_text(["\n".join(lines)], None, method="ocr")
    assert ext.po_number == "PO-2026-1849"
    assert ext.field_confidence["po_number"] == pytest.approx(0.85)
    po = POInput(
        id=po_id,
        po_number="PO-2026-1849",
        vendor_id=vendor_id,
        currency="PKR",
        status="open",
        lines=[
            POLineInput(
                id=po_line_id,
                line_no=1,
                sku="RB-100",
                qty=Decimal(10),
                unit_price=Decimal("1000.00"),
                tax_rate=Decimal("0.18"),
            )
        ],
    )
    invoice = InvoiceInput(
        vendor_id=vendor_id,
        invoice_number=ext.invoice_number or "",
        invoice_date=ext.invoice_date,
        currency=ext.currency,
        subtotal=ext.subtotal,
        tax_total=ext.tax_total,
        total=ext.total,
        lines=[
            InvoiceLineInput(
                line_no=ln.line_no,
                sku=ln.sku,
                description=ln.description,
                qty=ln.qty,
                unit_price=ln.unit_price,
                amount=ln.amount,
                tax_rate=ln.tax_rate,
            )
            for ln in ext.lines
        ],
        field_confidence=dict(ext.field_confidence),
    )
    result = match_invoice(
        invoice,
        po,
        [
            GRNInput(
                po_id=po_id,
                lines=[GRNLineInput(po_line_id=po_line_id, po_line_no=1, qty_received=Decimal(10))],
            )
        ],
        [ContractPriceInput(sku="RB-100", agreed_unit_price=Decimal("1000.00"))],
        [],
        Tolerances(),
    )
    assert result.outcome == "clear", result.findings
    assert result.findings == []

    # Control: the same document through the text layer is NOT
    # repaired, so the lookup finds no PO and the matcher fails safe.
    ext_plain = parse_invoice_text(["\n".join(lines)], None, method="text_layer")
    assert ext_plain.po_number == "P0-2026-1849"
    result_plain = match_invoice(
        invoice,
        None,
        [],
        [],
        [],
        Tolerances(),
    )
    assert "PO_NOT_FOUND" in {f.reason_code for f in result_plain.findings}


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


def test_scanned_pdf_falls_back_to_ocr(
    ocr_stub, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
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


def test_rapidocr_upside_down_scan_retries_rotated(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """An upside-down scan (image-only PDF with /Rotate 180): the first
    OCR pass reads nothing usable, so the extractor rotates the renders
    180 degrees and retries once instead of failing outright. The
    real-world counterpart of the RW set's rotated text PDFs, which
    are rescued one layer up by the PyMuPDF text fallback.
    """
    pytest.importorskip("rapidocr_onnxruntime", reason="rapidocr not installed")
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    import json

    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    _make_image_only_pdf(dataset / case["file"], scanned)
    rotated = tmp_path / "rotated.pdf"
    import pymupdf

    with pymupdf.open(scanned) as doc:
        for page in doc:
            page.set_rotation((page.rotation + 180) % 360)
        doc.save(rotated)
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "rapidocr")
    ext = extract_invoice_pdf(rotated)
    assert ext.method == "ocr"
    assert ext.vendor_name.replace(" ", "") == case["vendor"]["name"].replace(" ", "")
    assert ext.invoice_number == case["invoice_number"]
    assert ext.total is not None and ext.total > 0
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "KBD-WL"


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
    # A detector update can resolve the old L/1 confusion. Require direct
    # evidence of a strict label for any high-confidence reading.
    assert ext.total == Decimal("222430.00")
    if ext.field_confidence["total"] >= 0.70:
        assert any(
            line.lower().replace(" ", "").replace(",", "") == "total:222430.00"
            for line in ext.raw_text.splitlines()
        )
    else:
        assert 0 < ext.field_confidence["total"] < 0.70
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


def test_join_split_rows_merges_orphan_tax_percent() -> None:
    """A row whose tax% lands alone on the next line ("|18%" / "18%")
    loses the row: the 4-part row without its rate fails the row regex
    (ocr-errors-056/058: both rows dropped, both invoices lost every
    line, so no price finding could fire). The orphan joins the row
    above it; label lines and complete rows are untouched."""
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "TAX INVOICE\nVendor:Fasteners&Co\n"
                "SKU\n"
                "Description | Qty | Unit Price | Amount | Tax%\n"
                "BLT-M8\n"
                "Bolt M8 box |170 |2726.40 | 463488.00\n"
                "|18%\n"
                "WSH-M8\n"
                "Washer M8 box | 91 | 1022.40 | 93038.40\n"
                "18%\n"
                "Subtotal: 556526.40\nTota1: 656701.15"
            )
        ]
    )
    assert "BLT-M8 Bolt M8 box |170 |2726.40 | 463488.00 18%" in pages[0]
    assert "WSH-M8 Washer M8 box | 91 | 1022.40 | 93038.40 18%" in pages[0]
    assert "Subtotal: 556526.40" in pages[0]
    assert "Tota1: 656701.15" in pages[0]

    from ap_invoice.extraction._parse import parse_invoice_text

    ext = parse_invoice_text(pages, [[]], method="ocr")
    assert len(ext.lines) == 2
    assert ext.lines[0].sku == "BLT-M8"
    assert ext.lines[0].qty == 170
    assert ext.lines[0].amount == Decimal("463488.00")
    assert ext.lines[1].sku == "WSH-M8"
    assert ext.lines[1].qty == 91


def test_join_split_rows_merges_orphan_tax_percent_with_stray_paren() -> None:
    """The orphan may carry a stray OCR character (" )|18% " — OCR read
    the pipe as a parenthesis (ocr-errors-058 second row). It still
    joins the row above; the row parses with the invoice tax rate."""
    from ap_invoice.extraction._parse import parse_invoice_text
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "TAX INVOICE\nVendor: TechSupplyPvt) Ltd\n"
                "SKU\n"
                "LAP-14\n"
                "Laptop 14in | 26| 210160.00|\n"
                "5464160.00\n"
                "|18%\n"
                "MON-24\n"
                "Monitor 24in|78 |47712.00|\n"
                "3721536.00\n"
                ")|18%\n"
                "Subtota1:9185696.00\nTota1: 10839121.28"
            )
        ]
    )
    assert "LAP-14 Laptop 14in | 26| 210160.00| 5464160.00 18%" in pages[0]
    # The stray ")" OCR read in place of the pipe is dropped by the
    # join, so the row carries a clean "18%".
    assert "MON-24 Monitor 24in|78 |47712.00| 3721536.00 18%" in pages[0]
    ext = parse_invoice_text(pages, [[]], method="ocr")
    assert len(ext.lines) == 2
    assert ext.lines[0].sku == "LAP-14"
    assert ext.lines[0].amount == Decimal("5464160.00")
    assert ext.lines[1].sku == "MON-24"
    assert ext.lines[1].amount == Decimal("3721536.00")


def test_join_split_rows_orphan_cjk_bracket_joins_row_above() -> None:
    """OCR may read the pipe as a CJK bracket ("」18%" — ocr-errors-053):
    the orphan still joins the row above it, and the stray glyph must
    not be left for the bare-token rule to merge with the NEXT row —
    that fabricated sku "」18%" with the next row's amounts, producing
    spurious TAX_MISMATCH + TOTAL_MISMATCH on a clean invoice."""
    from ap_invoice.extraction._parse import parse_invoice_text
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "TAX INVOICE\nVendor:Fasteners&Co\n"
                "SKU\n"
                "Description | Qty | Unit Price | Amount | Tax%\n"
                "BLT-M8\n"
                "Bolt M8 box |81| 2400.00 |194400.00\n"
                "」18%\n"
                "NUT-M8\n"
                "Nut M8 box| 144 | 1800.00 |259200.00\n"
                "18%\n"
                "Subtotal:453600.00\nTax (18%): 81648.00\nTota1: 535248.00"
            )
        ]
    )
    assert "BLT-M8 Bolt M8 box |81| 2400.00 |194400.00 18%" in pages[0]
    assert "NUT-M8 Nut M8 box| 144 | 1800.00 |259200.00 18%" in pages[0]
    assert "」18% NUT-M8" not in pages[0]
    ext = parse_invoice_text(pages, [[]], method="ocr")
    assert len(ext.lines) == 2
    assert ext.lines[0].sku == "BLT-M8"
    assert ext.lines[0].amount == Decimal("194400.00")
    assert ext.lines[1].sku == "NUT-M8"
    assert ext.lines[1].amount == Decimal("259200.00")


def test_table_header_with_ocr_misread_sku_still_opens_table() -> None:
    """OCR may read the header's "SKU |" as "SKUI" (the pipe becomes
    an "I" and the space is lost — seen on the rotated retry pass,
    where the header otherwise never opens and the invoice loses
    every line). The table is recognised by its column labels, so
    the rows still parse."""
    from ap_invoice.extraction._parse import parse_invoice_text
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = [
        (
            "TAX INVOICE\nVendor: TechSupply (Pvt) Ltd\nInvoice Number: TS-3471\n"
            "Invoice Date: 2026-10-26\nPO Number: PO-2026-1791\nCurrency: PKR\n"
            "SKUI\nDescription |Qty |Unit Price|Amount | Tax%\n"
            "KBD-WL|Keyboard wireless | 29|6500.00| 188500.00| 18%\n"
            "Subtotal: 188500.00\nTax (18%): 33930.00\nTotal: 222430.00"
        )
    ]
    ext = parse_invoice_text(_join_split_rows(pages), [[]], method="ocr")
    assert len(ext.lines) == 1
    assert ext.lines[0].sku == "KBD-WL"
    assert ext.lines[0].qty == 29
    assert ext.lines[0].unit_price == Decimal("6500.00")
    assert ext.lines[0].amount == Decimal("188500.00")


def test_join_split_rows_does_not_merge_orphan_after_complete_row() -> None:
    """A "%" line after a row that already ends with its rate is not a
    continuation — it stays separate (and the complete row is intact)."""
    from ap_invoice.extraction.ocr import _join_split_rows

    pages = _join_split_rows(
        [
            (
                "SKU | Description | Qty | Unit Price | Amount | Tax%\n"
                "RB-12MM | Rebar 12mm | 10 | 11000.00 | 110000.00 | 18%\n"
                "18%\n"
                "Subtotal: 110000.00\nTotal: 129800.00"
            )
        ]
    )
    assert "110000.00 | 18%\n18%" in pages[0]
    assert "Subtotal: 110000.00" in pages[0]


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


def test_repaired_po_number_flag_and_raw_value_recorded() -> None:
    """FR-33: the repair is auditable — the extraction records that a
    repair happened and the verbatim printed value, not just the
    repaired number and a lowered confidence."""
    from ap_invoice.extraction._parse import parse_invoice_text

    lines = [ln.replace("PO-2026-0001", "P0-2026-1849") for ln in LINES]
    ext = parse_invoice_text(["\n".join(lines)], None, method="ocr")
    assert ext.po_number_repaired is True
    assert ext.po_number_raw == "P0-2026-1849"
    assert ext.po_number == "PO-2026-1849"


def test_unrepaired_po_number_flag_is_false() -> None:
    """FR-33: a verbatim PO number carries no repair flag and no raw
    value — the flag must not fire on clean reads."""
    from ap_invoice.extraction._parse import parse_invoice_text

    ext = parse_invoice_text(["\n".join(LINES)], None, method="ocr")
    assert ext.po_number_repaired is False
    assert ext.po_number_raw is None
    lines = [ln.replace("PO-2026-0001", "P0-2026-1849") for ln in LINES]
    ext2 = parse_invoice_text(["\n".join(lines)], None, method="text_layer")
    assert ext2.po_number_repaired is False
    assert ext2.po_number_raw is None


def test_rendered_urdu_scan_requires_review(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Measure actual pixels separately from parsing recognized Urdu text."""
    import pymupdf

    from ap_invoice.extraction.ocr import _parse_ocr_pages, ocr_pages

    pytest.importorskip("rapidocr_onnxruntime")
    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "rapidocr")
    target = tmp_path / "mixed.pdf"
    with pymupdf.open() as source, pymupdf.open() as raster:
        page = source.new_page(width=440, height=260)
        page.insert_text((24, 44), "SYNTHETIC    /    PKR", fontsize=16)
        remaining, _ = page.insert_htmlbox(
            pymupdf.Rect(22, 74, 412, 222),
            '<div dir="rtl" style="font-size:24pt">کل رقم: ۳٬۲۱۰٫۵۰</div>',
        )
        assert remaining >= 0
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
        copy = raster.new_page(width=440, height=260)
        copy.insert_image(copy.rect, pixmap=pix)
        assert not copy.get_text().strip()
        raster.save(target)
    pages, boxes = ocr_pages(target)
    parsed = _parse_ocr_pages(pages, boxes)
    exact = parsed.total == Decimal("3210.50")
    with capsys.disabled():
        print("Urdu raster total exact", exact, "detected", parsed.total is not None)
    assert parsed.total is None or parsed.field_confidence.get("total", 0) < 0.70
