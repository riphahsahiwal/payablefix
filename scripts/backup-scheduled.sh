#!/usr/bin/env bash
# Scheduled backup for the AP Invoice Exception Agent (Phase 2 P4).
#
# Takes a paired backup of the database AND the uploaded files, with
# a manifest, and prunes old backups (7 daily + 4 weekly). This is the
# script the pilot host's cron runs; locally it backs up the dev DB.
#
# A restore is only complete when both halves come back together
# (docs/backup-restore.md): the dump alone leaves invoices pointing
# at files that do not exist, and storage alone has no audit chain.
# Every backup dir is self-describing (MANIFEST.txt) so a restore
# never needs to guess which dump goes with which storage copy.
#
# Usage:
#   PGURL=postgresql://... SRC_DB=ap_invoice_dev \
#   STORAGE_SOURCE=apps/storage BACKUP_ROOT=backups \
#   bash scripts/backup-scheduled.sh
# Defaults: the local dev DSN (superuser, read-only dump),
# ap_invoice_dev, $ROOT/apps/storage, $ROOT/backups.
# On the pilot host the founder sets PGURL to a backup-role DSN and
# BACKUP_ROOT to the host's backup volume (see scripts/backup-cron.txt).
# The script never writes to the source database and never contains
# a credential — PGURL comes from the caller's environment.
#
# Exit 0 when the backup + manifest + pruning all succeed.
# 2026-11-22 (24% backup workstream): pg_dump/psql are resolved via
# scripts/pg-tools.sh (binaries move after VM replacements); the
# manifest now also records storage_source, per-table counts
# ([tables]) and schema_migrations ([migrations]) so a restore can
# verify counts against the manifest when the source DB is gone.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pg-tools.sh
. "$ROOT/scripts/pg-tools.sh"

SRC_DB="${SRC_DB:-ap_invoice_dev}"
PGURL="${PGURL:-postgresql://postgres:postgres@127.0.0.1:5432}"
STORAGE_SOURCE="${STORAGE_SOURCE:-$ROOT/apps/storage}"
# Canonicalize: the manifest records this root and the restore drill
# resolves recorded storage_paths relative to it.
STORAGE_SOURCE="$(cd "$STORAGE_SOURCE" && pwd -P)"
BACKUP_ROOT="${BACKUP_ROOT:-$ROOT/backups}"
KEEP_DAILY="${KEEP_DAILY:-7}"
KEEP_WEEKLY="${KEEP_WEEKLY:-4}"

STAMP="$(date -u +%Y%m%d-%H%M%S)"
DEST="$BACKUP_ROOT/backup-$STAMP"
mkdir -p "$DEST"

PSQL_BIN="$(resolve_pg_bin psql)"
PGDUMP_BIN="$(resolve_pg_bin pg_dump)"

echo "=== backup $SRC_DB -> $DEST"
"$PGDUMP_BIN" -Fc -d "$PGURL/$SRC_DB" -f "$DEST/$SRC_DB.dump"
DUMP_SHA="$(sha256sum "$DEST/$SRC_DB.dump" | cut -d' ' -f1)"
DUMP_SIZE="$(du -h "$DEST/$SRC_DB.dump" | cut -f1)"

rm -rf "$DEST/storage"
# -L: STORAGE_SOURCE may be a symlink (worktree -> main checkout);
# without it cp copies the link and the backup holds 0 files.
cp -aL "$STORAGE_SOURCE" "$DEST/storage"
STORAGE_FILES="$(find "$DEST/storage" -type f | wc -l)"
STORAGE_SIZE="$(du -sh "$DEST/storage" | cut -f1)"

# Manifest: everything a restore needs to check before trusting the copy.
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
    TABLES=$("$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c \
        "SELECT table_name FROM information_schema.tables
         WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY 1;")
    for t in $TABLES; do
        n=$("$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c "SELECT count(*) FROM public.$t;")
        echo "$t: $n"
    done
    echo "[migrations]"
    "$PSQL_BIN" "$PGURL/$SRC_DB" -t -A -c \
        "SELECT filename FROM public.schema_migrations ORDER BY 1;"
} > "$DEST/MANIFEST.txt"
(cd "$DEST/storage" && find . -type f -exec sha256sum {} + | sort -k2) > "$DEST/storage.sha256"

echo "dump: $DUMP_SIZE sha256 $DUMP_SHA"
echo "storage: $STORAGE_FILES files, $STORAGE_SIZE"
echo "manifest: $DEST/MANIFEST.txt"

# Retention: keep the KEEP_DAILY most recent backups, plus the newest
# backup of each of the last KEEP_WEEKLY ISO weeks; delete the rest.
# Directory names sort chronologically (backup-YYYYMMDD-HHMMSS).
echo "=== pruning (keep $KEEP_DAILY daily + $KEEP_WEEKLY weekly)"
mapfile -t ALL < <(ls -d "$BACKUP_ROOT"/backup-*/ 2>/dev/null | sort)
TOTAL="${#ALL[@]}"
if [ "$TOTAL" -gt 0 ]; then
    declare -A KEEP
    for (( i=TOTAL-1, n=0; i>=0 && n<KEEP_DAILY; i--, n++ )); do
        KEEP["${ALL[$i]}"]=1
    done
    # Weekly: walk from newest to oldest, keep the first backup seen
    # in each ISO week, up to KEEP_WEEKLY distinct weeks.
    declare -A SEEN_WEEK
    weeks=0
    for (( i=TOTAL-1; i>=0 && weeks<KEEP_WEEKLY; i-- )); do
        dir="${ALL[$i]}"
        base="$(basename "$dir")"
        day="${base#backup-}"; day="${day%-*}"
        week="$(date -u -d "${day:0:4}-${day:4:2}-${day:6:2}" +%G-W%V 2>/dev/null || echo unknown)"
        if [ -z "${SEEN_WEEK[$week]:-}" ]; then
            SEEN_WEEK["$week"]=1
            weeks=$((weeks + 1))
            KEEP["$dir"]=1
        fi
    done
    pruned=0
    for dir in "${ALL[@]}"; do
        if [ -z "${KEEP[$dir]:-}" ]; then
            echo "pruning $dir"
            rm -rf "$dir"
            pruned=$((pruned + 1))
        fi
    done
    echo "kept $((TOTAL - pruned)) of $TOTAL backups, pruned $pruned"
fi

ln -sfn "$DEST" "$BACKUP_ROOT/LATEST"
echo "=== BACKUP OK: $DEST"
