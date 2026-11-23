-- Gate B (preflight) — revoke the Supabase platform roles from
-- public.membership_for_user.
--
-- Why: on hosted Supabase, a new function in public also carries
-- EXECUTE for anon / authenticated / service_role (platform default
-- privileges), and 20261123120000's `REVOKE ALL ... FROM PUBLIC`
-- removes only the PUBLIC grant — per-role grants survive it. The
-- sibling auth_user_by_id proves it on the hosted pilot today: its
-- proacl is {postgres, anon, authenticated, service_role,
-- ap_invoice_app}, while locally it is {postgres, ap_invoice_app}.
-- With anon holding EXECUTE, any unauthenticated caller could invoke
-- membership_for_user through PostgREST RPC with arbitrary
-- (user, tenant) ids and read that pair's role + approval limit,
-- bypassing RLS via SECURITY DEFINER. The function takes exact pairs
-- only, so this is an oracle, not a dump — but approval limits are
-- authorization data and the exposure would be unauthenticated.
--
-- This migration revokes EXECUTE from anon and authenticated where
-- those roles exist (hosted Supabase). The guards keep it runnable
-- on plain local Postgres, where the roles do not exist.
-- service_role is deliberately NOT revoked: it bypasses RLS by design
-- and can already SELECT from memberships directly, so the function
-- gives it nothing it cannot already read. ap_invoice_app keeps
-- EXECUTE (the only intended caller); the owner keeps it.
--
-- 20261123120000 itself is NOT edited: it is already applied to the
-- local dev/test DBs (repo rule: add a new migration, do not edit an
-- applied one). This file applies cleanly after it, on any DB, and is
-- idempotent (revoking a grant that is not held is a no-op).
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    execute 'revoke all on function public.membership_for_user(uuid, uuid) from anon';
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    execute 'revoke all on function public.membership_for_user(uuid, uuid) from authenticated';
  end if;
end $$;
