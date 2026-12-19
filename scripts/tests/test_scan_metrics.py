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
