"""Scheduled history can be slow on a metered desktop connection."""

import gzip
import json
import sys
from datetime import UTC, datetime
from email.utils import format_datetime
from io import BytesIO
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import monitor_windows as mw

NOW = datetime(2026, 12, 19, 13, 0, tzinfo=UTC)
DATA = {"total_count": 0, "workflow_runs": []}


def respond(body, encoding="gzip"):
    response = BytesIO(body)
    response.headers = {
        "Date": format_datetime(NOW, usegmt=True),
        "Content-Encoding": encoding,
    }
    return response


def test_negotiate_bounded_github_history():
    def fetch(req, timeout):
        assert req.get_header("Accept-encoding") == "gzip"
        return respond(gzip.compress(json.dumps(DATA).encode()))

    assert mw.fetch_schedule(NOW, fetch) == DATA


@pytest.mark.parametrize(
    "body", [b"bad", gzip.compress(b" " * 2_000_001), gzip.compress(b"{}")[:-2]]
)
def test_corrupt_or_excessive_expansion_is_unverified(body):
    with pytest.raises(ValueError):
        mw.fetch_schedule(NOW, lambda *args, **kwargs: respond(body))


def test_unsupported_encoding_never_counts():
    with pytest.raises(ValueError):
        mw.fetch_schedule(
            NOW, lambda *args, **kwargs: respond(json.dumps(DATA).encode(), "br")
        )


@pytest.mark.parametrize("encoding", ["identity", "gzip"])
def test_short_transfer_retries_once_without_accepting_partial_history(
    monkeypatch, encoding
):
    attempts = []
    pauses = []
    monkeypatch.setattr(mw.time, "sleep", pauses.append)

    def read(*args, **kwargs):
        attempts.append(1)
        payload = json.dumps(DATA).encode()
        body = gzip.compress(payload) if encoding == "gzip" else payload
        if len(attempts) == 1:
            if encoding == "gzip":
                return respond(body[:-3])
            reply = respond(body, encoding)
            reply.headers["Content-Length"] = str(len(body) + 10)
            return reply
        return respond(body, encoding)

    assert mw.fetch_schedule(NOW, read) == DATA
    assert attempts == [1, 1]
    assert pauses == [2]


def test_partial_content_is_not_a_complete_github_history():
    reply = respond(json.dumps(DATA).encode(), "identity")
    reply.status = 206
    with pytest.raises(ValueError):
        mw.fetch_schedule(NOW, lambda *args, **kw: reply)


def test_incomplete_second_transfer_never_authorizes_site_checks(monkeypatch):
    attempts = []
    monkeypatch.setattr(mw.time, "sleep", lambda _: None)

    def read(*args, **kwargs):
        attempts.append(1)
        reply = respond(json.dumps(DATA).encode(), "identity")
        reply.headers["Content-Length"] = "600"
        return reply

    with pytest.raises(ValueError):
        mw.fetch_schedule(NOW, read)
    assert attempts == [1, 1]


@pytest.mark.parametrize("code", [403, 429, 503])
def test_respect_github_retry_after_without_polling_again(monkeypatch, code):
    calls = []
    monkeypatch.setattr(mw.time, "sleep", lambda _: None)

    def fail(*args, **kwargs):
        calls.append(1)
        raise mw.HTTPError("test", code, "slow down", {"Retry-After": "60"}, None)

    with pytest.raises(mw.HTTPError):
        mw.fetch_schedule(NOW, fail)
    assert calls == [1]


def test_selection_needs_only_today_and_desktop_stays_anonymous(monkeypatch):
    from urllib.parse import parse_qs, urlsplit

    seen = []

    def fetch(req, timeout):
        assert req.full_url.startswith(mw.RUNS_URL + "?")
        assert req.get_method() == "GET"
        query = parse_qs(urlsplit(req.full_url).query)
        seen.append((query["created"], req.get_header("Authorization")))
        assert (
            req.get_header("Authorization") is None
            or "Authorization" in req.unredirected_hdrs
        )
        return respond(gzip.compress(json.dumps(DATA).encode()))

    monkeypatch.setenv("PF_SCHEDULE_READ", "ignored")
    assert mw.fetch_schedule(NOW, fetch) == DATA
    assert mw.fetch_schedule(NOW, fetch, selector_token="synthetic") == DATA
    assert seen == [([">=2026-12-12"], None), ([">=2026-12-19"], "Bearer synthetic")]
    assert (
        mw._NoRedirect().redirect_request(
            None, None, 302, "", {}, "https://example.invalid"
        )
        is None
    )


def test_first_minutes_after_midnight_include_preceding_day():
    from datetime import timedelta

    stamp = NOW.replace(hour=0, minute=8)

    def fetch(req, timeout):
        assert "created=%3E%3D2026-12-18" in req.full_url
        r = respond(gzip.compress(json.dumps(DATA).encode()))
        r.headers["Date"] = format_datetime(stamp + timedelta(seconds=2), usegmt=True)
        return r

    assert mw.fetch_schedule(stamp, fetch, selector_token="synthetic") == DATA


def test_slow_weekly_history_expands_only_desktop_retry(monkeypatch):
    monkeypatch.setattr(mw.time, "sleep", lambda _: None)
    for token, expected in [(None, [25, 50]), ("selector", [25, 25])]:
        calls = []

        def fetch(req, timeout, calls=calls):
            calls.append(timeout)
            if len(calls) == 1:
                raise TimeoutError()
            return respond(gzip.compress(json.dumps(DATA).encode()))

        assert mw.fetch_schedule(NOW, fetch, selector_token=token) == DATA
        assert calls == expected
