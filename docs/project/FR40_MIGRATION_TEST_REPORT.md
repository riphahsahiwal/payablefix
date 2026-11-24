**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. Hosted application has since been authorized (FR-41 (a) + FR-39 (Path H scope), ~06:29 PKT), executed (~06:32–06:36 PKT), and verified (~06:36–06:38 PKT).

---

# FR-40 Migration Test Report

**Workstream:** FR-40 (P0), PayableFix security-first final completion.
**Branch:** `work/fr40-hotfix` (from `60e6e4e`, tree `d5db9edd…`).
**Migration under test:**
`supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql`
(sha256 `f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481`).
**Test file:**
`apps/api/tests/integration/test_fr40_auth_user_by_id.py` (360 lines,
10 tests).
**Logs:** `~/workspace/fr40-final-logs/fr40/` (numbered, full logs to
files; no `cmd | tail` was used as evidence).
**Wave 4 (FINALDOCS, 2026-11-24):** updated in place on
`work/fr40-finaldocs` — Wave 3 battery + MIG4 sequence evidence
added as §9. No test was re-run in Wave 4 (Rule B: the battery is
done).

## 1. TDD red-green record

| Run | Log | Result | Meaning |
|---|---|---|---|
| RED (before the migration existed) | `04-fr40-tests-red.log` | **2 failed, 8 passed, exit 1, 199.49s** | The two migration-dependent tests failed with `FileNotFoundError` for `20261123120002_auth_user_by_id_revoke_anon.sql` (the missing feature). The other 8 passed, pinning pre-fix local state. |
| GREEN (after migration + 4-list registration) | `07-fr40-tests-green.log` | **10 passed, 0 failed, exit 0, 28.40s** | All 10 tests pass. 4 warnings: pre-existing `InsecureKeyLengthWarning` (25-byte dev JWT secret — P6-known, unrelated). |
| GREEN re-run (after the ruff import fix) | `07b-fr40-tests-green-rerun.log` | **10 passed, 0 failed, exit 0, 76.79s** | Final file state (unused-import removal) re-verified green. |

## 2. RED→GREEN privilege demo (scratch DB, Gate B log-08 pattern)

Log `06-revoke-red-green.log` (`fr40_red_green_demo.sh`).
Scratch DB `fr40_scratch`, all 9 migrations applied, Supabase
platform roles simulated (transient `anon` / `authenticated` /
`service_role` + explicit grants; the shared `ap_invoice_app` role
was used as-is and never dropped/recreated):

* **RED proacl:**
  `{postgres=X/postgres,ap_invoice_app=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres}`
  — exactly the hosted set.
* **RED live proof:** simulated `anon` called the function and
  received the synthetic MCP service user's row
  (`90000000-…-000000000001 | mcp-service@ap-invoice.internal`) —
  the oracle mechanism reproduced locally.
* Applied `20261123120002`.
* **GREEN proacl:**
  `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}`.
* **GREEN live proof:** simulated `anon` and `authenticated` both
  refused with `permission denied for function auth_user_by_id`;
  the app-role lookup still returns the row.
* Cleanup removed the scratch DB and the transient roles only; the
  shared `ap_invoice_app` role was never touched (an early version
  of the demo script tried to drop/recreate it, failed safely —
  `DROP ROLE` refused because the role owns objects in the dev/test
  DBs — and was fixed before any green run; see §5).

## 3. Hosted-state standalone check

Log `06b-hosted-state-demo.log` (`fr40_hosted_state_demo.sh`).
Scratch DB built from exactly the 6 hosted migrations (auth stub
applied first only as the local stand-in for GoTrue's
natively-present auth schema — v1 has FKs to `auth.users` and
policies calling `auth.uid()`):

* `auth_user_by_id` present (count 1); `membership_for_user`
  absent (count 0) — the hosted state, reproduced.
* Simulated 5-grantee proacl → applied ONLY `20261123120002`
  (no `20261123120000/01`) → **APPLY OK** → proacl
  `{postgres, ap_invoice_app, service_role}` → anon refused with
  `permission denied`.
* **Proves the fix does not depend on the unapplied
  `20261123120000/01` migrations** and is standalone-deployable on
  the current hosted schema (see the package doc, Appendix A).

## 4. What the FR-40 suite proves (10 tests)

1. Catalog entry is narrow: owner `postgres`, SECURITY DEFINER,
   STABLE, `search_path=auth, public` pinned, returns
   `TABLE(id uuid, email text)`.
2. proacl is exactly `{postgres, ap_invoice_app}` locally (and
   `{postgres, ap_invoice_app, service_role}` in the simulated-hosted
   state); no PUBLIC entry; no `anon`/`authenticated` entry.
3. A role without EXECUTE is refused live
   (`permission denied for function auth_user_by_id`).
4. Simulated hosted grants are revoked by the migration (RED proacl
   with anon/authenticated + live anon call succeeding → GREEN proacl
   + live anon/authenticated calls refused).
5. The migration is idempotent (applied twice; ACL unchanged).
6. The app-role lookup still works (known user, cross-user by id);
   unknown/NULL ids return zero rows.
7. At most one row per call; the function cannot list users.
8. Malformed/injection-shaped arguments are rejected at UUID binding.
9. Stub login still works and `/auth/me` still resolves the user +
   memberships; no-token requests still 401.
10. A token for a nonexistent user still 401s (fail-closed
    `_load_user` preserved).

## 5. Regression evidence

| Suite | Log | Result |
|---|---|---|
| Focused batch (RLS, Gate B, security, session, auth): `test_rls_app_role.py`, `test_gateb_membership_lookup.py`, `test_rls.py`, `test_security.py`, `test_session_security.py`, `test_p6_security.py`, `test_auth_supabase.py`, `test_login_timing_n06.py`, `test_p6_security.py` (unit), `test_supabase_auth.py` (unit) | `08-regression-focused.log` | **81 passed, 0 failed, 189.71s** |
| Full API suite (`pytest -q`, 513 collected) | `09-full-api-suite.log` | **510 passed, 3 skipped, 0 failed, 1423.09s (23:43)** |
| Skip check (`-rs` on the three skip-capable files) | `09b-skip-check.log` | **35 passed, 3 skipped**: paddleocr not installed, tesseract binary not installed (`which tesseract` confirms absent — wiped by the VM replacements during this task), live hosted-bucket test (always skipped). All pre-existing/environmental; none related to this change. Baseline on `60e6e4e` was 501 passed / 2 skipped (Gate G2); the delta is exactly this workstream's 10 new tests (+9 passed, +1 skipped — the extra skip is the tesseract test, which passed in Gate G2 when the binary existed). |
| E2E auth specs (`login.spec.ts`, `session-expiry.spec.ts`, `session-security.spec.ts`) — first run | `11-e2e-auth.log` | **11 passed, 6 failed, 8.9m** — transient under VM load (see §6). |
| E2E auth specs — clean re-run, identical code + DB state | `11b-e2e-auth-rerun.log` | **17 passed, 0 failed, 7.8m** |
| Ruff (`ruff check` new test file + `migrate-ci.py`, and repo-wide `src` + `tests`) | `10-ruff.log` | Clean (one unused import `DEMO_TENANT` found and fixed; re-verified clean). `ruff format` clean. |
| mypy (42 source files) | — | **No issues found** |

## 6. The first E2E run's 6 failures — transient, not a regression

First-run failures (log `11-e2e-auth.log`):

* 4× `Target page, context or browser has been closed` — the
  Chromium process died mid-test (session-security :53, :84, :104;
  session-expiry :92).
* 2× 10s Playwright timeouts on a heavily loaded VM —
  `session-expiry.spec.ts:68` (page stayed on `/exceptions`
  instead of redirecting to `/login` within 10s) and
  `login.spec.ts:4` (Dashboard heading not found within 10s;
  the page still showed the login brand heading).

Evidence against a regression:

* The same three files, re-run with identical code and DB state,
  passed 17/17 — including all 6 previously-failed tests.
* No API 500, `permission denied`, or traceback appears in the
  first run's server log; the only ERROR lines are Chromium's
  dbus noise (no system bus in this VM).
* 11 tests passed in the first run, including sign-in flows
  ("approver and viewer can sign in", "expired token on a
  protected route redirects", "sign out returns to the login
  page") — the auth path the migration could affect works.
* The API-level evidence is green throughout (510/3 full suite;
  81/0 focused; 10/10 FR-40).

## 7. Environment incidents during this workstream

* **Two VM replacements** (both wiped apt PostgreSQL + the
  `postgres` OS user; data dirs survived at uid 103:105).
  Recovered per `~/AGENTS.md`: recreated `postgres` (uid 103 /
  gid 105, matching all surviving data dirs — live check showed
  PactScope's `.pgdata` is 103:105 too, so the standing "pins
  uid 999" note is stale), waited for the apt replay / sibling
  `apt-get update`, verified postgresql-16 16.15 installed, system
  cluster `16/main` present but DOWN (no 5432 shadowing),
  `bash scripts/db-start.sh` exit 0. Logs `05-db-recovery.log`,
  `05b-apt-reinstall.log`, `05c-db-recovery2.log`. Sibling clusters
  (PactScope, p0-test-db) were never touched.
* **Runtime restart** killed the queued demo+GREEN flock job
  (`proc_3df55a9bc82f`) before it acquired the lock — no partial
  effects (no logs existed); the job was re-queued and completed
  green.
* **Test-lock queue:** waits of up to ~70 min behind sibling FR-40
  workstreams (fin, erp) running large batches; serialization held
  throughout (all pytest/E2E runs under
  `flock ~/workspace/fr40-test-lock`).
* **Demo script defect (found by its own output, fixed before any
  green run):** the first version tried to `DROP ROLE
  ap_invoice_app` — refused by Postgres (role owns objects in the
  dev/test DBs), which aborted the role setup and made the RED half
  vacuous. Fixed to use the existing shared role (grant only) and
  to clean up only transient roles; the corrected demo reproduces
  RED faithfully (§2).

## 8. What was NOT tested (and why)

* **Live anonymous PostgREST RPC call against hosted** — not
  authorized (no separate authorization exists for a live-function
  invocation through unauthenticated endpoints). The grant,
  SECURITY DEFINER context, public schema and published anon key
  are verified; the final HTTP call is the one unverified link.
  Exploitability is therefore NOT claimed as demonstrated.
* **Hosted migration application** — not authorized (FR-40 hosted
  application + FR-39 channel still owed). Local application is
  verified three ways: conftest rebuild, `db-migrate.sh` via the
  E2E setup (dev DB), and the scratch-DB demos.
* **Web vitest / production build** — no web code changed; the
  change is one SQL migration + one API test file + four one-line
  list registrations. `mypy` + `ruff` cover the touched Python;
  the migration is exercised by every suite above.

---

## 9. Wave 3 battery + MIG4 sequence evidence (FINALDOCS, 2026-11-24)

No test was re-run in Wave 4 (Rule B: the battery is done). This
section records the evidence produced after this report was written,
so the FR-40 test record is complete on the final candidate.

### 9.1 Wave 3 mandatory final battery — on the exact tree `4d21cad` / `e4ba3cde…`

Full record: `FINAL_INTEGRATION_RECORD.md` (§5–§6); logs
`~/workspace/fr40-final-logs/final/`. The battery ran on the exact
final tree (verified at the head of the E2E and Docker-build logs).

| Item | Result on `4d21cad` |
|---|---|
| API suite | **511 passed / 3 skipped / 0 failed** (42:47, exit 0; 514 collected). Run 1 INTERRUPTED (SIGTERM, VM replacement ~19:59 UTC, ~42% + 14 dots, 0 failures) — not a failure; the clean rerun is the result. Delta vs this report's 510/3/0 on `533d318`: +1 passed = the new GAPS2 monitoring test (8→9). The 10 FR-40 tests are inside the 511. |
| Web | vitest **145/145**; tsc 0; ESLint 0; `pnpm build` exit 0, 11 routes. |
| E2E (full suite) | **57/57** (16.9m, exit 0, clean rerun). Run 1 INTERRUPTED (SIGTERM, second VM replacement ~21:50 UTC; at kill 41 passed / 4 failed / 12 never ran — all 4 failures were timeouts under environment slowness; all 4 passed on rerun). |
| Ruff / mypy / secret scan / pip-audit | All exit 0 / clean (see the package addendum). |
| npm audit | **BLOCKED** (403 `policy_denied`, exit 1) — never a PASS. |
| Docker (buildah) | Build exit 0; fail-closed exit 1 + guard; healthy `/health` with `schema_version` = `20261123120002…`; monitoring live ACCEPT + controls; app role confirmed. |
| Migration compatibility | All **10 migrations** clean in order on an empty scratch DB; re-run idempotent; `schema_migrations` = 10 rows. |
| Backup + restore drills | Both PASS (21 tables; audit chain intact 137 events; RLS ALL PASS). Local synthetic data only. |
| Hotfix rollback (Phase 16) | **PASS — RED → GREEN → RED → GREEN** (see §9.3). |

### 9.2 MIG4 sequence evidence — the migration order, proven live

Source: `FINAL_MIGRATION_INVENTORY.md` (MIG4, `e171eb9`), §3/§7;
logs `~/workspace/fr40-final-logs/mig4/`.

- **Sequence script (82 checks): 82 PASS / 0 FAIL, exit 0**
  (`02-sequence.log`). Fresh scratch DBs, hosted platform default
  privileges set per-database before any migration ran, so RED
  grants arose at CREATE time from `pg_default_acl` exactly as on
  hosted. Base `auth_user_by_id` RED proacl byte-identical to the
  fresh hosted value; live `anon` call returned the synthetic
  user's email (RED demo). After `00`: `membership_for_user` RED,
  live `anon`/`authenticated` returned the decider's
  `(approver, 500000)`. After `01` and `02`: both GREEN
  `{postgres, ap_invoice_app, service_role}`; live `anon` /
  `authenticated` → `42501`. Idempotent on re-apply.
- **FR-40 + Gate B suites together: 24 passed / 0 failed, 75.84s**
  (`03-fr40-gateb-suites.log`).
- **Focused regression rerun: 67 passed / 0 failed, 455.71s**
  (`04b-focused-regression-rerun.log`). Note: the FIRST focused run
  showed 36 passed / 31 errors — every error was a sibling
  workstream rebuilding `ap_invoice_test` mid-run under a different
  lock file (the two-lock-file coordination gap, runbook Appendix A
  A-12). The rerun, held under BOTH locks, passed 67/67 with no
  errors. The first run's errors were environmental, not product
  failures, and are not counted as a result.
- **MIG4-02 (proven live, three times):** the revoke migrations
  assume the function exists — `01` without `00`, or `02` with
  `auth_user_by_id` dropped, fails `42883`. This report's §3 wording
  ("applies cleanly after 20261123120001, on any DB") is narrowed
  accordingly: it applies cleanly on any DB **where the target
  function already exists (i.e. after its creating migration, in
  order)**. Restore after a DROP must re-apply the creating
  migration first (`20261115130000` for `auth_user_by_id`; `00` for
  `membership_for_user`), then the revoke — verified live in MIG4 §3.

### 9.3 Phase 16 rollback — RED → GREEN → RED → GREEN (summary)

Log `~/workspace/fr40-final-logs/final/09-phase16-rollback.log`;
full table in `FINAL_INTEGRATION_RECORD.md` §6. Scratch DB built
from the 6 hosted migrations (auth stub as scaffolding only, NOT
recorded); platform roles simulated with the hosted default grants;
synthetic user so the oracle call had data to return.

- RED baseline: proacl the exact 5-grantee set; anon oracle call
  SUCCEEDS (vulnerability reproduced on synthetic data).
- Apply `20261123120002`: proacl the exact 3-grantee set;
  `schema_migrations` = 7 rows; anon REFUSED (`permission denied`);
  intended caller `ap_invoice_app` still succeeds.
- Backout (DROP function + DELETE tracker row, then re-create from
  `20261115130000` + re-grant platform defaults): proacl the exact
  5-grantee set again; anon SUCCEEDS again (RED restored).
- Re-apply `20261123120002`: proacl the exact 3-grantee set again;
  anon REFUSED again.

**Verdict: PASS.** (The runbook's operational backout (§H5) is the
one-statement re-grant and reaches the same RED end state without
dropping the function; the DROP-function backout verified here is
the Phase 16 procedure.)
