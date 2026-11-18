"""Unit tests for the eval runner's metric math and orchestration."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from eval.generator import generate_dataset
from eval.runner import false_auto_approval_rate, per_reason_metrics, prf1, run_eval


def test_prf1() -> None:
    assert prf1(8, 2, 2) == pytest.approx((0.8, 0.8, 0.8))
    assert prf1(10, 0, 0) == (1.0, 1.0, 1.0)
    assert prf1(0, 0, 0) == (0.0, 0.0, 0.0)
    precision, recall, f1 = prf1(9, 1, 0)
    assert precision == 0.9 and recall == 1.0
    assert f1 == pytest.approx(2 * 0.9 / 1.9)


def test_false_auto_approval_rate() -> None:
    assert false_auto_approval_rate([]) == 0.0
    assert false_auto_approval_rate(["exception", "exception"]) == 0.0
    assert false_auto_approval_rate(["clear", "exception"]) == 0.5
    assert false_auto_approval_rate(["clear", "clear"]) == 1.0


def test_per_reason_metrics() -> None:
    expected = [{"A", "B"}, {"A"}, set()]
    predicted = [{"A"}, {"A", "C"}, set()]
    metrics = per_reason_metrics(expected, predicted)
    assert metrics["A"]["tp"] == 2
    assert metrics["A"]["fp"] == 0
    assert metrics["A"]["fn"] == 0
    assert metrics["A"]["f1"] == 1.0
    assert metrics["B"]["tp"] == 0 and metrics["B"]["fn"] == 1
    assert metrics["B"]["recall"] == 0.0
    assert metrics["C"]["fp"] == 1 and metrics["C"]["precision"] == 0.0


def test_run_eval_extraction_only(tmp_path: Path) -> None:
    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=16, seed=99)
    report = run_eval(dataset, extraction_only=True, limit=None)
    assert report["total_cases"] == 16
    assert report["extraction_failures"] == 0
    for field in ("vendor", "date", "number", "total", "tax"):
        assert report["field_metrics"][field]["f1"] == 1.0, field
    assert report["line_item_accuracy"] == 1.0
    assert report["match_engine"] == "not run (extraction-only)"
    assert report["duplicate_recall"] is None
    assert report["false_auto_approval_rate"] is None
    assert report["gates"]["field_f1>=0.95"] is True
    assert report["gates"]["line_accuracy>=0.90"] is True
    assert report["gates"]["duplicate_recall>=0.98"] == "BLOCKED"


def test_run_eval_records_ocr_engine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The report must name the OCR engine that actually ran, so a
    recall figure is never read without knowing whether it came from
    the text layer, RapidOCR, or Tesseract (Phase 4 residual)."""
    from ap_invoice.config import settings

    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=8, seed=5)
    monkeypatch.setattr(settings, "ocr_engine", "tesseract")
    report = run_eval(dataset, extraction_only=True, limit=None)
    assert report["ocr_engine"] == "tesseract"

    monkeypatch.setattr(settings, "ocr_engine", "RapidOCR")
    report = run_eval(dataset, extraction_only=True, limit=None)
    assert report["ocr_engine"] == "rapidocr"

    # "" and "none" both mean text-layer-only extraction
    # (extraction/pdf.py:135), so the report says so plainly.
    monkeypatch.setattr(settings, "ocr_engine", "")
    report = run_eval(dataset, extraction_only=True, limit=None)
    assert report["ocr_engine"] == "text_layer"
    monkeypatch.setattr(settings, "ocr_engine", "none")
    report = run_eval(dataset, extraction_only=True, limit=None)
    assert report["ocr_engine"] == "text_layer"


def test_write_reports_includes_ocr_engine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from eval.runner import write_reports

    from ap_invoice.config import settings

    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=8, seed=5)
    monkeypatch.setattr(settings, "ocr_engine", "tesseract")
    report = run_eval(dataset, extraction_only=True, limit=None)
    out_dir = tmp_path / "reports"
    md_path, json_path = write_reports(report, out_dir)
    assert "OCR engine: `tesseract`" in md_path.read_text()
    assert json.loads(json_path.read_text())["ocr_engine"] == "tesseract"


def test_run_eval_missing_dataset_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="frozen dataset not found"):
        run_eval(tmp_path / "nope", extraction_only=True, limit=None)


def test_run_eval_reports_written(tmp_path: Path) -> None:
    from eval.runner import write_reports

    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=8, seed=5)
    report = run_eval(dataset, extraction_only=True, limit=None)
    out_dir = tmp_path / "reports"
    md_path, json_path = write_reports(report, out_dir)
    assert md_path.exists() and json_path.exists()
    assert "BLOCKED" in md_path.read_text()
    loaded = json.loads(json_path.read_text())
    assert loaded["total_cases"] == 8


def test_run_eval_no_duplicate_or_overbilling_cases_is_not_a_crash(
    tmp_path: Path,
) -> None:
    """A dataset with no duplicate and no overbilling cases (e.g. a small
    founder-provided real-doc set) must not crash the v1 gates with a
    TypeError on None recall, and must not claim a vacuous pass: the
    recall gates report 'n/a'. Regression found by eval/run_real_docs.py
    (2026-11-15)."""
    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=16, seed=99)
    labels_path = dataset / "labels.json"
    labels = json.loads(labels_path.read_text())
    labels["cases"] = [c for c in labels["cases"] if c["fault"] == "clean"]
    assert labels["cases"], "seed 99 must contain clean cases"
    labels_path.write_text(json.dumps(labels, indent=2), encoding="utf-8")
    report = run_eval(dataset, extraction_only=False, limit=None)
    assert report["duplicate_recall"] is None
    assert report["overbilling_recall"] is None
    assert report["gates"]["duplicate_recall>=0.98"].startswith("n/a")
    assert report["gates"]["overbilling_recall>=0.95"].startswith("n/a")
    assert report["gates"]["false_auto_approval==0"] is True
