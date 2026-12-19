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
