# PayableFix — Corrected Release Approval Checklist (operator-ready)

**Candidate (frozen):** `work/posthotfix-candidate` @
`949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`, tree
`72223e07d72a051e9c72adc928c40c4653e1e22b`.
**Docs vehicle:** `work/finalunblock-finaldocs` (exact SHA per the final
release report — see Gate 3; this checklist names no docs-branch SHA).
Supersedes `work/posthotfix-finaldocs` @ `e682fad` as the vehicle
(2026-11-24 T4 correction).
**Base:** `main` @ `23d622d`, tree
`78316c03435ee1f3596e6d9688a68fbd1fe0e468`.
**Status:** 2026-11-24 (post-hotfix corrected checklist — replaces the
Path H / Path R checklist in full, except the Path H execution record
below, which is preserved).
**Purpose:** the ONE concise checklist an operator follows to release
the frozen candidate. It is not a report and not a plan — every gate
is a check with a stop condition.

**Hard rule — read first: no step may be treated as completed before
actual verification.** Do not tick a box on memory, on an old
verification, or on a verification done for a different SHA, tree, or
ledger state. Re-verify at the time you run it. A gate passed on a
stale balance, a stale lock check, or a different tree is NOT passed.
Gates run IN ORDER, 1–15. A STOP at any gate ends the run: do not
proceed, do not deploy on top of a failed gate, do not improvise a
resolution — record the failure and report to the coordinator.

**Superseded — do not use:** `60e6e4e` (tree `d5db9edd…`) is
SUPERSEDED as a release candidate. It must NOT appear as an approval
target anywhere in this release. Any reply naming `60e6e4e` after Path
H authorizes nothing. (The only other mentions of that SHA in this
file are in Gates 5 and 15, where they mark superseded procedure that
must NOT be executed.)

---

## Historical record — Path H (executed; do NOT re-execute)

Path H (standalone FR-40 security hotfix) EXECUTED 2026-11-24:
FR-41 (a) + FR-39 (Path H scope) GIVEN ~06:29 PKT; migration
`20261123120002_auth_user_by_id_revoke_anon.sql` applied hosted via
(a) SQL Editor ~06:32–06:36 PKT; verified ~06:36–06:38 PKT (runbook
§H4 steps 1–6 pass — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`):
ledger 7 rows (6 baseline + `02`); `auth_user_by_id` proacl
re-checked as `{postgres, service_role, ap_invoice_app}`
(`anon`/`authenticated` gone); `/health` unchanged at
`v1+v2-applied` (no code shipped); hosted counts unchanged.
G-B2 is closed. **Do NOT re-execute Path H. Do NOT re-apply `02`**
— it is already in the hosted ledger, and re-applying it is blocked
by runbook §H2 step 4 (the pre-application proacl/ledger preflight
now correctly STOPs any re-run).

## Reconciliations (candidate runbook governs)

Source: the corrected runbook on the candidate tree
(`docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md`, `work/
posthotfix-candidate` @ `949a5ba`), reconciled against the docs
branch. Where they conflicted, the candidate tree's runbook won,
except where the candidate runbook's own §R11 corrects its §R:

- **R-1 — Candidate identity.** Runbook §R1/§R3 name the old
  candidate (`60e6e4e` / `d5db9edd…`). Superseded: §R11 requires a
  new integrated tree once Path H runs, and the frozen candidate
  `949a5ba` / `72223e07…` IS that tree (10 migration files incl.
  `02`; GAPS2 monitoring allowlist fix carried). Every gate below
  names `949a5ba` / `72223e07…` only.
- **R-2 — Health value and ledger count.** Runbook §R1 expects
  `/health` `20261123120001…` and 8 ledger rows (Path R alone, on
  the 6-row ledger). Superseded by §R11: on the post-Path H 7-row
  ledger the new backend reports `max(filename)`, so the expected
  post-release value is `20261123120002_auth_user_by_id_revoke_
  anon.sql` and the ledger is 9 rows. Verified on the frozen tree:
  `main.py:197-229` reads `max(filename)`; `monitoring.yml`
  accepts `{v1+v2-applied, 20261123120002…}` and rejects
  `20261123120001…`.
- **R-3 — Merge form (Gate 5).** Runbook §R3 steps 1–15 reproduce
  the superseded `60e6e4e` tree and must NOT be executed. The
  frozen candidate's history already contains those staged merges
  (B `072f3dc`, A `1001c4f`, OCR `f484010`, P6 `0e6f54b`, P7
  `5b32e05`, P10 `aa333d8`, Gate B `2141e0d`, Gate C `d8822b3`)
  plus the linear post-hotfix stretch `533d318` → `949a5ba`, and
  `main` (`23d622d`) is already its ancestor (verified
  `git merge-base --is-ancestor 23d622d 949a5ba`). The release
  merge is therefore ONE `--no-ff` merge of the frozen branch,
  dry-run-proven clean to the exact tree (Gate 5).
- **R-4 — Rollback form (Gate 15).** Runbook §R9's 15-revert chain
  is the recovery for the §R3 staged sequence on the SUPERSEDED
  tree; its proof (HEAD `3e508b4`) stands only for `60e6e4e` as-is
  (§R11) and does NOT cover the post-hotfix tree. **For THIS release
  (two merges — app merge, then docs merge) the Git recovery is exactly
  2 reverts, docs merge first, then app merge** (runbook §F.2 / §R9):
  revert docs → tree `72223e07…`; revert app → tree `78316c03…`;
  zero conflicts in the T1 rehearsal (`~/workspace/finalunblock-logs/
  t1-combined-merge/rollback.log`); wrong order (app merge first)
  conflicts on 51 files. The W6 24-revert sequence (Gate 15 historical
  note) is the rehearsal for the staged-reproduction tree only — it is
  NOT the recovery for the combined tree and must NOT be executed on
  it. The FR-40 DB fix survives every Git/deployment rollback (DB
  state, not Git state).
- **R-5 — Docs vehicle.** The docs-branch runbook still names
  `work/fr40-finaldocs`. The candidate runbook (and this program)
  name `work/finalunblock-finaldocs` (2026-11-24 T4 correction;
  supersedes `work/posthotfix-finaldocs` @ `e682fad`). The candidate
  wins: FR-03 names `work/finalunblock-finaldocs` only (Gate 3).
- **R-6 — Path H verdict wording.** The candidate runbook §0
  still says Path H "AUTHORIZED FOR EXECUTION" (written before
  execution). The executed record above (milestone record, verified
  baseline) governs: Path H EXECUTED 2026-11-24.
- **R-7 — Rollback deploy targets.** The pre-RC-3 deploys
  Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952` and Render
  `dep-dbvgqaks728c73e54bb0` @ `e79a952` are RC-3's OWN rollback
  targets (runbook §R9; coordinator ruling D-8) — they are NOT
  this release's rollback targets. Rolling this release back to
  them would also undo RC-3. This release rolls back to the
  current live deploys (Gates 9, 11, 15).

---

## The 15 gates (in order)

### Gate 1 — Founder freshly verifies Netlify publishing lock (FR-34)

| | |
|---|---|
| **Check** | Netlify dashboard (site `payablefix` → Deploys) shows the published deploy `6b01eda00da4112d6b93b5c8` with the **"Auto Publishing Locked"** badge and the text **"Publishing is locked to this deploy"**. |
| **Verify** | Founder-side dashboard action, pre-merge. Exact reply: `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8`. Record badge state + date/time in the execution ledger. |
| **Status — PASSED 2026-11-24** | FR-34 recorded PASSED 2026-11-24. Founder's own dashboard check 2026-11-24 confirmed: published deploy `6b01eda00da4112d6b93b5c8` — MATCH; Auto Publishing Locked — YES; remaining credits 192.6/300. Agent read-only dashboard check the same day 17:50 PKT agreed on all three (deploy `6b01eda…` @ main `23d622d`, badge "Auto Publishing Locked", text "Publishing is locked to this deploy.", credits 192.6/300, expiring Dec 15, 2026). Nothing published, deployed, unlocked, or triggered. This satisfies Gate 1 for 2026-11-24. If execution runs on a later day, re-verify fresh before proceeding — a passed Gate 1 does not carry across days. |
| **STOP** | Badge absent; publishing locked to a different deploy; or not re-verified on the execution day. Verified fresh 2026-11-24 (see Status above). `[skip netlify]` is NOT a substitute for the lock (it controls whether a build runs, not whether publishing is locked). |

### Gate 2 — Founder approves the new exact application SHA (FR-02)

| | |
|---|---|
| **Check** | Founder approves merge + deploy of the FROZEN candidate: `work/posthotfix-candidate` @ `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`, tree `72223e07d72a051e9c72adc928c40c4653e1e22b`. |
| **Verify** | `git rev-parse work/posthotfix-candidate` = `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`; `git rev-parse work/posthotfix-candidate^{tree}` = `72223e07d72a051e9c72adc928c40c4653e1e22b`. Exact reply: `FR-02: approve merge + deploy of 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac (post-hotfix integrated tree 72223e07…, mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED)`. (W5 battery on the exact tree `949a5ba`, 2026-11-24: API 512 passed / 2 skipped / 0 failed of 514 collected in 16m41s; web vitest 145/145, tsc 0, eslint 0, pnpm build 0, 11 routes; E2E 57/57 clean rerun — attempt 1 setup-blocked on a psycopg import, 0 tests ran, environment-only; Docker build + restricted-role smoke PASS; backup/restore drill PASS; npm audit BLOCKED on egress-proxy 403, never a PASS. The figures cited before this correction were the `4d21cad` battery and are superseded — one test skipped there now passes.) Dependency risk (founder accepts for THIS release only — see `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` + `docs/security/OSV_FOLLOWUP_POSTCSS.md`, updated residual-risk statement in the addendum): OSV 7 findings all dev-only; postcss@8.4.31 in the production closure carries 4 advisories (GHSA-6g55, GHSA-r28c, GHSA-qx2v, GHSA-fxqj; fixed 8.5.10–8.5.23), build-time-only with repo-owned-CSS exposure, no known runtime exploit path in this app; minimatch@10.2.6 GHSA-g3hv dev-only; tslib@2.8.1 clean; npm audit stays BLOCKED. No dependency upgrade into the frozen candidate. |
| **STOP** | Any other SHA (in particular the superseded `60e6e4e` — see header note); tree mismatch; a generic "ship it" (authorizes nothing). FR-02 does NOT cover applying the migrations hosted (that is FR-39, Gate 4) and does NOT lift the hold (that is FR-05, Gate 13). |

### Gate 3 — Founder approves the exact documentation release SHA (FR-03)

| | |
|---|---|
| **Check** | Founder approves merge of the documentation branch `work/finalunblock-finaldocs` at the exact SHA recorded in the coordinator's final release report. |
| **Verify** | Exact reply: `FR-03: approve merge of work/finalunblock-finaldocs @ <SHA from the final release report>`. No docs-branch SHA is embedded in this checklist: a document inside a commit cannot name that commit's own future SHA (the FR-03 circularity). Before the docs merge, confirm `git rev-parse work/finalunblock-finaldocs` equals the SHA in the final release report. |
| **STOP** | Reply naming any other branch or SHA (including `work/posthotfix-finaldocs` @ `e682fad` — superseded vehicle — `work/fr40-finaldocs`, `134c619`, `work/preflight-final-docs`, `work/fr40-final`); SHA not confirmed from the final release report. A reply naming any other branch/SHA authorizes nothing. |

### Gate 4 — Founder separately authorizes the two remaining hosted migrations 00 and 01 (new Path R-scoped FR-39)

| | |
|---|---|
| **Check** | Founder separately authorizes applying ONLY `20261123120000_decider_membership_lookup.sql` and `20261123120001_membership_lookup_revoke_anon.sql` hosted, in order, with proacl re-check — via the specified channel. |
| **Verify** | Channel, exactly as the runbook specifies it: **(a) SQL Editor** — the Supabase dashboard SQL Editor, session as the `postgres` role (Option B is blocked as written; runbook §R5). Operator is the founder only: only he holds hosted credentials; agents do not hold them and must not apply any migration. Exact reply: `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check`. Verify file checksums before pasting: `00` sha256 `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a`; `01` sha256 `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`. |
| **STOP** | Channel not named as (a) SQL Editor; migration list not exactly `00` + `01`; `02` named for (re-)application — **`02` must NOT be re-applied** (already applied hosted 2026-11-24, Path H; it is already in the ledger); or FR-39 bundled into one reply with FR-02/FR-03/FR-05 (each approval is a separate one-line reply naming its exact scope). |

### Gate 5 — App merge then docs merge produce the exact tested tree

| | |
|---|---|
| **Check** | The merge of the frozen candidate onto `main` lands exactly the tested tree `72223e07d72a051e9c72adc928c40c4653e1e22b` — and the docs merge lands second, docs-only, without triggering a build. |
| **Verify** | 1. `git rev-parse origin/main` must still be `23d622d` — if `main` moved, STOP (re-run the verification; do not merge onto a moved `main`). 2. Dry-run first: `git merge-tree --write-tree main work/posthotfix-candidate` must output `72223e07d72a051e9c72adc928c40c4653e1e22b` with no conflicts (pre-proven clean in this workstream 2026-11-24 — re-run at release time; do not trust this note). 3. App merge FIRST, no PR (runbook §R2 step 7): `git merge --no-ff work/posthotfix-candidate -m "final: merge post-hotfix candidate work/posthotfix-candidate @ 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac"`. The message must NOT contain `[skip netlify]` — Netlify must build the final tree (runbook §R3 step 14 rule). 4. Verify: `git rev-parse HEAD^{tree}` = `72223e07d72a051e9c72adc928c40c4653e1e22b`; `git diff 949a5ba HEAD` EMPTY. Record the app-merge SHA. 5. Docs merge SECOND — executes after Gate 6 passes on the app-merge SHA and after the build-verification checks (runbook §F.1 step 2: deploy entry, runtime, routes, functions, Published marker) pass for the app-merge deploy; before Gate 7: `git merge --no-ff work/finalunblock-finaldocs -m "final: merge docs work/finalunblock-finaldocs @ <SHA-from-final-release-report> (docs-only) [skip netlify]"` — SHA confirmed with `git rev-parse work/finalunblock-finaldocs` immediately before merging (Gate 3); if it does not equal the SHA in the final release report: STOP. Resolution is docs-only: `git diff <app-merge-SHA> HEAD -- apps supabase .github` must be EMPTY. Record the docs-merge SHA. 6. After pushing the docs merge, confirm NO new Netlify deploy entry appeared for it; if one did: STOP and report. |
| **STOP** | Any other tree; any conflict; `main` moved from `23d622d`; `git diff 949a5ba HEAD` non-empty after the app merge; any `apps/` / `supabase/` / `.github/` change from the docs merge; docs merge executed before the app merge; docs-merge message missing `[skip netlify]`. Do NOT execute runbook §R3 steps 1–15 as written — they reproduce the superseded `60e6e4e` tree (see R-3). A fast-forward or squash merge is prohibited: it would put a marked commit on `main` or carry one into the message and Netlify would skip the build. |

### Gate 6 — All seven required GitHub CI jobs pass on the resulting merge SHA

| | |
|---|---|
| **Check** | Post-merge CI green on the merge SHA from Gate 5: all 7 jobs `success` + `completed`. |
| **Verify** | Wait for the push-triggered runs on the app-merge SHA (`ci.yml` and `docker-smoke.yml` both trigger on push to `main`). Required jobs — `ci.yml` (5): `api` (API — ruff, mypy, pytest), `web` (Web — lint, test, build), `secrets` (Secret scan), `pip-audit` (Dependency audit — pip-audit), `e2e-smoke` (E2E smoke — login, approve, reject); `docker-smoke.yml` (2): `docker-smoke` (Docker build and start), `render-blueprint` (Render blueprint references check). Job names verified against the workflow files on the frozen tree `949a5ba` and against the combined tree `work/finalunblock-combined` @ `04aa9ed` (workflows byte-identical to the candidate's, T1) — the same 7-job list therefore stands for the post-docs-merge tree too. There is NO Migration job and NO Docs job in either workflow. Verify the ACTUAL checkout SHA from the run log before claiming the gate: a PR run tests the simulated merge commit (`refs/pull/N/merge`), not the head SHA — never claim this gate from a PR run's head SHA. A `workflow_dispatch` run on a ref is likewise NOT the post-merge run. Record both run IDs. |
| **STOP** | Any job `failure`, `cancelled`, or `skipped`; any job missing; no run appears for the merge SHA. Hosted CI has NEVER run on any candidate tree — do not claim it green until THIS run is green on the merge SHA. Any failure or any tree mismatch = NO-GO: stop, report, do not deploy. |

### Gate 7 — Hosted migrations 00 and 01 apply with correct function-ACL verification

| | |
|---|---|
| **Check** | Migrations `00` then `01` applied hosted via the Gate 4 channel, with the proacl re-check passing for `membership_for_user` and `auth_user_by_id` staying restricted. `02` is NOT re-applied. |
| **Verify** | Preflight (read-only, before applying): project ref `aizmwpvdherbyuznpzur` (`ap-invoice-pilot`); `public.schema_migrations` lists exactly 7 rows (6 baseline + `02`); `00`/`01` NOT applied; `membership_for_user` does not exist hosted yet; `ap_invoice_app` role exists. Apply as `postgres`, in order (file 2 must never be applied before file 1 — its REVOKE errors if the function does not exist yet): paste the entire contents of `00` (sha256-verified, Gate 4), run, confirm success; then in a new query paste `01`, run, confirm success; then record both files: `INSERT INTO public.schema_migrations (filename) VALUES ('20261123120000_decider_membership_lookup.sql'), ('20261123120001_membership_lookup_revoke_anon.sql') ON CONFLICT DO NOTHING;`. Post-application checks, immediately, before any redeploy: (a) both filenames present in `public.schema_migrations`; (b) `membership_for_user` exists with signature `p_user_id uuid, p_tenant_id uuid`, `prosecdef = true`, `provolatile = 's'`, owner `postgres`; (c) proacl is exactly `{postgres=X/postgres, ap_invoice_app=X/postgres, service_role=X/postgres}` — NO `anon`, NO `authenticated`, NO PUBLIC (`=X`) entry; (d) `auth_user_by_id` STAYS restricted — proacl `{postgres, service_role, ap_invoice_app}` (same set as the Path H read-back ~06:36–06:38 PKT 2026-11-24; `anon`/`authenticated` gone). Full procedure: `FINAL_HOSTED_MIGRATION_PROCEDURE.md` §§5–7. |
| **STOP** | Any preflight value differs (wrong project, wrong ledger count, `00`/`01` already applied, `membership_for_user` already exists). If file 1 fails: do NOT apply file 2. If file 2 fails after file 1 applied: do NOT leave the database in that state (the function would exist with `anon`/`authenticated` EXECUTE — the G-B1 exposure); re-run file 2 (idempotent); if it still fails, roll back at once (`DROP FUNCTION IF EXISTS public.membership_for_user(uuid, uuid);` + delete the file-1 tracking row) and report. If the §7.3 ACL check still shows `anon`/`authenticated`: re-apply file 2, re-check; if it persists, roll back and report. Do NOT deploy the new backend while the ACL is wrong. Never use `scripts/db-migrate.sh` against hosted (local-only). |

### Gate 8 — Hosted migration ledger and expected health version agree

| | |
|---|---|
| **Check** | After Gates 7 and 9, the hosted ledger has 9 rows and `/health` reports the `02` filename. |
| **Verify** | Ledger: `SELECT filename FROM public.schema_migrations;` returns 9 rows — the 6 baseline files + `20261123120002_auth_user_by_id_revoke_anon.sql` (Path H, 2026-11-24) + `20261123120000_decider_membership_lookup.sql` + `20261123120001_membership_lookup_revoke_anon.sql`. Health: after the Gate 9 redeploy, `/health` `schema_version` = `20261123120002_auth_user_by_id_revoke_anon.sql` (the new backend reports `max(filename)` from `schema_migrations`; the `02` file is the max). The monitoring allowlist on the new tree accepts `{v1+v2-applied, 20261123120002…}` and rejects `20261123120001…`. |
| **STOP** | Ledger ≠ 9 rows; `/health` reports any other value — in particular `20261123120001_membership_lookup_revoke_anon.sql` (that value is superseded and rejected by the new allowlist; expecting it is the stale §R1 error corrected by §R11). Note: on the OLD code before the Gate 9 redeploy, `/health` still reports `v1+v2-applied` — that is expected pre-redeploy, not a failure; the `02` value appears only after the redeploy. |

### Gate 9 — Render backend redeploy succeeds

| | |
|---|---|
| **Check** | Render service `payablefix` redeployed from the merged `main` head and Live, with `/health` 200 on the expected version. |
| **Verify** | Migrations first (Gate 7 — the new backend REQUIRES both migrations; without them every ERP post 500s, 42883 `membership_for_user does not exist`). Then manual dashboard redeploy of the `payablefix` service from the merged `main` head (autoDeploy is off). Wait for Live. Verify `/health` = `{"status":"ok","db":"up","schema_version":"20261123120002_auth_user_by_id_revoke_anon.sql","llm_provider":"none","erp_adapter":"mock"}`. Bounded retries for Render free-tier cold starts — free-tier sleep is NOT a pass; wait for a real 200. Record the new deployment ID. The current deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` is preserved as the rollback target until the release is recorded complete. |
| **STOP** | `/health` timeout or wrong version. If this step fails: do NOT publish the frontend — roll the backend back first (Gate 15). |

### Gate 10 — Founder checks current Netlify credit balance

| | |
|---|---|
| **Check** | Netlify credit balance freshly re-read from the dashboard before any publish. |
| **Verify** | Founder reads the balance in the Netlify dashboard immediately before publishing and records it in the ledger. Last verified balance was 192.8/300 on 2026-11-22 00:42 PKT (period Nov 15 – Dec 14, 2026) — NOT freshly verified, NOT current. One publish costs 15 credits; projected ~177.8 after one publish (arithmetic, not a verified balance). The locked build itself costs 0 production-deploy credits (only the manual publish costs 15; failed deploys are not metered). Billing lags ~15–30 min; a reading less than 30 minutes old is provisional. |
| **STOP** | Balance unknown or < 15 credits. Do not publish on a stale balance. If the balance would not stay above zero after the publish, stop and tell the founder. |

### Gate 11 — Netlify frontend publish is explicitly approved and completed

| | |
|---|---|
| **Check** | Frontend manually published from the lock-verified lineage, for the app-merge head, after Render is verified (Gate 9). |
| **Verify** | Build verification (runs after Gate 6, before the Gate 5 docs merge — see Gate 5 step 5): exactly ONE new deploy entry for the app-merge push (branch `main`, short SHA + exact merge message + timestamp match the app-merge SHA); build log shows production context, `Using Next.js Runtime - v5.x.x`, `pnpm build` compiled successfully with the 11-route table (`/`, `/_not-found`, `/approvals`, `/audit`, `/exceptions`, `/exceptions/[id]`, `/invoices`, `/invoices/[id]`, `/login`, `/master-data`, `/settings`); Functions page lists functions (count > 0); the Published marker is STILL on `6b01eda00da4112d6b93b5c8` with the "Auto Publishing Locked" badge. Full operator checklist: `~/workspace/finalunblock-logs/t3-netlify/NETLIFY_BUILD_TRIGGER_CORRECTION.md` §4. Manual publish from the Netlify dashboard of that built deploy for the app-merge head (auto-publishing stays LOCKED — Gate 1). Cost: 15 credits; re-read the balance after and record before/after + deploy ID + publish time in the ledger. The published deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` is preserved as the rollback target until the release is recorded complete. |
| **STOP** | Published from any other commit; 0 functions on the Functions page; credits not re-read; build log missing the Next.js Runtime line or the 11-route table; Published marker moved before the manual publish. The app-merge commit carries no `[skip netlify]` precisely so Netlify builds this tree; the Gate 1 lock is what prevents auto-publish — the publish itself is the manual founder action, never automatic. |

### Gate 12 — Limited release smoke passes

| | |
|---|---|
| **Check** | Read-only approver smoke: sign-in, dashboard, invoices list, one detail view. No financial action. Counts unchanged. |
| **Verify** | Founder in the browser: sign in; dashboard loads; invoices list loads; one invoice detail view opens; any dialog opened is closed WITHOUT submitting. Counts before == after (re-read before the window; last verified: 24 invoices, 15 exceptions / 9 open, 6 approvals, 2 memberships, 81 audit events; INV-2026-207 open/undecided) and the audit-event count grows by ZERO. `/health` → ok / db up / `20261123120002_auth_user_by_id_revoke_anon.sql`. Bogus-login probe → 403 `FORBIDDEN` "Password login is disabled", using probe email `monitoring-probe@invalid.test` only (never a pilot user's real email or password); record at smoke time (FR-35): `bogus-login probe run, 403 as expected, log lines only, no audit event`. CORS preflight, security headers, and protected-route redirects also checked (runbook §R8). |
| **STOP** | Any smoke step fails; any count changes; audit events grow; bogus probe returns anything other than 403 (a 200, 401, 500, or timeout is an incident). Do not fix a failed smoke step in production: roll back per Gate 15, re-run smoke against the rolled-back deploy, record the failure. EXCLUDED from release smoke: uploads, decide/refuse an exception, cross-tenant download attempt, rate-limit probe (would lock pilot logins out for a minute), sign-out/session tests, full E2E suite against the pilot URL. |

### Gate 13 — Financial-action hold remains active

| | |
|---|---|
| **Check** | The financial-action hold stays ACTIVE through the release and after it. |
| **Verify** | No invoice action, no real data, no real ERP, no charges, no customer contact beyond the founder-led interview track. No approvals, rejections, rematching, postings, corrections, uploads, or settings changes — by anyone, for any reason — during the release. INV-2026-207 is untouched. |
| **STOP** | Anyone proposes lifting the hold as part of the release. FR-05 (hold lift) is a separate founder decision, prohibited until gates pass; it is never bundled into FR-02/FR-03/FR-39. |

### Gate 14 — Execution ledger records exact results

| | |
|---|---|
| **Check** | Every gate's exact result is recorded in the execution ledger. |
| **Verify** | Write into `docs/project/FINAL_EXECUTION_LEDGER.md` (or the run's log dir): for each gate — date/time, exact SHA/tree, CI run IDs, migration filenames + sha256 + channel, pre/post proacl read-backs, `/health` reads, Render deploy ID, Netlify deploy ID + publish time, credit balance before/after, smoke results, and the FR-35 bogus-login acknowledgment. Record the merge SHA from Gate 5 and the final release report's FR-03 SHA from Gate 3. |
| **STOP** | Any gate claimed without its ledger entry. An unrecorded step is an unverified step; an unrecorded rollback is an unverified state. |

### Gate 15 — Rollback instructions are available for every failure point

| | |
|---|---|
| **Check** | For every failure point, the rollback is known before it is needed: deploys first, then Git; the FR-40 DB permission fix is NOT revoked by any rollback. |
| **Verify** | **Order of operations when the release is already deployed: roll the deploys back first** (stop serving the bad code), **then** correct the Git history. Deploy rollback: Netlify — re-publish deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` from the dashboard (no code change, no new build); Render — re-redeploy deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` from the dashboard; verify `/health` and re-run the Gate 12 smoke after each. The prior-generation targets Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952` and Render `dep-dbvgqaks728c73e54bb0` @ `e79a952` are RC-3's OWN rollback targets — do NOT roll this release back to them (that would also undo RC-3; coordinator ruling D-8). **Git recovery for THIS release** (two merges, Gate 5 — runbook §F.2 / §R9): on `main`, as new revert commits (never rewrite `main`'s history, never force-push), in this order — docs merge FIRST, then app merge: `git revert --no-edit -m 1 <docs-merge-SHA>` (hard check: tree == `72223e07…`), then `git revert --no-edit -m 1 <app-merge-SHA>` (hard check: tree == `78316c03435ee1f3596e6d9688a68fbd1fe0e468` and `git diff 23d622d HEAD` EMPTY); then `git push origin main`. Proven in the T1 rehearsal (`~/workspace/finalunblock-logs/t1-combined-merge/rollback.log`): both reverts zero conflicts. **Wrong order (app merge first) conflicts on 51 files — never revert the app merge first; reverting only the app merge leaves the docs merge in place.** Stop at the first unexpected conflict (`git revert --abort`, report, coordinator decides — never force-push, never improvise a resolution). **Historical note:** the W6 24-revert sequence (`work/posthotfix-rehearsal`, rehearsed HEAD `e9b49b8`, zero conflicts) was the recovery for the staged-reproduction tree only (staged merge HEAD `c20703d`, tree `72223e07…`); it is NOT the recovery for the combined tree and must NOT be executed on it — the full 24-command list is `~/workspace/posthotfix-final-logs/rollback/w6-revert-run.sh`. The 15-revert chain (proof HEAD `3e508b4`) is likewise historical, for the superseded `60e6e4e` tree only. **A Git/deployment rollback does NOT revoke the FR-40 DB permission fix:** the `02` row stays in `schema_migrations`, `auth_user_by_id` stays restricted, and the migrations are additive and inert without the new code; no down-migration exists. Re-grant (`FR40_SECURITY_HOTFIX_PACKAGE.md` §10) ONLY on separate explicit founder authorization as an emergency when a legitimate caller is proven failing with `permission denied for function auth_user_by_id`; it restores the vulnerability. Record every rollback in the ledger (Gate 14). |
| **STOP** | Any revert conflict: `git revert --abort`, report the conflicted files, coordinator decides. A wrong manual resolution silently ships a tree nobody tested. (The W6 rehearsal had ZERO conflicts across all 24 reverts — including no `docs/adr/README.md` conflict at step 23 — so the approval package §22 step 9 README exception is stale and does NOT apply; any conflict now is unexpected.) Honest limit: the governing rollback proof for THIS tree is the T1 2-revert rehearsal (zero conflicts; wrong order conflicts on 51 files); the 15-revert proof (HEAD `3e508b4`) stands only for the superseded `60e6e4e` tree and the W6 24-revert rehearsal (HEAD `e9b49b8`) only for the staged-reproduction tree — neither covers the combined tree; verify the tree after each revert step. Irreversible in the release itself: only the 15 Netlify credits once published (not refunded if the publish is later rolled back). |

---

## Never claim

- **CI green** — unless Gate 6 ran green on the merge SHA.
- **Lock verified** — unless Gate 1 (FR-34) was re-verified today.
- **Migration applied** — unless Gate 7 ran on the FR-39 channel with the proacl re-check.
- **Release live** — unless Gate 12 smoke passed.
- **Hold lifted** — unless FR-05 was separately approved (Gate 13).
- **Backup exists** — no hosted backup exists today (FR-01 open).
- **A SHA is approved** — unless the founder's reply names that exact SHA (Gates 2–3); a reply naming the superseded `60e6e4e` authorizes nothing.

## Sources (full procedures, not repeated here)

- `FINAL_CANONICAL_RELEASE_RUNBOOK.md` — the single executable runbook (candidate tree @ `949a5ba`; §R as corrected by §R11 — see Reconciliations above; §F governs execution for the final combined sequence).
- `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` + `docs/security/OSV_FOLLOWUP_POSTCSS.md` — dependency risk (T5 + addendum; updated residual-risk statement in the addendum governs; npm audit BLOCKED).
- `FINAL_HOSTED_MIGRATION_PROCEDURE.md` — hosted migration procedure §§5–9 (preflight, apply, post-checks, error handling).
- `FR40_SECURITY_HOTFIX_PACKAGE.md` — hotfix package + re-grant rule (§10).
- `FINAL_CI_RELEASE_GATE.md` — post-merge CI gate.
- `FINAL_ROLLBACK_REHEARSAL.md` + `FINAL_ROLLBACK_REHEARSAL_DELTA.md` — rollback proofs (Gate D; proof HEAD `3e508b4` covers the superseded tree only — see Gate 15).
- `FINAL_RELEASE_APPROVAL_PACKAGE.md` §22 — two-revert procedure (P5 proof; SUPERSEDED for this tree — the governing proof is the W6 24-revert rehearsal, `~/workspace/posthotfix-final-logs/rollback/w6-revert-run.sh` + `w6-rehearsal.log`, rehearsal HEAD `e9b49b8`; see Gate 15).
- `FOUNDER_DECISION_REGISTER.md` §1A — decision batches A/B/C (FR-34/FR-02/FR-03/FR-39 are Batch A; FR-01/FR-04/FR-05 are separate and NOT part of this checklist).
- `FR40_POSTHOTFIX_MILESTONE_RECORD.md` — Path H execution record (2026-11-24).
