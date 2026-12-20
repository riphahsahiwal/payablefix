"""Check release evidence offline, including green runs with no actual probe."""

import sys
from datetime import UTC, datetime, timedelta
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
    run = dict(
        id=31,
        created_at=START.isoformat(),
        head_sha="a" * 40,
        event="schedule",
        run_attempt=1,
        updated_at=(START + timedelta(minutes=5)).isoformat(),
        display_title=windows.GUARDED,
        conclusion="success",
    )
    finished = dict(
        status="completed",
        conclusion="success",
        started_at=(START + timedelta(minutes=1)).isoformat(),
        completed_at=(START + timedelta(minutes=3)).isoformat(),
    )
    job = dict(
        run_id=31,
        run_attempt=1,
        name=PROBE["name"],
        head_sha=run["head_sha"],
        head_branch="main",
        **finished,
        steps=[dict(name=s["name"], **finished) for s in PROBE["steps"]],
    )
    return run, job


def check(run, jobs):
    history = dict(total_count=1, workflow_runs=[run])
    result = evidence.verify_week(
        history, END, lambda _: dict(total_count=len(jobs), jobs=jobs)
    )
    assert len(result) == 28
    assert all(r["status"] == "missed" for r in result[:-1])
    return result[-1]["status"]


def test_probe_matches_current_workflow_on_first_attempt():
    run, job = sample()
    assert check(run, [dict(name="window"), job]) == "success"
    run.pop("display_title")
    assert check(run, [job]) == "success"


@pytest.mark.parametrize(
    "change",
    [
        dict(run_id=32),
        dict(run_attempt=2),
        dict(head_branch="feature"),
        dict(head_sha="b" * 40),
        dict(status="queued"),
        dict(conclusion="skipped"),
        dict(started_at=(START - timedelta(seconds=1)).isoformat()),
        dict(completed_at=END.isoformat()),
        dict(steps=[]),
    ],
)
def test_green_wrapper_cannot_stand_in_for_a_probe(change):
    run, job = sample()
    assert check(run, [job | change]) == "unverified"


@pytest.mark.parametrize("step", range(3))
@pytest.mark.parametrize(
    "change",
    [
        dict(name="missing"),
        dict(conclusion="skipped"),
        dict(status="in_progress"),
        dict(started_at=START.isoformat()),
        dict(completed_at=END.isoformat()),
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
    history = dict(total_count=2, workflow_runs=[second, run])
    calls = []

    def fetch(run_id):
        calls.append(run_id)
        return dict(total_count=2, jobs=[job])  # incomplete

    assert evidence.verify_week(history, END, fetch)[-1]["status"] == "unverified"
    run["conclusion"] = "failure"
    assert evidence.verify_week(history, END, fetch)[-1]["status"] == "failed"
    assert calls == [31]
