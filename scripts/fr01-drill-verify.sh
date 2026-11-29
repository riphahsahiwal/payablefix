#!/usr/bin/env bash
# FR-01 drill verification helper (Task 16 — preparation only).
#
# Verifies a RESTORED database + storage copy against the backup
# manifest WITHOUT writing anything: no writes to the target
# database, no writes to the backup directory, stdout only.
#
# Covers AT-R1 criteria 1, 3, 4, 5, 6, 7 (the checks a machine can
# run): manifest SHA, three-way schema version, row counts, FORCE
# RLS + policy counts + the 3 auth FKs (D-5 ordering check), storage
# SHA-256, audit hash chain, and app-role / SECURITY DEFINER grants.
# Criteria 2 (pg_restore succeeds), 8 (pilot sign-in), 9 (hosted
# smoke test) and 10 (pilot work present) are NOT covered here — they
# need the restore run, a human sign-in, and the re-pointed app; the
# drill runbook (FR01_DRILL_RUNBOOK_2026-11-29.md) runs them by hand.
#
# Usage (local validation or drill day — same command, different DSNs):
#   TARGET_PGURL='postgresql://ROLE:PASS@HOST:5432' \
#   SOURCE_PGURL='postgresql://ROLE:PASS@HOST:5432' \
#   RESTORED_STORAGE=/path/to/restored-storage \
#   bash scripts/fr01-drill-verify.sh <backup_dir>
#
#   BACKUP_DIR: the backup directory holding MANIFEST.txt, the dump
#     and storage.sha256 (e.g. backups/backup-20261125-034500).
#   TARGET_PGURL: DSN of the RESTORED database (required). Locally
#     this is the superuser DSN; on drill day it is the scratch
#     project's DSN through the socat tunnel (see the runbook).
#   SOURCE_PGURL: DSN of the SOURCE database (optional). When given,
#     the policy count of the target is compared with the source.
#     When absent, the target policy count is reported, not compared.
#   RESTORED_STORAGE: the restored storage directory (required).
#     It is compared with the backup's storage.sha256 list.
#
# Exit 0 only when EVERY check passes. Any FAIL prints the check,
# the expected value and the observed value, and the script exits 1
# after running all checks (a single failure never hides the rest).
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pg-tools.sh
. "$ROOT/scripts/pg-tools.sh"

BACKUP_DIR="${1:?usage: fr01-drill-verify.sh <backup_dir>}"
BACKUP_DIR="$(cd "$BACKUP_DIR" && pwd)"
TARGET_PGURL="${TARGET_PGURL:?TARGET_PGURL is required (DSN of the restored database)}"
SOURCE_PGURL="${SOURCE_PGURL:-}"
RESTORED_STORAGE="${RESTORED_STORAGE:?RESTORED_STORAGE is required (restored storage directory)}"
RESTORED_STORAGE="$(cd "$RESTORED_STORAGE" && pwd)"

PSQL_BIN="$(resolve_pg_bin psql)"
FAIL=0
check() { # check <name> <ok: 0|1> [detail]
    if [ "$2" = "0" ]; then echo "PASS: $1"; else echo "FAIL: $1 -- $3"; FAIL=1; fi
}

MANIFEST="$BACKUP_DIR/MANIFEST.txt"
[ -f "$MANIFEST" ] || { echo "FAIL: manifest missing: $MANIFEST"; exit 1; }
# A legacy JSON-load artifact (e.g. the 2026-11-25 backup) has no
# -Fc dump: it cannot be verified with this script. Fail loudly with
# the reason instead of mis-parsing it.
grep -q '^dump: ' "$MANIFEST" || {
    echo "FAIL: $BACKUP_DIR is a LEGACY JSON-load backup (no pg_dump -Fc dump in its manifest)."
    echo "      Restore from it uses the JSON-load deviation route (Task 6 plan §7), not pg_restore."
    echo "      This script only verifies -Fc backups produced by scripts/backup-scheduled.sh."
    exit 1
}
DUMP_NAME="$(grep '^dump: ' "$MANIFEST" | cut -d' ' -f2)"
DUMP_SHA_EXPECTED="$(grep '^dump_sha256: ' "$MANIFEST" | cut -d' ' -f2)"
DUMP_FILE="$BACKUP_DIR/$DUMP_NAME"
[ -n "$DUMP_NAME" ] && [ -n "$DUMP_SHA_EXPECTED" ] && [ -f "$DUMP_FILE" ] \
    || { echo "FAIL: manifest does not name a dump file that exists (dump: $DUMP_NAME)"; exit 1; }

echo "=== 1. manifest dump SHA-256 matches the dump on disk (AT-R1 #1)"
DUMP_SHA_ACTUAL="$(sha256sum "$DUMP_FILE" | cut -d' ' -f1)"
[ "$DUMP_SHA_ACTUAL" = "$DUMP_SHA_EXPECTED" ] \
    && check "dump sha256 matches manifest" 0 \
    || check "dump sha256 matches manifest" 1 "manifest=$DUMP_SHA_EXPECTED actual=$DUMP_SHA_ACTUAL"

echo "=== 2. three-way schema version (AT-R1 #3)"
# Target migrations vs manifest [migrations] vs repo (minus the
# local-only auth stub, which is never hosted).
LOCAL_ONLY="20261114130000_auth_stub.sql"
TARGET_MIGS="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c "SELECT filename FROM public.schema_migrations ORDER BY 1;" | sort)"
MANIFEST_MIGS="$(awk '/^\[migrations\]/{f=1;next} f' "$MANIFEST" | sort)"
REPO_MIGS="$(cd "$ROOT/supabase/migrations" && ls *.sql | grep -v "^$LOCAL_ONLY\$" | sort)"
[ "$TARGET_MIGS" = "$MANIFEST_MIGS" ] \
    && check "target schema_migrations == manifest [migrations]" 0 \
    || check "target schema_migrations == manifest [migrations]" 1 "target: $(echo "$TARGET_MIGS" | tr '\n' ' '); manifest: $(echo "$MANIFEST_MIGS" | tr '\n' ' ')"
REPO_MIGS_ALL="$(cd "$ROOT/supabase/migrations" && ls *.sql | sort)"
if [ "$MANIFEST_MIGS" = "$REPO_MIGS" ]; then
    check "manifest [migrations] == repo hosted set (minus local-only stub)" 0
elif [ "$MANIFEST_MIGS" = "$REPO_MIGS_ALL" ]; then
    check "manifest [migrations] == repo full set (local backup incl. stub — hosted backups must match the hosted set instead)" 0
else
    check "manifest [migrations] == repo hosted set (minus local-only stub)" 1 "manifest: $(echo "$MANIFEST_MIGS" | tr '\n' ' '); repo hosted: $(echo "$REPO_MIGS" | tr '\n' ' ')"
fi

echo "=== 3. per-table row counts match the manifest (AT-R1 #4)"
COUNT_FAIL=0
while IFS= read -r line; do
    table="${line%%:*}"; expected="${line##*: }"; expected="$(echo "$expected" | tr -d ' ')"
    [ -z "$table" ] && continue
    got="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c "SELECT count(*) FROM public.\"$table\";" 2>/dev/null || echo ERROR)"
    if [ "$got" != "$expected" ]; then echo "  MISMATCH $table: manifest=$expected target=$got"; COUNT_FAIL=1; fi
done <<EOF
$(awk '/^\[tables\]/{f=1;next} /^\[migrations\]/{f=0} f' "$MANIFEST")
EOF
[ "$COUNT_FAIL" = "0" ] && check "row counts match manifest [tables]" 0 \
    || check "row counts match manifest [tables]" 1 "see MISMATCH lines above"

echo "=== 4. FORCE RLS, policies, auth FKs (AT-R1 #5)"
RLS_OFF="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c \
    "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
     WHERE n.nspname='public' AND c.relkind='r' AND c.relname <> 'schema_migrations'
     AND NOT c.relforcerowsecurity ORDER BY 1;")"
[ -z "$RLS_OFF" ] && check "FORCE RLS on for every public app table (except schema_migrations)" 0 \
    || check "FORCE RLS on for every public app table (except schema_migrations)" 1 "not forced: $(echo "$RLS_OFF" | tr '\n' ' ')"
TARGET_POLICIES="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c "SELECT count(*) FROM pg_policies WHERE schemaname='public';")"
if [ -n "$SOURCE_PGURL" ]; then
    SOURCE_POLICIES="$("$PSQL_BIN" "$SOURCE_PGURL" -t -A -c "SELECT count(*) FROM pg_policies WHERE schemaname='public';")"
    [ "$TARGET_POLICIES" = "$SOURCE_POLICIES" ] \
        && check "RLS policy count matches source ($TARGET_POLICIES)" 0 \
        || check "RLS policy count matches source" 1 "target=$TARGET_POLICIES source=$SOURCE_POLICIES"
else
    echo "INFO: source DSN not given — target policy count $TARGET_POLICIES reported, not compared"
fi
# D-5 ordering check: the 3 FKs to auth.users that the pilot schema
# needs must exist (they fail to restore if Auth identities were
# not restored first). Other tables may add their own auth FKs
# (e.g. the evaluation tables add two) — the check requires the
# three known ones and REPORTS the total, it does not pin it.
FK_ROWS="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c \
    "SELECT conrelid::regclass::text || '.' || a.attname
     FROM pg_constraint c JOIN pg_attribute a
       ON a.attrelid = c.conrelid AND a.attnum = ANY(c.conkey)
     WHERE c.contype='f' AND c.confrelid = 'auth.users'::regclass ORDER BY 1;")"
FK_COUNT="$(echo "$FK_ROWS" | grep -c . || true)"
FK_MISSING=0
for want in memberships.user_id invoices.uploaded_by approvals.decided_by; do
    echo "$FK_ROWS" | grep -qx "$want" || { echo "  MISSING FK $want"; FK_MISSING=1; }
done
[ "$FK_MISSING" = "0" ] && check "3 required FKs to auth.users exist (memberships.user_id, invoices.uploaded_by, approvals.decided_by; $FK_COUNT total FKs to auth.users)" 0 \
    || check "3 required FKs to auth.users exist" 1 "found $FK_COUNT: $(echo "$FK_ROWS" | tr '\n' ' ')"

echo "=== 5. storage SHA-256 (AT-R1 #6)"
SHA_LIST="$BACKUP_DIR/storage.sha256"
if [ -f "$SHA_LIST" ]; then
    (cd "$RESTORED_STORAGE" && sha256sum -c "$SHA_LIST" > /tmp/fr01-storage-check.out 2>&1)
    SHA_RC=$?
    SHA_BAD="$(grep -c ': FAILED' /tmp/fr01-storage-check.out || true)"
    SHA_MISSING="$(grep -c 'No such file' /tmp/fr01-storage-check.out || true)"
    [ "$SHA_RC" = "0" ] && check "storage copy matches storage.sha256 (0 missing / 0 mismatched)" 0 \
        || check "storage copy matches storage.sha256" 1 "$SHA_BAD mismatched, $SHA_MISSING missing (see /tmp/fr01-storage-check.out)"
else
    check "storage copy matches storage.sha256" 1 "no storage.sha256 in backup dir"
fi

echo "=== 6. audit hash chain (AT-R1 #7)"
PYBIN="$ROOT/apps/api/.venv/bin/python"
if [ -x "$PYBIN" ]; then
    TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
        "$PYBIN" - "$TARGET_PGURL" <<'PYEOF' > /tmp/fr01-chain-check.out 2>&1
import sys
from uuid import UUID
import psycopg
from ap_invoice.services.audit_log import verify_chain
url = sys.argv[1]
with psycopg.connect(url, row_factory=psycopg.rows.dict_row) as conn, conn.cursor() as cur:
    cur.execute("SELECT id FROM public.tenants ORDER BY id")
    tenants = [r["id"] for r in cur.fetchall()]
    ok = True
    for tenant_id in tenants:
        result = verify_chain(conn, UUID(str(tenant_id)))
        print(f"tenant {tenant_id}: intact={result['intact']} checked={result['checked']}")
        ok = ok and result["intact"]
sys.exit(0 if ok else 1)
PYEOF
    CHAIN_RC=$?
    cat /tmp/fr01-chain-check.out
    [ "$CHAIN_RC" = "0" ] && check "audit hash chain verifies end to end for every tenant" 0 \
        || check "audit hash chain verifies end to end for every tenant" 1 "verify_chain failed (exit $CHAIN_RC)"
else
    check "audit hash chain verifies end to end for every tenant" 1 "API venv python not found at $PYBIN"
fi

echo "=== 7. grants (AT-R1 #5)"
# App role must hold SELECT on every public app table.
NO_SELECT="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c \
    "SELECT t.table_name FROM information_schema.tables t
     WHERE t.table_schema='public' AND t.table_type='BASE TABLE'
     AND NOT has_table_privilege('ap_invoice_app', 'public.' || t.table_name, 'SELECT')
     ORDER BY 1;")"
[ -z "$NO_SELECT" ] && check "ap_invoice_app holds SELECT on every public table" 0 \
    || check "ap_invoice_app holds SELECT on every public table" 1 "missing on: $(echo "$NO_SELECT" | tr '\n' ' ')"
# revoked_tokens: SELECT/INSERT/DELETE, NO UPDATE (Gate 4).
RT_PRIVS="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c \
    "SELECT privilege_type FROM information_schema.role_table_grants
     WHERE grantee='ap_invoice_app' AND table_schema='public' AND table_name='revoked_tokens' ORDER BY 1;" | tr '\n' ' ')"
case "$RT_PRIVS" in
    *DELETE*INSERT*SELECT*|*DELETE*SELECT*INSERT*|*INSERT*DELETE*SELECT*|*INSERT*SELECT*DELETE*|*SELECT*DELETE*INSERT*|*SELECT*INSERT*DELETE*)
        check "revoked_tokens grants are SELECT/INSERT/DELETE (no UPDATE)" 0 ;;
    *) check "revoked_tokens grants are SELECT/INSERT/DELETE (no UPDATE)" 1 "grants: $RT_PRIVS" ;;
esac
# SECURITY DEFINER functions: anon/authenticated must NOT hold
# EXECUTE on any of them (Gate 4 defect class — REVOKE FROM PUBLIC
# is not enough). has_function_privilege is the correct probe;
# pg_has_role's 3-arg form is role membership, not object
# privilege, and silently returns false for EXECUTE (a vacuous
# pass — fixed 2026-11-29 after the first validation run).
BAD_EXEC="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c \
    "SELECT p.proname FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
     WHERE n.nspname='public' AND p.prosecdef
     AND ((EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') AND has_function_privilege('anon', p.oid, 'EXECUTE'))
       OR (EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') AND has_function_privilege('authenticated', p.oid, 'EXECUTE')))
     ORDER BY 1;")"
[ -z "$BAD_EXEC" ] && check "no SECURITY DEFINER function grants EXECUTE to anon/authenticated" 0 \
    || check "no SECURITY DEFINER function grants EXECUTE to anon/authenticated" 1 "violations: $(echo "$BAD_EXEC" | tr '\n' ' ')"
for fn in set_approval_limit auth_user_credential auth_user_by_id; do
    HAS="$("$PSQL_BIN" "$TARGET_PGURL" -t -A -c \
        "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
         WHERE n.nspname='public' AND p.proname='$fn' AND has_function_privilege('ap_invoice_app', p.oid, 'EXECUTE');")"
    [ "$HAS" = "1" ] && check "EXECUTE on $fn held by ap_invoice_app" 0 \
        || check "EXECUTE on $fn held by ap_invoice_app" 1 "not granted (or function absent)"
done

echo "=== RESULT: $([ "$FAIL" = "0" ] && echo ALL CHECKS PASSED || echo FAILURES PRESENT)"
exit "$FAIL"
