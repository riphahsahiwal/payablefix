"""Geometric and contrast checks use generated pages without any OCR dependency."""

import pytest
from PIL import Image, ImageDraw

from ap_invoice.extraction.scan_quality import correction_angle, prepare_scan, restore_boxes


def _page():
    image = Image.new("L", (820, 650), 255)
    draw = ImageDraw.Draw(image)
    for y in range(60, 450, 30):
        for x in range(72, 690, 37):
            draw.rectangle((x, y, x + 24, y + 10), fill=30)
    return image


@pytest.mark.parametrize("angle", [0, 2, -3.5, 5])
def test_estimates_page_tilt_from_aligned_rows(angle):
    scan = _page().rotate(angle, fillcolor=255)
    assert correction_angle(scan) == pytest.approx(-angle, abs=0.3)
    assert correction_angle(Image.new("L", (160, 200), 255)) == 0


def test_faint_page_stays_separate_from_original(tmp_path):
    original = tmp_path / "original.png"
    _page().point(lambda v: v // 3 + 170).save(original)
    before = original.read_bytes()
    corrected, angle, size = prepare_scan(original, tmp_path / "ocr.png")
    assert angle == 0
    with Image.open(corrected) as image:
        assert image.size == size == (820, 650)
        assert image.getextrema()[0] < 50
    assert original.read_bytes() == before


def test_pale_text_is_recovered_even_with_dark_speckles(tmp_path):
    path = tmp_path / "washed-out.png"
    page = _page().point(lambda v: 224 if v < 200 else 255)
    page.putpixel((1, 2), 0)
    page.save(path)
    corrected, angle, size = prepare_scan(path, tmp_path / "legible.png")
    assert angle == 0 and size == page.size
    with Image.open(corrected) as scan:
        assert scan.getpixel((82, 65)) < 60
        assert scan.getpixel((82, 82)) > 245


def test_blank_gray_sheet_stays_unchanged(tmp_path):
    path = tmp_path / "blank.png"
    Image.new("L", (300, 300), 180).save(path)
    assert prepare_scan(path, tmp_path / "unused.png")[0] == path


def test_boxes_return_to_the_original_coordinate_system():
    words = [{"x0": 700.0, "y0": 100.0, "x1": 730.0, "y1": 115.0, "score": 0.6, "text": "100"}]
    restore_boxes(words, -5, (820, 650))
    assert 71 < words[0]["y0"] < 80
    assert words[0]["score"] == 0.6
    assert words[0]["text"] == "100"
