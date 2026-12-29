"""Bound model input while preserving the detector's full page coordinate space."""

from pathlib import Path

import pytest

from ap_invoice.extraction import ocr
from ap_invoice.extraction.errors import ExtractionError


def test_packed_blank_bands_skip_conversion_and_inference(monkeypatch: pytest.MonkeyPatch) -> None:
    np = pytest.importorskip("numpy")
    cv2 = pytest.importorskip("cv2")
    page = np.full((1, 3, 1152, 32), 255, dtype=np.uint8)
    table = np.linspace(-1, 1, 256, dtype=np.float32)[None, :].repeat(3, axis=0)
    converted = []
    original = cv2.LUT

    def track(plane, lookup, **kwargs):
        converted.append(plane.shape[0])
        return original(plane, lookup, **kwargs)

    monkeypatch.setattr(cv2, "LUT", track)

    def infer(band):
        return [1 - band[:, :1]]

    assert not ocr._detect_strips(infer, page, table=table)[0].any()
    assert converted == []
    page[0, 0, 383, 0] = 254
    (scores,) = ocr._detect_strips(infer, page, table=table)
    assert converted == [416] * 3 + [448] * 3
    assert np.count_nonzero(scores) == 1
    # If white is no longer normalized to +1, no blank shortcut is safe.
    table[0, 255] = 0.9
    assert ocr._detect_strips(infer, page, table=table)[0].min() > 0


def test_packed_detector_rejects_invalid_table_before_inference() -> None:
    np = pytest.importorskip("numpy")
    page = np.zeros((1, 3, 32, 32), dtype=np.uint8)
    for table in [np.zeros((3, 255), dtype=np.float32), np.zeros((3, 256), dtype=np.float64)]:
        with pytest.raises(ExtractionError):
            ocr._detect_strips(lambda band: pytest.fail("inference"), page, table=table)


@pytest.mark.parametrize("shape", [(64, 256), (775, 523), (1152, 768)])
def test_bounded_detector_preserves_every_input_pixel(shape: tuple[int, int]) -> None:
    np = pytest.importorskip("numpy")
    det = pytest.importorskip("rapidocr_onnxruntime.ch_ppocr_det.utils")
    seen = []

    class Detector:
        def get_preprocess(self, max_wh):
            # Include unequal channels so a colour-order change is visible.
            return det.DetPreProcess(64, "min", [0.5, 0.4, 0.3], [0.5, 0.6, 0.7])

        def infer(self, band):
            assert band.dtype == np.float32 and band.flags.c_contiguous
            assert band.shape[2] <= 448
            seen.append(band.copy())
            return [band[:, :1].copy()]

    detector = Detector()
    page = np.arange(shape[0] * shape[1] * 3, dtype=np.uint8).reshape(*shape, 3)
    baseline = detector.get_preprocess(max(shape))(page)
    (expected,) = ocr._detect_strips(detector.infer, baseline)
    original_bands = seen.copy()
    seen.clear()
    ocr._bound_rapid_detector(detector)
    packed = detector.get_preprocess(max(shape))(page)
    assert packed.dtype == np.uint8 and packed.shape == baseline.shape
    (actual,) = detector.infer(packed)
    np.testing.assert_array_equal(actual, expected)
    for actual_band, expected_band in zip(seen, original_bands, strict=True):
        np.testing.assert_array_equal(actual_band, expected_band)


def test_invalid_resize_and_unexpected_pixel_types_fail_safely(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    np = pytest.importorskip("numpy")
    det = pytest.importorskip("rapidocr_onnxruntime.ch_ppocr_det.utils")

    class Detector:
        def get_preprocess(self, max_wh):
            return det.DetPreProcess(64, "min")

        def infer(self, band):
            pytest.fail("unexpected inference")

    detector = Detector()
    ocr._bound_rapid_detector(detector)
    pre = detector.get_preprocess(100)
    monkeypatch.setattr(det.DetPreProcess, "resize", lambda self, image: None)
    assert pre(np.zeros((64, 64, 3), dtype=np.uint8)) is None
    with pytest.raises(ExtractionError):
        detector.infer(np.zeros((1, 3, 64, 64), dtype=np.float32))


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


def test_previous_score_map_is_released_before_next_strip() -> None:
    import weakref

    np = pytest.importorskip("numpy")
    image = np.zeros((1, 3, 1152, 32), dtype=np.float32)
    outputs = []

    def infer(band):
        assert all(ref() is None for ref in outputs)
        scores = band[:, :1].copy()
        outputs.append(weakref.ref(scores))
        return [scores]

    (joined,) = ocr._detect_strips(infer, image)
    assert len(outputs) == 3
    assert all(ref() is None for ref in outputs)
    np.testing.assert_array_equal(joined, image[:, :1])


@pytest.mark.parametrize("interleaved", [False, True])
def test_normalization_uses_one_source_plane_at_a_time(monkeypatch, interleaved):
    """Track retained channel copies at the actual LUT boundary, including strided BGR."""
    import weakref

    np = pytest.importorskip("numpy")
    cv2 = pytest.importorskip("cv2")
    raw = np.arange(3 * 448 * 256, dtype=np.uint8)
    page = raw.reshape(448, 256, 3).transpose(2, 0, 1) if interleaved else raw.reshape(3, 448, 256)
    table = np.arange(768, dtype=np.float32).reshape(3, 256)
    original = cv2.LUT
    copies = []

    def track(plane, lookup, **kwargs):
        if not np.shares_memory(page, plane):
            copies.append(weakref.ref(plane))
        assert sum(ref() is not None for ref in copies) <= 1
        return original(plane, lookup, **kwargs)

    monkeypatch.setattr(cv2, "LUT", track)
    result = ocr._normalize_band(page[None], table)
    assert result.flags.c_contiguous
    for index in range(3):
        np.testing.assert_array_equal(result[0, index], table[index][page[index]])
