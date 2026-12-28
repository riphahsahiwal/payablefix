from datetime import UTC, datetime, timedelta

import pytest
from rc_review import decide


def packet():
    return {
        "candidate": "a" * 40,
        "tree": "b" * 40,
        "ci": "a" * 40,
        "docker": "a" * 40,
        "checks": [17, 4],
        "schema": "verified",
        "rollback_tree": "c" * 40,
        "captured": "2026-12-26T07:00:00+00:00",
        "destination_approved": True,
        "isolated_restore": True,
        "no_cost": True,
        "financial_hold": True,
    }


def test_release():
    now = datetime(2026, 12, 26, 8, tzinfo=UTC)
    data = packet()
    gates = {
        "blockers": [],
        "verified_windows": 28,
        "verified_daily": 7,
        "verified_weekly": 4,
    }
    assert decide(data, gates, now)["ready_for_review"]
    for change in (
        {"ci": "d" * 40},
        {"checks": [17, 3]},
        {"rollback_tree": data["tree"]},
        {"destination_approved": False},
        {"no_cost": False},
        {"isolated_restore": False},
        {"financial_hold": False},
        {"schema": "pending"},
    ):
        result = decide(dict(data, **change), gates, now)
        assert not result["ready_for_review"] and not result["release_authorized"]
    for change in (
        {"verified_windows": 27},
        {"verified_daily": 6},
        {"verified_weekly": 3},
        {"blockers": ["archive"]},
    ):
        assert not decide(data, dict(gates, **change), now)["ready_for_review"]
    assert not decide(data, gates, now + timedelta(days=1))["ready_for_review"]
    assert not decide(data, gates, now - timedelta(days=1))["ready_for_review"]
    with pytest.raises(ValueError):
        decide(dict(data, private_key="denied"), gates, now)


def test_candidate_needs_matching_protected_generation(tmp_path, monkeypatch):
    import json

    import rc_review as rc
    import test_launch_review as seed

    docs = seed.inputs(tmp_path)
    assert not seed.assess(tmp_path, docs)["blockers"]
    meta = packet()
    meta["captured"] = seed.NOW.isoformat()
    (tmp_path / "candidate.json").write_text(json.dumps(meta))
    (tmp_path / "runs.json").write_text(json.dumps(runs_for(meta["candidate"])))
    git = {
        "HEAD": meta["candidate"],
        "HEAD^{tree}": meta["tree"],
        "--porcelain": "",
        meta["rollback_tree"] + "^{tree}": meta["rollback_tree"],
    }
    monkeypatch.setattr(
        rc.subprocess, "check_output", lambda args, **kwargs: git[args[-1]]
    )
    assert rc.inspect(tmp_path, seed.NOW)["ready_for_review"]
    meta["captured"] = (seed.NOW - timedelta(minutes=1)).isoformat()
    (tmp_path / "candidate.json").write_text(json.dumps(meta))
    assert "capture_mismatch" in rc.inspect(tmp_path, seed.NOW)["blockers"]
    git["--porcelain"] = "dirty"
    assert "workspace" in rc.inspect(tmp_path, seed.NOW)["blockers"]


def test_offline_release_plan_stops_at_every_gate():
    from rc_review import release_plan

    ok = {"ready_for_review": True, "release_authorized": False, "blockers": []}
    plan = release_plan(ok)
    assert not plan["executable"] and len(plan["checks"]) >= 5
    assert release_plan({**ok, "blockers": ["backup"]})["checks"] == []
    assert release_plan({**ok, "ready_for_review": False})["checks"] == []
    for check in plan["checks"]:
        assert release_plan(ok, check)["checks"][-1] == check
        assert release_plan(ok, check)["action"] == "freeze"
    with pytest.raises(ValueError):
        release_plan(ok, "unknown")


def runs_for(head):
    from rc_review import REQUIRED

    return [
        {
            "id": i,
            "head": head,
            "workflow": workflow,
            "jobs": [
                {"name": name, "result": "success", "head": head}
                for name in sorted(names)
            ],
        }
        for i, (workflow, names) in enumerate(REQUIRED.items(), 1)
    ]


def test_exact_jobs_cannot_be_swapped_or_duplicated():
    import rc_review as rc

    head = packet()["candidate"]
    assert rc.valid_runs(runs_for(head), head)
    for change in ({"head": "d" * 40}, {"result": "skipped"}, {"name": "success"}):
        runs = runs_for(head)
        runs[0]["jobs"][0].update(change)
        assert not rc.valid_runs(runs, head)
    runs = runs_for(head)
    runs[0]["jobs"][0] = runs[0]["jobs"][1]
    assert not rc.valid_runs(runs, head)
    runs = runs_for(head)
    runs[0]["id"] = runs[1]["id"]
    assert not rc.valid_runs(runs, head)
    assert not rc.valid_runs([], head)
