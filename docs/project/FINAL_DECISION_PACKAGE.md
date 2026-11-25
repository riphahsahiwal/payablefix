# PayableFix — Final Decision Package

**Base:** `main` @ `f6487d4cf9d06b03b7ceed9d0e70e4d88bfc9ee1` (production release COMPLETE and accepted 2026-11-24 ~19:54 PKT — not reopened here).
**Branch:** `work/final-decision-package` (this file + the gap-register closures; branch-only, **not merged** — merging is a founder decision).
**Sources:** `docs/project/FINAL_REMAINING_GAPS.md` (94-gap register, as updated on this branch),
`docs/project/FOUNDER_DECISION_REGISTER.md` (FR-01–FR-41), `docs/project/FINAL_COMPLETION_SCORECARD.md`,
`docs/project/FR40_POSTHOTFIX_MILESTONE_RECORD.md`, `docs/security/OSV_FOLLOWUP_POSTCSS.md`,
`docs/security/DEPENDENCY_RISK_ASSESSMENT.md`, `~/workspace/release-exec-logs/EXECUTION_LEDGER.md` (release record).
**Rules observed:** $0; no production deploys; no merges to main; no production database changes; no hosted
financial actions; no real customer data; no secrets. Financial-action hold ACTIVE (D-01 / FR-05).
**Date:** 2026-11-24 (post-release completion phase).

## What this package is

One consolidated, actionable list of everything still outstanding for PayableFix — every remaining gap in the
register and every open founder decision — each with the exact requirement, the recommended decision, the cost
(if any), whether the founder genuinely needs to act, and the exact evidence that closes it. Ordered by the
founder's five priorities. Nothing in here re-opens the accepted release, repeats a completed audit, or
re-states a percentage from an older base: every number below is recomputed from the register as it stands
after this phase's closures (§6 shows the arithmetic).

## What this phase already closed (do not re-raise)

Five gaps verified closed against `f6487d4` and recorded in the register on this branch
(`FINAL_REMAINING_GAPS.md`, "What changed in the post-release completion phase", commits `38dd576`, `5c3974c`):

| Gap | Evidence |
|---|---|
| B-07 | `workflow_dispatch` dry run **45421289228** on `f6487d4` (headSha verified) concluded **success**, both jobs green; corroborated by push run **45405214365** on `f6487d4`, also success. |
| C-17 | Same two runs (option (a) every-push trigger). |
| C-02 | Docs overhaul merged via the release: app merge `b421d0d` + docs merge `c0ef157`; post-merge check `git diff b421d0d c0ef157` = 85 files, all docs, zero app-code files; secret scan green on CI run **45405214285**. |
| C-03 | All eight draft PRs resolved: #3, #8, #14 MERGED during the release (2026-11-24 13:01:44Z); #9 CLOSED unmerged during the release (13:01:46Z) with the superseded reason recorded on the PR (per 21bdfc3; `docs/project/C03_PR9_COVERAGE_CHECK.md` on main @ `f6487d4`); #6, #7, #10, #11 CLOSED as superseded 2026-11-24 ~16:46 UTC with per-file verification comments (content already in main @ `f6487d4`, newer — except #7's 12-file kit, which was ABSENT from main and was preserved with post-release corrections in `docs/commercial/` on this branch @ `062c03f`; the close merged nothing). Open PRs: **none**. |
| D-07 | Same PR-disposition evidence as C-03. Per-SHA approvals given and executed in the release (FR-02 merge `949a5ba`, FR-03 docs `65c6a50`, FR-39 atomic migrations `00`+`01`); the criterion's named SHA (`60e6e4e`) predates the release — the substance is met. |

**Register counts after these closures:** Completed + verified **43**, Implemented-not-tested **1** (B-05 only),
Still missing **0**, Founder-blocked **29**, Customer-blocked **5**, Infra/budget-blocked **4**,
No-longer-necessary **12** — Total **94**, actionable **39**. (Before: 38/5/0/30/5/4/12, actionable 44.)

**Also executed / closed in the release (recorded here so they are not double-counted):**

- **FR-02 / FR-03** — GIVEN + executed by the release merges (`b421d0d`, `c0ef157`). The decision-register text
  at `f6487d4` still says "NOT APPROVED" (it predates the release) and needs a closure entry; they are not
  open asks.
- **FR-39, both-migrations scope** — GIVEN in the final release authorization (2026-11-24 17:58 PKT) and
  EXECUTED: migrations `20261123120000` + `20261123120001` applied hosted as ONE atomic transaction via the
  SQL Editor at 18:45 PKT; ledger 7 → 9 rows, both filenames present, duplicates 0, both proacls exactly
  `{postgres, service_role, ap_invoice_app}`, privilege matrix verified, migration `02` NOT re-applied;
  `/health` reads `schema_version: 20261123120002_auth_user_by_id_revoke_anon.sql` (execution ledger, Gate 3).
  What remains of FR-39 is only the **channel choice for future migrations** (item 3.1).
- **FR-34** — PASSED for this release: Netlify auto-publishing lock re-verified fresh pre-merge 2026-11-24
  17:50 PKT (agent check + founder's own dashboard check; published deploy `6b01eda` MATCH, Auto Publishing
  Locked YES, credits 192.6/300) and re-confirmed post-publish ("Auto Publishing Locked" + "Published
  main@f6487d4", lock STILL on). The standing rule — re-verify immediately before every future merge —
  carries forward as process, not as an open decision.
- **FR-25, FR-41** — closed earlier / given + executed 2026-11-24. **FR-40** — record row only, no open ask.
- **N-13 / G-B2** — CLOSED 2026-11-24 (migration `20261123120002` applied hosted, proacl re-checked).
- **GitHub App repository permissions — VERIFIED** (2026-11-24 19:59 PKT): Netlify installation `182352530`
  Installed (2026-11-16), NOT suspended; "Only select repositories" — exactly 1 selected:
  `riphahsahiwal/payablefix` (least privilege already in place). Missing repo access is RULED OUT as the
  cause of the Nov 24 missing builds.
- **Automatic build delivery — UNRESOLVED** (item 3.9): stays unresolved until an actual push demonstrates
  delivery. Manual locked-build fallback remains available (proven 2026-11-24: 0 credits for the build,
  15 for the publish). No artificial commits to test delivery.
- **B-05 stays OPEN** (item 3.7): window completes 2026-11-29; verdict owed after.

**Open founder decisions remaining: 36** (FR-01–FR-41 minus FR-02, FR-03, FR-25, FR-34, FR-41).
**Outstanding gaps remaining: 39 actionable** (1 implemented-not-tested + 29 founder-blocked + 5 customer-blocked
+ 4 infra-blocked). The 39 items below cover all of them, plus the decision-only items with no gap row.

Field order per item: exact requirement / recommended decision / cost / founder interaction (yes/no + why) /
completion evidence / source.

---

## Bucket 1 — Hosted backup and recovery verification

### 1.1 D-02 + FR-01 — First hosted backup + restore drill (THE decision item)
- **Exact outstanding requirement:** Authorize the first backup of the real hosted database (Supabase project
  `ap-invoice-pilot`) plus its Storage bucket and Auth identities, and the restore drill on a scratch target;
  confirm/replace provisional targets RPO 24h / RTO 48h; confirm retention 7 daily + 4 weekly copies.
  **Hosted backup/restore EXECUTION has been founder-deferred since 2026-11-16 — this item is the decision
  itself, not an execution order: no backup, no drill, and no hosted contact happens under this package.**
  Local synthetic drills PASS; no hosted backup exists and no hosted restore has ever been performed.
- **Recommended decision:** (a) Authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed
  (register §1A Batch B-1). Declining (e) keeps the pilot synthetic-only.
- **Cost:** $0 for the backup itself. The drill target is FR-04 (item 1.2) — **$25/mo if Pro is approved,
  $125–130/mo with 7-day PITR; flagged non-$0, founder spend decision.**
- **Founder interaction necessary:** YES — only the founder can authorize touching the live hosted system and set RPO/RTO/retention.
- **Completion evidence:** Drill record showing all 9 acceptance checks on the scratch target (DB dump + Storage
  copy + Auth export from the same window, paired by timestamp; schema version matches repo; every stored
  file's SHA-256 matches its recorded `file_sha256`; Auth identities restored with same user IDs; FORCE RLS on
  and app-role grants correct; audit hash chain verifies end to end; smoke test as pilot users shows only their
  own tenant's data and post-seeding pilot work present; measured restore time recorded, replacing provisional
  RTO; scratch target destroyed afterwards), with date, backup size, restore time, verification outcome recorded.
- **Source:** `FINAL_REMAINING_GAPS.md` D-02 + Acceptance criteria (Founder — D-02);
  `FOUNDER_DECISION_REGISTER.md` FR-01 (§2 + §1A B-1). Effective real-data readiness stays 0 until this passes
  (`FINAL_COMPLETION_SCORECARD.md`, "Readiness is not permission").

### 1.2 D-16 + E-06 + FR-04 — Supabase Pro ($25/mo) or a $0 scratch restore target; PITR is NOT included
- **Exact outstanding requirement:** Secure a restore-drill target: either approve Supabase Pro $25/mo, or secure
  an alternative scratch target at $0. No free Supabase slot exists today. PITR is a separate $100/mo add-on —
  Pro + 7-day PITR ≈ $125–130/mo (corrected in the register; Pro $25/mo does NOT include PITR).
- **Recommended decision:** (a) Approve Pro $25/mo if the pilot is to take real data at all; (b) manual/local
  only is honest and workable only while the pilot stays synthetic (register §1A B-2).
- **Cost:** **$25/mo if (a); $125–130/mo with PITR — flagged non-$0.** $0 otherwise. The $0 rule forbids any
  paid tier until the first paying customer; this is a founder spend decision, not an engineering default.
- **Founder interaction necessary:** YES — only the founder can authorize recurring spend.
- **Completion evidence:** Founder's FR-04 reply recorded + the slot/target existing (Pro subscription active, or
  the $0 alternative target named and reachable); drill target usable by item 1.1.
- **Source:** `FINAL_REMAINING_GAPS.md` D-16, E-06 + Acceptance criteria (Infra — D-16, E-06);
  `FOUNDER_DECISION_REGISTER.md` FR-04 (§2 + §1A B-2).

---

## Bucket 2 — Dependency vulnerability remediation

### 2.1 postcss 8.4.31 (4 GHSAs) + minimatch 10.2.6 (GHSA-g3hv); npm audit BLOCKED — no register gap ID
- **Exact outstanding requirement:** Remediate two known-vulnerable packages in the frozen release tree:
  postcss@8.4.31 (production closure, transitive dep of next@15.5.29) carries GHSA-6g55-p6wh-862q (fixed
  8.5.12), GHSA-r28c-9q8g-f849 (fixed 8.5.18), GHSA-qx2v-qp2m-jg93 (fixed 8.5.10), GHSA-fxqj-rqcc-2cmp
  (fixed 8.5.23); minimatch@10.2.6 carries GHSA-g3hv-75wg-m249 (CVSS 6.9, dev-only chain). tslib@2.8.1 is
  OSV-clean. npm audit remains BLOCKED (egress proxy 403) — never a PASS. The founder accepted this residual
  risk **for this release only**; the fix (postcss ≥ 8.5.23 via Next.js upgrade or npm override + vitest /
  tinypool / glob / minimatch major bumps) is being prepared on a separate branch for the next separately
  tested release. Exposure is build-time-only with repo-owned CSS (no runtime exploit path in this app; PostCSS
  is not in the runtime server bundle traces).
- **Status at package time:** remediation prepared, verified, and committed on branch
  `work/deps-postcss-minimatch` @ `9ace1ca233f2bd3f8532a42a454aa668083af833` (parent `f6487d4`, pushed
  branch-only, `[skip netlify]`; 2 files, +31/−25: `apps/web/package.json` + `pnpm-lock.yaml` only, no app
  code). Mechanism: `pnpm.overrides` — `"postcss@8.4.31": "8.5.33"`, `"minimatch@10.2.6": "11.0.9"`.
  OSV re-checked after the upgrade: **0 vulns** for postcss@8.5.33 and minimatch@11.0.9 (fixed versions
  established from OSV, not guessed: postcss ≥ 8.5.23 required, took latest 8.5.33; minimatch fix is 11.0.1
  only, took latest 11.0.9). Local verification in the worktree: `pnpm lint` PASS (exit 0, no findings);
  `pnpm test` PASS — 23 files, **145/145 tests** (37 s); `pnpm build` PASS — compiled in 18.4 s, 11/11 pages;
  coverage run PASS — 23 files, 145/145 (exercises the `test-exclude` → minimatch 11 path). API suite NOT run
  (web-only change: no API code, schema, or shared config). `npm audit` NOT run (still BLOCKED, egress proxy 403).
  **Verdict: safe to merge later as a future separately-tested release** (full battery on that tree, same form
  as FR-02) — NOT merged, NOT deployed here. Two disclosed caveats: (1) minimatch 11 is a major bump forced
  outside its consumers' declared `^10` ranges via override — mitigated by the evidence above, but upstream
  never tested `typescript-estree@8.72.2` / `test-exclude@7.0.2` against minimatch 11, so CI deserves a glance
  when the branch is pushed (now done) and merged; (2) **residual: minimatch@9.0.9 in the same tree is also
  vulnerable to GHSA-g3hv** (OSV range 7.0.0–11.0.1; confirmed present in the lockfile via `glob@10.5.0`) —
  deliberately left alone (fix needs a glob upgrade, out of minimal scope); it needs a **separate follow-up
  decision (glob 11 upgrade)**, not a silent scope expansion. minimatch@3.1.5 is NOT affected (range starts at 7.0.0).
  Evidence logs: `~/workspace/tmp-deps-remediation/` (`pnpm-install.log`, `lint.log`, `vitest.log`,
  `vitest-coverage.log`, `next-build.log`).
- **Recommended decision:** Approve the post-release upgrade path as a separate, fully-tested release (full
  battery on the new tree); do not upgrade into the frozen `f6487d4` candidate.
- **Cost:** $0 (no paid upgrade; engineering + test-battery time in the next release).
- **Founder interaction necessary:** NO for the fix itself (engineering + full test battery on a separate branch);
  YES for shipping it (it ships only under a future release approval, same form as FR-02).
- **Completion evidence:** New tree with postcss ≥ 8.5.23 and minimatch ≥ 11.0.1 (or otherwise outside every
  affected range) shown by lockfile + OSV query with zero findings on the production closure, full battery
  green on that exact tree (API + web + E2E + Docker + drills), and npm audit either passing or still
  recorded BLOCKED with the reason (never claimed as PASS).
- **Source:** `docs/security/OSV_FOLLOWUP_POSTCSS.md` (all findings, exploitability analysis, residual-risk
  statement); `docs/security/DEPENDENCY_RISK_ASSESSMENT.md`; `FINAL_CANONICAL_RELEASE_RUNBOOK.md:78`
  (addendum governs). No gap ID exists for this in `FINAL_REMAINING_GAPS.md` — tracked in security docs only.

---

## Bucket 3 — Production security and operational readiness

### 3.1 N-12 + N-14 + FR-39 (residual) — Hosted migration channel for FUTURE migrations
- **Exact outstanding requirement:** Pick the hosted migration application channel for future migrations —
  Option A SQL Editor (works as written today) or Option B fixed apply mode (real engineering, own
  verification). **The release migrations themselves are DONE and are not part of this item:** FR-39's
  both-migrations scope was GIVEN in the final release authorization (2026-11-24 17:58 PKT) and EXECUTED —
  `20261123120000` + `20261123120001` applied hosted as one atomic transaction at 18:45 PKT, ledger 7 → 9,
  both proacls exactly `{postgres, service_role, ap_invoice_app}`, `/health` schema_version
  `20261123120002_auth_user_by_id_revoke_anon.sql` (execution ledger, Gate 3). The register text at `f6487d4`
  still shows the scope open because it predates the release; it needs a closure entry, not a re-application.
  Never re-apply migrations `00`/`01`/`02` hosted.
- **Recommended decision:** (a) SQL Editor — authorize it as the channel for the next hosted migration, with
  proacl re-check after application (register §1A A-3).
- **Cost:** $0. Manual paste + hand-recorded tracker rows (a typo in a tracker row breaks `/health`'s
  `schema_version` read).
- **Founder interaction necessary:** YES — only the founder can authorize hosted migration application and pick the channel.
- **Completion evidence:** Founder's FR-39 reply naming the channel + register closure entry recording the
  release migrations as applied hosted (date, channel, proacl read-back, `/health` read).
- **Source:** `FINAL_REMAINING_GAPS.md` N-12, N-14 + Acceptance criteria (Founder — N-12, N-14);
  `FOUNDER_DECISION_REGISTER.md` FR-39 (§2 + §1A A-3); release execution ledger Gate 3.

### 3.2 B-01 + B-02 + B-11 + D-15 + FR-19 — Hosted session-expiry check (one founder session)
- **Exact outstanding requirement:** Execute the hosted session-expiry check in a real browser on the production
  site and record it: sign in → force/past expiry → protected routes redirect and the API rejects the stale
  token (B-01/D-15); inspect the Secure cookie flag live in DevTools (B-02); read back the Render CORS setting
  + one cross-origin probe from a non-allowed origin expecting rejection (B-11). Prep is complete
  (`docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md`, script steps record the Secure flag and the CORS step).
  Sessions may never effectively expire on hosted until verified.
- **Recommended decision:** (a) Run the check when the pilot is next in front of the founder — 10-minute check
  with the prepared step-by-step script; (b) is the fallback if the founder's browser is not available
  (register §1A B-5).
- **Cost:** $0; founder time (or an authorized session).
- **Founder interaction necessary:** YES — execution is founder-side (founder's browser/session on the hosted site).
- **Completion evidence:** Dated check record with timestamps (sign-in, expiry forcing, redirect + API-rejection
  results), dated DevTools Secure-flag read-back, CORS read-back + probe result (rejection from non-allowed origin).
- **Source:** `FINAL_REMAINING_GAPS.md` B-01, B-02, B-11, D-15 + Acceptance criteria (Founder — B-01, B-02, B-11, D-15);
  `FOUNDER_DECISION_REGISTER.md` FR-19 (§2 + §1A B-5).

### 3.3 B-03 — Hosted Storage bucket `public` flag read-back + unauthenticated probe (no FR number)
- **Exact outstanding requirement:** Founder authorizes the hosted bucket read; read back the hosted Storage
  bucket `public` flag and record one unauthenticated access probe. No hosted read attempted to date; no
  founder decision number exists for this in the register.
- **Recommended decision:** Authorize the hosted bucket read + probe (read-only; same session as item 3.2 if convenient).
- **Cost:** $0.
- **Founder interaction necessary:** YES — only the founder can authorize the hosted read/probe.
- **Completion evidence:** Read-back of the `public` flag + probe result recorded (dated).
- **Source:** `FINAL_REMAINING_GAPS.md` B-03 + Acceptance criteria (Founder — B-03).

### 3.4 D-10 + FR-16 — Session architecture: SSR HttpOnly vs revocation vs accept 1h
- **Exact outstanding requirement:** Decide the session architecture: (a) SSR HttpOnly cookies, (b) JWT revocation
  list, or (c) accept the 1-hour stub-JWT window. A stolen token stays usable up to 1h with no kill switch
  (`config.py:118` `jwt_expiry_hours: int = 1`); `ap_token` is not HttpOnly; no revocation exists. Mitigations
  already verified: refresh-token revocation on sign-out, membership removal 403s a live token immediately.
- **Recommended decision:** (b) SSR HttpOnly cookies as the scoped follow-up — closes the larger class
  (JS-readable tokens); revisit revocation after (register §1A B-4).
- **Cost:** $0 now; L effort if approved (build only after the decision).
- **Founder interaction necessary:** YES — architecture decision only the founder can make.
- **Completion evidence:** Founder's FR-16 reply recorded; if (b), SSR HttpOnly implementation + full-suite
  re-run green on the implementing tree.
- **Source:** `FINAL_REMAINING_GAPS.md` D-10 + Acceptance criteria (Founder — D-10);
  `FOUNDER_DECISION_REGISTER.md` FR-16 (§2 + §1A B-4).

### 3.5 D-09 + FR-18 — Password-reset + MFA scope
- **Exact outstanding requirement:** Decide password-reset flow + MFA scope. No `reset_password` / TOTP / MFA code
  exists in `apps/api/src`, `apps/web/lib`, or `apps/web/app`. A pilot user who forgets a password has no
  self-service recovery today.
- **Recommended decision:** Supabase-native reset link for all users; MFA required for approvers and admins,
  optional for clerks (register §1A C-11).
- **Cost:** $0 now; M effort if approved.
- **Founder interaction necessary:** YES — scope decision only the founder can make.
- **Completion evidence:** Founder's FR-18 reply recorded; if approved, reset + MFA implementation + tests green.
- **Source:** `FINAL_REMAINING_GAPS.md` D-09 + Acceptance criteria (Founder — D-09);
  `FOUNDER_DECISION_REGISTER.md` FR-18 (§2 + §1A C-11).

### 3.6 N-15 — Monitoring allowlist narrowing to the filename only + first post-deploy run (FR-02 follow-up)
- **Exact outstanding requirement:** Narrow `.github/workflows/monitoring.yml` to the filename only (single
  post-deploy value) and pass the first post-deploy scheduled run. The fix is built + verified locally
  (two-value allowlist; D-GAPS2-1 corrected the post-deploy value to `20261123120002…` after the FR-40 hotfix
  added that migration; monitoring tests 9/9) but unmerged. The defect class: the probe would fail on a healthy
  post-deploy backend if the allowlist names a superseded migration. **Trigger condition now met:** the release
  deploy is confirmed live (main `f6487d4`, Netlify `6b05992bc7823e62efdb66db`, Render `dep-dc2pc0jrjlhs73ddj880`,
  `/health` schema_version `20261123120002…`), so the narrowing is executable as a follow-up — it ships via a
  future merge approval, not on this package's say-so.
- **Recommended decision:** Approve narrowing as a follow-up once the deploy is confirmed live (register §1A / gap criterion).
- **Cost:** $0.
- **Founder interaction necessary:** NO for the narrowing itself (engineering follow-up after the deploy is confirmed live); the merge it ships in is a founder approval, as with every merge.
- **Completion evidence:** Post-deploy monitoring run success + the narrowed workflow file in main (filename-only allowlist).
- **Source:** `FINAL_REMAINING_GAPS.md` N-15 + Acceptance criteria (Founder — N-15);
  `FOUNDER_DECISION_REGISTER.md` FR-02 follow-up (narrowing named in N-15 criterion).

### 3.7 B-05 + D-11 + E-07 + FR-22 — Monitoring-schedule reliability: window verdict + remedy
- **Exact outstanding requirement:** (a) Complete the 1-week observation window (28 slots, 2026-11-22 12:17 →
  2026-11-29 12:17 UTC) with a verdict: coverage rate, miss count, delay median/max. **B-05 stays OPEN — the
  window completes 2026-11-29.** Decided slots so far: **8, 3 covered (37.5%), 5 missed**, as of the triage
  verification 2026-11-24 ~15:05 UTC (11-23 18:17 success +338 min, run 45292929188; 11-24 00:17 MISSED;
  11-24 06:17 success +220 min, run 45370041104; 11-24 12:17 pending at the check); fresh `gh` re-check
  2026-11-24 ~16:47 UTC confirms runs through 11-24 09:57Z, all success. (b) Choose + apply the remedy:
  (a) re-save the workflow / (b) Actions toggle, and record a post-remedy observation window (next 6–12 slots).
  GitHub schedule is best-effort; no code fix is possible (E-07). "Monitored" stays overstated while slots keep missing.
- **Recommended decision:** (b) First (immediate, founder step, no code) — if the pattern continues, (a); record
  the 1-week log either way; do NOT "catch up" by firing the workflow repeatedly (burns minutes) (register §1A C-14).
- **Cost:** $0 (~240 GitHub Actions minutes/month, well under the 2,000-minute free allowance).
- **Founder interaction necessary:** YES — the remedy (toggle/re-save) is a founder step, and the verdict needs the founder's reading of the window.
- **Completion evidence:** `MONITORING_SCHEDULE_LOG.md` window table fully filled from `gh` data + verdict line
  (coverage rate, miss count, delay median/max); remedy applied + post-remedy window data recorded.
- **Source:** `FINAL_REMAINING_GAPS.md` B-05, D-11, E-07 + Acceptance criteria (Engineering — B-05; Founder — D-11; Infra — E-07);
  `FOUNDER_DECISION_REGISTER.md` FR-22 (§2 + §1A C-14).

### 3.8 C-09 + N-08 + FR-24 — Coverage-gate policy (staged) + S-01 literal + S-09 initdb
- **Exact outstanding requirement:** (a) Decide coverage floors (staged report-only → warn → block; API/web
  thresholds) and enforce stages 2–3 or explicitly decline them. Stage 1 (report-only: `ci.yml` `--cov` +
  uploads, explicit NO `--cov-fail-under`) is implemented + verified; no `--cov-fail-under` anywhere.
  (b) S-01: move the superuser-password literal out of tracked scripts (`scripts/db-start.sh:8`,
  `scripts/db-migrate.sh:8`) into `.env`. (c) S-09: validate + document the fresh-cluster `initdb` procedure
  (`scripts/db-init.sh` still does not exist). **The first hosted CI run is DONE** (run **45405214285** on
  `f6487d4`, all 7 jobs green) — that sub-item no longer blocks anything; a fresh hosted CI run will still be
  needed to verify stages 2–3 once enforced.
- **Recommended decision:** (a) Approve Stages 1–3 as stated (Stage 3 is the only part needing the founder —
  Stages 1–2 proceed as reporting); (b) move the literal to `.env`; (c) validate + document initdb
  (register §1A C-16).
- **Cost:** $0.
- **Founder interaction necessary:** YES — floors + the literal's location are founder decisions.
- **Completion evidence:** Founder's FR-24 reply recorded; stages 2–3 enforced (or explicitly declined) in `ci.yml`
  with a hosted CI run green on the enforcing tree; literal absent from tracked scripts; `initdb` procedure documented + validated.
- **Source:** `FINAL_REMAINING_GAPS.md` C-09, N-08 + Acceptance criteria (Founder — C-09, N-08);
  `FOUNDER_DECISION_REGISTER.md` FR-24 (§2 + §1A C-16).

### 3.9 Automatic build delivery — UNRESOLVED until an actual push demonstrates delivery (no gap ID)
- **Exact outstanding requirement:** Demonstrate that a push to `main` automatically delivers a production build
  (Netlify build triggered by the push). **Stays UNRESOLVED until an actual push demonstrates delivery.**
  Manual locked-build fallback is available (manual publish from the Netlify dashboard of the built deploy for
  the merged head; auto-publishing stays LOCKED — the publish itself is the manual founder action, never
  automatic). **No artificial commits to test it.** No register gap ID covers this exact item; the release
  procedure assumes the merge push triggers exactly ONE new deploy entry for the app-merge push.
  GitHub App permissions are VERIFIED (see header): missing repository access is ruled out; the trigger failure
  lies elsewhere (e.g. webhook delivery), which neither settings page shows.
- **Recommended decision:** Leave unresolved until the next genuine push to `main` demonstrates it; do not manufacture a test push.
- **Cost:** $0.
- **Founder interaction necessary:** NO — observation of a future genuine push demonstrates it; no founder action is the test.
- **Completion evidence:** A real (non-artificial) push to `main` producing exactly one new Netlify deploy entry
  (branch `main`, short SHA + exact merge message + timestamp match), with the build log showing the production
  context, Next.js Runtime line, `pnpm build` success + 11-route table — recorded in the execution ledger.
- **Source:** `docs/project/FINAL_RELEASE_APPROVAL_CHECKLIST.md:206–207`
  (build-verification row + STOP row); `docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md:85` (no unmarked push
  between merge and publish; any unmarked push triggers a NEW production build).

### 3.10 FR-35 — Hosted smoke-check acknowledgment (bogus-login probe; no gap ID)
- **Exact outstanding requirement:** Record the acknowledgment for the hosted smoke check's bogus-login probe
  (the only non-purely-read operation in release smoke). The probe writes no audit event, no session, no
  database row — only two log lines. Never probe with a pilot user's real email or password.
- **Recommended decision:** (a) KEEP the check in hosted smoke, with the disclosed side-effect note and a recorded
  acknowledgment (register §1A C-22).
- **Cost:** $0.
- **Founder interaction necessary:** YES — the acknowledgment must be the founder's recorded statement.
- **Completion evidence:** Founder's FR-35 reply recorded: keep the bogus-login check in hosted smoke; side effect
  acknowledged (two log lines only, no audit event).
- **Source:** `FOUNDER_DECISION_REGISTER.md` FR-35 (§2 + §1A C-22).

### 3.11 D-12 + FR-20 — GitHub 2FA by 2026-12-08
- **Exact outstanding requirement:** Enable 2FA on the founder's GitHub account before 2026-12-08. Checklist
  present (`GITHUB_2FA_CHECKLIST.md`); deadline still future; not probed (founder-side). Cheapest control on the
  account that can merge, deploy, and read config.
- **Recommended decision:** (a) Enable before the deadline; SMS is the weakest option — avoid it if an
  authenticator app is available (register §1A C-12).
- **Cost:** $0.
- **Founder interaction necessary:** YES — only the founder can enable 2FA on their own account.
- **Completion evidence:** 2FA confirmation with date recorded (`FR-20: 2FA enabled [date], authenticator app, recovery codes stored offline`).
- **Source:** `FINAL_REMAINING_GAPS.md` D-12 + Acceptance criteria (Founder — D-12);
  `FOUNDER_DECISION_REGISTER.md` FR-20 (§2 + §1A C-12).

### 3.12 D-13 + FR-23 — Fate of the old failed Render service `ap-invoice-api`
- **Exact outstanding requirement:** Decide the fate of the old failed Render service `ap-invoice-api`
  (`srv-dbt1s58ae00c739dvbdg`): delete / keep / rename, and execute it. A stale failed service invites a
  misdirected redeploy. `render.yaml` already names `payablefix` (C-12 fix present).
- **Recommended decision:** (a) Delete after the two checks (register §1A C-15).
- **Cost:** $0.
- **Founder interaction necessary:** YES — only the founder can authorize deleting the service.
- **Completion evidence:** Service state after the decision (deleted, with checks 1+2 confirmed) recorded.
- **Source:** `FINAL_REMAINING_GAPS.md` D-13 + Acceptance criteria (Founder — D-13);
  `FOUNDER_DECISION_REGISTER.md` FR-23 (§2 + §1A C-15).

### 3.13 D-14 + FR-21 — Notification settings (Netlify / Render / Supabase)
- **Exact outstanding requirement:** Confirm Netlify / Render / Supabase notification settings. Checklist present
  (`NOTIFICATION_SETTINGS.md`); settings unconfirmed. A failed deploy or down database can go unnoticed.
- **Recommended decision:** Enable all three to the same email used for GitHub; the Supabase pause warning is
  the most valuable (register §1A C-13).
- **Cost:** $0.
- **Founder interaction necessary:** YES — settings live in the founder's accounts.
- **Completion evidence:** Dated confirmation record for all three (`FR-21: Netlify on [date], Render on [date], Supabase on [date] — all to [email]`).
- **Source:** `FINAL_REMAINING_GAPS.md` D-14 + Acceptance criteria (Founder — D-14);
  `FOUNDER_DECISION_REGISTER.md` FR-21 (§2 + §1A C-13).

### 3.14 FR-17 — Nonce-CSP spike vs keep interim CSP (no gap ID)
- **Exact outstanding requirement:** Decide: (a) nonce-CSP spike (Report-Only first, so it cannot break the pilot),
  sequenced after FR-16 if both are approved, or (b) keep the interim CSP. Interim CSP keeps `'unsafe-inline'`;
  no nonce protection.
- **Recommended decision:** (a) Approve the nonce-CSP spike (Report-Only first) (register §1A C-10).
- **Cost:** $0 now; spike effort if approved.
- **Founder interaction necessary:** YES — security-architecture decision only the founder can make.
- **Completion evidence:** Founder's FR-17 reply recorded; if approved, spike report produced (Report-Only findings).
- **Source:** `FOUNDER_DECISION_REGISTER.md` FR-17 (§2 + §1A C-10).

### 3.15 FR-28 — Security-disclosure contact route (no gap ID)
- **Exact outstanding requirement:** Approve the security-disclosure contact route before any disclosure process
  is published. The draft process cannot be published without it.
- **Recommended decision:** (c) Do not publish a disclosure process yet — the product has no public security
  contact surface yet, and a published route is a commitment to respond; revisit at pilot time (register §1A C-17).
- **Cost:** $0.
- **Founder interaction necessary:** YES — publishing a response commitment needs the founder's call.
- **Completion evidence:** Founder's FR-28 reply recorded (`FR-28: (c) do not publish a disclosure process yet`).
- **Source:** `FOUNDER_DECISION_REGISTER.md` FR-28 (§2 + §1A C-17).

### 3.16 N-06 + FR-30 — Idempotency-key policy: retention + UI retry
- **Exact outstanding requirement:** Decide the idempotency-key policy: retention/expiry rule + UI retry reusing
  the stored key. Keys are kept indefinitely with no expiry rule; a UI retry today mints a fresh key. O-2/O-3
  verified fixed (dummy hash, login-timing tests 2/2; production CSP excludes localhost, vitest security-headers
  5/5); only the O-1 policy decision remains.
- **Recommended decision:** Option 1 now — keys stay in `erp_postings`, no new table; add UI Retry-posting action
  reusing the stored key; retention window decided at first real provider (register §1A C-19).
- **Cost:** $0 for the decision; Option 1 is no migration, no code beyond the UI action; Option 2 is a migration + RLS + tests.
- **Founder interaction necessary:** YES — policy decision only the founder can make.
- **Completion evidence:** Founder's FR-30 reply recorded; if Option 1, UI Retry-posting action present reusing the stored key.
- **Source:** `FINAL_REMAINING_GAPS.md` N-06 + Acceptance criteria (Founder — N-06);
  `FOUNDER_DECISION_REGISTER.md` FR-30 (§2 + §1A C-19).

### 3.17 C-07 + FR-31 — Ratify the ERP retry policy
- **Exact outstanding requirement:** Ratify the ERP posting retry policy as verified: manual retry only, same-key
  transient retry, permanent never re-called, no automatic retry. Retry semantics verified in code
  (`record_posting_failure`, `invoice_posting_failed` audit event, failed `erp_postings` row, transient/permanent
  distinction, human retry with same key, timeout-after-commit replay test); the policy itself is unratified.
  The "at most 3 attempts" wording is now scoped to the future background worker's automatic retries (D-ERP-1
  fixed); human manual retries are uncapped and audited. `get_draft_status` + `health_check` verified implemented.
- **Recommended decision:** (a) Ratify retry policy as verified (register §1A C-6).
- **Cost:** $0. (b) would need design (holding the invoice row lock + a pooled connection through backoff sleeps).
- **Founder interaction necessary:** YES — policy ratification only the founder can give.
- **Completion evidence:** Founder's FR-31 reply recorded in the register.
- **Source:** `FINAL_REMAINING_GAPS.md` C-07 + Acceptance criteria (Founder — C-07);
  `FOUNDER_DECISION_REGISTER.md` FR-31 (§2 + §1A C-6).

### 3.18 N-09 + FR-32 — Vendor-consistency leg in matching
- **Exact outstanding requirement:** Decide whether to add a vendor-consistency leg to matching (PO vendor vs
  invoice vendor). Today a wrong-PO clear needs no vendor agreement at all (`vendor_id` only at
  `domain/matching.py:70/:97/:223`; no vendor-consistency leg).
- **Recommended decision:** (a) As a scoped follow-up with an eval re-run — sequenced after the FR-02 release,
  not inside it (register §1A C-20).
- **Cost:** $0 for the decision; (a) is a scoped engineering change + eval re-run.
- **Founder interaction necessary:** YES — matching-policy change only the founder can authorize.
- **Completion evidence:** Founder's FR-32 reply recorded; if (a), leg implemented + eval re-run green.
- **Source:** `FINAL_REMAINING_GAPS.md` N-09 + Acceptance criteria (Founder — N-09);
  `FOUNDER_DECISION_REGISTER.md` FR-32 (§2 + §1A C-20).

### 3.19 N-10 + FR-33 — Consume the repaired-PO signal in match evidence
- **Exact outstanding requirement:** Decide whether to consume the repaired-PO signal in match evidence. A
  repaired-PO clear is indistinguishable from a verbatim-PO clear today (repaired PO at FALLBACK 0.85,
  `extraction/_parse.py:23/:62`).
- **Recommended decision:** (a) As a small follow-up — a display + evidence change, not a matching change; makes
  the repaired path auditable at a glance (register §1A C-21).
- **Cost:** $0 for the decision; (a) is a small engineering change.
- **Founder interaction necessary:** YES — evidence-policy decision only the founder can make.
- **Completion evidence:** Founder's FR-33 reply recorded; if (a), `po_number_repaired` flag surfaced in match evidence.
- **Source:** `FINAL_REMAINING_GAPS.md` N-10 + Acceptance criteria (Founder — N-10);
  `FOUNDER_DECISION_REGISTER.md` FR-33 (§2 + §1A C-21).

### 3.20 C-14 + FR-29 — Explainer checkpoint: fix the doc or build the review step
- **Exact outstanding requirement:** Choose (a) correct the architecture doc or (b) build a real
  explanation-review step. The architecture doc and the product disagree: the explainer "human checkpoint" is
  auto-confirmed immediately (`services/invoices.py:325`); there is no locally implementable step that does not
  presuppose the choice.
- **Recommended decision:** (a) Correct the doc — a review step is a product change for a documentation
  disagreement; build it only if a customer asks for explanation review as a feature (register §1A C-18).
- **Cost:** $0.
- **Founder interaction necessary:** YES — only the founder can choose between a doc fix and a product build.
- **Completion evidence:** Founder's FR-29 reply recorded + the chosen half executed (doc corrected, or review step built + tested).
- **Source:** `FINAL_REMAINING_GAPS.md` C-14 + Acceptance criteria (Founder — C-14);
  `FOUNDER_DECISION_REGISTER.md` FR-29 (§2 + §1A C-18).

### 3.21 N-16 + FR-38 — Admin-role scope: intended policy or over-permissive?
- **Exact outstanding requirement:** Decide the admin role's scope: (a) intended as-is, (b) narrow naming the
  powers to remove, or (c) defer until the first admin. Admin may approve any PKR total, reject any exception,
  post, and change matching tolerances; earlier docs wrongly called admin "review-only". No admin membership
  exists hosted yet; §11 recommends (C) interim deferral of new Admin memberships. No new Admin membership
  until decided.
- **Recommended decision:** (a) Intended as-is, or (c) defer until the first admin — the scope is coherent for a
  two-person pilot (the founder is the admin); do not pick (b) without naming the powers to remove (register §1A B-6).
- **Cost:** $0 for the decision; (b) is a scoped engineering change + full-suite re-run.
- **Founder interaction necessary:** YES — role-scope policy only the founder can set.
- **Completion evidence:** Founder's FR-38 reply recorded; no new Admin membership created before the answer.
- **Source:** `FINAL_REMAINING_GAPS.md` N-16 + Acceptance criteria (Founder — N-16);
  `FOUNDER_DECISION_REGISTER.md` FR-38 (§2 + §1A B-6).

---

## Bucket 4 — Real-customer onboarding readiness

### 4.1 D-01 + FR-05 — Lift the hosted financial-action hold (final permission rung)
- **Exact outstanding requirement:** Lift the hosted financial-action hold by the founder's explicit statement,
  after verification — not by any percentage, battery, or merge. The hold stays in force until FR-05 is
  explicitly answered; nothing real happens until it is lifted. No lift statement exists.
- **Recommended decision:** (b) Keep in force for now — until the FR-27 onboarding checklist is met and verified
  (register §1A B-3). Answering (a) early would be the one decision that cannot be undone by a revert.
- **Cost:** $0.
- **Founder interaction necessary:** YES — the lift is a founder statement by definition.
- **Completion evidence:** Dated lift statement recorded in the decision register, given only after the FR-27
  checklist is met and verified.
- **Source:** `FINAL_REMAINING_GAPS.md` D-01 + Acceptance criteria (Founder — D-01);
  `FOUNDER_DECISION_REGISTER.md` FR-05 (§2 + §1A B-3).

### 4.2 D-05 + FR-10 — Pilot terms: DPA / privacy / retention / deletion + counsel
- **Exact outstanding requirement:** Agree pilot terms (DPA starter, privacy draft, retention proposal, deletion
  procedure — drafts present in `docs/compliance/`) and decide counsel review. No company can legally hand over
  real invoices without these. The 7-year figure and the audit-vs-deletion tension are left to counsel.
- **Recommended decision:** Engage counsel (or a qualified adviser) for a review and rewrite; approve the drafts
  only as the review basis, never as agreed terms (register §1A B-7).
- **Cost:** $0 for the drafts. **Counsel fees, if any, are a founder decision with a quoted fee — nothing is
  committed here; flag as potentially non-$0 only if counsel charges.**
- **Founder interaction necessary:** YES — only the founder can engage counsel and agree terms.
- **Completion evidence:** Signed/agreed terms, or a recorded decision to proceed without counsel; counsel review
  outcome recorded if engaged.
- **Source:** `FINAL_REMAINING_GAPS.md` D-05 + Acceptance criteria (Founder — D-05);
  `FOUNDER_DECISION_REGISTER.md` FR-10 (§2 + §1A B-7).

### 4.3 FR-27 + E-08 — Real-data onboarding criteria + real-invoice validation protocol (incl. protocol carriage gap)
- **Exact outstanding requirement:** (a) Approve the real-data onboarding ladder (FR-27): first spot-check set 20
  invoices, labelled by the customer's approver, no invoice text leaving the system. (b) Run the real-invoice
  validation per the protocol (consent, anonymization, labelled spot-check set; matching/OCR recall + false
  auto-approval measured on real invoices) (E-08). Execution waits for a pilot customer + consent (FR-01 + FR-05).
  CARRIAGE GAP (D-GAPS2-3): the protocol (`docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md`) does NOT exist on
  the release tree — it exists only on `work/fr40-gaps` (docs-line carriage gap); it must be carried onto the
  canonical tree before it can be executed.
- **Recommended decision:** (a) Approve the ladder as stated; first spot-check set 20 invoices (register §1A B-8).
- **Cost:** $0.
- **Founder interaction necessary:** YES — only the founder can approve the onboarding ladder and obtain pilot consent.
- **Completion evidence:** Founder's FR-27 reply recorded; protocol file present on the canonical tree; validation
  report with measured recall / false-auto-approval on real invoices.
- **Source:** `FINAL_REMAINING_GAPS.md` E-08 + Acceptance criteria (Customer — E-08) + GAPS2 D-GAPS2-3;
  `FOUNDER_DECISION_REGISTER.md` FR-27 (§2 + §1A B-8).

### 4.4 D-03 + FR-06 + FR-07 + FR-08 — Currency/FX policy, credit-note workflow, pilot financial-policy bundle
- **Exact outstanding requirement:** Specify all three: (FR-06) currency & FX policy — decides INV-2026-207 and
  whether USD-supplier customers can ever use the product; (FR-07) credit-note & debit-note workflow —
  zero/negative totals have no path at all today, for any role including admin; (FR-08) pilot financial-policy
  bundle (5 decisions: multi-tax, approval levels, disputed/voided, reopening, retry, limits). Options paper
  present (`docs/project/FINANCIAL_POLICY_OPTIONS.md`).
- **Recommended decision:** FR-06 — accept the proposals for the first pilot: PKR only; no conversion; multi-tax
  goes to manual review; revisit only with a real customer invoice in hand. FR-07 — (a) separate approval chain,
  credit note linked to the original invoice; debit notes deferred until a customer asks. FR-08 — accept all four
  proposals for the first pilot; revisit the second approval level before the second customer (register §1A C-3, C-4, C-8).
- **Cost:** $0 for the decisions; implementation is engineering effort after the decisions (guard exemption + tests + UI for credit notes; conversion, if ever chosen, is rate-source recording, rounding, re-match tests).
- **Founder interaction necessary:** YES — financial policy only the founder can set.
- **Completion evidence:** Founder's FR-06/FR-07/FR-08 replies recorded; policies written into the product docs.
- **Source:** `FINAL_REMAINING_GAPS.md` D-03 + Acceptance criteria (Founder — D-03);
  `FOUNDER_DECISION_REGISTER.md` FR-06, FR-07, FR-08 (§2 + §1A C-3, C-4, C-8).

### 4.5 D-06 + FR-14 — INV-2026-207 disposition
- **Exact outstanding requirement:** Decide the disposition of INV-2026-207 (still open/undecided): decide it under
  the FR-06 policy once set, close as won't-fix, or leave as a permanent guard-test artifact. Untidy, not
  dangerous — but every open-exception audit must explain it.
- **Recommended decision:** (a) or (d) — decide it under the FR-06 policy once set; do not close a real invoice
  as won't-fix without a policy to cite (register §1A C-25).
- **Cost:** $0.
- **Founder interaction necessary:** YES — disposition of a real invoice needs the founder's call.
- **Completion evidence:** Founder's FR-14 reply recorded.
- **Source:** `FINAL_REMAINING_GAPS.md` D-06 + Acceptance criteria (Founder — D-06);
  `FOUNDER_DECISION_REGISTER.md` FR-14 (§2 + §1A C-25).

### 4.6 E-05 + FR-26 — Hosted OCR deployment option
- **Exact outstanding requirement:** Decide the hosted OCR deployment option with corrected memory figures, and run
  a hosted smoke test on real-size scans. Hosted OCR is still disabled; a scanned invoice uploaded to the pilot
  extracts nothing today. Corrected figures: Tesseract ~139–150 MB (typical) but exceeds 512 MB on oversized
  600-DPI scans (452–590 MB); RapidOCR ≥ 1 GB; Render free tier ~512 MB. Scan accuracy still below production
  gates (overbilling recall 0.75 Tesseract / 0.5833 RapidOCR vs 0.95 gate).
- **Recommended decision:** (a) Text-layer-only hosted for the first pilot (stated honestly in the sales package)
  — the pilot's invoices can be required to be text PDFs; revisit (b)/(c)/(d)/(e) when a prospect's scans demand
  it (register §1A C-7).
- **Cost:** $0 for (a)/(b); (c)/(d) paid — not authorized here.
- **Founder interaction necessary:** YES — deployment option only the founder can choose.
- **Completion evidence:** Founder's FR-26 reply recorded + hosted smoke-test result on real-size scans (if any option beyond text-layer-only is chosen).
- **Source:** `FINAL_REMAINING_GAPS.md` E-05 + Acceptance criteria (Infra — E-05);
  `FOUNDER_DECISION_REGISTER.md` FR-26 (§2 + §1A C-7).

---

## Bucket 5 — Commercial launch and first paying customer readiness

### 5.1 D-04 + FR-11 — Price + paid-pilot commercial terms
- **Exact outstanding requirement:** Decide price + paid-pilot commercial terms. No price exists today; no price,
  no paying customer, by definition. (Solo $49 is a placeholder, NOT approved — per the release record.)
- **Recommended decision:** Paid pilot at a founder-set fixed fee, then per-organisation flat fee on conversion;
  no per-exception pricing; setup fee only if itemised (register §1A C-1).
- **Cost:** $0 to decide. The pilot fee is revenue, not spend — set by the founder after discovery, never invented on a call.
- **Founder interaction necessary:** YES — only the founder can set price.
- **Completion evidence:** Founder's FR-11 reply recorded with the fee, pilot duration (4/6–8/12 weeks), and conversion terms; price recorded in the product docs.
- **Source:** `FINAL_REMAINING_GAPS.md` D-04 + Acceptance criteria (Founder — D-04);
  `FOUNDER_DECISION_REGISTER.md` FR-11 (§2 + §1A C-1).

### 5.2 E-01 + FR-13 — Discovery interviews (10 + 5), founder-led
- **Exact outstanding requirement:** Conduct 10 discovery + 5 follow-up interviews, founder-led, noted within 24h
  and scored (qualification scorecard 0–30 per prospect; problem-severity sub-score out of 9). Tracker EMPTY
  today: 0 interviews, 0 contacts, 0 commitments. Every commercial claim stays a labelled guess until these happen.
  Interviews use no real customer data and can start before Batch A completes.
- **Recommended decision:** (a) Start, in order: recruit per the criteria, run the guide, score each prospect,
  record verbatim quotes and numbers in the notes template and the evidence tracker (register §1A B-9).
- **Cost:** $0 money; founder time.
- **Founder interaction necessary:** YES — interviews are founder-led by design.
- **Completion evidence:** Tracker rows (§1/§2) + notes templates + scorecards; counts > 0 (first batch of 10 / 3).
- **Source:** `FINAL_REMAINING_GAPS.md` E-01 + Acceptance criteria (Customer — E-01);
  `FOUNDER_DECISION_REGISTER.md` FR-13 (§2 + §1A B-9); `docs/commercial/QUALIFICATION_SCORECARD.md` (scoring method).

### 5.3 E-03 + FR-12 — First target ERP, chosen from interview evidence
- **Exact outstanding requirement:** Choose the first target ERP from interview evidence (ERP-vendor tally, not
  assumed). No ERP chosen; selection criteria exist. Building the wrong adapter first wastes the largest
  engineering effort (L–XL).
- **Recommended decision:** No recommendation until FR-13 returns evidence. Do not choose here (register §1A C-2).
- **Cost:** $0 for the choice. Sandbox access and adapter effort (L–XL) follow the choice and need their own scoping.
- **Founder interaction necessary:** YES — the choice needs the founder's reading of the interview evidence.
- **Completion evidence:** Tracker §6 tally with ≥1 vendor named by prospects + founder's FR-12 reply naming the
  system and the interview evidence for it.
- **Source:** `FINAL_REMAINING_GAPS.md` E-03 + Acceptance criteria (Customer — E-03);
  `FOUNDER_DECISION_REGISTER.md` FR-12 (§2 + §1A C-2).

### 5.4 E-02 — First qualified paid pilot (signed agreement)
- **Exact outstanding requirement:** At least one qualified prospect (qualification score 24–30, no disqualifier)
  with a named buyer, a named budget signal, and a signed paid-pilot agreement. No customer, no pilot today —
  blocked by D-01/D-02/D-04/D-05/E-01, all still blocked.
- **Recommended decision:** Founder signs the first pilot once a prospect qualifies (interviews first, E-01).
- **Cost:** $0 to decide; the pilot fee is revenue (see item 5.1).
- **Founder interaction necessary:** YES — only the founder signs the first pilot.
- **Completion evidence:** Signed agreement + tracker §5 counts (qualified prospect recorded with buyer, budget signal, agreement).
- **Source:** `FINAL_REMAINING_GAPS.md` E-02 + Acceptance criteria (Customer — E-02).

### 5.5 E-04 — Real ERP provider integration (any vendor)
- **Exact outstanding requirement:** Build the real adapter for the chosen ERP, contract-tested against the vendor,
  verified on synthetic data first. Mock only today; no real provider.
- **Recommended decision:** Build only after E-03 chooses the ERP and the founder approves the adapter scope.
- **Cost:** $0 money; L–XL engineering effort after the choice (sandbox access + adapter build need their own scoping).
- **Founder interaction necessary:** YES — ERP chosen (E-03) + founder approval required before building.
- **Completion evidence:** Contract test results + integration record against the vendor, verified on synthetic data first.
- **Source:** `FINAL_REMAINING_GAPS.md` E-04 + Acceptance criteria (Customer — E-04).

### 5.6 N-01 + FR-09 — Approved-invoice correction / supersession workflow (future)
- **Exact outstanding requirement:** Design + reauthorize a genuine-correction workflow for approved invoices
  (or explicitly defer it). Option A (approved invoices are final) is decided; the future workflow still needs
  design + reauthorization. ADR-0008 present; no workflow specified.
- **Recommended decision:** (c) Defer design until a real wrong-after-approval case exists; (a) is the operating
  rule meanwhile. Do not build a bypass around Option A by another name (register §1A C-5).
- **Cost:** $0 for the decision; (b) is a design + implementation effort with fresh authorization and its own test battery.
- **Founder interaction necessary:** YES — only the founder can authorize a correction path around final approvals.
- **Completion evidence:** Founder's FR-09 reply recorded + design (if not deferred).
- **Source:** `FINAL_REMAINING_GAPS.md` N-01 + Acceptance criteria (Founder — N-01);
  `FOUNDER_DECISION_REGISTER.md` FR-09 (§2 + §1A C-5).

### 5.7 FR-15 — "Rejection is final" semantics (no gap ID)
- **Exact outstanding requirement:** Ratify the implemented behaviour: a rejection is final at the invoice level
  (the later decision is recorded in the audit trail, only the invoice-level outcome is held). Ships on the next
  merge either way; the stricter alternative strands open exceptions. Already implemented and tested
  (22 adversarial tests).
- **Recommended decision:** (a) Approve implemented behaviour (register §1A C-9).
- **Cost:** $0.
- **Founder interaction necessary:** YES — semantics ratification only the founder can give.
- **Completion evidence:** Founder's FR-15 reply recorded.
- **Source:** `FOUNDER_DECISION_REGISTER.md` FR-15 (§2 + §1A C-9).

### 5.8 FR-36 — Discount support: discount line type vs negative-amount line (no gap ID)
- **Exact outstanding requirement:** Decide discount support: (a) discount line type, (b) negative-amount line, or
  (c) defer. A discounted invoice fails the total check today with `TOTAL_MISMATCH`.
- **Recommended decision:** (c) Defer — choosing (a) or (b) without a real invoice to model would invent a
  representation no customer uses (register §1A C-23).
- **Cost:** $0 for the decision; (a)/(b) are engineering effort after the decision.
- **Founder interaction necessary:** YES — representation decision needs the founder's call (deferral included).
- **Completion evidence:** Founder's FR-36 reply recorded (`FR-36: (c) defer discount support until a real customer invoice shows how discounts are printed`).
- **Source:** `FOUNDER_DECISION_REGISTER.md` FR-36 (§2 + §1A C-23).

### 5.9 FR-37 — Rotated / skewed documents: reject vs deskew pre-pass (no gap ID)
- **Exact outstanding requirement:** Decide: (a) reject, (b) deskew pre-pass, or (c) defer. Both OCR engines fail
  closed on skewed pages; no deskew exists.
- **Recommended decision:** (c) Defer — the failure mode is safe, hosted OCR is off anyway (FR-26), and a pre-pass
  is real image-processing work with its own eval burden; build it when a prospect's scans demand it (register §1A C-24).
- **Cost:** $0 for the decision; (b) is a scoped engineering change + eval re-run.
- **Founder interaction necessary:** YES — only the founder can defer/authorize the pre-pass build.
- **Completion evidence:** Founder's FR-37 reply recorded.
- **Source:** `FOUNDER_DECISION_REGISTER.md` FR-37 (§2 + §1A C-24).

---

## §6 — Completion percentages (recomputed, evidence-based)

Method note (read first): the project percentages were computed in
`docs/project/FINAL_COMPLETION_SCORECARD.md` by a **12-area weighted scorecard** — NOT by counting gaps
and NOT from `docs/commercial/QUALIFICATION_SCORECARD.md` (that file scores individual prospects 0–30
after a discovery interview; it contributes no project percentage). The scorecard's rules, reused here
without change: overall = weighted mean of areas 1–12 with the EXECUTED weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` (sum 100); core = mean of areas 1–8;
readiness = weighted mean of areas 1, 2, 9, 10, 12 over 45 (software-only); path = mean of (overall
rounded, area-12 score, readiness rounded). **A score moves only on genuine evidence thresholds.**
Area scores below are the post-hotfix milestone's (`FR40_POSTHOTFIX_MILESTONE_RECORD.md` §6), which the
release did not change: the milestone record itself states overall stays 79% and core stays 86% after the
hotfix, readiness moves 68% → 69% on area 1's recovery (92 → 93, G-B2 remediated live). No area score is
moved here on this phase's closures alone — the closures touch areas 8 and 11 (and D-07 touches no area),
and the milestone record's own sensitivity analysis shows the rounded headlines would not move anyway.
The one counter-reading the milestone record states (area 1 reverts to 92 if the point requires BOTH
FR-39-both-migrations AND FR-40 applied hosted) is now moot: both events have occurred — migrations
`00`+`01` applied hosted 2026-11-24 18:45 PKT (ledger 9, verified) and migration `02` applied hosted
2026-11-24 ~06:32–06:36 PKT (proacl re-checked). Area 1 = 93 stands under either reading.

### §6.1 Basis counts (after closures, 94-base — the register's actual latest counts at `f6487d4`)

| Status | Before (post-hotfix milestone) | After 5 closures | Source |
|---|---|---|---|
| Completed + verified | 38 | **43** (38 + B-07 + C-02 + C-17 + C-03 + D-07) | Register summary table + this phase |
| Implemented, not sufficiently tested | 5 | **1** (B-05 only) | Register summary table + this phase |
| Still missing, locally implementable | 0 | **0** | Register summary table |
| Founder-blocked | 30 | **29** (D-07 closed) | Register summary table + this phase |
| Customer-blocked | 5 | **5** | Register summary table |
| Infra/budget-blocked | 4 | **4** | Register summary table |
| No longer necessary | 12 | **12** | Register summary table |
| **Total** | **94** | **94** | 43+1+0+29+5+4+12 = 94 ✓ |
| **Actionable** (all but Completed + No-longer-necessary) | 44 | **39** | 1+0+29+5+4 = 39 ✓ |

Gap-count cross-checks (NOT the project percentages — shown only to keep the count arithmetic honest):
overall gap-count = 43/94 = **45.7%**; actionable closed = 43/(43+39) = 43/82 = **52.4%**.
Gap-counts understate the project because the weighted scorecard credits verified area completeness
(e.g. all 15 Class-A gaps closed) rather than treating a docs gap as equal to a security gap.

### §6.2 Overall project completion — **79%** (79.28 unrounded)

Area scores 1–12 = `[93, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]`.
Overall = (93×15 + 76×10 + 90×10 + 87×8 + 82×8 + 92×10 + 89×10 + 81×5 + 40×10 + 71×5 + 94×4 + 35×5) / 100
= (1395 + 760 + 900 + 696 + 656 + 920 + 890 + 405 + 400 + 355 + 376 + 175) / 100
= 7928 / 100 = **79.28 → 79%**.
Remainder = 100 − 79.28 = **20.72 points**, split over the 39 actionable gaps by the scorecard's
gap-count method: engineering 1/39 × 20.72 = 0.53 ≈ **1** (B-05 only); founder 29/39 × 20.72 = 15.41 ≈ **15**;
customer 5/39 × 20.72 = 2.66 ≈ **3**; infra 4/39 × 20.72 = 2.12 ≈ **2**.
(Rounded parts sum to 21 vs 20.72 unrounded — rounding artifact, stated honestly; same treatment as the
scorecard's own 20-vs-21 artifact.)
Sensitivity: even if the closures moved area 8 +1 (81→82, B-07/C-17) and area 11 +1 (94→95, C-02/C-03),
overall = (7928 + 5 + 4)/100 = 79.37 → **79%** — the rounded headline does not move. No such move is
claimed here: it awaits the closure evidence in a scorecard re-verification.

### §6.3 Core software completion — **86%** (86.25 unrounded)

Core = mean of areas 1–8 = (93 + 76 + 90 + 87 + 82 + 92 + 89 + 81) / 8 = 690 / 8 = **86.25 → 86%**.
Source: same area scores as §6.2.
Sensitivity: area 8 +1 would give 691/8 = 86.375 → **86%** — unchanged rounded. No move claimed.

### §6.4 Production operational readiness — **69% software-only; 0% effective**

Readiness (software-only) = weighted mean of areas 1, 2, 9, 10, 12 over 45
= (15×93 + 10×76 + 10×40 + 5×71 + 5×35) / 45 = (1395 + 760 + 400 + 355 + 175) / 45
= 3085 / 45 = **68.56 → 69%**.
The five closures touch areas 8 and 11 only (D-07 touches no area) — none is a readiness input — so readiness
is unchanged by them.
**Effective real-data readiness = 0%** by the scorecard's own rule: it stays 0 until the hosted recovery gate
passes (item 1.1, FR-01) — "local restore is not hosted DR" (area 9, Backup, stays 40).
Operational-readiness blockers still open: item 3.1 (migration channel for future migrations), 3.6 (monitoring
narrowing), 3.7 (monitoring window + remedy, completes 2026-11-29), 3.8 (coverage floors + S-01 + S-09),
3.9 (automatic build delivery, unresolved).

### §6.5 Real-customer readiness — **0%**

Numerator/denominator: **0 of 5** customer-blocked gaps closed (E-01, E-02, E-03, E-04, E-08 — all still
blocked); **0 of 10** discovery interviews conducted; **0** real invoices validated; **0** pilot agreements signed.
Cross-check: area 12 (Customer validation) = **35** (unchanged — "0 verified interviews, 0 contacts,
0 commitments"). The software-only readiness figure (69%, §6.4) is NOT real-customer readiness: the scorecard
states effective real-data readiness stays 0 until FR-01 passes, and real-data permission stays CLOSED until
FR-01 passes AND FR-02/FR-03 are approved AND post-merge CI is green AND the founder lifts the hold (FR-05).
FR-02/FR-03 are executed (see header); FR-01 and FR-05 remain open (items 1.1, 4.1).

### §6.6 First paying customer readiness — **61%** (61.0 unrounded)

Path = mean of (overall rounded, area-12 score, readiness rounded) = (79 + 35 + 69) / 3 = 183 / 3 = **61.0 → 61%**.
Source: §6.2 overall (79), area 12 = 35, §6.4 readiness rounded (69).
What would move it: first verified interview moves area 12 off 35; FR-01 passing moves area 9 (Backup) off 40
and readiness with it; a signed pilot agreement + paid pilot fee (items 5.1, 5.4) is the existence proof, not
a score input. Nothing in this package moves it — no customer evidence exists yet.

### §6.7 Reconciliation — the older 89-base figures

The brief's baseline (Final 21% Phase-10 re-issue in the same file): Completed 37, Implemented-not-tested 7,
Still missing 0, Founder-blocked 24, Customer-blocked 5, Infra/budget-blocked 4, No longer necessary 12,
Total 89. After the same 5 closures: Completed **42**, Implemented-not-tested **3**, Founder-blocked **23**,
Total 89, actionable **35** (3+0+23+5+4). Gap-count overall = 42/89 = **47.2%**; remainder split over 35 (using
the rounded 21-point remainder): engineering 3/35 × 21 = 1.8 ≈ 2; founder 23/35 × 21 = 13.8 ≈ 14; customer
5/35 × 21 = 3; infra 4/35 × 21 = 2.4 ≈ 2 (parts sum to 21).
Why it differs from §6.1: the 89-base omits the 5 §15 gaps (N-12–N-16) and predates the N-13 closure and the
C-07/C-09/N-12/N-15 reclassifications to founder-blocked. The 94-base (§6.1) is the file's actual latest count
at `f6487d4` and is the primary basis; the area-score percentages (§6.2–§6.6) are identical under either base
because they come from area scores, not gap counts.

---

## §7 — Items that genuinely need the founder (37 of 39)

Everything below needs a founder reply, action, or signature. The two items that do NOT need the founder are
listed after, so the split is explicit rather than assumed.

| # | Item | What the founder must decide / do |
|---|---|---|
| 1.1 | D-02 / FR-01 | Authorize the first hosted backup + restore drill; set RPO/RTO/retention (or decline). **The single biggest step to a real customer.** |
| 1.2 | D-16 / E-06 / FR-04 | Approve Supabase Pro $25/mo (or $125–130/mo with PITR), or name a $0 scratch target. **Only non-$0 item in the package.** |
| 2.1 | Dependencies | Approve SHIPPING the upgrade as a future release (the fix itself needs no founder action). |
| 3.1 | N-12 / N-14 / FR-39 | Pick the hosted migration channel for future migrations (SQL Editor vs fixed apply mode). |
| 3.2 | B-01 / B-02 / B-11 / D-15 / FR-19 | Run the hosted session-expiry check in the founder's browser (10 min, script provided). |
| 3.3 | B-03 | Authorize the hosted Storage bucket read + unauthenticated probe. |
| 3.4 | D-10 / FR-16 | Choose the session architecture (SSR HttpOnly vs revocation vs accept 1h). |
| 3.5 | D-09 / FR-18 | Choose password-reset flow + MFA scope. |
| 3.7 | B-05 / D-11 / E-07 / FR-22 | Apply the monitoring remedy (toggle/re-save) and read the window verdict (due 2026-11-29). |
| 3.8 | C-09 / N-08 / FR-24 | Decide coverage floors (stages 2–3) + S-01 literal location + S-09 initdb. |
| 3.10 | FR-35 | Record the bogus-login-probe acknowledgment for hosted smoke. |
| 3.11 | D-12 / FR-20 | Enable GitHub 2FA before **2026-12-08**. |
| 3.12 | D-13 / FR-23 | Decide the fate of the old failed Render service `ap-invoice-api` (delete / keep / rename). |
| 3.13 | D-14 / FR-21 | Confirm Netlify / Render / Supabase notification settings. |
| 3.14 | FR-17 | Approve the nonce-CSP spike (Report-Only first) or keep the interim CSP. |
| 3.15 | FR-28 | Approve the security-disclosure contact route, or confirm (c) do not publish yet. |
| 3.16 | N-06 / FR-30 | Decide the idempotency-key policy (retention + UI retry). |
| 3.17 | C-07 / FR-31 | Ratify the ERP retry policy as verified. |
| 3.18 | N-09 / FR-32 | Decide the vendor-consistency leg in matching. |
| 3.19 | N-10 / FR-33 | Decide whether to consume the repaired-PO signal in match evidence. |
| 3.20 | C-14 / FR-29 | Choose: correct the explainer doc or build the review step. |
| 3.21 | N-16 / FR-38 | Decide the admin-role scope (as-is / narrow / defer). |
| 4.1 | D-01 / FR-05 | Lift (or keep) the financial-action hold — the final permission rung. |
| 4.2 | D-05 / FR-10 | Agree pilot terms; decide counsel review. |
| 4.3 | FR-27 / E-08 | Approve the real-data onboarding ladder; obtain pilot consent. |
| 4.4 | D-03 / FR-06 / FR-07 / FR-08 | Set currency/FX policy, credit-note workflow, pilot financial-policy bundle. Decides INV-2026-207. |
| 4.5 | D-06 / FR-14 | Decide INV-2026-207's disposition. |
| 4.6 | E-05 / FR-26 | Choose the hosted OCR deployment option. |
| 5.1 | D-04 / FR-11 | Set price + paid-pilot commercial terms. |
| 5.2 | E-01 / FR-13 | Lead the 10 + 5 discovery interviews. |
| 5.3 | E-03 / FR-12 | Choose the first target ERP from interview evidence. |
| 5.4 | E-02 | Sign the first qualified paid pilot. |
| 5.5 | E-04 | Approve the real ERP adapter scope (after E-03). |
| 5.6 | N-01 / FR-09 | Decide the approved-invoice correction workflow (design or defer). |
| 5.7 | FR-15 | Ratify "rejection is final" semantics. |
| 5.8 | FR-36 | Decide discount support (line type / negative line / defer). |
| 5.9 | FR-37 | Decide rotated/skewed documents (reject / deskew / defer). |

**NOT founder-necessary (2):**

- **3.6 N-15** — monitoring allowlist narrowing is engineering work (trigger condition met: deploy live);
  only the merge it ships in needs founder approval, as with every merge.
- **3.9 Automatic build delivery** — observation of the next genuine push demonstrates it; no founder action is the test.

**Sequencing note:** the founder's own order of work is the bucket order. The critical path to the first real
customer is: 1.1 + 1.2 (backup/drill target) → 4.2 (terms) → 4.3 (onboarding ladder) → 4.1 (lift the hold,
last) → 5.4 (sign the pilot). Items 5.2 (interviews) and 3.11 (2FA by 2026-12-08) can start immediately and
do not wait for anything. Nothing in buckets 3–5 unblocks bucket 1.

---

## Evidence index (pointers, not copies)

- Release: main `f6487d4cf9d06b03b7ceed9d0e70e4d88bfc9ee1`; Netlify published deploy
  `6b05992bc7823e62efdb66db` @ `f6487d4`; Render deploy `dep-dc2pc0jrjlhs73ddj880` @ `f6487d4`; Supabase
  ledger 9 rows; counts 24/15/9/6/2/81; credits 177.5/300 (verified 2026-11-24 19:13 PKT).
- CI on the merged tree: run **45405214285** (all 7 jobs green: API 510/4/0, Web 145/145 + build PASS, secret
  scan, pip-audit, E2E smoke, Docker build/start, Render blueprint) + Docker run **45405214365**; dispatch run
  **45421289228** (docker-smoke, success).
- PR closures: #3/#8/#14 merged 2026-11-24 13:01:44Z; #9 closed unmerged 13:01:46Z; #6/#7/#10/#11 closed
  2026-11-24 ~16:46 UTC with verification comments; open PRs: none.
- Preservation: `docs/commercial/` 12-file kit on branch `work/final-decision-package` @ `062c03f`.
- Register closures on this branch: `38dd576` (B-07, C-02, C-03, C-17), `5c3974c` (D-07).
- Execution ledger: `~/workspace/release-exec-logs/EXECUTION_LEDGER.md` (Gates 0–9, rollback targets).
- Scorecard: `docs/project/FINAL_COMPLETION_SCORECARD.md` (12-area weighted method, executed weights
  `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]`); milestone: `docs/project/FR40_POSTHOTFIX_MILESTONE_RECORD.md` §6.
- Dependency remediation branch: `work/deps-postcss-minimatch` @ `9ace1ca233f2bd3f8532a42a454aa668083af833`
  (pushed branch-only) — postcss 8.5.33, minimatch 11.0.9, OSV 0 vulns, lint + vitest 145/145 + build 11/11
  green locally; verdict + caveats in item 2.1. NOT merged, NOT deployed. Residual: minimatch@9.0.9 via
  `glob@10.5.0` still vulnerable to GHSA-g3hv — separate glob-11 follow-up decision owed.
- Monitoring: `.github/workflows/monitoring.yml` on main (cron `17 */6 * * *`, `workflow_dispatch`, read-only
  probe) — confirmed in place, unmodified; window completes 2026-11-29.
- Financial-action hold: ACTIVE. INV-2026-207 (USD 342,694.42, CURRENCY_MISMATCH) stays open/undecided.
  Hosted OCR disabled. Backup/restore EXECUTION founder-deferred since 2026-11-16.
