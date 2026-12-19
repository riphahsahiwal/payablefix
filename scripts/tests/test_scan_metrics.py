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
        "tp": 1, "fp": 1, "fn": 3, "f1": 0.3333,
    }


def test_correct_absence_is_not_a_positive():
    cases = [{"case_id": "a", "tax_total": None}, {"case_id": "b", "tax_total": None}]
    rows = [
        {"case_id": "a", "field_detail": {"tax": True}, "present": []},
        {"case_id": "b", "field_detail": {"tax": False}, "present": ["tax"]},
    ]
    assert scan_fields(cases, rows)["tax"] == {
        "tp": 0, "fp": 1, "fn": 0, "f1": 0.0,
    }
    assert scan_fields(cases, [])["tax"]["f1"] is None


def test_scan_accuracy_checks_each_field_and_complete_denominators():
    from scan_metrics import FIELDS, accuracy_gaps

    cases = [{"case_id": str(i), "tax_total": "1", "total": "5", "lines": [{}],
              "expected_reasons": ["PRICE_ABOVE_CONTRACT"]} for i in range(20)]
    rows = [{"case_id": c["case_id"], "lines_matched": 1, "outcome": "exception",
             "predicted": c["expected_reasons"], "present": list(FIELDS),
             "field_detail": dict.fromkeys(FIELDS, True)} for c in cases]
    assert accuracy_gaps(cases, rows) == []
    for row in rows[:2]:
        row.update(lines_matched=0, predicted=[])
        row["field_detail"]["vendor"] = False
    assert set(accuracy_gaps(cases, rows)) == {"vendor", "overbilling"}
    rows[2]["lines_matched"] = 0
    assert "lines" in accuracy_gaps(cases, rows)
    assert "coverage" in accuracy_gaps(cases, rows[:-1])
    assert "coverage" in accuracy_gaps(cases, rows+[rows[-1]])
    assert "coverage" in accuracy_gaps([], [])
    rows[0]["outcome"] = "clear"
    assert "unsafe" in accuracy_gaps(cases, rows)
