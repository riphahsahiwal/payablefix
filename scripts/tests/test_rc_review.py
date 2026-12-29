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
        {"rollback_tree": data["candidate"]},
        {"destination_approved": False},
        {"no_cost": False},
        {"isolated_restore": False},
        {"financial_hold": False},
        {"schema": "pending"},
    ):
        result = decide(dict(data, **change), gates, now)
        assert not result["ready_for_review"] and not result["release_authorized"]
    for change in (
        {"verified_windows": 28.0},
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
        "--": meta["rollback_tree"] + "\n" + "f" * 40,
        meta["rollback_tree"] + "^{tree}": meta["rollback_tree"],
    }
    monkeypatch.setattr(
        rc.subprocess, "check_output", lambda args, **kwargs: git[args[-1]]
    )
    assert rc.inspect(tmp_path, seed.NOW)["ready_for_review"]
    git["--"] += "\n?" + "e" * 40
    assert "rollback_objects" in rc.inspect(tmp_path, seed.NOW)["blockers"]
    git["--"] = git["--"].split("\n?")[0]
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
    proof.update(contents())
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
        "--": meta["rollback_tree"] + "\n" + "f" * 40,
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
    proof.update(contents())
    (tmp_path / "restore-proof.json").write_text(json.dumps(proof))
    assert "drill_generation" in rr.inspect(tmp_path, seed.NOW)["blockers"]
    for key in ("source_utc", "loss_utc", "completed_utc"):
        data["backup"]["restore"][key] = meta["captured"]
    seed.assess(tmp_path, data)
    assert "missing_register" in rr.inspect(tmp_path, seed.NOW)["blockers"]
    (tmp_path / "register.json").write_text(json.dumps(register_for(data["backup"])))
    report = rr.inspect(tmp_path, seed.NOW)
    assert (
        report["ready_for_review"]
        and not report["release_authorized"]
        and report["plan"]["action"] == "await_owner"
    )


def contents():
    return {
        "source_sha256": {"database": "1" * 64, "auth": "2" * 64, "files": "3" * 64},
        "restored_sha256": {"database": "1" * 64, "auth": "2" * 64, "files": "3" * 64},
        "encrypted_sha256": "4" * 64,
        "retrieved_sha256": "4" * 64,
    }


def test_equal_counts_are_not_sufficient_recovery_evidence():
    import readiness_report as rr

    now = datetime(2026, 12, 28, 12, tzinfo=UTC)
    proof = dict.fromkeys(rr.FLAGS, True) | {
        "source_utc": now.isoformat(),
        "postgres_major": 17,
        "source_counts": [100, 4, 9],
        "restored_counts": [100, 4, 9],
    }
    assert "content_evidence" in rr.recovery(proof, now.isoformat(), now)
    proof.update(contents())
    assert not rr.recovery(proof, now.isoformat(), now)
    for part in ("database", "auth", "files"):
        changed = proof | {
            "restored_sha256": proof["restored_sha256"] | {part: "a" * 64}
        }
        assert "content_mismatch" in rr.recovery(changed, now.isoformat(), now)
    for change in (
        {"retrieved_sha256": "a" * 64},
        {"retrieved_sha256": None},
        {"retrieved_sha256": "bad", "encrypted_sha256": "bad"},
    ):
        assert "archive_mismatch" in rr.recovery(proof | change, now.isoformat(), now)
    for invalid in (
        None,
        {},
        {"database": "a" * 64},
        dict.fromkeys(("database", "auth", "files"), "bad"),
        dict.fromkeys(("database", "auth", "files"), "1" * 64),
        dict(proof["source_sha256"], files=proof["encrypted_sha256"]),
    ):
        assert "content_mismatch" in rr.recovery(
            proof | {"source_sha256": invalid, "restored_sha256": invalid},
            now.isoformat(),
            now,
        )


def test_recovery_rejects_hidden_gap_between_calendar_days(tmp_path):
    import test_launch_review as seed

    data = seed.inputs(tmp_path)
    copies = data["backup"]["copies"]
    # Both dates exist, but losing the last hourly gap breaks the 24-hour objective.
    copies[2]["utc"] = (seed.NOW - timedelta(days=2, seconds=1)).isoformat()
    assert "daily_gap" in seed.assess(tmp_path, data)["blockers"]
    # The intervening copy restores continuity. Order and unprotected copies are irrelevant.
    copies.append(
        dict(
            copies[2], utc=(seed.NOW - timedelta(hours=36)).isoformat(), protected=False
        )
    )
    assert "daily_gap" in seed.assess(tmp_path, data)["blockers"]
    copies[-1]["protected"] = True
    copies.reverse()
    assert not seed.assess(tmp_path, data)["blockers"]


def test_probe_diagnostics_only_attribute_verified_run_steps():
    import monitor_evidence
    from readiness_report import incidents

    start = "2026-12-27T00:17:00+00:00"
    alerts = [{"start": start, "status": "failed"}]
    steps = list(monitor_evidence.STEPS)
    failure = {"start": start, "id": 10, "minutes": 210, "failed": [steps[0]]}
    assert incidents(alerts, [failure]) == {"late_site_step": 1}
    assert incidents(alerts, [failure | {"minutes": 10}]) == {"site_step": 1}
    assert incidents(alerts, [failure | {"failed": [steps[1]]}]) == {"api_step": 1}
    assert incidents(alerts, [failure | {"failed": ["Run set -euo pipefail"]}]) == {
        "selector_step": 1
    }
    assert incidents(alerts, [failure | {"failed": [steps[2]]}]) == {"auth_step": 1}
    assert incidents(alerts, []) == {"unclassified": 1}
    for bad in (
        {"id": True},
        {"minutes": 360},
        {"minutes": -1},
        {"start": "2026-12-28T00:17:00+00:00"},
    ):
        with pytest.raises(ValueError):
            incidents(alerts, [failure | bad])
    with pytest.raises(ValueError):
        incidents(alerts, [failure, failure])


def test_private_inventory_diff_is_order_independent_and_links_each_part():
    from readiness_report import FLAGS, compare_inventories, recovery

    stamp = "2026-12-28T10:00:00Z"
    first = {
        "source_utc": stamp,
        "role": "source",
        "archive_sha256": "a" * 64,
        "database": ["b" * 64, "c" * 64],
        "auth": ["d" * 64],
        "files": ["e" * 64],
    }
    second = first | {"role": "restore", "database": list(reversed(first["database"]))}
    for entry in (first["database"][0], first["archive_sha256"]):
        with pytest.raises(ValueError):
            compare_inventories(first | {"files": [entry]}, second | {"files": [entry]})
    report = compare_inventories(first, second)
    now = datetime.fromisoformat(stamp)
    assert (
        report["source_counts"] == [2, 1, 1]
        and report["source_sha256"] == report["restored_sha256"]
    )
    assert report["source_sha256"]["database"] != "b" * 64
    assert all(report[f] is False for f in FLAGS)
    assert report["postgres_major"] is None
    assert recovery(report, stamp, now)
    for change in (
        {"source_utc": "2026-12-28T10:00:01Z"},
        {"role": "source"},
        {"archive_sha256": "b" * 64},
        {"files": []},
        {"files": ["bad"]},
        {"files": ["d" * 64]},
        {"db": "extra"},
        {"database": ["b" * 64, "b" * 64]},
    ):
        with pytest.raises(ValueError):
            compare_inventories(first, second | change)


def test_calendar_evidence_cannot_have_different_latest_unverified_copy(tmp_path):
    import test_launch_review as seed

    data = seed.inputs(tmp_path)
    data["backup"]["copies"][0]["verified"] = False
    assert "newest_copy_unverified" in seed.assess(tmp_path, data)["blockers"]


def test_truncated_coverage_or_changed_evidence_cannot_bypass_check():
    import readiness_report as rr

    now = datetime(2026, 12, 28, 10, tzinfo=UTC)
    proof = (
        dict.fromkeys(rr.FLAGS, True)
        | {
            "source_utc": now.isoformat(),
            "postgres_major": 17,
            "source_counts": [5, 2, 1],
            "restored_counts": [5, 2, 1],
        }
        | contents()
    )
    assert rr.recovery(proof, now.isoformat(), now) == []
    for key in (
        "source_sha256",
        "restored_sha256",
        "encrypted_sha256",
        "retrieved_sha256",
    ):
        incomplete = proof.copy()
        del incomplete[key]
        assert "content_evidence" in rr.recovery(incomplete, now.isoformat(), now)


def test_coverage_by_task_cannot_hide_incomplete_or_unsafe_pilot():
    import readiness_report as rr

    rows = [
        dict(session="R1", task=k, seconds=17, outcome="correct", issue="none")
        for k in sorted(rr.TASKS)
    ]
    rows.append(
        dict(rows[0], session="R2", seconds=1, outcome="unresolved", issue="language")
    )
    result = rr.feedback(rows)
    assert result["completed_sessions"] == 1 and result["missing_tasks"] == 4
    stats = result["by_task"][rows[0]["task"]]
    assert stats == {
        "attempts": 2,
        "correct": 1,
        "unresolved": 1,
        "unsafe": 0,
        "incorrect": 0,
        "median_correct_seconds": "17",
    }
    assert result["repeat_tasks"] == [rows[0]["task"]]
    assert result["missing_by_task"][rows[0]["task"]] == 0
    assert result["missing_by_task"][rows[1]["task"]] == 1
    rows[-1]["outcome"] = "unsafe"
    assert rr.feedback(rows)["stop"]
    assert not rr.feedback([])["release_authorized"]


def register_for(backup):
    import hashlib

    rows = []
    for i, record in enumerate(backup["copies"]):
        supplied = "4" * 64 if i == 0 else hashlib.sha256(str(i).encode()).hexdigest()
        receipt = dict(archive=supplied, content="a" * 64, size=70, version=1)
        rows.append(
            dict(
                utc=record["utc"],
                receipt=receipt,
                source_sha256="a" * 64,
                returned_bytes=70,
                returned_sha256=supplied,
            )
        )
    return dict(
        version=1,
        copies=rows,
        recovered_sha256="a" * 64,
        recovered_archive_sha256="4" * 64,
    )


@pytest.mark.parametrize(
    "defect",
    [
        "repeat",
        "cross_role",
        "wrong_download",
        "wrong_source",
        "oversize",
        "missing",
        "wrong_restore",
        "different_drill",
        "unknown",
        "wrong_count",
        "bad_time",
        "boolean_size",
        "version",
        "zero_hash",
    ],
)
def test_archive_receipts_must_bind_generation_and_isolated_drill(tmp_path, defect):
    import readiness_report as rr
    import test_launch_review as seed

    backup = seed.inputs(tmp_path)["backup"]
    backup["restore"]["source_utc"] = seed.NOW.isoformat()
    reg = register_for(backup)
    proof = contents() | {"source_utc": seed.NOW.isoformat()}
    assert rr.archive_issues(backup, reg, proof) == []
    record = reg["copies"][2]
    if defect == "cross_role":
        record["receipt"]["content"] = record["source_sha256"] = reg["copies"][1][
            "returned_sha256"
        ]
    elif defect == "repeat":
        record["receipt"]["archive"] = record["returned_sha256"] = "4" * 64
    elif defect == "wrong_download":
        record["returned_sha256"] = "1" * 64
    elif defect == "wrong_source":
        record["source_sha256"] = "1" * 64
    elif defect == "oversize":
        record["returned_bytes"] = record["receipt"]["size"] = 101
    elif defect == "missing":
        reg["copies"].pop()
    elif defect == "wrong_restore":
        reg["recovered_sha256"] = "3" * 64
    elif defect == "different_drill":
        reg["recovered_archive_sha256"] = record["returned_sha256"]
    elif defect == "unknown":
        record["path"] = "forbidden"
    elif defect == "wrong_count":
        record["returned_bytes"] = 69
    elif defect == "bad_time":
        record["utc"] = reg["copies"][0]["utc"]
    elif defect == "boolean_size":
        record["returned_bytes"] = record["receipt"]["size"] = True
    elif defect == "version":
        reg["version"] = True
    elif defect == "zero_hash":
        record["source_sha256"] = record["receipt"]["content"] = "0" * 64
    assert rr.archive_issues(backup, reg, proof)


def test_gate_rejects_placeholder_ids_and_float_job_counts():
    meta = packet()
    gate = {
        "verified_windows": 28,
        "verified_daily": 7,
        "verified_weekly": 4,
        "blockers": [],
    }
    time = datetime.fromisoformat(meta["captured"])
    for change in [
        dict(checks=[17.0, 4]),
        dict(rollback_tree="0" * 40),
        dict(tree="0" * 40),
        dict(candidate="0" * 40, docker="0" * 40, ci="0" * 40),
    ]:
        assert not decide(meta | change, gate, time)["ready_for_review"]
