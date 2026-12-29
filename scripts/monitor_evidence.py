"""Check actual probe steps for release review. Never contact either host."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from http.client import HTTPException
from urllib.request import Request, build_opener

import monitor_windows as monitor

STEPS = (
    "Check Netlify site and login page",
    "Check Render API health (bounded retries for cold starts)",
    "Probe auth path (bogus login must be refused, 403)",
)
JOBS = "https://api.github.com/repos/riphahsahiwal/payablefix/actions/runs"
LIMIT = 256_000


def fetch_jobs(run_id: int) -> dict:
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("Invalid scheduled run")
    request = Request(
        f"{JOBS}/{run_id}/attempts/1/jobs?per_page=10",
        headers={
            "User-Agent": "PayableFix-review",
            "Accept-Encoding": "gzip",
            "Cache-Control": "no-cache",
            "Accept": "application/vnd.github+json",
        },
    )
    with build_opener(monitor._NoRedirect()).open(request, timeout=15) as response:
        try:
            payload = monitor.read_history(response, LIMIT)
        except EOFError as exc:
            raise ValueError("Incomplete job history") from exc
    return json.loads(payload)


def _passed(item: dict, earliest: datetime, latest: datetime) -> bool:
    return (
        item["status"] == "completed"
        and item["conclusion"] == "success"
        and earliest
        <= monitor._utc(item["started_at"])
        <= monitor._utc(item["completed_at"])
        <= latest
    )


def _confirmed(run: dict, data: dict) -> bool:
    jobs = data["jobs"]
    if (
        not isinstance(jobs, list)
        or type(data["total_count"]) is not int
        or len(jobs) != data["total_count"]
        or len(jobs) > 10
    ):
        return False
    (job,) = (item for item in jobs if item["name"] == "Probe site and API")
    if not (
        job["run_id"] == run["id"]
        and type(job["run_id"]) is int
        and type(job["run_attempt"]) is int
        and job["run_attempt"] == 1
        and job["head_branch"] == "main"
        and re.fullmatch("[0-9a-f]{40}", run["head_sha"])
        and job["head_sha"] == run["head_sha"]
        and _passed(
            job, monitor._utc(run["created_at"]), monitor._utc(run["updated_at"])
        )
    ):
        return False
    previous_number = 0
    previous_end = monitor._utc(job["started_at"])
    for name in STEPS:
        (step,) = (s for s in job["steps"] if s["name"] == name)
        # GitHub numbers steps in execution order. Adjacent timestamps can
        # coincide since the jobs API only reports whole seconds.
        number = step["number"]
        if type(number) is not int or number <= previous_number:
            return False
        if not _passed(step, previous_end, monitor._utc(job["completed_at"])):
            return False
        previous_number = number
        previous_end = monitor._utc(step["completed_at"])
    # Run cleanup may finish later, but the final scheduled network step
    # must precede the desktop handoff. Legacy probes had no such deadline.
    if run.get("display_title") == monitor.GUARDED:
        start = monitor.window_start(monitor._utc(run["created_at"]))
        return previous_end < start + monitor.INTERVAL / 2
    return True


def progress(slots: list[dict]) -> dict:
    """Project the first possible clean week without crediting a future probe."""
    if len(slots) != 28:
        raise ValueError("Expected 28 closed windows")
    start = monitor._utc(slots[0]["start"])
    consecutive = 0
    for i, slot in enumerate(slots):
        if monitor._utc(slot["start"]) != start + i * monitor.INTERVAL:
            raise ValueError("Non-contiguous history")
        consecutive = consecutive + 1 if slot["status"] == "success" else 0
    remaining = len(slots) - consecutive
    return {
        "by_status": dict(Counter(slot["status"] for slot in slots)),
        "consecutive": consecutive,
        "remaining": remaining,
        "earliest_clean_utc": (start + (28 + remaining) * monitor.INTERVAL).isoformat(),
    }


def verify_week(history: dict, now: datetime, fetch=fetch_jobs) -> list[dict]:
    """At most one jobs request per closed green window. Stop on network errors."""
    slots = monitor.latest_week(history, now)
    by_window = defaultdict(list)
    for run in monitor.scheduled_probes(history["workflow_runs"]):
        slot = monitor.window_start(monitor._utc(run["created_at"]))
        by_window[slot.isoformat()].append(run)
    # Resolve the newest closed windows first. A rate limit or interrupted
    # download must neither erase earlier proof nor credit unchecked runs.
    interrupted = False
    for slot in reversed(slots):
        if slot["status"] != "success":
            continue
        runs = by_window[slot["start"]]
        slot["status"] = "unverified"
        if interrupted or len(runs) != 1:
            continue
        run = runs[0]
        try:
            data = fetch(run["id"])
            if _confirmed(run, data):
                slot["status"] = "success"
        except (OSError, HTTPException):
            interrupted = True
        except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
            # Missing fields, duplicate steps or malformed dates are not proof.
            continue
    return slots


def outlook(projection: dict, current: dict, start: datetime) -> str:
    """Keep closed evidence intact and include known first-attempt failures."""
    if (
        type(current) is not dict
        or set(current) != {"start", "status"}
        or current["start"] != start.isoformat()
        or current["status"]
        not in (
            "missed",
            "incomplete",
            "failed",
            "retried",
            "late",
            "success",
            "unverified",
        )
    ):
        raise ValueError("Invalid open window")
    if current["status"] in ("failed", "retried", "late", "unverified"):
        return (start + 29 * monitor.INTERVAL).isoformat()
    return str(projection["earliest_clean_utc"])


def report_for(slots: list[dict], runs: list[dict], now: datetime, *, fetch) -> dict:
    start = monitor.window_start(now)
    current = monitor.windows(runs, start, 1)[0]
    if current["status"] == "success":
        current["status"] = "unverified"
        try:
            (probe,) = (
                run
                for run in monitor.scheduled_probes(runs)
                if monitor.window_start(monitor._utc(run["created_at"])) == start
            )
            if _confirmed(probe, fetch(probe["id"])):
                current["status"] = "success"
        except (
            OSError,
            HTTPException,
            KeyError,
            ValueError,
            TypeError,
            AttributeError,
            OverflowError,
        ):
            pass
    alerts = [slot for slot in slots if slot["status"] != "success"]
    projection = progress(slots)
    return {
        "as_of": now.isoformat(),
        "expected": len(slots),
        "verified": len(slots) - len(alerts),
        "projection_if_all_pass": projection,
        "alerts": alerts,
        "open_window": current,
        "outlook_utc": outlook(projection, current, monitor.window_start(now)),
    }


def main() -> int:
    now = datetime.now(UTC)
    try:
        history = monitor.fetch_schedule(now)
        interrupted = False

        def bounded_fetch(run_id):
            nonlocal interrupted
            if interrupted:
                raise OSError("Earlier GitHub history request failed")
            try:
                return fetch_jobs(run_id)
            except (OSError, HTTPException):
                interrupted = True
                raise

        slots = verify_week(history, now, bounded_fetch)
        report = report_for(slots, history["workflow_runs"], now, fetch=bounded_fetch)
    except (
        OSError,
        HTTPException,
        KeyError,
        ValueError,
        TypeError,
        AttributeError,
        OverflowError,
    ):
        print("Unable to verify monitoring evidence.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(
        bool(report["alerts"])
        or report["open_window"]["status"]
        in ("failed", "retried", "late", "unverified")
    )


if __name__ == "__main__":
    raise SystemExit(main())
