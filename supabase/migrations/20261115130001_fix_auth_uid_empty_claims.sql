-- Corrective migration: make the local auth stub's auth.uid() tolerate
-- an empty JWT-claims setting.
--
-- Root cause (found 2026-11-15, Phase 2): PostgreSQL's SET LOCAL
-- (used by ap_invoice.db.set_rls_context) does NOT revert to "unset"
-- after the transaction commits — a pooled connection that once carried
-- a context keeps request.jwt.claims as an EMPTY STRING for the rest
-- of the session. The stub's auth.uid() then did
--   (current_setting('request.jwt.claims', true)::jsonb ->> 'sub')::uuid
-- and ''::jsonb raises "invalid input syntax for type json", so ANY
-- RLS-gated query on such a connection failed with a 500 instead of
-- returning zero rows. As the superuser (pre-Phase 2) RLS was bypassed
-- and auth.uid() was never evaluated by a policy, so this never fired.
--
-- The fix mirrors the nullif guard the MCP test fixture's auth stub
-- already used: an empty setting becomes NULL, auth.uid() returns
-- NULL, and the policies match no rows (fail closed, no leak).
--
-- LOCAL STUB ONLY: this touches auth.uid() only where the stub exists
-- (auth.users has the stub's password_hash column). On real Supabase
-- Auth there is no password_hash column and GoTrue owns auth.uid(),
-- so the block is skipped — the whole stub migration is retired when
-- Supabase Auth lands (Phase 2, Priority 2).
do $$
begin
  if exists (
    select 1 from information_schema.columns
    where table_schema = 'auth' and table_name = 'users'
      and column_name = 'password_hash'
  ) then
    create or replace function auth.uid()
    returns uuid
    language sql stable
    as $func$
      select (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub')::uuid;
    $func$;
  end if;
end $$;
