"""Evaluate six-hour probes from a complete export or the public GitHub API."""

from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import sys
import time
import zlib
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

INTERVAL = timedelta(hours=6)
GUARDED = "PayableFix scheduled check v2"
RUNS_URL = "https://api.github.com/repos/riphahsahiwal/payablefix/actions/workflows/monitoring.yml/runs"
MAX_RESPONSE = 2_000_000


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


def _utc(value: str) -> datetime:
    when = datetime.fromisoformat(value)
    if when.tzinfo is None:
        raise ValueError("Timestamp requires timezone")
    return when.astimezone(UTC)


def read_history(response: Any, limit: int = MAX_RESPONSE) -> bytes:
    """Read one complete, bounded response before considering any window."""
    if getattr(response, "status", 200) != 200 or "Content-Range" in response.headers:
        raise ValueError("Partial history response")
    length = response.headers.get("Content-Length")
    if length is not None and (not length.isdecimal() or int(length) > limit):
        raise ValueError("Invalid history size")
    body = response.read(limit + 1)
    if len(body) > limit:
        raise ValueError("Response too large")
    if length is not None and len(body) != int(length):
        raise EOFError("Short history response")
    encoding = response.headers.get("Content-Encoding", "identity").lower()
    if encoding == "gzip":
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(body)) as stream:
                body = stream.read(limit + 1)
        except (OSError, zlib.error) as exc:
            raise ValueError("Invalid compressed history") from exc
        if len(body) > limit:
            raise ValueError("Expanded response too large")
    elif encoding != "identity":
        raise ValueError("Unexpected response encoding")
    return body


def fetch_schedule(
    now: datetime,
    request: Callable[..., Any] | None = None,
    *,
    selector_token: str | None = None,
) -> dict[str, Any]:
    """Fetch the full audit week or just the election window for a scheduled job."""
    if now.tzinfo is None:
        raise ValueError("Timestamp requires timezone")
    # Three starts per window would exceed a 100-row response over nine
    # days. Include the entire UTC day containing the oldest required slot.
    start = window_start(now)
    since = (start if selector_token else start - 28 * INTERVAL).date()
    params = urlencode(
        {
            "created": f">={since}",
            "event": "schedule",
            "branch": "main",
            "per_page": 100,
        }
    )
    req = Request(
        f"{RUNS_URL}?{params}",
        headers={
            "Accept": "application/vnd.github+json",
            "Accept-Encoding": "gzip",
            "User-Agent": "PayableFix-monitor",
            "Cache-Control": "no-cache",
        },
    )
    if selector_token:
        # Never forward this job-scoped credential, including on a redirect.
        req.add_unredirected_header("Authorization", "Bearer " + selector_token)
    request = request or build_opener(_NoRedirect()).open
    for attempt in range(2):
        try:
            # Keep the selector deadline. A full desktop week can be much larger.
            timeout = 50 if attempt and not selector_token else 25
            with request(req, timeout=timeout) as response:
                stamp = parsedate_to_datetime(response.headers.get("Date", ""))
                if stamp.tzinfo is None or abs(stamp - now) > timedelta(minutes=10):
                    raise ValueError("Unverified response time")
                body = read_history(response)
            break
        except EOFError as exc:
            if attempt:
                raise ValueError("Incomplete schedule transfer") from exc
        except (OSError, HTTPException) as exc:
            if attempt or (
                isinstance(exc, HTTPError)
                and (
                    exc.code < 500 or (exc.headers or {}).get("Retry-After") is not None
                )
            ):
                raise
        time.sleep(2)
    data = json.loads(body)
    for row in data["workflow_runs"]:
        created = _utc(row["created_at"])
        updated = _utc(row["updated_at"])
        if (
            row["event"] != "schedule"
            or row["head_branch"] != "main"
            or row["path"] != ".github/workflows/monitoring.yml"
            or type(row["id"]) is not int
            or row["id"] <= 0
            or type(row["run_attempt"]) is not int
            or row["run_attempt"] < 1
            or created.date() < since
            or updated < created
            or updated > now + timedelta(minutes=2)
            or row["status"]
            not in {
                "completed",
                "queued",
                "in_progress",
                "requested",
                "waiting",
                "pending",
            }
            or (row["status"] == "completed") != (row["conclusion"] is not None)
        ):
            raise ValueError("Inconsistent schedule record")
    latest_week(data, now)
    return data


def window_start(now: datetime) -> datetime:
    if now.tzinfo is None:
        raise ValueError("Timestamp requires timezone")
    utc = now.astimezone(UTC)
    start = utc.replace(
        hour=utc.hour - utc.hour % 6, minute=17, second=0, microsecond=0
    )
    return start if start <= utc else start - INTERVAL


def scheduled_probes(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Only the earliest guarded start may visit the site. Preserve legacy evidence."""
    seen = set()
    first = set()
    probes = []
    ordered = sorted(
        (r for r in runs if r.get("event") == "schedule"),
        key=lambda r: (_utc(r["created_at"]), r.get("id", 0)),
    )
    for row in ordered:
        if "id" in row:
            identity = row["id"]
            if type(identity) is not int or identity <= 0 or identity in seen:
                raise ValueError("Duplicate or invalid run identifier")
            seen.add(identity)
        slot = window_start(_utc(row["created_at"]))
        if row.get("display_title") == GUARDED:
            if "id" not in row:
                raise ValueError("Guarded runs require an identifier")
            if slot in first:
                continue
        first.add(slot)
        probes.append(row)
    return probes


def should_probe(data: dict[str, Any], run_id: int, now: datetime) -> bool:
    """Fail closed if this scheduled run is missing, stale or a rerun."""
    latest_week(data, now)
    runs = data["workflow_runs"]
    (own,) = (r for r in runs if r.get("id") == run_id)
    created = _utc(own["created_at"])
    if (
        own.get("display_title") != GUARDED
        or own.get("event") != "schedule"
        or own.get("run_attempt") != 1
        or not window_start(now) <= created <= now
    ):
        raise ValueError("Cannot establish eligibility")
    return own in scheduled_probes(runs)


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
    for run in scheduled_probes(runs):
        attempt = run.get("run_attempt", 1)
        if type(attempt) is not int or attempt < 1:
            raise ValueError("Invalid attempt")
        when = _utc(run["created_at"])
        index = (when - start) // INTERVAL
        if 0 <= index < count:
            outcome = run.get("conclusion")
            if outcome and outcome != "success":
                status = "failed"
            elif attempt > 1:
                status = "retried"
            elif not outcome:
                status = "incomplete"
            elif (
                "updated_at" in run
                and _utc(run["updated_at"]) >= start + (index + 1) * INTERVAL
            ):
                status = "late"
            else:
                status = "success"
            bins[index].add(status)
    report = []
    for i, results in enumerate(bins):
        status = next(
            (
                s
                for s in ("failed", "retried", "late", "incomplete", "success")
                if s in results
            ),
            "missed",
        )
        report.append({"start": (start + i * INTERVAL).isoformat(), "status": status})
    return report


def latest_week(data: dict[str, Any], now: datetime) -> list[dict[str, str]]:
    """Check only fully closed UTC slots. Require a complete, dated export."""
    rows = data["workflow_runs"]
    if (
        now.tzinfo is None
        or not isinstance(rows, list)
        or type(data.get("total_count")) is not int
        or data.get("total_count") != len(rows)
    ):
        raise ValueError("Incomplete schedule history or invalid time")
    end = window_start(now)
    return windows(rows, end - 28 * INTERVAL, 28)


def select_run(run_id: int, clock: Callable[[], datetime]) -> tuple[bool, datetime]:
    """Allow a short delay for GitHub to index our own newly scheduled run.

    Retry only a complete history missing this identity. Re-evaluate all
    candidates on each read. Never carry a decision into another UTC slot.
    """
    token = os.environ.get("PF_SCHEDULE_READ")
    if token is not None and (
        not token or not token.isascii() or not token.isprintable() or " " in token
    ):
        raise ValueError("Invalid selection credential")
    now = clock()
    deadline = window_start(now) + INTERVAL
    for delay in (0, 5, 15):
        if now + timedelta(seconds=delay) >= deadline:
            break
        if delay:
            time.sleep(delay)
            now = clock()
            if now >= deadline:
                break
        data = (
            fetch_schedule(now, selector_token=token) if token else fetch_schedule(now)
        )
        now = clock()
        if window_start(now) + INTERVAL != deadline:
            break
        latest_week(data, now)
        if any(row["id"] == run_id for row in data["workflow_runs"]):
            return should_probe(data, run_id, now), deadline
    raise ValueError("Scheduled run unavailable in this window")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "export", nargs="?", type=Path, help="Monitoring workflow runs JSON, all pages"
    )
    parser.add_argument(
        "--github",
        action="store_true",
        help="Read the 28 closed windows and current starts",
    )
    parser.add_argument("--start", type=datetime.fromisoformat)
    parser.add_argument("--count", type=int, default=28)
    parser.add_argument(
        "--select-run", type=int, help="Check the current GitHub schedule opportunity"
    )
    parser.add_argument(
        "--handoff",
        action="store_true",
        help="End scheduled requests at the desktop fallback boundary",
    )
    args = parser.parse_args()
    if args.handoff and args.select_run is None:
        parser.error("Handoff requires scheduled selection")
    if args.select_run is not None:
        if args.github or args.export or args.start:
            parser.error("Run selection always uses current public metadata")
        try:
            allowed, deadline = select_run(args.select_run, lambda: datetime.now(UTC))
            if args.handoff:
                deadline -= INTERVAL / 2
                # Each of the two site GETs has a 60 s budget. Fail the
                # election explicitly when there is no longer room for both.
                # A successful no-op would mask a missed first probe.
                if allowed and datetime.now(UTC) + timedelta(seconds=120) >= deadline:
                    print(
                        "Insufficient time before desktop handoff. No site requests.",
                        file=sys.stderr,
                    )
                    return 2
            print("probe=yes" if allowed else "probe=no")
            print(f"deadline={int(deadline.timestamp())}")
            return 0
        except (
            OSError,
            HTTPException,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            OverflowError,
        ) as failure:
            reason = type(failure).__name__
            if isinstance(failure, HTTPError) and type(failure.code) is int:
                reason = f"HTTP {failure.code}"
            print(
                f"Cannot verify the scheduled probe. No site requests. History check ({reason}).",
                file=sys.stderr,
            )
            return 2
    if args.github == bool(args.export) or (args.github and args.start is not None):
        parser.error("Select a complete export or --github for the current week")
    if args.start is not None and (
        args.start.tzinfo is None
        or args.start + args.count * INTERVAL > datetime.now(UTC)
    ):
        parser.error("Use a timezone and completed windows only")
    now = datetime.now(UTC)
    try:
        data = (
            fetch_schedule(now)
            if args.github
            else json.loads(args.export.read_text(encoding="utf-8-sig"))
        )
        results = latest_week(data, now)
        if args.start:
            results = windows(data["workflow_runs"], args.start, args.count)
    except (
        OSError,
        HTTPException,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError,
    ):
        print(
            "Unverified monitoring history. Check connectivity, timestamps and completeness.",
            file=sys.stderr,
        )
        return 2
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
