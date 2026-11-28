-- Master completion mission, stream A (security) — revoke the
-- Supabase platform roles from public.auth_user_credential.
--
-- Why: the same defect class as G-B1 / Gate 4, fourth instance.
-- Migration 20261115130000 created public.auth_user_credential(text)
-- (SECURITY DEFINER, returns id + email + password_hash for an email)
-- with only `REVOKE ALL ... FROM PUBLIC`. On hosted Supabase a new
-- function also carries platform default grants to anon /
-- authenticated / service_role, and the PUBLIC revoke does not remove
-- the per-role grants. The function validates nothing itself, so any
-- unauthenticated caller with the public anon key could invoke it
-- through PostgREST RPC with an arbitrary email and harvest that
-- account's PBKDF2 password hash for offline cracking — bypassing
-- the API login path entirely and writing no audit event.
--
-- Scope, stated honestly (MIG4-03, FR-40 package): the function does
-- NOT exist on the hosted pilot today — its creation is guarded on
-- the stub-only auth.users.password_hash column, which real Supabase
-- Auth does not have (hosted pg_proc lists only auth_user_by_id and
-- prevent_audit_mutation). There is no hosted exposure today. The
-- risk is latent: if the function is ever created on a DB that has
-- the column, it inherits the anonymous-execute defect with
-- credential data behind it, and the stakes exceed the three
-- functions already revoked (those return emails/roles/limits, not
-- password hashes). This migration closes the latent hole in the
-- same guarded pattern, so the function can never be created-then-
-- exposed again. service_role is deliberately NOT revoked: it
-- bypasses RLS by design and can already read auth.users directly,
-- so the function gives it nothing new.
--
-- Guards (MIG4-02 lesson): both revoke migrations before this one
-- fail 42883 when the target function is absent. This file guards
-- on the function existing in pg_proc, so it applies cleanly on the
-- hosted pilot (no-op there) and on any local/stub DB, and is
-- idempotent (revoking a grant that is not held is a no-op). The
-- role guards keep it runnable on plain local Postgres, where the
-- anon/authenticated roles do not exist.
--
-- Rollback (not recommended — it re-opens the hole): if the function
-- exists, `GRANT EXECUTE ON FUNCTION
-- public.auth_user_credential(text) TO anon, authenticated;`
-- The API's own use (api/auth.py login, as ap_invoice_app) is
-- unaffected by this revoke.
do $$
begin
  if exists (
    select 1 from pg_proc
    where proname = 'auth_user_credential'
      and pronamespace = 'public'::regnamespace
  ) then
    if exists (select 1 from pg_roles where rolname = 'anon') then
      execute 'revoke all on function public.auth_user_credential(text) from anon';
    end if;
    if exists (select 1 from pg_roles where rolname = 'authenticated') then
      execute 'revoke all on function public.auth_user_credential(text) from authenticated';
    end if;
  end if;
end $$;
