-- Phase 4a (FR-16) — server-side access-token revocation list.
--
-- Why: the API verifies JWTs statelessly, so a sign-out (or a stolen
-- token) left the issued access token usable until its 1 h expiry
-- with no kill switch (FR-16 option (a) in the decision register's
-- lettering; implemented here alongside the SSR HttpOnly cookies,
-- option (b) — the two are separate scoped changes and this table is
-- the (a) half). The web sign-out path (route handler + Supabase
-- signOut) inserts the token's jti here; every authenticated request
-- checks it in api/deps.py::get_current_user before loading the
-- user. A revoked token 401s as TOKEN_REVOKED on every API call,
-- whether it arrives through the web BFF proxy or directly.
--
-- Honest limits (see docs/security/SESSION_REVOCATION_LIMITS.md):
-- revocation covers THIS API only. A token presented to Supabase's
-- own Auth API is unaffected (the refresh token is revoked there by
-- Supabase signOut, global scope, in the web logout route). A token
-- stolen and replayed before the victim signs out is still usable
-- inside that window — revocation is a kill switch, not retroactive
-- theft prevention. Rows are prunable once expires_at passes; the
-- logout path deletes expired rows best-effort.
--
-- Shape: NOT tenant-scoped by design — a jti is a bearer-secret
-- identifier, not tenant data, and the check runs before any
-- membership is loaded. The policies below are role-less (the repo
-- pattern: v1 policies name no role; row visibility is the policy's
-- job, role access is the grant's job). The GRANT is guarded on the
-- role existing, so this file applies on hosted Supabase too, where
-- ap_invoice_app does not exist — there the table is inert (no role
-- can read it) until the pilot's app role is created and granted.
-- The app role may SELECT (the per-request check), INSERT (the
-- logout path), and DELETE expired rows only (pruning; the delete
-- policy below restricts DELETE to expires_at < now()). It holds no
-- UPDATE grant, and the delete policy is what stops it deleting a
-- live revocation — that policy is load-bearing, and the migration
-- test asserts it. The logout path prunes expired rows best-effort.
--
-- Idempotent: CREATE TABLE IF NOT EXISTS + policy/grant guards, so
-- re-running this file is a no-op.
create table if not exists public.revoked_tokens (
  jti text primary key,
  user_id uuid not null,
  expires_at timestamptz not null,
  revoked_at timestamptz not null default now()
);
create index if not exists revoked_tokens_expires_at_idx
  on public.revoked_tokens (expires_at);

alter table public.revoked_tokens enable row level security;
alter table public.revoked_tokens force row level security;

do $$
begin
  if not exists (
    select 1 from pg_policies
    where schemaname = 'public' and tablename = 'revoked_tokens'
      and policyname = 'revoked_tokens_app_select'
  ) then
    create policy revoked_tokens_app_select on public.revoked_tokens
      for select using (true);
  end if;
  if not exists (
    select 1 from pg_policies
    where schemaname = 'public' and tablename = 'revoked_tokens'
      and policyname = 'revoked_tokens_app_insert'
  ) then
    create policy revoked_tokens_app_insert on public.revoked_tokens
      for insert with check (true);
  end if;
  if not exists (
    select 1 from pg_policies
    where schemaname = 'public' and tablename = 'revoked_tokens'
      and policyname = 'revoked_tokens_app_prune_expired'
  ) then
    -- Pruning only: the app role may delete rows whose token has
    -- already expired, never a live revocation. The DELETE grant
    -- below is table-wide, so this policy is the only thing that
    -- stops the app role deleting a live row — it is load-bearing,
    -- and the migration test asserts it.
    create policy revoked_tokens_app_prune_expired on public.revoked_tokens
      for delete using (expires_at < now());
  end if;
end $$;

revoke all on table public.revoked_tokens from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'ap_invoice_app') then
    execute 'grant select, insert, delete on table public.revoked_tokens to ap_invoice_app';
  end if;
end $$;
