#!/usr/bin/env bash
# Restore drill: restore a backup directory into a scratch LOCAL database
# and verify it (P1 workstream, 2026-11-22; hardened 24% backup
# workstream, 2026-11-22).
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
#   2. pg_restore succeeds into a fresh scratch database (a pg_restore
#      failure is fatal — scripts/pg-tools.sh pg_restore_checked);
#   3. the restored schema version matches the repo (schema_migrations
#      contains exactly the migrations in supabase/migrations) AND
#      the manifest's [migrations] list (three-way version check);
#   3b. restored per-table row counts match the manifest's [tables]
#      section — this works even when the source database is gone,
#      which is exactly when a restore matters. Backups written
#      before the manifest gained [tables] skip this check with a
#      printed note instead of failing.
#   4. RLS is still forced on every app table (excluding the
#      schema_migrations bookkeeping table, which the source does
#      not force RLS on) and the policy count matches the source
#      database (policies come back from the dump);
#   5. every stored document's bytes match its recorded SHA-256, and
#      the storage copy matches the backup's storage.sha256 list.
#      A synthetic fixture invoice is inserted into the SCRATCH
#      database first, so the per-invoice check always covers >= 1
#      in-scope document (the P1 drill covered 0). Rows whose
#      storage_path points outside the backed-up storage root are
#      reported as out of scope, not failed (locally; a hosted
#      restore runs with --strict — see
#      scripts/verify_restored_documents.py).
#   6. the audit hash chain verifies end to end for every tenant.
#   7. RLS behaviour as the app role (Phase 9): the app role holds
#      SELECT on every app table (grants re-applied after pg_restore,
#      which drops them), sees its own tenant's rows, is denied the
#      other tenant's rows and writes, and sees nothing with no
#      claims set (scripts/verify_restored_rls.py).
#
# Usage:
#   bash scripts/restore-drill.sh <backup_dir> [source_db] [work_dir]
#   backup_dir: e.g. backups/backup-20261115-091805 (or backups/LATEST)
#   source_db:  the database the backup was taken from (default ap_invoice_dev)
#   work_dir:   scratch area (default _bootstrap-logs/restore-drill)
# Requires: pg_dump/pg_restore/psql (resolved by scripts/pg-tools.sh),
# python3 with the API venv for the verification checks.
#
# A local drill is NEVER presented as a hosted restore: it proves the
# tooling and the procedure on synthetic data. The recovery gate stays
# OPEN until a restore is verified against the hosted project with
# founder approval (see docs/recovery/GAP_REGISTER.md).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pg-tools.sh
. "$ROOT/scripts/pg-tools.sh"
BACKUP_DIR="${1:?usage: restore-drill.sh <backup_dir> [source_db] [work_dir]}"
# Canonicalize: step 5 cds into the drill storage copy before
# reading storage.sha256, so a relative backup path would stop
# resolving there (a relative path failed the drill 2026-11-22).
BACKUP_DIR="$(cd "$BACKUP_DIR" && pwd)"
SRC_DB="${2:-ap_invoice_dev}"
WORK="${3:-$ROOT/_bootstrap-logs/restore-drill}"
SCRATCH_DB="ap_invoice_restore_drill"
PGURL="postgresql://postgres:postgres@127.0.0.1:5432"
STAMP="$(date -u +%Y%m%d-%H%M%S)"

PSQL_BIN="$(resolve_pg_bin psql)"
mkdir -p "$WORK"
LOG="$WORK/restore-drill.log"
: > "$LOG"
exec > >(tee -a "$LOG") 2>&1

DUMP="$BACKUP_DIR/$SRC_DB.dump"
STORAGE_BACKUP="$BACKUP_DIR/storage"
DRILL_STORAGE="$WORK/drill-storage"

note() { echo "--- $*"; }

cleanup() {
    echo "--- cleaning up scratch database and drill storage copy"
    "$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $SCRATCH_DB;" >/dev/null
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
"$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $SCRATCH_DB;" >/dev/null
"$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "CREATE DATABASE $SCRATCH_DB;" >/dev/null
pg_restore_checked "$PGURL/$SCRATCH_DB" "$DUMP"
# pg_restore --no-privileges does not restore GRANTs: without this
# the restored DB has zero table ACLs and the app role cannot read
# it, while every superuser check below still passes (Phase 9).
# The hosted runbook does the same after its pg_restore.
apply_app_role_grants "$PGURL/$SCRATCH_DB"
RESTORE_SECS=$(( $(date +%s) - START ))
echo "restore took ${RESTORE_SECS}s"

note "3. schema version matches the repo migrations"
REPO_MIGRATIONS=$(ls "$ROOT/supabase/migrations/"*.sql | xargs -n1 basename | sort)
RESTORED_MIGRATIONS=$("$PSQL_BIN" "$PGURL/$SCRATCH_DB" -t -A -c \
    "SELECT filename FROM public.schema_migrations ORDER BY 1;")
if [ "$REPO_MIGRATIONS" != "$RESTORED_MIGRATIONS" ]; then
    echo "FAIL: schema_migrations in the restored DB does not match supabase/migrations/"
    echo "repo:"; echo "$REPO_MIGRATIONS"
    echo "restored:"; echo "$RESTORED_MIGRATIONS"
    exit 1
fi
echo "schema_migrations matches the repo ($(echo "$REPO_MIGRATIONS" | wc -l) files)"

note "3b. restored row counts + migrations match the manifest"
if grep -q '^\[tables\]' "$BACKUP_DIR/MANIFEST.txt"; then
    TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
        "$ROOT/apps/api/.venv/bin/python" "$ROOT/scripts/verify_restored_documents.py" \
        --check-manifest "$BACKUP_DIR/MANIFEST.txt" "$SCRATCH_DB" \
        || { echo "FAIL: restored DB does not match the manifest"; exit 1; }
else
    echo "manifest has no [tables] section (backup predates it) — count check skipped"
fi

note "4. RLS forced + policy counts match the source database"
# Every app table must have FORCE RLS. public.schema_migrations is
# excluded: it is migration-tooling bookkeeping (owned by
# db-migrate.sh / migrate-ci.py, not tenant-scoped app data), and
# the source database itself does not force RLS on it — a faithful
# restore reproduces that, so requiring it here would fail every
# correct restore.
"$PSQL_BIN" "$PGURL/$SCRATCH_DB" -t -A -c \
    "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
     WHERE n.nspname = 'public' AND c.relkind = 'r'
     AND c.relname <> 'schema_migrations'
     AND NOT c.relforcerowsecurity;" | grep -qx 0 \
    || { echo "FAIL: a public app table in the restored DB does not have FORCE RLS"; exit 1; }
SRC_POLICIES=$("$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c \
    "SELECT count(*) FROM pg_policies WHERE schemaname = 'public';")
RESTORED_POLICIES=$("$PSQL_BIN" "$PGURL/$SCRATCH_DB" -t -A -c \
    "SELECT count(*) FROM pg_policies WHERE schemaname = 'public';")
if [ "$SRC_POLICIES" != "$RESTORED_POLICIES" ]; then
    echo "FAIL: policy count differs (source=$SRC_POLICIES restored=$RESTORED_POLICIES)"
    exit 1
fi
echo "FORCE RLS on all public app tables; $RESTORED_POLICIES policies (matches source)"

note "5. stored documents match their recorded SHA-256 + storage.sha256 list"
rm -rf "$DRILL_STORAGE"
cp -aL "$STORAGE_BACKUP" "$DRILL_STORAGE"
if [ -f "$BACKUP_DIR/storage.sha256" ]; then
    (cd "$DRILL_STORAGE" && sha256sum -c "$BACKUP_DIR/storage.sha256" --quiet) \
        || { echo "FAIL: storage copy does not match storage.sha256"; exit 1; }
    echo "storage copy matches storage.sha256"
fi
# The manifest records the storage root the backup was taken from;
# recorded storage_paths resolve relative to it. Old manifests lack
# the line — fall back to the worktree storage with a warning.
SOURCE_STORAGE="$(grep '^storage_source:' "$BACKUP_DIR/MANIFEST.txt" | cut -d' ' -f2 || true)"
if [ -z "$SOURCE_STORAGE" ]; then
    echo "WARN: manifest has no storage_source line; assuming $ROOT/apps/storage"
    SOURCE_STORAGE="$ROOT/apps/storage"
fi
insert_drill_fixture "$PGURL/$SCRATCH_DB" "$DRILL_STORAGE" "$SOURCE_STORAGE" "$STAMP"
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" "$ROOT/scripts/verify_restored_documents.py" \
    "$SCRATCH_DB" "$DRILL_STORAGE" "$SOURCE_STORAGE"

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

note "7. RLS behaviour as the app role in the restored DB"
# Step 0 of the verifier is a grants gate: pg_restore
# --no-privileges does not restore GRANTs, so without
# scripts/db-apply-app-role-grants.sql (applied after pg_restore in
# step 2) this step fails loudly instead of the app failing later.
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" "$ROOT/scripts/verify_restored_rls.py" \
    "$SCRATCH_DB"

echo "=== RESTORE DRILL PASSED: backup $BACKUP_DIR restores and verifies (restore ${RESTORE_SECS}s)"
echo "log: $LOG"
