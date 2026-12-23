"""Re-read only uncertain SKU cells without guessing common character substitutions."""

from pathlib import Path

import pytest
from PIL import Image

from ap_invoice.extraction.ocr import _parse_ocr_pages, _tesseract_words_to_text
from ap_invoice.extraction.scan_sku import confirm_skus


def fixture(tmp_path: Path):
    image = tmp_path / "page.png"
    Image.new("L", (800, 100), 255).save(image)
    words = [
        {
            "text": text,
            "score": 0.6 if not i else 0.98,
            "x0": 10 + 60 * i,
            "x1": 57 + 60 * i,
            "y0": 10,
            "y1": 32,
        }
        for i, text in enumerate(
            ["AB-B", "|", "Steel", "|", "2", "|", "3.00", "|", "6.00", "|", "5%"]
        )
    ]
    return image, words


def test_two_confident_crops_must_agree_and_force_review(tmp_path):
    image, words = fixture(tmp_path)
    sizes = []

    def read(crop):
        sizes.append(crop.size)
        return "AB-8", 0.95

    confirm_skus(image, words, read)
    assert len(set(sizes)) == 2
    page = "SKU | Description | Qty | Unit Price | Amount | Tax%\n" + _tesseract_words_to_text(
        words
    )
    result = _parse_ocr_pages([page], [words])
    assert result.lines[0].sku == "AB-8"
    assert result.lines[0].bbox["x0"] == 10
    assert result.field_confidence["lines.1.qty"] < 0.7


@pytest.mark.parametrize(
    "second", [("AB-9", 0.95), ("AB-8", 0.42), None, ("BC-8", 1.0), ("AB-88", 0.99)]
)
def test_no_guess_on_conflict_or_low_confidence(tmp_path, second):
    image, words = fixture(tmp_path)
    replies = iter([("AB-8", 0.95), second])
    confirm_skus(image, words, lambda _: next(replies))
    assert words[0]["text"] == "AB-B"


def test_no_retry_on_confident_code_or_unstructured_text(tmp_path):
    image, words = fixture(tmp_path)
    words[0]["score"] = 0.97
    confirm_skus(image, words, lambda _: pytest.fail("high confidence"))
    words[0]["score"] = 0.52
    words.pop()
    confirm_skus(image, words, lambda _: pytest.fail("incomplete row"))


def test_budget_exhaustion_keeps_original_and_skips_image_access(tmp_path):
    _, words = fixture(tmp_path)
    assert confirm_skus(tmp_path / "absent.png", words, lambda _: pytest.fail("exhausted"), 0) == 0
    assert words[0]["text"] == "AB-B"
    assert words[0]["cell_read"]


def test_two_reads_debit_the_shared_document_budget(tmp_path):
    image, words = fixture(tmp_path)
    assert confirm_skus(image, words, lambda _: ("AB-8", 0.94), 2) == 0


def test_reader_fails_closed_on_timeout_or_multiple_words(monkeypatch):
    import subprocess

    from ap_invoice.extraction.scan_sku import read_code

    image = Image.new("L", (70, 20), 255)

    def timeout(*args, **kw):
        assert kw["timeout"] <= 2
        raise subprocess.TimeoutExpired("tesseract", 2)

    monkeypatch.setattr(subprocess, "run", timeout)
    assert read_code(image) is None
    for count in (0, 1, 2):
        stream = b"level\ttext\tconf\n" + b"5\tAA-20\t90\n" * count
        monkeypatch.setattr(
            subprocess,
            "run",
            lambda *args, data=stream, **kw: subprocess.CompletedProcess([], 0, data),
        )
        assert read_code(image) == (("AA-20", 0.90) if count == 1 else None)
