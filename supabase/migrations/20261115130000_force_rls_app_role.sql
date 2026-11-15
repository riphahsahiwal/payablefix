-- Migration: enforce RLS for the application role + MCP service user.
--
-- Phase 2, Priority 1 — closes security-review finding A (2026-11-15):
-- the app connected as the Postgres superuser, which bypasses RLS
-- entirely, so tenant isolation rested only on app-level query scoping.
--
-- What this does:
-- 1. Inserts the MCP service user into auth.users (fixed UUID, shared
--    with apps/api/src/ap_invoice/mcp_server/store.py::MCP_SERVICE_USER_ID).
--    The MCP server has no human identity; it acts as this user, and the
--    RLS policies check that user's membership. Its password_hash is
--    deliberately unusable ("UNUSABLE-SERVICE-ACCOUNT" is not a valid
--    PBKDF2 hash, so verify_password always returns False) — it can
--    never log in through /auth/login.
-- 2. Enables FORCE ROW LEVEL SECURITY on every RLS-enabled tenant table
--    (20 tables). Plain RLS already applies to the non-superuser app
--    role, but FORCE guarantees the policies apply even if a table is
--    ever owned by the role running the app. Superusers still bypass
--    RLS even when forced (verified 2026-11-15 on the local cluster:
--    a superuser INSERT/SELECT with no RLS context succeeded on a
--    FORCE RLS table) — that is why the app must never connect as one;
--    see scripts/db-create-app-role.sql.
-- 3. Adds SECURITY DEFINER lookup functions in the public schema so the
--    app role can resolve a user without SELECT on auth.users:
--      public.auth_user_by_id(p_id)         -> (id, email)
--      public.auth_user_credential(p_email) -> (id, email, password_hash)
--    The credential function exists only where the stub column
--    password_hash exists (local dev / tests); on real Supabase Auth
--    (encrypted_password) it is skipped, and the stub login is disabled
--    by auth_provider=supabase anyway. EXECUTE is revoked from PUBLIC
--    and granted only to ap_invoice_app (when the role exists).
--
-- What this does NOT do:
-- * It does NOT create the ap_invoice_app role — run
--   scripts/db-create-app-role.sql (once, as the DB owner).
-- * It does NOT create the MCP service user's membership — the seed
--   (scripts/seed.py) adds it to the demo tenant; pilot provisioning
--   adds it to the pilot tenant (docs/pilot-prep.md).
-- * It does NOT add INSERT policies for tenants/memberships: only the
--   provisioning path (superuser / owner) creates tenants and
--   memberships. The API cannot create them — by design.
--
-- Rollback (policies stay; only the owner-level guarantee is removed):
--   ALTER TABLE public.<t> NO FORCE ROW LEVEL SECURITY;  -- all 20 tables
--   DROP FUNCTION public.auth_user_by_id(uuid);
--   DROP FUNCTION public.auth_user_credential(text);
--   DELETE FROM auth.users WHERE id = '90000000-0000-4000-8000-000000000001';
-- The app keeps working after that rollback (plain RLS still applies to
-- the app role); the rollback only removes the FORCE guarantee.

-- ---------------------------------------------------------------------------
-- 1. MCP service user (identity for the read-only product MCP server).
-- ---------------------------------------------------------------------------
-- Guarded on the stub's password_hash column (same pattern as the
-- credential function below): on hosted Supabase, auth.users has
-- encrypted_password instead, and this INSERT would fail on a missing
-- column. The guard is a no-op locally (the column exists, so the
-- insert runs exactly as before) and makes this migration runnable on
-- a hosted project, where the founder creates the service user via
-- the Supabase dashboard instead. (Edit note 2026-11-15, Phase 2 P2:
-- this file was already applied to the local dev/test DBs; the guard
-- changes nothing there — it only skips the insert where the column
-- does not exist.)
do $$
begin
  if exists (
    select 1 from information_schema.columns
    where table_schema = 'auth' and table_name = 'users'
      and column_name = 'password_hash'
  ) then
    insert into auth.users (id, email, password_hash)
    values (
      '90000000-0000-4000-8000-000000000001',
      'mcp-service@ap-invoice.internal',
      'UNUSABLE-SERVICE-ACCOUNT'
    )
    on conflict (id) do nothing;
  end if;
end $$;

-- ---------------------------------------------------------------------------
-- 2. FORCE ROW LEVEL SECURITY on every RLS-enabled tenant table.
-- ---------------------------------------------------------------------------
alter table public.tenants force row level security;
alter table public.memberships force row level security;
alter table public.vendors force row level security;
alter table public.purchase_orders force row level security;
alter table public.po_lines force row level security;
alter table public.goods_receipts force row level security;
alter table public.grn_lines force row level security;
alter table public.contracts force row level security;
alter table public.contract_prices force row level security;
alter table public.invoices force row level security;
alter table public.invoice_lines force row level security;
alter table public.extraction_runs force row level security;
alter table public.match_results force row level security;
alter table public.exceptions force row level security;
alter table public.approvals force row level security;
alter table public.erp_postings force row level security;
alter table public.audit_events force row level security;
alter table public.llm_calls force row level security;
alter table public.jobs force row level security;
alter table public.tenant_settings force row level security;

-- ---------------------------------------------------------------------------
-- 3. SECURITY DEFINER user lookups (no direct auth.users access for the
--    app role). Both run as the migration owner, so they can read
--    auth.users on local Postgres AND on hosted Supabase, where the app
--    role cannot be granted SELECT on the GoTrue-managed table.
-- ---------------------------------------------------------------------------
create or replace function public.auth_user_by_id(p_id uuid)
returns table (id uuid, email text)
language sql stable security definer
set search_path = auth, public
as $$
  select u.id, u.email from auth.users u where u.id = p_id;
$$;

revoke all on function public.auth_user_by_id(uuid) from public;

-- The credential lookup only makes sense where the local stub column
-- exists. On real Supabase Auth there is no password_hash column and
-- the stub login path is dead code, so skip creation there instead of
-- failing the migration.
do $$
begin
  if exists (
    select 1 from information_schema.columns
    where table_schema = 'auth' and table_name = 'users'
      and column_name = 'password_hash'
  ) then
    create or replace function public.auth_user_credential(p_email text)
    returns table (id uuid, email text, password_hash text)
    language sql stable security definer
    set search_path = auth, public
    as $func$
      select u.id, u.email, u.password_hash
      from auth.users u where lower(u.email) = lower(p_email);
    $func$;
    revoke all on function public.auth_user_credential(text) from public;
  end if;
end $$;

-- ---------------------------------------------------------------------------
-- 4. EXECUTE grants to the app role (when it already exists; the role
--    script grants them as well, so either order works).
-- ---------------------------------------------------------------------------
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    execute 'grant execute on function public.auth_user_by_id(uuid) to ap_invoice_app';
    if exists (
      select 1 from pg_proc
      where proname = 'auth_user_credential'
        and pronamespace = 'public'::regnamespace
    ) then
      execute 'grant execute on function public.auth_user_credential(text) to ap_invoice_app';
    end if;
  end if;
end $$;
