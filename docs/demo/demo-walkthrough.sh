#!/bin/bash
# PayableFix founder demo — local walkthrough checker (P2, 27% program).
# Verifies the LOCAL demo path only: no hosted state changes, no seeding,
# no financial actions. Run after `make dev` (API :8000, web :3000) with
# the seeded local database (`make seed` — re-seed separately, this script
# never truncates anything).
#
# Usage: bash docs/demo/demo-walkthrough.sh
# Exit 0 when every demo step is reachable; non-zero lists what is missing.
set -u
API="${API_BASE:-http://localhost:8000}"
WEB="${WEB_BASE:-http://localhost:3000}"
fail=0
say() { printf '%s\n' "$*"; }
check() { # check <label> <command...>
  local label="$1"; shift
  if "$@" >/dev/null 2>&1; then say "  ok   $label"; else say "  FAIL $label"; fail=1; fi
}

say "PayableFix local demo — pre-flight (local only, synthetic data)"
check "API is up ($API/health)" curl -fsS "$API/health"
check "web is up ($WEB)" curl -fsS "$WEB" -o /dev/null
TOKEN="$(curl -fsS -X POST "$API/api/v1/auth/login" \
  -H 'Content-Type: application/json' \
  -d '{"email":"clerk@demo.test","password":"demo1234"}' 2>/dev/null \
  | python3 -c 'import sys,json; print(json.load(sys.stdin).get("access_token",""))' 2>/dev/null)"
if [ -n "$TOKEN" ]; then
  say "  ok   demo clerk login (clerk@demo.test / demo1234)"
  METRICS="$(curl -fsS "$API/api/v1/metrics/summary" -H "Authorization: Bearer $TOKEN" 2>/dev/null)"
  say "  metrics: $METRICS"
else
  say "  FAIL demo clerk login — is the DB seeded? (run: make seed)"
  fail=1
fi
say ""
say "Walkthrough (open $WEB and follow docs/demo/DEMO_EXPERIENCE.md):"
say "  1. Clerk login -> Dashboard (22 seeded invoices, open exceptions)"
say "  2. Invoices -> upload a synthetic invoice (eval/datasets/samples/)"
say "  3. Invoice detail -> match legs, evidence, Correct fields"
say "  4. Exceptions -> open one, read WHY + WHAT action is permitted"
say "  5. Approver login (approver@demo.test / demo1234, limit PKR 500,000)"
say "     -> Approvals -> approve/reject with a reason (SoD enforced)"
say "  6. Audit -> hash-chained history of every step above"
say "  7. Approved invoice -> Post draft to ERP (mock adapter, local only)"
if [ "$fail" -ne 0 ]; then say "PRE-FLIGHT FAILED — fix the FAIL lines above."; exit 1; fi
say "PRE-FLIGHT OK — demo path is reachable."
