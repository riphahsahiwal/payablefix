# PayableFix — Release Candidate (Master Mission, Stream H integration)

> Status: **CANDIDATE — NOT merged, NOT deployed, NOT published.**
> This document is the deployment checklist for the integrated master-mission
> candidate. Nothing in it authorizes a merge, a deploy, a publish, or any
> hosted change: each of those needs the founder's explicit approval for
> that exact action (see §5).

## 1. Exact candidate

| Field | Value |
|---|---|
| Branch | `work/master-integration` |
| QA evidence commit | `241b2965a2ae2050c643ad4d1d44cc082de00e10` (`241b296`) — the full QA gate (§3) ran on this commit |
| Tip | docs-only commit on top of `241b296` (this file + TESTING.md + RELEASE_CHECKLIST.md, +241/−7; no code, test, script, or config change) — the merge candidate is the branch tip; verify its diff vs `241b296` is docs-only before merging |
| Parent (main) | `db3fd9a9eaeaeed5890f6c7bfdffe829bfde28b5` (`db3fd9a`) |
| Diff vs `db3fd9a` | 63 files, +3937/−265 (at `241b296`; the tip adds 3 doc files) |
| Migrations on disk | 15 (`20261114120000` → `20261125120003`) |
| Hosted ledger (unchanged) | 13 — `...003` is NOT applied hosted |

### What is in it

Integrated stream branches (all merged `--no-ff` from `db3fd9a`):

| Stream | Branch | SHA | Contents |
|---|---|---|---|
| A — Security | `work/master-a-security` | `f6f68fe` | Approval-limit edge tests; migration `20261125120003_auth_user_credential_revoke_anon.sql` (A-01 corrective, guarded revoke, idempotent, service_role retained) + regression tests |
| B — DB | `work/master-b-db` | `69b7546` | `migrate-ci.py` Gate 4 migration (D-B1); `validate-hosted` prefix guard (D-B2, superseded below); `db-init` guards D-B3/D-B4; 8 new tests; clean-init validation record |
| C — E2E | `work/master-c-e2e` | `56f43b7` | `no-bypass-erp-retry.spec.ts` (4 new tests) + fixtures clean-14/15/16 |
| D — Frontend | `work/master-d-frontend` | `bc4f389` | Sidebar hover contrast 1.10:1→15.31:1; session-ended notice; MFA unenroll fail-closed (O-1); master-data date formatting; LoadingSkeleton `role="status"` (the a11y fix) |
| E — Docs | `work/master-e-docs` | `60088d4` | Full docs audit vs implementation; F-01–F-04 demo fixes; Founder Action Checklist (13 items); B-05 schedule-log record (M-05) |
| F — Backup | `work/master-f-backup` | `a0d9e0a` | `BACKUP_RESTORE_RUNBOOK.md`; `FR01_DRILL_PROCEDURE.md`; `scripts/rehearse-json-backup.py`; local rehearsal 9/9 |
| G — Customer | (workspace-only) | — | `release2-exec-logs/master-mission/customer-prep/` (7 files); nothing to integrate |

Stream H's own commits on top of the merges:

| Commit | Contents |
|---|---|
| `e99d9ba` | `validate-hosted-supabase.sh` reconciliation (see §2) + `test_migration_lists.py` to 15 migrations + DATABASE.md §6/§8 + ARCHITECTURE.md/runbook/drill file counts 14→15 |
| `c7d1f87` | `e2e-servers.sh` without `pnpm dev` + `scripts/setup-worktree-web.sh` + TESTING.md §3 note |
| `241b296` | Stream H clean-init validation record (15 migrations) in `FRESH_CLUSTER_INIT.md` |

**Not integrated (deliberate):** `work/master-a11y-skeleton-fix` (`e4faa94`) —
its one-line `role="status"` fix is identical to Stream D's; merging both
would conflict only on the comment lines. D's version was taken.
**Superseded (do not merge):** `work/validate-hosted-script-fix`
(`82eecfa`) — its validator list wrongly includes the local-only auth
stub and is replaced by the §2 reconciliation. Close it after this
integration merges.

### App-code changes vs `db3fd9a` (9 files)

Web: `app/(app)/master-data/page.tsx`, `app/api/auth/mfa/unenroll/route.ts`,
`app/api/auth/session/route.ts`, `app/globals.css`, `app/login/page.tsx`,
`components/LoadingSkeleton.tsx`, `components/Shell.tsx`, `lib/auth.tsx`.
Migration: `supabase/migrations/20261125120003_auth_user_credential_revoke_anon.sql`.
**No `apps/api/src` changes** — the API binary is identical to `db3fd9a`'s
(and to the live Render build at `b95c7c2`; verified: `b95c7c2..db3fd9a`
touches only the monitoring workflow, one unit test, and docs).

## 2. validate-hosted reconciliation (Stream H)

Three versions of `scripts/validate-hosted-supabase.sh` existed and
disagreed: Stream B's 10-entry list + PREFIX guard (stale premise — the
hosted DB DOES hold the `20261125*` migrations, ledger 13), and branch
`82eecfa`'s 14-entry list (wrongly includes the local-only auth stub,
which the hosted ledger will never contain and which must never be
applied hosted). The reconciled rule, now in the candidate:

- The validator lists the **13 hosted-applied migrations** =
  `db-migrate.sh` list minus the explicit `NOT_HOSTED` set (the auth
  stub + `20261125120003`, which awaits founder approval).
- Its drift guard asserts exactly that (validator list ==
  `db-migrate.sh` minus `NOT_HOSTED`); a new migration without a hosted
  decision fails the guard by design. `test_migration_lists.py` pins
  the same rule (15 migrations, `NOT_HOSTED` pinned to the two files).
- It adopts `82eecfa`'s correct DELETE-grant fix (`revoked_tokens`
  added: Gate 4 grants DELETE there for expired-row pruning).
- Verified offline: the drift guard passes against the real script
  (dummy-host run: no guard failure; all 13 listed MISSING as
  expected). **The validator has still never been run green against
  hosted by any version** — that is a Gate 5 hosted-verification step,
  not a claim made here.

## 3. QA evidence on commit `241b296` (docs-only diff to the tip — see §1)

All runs on `work/master-integration` @ `241b296`, worktree
`~/workspace/ap-invoice-master-h`. The tip commit adds only
documentation on top of `241b296` (verified: `git diff --stat
241b296..<tip>` = 3 doc files, +241/−7; no code, test, script, or
config change), so the evidence below stands for the tip. Logs:
`~/workspace/release2-exec-logs/master-mission/stream-h/`.

| Gate | Result | Log |
|---|---|---|
| API suite (`uv run pytest -q`, flock) | **615 passed, 3 skipped, 0 failed**, 18m41s, exit 0 | `api-full.log` |
| Web vitest (`vitest run --coverage`) | **164 passed (25 files), 0 failed**, exit 0 | `web-vitest.log` |
| Web coverage | 71.18% statements — **GATE WARN** vs the 79.0 floor (Stage 2, warn-only; same as Stream D) | `web-vitest.log` |
| `tsc --noEmit` | exit 0 | `web-tsc.log` |
| `eslint .` | exit 0 (1 warning: unused eslint-disable directive in generated `coverage/block-navigation.js` — generated output, not source) | `web-eslint.log` |
| `ruff check` + `ruff format --check` | exit 0 | `api-ruff.log` |
| `mypy src` | exit 0 (43 source files) | `api-mypy.log` |
| Full E2E (`--project=chromium`, 1 worker) | **62 passed, 0 failed, 13.9m**, exit 0 | `e2e-full.log` |
| Clean init (scratch cluster, port 5544) | 15/15 migrations both DBs, max `...003`; FORCE RLS 21; app-role grants verified from an app-role session | `scratch-h/clean-init-verify-h.log`, `scratch-h/db-init-h.log` |
| E2E server start (Stream H follow-up) | `e2e-servers.sh` starts API + web with no `pnpm dev`; smoke-tested live (`/health` ok, `/login` 200) | `scratch-h/e2e-servers-smoke.log` |
| Worktree provisioning (Stream H follow-up) | `setup-worktree-web.sh` provisioned a fresh `db3fd9a` worktree in 21s; all sentinels present | (run output in §4 note) |

**E2E count:** 62 tests in 17 files = 58 baseline + 4 Stream C
no-bypass tests. The first full run on this branch was killed at 14/62
(0 failed) by a VM replacement mid-run; the re-run above is a fresh
full run, 62/62. The API suite ran before the replacement; the E2E,
web, and lint runs ran after recovery — all on the same commit
(`241b296`), with the tree clean at every run.

**Not measured locally on this commit:** API coverage (the suite ran
with `-q`, no coverage). Re-read it from the hosted CI run on the
merge commit; the `b95c7c2` CI log showed API 91% (≥ 90.0 floor).
Do not cite a local API coverage figure for this candidate.

**Recovery note (2026-11-28):** a VM replacement during the first E2E
run wiped the apt PostgreSQL binaries and the `postgres` user and
killed the run, the dev servers, and the cluster. Recovered per the
documented path: waited for the runtime apt replay (which did NOT
restore `postgresql-16` — only the client), ran `apt-get update`
(the replay had missed the base noble indexes, so `ssl-cert` /
`libllvm17t64` had no candidate until then), installed
`postgresql-16` + `postgresql-client-16` (exit 0; `postgresql-16-pgvector`
skipped — its APT source did not survive the replacement and no
migration uses the vector extension), fresh `postgres` uid 103
matched `.pgdata` (no chown needed), system cluster 16/main left
down (no shadowing), `chmod 711 /home/hatch`, `bash scripts/db-start.sh`
— both DBs READY as `ap_invoice_app`. The killed E2E run's setup had
applied `...003` to the shared dev DB via the worktree's 15-entry
`db-migrate.sh` (expected: `global.setup.ts` runs `db-start.sh` from
the worktree root); harmless — the migration is a guarded revoke of
a function absent locally.

## 4. Deployment checklist (Gate 5 — execute ONLY with founder approval)

**Preconditions (all must hold before any step below):**

- [ ] Founder MFA enrollment confirmed in chat (last Gate 4 item; blocks
      Gate 5). Do not start Gate 5 on an MFA promise — on confirmation.
- [ ] Founder approves the integration merge (exact request in §5a) and
      the merge is executed (non-FF, Team MAD identity, WITHOUT
      `[skip netlify]` so hosted CI runs).
- [ ] Hosted CI 7/7 green on the exact merge commit (API, Web, E2E
      smoke, Secret scan, Dependency audit + Docker smoke). Record the
      run id and the API/web counts.
- [ ] Netlify credit balance rechecked on the billing/usage page
      (last known 177.4/300, expires 2026-12-15). The publish must fit
      the already-approved **15 included-credit cap**.
- [ ] B-05 final verdict status noted (window completes 2026-11-29
      17:17 PKT; interim verdict FAIL stands regardless — it is not a
      Gate 5 blocker, but record it in the Gate 5 report).

**Publish sequence:**

1. **Render redeploy — DECISION OWED, recommendation: NOT NEEDED.**
   No `apps/api/src` change vs the live build (`b95c7c2`); the API
   binary is identical. A redeploy would be harmless but serves no
   purpose. The founder decides; if he orders one, redeploy to the
   merge commit via the Render API and verify `/health` reports the
   merge commit's schema version. Rollback target stays
   `dep-dc3ha75g1s2s73dfi4e0` @ `f6ce36f`.
2. **Netlify manual build of the new main** (the `db3fd9a` auto-build
   is CANCELED — there is nothing to publish as-is; the merge commit
   will auto-build, but the manual build is the controlled path).
   Keep Auto Publishing **Locked**. If the manual build also cancels,
   STOP and report — do not retry repeatedly or burn credits.
3. **Publish the manual build** within the 15-credit cap. Verify the
   published deploy's commit is the merge commit (not `f6487d4`).
4. **Hosted verification** (read-only where possible): `/health`
   `status ok`, `db up`, schema version = the merge commit's max
   migration filename; published site serves the new frontend (login
   page loads, clerk dashboard loads, 24 invoices / 9 open
   exceptions); `validate-hosted-supabase.sh` run green against
   hosted (first green run of any version — record it); ledger still
   **13** (do NOT expect 14 — `...003` is not applied hosted);
   `set_approval_limit` proacl still `{postgres, service_role,
   ap_invoice_app}`; counts 24/15/9/6/2/81 unchanged;
   INV-2026-207 still `exception`.
5. **Rollback, if any verification fails:** Netlify — republish deploy
   `6b05992bc7823e62efdb66db` @ `f6487d4`; Render — redeploy
   `dep-dc3ha75g1s2s73dfi4e0` @ `f6ce36f` (only if a Render redeploy
   was done). Report the rollback, do not silently re-publish.
6. **After a successful publish:** close the 13 locally-verified gaps
   ONLY on the hosted evidence collected above (worksheet:
   `release2-exec-logs/gate5/SCORECARD_PREP_2026-11-28.md`),
   recalculate the scorecard fresh, retire the dependency-risk
   exception only after the production graph is verified post-deploy,
   then one consolidated report + resultant doc. Record that
   `82eecfa` is closed/superseded (do not merge it).

**Explicitly NOT in this checklist:** applying migration `...003`
hosted (separate approval, §5b); FR-01 restore drill (founder's four
decisions still owed); S-01 rotation; GitHub 2FA (before 2026-12-08);
any financial action (hold ACTIVE); any customer contact.

## 5. Exact approval requests (stage these; do not execute)

### 5a. Merge `work/master-integration` → main

> Approve merging branch `work/master-integration` @ its tip
> (QA evidence commit `241b2965a2ae2050c643ad4d1d44cc082de00e10`;
> the tip is a docs-only commit on top of it — verify with
> `git diff --stat 241b296..<tip>` before merging; 63 files,
> +3937/−265 vs `db3fd9a`) to main, non-fast-forward, Team MAD identity,
> WITHOUT `[skip netlify]`, then run hosted CI on the exact merge
> commit. Contents: Streams A–F integration (security migration
> `...003`, DB guards, no-bypass E2E spec, frontend/a11y fixes,
> docs audit, backup runbook + drill procedure) + Stream H
> validate-hosted reconciliation, pnpm-independent E2E servers, and
> worktree provisioning. QA on the exact candidate commit: API
> 615 passed / 3 skipped / 0 failed; web 164/164; tsc, eslint,
> ruff, mypy clean; E2E 62/62; clean init 15/15. Web coverage
> 71.18% (GATE WARN vs 79.0 floor). Rollback target: `db3fd9a`.
> No deploy, publish, or hosted change is included in this approval.

### 5b. Apply migration `20261125120003` hosted

> Approve applying ONE migration file,
> `20261125120003_auth_user_credential_revoke_anon.sql` (A-01,
> Stream A), via the signed-in Supabase SQL Editor (Management API
> is 403-blocked), then re-checking its `proacl`. Expected result:
> no-op (the `auth_user_credential` function is absent hosted) or
> proacl `{postgres, service_role, ap_invoice_app}`. Ledger would
> move 13 → 14. This is a separate step from the merge and from
> Gate 5; it may be done before or after the publish, on the
> founder's timing.

## 6. What this candidate does NOT change

- Completion percentages: overall **79.28%**, core 86.25%,
  software-only 68.56%, effective real-data **0%**, real-customer
  **0%**, first paying customer 61%, pilot scope 100% — UNCHANGED.
  Local verification only; no §4 threshold met. They move only on
  hosted evidence (Gate 5 + gap closures) or a new local threshold.
- Gate 4: still open pending founder MFA enrollment. Gate 5: still
  held until MFA is confirmed and §4 runs.
- FR-01: OPEN (hosted restore drill not run; founder's four
  decisions owed). Financial-action hold: ACTIVE. $0 spent by this
  mission (no deploys, publishes, hosted changes, or purchases).
