"""Assess non-secret backup evidence offline. No exports, scheduling or deletion."""

import argparse
import json
import re
import sys
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from pathlib import Path

CAPTURE = (
    "operator_confirmed",
    "encrypted_destination",
    "outside_git_and_sync",
    "key_recovery_tested",
    "zero_cost_verified",
    "full_source_access",
    "consistent_window",
    "capture_authorized",
)
SIZES = ("capacity_bytes", "generation_bytes", "restore_workspace_bytes")
RESTORE = (
    "isolated",
    "identities",
    "private_files",
    "database",
    "audit",
    "permissions",
    "mfa",
)
TIMES = ("source_utc", "loss_utc", "completed_utc")


def verify_archive_list(listing: str, expected: set[str]) -> None:
    """Reject a schema-only archive, a partial dump or unexpected data owners."""
    data = re.findall(r"(?m)^\d+;\s+\d+ \d+ TABLE DATA (\S+) (\S+) ", listing)
    sequence = re.findall(
        r"(?m)^\d+;\s+\d+ \d+ SEQUENCE SET public audit_events_id_seq ", listing
    )
    if (
        not expected
        or len(data) != len(expected)
        or set(data) != {("public", t) for t in expected}
        or len(sequence) != 1
    ):
        raise ValueError("Unexpected table or audit sequence inventory")


def _timestamp(raw):
    value = datetime.fromisoformat(raw)
    if value.tzinfo is None:
        raise ValueError("Timezone required")
    return value.astimezone(UTC)


def _schema(data, keys, flags):
    if (
        type(data) is not dict
        or set(data) != set(keys)
        or any(type(data[k]) is not bool for k in flags)
    ):
        raise ValueError("Unexpected fields or types")


def assess(data, now):
    _schema(data, (*CAPTURE, *SIZES, "copies", "restore"), CAPTURE)
    if now.tzinfo is None or type(data["copies"]) is not list:
        raise ValueError("Invalid reference time or copy records")
    now = now.astimezone(UTC)
    capture = [k for k in CAPTURE if not data[k]]
    recovery = []
    for key in SIZES:
        value = data[key]
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Unknown byte counts must be null")
    # Conservative plan: seven daily, four weekly, one incoming and restore workspace.
    required = None
    if data["generation_bytes"] and data["restore_workspace_bytes"]:
        required = 12 * data["generation_bytes"] + data["restore_workspace_bytes"]
    if required is None or (data["capacity_bytes"] or 0) < required:
        capture.append("capacity")

    seen = set()
    verified = []
    for copy in data["copies"]:
        _schema(copy, ("utc", "verified", "protected"), ("verified", "protected"))
        point = _timestamp(copy["utc"])
        if point > now or point in seen:
            raise ValueError("Invalid recovery point")
        seen.add(point)
        if copy["verified"] and copy["protected"]:
            verified.append(point)
    newest = max(verified, default=None)
    if seen and max(seen) != newest:
        recovery.append("newest_copy_unverified")
    age = now - newest if newest else None
    if age is None or age > timedelta(hours=24):
        recovery.append("fresh_copy")

    # Allow today's capture to be pending. Never count one point in two groups.
    anchor = (
        now.date()
        if newest and newest.date() == now.date()
        else now.date() - timedelta(days=1)
    )
    # Keep the newest eligible point per bucket, independent of input order.
    # Never propose deletion. Additional copies may be under a retention hold.
    days = {point.date(): point for point in sorted(verified)}
    daily_keys = [anchor - timedelta(days=d) for d in range(7)]
    weekly_edge = anchor - timedelta(days=7)
    monday = weekly_edge - timedelta(days=weekly_edge.weekday())
    weeks = {
        day - timedelta(days=day.weekday()): point
        for day, point in days.items()
        if day <= weekly_edge
    }
    weekly_keys = [monday - timedelta(weeks=w) for w in range(4)]
    plan = {
        "daily_utc": [days[d].isoformat() for d in daily_keys if d in days],
        "weekly_utc": [weeks[w].isoformat() for w in weekly_keys if w in weeks],
        "missing_days": [d.isoformat() for d in daily_keys if d not in days],
        "missing_weeks": [w.isoformat() for w in weekly_keys if w not in weeks],
    }
    daily = len(plan["daily_utc"])
    weekly = len(plan["weekly_utc"])
    if daily < 7:
        recovery.append("daily_retention")
    else:
        # Calendar coverage alone can conceal almost 48 hours between copies.
        recent = sorted(t for t in verified if t.date() >= daily_keys[-1])
        if any(b - a > timedelta(hours=24) for a, b in pairwise(recent)):
            recovery.append("daily_gap")
    if weekly < 4:
        recovery.append("weekly_retention")

    drill = data["restore"]
    if drill is None:
        recovery.append("isolated_restore")
    else:
        _schema(drill, (*RESTORE, *TIMES), RESTORE)
        source, loss, completed = (_timestamp(drill[k]) for k in TIMES)
        if (
            not source <= loss <= completed <= now
            or source not in verified
            or not all(drill[k] for k in RESTORE)
        ):
            recovery.append("restore_validation")
        if loss - source > timedelta(hours=24):
            recovery.append("measured_loss")
        if completed - loss > timedelta(hours=48):
            recovery.append("measured_restore")
    return {
        "capture_blockers": capture,
        "recovery_blockers": recovery,
        "required_bytes": required,
        "retention": plan,
        "daily": daily,
        "weekly": weekly,
        "age_hours": round(age.total_seconds() / 3600, 4) if age is not None else None,
    }


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("Duplicate field")
    return dict(items)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args(argv)
    try:
        doc = json.loads(
            args.evidence.read_text(encoding="utf-8-sig"), object_pairs_hook=unique
        )
        result = assess(doc, datetime.now(UTC))
    except (ValueError, TypeError, KeyError, OSError, OverflowError):
        print("Invalid backup evidence. Check the private inventory.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["capture_blockers"] or result["recovery_blockers"]))


if __name__ == "__main__":
    raise SystemExit(main())
