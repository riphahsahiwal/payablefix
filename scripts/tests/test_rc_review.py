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


def test_recovery_requires_bound_source_and_role_checks():
    from datetime import UTC, datetime

    from readiness_report import recovery

    now = datetime(2026, 12, 28, 12, tzinfo=UTC)
    proof = {
        "source_utc": "2026-12-28T09:00:00+00:00",
        "postgres_major": 17,
        "source_counts": [4, 2, 4],
        "restored_counts": [4, 2, 4],
        "readonly_export": True,
        "audit_verified": True,
        "file_hashes_verified": True,
        "runtime_least_privilege": True,
        "cross_tenant_denied": True,
        "anonymous_denied": True,
        "financial_actions_denied": True,
        "outbound_blocked": True,
        "isolated": True,
        "rollback_both_schemas": True,
    }
    assert not recovery(proof, proof["source_utc"], now)
    for k, v in proof.items():
        if v is True:
            assert k in recovery(dict(proof, **{k: False}), proof["source_utc"], now)
    for change in [
        {"postgres_major": 16},
        {"source_counts": [4, 0, 4]},
        {"restored_counts": [4, 2, 5]},
        {"restored_counts": [4, True, 4]},
    ]:
        assert recovery(proof | change, proof["source_utc"], now)
    assert recovery(proof, "2026-12-28T10:00:00Z", now)
    with pytest.raises(ValueError):
        recovery(proof | {"extra": "unexpected"}, proof["source_utc"], now)


def test_interview_feedback_preserves_disagreements_and_holds():
    from readiness_report import feedback

    row = {
        "session": "R1",
        "task": "duplicate",
        "outcome": "correct",
        "seconds": 90,
        "issue": "none",
    }
    review = feedback(
        [
            row,
            row
            | {"session": "R2", "outcome": "unsafe", "issue": "access", "seconds": 30},
        ]
    )
    assert (
        review["stop"]
        and review["correct"] == 1
        and review["median_correct_seconds"] == "90"
    )
    assert review["participants"] == 2 and review["issues"] == {"access": 1}
    assert not review["release_authorized"]
    assert feedback([])["median_correct_seconds"] is None
    for invalid in [
        row,
        row | {"session": "customer name"},
        row | {"task": "invoice", "seconds": True},
        row | {"comment": "free text"},
    ]:
        with pytest.raises(ValueError):
            feedback([row, invalid])


def test_failed_and_missing_windows_have_distinct_actions():
    from readiness_report import triage

    report = triage(
        [
            {"start": "2026-12-27T00:17:00+00:00", "status": "missed"},
            {"start": "2026-12-27T06:17:00+00:00", "status": "failed"},
        ]
    )
    assert report["missing_starts"] == 1 and report["probe_review"] == 1
    assert report["utc_openings"] == {"00:17": 1, "06:17": 1}


def test_operator_decision_cannot_accept_prior_restore(tmp_path, monkeypatch):
    import json

    import rc_review
    import readiness_report as rr
    import test_launch_review as seed

    data = seed.inputs(tmp_path)
    seed.assess(tmp_path, data)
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
        rc_review.subprocess, "check_output", lambda args, **kwargs: git[args[-1]]
    )
    proof = dict.fromkeys(rr.FLAGS, True) | {
        "postgres_major": 17,
        "source_counts": [1, 1, 1],
        "restored_counts": [1, 1, 1],
        "source_utc": meta["captured"],
    }
    (tmp_path / "restore-proof.json").write_text(json.dumps(proof))
    assert "drill_generation" in rr.inspect(tmp_path, seed.NOW)["blockers"]
    for key in ("source_utc", "loss_utc", "completed_utc"):
        data["backup"]["restore"][key] = meta["captured"]
    seed.assess(tmp_path, data)
    report = rr.inspect(tmp_path, seed.NOW)
    assert (
        report["ready_for_review"]
        and not report["release_authorized"]
        and report["plan"]["action"] == "await_owner"
    )
