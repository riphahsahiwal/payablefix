"""Synthetic tests. Never contact hosted services from this suite."""

import json
import sys
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import monitor_fallback as fallback
import monitor_watch as watch

START = datetime(2026, 12, 19, 6, 17, tzinfo=UTC)
NOW = START + timedelta(hours=3)
HEALTH = {
    "status": "ok",
    "db": "up",
    "service": "ap-invoice-api",
    "schema_version": "20261125120002_set_approval_limit_revoke_anon.sql",
    "llm_provider": "none",
    "erp_adapter": "mock",
    "extra": "PRIVATE-SENTINEL",
}


class Response(BytesIO):
    status = 200


def enable(root):
    (root / "fallback.json").write_text('{"public_gets": true}')


def get(req, timeout):
    assert req.get_method() == "GET" and not req.data
    assert 0 < timeout <= (25 if req.full_url.endswith("/login") else 90)
    assert not {"cookie", "authorization"}.intersection(k.lower() for k in req.headers)
    if req.full_url == "https://payablefix.netlify.app/login":
        return Response(b"Every mismatch, explained")
    assert req.full_url == "https://payablefix.onrender.com/health"
    return Response(json.dumps(HEALTH).encode())


def test_explicit_consent_and_halfway_deadline(tmp_path):
    def unexpected(*a, **k):
        pytest.fail("unexpected site access")

    for contents in (
        None,
        "{}",
        '{"public_gets":1}',
        '{"public_gets":"true"}',
        '{"public_gets":false,"public_gets":true}',
        '{"public_gets":true,"extra":true}',
        '[["public_gets",true]]',
        '{"public_gets":true}' + " " * 1024,
        "broken",
    ):
        if contents:
            (tmp_path / "fallback.json").write_text(contents)
        assert fallback.observe(tmp_path, START, NOW, unexpected) is None
    enable(tmp_path)
    for offset in (-1, 0, 179, 360, 361):
        assert (
            fallback.observe(
                tmp_path, START, START + timedelta(minutes=offset), unexpected
            )
            is None
        )


def test_at_most_one_pair_even_when_concurrent_or_restarted(tmp_path):
    enable(tmp_path)
    calls = []

    def nested(req, timeout):
        calls.append(req.full_url)
        offset = timedelta(hours=6 if len(calls) > 2 else 0)
        prior = fallback.observe(tmp_path, START + offset, NOW + offset, get)
        assert prior["result"] == "unverified"
        return get(req, timeout)

    record = fallback.observe(tmp_path, START, NOW, nested)
    assert record["result"] == "success" and record["login"] == record["health"] == "ok"
    assert fallback.observe(tmp_path, START, NOW + timedelta(hours=2), nested) == record
    assert len(calls) == 2
    assert "PRIVATE-SENTINEL" not in str(record)
    assert (
        fallback.observe(
            tmp_path, START + timedelta(hours=6), NOW + timedelta(hours=6), nested
        )["result"]
        == "success"
    )
    assert len(calls) == 4


@pytest.mark.parametrize(
    "case",
    [
        "redirect",
        "partial",
        "oversized",
        "unavailable",
        "unexpected",
        "provider",
        "adapter",
        "old",
        "invalid",
        "login",
        "db",
        "service",
        "garbage",
    ],
)
def test_invalid_response_never_retried_or_logged(tmp_path, case):
    enable(tmp_path)
    calls = []

    def broken(req, timeout):
        calls.append(req.full_url)
        if case == "unavailable":
            raise TimeoutError("PRIVATE-SENTINEL")
        if case == "oversized":
            return Response(b"Every mismatch, explained" + b"x" * 3_000_000)
        r = get(req, timeout)
        if case == "redirect":
            r.status = 302
        if case == "partial":
            r.status = 206
        if case == "login" and req.full_url.endswith("/login"):
            return Response(b"PRIVATE-SENTINEL")
        if req.full_url.endswith("/health"):
            patches = {
                "unexpected": {"status": "down"},
                "provider": {"llm_provider": "other"},
                "adapter": {"erp_adapter": "live"},
                "old": {"schema_version": "20261124120000_old.sql"},
                "invalid": {"schema_version": "zzz"},
                "db": {"db": "down"},
                "service": {"service": "different"},
            }
            if case == "garbage":
                return Response(b"PRIVATE-SENTINEL")
            if case in patches:
                return Response(json.dumps(HEALTH | patches[case]).encode())
        return r

    a = fallback.observe(tmp_path, START, NOW, broken)
    assert a["result"] == "failed"
    assert a == fallback.observe(tmp_path, START, NOW, broken) and len(calls) == 2
    for p in tmp_path.rglob("*.json"):
        assert "PRIVATE-SENTINEL" not in p.read_text()


def data(status=None):
    rows = [
        {
            "event": "schedule",
            "created_at": (START - timedelta(hours=6 * i)).isoformat(),
            "conclusion": "success",
        }
        for i in range(1, 29)
    ]
    if status:
        rows.append(
            {
                "event": "schedule",
                "created_at": START.isoformat(),
                "conclusion": None if status == "queued" else status,
            }
        )
    return {"workflow_runs": rows, "total_count": len(rows)}


@pytest.mark.parametrize("current", ["failure", "success", "queued", "unknown_history"])
def test_only_for_absent_current_schedule(tmp_path, current):
    enable(tmp_path)

    def no_calls(*args):
        pytest.fail("no fallback for known or unverifiable schedule")

    report = {} if current == "unknown_history" else data(current)
    watch.check(
        tmp_path, NOW, lambda _: report, lambda *_: "acknowledged", observe=no_calls
    )


def test_partial_site_success_does_not_fill_scheduled_history(tmp_path):
    enable(tmp_path)
    notices = []

    def check(at):
        return watch.check(
            tmp_path,
            at,
            lambda _: data(),
            lambda k, _: notices.append(k) or "acknowledged",
            observe=lambda *a: fallback.observe(*a, request=get),
        )

    assert check(NOW) == 0 and not notices
    state = watch.load_state(tmp_path)
    assert state["current"] == "pending" and state["fallback"]["result"] == "success"
    assert check(START + timedelta(hours=6)) == 1
    assert notices == ["missed"] and watch.load_state(tmp_path)["successful"] == 27


def test_failed_fallback_stays_active_until_fresh_probe(tmp_path):
    enable(tmp_path)
    seen = []

    def fail(*a, **k):
        raise TimeoutError("private")

    def check(report):
        return watch.check(
            tmp_path,
            NOW,
            lambda _: report,
            lambda k, _: seen.append(k) or "acknowledged",
            observe=lambda *a: fallback.observe(*a, request=fail),
        )

    assert check(data()) == 1 and check(data()) == 1
    assert seen == ["fallback_failed"]
    check(data("queued"))
    assert seen == ["fallback_failed"]
    fresh = data("success")
    fresh["workflow_runs"][-1].update(created_at=NOW.isoformat())
    assert check(fresh) == 0 and seen[-1] == "recovered"


def test_unreadable_reservation_never_allows_replay(tmp_path):
    enable(tmp_path)
    fallback.observe(tmp_path, START, NOW, get)
    for file in (tmp_path / "observations").glob("*.json"):
        file.write_text("bad")
    assert (
        fallback.observe(
            tmp_path, START, NOW, lambda *a, **k: pytest.fail("no replay")
        )["result"]
        == "unverified"
    )


@pytest.mark.parametrize(
    "failure,reason,code",
    [
        ("timeout", "timeout", None),
        ("rate_limit", "rate_limited", 429),
        ("server", "server_error", 503),
        ("denied", "http_error", 403),
        ("network", "connection", None),
        ("dns", "dns", None),
        ("tls", "tls", None),
        ("redirect", "redirect", 302),
        ("garbage", "invalid_json", 200),
        ("wrong_schema", "schema", 200),
        ("database", "database", 200),
        ("provider", "integration", 200),
        ("service", "service", 200),
        ("short", "size", 200),
    ],
)
def test_diagnoses_are_timed_redacted_and_replay_safe(tmp_path, failure, reason, code):
    import socket
    import ssl
    from urllib.error import HTTPError, URLError

    enable(tmp_path)
    calls = []

    def fail(req, timeout):
        calls.append((req.full_url, timeout))
        if req.full_url.endswith("/login"):
            return get(req, timeout)
        sensitive = "PRIVATE-SENTINEL"
        if failure == "network":
            raise ConnectionResetError(sensitive)
        if failure == "dns":
            raise URLError(socket.gaierror(sensitive))
        if failure == "tls":
            raise URLError(ssl.SSLError(sensitive))
        if failure == "timeout":
            raise URLError(TimeoutError(sensitive))
        if failure == "garbage":
            return Response(sensitive.encode())
        if failure == "short":
            r = Response(json.dumps(HEALTH).encode())
            r.headers = {"Content-Length": "16384"}
            return r
        patches = {
            "database": {"db": "down", "status": "degraded"},
            "wrong_schema": {"schema_version": "not-applied"},
            "provider": {"erp_adapter": "other"},
            "service": {"service": "other"},
        }
        if failure in patches:
            return Response(json.dumps(HEALTH | patches[failure]).encode())
        raise HTTPError(req.full_url, code, sensitive, {}, BytesIO(sensitive.encode()))

    sample = fallback.observe(tmp_path, START, NOW, fail)
    assert sample["result"] == "failed" and sample["health"] == reason
    assert sample["health_http"] == code and sample["login_http"] == 200
    for field in ("login_ms", "health_ms"):
        assert type(sample[field]) is int and sample[field] >= 0
    assert fallback.observe(tmp_path, START, NOW, fail) == sample
    assert len(calls) == 2 and calls[-1][1] == 90
    assert "PRIVATE-SENTINEL" not in json.dumps(sample)


def test_legacy_ack_survives_restart_and_queued_probe_after_network_gap(tmp_path):
    enable(tmp_path)
    folder = tmp_path / "observations"
    folder.mkdir()
    path = folder / "20261219T0617Z.json"
    original = json.dumps(
        {
            "start": START.isoformat(),
            "checked_utc": NOW.isoformat(),
            "result": "failed",
            "login": "ok",
            "health": "unavailable",
        }
    )
    path.write_text(original)

    def forbidden(*args, **kwargs):
        pytest.fail("existing receipt cannot authorize a new request")

    assert fallback.observe(tmp_path, START, NOW, forbidden)["health"] == "unavailable"
    notices = []

    def notify(k, message):
        notices.append((k, message))
        return "acknowledged"

    assert watch.check(tmp_path, NOW, lambda _: data(), notify) == 1
    assert "API" in notices[0][1] and "login page or" not in notices[0][1]
    assert watch.check(tmp_path, NOW, lambda _: {}, notify) == 2
    assert watch.check(tmp_path, NOW, lambda _: data("queued"), notify) == 1
    assert watch.load_state(tmp_path)["kind"] == "fallback_failed"
    assert "recovered" not in [k for k, _ in notices]
    assert [k for k, _ in notices] == ["fallback_failed", "unverified"]
    assert path.read_text() == original


def test_old_success_cannot_clear_a_newer_failed_api_sample(tmp_path):
    enable(tmp_path)
    seen = []

    def refused(*args, **kwargs):
        raise TimeoutError()

    def check(payload):
        return watch.check(
            tmp_path,
            NOW + timedelta(minutes=30),
            lambda _: payload,
            lambda kind, _: seen.append(kind) or "acknowledged",
        )

    fallback.observe(tmp_path, START, NOW, refused)
    assert check(data()) == 1
    old = data("success")
    old["workflow_runs"][-1].update(
        updated_at=(START + timedelta(minutes=20)).isoformat()
    )
    assert check(old) == 1 and seen == ["fallback_failed"]
    old["workflow_runs"][-1].update(
        created_at=(NOW + timedelta(minutes=1)).isoformat(),
        updated_at=(NOW + timedelta(minutes=2)).isoformat(),
    )
    assert check(old) == 0 and seen[-1] == "recovered"


def test_queued_probe_alerts_after_an_hour_without_extra_traffic(tmp_path):
    enable(tmp_path)
    seen = []

    def check(at):
        return watch.check(
            tmp_path,
            at,
            lambda _: data("queued"),
            lambda k, _: seen.append(k) or "acknowledged",
            observe=lambda *a: pytest.fail("queued"),
        )

    assert check(START + timedelta(minutes=59)) == 0
    assert check(START + timedelta(hours=1)) == 1
    assert check(NOW) == 1 and seen == ["stalled"]
    assert watch.load_state(tmp_path)["successful"] == 28


def test_closed_observation_counts_once_and_never_fills_a_github_gap(tmp_path):
    enable(tmp_path)
    fallback.observe(tmp_path, START, NOW, get)
    for scheduled, extra in [(None, 1), ("success", 0)]:
        watch.check(
            tmp_path,
            START + timedelta(hours=6),
            lambda _, status=scheduled: data(status),
            lambda *_: "acknowledged",
        )
        state = watch.load_state(tmp_path)
        assert state["successful"] == 28 - extra
        assert state["supplemental"]["additional_success"] == extra
        assert state["supplemental"]["unobserved"] == 0
        assert state["supplemental"]["attempted"] == 1


def test_new_receipt_with_invalid_timings_does_not_allow_a_second_request(tmp_path):
    enable(tmp_path)
    sample = fallback.observe(tmp_path, START, NOW, get)
    file = next((tmp_path / "observations").glob("*.json"))
    for key, bad in [
        ("health_ms", True),
        ("login_http", 500),
        ("health_http", None),
        ("reason", "PRIVATE-SENTINEL"),
    ]:
        file.write_text(json.dumps(sample | {key: bad}))
        assert (
            fallback.observe(tmp_path, START, NOW, lambda *a: pytest.fail("retry"))[
                "result"
            ]
            == "unverified"
        )


def test_status_preserves_reservation_if_local_receipt_is_lost(tmp_path):
    enable(tmp_path)
    original = fallback.observe(tmp_path, START, NOW, get)
    watch.save(tmp_path, "status.json", {"fallback": original})
    next((tmp_path / "observations").glob("*.json")).unlink()

    def no_replay(*a):
        pytest.fail("the status previously recorded this slot")

    assert (
        watch.check(
            tmp_path,
            NOW,
            lambda _: data(),
            lambda *_: "acknowledged",
            observe=no_replay,
        )
        == 1
    )
    assert watch.load_state(tmp_path)["fallback"]["result"] == "unverified"


def test_slow_login_cannot_trigger_health_get_in_next_slot(tmp_path, monkeypatch):
    enable(tmp_path)
    ticks = iter([0, 61_000_000_000, 62_000_000_000, 63_000_000_000])
    monkeypatch.setattr(fallback.time, "monotonic_ns", lambda: next(ticks))
    calls = []

    def sample(req, timeout):
        calls.append(req.full_url)
        return get(req, timeout)

    now = START + timedelta(hours=5, minutes=59)
    rec = fallback.observe(tmp_path, START, now, sample)
    assert calls == [fallback.LOGIN] and rec["health"] == "window_closed"
    assert rec == fallback.recorded(tmp_path, START, now)


def test_unverified_observation_is_not_measured_coverage(tmp_path):
    folder = tmp_path / "observations"
    folder.mkdir()
    (folder / "20261219T0617Z.json").write_text("{}")
    assert (
        watch.check(
            tmp_path,
            START + timedelta(hours=6),
            lambda _: data(),
            lambda *_: "acknowledged",
        )
        == 1
    )
    report = watch.load_state(tmp_path)["supplemental"]
    assert (
        report["unobserved"] == 1
        and report["attempted"] == 0
        and report["unverified"] == 1
    )


def test_delayed_history_near_deadline_cannot_start_out_of_window_request(
    tmp_path, monkeypatch
):
    enable(tmp_path)

    class Clock:
        @staticmethod
        def now(tz):
            return START + timedelta(hours=6, seconds=1)

    monkeypatch.setattr(fallback, "datetime", Clock)
    monkeypatch.setattr(
        fallback, "build_opener", lambda *_: pytest.fail("window already closed")
    )
    assert fallback.observe(tmp_path, START, NOW) is None
    assert not (tmp_path / "observations").exists()


def test_unobserved_skipped_and_measured_failure_have_separate_totals(tmp_path):
    enable(tmp_path)

    def refused(*args, **kwargs):
        raise TimeoutError()

    fallback.observe(tmp_path, START, NOW, refused)
    watch.check(
        tmp_path,
        START + timedelta(hours=12),
        lambda _: data(),
        lambda *_: "acknowledged",
    )
    report = watch.load_state(tmp_path)["supplemental"]
    assert report == {
        "attempted": 1,
        "failed": 1,
        "unverified": 0,
        "unobserved": 1,
        "additional_success": 0,
    }


def test_receipt_from_the_next_slot_cannot_be_replayed(tmp_path):
    enable(tmp_path)
    sample = fallback.observe(tmp_path, START, NOW, get)
    file = next((tmp_path / "observations").glob("*.json"))
    file.write_text(
        json.dumps(sample | {"checked_utc": (START + timedelta(hours=6)).isoformat()})
    )
    assert (
        fallback.recorded(tmp_path, START, START + timedelta(hours=7))["result"]
        == "unverified"
    )


def test_warning_displays_only_redacted_reason_code_and_timing():
    notice = watch._warning(
        {"login": "ok", "health": "rate_limited", "health_http": 429, "health_ms": 2300}
    )
    assert (
        "API health" in notice
        and "HTTP 429" in notice
        and "2.3s" in notice
        and "Login" not in notice
    )


@pytest.mark.parametrize("style", ["seconds", "date", "error", "invalid", "absent"])
@pytest.mark.parametrize("status", [429, 503])
def test_health_rate_limit_defers_future_windows_without_replaying(
    tmp_path, style, status
):
    from email.utils import format_datetime
    from urllib.error import HTTPError

    enable(tmp_path)
    later = NOW + timedelta(hours=6)
    until = later + timedelta(minutes=10)
    value = {
        "seconds": "22200",
        "error": "22200",
        "date": format_datetime(until, usegmt=True),
        "invalid": "PRIVATE-SENTINEL",
        "absent": None,
    }[style]
    calls = []

    def limited(req, timeout):
        calls.append(req.full_url)
        if req.full_url == fallback.LOGIN:
            return get(req, timeout)
        headers = {"X-Render-Origin-Server": "PRIVATE-SENTINEL"}
        if value:
            headers["Retry-After"] = value
        body = Response(b"PRIVATE-SENTINEL")
        if style == "error":
            raise HTTPError(req.full_url, status, "private", headers, body)
        body.status = status
        body.headers = headers
        return body

    first = fallback.observe(tmp_path, START, NOW, limited)
    assert first["health"] == ("rate_limited" if status == 429 else "server_error")
    assert fallback.recorded(tmp_path, START, NOW) == first
    assert calls == [fallback.LOGIN, fallback.HEALTH]
    limit = json.loads((tmp_path / "health-wait.json").read_text())
    assert limit["origin_header"] is True
    assert "PRIVATE-SENTINEL" not in "".join(
        path.read_text() for path in tmp_path.rglob("*.json")
    )
    next_start = START + timedelta(hours=6)
    if style in ("invalid", "absent"):
        assert limit["until_utc"] is None
    else:
        deadline = datetime.fromisoformat(limit["until_utc"])
        assert until <= deadline < until + timedelta(seconds=2)
        assert (
            fallback.observe(
                tmp_path, next_start, later, lambda *a, **k: pytest.fail("in cooldown")
            )
            is None
        )
        assert fallback.recorded(tmp_path, next_start, later) is None
    assert (
        fallback.observe(tmp_path, next_start, until + timedelta(minutes=2), get)[
            "result"
        ]
        == "success"
    )


def test_corrupt_wait_state_prevents_new_requests(tmp_path):
    enable(tmp_path)
    (tmp_path / "health-wait.json").write_text('{"until_utc":"private"}')
    with pytest.raises(ValueError):
        fallback.observe(tmp_path, START, NOW, get)
    assert not (tmp_path / "observations").exists()
