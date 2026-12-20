"""Readiness reports never connect to a database or delete files."""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backup_readiness as b

NOW = datetime(2026, 12, 19, 9, tzinfo=UTC)


def document():
    return {
        "operator_confirmed": True,
        "encrypted_destination": True,
        "outside_git_and_sync": True,
        "key_recovery_tested": True,
        "zero_cost_verified": True,
        "full_source_access": True,
        "consistent_window": True,
        "capture_authorized": True,
        "capacity_bytes": 1400,
        "generation_bytes": 100,
        "restore_workspace_bytes": 200,
        "copies": [
            {
                "utc": (NOW - timedelta(days=d)).isoformat(),
                "verified": True,
                "protected": True,
            }
            for d in range(45)
        ],
        "restore": {
            "source_utc": NOW.isoformat(),
            "loss_utc": NOW.isoformat(),
            "completed_utc": (NOW + timedelta(hours=1)).isoformat(),
            "isolated": True,
            "identities": True,
            "private_files": True,
            "database": True,
            "audit": True,
            "permissions": True,
            "mfa": True,
        },
    }


def test_complete_evidence_counts_distinct_days_and_weeks():
    out = b.assess(document(), NOW + timedelta(hours=2))
    assert out["capture_blockers"] == [] and out["recovery_blockers"] == []
    assert out["required_bytes"] == 1400
    assert out["daily"] == 7 and out["weekly"] == 4
    assert out["age_hours"] == 2


@pytest.mark.parametrize(
    "field",
    [
        "operator_confirmed",
        "encrypted_destination",
        "outside_git_and_sync",
        "key_recovery_tested",
        "zero_cost_verified",
        "full_source_access",
        "consistent_window",
        "capture_authorized",
    ],
)
def test_each_capture_gate_independently_required(field):
    doc = document()
    doc[field] = False
    assert field in b.assess(doc, NOW)["capture_blockers"]


def test_insufficient_or_unknown_space_blocks_and_never_estimates_from_zero():
    doc = document()
    doc["capacity_bytes"] = 1399
    assert "capacity" in b.assess(doc, NOW)["capture_blockers"]
    doc["capacity_bytes"] = None
    assert "capacity" in b.assess(doc, NOW)["capture_blockers"]
    for val in [0, -1, True, "100", 1.5]:
        doc["generation_bytes"] = val
        with pytest.raises(ValueError):
            b.assess(doc, NOW)


def test_repeating_the_same_day_cannot_fill_retention():
    doc = document()
    doc["copies"] = [
        dict(doc["copies"][0], utc=(NOW - timedelta(minutes=x)).isoformat())
        for x in range(70)
    ]
    out = b.assess(doc, NOW)
    assert out["daily"] == 1 and out["weekly"] == 0
    assert "daily_retention" in out["recovery_blockers"]


def test_old_incomplete_and_unprotected_copies_do_not_satisfy_24_hours():
    doc = document()
    doc["copies"][0]["protected"] = False
    doc["copies"][1]["verified"] = False
    result = b.assess(doc, NOW)
    assert result["age_hours"] == 48 and "fresh_copy" in result["recovery_blockers"]
    assert result["daily"] < 7
    doc["copies"][1]["verified"] = True
    assert "fresh_copy" not in b.assess(doc, NOW)["recovery_blockers"]
    assert (
        "fresh_copy" in b.assess(doc, NOW + timedelta(seconds=1))["recovery_blockers"]
    )


def test_incomplete_drill_and_slow_recovery_cannot_pass():
    doc = document()
    doc["restore"]["mfa"] = False
    assert (
        "restore_validation"
        in b.assess(doc, NOW + timedelta(hours=2))["recovery_blockers"]
    )
    doc["restore"].update(mfa=True, source_utc=(NOW - timedelta(days=2)).isoformat())
    assert (
        "measured_loss" in b.assess(doc, NOW + timedelta(hours=2))["recovery_blockers"]
    )
    doc["restore"].update(
        source_utc=NOW.isoformat(),
        completed_utc=(NOW + timedelta(hours=48, seconds=1)).isoformat(),
    )
    assert (
        "measured_restore"
        in b.assess(doc, NOW + timedelta(days=3))["recovery_blockers"]
    )


@pytest.mark.parametrize(
    "bad", ["2026-12-20T00:00:00Z", "2026-12-18T00:00:00", "invalid"]
)
def test_dates_fail_closed(bad):
    doc = document()
    doc["copies"][0]["utc"] = bad
    with pytest.raises(ValueError):
        b.assess(doc, NOW)


def test_duplicate_and_unexpected_fields_never_print_private_details(tmp_path, capsys):
    doc = document()
    doc["copies"].append(doc["copies"][0])
    with pytest.raises(ValueError):
        b.assess(doc, NOW)
    item = tmp_path / "evidence.json"
    item.write_text(json.dumps({"secret": "PRIVATE-SENTINEL"}))
    assert b.main([str(item)]) == 2
    captured = capsys.readouterr()
    assert "PRIVATE-SENTINEL" not in captured.err + captured.out
    item.write_text('{"operator_confirmed":true,"operator_confirmed":false}')
    assert b.main([str(item)]) == 2


def test_archive_requires_every_table_data_entry_even_if_empty():
    lines = [
        "; Archive created at synthetic time",
        "1; 0 12 TABLE DATA public invoices postgres",
        "2; 0 13 TABLE DATA public schema_migrations postgres",
        "3; 0 0 SEQUENCE SET public audit_events_id_seq postgres",
    ]
    wanted = {"invoices", "schema_migrations"}
    b.verify_archive_list("\n".join(lines), wanted)
    for index in (1, 2, 3):
        with pytest.raises(ValueError):
            b.verify_archive_list("\n".join(lines[:index] + lines[index + 1 :]), wanted)
    for bad in [
        lines[1],
        "4; 0 18 TABLE DATA auth users postgres",
        "5; 0 19 TABLE DATA storage objects postgres",
    ]:
        with pytest.raises(ValueError):
            b.verify_archive_list("\n".join([*lines, bad]), wanted)


def test_retention_plan_lists_only_protected_recovery_points_without_reusing_days():
    data = document()
    data["copies"][2]["protected"] = False
    data["copies"][8]["verified"] = False
    data["copies"].reverse()
    before = json.dumps(data)
    report = b.assess(data, NOW)
    plan = report["retention"]
    assert len(plan["daily_utc"]) == 6
    assert len(plan["weekly_utc"]) == 4
    assert plan["missing_days"] == ["2026-12-17"]
    assert not set(plan["weekly_utc"]) & set(plan["daily_utc"])
    assert (NOW - timedelta(days=7)).isoformat() in plan["weekly_utc"]
    assert json.dumps(data) == before


def test_new_copy_cannot_make_an_old_gap_disappear():
    data = document()
    data["copies"] = []
    plan = b.assess(data, NOW)["retention"]
    assert len(plan["missing_days"]) == 7 and len(plan["missing_weeks"]) == 4
    assert plan["daily_utc"] == plan["weekly_utc"] == []
