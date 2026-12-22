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
