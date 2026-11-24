**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. G-B2 is since CLOSED: the recommended fix was applied hosted 2026-11-24 and the post-application proacl re-check passed (§6 criterion met).

---

# Final Migration Security Review — `membership_for_user` (Gate B)

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION, Gate B.
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-b`,
branch `work/preflight-gate-b`, from final candidate `ae0e757`
(tree `a61139be42238b3a5ba8f2be5ea40795fb36a775`).
**Baseline re-verified:** main `23d622d`; `ae0e757` / `a61139be…` match
remote; production unchanged.
**Date:** 2026-11-23. **Auditor:** Gate B worker (coordinator verifies
independently). **Scope:** the actual SQL, wrapper, and call site —
not release notes.

## 1. What was reviewed

| Artifact | Location | Lines / checksum |
|---|---|---|
| New migration (P6-01 fix) | `supabase/migrations/20261123120000_decider_membership_lookup.sql` | 44 lines; sha256 `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a` |
| Corrective migration (Gate B fix, new) | `supabase/migrations/20261123120001_membership_lookup_revoke_anon.sql` | sha256 `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294` |
| Wrapper | `apps/api/src/ap_invoice/services/repo.py:28-48` (`get_membership_for_user`) | — |
| Call site | `apps/api/src/ap_invoice/services/erp_posting.py:104-231` (`_verify_approval_still_valid`, call at :177) | — |
| Prior pattern | `supabase/migrations/20261115130000_force_rls_app_role.sql:111-160` (`auth_user_by_id`) | — |
| RLS policy | `supabase/migrations/20261114130002_fix_memberships_rls.sql:18-22` (`memberships_read_own`) | — |
| Role grants | `scripts/db-create-app-role.sql` | — |
| Registration lists | `apps/api/tests/integration/conftest.py` (apply + record), `scripts/db-migrate.sh`, `scripts/migrate-ci.py`, `scripts/validate-hosted-supabase.sh` | — |

The migration under review fixes P6-01 (HIGH, found by the Final 21%
Phase 6 worker): `_verify_approval_still_valid` looked up the
*decider's* membership with a plain SELECT under the *poster's* RLS
context, and the `memberships_read_own` policy only ever shows a user
their own rows — so an admin posting an approver-approved invoice got a
false 403. The fix follows the existing SECURITY DEFINER pattern
(`auth_user_by_id`): a narrow function returning exactly one
(user, tenant) pair's role + approval limit.

## 2. Summary

- **HIGH-confidence findings: 1** — G-B1: `REVOKE ... FROM PUBLIC`
  does not remove Supabase's per-role EXECUTE grants, so on hosted the
  new function would be invocable by unauthenticated (`anon`) and any
  signed-in (`authenticated`) callers through PostgREST RPC — a
  cross-tenant role/limit oracle. **Fixed in this branch** by the
  corrective migration `20261123120001` (red/green evidence in §5).
- **Related HIGH finding, pre-existing, NOT fixed here: G-B2** — the
  sibling `auth_user_by_id` already carries exactly those grants on the
  hosted pilot today (verified read-only), making it an unauthenticated
  id/email oracle. Same mechanism, same fix shape; needs a separate
  founder-authorized corrective migration (§6).
- **Registration finding: G-B3 (HIGH impact, fixed here)** — P6
  registered the migration in only 2 of the 4 hardcoded lists:
  `scripts/migrate-ci.py` and `scripts/validate-hosted-supabase.sh`
  were missing it. Consequence: the CI E2E smoke job (which posts an
  approved invoice) would fail on a DB without the function, and the
  hosted validator's own drift guard refused to run. Fixed here (§5).
- **No other HIGH-confidence vulnerability was found.** Every other
  checklist item below is PASS, with the reasoning and the evidence
  that closes it. Two LOW residuals are recorded (§7), neither blocks
  release.

## 3. Per-item verdicts

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | SECURITY DEFINER ownership | **PASS** | Function is `SECURITY DEFINER`, owner `postgres` — verified live in the test DB (`pg_proc`: owner `postgres`, `prosecdef=t`). On hosted, `postgres` has `rolbypassrls=true` (verified read-only), so the bypass works there too. |
| 2 | Privileges of the function owner | **PASS (by design)** | Locally `postgres` is superuser; hosted it is not superuser but has BYPASSRLS. Either way the owner can read `memberships` regardless of RLS — that is what makes the narrow lookup work. The body is static SQL (see #5), so owner privilege cannot be steered. |
| 3 | Explicit and safe `search_path` | **PASS** | `SET search_path = public` in the CREATE FUNCTION; verified in `proconfig` (`search_path=public`). Body references are schema-qualified anyway (`public.memberships`), so no unqualified name can resolve through an attacker-controlled schema. |
| 4 | Schema-qualified references to trusted objects | **PASS** | Single object referenced: `public.memberships`, qualified. No other tables, views, or functions. |
| 5 | No unintended dynamic SQL | **PASS** | Function body is a static SELECT (no `EXECUTE`, no `format()`). The migration's DO blocks use `EXECUTE` only on constant literal strings (grant/revoke); no variable is interpolated into SQL anywhere in either migration. |
| 6 | No unsafe object resolution via attacker-controlled schemas | **PASS** | `search_path` pinned to `public` + fully qualified references (see #3/#4). No `SET search_path` by callers can affect it: the function's own setting overrides the caller's. |
| 7 | EXECUTE revoked from PUBLIC | **PASS locally, FAIL hosted (G-B1)** | File revokes `ALL ... FROM PUBLIC`; local `proacl` is `{postgres=X, ap_invoice_app=X}` — no PUBLIC entry. But on hosted Supabase the revoke is insufficient: per-role grants to `anon`/`authenticated`/`service_role` survive it (see G-B1, §4). Fixed by `20261123120001`. |
| 8 | Appropriate EXECUTE grant to the intended application role | **PASS** | Granted to `ap_invoice_app` in the migration (guarded DO block), and independently covered by `scripts/db-create-app-role.sql` (`GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO ap_invoice_app`). No other application role exists. |
| 9 | No unintended service-role invocation | **PASS (documented)** | `service_role` holds EXECUTE on hosted via platform defaults and will keep it after the fix — deliberately. It bypasses RLS by design and can already `SELECT` memberships directly, so the function gives it nothing new. No API path uses `service_role` for this lookup. |
| 10 | No unintended anonymous invocation | **FAIL hosted before fix (G-B1)** | `anon` would hold EXECUTE on hosted (platform defaults; sibling proves it). Fixed by `20261123120001`; post-fix proacl must be re-verified hosted (procedure §6). |
| 11 | Correct tenant authorization | **PASS (by caller, by design)** | The function performs no caller-membership check of its own; it trusts the `(user_id, tenant_id)` pair from its sole caller. The call site binds both from the request: `tenant_id` from the posting request's RLS context, `decided_by` from the latest `approve` row read under that same context (`erp_posting.py:151-163,177`). Only `ap_invoice_app` can call it, and only this one call site does (grep: one caller). Residual R-2 (§7): a future caller must preserve the binding. |
| 12 | Correct binding of requester, approver, tenant | **PASS** | Requester (`user_id`) is used for the SoD checks and the RLS context, never as the lookup key. Approver is `row["decided_by"]` (latest approval). Tenant is the invoice's tenant. End-to-end pin: `test_post_uses_deciders_current_limit_not_posters` — lowering the *decider's* limit after approval blocks an *admin* post with `APPROVAL_LIMIT_EXCEEDED` (§8). |
| 13 | No cross-tenant membership enumeration | **PASS (oracle, not dump)** | The function returns at most one row per exact pair; there is no argument shape that lists, wildcards, or dumps memberships. It *can* confirm a pair the caller already knows — for the app role that is no new power (see §4.1); for `anon` pre-fix it was an unauthenticated oracle (G-B1). |
| 14 | No broad privilege escalation | **PASS** | The app role gains nothing it does not already have: it holds `SELECT` on all public tables and sets its own RLS claims (`db.set_rls_context`), so it could already read any membership row by asserting that user's identity. The function only packages one already-available read. |
| 15 | No unintentional RLS bypass beyond the narrow lookup | **PASS** | Bypass is exactly one `(user, tenant)` pair's `role` + `approval_limit`. Proven live: the same app-role caller gets **zero** rows from a plain `SELECT` on `memberships` for another user, and exactly its own row for itself (`test_plain_select_still_enforces_rls_for_same_caller`). `memberships` has `FORCE RLS` (verified locally and hosted). |
| 16 | No modification of membership records | **PASS** | Function is `STABLE` (`provolatile='s'` verified) with a single SELECT body; no INSERT/UPDATE/DELETE. Repeated invocation leaves the memberships table and the audit log byte-identical (`test_repeated_invocation_is_stable_and_side_effect_free`). The app role has no DELETE on `memberships` in any case. |
| 17 | No unauthorized disclosure of approval limits | **PASS with LOW residual R-1** | The function returns `approval_limit` to the app role by design (the posting check needs the decider's *current* limit). The API surfaces the decider's limit in the `APPROVAL_LIMIT_EXCEEDED` message to the poster — same tenant, privileged role (approver/admin), and the value is needed to act on the refusal. See R-1 (§7). |
| 18 | Safe handling of missing users and memberships | **PASS** | Unknown user, unknown tenant, mismatched pair, and NULL arguments all return zero rows → wrapper returns `None` → `_verify_approval_still_valid` raises 403 `FORBIDDEN` ("no longer has a membership"). No error row, no default, no fail-open. Tested (§8). |
| 19 | Repeated invocation | **PASS** | Five identical calls return identical results with no side effects (§8). `STABLE`, read-only. |
| 20 | No other callers / no wider use | **PASS** | `get_membership_for_user` has exactly one call site (`erp_posting.py:177`). `membership_for_user` is not referenced by any other code, migration, or doc. |

## 4. Exploitability analysis

### 4.1 Compromised application role (`ap_invoice_app`)

**No new capability.** The app role is the DB credential of the
backend and is *trusted to assert identity*: `db.set_rls_context`
writes `request.jwt.claims` from a user id the API verified, and RLS
policies read `auth.uid()` from that setting. A holder of the app-role
credential can already (a) set claims to any user id and read that
user's rows through the RLS policies, (b) `SELECT` directly from every
public table (grant in `db-create-app-role.sql`), and (c) call every
public function. `membership_for_user` adds no row, column, or
operation the role cannot already reach. Compromise of this credential
is a full tenant-data compromise with or without this function; its
containment is credential handling, not this function. **Not a
finding.**

### 4.2 Injectable query (SQL injection in the app)

**Not a vector.** The wrapper is fully parameterised
(`... WHERE ... (%s, %s)` with psycopg parameters); the function takes
`uuid`-typed parameters, so injection-shaped strings fail at binding
(`invalid input syntax for type uuid`, tested §8) and never reach SQL
as text. The function body contains no dynamic SQL. An attacker who
already had SQL injection would execute as `ap_invoice_app` — see
§4.1: the function would not be the privilege that matters. **Not a
finding.**

### 4.3 Unauthenticated caller via PostgREST RPC (hosted) — G-B1

**This is the finding.** Supabase exposes every function in the
`public` schema through PostgREST RPC to any role holding EXECUTE on
it, and the anon key is public by design (it ships in the client
bundle). The migration revokes EXECUTE only from PUBLIC — but on
hosted Supabase, new public functions also carry per-role EXECUTE
grants for `anon`, `authenticated`, and `service_role` (platform
default privileges), and `REVOKE ... FROM PUBLIC` does not remove
per-role grants. Proof, all read-only:

- Hosted `auth_user_by_id` proacl (Management API, 2026-11-23):
  `{postgres=X, anon=X, authenticated=X, service_role=X,
  ap_invoice_app=X}` — the sibling SECURITY DEFINER function created
  by migration `20261115130000`, whose file *also* revokes only from
  PUBLIC (`:119`) and grants only to `ap_invoice_app` (`:151`).
- Local `auth_user_by_id` proacl (same file, plain Postgres 16):
  `{postgres=X, ap_invoice_app=X}` — no `anon`/`authenticated`
  entries, because those roles do not exist locally and no default
  privileges grant to them.
- Hosted `prevent_audit_mutation` (plain trigger function, never
  revoked) proacl includes `=X` (PUBLIC) **and** `anon` /
  `authenticated` / `service_role` — the platform defaults are
  visible on a function nobody touched.
- No repo file grants EXECUTE to `anon`/`authenticated`/`service_role`
  (grep of `*.sql`, `*.sh`, `*.py`, `*.md` — only the Supabase
  best-practices skill doc cites the revoke list, which names all four
  roles explicitly).
- A live anon RPC probe was **not** performed: the only anon key in
  the local checkout belongs to the local Supabase stub
  (`127.0.0.1:54321`), not the pilot. The ACL evidence plus
  documented PostgREST behaviour establish the exposure; a probe
  would only re-confirm routing.

Impact if `20261123120000` had been applied as written: any
unauthenticated internet caller could `POST
/rest/v1/rpc/membership_for_user` with arbitrary `(p_user_id,
p_tenant_id)` and learn that pair's `role` + `approval_limit`,
bypassing RLS through SECURITY DEFINER. The oracle needs both UUIDs,
so it cannot dump memberships — but UUIDs of users/tenants leak
through the product itself (audit events carry `actor_id`, approvals
carry `decided_by`), and approval limits are authorization data:
knowing an approver's exact limit lets an attacker size a fraudulent
invoice to just under it. Severity **High** (IDOR-class disclosure of
authorization data to unauthenticated callers; exploitability gated
only on UUID knowledge).

**Fix applied in this branch** — see §5.

### 4.4 Authenticated low-privilege user via PostgREST RPC (hosted)

Same mechanism as §4.3 with the `authenticated` role: any signed-in
pilot user could call the RPC directly (bypassing the API entirely)
and read any pair's role + limit. Closed by the same fix (§5).

## 5. Correction made — G-B1 and G-B3

### 5.1 New corrective migration `20261123120001_membership_lookup_revoke_anon.sql`

`20261123120000` was **not edited**: it is already applied to the
local dev/test DBs, and the repo rule is to add a new migration, not
edit an applied one. The new file revokes EXECUTE from `anon` and
`authenticated` where those roles exist (guarded DO blocks, so it
runs cleanly on plain local Postgres where the roles do not exist).
`service_role` is deliberately **not** revoked: it bypasses RLS by
design and can already `SELECT` memberships directly, so the function
gives it nothing new. `ap_invoice_app` keeps EXECUTE; the owner keeps
it. The file is idempotent (revoking an unheld grant is a no-op).

### 5.2 Red/green evidence (scratch DB `ap_invoice_gateb_red`)

The scratch DB was built from the 7 pre-P6 migrations, then the
Supabase platform state was simulated (`CREATE ROLE anon /
authenticated / service_role NOLOGIN` + `GRANT EXECUTE ... TO anon,
authenticated, service_role`):

- **RED** (`~/workspace/preflight-final-logs/gate-b/08-revoke-red-green.log`):
  proacl after the simulated defaults —
  `{postgres=X, ap_invoice_app=X, anon=X, authenticated=X,
  service_role=X}` — the exact hosted shape reproduced locally.
- **GREEN** (same log): after applying
  `20261123120001_membership_lookup_revoke_anon.sql` —
  `{postgres=X, ap_invoice_app=X, service_role=X}` — `anon` and
  `authenticated` gone, `ap_invoice_app` retained, `service_role`
  retained by design.
- Scratch roles dropped afterwards (verified: 0 remain).

The committed regression test
(`test_supabase_default_grants_are_revoked_by_corrective_migration`)
repeats this simulation inside the suite: it creates the three roles,
grants EXECUTE, asserts the hosted-shaped ACL, applies the corrective
migration file, and asserts the ACL is `{postgres, ap_invoice_app,
service_role}`. Roles are dropped in a `finally`.

### 5.3 Registration correction — G-B3

P6's report claimed the migration was "registered in all three
hardcoded lists" (`db-migrate.sh` + conftest apply + conftest record).
That was true for those three — but there are **four** lists, and two
were missed:

| List | Had `20261123120000`? | Had `20261123120001`? |
|---|---|---|
| `apps/api/tests/integration/conftest.py` (apply tuple) | Yes | Added here |
| `apps/api/tests/integration/conftest.py` (record tuple) | Yes | Added here |
| `scripts/db-migrate.sh` | Yes | Added here |
| `scripts/migrate-ci.py` | **No** | Added here |
| `scripts/validate-hosted-supabase.sh` | **No** | Added here |

Consequences of the miss, both verified:

- **CI:** `ci.yml:209` runs `migrate-ci.py` against the empty service
  DB, then the E2E smoke job runs `exception-approve.spec.ts`
  ("upload → exception → evidence → approve → ERP post"). Without the
  function, the posting step fails (`function
  public.membership_for_user does not exist`, 42883) — the release
  candidate would fail its own CI smoke gate.
- **Hosted validator:** `validate-hosted-supabase.sh` has a drift
  guard that diffs its list against `db-migrate.sh` and refuses to run
  on mismatch. Before the fix the diff exited 1 (one line missing);
  after the fix it exits 0.

Red/green for the `migrate-ci.py` fix (scratch DB, logs `03`/`04`):

- **RED:** `migrate-ci.py` against the 7-migration scratch DB reported
  "migrations up to date" while `membership_for_user` did not exist
  (count 0, `schema_migrations` 7).
- **GREEN:** after the one-line registration, the same run applied
  `20261123120000`, reported "up to date", function count 1,
  `schema_migrations` 8, proacl
  `{postgres=X, ap_invoice_app=X}`.

### 5.4 Default-privilege semantics verified (CREATE OR REPLACE is safe)

One open question was whether re-applying file 1 could re-grant the
platform roles: if `CREATE OR REPLACE` re-triggered Supabase's
default privileges, a re-run would silently re-expose the function
until file 2 was re-run. Tested in the scratch DB with Supabase-style
defaults installed (`ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN
SCHEMA public GRANT EXECUTE ON FUNCTIONS TO anon, authenticated`):
`CREATE OR REPLACE` of the existing function left the proacl
unchanged at `{postgres=X, ap_invoice_app=X}` — defaults apply at
CREATE, not at CREATE OR REPLACE (log `11-default-privs-check.log`).
The procedure still requires file 2 to be re-run + the ACL re-checked
after any re-application of file 1 (defense in depth), but the
mechanism is confirmed safe. (Defaults were revoked and the scratch
roles dropped afterwards; verified 0 remain.)

### 5.5 What was NOT changed

- The P6 migration file itself is byte-identical (sha256 unchanged).
- No application code was changed. The wrapper and call site needed
  no correction: the binding, the fail-closed `None` handling, and the
  limit check are all correct as written.
- No hosted state was touched (all hosted evidence is read-only
  Management API queries).

## 6. Related HIGH finding — G-B2: `auth_user_by_id` already exposed hosted

The sibling SECURITY DEFINER function `auth_user_by_id` (migration
`20261115130000`) **already carries** `anon` + `authenticated` EXECUTE
on the hosted pilot (proacl verified read-only, §4.3). Through
PostgREST RPC, an unauthenticated caller can pass any user UUID and
receive that user's `(id, email)` — an id/email oracle over
`auth.users`, bypassing the deliberate "no SELECT on auth.users for
the app role" design. (`auth_user_credential`, which returns
`password_hash`, does **not** exist hosted — its creation is guarded
on the stub-only `password_hash` column — so no credential oracle
exists.)

This is **pre-existing, outside Gate B's scope** (the function and its
hosted grants predate this program), so it is **reported, not fixed,
here**. Recommended fix (separate founder-authorized step): a new
migration revoking EXECUTE on `auth_user_by_id` from `anon` and
`authenticated` (same guarded pattern as `20261123120001`), registered
in all four lists, with a regression test and a post-application
proacl re-check. The API's own use (`api/deps.py:71`, as
`ap_invoice_app`) is unaffected by that revoke. The hosted procedure
(§6 of `FINAL_HOSTED_MIGRATION_PROCEDURE.md`) includes a proacl
re-check for both functions so this exposure is at least monitored
until it is fixed.

## 7. Residual risks

- **R-1 (LOW): decider's limit in the refusal message.** When a post
  is refused for exceeding the decider's limit, the 403 message names
  the decider's `approval_limit` to the poster (same tenant,
  approver/admin role). This is the pre-existing message shape from
  main; before P6 it could only fire when poster == decider, now it
  can also fire for an admin poster reading an approver's limit. The
  value is needed to act on the refusal. No fix proposed.
- **R-2 (LOW): the function trusts its caller on tenant binding.** It
  performs no check that the caller belongs to the tenant it is asked
  about. The only caller is the app role, via one call site that binds
  the tenant from the request context — and the app role could already
  read any membership by asserting claims. A future caller must
  preserve the binding; the call-site docstring states it. No fix
  proposed.
- **R-3 (LOW): `service_role` keeps EXECUTE hosted.** Deliberate (see
  §5.1): it bypasses RLS by design and already has direct SELECT.
  If a future hardening pass wants least-privilege uniformity, revoke
  it too — no behaviour in the product depends on it.
- **R-4 (INFO): the function lives in the `public` schema.** That is
  what makes it PostgREST-visible at all. The revoke fix controls
  access with the smallest diff; moving it to a private schema would
  be a larger change (wrapper + grants + migration) for the same
  access outcome. Not proposed.
- **R-5 (INFO): local schema USAGE is not a hosted protection.**
  During testing, a throwaway role with no grants was refused at the
  *schema* level (`permission denied for schema public`) before the
  function ACL was ever consulted — because the test DB's `public`
  schema (dropped + recreated by conftest) carries no PUBLIC USAGE
  grant; only `postgres` and `ap_invoice_app` hold USAGE. That layer
  does **not** exist hosted (PostgREST needs PUBLIC USAGE on the
  schema), so it must never be cited as protection for the function
  on the pilot: the function-level revoke (G-B1 fix) is the only
  hosted control. The regression test grants the throwaway role
  schema USAGE first, so it genuinely pins the function ACL.

## 8. Adversarial test results

New suite `apps/api/tests/integration/test_gateb_membership_lookup.py`
(14 tests, all as the restricted app role unless stated) plus the
affected integration suites. Logs:
`~/workspace/preflight-final-logs/gate-b/09-gateb-tests.log` (combined
run), `12-gateb-rerun.log`, `13-gateb-rerun2.log` (re-runs).

| Run | Result |
|---|---|
| Combined focused run: Gate B (14) + P6 (3) + ERP posting (11) | **27 passed, 1 failed** in 157.94 s. The single failure was test-only (see below); no application code failed. |
| Gate B file re-run after the test fix | **14 passed, 0 failed** in 83.60 s, exit 0. |
| P6 baseline (before any Gate B change) | **3 passed** in 38.49 s — the harness and the P6-01 fix behave as recorded. |
| RED demonstration (migration absent) | Scratch DB with the 7 pre-P6 migrations: `repo.get_membership_for_user` raises `UndefinedFunction` (42883) — the tests genuinely exercise the function (log `02-red-demo.log`). |
| RED/GREEN for the G-B1 correction | Simulated Supabase defaults on the scratch DB: ACL `{postgres, ap_invoice_app, anon, authenticated, service_role}` (RED, the hosted shape) → after `20261123120001` → `{postgres, ap_invoice_app, service_role}` (GREEN; log `08-revoke-red-green.log`). |
| RED/GREEN for the G-B3 registration fix | `migrate-ci.py` on the 7-migration scratch DB reported "up to date" with the function absent (RED; log `03`) → after registration it applied `20261123120000`, function present, 8 recorded (GREEN; log `04`). Drift-guard diff: exit 1 before, exit 0 after. |
| Idempotency | Both new files re-apply cleanly to the scratch DB; proacl unchanged afterwards. |
| Default-privilege semantics | With Supabase-style default privileges installed, `CREATE OR REPLACE` of the existing function did **not** re-grant `anon`/`authenticated` (log `11-default-privs-check.log`). |
| Lint | `ruff check` + `ruff format --check` clean on the new test file and `conftest.py`; `mypy src` clean (42 files). `mypy` on test files reports pre-existing untyped-def noise (same class on `test_p6_security.py`: 252 errors) — test files are untyped by repo convention; the Makefile gate covers `src` only. One pre-existing `EXE001` on `scripts/migrate-ci.py` (shebang, file not executable) predates this branch; not changed. |

The 14 Gate B tests and what each pins:

1. `test_cross_user_lookup_returns_exact_role_and_limit` — viewer-context
   caller reads the approver's pair: exactly one row, exactly the two
   declared columns, limit `500000.00`.
2. `test_wrapper_returns_decider_membership_for_non_decider_poster` —
   `repo.get_membership_for_user` mirrors the function.
3. `test_wrapper_returns_none_for_missing_membership` — mismatched
   pair / unknown user / unknown tenant → `None` (fail closed).
4. `test_foreign_tenant_pair_returns_only_that_pair` — the other
   tenant's pair is readable, the demo pair for the same user is not;
   no listing shape exists.
5. `test_null_and_nonexistent_inputs_return_no_rows` — NULLs and
   unknown UUIDs → zero rows, never an error row.
6. `test_malformed_and_injection_shaped_arguments_rejected` — garbage
   and `' OR '1'='1` strings fail at parameter binding (`invalid input
   syntax for type uuid`).
7. `test_repeated_invocation_is_stable_and_side_effect_free` — five
   identical calls, same answer; memberships table and audit log
   byte-identical afterwards.
8. `test_function_catalog_entry_is_narrow` — owner `postgres`,
   SECURITY DEFINER, STABLE, `search_path=public` in `proconfig`.
9. `test_execute_granted_only_to_owner_and_app_role` — local proacl is
   exactly `{postgres, ap_invoice_app}`; no PUBLIC entry.
10. `test_supabase_default_grants_are_revoked_by_corrective_migration`
    — simulated hosted grants, then the corrective migration file,
    then ACL `{postgres, ap_invoice_app, service_role}`.
11. `test_role_without_execute_cannot_call_function` — a throwaway
    role (with schema USAGE granted so the denial is genuinely at the
    function) gets `permission denied for function
    membership_for_user`; role dropped in a `finally` (verified: no
    residue in `pg_roles`).
12. `test_app_role_is_not_superuser_and_cannot_bypass_rls` —
    `ap_invoice_app` is not superuser and has no BYPASSRLS.
13. `test_plain_select_still_enforces_rls_for_same_caller` — the same
    caller sees zero rows for another user and exactly its own row via
    plain SELECT: the function is the sole, narrow bypass.
14. `test_post_uses_deciders_current_limit_not_posters` — end-to-end:
    lowering the *decider's* limit after approval blocks an *admin*
    post with `APPROVAL_LIMIT_EXCEEDED`.

**The one failure, and why it was test-only.** In the combined run,
test 11 failed with `permission denied for schema public`: the test
DB's `public` schema (dropped + recreated by conftest) carries no
PUBLIC USAGE grant, so the throwaway role was refused before the
function ACL was consulted. The fix grants the role schema USAGE first
so the denial is genuinely at the function — the re-run then failed
in the `finally` (`DROP ROLE` blocked by the granted USAGE), fixed by
revoking USAGE before dropping. Final re-run: 14/14 green. The
incident is recorded as residual R-5 (§7): the local schema-USAGE
layer does not exist hosted and must never be cited as protection
there.
