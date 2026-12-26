-- Protect the two-seat trial when different invitations compete for the same role.
-- Both the stub and Supabase entry points already lock the individual invite.
-- This retains the existing function signature and grants. Review branch only.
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
    -- Distinct invite rows can refer to one seat. Serialize all joins on the
    -- shared trial before checking membership, then recheck in a new query.
    select t.is_trial, t.trial_expires_at into v_tenant
      from public.tenants t where t.id = v_invite.tenant_id for no key update;
    if v_tenant is null then
      raise exception 'target tenant not found' using errcode = 'P0004';
    end if;
    if not v_tenant.is_trial then
      raise exception 'target tenant is not a trial' using errcode = 'P0005';
    end if;
    if v_tenant.trial_expires_at <= clock_timestamp() then
      raise exception 'target trial has expired' using errcode = 'P0006';
    end if;
    if v_invite.expires_at <= clock_timestamp() then
      raise exception 'invalid or expired invite code' using errcode = 'P0001';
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
-- Only the two existing redemption functions may call this helper.
