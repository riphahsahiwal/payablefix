# PayableFix — Next Session Handoff (Accelerated Completion, Wave 4 FINALDOCS)

**Date:** 2026-11-24. **Program:** PAYABLEFIX — ACCELERATED COMPLETION
AND RELEASE DECISION (founder directive 2026-11-23 ~23:58 PKT).
**Recommendation: NO-GO** (see `FINAL_RELEASE_GO_NO_GO.md` — two
separate verdicts, Path H and Path R).
This file is the exact state for whoever picks the work up next.
Nothing here is approved, merged, deployed, or spent. Read
`DRAFT_ACCELERATED_COMPLETION_REPORT.md` for the 16-item final
report (the coordinator verifies and delivers the final version);
read `FINAL_COMPLETION_SCORECARD.md` for the evidence behind the
numbers (weighted scorecard unchanged + separate milestone
scorecard); read `FINAL_EXECUTION_LEDGER.md` for the full
implementation + test history; read
`FINAL_RELEASE_APPROVAL_CHECKLIST.md` for the one concise
operator-ready checklist.

> **Update — Final combined release sequence (2026-11-24, T4, `work/finalunblock-finaldocs`):**
> The final release sequence supersedes the `60e6e4e` wording in this file.
> Application candidate is now `work/posthotfix-candidate` @
> `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac` (tree `72223e07…`, battery
> GREEN: API 512/2/0, web 145/145, E2E 57/57); FR-02 names that SHA
> (checklist Gate 2). Docs vehicle is now `work/finalunblock-finaldocs`
> @ SHA per the coordinator's final release report (FR-03 names that
> branch/SHA, not `work/posthotfix-finaldocs` @ `e682fad` and not
> `work/fr40-finaldocs`). Release lands as exactly two merges — app
> merge first (token-free `--no-ff`, tree `72223e07…`), docs merge
> second (`(docs-only) [skip netlify]`, docs-only resolution) — and
> rolls back as exactly 2 reverts, docs merge first (T1 rehearsal:
> zero conflicts; wrong order conflicts on 51 files). Post-release
> `/health` is `20261123120002…`, ledger 9 rows. §1's "Canonical
> release tree" row (`60e6e4e`) and §2's FR-02 wording below are the
> superseded record; read the head above as current. Governing docs:
> runbook §F, checklist Gates 1–15.
>
> **Update — FR-40 post-hotfix milestone (2026-11-24, `work/posthotfix-milestone`):**
> FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT; migration
> `20261123120002` applied hosted via SQL Editor ~06:32–06:36 PKT; parent
> independently re-verified read-only ~06:36–06:38 PKT (proacl
> `{postgres, service_role, ap_invoice_app}`, ledger 7 rows incl. `02`,
> `/health` still `v1+v2-applied`, counts unchanged 24 / 15 / 9 open / 6 / 2 / 81,
> approver smoke passed). **G-B2 CLOSED; N-13 CLOSED** (first gap closed since the
> Final 21% program); area 1 recovers 92 → 93, overall stays **79%** rounded
> (79.28), readiness 68% → **69%**; counts Completed 37 → **38**,
> Founder-blocked 31 → **30**, actionable 45 → **44**; open decisions 40 → **39**
> (FR-41 closed). Path H is DONE — do not re-execute. Path R stays **NO-GO**
> (FR-02/FR-03 not approved, FR-34 outstanding, hosted CI never run); Path R as
> written is invalidated by Path H having run first (runbook §R11) and needs a
> new integrated tree. Hold stays **ACTIVE**. Full record:
> `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. §2/§5 below are corrected in place
> for the authorization + blocker state; §3/§4/§7 remain the Wave 4
> pre-application snapshot.

## §1 — Where everything is (branches, SHAs, trees)

| Ref | Branch | HEAD | Tree |
|---|---|---|---|
| Production base | `main` | `23d622d` (`23d622dcf420fc082e3dcc7e449a59366febf4d6`) | `78316c03435ee1f3596e6d9688a68fbd1fe0e468` |
| **Canonical release tree** | **`work/preflight-gate-g`** | **`60e6e4e` (`60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`)** | **`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`** |
| Gate G2 confirmation (referenced, NOT merged into the release tree) | `work/preflight-gate-g2` | `31f1381` (`31f13813fa3f777aae55c31ead9f99d3ea8ba85b`) | `04d3d4546e552e9b8fa75e3b63d31a92d5b975b9` |
| Integration tree | `work/preflight-integration` | `4eab8b7` (`4eab8b700bdc5892c758241d1a509b216705992f`) | `dbdb344d7440646ac69aef104cac67968b4412fa` |
| Integration merge (pure B+C union) | `work/preflight-integration` | `d8822b3` | `a094db27e6bc3ca22a2fffe5f93976ebc96f40ea` |
| Final 21% tree (SUPERSEDED) | `work/21pct-final-integrated` | `ae0e757` (`ae0e7578feff51ba3de1221680e831e5313e48db`) | `a61139be42238b3a5ba8f2be5ea40795fb36a775` |
| Gate A reproduction (tree-identical to `ae0e757`) | `work/preflight-gate-a` | `ea2d8bd` | `a61139be42238b3a5ba8f2be5ea40795fb36a775` |
| Gate B | `work/preflight-gate-b` | `9f45da1` | `7c3fdf86…` |
| Gate C | `work/preflight-gate-c` | `816bf8c` | `9e0bb5d6…` |
| Gate G fix commit | `work/preflight-gate-g` | `60db429` | `bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab` |
| §11 security/financial | `work/preflight-sec` | `550c480` | — |
| §12 ERP | `work/preflight-erp` | `995f9f9` | — |
| §14 backup | `work/preflight-backup` | `49d27d2` | — |
| §15 gaps | `work/preflight-gaps15` | `a0967e4` | `b8c8d287…` |
| §17 customer | `work/preflight-customer` | `adeaaf0` | — |
| §10 CI gate | `work/preflight-ci` | `ba8e4a0` | — |
| Deliverables base | `work/24pct-final-deliverables` | `0e3322a` | `e7062b3f…` |
| **Hotfix candidate (Path H)** | **`work/fr40-final`** | **`4d21cad` (`4d21cadcbaec4612cf1650f51052d8eb794df227`)** | **`e4ba3cde0f36648cdbddeaa3a584887b6dddc58a`** |
| Hotfix file source (what the operator pastes/checks) | `work/fr40-final` | `5c57797` (`5c5779746b55c82b63b19f0c9ab8eccc609773f1`) | `3c07117b089ec99ddc58fbe88ed01441419420d4` |
| Hotfix branch tip (record only, docs-only) | `work/fr40-final` | `307c548` (`307c54870459c1c13468c88d44ecc03e10dda5bd`) | `e6030d7fcdb516dcf92ad4be24bc8252ca63fec3` |
| FR-40 hotfix commit | `work/fr40-hotfix` | `533d318` (`533d318bc124287fa0b43eeb7ff39c716a5db65a`) | `77d565a68d9a6672162e5da9fad90124761fb1be` |
| GAPS2 (Milestone 2) | `work/fr40-gaps2` | `3295b14` (`3295b140f51cff97fa02db8c7d9e65c21c72358e`) | `90093d9172f4e3198424b62cd3333acfc93ca7a9` |
| MIG4 (migration inventory) | `work/fr40-mig4` | `e171eb9` (`e171eb9ae3842c82832d2aa7f82716e14188b7b6`) | `05764c1ce8fb233bb8ab40f6dcd0fbf693df0530` |
| Runbook (base of this branch) | `work/fr40-runbook` | `d30157b` (`d30157b3a30be71d6cb6b70738937c3673bb2df2`) | `17bbcbae74625a38296b2afde80f4412922993e1` |
| Gate D rollback proof HEAD | — | `3e508b4` (`3e508b4f43a8c86d25d29e9750bc7ce8b0927056`) | `78316c03435ee1f3596e6d9688a68fbd1fe0e468` (= main tree) |
| **Docs (THIS branch)** | **`work/fr40-finaldocs`** | **(tip SHA + tree: see the push log `~/workspace/fr40-final-logs/finaldocs/` — this file was written before the final push; the log + the Wave 4 coordinator delivery are the authority for the tip SHA)** | **(see push log)** |

- **Main checkout:** `~/workspace/ap-invoice-exception-agent`
  (repo `riphahsahiwal/payablefix`; `main` @ `23d622d`, RC-3,
  released 2026-11-22 ~00:19 PKT — production is UNCHANGED).
- **This worktree:**
  `~/workspace/ap-invoice-exception-agent-worktrees/fr40-finaldocs`,
  branch `work/fr40-finaldocs` (from `work/fr40-runbook` @
  `d30157b`).
- **Other worktrees:** `fr40-final`, `fr40-hotfix`, `fr40-gaps`,
  `fr40-gaps2`, `fr40-mig4`, `fr40-runbook`, `fr40-fin`, `fr40-npm`,
  `fr40-erp` (under `~/workspace/ap-invoice-exception-agent-worktrees/`).
- **Logs (this program):** `~/workspace/fr40-final-logs/`
  (`fr40/`, `gaps/`, `gaps2/`, `mig4/`, `runbook/`, `final/`,
  `fin/`, `npm/`, `erp/`, `finaldocs/`).
  Prior programs: `~/workspace/preflight-final-logs/` and
  `~/workspace/21pct-final-logs/final/` (logs 01–25).
- **Coordinator state:** `~/workspace/21pct-coordinator-state.md`
  (Phases 1–14 + E2E rerun); prior program:
  `~/workspace/24pct-coordinator-state.md`.
- **Production:** Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`;
  Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Rollback
  targets are those two (coordinator ruling D-8 — do not re-open).
  Netlify credits last verified 192.8/300 (2026-11-22 00:42 PKT —
  NOT re-verified since; no Netlify CLI in env; projected ~177.8
  after one 15-credit publish). FR-34 lock last verified
  2026-11-21 ~01:41–01:43 PKT — NOT re-verified since.

## §2 — The release candidates (the only things awaiting approval)

- **Path H (standalone FR-40 hotfix):** `work/fr40-final` @ `4d21cad`
  (tree `e4ba3cde…`, battery-verified; file source `5c57797`, tree
  `3c07117b…`; branch tip `307c548`, docs-only). FR-41 (a) + FR-39
  channel (scoped to `02` only) — GIVEN + EXECUTED 2026-11-24 (see the
  update block at the top). No merge, no deploy, no publish, $0.
- **App release (Path R):** `work/posthotfix-candidate` @ `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`
  (tree `72223e07…`). FR-02: `approve merge + deploy of 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac (post-hotfix integrated tree 72223e07…, mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED)`.
- **Docs release:** `work/finalunblock-finaldocs` (tip SHA per §1 /
  push log + coordinator delivery). FR-03: `approve merge of
  work/finalunblock-finaldocs @ <tip-SHA>`.
- **Hosted migrations:** FR-39, separate from FR-02 — BOTH files,
  in order, via the chosen channel, with the proacl re-check. (Path H
  scope decided + executed 2026-11-24; BOTH-files scope still open.)
- Do NOT approve `d17a9c7`, `53c7d3b`, `df333b8`, `ae0e757`, or `60e6e4e` as
  the release — the canonical tree supersedes them. Do NOT approve
  `9b80d9f`, `134c619`, `work/preflight-final-docs`,
  `work/fr40-runbook`, or `work/fr40-final` as the docs — this branch
  supersedes them. A generic "ship it" does not authorise the
  release. **FR-02/FR-03 were NOT approved** (founder 2026-11-23
  ~14:33 PKT; release HOLD). **FR-41 (a) + FR-39 (Path H scope) GIVEN
  2026-11-24 ~06:29 PKT and EXECUTED ~06:32–06:36 PKT** (see the update
  block at the top); FR-39 both-migrations scope still NOT given.
  (Founder 2026-11-23 20:28 PKT: FR-40 prepare-locally approved — the
  apply-hosted half has since been authorized and executed.)

## §3 — Scorecard (final, preflight re-issue + Wave 4 milestone scorecard)

Overall **79%** (79.13; was 79.38 on `ae0e757` — UNCHANGED rounded),
remaining **21%** (eng 4 / founder 13 / customer 2 / infra 2 **at
§15**; CURRENT split eng 2 / founder 14 / customer 2 / infra 2 after
the GAPS/GAPS2 bucket moves — N-12, N-15, N-13 → founder-blocked),
core **86%** (86.125 — UNCHANGED rounded), readiness **68%**
(68.22, software-only; effective real-data readiness stays **0**
until the hosted recovery gate passes), first-customer path **61%**
(60.67 — UNCHANGED rounded). 94 gaps: Completed 37,
Implemented-not-tested 5, Still missing locally 0,
Founder-blocked 31, Customer-blocked 5, Infra/budget-blocked 4,
No-longer-necessary 12. **0 gaps closed in this milestone; 0 of the
original 89 gaps changed status; 5 NEW gaps (N-12–N-16).** Three areas
moved −1 in preflight (area 1 93→92, area 8 82→81, area 10 72→71).
**CORRECTION:** the printed weight column was wrong — executed weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` reproduce the
published figures (7,876 → 7,938 → 7,913). Full arithmetic +
separate milestone scorecard: `FINAL_COMPLETION_SCORECARD.md`.
Milestone headline: FR-40 hotfix verified-local (hosted remediation
NOT done); canonical release passes mandatory local gates on
`4d21cad`; production NOT deployed; hosted recovery NOT demonstrated;
customer discovery 0/10; validation 0/5; paid pilot — no commitment.

## §4 — Verification summary (all gates)

| Gate | Result | Evidence |
|---|---|---|
| A — staged-merge reproduction | PASS (10/10 stages tree-identical) | `FINAL_STAGED_MERGE_REPRODUCTION.md`; logs `gate-a/` |
| B — migration security audit | PASS with findings (G-B1 HIGH fixed, G-B2 HIGH NOT fixed, G-B3 fixed; 14/14) | `FINAL_MIGRATION_SECURITY_REVIEW.md`, `FINAL_HOSTED_MIGRATION_PROCEDURE.md`; logs `gate-b/` |
| C — monitoring compatibility | PASS (allowlist + 7 tests; G-01 corrected by Gate G) | `FINAL_MONITORING_COMPATIBILITY_REPORT.md`; logs `gate-c/` |
| Integration B+C | PASS (exact union, 0 conflicts; 12 files +1845/−5; 28/28 + 9/9) | `FINAL_CANONICAL_TREE_INTEGRATION.md`; logs `integration/` |
| G — full battery on `4eab8b7` | PASS (API 500/2/0, web 145/145, E2E 57/57 run 2; G-01 found + fixed) | `FINAL_TEST_VERIFICATION.md`; logs `gate-g/` |
| G2 — confirmation on `60e6e4e` | PASS, ZERO failures (API 501/2/0, web 145/145, E2E 57/57 FIRST run) | `FINAL_TEST_VERIFICATION_CONFIRMATION.md`; logs `gate-g2/` |
| D — rollback | PROVEN (Git) for `4eab8b7` + `60e6e4e` (15 reverts, 0 conflicts) | `FINAL_ROLLBACK_REHEARSAL.md` + `…_DELTA.md`; logs `gate-d/`, `gate-d2/` |
| §10 CI gate | PROCEDURE ONLY (no hosted CI on any candidate tree) | `FINAL_CI_RELEASE_GATE.md`; logs `ci/` |
| §11 security/financial | 217 focused tests passed; "no HIGH" SUPERSEDED for function-ACL surface | `FINAL_SECURITY_FINANCIAL_REVIEW.md`, `ADMIN_LEAST_PRIVILEGE_PROPOSAL.md`; logs `sec/` |
| §12 ERP | Focused run 46/46; no code change justified | `docs/erp/PHASE12_ERP_POLICY.md`; logs `erp/` |
| §14 backup | Local drills PASS; hosted gate OPEN | `docs/backup-restore.md`, `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md`; logs `backup/` |
| §15 gaps | 94 gaps (see §3) | `FINAL_REMAINING_GAPS.md`; logs `gaps15/` |
| FR-40 hotfix (local) | VERIFIED LOCAL — migration `20261123120002` (sha256 `f92eceea…`); FR-40 suite 10/10; focused 81/0; full API 510/3/0 on `533d318`; hosted G-B2 confirmed fresh (proacl 5-grantee); standalone verdict YES | `FR40_SECURITY_HOTFIX_PACKAGE.md`, `FR40_FUNCTION_PRIVILEGE_AUDIT.md`, `FR40_MIGRATION_TEST_REPORT.md`; logs `fr40/` |
| Wave 3 battery (on `4d21cad`) | GREEN except npm audit BLOCKED — API 511/3/0, web 145/145, E2E 57/57 (both first runs interrupted by VM replacements, clean reruns green), Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN | `FINAL_TEST_VERIFICATION.md` §11; `FINAL_INTEGRATION_RECORD.md`; logs `final/` |
| MIG4 migration inventory | 10 files / 6 applied / 3 awaiting / 1 stub; sequence 82/82; MIG4-01 resolved by GAPS2; MIG4-02/03 recorded | `FINAL_MIGRATION_INVENTORY.md`; logs `mig4/` |
| §17 customer | 0 interviews confirmed; plan finalized (M8: 10-Q discovery script, 5-Q validation script, security FAQ, buyer checklist, volume assumptions, onboarding checklist, founder checklist for first five) | `FIRST_PAYING_CUSTOMER_PLAN.md`, `CUSTOMER_VALIDATION_TRACKER.md` (EMPTY); logs `customer/` |

npm audit BLOCKED in both Gate G batteries and in the Wave 3 battery
(egress proxy 403 — not a PASS). Hosted CI never run. **One
execution-risk notice fired in Wave 4** (baseline-verification exec,
call id `call_01a20a80d4f370ff8c82b75f70361b43`) — flagged content not
processed; recorded in `FINAL_EXECUTION_LEDGER.md` (Wave 4 incident)
and `~/workspace/fr40-final-logs/finaldocs/01-baseline-verification.log`
§5; reported to the coordinator.

## §5 — Blockers (founder decisions, in order — decision batches §1A)

**Batch A first (dominates immediate release preparation):**

1. **FR-41 (a)** — DONE 2026-11-24: GIVEN ~06:29 PKT, applied hosted
   ~06:32–06:36 PKT, verified ~06:36–06:38 PKT. G-B2 closed; N-13 closed.
   No longer a blocker — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.
   (Authorization wording was:
   `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check`.)
2. **FR-39** — hosted migration authorization (channel; BOTH migrations
   for Path R, `02` only for Path H scope).
3. **FR-34** — Netlify lock re-verification (founder dashboard
   action, pre-merge): `FR-34: Netlify lock verified [date + time]
   — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8`.
4. **FR-02** — app release (`949a5ba`).
5. **FR-03** — docs release (this branch, `work/finalunblock-finaldocs`).

**Batch B (before real customer data):** FR-01 (hosted backup/restore),
FR-04 (Pro $25/mo; PITR is a $100/mo add-on, NOT in Pro), FR-05 (hold
stays in force), FR-16/FR-19 (session security), FR-38 (admin-role
scope — §11 recommends (C) interim deferral of new Admin
memberships), FR-10/FR-27 (pilot legal/data-protection), FR-13 (lead
the 10 + 5 interviews — can start before Batch A completes).
**Batch C (commercial/future):** FR-11 (price), FR-12 (first ERP),
FR-06 (currency/FX), FR-07 (credit notes), FR-09 (approved-invoice
amendments), FR-31 (ERP retry policy), FR-26 (hosted OCR), and the
remaining operational refinements. Full batches with one recommended
option each: `FOUNDER_DECISION_REGISTER.md` §1A.

6. **FR-35** — smoke acknowledgment at smoke time: `bogus-login
   probe run, 403 as expected, log lines only, no audit event`.

39 open decisions total (FR-01–FR-41, FR-25 + FR-41 closed). Full register:
`docs/project/FOUNDER_DECISION_REGISTER.md`. **Do NOT bundle
hosted migrations, money, deployment, and lifting the hold into
one authorization.**

## §6 — Open operator steps (not founder decisions)

- **B-05 monitoring window verdict owed 2026-11-29** (2 window
  rows logged in `docs/operations/MONITORING_SCHEDULE_LOG.md`).
- **Post-deploy follow-up (owed once the deploy is confirmed
  live):** narrow the monitoring allowlist to the filename only
  (remove `v1+v2-applied`).
- **GitHub 2FA by 2026-12-08** (founder-side); re-confirm the
  GitHub notification email (2026-11-18 record
  `abdullahmughal1749@gmail.com` vs the Google primary change
  2026-11-04).
- **Old Render service `ap-invoice-api`
  (`srv-dbt1s58ae00c739dvbdg`) disposition owed** (FR-23).
- **PR9_COVERAGE_CHECK.md:65 billing-block line** — wrong, file
  exists only on the code line; correct when next touched; do not
  re-open the tree for it.
- **FR-24 S-01 password-literal location** still owed as a founder
  decision (literal verified in `scripts/db-start.sh:8` and
  `scripts/db-migrate.sh:8`; value never reproduced in docs).

## §7 — The 16 artifacts (this branch, `docs/project/` unless noted)

1. `FR40_SECURITY_HOTFIX_PACKAGE.md` — FR-40 hotfix package + Wave 4
   addendum (final candidate `4d21cad` / `e4ba3cde…`, battery, rollback).
2. `FR40_FUNCTION_PRIVILEGE_AUDIT.md` — §2.4 audit + Wave 4 §7 (MIG4
   cross-check + MIG4-03 note).
3. `FR40_MIGRATION_TEST_REPORT.md` — FR-40 tests + Wave 4 §9 (Wave 3
   battery + MIG4 sequence evidence).
4. `FINAL_RELEASE_GO_NO_GO.md` — NO-GO both paths + Wave 4 addendum (§10).
5. `FINAL_RELEASE_APPROVAL_PACKAGE.md` — two packages (H + R) + Wave 4
   §28.
6. `FINAL_CANONICAL_RELEASE_RUNBOOK.md` — the single executable runbook
   (Path H triple-SHA statement; Path R); FR-03 names this branch.
7. `FINAL_MIGRATION_INVENTORY.md` — 10 files / 6 applied / 3 awaiting /
   1 stub (from `e171eb9`) + Wave 4 §11 (MIG4-01 resolved).
8. `FINAL_TEST_VERIFICATION.md` — Gate G record + §11 Wave 3 battery on
   `4d21cad` (API 511/3/0, web 145/145, E2E 57/57, Docker, drills, npm
   BLOCKED).
9. `FINAL_CI_RELEASE_GATE.md` — post-merge CI gate (procedure only;
   hosted CI never run; branch protection 403) + Wave 4 §12.
10. `FINAL_ROLLBACK_REHEARSAL.md` — Gate D proof `3e508b4` stands +
    Phase 16 hotfix RED→GREEN→RED→GREEN (Wave 4 §10).
11. `FINAL_REMAINING_GAPS.md` — §15 94-gap register (37/5/0/31/5/4/12;
    0 closed in this milestone) + Wave 4 addendum.
12. `FOUNDER_DECISION_REGISTER.md` — 40 open decisions + §1A decision
    batches (A/B/C, one recommended option each) + FR-03 naming this
    branch.
13. `FIRST_PAYING_CUSTOMER_PLAN.md` — M8 finalized (10-Q discovery
    script, 5-Q validation script, security FAQ, buyer checklist,
    volume assumptions, onboarding checklist, founder checklist for
    the first five conversations).
14. `FINAL_COMPLETION_SCORECARD.md` — weighted scorecard UNCHANGED
    (79% / 86% / 68% / 61%) + separate milestone scorecard.
15. `FINAL_EXECUTION_LEDGER.md` — per-workstream evidence, Wave 4
    discrepancies (incl. A-15 `bbbbcceb…`, lock-file collisions, VM
    replacements, umask trap, execution-risk notice).
16. `NEXT_SESSION_HANDOFF.md` — this file.

Plus (not counted among the 16): `FINAL_RELEASE_APPROVAL_CHECKLIST.md`
— one concise operator-ready checklist (FR-34, FR-02, FR-03, FR-39,
FR-40/FR-41, tree equality, post-merge CI, migrations, deploy,
credits, smoke, hold, rollback); `DRAFT_ACCELERATED_COMPLETION_REPORT.md`
— draft final report, 16 items, two separate verdicts;
`CUSTOMER_VALIDATION_TRACKER.md` — EMPTY (0 interviews);
`FINAL_INTEGRATION_RECORD.md` — Wave 3 battery record (carried).

## §8 — Next steps (in order)

1. Coordinator verifies this package and delivers the final report
   (filling the docs tip SHA + tree from the push log, §1).
2. Founder answers Batch A, in order: FR-41 (a) + FR-39 channel
   (Path H scope) for the hotfix; FR-34 (dashboard lock check) —
   pre-merge precondition, no exceptions; FR-02 (`60e6e4e`),
   FR-03 (this branch) — separate one-line replies.
3. If Path H is authorized: apply `02` hosted via the FR-39 channel;
   proacl re-check (`{postgres, ap_invoice_app, service_role}`);
   `/health` still `v1+v2-applied`; smoke; record; close G-B2.
4. If Path R is authorized: staged merges land on `main`;
   tree-equality check passes; post-merge CI green on the merge SHA
   (all 7 required jobs).
5. Both migrations applied hosted via the FR-39 channel; `/health`
   reports `20261123120001…`; proacl re-check passes.
6. Render redeploy, then Netlify publish (15 credits; balance
   re-read first), then release smoke (FR-35 recorded).
7. Hold stays in force. FR-01 drill proceeds on its own track (FR-04
   spend decision first).
8. Customer track (§17 / M8): founder leads the 10 + 5 interviews
   personally, using the §5.13 10-question script and the §13
   first-five checklist; 6–8-week pilot recommended (founder
   decides); acceptance tests T-1–T-10; staged onboarding Stages 0–7
   with a hard real-data stop at Stage 3.

## §9 — Environment notes

- $0 spent throughout; nothing merged/deployed; production
  unchanged; hold still ACTIVE.
- Hosted CI NOT run (no PR — would create an unapproved Netlify
  preview). Post-merge CI is a hard release gate
  (`FINAL_CI_RELEASE_GATE.md`).
- `workflow_dispatch` cannot gate the first merge that introduces
  it (workflow must be in the default branch; main's `ci.yml` has
  no dispatch trigger). CI triggers are push-to-main + PRs only.
- GitHub Actions is NOT billing-blocked for this repo (CI run
  45000173314 success 2026-11-22).
- Keep scratch under `~/workspace`, never `/tmp`. TMPDIR under
  the project for any test runs. Commits with
  `-c user.name="Team MAD" -c user.email="riphahsahiwal@users.noreply.github.com"`
  and `[skip netlify]` in the message; push branch-only, no PRs.
- **Do NOT add anything to `60e6e4e`.** Any change to the canonical
  tree invalidates the Gate D rollback proof and the Gate G
  confirmation battery. The Gate G2 confirmation doc lives on its
  own branch (`31f1381`) for exactly this reason.
- Execution-risk boundary: if any tool result carries an
  execution-risk / system security notice, STOP the affected
  operation, record the exact notice text + call id, and report
  it. **One such notice fired in Wave 4** (baseline-verification
  exec, call id `call_01a20a80d4f370ff8c82b75f70361b43`) — the
  flagged content was not processed; see `FINAL_EXECUTION_LEDGER.md`
  (Wave 4 incident) and the baseline log
  `~/workspace/fr40-final-logs/finaldocs/01-baseline-verification.log`
  §5. The coordinator is asked to confirm the scoping.
