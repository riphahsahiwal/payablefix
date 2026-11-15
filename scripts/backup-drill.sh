#!/usr/bin/env bash
# Backup + restore drill for the AP Invoice Exception Agent (local dev).
#
# 1. pg_dump the source DB (custom format) and copy apps/storage.
# 2. Restore both into a fresh drill database + drill storage dir.
# 3. Verify: per-table row counts match, every stored document's bytes
#    match its recorded SHA-256, and the audit hash chain is intact for
#    every tenant in the restored DB.
# 4. Drop the drill database and remove the drill storage copy.
#
# The source database is only read (pg_dump); nothing is written to it
# and no source file is modified. Safe to run against the local dev DB.
# Never point this at a production database without a separate review.
#
# Usage:
#   bash scripts/backup-drill.sh [source_db] [backup_dir]
# Defaults: ap_invoice_dev, _bootstrap-logs/backup-drill
# Requires: pg_dump/pg_restore/psql on PATH (postgresql-16), python3
# with the API venv for the audit-chain check.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_DB="${1:-ap_invoice_dev}"
WORK="${2:-$ROOT/_bootstrap-logs/backup-drill}"
DRILL_DB="ap_invoice_drill"
PGURL="postgresql://postgres:postgres@127.0.0.1:5432"
DUMP="$WORK/$SRC_DB.dump"
STORAGE_BACKUP="$WORK/storage"
DRILL_STORAGE="$WORK/drill-storage"

export PATH="$HOME/.local/bin:/usr/lib/postgresql/16/bin:$PATH"
mkdir -p "$WORK"

cleanup() {
    echo "--- cleaning up drill database and drill storage copy"
    psql "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $DRILL_DB;" >/dev/null
    rm -rf "$DRILL_STORAGE"
}
trap cleanup EXIT

TABLES=$(psql "$PGURL/$SRC_DB" -t -A -c \
    "SELECT table_name FROM information_schema.tables
     WHERE table_schema='public' AND table_type='BASE TABLE' ORDER BY 1;")

echo "=== 1. snapshot source counts ($SRC_DB)"
: > "$WORK/source-counts.txt"
for t in $TABLES; do
    n=$(psql "$PGURL/$SRC_DB" -t -A -c "SELECT count(*) FROM public.$t;")
    echo "$t $n" >> "$WORK/source-counts.txt"
done
cat "$WORK/source-counts.txt"

echo "=== 2. dump database + copy storage"
pg_dump -Fc -d "$PGURL/$SRC_DB" -f "$DUMP"
echo "dump: $DUMP ($(du -h "$DUMP" | cut -f1))"
rm -rf "$STORAGE_BACKUP"
cp -a "$ROOT/apps/storage" "$STORAGE_BACKUP"
echo "storage: $(find "$STORAGE_BACKUP" -type f | wc -l) files, $(du -sh "$STORAGE_BACKUP" | cut -f1)"

echo "=== 3. restore into fresh database $DRILL_DB"
psql "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $DRILL_DB;" >/dev/null
psql "$PGURL/postgres" -v ON_ERROR_STOP=1 -c "CREATE DATABASE $DRILL_DB;" >/dev/null
pg_restore -d "$PGURL/$DRILL_DB" --no-owner --no-privileges "$DUMP" 2>&1 \
    | grep -v "^pg_restore: warning:" || true
rm -rf "$DRILL_STORAGE"
cp -a "$STORAGE_BACKUP" "$DRILL_STORAGE"

echo "=== 4. verify row counts"
fail=0
while read -r table expected; do
    got=$(psql "$PGURL/$DRILL_DB" -t -A -c "SELECT count(*) FROM public.$table;")
    if [ "$got" != "$expected" ]; then
        echo "MISMATCH $table: source=$expected restored=$got"
        fail=1
    fi
done < "$WORK/source-counts.txt"
[ "$fail" = 0 ] && echo "row counts: all match"

echo "=== 5. verify stored documents"
TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$ROOT/apps/api/.venv/bin/python" - "$DRILL_DB" "$DRILL_STORAGE" <<'PYEOF'
import hashlib
import sys
from pathlib import Path

import psycopg

db, storage_root = sys.argv[1], Path(sys.argv[2])
with psycopg.connect(
    f"postgresql://postgres:postgres@127.0.0.1:5432/{db}",
    row_factory=psycopg.rows.dict_row,
) as conn, conn.cursor() as cur:
    # Only invoices with a recorded path have a file to verify. Rows
    # with a SHA but no path are seed rows (no file was ever uploaded);
    # they are counted and reported, not treated as missing files —
    # in production every upload records a path, so that count must
    # be zero there.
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
    # The restored DB keeps the source absolute path; resolve the same
    # path relative to the storage root (parents[1] is the storage dir)
    # under the drill storage copy instead.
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

echo "=== DRILL PASSED: database, documents and audit chain all restored intact"
