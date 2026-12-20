"""Combine non-secret launch evidence offline. Never grant release authority."""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import backup_readiness as backup
import monitor_evidence as evidence
import review_inventory as inventory

ROOT = Path(__file__).resolve().parents[1]
FLAGS = (
    "owner_only",
    "independent_copy",
    "key_stored_separately",
    "encrypted_before_transfer",
    "isolated_restore_target",
    "database_allowance_confirmed",
)
COUNTS = (
    "archive_capacity_bytes",
    "protected_workspace_bytes",
    "netlify_credits_left",
    "netlify_credits_needed",
    "runtime_minutes_left",
    "runtime_minutes_needed",
)
WINDOW_STATES = {"failed", "retried", "late", "missed", "unverified", "incomplete"}


def _read(path):
    if not path.is_file() or path.stat().st_size > 1_048_576:
        raise ValueError("Expected a small inventory file")
    return path.read_text(encoding="utf-8-sig")


def _monitor_checks(report, now):
    # Reconstruct closed slots from the probe report rather than trusting its total.
    at = evidence.monitor._utc(report["as_of"])
    end = evidence.monitor.window_start(at)
    if at > now or type(report["alerts"]) is not list:
        raise ValueError("Invalid monitoring time or alerts")
    slots = {
        (end - i * evidence.monitor.INTERVAL).isoformat(): "success"
        for i in range(28, 0, -1)
    }
    for alert in report["alerts"]:
        stamp = alert["start"]
        if slots.get(stamp) != "success" or alert["status"] not in WINDOW_STATES:
            raise ValueError("Unexpected or duplicate slot")
        slots[stamp] = alert["status"]
    expected = evidence.progress([{"start": k, "status": v} for k, v in slots.items()])
    if (
        type(report["verified"]) is not int
        or report["verified"] != 28 - len(report["alerts"])
        or type(report["expected"]) is not int
        or report["expected"] != 28
        or report["projection_if_all_pass"] != expected
    ):
        raise ValueError("Inconsistent monitoring totals")
    blockers = []
    if end != evidence.monitor.window_start(now):
        blockers.append("stale_monitoring")
    if report["verified"] != 28:
        blockers.append("monitoring_gaps")
    return blockers


def _capacity_checks(capacity, generation, restore):
    if type(capacity) is not dict or set(capacity) != set(FLAGS + COUNTS):
        raise ValueError("Expected capacity fields")
    for key in FLAGS:
        if capacity[key] is not None and type(capacity[key]) is not bool:
            raise ValueError("Expected a status")
    for key in COUNTS:
        value = capacity[key]
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("Expected nonnegative whole units")

    blockers = [key for key in FLAGS if capacity[key] is not True]
    for label, available, required in (
        (
            "archive_capacity",
            capacity["archive_capacity_bytes"],
            12 * generation if generation else None,
        ),
        ("workspace", capacity["protected_workspace_bytes"], restore),
        (
            "netlify_credits",
            capacity["netlify_credits_left"],
            capacity["netlify_credits_needed"],
        ),
        (
            "runtime",
            capacity["runtime_minutes_left"],
            capacity["runtime_minutes_needed"],
        ),
    ):
        if not required or available is None or available < required:
            blockers.append(label)
    return blockers


def assess(folder, now):
    def load(name):
        return json.loads(
            _read(folder / (name + ".json")), object_pairs_hook=inventory.unique
        )

    ledger = inventory.compare(_read(folder / "ledger.txt").splitlines())
    budget = inventory.cost(load("budget"))
    source = load("backup")
    recovery = backup.assess(source, now)
    report = load("monitor")
    blockers = _monitor_checks(report, now)
    blockers.extend(
        _capacity_checks(
            load("capacity"),
            source["generation_bytes"],
            source["restore_workspace_bytes"],
        )
    )
    blockers.extend(budget["blockers"])
    blockers.extend(recovery["capture_blockers"])
    blockers.extend(recovery["recovery_blockers"])
    if not ledger["matches"]:
        blockers.append("ledger")
    return {
        "release_authorized": False,
        "blockers": sorted(set(blockers)),
        "verified_windows": report["verified"],
        "ledger_count": ledger["recorded"],
        "expected_files": ledger["expected"],
        "verified_daily": recovery["daily"],
        "verified_weekly": recovery["weekly"],
        "capacity_required_bytes": recovery["required_bytes"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    try:
        result = assess(args.folder, datetime.now(UTC))
    except (
        KeyError,
        OSError,
        ValueError,
        TypeError,
        OverflowError,
        AttributeError,
        SyntaxError,
        RecursionError,
    ):
        print(
            "Invalid or missing launch evidence. Review the five local inputs.",
            file=sys.stderr,
        )
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["blockers"]))


if __name__ == "__main__":
    raise SystemExit(main())
