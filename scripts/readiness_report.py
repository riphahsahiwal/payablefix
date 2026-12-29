"""Private offline release and pilot reports. Reads only small non-secret JSON."""

import argparse
import hashlib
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


def digest(value):
    return (
        isinstance(value, str)
        and re.fullmatch("[a-f0-9]{64}", value) is not None
        and value != "0" * 64
    )


def compare_inventories(source, restored):
    """Compare two private inventories. Leave all operator checks unconfirmed."""
    parts = ("database", "auth", "files")
    keys = {"source_utc", "role", "archive_sha256", *parts}
    report = dict.fromkeys(FLAGS, False)
    report["postgres_major"] = None
    for data, role in ((source, "source"), (restored, "restore")):
        if (
            type(data) is not dict
            or data.keys() != keys
            or data["role"] != role
            or not digest(data["archive_sha256"])
        ):
            raise ValueError
        stamp = launch_review.backup._timestamp(data["source_utc"])
        if stamp != launch_review.backup._timestamp(source["source_utc"]):
            raise ValueError
        report["source_utc"] = stamp.isoformat()
        fingerprints = {}
        counts = []
        used = {data["archive_sha256"]}
        for part in parts:
            entries = data[part]
            if (
                not isinstance(entries, list)
                or not entries
                or not all(map(digest, entries))
                or len(set(entries)) != len(entries)
                or not used.isdisjoint(entries)
            ):
                raise ValueError
            used.update(entries)
            # Each entry already includes its stable logical key. Order is immaterial.
            payload = "|".join([part, *sorted(entries)]).encode("ascii")
            fingerprints[part] = hashlib.sha256(payload).hexdigest()
            counts.append(len(entries))
        prefix = "source" if role == "source" else "restored"
        report[prefix + "_sha256"] = fingerprints
        report[prefix + "_counts"] = counts
    if (
        source["archive_sha256"] != restored["archive_sha256"]
        or report["source_sha256"] != report["restored_sha256"]
    ):
        raise ValueError
    report["encrypted_sha256"] = source["archive_sha256"]
    report["retrieved_sha256"] = restored["archive_sha256"]
    return report


def recovery(proof, captured, now):
    """Compare the protected generation, encrypted bytes and logical inventories."""
    fingerprints = {
        "source_sha256",
        "restored_sha256",
        "encrypted_sha256",
        "retrieved_sha256",
    }
    if type(proof) is not dict or set(proof) - fingerprints != set(FLAGS) | {
        "source_utc",
        "postgres_major",
        "source_counts",
        "restored_counts",
    }:
        raise ValueError
    holds = [k for k in FLAGS if proof[k] is not True]

    if not fingerprints <= proof.keys():
        holds.append("content_evidence")
    else:
        source = proof["source_sha256"]
        if (
            type(source) is not dict
            or set(source) != {"database", "auth", "files"}
            or not all(map(digest, source.values()))
            or len(set(source.values())) != 3
            or proof["encrypted_sha256"] in source.values()
            or source != proof["restored_sha256"]
        ):
            holds.append("content_mismatch")
        if (
            not digest(proof["encrypted_sha256"])
            or proof["encrypted_sha256"] != proof["retrieved_sha256"]
        ):
            holds.append("archive_mismatch")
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


def archive_issues(backup, register, proof):
    """Join protected points to independent return receipts and one exact restore."""

    def versioned(row, fields):
        return (
            type(row) is dict
            and set(row) == set(fields.split())
            and type(row["version"]) is int
            and row["version"] == 1
        )

    if (
        not versioned(
            register, "version copies recovered_sha256 recovered_archive_sha256"
        )
        or type(register["copies"]) is not list
    ):
        return ["invalid_register"]
    timestamp = launch_review.backup._timestamp
    expected = {
        timestamp(c["utc"])
        for c in backup["copies"]
        if c["verified"] and c["protected"]
    }
    actual = {}
    archives = set()
    inventories = set()
    problems = set()
    for item in register["copies"]:
        if (
            type(item) is not dict
            or set(item)
            != {"utc", "receipt", "returned_sha256", "returned_bytes", "source_sha256"}
            or not versioned(item["receipt"], "version size content archive")
        ):
            return ["invalid_receipt"]
        stamp = timestamp(item["utc"])
        r = item["receipt"]
        if not all(
            digest(value)
            for value in (
                r["content"],
                r["archive"],
                item["source_sha256"],
                item["returned_sha256"],
            )
        ):
            return ["invalid_fingerprint"]
        if stamp in actual or r["archive"] in archives:
            problems.add("reused_receipt")
        if (
            type(r["size"]) is not int
            or type(item["returned_bytes"]) is not int
            or not 0 < r["size"] <= (backup["generation_bytes"] or 0)
            or r["size"] != item["returned_bytes"]
            or r["archive"] != item["returned_sha256"]
        ):
            problems.add("returned_archive")
        if r["content"] != item["source_sha256"]:
            problems.add("inventory_fingerprint")
        actual[stamp] = r
        archives.add(r["archive"])
        inventories.add(r["content"])
    if archives & inventories:
        problems.add("reused_fingerprint")
    if not expected or actual.keys() != expected:
        problems.add("receipt_coverage")
    drill = actual.get(timestamp(proof["source_utc"]))
    if (
        not drill
        or drill["archive"] != proof.get("encrypted_sha256")
        or drill["archive"] != proof.get("retrieved_sha256")
        or drill["archive"] != register["recovered_archive_sha256"]
        or drill["content"] != register["recovered_sha256"]
    ):
        problems.add("drill_receipt")
    return sorted(problems)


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
    stats = {}
    for task in sorted(TASKS):
        attempts = [row for row in rows if row["task"] == task]
        counts = Counter(row["outcome"] for row in attempts)
        correct = [
            Decimal(row["seconds"]) for row in attempts if row["outcome"] == "correct"
        ]
        stats[task] = {
            "attempts": len(attempts),
            **{k: counts[k] for k in ("correct", "unsafe", "unresolved", "incorrect")},
            "median_correct_seconds": str(median(correct)) if correct else None,
        }
    return {
        "completed_sessions": sum(all((s, t) in seen for t in TASKS) for s in sessions),
        "missing_tasks": len(sessions) * len(TASKS) - len(rows),
        "by_task": stats,
        "repeat_tasks": [
            t
            for t, summary in stats.items()
            if summary["correct"] != summary["attempts"]
        ],
        "missing_by_task": {t: len(sessions) - s["attempts"] for t, s in stats.items()},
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


def incidents(alerts, records):
    """Attach optional step evidence to failed windows only. Never infer uptime."""
    pending = {a["start"] for a in alerts if a["status"] == "failed"}
    names = dict(
        zip(
            launch_review.evidence.STEPS,
            ("site_step", "api_step", "auth_step"),
            strict=True,
        )
    )
    names["Run set -euo pipefail"] = "selector_step"
    seen = set()
    summary = Counter()
    if type(records) is not list:
        raise ValueError
    for record in records:
        if type(record) is not dict or record.keys() != {
            "start",
            "id",
            "minutes",
            "failed",
        }:
            raise ValueError
        step = record["failed"]
        rid = record["id"]
        minutes = record["minutes"]
        if (
            record["start"] not in pending
            or type(rid) is not int
            or rid <= 0
            or rid in seen
            or type(minutes) is not int
            or not 0 <= minutes < 360
            or type(step) is not list
            or not all(isinstance(s, str) for s in step)
        ):
            raise ValueError
        seen.add(rid)
        pending.remove(record["start"])
        name = names.get(step[0], "unclassified") if len(step) == 1 else "unclassified"
        if name == "site_step" and minutes >= 180:
            name = "late_site_step"
        summary[name] += 1
    if pending:
        summary["unclassified"] += len(pending)
    return dict(summary)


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
    register = folder / "register.json"
    if not register.exists():
        report["blockers"].append("missing_register")
    else:
        report["blockers"].extend(archive_issues(backup, read(register), details))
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
    parser.add_argument(
        "mode", choices=("feedback", "recovery", "monitor", "stops", "inventories")
    )
    parser.add_argument("path", type=Path, nargs="?")
    parser.add_argument("--steps", type=Path)
    parser.add_argument("--restored", type=Path)
    args = parser.parse_args()
    try:
        if (args.steps and args.mode != "monitor") or (
            args.restored and args.mode != "inventories"
        ):
            raise ValueError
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
        elif args.mode == "inventories":
            if not args.restored or args.path.samefile(args.restored):
                raise ValueError
            data = compare_inventories(read(args.path), read(args.restored))
        elif args.mode == "feedback":
            data = feedback(read(args.path))
        elif args.mode == "monitor":
            report = read(args.path)
            data = {
                "blockers": launch_review._monitor_checks(report, now),
                **triage(report["alerts"]),
                "failed_steps": incidents(
                    report["alerts"], read(args.steps) if args.steps else []
                ),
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
