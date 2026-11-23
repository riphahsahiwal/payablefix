#!/usr/bin/env bash
# Tests for scripts/pg-tools.sh — no database needed. Run:
#   bash scripts/tests/test_pg_tools.sh
# Exit 0 only when every check passes.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck source=../pg-tools.sh
. "$ROOT/scripts/pg-tools.sh"

failures=0
pass() { echo "PASS: $1"; }
fail() { echo "FAIL: $1"; failures=$((failures + 1)); }

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# --- resolve_pg_bin -------------------------------------------------------
FAKEBIN="$TMP/fakebin"
mkdir -p "$FAKEBIN"
printf '#!/bin/sh\necho fake-pg_restore "$@"\n' > "$FAKEBIN/pg_restore"
chmod +x "$FAKEBIN/pg_restore"
# A tool found via PATH wins. (PATH set inside a subshell so the command
# substitution inherits it; a prefix assignment would not apply to it.)
if ( PATH="$FAKEBIN:/usr/bin:/bin"; [ "$(resolve_pg_bin pg_restore)" = "$FAKEBIN/pg_restore" ] ); then
    pass "resolve_pg_bin finds pg_restore on PATH"
else
    fail "resolve_pg_bin finds pg_restore on PATH"
fi
# An absent tool fails loudly instead of silently falling through.
mkdir -p "$TMP/emptybin"
if ( PATH="$TMP/emptybin:/usr/bin:/bin"; resolve_pg_bin pg_nonexistent_tool_xyz ); then
    fail "resolve_pg_bin fails for a missing tool"
else
    pass "resolve_pg_bin fails for a missing tool"
fi

# --- pg_restore_checked ---------------------------------------------------
# Stub pg_restore that exits 0 after printing a warning: must pass and
# must not leak the warning.
mkdir -p "$TMP/okbin"
printf '#!/bin/sh\necho "pg_restore: warning: ignored" >&2\nexit 0\n' > "$TMP/okbin/pg_restore"
chmod +x "$TMP/okbin/pg_restore"
if ( PATH="$TMP/okbin:/usr/bin:/bin"; pg_restore_checked "postgresql://postgres:postgres@127.0.0.1:5432/postgres" "$TMP/dump" ); then
    pass "pg_restore_checked passes on exit 0 with warnings only"
else
    fail "pg_restore_checked passes on exit 0 with warnings only"
fi

# Stub pg_restore that exits 3: the old `| grep -v warning || true`
# pipeline swallowed exactly this. It must now fail.
mkdir -p "$TMP/badbin"
printf '#!/bin/sh\necho "pg_restore: error: could not execute query" >&2\nexit 3\n' > "$TMP/badbin/pg_restore"
chmod +x "$TMP/badbin/pg_restore"
if ( PATH="$TMP/badbin:/usr/bin:/bin"; pg_restore_checked "postgresql://postgres:postgres@127.0.0.1:5432/postgres" "$TMP/dump" ); then
    fail "pg_restore_checked fails when pg_restore exits nonzero"
else
    pass "pg_restore_checked fails when pg_restore exits nonzero"
fi

# Stub pg_restore that exits 0 but reports an error line: defensive fail.
mkdir -p "$TMP/errbin"
printf '#!/bin/sh\necho "pg_restore: error: something broke" >&2\nexit 0\n' > "$TMP/errbin/pg_restore"
chmod +x "$TMP/errbin/pg_restore"
if ( PATH="$TMP/errbin:/usr/bin:/bin"; pg_restore_checked "postgresql://postgres:postgres@127.0.0.1:5432/postgres" "$TMP/dump" ); then
    fail "pg_restore_checked fails on a pg_restore error line even with exit 0"
else
    pass "pg_restore_checked fails on a pg_restore error line even with exit 0"
fi

# Under set -e (as the drill scripts run it), a failing pg_restore must
# still print its ERROR diagnostic instead of dying silently at the
# failing command: `cmd; rc=$?` exits the shell before rc is read.
# NOTE: the subshell must be a plain statement, not an if-condition —
# set -e is suppressed inside if-conditions, which would hide the bug.
( set -e; PATH="$TMP/badbin:/usr/bin:/bin"; pg_restore_checked "postgresql://postgres:postgres@127.0.0.1:5432/postgres" "$TMP/dump" >"$TMP/sete-out" 2>&1 )
sete_rc=$?
if [ "$sete_rc" -ne 0 ] && grep -q "ERROR: pg_restore" "$TMP/sete-out"; then
    pass "pg_restore_checked under set -e prints its ERROR diagnostic"
else
    fail "pg_restore_checked under set -e prints its ERROR diagnostic (rc=$sete_rc)"
fi

echo "--- test_pg_tools.sh: $failures failure(s)"
exit "$failures"
