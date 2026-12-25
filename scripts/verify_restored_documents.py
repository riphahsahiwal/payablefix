#!/usr/bin/env python3
"""Verify stored invoice documents in a restored database (local drill).

Replaces the inline heredocs in ``scripts/backup-drill.sh`` and
``scripts/restore-drill.sh`` so the logic is unit-testable
(``scripts/tests/test_verify_restored_documents.py``).

Two behaviours the old heredoc got wrong on the 2026-11-22 baseline:

1. Every invoice row was treated as checkable, so the 13 dev invoices
   whose ``storage_path`` points at *another worktree's* storage dir
   (the dev DB is shared across worktrees) were reported MISSING and
   failed the drill — even though the backed-up storage copy was
   complete. Rows are now classified: a path under the backed-up
   storage root is in scope and must exist with a matching SHA-256;
   a path elsewhere is out of scope for this backup (reported, not
   failed — in production every path is under the one bucket, so
   ``--strict`` fails on any out-of-scope row).
2. The check could pass with 0 documents checked (P1 drill: every dev
   invoice had ``storage_path`` NULL). The drill scripts now insert a
   synthetic fixture invoice into the DRILL database before calling
   this, so ``checked`` is >= 1 on every run; this script still prints
   the counts honestly and exits 1 when checked == 0, so a silent
   0-document pass can never happen again.

Also parses the backup MANIFEST.txt ``[tables]`` / ``[migrations]``
sections (written by ``backup-drill.sh`` / ``backup-scheduled.sh``)
for the manifest-based row-count check in ``restore-drill.sh``.

Usage:
  python3 scripts/verify_restored_documents.py <db> <drill_storage> <source_storage> [--strict]
  db:             restored (drill) database name
  drill_storage:  storage copy to read files from
  source_storage: storage dir that was backed up (recorded paths are
                  resolved relative to this root)
  --strict:       fail when any row is out of scope (production shape)
Exit 0 only when every in-scope file exists with a matching SHA-256
(and at least one document was checked, and --strict has no
out-of-scope rows).
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "apps" / "api" / "src"))

PGURL = "postgresql://postgres:postgres@127.0.0.1:5432"


def relative_key(storage_path: str, source_root: Path) -> Path | None:
    """Portable key of a stored file: its path relative to the storage
    root it was recorded under. ``None`` when the recorded path is not
    under that root — the file belongs to a different storage copy
    (out of scope for this backup)."""
    try:
        return Path(storage_path).relative_to(source_root)
    except ValueError:
        return None


def check_documents(rows, storage_root: Path, source_root: Path) -> dict:
    """Check invoice rows against a storage copy.

    ``rows``: dicts with ``id``, ``file_sha256``, ``storage_path``.
    Returns ``checked`` / ``missing`` / ``mismatched`` / ``out_of_scope``
    counts plus a ``details`` list of MISSING / MISMATCH lines.
    """
    checked = missing = mismatched = out_of_scope = 0
    details: list[str] = []
    for row in rows:
        key = relative_key(row["storage_path"], source_root)
        if key is None:
            out_of_scope += 1
            continue
        checked += 1
        path = storage_root / key
        try:
            if (
                ".." in key.parts
                or not key.parts
                or not path.resolve(strict=True).is_relative_to(
                    storage_root.resolve(strict=True)
                )
                or not path.is_file()
            ):
                raise ValueError
            with path.open("rb") as copied:
                digest = hashlib.file_digest(copied, "sha256").hexdigest()
        except (OSError, RuntimeError, ValueError):
            details.append(f"MISSING or invalid document at row {checked}")
            missing += 1
            continue
        if digest != row["file_sha256"]:
            details.append(f"HASH MISMATCH at row {checked}")
            mismatched += 1
    return {
        "checked": checked,
        "missing": missing,
        "mismatched": mismatched,
        "out_of_scope": out_of_scope,
        "details": details,
    }


def parse_manifest_counts(manifest_text: str) -> tuple[dict[str, int], list[str]]:
    """Parse the ``[tables]`` / ``[migrations]`` sections of a backup
    MANIFEST.txt. Manifests written before those sections existed
    return empty counts / migrations for legacy inspection only."""
    counts: dict[str, int] = {}
    migrations: list[str] = []
    section = None
    for line in manifest_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line == "[tables]":
            if section:
                raise ValueError("Repeated table section")
            section = "tables"
            continue
        if line == "[migrations]":
            if section != "tables" or not counts:
                raise ValueError("Missing table counts or repeated migration section")
            section = "migrations"
            continue
        if section == "tables":
            match = re.fullmatch(r"([a-z_][a-z_0-9]*): ([0-9]{1,19})", line)
            if not match or match[1] in counts:
                raise ValueError("Invalid or repeated table count")
            counts[match[1]] = int(match[2])
        elif section == "migrations":
            if (
                not re.fullmatch(r"[0-9]{14}_[a-zA-Z0-9_]+\.sql", line)
                or line in migrations
            ):
                raise ValueError("Invalid or repeated migration filename")
            migrations.append(line)
        elif line.startswith("["):
            raise ValueError("Unexpected manifest section")
    if not manifest_text.strip() or (section and not migrations):
        raise ValueError("Incomplete manifest")
    return counts, migrations


def compare_counts(expected: dict[str, int], actual: dict[str, int]) -> list[str]:
    """Mismatch descriptions between expected (manifest) and actual
    (restored DB) per-table counts. Empty means they agree."""
    diffs = []
    for table in sorted(set(expected) | set(actual)):
        if expected.get(table) != actual.get(table):
            diffs.append(
                f"MISMATCH {table}: expected={expected.get(table)}"
                f" restored={actual.get(table)}"
            )
    return diffs


def check_manifest(manifest_path: Path, db: str) -> int:
    """Verify a restored DB against a backup MANIFEST.txt.

    Compares per-table counts in ``db`` with the manifest's ``[tables]``
    section and the restored ``schema_migrations`` with the manifest's
    ``[migrations]`` section. Both sections are mandatory for verification.
    """
    import psycopg

    try:
        counts, migrations = parse_manifest_counts(
            manifest_path.read_text(encoding="utf8")
        )
        if not counts or not migrations:
            raise ValueError
    except (OSError, ValueError):
        print("FAIL: manifest needs valid table counts and migration filenames")
        return 1
    with (
        psycopg.connect(f"{PGURL}/{db}", row_factory=psycopg.rows.dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT table_name FROM information_schema.tables"
            " WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
            " ORDER BY 1"
        )
        tables = [r["table_name"] for r in cur.fetchall()]
        actual: dict[str, int] = {}
        for table in tables:
            cur.execute(f"SELECT count(*) AS n FROM public.{table}")
            actual[table] = cur.fetchone()["n"]
        cur.execute("SELECT filename FROM public.schema_migrations ORDER BY 1")
        restored_migrations = [r["filename"] for r in cur.fetchall()]
    diffs = compare_counts(counts, actual)
    for line in diffs:
        print(line)
    if not diffs:
        print(f"row counts: all {len(actual)} tables match the manifest")
    migration_ok = migrations == restored_migrations
    if migration_ok:
        print(f"schema_migrations matches the manifest ({len(migrations)} files)")
    else:
        print("MISMATCH schema_migrations: manifest vs restored DB differ")
    return 0 if (not diffs and migration_ok) else 1


def main(argv: list[str]) -> int:
    import psycopg

    if argv and argv[0] == "--check-manifest":
        if len(argv) != 3:
            print(
                "usage: verify_restored_documents.py --check-manifest <manifest> <db>",
                file=sys.stderr,
            )
            return 2
        return check_manifest(Path(argv[1]), argv[2])

    strict = "--strict" in argv
    args = [a for a in argv if a != "--strict"]
    if len(args) != 3:
        print(
            "usage: verify_restored_documents.py <db> <drill_storage>"
            " <source_storage> [--strict]",
            file=sys.stderr,
        )
        return 2
    db, drill_storage, source_storage = args[0], Path(args[1]), Path(args[2])
    with (
        psycopg.connect(f"{PGURL}/{db}", row_factory=psycopg.rows.dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.invoices "
            "WHERE file_sha256 IS NOT NULL AND storage_path IS NULL"
        )
        no_path = cur.fetchone()["n"]
        cur.execute(
            "SELECT id, file_sha256, storage_path FROM public.invoices "
            "WHERE storage_path IS NOT NULL"
        )
        rows = cur.fetchall()
    print(f"invoices with a stored file: {len(rows)} (no path recorded: {no_path})")
    result = check_documents(rows, drill_storage, source_storage)
    for line in result["details"]:
        print(line)
    print(
        f"documents checked: {result['checked']}, missing: {result['missing']},"
        f" hash mismatches: {result['mismatched']},"
        f" out of scope for this backup: {result['out_of_scope']}"
    )
    ok = (
        result["missing"] == 0
        and result["mismatched"] == 0
        and result["checked"] > 0
        and (not strict or (no_path == 0 and result["out_of_scope"] == 0))
    )
    if result["checked"] == 0:
        print("FAIL: 0 documents checked — the document check proved nothing")
    if strict and (no_path or result["out_of_scope"]):
        print("FAIL: unrecorded or out-of-scope document paths in strict mode")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
