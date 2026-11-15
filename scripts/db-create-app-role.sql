-- Create the non-superuser database role for the AP Invoice Exception
-- Agent API (security review finding A, 2026-11-15).
--
-- Run as the database owner/superuser on the HOSTED database, once:
--   psql "$DATABASE_URL" -v app_password="'<strong-random-password>'" \
--     -f scripts/db-create-app-role.sql
-- The API then connects with DATABASE_URL pointing at this role
-- (see .env.pilot.example), never as the superuser.
--
-- Why: the app currently connects as the Postgres superuser, which
-- bypasses row-level security entirely — tenant isolation rests only
-- on app-level query scoping. This role has no superuser and no
-- BYPASSRLS, so the RLS policies on the tenant tables actually apply
-- to the app's connections.
--
-- What this does NOT do (deliberately):
-- * It does NOT enable FORCE ROW LEVEL SECURITY. Forcing RLS also
--   requires the MCP server to set an RLS context first (its store
--   currently connects without one and would be locked out of every
--   table). Enable FORCE RLS only after that code change lands.
-- * It does NOT grant DELETE: the app never deletes rows (the audit
--   trail is append-only; test truncates run as superuser locally).
-- * It does NOT touch auth.users RLS (there is none — the login
--   lookup runs before any RLS context is set, by design).
--
-- After running: re-run the cross-tenant tests against a database
-- connected as this role before the pilot opens to anyone.

\if :{?app_password}
\else
  \echo 'ERROR: pass -v app_password=''<password>'' (a strong random password, 32+ chars)'
  \quit 1
\endif

BEGIN;

CREATE ROLE ap_invoice_app LOGIN PASSWORD :'app_password' NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;

GRANT CONNECT ON DATABASE current_database() TO ap_invoice_app;
GRANT USAGE ON SCHEMA public, auth TO ap_invoice_app;

-- The API reads and writes the tenant tables, but never deletes.
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO ap_invoice_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ap_invoice_app;
-- RLS policies call auth.uid(); the audit trigger calls its function.
GRANT EXECUTE ON FUNCTION auth.uid() TO ap_invoice_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO ap_invoice_app;
-- New tables created by future migrations need the same grants; the
-- migration author must re-run the GRANTs above (or set default
-- privileges for the migration role). Documented, not automated:
-- ALTER DEFAULT PRIVILEGES is intentionally left out so a migration
-- never silently widens access.

COMMIT;

-- Verify (run as the app role afterwards):
--   psql "postgresql://ap_invoice_app:<password>@<host>/<db>" \
--     -c "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname='ap_invoice_app';"
-- Expected: rolsuper=f, rolbypassrls=f.
