-- Corrective migration: fix infinite recursion in `memberships_read_own`.
--
-- v1 created the policy as:
--   user_id = auth.uid()
--   OR tenant_id IN (SELECT tenant_id FROM memberships WHERE user_id = auth.uid())
-- The second branch queries `memberships` from inside a policy ON
-- `memberships`, so evaluating the policy recurses into itself and
-- Postgres raises `InvalidObjectDefinition: infinite recursion detected
-- in policy for relation "memberships"`. Every membership read then
-- fails, which breaks tenant resolution for the whole API.
--
-- The fix drops the self-referencing branch. A user reads exactly their
-- own membership rows (`user_id = auth.uid()`); that is all the API
-- needs (repo.get_memberships always queries the current user). No other
-- membership access pattern exists in the codebase.
-- v1 is frozen, so this change lives here as a forward-only migration.

drop policy if exists "memberships_read_own" on public.memberships;

create policy "memberships_read_own" on public.memberships for select using (
  user_id = auth.uid()
);
