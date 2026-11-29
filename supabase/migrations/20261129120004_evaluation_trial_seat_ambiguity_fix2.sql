-- Task 14 — second fix for migration 20261129120002 (local only).
--
-- `provision_trial_seat` failed at EXECUTION with a SECOND 42702
-- (ambiguous column) on its second-seat path, after ...003 fixed
-- the first one:
--   exists (select 1 from public.memberships
--            where tenant_id = v_invite.tenant_id
--              and role = v_invite.role)
-- The function's RETURNS TABLE declares OUT parameters named BOTH
-- `tenant_id` AND `role`, and plpgsql refuses an unqualified column
-- reference that collides with an OUT parameter name. The first
-- redeem (create path) never hit this check, which is why single-seat
-- redemption passed and every second-seat redemption 400'd with the
-- generic VALIDATION_ERROR (the API maps unmapped sqlstates to it).
--
-- Fix: qualify the columns with a table alias. Same signature and
-- same return type, so CREATE OR REPLACE applies cleanly.
--
-- Lesson recorded: in a plpgsql function whose RETURNS TABLE names
-- OUT parameters, EVERY unqualified column reference whose name
-- matches an OUT parameter is a 42702 at execution time — and the
-- function still CREATES fine, so the failure only shows when the
-- affected path runs. The remaining statements in this function
-- and in redeem/provision/issue/check/list/delete were audited for
-- the same class (see the Task 14 §6.9 note); only this one
-- collided. A regression test now covers the second-seat redeem
-- path end to end (test_evaluation_task14.py).
--
-- This migration exists because ...003 is already recorded as
-- applied on the local dev/test databases — applied migrations are
-- never edited; the fix is a new migration (repo AGENTS.md).
--
-- HOSTED STATUS: NOT_HOSTED (same as ...001/...002/...003 — Task 7
-- D-2 still a separate founder decision).

create or replace function public.provision_trial_seat(
  p_invite_id uuid,
  p_user_id uuid,
  p_contact_name text
)
returns table (
  tenant_id uuid,
  role text,
  approval_limit numeric,
  trial_expires_at timestamptz,
  tenant_created boolean
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_invite record;
  v_tenant record;
  v_tenant_id uuid;
  v_trial_expires_at timestamptz;
  v_created boolean := false;
begin
  select * into v_invite
    from public.evaluation_invites where id = p_invite_id;
  if v_invite is null then
    raise exception 'unknown invite' using errcode = 'P0001';
  end if;

  if v_invite.tenant_id is not null then
    -- Second seat: join the existing trial tenant. The trial period
    -- is per COMPANY — the second seat shares the first redemption's
    -- expiry; it does not extend it, and the tenant is NOT re-seeded
    -- (the API seeds only when tenant_created is true).
    -- NOTE: the columns MUST be table-qualified here. The function's
    -- RETURNS TABLE declares OUT parameters named `tenant_id`,
    -- `role`, and `trial_expires_at`, and plpgsql raises 42702
    -- (ambiguous column) for an unqualified reference to any of
    -- those names.
    select t.is_trial, t.trial_expires_at into v_tenant
      from public.tenants t where t.id = v_invite.tenant_id;
    if v_tenant is null then
      raise exception 'target tenant not found' using errcode = 'P0004';
    end if;
    if not v_tenant.is_trial then
      raise exception 'target tenant is not a trial' using errcode = 'P0005';
    end if;
    if v_tenant.trial_expires_at <= now() then
      raise exception 'target trial has expired' using errcode = 'P0006';
    end if;
    if exists (select 1 from public.memberships m
                where m.tenant_id = v_invite.tenant_id
                  and m.role = v_invite.role) then
      raise exception 'role already seated in this trial' using errcode = 'P0007';
    end if;
    v_tenant_id := v_invite.tenant_id;
    v_trial_expires_at := v_tenant.trial_expires_at;
  else
    -- First seat: create the trial tenant. The trial length is the
    -- invite's validity window, measured from REDEMPTION (R-2).
    v_trial_expires_at := now() + (v_invite.expires_at - v_invite.created_at);
    insert into public.tenants (id, name, is_synthetic, is_trial, trial_expires_at)
    values (gen_random_uuid(), v_invite.company_name, true, true, v_trial_expires_at)
    returning id into v_tenant_id;
    insert into public.tenant_settings (tenant_id) values (v_tenant_id);
    v_created := true;
  end if;

  insert into public.memberships (user_id, tenant_id, role, approval_limit)
  values (p_user_id, v_tenant_id, v_invite.role, v_invite.approval_limit);

  update public.evaluation_invites
     set used_at = now(), used_by_user_id = p_user_id
   where id = v_invite.id;

  return query select v_tenant_id, v_invite.role, v_invite.approval_limit,
                      v_trial_expires_at, v_created;
end;
$$;

revoke all on function public.provision_trial_seat(uuid, uuid, text) from public;
-- No GRANT: internal only (see ...002 header).
