"""Offline alert rehearsal with scheduled, missing and recovered observations."""

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from monitor_windows import windows

START = datetime(2026, 12, 1, 0, 17, tzinfo=UTC)


def run(hour, conclusion="success", event="schedule"):
    return {
        "created_at": (START + timedelta(hours=hour)).isoformat(),
        "event": event,
        "conclusion": conclusion,
    }


def test_monitor_gaps_and_recovery():
    runs = [
        run(0),
        run(6, "failure"),
        run(8),
        run(13, event="workflow_dispatch"),
        run(18, None),
        run(24),
        run(30),
    ]
    assert [r["status"] for r in windows(runs, START, 5)] == [
        "success",
        "failed",
        "missed",
        "incomplete",
        "success",
    ]


def test_full_week_and_half_open_boundaries():
    runs = [run(i * 6) for i in range(28)]
    report = windows([run(-1, "failure"), *runs, run(168, "failure")], START, 28)
    assert len(report) == 28 and all(r["status"] == "success" for r in report)
    with pytest.raises(ValueError):
        windows(runs, START + timedelta(minutes=1), 1)
