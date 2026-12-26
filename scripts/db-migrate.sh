#!/usr/bin/env bash
# Apply pending migrations to the local apt Postgres (dev + test DBs).
# Tracks applied files in public.schema_migrations so re-runs are safe.
# ORDER MATTERS: the auth stub must run BEFORE v1 (v1 references
# auth.users). Alphabetical order would put v1 first — do not sort.
set -euo pipefail
cd "$(dirname "$0")/.."
# S-01: the local superuser password lives ONLY in the untracked
# repo-root .env (LOCAL_PG_SUPERUSER_PASSWORD) or the caller's
# PGPASSWORD environment variable. No literal lives in this file.
if [ -z "${PGPASSWORD:-}" ] && [ -f .env ]; then
  _pw="$(grep -E '^LOCAL_PG_SUPERUSER_PASSWORD=' .env | tail -n 1 | cut -d= -f2-)"
  if [ -n "$_pw" ]; then export PGPASSWORD="$_pw"; fi
fi
if [ -z "${PGPASSWORD:-}" ]; then
  echo "error: no Postgres superuser password: set PGPASSWORD or LOCAL_PG_SUPERUSER_PASSWORD in the untracked .env (S-01)" >&2
  exit 1
fi
# Databases to migrate. CI overrides this to just the service
# database (AP_INVOICE_DBS=ap_invoice_test) for the docker-smoke
# gate; local runs migrate both dev and test as before.
DBS="${AP_INVOICE_DBS:-ap_invoice_dev ap_invoice_test}"
MIGRATIONS=(
  20261114130000_auth_stub.sql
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
  20261125120003_auth_user_credential_revoke_anon.sql
  20261129120001_evaluation_trials.sql
  20261129120002_evaluation_two_seats_supabase.sql
  20261129120003_evaluation_trial_seat_ambiguity_fix.sql
  20261129120004_evaluation_trial_seat_ambiguity_fix2.sql
  20261130120000_evaluation_operator_role.sql
  20261218120000_serialize_trial_seats.sql
  20261218130000_trial_permissions.sql
)
for db in $DBS; do
  psql -h 127.0.0.1 -U postgres -d "$db" -q -v ON_ERROR_STOP=1 \
    -c "CREATE TABLE IF NOT EXISTS public.schema_migrations (filename TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now());"
  for m in "${MIGRATIONS[@]}"; do
    if psql -h 127.0.0.1 -U postgres -d "$db" -t -A \
        -c "SELECT 1 FROM public.schema_migrations WHERE filename = '$m';" | grep -q 1; then
      echo "$db: $m already applied"
    else
      echo "$db: applying $m"
      psql -h 127.0.0.1 -U postgres -d "$db" -q -v ON_ERROR_STOP=1 \
        -f "supabase/migrations/$m"
      psql -h 127.0.0.1 -U postgres -d "$db" -q -v ON_ERROR_STOP=1 \
        -c "INSERT INTO public.schema_migrations (filename) VALUES ('$m');"
    fi
  done
done
echo "Migrations up to date."
