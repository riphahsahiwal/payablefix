-- Phase 6 (Final 21%) — decider-membership lookup for the ERP posting
-- re-check.
--
-- The problem: `services/erp_posting._verify_approval_still_valid`
-- validates that the *decider* of the latest approval still holds a
-- membership in the tenant, but it did so through
-- `repo.get_memberships(conn, decider_id)` — a plain SELECT on
-- `public.memberships` under the *poster's* RLS context. The
-- memberships policy (20261114130002) only ever shows a user their
-- OWN rows (`user_id = auth.uid()`), so the lookup returned nothing
-- whenever the poster was not the decider. An admin posting an
-- invoice the approver approved therefore failed with 403 and the
-- false message "The original decider no longer has a membership in
-- this tenant" — while the decider's membership was intact. In
-- effect only the original decider could ever post, which no design
-- document states and the route (approver + admin) contradicts.
--
-- The fix follows the existing SECURITY DEFINER pattern from
-- 20261115130000 (`auth_user_by_id`): a narrow function that returns
-- exactly one (user, tenant) membership's role + approval limit, and
-- nothing else. It takes the pair as arguments, so it cannot be used
-- to enumerate memberships — the caller already knows both ids from
-- the approvals row it read under its own RLS context. EXECUTE is
-- revoked from PUBLIC and granted to ap_invoice_app (the role script
-- also grants EXECUTE on all public functions, so either order
-- works).
create or replace function public.membership_for_user(p_user_id uuid, p_tenant_id uuid)
returns table (role text, approval_limit numeric)
language sql stable security definer
set search_path = public
as $$
  select m.role, m.approval_limit
  from public.memberships m
  where m.user_id = p_user_id and m.tenant_id = p_tenant_id;
$$;

revoke all on function public.membership_for_user(uuid, uuid) from public;

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    execute 'grant execute on function public.membership_for_user(uuid, uuid) to ap_invoice_app';
  end if;
end $$;
