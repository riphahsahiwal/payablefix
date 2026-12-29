"""No workflow dispatch or network traffic. Exercise the exact scheduling rules."""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import monitor_silent as silent
import monitor_windows as windows

START = datetime(2026, 12, 19, 6, 17, tzinfo=UTC)
NOW = START + timedelta(hours=4)
TITLE = "PayableFix scheduled check v2"


def candidate(identity, minutes=0, outcome="success", **changes):
    t = START + timedelta(minutes=minutes)
    return {
        "id": identity,
        "event": "schedule",
        "run_attempt": 1,
        "created_at": t.isoformat(),
        "updated_at": (t + timedelta(minutes=1)).isoformat(),
        "display_title": TITLE,
        "conclusion": outcome,
    } | changes


def history(*runs):
    return {"total_count": len(runs), "workflow_runs": list(runs)}


def test_late_first_start_and_duplicate_run_are_not_two_probes():
    first, later = candidate(10, 180), candidate(11, 200)
    assert windows.should_probe(history(first), 10, NOW)
    assert windows.should_probe(history(later, first), 10, NOW)
    assert not windows.should_probe(history(later, first), 11, NOW)
    assert not windows.should_probe(
        history(later, candidate(5, 180, "failure")), 11, NOW
    )
    assert windows.should_probe(history(later, candidate(5, -1)), 11, NOW)
    assert windows.should_probe(
        history(later, candidate(5, 0, event="workflow_dispatch")), 11, NOW
    )
    assert not windows.should_probe(history(later, candidate(5, 200)), 11, NOW)


@pytest.mark.parametrize(
    "data",
    [
        history(),
        history(candidate(2, -2)),
        history(candidate(2, 242)),
        history(candidate(2, run_attempt=2)),
        history(candidate(2, display_title="wrong")),
        history(candidate(2), candidate(2)),
        {"total_count": 2, "workflow_runs": [candidate(2)]},
    ],
)
def test_uncertain_schedule_cannot_authorize_traffic(data):
    with pytest.raises(ValueError):
        windows.should_probe(data, 2, NOW)


def test_workflow_only_runs_probe_if_elected():
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/monitoring.yml").read_text(encoding="utf8")
    )
    assert workflow["run-name"] == TITLE
    assert workflow["jobs"]["probe"]["needs"] == "window"
    assert "needs.window.outputs.probe == 'yes'" in workflow["jobs"]["probe"]["if"]
    assert "workflow_dispatch" in workflow["jobs"]["probe"]["if"]
    assert workflow["permissions"] == {"contents": "read"}
    assert "github.run_attempt == 1" in workflow["jobs"]["probe"]["if"]
    assert "PROBE_DEADLINE" in workflow["jobs"]["probe"]["steps"][0]["run"]
    assert "monitor_windows.py --select-run" in str(workflow["jobs"]["window"])


def test_selection_emits_only_a_decision_and_fixed_utc_deadline(monkeypatch, capsys):
    monkeypatch.setattr(windows.time, "sleep", lambda seconds: None)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return NOW

    monkeypatch.setattr(windows, "datetime", Clock)
    monkeypatch.setattr(
        windows, "fetch_schedule", lambda now: history(candidate(3), candidate(4, 180))
    )
    for n, expected in ((3, "yes"), (4, "no")):
        monkeypatch.setattr(sys, "argv", ["monitor_windows.py", "--select-run", str(n)])
        assert windows.main() == 0
        deadline = int((START + timedelta(hours=6)).timestamp())
        assert capsys.readouterr().out.splitlines() == [
            f"probe={expected}",
            f"deadline={deadline}",
        ]
    monkeypatch.setattr(sys, "argv", ["monitor_windows.py", "--select-run", "5"])
    assert windows.main() == 2 and not capsys.readouterr().out


@pytest.mark.parametrize("earlier,expected", [(False, True), (True, False)])
def test_selection_waits_for_github_index_and_rechecks_all_starts(
    monkeypatch, earlier, expected
):
    first = [candidate(3)] if earlier else []
    responses = iter(
        [history(*first), history(*first), history(*first, candidate(4, 180))]
    )
    sleeps = []
    monkeypatch.setattr(windows, "fetch_schedule", lambda now: next(responses))
    monkeypatch.setattr(windows.time, "sleep", sleeps.append)
    assert windows.select_run(4, lambda: NOW) == (expected, START + windows.INTERVAL)
    assert sleeps == [5, 15]


def test_selection_never_retries_rate_limit_or_partial_history(monkeypatch):
    monkeypatch.setattr(windows.time, "sleep", lambda _: pytest.fail("retried"))

    def limited(now):
        raise windows.HTTPError("https://example.invalid", 429, "limited", {}, None)

    monkeypatch.setattr(windows, "fetch_schedule", limited)
    with pytest.raises(windows.HTTPError):
        windows.select_run(4, lambda: NOW)
    monkeypatch.setattr(
        windows, "fetch_schedule", lambda now: dict(history(), total_count=1)
    )
    with pytest.raises(ValueError):
        windows.select_run(4, lambda: NOW)


def test_wait_cannot_authorize_a_different_window(monkeypatch):
    deadline = START + windows.INTERVAL
    times = iter(
        [deadline - timedelta(seconds=7), deadline - timedelta(seconds=6), deadline]
    )
    monkeypatch.setattr(windows, "fetch_schedule", lambda now: history())
    monkeypatch.setattr(windows.time, "sleep", lambda _: None)
    with pytest.raises(ValueError):
        windows.select_run(4, lambda: next(times))


def limited(root):
    p = root / "observations"
    p.mkdir()
    (p / "20261219T0617Z.json").write_text(
        json.dumps(
            {
                "start": START.isoformat(),
                "checked_utc": (START + timedelta(hours=3)).isoformat(),
                "result": "failed",
                "login": "ok",
                "login_http": 200,
                "login_ms": 300,
                "health": "rate_limited",
                "health_http": 429,
                "health_ms": 501,
            }
        ),
        encoding="utf8",
    )


def check(root, now, runs):
    silent.poll(
        root,
        now,
        fetch=lambda _: history(*runs),
        observe=lambda *_: pytest.fail("no site request"),
    )
    return silent.watch.load_state(root), (root / "status.html").read_text(
        encoding="utf8"
    )


def test_noop_after_failed_sample_never_establishes_recovery_even_after_rollover(
    tmp_path,
):
    limited(tmp_path)
    original = [candidate(1), candidate(2, 215)]
    state, page = check(tmp_path, NOW, original)
    assert state["kind"] == "fallback_failed"
    assert "HTTP 429" in page and "API health is unknown" in page
    state, page = check(tmp_path, NOW + timedelta(hours=3), original)
    assert state["kind"] == "fallback_failed"
    assert state["latest"] == "success" and state["successful"] == 1
    state, page = check(
        tmp_path, NOW + timedelta(hours=3, minutes=30), original + [candidate(3, 390)]
    )
    assert state["kind"] == "recovered"
    assert "API health is unknown" not in page and "HTTP 429" in page


def test_active_failure_is_separate_from_28_closed_windows(tmp_path):
    closed = [candidate(i, -360 * i) for i in range(1, 29)]
    state, page = check(tmp_path, NOW, closed + [candidate(60, 1, "failure")])
    assert state["current"] == "failed" and state["latest"] == "success"
    assert state["successful"] == 28 and state["issues"] == []
    assert state["kind"] == "failed" and "Scheduled check failed" in page


def test_earliest_possible_recovery_requires_28_closed_windows(tmp_path):
    # First check was missed, then 27 successes. The open slot is still pending.
    state, page = check(
        tmp_path,
        START + timedelta(minutes=20),
        [candidate(i, -360 * i) for i in range(1, 28)],
    )
    assert state["successful"] == 27
    assert "1 more successful window" in page and "19 Dec 2026 · 5:17 PM" in page
    assert "No gaps recorded" not in page


def test_scheduled_requests_end_before_the_first_possible_desktop_sample(
    monkeypatch, capsys
):
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/monitoring.yml").read_text(encoding="utf8")
    )
    assert "--handoff" in str(workflow["jobs"]["window"])
    monkeypatch.setattr(
        sys, "argv", ["monitor_windows.py", "--select-run", "3", "--handoff"]
    )

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return START

    monkeypatch.setattr(windows, "datetime", Clock)
    end = START + timedelta(hours=6)
    monkeypatch.setattr(windows, "select_run", lambda *_: (True, end))
    assert windows.main() == 0
    cutoff = int((START + timedelta(hours=3)).timestamp())
    assert capsys.readouterr().out.splitlines() == ["probe=yes", f"deadline={cutoff}"]


def test_backup_trigger_leaves_time_before_local_fallback():
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/monitoring.yml").read_text(encoding="utf8")
    )
    assert workflow[True]["schedule"] == [
        {"cron": "17 */6 * * *"},
        {"cron": "37 0,6,12,18 * * *"},
        {"cron": "57 0,6,12,18 * * *"},
    ]
    assert "PROBE_DEADLINE" in workflow["jobs"]["probe"]["env"]


@pytest.mark.parametrize("mask", range(8))
def test_three_opportunities_still_authorize_at_most_one_probe(mask):
    rows = [candidate(11 + i, t) for i, t in enumerate((0, 20, 40)) if mask & (1 << i)]
    snapshot = history(*reversed(rows))
    winners = [r for r in rows if windows.should_probe(snapshot, r["id"], NOW)]
    assert winners == rows[:1]
    if rows:
        rows[0]["conclusion"] = "failure"
        assert windows.windows(rows, START, 1)[0]["status"] == "failed"
    else:
        assert windows.windows(rows, START, 1)[0]["status"] == "missed"


def test_diagnostic_is_separate_from_scheduled_recovery(tmp_path):
    limited(tmp_path)
    f = tmp_path / "health-confirmation.json"

    def record(when, **extra):
        f.write_text(
            json.dumps(
                {"checked_utc": when.isoformat(), "status": 200, "validation": "ok"}
                | extra
            )
        )
        state, page = check(tmp_path, NOW, [])
        assert state["kind"] == "fallback_failed" and state["successful"] == 0
        assert "HTTP 429" in page and "PRIVATE-SENTINEL" not in page
        return page

    valid = NOW - timedelta(minutes=2)
    assert "One-time API check passed" in record(valid)
    for at in (START, START + timedelta(hours=3), NOW + timedelta(hours=1)):
        assert "One-time API check passed" not in record(at)
    assert "One-time API check passed" not in record(valid, status=429)
    assert "One-time API check passed" not in record(
        valid, validation="PRIVATE-SENTINEL"
    )
    state, page = check(tmp_path, NOW, [candidate(61, 235)])
    assert "One-time API check passed" not in page
    assert state["current"] == "success"


def test_cooldown_visible_without_manufacturing_coverage(tmp_path):
    limited(tmp_path)
    (tmp_path / "health-wait.json").write_text(
        json.dumps(
            {
                "observed_utc": (NOW - timedelta(minutes=59)).isoformat(),
                "until_utc": (NOW + timedelta(hours=7)).isoformat(),
                "origin_header": False,
            }
        )
    )
    state, page = check(tmp_path, NOW, [])
    assert state["kind"] == "fallback_failed" and state["successful"] == 0
    assert "Retry-After" in page and "10:17 PM" in page
    assert (
        "Retry-After"
        not in check(tmp_path, NOW + timedelta(hours=8), [candidate(65, 660)])[1]
    )


def test_wait_written_during_the_poll_can_be_rendered(tmp_path):
    limited(tmp_path)
    (tmp_path / "health-wait.json").write_text(
        json.dumps(
            {
                "observed_utc": (NOW + timedelta(seconds=8)).isoformat(),
                "until_utc": (NOW + timedelta(hours=7)).isoformat(),
                "origin_header": True,
            }
        )
    )
    _, page = check(tmp_path, NOW, [])
    assert "Retry-After" in page and "needs review" not in page


def test_invalid_diagnostic_file_does_not_change_the_incident(tmp_path):
    limited(tmp_path)
    (tmp_path / "health-confirmation.json").write_text("malformed")
    state, page = check(tmp_path, NOW, [])
    assert state["kind"] == "fallback_failed"
    assert "API health is unknown" in page


def test_window_uses_actions_read_only_for_its_selection_step():
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/monitoring.yml").read_text(encoding="utf8")
    )
    window = workflow["jobs"]["window"]
    assert window["permissions"] == {"contents": "read", "actions": "read"}
    selector = next(s for s in window["steps"] if s.get("id") == "select")
    assert selector["env"] == {"PF_SCHEDULE_READ": "$" + "{{ github.token }}"}
    assert "PF_SCHEDULE_READ" not in str(workflow["jobs"]["probe"])
    assert "github.token" not in selector["run"]
    assert window["steps"][0]["with"]["persist-credentials"] is False


def test_failed_selection_reports_only_safe_diagnostics(monkeypatch, capsys):
    def unavailable(now):
        raise windows.HTTPError("https://example.invalid", 403, "SENSITIVE", {}, None)

    monkeypatch.setattr(windows, "fetch_schedule", unavailable)
    monkeypatch.setattr(sys, "argv", ["monitor_windows.py", "--select-run", "3"])
    assert windows.main() == 2
    output = capsys.readouterr()
    assert not output.out and "HTTP 403" in output.err
    assert "SENSITIVE" not in output.err and "https:" not in output.err


def test_private_read_passes_only_through_selection(monkeypatch):
    calls = []

    def fetch(now, *, selector_token=None):
        calls.append(selector_token)
        return history(candidate(4, 180))

    monkeypatch.setattr(windows, "fetch_schedule", fetch)
    monkeypatch.setenv("PF_SCHEDULE_READ", "synthetic")
    assert windows.select_run(4, lambda: NOW)[0]
    assert calls == ["synthetic"]
    monkeypatch.setenv("PF_SCHEDULE_READ", "")
    with pytest.raises(ValueError):
        windows.select_run(4, lambda: NOW)
    assert calls == ["synthetic"]


def test_dispatch_records_three_reviewer_timings_on_both_schemas():
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf8")
    )
    timings = next(
        s
        for s in workflow["jobs"]["api"]["steps"]
        if "trial-performance" in s.get("run", "")
    )
    assert timings["if"] == "github.event_name == 'workflow_dispatch'"
    assert (
        "test_concurrent_trial_reviews_keep_files_feedback_and_revocation_separate"
        in (ROOT / "Makefile").read_text(encoding="utf8")
    )


@pytest.mark.parametrize(
    "minute,outcome,allowed",
    [
        (179, "failure", False),
        (180, "failure", True),
        (215, "failure", True),
        (215, "success", False),
        (214, None, False),
    ],
)
def test_desktop_only_after_proven_late_failure(tmp_path, minute, outcome, allowed):
    calls = []
    row = candidate(
        101,
        minute,
        outcome,
        path=".github/workflows/monitoring.yml",
        head_branch="main",
    )
    silent.watch.check(
        tmp_path,
        NOW,
        fetch=lambda _: history(row),
        observe=lambda *args: calls.append(1),
        silent=True,
    )
    assert calls == ([1] if allowed else [])
    assert (
        windows.windows([row], START, 1)[0]["status"] != "success"
        or outcome == "success"
    )


def test_late_duplicate_cannot_unlock_an_early_failure(tmp_path):
    calls = []
    early = candidate(9, 40, "failure")
    late = candidate(
        10, 215, "failure", path=".github/workflows/monitoring.yml", head_branch="main"
    )
    silent.watch.check(
        tmp_path,
        NOW,
        fetch=lambda _: history(late, early),
        observe=lambda *args: calls.append(1),
        silent=True,
    )
    assert calls == []


@pytest.mark.parametrize("seconds,expected", [(121, 0), (120, 2), (0, 2), (-1, 2)])
def test_handoff_does_not_start_two_site_checks_without_time(
    monkeypatch, capsys, seconds, expected
):
    cutoff = START + timedelta(hours=3)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cutoff - timedelta(seconds=seconds)

    monkeypatch.setattr(windows, "datetime", Clock)
    monkeypatch.setattr(windows, "fetch_schedule", lambda now: history(candidate(3)))
    monkeypatch.setattr(
        sys, "argv", ["monitor_windows.py", "--select-run", "3", "--handoff"]
    )
    assert windows.main() == expected
    message = capsys.readouterr()
    if expected:
        assert not message.out and "handoff" in message.err
    else:
        assert "probe=yes" in message.out


def test_late_duplicate_stays_skipped_without_invalidating_earlier_success(
    monkeypatch, capsys
):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return NOW

    monkeypatch.setattr(windows, "datetime", Clock)
    monkeypatch.setattr(
        windows, "fetch_schedule", lambda now: history(candidate(3), candidate(4, 210))
    )
    monkeypatch.setattr(
        sys, "argv", ["monitor_windows.py", "--select-run", "4", "--handoff"]
    )
    assert windows.main() == 0 and "probe=no" in capsys.readouterr().out
