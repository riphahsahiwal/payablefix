-- Task 14 — free-evaluation completion (local only).
--
-- Extends the Task 7 evaluation surface (migration 20261129120001):
--   * two seats per company: evaluation_invites gains an optional
--     tenant_id — NULL means "create a new trial tenant" (first
--     seat); set means "join that existing trial tenant" (second
--     seat, sharing the FIRST redemption's trial_expires_at).
--   * retention tracking: tenants.trial_retention_until is a
--     GENERATED column = trial_expires_at + 30 days (NULL for
--     non-trials). The 30-day window is the RECOMMENDED policy,
--     adopted by founder approval 2026-11-29 ~19:58 PKT, SUBJECT to
--     legal review — the review is still owed (Task 7 D-6 / Task 14
--     §6). It is not presented as legally approved anywhere.
--   * Supabase-mode redemption: the stub redeem inserted into
--     auth.users, which only the stub owns. In Supabase mode GoTrue
--     owns auth.users, so redemption now splits into two steps —
--     the API creates the user through the GoTrue Auth Admin API,
--     then provision_trial_membership provisions the trial seat for
--     that EXISTING GoTrue user id. The shared seat-provisioning
--     logic lives in the internal helper provision_trial_seat so the
--     two entry points cannot drift apart.
--   * feedback dashboard: list_all_evaluation_feedback for the
--     program admin (all trials, with tenant + expiry + retention).
--   * list_trial_tenants now also returns trial_retention_until.
--   * delete_trial_tenant also deletes the trial's SECOND-seat
--     invite rows (their tenant_id is set); first-seat invite rows
--     (tenant_id NULL) survive, as before — the Task 7 §3.6 lesson
--     (invite rows reference the trial user, not the tenant).
--
-- HOSTED STATUS: NOT_HOSTED. Never applied to the hosted pilot
-- without a founder decision (Task 7 D-2). Listed in
-- validate-hosted-supabase.sh NOT_HOSTED for that reason.
--
-- Founder approval 2026-11-29 ~19:58 PKT closed Task 7 D-1
-- (evaluation approved as proposed: invite-only, 14-day, two users
-- per company, synthetic only, mock ERP, 30-day retention subject to
-- legal review). D-2 (hosted migration), D-3 (redemption path),
-- D-4 (merge + publish), D-5 (invite process), D-6 (retention
-- schedule), D-7 (accounts reconciliation) remain separate decisions
-- — this migration authorises none of them.

-- ---------------------------------------------------------------- invites
-- Second-seat target. ON DELETE CASCADE is the safety net for any
-- delete path that forgets the invite rows; delete_trial_tenant
-- deletes them explicitly first (see below).
alter table public.evaluation_invites
  add column if not exists tenant_id uuid
  references public.tenants (id) on delete cascade;

-- --------------------------------------------------------------- retention
-- Computed at expiry: a trial that expires on D is retained until
-- D + 30 days, then eligible for founder-triggered deletion. NULL
-- for non-trials (trial_expires_at is NULL there) and for trials
-- without an expiry (impossible — the CHECK in ...001 requires one).
-- GENERATED column, so the expression must be IMMUTABLE — plain
-- `trial_expires_at + interval '30 days'` is only STABLE (timestamptz
-- + interval goes through local time). Round-tripping through UTC
-- with a literal zone is immutable and gives the same instant.
alter table public.tenants
  add column if not exists trial_retention_until timestamptz
  generated always as (
    (trial_expires_at at time zone 'UTC' + interval '30 days') at time zone 'UTC'
  ) stored;

-- ----------------------------------------------------- provision_trial_seat
-- INTERNAL helper — not granted to any role (REVOKE only). Only
-- SECURITY DEFINER callers (redeem_evaluation_invite,
-- provision_trial_membership) can invoke it, running as the owner.
-- Both entry points hold a FOR UPDATE lock on the invite row before
-- calling, so concurrent redeems of the same code serialise.
-- Returns the seat that was created, plus whether the tenant itself
-- was created (false for a second seat joining an existing trial).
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
    select is_trial, trial_expires_at into v_tenant
      from public.tenants where id = v_invite.tenant_id;
    if v_tenant is null then
      raise exception 'target tenant not found' using errcode = 'P0004';
    end if;
    if not v_tenant.is_trial then
      raise exception 'target tenant is not a trial' using errcode = 'P0005';
    end if;
    if v_tenant.trial_expires_at <= now() then
      raise exception 'target trial has expired' using errcode = 'P0006';
    end if;
    if exists (select 1 from public.memberships
                where tenant_id = v_invite.tenant_id and role = v_invite.role) then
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
-- No GRANT: internal only (see header).

-- ------------------------------------------------- issue_evaluation_invite
-- Replaced (DROP + CREATE — the ...001 version never reached hosted):
-- adds p_tenant_id (DEFAULT NULL, so existing callers keep working).
-- When set, the invite is a SECOND-seat invite for that trial tenant:
-- the tenant must exist, be a trial, and not already seat the role.
drop function if exists public.issue_evaluation_invite(
  uuid, uuid, text, text, text, text, numeric, timestamptz, text, text
);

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

-- ------------------------------------------------ redeem_evaluation_invite
-- Replaced: same signature, extended body — delegates seat
-- provisioning to provision_trial_seat (second-seat join path) and
-- returns tenant_created so the API seeds only on first redemption.
-- DROP first: the RETURNS TABLE gains a column, which
-- CREATE OR REPLACE cannot change.
drop function if exists public.redeem_evaluation_invite(text, text, text, text);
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
  invite_id uuid,
  tenant_created boolean
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_invite record;
  v_user_id uuid;
  v_seat record;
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
  -- The password hash is computed by the API (ap_invoice.auth.
  -- hash_password, PBKDF2 — the format the stub login verifies).
  -- No plaintext password ever reaches this function.
  insert into auth.users (id, email, password_hash)
  values (gen_random_uuid(), p_email, p_password_hash)
  returning id into v_user_id;

  select * into v_seat
    from public.provision_trial_seat(v_invite.id, v_user_id, p_contact_name);

  return query select v_user_id, v_seat.tenant_id, v_seat.role,
                      v_seat.trial_expires_at, v_invite.id,
                      v_seat.tenant_created;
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

-- ------------------------------------------- provision_trial_membership
-- Supabase-mode redemption (Task 14): GoTrue owns auth.users, so the
-- API creates the user through the GoTrue Auth Admin API FIRST and
-- then calls this function with the GoTrue user id. The function
-- re-validates the invite under a row lock (a concurrent redemption
-- that won the race fails here with P0001, and the API deletes the
-- just-created GoTrue user best-effort). It never inserts into
-- auth.users and never takes a password hash.
create or replace function public.provision_trial_membership(
  p_code_hash text,
  p_email text,
  p_user_id uuid,
  p_contact_name text
)
returns table (
  user_id uuid,
  tenant_id uuid,
  role text,
  trial_expires_at timestamptz,
  invite_id uuid,
  tenant_created boolean
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_invite record;
  v_seat record;
begin
  select * into v_invite
    from public.evaluation_invites
   where code_hash = p_code_hash
     for update;
  if v_invite is null or v_invite.used_at is not null
     or v_invite.expires_at <= now() then
    raise exception 'invalid or expired invite code' using errcode = 'P0001';
  end if;
  -- The GoTrue user must already exist in auth.users (GoTrue wrote
  -- it when the API created the user). If it does not, the API and
  -- GoTrue disagree — fail instead of provisioning a seat for a
  -- user that cannot sign in.
  if not exists (select 1 from auth.users
                  where id = p_user_id and email = p_email) then
    raise exception 'auth user not found' using errcode = 'P0003';
  end if;
  if exists (select 1 from auth.users
              where email = p_email and id <> p_user_id) then
    raise exception 'email already registered' using errcode = 'P0002';
  end if;

  select * into v_seat
    from public.provision_trial_seat(v_invite.id, p_user_id, p_contact_name);

  return query select p_user_id, v_seat.tenant_id, v_seat.role,
                      v_seat.trial_expires_at, v_invite.id,
                      v_seat.tenant_created;
end;
$$;

revoke all on function public.provision_trial_membership(text, text, uuid, text)
  from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.provision_trial_membership(text, text, uuid, text)
      to ap_invoice_app;
  end if;
end $$;

-- ---------------------------------------------- check_evaluation_invite
-- Fast pre-check for the Supabase-mode redeem path: the API checks
-- the code BEFORE creating a GoTrue user, so an invalid code never
-- creates an orphan auth user. Read-only, no lock — the provision
-- function re-validates under lock, so a race still fails safely.
-- (Timing: a valid code is observably slower than an invalid one —
-- the code is 128-bit random, so enumeration is infeasible and the
-- timing difference leaks nothing usable.)
create or replace function public.check_evaluation_invite(p_code_hash text)
returns table (
  is_valid boolean,
  role text,
  tenant_id uuid
)
language sql
security definer
set search_path = public, pg_temp
stable
as $$
  select (used_at is null and expires_at > now()), role, tenant_id
    from public.evaluation_invites
   where code_hash = p_code_hash;
$$;

revoke all on function public.check_evaluation_invite(text) from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.check_evaluation_invite(text) to ap_invoice_app;
  end if;
end $$;

-- ------------------------------------------------------- list_trial_tenants
-- Replaced: also returns trial_retention_until (expiry + 30 days).
-- DROP first: the RETURNS TABLE gains a column.
drop function if exists public.list_trial_tenants();
create or replace function public.list_trial_tenants()
returns table (
  id uuid,
  name text,
  trial_expires_at timestamptz,
  trial_retention_until timestamptz,
  created_at timestamptz
)
language sql
security definer
set search_path = public, pg_temp
stable
as $$
  select t.id, t.name, t.trial_expires_at, t.trial_retention_until, t.created_at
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

-- --------------------------------------------- list_all_evaluation_feedback
-- Feedback dashboard (Task 14): the program admin reads feedback
-- across ALL trials, with the tenant name + trial expiry + retention
-- attached so the retention-driven deletion workflow can find it.
-- SECURITY DEFINER + no RLS bypass risk: the API gates this to
-- admins of non-trial tenants only; trial users keep the per-tenant
-- GET /evaluation/feedback endpoint (own tenant, RLS-enforced).
create or replace function public.list_all_evaluation_feedback()
returns table (
  id uuid,
  tenant_id uuid,
  tenant_name text,
  trial_expires_at timestamptz,
  trial_retention_until timestamptz,
  usability_rating int,
  usability_notes text,
  exception_workflow_notes text,
  approx_invoice_volume text,
  current_erp text,
  decision_role text,
  procurement_process text,
  willingness_to_pay text,
  created_at timestamptz
)
language sql
security definer
set search_path = public, pg_temp
stable
as $$
  select f.id, f.tenant_id, t.name, t.trial_expires_at,
         t.trial_retention_until,
         f.usability_rating, f.usability_notes,
         f.exception_workflow_notes, f.approx_invoice_volume,
         f.current_erp, f.decision_role, f.procurement_process,
         f.willingness_to_pay, f.created_at
    from public.evaluation_feedback f
    join public.tenants t on t.id = f.tenant_id
   order by f.created_at desc;
$$;

revoke all on function public.list_all_evaluation_feedback() from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    grant execute on function public.list_all_evaluation_feedback()
      to ap_invoice_app;
  end if;
end $$;

-- ------------------------------------------------------- delete_trial_tenant
-- Replaced: the FK-safe delete order gains 'evaluation_invites'
-- (second-seat invite rows carry tenant_id; first-seat rows have
-- tenant_id NULL and survive, per the retention policy). The
-- explicit delete also makes the ON DELETE CASCADE on
-- evaluation_invites.tenant_id a safety net rather than the mechanism.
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
  -- reference invoices. evaluation_invites references the tenant
  -- (second-seat rows only) and goes before the tenant row. The
  -- tenant row itself is deleted last.
  v_tables text[] := array[
    'approvals', 'exceptions', 'match_results', 'extraction_runs',
    'invoice_lines', 'erp_postings', 'invoices', 'grn_lines',
    'po_lines', 'goods_receipts', 'purchase_orders',
    'contract_prices', 'contracts', 'vendors', 'tenant_settings',
    'evaluation_feedback', 'evaluation_invites', 'memberships', 'audit_events',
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
  -- See the ...001 file header: deliberate, scoped, audited retention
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
