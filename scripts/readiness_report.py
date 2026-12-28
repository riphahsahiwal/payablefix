"""Private offline release and pilot reports. Reads only small non-secret JSON."""

import argparse
import json
import re
import subprocess
from collections import Counter
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from statistics import median

import launch_review
import rc_review

FLAGS = (
    "readonly_export",
    "audit_verified",
    "file_hashes_verified",
    "runtime_least_privilege",
    "cross_tenant_denied",
    "anonymous_denied",
    "financial_actions_denied",
    "outbound_blocked",
    "isolated",
    "rollback_both_schemas",
)
ISSUES = {
    "access",
    "amount",
    "missing_source",
    "language",
    "navigation",
    "speed",
    "none",
}
TASKS = {"duplicate", "invoice", "split", "settlement", "journal"}


def recovery(proof, captured, now):
    """Cross-check the chosen generation against independently reported restore counts."""
    if type(proof) is not dict or set(proof) != set(FLAGS) | {
        "source_utc",
        "postgres_major",
        "source_counts",
        "restored_counts",
    }:
        raise ValueError
    holds = [k for k in FLAGS if proof[k] is not True]
    if type(proof["postgres_major"]) is not int or proof["postgres_major"] != 17:
        holds.append("restore_version")
    stamp = launch_review.backup._timestamp(proof["source_utc"])
    if stamp != launch_review.backup._timestamp(captured) or not timedelta(
        0
    ) <= now - stamp <= timedelta(hours=24):
        holds.append("restore_generation")
    counts = [proof[k] for k in ("source_counts", "restored_counts")]
    if counts[0] != counts[1] or not all(
        type(c) is list and len(c) == 3 and all(type(n) is int and n > 0 for n in c)
        for c in counts
    ):
        holds.append("inventory_mismatch")
    return holds


def feedback(rows):
    if not isinstance(rows, list) or len(rows) > 500:
        raise ValueError
    seen = set()
    sessions = set()
    issues = Counter()
    outcomes = Counter()
    times = []
    for row in rows:
        if type(row) is not dict or set(row) != {
            "session",
            "task",
            "outcome",
            "seconds",
            "issue",
        }:
            raise ValueError
        key = row["session"], row["task"]
        if (
            not re.fullmatch(r"R[1-9][0-9]?", key[0])
            or key[1] not in TASKS
            or key in seen
        ):
            raise ValueError
        outcome = row["outcome"]
        if (
            outcome not in ("correct", "incorrect", "unresolved", "unsafe")
            or row["issue"] not in ISSUES
        ):
            raise ValueError
        if type(row["seconds"]) is not int or not 1 <= row["seconds"] <= 3600:
            raise ValueError
        seen.add(key)
        sessions.add(key[0])
        outcomes[outcome] += 1
        if row["issue"] != "none":
            issues[row["issue"]] += 1
        if outcome == "correct":
            times.append(Decimal(row["seconds"]))
    return {
        "participants": len(sessions),
        "tasks": len(rows),
        "correct": len(times),
        "outcomes": dict(outcomes),
        "median_correct_seconds": str(median(times)) if times else None,
        "issues": dict(issues),
        "stop": bool(outcomes["unsafe"] or issues["access"]),
        "release_authorized": False,
    }


def triage(alerts):
    by_time = Counter()
    counts = Counter()
    seen = set()
    for alert in alerts:
        start = launch_review.backup._timestamp(alert["start"])
        if (
            start in seen
            or start != launch_review.evidence.monitor.window_start(start)
            or alert["status"] not in launch_review.WINDOW_STATES
        ):
            raise ValueError
        seen.add(start)
        by_time[start.strftime("%H:%M")] += 1
        counts[alert["status"]] += 1
    return {
        "missing_starts": counts["missed"],
        "probe_review": len(alerts) - counts["missed"],
        "utc_openings": dict(by_time),
        "reasons": dict(counts),
    }


def read(path):
    if path.is_symlink():
        raise ValueError
    return json.loads(
        launch_review._read(path), object_pairs_hook=launch_review.inventory.unique
    )


def inspect(folder, now):
    report = rc_review.inspect(folder, now)
    meta = read(folder / "candidate.json")
    backup = read(folder / "backup.json")
    details = read(folder / "restore-proof.json")
    report["blockers"].extend(recovery(details, meta["captured"], now))
    drill = backup["restore"]
    if not drill or launch_review.backup._timestamp(
        drill["source_utc"]
    ) != launch_review.backup._timestamp(details["source_utc"]):
        report["blockers"].append("drill_generation")
    report["ready_for_review"] = not report["blockers"]
    report["plan"] = rc_review.release_plan(report)
    report["triage"] = triage(read(folder / "monitor.json")["alerts"])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("feedback", "recovery", "monitor", "stops"))
    parser.add_argument("path", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        now = datetime.now(UTC)
        if args.mode == "stops":
            if args.path:
                raise ValueError
            synthetic = {
                "ready_for_review": True,
                "release_authorized": False,
                "blockers": [],
            }
            stages = rc_review.release_plan(synthetic)["checks"]
            data = {
                "synthetic": True,
                "release_authorized": False,
                "stops": {s: rc_review.release_plan(synthetic, s) for s in stages},
            }
        elif not args.path:
            raise ValueError
        elif args.mode == "feedback":
            data = feedback(read(args.path))
        elif args.mode == "monitor":
            report = read(args.path)
            data = {
                "blockers": launch_review._monitor_checks(report, now),
                **triage(report["alerts"]),
                "release_authorized": False,
            }
        else:
            data = inspect(args.path, now)
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        AttributeError,
        OverflowError,
        RecursionError,
        subprocess.CalledProcessError,
    ):
        raise SystemExit("Hold. Check the selected evidence and format.") from None
    print(json.dumps(data, indent=2))
    return int(bool(data.get("stop") or data.get("blockers")))


if __name__ == "__main__":
    raise SystemExit(main())
