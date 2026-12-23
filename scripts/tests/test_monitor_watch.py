"""No live requests, task registration or desktop access in these tests."""

import json
import sys
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import monitor_watch as watch
import monitor_windows as monitor

END = datetime(2026, 12, 19, 6, 17, tzinfo=UTC)
NOW = END + timedelta(minutes=40)


def record(index, **changes):
    at = END + timedelta(hours=(index - 28) * 6)
    return {
        "id": 100 + index,
        "event": "schedule",
        "head_branch": "main",
        "path": ".github/workflows/monitoring.yml",
        "run_attempt": 1,
        "status": "completed",
        "created_at": at.isoformat(),
        "updated_at": (at + timedelta(minutes=1)).isoformat(),
        "conclusion": "success",
        **changes,
    }


def history():
    return {"total_count": 28, "workflow_runs": [record(i) for i in range(28)]}


def test_history_rejects_duplicate_ids_bad_time_manual_retry_and_count():
    for patch in [
        {"id": 100},
        {"created_at": "2026-12-18T03:00:00"},
        {"run_attempt": 0},
        {"id": None},
    ]:
        data = history()
        data["workflow_runs"][1].update(patch)
        with pytest.raises(ValueError):
            monitor.latest_week(data, NOW)
    data = history()
    data["workflow_runs"][0].update(event="workflow_dispatch")
    data["workflow_runs"][1].update(run_attempt=2)
    data["workflow_runs"][2].update(updated_at=NOW.isoformat())
    data["workflow_runs"][3].update(conclusion="cancelled")
    result = monitor.latest_week(data, NOW)
    assert [w["status"] for w in result[:4]] == ["missed", "retried", "late", "failed"]
    data["total_count"] = 27
    with pytest.raises(ValueError):
        monitor.latest_week(data, NOW)


class Reply(BytesIO):
    def __init__(self, data, when=NOW):
        super().__init__(json.dumps(data).encode())
        self.headers = {"Date": format_datetime(when, usegmt=True)}


def test_public_read_starts_on_first_required_day_without_credentials():
    def request(req, timeout):
        assert req.full_url.startswith(
            "https://api.github.com/repos/riphahsahiwal/payablefix/actions/workflows/monitoring.yml/runs?"
        )
        assert "2026-12-12" in req.full_url and "event=schedule" in req.full_url
        assert (
            "Authorization" not in req.headers
            and req.get_method() == "GET"
            and timeout <= 30
        )
        return Reply(history())

    assert monitor.fetch_schedule(NOW, request) == history()


@pytest.mark.parametrize("minute", [0, 16, 17, 18])
@pytest.mark.parametrize("hour", [0, 6, 12, 18, 23])
def test_full_schedule_fits_one_page_and_keeps_the_oldest_slot(hour, minute):
    from urllib.parse import parse_qs, urlsplit

    now = NOW.replace(hour=hour, minute=minute)
    first = monitor.window_start(now) - 28 * monitor.INTERVAL

    def request(req, timeout):
        query = parse_qs(urlsplit(req.full_url).query)
        assert query["created"] == [f">={first.date()}"]
        rows = []
        for i in range(-4, 29):
            for offset in (0, 86, 140):
                at = first + i * monitor.INTERVAL + timedelta(minutes=offset)
                if first.date() <= at.date() and at < now:
                    rows.append(
                        record(
                            len(rows),
                            display_title=monitor.GUARDED,
                            created_at=at.isoformat(),
                            updated_at=at.isoformat(),
                        )
                    )
        assert len(rows) <= int(query["per_page"][0]) == 100
        return Reply({"workflow_runs": rows, "total_count": len(rows)}, now)

    actual = monitor.latest_week(monitor.fetch_schedule(now, request), now)
    assert len(actual) == 28 and all(r["status"] == "success" for r in actual)


@pytest.mark.parametrize(
    "patch",
    [
        {"event": "workflow_dispatch"},
        {"head_branch": "other"},
        {"path": "other"},
        {"created_at": (NOW + timedelta(hours=2)).isoformat()},
        {"status": "completed", "conclusion": None},
        {"status": "in_progress", "conclusion": "success"},
        {"updated_at": "2020-01-01T00:00:00Z"},
    ],
)
def test_foreign_or_inconsistent_api_response_cannot_pass(patch):
    data = history()
    data["workflow_runs"][0].update(patch)
    with pytest.raises(ValueError):
        monitor.fetch_schedule(NOW, lambda *a, **k: Reply(data))


@pytest.mark.parametrize(
    "mode", ["stale", "oversized", "truncated", "duplicate", "rate-limited"]
)
def test_incomplete_or_stale_api_read_is_unverified(mode):
    data = history()
    if mode == "truncated":
        data["total_count"] += 1
    if mode == "duplicate":
        data["workflow_runs"][1]["id"] = 100
    calls = []

    def request(*args, **kwargs):
        calls.append(1)
        if mode == "rate-limited":
            raise HTTPError("test", 403, "limited", {}, None)
        if mode == "oversized":
            return Reply("x" * 2_100_000)
        return Reply(data, NOW - timedelta(hours=1) if mode == "stale" else NOW)

    with pytest.raises((ValueError, HTTPError)):
        monitor.fetch_schedule(NOW, request)
    assert len(calls) == 1


def test_deadline_is_in_utc_and_a_failure_cannot_be_diluted():
    data = history()
    data["workflow_runs"][-1]["conclusion"] = "failure"
    data["workflow_runs"].append(record(28))
    data["total_count"] += 1
    report = monitor.latest_week(data, NOW)
    assert report[-1]["status"] == "failed"
    assert len(report) == 28


def test_watch_alert_recovery_and_catchup(tmp_path):
    notices = []

    def notify(kind, message):
        notices.append(kind)
        return "acknowledged"

    def check(data, now=NOW):
        return watch.check(tmp_path, now, lambda _: data, notify)

    data = history()
    assert check(data) == 0 and not notices
    data["workflow_runs"][-1]["conclusion"] = "failure"
    assert check(data) == 1 and notices == ["failed"]
    assert check(data) == 1 and notices == ["failed"]
    data["workflow_runs"].append(record(28))
    data["total_count"] += 1
    assert check(data, NOW + timedelta(hours=6)) == 1
    assert notices == ["failed", "recovered"]
    assert watch.load_state(tmp_path)["successful"] == 27
    assert check(data, NOW + timedelta(hours=18)) == 1
    assert notices[-1] == "missed"
    assert check(data, NOW + timedelta(hours=18)) == 1 and len(notices) == 3


def test_watch_reports_open_failure_stale_and_retried_checks(tmp_path):
    notices = []

    def notify(kind, message):
        notices.append(kind)
        return "acknowledged"

    data = history()
    data["workflow_runs"].append(record(28, conclusion="failure"))
    data["total_count"] += 1
    assert watch.check(tmp_path, NOW, lambda _: data, notify) == 1
    assert notices == ["failed"]
    data["workflow_runs"][-1] = record(28, run_attempt=2)
    assert watch.check(tmp_path, NOW, lambda _: data, notify) == 1
    assert notices[-1] == "retried"


def test_network_failure_redacted_ack_rearm_and_recovery(tmp_path):
    messages = []

    def notify(kind, message):
        messages.append((kind, message))
        return "timed_out"

    def offline(_):
        raise URLError("do-not-log-this")

    for hours in [0, 1, 6]:
        assert watch.check(tmp_path, NOW + timedelta(hours=hours), offline, notify) == 2
    assert [n[0] for n in messages] == ["unverified", "unverified"]
    assert "do-not-log-this" not in repr(messages) + repr(watch.load_state(tmp_path))
    data = history()
    data["workflow_runs"].append(record(28))
    data["total_count"] += 1
    assert watch.check(tmp_path, NOW + timedelta(hours=7), lambda _: data, notify) == 0
    assert messages[-1][0] == "recovered"


def test_broken_delivery_is_retried_and_never_counts_as_acknowledged(tmp_path):
    def bad_notify(*_):
        raise RuntimeError("private")

    data = history()
    data["workflow_runs"][-1]["conclusion"] = "cancelled"
    assert watch.check(tmp_path, NOW, lambda _: data, bad_notify) == 2
    assert watch.load_state(tmp_path)["delivery"] == "error"
    seen = []
    watch.check(
        tmp_path, NOW, lambda _: data, lambda k, _: seen.append(k) or "acknowledged"
    )
    assert seen == ["failed"]


def test_test_alert_cannot_clear_real_incident(tmp_path):
    def fail(_):
        raise OSError()

    watch.check(tmp_path, NOW, fail, lambda *_: "acknowledged")
    before = watch.load_state(tmp_path)
    assert watch.test_alert(tmp_path, lambda *_: "timed_out") == "timed_out"
    assert watch.load_state(tmp_path) == before


def test_old_success_after_failed_rerun_does_not_look_recovered(tmp_path):
    data = history()
    data["workflow_runs"].append(record(28, conclusion="failure"))
    data["total_count"] += 1
    seen = []

    def notify(kind, _):
        seen.append(kind)
        return "acknowledged"

    watch.check(tmp_path, NOW, lambda _: data, notify)
    data["workflow_runs"][-1] = record(
        28, run_attempt=2, status="in_progress", conclusion=None
    )
    watch.check(tmp_path, NOW, lambda _: data, notify)
    assert "recovered" not in seen


def test_previous_issues_do_not_mask_an_unseen_gap_after_wake(tmp_path):
    data = history()
    seen = []

    def notify(kind, _):
        seen.append(kind)
        return "acknowledged"

    watch.check(tmp_path, NOW, lambda _: data, notify)
    data["workflow_runs"].append(record(29))
    data["total_count"] += 1
    assert watch.check(tmp_path, NOW + timedelta(hours=12), lambda _: data, notify) == 1
    assert seen == ["catchup"]


def test_inconsistent_snapshot_is_rejected():
    data = history()
    data["workflow_runs"][0].update(status="unknown", conclusion=None)
    with pytest.raises(ValueError):
        monitor.fetch_schedule(NOW, lambda *a, **k: Reply(data))


def test_redirect_refused():
    assert (
        monitor._NoRedirect().redirect_request(
            None, None, 302, "", {}, "https://other.invalid"
        )
        is None
    )


def test_transient_transport_failure_retries_once(monkeypatch):
    attempts = []
    monkeypatch.setattr(monitor.time, "sleep", lambda _: None)

    def fail(*a, **k):
        attempts.append(1)
        raise URLError("offline")

    with pytest.raises(URLError):
        monitor.fetch_schedule(NOW, fail)
    assert len(attempts) == 2


@pytest.mark.parametrize("action", ["acknowledged", "dismissed", "timed_out", "error"])
def test_new_test_invalidates_stale_receipt_before_popup(tmp_path, action):
    watch.test_alert(tmp_path, lambda *_: "acknowledged")
    path = tmp_path / "test-alert.json"
    pending = []

    def notice(kind, message):
        pending.append((kind, message, json.loads(path.read_text())))
        if action == "error":
            raise RuntimeError("private")
        return action

    assert watch.test_alert(tmp_path, notice) == action
    kind, message, state = pending[0]
    assert kind == "test" and "10 minutes" in message
    assert state["delivery"] == "pending"
    result = json.loads(path.read_text())
    assert result["started_utc"] == state["started_utc"]
    assert result["delivery"] == action and "private" not in path.read_text()
    assert result["received"] is (action == "acknowledged")


def test_failed_or_unacknowledged_catchup_is_retried(tmp_path):
    data = history()
    assert watch.check(tmp_path, NOW, lambda _: data) == 0
    data["workflow_runs"].append(record(29))
    data["total_count"] += 1
    notices = []

    def notice(kind, _):
        notices.append(kind)
        return "timed_out" if len(notices) == 1 else "acknowledged"

    for minutes in (0, 30, 60, 90):
        watch.check(
            tmp_path, NOW + timedelta(hours=12, minutes=minutes), lambda _: data, notice
        )
    assert notices == ["catchup", "catchup"]


def test_unread_gap_retries_before_next_window(tmp_path):
    data = history()
    data["workflow_runs"].pop()
    data["total_count"] -= 1
    seen = []
    for minutes in (0, 30, 60, 90):
        watch.check(
            tmp_path,
            NOW + timedelta(minutes=minutes),
            lambda _: data,
            lambda k, _: seen.append(k) or "timed_out",
        )
    assert seen == ["missed", "missed"]


@pytest.mark.parametrize(
    "error, expected",
    [
        (HTTPError("private", 429, "private", {}, None), "limited"),
        (HTTPError("private", 502, "private", {}, None), "upstream"),
        (URLError(TimeoutError("private")), "timeout"),
        (URLError("private"), "connection"),
        (ValueError("private"), "invalid"),
    ],
)
def test_silent_diagnosis_is_bounded_and_clears_on_recovery(tmp_path, error, expected):
    import monitor_silent as silent

    def unavailable(now):
        raise error

    assert silent.poll(tmp_path, NOW, fetch=unavailable) == 2
    assert watch.load_state(tmp_path)["history_error"] == expected
    page = (tmp_path / "status.html").read_text(encoding="utf8")
    assert "History check" in page
    for name in ("status.json", "history.json", "status.html"):
        assert "private" not in (tmp_path / name).read_text(encoding="utf8").lower()
    assert (
        silent.poll(tmp_path, NOW + timedelta(minutes=30), fetch=lambda _: history())
        == 0
    )
    assert "history_error" not in watch.load_state(tmp_path)
    assert "History check" not in (tmp_path / "status.html").read_text(encoding="utf8")
