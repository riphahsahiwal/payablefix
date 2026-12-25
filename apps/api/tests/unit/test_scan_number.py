"""Isolate the printed identifier only where a gutter separates it from its label."""

import pytest
from PIL import Image, ImageDraw

from ap_invoice.extraction.ocr import _parse_ocr_pages
from ap_invoice.extraction.scan_grid import number_evidence


def ink(tmp_path, gutter=25):
    page = Image.new("L", (300, 80), 255)
    draw = ImageDraw.Draw(page)
    draw.rectangle((22, 17, 110, 33), fill=0)
    for i in range(5):
        x = 110 + gutter + 14 * i
        draw.rectangle((x, 17, x + 9, 33), fill=0)
    path = tmp_path / "number.png"
    page.save(path)
    return path


def evidence(tmp_path, results, gutter=25, score=0.91):
    return number_evidence(
        ink(tmp_path, gutter),
        "InvoiceNumber:Ab-12",
        [[20, 10], [210, 10], [210, 40], [20, 40]],
        score,
        lambda _: results,
    )


def test_two_readings_recover_case_with_raw_evidence_and_review(tmp_path):
    token = evidence(tmp_path, [("AB-12", 0.997), ("AB-12", 0.998)])
    assert token
    parsed = _parse_ocr_pages(["InvoiceNumber:Ab-12"], [[token]])
    assert parsed.invoice_number == "AB-12"
    assert "Ab-12" in parsed.raw_text
    assert parsed.field_bbox["invoice_number"]["x0"] >= 130
    assert parsed.field_confidence["invoice_number"] <= 0.5


@pytest.mark.parametrize(
    "results",
    [
        [("AC-12", 1.0)] * 2,
        [("AB-13", 1.0)] * 2,
        [("AB-12", 0.991), ("Ab-12", 0.998)],
        [("AB-12", 0.95)] * 2,
        [("AB-12", 1.0)],
        [("Ab-12", 0.999)] * 2,
    ],
)
def test_no_identity_guess(tmp_path, results):
    assert evidence(tmp_path, results) is None


def test_gap_and_improved_certainty_required(tmp_path):
    votes = [("AB-12", 0.995)] * 2
    assert evidence(tmp_path, votes, gutter=4) is None
    assert evidence(tmp_path, votes, score=0.998) is None


def test_identifier_keeps_side_clearance_at_both_vertical_margins(tmp_path):
    def recognize(crops):
        assert len(crops) == 2
        assert [c.height for c in crops] == [32, 34]
        # The taller crop still needs the same gutter at the left edge.
        return [("AB-12", 0.998 if c.width == 81 else 0.95) for c in crops]

    token = number_evidence(
        ink(tmp_path),
        "InvoiceNumber:Ab-12",
        [[20, 10], [210, 10], [210, 40], [20, 40]],
        0.94,
        recognize,
    )
    assert token and token["score"] < 0.70
