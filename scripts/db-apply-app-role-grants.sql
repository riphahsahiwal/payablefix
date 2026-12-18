-- Re-apply the app-role grants to one database (Phase 9, 2026-11-23).
--
-- Why this file exists: `pg_restore --no-owner --no-privileges`
-- (used by scripts/pg-tools.sh pg_restore_checked) does NOT restore
-- the dump's GRANTs, so a restored database has zero table ACLs and
-- the app role gets `permission denied` on every query — while the
-- superuser-only drill checks all pass. The drill scripts run this
-- file right after pg_restore; the hosted recovery runbook does the
-- same (provisioning the target BEFORE the restore is not enough —
-- the grants must be re-applied AFTER it).
--
-- Idempotent, no password, no role creation: the role
-- `ap_invoice_app` is cluster-level and already exists (created by
-- scripts/db-create-app-role.sql, once per cluster). If the role is
-- missing, these GRANTs fail loudly — which is correct: a restore
-- the app cannot read is not a restore. Role bootstrap includes this file too.
-- Run as the superuser:
--   psql "$ADMIN_DATABASE_URL" -v ON_ERROR_STOP=1 \
--     -f scripts/db-apply-app-role-grants.sql
-- Run against the CURRENT database (the -d target of the psql call).

\set ON_ERROR_STOP on

-- GRANT CONNECT needs a database name, not an expression, so the
-- current database is granted through dynamic SQL.
DO $$
BEGIN
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO ap_invoice_app', current_database());
END $$;
GRANT USAGE ON SCHEMA public, auth TO ap_invoice_app;

GRANT EXECUTE ON FUNCTION auth.uid() TO ap_invoice_app;
GRANT USAGE, SELECT ON SEQUENCE public.audit_events_id_seq TO ap_invoice_app;

-- The shared policy contains only idempotent permission changes. It
-- covers both pre-trial restores and fresh databases where the app role
-- did not exist when migrations ran. Never grant all public functions.
\ir ../supabase/migrations/20261218130000_trial_permissions.sql
