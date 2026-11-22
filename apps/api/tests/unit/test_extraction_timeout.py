"""Unit tests for the extraction timeout (no database).

``_extract_file`` must bound how long an extractor can block the
upload request: a hung engine fails fast with ExtractionError (the
upload path maps that to status 'failed', the manual-entry path)
instead of hanging the request thread. The tesseract subprocess gets
its own per-page timeout too.
"""

import subprocess
import time

import pytest

from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.services import invoices as invoice_service


def test_extract_file_times_out_on_hung_extractor(monkeypatch, tmp_path):
    """A 10 s extractor with a 0.2 s deadline raises within ~1 s."""

    def slow_extractor(path):
        time.sleep(10)
        return {"invoice_number": "INV-1"}

    monkeypatch.setattr("ap_invoice.extraction.text.extract_invoice_txt", slow_extractor)
    monkeypatch.setattr(invoice_service, "EXTRACTION_TIMEOUT_SECONDS", 0.2)
    started = time.monotonic()
    with pytest.raises(ExtractionError, match="timed out"):
        invoice_service._extract_file(tmp_path / "inv.txt", ".txt")
    assert time.monotonic() - started < 5


def test_extract_file_returns_fast_extractor_result(monkeypatch, tmp_path):
    """Control: a fast extractor is unaffected by the timeout wrapper."""
    monkeypatch.setattr(
        "ap_invoice.extraction.text.extract_invoice_txt",
        lambda path: {"invoice_number": "INV-1", "method": "text_layer"},
    )
    result = invoice_service._extract_file(tmp_path / "inv.txt", ".txt")
    assert result["invoice_number"] == "INV-1"


def test_extract_file_propagates_extraction_error(monkeypatch, tmp_path):
    """Control: a real extraction failure still surfaces unchanged."""
    monkeypatch.setattr(
        "ap_invoice.extraction.text.extract_invoice_txt",
        lambda path: (_ for _ in ()).throw(ExtractionError("no readable text in PDF")),
    )
    with pytest.raises(ExtractionError, match="no readable text"):
        invoice_service._extract_file(tmp_path / "inv.txt", ".txt")


def test_tesseract_pages_uses_configured_psm(monkeypatch, tmp_path):
    """C-11(d): the Tesseract PSM is a setting, not a hardcoded 6, so
    PSM tuning can be run without a code change. The default stays 6
    — no PSM value has eval evidence behind it yet, and tuning itself
    is a future eval run, not this change.
    """
    import ap_invoice.extraction.ocr as ocr_mod

    calls: list[dict] = []

    def fake_run(*args, **kwargs):
        calls.append({"args": args[0], "kwargs": kwargs})
        return subprocess.CompletedProcess(args=args[0], returncode=0, stdout="", stderr="")

    monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/tesseract")
    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(
        ocr_mod, "_render_page_images", lambda path, tmp, rotate_180=False: [tmp_path / "p.png"]
    )
    monkeypatch.setattr(ocr_mod.settings, "tesseract_psm", 4)
    ocr_mod._tesseract_pages(tmp_path / "scan.pdf")
    # argv: ["tesseract", <png>, "stdout", "--psm", <n>, "tsv"]
    assert calls and calls[0]["args"][3:5] == ["--psm", "4"]


def test_tesseract_pages_timeout_maps_to_extraction_error(monkeypatch, tmp_path):
    """A hung tesseract subprocess raises ExtractionError, not a raw
    TimeoutExpired — and the call carries a timeout."""
    import ap_invoice.extraction.ocr as ocr_mod

    calls: list[dict] = []

    def fake_run(*args, **kwargs):
        calls.append(kwargs)
        raise subprocess.TimeoutExpired(cmd=args[0], timeout=kwargs.get("timeout"))

    monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/tesseract")
    monkeypatch.setattr(subprocess, "run", fake_run)
    # _render_page_images takes (path, tmpdir, rotate_180) since the
    # C-01 OCR merge; the mock accepts the third arg and ignores it.
    monkeypatch.setattr(
        ocr_mod, "_render_page_images", lambda path, tmp, rotate_180=False: [tmp_path / "p.png"]
    )
    with pytest.raises(ExtractionError, match="timed out"):
        ocr_mod._tesseract_pages(tmp_path / "scan.pdf")
    assert calls and calls[0].get("timeout") is not None
