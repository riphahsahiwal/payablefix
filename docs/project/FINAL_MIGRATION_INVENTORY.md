**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. Hosted is now 7 applied (`02` added 2026-11-24); `00` and `01` are still NOT applied hosted.

---

# Final Migration Inventory — PayableFix (MIG4, Phase 4)

**Workstream:** MIG4, PayableFix security-first final completion, Phase 4 —
reverify G-B1 and all three new migrations in sequence.
**Branch:** `work/fr40-mig4`, based on `work/fr40-hotfix` @ `533d318`
(tree `77d565a6…`). **Status:** verification complete; no hosted action
occurred; nothing merged, deployed, published, or spent.

**Counts (verified, not asserted):** **10 migration files** in the
repository; **6 applied to hosted production** (fresh read-only metadata
query, log `01-hosted-metadata.log`); **1 local-only** file (the auth
stub, never applied hosted); **3 awaiting founder authorization**
(`20261123120000`, `20261123120001`, `20261123120002`). Local dev and
test databases record **all 10** (see §2). Do NOT say all ten files are
live: hosted `public.schema_migrations` holds exactly six rows.

## 1. Inventory — one row per migration file

SHA-256 values below are from `sha256sum supabase/migrations/*.sql`
on this branch. "Applied hosted" is per the fresh Management API
read-only query of `public.schema_migrations` (project
`aizmwpvdherbyuznpzur`, `01-hosted-metadata.log` query 01) — metadata
only, no user data. "Post-apply proacl" is the hosted-state value
where hosted differs from plain local Postgres; plain-local values
were measured on the scratch sequence DB (log `02-sequence.log`).

| # | Filename | sha256 (first 12) | Applied hosted? | Purpose | Functions introduced / changed | Post-apply proacl | Rollback statement | Dependencies |
|---|---|---|---|---|---|---|---|---|
| 1 | `20261114120000_v1_core_schema.sql` | `982fcc865329…` | **Yes** — `2026-11-15 13:16:38Z` | Core schema: 19 tables, `prevent_audit_mutation()` trigger function + `audit_events_no_update` trigger, 9 indexes, 20 RLS policies | Introduces `public.prevent_audit_mutation()` (trigger fn, `SECURITY INVOKER`) | `NULL` locally (= Postgres default: PUBLIC EXECUTE); hosted `{=X/postgres,postgres=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres,ap_invoice_app=X/postgres}` — explicit via platform default privileges | No safe single-object rollback. Schema-level only: `DROP SCHEMA public CASCADE` (destroys all data — never a production rollback; use backup/restore instead) | `auth.users` must exist first — hence the stub (row 2) is applied BEFORE v1 locally despite its later timestamp |
| 2 | `20261114130000_auth_stub.sql` | `c495b34a3ae7…` | **No — local-only, by design.** Header: "LOCAL-DEV ONLY". Hosted GoTrue owns `auth`. | Local stand-in for Supabase Auth: `auth.users` (with stub-only `password_hash` column) + `auth.uid()` reading the JWT-claims setting | Introduces `auth.uid()` (STABLE, `SECURITY INVOKER`) in schema `auth` | n/a (auth schema; not a `public` function) | `DROP SCHEMA auth CASCADE` (local only) | None. Must run BEFORE v1 (row 1) |
| 3 | `20261114130001_tenant_settings.sql` | `11f4ded2c862…` | **Yes** — `2026-11-15 13:16:45Z` | `tenant_settings` table (per-tenant matching tolerances, confidence threshold) + `tenant_settings_tenant` RLS policy | None | n/a | `DROP TABLE public.tenant_settings CASCADE` | v1 (`tenants` table) |
| 4 | `20261114130002_fix_memberships_rls.sql` | `12bef3ac5c2c…` | **Yes** — `2026-11-15 13:16:53Z` | Fixes infinite recursion in `memberships_read_own` (v1's self-referencing branch); policy is now exactly `user_id = auth.uid()` | None (policy only) | n/a | Restore the v1 policy: `DROP POLICY "memberships_read_own" ON public.memberships; CREATE POLICY "memberships_read_own" ON public.memberships FOR SELECT USING (user_id = auth.uid() OR tenant_id IN (SELECT tenant_id FROM public.memberships WHERE user_id = auth.uid()));` — restores the recursion bug, so this is a backout only, never a fix | v1 (`memberships` + policy) |
| 5 | `20261114130003_explanation_source.sql` | `a961283317fb…` | **Yes** — `2026-11-15 13:17:00Z` | Adds `exceptions.explanation_source` (`'llm' \| 'template'`, default `'template'`) + column comment | None | n/a | `ALTER TABLE public.exceptions DROP COLUMN explanation_source;` | v1 (`exceptions` table) |
| 6 | `20261115130000_force_rls_app_role.sql` | `7c9f8c30b568…` | **Yes** — `2026-11-15 13:17:07Z` | `FORCE ROW LEVEL SECURITY` on all 20 tenant tables; creates the two SECURITY DEFINER user lookups; `REVOKE … FROM PUBLIC`; grants EXECUTE to `ap_invoice_app` | Introduces `public.auth_user_by_id(p_id uuid)` (STABLE, SECURITY DEFINER, `search_path=auth, public`, body fully qualified `auth.users`); introduces `public.auth_user_credential(p_email text)` ONLY where the stub `password_hash` column exists (local only — **does not exist hosted**, verified: hosted `pg_proc` lists only 2 `public` functions, log 01 query 05) | `auth_user_by_id` — plain local `{postgres=X/postgres,ap_invoice_app=X/postgres}`; hosted RED `{postgres=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres,ap_invoice_app=X/postgres}` (platform default privileges survived the PUBLIC revoke — the G-B1 mechanism). `auth_user_credential` — same 5-grantee set on local stub DBs; absent hosted | `DROP FUNCTION public.auth_user_by_id(uuid); DROP FUNCTION public.auth_user_credential(text);` plus `ALTER TABLE <each of the 20 tenant tables> NO FORCE ROW LEVEL SECURITY;`. **Breaking if the new backend is running when dropped:** stub-provider `_load_user` (`api/deps.py:71`) then fails `42883` on every authenticated request (500, not 401 — see §4). Hosted (Supabase provider) never calls it, so a hosted drop would not break login. | auth schema (`auth.users`); `ap_invoice_app` role if present |
| 7 | `20261115130001_fix_auth_uid_empty_claims.sql` | `7f842e406e7d…` | **Yes** — `2026-11-15 13:17:13Z` (recorded, but a **no-op hosted**: its guarded block requires the stub `password_hash` column, which GoTrue's `auth.users` lacks) | Makes the stub `auth.uid()` tolerate an empty JWT-claims setting (`nullif(…, '')`), so pooled connections fail closed instead of 500ing | Changes `auth.uid()` (stub only; GoTrue's hosted `auth.uid()` untouched) | n/a | Re-create `auth.uid()` with the pre-fix body (no `nullif` guard). Hosted: nothing to roll back (no-op) | Stub `auth.uid()` (row 2); no-op without it |
| 8 | `20261123120000_decider_membership_lookup.sql` | `3964d3cfdc0b…` | **No — awaiting authorization (FR-39).** Hosted `membership_for_user` count = 0 (log 01 query 02) | P6-01 fix: narrow SECURITY DEFINER lookup returning exactly one (user, tenant) membership's role + approval limit, so the ERP posting re-check can validate the *decider's* membership under the *poster's* RLS context | Introduces `public.membership_for_user(p_user_id uuid, p_tenant_id uuid)` (STABLE, SECURITY DEFINER, `search_path=public`, body qualified `public.memberships`) | Plain local `{postgres=X/postgres,ap_invoice_app=X/postgres}`; **hosted-simulated RED** `{postgres=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres,ap_invoice_app=X/postgres}` — reproduced at CREATE time by the platform default privileges in the sequence test (§3) | `DROP FUNCTION public.membership_for_user(uuid, uuid);` **Breaking if the new backend is running when dropped:** every ERP post fails `42883` → HTTP 500 (see §4). Old backend unaffected (never calls it — `git grep` on `23d622d` empty) | v1 (`memberships` table). Does NOT depend on rows 9–10 |
| 9 | `20261123120001_membership_lookup_revoke_anon.sql` | `7c865b016aac…` | **No — awaiting authorization (FR-39).** G-B1 fix | Revokes EXECUTE on `membership_for_user` from `anon` and `authenticated` (guarded on role existence, so it runs on plain local Postgres) | Changes `membership_for_user` grants only; no signature/owner/search_path change | `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}` on BOTH plain-local and hosted-simulated DBs (verified §3). PUBLIC EXECUTE = 0 | `GRANT EXECUTE ON FUNCTION public.membership_for_user(uuid, uuid) TO anon, authenticated;` — restores the RED proacl exactly | **Requires row 8**: the function must exist — applying 01 without 00 fails `42883` (proven live, §3, finding MIG4-02) |
| 10 | `20261123120002_auth_user_by_id_revoke_anon.sql` | `f92eceea45c5…` | **No — awaiting authorization (FR-40 hosted application).** G-B2 fix | Revokes EXECUTE on `auth_user_by_id` from `anon` and `authenticated` (same guards as row 9). `service_role` deliberately retained | Changes `auth_user_by_id` grants only; no signature/owner/search_path change | `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}` on BOTH plain-local and hosted-simulated DBs (verified §3). PUBLIC EXECUTE = 0 | `GRANT EXECUTE ON FUNCTION public.auth_user_by_id(uuid) TO anon, authenticated;` — restores the RED proacl exactly (FR-40 package §10) | **Requires row 6**: the function must exist — applying 02 where `auth_user_by_id` is absent fails `42883` (proven live, §3, finding MIG4-02). **Independent of rows 8–9** (proven live, §5) |

Full SHA-256 values (verified with `sha256sum` on this branch):

```
982fcc8653298411981df4cb0f1554fa2a448d4f4b636d3145772a5231ae4309  20261114120000_v1_core_schema.sql
c495b34a3ae75857f9dc4b16478f01da883d0a6107ca032c25b87b6bd0e69b1b  20261114130000_auth_stub.sql
11f4ded2c8621bc3a0fa14de878f70f5f50eedb901f3230bad86e84ea88b1a3f  20261114130001_tenant_settings.sql
12bef3ac5c2cee0cb5439245eec0fad3f3d6baf92c3568d30bab969a640a373b  20261114130002_fix_memberships_rls.sql
a961283317fb5126c98253fdc699d3dc8f778572db225b992d18ebfb3f018261  20261114130003_explanation_source.sql
7c9f8c30b56825d138cae533c9ff41caa000882cf51bbd52258447623038749d  20261115130000_force_rls_app_role.sql
7f842e406e7dd88b0d4aff11410e24af3aff90debb1bc81d6a70fdc89c6277af  20261115130001_fix_auth_uid_empty_claims.sql
3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a  20261123120000_decider_membership_lookup.sql
7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294  20261123120001_membership_lookup_revoke_anon.sql
f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481  20261123120002_auth_user_by_id_revoke_anon.sql
```

Registration — all four lists contain all 10 files in the same order
(verified programmatically, lists byte-identical after dedup):

- `scripts/db-migrate.sh` (lines 14–23, stub first — order matters)
- `scripts/migrate-ci.py` (lines 27–36)
- `scripts/validate-hosted-supabase.sh` (lines 64–73; contains its own
  drift guard diffing against `db-migrate.sh`)
- `apps/api/tests/integration/conftest.py` (apply list lines 113–122 and
  `schema_migrations` recording list lines 134–143)

## 2. Applied-state summary (three databases, three answers)

| Database | `schema_migrations` rows | Meaning |
|---|---|---|
| Hosted production (`aizmwpvdherbyuznpzur`) | 6 — v1, tenant_settings, fix_memberships_rls, explanation_source, force_rls_app_role, fix_auth_uid_empty_claims (applied 2026-11-15 13:16:38–13:17:13 UTC; log 01 query 01) | The 3 new migrations are NOT applied. `membership_for_user` count = 0. `auth_user_by_id` proacl still the 5-grantee RED set. |
| Local dev (`ap_invoice_dev`) | 10 — all files | Local DBs already carry the new migrations (applied via `db-migrate.sh` / conftest). Local ≠ hosted. |
| Local test (`ap_invoice_test`) | 10 — all files | Same. Rebuilt from the migration files once per pytest session (conftest). |

Note the trap this creates: a developer reading the local DB sees 10/10
and can wrongly conclude production is migrated. It is not: 6/10.

## 3. Sequence verification — all three new migrations, in order

**Method (stronger than the Gate B / FR-40 suites' hand-built proacl).**
Fresh scratch databases on the local project cluster. Transient roles
`anon` / `authenticated` / `service_role` created NOLOGIN, then the
hosted platform default privileges were set **per-database**
(`ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public GRANT
EXECUTE ON FUNCTIONS TO anon, authenticated, service_role`) *before*
any migration ran — so the RED grants arose at CREATE time from
`pg_default_acl`, exactly as on hosted Supabase, instead of being
granted by hand. (`pg_default_acl` is per-database: an earlier run
that set it in the `postgres` database proved this by failing — the
scratch DBs showed no RED grants until the setting was moved into
each scratch DB. That failed run's state was fully cleaned up.)
Synthetic fixtures only (tenant `44444444-…`, users `decider@mig4.test`
/ `poster@mig4.test`, memberships approver/500000, admin, viewer).
Script: `~/workspace/fr40-final-logs/mig4/mig4_sequence.py`;
full log: `~/workspace/fr40-final-logs/mig4/02-sequence.log`
(**82 checks, 82 PASS, exit 0**).

Results per stage (all proacl values read back from `pg_proc.proacl`,
never trusted from the REVOKE text):

| Stage | What was applied | Observed proacl / behaviour |
|---|---|---|
| Base (7 files: 6 hosted + stub) | `auth_user_by_id` RED proacl `{postgres,anon,authenticated,service_role,ap_invoice_app}` — **byte-identical to the fresh hosted value** (log 01 query 03), arising from default privileges. PUBLIC EXECUTE = 0. Owner `postgres`, SECURITY DEFINER, STABLE, `search_path=auth, public`, returns `TABLE(id uuid, email text)`, body fully qualified (`auth.users`). Live `anon` call **returned the synthetic user's email** (RED demo). `membership_for_user` absent (count 0); app-role call → `42883` (see §4). `prevent_audit_mutation` proacl `{=X/postgres,postgres=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres,ap_invoice_app=X/postgres}` — byte-identical to hosted (log 01 query 05); live `anon` call errors `0A000` (trigger function, not RPC-invocable — no data). |
| + `20261123120000` | `membership_for_user` created: owner `postgres`, SECURITY DEFINER, STABLE, `search_path=public`, returns `TABLE(role text, approval_limit numeric)`, body qualified (`public.memberships`). RED proacl (same 5-grantee set). Live `anon` AND `authenticated` calls **returned the decider's `(approver, 500000)`** (RED demo). App-role call works. Tenant isolation: (decider,T2) → `viewer`, (poster,T1) → `admin`, unknown user → 0 rows — exactly the requested pair, nothing else. |
| + `20261123120001` | `membership_for_user` GREEN proacl `{postgres,ap_invoice_app,service_role}`. Live `anon` / `authenticated` → `42501 permission denied`. `service_role` still works (retained by design). App-role still works. PUBLIC EXECUTE = 0. |
| + `20261123120002` | `auth_user_by_id` GREEN proacl `{postgres,ap_invoice_app,service_role}`. Live `anon` / `authenticated` → `42501`. `service_role` + app-role still work. Unknown id → 0 rows; NULL → 0 rows; malformed UUID → `22P02` at binding; injection-shaped argument (`' OR '1'='1`) → `22P02` at binding; at most one row per call. `membership_for_user` proacl unchanged. |
| Idempotency | Re-apply 00/01/02: both proacls unchanged, both app-role calls still work. `max(schema_migrations)` = `20261123120002_auth_user_by_id_revoke_anon.sql`. |
| Rollback | `DROP FUNCTION membership_for_user(uuid,uuid)` → app-role call `42883`. `DROP FUNCTION auth_user_by_id(uuid)` → app-role call `42883`. **schema_migrations trap proven:** after bare DROPs, the tracker rows for 00/02 were still present (count 2) and the `db-migrate.sh` skip-check (`SELECT 1 … WHERE filename = …`) still returned 1 — a re-run of `db-migrate.sh` would SKIP re-applying and leave the functions missing while the tracker claims applied. Correct rollback = DROP **plus** `DELETE FROM public.schema_migrations WHERE filename IN (…)`; after deleting the rows, re-applying the creating migrations (20261115130000, then 00, 01, 02 in order) restored both functions with GREEN proacls. |
| Cleanup | Scratch DBs dropped; transient roles dropped; per-DB default-privilege rows dropped with the DBs; cluster verified back to baseline (no `anon`/`authenticated`/`service_role` roles, no `postgres`/`public` default-privilege rows). |

## 4. New backend cannot run before the migrations it requires

Proven live at SQL level as the app role (`ap_invoice_app`):

- **Without `20261123120000`:** `SELECT … FROM public.membership_for_user(…)` →
  `42883 undefined_function`. Code path: `services/repo.py:44`
  (`get_membership_for_user`) ← `services/erp_posting.py:177`
  (`_verify_approval_still_valid`, line 516) ← `api/invoices.py`
  `POST /{invoice_id}/post`. The call sits **outside** the `try` that
  wraps `erp.post_draft` (that `try` starts line 517); the route
  catches only `erp_posting.PostingError` (`invoices.py:377`). An
  uncaught `UndefinedFunction` therefore surfaces as **HTTP 500** on
  every ERP post of an approved invoice (the SQL `42883` is proven
  live; the 500 follows from the route's `except` clause, not from a
  live HTTP call in this workstream). Old backend unaffected: it never
  calls the function.
- **Without `auth_user_by_id` (dropped):** `SELECT … FROM
  public.auth_user_by_id(…)` → `42883` as the app role. Code path:
  `api/deps.py:71` (`_load_user`, stub-provider path only) — the
  `row is None → 401` branch is never reached, so a stub login fails
  with **500, not 401**. Hosted (Supabase provider) never calls it
  (`deps.py:117-118` takes the email from the verified token), so a
  hosted drop would not break login.

## 5. Independence of `20261123120002` from `20261123120000/01` — re-verified

The FR-40 hotfix worker's hosted-state check (06b) claimed this;
re-verified independently on a fresh scratch DB (`mig4_indep`) built
from exactly the 6 hosted migrations + the auth stub, then
`20261123120002` **only**:

- File text: no reference to `membership_for_user`; no non-comment
  reference to `20261123120000`/`01` (the only mention is the header
  comment "applies cleanly after 20261123120001", a sequencing note).
- Applies cleanly, exit 0, with no 00/01 present.
- `auth_user_by_id` GREEN proacl `{postgres,ap_invoice_app,service_role}`;
  live `anon` → `42501`; app-role call works (known user → row).
- `membership_for_user` still absent (count 0) after 02.
- `max(schema_migrations)` = `20261123120002_auth_user_by_id_revoke_anon.sql`.
- **Conclusion: the FR-40 migration is independent of 00/01. It can
  be applied to the current hosted 6-migration state on its own**
  (subject to the FR-40 hosted-application + FR-39 channel approvals,
  which are NOT given here).

## 6. Correct post-deployment schema expectations

`/health` reports `schema_version` = `max(filename)` from
`public.schema_migrations` when the tracker exists (`main.py:213`);
the `v1+v2-applied` value is only the heuristic fallback
(`_schema_heuristic`) when the tracker is absent — which is why the
old hosted backend (pre-B-04 `/health`) reports it. The monitoring
workflow (`.github/workflows/monitoring.yml`) accepts exactly two
values today:

| Deployment state | Expected `/health` `schema_version` | In monitoring accepted set? |
|---|---|---|
| Pre-deployment production (old backend, heuristic `/health`) | `v1+v2-applied` | Yes |
| Broader release candidate `60e6e4e` (migrations through 01) | `20261123120001_membership_lookup_revoke_anon.sql` | Yes |
| Hotfix candidate `533d318` (migrations through 02) | `20261123120002_auth_user_by_id_revoke_anon.sql` | **No — see MIG4-01** |
| New backend deployed but migrations not yet applied | `20261115130001_fix_auth_uid_empty_claims.sql` (current hosted max) | No — transient; migrate-first ordering (FR-39 procedure) avoids this window |

## 7. Test evidence

| Suite | Result | Log |
|---|---|---|
| Sequence / RED–GREEN / idempotency / rollback / independence script (82 checks) | **82 PASS / 0 FAIL, exit 0** | `~/workspace/fr40-final-logs/mig4/02-sequence.log` |
| FR-40 suite `test_fr40_auth_user_by_id.py` (10) + Gate B suite `test_gateb_membership_lookup.py` (14) | **24 passed / 0 failed, 75.84s, exit 0** | `~/workspace/fr40-final-logs/mig4/03-fr40-gateb-suites.log` |
| Focused regression (RLS, app-role RLS, security, session security, P6 security, Supabase auth, login timing N06; integration + unit — 9 files) | **67 passed / 0 failed, 455.71s, exit 0** (rerun; see note) | `~/workspace/fr40-final-logs/mig4/04b-focused-regression-rerun.log` |
| Hosted metadata (read-only Management API: `schema_migrations`, both functions' proacl, `pg_default_acl`, all `public` functions) | 6 applied; 5-grantee RED proacl still live hosted; default-privilege mechanism confirmed fresh | `~/workspace/fr40-final-logs/mig4/01-hosted-metadata.log` |

Regression note (environmental, not a product failure): the first
focused-regression run showed **36 passed / 31 errors** (log
`04-focused-regression.log`) — every error was `UndefinedTable:
relation "public.approvals" does not exist` at fixture setup, plus one
`DeadlockDetected` between a `TRUNCATE` and a `DROP`-holding session.
A sibling workstream (PID 38995) was running the FR-40 suite at the
same time under a **different lock file**
(`flock -w 900 ~/workspace/preflight-test-lock`, the preflight lock)
while this workstream held `~/workspace/fr40-test-lock`; its session
setup dropped and rebuilt `ap_invoice_test` mid-run. The rerun was
held under **both** locks and passed 67/67 with no errors. The two
lock files in concurrent use across the program are a coordination
gap worth closing — the tests themselves are green.

## 8. Findings

### MIG4-01 — Hotfix post-deploy schema value rejected by monitoring (G-01 class)
**Confidence: HIGH.** On this branch (`533d318`), `.github/workflows/monitoring.yml`
accepts exactly `{v1+v2-applied, 20261123120001_membership_lookup_revoke_anon.sql}`.
A deployed hotfix backend reports `schema_version` =
`20261123120002_auth_user_by_id_revoke_anon.sql` (proven: sequence test
§3, `max(schema_migrations)` = 02; `/health` returns that max per
`main.py:213`). That value is **not** in the accepted set, so the
6-hourly monitoring probe would FAIL after a correct hotfix deploy —
the same defect class Gate G fixed for 20261123120001 (G-01). The
hotfix branch was cut from `60e6e4e` and changed only the migration +
tests + docs; `monitoring.yml` was never updated for 02. **Required
before any hotfix deploy:** add `20261123120002_auth_user_by_id_revoke_anon.sql`
to the accepted set (and, per the G-01 precedent, decide whether the
superseded `20261123120001` value stays accepted). Not fixed in this
workstream: the deliverable is this inventory; the one-line change
belongs to the release package.

### MIG4-02 — Revoke migrations assume the function exists ("applies cleanly on any DB" is inaccurate)
**Confidence: HIGH (proven live, three times).** `20261123120001`
applied with no `20261123120000` present fails `42883`; `20261123120002`
applied with `auth_user_by_id` dropped fails `42883` (same after a
rollback DROP). The `REVOKE … FROM anon/authenticated` inside the
guarded `DO` blocks errors when the function does not exist — the
role-existence guard does not cover function existence. The migrations
are idempotent on **re-apply** (revoking an unheld grant is a no-op),
but they are **not order-independent** and **not re-appliable after a
DROP**. Both packages' "applies cleanly on any DB" wording should be
narrowed to "applies cleanly on any DB where the target function
already exists (i.e. after its creating migration, in order)".
Restore after a DROP must re-apply the **creating** migration first
(20261115130000 for `auth_user_by_id`; 00 for `membership_for_user`),
then the revoke migration — verified live in §3.

### MIG4-03 — `auth_user_credential` carries the same 5-grantee proacl on local stub DBs (observation, not a hosted finding)
**Confidence: HIGH for the local state; no hosted exposure.**
On the sequence DB, `auth_user_credential(p_email text)` — created by
row 6 only where the stub `password_hash` column exists — has proacl
`{postgres,anon,authenticated,service_role,ap_invoice_app}` under the
simulated hosted defaults. It **does not exist hosted** (hosted
`pg_proc` lists only `auth_user_by_id` and `prevent_audit_mutation`,
log 01 query 05), so there is no hosted exposure today. But it returns
**password hashes**, so the stakes exceed the two revoked functions:
if it is ever created hosted (e.g. by applying row 6 to a DB with a
`password_hash` column) without a matching revoke migration, it would
inherit the same anonymous-execute defect with credential data behind
it. Recommend the standing validator check proposed in the FR-40
package §7 (assert no `public`-schema function carries EXECUTE for
`anon`/`authenticated`) cover this function by name, and that any
future migration creating a `public` function ship its revoke in the
same file or the immediately following one.

### No other HIGH-confidence findings
- `prevent_audit_mutation`'s PUBLIC EXECUTE (local default / hosted
  explicit) is not exploitable: it is a trigger function and cannot be
  invoked via RPC (verified live: `anon` call errors `0A000`).
- `service_role` retaining EXECUTE on both functions is by design
  (FR-40 package §2 / Gate B precedent): it bypasses RLS and its key
  is never shipped to a browser; the functions give it nothing it
  cannot already read.
- Privilege inheritance: `pg_auth_members` shows no membership rows
  making `anon`/`authenticated` members of any role that would widen
  access (FR-40 package §1.1, re-confirmed via hosted query 04 in the
  FR-40 logs; not re-queried here — the proacl values above are the
  operative control and were re-verified fresh).
- No PUBLIC EXECUTE grants on either function, before or after the
  revokes (verified: count 0 at every stage).

## 9. Discrepancies found (vs brief / prior records)

1. **Monitoring gap (MIG4-01):** the brief's "hotfix candidate →
   `20261123120002`" expectation is correct as a `/health` value, but
   the monitoring workflow on this branch does **not** accept it. The
   hotfix package does not mention `monitoring.yml`.
2. **Order-dependence (MIG4-02):** both revoke migrations fail `42883`
   when the target function is absent — the FR-40 package §3 ("applies
   cleanly after 20261123120001, on any DB") and the Gate B wording
   ("applies cleanly after it, on any DB") overstate this.
3. **Lock-file collision:** the first focused-regression run was
   corrupted by a sibling holding the *preflight* lock while this
   workstream held the *fr40* lock (see §7). The brief names only
   `fr40-test-lock`; at least one sibling still uses `preflight-test-lock`.
4. **`auth_user_credential` (MIG4-03):** the FR-40 package notes it as
   a latent risk; this workstream measured its local 5-grantee proacl
   under simulated hosted defaults — the latent risk is real in the
   mechanism, though unexploited hosted (function absent).
5. **No discrepancies in the brief's baseline:** `533d318` / tree
   `77d565a6…` confirmed; `20261123120002` sha256 `f92eceea…` confirmed;
   hosted G-B2 state (5-grantee proacl, SECURITY DEFINER, owner
   postgres, `search_path=auth, public`, one row per UUID) confirmed
   fresh; all three new migration sha256 values confirmed; all four
   registration lists confirmed identical (10 files, same order).

## 10. What was NOT done (boundaries kept)

No merge, no deploy, no Netlify publish/preview, no hosted migration
or hosted DB change (hosted queries were read-only metadata only — no
user data, no emails, no function invocation), no production secret/env
change, no hosted backup/restore, no hosted invoice action, no real
customer data, no real ERP, no production OCR, no customer outreach, no
new accounts, no hold lift, no spending ($0). No `monitoring.yml` fix
was made (MIG4-01 is recorded for the release package, not silently
bundled). No migration file was edited. Scratch databases and transient
roles were removed; the cluster was verified back to baseline.

---

## 11. Wave 4 update (FINALDOCS, 2026-11-24)

**Branch:** `work/fr40-finaldocs`. This file was restored from
`work/fr40-mig4` @ `e171eb9` (it does not exist on `work/fr40-runbook`
@ `d30157b`). §§1–10 are the MIG4 record, unchanged. No migration
was applied, edited, or re-verified hosted in Wave 4; hosted state
is unchanged (6 applied, `02` NOT applied hosted).

### 11.1 MIG4-01 — RESOLVED on the hotfix tree (GAPS2)

MIG4-01 (the hotfix post-deploy `schema_version`
`20261123120002…` rejected by the monitoring allowlist) is
**RESOLVED on the hotfix tree** by the GAPS2 allowlist fix
(`work/fr40-gaps2` @ `3295b14`): the allowlist now accepts
`{v1+v2-applied, 20261123120002_auth_user_by_id_revoke_anon.sql}`
and rejects `20261123120001…`; monitoring tests 8→9 (RED 3/6 →
GREEN 9/9; logs `~/workspace/fr40-final-logs/gaps2/01-*`,
`02-*`). The fix lives on the hotfix tree (`3295b14` →
`5c57797` → `4d21cad`), NOT on `60e6e4e`. **Any future fold-in of
`02` into the broader release MUST carry the allowlist fix with
it**, or the broader tree re-introduces MIG4-01. The Wave 3 battery
verified the fixed allowlist live against the built image
(`FINAL_TEST_VERIFICATION.md` §11.6).

### 11.2 MIG4-02 — revoke-assumes-exists (carried, not fixed)

MIG4-02 stands: the revoke migrations fail `42883` when the target
function does not exist (proven live three times). The FR-40
package §3 and Gate B wording ("applies cleanly … on any DB") are
narrowed to "applies cleanly on any DB where the target function
already exists (i.e. after its creating migration, in order)".
Restore after a DROP must re-apply the creating migration first.
The runbook (§H3, §R5) already applies migrations in the required
order, so no procedure change is needed; this is a wording
correction, recorded here and in the FR-40 test report §9.2.

### 11.3 MIG4-03 — `auth_user_credential` (carried to the audit)

MIG4-03 stands as an observation, not a hosted finding: the
function does not exist hosted, but carries the 5-grantee proacl
on local stub DBs and returns password hashes. The FR-40 audit
(§7.2, Wave 4 cross-check) now carries the recommendation that
the standing validator check cover this function **by name**. No
correction is prepared or bundled (no genuine exposure exists).

### 11.4 Counts — unchanged in Wave 4

**10 migration files / 6 applied hosted / 3 awaiting founder
authorization (`20261123120000`, `20261123120001`,
`20261123120002`) / 1 local-only stub.** All sha256 values in §1
stand (verified on `e171eb9`; the `02` file is byte-identical on
`533d318`, `5c57797`, and `4d21cad`). Hosted `schema_migrations`
still holds exactly 6 rows; `membership_for_user` count is still 0
hosted; `auth_user_by_id` proacl is still the 5-grantee RED set
hosted (last verified read-only 2026-11-23; Wave 4 re-verified
nothing hosted).
