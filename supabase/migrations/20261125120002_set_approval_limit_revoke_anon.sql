-- Gate 4 (release 2) — revoke the Supabase platform roles from
-- public.set_approval_limit and public.revoked_tokens.
--
-- Why: on hosted Supabase, a new function/table in public also
-- carries grants to anon / authenticated / service_role (platform
-- default privileges), and 20261125120001's `REVOKE ALL ... FROM
-- PUBLIC` removes only the PUBLIC grant — per-role grants survive
-- it. This is the same defect class as G-B1 (migration
-- 20261123120001 fixed it for membership_for_user, 20261123120002
-- for auth_user_by_id), repeated in the release-2 migration:
--   * set_approval_limit proacl on the hosted pilot is
--     {postgres, anon, authenticated, service_role, ap_invoice_app}
--     although the migration says EXECUTE is "granted only to
--     ap_invoice_app". The function is SECURITY DEFINER and
--     validates nothing itself (all policy lives in the API layer),
--     so any unauthenticated caller with the public anon key could
--     POST /rest/v1/rpc/set_approval_limit with arbitrary
--     (user, tenant, limit) and change ANY member's approval limit
--     — raising the PKR 500,000 approver limit, removing limits —
--     bypassing the API's admin-only / downward-only / own-limit
--     rules and writing no audit event. Severity High.
--   * revoked_tokens carries full default grants to anon /
--     authenticated (SELECT/INSERT/UPDATE/DELETE/...). RLS is the
--     only control there (policies: select using(true), insert
--     with_check(true), delete only expired rows; no UPDATE policy,
--     so UPDATE is denied). Revoking the table grants removes the
--     unauthenticated REST path to the table entirely; the only
--     legitimate caller is the API via ap_invoice_app.
-- service_role is deliberately NOT revoked on either object: it
-- bypasses RLS by design and can already read/write memberships
-- directly, so the function/table give it nothing new.
-- ap_invoice_app keeps EXECUTE on the function and
-- SELECT/INSERT/DELETE on the table (its only intended use).
--
-- 20261125120001 itself is NOT edited: it is already applied to the
-- hosted pilot (ledger 12, Gate 2) and the repo rule is to add a new
-- migration, not edit an applied one. This file applies cleanly
-- after it, on any DB, and is idempotent (revoking a grant that is
-- not held is a no-op). The guards keep it runnable on plain local
-- Postgres, where the anon/authenticated roles do not exist.
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    execute 'revoke all on function public.set_approval_limit(uuid, uuid, numeric) from anon';
    execute 'revoke all on table public.revoked_tokens from anon';
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    execute 'revoke all on function public.set_approval_limit(uuid, uuid, numeric) from authenticated';
    execute 'revoke all on table public.revoked_tokens from authenticated';
  end if;
end $$;
