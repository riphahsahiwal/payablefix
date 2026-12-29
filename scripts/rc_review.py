"""Verify offline evidence. This script cannot release code or change a database."""

import argparse
import json
import re
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import launch_review

REQUIRED = {
    "ci.yml": {
        "Disposable restore and rollback",
        "E2E smoke (login, approve, reject)",
        "Web (lint, test, build)",
        "Dependency audit (pip-audit)",
        "Secret scan",
        *(f"API (ruff, mypy, pytest) / PostgreSQL {pg}" for pg in (16, 17)),
        *(
            f"Trial and accessibility ({browser})"
            for browser in ("msedge", "firefox", "webkit")
        ),
        *(
            f"scan-evaluation (rapidocr, {seed})"
            for seed in (27, 8191, 48271, 20261219, 20261220)
        ),
        *(f"scan-evaluation (tesseract, {seed})" for seed in (27, 8191)),
    },
    "docker-smoke.yml": {
        "Render blueprint references check",
        "Docker build and start",
        *(f"Recovery API / PostgreSQL 17 / {size} files" for size in (14, 21)),
    },
}


def valid_runs(runs, head):
    """Check the offline receipts. Operators still verify provenance on GitHub."""
    if not isinstance(runs, list) or len(runs) != len(REQUIRED):
        return False
    ids = set()
    seen = set()
    for run in runs:
        if not isinstance(run, dict) or set(run) != {"id", "head", "workflow", "jobs"}:
            return False
        workflow = run["workflow"]
        if (
            run["head"] != head
            or type(run["id"]) is not int
            or run["id"] <= 0
            or run["id"] in ids
            or not isinstance(workflow, str)
            or workflow not in REQUIRED
            or workflow in seen
        ):
            return False
        seen.add(workflow)
        ids.add(run["id"])
        jobs = run["jobs"]
        if not isinstance(jobs, list) or len(jobs) != len(REQUIRED[workflow]):
            return False
        if not all(
            isinstance(j, dict)
            and set(j) == {"name", "head", "result"}
            and isinstance(j["name"], str)
            and j["head"] == head
            and j["result"] == "success"
            for j in jobs
        ):
            return False
        if {j["name"] for j in jobs} != REQUIRED[workflow]:
            return False
    return True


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
    if any(data[key] == "0" * 40 for key in hashes):
        blockers.add("placeholder_revision")
    if (
        not data["ci"] == data["docker"] == data["candidate"]
        or data["checks"] != [17, 4]
        or not all(type(n) is int for n in data["checks"])
    ):
        blockers.add("candidate_checks")
    if (
        len({data["rollback_tree"], data["tree"], data["candidate"]}) != 3
        or data["schema"] != "verified"
    ):
        blockers.add("rollback")
    captured = datetime.fromisoformat(data["captured"])
    if not captured.tzinfo or not timedelta(0) <= now - captured <= timedelta(hours=24):
        blockers.add("backup_age")
    for key, count in [
        ("verified_windows", 28),
        ("verified_daily", 7),
        ("verified_weekly", 4),
    ]:
        if type(gates[key]) is not int or gates[key] != count:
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
    runs = json.loads(
        launch_review._read(folder / "runs.json"),
        object_pairs_hook=launch_review.inventory.unique,
    )
    if not valid_runs(runs, meta["candidate"]):
        report["ready_for_review"] = False
        report["blockers"].append("workflow_jobs")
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
    elif not rollback_available(git, meta["rollback_tree"]):
        report["ready_for_review"] = False
        report["blockers"].append("rollback_objects")
    return report


def rollback_available(git, tree):
    """Walk the local rollback tree without downloading missing objects."""
    try:
        objects = git(
            "--no-lazy-fetch",
            "rev-list",
            "--objects",
            "--no-object-names",
            "--missing=print",
            tree,
            "--",
        ).splitlines()
    except (OSError, subprocess.CalledProcessError):
        return False
    return (
        len(objects) > 1
        and tree in objects
        and all(re.fullmatch("[0-9a-f]{40}", obj) for obj in objects)
    )


def release_plan(report, failure=None):
    """Rehearse a stop at any checkpoint. Never run a provider or database command."""
    steps = [
        "freeze_intake",
        "confirm_backup",
        "verify_rollback_image",
        "schema_compatibility",
        "api_health",
        "browser_smoke",
        "tenant_and_payment_denials",
        "owner_review",
    ]
    if failure is not None and failure not in steps:
        raise ValueError("Unknown rehearsal checkpoint")
    plan = {"executable": False, "checks": [], "action": "blocked"}
    if (
        report.get("ready_for_review") is not True
        or report.get("release_authorized") is not False
        or report.get("blockers") != []
    ):
        return plan
    if failure is None:
        return {**plan, "checks": steps, "action": "await_owner"}
    return {
        **plan,
        "checks": steps[: steps.index(failure) + 1],
        "action": "freeze",
        "rollback": "require_operator"
        if steps.index(failure) < 4
        else "verify_compatible_previous_build",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--simulate-stop")
    args = parser.parse_args()
    try:
        result = inspect(args.folder, datetime.now(UTC))
        result["dry_run"] = release_plan(result, args.simulate_stop)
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
    raise SystemExit(0 if result["dry_run"]["action"] == "await_owner" else 1)
