"""Check release evidence offline, including green runs with no actual probe."""

import gzip
import json
import sys
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import monitor_evidence as evidence
import monitor_windows as windows

START = datetime(2026, 12, 19, 6, 17, tzinfo=UTC)
END = START + windows.INTERVAL
PROBE = yaml.safe_load(
    (ROOT / ".github/workflows/monitoring.yml").read_text(encoding="utf8")
)["jobs"]["probe"]


def sample():
    run = {
        "id": 31,
        "created_at": START.isoformat(),
        "head_sha": "a" * 40,
        "event": "schedule",
        "run_attempt": 1,
        "updated_at": (START + timedelta(minutes=5)).isoformat(),
        "display_title": windows.GUARDED,
        "conclusion": "success",
    }
    finished = {
        "status": "completed",
        "conclusion": "success",
        "started_at": (START + timedelta(minutes=1)).isoformat(),
        "completed_at": (START + timedelta(minutes=3)).isoformat(),
    }
    job = dict(
        run_id=31,
        run_attempt=1,
        name=PROBE["name"],
        head_sha=run["head_sha"],
        head_branch="main",
        **finished,
        steps=[
            dict(
                finished,
                name=s["name"],
                number=i,
                started_at=(START + timedelta(seconds=60 + i * 10)).isoformat(),
                completed_at=(START + timedelta(seconds=65 + i * 10)).isoformat(),
            )
            for i, s in enumerate(PROBE["steps"], 1)
        ],
    )
    return run, job


def check(run, jobs):
    history = {"total_count": 1, "workflow_runs": [run]}
    result = evidence.verify_week(
        history, END, lambda _: {"total_count": len(jobs), "jobs": jobs}
    )
    assert len(result) == 28
    assert all(r["status"] == "missed" for r in result[:-1])
    return result[-1]["status"]


def test_probe_matches_current_workflow_on_first_attempt():
    run, job = sample()
    assert check(run, [{"name": "window"}, job]) == "success"
    run.pop("display_title")
    assert check(run, [job]) == "success"


@pytest.mark.parametrize(
    "change",
    [
        {"run_id": 32},
        {"run_attempt": 2},
        {"head_branch": "feature"},
        {"head_sha": "b" * 40},
        {"status": "queued"},
        {"conclusion": "skipped"},
        {"started_at": (START - timedelta(seconds=1)).isoformat()},
        {"completed_at": END.isoformat()},
        {"steps": []},
    ],
)
def test_green_wrapper_cannot_stand_in_for_a_probe(change):
    run, job = sample()
    assert check(run, [job | change]) == "unverified"


@pytest.mark.parametrize("step", range(3))
@pytest.mark.parametrize(
    "change",
    [
        {"name": "missing"},
        {"conclusion": "skipped"},
        {"status": "in_progress"},
        {"started_at": START.isoformat()},
        {"completed_at": END.isoformat()},
    ],
)
def test_each_required_step_must_pass_inside_job(step, change):
    run, job = sample()
    job["steps"][step].update(change)
    assert check(run, [job]) == "unverified"


def test_missing_or_ambiguous_evidence_is_never_success():
    run, job = sample()
    assert check(run, []) == check(run, [job, job]) == "unverified"
    job["steps"].append(job["steps"][0])
    assert check(run, [job]) == "unverified"


def test_no_extra_lookups_for_guarded_duplicates_or_red_windows():
    run, job = sample()
    second = dict(run, id=32)
    history = {"total_count": 2, "workflow_runs": [second, run]}
    calls = []

    def fetch(run_id):
        calls.append(run_id)
        return {"total_count": 2, "jobs": [job]}  # incomplete

    assert evidence.verify_week(history, END, fetch)[-1]["status"] == "unverified"
    run["conclusion"] = "failure"
    assert evidence.verify_week(history, END, fetch)[-1]["status"] == "failed"
    assert calls == [31]


def test_rolling_target_uses_last_gap_and_closed_windows_only():
    slots = [
        {"start": (END - (28 - i) * windows.INTERVAL).isoformat(), "status": "success"}
        for i in range(28)
    ]
    assert evidence.progress(slots)["remaining"] == 0
    slots[21]["status"] = "unverified"
    slots[0]["status"] = "missed"
    p = evidence.progress(slots)
    assert p["consecutive"] == 6 and p["remaining"] == 22
    assert p["earliest_clean_utc"] == (END + 22 * windows.INTERVAL).isoformat()
    assert p["by_status"] == {"unverified": 1, "missed": 1, "success": 26}
    with pytest.raises(ValueError):
        evidence.progress(slots[:-1])


def test_impossible_probe_step_order_never_receives_credit():
    run, job = sample()
    names = {s["name"]: s for s in job["steps"]}
    names[evidence.STEPS[1]]["number"] = 1
    assert check(run, [job]) == "unverified"


def test_interrupted_history_keeps_verified_windows_and_stops_requests():
    run, job = sample()
    runs = [run]
    for delta in (1, 2):
        runs.append(
            dict(
                run,
                id=31 - delta,
                created_at=(START - delta * windows.INTERVAL).isoformat(),
                updated_at=(
                    START - delta * windows.INTERVAL + timedelta(minutes=4)
                ).isoformat(),
            )
        )
    calls = []

    def fetch(identity):
        calls.append(identity)
        if identity != 31:
            raise TimeoutError("private network details")
        return {"total_count": 1, "jobs": [job]}

    slots = evidence.verify_week({"total_count": 3, "workflow_runs": runs}, END, fetch)
    assert calls == [31, 30]
    assert [s["status"] for s in slots[-3:]] == ["unverified", "unverified", "success"]
    assert evidence.progress(slots)["consecutive"] == 1
    assert "private" not in str(slots)


@pytest.mark.parametrize(
    "fault", ["range", "length", "status", "cut-gzip", "oversized-gzip", None]
)
def test_job_transfer_requires_whole_bounded_response(monkeypatch, fault):
    """A partial HTTP body can still contain well-formed JSON."""
    run, job = sample()
    doc = json.dumps({"total_count": 1, "jobs": [job]}).encode()
    if fault == "oversized-gzip":
        doc += b" " * evidence.LIMIT
    compressed = fault in ("oversized-gzip", "cut-gzip", None)
    body = gzip.compress(doc) if compressed else doc
    if fault == "cut-gzip":
        body = body[:-4]
    calls = []

    class Transport:
        def open(self, request, timeout):
            calls.append(request.full_url)
            res = BytesIO(body)
            res.status = 206 if fault == "status" else 200
            res.headers = {"Content-Length": str(len(body) + int(fault == "length"))}
            if compressed:
                res.headers["Content-Encoding"] = "gzip"
            if fault == "range":
                res.headers["Content-Range"] = "bytes 0-10/40"
            return res

    monkeypatch.setattr(evidence, "build_opener", lambda *_: Transport())
    week = evidence.verify_week({"total_count": 1, "workflow_runs": [run]}, END)
    assert week[-1]["status"] == ("success" if fault is None else "unverified")
    assert calls == [f"{evidence.JOBS}/31/attempts/1/jobs?per_page=10"]


def test_guarded_probe_steps_must_finish_before_desktop_handoff():
    run, job = sample()
    cutoff = START + windows.INTERVAL / 2
    run["updated_at"] = job["completed_at"] = (
        cutoff + timedelta(minutes=1)
    ).isoformat()
    job["steps"][-1]["completed_at"] = cutoff.isoformat()
    assert check(run, [job]) == "unverified"
    job["steps"][-1]["completed_at"] = (cutoff - timedelta(seconds=1)).isoformat()
    assert check(run, [job]) == "success"


@pytest.mark.parametrize(
    "outcome,delay", [("failure", 29), ("cancelled", 29), ("success", 0), (None, 0)]
)
def test_open_probe_cannot_hide_incident_or_fill_closed_windows(outcome, delay):
    import launch_review

    run, _ = sample()
    run["conclusion"] = outcome
    now = START + timedelta(minutes=9)
    slots = [
        {"start": (START - windows.INTERVAL * i).isoformat(), "status": "success"}
        for i in range(28, 0, -1)
    ]
    report = evidence.report_for(
        slots, [run], now, fetch=lambda _: {"total_count": 1, "jobs": [sample()[1]]}
    )
    assert report["verified"] == 28
    assert report["outlook_utc"] == (START + delay * windows.INTERVAL).isoformat()
    assert ("open_incident" in launch_review._monitor_checks(report, now)) == bool(
        delay
    )
    if delay:
        report["outlook_utc"] = START.isoformat()
        with pytest.raises(ValueError):
            launch_review._monitor_checks(report, now)


def test_report_retains_failed_handoff_when_green_probe_finishes_after_cutoff():
    import launch_review

    run, job = sample()
    cutoff = START + windows.INTERVAL / 2
    run["updated_at"] = job["completed_at"] = cutoff.isoformat()
    job["steps"][-1]["completed_at"] = cutoff.isoformat()
    slots = [
        {"start": (START - windows.INTERVAL * i).isoformat(), "status": "success"}
        for i in range(28, 0, -1)
    ]
    now = cutoff + timedelta(minutes=4)
    report = evidence.report_for(
        slots, [run], now, fetch=lambda _: {"total_count": 1, "jobs": [job]}
    )
    assert report["open_window"]["status"] == "unverified"
    assert "open_incident" in launch_review._monitor_checks(report, now)
    assert report["outlook_utc"] == (START + 29 * windows.INTERVAL).isoformat()


def test_no_job_request_for_failed_or_pending_open_window():
    run, _ = sample()
    slots = [
        {"start": (START - windows.INTERVAL * i).isoformat(), "status": "success"}
        for i in range(28, 0, -1)
    ]
    for outcome in ["failure", None]:
        run["conclusion"] = outcome
        evidence.report_for(
            slots,
            [run],
            START + timedelta(minutes=8),
            fetch=lambda _: pytest.fail("extra fetch"),
        )
