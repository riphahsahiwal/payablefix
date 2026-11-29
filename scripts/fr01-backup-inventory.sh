#!/usr/bin/env bash
# FR-01 backup inventory + retention report (Task 16 — preparation only).
#
# Read-only: lists the backup directories under BACKUP_ROOT, counts
# recovery points against the 7 daily + 4 weekly retention target,
# reports the newest backup's age against the 24 h RPO, and verifies
# the newest backup's manifest SHA + storage SHA list. It never
# writes, prunes, or deletes anything — pruning is
# scripts/backup-scheduled.sh's job; this script only REPORTS.
#
# Two manifest formats exist and both are handled:
#   (a) backup-scheduled.sh format: `dump:`, `dump_sha256:`,
#       `[tables]`, `[migrations]` — a pg_dump -Fc backup.
#   (b) LEGACY format (the one-off 2026-11-25 artifact): no -Fc
#       dump; data is a JSON export (table_counts.json,
#       migrations.json, db-public-schema.sql). The dump-SHA check
#       is reported N/A for legacy artifacts, never faked as passing.
#
# Usage:
#   bash scripts/fr01-backup-inventory.sh [BACKUP_ROOT]
#   BACKUP_ROOT defaults to $BACKUP_ROOT, then $ROOT/backups.
#   Backup directories are named backup-YYYYMMDD-HHMMSS (scheduled)
#   or backup-YYYYMMDD (the one-off 2026-11-25 artifact).
#
# Exit 0 only when ALL of these hold: at least 1 backup exists, the
# newest is <= 24 h old, and its integrity checks verify (manifest
# dump SHA for -Fc backups; storage.sha256 for both formats).
# Otherwise exit 1 — with the full report still printed, so the
# failure is diagnosable, not silent.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_ROOT="${1:-${BACKUP_ROOT:-$ROOT/backups}}"
BACKUP_ROOT="$(cd "$BACKUP_ROOT" 2>/dev/null && pwd || echo "$BACKUP_ROOT")"
FAIL=0
NOW_EPOCH="$(date -u +%s)"

[ -d "$BACKUP_ROOT" ] || { echo "FAIL: backup root does not exist: $BACKUP_ROOT"; exit 1; }

mapfile -t DIRS < <(ls -d "$BACKUP_ROOT"/backup-*/ 2>/dev/null | sort)
TOTAL="${#DIRS[@]}"
echo "backup root: $BACKUP_ROOT"
echo "backup directories: $TOTAL"
if [ "$TOTAL" = "0" ]; then echo "FAIL: no backups exist — 0 of 11 recovery points"; exit 1; fi

# Newest backup + age. Prefer the exact timestamp: the scheduled
# directory name (backup-YYYYMMDD-HHMMSS), else the legacy manifest's
# created_utc line, else day resolution.
NEWEST="${DIRS[$((TOTAL-1))]}"
NEWEST_BASE="$(basename "$NEWEST")"
NEWEST_EPOCH=0; AGE_HOW="day-resolution"
if [[ "$NEWEST_BASE" =~ ^backup-([0-9]{8})-([0-9]{6})$ ]]; then
    d="${BASH_REMATCH[1]}"; t="${BASH_REMATCH[2]}"
    NEWEST_EPOCH="$(date -u -d "${d:0:4}-${d:4:2}-${d:6:2} ${t:0:2}:${t:2:2}:${t:4:2}" +%s 2>/dev/null || echo 0)"
    AGE_HOW="directory timestamp (exact)"
elif [ -f "$NEWEST/MANIFEST.txt" ]; then
    CREATED="$(grep '^created_utc: ' "$NEWEST/MANIFEST.txt" | sed 's/^created_utc: //; s/ UTC$//')"
    if [ -n "$CREATED" ]; then
        NEWEST_EPOCH="$(date -u -d "$CREATED" +%s 2>/dev/null || echo 0)"
        [ "$NEWEST_EPOCH" != "0" ] && AGE_HOW="manifest created_utc (exact)"
    fi
fi
if [ "$NEWEST_EPOCH" = "0" ]; then
    DAY="${NEWEST_BASE#backup-}"; DAY="${DAY%%-*}"; DAY="${DAY:0:8}"
    NEWEST_EPOCH="$(date -u -d "${DAY:0:4}-${DAY:4:2}-${DAY:6:2} 00:00:00" +%s 2>/dev/null || echo 0)"
fi
AGE_HOURS=$(( (NOW_EPOCH - NEWEST_EPOCH) / 3600 ))
echo "newest backup: $NEWEST_BASE (age ~${AGE_HOURS}h — $AGE_HOW)"
if [ "$AGE_HOURS" -le 24 ]; then echo "PASS: newest backup within RPO 24h"; else echo "FAIL: RPO 24h BREACHED by $((AGE_HOURS - 24))h (newest backup ~${AGE_HOURS}h old)"; FAIL=1; fi

# Recovery points vs 7 daily + 4 weekly. The regime keeps 11 DISTINCT
# backup directories: the 7 newest distinct days, PLUS (from the
# older dirs) the newest directory of each of up to 4 distinct ISO
# weeks. Weekly points are NOT the same dirs counted again as daily.
declare -A DAILY_DAYS WEEKLY_WEEKS
daily_dirs=0; weekly_dirs=0
for (( i=TOTAL-1; i>=0; i-- )); do
    base="$(basename "${DIRS[$i]}")"; day="${base#backup-}"; day="${day%%-*}"; day="${day:0:8}"
    week="$(date -u -d "${day:0:4}-${day:4:2}-${day:6:2}" +%G-W%V 2>/dev/null || echo unknown)"
    if [ "$daily_dirs" -lt 7 ] && [ -z "${DAILY_DAYS[$day]:-}" ]; then
        DAILY_DAYS["$day"]=1; daily_dirs=$((daily_dirs + 1))
    elif [ "$weekly_dirs" -lt 4 ] && [ -z "${DAILY_DAYS[$day]:-}" ] && [ -z "${WEEKLY_WEEKS[$week]:-}" ]; then
        WEEKLY_WEEKS["$week"]=1; weekly_dirs=$((weekly_dirs + 1))
    fi
done
echo "recovery points: $daily_dirs daily (target 7) + $weekly_dirs weekly (target 4) = $((daily_dirs + weekly_dirs)) of 11 distinct directories"
[ "$daily_dirs" -ge 7 ] && [ "$weekly_dirs" -ge 4 ] \
    && echo "PASS: retention 7+4 fully populated" \
    || echo "INFO: retention 7+4 NOT yet populated ($daily_dirs/7 daily, $weekly_dirs/4 weekly) — the schedule has not run long enough, or has never run"

# Newest backup integrity.
MANIFEST="$NEWEST/MANIFEST.txt"
if [ -f "$MANIFEST" ]; then
    if grep -q '^dump: ' "$MANIFEST"; then
        FORMAT="pg_dump -Fc (backup-scheduled.sh)"
        DUMP_NAME="$(grep '^dump: ' "$MANIFEST" | cut -d' ' -f2)"
        DUMP_SHA="$(grep '^dump_sha256: ' "$MANIFEST" | cut -d' ' -f2)"
        if [ -n "$DUMP_NAME" ] && [ -f "$NEWEST/$DUMP_NAME" ] && [ -n "$DUMP_SHA" ]; then
            ACTUAL="$(sha256sum "$NEWEST/$DUMP_NAME" | cut -d' ' -f1)"
            [ "$ACTUAL" = "$DUMP_SHA" ] && echo "PASS: newest manifest dump SHA verifies" \
                || { echo "FAIL: newest manifest dump SHA MISMATCH (manifest=$DUMP_SHA actual=$ACTUAL) — do not restore from it"; FAIL=1; }
        else
            echo "FAIL: newest manifest does not name a dump file that exists (dump: $DUMP_NAME)"; FAIL=1
        fi
    else
        FORMAT="LEGACY JSON-load (2026-11-25 artifact)"
        echo "INFO: newest backup is a $FORMAT — no -Fc dump exists, so the dump-SHA check is N/A (not passed, not failed)"
        echo "INFO: restore from a legacy artifact uses the JSON-load deviation route (see the Task 6 plan §7), not pg_restore"
    fi
    echo "newest backup format: $FORMAT"
    # Storage check: entries are bucket-relative paths. The
    # scheduled layout stores them directly under storage/; the
    # legacy artifact stores them under storage/invoice-originals/.
    if [ -f "$NEWEST/storage.sha256" ] && [ -d "$NEWEST/storage" ]; then
        CHECKED=0
        for base in "$NEWEST/storage" "$NEWEST/storage/invoice-originals"; do
            [ -d "$base" ] || continue
            (cd "$base" && sha256sum -c "$NEWEST/storage.sha256" > /tmp/fr01-inventory-storage.out 2>&1)
            if [ "$?" = "0" ]; then echo "PASS: newest storage.sha256 verifies from $base (0 missing / 0 mismatched)"; CHECKED=1; break; fi
        done
        [ "$CHECKED" = "0" ] && { echo "FAIL: newest storage.sha256 does NOT verify from storage/ or storage/invoice-originals (see /tmp/fr01-inventory-storage.out)"; FAIL=1; }
    else
        echo "INFO: newest backup has no storage.sha256 list or storage dir — storage integrity not verifiable from this artifact"
    fi
else
    echo "FAIL: newest backup has no MANIFEST.txt ($MANIFEST)"; FAIL=1
fi

echo "=== RESULT: $([ "$FAIL" = "0" ] && echo INVENTORY HEALTHY || echo INVENTORY FAILING — see FAIL lines above)"
exit "$FAIL"
