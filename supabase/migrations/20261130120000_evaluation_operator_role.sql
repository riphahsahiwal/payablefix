-- Phase B (final integration) — T22-F1: dedicated evaluation-operator role.
--
-- Problem: `POST /evaluation/invites` (and the other program-admin
-- endpoints) require an `admin` membership in a non-trial tenant, and
-- the hosted pilot has NO Admin membership — so nobody on hosted can
-- issue an evaluation invite today (Task 22 finding T22-F1). The fix
-- must NOT add an Admin membership to the pilot tenant (permanent
-- restriction), must NOT give a trial user Admin privileges, and must
-- NOT expose the Supabase service-role key.
--
-- Fix: a new, least-privilege role value `evaluation_operator`,
-- held by a founder-controlled user in a dedicated, non-trial
-- "program" tenant (created at provisioning time by the founder —
-- this migration creates NO tenant, NO user, and NO membership).
-- The operator may ONLY do program administration:
--   - issue evaluation invites (`issue_evaluation_invite`, below)
--   - list trial tenants, delete an expired trial (retention),
--     read the cross-trial feedback dashboard (API-gated, same
--     endpoints as admin; see evaluation.py PROGRAM_ADMIN_ROLES)
-- The operator may NOT:
--   - approve or reject any invoice or exception (the approval
--     gates require role approver/admin; operator is in neither)
--   - read pilot or trial invoices (not in CLERK_ROLES; tenant
--     scoping + RLS are the second control)
--   - set approval limits (`PUT /memberships/{user_id}` is
--     admin-only), change settings, or touch the pilot tenant
--   - redeem an invite as an operator (redemption is by code and
--     creates ap_clerk/approver/viewer seats only — never admin,
--     never operator)
-- The operator's own membership approval_limit bounds the approver
-- invites they may issue, exactly as an admin's limit does (the API
-- enforces it; a NULL operator limit grants nothing). That limit
-- confers NO invoice-approval authority: the approval endpoints
-- check the ROLE, not the limit. MFA is required for the operator
-- in Supabase mode (deps.py `_mfa_required_for`), same as
-- approver/admin — strong authentication for the founder-controlled
-- identity. Every issuance writes an `evaluation_invite_issued`
-- audit event in the operator's tenant (API, same transaction).
--
-- This migration is schema-only: it widens the memberships role
-- CHECK and redefines `issue_evaluation_invite` (same signature,
-- same return type — CREATE OR REPLACE applies cleanly; the grants
-- are preserved by the replace and re-asserted below, per the
-- ...002 pattern). The ...001 definition is superseded by ...002
-- (DROP + CREATE there), so only the live ...002 body is copied
-- here, with the one-line issuer-predicate change.
--
-- HOSTED STATUS: NOT_HOSTED (same as ...001–...004 — the hosted
-- evaluation migration (D-2) is a separate founder decision, and
-- this file rides with it: hosted ledger would go 14 -> 19, not
-- 14 -> 18, if all five land together — see the Phase B evidence
-- doc; the D-2 approval text must name all five files).

alter table public.memberships drop constraint if exists memberships_role_check;
alter table public.memberships add constraint memberships_role_check
  check (role in ('admin', 'ap_clerk', 'approver', 'viewer', 'evaluation_operator'));

create or replace function public.issue_evaluation_invite(
  p_issuer_tenant uuid,
  p_issuer_user uuid,
  p_code_hash text,
  p_code_prefix text,
  p_company text,
  p_role text,
  p_limit numeric,
  p_expires_at timestamptz,
  p_created_by text,
  p_note text,
  p_tenant_id uuid default null
)
returns uuid
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_issuer record;
  v_target record;
  v_invite_id uuid;
begin
  -- The issuer must be an admin OR an evaluation operator of a
  -- NON-trial tenant (the program admin / operator). Trial tenants
  -- have neither role, so a trial user can never issue invites even
  -- if the API check is bypassed. (T22-F1, Phase B.)
  select m.role, t.is_trial into v_issuer
    from public.memberships m
    join public.tenants t on t.id = m.tenant_id
   where m.user_id = p_issuer_user and m.tenant_id = p_issuer_tenant;
  if v_issuer is null or v_issuer.role not in ('admin', 'evaluation_operator') or v_issuer.is_trial then
    raise exception 'issuer is not a program admin of a non-trial tenant' using errcode = 'P0001';
  end if;
  if p_role not in ('ap_clerk', 'approver', 'viewer') then
    raise exception 'invalid trial role' using errcode = 'P0001';
  end if;
  if p_role = 'approver' and (p_limit is null or p_limit <= 0) then
    raise exception 'approver invite needs a finite approval limit' using errcode = 'P0001';
  end if;
  if p_tenant_id is not null then
    select is_trial into v_target
      from public.tenants where id = p_tenant_id;
    if v_target is null then
      raise exception 'target tenant not found' using errcode = 'P0002';
    end if;
    if not v_target.is_trial then
      raise exception 'target tenant is not a trial' using errcode = 'P0003';
    end if;
    if exists (select 1 from public.memberships
                where tenant_id = p_tenant_id and role = p_role) then
      raise exception 'role already seated in this trial' using errcode = 'P0004';
    end if;
  end if;
  insert into public.evaluation_invites
    (code_hash, code_prefix, company_name, role, approval_limit,
     expires_at, created_by, note, tenant_id)
  values (p_code_hash, p_code_prefix, p_company, p_role, p_limit,
          p_expires_at, p_created_by, p_note, p_tenant_id)
  returning id into v_invite_id;
  return v_invite_id;
end;
$$;

revoke all on function public.issue_evaluation_invite(
  uuid, uuid, text, text, text, text, numeric, timestamptz, text, text, uuid
) from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.issue_evaluation_invite(
      uuid, uuid, text, text, text, text, numeric, timestamptz, text, text, uuid
    ) to ap_invoice_app;
  end if;
end $$;
