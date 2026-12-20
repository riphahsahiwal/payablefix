"""Offline comparison of migration filenames and a proposed free hosting allowance.

No SQL, credentials, host traffic, deployment or permission changes. The operator
supplies filename-only metadata in canonical order, one name per line.
"""

import argparse
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "bytes_left",
    "reserve_bytes",
    "bytes_per_probe",
    "windows",
    "build_minutes_left",
    "build_minutes_needed",
    "billing_blocked",
}


def hosted():
    # Read the CI tuple as data. Never execute migration code.
    src = ast.parse((ROOT / "scripts/migrate-ci.py").read_text(encoding="utf8"))
    (node,) = (
        stmt.value
        for stmt in src.body
        if isinstance(stmt, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "MIGRATIONS" for t in stmt.targets)
    )
    names = ast.literal_eval(node)
    disk = {p.name for p in (ROOT / "supabase/migrations").glob("*.sql")}
    if (
        not isinstance(names, tuple)
        or not names
        or names[0] != "20261114130000_auth_stub.sql"
        or set(names) != disk
        or len(names) != len(disk)
    ):
        raise ValueError("Migration inventory mismatch")
    return names[1:]


def compare(observed):
    if (
        not observed
        or not all(isinstance(s, str) and s.strip() == s and s for s in observed)
        or len(set(observed)) != len(observed)
    ):
        raise ValueError("Expected a nonempty distinct ledger")
    names = hosted()
    return {
        "expected": len(names),
        "recorded": len(observed),
        "prefix": tuple(observed) == names[: len(observed)],
        "matches": tuple(observed) == names,
        "unknown_count": len(set(observed) - set(names)),
        "missing": [n for n in names if n not in observed],
    }


def cost(data):
    if type(data) is not dict or set(data) != FIELDS:
        raise ValueError("Unexpected planning inputs")
    for k, v in data.items():
        if v is None:
            continue
        if k == "billing_blocked":
            if type(v) is not bool:
                raise ValueError("Invalid billing decision")
        elif (
            type(v) is not int
            or v < 0
            or (not v and k in {"bytes_per_probe", "windows"})
        ):
            raise ValueError("Invalid allowance")
    blockers = []
    if data["billing_blocked"] is not True:
        blockers.append("billing_exposure")
    if (
        any(data[k] is None for k in ("build_minutes_left", "build_minutes_needed"))
        or data["build_minutes_left"] < data["build_minutes_needed"]
    ):
        blockers.append("build_capacity")
    planned = remaining = None
    if all(
        data[k] is not None
        for k in ("windows", "bytes_per_probe", "bytes_left", "reserve_bytes")
    ):
        planned = data["windows"] * data["bytes_per_probe"]
        remaining = data["bytes_left"] - data["reserve_bytes"] - planned
    if remaining is None or remaining < 0:
        blockers.append("traffic_capacity")
    return {
        "blockers": blockers,
        "planned_bytes": planned,
        "remaining_after_reserve": remaining,
    }


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("ledger", "budget"))
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        if not args.file.is_file() or args.file.stat().st_size > 65536:
            raise ValueError
        content = args.file.read_text(encoding="utf-8-sig")
        if args.check == "ledger":
            result = compare(content.splitlines())
            passed = result["matches"]
        else:
            result = cost(json.loads(content, object_pairs_hook=unique))
            passed = not result["blockers"]
    except (ValueError, TypeError, SyntaxError, OSError, RecursionError):
        parser.error("Invalid local metadata or configuration")
    print(json.dumps(result, indent=2))
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
