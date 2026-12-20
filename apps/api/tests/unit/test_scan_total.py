"""A malformed total may only become a review suggestion with direct image evidence."""

from decimal import Decimal

import pytest
from PIL import Image, ImageDraw

from ap_invoice.extraction import ocr, scan_grid

LINE = "Total:.1234.56"
QUAD = [[8, 8], [240, 8], [240, 38], [8, 38]]
VOTES = [("1234.56", 0.999), ("1234.56", 0.997)]


def ink(tmp_path, gap=30, extra=False):
    image = Image.new("L", (260, 48), 255)
    pen = ImageDraw.Draw(image)
    for i in range(6):
        pen.rectangle((12 + 12 * i, 12, 19 + 12 * i, 33), 0)
    for i in range(7 + int(extra)):
        x = 80 + gap + 14 * i
        pen.rectangle((x, 13 if i != 4 else 30, x + 8, 33), 0)
    path = tmp_path / "total.png"
    image.save(path)
    return path


def evidence(path, text=LINE, votes=VOTES, score=0.91):
    return scan_grid.total_evidence(path, text, QUAD, score, lambda _: votes)


def test_explicit_amount_suggestion_preserves_original_and_review(tmp_path):
    token = evidence(ink(tmp_path))
    assert token
    original = "Subtotal: 100.00\nTax: 10.00\n" + LINE
    result = ocr._parse_ocr_pages([original], [[token]])
    assert result.total == Decimal("1234.5600")
    assert result.raw_text == original
    assert 0 < result.field_confidence["total"] <= 0.5
    assert result.field_bbox["total"]["page"] == 0
    assert result.field_bbox["total"]["x0"] > 80
    assert ocr._parse_ocr_pages([original], [[]]).total is None


@pytest.mark.parametrize(
    "votes",
    [
        [],
        VOTES[:1],
        [VOTES[0], ("1234.55", 1.0)],
        [VOTES[0], ("1234.56", 0.98)],
        [("1234.56", float("nan"))] * 2,
        [("1234.57", 0.999)] * 2,
    ],
)
def test_both_readings_must_confirm_every_digit(tmp_path, votes):
    assert evidence(ink(tmp_path), votes=votes) is None


@pytest.mark.parametrize(
    "text",
    [
        "Subtotal:.1234.56",
        "Total:1234.56",
        "Total:.56",
        "Total:.-1234.56",
        "Total:.1234.567",
        "Total:.1234.56 4",
        "Tax:.1234.56",
        "Total:.1,234.56",
    ],
)
def test_no_general_punctuation_or_sign_repair(tmp_path, text):
    assert evidence(ink(tmp_path), text=text) is None


def test_no_gutter_extra_glyph_or_weaker_reads_fail_closed(tmp_path):
    assert evidence(ink(tmp_path, gap=4)) is None
    assert evidence(ink(tmp_path, extra=True)) is None
    assert evidence(ink(tmp_path), score=0.999) is None


def test_duplicate_or_conflicting_totals_cannot_be_overwritten(tmp_path):
    token = evidence(ink(tmp_path))
    assert token
    assert ocr._parse_ocr_pages([LINE, LINE], [[token], []]).total is None
    assert ocr._parse_ocr_pages(["Grand Total: 23.90", LINE], [[], [token]]).total == Decimal(
        "23.90"
    )
    assert ocr._parse_ocr_pages(["Total:.2345.67"], [[token]]).total is None
