-- Phase 4a (FR-38) — privileged approval-limit update function.
--
-- Why: an admin must be able to set another member's approval limit
-- (the fail-closed limit now binds admin deciders too, so a limit
-- has to be settable through the product, not only by SQL). The
-- memberships table carries only the SELECT policy
-- ``memberships_read_own`` (own rows), so a plain UPDATE by the app
-- role touches zero rows for another user. This function is the
-- privileged write path, following the exact pattern of
-- ``public.membership_for_user`` (migration 20261123120000): SECURITY
-- DEFINER, search_path pinned to public, EXECUTE revoked from PUBLIC
-- and granted only to ap_invoice_app (guarded on the role existing,
-- so the file applies on hosted Supabase too).
--
-- The function itself validates nothing except existence (it returns
-- zero rows when the (user, tenant) pair has no membership, which
-- the API maps to 404). All policy lives in the API layer
-- (api/memberships.py): caller must be an admin of the same tenant,
-- cannot set their own limit, must hold a finite limit themselves,
-- and cannot grant a limit above their own. The audit event
-- (``approval_limit_changed``) is written by the API in the same
-- transaction as the function call.
--
-- Idempotent: CREATE OR REPLACE + guarded grants.
create or replace function public.set_approval_limit(
  p_user_id uuid, p_tenant_id uuid, p_limit numeric
)
returns table (user_id uuid, tenant_id uuid, role text, approval_limit numeric)
language sql security definer
set search_path = public
as $$
  update public.memberships m
     set approval_limit = p_limit
   where m.user_id = p_user_id and m.tenant_id = p_tenant_id
   returning m.user_id, m.tenant_id, m.role, m.approval_limit;
$$;

revoke all on function public.set_approval_limit(uuid, uuid, numeric) from public;

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    execute 'grant execute on function public.set_approval_limit(uuid, uuid, numeric) to ap_invoice_app';
  end if;
end $$;
