#!/usr/bin/env bash
# Tests for scripts/verify_restored_rls.py + scripts/db-apply-app-role-grants.sql.
# Database-backed (scratch DBs, dropped afterwards). Run:
#   flock ~/workspace/21pct-test-lock bash scripts/tests/test_verify_restored_rls.sh
# Exit 0 only when every check passes.
#
# The defect these tests guard (Phase 9, 2026-11-23): pg_restore
# --no-owner --no-privileges does not restore GRANTs, so a restored
# DB has zero table ACLs and the app role gets `permission denied`
# on every query — while the superuser-only drill checks all pass.
#   1. verifier on a grant-less restore must FAIL, naming grants;
#   2. after db-apply-app-role-grants.sql the same verifier must PASS
#      (grants restored + RLS behaviour: own-tenant visible,
#      cross-tenant read/write denied, no-claims sees nothing).
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck source=../pg-tools.sh
. "$ROOT/scripts/pg-tools.sh"

failures=0
pass() { echo "PASS: $1"; }
fail() { echo "FAIL: $1"; failures=$((failures + 1)); }

SCRATCH="ap_invoice_p9_rls_test"
DUMP="${1:-$ROOT/_bootstrap-logs/backup-drill/ap_invoice_dev.dump}"
# Default dump: the Phase 9 backup (branch-consistent source). The
# caller may pass any pg_dump -Fc dump of a seeded DB.
PGURL="postgresql://postgres:postgres@127.0.0.1:5432"
PSQL_BIN="$(resolve_pg_bin psql)"
PY="$ROOT/apps/api/.venv/bin/python"

[ -f "$DUMP" ] || { echo "FAIL: no dump at $DUMP (pass one as \$1)"; exit 1; }

cleanup() {
    "$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 \
        -c "DROP DATABASE IF EXISTS $SCRATCH;" >/dev/null
}
trap cleanup EXIT

"$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 \
    -c "DROP DATABASE IF EXISTS $SCRATCH;" >/dev/null
"$PSQL_BIN" "$PGURL/postgres" -v ON_ERROR_STOP=1 \
    -c "CREATE DATABASE $SCRATCH;" >/dev/null
# The drill's exact restore flags.
pg_restore_checked "$PGURL/$SCRATCH" "$DUMP" \
    || { echo "FAIL: pg_restore of $DUMP"; exit 1; }

# 1. Grant-less restore: the verifier must FAIL and name grants.
OUT="$(TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$PY" "$ROOT/scripts/verify_restored_rls.py" "$SCRATCH" 2>&1)" && rc=0 || rc=$?
echo "$OUT"
if [ "$rc" -ne 0 ] && echo "$OUT" | grep -q "grants missing"; then
    pass "verifier fails on a grant-less restore, naming grants"
else
    fail "verifier fails on a grant-less restore, naming grants (rc=$rc)"
fi

# 2. Apply the grants, then the verifier must PASS end to end.
apply_app_role_grants "$PGURL/$SCRATCH" \
    || { echo "FAIL: apply_app_role_grants"; exit 1; }
OUT="$(TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$PY" "$ROOT/scripts/verify_restored_rls.py" "$SCRATCH" 2>&1)" && rc=0 || rc=$?
echo "$OUT"
if [ "$rc" -eq 0 ] && echo "$OUT" | grep -q "RLS CHECK: ALL PASS"; then
    pass "verifier passes after grants are applied"
else
    fail "verifier passes after grants are applied (rc=$rc)"
fi

# 3. Re-applying the grants is idempotent (second run still passes).
apply_app_role_grants "$PGURL/$SCRATCH" >/dev/null \
    || { echo "FAIL: second apply_app_role_grants"; exit 1; }
if TMPDIR="$ROOT/_bootstrap-logs/tmp" PYTHONPATH="$ROOT/apps/api/src" \
    "$PY" "$ROOT/scripts/verify_restored_rls.py" "$SCRATCH" >/dev/null 2>&1; then
    pass "grants re-application is idempotent"
else
    fail "grants re-application is idempotent"
fi

echo "failures: $failures"
exit "$failures"
