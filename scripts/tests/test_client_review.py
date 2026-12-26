"""Only invented counts. No provider, application, account or customer access."""

import json
import socket
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import client_review as review

NOW = datetime(2026, 12, 24, tzinfo=UTC)
TEMPLATE = SCRIPTS / "client-review.example.json"


def inventory():
    return json.loads(TEMPLATE.read_bytes())


def interviews():
    return {
        "completed": 6,
        "roles": 2,
        "costly_incidents": 3,
        "recurring": 3,
        "demo_or_pilot_requests": 2,
        "buyer_identified": 1,
        "erp_required": 3,
        "auto_approval_required": 3,
    }


def batch():
    return {
        "overbilled_flagged": 6,
        "overbilled_cleared": 0,
        "other_wrong_flagged": 1,
        "other_wrong_cleared": 0,
        "clean_flagged": 3,
        "clean_cleared": 10,
        "sensitive_excluded": 2,
        "withdrawn": 1,
        "label_disagreements": 1,
        "unresolved_labels": 0,
        "text_pdfs": 20,
        "manual_scans": 0,
        "reasons": {"PRICE_ABOVE_PO": [6, 5], "DUPLICATE_INVOICE": [1, 1]},
    }


def test_blank_is_never_evidence(capsys):
    assert review.main(["review", str(TEMPLATE)]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["launch"] == ["launch_evidence_missing"]
    assert report["discovery"]["result"] == "collect_interviews"
    assert "signed_terms" in report["open"]["commercial"]
    assert "written_consent" in report["open"]["protection"]
    assert "isolated_restore_verified" in report["open"]["operations"]
    assert report["live_data_authorized"] is False
    assert report["financial_actions_authorized"] is False
    assert report["preparation"] == "hold"
    assert "aggregate_results_reviewed" in report["open"]["outcomes"]


def test_outcomes_are_separate_and_real_launch_inputs_expire(tmp_path):
    import test_launch_review as launch

    doc = inventory()
    doc["discovery"] = interviews()
    for group, fields in doc["checks"].items():
        if group != "outcomes":
            fields.update(dict.fromkeys(fields, True))
    inputs = launch.inputs(tmp_path)
    launch.assess(tmp_path, inputs)
    result = review.assess(doc, launch.NOW, tmp_path)
    assert result["preparation"] == "owner_review_only"
    assert result["status"] == "hold"
    assert not result["live_data_authorized"]
    late = review.assess(doc, NOW, tmp_path)
    assert "stale_monitoring" in late["launch"]
    assert late["preparation"] == "hold"
    ledger = tmp_path / "ledger.txt"
    ledger.write_text("\n".join(ledger.read_text().splitlines()[:-1]))
    assert "ledger" in review.assess(doc, launch.NOW, tmp_path)["launch"]
    ledger.write_text("")
    with pytest.raises(ValueError):
        review.assess(doc, launch.NOW, tmp_path)


def test_never_grant_access_even_for_all_claims(monkeypatch, tmp_path):
    doc = inventory()
    doc["discovery"] = interviews()
    for fields in doc["checks"].values():
        fields.update(dict.fromkeys(fields, True))
    import launch_review

    monkeypatch.setattr(launch_review, "assess", lambda path, now: {"blockers": []})
    result = review.assess(doc, NOW, tmp_path)
    assert result["launch"] == []
    assert result["status"] == "owner_review_only"
    assert (
        not result["live_data_authorized"]
        and not result["financial_actions_authorized"]
    )
    monkeypatch.setattr(
        launch_review,
        "assess",
        lambda path, now: {"blockers": ["stale_monitoring", "ledger"]},
    )
    result = review.assess(doc, NOW, tmp_path)
    assert result["status"] == "hold"
    assert result["launch"] == ["stale_monitoring", "ledger"]


def test_every_missing_item_is_named():
    data = inventory()
    for g, fields in data["checks"].items():
        for field in fields:
            assert field in review.assess(data, NOW)["open"][g]
            fields[field] = True
            assert field not in review.assess(data, NOW)["open"][g]


@pytest.mark.parametrize(
    "key,value",
    [
        ("completed", 4),
        ("roles", 1),
        ("costly_incidents", 2),
        ("recurring", 2),
        ("demo_or_pilot_requests", 1),
        ("buyer_identified", 0),
        ("auto_approval_required", 4),
        ("erp_required", 4),
    ],
)
def test_scorecard_thresholds_are_advisory(key, value):
    data = interviews()
    assert review.discovery(data)["result"] == "discuss_pilot"
    data[key] = value
    assert review.discovery(data)["result"] != "discuss_pilot"


@pytest.mark.parametrize(
    "key,value",
    [
        ("buyer_identified", 7),
        ("recurring", -1),
        ("completed", True),
        ("roles", 4),
        ("demo_or_pilot_requests", 1.5),
        ("email", "PRIVATE"),
    ],
)
def test_reject_bad_discovery(key, value):
    with pytest.raises(ValueError):
        review.discovery({**interviews(), key: value})


def test_recall_is_any_flag_and_reason_recall_is_exact():
    result = review.measure(batch())
    assert result["outcome"] == "review_only"
    assert result["overbilling_recall"] == [6, 6]
    assert result["per_reason"]["PRICE_ABOVE_PO"] == [5, 6]
    assert result["per_reason"]["PO_CLOSED"] is None
    assert result["clean_wrongly_flagged"] == [3, 13]
    assert (
        result["retained"] == 20
        and result["excluded"] == 2
        and result["withdrawn"] == 1
    )
    assert result["false_clears"] == 0


@pytest.mark.parametrize("prefix", ["overbilled", "other_wrong"])
def test_one_unsafe_clear_stops_even_in_partial_sample(prefix):
    doc = batch()
    doc[prefix + "_flagged"] -= 1
    doc[prefix + "_cleared"] += 1
    if prefix == "other_wrong":
        doc["reasons"]["DUPLICATE_INVOICE"] = [1, 0]
    for n in (0, 1):
        result = review.measure(dict(doc, clean_cleared=10 - n, text_pdfs=20 - n))
        assert result["outcome"] == "stop" and result["false_clears"] == 1


def test_exactly_95_percent_recall_still_stops_on_false_clear():
    b = dict(
        batch(),
        overbilled_flagged=19,
        overbilled_cleared=1,
        other_wrong_flagged=0,
        clean_flagged=0,
        clean_cleared=0,
        reasons={"PRICE_ABOVE_PO": [20, 19]},
    )
    result = review.measure(b)
    assert result["outcome"] == "stop" and result["clean_wrongly_flagged"] is None
    assert result["overbilling_recall"] == [19, 20]


def test_no_positive_cases_no_claim():
    result = review.measure(
        dict(
            batch(),
            overbilled_flagged=0,
            clean_cleared=16,
            reasons={"DUPLICATE_INVOICE": [1, 1]},
        )
    )
    assert result["overbilling_recall"] is None
    assert result["outcome"] == "inconclusive"


@pytest.mark.parametrize(
    "change",
    [
        {"text_pdfs": 19, "clean_cleared": 9},
        {"unresolved_labels": 1},
        {"text_pdfs": 19, "manual_scans": 1},
    ],
)
def test_incomplete_unresolved_or_out_of_scope(change):
    assert review.measure({**batch(), **change})["outcome"] == "inconclusive"


@pytest.mark.parametrize(
    "change",
    [
        {"vendor": "private"},
        {"text_pdfs": 19},
        {"text_pdfs": 21, "clean_cleared": 11},
        {"sensitive_excluded": True},
        {"withdrawn": -1},
        {"label_disagreements": 21},
        {"unresolved_labels": 2},
        {"reasons": {"NOT_A_CODE": [1, 0]}},
        {"reasons": {"PRICE_ABOVE_PO": [5, 6]}},
        {"reasons": {"PRICE_ABOVE_PO": [8, 5]}},
        {"reasons": {"PRICE_ABOVE_PO": [6, True]}},
        {"reasons": {}},
        {"reasons": {"PRICE_ABOVE_PO": [7]}},
    ],
)
def test_reject_impossible_or_identifying_inputs(change):
    with pytest.raises(ValueError):
        review.measure({**batch(), **change})


@pytest.mark.parametrize(
    "bad",
    ['{"x":"PRIVATE"}', '{"x":true,"x":false}', "null", "[]", "{bad", "9" * 100000],
)
def test_invalid_file_does_not_echo_input_or_name(bad, tmp_path, capsys):
    path = tmp_path / "PRIVATE.json"
    path.write_text(bad)
    assert review.main(["review", str(path)]) == 2
    out, err = capsys.readouterr()
    assert not out and err and "PRIVATE" not in err


def test_schema_is_strict():
    for value in (1, "true", None):
        data = inventory()
        data["checks"]["protection"]["written_consent"] = value
        with pytest.raises(ValueError):
            review.assess(data, NOW)
    for k in ("checks", "discovery"):
        data = inventory()
        data[k]["customer"] = "PRIVATE"
        with pytest.raises(ValueError):
            review.assess(data, NOW)


def test_rehearsal_is_isolated(monkeypatch, capsys):
    def deny(*args, **kwargs):
        pytest.fail("offline only")

    monkeypatch.setattr(socket, "socket", deny)
    monkeypatch.setattr(subprocess, "Popen", deny)
    assert review.main(["rehearse"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["synthetic_only"] and not out["live_data_authorized"]
    assert {r["outcome"] for r in out["scenarios"].values()} == {
        "stop",
        "inconclusive",
        "review_only",
    }


def test_real_launch_reader_missing_evidence_fails_safely(tmp_path, capsys):
    assert (
        review.main(["review", str(TEMPLATE), "--launch", str(tmp_path / "PRIVATE")])
        == 2
    )
    out, err = capsys.readouterr()
    assert not out and "PRIVATE" not in err


def test_only_synthetic_counts_may_be_scored(tmp_path, capsys):
    sample = SCRIPTS / "client-sample.synthetic.json"
    assert review.main(["score-synthetic", str(sample)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["measurement"]["retained"] == 20 and result["synthetic_only"]
    file = tmp_path / "batch.json"
    for marker in (False, 1, "true"):
        file.write_text(json.dumps({"synthetic_only": marker, "counts": batch()}))
        assert review.main(["score-synthetic", str(file)]) == 2
    file.write_text(
        json.dumps(
            {
                "synthetic_only": True,
                "counts": dict(
                    batch(),
                    other_wrong_cleared=1,
                    other_wrong_flagged=0,
                    reasons={"PRICE_ABOVE_PO": [6, 5], "DUPLICATE_INVOICE": [1, 0]},
                ),
            }
        )
    )
    assert review.main(["score-synthetic", str(file)]) == 1
    assert json.loads(capsys.readouterr().out)["measurement"]["outcome"] == "stop"


def test_reason_codes_match_product_contract():
    import re

    line = next(
        s
        for s in (SCRIPTS.parent / "PRD.md").read_text(encoding="utf8").splitlines()
        if "**Reason codes:**" in s
    )
    assert set(re.findall(r"`([A-Z_]+)`", line)) == set(review.REASONS)
