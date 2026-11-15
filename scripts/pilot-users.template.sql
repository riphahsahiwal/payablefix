-- Pilot user provisioning (TEMPLATE — the founder fills it in).
--
-- This file adds memberships for the pilot users in the EXISTING
-- seeded tenant "PayableFix Pilot" (id
-- 11111111-1111-4111-8111-111111111111, created by
-- scripts/seed-hosted.py). It invents NOTHING: every email, role and
-- approval limit below is a <...> placeholder the founder replaces
-- with the real pilot users. Do not run this file as-is.
--
-- CORRECTED 2026-11-15 (Phase 5): the previous version created a NEW
-- tenant with gen_random_uuid(), which would have left the pilot
-- users in an empty tenant with no data. The seeded tenant is the
-- pilot tenant. This version looks it up by name and FAILS if it is
-- missing, and FAILS if any listed email has no Supabase Auth user —
-- a typo fails the whole transaction instead of silently creating
-- nothing. Re-running it is safe (ON CONFLICT DO NOTHING).
--
-- Roles (memberships.role CHECK, DATABASE.md): ap_clerk, approver,
-- admin, viewer.
--   ap_clerk  — upload / correct invoices (no approval authority).
--   approver  — decide exceptions; approval_limit is the maximum
--               amount (numeric, e.g. 500000.00) they may approve.
--               NULL means they may not approve anything.
--   admin     — settings + unlimited approval (the limit column is
--               ignored for admin; leave it NULL).
--   viewer    — read-only.
-- The pilot is synthetic data only (docs/pilot-prep.md). The seed
-- demo accounts (demo1234) must be DELETED from the hosted DB and
-- must never be recreated here.
--
-- Prerequirement: each user already exists in Supabase Auth
-- (dashboard invite: Authentication > Users > Add user, email +
-- password, auto-confirm). This file looks their id up by email.
--
-- Usage (in the Supabase dashboard SQL editor, or as the database
-- owner):
--   psql "$ADMIN_DSN" -v ON_ERROR_STOP=1 -f scripts/pilot-users.sql
-- where pilot-users.sql is your filled-in copy of this template.
-- Run it against the HOSTED database, never local dev.

DO $$
DECLARE
  pilot_tenant_id uuid;
  clerk_id uuid;
  approver_id uuid;
  admin_id uuid;
BEGIN
  -- The seeded pilot tenant. Fail loudly if the seed was never applied.
  SELECT id INTO pilot_tenant_id
  FROM public.tenants WHERE name = 'PayableFix Pilot';
  IF pilot_tenant_id IS NULL THEN
    RAISE EXCEPTION 'pilot tenant "PayableFix Pilot" not found — apply the hosted seed first (scripts/seed-hosted.py)';
  END IF;

  -- Clerk: upload / correct, no approval authority.
  SELECT id INTO clerk_id FROM auth.users WHERE email = '<pilot-clerk-email>';
  IF clerk_id IS NULL THEN
    RAISE EXCEPTION 'no Supabase Auth user with email <pilot-clerk-email> — create the user in the dashboard first (Authentication > Users > Add user)';
  END IF;
  INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
  VALUES (clerk_id, pilot_tenant_id, 'ap_clerk', NULL)
  ON CONFLICT (user_id, tenant_id) DO NOTHING;

  -- Approver: decide exceptions up to the limit (PKR).
  SELECT id INTO approver_id FROM auth.users WHERE email = '<pilot-approver-email>';
  IF approver_id IS NULL THEN
    RAISE EXCEPTION 'no Supabase Auth user with email <pilot-approver-email> — create the user in the dashboard first (Authentication > Users > Add user)';
  END IF;
  INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
  VALUES (approver_id, pilot_tenant_id, 'approver', <pilot-approver-limit>)
  ON CONFLICT (user_id, tenant_id) DO NOTHING;

  -- Admin: settings + unlimited approval (limit ignored, leave NULL).
  SELECT id INTO admin_id FROM auth.users WHERE email = '<pilot-admin-email>';
  IF admin_id IS NULL THEN
    RAISE EXCEPTION 'no Supabase Auth user with email <pilot-admin-email> — create the user in the dashboard first (Authentication > Users > Add user)';
  END IF;
  INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
  VALUES (admin_id, pilot_tenant_id, 'admin', NULL)
  ON CONFLICT (user_id, tenant_id) DO NOTHING;

  -- Optional: the MCP service user (mcp-service@ap-invoice.internal)
  -- does NOT exist on hosted and the pilot does not need it. Only add
  -- this block if the founder creates that Auth user first.
  -- SELECT id INTO mcp_id FROM auth.users WHERE email = 'mcp-service@ap-invoice.internal';
  -- IF mcp_id IS NULL THEN
  --   RAISE EXCEPTION 'no Supabase Auth user mcp-service@ap-invoice.internal — create it first or delete this block';
  -- END IF;
  -- INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
  -- VALUES (mcp_id, pilot_tenant_id, 'viewer', NULL)
  -- ON CONFLICT (user_id, tenant_id) DO NOTHING;
END $$;

-- Verify (run after the block): one row per pilot user, no demo
-- accounts, no NULL limit on the approver.
--   SELECT u.email, m.role, m.approval_limit
--   FROM public.memberships m JOIN auth.users u ON u.id = m.user_id
--   JOIN public.tenants t ON t.id = m.tenant_id
--   WHERE t.name = 'PayableFix Pilot';
