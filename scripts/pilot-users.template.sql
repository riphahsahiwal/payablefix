-- Pilot user provisioning (TEMPLATE — the founder fills it in).
--
-- This file creates the pilot tenant and its memberships. It invents
-- NOTHING: every email, role and approval limit below is a <...>
-- placeholder the founder replaces with the real pilot users. Do not
-- run this file as-is — the placeholders will fail the lookup on
-- purpose (no row is created for an email that does not exist in
-- Supabase Auth).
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
-- (dashboard invite). This file looks their id up by email.
--
-- Usage (as the database owner, e.g. the Supabase SQL editor):
--   psql "$ADMIN_DSN" -v ON_ERROR_STOP=1 -f scripts/pilot-users.sql

BEGIN;

-- Pilot tenant (one row; replace the name with the founder's choice).
INSERT INTO public.tenants (id, name)
VALUES (gen_random_uuid(), '<pilot-tenant-name>')
ON CONFLICT DO NOTHING;

-- One membership row per pilot user. Replace each <...> placeholder
-- with the real value; delete rows for roles the pilot does not use.
-- The lookup raises if the email is not in auth.users, so a typo
-- fails the whole transaction instead of silently creating nothing.
INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
SELECT u.id, t.id, 'ap_clerk', NULL
FROM auth.users u, public.tenants t
WHERE u.email = '<pilot-clerk-email>'
  AND t.name = '<pilot-tenant-name>';

INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
SELECT u.id, t.id, 'approver', <pilot-approver-limit>
FROM auth.users u, public.tenants t
WHERE u.email = '<pilot-approver-email>'
  AND t.name = '<pilot-tenant-name>';

INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
SELECT u.id, t.id, 'admin', NULL
FROM auth.users u, public.tenants t
WHERE u.email = '<pilot-admin-email>'
  AND t.name = '<pilot-tenant-name>';

-- The MCP service user (created in the dashboard per docs/pilot-prep.md
-- step 1) gets a viewer membership in the pilot tenant, as in local
-- dev. Replace the email only if the founder chose a different one.
INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
SELECT u.id, t.id, 'viewer', NULL
FROM auth.users u, public.tenants t
WHERE u.email = 'mcp-service@ap-invoice.internal'
  AND t.name = '<pilot-tenant-name>';

COMMIT;

-- Verify (run after the transaction): one row per pilot user, no
-- demo accounts, no NULL limits on approvers.
--   SELECT u.email, m.role, m.approval_limit
--   FROM public.memberships m JOIN auth.users u ON u.id = m.user_id
--   JOIN public.tenants t ON t.id = m.tenant_id
--   WHERE t.name = '<pilot-tenant-name>';
