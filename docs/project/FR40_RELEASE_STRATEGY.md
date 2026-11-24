**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. Strategy A's Path H has since been executed (FR-41 (a) + FR-39 (Path H scope) given ~06:29 PKT; applied ~06:32–06:36 PKT). Path R remains NO-GO.

---

# FR-40 Release Strategy — standalone hotfix (A) vs broader release (B)

**Workstream:** RUNBOOK, PayableFix security-first final completion (Phases 3 + 5).
**Date:** 2026-11-23. **Branch:** `work/fr40-runbook` (from `work/preflight-final-docs`
@ `134c619`, with `work/fr40-gaps` @ `8f4ca03` merged in as `b7d2332`).
**Status:** DECISION DOCUMENT — recommends; authorizes nothing. No merge, deploy,
publish, spend, or hosted change follows from this file alone.

**Founder position (verbatim substance, 2026-11-23 20:28 PKT):** NO-GO for the broader
release ACCEPTED. FR-40 prepare-locally APPROVED; apply-hosted NOT yet authorized.
Founder preference is a narrow standalone security correction **IF independently
deployable and verifiable without disrupting existing authentication**. That
preference is NOT authorization to execute the hosted change.

## 0. Recommendation

**Recommend Strategy A — the standalone FR-40 security hotfix — as the safer
approach, subject to the two outstanding authorizations (FR-41 + FR-39).**

Strategy A closes the live unauthenticated id/email oracle on `auth_user_by_id`
with the smallest possible hosted change (one additive SQL migration, zero code
change, zero deploy, zero publish, zero spend), verified in minutes by a proacl
read-back, with a one-statement backout. Strategy B remains the only vehicle for
everything else in the release (P6-01, P7, P10, OCR F-1, docker-smoke, G-B1), but
coupling this fix to it leaves the oracle live for as long as the broader release
is held — the release is held for reasons unrelated to this fix, and its own
blockers (FR-34, hosted CI, FR-01/FR-04) are not close to clearing.

This recommendation is conditional, not a GO: **Path H verdict is NO-GO until
FR-41 (a) and the FR-39 channel are both given** (see §5 and the updated
`FINAL_RELEASE_GO_NO_GO.md`). "Safer" means smaller blast radius and faster
exposure reduction — it does not mean "authorized".

## 1. What the fix is (both strategies share this)

- **Finding (HIGH confidence, G-B2):** `public.auth_user_by_id(p_id uuid)` —
  SECURITY DEFINER, owner `postgres`, returns `(id, email)` from `auth.users` for
  an exact UUID — carries EXECUTE for `anon` and `authenticated` on the hosted
  pilot (`ap-invoice-pilot`, `aizmwpvdherbyuznpzur`), proacl verified read-only
  2026-11-23: `{postgres, anon, authenticated, service_role, ap_invoice_app}`.
  With the anon key published in the hosted site's JS bundle, any unauthenticated
  caller can resolve the email of any UUID they know. One email per call, no dump,
  no password data — but an unauthenticated identity-disclosure oracle on a
  production pilot. The end-to-end anonymous RPC call was NOT executed by any
  workstream (no authorization for a live-function invocation through
  unauthenticated endpoints); exploitability is not claimed as demonstrated. The
  grant itself is the verified HIGH-confidence finding.
- **Correction:** one additive migration,
  `supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql` (54 lines,
  sha256 `f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481`),
  revoking EXECUTE from `anon` and `authenticated` where those roles exist
  (guarded for plain local Postgres). `service_role` deliberately retained;
  `ap_invoice_app` retains EXECUTE; no PUBLIC grant exists to revoke; no
  SECURITY DEFINER / search_path / ownership change; no `ALTER DEFAULT PRIVILEGES`.
- **Prepared on:** `work/fr40-hotfix` @ `533d318` (tree `77d565a6…`, parent
  `60e6e4e`). Full package: `docs/project/FR40_SECURITY_HOTFIX_PACKAGE.md`
  (479 lines) + `FR40_FUNCTION_PRIVILEGE_AUDIT.md` + `FR40_MIGRATION_TEST_REPORT.md`.
- **Local evidence on that tree:** full API suite **510 passed / 3 skipped /
  0 failed** (23:43; delta vs Gate G2's 501/2/0 is exactly this workstream's 10 new
  tests: +9 passed, +1 skipped — the 3 skips are pre-existing/environmental);
  E2E auth specs **17/17** on clean re-run (first run 11/6 failed on transient VM
  load — Chromium process deaths and 10 s Playwright timeouts — no API 500 or
  permission error in the server log); FR-40 suite **10/10** with RED→GREEN proacl
  demo and idempotency check; hosted-state standalone demo on a scratch DB built
  from exactly the 6 hosted migrations (fix applies, `membership_for_user` absent,
  anon refused after).
- **What the fix does NOT do:** it does not close G-B1 (`membership_for_user`
  oracle — fixed in-tree by `20261123120001` but NOT applied hosted); it does not
  substitute for the broader release; it does not lift the hold (FR-05); it does
  not change any financial data.

## 2. Dependency analysis (verified by this workstream, not taken on trust)

Each claim below was re-verified by the RUNBOOK workstream against the repo
(`git grep` / `git show` on `23d622d`, `60e6e4e`, `533d318`); sources are cited
so the coordinator can re-check them in one pass.

### 2.1 The hosted app never calls the function

- The only production caller in `apps/api/src` on every tree checked
  (`23d622d`, `60e6e4e`, `533d318`) is `api/deps.py::_load_user`, and only on the
  stub-provider path: it calls `public.auth_user_by_id` **only when the verified
  token carries no email** (`email is None`). With `auth_provider=supabase` the
  email comes from the token (`deps.py:117-118`) and the function is never called.
- `render.yaml` (all three trees): `AUTH_PROVIDER` value is `supabase`
  (`render.yaml:25-26`). The hosted Render backend therefore never calls it.
- No caller in the web app (zero `.from(` / `.rpc(` hits in `apps/web/src`,
  `lib`, `app` per the hotfix audit), none in the MCP server, none in any RLS
  policy, none in Supabase Auth (GoTrue has no dependency on this app-defined
  function; `auth.uid()` is a separate Supabase-native function).
- Login, logout, token refresh: login is Supabase Auth (GoTrue); logout and
  token refresh have **no server endpoint in this codebase at all** — they are
  supabase-js client operations in the browser (zero `logout` / `refresh`
  identifiers in `apps/api/src`). Revoking two EXECUTE grants cannot break them.
- **Consequence:** revoking `anon` / `authenticated` EXECUTE has zero
  authentication disruption by construction — there is no code path in the
  hosted app that invokes the function as those roles. The only production caller
  (`ap_invoice_app`, stub path only) keeps its grant, proven by the test suite.

### 2.2 The migration does not depend on the unapplied migrations

- `20261123120002` references **only** `public.auth_user_by_id(uuid)`. It
  contains zero references to `membership_for_user` (verified: `grep -c` = 0).
- `auth_user_by_id` exists hosted today: created 2026-11-15 by
  `20261115130000_force_rls_app_role.sql` (applied hosted, recorded in hosted
  `schema_migrations`).
- `20261123120000` (creates `membership_for_user`) and `20261123120001`
  (revokes on it) are **not applied hosted** and are not referenced by the fix.
  The hotfix workstream proved applicability on the current hosted state: a
  scratch DB built from exactly the 6 hosted migrations — `auth_user_by_id`
  present (count 1), `membership_for_user` absent (count 0), simulated 5-grantee
  proacl → fix applied OK → `{postgres, ap_invoice_app, service_role}` + anon
  refused (log `06b-hosted-state-demo.log`).
- **Wording trap (recorded, not silently fixed):** the migration file's header
  comment says it "applies cleanly after 20261123120001". That is a sequencing
  note from its branch of origin, **not a dependency and not a precondition**.
  Do not treat it as one. The file must never be edited to "fix" the comment —
  its sha256 (`f92eceea…`) is the pinned identity.
- The new test suite (`test_fr40_auth_user_by_id.py`, 360 lines) has no
  functional dependency on `20261123120000/01` either: its only mentions of them
  are two comment lines citing Gate B's reasoning. It imports only
  `ap_invoice.db`, the conftest fixtures, `psycopg`, and `pytest`.

### 2.3 The standalone repo tree exists and is verified (scratch)

Merging `work/fr40-hotfix` into `main` would be a serious error: `533d318`'s
parent is `60e6e4e`, which is not an ancestor of `main` — a merge would drag the
entire broader release (~118 commits) onto `main` under the guise of a hotfix.
**NEVER `git merge work/fr40-hotfix` into `main`.**

The correct repo form of the standalone hotfix is a cherry-pick of the single
commit `533d318` onto `main` @ `23d622d`. This workstream performed that
cherry-pick in a scratch worktree
(`~/workspace/ap-invoice-exception-agent-worktrees/fr40-scratch-cherrypick/`):

- Result: **CONFLICT in 4 files** — the migration-registration lists
  (`scripts/db-migrate.sh`, `scripts/migrate-ci.py`,
  `scripts/validate-hosted-supabase.sh`, `apps/api/tests/integration/conftest.py`
  × 2 regions). The migration file, the test file, and the 3 docs applied
  cleanly. The conflicts are expected: `main`'s lists have 7 entries, the
  hotfix's have 10.
- Resolution rule (deterministic): keep `main`'s 7-entry lists and add **only**
  the `20261123120002` line. `20261123120000/01` must NOT leak into the
  standalone tree — they belong to the broader release only.
- **Resolved tree: `d0df86b99aaf96ac22c43ae8033b75c51ef26256`** (9 files, +1239
  vs `main` — the same file set as commit `533d318`). Drift guard:
  validator list vs `db-migrate.sh` list identical. Migration file byte-identical
  to `533d318` (sha256 `f92eceea…`). `20261123120000/01` count 0 in all four
  lists. `membership_for_user`: doc mentions only, zero code references.
- **Tests on the resolved tree: 10/10 passed** (47.42 s, 4 pre-existing
  `InsecureKeyLengthWarning` warnings about the 25-byte dev JWT secret;
  log `~/workspace/fr40-final-logs/runbook/03-fr40-tests-resolved-tree-clean.log`).
- **Correction to this workstream's own first attempt:** the first regex-based
  resolution was buggy (an unanchored `<<< HEAD` pattern left a `<<<<` prefix on
  each inserted line; `bash -n` failed). It was fixed, syntax-checked (`bash -n`
  + `py_compile` pass), and the first tree hash it produced
  (`e272e342a7b6722a38e1158e26f3e2ddd491c476`) is **VOID** — a corrupted tree that
  must never be cited. The correct hash is `d0df86b9…` above. Full record:
  `~/workspace/fr40-final-logs/runbook/01-scratch-cherrypick-resolution.log`.
- **Two failed runs before the clean one, both explained (not hidden):** the
  first full-file run went 9/10 (the 1 failure was the test's own `finally`-block
  `DROP ROLE "anon"` teardown, AFTER every test-body assertion had passed —
  RED→GREEN proacl, live anon call, GREEN proacl, live refusals all green); the
  second attempt errored 10/10 at session setup (`DuplicateSchema: schema
  "public" already exists`). Cause in both cases: the sibling MIG4 workstream
  was running the **same test files** against the **same shared test DB** at the
  same time, under a **different lock file** (`~/workspace/fr40-test-lock` vs the
  program's `~/workspace/preflight-test-lock`) — the two locks do not serialize
  against each other. The clean 10/10 re-run was done after MIG4's same-file
  batch finished. Lock-file divergence is a coordination finding for the
  coordinator (see §6); it is not a product defect and not a defect in the
  resolved tree.
- **Status of the resolved tree:** scratch only — staged, `git write-tree`,
  **no commit, no branch, no push**. It is reproducible exactly by the recorded
  steps. Publishing it as a branch is a coordinator decision, not taken here.
  Path H **execution** needs no repo tree at all (hosted SQL only, §3); the
  resolved tree exists for the repo-reconciliation step (§4).

### 2.4 Backout is one statement, and it restores the oracle

```sql
GRANT EXECUTE ON FUNCTION public.auth_user_by_id(uuid) TO anon, authenticated;
```

Plus deleting the tracking row, so a later re-apply is not skipped:

```sql
DELETE FROM public.schema_migrations
WHERE filename = '20261123120002_auth_user_by_id_revoke_anon.sql';
```

No data migration, no code change, no redeploy. Backout restores the pre-fix
ACL byte-for-byte — which means it **restores the vulnerability**. Back out
only if a legitimate caller is discovered failing with `permission denied for
function auth_user_by_id` after the migration (none is known). The old backend
does not need the grants, so backout is never needed for a code rollback. If
the migration itself fails mid-apply, the ACL is unchanged (revokes are atomic
per statement) — re-run the file; it is idempotent. No backup/restore is
required for this change (no data is modified; only a function ACL). The
standing hosted backup gate (FR-01) is unaffected either way.

### 2.5 What "independently verifiable" means here

In minutes, without any deploy: (a) pre-check proacl shows the 5-grantee set
(already recorded); (b) apply the file; (c) post-check proacl shows
`{postgres, ap_invoice_app, service_role}`; (d) hosted smoke — Supabase login
as a pilot user, `/auth/me` 200, one read-only API call, no `permission denied`
in the Render log, no new 500s. Any deviation is visible immediately, before
any user impact. Verification is by read-back, never by trusting the REVOKE
text alone (Gate B pattern).

## 3. Strategy A — standalone security hotfix (RECOMMENDED)

| Dimension | Strategy A |
|---|---|
| Change surface | **One migration file** (`20261123120002`, 54 lines). Zero code, zero workflow, zero config change. |
| Hosted actions | **One SQL application** through the FR-39 channel (SQL Editor, Option A — the channel Gate B verified as working as written). No merge, no Render redeploy, no Netlify publish, no build. |
| Cost | **$0, 0 Netlify credits.** No spend of any kind. |
| Exposure reduction | **Immediate on application.** The oracle closes the moment the REVOKE commits; verification is a proacl read-back minutes later. |
| Auth disruption | **Zero by construction** (§2.1). Hosted app never calls the function; logout/refresh are client-side; the only caller keeps its grant. |
| Rollback | **One statement** (§2.4) + tracking-row delete. No deploy rollback, no Git revert chain. |
| Test evidence | Full API **510/3/0** on `533d318`; FR-40 suite **10/10**; E2E auth **17/17**; **10/10** on the resolved standalone tree `d0df86b9…`. (Full 57/57 E2E was NOT re-run on `533d318` — only the 3 auth specs. Immaterial for Path H execution, which ships no code; material for any future FR-02 tree that includes the fix — see §4.) |
| /health after | **Unchanged: `v1+v2-applied`.** Path H ships no code, so the RC-3 `/health` heuristic still reports the pre-B-04 value. An operator expecting `20261123120002` in `/health` would wrongly declare failure. The `02` expectation lives in `schema_migrations` + proacl **only**. |
| Monitoring probe | **Keeps passing.** `monitoring.yml` on `main` asserts `v1+v2-applied`; that is still what `/health` returns. No monitoring change. |
| CI gate | **None for execution** — no code ships, nothing merges. (If the reconciliation cherry-pick is later merged to `main`, the standard post-merge CI gate applies to that merge SHA; see §4.) |
| What stays open | **G-B1** (`membership_for_user` oracle — fixed in-tree by `20261123120001`, not applied hosted). The broader release, the hold, FR-01/FR-04, FR-34, hosted CI — all unaffected and still open. |
| Risks | (1) Hosted DB write without a deploy safety net — mitigated by the one-statement backout + proacl read-back + the fact that no caller depends on the revoked grants. (2) Repo/hosted drift if the migration is applied hosted but never merged to `main` — mitigated by §4 (reconciliation is a named, separately-authorized step, not an afterthought). (3) A future or undocumented caller invoking the function as `anon`/`authenticated` would get `permission denied` — none exists in the repo, in RLS policies, or in Supabase Auth (verified by grep + hosted metadata). (4) The migration's header comment ("applies cleanly after 20261123120001") could mislead an operator into waiting for the broader release — corrected in §2.2 and in the runbook; the file itself is never edited. |
| Authorizations needed | **FR-41 (a)** — apply the prepared hotfix hosted — **and the FR-39 channel decision**. Both outstanding. Nothing else. |

### Exact founder authorization wording (Path H)

```
FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check
```

```
FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check
```

FR-39 as written in the register covers BOTH migrations (`00` + `01`) for the
broader release. For Path H the founder must scope it explicitly to `02` only,
or give the channel choice separately — the channel choice does not itself
authorize the application, and the application authorization (FR-41) does not
itself pick the channel. Do not bundle either into FR-02, FR-05, or a generic
"ship it".

## 4. Strategy B — include FR-40 in the broader release (NOT RECOMMENDED for this fix)

| Dimension | Strategy B |
|---|---|
| Change surface | The full release tree `60e6e4e` (226 files vs `main`, +38,813/−866) **plus** the FR-40 migration — a tree that does not currently exist as a verified candidate. |
| What it would take | A new integration (60e6e4e + 02) producing a **new canonical tree** that supersedes `60e6e4e` explicitly, with a full-battery confirmation on the exact new tree (Gate G2's E2E 57/57 was on `60e6e4e`; on `533d318` only API 510/3/0 + auth E2E 17/17 exist). The Gate D rollback proof (15 reverts, `60e6e4e`) and the Gate G/G2 batteries would need re-verification for the new tree. |
| Hosted actions | Staged merges + post-merge CI (7 jobs) + BOTH migrations `00` + `01` (+ `02`) via FR-39 + Render redeploy + Netlify publish (15 credits, FR-34 lock + fresh balance read) + release smoke. |
| Exposure reduction | **Delayed indefinitely.** The broader release is on HOLD (FR-02/FR-03 NOT approved, 2026-11-23 ~14:33 PKT) for reasons unrelated to this fix, with its own blockers: FR-34 lock not re-verified since 2026-11-21, hosted CI never run on any candidate, FR-01/FR-04 hosted backup/restore not authorized, 40 open founder decisions. Every day of delay is a day the grant is known and open. |
| Auth disruption | Same zero disruption for the FR-40 part; the broader release additionally carries the P6-01 auth-adjacent change (`membership_for_user`), the stub-JWT 8 h → 1 h change, and the ERP posting re-check — all tested, but a larger surface to reason about under pressure. |
| Rollback | Deploy rollback first (Netlify re-publish + Render re-redeploy), then the **15-revert Git sequence** (Gate D delta, zero conflicts proven — but proven for `60e6e4e`, not for a new `60e6e4e`+`02` tree). Migrations persist across Git rollback; DROP only under separate authorization. |
| Why it is still the right vehicle for everything else | G-B1, P6-01, P7, P10, OCR F-1, and the docker-smoke fix can only ship as a code release. Strategy A does not replace Strategy B — it only decouples this one fix from it. |
| Risks of choosing B for this fix | (1) Delayed remediation of a live HIGH while unrelated gates clear. (2) Larger deployment, more complex rollback. (3) The new integrated tree invalidates the existing Gate D/G/G2 evidence until re-verified — work that has to happen anyway for the release, but should not gate a one-file security fix. (4) Bundling risk: a founder approval for the fix could be mistaken for approval of the release (or vice versa) — the register already separates them (FR-41 vs FR-02) for exactly this reason. |

### If the founder chooses (b) — hotfix only with the FR-02 release

Record it as `FR-41: (b) with the FR-02 release`. The oracle stays live until
the release deploys; the release itself is still on hold, so this defers the fix
indefinitely. The runbook's Path R then gains a step (apply `02` with `00` +
`01`, in order, before the Render redeploy) and a new canonical tree must be
built and verified first — Path R as written in the runbook applies `00` + `01`
only and does **not** include `02`.

## 5. Verdicts (both NO-GO — approvals outstanding)

- **Path H (standalone hotfix): NO-GO.** Blockers: FR-41 (a) not given;
  FR-39 channel not decided. Everything technical is ready (fix built, tested,
  independently deployable, verifiable, reversible). No technical work remains
  before the founder's two replies.
- **Path R (broader release): NO-GO.** Blockers: FR-02 not approved, FR-03 not
  approved, FR-39 open, FR-34 not re-verified, hosted CI never run, credits not
  freshly verified, hold in force. Full detail in the updated
  `FINAL_RELEASE_GO_NO_GO.md` (two separate verdicts).
- **Neither path is GO while its approvals are outstanding.** Do not call
  either GO on the strength of the code evidence alone.

## 6. Discrepancies and coordination findings (for the coordinator)

1. **Never merge `work/fr40-hotfix`.** See §2.3. The branch is a file source,
   not a merge source. The runbook states this as a hard rule with the reason.
2. **Lock-file divergence:** MIG4 runs pytest under `~/workspace/fr40-test-lock`;
   the program protocol is `~/workspace/preflight-test-lock`. Two different lock
   files do not serialize against each other. This caused two failed verification
   runs in this workstream (9/10 teardown collision, then 10/10 setup errors)
   before a clean 10/10 re-run. Future verification runs must check `ps` for
   sibling pytest **and** use the program lock. The runbook records the program
   lock as the lock for any future Path H verification run.
3. **MIG4 branch not yet pushed** at last check (2026-11-23, before this
   workstream's final commit): `git ls-remote origin work/fr40-mig4` empty; the
   MIG4 worktree sits on `533d318`. Their three-migration-sequence verification
   (24 passed: FR-40 10 + Gate B 14, log
   `~/workspace/fr40-final-logs/mig4/03-fr40-gateb-suites.log`) is consistent with
   this workstream's findings — no conflict found between the two. If MIG4
   reports a conflict before this branch's final commit, the runbook must be
   reconciled with it; the coordinator owns that check.
4. **VOID tree hash:** `e272e342a7b6722a38e1158e26f3e2ddd491c476` (this
   workstream's first, buggy cherry-pick resolution) must never be cited. The
   correct resolved tree is `d0df86b99aaf96ac22c43ae8033b75c51ef26256`.
5. **FR-02's future tree:** if the reconciliation cherry-pick lands on `main`
   before the broader release, FR-02 must name a **new** canonical tree
   (`60e6e4e` + `02`), not `60e6e4e` — and that tree needs a full-battery
   confirmation (full 57/57 E2E on the exact tree has not been run on any
   `60e6e4e`+`02` tree). If the cherry-pick does not land first, FR-02 names
   `60e6e4e` as written, and G-B2 stays open hosted after the broader release
   until a later `02` application. Either way, the runbook keeps the two paths'
   values separate.
6. **CI run 45000173314 re-verified live** (`gh run list`, 2026-11-23):
   completed/success, workflow CI, 2026-11-22T07:52:14Z. GitHub Actions is NOT
   billing-blocked for this repo. The stale billing-block line is corrected in
   §7 of the GO/NO-GO and by a dated footer appended to
   `docs/recovery/PR9_COVERAGE_CHECK.md` (the file itself is a verbatim carry
   from `60e6e4e` and its lines 1–71 are not edited).

## 7. Companion deliverables (this branch)

- `docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md` — the single executable
  runbook (Path H + Path R, non-contradictory by construction).
- `docs/project/FINAL_RELEASE_APPROVAL_PACKAGE.md` — updated: §0 two-package
  header + §27 Package H (complete hotfix approval package) + stale
  `/health` values corrected (§11, §16) + FR-41 in §24 + R-19/R-20 in §23.
- `docs/project/FINAL_RELEASE_GO_NO_GO.md` — updated: two separate verdicts
  (Path H NO-GO, Path R NO-GO), B-6 reworded (fix built; authorization owed),
  40 open decisions, new §7 corrections table entries.
- `docs/recovery/PR9_COVERAGE_CHECK.md` — dated correction footer appended
  (lines 1–71 untouched, verbatim carry preserved).

## 8. Boundaries observed

$0 spent. No merge into `main`. No deploy/publish. No hosted changes. No
Netlify preview. No customer/prospect contact. No real customer data. No hosted
financial actions. Financial-action hold ACTIVE. `main` verified at `23d622d`
first and last. Branch pushed ONLY (with `[skip netlify]`). No PRs. No
execution-risk notice fired in this workstream. The scratch cherry-pick was
local-only (detached worktree, staged, `write-tree`, no commit, no push).
