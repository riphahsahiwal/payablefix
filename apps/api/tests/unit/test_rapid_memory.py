"""Bound model input while preserving the detector's full page coordinate space."""

from pathlib import Path

import pytest

from ap_invoice.extraction import ocr
from ap_invoice.extraction.errors import ExtractionError


@pytest.mark.parametrize("height", [32, 384, 448, 512, 544, 1984, 2016])
def test_strip_context_is_discarded_without_gaps(height: int) -> None:
    np = pytest.importorskip("numpy")
    image = np.arange(height * 3 * 32, dtype=np.float32).reshape(1, 3, height, 32)
    calls = []

    def infer(tile):
        assert tile.flags.c_contiguous and tile.shape[2] <= 448
        offset = int(tile[0, 0, 0, 0]) // 32
        assert offset % 32 == 0
        calls.append(offset)
        scores = tile[:, :1].copy()
        if offset:
            scores[:, :, :32] = -1
        if offset + tile.shape[2] < height:
            scores[:, :, -32:] = -1
        return [scores]

    (scores,) = ocr._detect_strips(infer, image)
    np.testing.assert_array_equal(scores, image[:, :1])
    assert len(calls) == (1 if height <= 448 else (height + 383) // 384)


def test_only_pure_white_strips_including_overlap_skip_inference() -> None:
    np = pytest.importorskip("numpy")
    image = np.ones((1, 3, 1152, 32), dtype=np.float32)
    calls = []

    def infer(tile):
        calls.append(tile.shape[2])
        return [1.0 - tile[:, :1]]

    (blank,) = ocr._detect_strips(infer, image)
    assert not calls and not blank.any()
    image[0, 0, 383, 0] = 0.999
    (scores,) = ocr._detect_strips(infer, image)
    assert calls == [416, 448]
    np.testing.assert_array_equal(scores, 1.0 - image[:, :1])
    image.fill(-1.0)
    calls.clear()
    ocr._detect_strips(infer, image)
    assert calls == [416, 448, 416]


def test_invalid_detector_geometry_never_reaches_recognizer() -> None:
    np = pytest.importorskip("numpy")
    image = np.zeros((1, 3, 512, 32), dtype=np.float32)
    with pytest.raises(ExtractionError):
        ocr._detect_strips(lambda tile: [tile[:, :1, :-1]], image)


@pytest.mark.parametrize("size", [(4096, 4096), (20, 1900), (2000, 10)])
def test_oversize_scan_fails_before_decoding_or_loading_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, size: tuple[int, int]
) -> None:
    from PIL import Image

    source = tmp_path / "large.png"
    Image.new("1", size).save(source)
    monkeypatch.setattr(ocr, "_RAPID_OCR", lambda path: pytest.fail("model ran"))
    monkeypatch.setattr(Image.Image, "convert", lambda *a, **k: pytest.fail("decoded"))
    with pytest.raises(ExtractionError, match="dimensions"):
        ocr._rapidocr_pages(source)


def test_oversized_pdf_fails_before_render(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import pymupdf

    source = tmp_path / "large.pdf"
    with pymupdf.open() as pdf:
        pdf.new_page(width=3000, height=3000)
        pdf.save(source)
    monkeypatch.setattr(pymupdf.Page, "get_pixmap", lambda *a, **k: pytest.fail("rendered"))
    monkeypatch.setattr(ocr, "_RAPID_OCR", lambda path: pytest.fail("model ran"))
    with pytest.raises(ExtractionError, match="dimensions"):
        ocr._rapidocr_pages(source)
