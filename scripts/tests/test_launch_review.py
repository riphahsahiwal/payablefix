"""Operator checks consume only local, non-secret evidence."""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

NOW = datetime(2026, 12, 20, 6, 40, tzinfo=UTC)


def inputs(tmp_path):
    import launch_review as review
    import monitor_evidence as evidence
    import review_inventory as inventory

    end = evidence.monitor.window_start(NOW)
    slots = [
        {"start": (end - timedelta(hours=6 * i)).isoformat(), "status": "success"}
        for i in range(28, 0, -1)
    ]
    docs = {
        "monitor": {
            "as_of": NOW.isoformat(),
            "verified": 28,
            "expected": 28,
            "alerts": [],
            "projection_if_all_pass": evidence.progress(slots),
            "open_window": {"start": end.isoformat(), "status": "success"},
            "outlook_utc": end.isoformat(),
        },
        "budget": {
            "bytes_left": 10000,
            "reserve_bytes": 1000,
            "bytes_per_probe": 100,
            "windows": 28,
            "build_minutes_left": 200,
            "build_minutes_needed": 30,
            "billing_blocked": True,
        },
        "backup": json.loads(
            (review.ROOT / "scripts/backup-readiness.example.json").read_text()
        ),
        "capacity": {
            "checked_utc": NOW.isoformat(),
            "publishing_locked": True,
            "api_autodeploy_off": True,
            "preview_deploys_off": True,
            "owner_only": True,
            "independent_copy": True,
            "key_stored_separately": True,
            "encrypted_before_transfer": True,
            "archive_capacity_bytes": 1200,
            "protected_workspace_bytes": 200,
            "isolated_restore_target": True,
            "netlify_credits_left": 100,
            "netlify_credits_needed": 15,
            "runtime_minutes_left": 300,
            "runtime_minutes_needed": 300,
            "database_allowance_confirmed": True,
        },
    }
    docs["backup"].update(
        generation_bytes=100, restore_workspace_bytes=200, capacity_bytes=1400
    )
    for k in review.backup.CAPTURE:
        docs["backup"][k] = True
    docs["backup"]["copies"] = [
        {
            "utc": (NOW - timedelta(days=i)).isoformat(),
            "protected": True,
            "verified": True,
        }
        for i in range(36)
    ]
    docs["backup"]["restore"] = dict.fromkeys(review.backup.RESTORE, True) | {
        "source_utc": (NOW - timedelta(days=1)).isoformat(),
        "loss_utc": (NOW - timedelta(hours=6)).isoformat(),
        "completed_utc": NOW.isoformat(),
    }
    (tmp_path / "ledger.txt").write_text("\n".join(inventory.hosted()))
    return docs


def assess(tmp_path, docs, now=NOW):
    import launch_review as review

    for k, v in docs.items():
        (tmp_path / (k + ".json")).write_text(json.dumps(v))
    return review.assess(tmp_path, now)


def test_complete_inventory_is_advisory_and_stale_windows_block(tmp_path):
    docs = inputs(tmp_path)
    result = assess(tmp_path, docs)
    assert result["blockers"] == [] and result["release_authorized"] is False
    assert (
        "stale_monitoring"
        in assess(tmp_path, docs, NOW + timedelta(hours=6))["blockers"]
    )


@pytest.mark.parametrize(
    ("key", "value", "blocker"),
    [
        ("owner_only", False, "owner_only"),
        ("key_stored_separately", None, "key_stored_separately"),
        ("archive_capacity_bytes", 1199, "archive_capacity"),
        ("protected_workspace_bytes", 199, "workspace"),
        ("netlify_credits_needed", 101, "netlify_credits"),
        ("runtime_minutes_needed", 301, "runtime"),
        ("database_allowance_confirmed", False, "database_allowance_confirmed"),
        ("isolated_restore_target", None, "isolated_restore_target"),
        ("encrypted_before_transfer", False, "encrypted_before_transfer"),
        ("independent_copy", False, "independent_copy"),
    ],
)
def test_separate_capacity_and_access_checks(tmp_path, key, value, blocker):
    docs = inputs(tmp_path)
    docs["capacity"][key] = value
    assert blocker in assess(tmp_path, docs)["blockers"]


def test_holds_for_otherwise_successful_report(tmp_path):
    docs = inputs(tmp_path)
    docs["budget"]["billing_blocked"] = False
    docs["backup"]["key_recovery_tested"] = False
    (tmp_path / "ledger.txt").write_text("sentinel-unknown")
    result = assess(tmp_path, docs)
    assert {"billing_exposure", "key_recovery_tested", "ledger"}.issubset(
        result["blockers"]
    )
    assert "sentinel-unknown" not in str(result)


def test_inconsistent_or_malformed_monitor_cannot_pass(tmp_path):
    docs = inputs(tmp_path)
    docs["monitor"]["verified"] = 27
    with pytest.raises(ValueError):
        assess(tmp_path, docs)
    docs["monitor"]["verified"] = 28
    docs["capacity"]["owner_only"] = 1
    with pytest.raises(ValueError):
        assess(tmp_path, docs)


def test_broken_files_never_echo_private_input(tmp_path, capsys):
    import launch_review as review

    assess(tmp_path, inputs(tmp_path))
    (tmp_path / "budget.json").write_text('{"sentinel":1,"sentinel":1}')
    assert review.main([str(tmp_path)]) == 2
    output = capsys.readouterr()
    assert "sentinel" not in (output.out + output.err)


@pytest.mark.parametrize("windows", [1, 27, None])
def test_release_budget_must_cover_a_full_monitoring_week(tmp_path, windows):
    docs = inputs(tmp_path)
    docs["budget"]["windows"] = windows
    assert "monitoring_budget" in assess(tmp_path, docs)["blockers"]


def test_release_must_verify_current_hosting_evidence(tmp_path):
    docs = inputs(tmp_path)
    for stamp in (None, NOW - timedelta(days=2), NOW + timedelta(seconds=1)):
        docs["capacity"]["checked_utc"] = stamp.isoformat() if stamp else None
        assert "hosting_evidence" in assess(tmp_path, docs)["blockers"]
    docs["capacity"]["checked_utc"] = NOW.isoformat()
    assert not assess(tmp_path, docs)["blockers"]
    for flag in ("publishing_locked", "api_autodeploy_off", "preview_deploys_off"):
        assert (
            flag
            in assess(tmp_path, {**docs, "capacity": {**docs["capacity"], flag: None}})[
                "blockers"
            ]
        )


def test_missing_open_window_is_not_release_evidence(tmp_path):
    docs = inputs(tmp_path)
    for k in ("open_window", "outlook_utc"):
        docs["monitor"].pop(k, None)
    assert "missing_open_window" in assess(tmp_path, docs)["blockers"]
