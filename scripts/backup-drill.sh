#!/usr/bin/env bash
# Backup + restore drill for the AP Invoice Exception Agent (local dev).
#
# 1. pg_dump the source DB (custom format), copy apps/storage, and write
#    a MANIFEST.txt (dump SHA-256, sizes, per-table counts,
#    schema_migrations) so the backup is self-describing: a later
#    restore can verify row counts against the manifest even when the
#    source database is gone (scripts/restore-drill.sh).
# 2. Restore both into a fresh drill database + drill storage dir
#    (pg_restore failure is fatal — see scripts/pg-tools.sh).
# 3. Verify: per-table row counts match, every in-scope stored
#    document's bytes match its recorded SHA-256, and the audit hash
#    chain is intact for every tenant in the restored DB.
# 4. Drop the drill database and remove the drill storage copy.
# Step 7 (Phase 9): verify RLS behaviour as the app role — the
# superuser checks above pass on a database the app role cannot
# use (pg_restore --no-privileges drops GRANTs), so the drill also
# re-applies the app-role grants after pg_restore and then proves
# own-tenant visibility, cross-tenant denial, and fail-closed
# no-claims behaviour (scripts/verify_restored_rls.py).
#
# The source database is only read (pg_dump); nothing is written to it
# and no source file is modified. The one write the drill makes is a
# synthetic fixture invoice inserted into the DRILL database only
# (scripts/pg-tools.sh insert_drill_fixture), so the document check
# always has >= 1 in-scope document to check — the P1 drill covered
# 0 documents because every dev invoice had storage_path NULL.
# Safe to run against the local dev DB. Never point this at a
# production database without a separate review.
#
# Two honest classifications in step 5 (scripts/verify_restored_documents.py):
# - in-scope rows: storage_path under the backed-up storage root.
#   A missing file or hash mismatch here FAILS the drill.
# - out-of-scope rows: storage_path under a different storage dir
#   (the dev DB is shared across worktrees, so other worktrees' E2E
#   uploads point elsewhere). Reported, not failed, locally — in
#   production every path is under the one bucket, so a hosted
#   restore runs the check with --strict.
#
# Usage:
#   bash scripts/backup-drill.sh [source_db] [backup_dir]
# Defaults: ap_invoice_dev, _bootstrap-logs/backup-drill
# STORAGE_SOURCE overrides the storage dir that is backed up (default
# $ROOT/apps/storage; in a worktree that is a symlink to the main
# checkout's storage, copied with cp -aL so the copy holds real files).
# Requires: pg_dump/pg_restore/psql (resolved by scripts/pg-tools.sh),
# python3 with the API venv for the verification checks.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pg-tools.sh
. "$ROOT/scripts/pg-tools.sh"
SRC_DB="${1:-ap_invoice_dev}"
WORK="${2:-$ROOT/_bootstrap-logs/backup-drill}"
STORAGE_SOURCE="${STORAGE_SOURCE:-$ROOT/apps/storage}"
# Canonicalize: recorded storage_paths are absolute, and the verifier
# resolves them relative to this root — a relative root would make
# every row out of scope.
STORAGE_SOURCE="$(cd "$STORAGE_SOURCE" && pwd -P)"
DRILL_DB="ap_invoice_drill"
PGURL="postgresql://postgres:postgres@127.0.0.1:5432"
DUMP="$WORK/$SRC_DB.dump"
STORAGE_BACKUP="$WORK/storage"
DRILL_STORAGE="$WORK/drill-storage"
STAMP="$(date -u +%Y%m%d-%H%M%S)"

PSQL_BIN="$(resolve_pg_bin psql)"
PGDUMP_BIN="$(resolve_pg_bin pg_dump)"
mkdir -p "$WORK"

cleanup() {
    echo "--- cleaning up drill database and drill storage copy"
    "$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $DRILL_DB;" >/dev/null
    rm -rf "$DRILL_STORAGE"
}
trap cleanup EXIT

TABLES=$("$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c \
    "SELECT table_name FROM information_schema.tables
     WHERE table_schema='public' AND table_type='BASE TABLE' ORDER BY 1;")

echo "=== 1. snapshot source counts ($SRC_DB)"
: > "$WORK/source-counts.txt"
for t in $TABLES; do
    n=$("$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c "SELECT count(*) FROM public.$t;")
    echo "$t $n" >> "$WORK/source-counts.txt"
done
cat "$WORK/source-counts.txt"

echo "=== 2. dump database + copy storage"
"$PGDUMP_BIN" -Fc -d "$PGURL/$SRC_DB" -f "$DUMP"
DUMP_SHA="$(sha256sum "$DUMP" | cut -d' ' -f1)"
DUMP_SIZE="$(du -h "$DUMP" | cut -f1)"
echo "dump: $DUMP ($DUMP_SIZE, sha256 $DUMP_SHA)"
rm -rf "$STORAGE_BACKUP"
# -L: STORAGE_SOURCE may be a symlink (worktree -> main checkout);
# without it cp copies the link and the backup holds 0 files.
cp -aL "$STORAGE_SOURCE" "$STORAGE_BACKUP"
STORAGE_FILES="$(find "$STORAGE_BACKUP" -type f | wc -l)"
STORAGE_SIZE="$(du -sh "$STORAGE_BACKUP" | cut -f1)"
echo "storage: $STORAGE_FILES files, $STORAGE_SIZE"
(cd "$STORAGE_BACKUP" && find . -type f -exec sha256sum {} + | sort -k2) > "$WORK/storage.sha256"

echo "=== 2b. write manifest (backup is self-describing)"
{
    echo "backup: $STAMP (UTC)"
    echo "source_db: $SRC_DB"
    echo "dump: $SRC_DB.dump"
    echo "dump_sha256: $DUMP_SHA"
    echo "dump_size: $DUMP_SIZE"
    echo "storage_source: $STORAGE_SOURCE"
    echo "storage_files: $STORAGE_FILES"
    echo "storage_size: $STORAGE_SIZE"
    echo "storage_sha256_list: storage.sha256"
    echo "[tables]"
    sed 's/ /: /' "$WORK/source-counts.txt"
    echo "[migrations]"
    "$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c \
        "SELECT filename FROM public.schema_migrations ORDER BY 1;"
} > "$WORK/MANIFEST.txt"
echo "manifest: $WORK/MANIFEST.txt"

echo "=== 3. restore into fresh database $DRILL_DB"
START=$(date +%s)
"$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $DRILL_DB;" >/dev/null
"$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "CREATE DATABASE $DRILL_DB;" >/dev/null
pg_restore_checked "$PGURL/$DRILL_DB" "$DUMP"
# pg_restore --no-privileges does not restore GRANTs: without this
# the restored DB has zero table ACLs and the app role cannot read
# it, while every superuser check below still passes (Phase 9).
apply_app_role_grants "$PGURL/$DRILL_DB"
RESTORE_SECS=$(( $(date +%s) - START ))
echo "restore took ${RESTORE_SECS}s"
rm -rf "$DRILL_STORAGE"
cp -aL "$STORAGE_BACKUP" "$DRILL_STORAGE"

echo "=== 4. verify row counts"
fail=0
while read -r table expected; do
    got=$("$PSQL_BIN" "$PGURL/$DRILL_DB" -t -A -c "SELECT count(*) FROM public.$table;")
    if [ "$got" != "$expected" ]; then
        echo "MISMATCH $table: source=$expected restored=$got"
        fail=1
    fi
done < "$WORK/source-counts.txt"
if [ "$fail" != 0 ]; then
    echo "FAIL: row counts differ — the restore is not complete"
    exit 1
fi
echo "row counts: all match"
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" "$ROOT/scripts/verify_restored_documents.py" \
    --check-manifest "$WORK/MANIFEST.txt" "$DRILL_DB"

echo "=== 5. verify stored documents (fixture guarantees >= 1 in-scope check)"
insert_drill_fixture "$PGURL/$DRILL_DB" "$DRILL_STORAGE" "$STORAGE_SOURCE" "$STAMP"
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" "$ROOT/scripts/verify_restored_documents.py" \
    "$DRILL_DB" "$DRILL_STORAGE" "$STORAGE_SOURCE"

echo "=== 6. verify audit hash chain in restored DB"
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" - "$DRILL_DB" <<'PYEOF'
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

echo "=== 7. verify RLS behaviour as the app role in the restored DB"
# Step 0 of the verifier is a grants gate: pg_restore
# --no-privileges does not restore GRANTs, so without
# scripts/db-apply-app-role-grants.sql (applied after pg_restore in
# step 3) this step fails loudly instead of the app failing later.
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" "$ROOT/scripts/verify_restored_rls.py" \
    "$DRILL_DB"

echo "=== DRILL PASSED: database, documents and audit chain all restored intact (restore ${RESTORE_SECS}s)"
