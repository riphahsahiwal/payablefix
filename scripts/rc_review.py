"""Verify offline evidence. This script cannot release code or change a database."""

import argparse
import json
import re
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import launch_review


def decide(data, gates, now):
    flags = {"destination_approved", "isolated_restore", "no_cost", "financial_hold"}
    hashes = {"candidate", "tree", "docker", "ci", "rollback_tree"}
    if (
        set(data) != flags | hashes | {"checks", "captured", "schema"}
        or not all(type(data[k]) is bool for k in flags)
        or not all(
            type(data[k]) is str and re.fullmatch("[0-9a-f]{40}", data[k])
            for k in hashes
        )
    ):
        raise ValueError("Invalid decision fields")
    blockers = set(gates["blockers"])
    blockers.update(f for f in flags if not data[f])
    if not data["ci"] == data["docker"] == data["candidate"] or data["checks"] != [
        17,
        4,
    ]:
        blockers.add("candidate_checks")
    if data["rollback_tree"] == data["tree"] or data["schema"] != "verified":
        blockers.add("rollback")
    captured = datetime.fromisoformat(data["captured"])
    if not captured.tzinfo or not timedelta(0) <= now - captured <= timedelta(hours=24):
        blockers.add("backup_age")
    for key, count in [
        ("verified_windows", 28),
        ("verified_daily", 7),
        ("verified_weekly", 4),
    ]:
        if gates[key] != count:
            blockers.add(key)
    return {
        "ready_for_review": not blockers,
        "release_authorized": False,
        "blockers": sorted(blockers),
    }


def inspect(folder, now):
    evidence = launch_review.assess(folder, now)
    meta = json.loads(
        launch_review._read(folder / "candidate.json"),
        object_pairs_hook=launch_review.inventory.unique,
    )
    report = decide(meta, evidence, now)
    backup = json.loads(
        launch_review._read(folder / "backup.json"),
        object_pairs_hook=launch_review.inventory.unique,
    )
    copies = [
        launch_review.backup._timestamp(r["utc"])
        for r in backup["copies"]
        if r["verified"] and r["protected"]
    ]
    if not copies or max(copies) != datetime.fromisoformat(meta["captured"]):
        report["ready_for_review"] = False
        report["blockers"].append("capture_mismatch")

    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=launch_review.ROOT, stderr=subprocess.DEVNULL, text=True
        ).strip()

    if (
        git("rev-parse", "HEAD") != meta["candidate"]
        or git("rev-parse", "HEAD^{tree}") != meta["tree"]
        or git("status", "--porcelain")
        or git("rev-parse", meta["rollback_tree"] + "^{tree}") != meta["rollback_tree"]
    ):
        report["ready_for_review"] = False
        report["blockers"].append("workspace")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    try:
        result = inspect(parser.parse_args().folder, datetime.now(UTC))
    except (
        TypeError,
        KeyError,
        AttributeError,
        OSError,
        ValueError,
        subprocess.CalledProcessError,
    ):
        raise SystemExit(
            "Missing or invalid release evidence. Keep release on hold."
        ) from None
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["ready_for_review"] else 1)
