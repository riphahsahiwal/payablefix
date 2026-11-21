#!/usr/bin/env bash
# Restore drill: restore a backup directory into a scratch LOCAL database
# and verify it (P1 workstream, 2026-11-22).
#
# This is the restore half of the backup pair. `scripts/backup-drill.sh`
# proves the tooling end to end from the live dev DB; this script proves
# that a backup directory *as stored* (the artifact a cron would leave
# behind) restores and verifies on its own — the shape a future hosted
# restore will use. It never touches a hosted database, never reads a
# hosted credential, and only ever restores LOCAL synthetic data into a
# scratch database that it drops again at the end.
#
# What it verifies (docs/recovery/RESTORE_VERIFICATION.md):
#   1. the manifest's dump SHA-256 matches the dump file on disk;
#   2. pg_restore succeeds into a fresh scratch database;
#   3. the restored schema version matches the repo (schema_migrations
#      contains exactly the migrations in supabase/migrations);
#   4. RLS is still forced on every app table (excluding the
#      schema_migrations bookkeeping table, which the source does
#      not force RLS on) and the policy count matches the source
#      database (policies come back from the dump);
#   5. every stored document's bytes match its recorded SHA-256, and
#      the storage copy matches the backup's storage.sha256 list;
#   6. the audit hash chain verifies end to end for every tenant.
#
# Usage:
#   bash scripts/restore-drill.sh <backup_dir> [source_db] [work_dir]
#   backup_dir: e.g. backups/backup-20261115-091805 (or backups/LATEST)
#   source_db:  the database the backup was taken from (default ap_invoice_dev)
#   work_dir:   scratch area (default _bootstrap-logs/restore-drill)
# Requires: pg_dump/pg_restore/psql on PATH (postgresql-16), python3
# with the API venv for the audit-chain check.
#
# A local drill is NEVER presented as a hosted restore: it proves the
# tooling and the procedure on synthetic data. The recovery gate stays
# OPEN until a restore is verified against the hosted project with
# founder approval (see docs/recovery/GAP_REGISTER.md).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="${1:?usage: restore-drill.sh <backup_dir> [source_db] [work_dir]}"
# Canonicalize: step 5 cds into the drill storage copy before
# reading storage.sha256, so a relative backup path would stop
# resolving there (a relative path failed the drill 2026-11-22).
BACKUP_DIR="$(cd "$BACKUP_DIR" && pwd)"
SRC_DB="${2:-ap_invoice_dev}"
WORK="${3:-$ROOT/_bootstrap-logs/restore-drill}"
SCRATCH_DB="ap_invoice_restore_drill"
PGURL="postgresql://postgres:postgres@127.0.0.1:5432"

export PATH="$HOME/.local/bin:/usr/lib/postgresql/16/bin:$PATH"
mkdir -p "$WORK"
LOG="$WORK/restore-drill.log"
: > "$LOG"
exec > >(tee -a "$LOG") 2>&1

DUMP="$BACKUP_DIR/$SRC_DB.dump"
STORAGE_BACKUP="$BACKUP_DIR/storage"
DRILL_STORAGE="$WORK/drill-storage"

fail=0
note() { echo "--- $*"; }

cleanup() {
    echo "--- cleaning up scratch database and drill storage copy"
    psql "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $SCRATCH_DB;" >/dev/null
    rm -rf "$DRILL_STORAGE"
}
trap cleanup EXIT

[ -f "$DUMP" ] || { echo "FAIL: no dump at $DUMP"; exit 1; }
[ -d "$STORAGE_BACKUP" ] || { echo "FAIL: no storage copy at $STORAGE_BACKUP"; exit 1; }
[ -f "$BACKUP_DIR/MANIFEST.txt" ] || { echo "FAIL: no MANIFEST.txt in $BACKUP_DIR"; exit 1; }

note "1. manifest dump SHA-256 matches the dump file"
MANIFEST_SHA="$(grep '^dump_sha256:' "$BACKUP_DIR/MANIFEST.txt" | cut -d' ' -f2)"
ACTUAL_SHA="$(sha256sum "$DUMP" | cut -d' ' -f1)"
if [ "$MANIFEST_SHA" != "$ACTUAL_SHA" ]; then
    echo "FAIL: manifest sha $MANIFEST_SHA != actual $ACTUAL_SHA"
    exit 1
fi
echo "dump sha256 matches: $ACTUAL_SHA"

note "2. restore into scratch database $SCRATCH_DB"
START=$(date +%s)
psql "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $SCRATCH_DB;" >/dev/null
psql "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "CREATE DATABASE $SCRATCH_DB;" >/dev/null
pg_restore -d "$PGURL/$SCRATCH_DB" --no-owner --no-privileges "$DUMP" 2>&1 \
    | grep -v "^pg_restore: warning:" || true
RESTORE_SECS=$(( $(date +%s) - START ))
echo "restore took ${RESTORE_SECS}s"

note "3. schema version matches the repo migrations"
REPO_MIGRATIONS=$(ls "$ROOT/supabase/migrations/"*.sql | xargs -n1 basename | sort)
RESTORED_MIGRATIONS=$(psql "$PGURL/$SCRATCH_DB" -t -A -c \
    "SELECT filename FROM public.schema_migrations ORDER BY 1;")
if [ "$REPO_MIGRATIONS" != "$RESTORED_MIGRATIONS" ]; then
    echo "FAIL: schema_migrations in the restored DB does not match supabase/migrations/"
    echo "repo:"; echo "$REPO_MIGRATIONS"
    echo "restored:"; echo "$RESTORED_MIGRATIONS"
    exit 1
fi
echo "schema_migrations matches the repo ($(echo "$REPO_MIGRATIONS" | wc -l) files)"

note "4. RLS forced + policy counts match the source database"
# Every app table must have FORCE RLS. public.schema_migrations is
# excluded: it is migration-tooling bookkeeping (owned by
# db-migrate.sh / migrate-ci.py, not tenant-scoped app data), and
# the source database itself does not force RLS on it — a faithful
# restore reproduces that, so requiring it here would fail every
# correct restore.
psql "$PGURL/$SCRATCH_DB" -t -A -c \
    "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
     WHERE n.nspname = 'public' AND c.relkind = 'r'
     AND c.relname <> 'schema_migrations'
     AND NOT c.relforcerowsecurity;" | grep -qx 0 \
    || { echo "FAIL: a public app table in the restored DB does not have FORCE RLS"; exit 1; }
SRC_POLICIES=$(psql "$PGURL/$SRC_DB" -t -A -c \
    "SELECT count(*) FROM pg_policies WHERE schemaname = 'public';")
RESTORED_POLICIES=$(psql "$PGURL/$SCRATCH_DB" -t -A -c \
    "SELECT count(*) FROM pg_policies WHERE schemaname = 'public';")
if [ "$SRC_POLICIES" != "$RESTORED_POLICIES" ]; then
    echo "FAIL: policy count differs (source=$SRC_POLICIES restored=$RESTORED_POLICIES)"
    exit 1
fi
echo "FORCE RLS on all public app tables; $RESTORED_POLICIES policies (matches source)"

note "5. stored documents match their recorded SHA-256 + storage.sha256 list"
rm -rf "$DRILL_STORAGE"
cp -a "$STORAGE_BACKUP" "$DRILL_STORAGE"
if [ -f "$BACKUP_DIR/storage.sha256" ]; then
    (cd "$DRILL_STORAGE" && sha256sum -c "$BACKUP_DIR/storage.sha256" --quiet) \
        || { echo "FAIL: storage copy does not match storage.sha256"; exit 1; }
    echo "storage copy matches storage.sha256"
fi
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" - "$SCRATCH_DB" "$DRILL_STORAGE" <<'PYEOF'
import hashlib
import sys
from pathlib import Path

import psycopg

db, storage_root = sys.argv[1], Path(sys.argv[2])
with psycopg.connect(
    f"postgresql://postgres:postgres@127.0.0.1:5432/{db}",
    row_factory=psycopg.rows.dict_row,
) as conn, conn.cursor() as cur:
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
missing, bad = 0, 0
for row in rows:
    rel = Path(row["storage_path"]).relative_to(
        Path(row["storage_path"]).parents[1]
    )
    path = storage_root / rel
    if not path.exists():
        print(f"MISSING {row['id']} {rel}")
        missing += 1
        continue
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != row["file_sha256"]:
        print(f"HASH MISMATCH {row['id']} {rel}")
        bad += 1
print(f"documents checked: {len(rows)}, missing: {missing}, hash mismatches: {bad}")
sys.exit(1 if (missing or bad) else 0)
PYEOF

note "6. audit hash chain verifies in the restored DB"
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" - "$SCRATCH_DB" <<'PYEOF'
import sys
from uuid import UUID

import psycopg

from ap_invoice.services.audit_log import verify_chain

db = sys.argv[1]
with psycopg.connect(
    f"postgresql://postgres:postgres@127.0.0.1:5432/{db}",
    row_factory=psycopg.rows.dict_row,
) as conn, conn.cursor() as cur:
    cur.execute("SELECT id FROM public.tenants ORDER BY id")
    tenants = [r["id"] for r in cur.fetchall()]
    ok = True
    for tenant_id in tenants:
        result = verify_chain(conn, UUID(str(tenant_id)))
        print(f"tenant {tenant_id}: intact={result['intact']} checked={result['checked']}")
        ok = ok and result["intact"]
sys.exit(0 if ok else 1)
PYEOF

echo "=== RESTORE DRILL PASSED: backup $BACKUP_DIR restores and verifies (restore ${RESTORE_SECS}s)"
echo "log: $LOG"
