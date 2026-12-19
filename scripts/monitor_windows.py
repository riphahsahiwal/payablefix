"""Evaluate completed six-hour probe windows from a GitHub run export, offline."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

INTERVAL = timedelta(hours=6)


def windows(
    runs: list[dict[str, Any]], start: datetime, count: int
) -> list[dict[str, str]]:
    """Assign each scheduled run once. A manual check cannot fill a missed slot."""
    if start.tzinfo is None or count < 1:
        raise ValueError("Specify a timezone and at least one window")
    start = start.astimezone(UTC)
    if start.hour % 6 or start.minute != 17 or start.second or start.microsecond:
        raise ValueError("Start on a six-hour probe boundary at minute 17 UTC")
    bins: list[set[str]] = [set() for _ in range(count)]
    for run in runs:
        if run.get("event") != "schedule":
            continue
        when = datetime.fromisoformat(run["created_at"])
        index = (when - start) // INTERVAL
        if 0 <= index < count:
            bins[index].add(run.get("conclusion") or "incomplete")
    report = []
    for i, results in enumerate(bins):
        status = (
            "missed"
            if not results
            else "failed"
            if results - {"success", "incomplete"}
            else "incomplete"
            if "incomplete" in results
            else "success"
        )
        report.append({"start": (start + i * INTERVAL).isoformat(), "status": status})
    return report


def latest_week(data: dict[str, Any], now: datetime) -> list[dict[str, str]]:
    """Check only fully closed UTC slots. Require a complete, dated export."""
    rows = data["workflow_runs"]
    if now.tzinfo is None or data.get("total_count") != len(rows):
        raise ValueError("Incomplete schedule history or invalid time")
    utc = now.astimezone(UTC)
    end = utc.replace(hour=utc.hour - utc.hour % 6, minute=17, second=0, microsecond=0)
    if end > utc:
        end -= INTERVAL
    return windows(rows, end - 28 * INTERVAL, 28)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "export", type=Path, help="Monitoring workflow runs JSON, all pages"
    )
    parser.add_argument("--start", type=datetime.fromisoformat)
    parser.add_argument("--count", type=int, default=28)
    args = parser.parse_args()
    if args.start is not None and (
        args.start.tzinfo is None
        or args.start + args.count * INTERVAL > datetime.now(UTC)
    ):
        parser.error("Use a timezone and completed windows only")
    data = json.loads(args.export.read_text(encoding="utf-8-sig"))
    if data.get("total_count", 0) > len(data["workflow_runs"]):
        parser.error("Incomplete workflow history. Combine all pages before checking.")
    results = (
        windows(data["workflow_runs"], args.start, args.count)
        if args.start
        else latest_week(data, datetime.now(UTC))
    )
    alerts = [r for r in results if r["status"] != "success"]
    print(
        json.dumps(
            {
                "expected": len(results),
                "successful": len(results) - len(alerts),
                "alerts": alerts,
            }
        )
    )
    return int(bool(alerts))


if __name__ == "__main__":
    raise SystemExit(main())
