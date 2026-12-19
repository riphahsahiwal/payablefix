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
    assert 0 < timeout <= 60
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
    assert check(data("success")) == 0 and seen[-1] == "recovered"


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
