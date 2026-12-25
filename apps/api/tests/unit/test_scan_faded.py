"""Read only visible amounts. Reject severely faded fragments before rotation."""

from decimal import Decimal

import pytest
from PIL import Image, ImageDraw

from ap_invoice.extraction import ocr, scan_grid
from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.scan_quality import faint_body

LINE = "Tax(189):1234.56"
QUAD = [[14, 10], [250, 10], [250, 40], [14, 40]]
READINGS = [("Tax (18%):1234.56", 0.94), ("Tax(18%): 1234.56", 0.93), (LINE, 0.93)]


def sample(tmp_path, count=16):
    page = Image.new("L", (280, 55), 255)
    pen = ImageDraw.Draw(page)
    for i in range(count):
        left = 13 + 13 * i + (18 if i >= 9 else 0)
        pen.rectangle((left, 17 if i != 13 else 30, left + 8, 35), 0)
    path = tmp_path / "line.png"
    page.save(path)
    return path


def token(path, original=LINE, readings=READINGS):
    return scan_grid.tax_evidence(path, original, QUAD, 0.91, lambda _: readings)


def test_confirmed_print_never_supplies_a_tax_rate(tmp_path):
    word = token(sample(tmp_path))
    assert word
    result = ocr._parse_ocr_pages([LINE], [[word]])
    assert result.tax_total == Decimal("1234.56")
    assert result.raw_text == LINE
    assert result.field_confidence["tax_total"] == 0.5
    assert result.field_bbox["tax_total"]["page"] == 0
    assert result.field_bbox["tax_total"]["x0"] > 130
    assert "tax_rate" not in result.field_confidence
    assert ocr._parse_ocr_pages([LINE], [[]]).tax_total is None


@pytest.mark.parametrize(
    "line",
    [
        "Tax(18%):1234.56",
        "Tax(189):-1234.56",
        "Tax(189):123456",
        "Tax(189):1234.56 trailing",
        "Total(189):1234.56",
        "Tax(189):.56",
    ],
)
def test_never_rewrite_other_text(tmp_path, line):
    assert token(sample(tmp_path), line) is None


@pytest.mark.parametrize(
    "second",
    [
        ("Tax(18%):1234.55", 1),
        ("Tax(17%):1234.56", 1),
        ("Tax(18%):1234.56", 0.85),
        ("Tax(18%):1234.56", float("nan")),
        ("Tax(189):1234.56", 1),
        ("Tax(18%):-1234.56", 1),
    ],
)
def test_disagreement_or_weak_crop_blocks_suggestion(tmp_path, second):
    assert token(sample(tmp_path), readings=[READINGS[0], second, READINGS[2]]) is None
    if second[0] not in ("Tax(18%):1234.56", LINE):
        assert token(sample(tmp_path), readings=[*READINGS[:2], second]) is None


def test_extra_ink_missing_glyph_and_ambiguous_labels(tmp_path):
    assert token(sample(tmp_path, 15)) is None
    assert token(sample(tmp_path, 17)) is None
    word = token(sample(tmp_path))
    assert word
    for other in (LINE, "GST: ???", "Sales Tax (5%): ?", "Tax: ..."):
        assert ocr._parse_ocr_pages([LINE, other], [[word], []]).tax_total is None
    assert ocr._parse_ocr_pages(["Tax: 10.00", LINE], [[], [word]]).tax_total == Decimal(10)


@pytest.mark.parametrize("fragment", ["xx", "37"])
def test_faded_upright_heading_and_fragments_do_not_trigger_a_second_guess(
    tmp_path, monkeypatch, fragment
):
    path = tmp_path / "scan.png"
    page = Image.new("L", (900, 1200), 255)
    pen = ImageDraw.Draw(page)
    pen.rectangle((50, 22, 350, 60), 140)
    for i in range(6):
        pen.rectangle((50, 110 + i * 40, 360, 118 + i * 40), 238)
    page.save(path)
    calls = []

    def fake_engine(_):
        calls.append(True)
        return [
            ([[50, 22], [350, 22], [350, 60], [50, 60]], "Tax Invoice", 0.92),
            (QUAD, fragment, 0.72),
        ], None

    monkeypatch.setattr(ocr, "_rapid_engine", lambda: fake_engine)
    monkeypatch.setattr(ocr.settings, "ocr_engine", "rapidocr")
    with pytest.raises(ExtractionError, match="rescan"):
        ocr.extract_invoice_ocr(path)
    assert len(calls) == 1


@pytest.mark.parametrize("ink", [255, 170, 0])
def test_blank_or_strong_body_keeps_orientation_retry(tmp_path, ink):
    page = Image.new("L", (600, 800), 255)
    pen = ImageDraw.Draw(page)
    for top in range(150, 501, 60):
        pen.rectangle((80, top, 400, top + 14), ink)
    path = tmp_path / "orientation.png"
    page.save(path)
    title = {"text": "Invoice", "y0": 50, "y1": 95, "score": 0.96}
    assert not faint_body(path, [title])


@pytest.mark.parametrize("rotated", ["", "unreadable fragments"])
def test_fruitless_orientation_retry_asks_for_a_fresh_scan(tmp_path, monkeypatch, rotated):
    source = tmp_path / "fragments.png"
    source.touch()
    calls = []

    def read(path, rotate_180):
        calls.append(rotate_180)
        return ([rotated if rotate_180 else "smudges"], [[]])

    monkeypatch.setattr(ocr, "ocr_pages", read)
    with pytest.raises(ExtractionError, match="rescan the original at 200 DPI"):
        ocr.extract_invoice_ocr(source)
    assert calls == [False, True]


def test_failed_orientation_engine_does_not_blame_the_scan(tmp_path, monkeypatch):
    source = tmp_path / "unavailable.png"
    source.touch()

    def read(path, rotate_180):
        if rotate_180:
            raise ExtractionError("engine unavailable")
        return (["smudges"], [[]])

    monkeypatch.setattr(ocr, "ocr_pages", read)
    with pytest.raises(ExtractionError, match="^engine unavailable$"):
        ocr.extract_invoice_ocr(source)
