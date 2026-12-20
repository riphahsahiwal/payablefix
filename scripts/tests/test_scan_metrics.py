"""Synthetic scan metrics must account for all cases, including failed reads."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eval"))
from scan_metrics import scan_fields


def test_wrong_value_counts_both_ways_and_error_is_not_dropped():
    cases = [{"case_id": str(i), "tax_total": "0.00"} for i in range(4)]
    rows = [
        {"case_id": "0", "field_detail": {"tax": True}, "present": ["tax"]},
        {"case_id": "1", "field_detail": {"tax": False}, "present": ["tax"]},
        {"case_id": "2", "field_detail": {"tax": False}, "present": []},
        {"case_id": "3", "error": "ExtractionError"},
    ]
    assert scan_fields(cases, rows)["tax"] == {
        "tp": 1,
        "fp": 1,
        "fn": 3,
        "f1": 0.3333,
    }


def test_correct_absence_is_not_a_positive():
    cases = [{"case_id": "a", "tax_total": None}, {"case_id": "b", "tax_total": None}]
    rows = [
        {"case_id": "a", "field_detail": {"tax": True}, "present": []},
        {"case_id": "b", "field_detail": {"tax": False}, "present": ["tax"]},
    ]
    assert scan_fields(cases, rows)["tax"] == {
        "tp": 0,
        "fp": 1,
        "fn": 0,
        "f1": 0.0,
    }
    assert scan_fields(cases, [])["tax"]["f1"] is None


def test_scan_accuracy_checks_each_field_and_complete_denominators():
    from scan_metrics import FIELDS, accuracy_gaps

    cases = [
        {
            "case_id": str(i),
            "tax_total": "1",
            "total": "5",
            "lines": [{}],
            "expected_reasons": ["PRICE_ABOVE_CONTRACT"],
        }
        for i in range(20)
    ]
    rows = [
        {
            "case_id": c["case_id"],
            "lines_matched": 1,
            "lines_detected": 1,
            "outcome": "exception",
            "predicted": c["expected_reasons"],
            "present": list(FIELDS),
            "field_detail": dict.fromkeys(FIELDS, True),
        }
        for c in cases
    ]
    assert accuracy_gaps(cases, rows) == []
    # A single noisy invoice used to be lost even while aggregate F1 passed.
    cases[0]["category"] = "noise"
    rows[0]["field_detail"]["total"] = False
    rows[0]["present"].remove("total")
    assert accuracy_gaps(cases, rows) == ["noisy total"]
    rows[0]["field_detail"]["total"] = True
    rows[0]["present"].append("total")
    assert accuracy_gaps(cases, rows) == []
    for row in rows[:2]:
        row.update(lines_matched=0, predicted=[])
        row["field_detail"]["vendor"] = False
    assert set(accuracy_gaps(cases, rows)) == {"vendor", "overbilling"}
    rows[2]["lines_matched"] = 0
    assert "lines" in accuracy_gaps(cases, rows)
    assert "coverage" in accuracy_gaps(cases, rows[:-1])
    assert "coverage" in accuracy_gaps(cases, rows + [rows[-1]])
    assert "coverage" in accuracy_gaps([], [])
    rows[0]["outcome"] = "clear"
    assert "unsafe" in accuracy_gaps(cases, rows)


def test_line_score_counts_repeated_rows_once_and_checks_money_exactly():
    from decimal import Decimal
    from types import SimpleNamespace

    from scan_metrics import line_score

    truth = {
        "line_no": 1,
        "sku": "T",
        "qty": "2",
        "unit_price": "9.99",
        "amount": "19.98",
    }
    line = SimpleNamespace(
        line_no=1,
        sku="T",
        qty=Decimal(2),
        unit_price=Decimal("9.99"),
        amount=Decimal("19.98"),
    )
    assert line_score([truth], [line, line]) == (1, 1, 2)
    assert line_score([truth, truth], [line]) == (1, 2, 1)
    assert line_score([truth], []) == (0, 1, 0)
    line.unit_price += Decimal("0.01")
    assert line_score([truth], [line]) == (0, 1, 1)


def test_line_gate_rejects_excess_output_and_invalid_evidence():
    from scan_metrics import FIELDS, accuracy_gaps

    case = {
        "case_id": "test",
        "lines": [{}] * 9,
        "total": 1,
        "tax_total": 1,
        "expected_reasons": ["PRICE_ABOVE_CONTRACT"],
    }
    row = {
        "case_id": "test",
        "predicted": case["expected_reasons"],
        "outcome": "exception",
        "present": list(FIELDS),
        "field_detail": dict.fromkeys(FIELDS, True),
        "lines_matched": 9,
        "lines_detected": 10,
    }
    assert accuracy_gaps([case], [row]) == []
    for matched, detected in [(9, 11), (10, 10), (9, 8), (True, 9), (9, None), (-1, 9)]:
        assert "lines" in accuracy_gaps(
            [case], [dict(row, lines_matched=matched, lines_detected=detected)]
        )


def test_memory_gate_requires_all_workers_and_probes_within_budget():
    from scan_metrics import rapid_memory_gaps

    rows = [{"peak_rss_mb": 321}, {"peak_rss_mb": 448.0}]
    probes = [
        {"mode": mode, "engine": "rapidocr", "result": "ok", "peak_rss_mb": 390}
        for mode in ("probe_large", "probe_reuse")
    ]
    assert rapid_memory_gaps(rows, probes) == []
    assert rapid_memory_gaps([], probes)
    assert rapid_memory_gaps(rows, probes[:1])
    assert rapid_memory_gaps(rows, probes + probes)
    assert rapid_memory_gaps(rows, [dict(p, engine="tesseract") for p in probes])
    for value in [None, False, -3, 0, float("nan"), float("inf"), "400", 448.01]:
        assert rapid_memory_gaps([rows[0], {"peak_rss_mb": value}], probes)
        assert rapid_memory_gaps(rows, [dict(p, peak_rss_mb=value) for p in probes])
    assert rapid_memory_gaps(rows, [dict(p, result="fail-safe") for p in probes])
