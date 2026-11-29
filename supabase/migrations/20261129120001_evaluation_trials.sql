-- Task 7 — isolated free-evaluation experience (local only).
--
-- Adds trial tenants (is_trial / trial_expires_at on tenants), the
-- invite table (evaluation_invites), the feedback table
-- (evaluation_feedback), and the privileged write paths the evaluation
-- needs (the app role cannot INSERT tenants/memberships — those tables
-- carry SELECT-only RLS policies — so provisioning goes through
-- SECURITY DEFINER functions, following the exact pattern of
-- public.set_approval_limit (migration 20261125120001) and
-- public.membership_for_user (migration 20261123120000): SECURITY
-- DEFINER, search_path pinned to public, EXECUTE revoked from PUBLIC
-- and granted only to ap_invoice_app (guarded on the role existing).
-- All policy lives in the API layer (apps/api/src/ap_invoice/api/
-- evaluation.py); the functions do the writes and re-validate the
-- invariants that must hold even if the API is bypassed.
--
-- HOSTED STATUS: NOT_HOSTED. This migration must never be applied to
-- the hosted pilot without a founder decision (it creates the
-- evaluation surface; redemption is stub-mode only — see the API).
-- Listed in validate-hosted-supabase.sh NOT_HOSTED for that reason.
--
-- Retention (design doc §2.6): deletion is hard and irreversible.
-- delete_trial_tenant purges the trial's operational rows AND its own
-- audit chain AND the tenant row itself. The audit chain is
-- append-only by trigger, so the function transiently disables that
-- one trigger for the duration of its own transaction (re-enabled
-- before it returns; any error rolls the disable back with the
-- transaction). This is a deliberate, scoped exception to append-only
-- for the defined retention operation — it is NOT a general bypass:
-- the function only runs for a verified trial tenant, only an admin
-- of a non-trial tenant can invoke it through the API, and the
-- deletion itself is recorded as a `trial_deleted` audit event in the
-- CALLER's (pilot/program) tenant by the API. revoked_tokens is never
-- deleted (not tenant-scoped; deleting a row would un-revoke a
-- logout).
--
-- Registration note: there is NO register_user function on main (the
-- founder's accounts branch defines one, but that branch is
-- unavailable). redeem_evaluation_invite therefore takes the
-- PBKDF2 password HASH computed by the API (ap_invoice.auth.
-- hash_password — the same format the stub login verifies), never a
-- plaintext password.

-- ---------------------------------------------------------------- trials
alter table public.tenants
  add column if not exists is_trial boolean not null default false,
  add column if not exists trial_expires_at timestamptz;

alter table public.tenants
  add constraint tenants_trial_requires_expiry
  check (not is_trial or trial_expires_at is not null);

-- ---------------------------------------------------------------- invites
-- Global, NOT tenant-scoped. Invites are issued to a COMPANY, not to
-- a named email: the redeemer supplies their email at redemption.
create table if not exists public.evaluation_invites (
  id uuid primary key default gen_random_uuid(),
  code_hash text not null unique,
  code_prefix text not null,
  company_name text not null,
  role text not null check (role in ('ap_clerk', 'approver', 'viewer')),
  approval_limit numeric(18,4),
  expires_at timestamptz not null,
  used_at timestamptz,
  used_by_user_id uuid references auth.users (id) on delete restrict,
  created_by text not null,
  created_at timestamptz not null default now(),
  note text
);

alter table public.evaluation_invites enable row level security;
alter table public.evaluation_invites force row level security;
-- No policies at all (deny by default): the app role can never read
-- invite rows, even though it holds the blanket SELECT grant on other
-- tables. All access is through the SECURITY DEFINER functions below.
-- The REVOKE in scripts/db-create-app-role.sql is the second control
-- (the blanket grant there would otherwise cover this table).

-- --------------------------------------------------------------- feedback
-- Tenant-scoped; RLS SELECT+INSERT for members of the trial tenant.
create table if not exists public.evaluation_feedback (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  user_id uuid references auth.users (id) on delete restrict,
  usability_rating int check (usability_rating between 1 and 5),
  usability_notes text,
  exception_workflow_notes text,
  approx_invoice_volume text,
  current_erp text,
  decision_role text,
  procurement_process text,
  willingness_to_pay text,
  created_at timestamptz not null default now()
);

alter table public.evaluation_feedback enable row level security;
alter table public.evaluation_feedback force row level security;

create policy "evaluation_feedback_tenant_read" on public.evaluation_feedback
  for select using (
    tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
  );
create policy "evaluation_feedback_tenant_insert" on public.evaluation_feedback
  for insert with check (
    tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
  );

-- Grants (guarded on the role existing): the app role needs
-- SELECT + INSERT for the feedback endpoints; the RLS policies above
-- are the second control. No UPDATE/DELETE grants (feedback is
-- immutable once sent). Without this grant the endpoints fail with
-- "permission denied for table" — RLS policies alone do not grant
-- access (found by the E2E evaluation spec, 2026-11-29: the
-- integration tests passed only because conftest's role setup grants
-- all tables after applying migrations).
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant select, insert on public.evaluation_feedback to ap_invoice_app;
  end if;
end $$;

-- ------------------------------------------------- issue_evaluation_invite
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
  p_note text
)
returns uuid
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_issuer record;
  v_invite_id uuid;
begin
  -- The issuer must be an admin of a NON-trial tenant (the program /
  -- pilot admin). Trial tenants have no admin, so a trial user can
  -- never issue invites even if the API check is bypassed.
  select m.role, t.is_trial into v_issuer
    from public.memberships m
    join public.tenants t on t.id = m.tenant_id
   where m.user_id = p_issuer_user and m.tenant_id = p_issuer_tenant;
  if v_issuer is null or v_issuer.role <> 'admin' or v_issuer.is_trial then
    raise exception 'issuer is not an admin of a non-trial tenant' using errcode = 'P0001';
  end if;
  if p_role not in ('ap_clerk', 'approver', 'viewer') then
    raise exception 'invalid trial role' using errcode = 'P0001';
  end if;
  if p_role = 'approver' and (p_limit is null or p_limit <= 0) then
    raise exception 'approver invite needs a finite approval limit' using errcode = 'P0001';
  end if;
  insert into public.evaluation_invites
    (code_hash, code_prefix, company_name, role, approval_limit,
     expires_at, created_by, note)
  values (p_code_hash, p_code_prefix, p_company, p_role, p_limit,
          p_expires_at, p_created_by, p_note)
  returning id into v_invite_id;
  return v_invite_id;
end;
$$;

revoke all on function public.issue_evaluation_invite(
  uuid, uuid, text, text, text, text, numeric, timestamptz, text, text
) from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.issue_evaluation_invite(
      uuid, uuid, text, text, text, text, numeric, timestamptz, text, text
    ) to ap_invoice_app;
  end if;
end $$;

-- ------------------------------------------------ redeem_evaluation_invite
create or replace function public.redeem_evaluation_invite(
  p_code_hash text,
  p_email text,
  p_password_hash text,
  p_contact_name text
)
returns table (
  user_id uuid,
  tenant_id uuid,
  role text,
  trial_expires_at timestamptz,
  invite_id uuid
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_invite record;
  v_user_id uuid;
  v_tenant_id uuid;
  v_trial_expires_at timestamptz;
begin
  -- Row lock serialises concurrent redeems of the same code: the
  -- second waiter re-reads used_at after the first commits and fails.
  select * into v_invite
    from public.evaluation_invites
   where code_hash = p_code_hash
     for update;
  if v_invite is null or v_invite.used_at is not null
     or v_invite.expires_at <= now() then
    raise exception 'invalid or expired invite code' using errcode = 'P0001';
  end if;
  if exists (select 1 from auth.users where email = p_email) then
    raise exception 'email already registered' using errcode = 'P0002';
  end if;
  -- The trial length is the invite's validity window, measured from
  -- REDEMPTION, not from issuance: a code issued 10 days before it
  -- is redeemed still buys the full trial (the redeem page promises
  -- "14 days from redemption"). The invite itself stays redeemable
  -- only until its own expires_at.
  v_trial_expires_at := now() + (v_invite.expires_at - v_invite.created_at);
  -- The password hash is computed by the API (ap_invoice.auth.
  -- hash_password, PBKDF2 — the format the stub login verifies).
  -- No plaintext password ever reaches this function.
  insert into auth.users (id, email, password_hash)
  values (gen_random_uuid(), p_email, p_password_hash)
  returning id into v_user_id;

  insert into public.tenants (id, name, is_synthetic, is_trial, trial_expires_at)
  values (gen_random_uuid(), v_invite.company_name, true, true, v_trial_expires_at)
  returning id into v_tenant_id;

  insert into public.memberships (user_id, tenant_id, role, approval_limit)
  values (v_user_id, v_tenant_id, v_invite.role, v_invite.approval_limit);

  insert into public.tenant_settings (tenant_id) values (v_tenant_id);

  update public.evaluation_invites
     set used_at = now(), used_by_user_id = v_user_id
   where id = v_invite.id;

  return query select v_user_id, v_tenant_id, v_invite.role,
                      v_trial_expires_at, v_invite.id;
end;
$$;

revoke all on function public.redeem_evaluation_invite(text, text, text, text)
  from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.redeem_evaluation_invite(text, text, text, text)
      to ap_invoice_app;
  end if;
end $$;

-- ------------------------------------------------------- list_trial_tenants
create or replace function public.list_trial_tenants()
returns table (
  id uuid,
  name text,
  trial_expires_at timestamptz,
  created_at timestamptz
)
language sql
security definer
set search_path = public, pg_temp
stable
as $$
  select t.id, t.name, t.trial_expires_at, t.created_at
    from public.tenants t
   where t.is_trial
   order by t.created_at;
$$;

revoke all on function public.list_trial_tenants() from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.list_trial_tenants() to ap_invoice_app;
  end if;
end $$;

-- ------------------------------------------------------- delete_trial_tenant
create or replace function public.delete_trial_tenant(p_tenant_id uuid)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_is_trial boolean;
  v_counts jsonb := '{}'::jsonb;
  v_n bigint;
  -- FK-safe order: children before parents. The subtle ones:
  -- erp_postings references invoices, so it goes BEFORE invoices;
  -- grn_lines references BOTH po_lines and goods_receipts, so it
  -- goes BEFORE both; approvals reference exceptions, which
  -- reference invoices. The tenant row itself is deleted last.
  v_tables text[] := array[
    'approvals', 'exceptions', 'match_results', 'extraction_runs',
    'invoice_lines', 'erp_postings', 'invoices', 'grn_lines',
    'po_lines', 'goods_receipts', 'purchase_orders',
    'contract_prices', 'contracts', 'vendors', 'tenant_settings',
    'evaluation_feedback', 'memberships', 'audit_events',
    'llm_calls', 'jobs'
  ];
  v_table text;
begin
  select is_trial into v_is_trial
    from public.tenants where id = p_tenant_id;
  if v_is_trial is null then
    raise exception 'unknown tenant' using errcode = 'P0003';
  end if;
  if not v_is_trial then
    raise exception 'only trial tenants can be deleted through this path'
      using errcode = 'P0004';
  end if;
  -- The trial's own audit chain is append-only by trigger, and its
  -- rows reference the tenant (ON DELETE RESTRICT), so the tenant row
  -- cannot be deleted while they exist. Disable that ONE trigger for
  -- the duration of this transaction only, then re-enable it before
  -- returning; any error rolls the disable back with the transaction.
  -- See the file header: deliberate, scoped, audited retention
  -- operation — not a general bypass.
  execute 'alter table public.audit_events disable trigger audit_events_no_update';
  begin
    foreach v_table in array v_tables loop
      execute format('delete from public.%I where tenant_id = $1', v_table)
        using p_tenant_id;
      get diagnostics v_n = row_count;
      v_counts := v_counts || jsonb_build_object(v_table, v_n);
    end loop;
  exception when others then
    execute 'alter table public.audit_events enable trigger audit_events_no_update';
    raise;
  end;
  execute 'alter table public.audit_events enable trigger audit_events_no_update';
  delete from public.tenants where id = p_tenant_id;
  return v_counts;
end;
$$;

revoke all on function public.delete_trial_tenant(uuid) from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.delete_trial_tenant(uuid) to ap_invoice_app;
  end if;
end $$;
