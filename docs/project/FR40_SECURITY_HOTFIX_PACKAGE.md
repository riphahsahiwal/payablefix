# FR-40 Security Hotfix Package — `auth_user_by_id` anonymous EXECUTE

**Workstream:** FR-40 (P0, first priority), PayableFix security-first final
completion. **Branch:** `work/fr40-hotfix` (from canonical candidate
`60e6e4e`, tree `d5db9edd…`). **Status:** FINAL — all local verification
complete; **FR-40 APPLIED HOSTED 2026-11-24 ~06:32–06:36 PKT** (Path H
executed — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`). No hosted action
occurred in this workstream (read-only queries only — §12).
**Wave 4 (FINALDOCS, 2026-11-24):** this file is updated in place on
`work/fr40-finaldocs` (from `work/fr40-runbook` @ `d30157b`) with the
final hotfix candidate SHA/tree, the Wave 3 battery results, and the
Phase 16 rollback verification — see the Wave 4 addendum at the end.
FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT (§11);
Path H executed ~06:32–06:36 PKT and verified ~06:36–06:38 PKT — see
`FR40_POSTHOTFIX_MILESTONE_RECORD.md`.

## 1. Finding and evidence

### 1.1 The finding (HIGH confidence)

`public.auth_user_by_id(p_id uuid)` — a `SECURITY DEFINER` function
owned by `postgres` that returns `(id, email)` from `auth.users` for an
exact UUID — carries direct `EXECUTE` grants for Supabase's `anon` and
`authenticated` roles on the hosted pilot, in addition to the intended
`ap_invoice_app` and `service_role`.

| Item | Verified value | Evidence |
|---|---|---|
| Exact signature | `public.auth_user_by_id(p_id uuid)` RETURNS `TABLE(id uuid, email text)`, `LANGUAGE sql`, `STABLE` | Fresh hosted metadata query 2026-11-23 (log `02-hosted-metadata.log`, query 01) + repo migration `20261115130000_force_rls_app_role.sql:111-117` |
| Schema | `public` | Same sources |
| Exposed through the Data API | `public` is the schema PostgREST exposes by default on Supabase; the hosted web app ships `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_ANON_KEY` in its client bundle (`apps/web/lib/supabase.ts`), so any visitor can obtain the project URL and anon key and call PostgREST RPC directly. The web app itself makes no PostgREST calls (verified: zero `.from(`/`.rpc(` hits in `apps/web/src`, `lib`, `app`). The final live RPC call was NOT executed in this workstream (no authorization for a live-function invocation through unauthenticated endpoints); exploitability is therefore NOT claimed as demonstrated. | `supabase.ts` (code), hosted metadata (grant + SECURITY DEFINER + public schema), Supabase platform default |
| SECURITY DEFINER / INVOKER | `SECURITY DEFINER` (`prosecdef=true`); runs as owner `postgres` (`rolbypassrls=true`) and therefore bypasses RLS | Hosted query 01 + query 05 |
| Current owner | `postgres` | Hosted query 01 |
| search_path behaviour | Pinned at creation: `proconfig = {search_path=auth, public}`; body is fully qualified (`auth.users`). No attacker-controlled schema can shadow an unqualified name in this function. | Hosted query 01 (`pg_get_functiondef`) |
| All direct EXECUTE grants | `postgres`, `anon`, `authenticated`, `service_role`, `ap_invoice_app` (each `X`, not grantable) | Hosted query 02 (`aclexplode(proacl)`) |
| EXECUTE via PUBLIC | None — 0 PUBLIC EXECUTE grants. The 20261115130000 `REVOKE ALL ... FROM PUBLIC` worked; the exposure is the per-role grants, which a PUBLIC revoke does not remove (same mechanism as Gate B G-B1). | Hosted query 03 |
| Effective privileges via role membership | None beyond the direct grants. `anon`/`authenticated` inherit nothing: `pg_auth_members` shows only `authenticator`, `postgres` and `supabase_realtime_admin` as MEMBERS of `anon`/`authenticated` (i.e. those roles can SET ROLE to them), and no row makes `anon` or `authenticated` a member of another role. `ap_invoice_app` has no membership rows at all. | Hosted query 04 |
| Data returned | Exactly one row `(id, email)` for the supplied UUID, or zero rows for an unknown/NULL id. No listing, no wildcard, no other columns. The function cannot dump `auth.users`. | `pg_get_function_result` + body (`WHERE u.id = p_id` on the primary key) + local tests |
| Legitimate callers | Exactly one production caller: `apps/api/src/ap_invoice/api/deps.py:71` (`_load_user`), and only on the stub-provider path (when the verified token carries no email). With `auth_provider=supabase` — the hosted Render setting (`render.yaml:30-31`) — the email comes from the verified token and the function is never called. Test-only caller: `apps/api/tests/integration/test_rls_app_role.py:98`. No other caller in `apps/api/src`, no caller in the web app, no caller in the MCP server. | Repo grep + `render.yaml` + `config.py:95` default `stub` |
| Anonymous reachability | Grant + SECURITY DEFINER + public schema + published anon key are all verified (see above). The end-to-end anonymous RPC call was NOT executed here. Gate B's earlier probe (`preflight-final-logs/gate-b/07-postgrest-anon-probe.log`) ABORTED (its `SUPABASE_URL` pointed at a local `127.0.0.1:54321`, not the hosted project), so no live anonymous invocation has been demonstrated by any workstream. | Gate B log 07 (prior evidence, not re-run) |
| Email / identity enumeration | The function takes a UUID, not an email — there is no email→id lookup and no bulk enumeration (UUID guessing is infeasible: 122 bits of entropy; at most one row per call). What it IS: a known-ID → email oracle. Any UUID an attacker already knows discloses that user's email: the MCP service-user UUID `90000000-0000-4000-8000-000000000001` is published in the repo migration, and any user's UUID is visible in their own JWT `sub` claim and in audit data. A signed-in pilot user could resolve the other pilot user's email from their UUID. | Function signature + repo migration + JWT semantics |
| Clients / flows depending on the grants | `ap_invoice_app` needs EXECUTE (stub/dev/test path; hosted app never calls it — see above). `anon` and `authenticated` have no legitimate need: no app code, no RLS policy, no Supabase Auth flow calls this function as those roles. `service_role` does not need it either, but it is retained (see §2). | Repo grep + `render.yaml` + Gate B precedent |

### 1.2 How the grants got there (root cause)

`20261115130000_force_rls_app_role.sql` did `REVOKE ALL ON FUNCTION
public.auth_user_by_id(uuid) FROM PUBLIC` and then granted EXECUTE to
`ap_invoice_app`. On hosted Supabase, creating a function in `public`
also applies the platform's default privileges for that schema, which
grant EXECUTE to `anon`, `authenticated` and `service_role`
(verified fresh: `pg_default_acl` holds two rows for schema `public`,
`defaclobjtype='f'` — one for `defaclrole=postgres`, one for
`defaclrole=supabase_admin` — both
`{postgres=X,anon=X,authenticated=X,service_role=X}`).
A PUBLIC revoke removes only the PUBLIC entry, never the per-role
entries. Locally the roles do not exist, so the local proacl
(`{postgres, ap_invoice_app}`) never showed the problem — that is why
the exposure survived from 2026-11-15 until Gate B found the same
mechanism on `membership_for_user` (G-B1) and reported this one (G-B2).

### 1.3 Severity

**HIGH** (security-review skill: HIGH confidence — vulnerable pattern
+ attacker-controlled input confirmed at the grant level; the grant,
the SECURITY DEFINER execution context, the public schema and the
published anon key are all verified). The impact is bounded: identity
disclosure for known UUIDs only (one email per call, no dump, no
password data — `auth_user_credential`, which returns password
hashes, does NOT exist hosted; verified count 0). Exploitability of
the full anonymous RPC path is NOT claimed as demonstrated (no live
invocation was executed).

## 2. Scope of the correction

Exactly one function, exactly two roles:

* `REVOKE ALL ON FUNCTION public.auth_user_by_id(uuid) FROM anon`
  (guarded: only if the role exists — keeps the migration runnable on
  plain local Postgres).
* `REVOKE ALL ON FUNCTION public.auth_user_by_id(uuid) FROM authenticated`
  (same guard).

Deliberately NOT changed:

* `service_role` keeps EXECUTE — it bypasses RLS by design, its key is
  never shipped to a browser, and the function gives it nothing it
  cannot already read (same reasoning as Gate B's 20261123120001,
  which the preflight coordinator accepted). A leaked service-role key
  already grants equivalent-or-greater access; revoking the function
  grant would not reduce that blast radius and could break
  server-side flows that legitimately run as service_role.
* No `REVOKE ... FROM PUBLIC` — the PUBLIC grant is already 0
  (verified fresh hosted + locally); re-issuing it is a no-op.
* No `SECURITY DEFINER` / search_path / ownership change — the
  function is correctly configured (`search_path=auth, public`
  pinned, fully-qualified body, STABLE, owner postgres). The defect
  is the grant list only.
* No schema move — moving the function out of `public` would break
  the stub-provider lookup path (`deps.py` calls it by qualified
  name) and is unnecessary once the grants are revoked.
* No `ALTER DEFAULT PRIVILEGES` — the repo deliberately leaves
  default privileges alone (`scripts/db-create-app-role.sql:92`:
  "ALTER DEFAULT PRIVILEGES is intentionally left out so a migration
  never silently widens access"). Changing the platform defaults for
  `postgres` would not cover functions created as `supabase_admin`
  anyway, and it is a global, hard-to-audit change. The durable
  control is per-function revocation in each migration + the
  regression tests in this package (and the recommended standing
  validator check, §7).
* No other function is touched. In particular `auth_user_credential`
  is NOT in this migration: it does not exist hosted (verified count
  0 — its creation is guarded on the stub-only `password_hash`
  column) and locally it carries only `{postgres, ap_invoice_app}`.
  See the audit doc for the latent-risk note.

## 3. Exact SQL migration

**File:** `supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql`
(next in sequence after `20261123120001_membership_lookup_revoke_anon.sql`;
confirmed against `supabase/migrations/` — 9 files, latest
`20261123120001`.)

**SHA-256:** `f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481`
(54 lines). Verified with `sha256sum` on the branch.

```sql
-- FR-40 — revoke the Supabase platform roles from
-- public.auth_user_by_id (G-B2, HIGH).
--
-- Why: on hosted Supabase, a new function in public also carries
-- EXECUTE for anon / authenticated / service_role (platform default
-- privileges), and 20261115130000's `REVOKE ALL ... FROM PUBLIC`
-- removes only the PUBLIC grant — per-role grants survive it. The
-- hosted proacl of auth_user_by_id is {postgres, anon, authenticated,
-- service_role, ap_invoice_app} (verified fresh 2026-11-23 via the
-- Supabase Management API, read-only metadata), while locally it is
-- {postgres, ap_invoice_app}. With anon holding EXECUTE, any
-- unauthenticated caller holding the published anon key could invoke
-- auth_user_by_id through PostgREST RPC with an arbitrary UUID and
-- read that user's email, bypassing RLS via SECURITY DEFINER. The
-- function takes exact UUIDs only, so this is a known-ID -> email
-- oracle, not a dump — but email addresses are identity data and the
-- exposure is unauthenticated. (The end-to-end anonymous RPC call
-- was NOT executed in this workstream — no authorization exists for
-- a live-function invocation through unauthenticated endpoints — so
-- exploitability is not claimed as demonstrated; the grant itself is
-- the verified HIGH-confidence finding.)
--
-- This migration revokes EXECUTE from anon and authenticated where
-- those roles exist (hosted Supabase). The guards keep it runnable
-- on plain local Postgres, where the roles do not exist.
-- service_role is deliberately NOT revoked: it bypasses RLS by design
-- and its key is never shipped to a browser, so the function gives it
-- nothing it cannot already read. ap_invoice_app keeps EXECUTE (the
-- only intended caller, on the stub-provider path only —
-- api/deps.py::_load_user; with auth_provider=supabase the hosted
-- app never calls this function at all); the owner keeps it.
--
-- 20261115130000 itself is NOT edited: it is already applied to the
-- local dev/test DBs and to the hosted pilot (repo rule: add a new
-- migration, do not edit an applied one). This file applies cleanly
-- after 20261123120001, on any DB, and is idempotent (revoking a
-- grant that is not held is a no-op). No SECURITY DEFINER, search_path
-- or ownership change: the function is correctly configured
-- (search_path=auth, public pinned, fully-qualified body, STABLE);
-- the defect is the grant list only. No default-privileges change:
-- the repo deliberately leaves ALTER DEFAULT PRIVILEGES out
-- (scripts/db-create-app-role.sql), and altering postgres's defaults
-- would not cover functions created as supabase_admin; the durable
-- control is per-function revocation plus the regression tests in
-- tests/integration/test_fr40_auth_user_by_id.py.
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    execute 'revoke all on function public.auth_user_by_id(uuid) from anon';
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    execute 'revoke all on function public.auth_user_by_id(uuid) from authenticated';
  end if;
end $$;
```

### 3.1 File content

The SQL above is the complete file, verbatim (54 lines).

### 3.2 Registration (all four lists — Gate B lesson)

* `scripts/db-migrate.sh:23`
* `scripts/migrate-ci.py:36`
* `scripts/validate-hosted-supabase.sh:73`
* `apps/api/tests/integration/conftest.py:122` (apply list) and
  `:143` (`schema_migrations` recording list)

Drift guard verified: the validator's list and `db-migrate.sh`'s list
are identical (`diff` exit 0). `git diff --stat`: 4 files, +5 lines;
new files: the migration + the test suite (360 lines).

## 4. Expected privilege changes

| Grantee | Before (hosted, verified) | After (expected) |
|---|---|---|
| `postgres` (owner) | EXECUTE | EXECUTE (unchanged) |
| `ap_invoice_app` | EXECUTE | EXECUTE (unchanged) |
| `service_role` | EXECUTE | EXECUTE (unchanged, by design — §2) |
| `anon` | EXECUTE | — (revoked) |
| `authenticated` | EXECUTE | — (revoked) |
| PUBLIC | — (none) | — (none) |

Final effective ACL (expected):
`{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}`.
Verified by querying `proacl` after applying — never by trusting the
REVOKE text alone (Gate B pattern).

## 5. Dependency analysis

* **Hosted app (Render, `AUTH_PROVIDER=supabase`):** never calls the
  function (email comes from the verified token). Revoking
  anon/authenticated EXECUTE cannot break hosted authentication,
  login, logout, token refresh, or membership lookups — none of those
  paths touches the function as those roles. (Logout / token refresh
  have no server endpoint in this codebase at all: they are
  supabase-js client operations in the browser; verified by grep —
  zero `logout`/`refresh` identifiers in `apps/api/src`.)
* **Local / stub path (dev, E2E, tests):** `_load_user` calls the
  function as `ap_invoice_app`, whose grant is preserved. Verified by
  the test suite (§6): stub login + `/auth/me` + membership
  resolution all pass after the migration.
* **MCP server:** never calls the function (grep: zero hits in
  `apps/api/src/ap_invoice/mcp_server/`).
* **Supabase Auth:** does not call this function. The function is
  app-defined; GoTrue has no dependency on it. (Auth's own
  `auth.uid()` is a separate, Supabase-native function on hosted.)
* **RLS policies:** no policy calls `auth_user_by_id` (grep: zero
  hits in RLS policy definitions).
* **Other migrations:** additive only; the file never edits an
  applied migration. `20261115130000` is untouched.

## 6. Tests

**File:** `apps/api/tests/integration/test_fr40_auth_user_by_id.py`
(360 lines, 10 tests).

TDD red-green record (full logs in `~/workspace/fr40-final-logs/fr40/`):

* RED (`04-fr40-tests-red.log`): **2 failed, 8 passed in 199.49s,
  exit 1** — the two migration-dependent tests failed with
  `FileNotFoundError` for the not-yet-created migration file (the
  missing feature); the other 8 passed, pinning pre-fix local state.
* GREEN (`07-fr40-tests-green.log`): **10 passed, 0 failed in
  28.40s, exit 0** (4 warnings: pre-existing
  `InsecureKeyLengthWarning`, 25-byte dev JWT secret — P6-known,
  unrelated).
* RED→GREEN proacl demo (`06-revoke-red-green.log`, scratch DB,
  Gate B log-08 pattern): RED proacl
  `{postgres, ap_invoice_app, anon, authenticated, service_role}`
  + live anon call returning the synthetic MCP service user's email
  → GREEN proacl `{postgres, ap_invoice_app, service_role}` + live
  anon/authenticated calls refused (`permission denied for function
  auth_user_by_id`).
* Hosted-state standalone check (`06b-hosted-state-demo.log`):
  scratch DB built from exactly the 6 hosted migrations (plus the
  auth stub as the local stand-in for GoTrue's natively-present auth
  schema): `auth_user_by_id` present (count 1),
  `membership_for_user` absent (count 0); simulated 5-grantee proacl
  → fix applied OK → `{postgres, ap_invoice_app, service_role}` +
  anon refused. The fix does NOT depend on `20261123120000/01`.

What the suite proves:

* catalog entry is narrow (owner postgres, SECURITY DEFINER, STABLE,
  `search_path=auth, public` pinned, returns `TABLE(id uuid, email text)`);
* proacl is exactly `{postgres, ap_invoice_app}` locally (and
  `{postgres, ap_invoice_app, service_role}` in the simulated-hosted
  state);
* a role without EXECUTE is refused live (`permission denied for
  function auth_user_by_id`);
* simulated hosted grants are revoked by the migration (RED proacl
  with anon/authenticated + live anon call succeeding → GREEN proacl
  + live anon/authenticated calls refused);
* the migration is idempotent (re-apply twice, ACL unchanged);
* the app-role lookup still works (known user, cross-user by id);
* unknown/NULL ids return zero rows; malformed/injection-shaped
  arguments are rejected at UUID binding;
* the function returns at most one row per call and cannot list users;
* stub login still works and `/auth/me` still resolves the user +
  memberships; a token for a nonexistent user still 401s;
* no-token requests still 401.

Regression suites re-run after the fix:

* Focused batch (`08-regression-focused.log`): **81 passed, 0 failed
  in 189.71s** — `test_rls_app_role.py`,
  `test_gateb_membership_lookup.py`, `test_rls.py`,
  `test_security.py`, `test_session_security.py`,
  `test_p6_security.py`, `test_auth_supabase.py`,
  `test_login_timing_n06.py`, `test_p6_security.py` (unit),
  `test_supabase_auth.py` (unit). RLS + cross-tenant isolation +
  login/session/auth all green.
* Full API suite (`09-full-api-suite.log`): **510 passed, 3 skipped,
  0 failed in 1423.09s (23:43)** — baseline on `60e6e4e` was 501
  passed / 2 skipped (Gate G2); delta is exactly this workstream's
  10 new tests (+9 passed, +1 skipped — see the skip note below).
  The 3 skips are pre-existing/environmental, confirmed by a
  targeted re-run with `-rs` (`09b-skip-check.log`, 35 passed /
  3 skipped): `test_extraction_ocr.py:438` paddleocr not installed,
  `test_extraction_ocr.py:503` tesseract binary not installed
  (`which tesseract` confirms absent — wiped by the VM replacements
  during this task), `test_storage_supabase.py:240` live
  hosted-bucket test (always skipped in the normal suite). None is
  related to this change.
* E2E auth specs (`11-e2e-auth.log` + `11b-e2e-auth-rerun.log`):
  first run **11 passed / 6 failed in 8.9m**; clean re-run of the
  same three files, identical code + DB state, **17 passed /
  0 failed in 7.8m**. The first run's failures were transient under
  VM load, not a regression: 4 were `Target page, context or
  browser has been closed` (the Chromium process died mid-test)
  and 2 were 10s Playwright timeouts on a heavily loaded VM (tests
  taking 25–44s each); the re-run passed all 6, including
  `login.spec.ts:4` (clerk sign-in → dashboard) and both
  `session-expiry` redirect tests. No API 500, permission-denied or
  traceback appears in the first run's server log. The E2E setup
  also verified the `db-migrate.sh` registration live: the dev DB
  run applied `20261123120002` (`ap_invoice_dev: applying
  20261123120002_auth_user_by_id_revoke_anon.sql`).
* Lint/type checks: `ruff check` clean on the new test file +
  `migrate-ci.py` and repo-wide (`src` + `tests`); `ruff format`
  clean; `mypy` **no issues in 42 source files**.

## 7. Risk of applying

* **Low.** The change removes EXECUTE from two roles that have no
  legitimate use of the function. The only production caller
  (`ap_invoice_app`, stub path only) keeps its grant; the hosted app
  never calls the function at all. The migration is additive,
  idempotent, guarded for plain Postgres, and applies cleanly after
  `20261123120001` on any DB. Worst credible failure: a future or
  undocumented caller that invokes the function as `anon` or
  `authenticated` would start getting `permission denied` — no such
  caller exists in the repo, in RLS policies, or in Supabase Auth
  (verified by grep + hosted metadata).
* **Application procedure (proposal — NOT executed):** apply via the
  hosted migration channel once FR-39 is decided (SQL Editor,
  Option A — the channel Gate B verified as working as written), then
  verify `proacl` via the Management API read-only query, then run
  the hosted smoke (login + `/auth/me` + one ERP post dry-run path).
  The old backend stays compatible (it never calls the function
  hosted); the new backend requires no code change for this fix.
* **Recommended follow-up (not in this migration):** add a standing
  check to `scripts/validate-hosted-supabase.sh` (§7) asserting no
  `public`-schema function carries EXECUTE for `anon` /
  `authenticated` — the durable guard against recurrence, since
  platform default privileges will re-grant them to every future
  public function unless each migration revokes them.

## 8. Risk of delaying

* The oracle stays live: anyone with the published anon key (in the
  hosted site's JS bundle) can resolve the email of any UUID they
  know, without signing in — including the MCP service user's email
  (its UUID is in the public repo) and the other pilot user's email
  (if their UUID is learned from a token, URL or audit record). The
  blast radius is bounded (one email per call, no password data, no
  dump), but it is an unauthenticated identity-disclosure oracle on a
  production pilot holding real founder credentials, and it is the
  same mechanism class as G-B1, which was already judged HIGH and
  fixed. Every day of delay is a day the grant is known and open.
* No compensating control exists: RLS does not apply (SECURITY
  DEFINER runs as owner), the API never sees the call (direct
  PostgREST RPC), and there is no audit row for a function call.

## 9. Hosted application procedure (proposal)

1. Founder authorizes FR-41 (a) hosted application (one-line reply —
   see §11) AND the FR-39 (Path H scope) migration channel decision. **Both GIVEN 2026-11-24 ~06:29 PKT (exact wordings in §11).**
2. Apply `20261123120002_auth_user_by_id_revoke_anon.sql` through the
   decided channel (SQL Editor, Option A, as specified in
   `docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md`).
3. Verify (read-only, Management API): `proacl` of
   `auth_user_by_id` equals
   `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}`;
   `schema_migrations` records the new file.
4. Hosted smoke: Supabase login as a pilot user → `/auth/me` 200 →
   one read-only API call; confirm no `permission denied` in the
   Render log and no new 500s.
5. Record the post-migration proacl in the FR-40 package (this file)
   and close G-B2 in the gap register.

## 10. Backout and recovery plan

* **Backout SQL** (re-grants exactly the revoked grants; run as the
  DB owner through the same channel):
  ```sql
  GRANT EXECUTE ON FUNCTION public.auth_user_by_id(uuid) TO anon, authenticated;
  ```
  This restores the pre-fix ACL byte-for-byte (verified against the
  recorded pre-fix proacl in §1.1). No data migration, no code
  change, no redeploy is involved — the backout is a single
  statement, reversible in seconds.
* **When to back out:** re-granting EXECUTE to `anon`/`authenticated` RESTORES the vulnerability (G-B2). It is NOT a routine or automatic rollback. It is permitted ONLY on separate explicit founder authorization as an emergency measure, when a legitimate caller is proven failing with `permission denied for function auth_user_by_id` after the migration (none is known; see §5). Without that separate authorization, there is NO rollback for Path H: no code ships, so there is nothing to roll back to. The old backend does not need the grants, so backout is not needed for a code rollback.
* **Recovery if the migration itself fails mid-apply:** the file is
  two guarded `REVOKE` statements inside `DO` blocks; a failure
  leaves the ACL in its prior state (revokes are atomic per
  statement). Re-run the file — it is idempotent.
* **No backup/restore is required for this change** (no data is
  modified; only a function ACL). The standing hosted backup gate
  (FR-01) is unaffected by this migration either way.

## 11. Exact founder authorization required

1. **FR-41 (a) hosted application — GIVEN 2026-11-24 ~06:29 PKT:**
   `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check`
2. **FR-39 (Path H scope) — GIVEN 2026-11-24 ~06:29 PKT:**
   `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check`
   (SQL Editor Option A, as Gate B verified.) The two approvals are separate decisions; neither bundles FR-02/FR-03.
3. NOT required for this fix: no merge, no deploy, no Netlify
   publish, no spending, no hold lift, no production data change.

## 12. Confirmation: no hosted action occurred

* No hosted SQL was executed in this workstream other than the
  authorized READ-ONLY metadata queries listed in §1.1 (Management
  API `POST /database/query`, `SELECT` on catalog views only).
* No hosted function was invoked through any unauthenticated (or
  authenticated) endpoint. No PostgREST call was made.
* No hosted migration was applied, no hosted backup/restore was run,
  no hosted deployment or publish was triggered, no production data
  was read or changed, no real user email address was extracted or
  displayed (all test emails are synthetic `*@demo.test` fixtures;
  the MCP service address shown in test output is the synthetic
  `mcp-service@ap-invoice.internal` fixture from the repo seed).
* Nothing was merged to `main` and no PR was opened. The branch
  `work/fr40-hotfix` was pushed branch-only with `[skip netlify]`.
* Scope note (2026-11-24): this section confirms only what THIS workstream
  did. The hosted application itself happened after this package, under
  FR-41 (a) + FR-39 (Path H scope) — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.

## Appendix A — Standalone $0 security hotfix: independently deployable?

**Verdict: YES — as a targeted security hotfix, independently
deployable and verifiable, with zero authentication disruption by
the evidence below. It is NOT a substitute for the broader release
(G-B1 is a LATENT defect, not a live hosted exposure — `membership_for_user` does not exist hosted yet; it becomes live only if `20261123120000` is applied without `20261123120001`, and Path R closes it by applying them in order; the
FR-02/FR-03 release HOLD is unaffected).**

Dependency evidence:

1. **No code change.** The fix is one additive SQL migration (two
   guarded `REVOKE` statements). No backend, frontend, workflow or
   config change is needed. The old backend (`804e36f`) and the new
   candidate (`60e6e4e`) both work identically with or without it,
   because neither calls the function as `anon`/`authenticated`.
2. **No dependency on the unapplied migrations.** The file touches
   only `public.auth_user_by_id(uuid)`, which exists hosted (created
   2026-11-15 by `20261115130000`, recorded in hosted
   `schema_migrations`). It does NOT depend on `20261123120000` /
   `20261123120001` (neither is applied hosted; the fix applies
   cleanly on the current hosted 6-migration state — verified
   locally on a scratch DB built from exactly the 6 hosted
   migrations, log `06b-hosted-state-demo.log`).
3. **No new service, no spending.** $0: one SQL file through the
   already-available hosted migration channel; verification uses
   the existing read-only Management API route.
4. **Verifiable in minutes, without a deploy:** (a) pre-check
   proacl shows the 5-grantee set (already recorded); (b) apply the
   file; (c) post-check proacl shows
   `{postgres, ap_invoice_app, service_role}`; (d) hosted smoke —
   Supabase login as a pilot user, `/auth/me` 200, one read-only API
   call. Any deviation is visible immediately, before any user
   impact.
5. **Zero authentication disruption — by construction, not by
   hope:** the hosted app (`AUTH_PROVIDER=supabase`,
   `render.yaml:30-31`) never calls this function — the email comes
   from the verified token (`deps.py:117-118`). Login is Supabase
   Auth; logout/token-refresh are supabase-js client operations;
   membership lookups run as `ap_invoice_app` through RLS and
   `membership_for_user`, none of which this migration touches.
   The only production caller (`ap_invoice_app`, stub path) keeps
   its grant, proven by the local test suite (§6).
6. **Backout is one statement** (§10) and the change touches no
   data, so a standalone hotfix carries no rollback-data risk.

What gated it (procedural, not technical — now satisfied): FR-40 hosted
application (founder one-line approval, §11.1) and the FR-39
migration channel decision (§11.2). Both were given 2026-11-24 ~06:29 PKT
and the hotfix was applied hosted ~06:32–06:36 PKT — see
`FR40_POSTHOTFIX_MILESTONE_RECORD.md`.

---

## Wave 4 addendum (FINALDOCS, 2026-11-24) — final candidate, battery, rollback

**Branch:** `work/fr40-finaldocs` (from `work/fr40-runbook` @ `d30157b`).
This addendum is the only Wave 4 change to this package (plus the header
line above). The body above is the FR-40 workstream's record, unchanged.

### Final candidate — three SHAs, three roles (do not conflate them)

| Role | Commit | Tree | What it is |
|---|---|---|---|
| **Battery-verified final hotfix candidate** | `work/fr40-final` @ `4d21cadcbaec4612cf1650f51052d8eb794df227` (`4d21cad`) | `e4ba3cde0f36648cdbddeaa3a584887b6dddc58a` | The tree the mandatory final battery ran on (§5 of `FINAL_INTEGRATION_RECORD.md`). **This is the tested one.** |
| File source (hotfix content commit) | `work/fr40-final` @ `5c5779746b55c82b63b19f0c9ab8eccc609773f1` (`5c57797`) | `3c07117b089ec99ddc58fbe88ed01441419420d4` | Carriage commit: docs-line files from `work/fr40-runbook` @ `d30157b` + D-ERP-2 fix. The runbook's Path H names this commit because a runbook cannot name its own future SHA. |
| Branch tip (record only) | `work/fr40-final` @ `307c54870459c1c13468c88d44ecc03e10dda5bd` (`307c548`) | `e6030d7fcdb516dcf92ad4be24bc8252ca63fec3` | Adds ONLY `FINAL_INTEGRATION_RECORD.md` (docs-only). The three trees differ ONLY in docs. |

Parent chain: `60e6e4e` → `533d318` (hotfix commit) → `3295b14`
(GAPS2) → `5c57797` → `4d21cad` → `307c548`. The migration file is
byte-identical on all of them (sha256 `f92eceea…` — verify before any
use; the runbook §H2 step 3 check is the operator's check).

### Wave 3 mandatory final battery (on the exact tree `4d21cad` / `e4ba3cde…`)

Logs: `~/workspace/fr40-final-logs/final/`. Full record:
`FINAL_INTEGRATION_RECORD.md` (§5–§6). No battery item failed.

| Item | Result |
|---|---|
| API suite | **511 passed / 3 skipped / 0 failed** (42:47, exit 0; 514 collected). Run 1 INTERRUPTED (SIGTERM, VM replacement ~19:59 UTC, ~42%, 0 failures) — not a failure; clean rerun is the result. +1 passed vs 510 on `533d318` = the new GAPS2 monitoring test (8→9). |
| Web | vitest **145/145** (23 files); tsc 0 errors; ESLint 0; `pnpm build` exit 0, 11 routes. |
| E2E | **57/57** (16.9m, exit 0, clean rerun). Run 1 INTERRUPTED (SIGTERM, second VM replacement ~21:50 UTC; at kill 41 passed / 4 failed / 12 never ran — all 4 failures were timeouts under environment slowness; all 4 passed on rerun, so they were environmental, not app defects). |
| Lint / types / secrets / deps | ruff check + format exit 0; mypy 0 issues / 42 files; secret scan (CI patterns) 0 matches; pip-audit "No known vulnerabilities found". |
| npm audit | **BLOCKED** — `pnpm audit` → 403 `policy_denied` on the npm audit endpoint, exit 1. Recorded as BLOCKED, never a PASS. (NPM workstream alternate audit: 11 advisories / 12 findings, CONDITIONAL; prod postcss 2 HIGH + 2 moderate not exploitable.) |
| Docker (buildah) | Build exit 0 (image `ce3abcc976da…`, 561 MB); fail-closed exit 1 + guard; healthy `/health` ok with `schema_version` = `20261123120002_auth_user_by_id_revoke_anon.sql` (exactly the expected post-hotfix value); monitoring snippet live ACCEPT + controls; app role `ap_invoice_app`, not superuser, no `bypassrls`. |
| Migration compatibility | All **10 migrations** apply cleanly in order on an empty scratch DB; re-run idempotent; `schema_migrations` = 10 rows, max `20261123120002…`. |
| Local backup + restore drills | Both PASS, exit 0 (21 tables; dump sha256 `82ef49d5…`; audit chain intact 137 events; RLS ALL PASS). Local synthetic data only — NOT a hosted restore. |
| Hotfix rollback, Phase 16 | **PASS — RED → GREEN → RED → GREEN** (scratch DB from the 6 hosted migrations; proacl exact at every step; anon refused in both GREEN states; intended caller unaffected). See `FINAL_INTEGRATION_RECORD.md` §6 and `FINAL_ROLLBACK_REHEARSAL.md` (Wave 4 addendum). |

### What this addendum does NOT change

- The migration, its sha256, its registration, and its backout (§10)
  are unchanged. The hosted application procedure (§9) is unchanged.
- **Hosted application is now AUTHORIZED for Path H execution:** FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT (exact wordings in §11; operator procedure in the runbook §H2–§H4). The standalone-hotfix verdict (Appendix A) stands as "deployable, verifiable, reversible" — the authorization that was outstanding is now given. Path R remains NO-GO.
- The broader-release Git rollback proof `3e508b4` stands (the
  `60e6e4e` tree is unchanged; not redone).
- MIG4-01 is RESOLVED on the hotfix tree (GAPS2 allowlist fix
  `3295b14`: accepts `{v1+v2-applied, 20261123120002…}`, rejects
  `20261123120001…`). Any future fold-in of `02` into the broader
  release MUST carry the allowlist fix with it — it lives on the
  hotfix tree, NOT on `60e6e4e`.
