-- FR-40 — revoke the Supabase platform roles from
-- public.auth_user_by_id (G-B2, HIGH).
--
-- Why: on hosted Supabase, a new function in public also carries
-- EXECUTE for anon / authenticated / service_role (platform default
-- privileges), and 20261115130000's `REVOKE ALL ... FROM PUBLIC`
-- removes only the PUBLIC grant — per-role grants survive it. The
-- hosted proacl of auth_user_by_id is {postgres, anon, authenticated,
-- service_role, ap_invoice_app} (verified fresh 2026-11-23 via the
-- Supabase Management API, read-only metadata), while locally it is
-- {postgres, ap_invoice_app}. With anon holding EXECUTE, any
-- unauthenticated caller holding the published anon key could invoke
-- auth_user_by_id through PostgREST RPC with an arbitrary UUID and
-- read that user's email, bypassing RLS via SECURITY DEFINER. The
-- function takes exact UUIDs only, so this is a known-ID -> email
-- oracle, not a dump — but email addresses are identity data and the
-- exposure is unauthenticated. (The end-to-end anonymous RPC call
-- was NOT executed in this workstream — no authorization exists for
-- a live-function invocation through unauthenticated endpoints — so
-- exploitability is not claimed as demonstrated; the grant itself is
-- the verified HIGH-confidence finding.)
--
-- This migration revokes EXECUTE from anon and authenticated where
-- those roles exist (hosted Supabase). The guards keep it runnable
-- on plain local Postgres, where the roles do not exist.
-- service_role is deliberately NOT revoked: it bypasses RLS by design
-- and its key is never shipped to a browser, so the function gives it
-- nothing it cannot already read. ap_invoice_app keeps EXECUTE (the
-- only intended caller, on the stub-provider path only —
-- api/deps.py::_load_user; with auth_provider=supabase the hosted
-- app never calls this function at all); the owner keeps it.
--
-- 20261115130000 itself is NOT edited: it is already applied to the
-- local dev/test DBs and to the hosted pilot (repo rule: add a new
-- migration, do not edit an applied one). This file applies cleanly
-- after 20261123120001, on any DB, and is idempotent (revoking a
-- grant that is not held is a no-op). No SECURITY DEFINER, search_path
-- or ownership change: the function is correctly configured
-- (search_path=auth, public pinned, fully-qualified body, STABLE);
-- the defect is the grant list only. No default-privileges change:
-- the repo deliberately leaves ALTER DEFAULT PRIVILEGES out
-- (scripts/db-create-app-role.sql), and altering postgres's defaults
-- would not cover functions created as supabase_admin; the durable
-- control is per-function revocation plus the regression tests in
-- tests/integration/test_fr40_auth_user_by_id.py.
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    execute 'revoke all on function public.auth_user_by_id(uuid) from anon';
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    execute 'revoke all on function public.auth_user_by_id(uuid) from authenticated';
  end if;
end $$;
