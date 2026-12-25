"""Unit tests for the eval runner's metric math and orchestration."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest
from eval.generator import generate_dataset
from eval.generator_a3 import generate_coverage_dataset, generate_gaps_dataset
from eval.runner import (
    _build_match_inputs,
    false_auto_approval_rate,
    per_reason_metrics,
    prf1,
    run_eval,
)

from ap_invoice.domain import matching
from ap_invoice.extraction.schemas import InvoiceExtraction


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


def test_run_eval_scores_subtotal_currency_po_number(tmp_path: Path) -> None:
    """C-11(b): the runner scores subtotal, currency and PO number,
    not just vendor/date/number/total/tax. Text-layer extraction
    reads all three perfectly on the v1 set, so F1 is 1.0 here; the
    point of the test is that the fields exist and are scored at all.
    """
    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=16, seed=99)
    report = run_eval(dataset, extraction_only=True, limit=None)
    for field in ("subtotal", "currency", "po_number"):
        assert field in report["field_metrics"], field
        assert report["field_metrics"][field]["f1"] == 1.0, field


def test_build_match_inputs_p0_po_number_finds_no_po(tmp_path: Path) -> None:
    """C-11(e): an OCR misread of the PO number ('P0-…' for 'PO-…')
    must NOT match the PO at the MATCHING layer. The lookup is exact
    by design — fuzzy PO matching could match the WRONG PO (a money
    risk) — so a misread that reaches the matcher yields po=None
    and the matcher fails safe to PO_NOT_FOUND. The 'P0-YYYY-NNNN'
    misread itself is repaired earlier, in the parser
    (_parse._repair_ocr_po_number, OCR path only, on the 15/15
    evidence from the RW RapidOCR eval 2026-11-22); this test guards
    the lookup invariant, not the repair, so it still constructs the
    misread extraction directly, bypassing the parser.
    """
    dataset = tmp_path / "frozen"
    generate_dataset(dataset, total=16, seed=99)
    labels = json.loads((dataset / "labels.json").read_text(encoding="utf-8"))
    case = next(c for c in labels["cases"] if c["po"] is not None)
    extraction = InvoiceExtraction(
        vendor_name=case["vendor"]["name"],
        invoice_number=case["invoice_number"],
        method="text_layer",
        po_number=case["po_number"].replace("PO-", "P0-"),
        currency=case["currency"],
        subtotal=Decimal(case["subtotal"]),
        tax_total=Decimal(case["tax_total"]),
        total=Decimal(case["total"]),
    )
    inputs = _build_match_inputs(matching, case, extraction, [])
    assert inputs["po"] is None
    result = matching.match_invoice(
        inputs["invoice"],
        inputs["po"],
        inputs["grns"],
        inputs["contract_prices"],
        inputs["duplicate_candidates"],
        inputs["tolerances"],
    )
    assert "PO_NOT_FOUND" in {f.reason_code for f in result.findings}


def test_cell_n_label_reports_actual_per_cell_n() -> None:
    """N-07(3): the 27pct report header must state the per-cell n
    that actually ran, not the copied 'n=2 per cell' template text
    (RapidOCR ran n=1 per cell — variant-1 only)."""
    from eval.run_27pct import _cell_n_label

    assert _cell_n_label({("a", "rapidocr"): {"n": 2}}) == "(n=2 per cell)"
    assert _cell_n_label({("a", "rapidocr"): {"n": 1}}) == "(n=1 per cell)"
    assert (
        _cell_n_label({("a", "rapidocr"): {"n": 1}, ("b", "rapidocr"): {"n": 2}})
        == "(n varies per cell: 1–2)"
    )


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


@pytest.mark.parametrize("suite", ["standard", "extra", "review"])
def test_synthetic_invoice_decisions(tmp_path: Path, suite: str) -> None:
    """Require the actual PDF extractor and matcher to route the generated cases correctly."""
    if suite == "standard":
        generate_dataset(tmp_path, total=200, seed=42)
    elif suite == "extra":
        generate_coverage_dataset(tmp_path)
    else:
        generate_gaps_dataset(tmp_path)
    report = run_eval(tmp_path, extraction_only=False, limit=None)
    assert report["timing_ms"]["measured"] == report["total_cases"]
    assert report["timing_ms"]["warm_p95"] < 30000
    print(
        "Synthetic evaluation",
        suite,
        report["timing_ms"],
        report["line_item_accuracy"],
        report["duplicate_recall"],
        report["overbilling_recall"],
        report["false_auto_approval_rate"],
    )
    if suite == "standard":
        assert all(value is True for value in report["gates"].values()), report["gates"]
    assert report["extraction_failures"] == 0
    assert report["false_auto_approval_rate"] == 0, report["failures"]
    if suite == "review":
        assert report["field_metrics"]["tax"]["f1"] == 1.0
        assert report["gates"]["reason_checks_pass"] is True
        assert sum(row["exception"] for row in report["variant_stats"].values()) == 6
    else:
        assert report["all_failures"] == []
        assert report["clean_wrongly_flagged"] == 0


def test_a3_coverage_generator_counts_and_labels(tmp_path: Path) -> None:
    """A3: the coverage set is 22 cases (12 tax formats, 10 repeated
    lines) with the designed expected reasons, and its labels.json is
    deterministic across regenerations (same seed → same bytes)."""
    dataset = tmp_path / "a3_coverage"
    cases = generate_coverage_dataset(dataset)
    assert len(cases) == 22
    labels = json.loads((dataset / "labels.json").read_text(encoding="utf-8"))
    assert labels["dataset_version"] == "a3-coverage-v1"
    assert labels["categories"] == {"tax-formats": 12, "repeated-lines": 10}
    by_id = {c["case_id"]: c for c in labels["cases"]}
    for case_id in (
        "rep-overbill-split-015",
        "rep-overbill-exact-016",
        "rep-overbill-triple-018",
        "rep-overbill-just-over-022",
    ):
        assert by_id[case_id]["expected_reasons"] == ["QTY_EXCEEDS_GRN"], case_id
    assert by_id["rep-price-above-019"]["expected_reasons"] == [
        "PRICE_ABOVE_CONTRACT",
        "PRICE_ABOVE_PO",
    ]
    assert sum(1 for c in labels["cases"] if c["expected_reasons"] == []) == 12
    second = tmp_path / "a3_coverage_again"
    generate_coverage_dataset(second)
    assert (second / "labels.json").read_bytes() == (dataset / "labels.json").read_bytes()


def test_a3_gaps_generator_records_known_limits(tmp_path: Path) -> None:
    """A3: the known-gaps set is 6 cases — 4 unrecognised tax labels
    (fail-safe review) + 2 tax-inclusive presentations (flagged tax
    mismatch) — each labelled with the engine's actual behaviour,
    never with a clear."""
    dataset = tmp_path / "a3_known_gaps"
    cases = generate_gaps_dataset(dataset)
    assert len(cases) == 6
    labels = json.loads((dataset / "labels.json").read_text(encoding="utf-8"))
    assert labels["dataset_version"] == "a3-known-gaps-v1"
    by_id = {c["case_id"]: c for c in labels["cases"]}
    for case_id in (
        "gap-gst-label-001",
        "gap-gst-label-002",
        "gap-sales-tax-label-003",
        "gap-tax-at-label-004",
    ):
        assert by_id[case_id]["expected_reasons"] == ["LOW_CONFIDENCE_FIELD"], case_id
    for case_id in ("gap-tax-inclusive-005", "gap-tax-inclusive-006"):
        assert by_id[case_id]["expected_reasons"] == ["TAX_MISMATCH"], case_id
    assert all(c["expected_reasons"] for c in labels["cases"])
