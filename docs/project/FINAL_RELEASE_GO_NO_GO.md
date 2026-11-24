**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. The Path H verdict is superseded: Path H was executed 2026-11-24. Path R remains NO-GO. The release tree for Path R is now the post-hotfix candidate `949a5ba` (tree `72223e07…`); the `60e6e4e` references in §§1–9 below are that superseded tree's record.

---

# Final Release GO / NO-GO — PayableFix (Preflight, Wave 4 + Runbook, 2026-11-23)

**Date:** 2026-11-23 (Wave 3 FINAL reconciliation 2026-11-24; Wave 4
FINALDOCS 2026-11-24). **Program:** PayableFix FINAL PRE-RELEASE
VERIFICATION. **Branch (this package):** `work/fr40-finaldocs`
(from `work/fr40-runbook` @ `d30157b`; the docs line was carried
from `work/fr40-final` @ `307c548`).
**Canonical release tree (Path R):** `work/preflight-gate-g` @ `60e6e4e`
(tree `d5db9edd…`). **Hotfix candidate (Path H):** `work/fr40-final`
@ `4d21cad` (tree `e4ba3cde…`) — the battery-verified final candidate;
file source `5c57797` (tree `3c07117b…`); branch tip `307c548`
(docs-only record commit). The three trees differ ONLY in docs.
**Base:** `main` @ `23d622d` (unchanged).

**Wave 3 FINAL reconciliation:** the scratch cherry-pick tree `d0df86b9…` is
SUPERSEDED by the real commit chain (`60e6e4e` → `533d318` → `3295b14` →
`5c57797` → `4d21cad`). MIG4-01 is RESOLVED on the hotfix tree (GAPS2 allowlist fix).
**Wave 4 FINALDOCS (this branch, `work/fr40-finaldocs`):** FR-03 names
this branch; the tip SHA is recorded in `NEXT_SESSION_HANDOFF.md` §1
and the Wave 4 coordinator delivery. **Both verdicts stay NO-GO.**

## Verdict: NO-GO — BOTH PATHS

**Path H (standalone FR-40 hotfix): NO-GO.** The fix is built, tested,
independently deployable, verifiable, and reversible — but FR-41 (a) and the
FR-39 channel are both outstanding. No technical work remains before the
founder's two replies.
**Path R (broader release): NO-GO.** The code tree is the best-verified tree
this program has ever produced — full battery green on the exact tree, rollback
proven, monitoring fixed — but the release is blocked on founder decisions and
founder-side checks that no battery can close.

**Status at a glance:**

| Gate | Result |
|---|---|
| **Path H — FR-40 hotfix (this workstream)** | **NO-GO — FR-41 (a) + FR-39 channel outstanding.** Fix built on `work/fr40-final` @ `4d21cad` (tree `e4ba3cde…`, battery-verified; file source `5c57797`, tree `3c07117b…`; branch tip `307c548`, docs-only): full API 511/3/0 on the exact tree, FR-40 suite 10/10, E2E 57/57, Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN; mandatory final battery in `FINAL_INTEGRATION_RECORD.md`. The scratch tree `d0df86b9…` is SUPERSEDED. Deployable, verifiable, reversible — not authorized. |
| Gate A — scratch merge reproduction | **PASS** (10/10 stages tree-identical; final tree `a61139be…` = `ae0e757`) |
| Gate B — migration security audit | **PASS with findings** (G-B1 HIGH found + fixed; G-B2 HIGH pre-existing NOT fixed; G-B3 fixed; 14/14 tests) |
| Gate C — monitoring compatibility | **PASS** (two-value allowlist + 7 tests; G-01 correction applied by Gate G) |
| Integration (B + C on `ae0e757`) | **PASS** (exact union, zero conflicts; 12 files +1845/−5; focused tests 28/28 + 9/9) |
| Gate G — full battery on `4eab8b7` | **PASS with one genuine defect found + fixed** (API 500/2/0, web 145/145, E2E 57/57 run 2; G-01 fixed in `60db429`) |
| Gate G2 — confirmation battery on `60e6e4e` | **PASS, ZERO failures** (API 501/2/0, web 145/145, E2E 57/57 FIRST run, Docker + drills PASS) |
| Gate D — rollback rehearsal | **PROVEN (Git)** for `4eab8b7` (116 commits, 13 first-parent reverts) and for `60e6e4e` (118 commits, 15 first-parent reverts); hosted redeploys NOT executed |
| §10 CI gate | **PROCEDURE ONLY** — no hosted CI has run on any candidate tree |
| §11 security/financial review | 217 focused tests passed; **"no HIGH" verdict SUPERSEDED for the function-ACL surface** (Gate B G-B1/G-B2) |
| §12 ERP policy | Focused run 46/46; no code change justified; "3 attempts" unscoped; FR-31 cites stale evidence |
| §14 backup/restore | Local drills PASS; **hosted gate OPEN** |
| §15 gaps | **94 gaps** (37 completed / 7 impl-not-tested / 1 still missing / 28 founder-blocked / 5 customer-blocked / 4 infra-blocked / 12 no-longer-necessary); 0 of original 89 changed status; 5 NEW (N-12–N-16) |
| §16 decisions | **40 open** (FR-01–FR-41, FR-25 closed); FR-02/FR-03 **NOT approved** (founder 2026-11-23 ~14:33 PKT; release HOLD); FR-41 (hotfix application) + FR-39 (channel) **NOT approved** (founder 2026-11-23 20:28 PKT: FR-40 prepare-locally approved, apply-hosted not yet authorized) |
| §17 customer validation | **0 interviews, 0 contacts, 0 commitments** |

## 1. What is true (the evidence for the tree)

- **The canonical tree is exactly known.** `60e6e4e` (tree
  `d5db9edd…`) = `ae0e757` + Gate B + Gate C + the four Gate G items
  (G-01, EXE001, format nit, test record). Diffs verified by Wave 4:
  `ae0e757..4eab8b7` 12 files +1845/−5; `4eab8b7..60e6e4e` 4 files
  +290/−18; `ae0e757..60e6e4e` 13 files +2117/−5. Full record:
  `FINAL_RELEASE_TREE_EQUALITY.md`.
- **The staged sequence reproduces.** Gate A: 10/10 stages
  tree-identical from `main` (final tree `a61139be…` = `ae0e757`).
  Full record: `FINAL_STAGED_MERGE_REPRODUCTION.md`.
- **The full battery is green on the exact tree.** Gate G2 on
  `60e6e4e`: API 501/2/0 (37:14), web 145/145, tsc 0, ESLint 0,
  build exit 0, E2E 57/57 FIRST run (25.5m), ruff format exit 0,
  mypy 0/42, secret scan 0, pip-audit PASS, Docker buildah exit 0 +
  fail-closed + healthy, 9 migrations clean, backup+restore drills
  PASS, monitoring live ACCEPT/ACCEPT/REJECT. Zero failures. npm
  audit BLOCKED (egress proxy 403 — not a PASS, recorded honestly).
  Full record: `FINAL_TEST_VERIFICATION.md` +
  `FINAL_TEST_VERIFICATION_CONFIRMATION.md`.
- **Rollback is proven (Git).** Gate D + delta: 15 first-parent
  reverts restore the pre-release tree `78316c03…` with zero
  conflicts. Hosted redeploys NOT executed — preserved deploy IDs:
  Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`, Render
  `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Migrations persist across
  Git rollback; DROP documented, never executed hosted. Full record:
  `FINAL_ROLLBACK_REHEARSAL.md` + `FINAL_ROLLBACK_REHEARSAL_DELTA.md`.
- **The monitoring defect is fixed and verified live.** G-01: the
  Gate C allowlist named the superseded post-deploy value; `60db429`
  corrected it to `20261123120001…`; Gate G2 verified live
  (ACCEPT live / ACCEPT pre-deploy / REJECT superseded).
- **The migration security findings are fixed where fixable.**
  G-B1 fixed by corrective migration `20261123120001` (sha256
  `7c865b01…`; `20261123120000` byte-identical, sha256 `3964d3cf…`,
  not edited); G-B3 fixed (both migrations in all 4 lists); 14/14
  tests. Full record: `FINAL_MIGRATION_SECURITY_REVIEW.md` +
  `FINAL_HOSTED_MIGRATION_PROCEDURE.md`.

## 2. Exact remaining release blockers (each must clear)

| # | Blocker | Why it blocks | What clears it |
|---|---|---|---|
| B-1 | **FR-02 NOT approved** (founder 2026-11-23 ~14:33 PKT) | No merge + deploy of `949a5ba` without the founder naming that exact commit | Founder reply: `FR-02: approve merge + deploy of 949a5ba (post-hotfix candidate, final battery verified, rollback proven)` |
| B-2 | **FR-03 NOT approved** (same ruling) | No merge of the docs branch without the founder naming it | Founder reply: `FR-03: approve merge of work/finalunblock-finaldocs @ cf175099766cc04053983c0b63c07cd698d83604` — the final docs branch; the SHA is recorded in the coordinator's final release report (verify with `git rev-parse work/finalunblock-finaldocs` before replying). A reply naming any other branch or SHA authorizes nothing. |
| B-3 | **FR-39 (D-9) open — hosted migration channel undecided** | Neither migration can be applied hosted; the new backend 500s on every ERP post without them | Founder reply naming the channel (Option A SQL Editor recommended) + authorization to apply BOTH migrations in order with the proacl re-check |
| B-4 | **FR-34 NOT re-verified** (last verified 2026-11-21 ~01:41–01:43 PKT) | The Netlify lock — not `[skip netlify]` — is what prevents an unapproved publish; hard pre-merge precondition | Founder dashboard check: "Auto Publishing Locked" badge + "Publishing is locked to this deploy" on `6b01eda00da4112d6b93b5c8`, with date + time recorded |
| B-5 | **Hosted CI never run on any candidate tree** | Post-merge CI is a hard gate before any deploy; a hosted-only failure (real Docker daemon, runner env) is undiscovered until it runs | After the separately authorized merge lands, all 7 required jobs (CI 5 + docker-smoke 2) conclude success+completed on the merge SHA (`FINAL_CI_RELEASE_GATE.md`) |
| B-6 | **G-B2 live oracle open** (`auth_user_by_id`, FR-40 / N-13) | An unauthenticated id/email oracle is live on the hosted pilot TODAY (proacl verified read-only 2026-11-23) | **Runbook correction: the fix is BUILT** (`work/fr40-final` @ `4d21cad`, tree `e4ba3cde…` — battery-verified; file source `5c57797`, carried from `work/fr40-hotfix` @ `533d318`: full API 511/3/0 on the exact tree, FR-40 suite 10/10, E2E 57/57, Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN; the scratch tree `d0df86b9…` is SUPERSEDED). The blocker is now **authorization, not construction**: founder authorizes FR-41 (a) + the FR-39 channel, then the hotfix is applied hosted as Path H (runbook §H1–§H7), with proacl re-check. It rides a LATER release only if the founder chooses FR-41 (b) — it is NOT in Path R as written. |
| B-10 | **Path H: FR-41 NOT given** | The standalone hotfix has no authorization to be applied hosted (FR-40 approved prepare-locally only, 2026-11-23 20:28 PKT) | Founder reply: `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` |
| B-11 | **Path H: FR-39 channel NOT decided** | No hosted migration can be applied without a decided channel; the channel choice does not itself authorize the application | Founder reply scoping the channel to `02` only: `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check` |
| B-7 | **FR-01 hosted backup/restore open** | Effective real-data readiness is 0; no hosted backup exists, no hosted restore ever performed | Founder authorizes FR-01 (+ FR-04 spend decision for the drill target: Pro $25/mo does NOT include PITR; PITR $100/mo add-on; Pro + 7-day PITR ≈ $125–130/mo); drill passes on a scratch target with the audit chain verified |
| B-8 | **Netlify credits NOT freshly verified** (192.8/300 as of 2026-11-22 00:42 PKT) | A publish costs 15 credits; an insufficient balance surfaces at deploy time | Founder re-reads the dashboard balance before publishing (projected ~177.8 after one publish) |
| B-9 | **Release HOLD in force** (FR-05) | The hold is the final permission rung; no percentage, battery, or merge lifts it | Founder lifts it explicitly (FR-05) only after FR-01, FR-19, FR-06, FR-07, FR-10, FR-11 are met and verified (FR-27 checklist) |

B-1–B-5 + B-8 block THIS release. B-6 and B-7 do not block the
code release (synthetic pilot, hold in force) but DO block any
real-data use — and B-6 is a live exposure that should not wait
for the release timetable.

## 3. Exact conditions that would change the verdict to GO

All of these, in order — no partial GO exists:

1. FR-34 passes (lock re-verified in the dashboard, recorded).
2. FR-02 approved naming `949a5ba` (exact commit).
3. FR-03 approved naming the final docs branch tip SHA
   (`work/finalunblock-finaldocs` @ `cf175099766cc04053983c0b63c07cd698d83604` — the SHA
   is recorded in the coordinator's final release report. A reply naming any other branch/SHA
   authorizes nothing).
4. FR-39 approved naming the channel (Option A recommended) and
   authorizing BOTH migrations hosted, in order, with the proacl
   re-check.
5. Staged merges land on `main`; tree-equality check passes
   (merged tree == `60e6e4e` tree, byte for byte).
6. Post-merge CI green on the merge SHA (all 7 required jobs
   success+completed).
7. Both migrations applied hosted via the FR-39 channel; `/health`
   reports `20261123120001_membership_lookup_revoke_anon.sql`;
   hosted proacl re-check passes (`{postgres, ap_invoice_app,
   service_role}`).
8. Render redeploy first, then Netlify publish (15 credits; balance
   re-read first), then the release smoke (§7 of the release
   checklist) — read-only plus the founder's sign-in and the
   disclosed bogus-login probe (FR-35 recorded at smoke time).
9. The hold (FR-05) stays in force after the release — the demo
   stays synthetic-only, two pilot users, mock ERP — until FR-01
   passes and FR-05 is separately lifted.

If any step fails, the verdict returns to NO-GO at that step: stop,
report, do not deploy. A failed post-merge CI run, a tree mismatch,
or a failed proacl re-check each stop the release on their own.

## 3B. Exact conditions that would change the PATH H verdict to GO

All of these, in order — no partial GO exists:

1. FR-41 (a) approved, naming the hotfix exactly:
   `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check`
2. FR-39 channel decided, scoped to `02` only (Option A SQL Editor
   recommended):
   `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check`
3. File identity verified (`5c57797`, sha256 `f92eceea…`) + hosted preflight
   passes (project ref `aizmwpvdherbyuznpzur`; 6 migrations applied; `02`
   absent; proacl is the 5-grantee set). **Battery-verified candidate is
   `4d21cad` / tree `e4ba3cde…`** (file source `5c57797` /
   `3c07117b…`; branch tip `307c548`, docs-only) — the runbook names
   `5c57797` as the file source because a runbook cannot name its own
   future SHA; the tested tree is `4d21cad`.
4. Migration applied via SQL Editor; tracking row recorded.
5. Proacl read-back is exactly `{postgres, ap_invoice_app, service_role}`;
   `/health` still reports `v1+v2-applied` (**UNCHANGED** — the expected Path H
   value); pilot login → `/auth/me` 200 → one read-only API call, no `permission
   denied`, no new 500s; counts before == after; audit events grown by zero.
6. Result recorded (date, channel, sha256, pre/post proacl, `/health`, smoke)
   in the execution ledger and `PLAN.md`; G-B2 closed in the gap register.

If any step fails, the verdict returns to NO-GO at that step: stop, report, do
not deploy anything on top of it. **Path H has no merge, no Render redeploy, no
Netlify publish, no CI gate, and no spend.** Repo reconciliation (cherry-pick `5c57797`
onto `main` — the scratch tree `d0df86b9…` is SUPERSEDED by the real chain — or deferral to a new FR-02 tree) is a
separate step needing its own authorization — it is not part of the Path H GO
conditions. If the founder chooses FR-41 (b) ("with the FR-02 release"), Path H
is NOT GO — execute neither path as written; a new canonical tree (`60e6e4e` +
`02`) must be built and verified first.

## 4. What this release does NOT authorize

Real customer data, real invoices, real money, real ERP posting,
hosted OCR, the hosted financial-action hold lift (FR-05), or any
spend beyond the 15 Netlify credits (Path R only; Path H spends $0 and
0 credits). The demo stays synthetic-only.
The G-B2 corrective migration (FR-40) is NOT in Path R — it ships only
as Path H under FR-41, or as part of a future FR-02 tree if the founder
chooses FR-41 (b). No Admin membership may be created until FR-38
is decided (§11 recommends (C) interim deferral).

## 5. Production state (unchanged throughout)

`main` @ `23d622d`; Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`;
Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`, `/health` ok; hosted
denominators 24 invoices, 15 exceptions (9 open), 6 approvals,
2 memberships, 81 audit events; INV-2026-207 open/undecided.
$0 spent in this program; nothing merged or deployed.

## 6. Scorecard (summary)

Overall **79%** (79.13; was 79.38 on `ae0e757`), core **86%**
(86.125), readiness **68%** (68.22, software-only; effective
real-data readiness 0), path **61%** (60.67). Remainder 21% split
eng 4 / founder 13 / customer 2 / infra 2 **at §15**; the CURRENT
split after the GAPS/GAPS2 bucket moves is **eng 2 / founder 14 /
customer 2 / infra 2** (N-12, N-15 → founder-blocked in GAPS; N-13 →
founder-blocked in GAPS2; 0 gaps closed). Full arithmetic (with
the corrected executed weights `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5,
4, 5]`): `FINAL_COMPLETION_SCORECARD.md` (Wave 4 milestone scorecard
appended). Gaps: 94
(`FINAL_REMAINING_GAPS.md`). Decisions: **40 open**
(`FOUNDER_DECISION_REGISTER.md` — FR-01–FR-41, FR-25 closed; FR-41
created by the GAPS workstream on `work/fr40-gaps`).

## 7. §18 — stale claims corrected in this package (per-file table)

Live docs corrected in Wave 4 (this branch). Historical reports are
labelled, NOT edited — the old claim was true when written.

| File | Stale claim | Correction (Wave 4) |
|---|---|---|
| `docs/project/FINAL_MONITORING_COMPATIBILITY_REPORT.md` (§2.2, §2.4, §3.1, §3.2, §4.2, §4.4) | Post-deploy `schema_version` = `20261123120000…` | Post-deploy value is `20261123120001…` (G-01, `60db429`); superseded `20261123120000` now REJECTED. §5 diff kept verbatim as the as-committed Gate C diff, annotated |
| `docs/project/FINAL_CANONICAL_TREE_INTEGRATION.md` (§5 Gate C row, §2) | Allowlist post-deploy = `20261123120000…`; canonical tree = `4eab8b7` | Allowlist corrected to `20261123120001…` (G-01); addendum: canonical tree is now `60e6e4e` / `d5db9edd…` |
| `docs/project/RELEASE_SEQUENCE_24PCT.md:193` | `/health` require `schema_version: v1+v2-applied` | Allowlist: `v1+v2-applied` (pre-deploy) OR `20261123120001…` (post-deploy); superseded `20261123120000` = STOP |
| `docs/project/CI_GATE_24PCT.md:23, :24, :180` | `schema_version: v1+v2-applied` as the live expectation | Filename pattern; expected `20261123120001…` on the canonical tree |
| `docs/project/FINAL_RELEASE_APPROVAL_PACKAGE.md` (§1, §2, §9, §11, §12, §13, §23, §24, §25) | Names `ae0e757` / `9b80d9f`; "ONE migration (the 8th)"; "7 already on production"; "first probe WILL fail"; R-2/R-3 unproven | Re-pointed at `60e6e4e` / this branch; TWO migrations (9 files), 6 applied hosted; probe failure RESOLVED (Gate C + G-01); R-2/R-3 proven; R-17/R-18 added; FR-39 in §24 |
| `docs/project/FINAL_MASTER_COMPLETION_REPORT.md` (§4–§7, §11, §13, §14) | Names `ae0e757`; 8 migrations; 89 gaps; 37 decisions; R-2/R-3 unproven | Re-pointed at `60e6e4e`; 9 migrations; 94 gaps; 39 decisions; R-2/R-3 proven; FR-39/FR-40 in §14 |
| `docs/project/FINAL_COMPLETION_SCORECARD.md` (whole file) | Printed weight column `[15,10,10,10,8,12,8,7,5,5,5,5]` (never reproduced the published figures: 8,111 vs published 7,876); scores on `ae0e757` | Executed weights `[15,10,10,8,8,10,10,5,10,5,4,5]` (reproduce 7,876 → 7,938 → 7,913); recomputed on `60e6e4e`: 79.13 / 86.125 / 68.22 / 60.67 |
| `docs/project/FINAL_REMAINING_GAPS.md` (P10 update paragraph) | N-09 cited as FR-31, N-10 as FR-32 (off by one) | N-09 = FR-32, N-10 = FR-33 (FR-31 is the ERP retry ratification); corrected in place with a Wave 4 note |
| `docs/project/FOUNDER_DECISION_REGISTER.md` (§1, FR-02, FR-03, FR-30) | §1 rows out of order (FR-38 as #37 before FR-23 as #34); FR-02 names `ae0e757`; FR-03 names `9b80d9f`; FR-30 reply label `FR-P7-01:` | §1 re-numbered 1–39; FR-02 names `60e6e4e`; FR-03 names this branch; FR-30 reply label corrected to `FR-30:` |
| `API.md:18, :64, :70` | Stub JWT "8 h"; `/health` `schema_version` described as a table-existence heuristic only | Stub JWT 1 h (`config.py:118`); B-04 ledger read (latest filename in `public.schema_migrations`; heuristic only as fallback) |
| `DATABASE.md:69, :73` | "7 migrations"; `/health` schema version as heuristic, "not a migration-ledger read" | 9 migrations (both new files named); B-04 ledger read |
| `docs/operations/MONITORING.md:57, :62, :70, :364` | Check expects `schema_version: v1+v2-applied` | Allowlist (`v1+v2-applied` pre-deploy / `20261123120001…` post-deploy); superseded value = incident |
| `docs/operations/HEALTH_CHECK_RUNBOOK.md:17, :47, :54` | Steps expect `v1+v2-applied`; "other than `v1+v2-applied` = incident" | Allowlist in steps 2/4; superseded `20261123120000` = incident (Gate B migration missing); :17 keeps the production-today value with the post-deploy note |
| `docs/operations/RECOVERY.md:5` | "7 migrations on production and on the candidate (an 8th exists on the P6 branch)" | 9 migration files in the candidate tree; 6 applied hosted |
| `docs/DEPLOYMENT.md:24` | "All 7 migrations are live" (+ 7-file list) | "All 9 migrations are live" (+ 9-file list) |
| `docs/compliance/BACKUP_RESPONSIBILITIES.md:19` | "all 7 migrations … (An 8th migration … exists on `work/21pct-p6-security`, pending integration)" | All 9 migrations; 8th + 9th in the canonical tree `60e6e4e`, unmerged; 6 applied hosted |
| `docs/compliance/TENANT_ISOLATION_MODEL.md:22` | "`supabase/migrations/` (7 migrations)" | 9 migration files |
| `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md:15` | "7 migrations applied; schema `v1+v2-applied`" | 6 migrations applied hosted (Gate B read-only check 2026-11-23); schema `v1+v2-applied` (pre-B-04 code) |
| `docs/project/COST_AND_FREE_TIER_REVIEW.md:172` | "7 migrations applied, schema `v1+v2-applied` (RC-3 record)" | 6 migrations applied hosted; same schema note |
| `docs/project/EXECUTION_LEDGER.md:48` | "7 migrations, FORCE RLS, hash chain" | 9 files in the canonical tree, 6 applied hosted (Wave 4 correction marked inline) |
| `docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md:166, :175` | "7 migrations on production and the candidate" | 9 files in the candidate tree; 6 applied hosted |
| `docs/operations/RELEASE_CHECKLIST.md` (header, §1 E2E gate, §7) | Names `ae0e757` as the last tested tree; `/health` expects `v1+v2-applied` | Names `60e6e4e` / `d5db9edd…` + deployment requirements (FR-34 → FR-02 → FR-39 → post-merge CI → Render → Netlify); E2E last run 57/57 FIRST run on `60e6e4e` (25.5m); health allowlist |
| `docs/operations/ROLLBACK_CHECKLIST.md:64` | `/health` expects `v1+v2-applied` | Allowlist (`v1+v2-applied` / `20261123120001…`); superseded value noted |

### Historical reports — labelled, NOT edited

| File | Why not edited |
|---|---|
| `docs/phase2-report-2026-11-15.md:196`, `docs/project/GAP_MATRIX_27_PERCENT.md:281`, `docs/project/MASTER_27_PERCENT_EXECUTION_REPORT.md:646`, `docs/project/MASTER_COMPLETION_REPORT.md:951` | "7 migrations" was true when written; these are dated program records |
| `docs/project/FINAL_REMAINING_GAPS.md:949` | The §15 finding record itself — it accurately describes the state at §15 time and names the files for Wave 4 |
| `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md:256`, `docs/backup-restore.md:59, :124` | Historical drill records on specific trees (`d17a9c7`-era / `ae0e757`); true when written — the 9-migration drills are recorded in `FINAL_TEST_VERIFICATION.md` / G2 confirmation |
| `docs/project/FINAL_EXECUTION_LEDGER.md:445`, `docs/project/CI_GATE_24PCT.md:26` | Already record the PR9 billing-block error correctly |
| `docs/project/RELEASE_PROCEDURE_21PCT.md` | The executable procedure — re-pointed by reference in the approval package §2 Wave 4 note; the procedure file itself is not rewritten in this package (its §1.0.5 scratch-reproduction precondition is now satisfied by Gate A) |

### Discrepancies found (not silently fixed)

1. **PR9_COVERAGE_CHECK.md line 65 cannot be corrected from this
   branch — CORRECTED (Runbook, 2026-11-23).** The file
   (`docs/recovery/PR9_COVERAGE_CHECK.md`) now EXISTS on this branch —
   carried verbatim from `60e6e4e` (71 lines, byte-identical) by the GAPS
   merge (`8f4ca03`). Line 65 says "GitHub Actions is billing-blocked" —
   wrong (CI run 45000173314 succeeded 2026-11-22, re-verified live via
   `gh run list` 2026-11-23: completed/success, workflow CI,
   2026-11-22T07:52:14Z). Lines 1–71 are NOT edited (verbatim carry); a
   dated correction footer is appended to the file on this branch, and the
   correction is recorded in `FINAL_CANONICAL_RELEASE_RUNBOOK.md` Appendix A
   (item A-2) and in the approval package §12. The wrong line still ships in
   the canonical tree `60e6e4e`; correct it when the file is next touched on
   the code line. Do not re-open the tree for it. (Already recorded in
   `FINAL_EXECUTION_LEDGER.md:445`, `CI_GATE_24PCT.md` §2, approval package
   §12/R-13.)
2. **The §11 "no HIGH" verdict is superseded for the function-ACL
   surface.** §11 (217 focused tests) passed every financial control
   it tested, but its F-14 row took the revoke-from-PUBLIC at face
   value and never checked the hosted proacl. Gate B then found HIGH
   G-B1 (new, in the P6-01 fix) and HIGH G-B2 (pre-existing, live
   hosted). The §11 verdict stands for the financial controls it
   tested; it does not stand as a whole-tree "no HIGH" claim.
   Recorded as N-12/N-13.
3. **FR-30's reply label was `FR-P7-01:`, not `FR-30:`.** The Phase 7
   workstream tag, not the register number. Corrected in the
   register (the §4 provenance row keeps the tag as history).
4. **The register §1 priority table was mis-ordered** (FR-38 listed
   as #37 before FR-23 as #34). Re-numbered sequentially 1–39.
5. **The scorecard's printed weights never reproduced its figures**
   (8,111 vs published 7,876). Corrected to the executed weights;
   no score changes because of it.
6. **The Final 21% package bundled the hosted migration into FR-02.**
   With TWO migrations and an undecided channel, the authorization
   is split out as FR-39 — never bundled with deployment approval,
   money, or the hold lift.
7. **Netlify credits (192.8/300, 2026-11-22) and the FR-34 lock
   (2026-11-21) are NOT freshly verified** and cannot be verified
   from this environment. Both are release blockers (B-4, B-8),
   not footnotes.
8. **npm audit is BLOCKED in both Gate G batteries** (egress proxy
   403). It is recorded as BLOCKED, never as PASS. 17 dev-only JS
   findings remain open from earlier work (not re-audited here).
9. **The Gate G2 branch (`31f1381`) is a confirmation record, not
   part of the release tree.** Its tree (`04d3d454…`) differs from
   `60e6e4e` by that one record file. Adding anything to `60e6e4e`
   invalidates the Gate D rollback proof and the Gate G battery.

### Runbook corrections (2026-11-23, `work/fr40-runbook`)

Full table: `FINAL_CANONICAL_RELEASE_RUNBOOK.md` Appendix A (items A-1–A-15).
Headlines:

10. **Approval package §11:422 + §16:681 named `20261123120000…` as the
    post-deploy `/health` value.** The Path R post-deploy value is
    `20261123120001…` (G-01, `60db429`). §16 corrected in place; §11
    annotated (its `20261123120000` was the true `ae0e757`-battery value).
11. **Approval package §2/§3/§11/§14/§15/§16/§22 were written against
    `ae0e757` with inline Wave-4 correction notes.** The runbook is now the
    operator's source: each path states its own values with no inline
    supersession.
12. **"All nine migrations are live" is now wrong.** Ten files exist on the
    hotfix line (`60e6e4e`: 9; `533d318`: 10; `5c57797`: 10); six are applied hosted.
    Per-branch counts: runbook §1.2.
13. **B-6 reworded: the FR-40 fix is BUILT** (`5c57797`, carried from `533d318`; full API 510/3/0,
    FR-40 suite 10/10, E2E auth 17/17). The blocker is authorization (FR-41
    + FR-39), not construction. New blockers B-10 (FR-41) and B-11 (FR-39
    channel) added in §2; Path H conditions-to-GO added as §3B.
14. **Decisions count is 40 open, not 39** (FR-01–FR-41, FR-25 closed).
15. **Migration `20261123120002`'s header comment ("applies cleanly after
    20261123120001") is a sequencing note, not a dependency.** Applicability
    on the 6-migration hosted state is proven (hotfix log `06b`). The file is
    never edited.
16. **This workstream's own first scratch tree hash `e272e342…` is VOID**
    (buggy regex resolution; `bash -n` failed). The correct resolved
    standalone tree was `d0df86b9…` (FR-40 suite 10/10) — **SUPERSEDED
    (Wave 3 FINAL) by the real chain `60e6e4e` → `533d318` → `3295b14` →
    `5c57797`; never cite it as current.**
17. **Test-slot protocol assumed one lock file serializes all runs — false in
    practice.** MIG4 runs pytest under `~/workspace/fr40-test-lock`; the
    program protocol is `~/workspace/preflight-test-lock`. The divergence
    caused two failed verification runs in this workstream before a clean
    10/10 re-run. Future runs must check `ps` for sibling pytest AND use the
    program lock.
18. **`60db429` tree abbreviation transposed in the carried records.**
    `FINAL_ROLLBACK_REHEARSAL_DELTA.md:107, :127` (and the coordinator state)
    write `bbbbccbe…`; the verified value is `bbbbcceb…`
    (`bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab`). The runbook cites the
    corrected form; the delta doc itself is a carried verification record and
    is not edited here (its revert sequence uses commit SHAs and its proof is
    unaffected).

## 8. Companion artifacts (the 16)

1. `FINAL_RELEASE_GO_NO_GO.md` — this file.
2. `FINAL_STAGED_MERGE_REPRODUCTION.md` — Gate A (10/10 PASS).
3. `FINAL_RELEASE_TREE_EQUALITY.md` — Gate A + integration (exact
   construction of `60e6e4e`).
4. `FINAL_MIGRATION_SECURITY_REVIEW.md` — Gate B (carried in from
   `work/preflight-gate-b` @ `9f45da1`).
5. `FINAL_HOSTED_MIGRATION_PROCEDURE.md` — Gate B procedure
   (carried in from `9f45da1`).
6. `FINAL_MONITORING_COMPATIBILITY_REPORT.md` — Gate C (carried in
   from `work/preflight-gate-c` @ `816bf8c`), CORRECTED to the
   `20261123120001` post-deploy value + G-01.
7. `FINAL_ROLLBACK_REHEARSAL.md` + `FINAL_ROLLBACK_REHEARSAL_DELTA.md`
   — Gate D + delta (carried in from `work/preflight-gate-d-scratch`
   @ `009a7c4` and `work/preflight-gate-d2-scratch` @ `de7fc5e`).
8. `FINAL_TEST_VERIFICATION.md` — Gate G (carried in from
   `work/preflight-gate-g` @ `60e6e4e`) +
   `FINAL_TEST_VERIFICATION_CONFIRMATION.md` — Gate G2 (carried in
   from `work/preflight-gate-g2` @ `31f1381`).
9. `FINAL_RELEASE_APPROVAL_PACKAGE.md` — re-pointed at `60e6e4e` /
   this branch (Wave 4).
10. `FINAL_MASTER_COMPLETION_REPORT.md` — re-issued for `60e6e4e`
    (Wave 4).
11. `FINAL_COMPLETION_SCORECARD.md` — weights corrected, recomputed
    79.13 / 86.125 / 68.22 / 60.67 (Wave 4).
12. `FINAL_REMAINING_GAPS.md` — §15 94-gap register (carried in
    from `work/preflight-gaps15` @ `a0967e4`; FR-number collision
    corrected).
13. `FOUNDER_DECISION_REGISTER.md` — §16 (**40 open decisions incl.
    FR-39/FR-40/FR-41**; Wave 4 + GAPS).
14. `FIRST_PAYING_CUSTOMER_PLAN.md` — §17 (carried in from
    `work/preflight-customer` @ `adeaaf0`).
15. `CUSTOMER_VALIDATION_TRACKER.md` — §17 (carried in from
    `adeaaf0`; 0 interviews, all response fields empty).
16. `NEXT_SESSION_HANDOFF.md` — complete handoff (Wave 4).
17. `FINAL_CANONICAL_RELEASE_RUNBOOK.md` — the single executable runbook
    (Runbook, 2026-11-23; Wave 3 FINAL reconciliation 2026-11-24): Path H (standalone FR-40 hotfix @ `5c57797`) +
    Path R (broader release @ `60e6e4e`), non-contradictory by construction.
18. `FR40_RELEASE_STRATEGY.md` — Phase 3 strategy decision (Runbook,
    2026-11-23): Strategy A recommended, conditional on FR-41 + FR-39,
    with dependency evidence (hosted app never calls the function; migration
    independent of `20261123120000/01`; resolved standalone tree `d0df86b9…`
    10/10 — SUPERSEDED, Wave 3 FINAL).
19. `FINAL_RELEASE_APPROVAL_PACKAGE.md` §0 + §27 — two-package structure
    (Runbook, 2026-11-23): Package H (complete hotfix approval package) +
    Package R; stale `/health` values corrected (§11, §16); FR-41 in §24;
    R-19/R-20 in §23.

Supporting (not counted among the 16): `FINAL_CI_RELEASE_GATE.md`
(§10, from `work/preflight-ci` @ `ba8e4a0`),
`FINAL_SECURITY_FINANCIAL_REVIEW.md` +
`ADMIN_LEAST_PRIVILEGE_PROPOSAL.md` (§11, from
`work/preflight-sec` @ `550c480`), `docs/erp/PHASE12_ERP_POLICY.md`
(§12, from `work/preflight-erp` @ `995f9f9`),
`docs/backup-restore.md` + `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md`
(§14, from `work/preflight-backup` @ `49d27d2`),
`FINAL_CANONICAL_TREE_INTEGRATION.md` (from
`work/preflight-integration` @ `4eab8b7`, corrected),
`DRAFT_FINAL_REPORT_TO_PARENT.md` (draft §20 final report — the
coordinator verifies and delivers the final version).

## 9. Boundaries observed

$0 spent. No merge into `main`. No deploy/publish. No hosted changes.
No Netlify preview. No customer/prospect contact. No real customer
data. No hosted financial actions. Financial-action hold ACTIVE.
`main` verified at `23d622d` first and last. Branch pushed ONLY.
No PRs. No execution-risk notice fired in this workstream.

---

## 10. Wave 4 addendum (FINALDOCS, 2026-11-24) — final docs branch

**Branch:** `work/fr40-finaldocs` (from `work/fr40-runbook` @
`d30157b`). This section is the Wave 4 change record for this file
(plus the header, status-table, B-2/B-6, §3, §3B, and §6 edits
above). §§1–9 above are the Wave 3 FINAL record, unchanged except
as noted.

### What Wave 4 changed in this verdict

- **Path H candidate is now named by its battery-verified tree:**
  `4d21cad` / `e4ba3cde…` (file source `5c57797` / `3c07117b…`;
  branch tip `307c548`, docs-only). The Wave 3 text named only
  `5c57797`; the battery evidence is on `4d21cad`. The three trees
  differ ONLY in docs.
- **Path H evidence is now the full battery, not the partial set:**
  API **511/3/0** on the exact tree (was 510/3/0 on `533d318`),
  E2E **57/57** full suite (was auth-only 17/17), Docker + drills
  PASS, Phase 16 rollback RED→GREEN→RED→GREEN. npm audit BLOCKED.
- **FR-03 now names this branch** (`work/fr40-finaldocs`); the tip
  SHA is recorded in `NEXT_SESSION_HANDOFF.md` §1 and the Wave 4
  coordinator delivery (a doc inside a commit cannot name that
  commit's own future SHA — the handoff/push log is the authority
  for the tip SHA, per the preflight precedent).
- **Remainder split corrected to current:** eng 2 / founder 14 /
  customer 2 / infra 2 (was the §15 split eng 4 / founder 13).
  Scores are unchanged (79% / 86% / 68% / 61%).

### What Wave 4 did NOT change

- **Both verdicts stay NO-GO.** Path H: FR-41 (a) + FR-39 channel
  outstanding. Path R: FR-02/FR-03/FR-39/FR-34 outstanding, hosted
  CI never run, credits not freshly verified. No approval was given
  or assumed in Wave 4.
- No test was re-run, no code or migration was changed, nothing was
  merged, deployed, published, or spent ($0). Production is
  unchanged (`main` @ `23d622d`; hold ACTIVE).
- The decision batches for the founder are in
  `FOUNDER_DECISION_REGISTER.md` §1A (Batch A: FR-41/FR-40, FR-39,
  FR-34, FR-02, FR-03 — the only batch that dominates immediate
  release preparation; Batch B: before real customer data; Batch C:
  commercial/future). Recommendations are not approvals.
- The operator-ready checklist is
  `FINAL_RELEASE_APPROVAL_CHECKLIST.md` (one concise checklist, not
  another report). The draft final report is
  `DRAFT_ACCELERATED_COMPLETION_REPORT.md` (16 items, two separate
  verdicts).
