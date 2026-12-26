#!/usr/bin/env bash
# Validate the pilot deployment configuration against a hosted Supabase
# project (Phase 3, item 5). Run AFTER the founder provides access —
# it needs the hosted project's Postgres connection string.
#
# Usage:
#   HOSTED_DATABASE_URL='postgresql://postgres:<pw>@db.<ref>.supabase.co:5432/postgres' \
#   SUPABASE_URL='https://<ref>.supabase.co' \
#   APP_ROLE_PASSWORD='<generated app-role password>' \
#   HOSTED_SUPABASE_CONFIRM=yes \
#   bash scripts/validate-hosted-supabase.sh [--check-only]
#
# --check-only: read-only. Reports migration state, FORCE RLS state,
#   app-role grants and the Auth JWKS endpoint; applies nothing.
# Without it: applies any missing migrations (in the db-migrate.sh
#   order), creates the app role if absent, then verifies. Idempotent:
#   re-running is safe.
#
# SAFETY: refuses localhost/127.0.0.1 targets (local validation is the
#   test suite, not this script) and refuses to run unless
#   HOSTED_SUPABASE_CONFIRM=yes. Nothing here creates a paid resource,
#   touches an ERP, or deploys anything. Never prints a password or key.
set -uo pipefail
cd "$(dirname "$0")/.."

CHECK_ONLY=0
if [[ "${1:-}" == "--check-only" ]]; then CHECK_ONLY=1; fi

fail=0
say() { printf '%s\n' "$*"; }
ok() { say "  PASS $*"; }
bad() { say "  FAIL $*"; fail=1; }

# --- Preconditions ---------------------------------------------------
command -v psql >/dev/null || { say "FAIL psql not found"; exit 1; }
: "${HOSTED_DATABASE_URL:?set HOSTED_DATABASE_URL to the hosted Supabase Postgres DSN}"
: "${SUPABASE_URL:?set SUPABASE_URL to the hosted Supabase project URL}"
if [[ "$HOSTED_DATABASE_URL" =~ (localhost|127\.0\.0\.1) ]]; then
  say "FAIL HOSTED_DATABASE_URL points at localhost — this script is for the hosted pilot project only"
  exit 1
fi
if [[ "$SUPABASE_URL" =~ (localhost|127\.0\.0\.1) ]]; then
  say "FAIL SUPABASE_URL points at localhost"
  exit 1
fi
if [[ "${HOSTED_SUPABASE_CONFIRM:-}" != "yes" ]]; then
  say "FAIL set HOSTED_SUPABASE_CONFIRM=yes to confirm the hosted target (never run blind)"
  exit 1
fi
if [[ "$CHECK_ONLY" -eq 0 ]]; then
  : "${APP_ROLE_PASSWORD:?set APP_ROLE_PASSWORD (generated app-role password) for apply mode}"
fi

PSQL=(psql "$HOSTED_DATABASE_URL" -v ON_ERROR_STOP=1 -q -t -A)
say "Target: $SUPABASE_URL (check-only: $CHECK_ONLY)"

# --- 1. Connectivity ---------------------------------------------------
say "== 1. Connectivity =="
if "${PSQL[@]}" -c "SELECT 1" >/dev/null 2>&1; then ok "Postgres reachable"; else bad "Postgres unreachable"; fi

# --- 2. Migration state (order = db-migrate.sh, the source of truth) ---
say "== 2. Migrations =="
# Expected-hosted list: every migration db-migrate.sh applies, EXCEPT the
# entries in NOT_HOSTED below. The hosted ledger holds 13 (last verified
# 2026-11-27): the local-dev auth stub is never applied hosted, and
# 20261125120003 awaits founder approval (A-01 corrective migration).
MIGRATIONS=(
  20261114120000_v1_core_schema.sql
  20261114130001_tenant_settings.sql
  20261114130002_fix_memberships_rls.sql
  20261114130003_explanation_source.sql
  20261115130000_force_rls_app_role.sql
  20261115130001_fix_auth_uid_empty_claims.sql
  20261123120000_decider_membership_lookup.sql
  20261123120001_membership_lookup_revoke_anon.sql
  20261123120002_auth_user_by_id_revoke_anon.sql
  20261125120000_p5_financial_policy.sql
  20261125120000_session_revocation.sql
  20261125120001_membership_limit_admin.sql
  20261125120002_set_approval_limit_revoke_anon.sql
)
# Migrations db-migrate.sh applies that must NEVER be expected or
# applied on the hosted pilot. Each entry needs a reason; a new
# migration lands here only by an explicit decision, never silently.
# - 20261114130000_auth_stub.sql: local-only. It creates a stub
#   auth.users table for local dev (no GoTrue there); hosted GoTrue
#   already provides auth.users. The apply path below only ever
#   applies entries of MIGRATIONS, never this file.
# - 20261125120003_auth_user_credential_revoke_anon.sql: corrective
#   migration (A-01) not yet applied hosted; awaits founder approval.
#   Once applied, move it into MIGRATIONS above and delete this line.
# - 20261129120001_evaluation_trials.sql: Task 7 evaluation surface
#   (trial tenants, invites, feedback). Never applied hosted without
#   a founder decision; redemption is stub-mode only. Once approved
#   and applied, move it into MIGRATIONS above and delete this line.
# - 20261129120002_evaluation_two_seats_supabase.sql: Task 14
#   completion (two seats, Supabase-mode redemption, retention
#   tracking, feedback dashboard). Same status as ...001: Task 7 D-1
#   is closed by founder approval of the evaluation as proposed, but
#   the HOSTED migration (D-2) is still a separate decision.
# - 20261129120003_evaluation_trial_seat_ambiguity_fix.sql: Task 14
#   fix for a 42702 in provision_trial_seat (same hosted status).
# - 20261129120004_evaluation_trial_seat_ambiguity_fix2.sql: Task 14
#   fix for a SECOND 42702 in the same function (unqualified
#   tenant_id/role in the role-seated check; same hosted status).
# - 20261130120000_evaluation_operator_role.sql: Phase B T22-F1
#   (dedicated evaluation-operator role; rides with the D-2
#   hosted migration — ledger would go 14 -> 19, not 14 -> 18).
# - 20261218120000_serialize_trial_seats.sql protects simultaneous invitations.
# - 20261218130000_trial_permissions.sql restricts table and function permissions.
#   Review branch only. Pending separate approval for hosted migrations.
NOT_HOSTED=(
  20261114130000_auth_stub.sql
  20261125120003_auth_user_credential_revoke_anon.sql
  20261129120001_evaluation_trials.sql
  20261129120002_evaluation_two_seats_supabase.sql
  20261129120003_evaluation_trial_seat_ambiguity_fix.sql
  20261129120004_evaluation_trial_seat_ambiguity_fix2.sql
  20261130120000_evaluation_operator_role.sql
  20261218120000_serialize_trial_seats.sql
  20261218130000_trial_permissions.sql
)
# Drift guard: MIGRATIONS must equal db-migrate.sh's list minus
# NOT_HOSTED, in order. If db-migrate.sh gains a migration, the guard
# fails until a human decides its hosted status (add to MIGRATIONS or
# to NOT_HOSTED with a reason) — never silently assume.
if ! diff <(printf '%s\n' "${MIGRATIONS[@]}") \
        <(sed -n '/^MIGRATIONS=(/,/^)/p' scripts/db-migrate.sh | grep '\.sql' | tr -d ' ' | grep -v -F -f <(printf '%s\n' "${NOT_HOSTED[@]}")) >/dev/null; then
  bad "migration list differs from scripts/db-migrate.sh minus NOT_HOSTED — fix the drift, do not run"
  exit 1
fi
missing=()
for m in "${MIGRATIONS[@]}"; do
  if "${PSQL[@]}" -c "SELECT 1 FROM public.schema_migrations WHERE filename = '$m';" 2>/dev/null | grep -q 1; then
    ok "$m applied"
  else
    say "  MISSING $m"
    missing+=("$m")
  fi
done
if [[ "$CHECK_ONLY" -eq 0 && "${#missing[@]}" -gt 0 ]]; then
  for m in "${missing[@]}"; do
    say "  applying $m ..."
    if "${PSQL[@]}" -f "supabase/migrations/$m" \
      && "${PSQL[@]}" -c "INSERT INTO public.schema_migrations (filename) VALUES ('$m');"; then
      ok "$m applied"
    else
      bad "$m failed to apply — stop here, do not continue"
      exit 1
    fi
  done
fi

# --- 3. App role + FORCE RLS -------------------------------------------
say "== 3. App role + FORCE RLS =="
if "${PSQL[@]}" -c "SELECT 1 FROM pg_roles WHERE rolname = 'ap_invoice_app';" | grep -q 1; then
  ok "role ap_invoice_app exists"
else
  say "  MISSING role ap_invoice_app"
  if [[ "$CHECK_ONLY" -eq 0 ]]; then
    if psql "$HOSTED_DATABASE_URL" -v ON_ERROR_STOP=1 -q \
        -v app_password="$APP_ROLE_PASSWORD" \
        -f scripts/db-create-app-role.sql; then
      ok "role ap_invoice_app created"
    else
      bad "role creation failed"; exit 1
    fi
  else
    fail=1
  fi
fi
# FORCE RLS is verified from the catalog (count), not from a hardcoded
# table list — the migration itself names the tables.
forced=$("${PSQL[@]}" -c "
  SELECT count(*) FROM pg_class c
  JOIN pg_namespace n ON n.oid = c.relnamespace
  WHERE n.nspname = 'public' AND c.relkind = 'r' AND c.relforcerowsecurity;" 2>/dev/null || echo 0)
say "  tables with FORCE RLS: $forced"
if [[ "$forced" -ge 20 ]]; then ok "FORCE RLS on 20+ tables"; else bad "FORCE RLS on fewer than 20 tables"; fi

# App-role grant check: DELETE on exactly the three correction tables
# plus revoked_tokens (the session-revocation migration grants DELETE
# there so logout can prune expired rows; the RLS delete policy
# revoked_tokens_app_prune_expired restricts it to expired rows only).
del_tables=$("${PSQL[@]}" -c "
  SELECT string_agg(table_name, ',' ORDER BY table_name)
  FROM information_schema.role_table_grants
  WHERE grantee = 'ap_invoice_app' AND privilege_type = 'DELETE'
    AND table_schema = 'public';" 2>/dev/null || echo "")
if [[ "$del_tables" == "exceptions,invoice_lines,match_results,revoked_tokens" ]]; then
  ok "app role DELETE on exactly exceptions, invoice_lines, match_results, revoked_tokens"
else
  bad "app role DELETE grants unexpected: '${del_tables}'"
fi

# --- 4. RLS probe as the app role (read-only) ---------------------------
say "== 4. RLS probe (app role, no context) =="
if [[ -n "${APP_ROLE_PASSWORD:-}" ]]; then
  # Connect as the app role with explicit parameters (never rebuild a
  # URL from the password — it may contain URL-special characters).
  HOST=$(printf '%s' "$HOSTED_DATABASE_URL" | sed -E 's#.*@([^:/]+).*#\1#')
  no_ctx=$(PGPASSWORD="$APP_ROLE_PASSWORD" psql "host=$HOST port=5432 dbname=postgres user=ap_invoice_app sslmode=require" -v ON_ERROR_STOP=1 -q -t -A -c "SELECT count(*) FROM public.invoices;" 2>/dev/null || echo "ERROR")
  if [[ "$no_ctx" == "0" ]]; then ok "no-context read returns 0 rows (RLS enforced)"; else bad "no-context read returned '$no_ctx' (expected 0)"; fi
else
  say "  SKIP (APP_ROLE_PASSWORD not set — needed to connect as the app role)"
fi

# --- 5. Supabase Auth JWKS ----------------------------------------------
say "== 5. Supabase Auth =="
if curl -fsS --max-time 15 "$SUPABASE_URL/auth/v1/.well-known/jwks.json" 2>/dev/null | grep -q '"keys"'; then
  ok "JWKS endpoint returns keys"
else
  bad "JWKS endpoint did not return keys at $SUPABASE_URL/auth/v1/.well-known/jwks.json"
fi

# --- 6. Required dashboard values (printed, never the secrets) ----------
say "== 6. Dashboard values to set (from .env.pilot.example) =="
say "  APP_ENV=pilot"
say "  AUTH_PROVIDER=supabase"
say "  SUPABASE_URL=$SUPABASE_URL"
say "  OCR_ENGINE=text_layer  LLM_PROVIDER=none  ERP_ADAPTER=mock"
say "  DATABASE_URL=postgresql://ap_invoice_app:<APP_ROLE_PASSWORD>@<host>:5432/postgres"
say "  NEXT_PUBLIC_SUPABASE_URL=$SUPABASE_URL"
say "  NEXT_PUBLIC_SUPABASE_ANON_KEY=<supabase-anon-public-key>"

say "== Result: $([[ "$fail" -eq 0 ]] && echo PASS || echo FAIL) =="
exit "$fail"
