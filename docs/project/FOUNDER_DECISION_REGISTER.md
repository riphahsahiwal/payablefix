# PayableFix — Founder Decision Register

**Date:** 2026-11-23. **Base:** `main` @ `23d622d` (RC-3, released
2026-11-22). **Scorecard baseline:** 79% complete, 21% remaining
(3 engineering / 14 founder / 3 customer evidence / 2
infrastructure — GAP-count approximation over 40 actionable
gaps, see `FINAL_COMPLETION_SCORECARD.md`; was 4 / 12 / 3 / 2
in the 24% program — C-07 and C-09 advanced to founder-blocked
in the Final 21% program because their local content is now
verified on the integrated final tree). **Update (Final 21%, Phase 11,
2026-11-23):** 36 open decisions (FR-01–FR-37, FR-25 closed);
FR-02 now names the re-resolved combined tree `df333b8`
(pending Phase 14 re-confirmation — see FR-02); FR-24 coverage
floors replaced by the Phase 8 staged proposal; FR-26 memory
evidence corrected again (see the flagged contradiction);
new decisions FR-30–FR-37 (idempotency, retry ratification,
F-1/F-2, Netlify lock, smoke acknowledgment, discounts, rotated
documents); D-06 added to §3 (coordinator ruling on rollback
targets — not a founder ruling, do not re-open it); P6-01 and the
P7 fixes recorded as implemented in §6 (they are NOT in the
`df333b8` tree — see FR-02).
**Update (Final 21%, Phases 15–16, 2026-11-23):** 37 open
decisions (FR-01–FR-38, FR-25 closed). FR-02 now names the FINAL
integrated tree `work/21pct-final-integrated` @ `ae0e757`
(tree `a61139be…`) — Phase 14 re-confirmation is DONE (full
battery green on that exact tree, incl. clean 57/57 E2E rerun
and the 8-migration backup/restore drill with step 7); `df333b8`
is superseded as the approval target. FR-04 corrected: PITR is a
$100/mo add-on, NOT included in Pro $25/mo. FR-26 corrected
again: Tesseract exceeds 512 MB on oversized 600-DPI scans
(452–590 MB) — see FR-26. New decision FR-38 (admin-role scope:
intended policy or over-permissive, from the Phase 13 legal
review). FR-02's approval now also covers applying migration
`20261123120000_decider_membership_lookup.sql` to the hosted
project (the release's only migration; see FR-02).
**Update (Preflight, Wave 4, 2026-11-23):** **39 open decisions
(FR-01–FR-40, FR-25 closed).** FR-02 now names the canonical tree
`work/preflight-gate-g` @ `60e6e4e` (tree `d5db9edd…`) — `ae0e757`
is superseded as the approval target (Gate G battery + Gate G2
confirmation on the exact tree; rollback PROVEN for it). The
release now carries **TWO** migrations (`20261123120000` +
`20261123120001`); applying them hosted is a NEW separate decision
**FR-39** (D-9 channel choice) — it is NOT bundled into FR-02.
New decision **FR-40**: the G-B2 corrective migration for the live
`auth_user_by_id` oracle (separate founder-authorized step). The
G-01 monitoring-value correction is a recorded fact (§6), not a
decision — the fix is already in the tree. FR-02/FR-03 were **NOT
approved** (founder 2026-11-23 ~14:33 PKT; release HOLD stays).
Scorecard re-issued with the corrected executed weights
(`FINAL_COMPLETION_SCORECARD.md`): overall 79% (79.13), core 86%
(86.125), readiness 68% (68.22), path 61% (60.67); remainder 21%
split eng 4 / founder 13 / customer 2 / infra 2. FR-03 now names
this branch, `work/preflight-final-docs` (tip SHA + tree in
`NEXT_SESSION_HANDOFF.md`). §1 priority order re-numbered
sequentially (it had FR-38 listed as #37 before FR-23 as #34).
FR-30's "Reply with" label corrected (`FR-P7-01:` → `FR-30:`).
**Update (Wave 4 FINALDOCS, 2026-11-24, `work/fr40-finaldocs`):** **40 open
decisions (FR-01–FR-41, FR-25 closed) — unchanged.** New §1A below orders
the same 40 decisions into three decision batches (A: before the security
fix / general release; B: before real customer data; C: commercial/future),
one recommended option each with cost/consequences + exact authorization
wording. Recommendations are NOT approvals. FR-03 now names this branch,
`work/fr40-finaldocs` (tip SHA per `NEXT_SESSION_HANDOFF.md` §1 +
coordinator delivery). FR-41 is the operative hotfix-application decision
in Batch A (FR-40's prepare half was approved 2026-11-23 20:28; its
apply-hosted half lives in FR-41). No decision was closed, added, or
re-worded in Wave 4 except FR-03's vehicle.
**Update (Post-hotfix milestone, 2026-11-24, `work/posthotfix-milestone`):**
**39 open decisions (FR-01–FR-41, FR-25 + FR-41 closed). FR-41 (a) GIVEN
2026-11-24 ~06:29 PKT** (`FR-41: (a) authorize applying the prepared FR-40
hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl
re-check`) **+ EXECUTED ~06:32–06:36 PKT** (migration `20261123120002`
applied hosted via SQL Editor; verified read-only ~06:36–06:38 PKT —
proacl `{postgres, service_role, ap_invoice_app}`, ledger 7 rows incl. `02`,
`/health` still `v1+v2-applied`, counts unchanged, approver smoke passed).
**FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT** (`FR-39 (Path H scope):
authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql
hosted, via (a) SQL Editor, with proacl re-check`) **+ executed with it;
the both-migrations scope is still open. G-B2 CLOSED; N-13 CLOSED.**
FR-41 (b) ("with the FR-02 release") was NOT given. Full record:
`FR40_POSTHOTFIX_MILESTONE_RECORD.md`.
**Update (Production pilot release, 2026-11-24):** **FR-02 + FR-03 GIVEN +
EXECUTED — CLOSED** (release merges `b421d0d` / `c0ef157`; production pilot
release accepted COMPLETE on main @ `f6487d4`). **FR-39 both-migrations scope
GIVEN** in the final release authorization (2026-11-24 17:58 PKT) **+
EXECUTED** 18:45 PKT (migrations `20261123120000` + `20261123120001` applied
hosted as one atomic transaction via the SQL Editor; ledger 7 → 9 rows,
both proacls exactly `{postgres, service_role, ap_invoice_app}`, `/health`
`20261123120002…`; migration `02` NOT re-applied — execution ledger, Gate 3).
**37 open decisions remain** (FR-01–FR-41 minus FR-02, FR-03, FR-25, FR-41);
FR-39 stays open in residual form only — the channel choice for FUTURE
migrations (decision-package item 3.1; §1A A-3). The "NOT APPROVED" /
"still open" lines below are the pre-release record and are superseded by
this entry for FR-02, FR-03, and the FR-39 release scope; do not re-open
them. Evidence: `FINAL_DECISION_PACKAGE.md` header + §3.1.
**Update (FR-34 closure, 2026-11-25):** **FR-34 PASSED 2026-11-24 17:50 PKT +
post-publish re-verified — CLOSED** (pre-merge Netlify check: published deploy
`6b01eda00da4112d6b93b5c8` MATCH, Auto Publishing Locked YES, credits 192.6/300;
re-confirmed post-publish — lock STILL on, "Published main@f6487d4"; record
carried from `work/finalunblock-fr34-record` @ `006e758` into
`FINAL_RELEASE_APPROVAL_CHECKLIST.md` Gate 1). **36 open decisions remain**
(FR-01–FR-41 minus FR-02, FR-03, FR-25, FR-34, FR-41) — this resolves the
36-vs-37 count discrepancy (decision package counts 36 open treating FR-34
closed). The standing rule — re-verify the lock immediately before every
future merge — carries forward as process, not as an open decision.
**Status:** the single consolidated register of every decision only
the founder can make. It supersedes the decision lists in
`FOUNDER_ACTION_PLAN.md`, `REMAINING_GATES.md`, and
`GAP_MATRIX_27_PERCENT.md` (Class D) as the list of record — those
documents remain the evidence; this register is the checklist.
Nothing in this register is decided by the act of writing it.

**How to use it:** each entry is answerable in one reply. The
"Reply with" line at the end of each entry gives the exact words.
Decisions are ordered by business + security impact (§1). A
one-line answer per entry is enough; anything longer is welcome
but never required. **No entry here authorizes a merge, a deploy,
a payment, a hosted action, or customer contact by itself** — each
approval names its exact commit, amount, or scope, and the
engineering follow-up happens only after that approval.

**Standing rules that no entry overrides:** $0 unless the entry
says otherwise; the hosted financial-action hold stays in force
until FR-05 is explicitly answered; no real customer data, no
prospect contact by the agent, no secrets in chat or documents.

**Sources reconciled:** `FOUNDER_ACTION_PLAN.md` (12 items, 2026-11-22),
`REMAINING_GATES.md` (G/M/C/E/FD tables, 2026-11-22),
`GAP_MATRIX_27_PERCENT.md` (78 gaps, D-01–D-16, E-01–E-08),
`FINAL_RELEASE_CANDIDATE_PACKAGE.md` (candidates 1/1A/2),
`COMPLETION_SCORECARD.md` (76%), P0 `docs/security/AUDIT_27PCT.md`
(FD-P0-1–FD-P0-4, K-1/K-2), P1
`docs/project/27PCT_P1_RELIABILITY_REVIEW.md` (F1/F2, R1–R5) and
`docs/recovery/RECOVERY_SPEC.md`, P2
`docs/project/FINANCIAL_POLICY_OPTIONS.md` (8 decisions), P3
`docs/commercial/PRICING_MODELS_COMPARED.md`,
`docs/commercial/PAID_PILOT_PREPARATION.md`,
`docs/compliance/DATA_PROCESSING_AGREEMENT_STARTER.md`,
`RETENTION_POLICY_PROPOSAL.md`, `DATA_DELETION_PROCEDURE_PROPOSAL.md`,
`docs/operations/GITHUB_2FA_CHECKLIST.md`,
`NOTIFICATION_SETTINGS.md`,
`OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`,
`MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`. **Final 21%
sources added (Phase 11):** Phase 5
`docs/project/RELEASE_PROCEDURE_21PCT.md` (Netlify lock, smoke
safety audit, rollback D-8); Phase 6
`docs/project/21PCT_P6_SECURITY.md` (S-01, P6-01, F-1/F-2);
Phase 7 `docs/erp/PHASE7_ERP_VERIFICATION.md` (idempotency,
retry, C-07); Phase 8 `docs/project/PHASE8_CI_COVERAGE_REPORT.md`
(coverage floors, docker-smoke re-resolution); OCR
`docs/ocr/OCR_DEPLOYMENT_PLAN.md` §2 (memory-figure
contradiction resolution) and `docs/ocr/OCR_EVAL_27PCT.md`
(skew cells); `docs/project/FINANCIAL_POLICY_OPTIONS.md` §8
(discounts).

---

## §1 — Priority order (business + security impact)

| # | ID | Decision | Why it is here |
|---|---|---|---|
| 1 | FR-41 (FR-40 hotfix application) | Standalone security hotfix: apply the prepared `auth_user_by_id` revoke hosted — the live unauthenticated id/email oracle on the hosted pilot (proacl was the 5-grantee set, verified 2026-11-23). FR-40 prepare-locally APPROVED 2026-11-23 20:28. **GIVEN 2026-11-24 ~06:29 PKT + EXECUTED ~06:32–06:36 PKT — CLOSED** (proacl now `{postgres, service_role, ap_invoice_app}`; G-B2 closed, N-13 closed — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`), separate from FR-02/FR-39/FR-05 |
| 2 | FR-39 (D-9 / N-14) | Hosted migration authorization — channel choice for BOTH migrations. **Path H scope (`02` only) GIVEN 2026-11-24 ~06:29 PKT + executed; BOTH-migrations scope GIVEN 2026-11-24 17:58 PKT + EXECUTED 18:45 PKT — CLOSED for the release migrations** (ledger 7 → 9 rows, `/health` `20261123120002…`). The release migrations are applied hosted; the channel choice now governs only FUTURE migrations (see §1A A-3 / decision-package item 3.1). Separate from FR-02 by design — never bundled with deployment approval |
| 3 | FR-34 (P5) | Netlify lock re-verification (founder-side, pre-merge) **— PASSED 2026-11-24 17:50 PKT + post-publish re-verified, CLOSED** (published deploy `6b01eda00da4112d6b93b5c8` MATCH, Auto Publishing Locked YES, credits 192.6/300) | The lock — not `[skip netlify]` — is what prevents an unapproved publish |
| 4 | FR-02 (D-07a/M-5) | Approve merge + deploy of `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac` (post-hotfix integrated tree `72223e07…`; mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED) **— GIVEN + EXECUTED 2026-11-24, CLOSED (release merge `b421d0d`)** | Ships P6-01 admin-post fix, P7 ERP fixes, P10 N-11 fix, OCR F-1 fix, docker-smoke re-resolution + two new migrations; production now runs the release tree |
| 5 | FR-03 (D-07b/M-5) | Approve docs branch `work/finalunblock-finaldocs` (merge) **— GIVEN + EXECUTED 2026-11-24, CLOSED (docs merge `c0ef157`)** | Makes the repo the source of truth; unblocks every later review |
| 6 | FR-01 (D-02/G-3) | Hosted backup + restore authorization | Single biggest step to a real customer; without it real-data readiness is effectively 0 |
| 7 | FR-04 (D-16/E-06) | Supabase Pro $25/month, or an alternative scratch target | The unblocker for FR-01's restore drill — no free slot exists |
| 8 | FR-38 (P13) | Admin-role scope: intended policy or over-permissive? | Admin may approve any PKR total, reject any exception, post, and change matching tolerances — no admin membership exists hosted yet; §11 recommends (C) interim deferral of new Admin memberships |
| 9 | FR-05 (D-01/G-5) | Lift the hosted financial-action hold | The final permission rung; nothing real happens until it is lifted |
| 10 | FR-06 (D-03a/C-1) | Currency & foreign-exchange policy | Decides INV-2026-207 and whether USD-supplier customers can ever use the product |
| 11 | FR-07 (D-03b/FD-P0-4/C-2) | Credit-note & debit-note workflow | Zero/negative totals have no path at all today, for any role including admin |
| 12 | FR-10 (D-05/C-4) | Pilot terms: DPA / privacy / retention / deletion + counsel | No company can legally hand over real invoices without these |
| 13 | FR-11 (D-04/C-3) | Price + paid-pilot commercial terms | No price, no paying customer, by definition |
| 14 | FR-13 (E-01/C-5) | Lead the 10 + 5 discovery interviews | Every commercial claim stays a labelled guess until these happen |
| 15 | FR-12 (E-03/C-6) | First target ERP | Building the wrong adapter first wastes the largest engineering effort |
| 16 | FR-16 (FD-P0-2/D-10) | Session security: SSR vs revocation vs accept 1 h | A stolen token stays usable up to 1 h with no kill switch |
| 17 | FR-15 (FD-P0-1) | "Rejection is final" semantics | Ships on the next merge either way; the stricter alternative strands open exceptions |
| 18 | FR-08 (D-03c) | Pilot financial-policy bundle (5 decisions) | Multi-tax, approval levels, disputed/voided, reopening, retry, limits |
| 19 | FR-09 (OPEN-1 future) | Future approved-invoice correction / supersession workflow | Option A is decided; the future workflow still needs design + reauthorization |
| 20 | FR-30 (P7/N-06/O-1) | Idempotency-key policy: retention + UI retry | Keys are kept indefinitely with no expiry rule; a UI retry today mints a fresh key |
| 21 | FR-31 (P7/C-07) | Ratify the ERP retry policy | Retry semantics verified in code; the policy itself is unratified — and the "3 attempts" wording is unscoped (§12) |
| 22 | FR-19 (D-15/G-4) | Hosted session-expiry check | Sessions may never effectively expire on hosted |
| 23 | FR-18 (D-09) | Password-reset + MFA scope | A pilot user who forgets a password has no self-service recovery |
| 24 | FR-17 (FD-P0-3) | Nonce-CSP spike vs keep interim CSP | Interim CSP keeps `'unsafe-inline'`; no nonce protection |
| 25 | FR-27 | Real-data onboarding criteria + real-invoice validation protocol | The checklist that gates the first real invoice |
| 26 | FR-14 (D-06) | INV-2026-207 disposition | Untidy, not dangerous — but every open-exception audit must explain it |
| 27 | FR-32 (P6/F-1) | Vendor-consistency leg in matching (PO vendor vs invoice vendor) | A wrong-PO clear currently needs no vendor agreement at all |
| 28 | FR-33 (P6/F-2) | Consume the repaired-PO signal in match evidence | A repaired-PO clear is indistinguishable from a verbatim-PO clear |
| 29 | FR-20 (D-12/C-8) | GitHub 2FA by 2026-12-08 | Cheapest control on the account that can merge, deploy, and read config |
| 30 | FR-21 (D-14/C-7) | Notification settings (Netlify / Render / Supabase) | A failed deploy or down database can go unnoticed |
| 31 | FR-22 (D-11/C-9) | Monitoring-schedule remedy | "Monitored" stays overstated while slots keep missing |
| 32 | FR-26 (E-05) | Hosted OCR deployment option | A scanned invoice uploaded to the pilot extracts nothing today |
| 33 | FR-24 | Coverage-gate policy (staged) + S-01 + S-09 | Stops coverage decaying unnoticed; closes two doc/security loose ends |
| 34 | FR-35 (P5) | Hosted smoke-check acknowledgment (bogus-login probe) | The only non-purely-read operation in release smoke; needs a recorded acknowledgment |
| 35 | FR-36 | Discount support: discount line type vs negative-amount line | A discounted invoice fails the total check today with `TOTAL_MISMATCH` |
| 36 | FR-37 | Rotated/skewed documents: reject vs deskew pre-pass | Both OCR engines fail closed on skewed pages; no deskew exists |
| 37 | FR-23 (D-13/C-10) | Old Render service `ap-invoice-api` fate | Stale failed service invites a misdirected redeploy |
| 38 | FR-28 | Security-disclosure contact route (approve before publishing) | The draft process cannot be published without it |
| 39 | FR-29 (C-14) | Explainer checkpoint: fix the doc or build the review step | The architecture doc and the product disagree about explanations |
| 40 | FR-40 (G-B2 / N-13) | Authorize the corrective migration — prepare-locally APPROVED 2026-11-23 20:28; the apply-hosted half was FR-41 (row 1) — GIVEN + executed 2026-11-24; G-B2 closed, N-13 closed | Record row: the exposure is tracked here, the open ask lives in FR-41 so the hotfix is never bundled into FR-02/FR-39/FR-05 |
**Decided items (§3) are not in this order — they are closed and
are not re-asked.**

---

## §1A — Decision batches (Wave 4 FINALDOCS, 2026-11-24) — execution order

**This section orders the same decisions (§1, §2) — 39 open + FR-41 closed
(given + executed 2026-11-24) — into three
batches. It adds no decision, closes none, and approves nothing. Each
item carries ONE recommended option (taken from its §2 entry), its
cost/consequences, and its exact authorization wording. A
recommendation is not an approval: nothing here authorizes a merge, a
deploy, a payment, a hosted action, or customer contact. Each approval
is a separate one-line reply naming its exact commit, file, or scope.
Answer the batches in order — Batch B assumes Batch A is decided (not
necessarily approved), Batch C assumes nothing except that it is never
a precondition for Batch A.**

### Batch A — Before the security fix / general release (dominates immediate release preparation)

**Only Batch A dominates immediate release preparation.** Answer these
first, in this order. FR-41 closed the live oracle (GIVEN + executed
2026-11-24); FR-39's Path H scope is decided with it — its both-migrations
scope remains open; FR-34 is the hard pre-merge precondition; FR-02/FR-03 are the
two release approvals.

| # | ID | Recommended option | Cost / consequences | Exact authorization wording |
|---|---|---|---|---|
| A-1 | FR-41 — apply the prepared FR-40 hotfix hosted (standalone) | **(a) Authorize the standalone hotfix application — GIVEN 2026-11-24 ~06:29 PKT, EXECUTED ~06:32–06:36 PKT** — apply `20261123120002` hosted via the FR-39 channel, in the exact verified form (sha256 `f92eceea…`, no edits), then proacl re-check + `/health` check. G-B2 closed; N-13 closed (see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`). | $0. Smallest hosted change that closes a live unauthenticated id/email oracle; independently verifiable (proacl read-back) and reversible (one-statement re-grant). If declined (c), the oracle stays live indefinitely; if deferred to the release (b), it stays live for as long as the release is held. | `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` |
| A-2 | FR-40 — corrective migration for the live oracle (record row) | **(a) — already approved for the prepare half** (2026-11-23 20:28). No new reply needed for preparation. The apply-hosted half WAS FR-41 (A-1 above) — GIVEN + executed 2026-11-24; G-B2 closed, N-13 closed. | $0. The fix is built, tested (10/10, 511/3/0 on `4d21cad`), and independently deployable. Treating this entry as approval to apply would be wrong — the apply authorization lives in FR-41. | `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` (see FR-41) |
| A-3 | FR-39 — hosted migration channel | **(a) SQL Editor** — authorize applying `20261123120000` + `20261123120001` hosted, in order, with proacl re-check. (For the Path H scope: authorize applying ONLY `20261123120002` hosted, via (a) SQL Editor, with proacl re-check — **Path H scope GIVEN 2026-11-24 ~06:29 PKT + EXECUTED ~06:32–06:36 PKT**; both-migrations scope GIVEN 2026-11-24 17:58 PKT + EXECUTED 18:45 PKT (ledger 7 → 9 rows, `/health` `20261123120002…`) — CLOSED for the release migrations. What remains open is only the channel choice for FUTURE migrations (decision-package item 3.1).) | $0. Only channel that works as written today; manual paste + hand-recorded tracker rows (a typo in the tracker row breaks `/health`'s schema_version read). Option (b) (fix apply mode first) is real engineering with its own verification and should not hold the release hostage. Without a channel, the release migrations could not have reached hosted; they are now applied, and the channel choice governs only future migrations. | `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check` (Path H scope: `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check`) |
| A-4 | FR-34 — Netlify lock re-verification (founder-side, pre-merge) | **(a) Verify now, immediately before the FR-02 merges** — dashboard → site `payablefix` → Deploys: the published deploy `6b01eda00da4112d6b93b5c8` must show "Auto Publishing Locked" + "Publishing is locked to this deploy"; record badge state + time. (b) is the stop condition, not an option to waive. | $0; a few minutes in the dashboard. Skipping it risks an unapproved publish of the release build — the one failure mode the whole release procedure is built to prevent. **PASSED 2026-11-24 17:50 PKT + post-publish re-verified — CLOSED** (founder's own dashboard check + agent read-only check agreed: deploy MATCH, lock YES, credits 192.6/300; lock STILL on after publish). Standing rule: re-verify fresh immediately before every future merge. | `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8` |
| A-5 | FR-02 — approve the code release (`949a5ba`) | **(a) Approve merge + deploy of `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`** (post-hotfix integrated tree `72223e07…`; mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED). Splitting merge from deploy only delays the fixes reaching production. **— GIVEN + EXECUTED 2026-11-24, CLOSED (release merge `b421d0d`).** | $0 money; 15 Netlify credits for the publish (balance NOT freshly verified — re-read first; last 192.8/300 on 2026-11-22). Does NOT cover applying the migrations hosted (FR-39) and does NOT lift the hold (FR-05). | `FR-02: approve merge + deploy of 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac (post-hotfix integrated tree 72223e07…, mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED)` |
| A-6 | FR-03 — approve the docs release (this branch) | **(a) Approve merge of `work/finalunblock-finaldocs`** at its tip SHA (PR #8 and the session-expiry tests are separate later approvals — do not bundle them). **— GIVEN + EXECUTED 2026-11-24, CLOSED (docs merge `c0ef157`).** | $0; 0 Netlify credits (merge message carries `[skip netlify]`). Makes the repo the source of truth; unblocks every later review. A reply naming any other branch or SHA authorizes nothing. | `FR-03: approve merge of work/finalunblock-finaldocs @ <tip-SHA>` (tip SHA per the coordinator's final release report; verify with `git rev-parse work/finalunblock-finaldocs` before replying) |

### Batch B — Before real customer data

**Answer after Batch A is decided. Nothing here is a precondition for
the Batch A releases (the demo stays synthetic-only), but ALL of it
gates the first real invoice. FR-13 (interviews) can start before
Batch A completes — interviews use no real customer data and the
product is honestly described as a synthetic-data pilot.**

| # | ID | Recommended option | Cost / consequences | Exact authorization wording |
|---|---|---|---|---|
| B-1 | FR-01 — hosted backup + restore drill | **(a) Authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed.** The single biggest step to a real customer; without it real-data readiness is effectively 0. | $0 for the backup itself. The drill target is FR-04 ($25/mo Pro, or the manual/local alternative with its honest limits). | `FR-01: authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed` |
| B-2 | FR-04 — Supabase Pro $25/mo, or alternative scratch target | **(a) Approve Pro $25/mo if the pilot is to take real data at all.** (b) (manual/local only) is honest and workable only while the pilot stays synthetic. NOTE: Pro does NOT include PITR — PITR is a $100/mo add-on; Pro + 7-day PITR ≈ $125–130/mo. | $25/mo if (a) ($125–130/mo with PITR); $0 otherwise. The $0 rule forbids any paid tier until the first paying customer — this is a founder spend decision, not an engineering default. | `FR-04: approve Pro $25/mo` |
| B-3 | FR-05 — lift the hosted financial-action hold | **(b) Keep in force for now** — until the FR-27 onboarding checklist is met and verified. Answering (a) early would be the one decision that cannot be undone by a revert. | $0. The final permission rung; nothing real happens until it is lifted. | `FR-05: hold stays in force` |
| B-4 | FR-16 — session security (SSR HttpOnly vs revocation vs accept 1 h) | **(b) SSR HttpOnly cookies as the scoped follow-up** — closes the larger class (JS-readable tokens); revisit revocation after. | $0 now; L effort if approved. A stolen token stays usable up to 1 h with no kill switch until then. | `FR-16: (b) SSR HttpOnly cookies` |
| B-5 | FR-19 — hosted session-expiry check | **(a) Run the check when the pilot is next in front of you** — a 10-minute check with the step-by-step script the team will prepare; (b) is the fallback if your browser is not available. | $0; your time (or an authorized session). Sessions may never effectively expire on hosted until verified. | `FR-19: (a) I will run the hosted session-expiry check` |
| B-6 | FR-38 — admin-role scope | **(a) Intended as-is, or (c) defer until the first admin** — the scope is coherent for a two-person pilot (the founder is the admin); narrowing before any admin exists is speculative. Do not pick (b) without naming the powers to remove. §11 recommends (C) interim: defer new Admin memberships until decided. | $0 for the decision; (b) is a scoped engineering change + full-suite re-run. No Admin membership exists hosted yet, and none may be created until answered. | `FR-38: (a) admin scope intended as-is` (or `(c) defer until first admin`) |
| B-7 | FR-10 — pilot terms: DPA / privacy / retention / deletion + counsel | **Engage counsel (or a qualified adviser) for a review and rewrite; approve the drafts only as the review basis, never as agreed terms;** leave the 7-year figure and the audit-vs-deletion tension to counsel. | $0 for the drafts. Counsel fees, if any, are a founder decision with a quoted fee — nothing is committed here. No company can legally hand over real invoices without these. | `FR-10: engage counsel to review the four drafts; 7-year figure and audit-vs-deletion tension left to counsel` |
| B-8 | FR-27 — real-data onboarding criteria + real-invoice validation protocol | **(a) Approve the ladder as stated; first spot-check set 20 invoices** (labelled by the customer's approver, no invoice text leaving the system). | $0. The checklist that gates the first real invoice. | `FR-27: (a) approve the ladder as stated; first spot-check set 20 invoices` |
| B-9 | FR-13 — lead the 10 + 5 discovery interviews | **(a) Start, in order:** recruit per the criteria, run the guide, score each prospect, record verbatim quotes and numbers in the notes template and the evidence tracker. Can start before Batch A completes. | $0 money; your time. Every commercial claim stays a labelled guess until these happen. 0 interviews to date; tracker EMPTY. | `FR-13: starting interviews, first batch of [10 / 3]` |

### Batch C — Commercial / future

**Answer when the business needs them. None of these blocks Batch A or
Batch B. "Defer" is a legitimate recommendation where the entry says
so — choosing without a real customer invoice would invent a
representation no customer uses.**

| # | ID | Recommended option | Cost / consequences | Exact authorization wording |
|---|---|---|---|---|
| C-1 | FR-11 — price + paid-pilot commercial terms | **Paid pilot at a founder-set fixed fee, then per-organisation flat fee on conversion;** no per-exception pricing; setup fee only if itemised. | $0 to decide. The pilot fee is revenue, not spend — set by you after discovery, never invented on a call. No price exists today. | `FR-11: paid pilot fee [amount], [4/6-8/12] weeks, converts to flat per-organisation fee; fees non-refundable unless the agreement says otherwise` |
| C-2 | FR-12 — first target ERP | **No recommendation until FR-13 returns evidence. Do not choose here.** | $0 for the choice. Sandbox access and adapter effort (L–XL) follow the choice and need their own scoping. Building the wrong adapter first wastes the largest engineering effort. | `FR-12: first ERP is [system], because [interview evidence]` |
| C-3 | FR-06 — currency & FX policy | **Accept the proposals for the first pilot: PKR only; no conversion; multi-tax goes to manual review.** Revisit only with a real customer invoice in hand. | $0 for the policy. Conversion, if ever chosen, is engineering effort (rate-source recording, rounding, re-match tests). Decides INV-2026-207 and whether USD-supplier customers can ever use the product. | `FR-06: PKR only for first pilot; no conversion; manual review for multi-tax; pilot limits: [amounts]` |
| C-4 | FR-07 — credit-note & debit-note workflow | **(a) Separate approval chain, credit note linked to the original invoice; debit notes deferred** until a customer asks. | $0 for the decision; implementation is engineering effort after the decision (guard exemption + tests + UI). Zero/negative totals have no path at all today. | `FR-07: (a) separate approval chain for credit notes, linked to original invoice; debit notes deferred` |
| C-5 | FR-09 — approved-invoice correction / supersession workflow | **(c) Defer design until a real wrong-after-approval case exists; (a) is the operating rule meanwhile.** Do not build a bypass around Option A by another name. | $0 for the decision; (b) is a design + implementation effort with fresh authorization and its own test battery. | `FR-09: (c) defer until a real case` |
| C-6 | FR-31 — ratify the ERP posting retry policy | **(a) Ratify retry policy as verified** — manual retry only, same-key transient retry, permanent never re-called, no automatic retry. Matches the implemented, tested behaviour. | $0. (b) would need design (holding the invoice row lock + a pooled connection through backoff sleeps). | `FR-31: (a) ratify retry policy as verified — manual retry only, same-key transient retry, permanent never re-called, no automatic retry` |
| C-7 | FR-26 — hosted OCR deployment option | **(a) Text-layer-only hosted for the first pilot** (stated honestly in the sales package) — the pilot's invoices can be required to be text PDFs; revisit (b)/(c)/(d)/(e) when a prospect's scans demand it. | $0 for (a)/(b); (c)/(d) paid — not authorized here. A scanned invoice uploaded to the pilot extracts nothing today. | `FR-26: (a) text-layer-only hosted for the first pilot` |
| C-8 | FR-08 — pilot financial-policy bundle (5 decisions) | **Accept all four proposals for the first pilot;** revisit the second approval level before the second customer. | $0 for the decisions; implementation is engineering effort after the decision. | `FR-08: accept all four proposals (single level; add minimal disputed/voided; decisions final; manual retry only)` |
| C-9 | FR-15 — "rejection is final" semantics | **(a) Approve implemented behaviour.** Preserves the audit trail (the later decision is recorded, only the invoice-level outcome is held) and leaves no exception permanently undecidable. | $0. Already implemented and tested (22 adversarial tests). | `FR-15: (a) approve implemented behaviour` |
| C-10 | FR-17 — nonce-CSP spike vs keep interim CSP | **(a) As a spike (Report-Only first, so it cannot break the pilot),** sequenced after FR-16 if both are approved. | $0 now; spike effort if approved. Interim CSP keeps `'unsafe-inline'`; no nonce protection. | `FR-17: (a) approve the nonce-CSP spike (Report-Only first)` |
| C-11 | FR-18 — password-reset + MFA scope | **Supabase-native reset link for all users; MFA required for approvers and admins, optional for clerks** — approvers touch money, so they carry the stronger control. | $0 now; M effort if approved. A pilot user who forgets a password has no self-service recovery today. | `FR-18: reset yes (Supabase-native); MFA required for approvers/admins, optional for clerks` |
| C-12 | FR-20 — GitHub 2FA by 2026-12-08 | **(a) Enable before the deadline.** SMS is the weakest option — avoid it if an authenticator app is available. | $0. Cheapest control on the account that can merge, deploy, and read config. | `FR-20: 2FA enabled [date], authenticator app, recovery codes stored offline` |
| C-13 | FR-21 — notification settings (Netlify / Render / Supabase) | **Enable all three to the same email you use for GitHub,** so failure mail does not scatter across inboxes; the Supabase pause warning is the most valuable. | $0. A failed deploy or down database can go unnoticed today. | `FR-21: Netlify on [date], Render on [date], Supabase on [date] — all to [email]` |
| C-14 | FR-22 — monitoring-schedule remedy | **(b) First (immediate, your step, no code)** — if the pattern continues, (a); record the 1-week log either way. Do not "catch up" by firing the workflow repeatedly (burns minutes). | $0 (~240 GitHub Actions minutes/month, well under the 2,000-minute free allowance). "Monitored" stays overstated while slots keep missing. | `FR-22: (b) toggle applied [date]; 1-week log running` |
| C-15 | FR-23 — fate of the old failed Render service `ap-invoice-api` | **(a) Delete after the two checks.** | $0. A stale failed service invites a misdirected redeploy. | `FR-23: delete ap-invoice-api after checks 1+2 confirmed` |
| C-16 | FR-24 — coverage-gate policy (staged) + S-01 + S-09 | **(a) Approve Stages 1–3 as stated** (Stage 3 is the only part that needs you — Stages 1–2 proceed as reporting); **(b) move the literal to `.env`** (cheap, removes the only tracked password literal); (c) validate + document initdb. | $0. Stops coverage decaying unnoticed; closes two doc/security loose ends. S-01 password-literal location still owed as a founder decision. | `FR-24: (a) approve stages 1-3 as stated; (b) move literal to .env; (c) validate + document initdb` |
| C-17 | FR-28 — security-disclosure contact route | **(c) Do not publish a disclosure process yet** — the product has no public security contact surface yet, and a published route is a commitment to respond. Revisit at pilot time. | $0. | `FR-28: (c) do not publish a disclosure process yet` |
| C-18 | FR-29 — explainer checkpoint | **(a) Correct the doc.** A review step is a product change for a documentation disagreement; build it only if a customer asks for explanation review as a feature. | $0. | `FR-29: (a) correct the architecture doc` |
| C-19 | FR-30 — idempotency-key policy | **Option 1 now;** revisit Option 2 when a specific customer + provider is selected, with the window set from that provider's documented key lifetime. | $0 for the decision; Option 1 is no migration, no code beyond the UI action; Option 2 is a migration + RLS + tests. Keys are kept indefinitely with no expiry rule today. | `FR-30: approve Option 1 — keys stay in erp_postings, no new table; add UI Retry-posting action reusing the stored key; retention window decided at first real provider` |
| C-20 | FR-32 — vendor-consistency leg in matching | **(a) As a scoped follow-up with an eval re-run** — the cheapest structural narrowing of the wrong-PO conjunction — sequenced after the FR-02 release, not inside it. | $0 for the decision; (a) is a scoped engineering change + eval re-run. A wrong-PO clear currently needs no vendor agreement at all. | `FR-32: (a) add vendor-consistency leg to matching, with eval re-run` |
| C-21 | FR-33 — consume the repaired-PO signal in match evidence | **(a) As a small follow-up** — a display + evidence change, not a matching change; makes the repaired path auditable at a glance. | $0 for the decision; (a) is a small engineering change. | `FR-33: (a) surface a po_number_repaired flag in match evidence` |
| C-22 | FR-35 — hosted smoke-check acknowledgment (bogus-login probe) | **(a) KEEP the check in hosted smoke,** with the disclosed side-effect note and a recorded acknowledgment. The drift signal is worth two log lines. | $0. The probe writes no audit event, no session, no database row. Never probe with a pilot user's real email or password. | `FR-35: (a) keep the bogus-login check in hosted smoke; side effect acknowledged (two log lines only, no audit event)` |
| C-23 | FR-36 — discount support | **(c) Defer** — choosing (a) or (b) without a real invoice to model would invent a representation no customer uses. | $0 for the decision; (a)/(b) are engineering effort after the decision. Discounted invoices keep failing safe with `TOTAL_MISMATCH`. | `FR-36: (c) defer discount support until a real customer invoice shows how discounts are printed` |
| C-24 | FR-37 — rotated / skewed documents | **(c) Defer** — the failure mode is safe, hosted OCR is off anyway (FR-26), and a pre-pass is real image-processing work with its own eval burden; build it when a prospect's scans demand it. | $0 for the decision; (b) is a scoped engineering change + eval re-run. | `FR-37: (c) defer deskew pre-pass until a prospect's scans demand it` |
| C-25 | FR-14 — disposition of INV-2026-207 | **(a) or (d) — decide it under the FR-06 policy once set;** do not close a real invoice as won't-fix without a policy to cite. | $0. Untidy, not dangerous — but every open-exception audit must explain it. | `FR-14: (d) defer to FR-06` |

**Batch counts: A = 6 entries (FR-41 CLOSED — given + executed
2026-11-24; FR-02 + FR-03 now CLOSED — given + executed 2026-11-24;
FR-34 now CLOSED — PASSED 2026-11-24 + post-publish re-verified;
2 still open: FR-40 record row, FR-39 residual future-channel choice)
· B = 9 entries (FR-01, FR-04, FR-05, FR-16, FR-19, FR-38,
FR-10, FR-27, FR-13) · C = 25 entries (all remaining) · total 36
open decisions (FR-01–FR-41, FR-02, FR-03, FR-25, FR-34 + FR-41 closed;
FR-39 open in residual form only).** FR-40 appears in
Batch A as a record row because its prepare half is approved and
its apply half lives in FR-41; counting it separately would
double-count the decision. The §1 priority order (§1 table) is
unchanged as the impact ranking; this §1A is the execution
ordering for Wave 4.

---

## §2 — Open decisions

### FR-01 — Authorize the first hosted backup and restore drill (D-02 / G-3)

- **Update (Preflight, Wave 4, 2026-11-23):** still open and still the
  #1 priority. §14 re-ran the local drills on the final tree
  (`work/preflight-backup` @ `49d27d2`): local backup + restore PASS;
  hosted gate OPEN (no hosted backup exists, no hosted restore ever
  performed). The drill target question (FR-04) is unchanged — Pro
  $25/mo does NOT include PITR ($100/mo add-on; Pro + 7-day PITR
  ≈ $125–130/mo). RPO 24h / RTO 48h remain planning targets, never
  claimed as met. This decision does NOT cover the hosted migration
  channel — that is the separate FR-39. Until FR-01 passes,
  effective real-data readiness stays 0 whatever the scorecard says.
- **What you must decide:** (a) Authorize the first backup of the
  real hosted database (Supabase project `ap-invoice-pilot`) plus
  its Storage bucket and Auth identities, executed by the
  documented procedure — yes or no. (b) Confirm or replace the
  provisional targets: RPO 24 h (no more than 24 h of data lost)
  and RTO 48 h (recovered within 48 h). (c) Authorize the restore
  drill target (see FR-04 — there is no free Supabase slot today).
  (d) Confirm the backup retention: 7 daily + 4 weekly copies,
  proposed in `docs/recovery/RECOVERY_SPEC.md` §3.
- **Why it matters:** the product has never been backed up. If the
  hosted database were lost today, everything since seeding would
  be gone with no way back. The scorecard says this plainly:
  until this gate is met, real-customer readiness for real
  financial data is effectively **0**, whatever the 76% says. No
  company can hand over real invoices to a system with no
  recovery path. The local synthetic restore drill PASSED
  (2026-11-22, P1, exit 0, scratch DB dropped, audit chain
  intact) — but a local drill proves the backup file, not the
  hosted restore path.
- **Options:** (a) Authorize backup + drill on a scratch target
  with RPO 24 h / RTO 48 h and 7+4 retention. (b) Authorize the
  backup only, drill later. (c) Set tighter targets (e.g. RPO
  12 h / RTO 24 h — needs a more frequent schedule). (d) Set
  looser targets. (e) Decline — the pilot stays synthetic-only.
- **Recommended:** (a). The preparation is complete
  (`RECOVERY_SPEC.md`, `RESTORE_VERIFICATION.md` with 20 checks,
  `scripts/restore-drill.sh`, `scripts/backup-scheduled.sh`);
  the only missing piece is your authorization.
- **Tradeoffs:** authorizing touches the live system (a read of
  the hosted database and a scratch restore) — that is why it
  needs you, not why it should wait. Declining costs nothing
  today and blocks everything real tomorrow.
- **Cost:** $0 for the backup itself. The drill target is FR-04
  ($25/mo Pro, or the manual/local alternative with its honest
  limitation recorded). **PITR is not in that $25** — see FR-04's
  correction: PITR is a separate $100/mo add-on; Pro + 7-day
  PITR ≈ $125–130/mo.
- **Product impact:** none on the running product — backup is
  read-only; the drill runs only against the scratch target,
  never the live pilot project. After a passed drill, the
  recovery gate is met and real-data onboarding (FR-27) can
  proceed.
- **Recovery acceptance criteria (what "done" means):** the drill
  passes only if all of these hold on the scratch target: (1)
  DB dump + Storage copy + Auth export from the same window,
  paired by timestamp; (2) schema version matches the repo;
  (3) every stored file's SHA-256 matches its recorded
  `file_sha256`; (4) Auth identities restored with the same user
  IDs; (5) FORCE RLS on and app-role grants correct; (6) the
  audit hash chain verifies end to end; (7) smoke test as the
  pilot users shows only their own tenant's data, and pilot work
  done after seeding is present (if it is not, the restore
  recreated the seed, not the pilot's work — say so plainly);
  (8) measured restore time recorded, replacing the provisional
  RTO with a measured time; (9) the scratch target is destroyed
  afterwards and the result recorded (date, backup size, restore
  time, verification outcome). A restore that skips verification
  proves nothing.
- **Engineering follow-up:** install the daily 02:00 backup
  schedule (`scripts/backup-scheduled.sh` + cron, ~30 min once);
  run the first backup; run the hosted drill per §5 ordering of
  the spec; record the result in `PLAN.md`; re-check the
  deletion procedure against backups once they exist (a deletion
  must reach backup copies or age out within retention).
- **Exact next step:** reply with the RPO/RTO you accept (or
  "confirm 24 h / 48 h"), the retention you accept (or "confirm
  7 daily + 4 weekly"), and "authorize first backup + drill".
- **Reply with:** `FR-01: authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed` (or your own figures).

### FR-02 — Approve the code release: merge + deploy the canonical tree `work/posthotfix-candidate` @ `949a5ba` (D-07a / M-5) — final battery GREEN on the exact tree, rollback PROVEN

- **Update (Production pilot release, 2026-11-24): APPROVED + EXECUTED — CLOSED.** Founder's final release authorization 2026-11-24 17:58 PKT; merged as `b421d0d` (`final: merge post-hotfix candidate work/posthotfix-candidate @ 949a5ba…`); production pilot release accepted COMPLETE on main @ `f6487d4`. The "STATUS: NOT APPROVED" lines below are the pre-release record (2026-11-23 ~14:33 PKT) and are superseded by this entry; do not re-open. Evidence: `FINAL_DECISION_PACKAGE.md` header + `FINAL_EXECUTION_LEDGER.md`.

- **Update (Final Release Unblocking, 2026-11-24, `work/finalunblock-finaldocs`):** FR-02 now names `work/posthotfix-candidate` @ `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac` (tree `72223e07…`), superseding `60e6e4e`. Mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED. The merge SHA is knowable only after the merge; FR-02 is conditional on all 7 CI jobs passing on the resulting merge SHA. The body below still describes `8dcb9a9`/`60e6e4e` contents; read this head as current.

- **Update (Preflight, Wave 4, 2026-11-23):** this decision now names
  the canonical tree @ **`60e6e4e`** (full
  `60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`, tree `d5db9edd…`),
  which supersedes `ae0e757` (tree `a61139be…`), `df333b8`,
  `d17a9c7`, and `53c7d3b` as release candidates. Do **not** approve
  `ae0e757` — it is superseded: its monitoring allowlist named the
  superseded post-deploy value (defect G-01) and it lacks the Gate B
  corrective migration's registration fixes. **Verification on the
  exact tree:** Gate G full battery on `4eab8b7` (logs
  `~/workspace/preflight-final-logs/gate-g/`): API **500 passed / 2
  skipped / 0 failed** (48:23), web vitest **145/145**, tsc / ESLint
  clean, production build 11/11 pages, E2E **57/57 run 2** (27.0m;
  run 1 interrupted by a runtime restart), ruff / mypy / secret scan
  / pip-audit clean, Docker gate green (buildah, fail-closed PASS,
  healthy start PASS), backup + restore drills PASSED on the
  9-migration tree with step 7 ALL PASS and the audit chain intact
  (137 events). Gate G2 confirmation battery on `60e6e4e` itself
  (logs `~/workspace/preflight-final-logs/gate-g2/`): API **501/2/0**
  (37:14), web 145/145, **E2E 57/57 FIRST run** (25.5m), ruff format
  + mypy 0/42 + secret scan + pip-audit clean, Docker PASS,
  monitoring live ACCEPT/ACCEPT/REJECT, drills PASS — **ZERO
  failures**. npm audit BLOCKED in both batteries (egress proxy 403
  — not a PASS). **Rollback PROVEN (Git)** for `60e6e4e` (Gate D
  delta: 118 commits, 15 first-parent reverts, zero conflicts,
  tree restored to pre-release `78316c03…`; hosted redeploys NOT
  executed — preserved deploy IDs in §3 D-06). **MIGRATION NOTE
  (changed):** this release adds **TWO** migrations,
  `20261123120000_decider_membership_lookup.sql` (P6-01, sha256
  `3964d3cf…`) and `20261123120001_membership_lookup_revoke_anon.sql`
  (Gate B G-B1 fix, sha256 `7c865b01…`). Approving this entry does
  **NOT** authorize applying them hosted — that is the separate
  FR-39 (D-9 channel choice). The new backend REQUIRES both
  migrations first: without them every ERP post 500s. Both are
  additive; rolling the deploys back does not require removing them
  (inert without the new code; no down-migration exists; the DROP is
  documented, never executed hosted). **STATUS: NOT APPROVED** —
  founder 2026-11-23 ~14:33 PKT, release HOLD. The body below still
  describes `ae0e757`'s contents; read the head + numbers above as
  the current ones.
- **Update (Final 21%, Phases 15–16, 2026-11-23):** this decision
  now names the FINAL integrated tree @ **`ae0e757`** (full
  `ae0e7578feff51ba3de1221680e831e5313e48db`, tree `a61139be…`),
  which supersedes `df333b8` (tree `df565822…`), Candidate A
  `d17a9c7` (tree `76ff91b1…`), and the earlier combined tree
  `53c7d3b` (tree `c18a1ff6…`). Do **not** approve `df333b8`,
  `d17a9c7`, or `53c7d3b` — all three are superseded as release
  candidates. **Phase 14 re-confirmation is DONE:** the full
  battery ran fresh on this exact tree (logs
  `~/workspace/21pct-final-logs/final/`): API **479 passed / 2
  skipped / 0 failed** (21m09s), web vitest **145/145**, tsc /
  ESLint clean, production build 11/11 pages, E2E **57/57 in a
  single clean rerun** (28.9m, exit 0 — the first full run was
  55/57 on two navigation timeouts, both passing in isolation
  and in the rerun; the rerun is the settled verdict), ruff /
  mypy / secret scan / pip-audit clean, Docker gate green
  (buildah image `ba94c2beb9f7`, fail-closed PASS, healthy start
  PASS, `/health` returns the P6 migration filename), backup +
  restore drills PASSED on the 8-migration tree with step 7 ALL
  PASS and the audit chain intact (66 + 0). Coverage re-measured
  on this tree: API 90%, web 83.87% stmts app-only.
  **SCOPE NOTE (resolved):** the Phase 6 (P6-01 admin-post fix +
  migration `20261123120000`, `work/21pct-p6-security` @
  `bb61f56`), Phase 7 (`work/21pct-p7-erp` @ `4b1d819`), and
  Phase 10 code (`work/21pct-p10-code` @ `ffa7da4`) fixes ARE in
  this tree — merged in order P6 → P7 → P10 on top of
  `df333b8`, plus the P9 step-7 drill-script port (see
  `FINAL_RELEASE_APPROVAL_PACKAGE.md` §26 for the port
  disclosure). Approving `ae0e757` ships all of them.
  **MIGRATION NOTE:** this release adds ONE migration,
  `20261123120000_decider_membership_lookup.sql` (SECURITY
  DEFINER `membership_for_user`, EXECUTE granted to
  `ap_invoice_app` only). Approving this entry authorizes
  applying that migration to the hosted project as part of the
  release (see the release package §9/§16 — the application
  channel is an open operator step: `scripts/db-migrate.sh` is
  local-only). The migration is additive; rolling the deploys
  back does not require removing it (it is inert without the new
  code, and no down-migration exists). The body below still
  describes `8dcb9a9`'s contents; read the head + numbers above
  as the current ones.

- **What you must decide:** approve merging the staged release
  sequence (docs branch `work/preflight-final-docs` first under
  FR-03, then the code sequence ending at the canonical tree — full
  sequence in `docs/project/RELEASE_PROCEDURE_21PCT.md` §1 as
  re-pointed by `FINAL_RELEASE_APPROVAL_PACKAGE.md` §15, ending at
  tree `d5db9edd…`), and deploying it (Render redeploy first, then
  Netlify publish), as one decision naming the exact final commit
  `60e6e4e`. Do **not** approve `ae0e757`, `d17a9c7`, `53c7d3b`, or
  `df333b8` — all superseded.
- **Why it matters:** production ran pre-fix code
  (`804e36f`) before this release; it now runs the release tree
  (merged as `b421d0d`, 2026-11-24 — see the closure update at the
  top of this entry). The candidate contains four verified security
  fixes: a rejected invoice could be resurrected to approved
  (D-1); a posting could go through over a rejection (D-2);
  tokens without expiry were accepted (D-3); correcting an
  approved invoice crashed with a 500 (D-4, now a controlled
  409). Plus failed-posting recording and retry, five frontend
  fixes, the new OCR evaluation, and the demo walkthrough.
  OPEN-1 is decided (Option A, §3) and the full battery is green
  on this exact head: API **479 passed / 2 skipped / 0 failed**,
  web 145/145, E2E **57/57** (single clean rerun, 28.9m), Docker gate
  green, ruff/mypy/scans clean. One migration is added
  (`20261123120000_decider_membership_lookup.sql`, see the
  MIGRATION NOTE above) — it is additive, with no down-migration.
- **Options:** (a) Approve merge + deploy naming `ae0e757`.
  (b) Approve merge only, deploy later (a separate decision).
  (c) Decline / defer — the fixes stay on the branch.
- **Recommended:** (a). The battery is green on the exact head;
  splitting merge from deploy only delays the fixes reaching
  production.
- **Tradeoffs:** deploying costs 15 Netlify credits (balance
  last verified 192.8/300 on 2026-11-22 00:42 PKT → ~177.8
  after one publish; **NOT freshly verified — re-read the balance
  first**). A merge that changes the tree (conflict resolution,
  rebase) voids this battery — it would need re-verification on
  the new head. (Wave 4: the same warning stood on `ae0e757`; it
  stands unchanged on `60e6e4e`.)
- **Cost:** $0 money; 15 Netlify credits for the publish.
- **Product impact:** the hosted pilot runs the fixed code. The
  hosted financial-action hold stays in force until FR-05 is
  separately answered — this approval does not lift it.
- **Engineering follow-up:** merge commit (NO `[skip netlify]`
  — a code release); post-merge CI on the exact new `main` head
  + tree-equality check (merged tree == candidate tree); Render
  redeploy, verify `/health` + read-only smoke; Netlify publish;
  hosted smoke checks, read-only, with SELECT-only count
  verification before and after. **Preconditions:** the FR-34
  Netlify lock re-verification must pass before any merge, and
  the FR-35 smoke acknowledgment is recorded at smoke time —
  both are separate entries, not folded into this approval.
- **Exact next step:** reply naming `60e6e4e` and "merge + deploy".
- **Reply with:** `FR-02: approve merge + deploy of 60e6e4e (Gate G + G2 verified, rollback proven)`.

### FR-03 — Approve the documentation release: merge `work/finalunblock-finaldocs` (D-07b / M-5)

- **Update (Production pilot release, 2026-11-24): APPROVED + EXECUTED — CLOSED.** Founder's final release authorization 2026-11-24 17:58 PKT; merged as `c0ef157` (`final: merge docs work/finalunblock-finaldocs @ 65c6a50… (docs-only) [skip netlify]`); production pilot release accepted COMPLETE on main @ `f6487d4`. The "STATUS: NOT APPROVED" lines below are the pre-release record (2026-11-23 ~14:33 PKT) and are superseded by this entry; do not re-open. Evidence: `FINAL_DECISION_PACKAGE.md` header + `FINAL_EXECUTION_LEDGER.md`.

- **Update (Final Release Unblocking, 2026-11-24, `work/finalunblock-finaldocs`):** this decision now names this branch, **`work/finalunblock-finaldocs`**, which supersedes `work/posthotfix-finaldocs` @ `e682fad` and `work/fr40-finaldocs` as the docs candidate. **Exact tip SHA + tree: recorded in the coordinator's final release report** (a doc inside a commit cannot name that commit's own future SHA — verify with `git rev-parse work/finalunblock-finaldocs` before replying). **STATUS: NOT APPROVED** — release HOLD.

- **Update (Wave 4 FINALDOCS, 2026-11-24):** this decision now names
  this branch, **`work/fr40-finaldocs`** (from `work/fr40-runbook` @
  `d30157b`), which supersedes `work/preflight-final-docs` @ `134c619`
  as the docs candidate. This branch carries the Wave 4 final set:
  the 16 artifacts updated in place (FR-40 package + audit + test
  report, GO/NO-GO with two verdicts, two-package approval package,
  canonical runbook with the triple-SHA Path H statement, migration
  inventory, test verification §11 battery, CI gate, rollback
  rehearsal, 94-gap register, this register with §1A decision
  batches, first-paying-customer plan, milestone scorecard,
  execution ledger, handoff), plus the operator checklist and the
  draft final report. **Exact tip SHA + tree: recorded in
  `NEXT_SESSION_HANDOFF.md` §1 and the Wave 4 coordinator delivery
  at push time** (a doc inside a commit cannot name that commit's
  own future SHA — the handoff/push log is the authority for the tip
  SHA, per the preflight precedent). **STATUS: NOT APPROVED** —
  founder 2026-11-23 ~14:33 PKT, release HOLD. The body below still
  describes `9b80d9f`/`0b51182`'s contents; read the head above as
  the current one.
- **Update (Preflight, Wave 4, 2026-11-23):** this decision now names
  this branch, **`work/preflight-final-docs`** (from
  `work/24pct-final-deliverables` @ `0e3322a`, tree `e7062b3f…`),
  which supersedes `9b80d9f` (tree `88fb973a…`) and `0b51182` as the
  docs candidate. Do **not** approve `9b80d9f` — it is superseded:
  it carries the stale Final 21% package (naming `ae0e757`), the
  stale gap register (89 gaps, pre-§15), the stale scorecard
  (printed weights wrong), and the stale monitoring/canonical docs
  (post-deploy value `20261123120000`, superseded by G-01). This
  branch carries the 16-artifact final set: the §15 94-gap register,
  the corrected scorecard, this register (39 open decisions incl.
  FR-39/FR-40), the corrected monitoring + canonical + approval
  artifacts, the GO/NO-GO, the staged-merge + tree-equality records,
  the handoff, and the draft final report. **Exact head SHA + tree:
  recorded in `NEXT_SESSION_HANDOFF.md` §1 at push time** (this
  entry was written before the final push; the handoff is the
  authority for the tip SHA). **STATUS: NOT APPROVED** — founder
  2026-11-23 ~14:33 PKT, release HOLD. The body below still
  describes `9b80d9f`/`0b51182`'s contents; read the head above as
  the current one.
- **Update (Final 24%, 2026-11-22):** this decision now names Candidate B @ **`9b80d9f`** (tree `88fb973a…`), which supersedes `0b51182` (tree `4461c942`). Since `0b51182` it gained the precondition patch (C-1/C-2/C-4), the GAP/FOUNDER/CUSTOMER/DOCS/CI merges, and the CI gate + release sequence — 82 files, +19,871/−260, docs-only except 2 draft workflow files. The two further items in (c) below are DONE and are no longer separate approvals: PR #8's branch was merged into Candidate A (97a1983) and the session-expiry tests were merged into Candidate A (4f14287); the PRs themselves remain open drafts. Do **not** approve `0b51182` — it is superseded. The body below still describes `0b51182`'s contents; read the head above as the current one.

- **What you must decide:** (a) Approve merging branch
  `rc/27pct-docs-candidate`, exact head `0b51182` (full
  `0b5118291ebf779f14893921503268ae52e0d211`, tree `4461c942`),
  docs only — 65 files, +12,385/−249, no code, no config, no
  migrations (docs-only guard PASS). (b) Decide the docs vehicle:
  this candidate vs PR #6 `docs/overhaul` — they rewrite the same
  six core docs and will conflict; do not leave both live.
  (c) Decide the two further doc-branch merges bundled here or
  separately: PR #8 (OCR branch, C-01 — merge + re-verify, known
  `ocr.py` conflict, mechanical keep-both; acceptance RW recall
  ≥ 0.95, FAA 0.0 on the merged tree) and
  `chore/session-expiry-test` (C-04 — the 5 session-expiry
  regression tests, merge commit not squash, into the next
  justified release).
- **Why it matters:** the repo becomes the source of truth instead
  of scattered draft branches (commercial kit, compliance drafts,
  operations runbooks, core docs reconciled to RC-3). Every
  future review, operator, and first-customer check stops working
  from outdated docs. The battery is green and identical to
  `main`'s baseline (API 314/3/0, vitest 129/129, E2E 39/39,
  tsc/eslint/build clean, Docker PASS) because no code changed.
- **Options:** (a) Approve the merge naming `0b51182`, this
  candidate as the vehicle, PR #6 superseded. (b) Approve the
  merge but keep PR #6 as the vehicle instead (then this
  candidate is superseded). (c) Approve the docs merge and defer
  PR #8 / session-expiry tests to later releases. (d) Decline.
- **Recommended:** (a), with PR #8 and the session-expiry tests
  as separate later approvals (one decision at a time, per the
  standing rule — do not bundle them into this approval).
- **Tradeoffs:** merging docs costs nothing and deploys nothing;
  not merging means every future release re-derives decisions
  already made. The vehicle choice is either/or — approving both
  creates a conflict to resolve by hand.
- **Cost:** $0; 0 Netlify credits (merge message carries
  `[skip netlify]`).
- **Product impact:** none on the running product. Operators and
  reviewers work from current docs.
- **Engineering follow-up:** merge commit with `[skip netlify]`;
  post-merge CI on the exact new `main` head + tree-equality
  check; close or supersede the affected draft PRs (#3, #6, #7,
  #9, #10, #11, #14) per the vehicle decision.
- **Exact next step:** reply naming `work/fr40-finaldocs` (tip SHA per `NEXT_SESSION_HANDOFF.md` §1 + coordinator delivery).
- **Reply with:** `FR-03: approve merge of work/fr40-finaldocs @ <tip-SHA>` (tip SHA per handoff/delivery; a reply naming any other branch or SHA authorizes nothing).

### FR-04 — Supabase Pro $25/month, or an alternative scratch target (D-16 / E-06)

- **What you must decide:** approve $25/month Supabase Pro, or
  direct the alternative: manual `pg_dump` backup + local-Postgres
  scratch restore — with its honest limitation recorded (a local
  restore proves the dump, not the hosted restore path).
- **Why it matters:** your org already holds 2 projects
  (CaseThread + this pilot) against the 2-project free allowance.
  There is no free slot for a scratch restore target, and
  Supabase Free has no automatic backups and no point-in-time
  recovery. Without Pro (or another slot), the FR-01 restore
  drill has nowhere to run and automatic backups do not exist.
  Pro also gives automatic backups (daily, 7-day retention).
- **CORRECTION (Final 21%, Phase 9, verified against Supabase's
  own docs):** point-in-time recovery (PITR) is a **separate
  $100/mo/project add-on** (7-day window; $200/14-day,
  $400/28-day) and is **NOT included in Pro $25/mo**. Pro
  includes daily backups (7-day retention) only. Pro + 7-day
  PITR ≈ **$125–130/mo**. Any earlier wording that implied PITR
  comes with Pro was wrong — do not decide this entry on that
  basis. If the drill target needs PITR, that is a second,
  separate spend decision.
- **Update (Preflight, Wave 4, 2026-11-23):** unchanged decision;
  the PITR correction in this entry (Pro $25/mo does NOT include
  PITR; PITR is a $100/mo add-on; Pro + 7-day PITR ≈ $125–130/mo)
  was re-verified by §14 and stands. This entry is the spend
  decision for the FR-01 drill target only — it does NOT authorize
  the hosted migration channel (FR-39) or any deploy (FR-02).
- **Options:** (a) Approve Pro $25/mo (scratch project + automatic
  backups). (b) Manual backup + local scratch only (no hosted
  drill; limitation recorded). (c) Free a slot by pausing or
  deleting another project (not recommended — named here so the
  option is visible, not hidden). (d) Defer — FR-01 stays blocked.
- **Recommended:** (a) if the pilot is to take real data at all;
  (b) is honest and workable only while the pilot stays
  synthetic. The $0 rule forbids any paid tier until the first
  paying customer unless you explicitly approve — this entry is
  that approval ask, nothing is spent by deciding.
- **Tradeoffs:** $25/mo recurring for a pre-revenue product vs a
  restore drill that cannot run on hosted at all. Pausing
  CaseThread to free a slot trades one product's availability
  for another's drill.
- **Cost:** $25/month if (a); $0 otherwise.
- **Product impact:** (a) unlocks FR-01 and automatic backups.
  (b) leaves the hosted restore path unproven — the recovery
  gate stays unmet and real-data readiness stays 0.
- **Engineering follow-up:** if (a), create the scratch project,
  run the FR-01 drill on it, destroy it afterwards; record the
  Pro approval, project, and drill result in `PLAN.md`.
- **Exact next step:** reply "(a) approve Pro $25/mo" or
  "(b) manual + local only".
- **Reply with:** `FR-04: approve Pro $25/mo` (or `FR-04: manual backup + local scratch only`).

### FR-05 — Lift the hosted financial-action hold (D-01 / G-5)

- **What you must decide:** lift the hosted financial-action hold
  — an explicit statement from you, after verification — or keep
  it in force. This is a separate decision from FR-02: approving
  a merge/deploy does not lift the hold.
- **Update (Preflight, Wave 4, 2026-11-23):** **hold stays in
  force.** FR-02/FR-03 were NOT approved (founder 2026-11-23
  ~14:33 PKT). The Gate G + G2 batteries and the proven rollback
  do not lift it — only your explicit statement does, after the
  FR-27 checklist is met and verified.
- **Why it matters:** the hold is the final permission rung. G-1
  (security release) passed 2026-11-19, but the hold is still in
  force. No percentage, no green battery, and no merge lifts it.
  Until it is lifted, no real financial action happens on hosted,
  whatever else is approved.
- **Options:** (a) Lift the hold (only after FR-01, FR-19, FR-06,
  FR-07, FR-10, FR-11 are met and verified — see FR-27).
  (b) Keep in force.
- **Recommended:** (b) for now — keep in force until the FR-27
  onboarding checklist is met and verified. Answering (a) early
  would be the one decision that cannot be undone by a revert.
- **Tradeoffs:** lifting enables the pilot to do real work; it
  also removes the last blanket protection. There is no partial
  lift defined — do not invent one here; if you want a scoped
  lift (e.g. one tenant, synthetic only), say so and it becomes
  a new specified decision.
- **Cost:** $0.
- **Product impact:** while in force, hosted stays synthetic-only
  with mock ERP. After lifting, real-data onboarding (FR-27)
  becomes possible.
- **Engineering follow-up:** record the lift (or the continued
  hold) in `PLAN.md` with the date; re-run the hosted smoke
  checks after any lift.
- **Exact next step:** reply "keep in force" — or, when the FR-27
  checklist is met, "lift the hold".
- **Reply with:** `FR-05: hold stays in force` (or, later, `FR-05: lift the hold`).

### FR-06 — Currency and foreign-exchange policy (D-03a / C-1)

- **What you must decide:** (a) Which currencies, if any, may ever
  be approved, and by whom (per-currency approver list, from you
  — not an engineering default). (b) Conversion: (i) no conversion
  ever — non-PKR invoices are rejected or paid outside the system;
  (ii) convert at the State Bank rate on the invoice date,
  recorded with rate + source in the audit event; (iii) convert
  at the payment-date rate. (c) Pilot approval limits per approver
  (the PKR 500,000 seed value is demo data, not policy — set real
  ones). (d) Multi-tax invoices (e.g. GST + WHT on one invoice):
  manual review with a `TAX_MISMATCH` explanation, or model
  multi-tax before the pilot?
- **Why it matters:** today any invoice not in PKR cannot be
  approved — by anyone, including you as admin. The same fail-closed
  rule is correct and safe, but it means INV-2026-207
  (USD 342,694.42, open since 2026-11-15) can never be decided,
  and a paying customer with USD suppliers could not use the
  product at all. No exchange rate is invented anywhere in the
  code — the choice is your finance policy, not a code default.
- **Options:** per (a)–(d) above. The options paper
  (`FINANCIAL_POLICY_OPTIONS.md` §21) proposes: no currency
  approved in the first pilot (fail-closed stands); no conversion
  for the first pilot; manual review for multi-tax.
- **Recommended:** accept the proposals for the first pilot:
  PKR only; no conversion; multi-tax goes to manual review.
  Revisit only with a real customer invoice in hand.
- **Tradeoffs:** PKR-only keeps the product safe and narrow — and
  keeps INV-2026-207 undecidable (see FR-14) and USD-supplier
  customers out. Any conversion option changes the payable amount,
  so it needs a rate source, a timestamp rule, rounding rules,
  and re-match tests after a rate change.
- **Cost:** $0 for the policy. Conversion, if ever chosen, is
  engineering effort (rate-source recording, rounding, re-match
  tests) — not priced here.
- **Product impact:** the fail-closed guards stay until you rule
  otherwise. If you approve a currency, decision-guard tests
  mirroring the 20 F1 tests must be written for the new path.
- **Engineering follow-up:** write the policy into the product
  docs and, if any currency is approved, implement the
  per-currency approver list + guard tests; record the pilot
  approval limits per approver in tenant settings (never present
  seed values as policy in the UI).
- **Exact next step:** reply with the currencies (or "PKR only for
  the first pilot"), the conversion choice, the pilot limits, and
  the multi-tax choice.
- **Reply with:** `FR-06: PKR only for first pilot; no conversion; manual review for multi-tax; pilot limits: [amounts]`.

### FR-07 — Credit-note and debit-note workflow (D-03b / FD-P0-4 / C-2)

- **Update (Final 21%, 2026-11-23):** the *matching* half of this
  decision is now verified as already implemented by design — the
  matcher matches credit notes on absolute values for per-line
  price/quantity checks and recomputes totals with signed
  arithmetic, so a consistent credit note still needs its
  arithmetic to balance (`domain/matching.py:12-14`), and an
  invoice is auto-clearable only with zero findings. What is
  still open — and is this decision — is the *approval* half:
  zero/negative totals are still refused at decision time
  (`services/exceptions.py:230`) and at posting time
  (`services/erp_posting.py:120`), for every role including admin.
  Approving the matcher behaviour needs no founder action; do not
  re-ask it. Answer only the workflow below.

- **What you must decide:** specify the workflow for zero/negative
  totals (credit notes, adjustments, zero-value documents) and
  for debit notes: (a) a credit note is its own document type with
  a separate approval chain (approver + admin), linked to the
  original invoice id in evidence; (b) net it against the original
  invoice and approve the net; or (c) keep blocking and handle
  credit notes outside the system. Debit notes: mirror the
  credit-note workflow (sign reversed), or defer.
- **Why it matters:** today a credit note (negative total) cannot
  be approved at all — the fail-closed guard blocks it for every
  role including admin. That is safe but leaves the clerk with no
  path. The legitimate hosted credit note CN-2026-001
  (PKR −201,231.30) has no approval path if one is ever needed.
  A customer who issues credit notes cannot use the product.
- **Options:** (a), (b), (c) above; debit notes mirror or defer.
  The options paper proposes (a), with SoD still applying and
  the audit showing the linkage.
- **Recommended:** (a) separate approval chain, credit note linked
  to the original invoice; debit notes deferred until a customer
  asks (same shape, sign reversed — revisit with the credit-note
  workflow to mirror).
- **Tradeoffs:** (a) needs a scoped exemption to the
  negative-total guard for the credit-note type only, plus
  decision-guard tests mirroring the F1 tests. (b) is simpler to
  explain but hides the credit note as a separate document.
  (c) costs nothing and keeps the gap.
- **Cost:** $0 for the decision; implementation is engineering
  effort after the decision (guard exemption + tests + UI).
- **Product impact:** until decided, zero/negative totals stay
  fail-closed for all roles. After (a), credit notes become
  approvable through their own chain; nothing else changes.
- **Engineering follow-up:** implement the chosen workflow
  (states, approvers, linkage, posting rule), with SoD and audit
  linkage, plus decision-guard tests for the new path.
- **Exact next step:** reply "(a)", "(b)", or "(c)", and "debit
  notes mirror" or "debit notes deferred".
- **Reply with:** `FR-07: (a) separate approval chain for credit notes, linked to original invoice; debit notes deferred`.

### FR-08 — Pilot financial-policy bundle: multi-tax, approval levels, disputed/voided, reopening, retry, limits (D-03c)

- **What you must decide:** five sub-decisions from the options
  paper (decisions 2–7; decision 1 is FR-07, decision 8 is
  FR-06): (1) Multi-tax invoices — manual review or modelled
  before the pilot? (folded into FR-06(d); answer it there or
  here, once). (2) Approval levels — single level for the pilot,
  or a second level above a threshold (e.g. > PKR 500,000 needs
  approver + admin)? (3) Disputed/voided states — add minimal
  `disputed`/`voided` states (voided releases reserved
  quantities, disputed blocks posting, both audited), or
  rejection-reason only? (4) Exception reopening — keep decisions
  final, or admin-only reopen with a mandatory reason and a new
  audit event referencing the original decision? (5) ERP posting
  retry — manual retry only, or automatic repost? (6) Pilot
  approval limits per approver (also FR-06(c) — answer once).
- **Why it matters:** each is a business rule the code either
  enforces or leaves open. A supplier dispute after approval
  currently has no representation, and a voided invoice still
  counts its quantities as reserved until rejected. Reopening
  rewrites an audited decision and weakens the audit trail.
  Automatic reposting risks double-posting into the customer's
  ERP. These are small individually; together they are the
  pilot's financial rulebook.
- **Update (Final 21%, 2026-11-23):** sub-decision (5) ERP posting
  retry now has verified semantics (Phase 7): transient failures
  retry with the same idempotency key, permanent failures are never
  re-called by the adapter, there is no automatic in-request retry,
  and a failed post leaves the invoice `approved` with a durable
  `failed` row (`docs/erp/PHASE7_ERP_VERIFICATION.md` §1 items 5–6).
  The *ratification* of that policy is the separate decision FR-31
  — answer it there, not here. The proposal below (manual retry
  only) is unchanged by the verification.
- **Options & proposals:** single level; add minimal
  disputed/voided states; keep decisions final; manual retry
  only. (Options paper proposals.)
- **Recommended:** accept all four proposals for the first pilot;
  revisit the second approval level before the second customer.
- **Tradeoffs:** keeping decisions final is the strongest audit
  position — a wrong decision is corrected by a new
  exception/credit note, not by editing history. Minimal states
  add a small state machine (quantity release on void, posting
  blocked while disputed) that needs tests.
- **Cost:** $0 for the decisions; implementation is engineering
  effort after the decision.
- **Product impact:** none until implemented; the current
  behaviour (single level, final decisions, manual retry) stays.
- **Engineering follow-up:** implement the approved states/rules
  with tests (quantity release on void, posting blocked while
  disputed, re-match behaviour; second-level state machine + SoD
  across levels if ever chosen).
- **Exact next step:** reply with one line per sub-decision, or
  "accept all four proposals".
- **Reply with:** `FR-08: accept all four proposals (single level; add minimal disputed/voided; decisions final; manual retry only)`.

### FR-09 — Future approved-invoice correction / supersession workflow: design + reauthorization (OPEN-1 future)

- **What you must decide:** whether a future workflow for
  correcting an approved invoice should be designed at all — and
  if so, its rules. (This is NOT a re-ask of OPEN-1: Option A is
  decided, §3. This is the future workflow OPEN-1 left open.)
- **Why it matters:** under Option A, an approved invoice is
  terminal for direct corrections (409 `INVOICE_TERMINAL`, state
  unchanged). If a figure is genuinely wrong after approval,
  there is currently no legitimate path to fix it — only a
  separate "un-approve" process that does not exist yet. A future
  workflow must explicitly cancel the old approval, keep the
  audit history, and require a fresh approval (recorded in
  ADR-0008). Posted-invoice corrections are a separate workflow
  again.
- **Options:** (a) Do not design one — approved stays terminal,
  corrections go through a new invoice / credit note (FR-07).
  (b) Design a supersession workflow: cancel approval (audited)
  → correct → re-match → fresh approval, with the old approval
  preserved in history. (c) Design it later, when a real case
  demands it.
- **Recommended:** (c) — defer design until a real wrong-after-
  approval case exists; (a) is the operating rule meanwhile.
  Do not build a bypass around Option A by another name.
- **Tradeoffs:** (b) is the most user-friendly and the most
  audit-sensitive: every step must preserve history and no path
  may silently mutate an approved invoice. (a)/(c) leave a real
  operational gap for a genuinely wrong approved figure.
- **Cost:** $0 for the decision; (b) is a design + implementation
  effort with fresh authorization and its own test battery.
- **Product impact:** none now. If (b) is ever approved, it ships
  as its own scoped change with re-verification — it does not
  reopen Option A.
- **Engineering follow-up:** only after your approval: design doc
  (cancel-approval semantics, audit preservation, re-approval
  gate, posted-invoice exclusion) + tests + ADR update.
- **Exact next step:** reply "(a)", "(b) design it", or
  "(c) defer until a real case".
- **Reply with:** `FR-09: (c) defer until a real case`.

### FR-10 — Pilot terms: DPA, privacy, retention, deletion — and whether counsel reviews them (D-05 / C-4)

- **What you must decide:** (a) Approve the four draft documents
  as the basis for pilot terms — DPA starter, privacy policy
  draft, retention proposal, deletion procedure proposal — after
  professional (legal) review, or direct changes. (b) Whether to
  engage professional counsel for the review (and who). (c) The
  retention proposal's 7-year audit placeholder — accept, change,
  or leave to counsel. (d) The audit-permanence vs deletion-rights
  tension: (i) keep audit events with actor identities
  pseudonymised; (ii) keep the events but delete the link to the
  person; (iii) treat audit retention as overriding deletion for
  the retention period, and say so in the contract. (e) The
  subprocessor DPA position: obtain DPAs from Netlify / Render /
  Supabase before real data, or have the customer explicitly
  accept the position on advice. (f) Incident-notification timing,
  content, and contact route for real data.
- **Why it matters:** without a DPA and a retention/deletion rule,
  no company can legally hand over real invoices — the pilot
  cannot start regardless of software readiness. All four
  documents are drafts, clearly marked, with no legal review.
  None should be shown to a customer as agreed terms until
  reviewed. Honest positions today: no DPA is in place with any
  subprocessor; no transfer assessment has been performed
  (Render: Oregon; Supabase: ap-southeast-1; Netlify: global CDN);
  no SOC 2 / ISO 27001 / pen test exists and none may be
  warranted. The audit log is append-only by trigger — a deletion
  request that reaches audit events cannot be honoured by editing
  the chain without destroying the evidence.
- **Options:** approve the drafts as the review basis (counsel
  rewrites) or reject/re-scope them; counsel or no counsel;
  retention figure per (c); tension option (i)/(ii)/(iii);
  subprocessor DPAs obtained or explicitly accepted; notification
  terms set per pilot agreement.
- **Recommended:** engage counsel (or a qualified adviser) for a
  review and rewrite; approve the drafts only as the review
  basis, never as agreed terms; leave the 7-year figure and the
  tension option to counsel's advice; require subprocessor DPAs
  (or explicit customer acceptance on advice) before real data.
- **Tradeoffs:** counsel costs time and possibly money (no fee is
  quoted anywhere — ask counsel, do not assume $0). Skipping
  review is faster and leaves the pilot legally exposed. The
  7-year placeholder is not a legal conclusion.
- **Cost:** $0 for the drafts. Counsel fees, if any, are a founder
  decision with a quoted fee — nothing is committed here.
- **Product impact:** none on code. The approved terms become the
  pilot agreement's data terms; the deletion procedure cannot
  promise a deletion the retention decision forbids.
- **Engineering follow-up:** record the approval (naming document
  + version + date) in `PLAN.md`; update the drafts to
  "APPROVED <date>" once approved; implement the approved
  deletion procedure's steps (founder-authorized deletions only,
  audit events preserved unless separately authorized).
- **Exact next step:** reply "engage counsel to review the four
  drafts" (or name your reviewer), plus your view on the 7-year
  figure and the tension option — or "leave both to counsel".
- **Reply with:** `FR-10: engage counsel to review the four drafts; 7-year figure and audit-vs-deletion tension left to counsel`.

### FR-11 — Price and paid-pilot commercial terms (D-04 / C-3)

- **What you must decide:** (a) The price: a paid-pilot fee (fixed
  fee, fixed term) and the recurring model it converts to.
  (b) The pilot's commercial terms: duration (4 weeks short /
  6–8 weeks standard, recommended / 12 weeks extended), what is
  included, success measures and acceptance thresholds (M-1–M-6),
  exit criteria, and the refund position (fees already paid are
  not refunded unless the pilot agreement says so — agreed
  before the pilot, not at the exit). (c) Whether a setup fee is
  charged (only if onboarding work is real and itemised — never
  a hidden fee).
- **Why it matters:** there is no price. By definition, there is
  no paying customer without one, and the ROI template cannot
  produce a number until a price exists. The team compared five
  pricing hypotheses and six models (flat per-organisation,
  per-invoice, per-exception, tiered, paid pilot, setup fee) —
  but naming a number is your call, ideally informed by the
  interviews in FR-13. Do not offer a free pilot to overcome an
  objection: pricing is your decision, and a free pilot removes
  the only honest signal of willingness to pay.
- **Options:** models — (i) paid pilot (fixed fee, fixed term),
  recommended for the first customer; conversion to (ii)
  per-organisation flat fee, recommended after the pilot, with
  tiers only once pilot data shows real volumes. Not recommended:
  per-exception pricing (the product earns more when the customer
  has more problems — structurally misaligned); per-invoice
  pricing before metering and counting are proven and agreed.
- **Recommended:** paid pilot at a founder-set fixed fee, then
  per-organisation flat fee on conversion; no per-exception
  pricing; setup fee only if itemised.
- **Tradeoffs:** a flat fee is predictable for the buyer and
  simple to sell, but a very small customer overpays relative to
  volume and a very large one underpays. Per-invoice scales with
  usage but charges for clean matches (no work saved) and invites
  counting disputes. Tiered needs volume data that does not exist
  yet. Discovery phases 1–4 (cost of the problem, what they pay
  today, budget, value anchors) come before naming the pilot fee.
- **Cost:** $0 to decide. The pilot fee itself is revenue, not
  spend — set by you after discovery, never invented on a call.
- **Product impact:** none on code. The price unblocks the pilot
  converting to paid, and the ROI template.
- **Engineering follow-up:** none, except: record the price and
  pilot terms per pilot in the pilot agreement; never publish a
  price list, rate card, or "starting at" figure from the
  analysis documents (their numbers are labelled hypothetical
  illustrations, never prices).
- **Exact next step:** after FR-13 discovery (or before, if you
  prefer), reply with the pilot fee, the duration, the recurring
  model, and the refund position.
- **Reply with:** `FR-11: paid pilot fee [amount], [4/6-8/12] weeks, converts to flat per-organisation fee; fees non-refundable unless the agreement says otherwise`.

### FR-12 — First target ERP (E-03 / C-6)

- **What you must decide:** which accounting/ERP system to
  connect to first — SAP, Oracle, Odoo, QuickBooks, Xero,
  Dynamics, or another — chosen from interview evidence (FR-13),
  never guessed.
- **Why it matters:** each system works differently, and building
  any real adapter first risks building the wrong one — the
  largest wasted engineering effort in the program. Posting stays
  mock-only (approvals produce a mock `draft_id`, not a real ERP
  draft) until a real adapter exists behind the existing
  interface, with sandbox contract tests and a reconciliation
  procedure.
- **Options:** any of the named systems (or another the interviews
  surface). The choice must cite the evidence behind it.
- **Recommended:** no recommendation until FR-13 returns evidence.
  Do not choose here.
- **Tradeoffs:** the most common system among prospects is the
  best first adapter; the easiest sandbox is the fastest to prove.
  Those two may not be the same system — say which criterion
  wins if they differ.
- **Cost:** $0 for the choice. Sandbox access and adapter effort
  (L–XL) follow the choice and need their own scoping.
- **Product impact:** none until built. The mock adapter stays
  until the real one is scoped, built, and contract-tested
  (replay, mismatch, timeout, reconcile).
- **Update (Final 21%, 2026-11-23):** adapter selection now has a
  concrete criterion from Phase 7: the chosen provider's adapter
  must implement `get_draft_status` against the provider, and the
  service must call it before re-sending an unknown outcome
  (`docs/erp/PHASE7_ERP_VERIFICATION.md` §2.3; `ADAPTER_CONTRACT.md`
  §5, checklist §4). For the mock this is deliberately left unwired
  (the mock's store IS the draft record) — a real adapter must not
  assume the service already reconciles. The choice itself is still
  evidence-led and still open; this only adds a selection test.
- **Engineering follow-up:** after your choice: provider sandbox
  access; adapter behind the existing interface; sandbox contract
  tests; reconciliation procedure; no automatic reposting.
- **Exact next step:** reply with the system and the interview
  evidence behind it — after FR-13.
- **Reply with:** `FR-12: first ERP is [system], because [interview evidence]`.

### FR-13 — Lead the customer discovery interviews: 10 + 5 (E-01 / C-5)

- **What you must decide:** conduct the interviews yourself (you
  lead these personally; the team does not contact customers) —
  10 discovery interviews plus 5 follow-ups — and record the
  findings. This entry asks for your time and your network, not a
  yes/no on a document.
- **Why it matters:** zero interviews have happened; the evidence
  tracker is empty. Until they happen, every commercial claim
  stays a labelled guess: the price (FR-11 — what will they
  actually pay?), the first ERP (FR-12), and whether the
  product's weak spots even matter to buyers. Everything is
  prepared: interview guide, recruitment criteria (recruit R-1–R-7,
  do-not-recruit X-1–X-5), qualification scorecard (10 dimensions,
  0–3, out of 30; qualified is 24–30 with no disqualifier),
  workflow questionnaire, notes template, and the empty evidence
  tracker that stays empty until a real conversation happens.
- **Options:** (a) Run the 10 + 5 as prepared. (b) Run a smaller
  first batch (e.g. 3) and review. (c) Defer — commercial claims
  stay hypotheses.
- **Recommended:** (a), in order: recruit per the criteria, run
  the guide, score each prospect, record verbatim quotes and
  numbers in the notes template and the evidence tracker.
- **Tradeoffs:** your time is the cost; there is no substitute —
  nobody else can have these conversations for you. A smaller
  batch is faster but may not separate the hypotheses (five
  pricing hypotheses PH-1–PH-5 are tested in discovery).
- **Cost:** $0 money; your time.
- **Product impact:** none on code. The findings decide FR-11 and
  FR-12 and scope the pilot (FR-27).
- **Engineering follow-up:** none — the team records what you
  bring back (prospect IDs only, no invented evidence) and
  updates the scorecard's customer-validation area from it.
- **Exact next step:** reply with your first batch (names stay
  with you — the tracker records prospect IDs only) or "start
  with 3".
- **Reply with:** `FR-13: starting interviews, first batch of [10 / 3]`.

### FR-14 — Disposition of INV-2026-207 (D-06)

- **What you must decide:** the final disposition of the one live
  open exception: invoice INV-2026-207, USD 342,694.42,
  `CURRENCY_MISMATCH`, open since 2026-11-15. It cannot be
  approved under current rules, and the hosted financial-action
  hold covers it meanwhile.
- **Why it matters:** an undecided exception sits open on the
  hosted pilot indefinitely; every future audit of "open
  exceptions" must explain it; if a customer ever sees the pilot
  data, it looks like neglected work. It is untidy, not dangerous.
- **Options:** (a) Resolve it once the currency rules (FR-06)
  are set. (b) Close it as "will not fix" with a recorded reason.
  (c) Leave it open permanently as a standing test of the safety
  rules. (d) Defer explicitly to FR-06.
- **Recommended:** (a) or (d) — decide it under the FR-06 policy
  once set; do not close a real invoice as won't-fix without a
  policy to cite.
- **Tradeoffs:** (b) is cleanest for the audit trail but forecloses
  a real invoice. (c) is honest but permanent clutter. (a)/(d)
  keep it open until the policy exists.
- **Cost:** $0.
- **Product impact:** none — no live action on the invoice under
  any option. **Do not re-ask the live probe:** the live test on
  this invoice was declined 2026-11-19 (G-2 resolved, §3) and is
  not being re-asked; disposition is the only open question.
- **Engineering follow-up:** none, except recording the decision
  and reason in `PLAN.md` (and, for (b), the won't-fix reason on
  the record).
- **Exact next step:** reply "(a)", "(b)", "(c)", or
  "(d) defer to FR-06".
- **Reply with:** `FR-14: (d) defer to FR-06` (or your choice).

### FR-15 — "Rejection is final" semantics (FD-P0-1)

- **What you must decide:** approve the implemented behaviour, or
  the stricter alternative. Implemented (in `8dcb9a9` via P0's
  D-1/D-2 fixes): rejecting any exception flips the invoice to
  `rejected` and holds it there — a later approval of a remaining
  open exception is still recorded (audit-complete) but does not
  flip the invoice back to `approved`; posting re-verification
  refuses (403 `EXCEPTION_REJECTED`) when any exception is
  rejected. Stricter alternative: 409 on any decision for a
  terminal invoice's open exceptions.
- **Why it matters:** on the pre-fix code, a single approver could
  undo another approver's rejection — the invoice became payable
  again with no new approval of the rejected item and no marker.
  The implemented fix makes the refusal stick. The stricter
  alternative strands those open exceptions in the queue forever.
  Whichever you choose ships on the next merge; the decision must
  be recorded in the release package.
- **Options:** (a) Approve the implemented behaviour. (b) The
  stricter 409 alternative.
- **Recommended:** (a). It preserves the audit trail (the later
  decision is recorded, only the invoice-level outcome is held)
  and leaves no exception permanently undecidable.
- **Tradeoffs:** (a) leaves remaining exceptions decidable after
  a rejection — a reviewer must understand that the invoice
  outcome is held, not the decisions. (b) is simpler to explain
  ("terminal means terminal") at the cost of stranded queue items.
- **Cost:** $0. (a) is already implemented and tested (22
  adversarial tests; full API 336/3/0 on the P0 branch,
  346/3/0 on `8dcb9a9`). (b) would need a small change + re-test.
- **Product impact:** (a) is the behaviour in the candidate
  awaiting FR-02. (b) would change it before any merge.
- **Engineering follow-up:** record the decision in the release
  package; if (b), implement the 409 + re-run the affected tests.
- **Exact next step:** reply "(a) approve implemented behaviour"
  or "(b) stricter 409".
- **Reply with:** `FR-15: (a) approve implemented behaviour`.

### FR-16 — Session security architecture: SSR HttpOnly cookies vs revocation list vs accept the 1-hour window (FD-P0-2 / D-10 / K-1 / K-2)

- **What you must decide:** the architectural fix for the
  session-token exposure class — (a) a server-side JWT revocation
  list (sign-out instantly revokes issued tokens); (b) Supabase
  SSR with HttpOnly cookies (tokens never readable by JS); or
  (c) accept the risk with the 1-hour window documented.
- **Why it matters:** two known gaps, both documented not hidden.
  K-1: auth tokens are JS-readable cookies (`ap_token`,
  `SameSite=Lax`, session, not HttpOnly; the Supabase token holds
  the refresh token) — XSS can steal a live session. K-2: no
  token revocation — logout revokes the Supabase refresh token,
  but an already-issued access JWT (1 h Supabase hosted; 8 h
  stub, dev-only) still verifies until it expires; the API keeps
  no revocation list. A stolen token is usable for up to an hour
  with no kill switch. The interim F2 hardening (headers +
  Secure flag) mitigates but does not close the class.
- **Update (Preflight, Wave 4, 2026-11-23):** unchanged decision.
  §11 re-verified the residuals on the final tree (217 focused
  tests): `ap_token` still not HttpOnly, still no access-token
  revocation list, bounded by the 1 h token lifetime + per-request
  membership re-check. The stub JWT expiry is now **1 h**
  (`config.py:118`) — the old 8 h figure in `API.md` was stale and
  is corrected in Wave 4. Do not confuse this entry with FR-38:
  the §11 interim rule (defer new Admin memberships until FR-38
  is decided) is an admin-scope deferral, not a session-architecture
  decision.
- **Options:** (a) revocation list — storage, per-request lookup
  cost, cleanup. (b) SSR migration — middleware, cookie handling,
  E2E re-verification; also closes K-1. (c) Accept the 1 h window,
  documented. (a) and (b) can both be done, but that is two
  scoped changes, not one decision.
- **Recommended:** (b) SSR HttpOnly cookies as the scoped
  follow-up — it closes the larger class (JS-readable tokens)
  and the revocation gap becomes less urgent; revisit (a) after.
  If effort must be sequenced, (b) first.
- **Tradeoffs:** both (a) and (b) are L effort, design + E2E pass
  each. (c) costs nothing and leaves the exposure in place for
  the pilot — a customer security review will ask about it, and
  the honest answer is in `SECURITY_QUESTIONNAIRE_RESPONSES.md`.
- **Cost:** $0 now; L effort if approved.
- **Product impact:** none until implemented. After (b), sessions
  move to HttpOnly cookies; after (a), sign-out kills issued
  tokens immediately.
- **Engineering follow-up:** if approved, a scoped design + tests
  (revocation test: sign out → old token 401s; SSR test: no token
  in `document.cookie`, sign-out clears the HttpOnly cookie) +
  E2E re-verification. No broad auth rewrite without this
  decision.
- **Exact next step:** reply "(a)", "(b)", "(c)", or "(b) first,
  (a) later".
- **Reply with:** `FR-16: (b) SSR HttpOnly cookies`.

### FR-17 — Nonce-based CSP spike vs keep the interim CSP (FD-P0-3)

- **What you must decide:** approve the nonce-CSP spike (a scoped
  follow-up: middleware + `headers()` + Report-Only rollout +
  production-build E2E) or keep the interim CSP.
- **Why it matters:** the live production CSP (verified by curl
  2026-11-22 on Netlify deploy `6b01eda00da4112d6b93b5c8`) has no
  `unsafe-eval`, but keeps `script-src 'self' 'unsafe-inline'`
  (Next.js needs it for its own inline scripts without a nonce
  setup) and `connect-src` still lists `http://localhost:8000`
  (O-3 — a dev origin in a production policy). The interim policy
  pins `object-src`, `base-uri`, `frame-ancestors`, and exact
  `connect-src` origins, but does not stop XSS by itself. The
  nonce path is assessed feasible (per-request nonce in
  `middleware.ts`, `x-nonce` header, `script-src 'nonce-…' 'strict-dynamic'`,
  Report-Only first) — NOT implemented.
- **Options:** (a) Approve the spike. (b) Keep the interim CSP.
- **Recommended:** (a) as a spike (Report-Only first, so it cannot
  break the pilot), sequenced after FR-16 if both are approved —
  the two changes touch the same session/header surface.
- **Tradeoffs:** the spike costs a middleware + root-layout change
  and a production-build verification pass; reading the nonce with
  `headers()` opts every matched route out of static rendering
  (all pages dynamic). Keeping the interim CSP costs nothing and
  keeps `'unsafe-inline'`.
- **Cost:** $0 now; spike effort if approved.
- **Product impact:** none until implemented; Report-Only mode
  changes no enforcement.
- **Engineering follow-up:** if approved, a spike branch +
  production-build verification (`next build` + `next start` +
  full E2E); drop the `localhost:8000` origin in the same pass
  (O-3); record the spike outcome before any enforcement.
- **Exact next step:** reply "(a) approve the spike" or
  "(b) keep interim CSP".
- **Reply with:** `FR-17: (a) approve the nonce-CSP spike (Report-Only first)`.

### FR-18 — Password-reset and MFA scope (D-09)

- **What you must decide:** scope — password-reset flow yes or
  no; MFA required, optional, or not offered; and for whom
  (approvers, admins, clerks, all).
- **Why it matters:** no password-reset flow exists in code
  (verified by grep 2026-11-22 — no reset/MFA/TOTP code in
  `apps/api/src` or `apps/web`), despite an old architecture claim
  (removed in the docs overhaul). A pilot user who forgets a
  password has no self-service recovery — you must intervene via
  the Supabase dashboard. Accounts approving payments have only
  password + session-token protection. Supabase Auth supports
  both natively; the work is wiring + UI + email templates, not
  inventing auth. (Note the free-tier email limits for reset
  emails.)
- **Options:** reset flow — Supabase-native email link vs custom
  flow vs none. MFA — TOTP via Supabase, required for
  approvers/admins, optional for all, or not offered.
- **Recommended:** Supabase-native reset link for all users, and
  MFA required for approvers and admins, optional for clerks —
  approvers touch money, so they carry the stronger control.
- **Tradeoffs:** requiring MFA adds enrolment friction at pilot
  onboarding and a recovery path you must support (a locked-out
  approver blocks the queue). Optional MFA is weaker but
  frictionless. No reset flow keeps you as the single point of
  recovery.
- **Cost:** $0 now; M effort if approved.
- **Product impact:** none until implemented. After approval:
  reset journey + MFA enrol/verify pages.
- **Engineering follow-up:** scope note first (reset type, MFA
  options, email-sender implications); then implementation with
  E2E reset journey (request → link → new password → login) and
  MFA enrol + verify + reject-wrong-code tests. Supabase Auth
  config changes are dashboard, founder-only.
- **Exact next step:** reply "reset: yes (Supabase-native); MFA:
  required for approvers/admins, optional for clerks" (or your
  own scope).
- **Reply with:** `FR-18: reset yes (Supabase-native); MFA required for approvers/admins, optional for clerks`.

### FR-19 — Hosted session-expiry check (D-15 / G-4)

- **What you must decide:** perform the hosted session-expiry
  check yourself (in a real browser), or authorize an agent to
  run it in a DevTools-capable session you authorize. Either way,
  it needs your hands or your explicit authorization — the team
  cannot do it from its environment.
- **Update (Preflight, Wave 4, 2026-11-23):** still never run —
  no hosted session-expiry check has ever been performed. The
  step-by-step script exists (`docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md`,
  P10); the 5 regression tests ride the FR-02 tree. This stays a
  founder-hands (or explicitly authorized agent-session) step.
- **Why it matters:** sessions may never effectively expire on
  hosted (B-01, P0). Verified in a real browser before any
  real-data use. Local regression tests exist
  (`chore/session-expiry-test`, C-04 — merged into Candidate A at
  `4f14287` per the FR-03 update, so they now ride the FR-02
  candidate), but no hosted check has ever run. The cookie check
  and the CORS check (B-02, B-11) can ride in the same session.
- **Options:** (a) You run it: sign in → record token expiry →
  wait/force expiry → probe a protected route + the API → record
  results with timestamps. (b) You authorize an agent session to
  run it. (c) Defer — real-data use stays blocked.
- **Recommended:** (a) when the pilot is next in front of you —
  it is a 10-minute check with the step-by-step script the team
  will prepare; (b) is the fallback if your browser is not
  available.
- **Tradeoffs:** none material — the check is read-only and
  proves (or disproves) expiry. Deferring keeps G-4 open and
  blocks FR-27.
- **Cost:** $0; your time (or an authorized session).
- **Product impact:** none — the check observes, it does not
  change configuration.
- **Engineering follow-up:** prepare the step-by-step hosted check
  script as a doc under `docs/operations/`; record the check with
  timestamps; merge the 5 regression tests (C-04) into the next
  justified release.
- **Exact next step:** reply "(a) I will run it" or
  "(b) authorize an agent session", and when.
- **Reply with:** `FR-19: (a) I will run the hosted session-expiry check`.

### FR-20 — GitHub 2FA by 2026-12-08 (D-12 / C-8)

- **What you must decide:** enable two-factor authentication on
  your GitHub account (`riphahsahiwal` — the account that owns the
  repo, merged the monitoring workflow, and approves every
  release). Only you can do this — your account, your device.
  The team cannot do it and must never be asked for, or handle,
  your password, recovery codes, or authenticator secrets.
- **Why it matters:** the account that can merge code, run
  deployments, and read configuration has only a password
  protecting it. A compromised account is a compromised repo, CI,
  and deployment pipeline. 2FA is the cheapest control on that
  risk, and it costs $0. Deadline **2026-12-08**.
- **Options:** (a) Enable with an authenticator app (preferred)
  or a security key; save the recovery codes offline (password
  manager / secure store — never in the repo, a document, or
  chat); confirm the notification email is one you read; verify
  a login still works afterwards. (b) Do not enable — record the
  gate still open and the reason; do not silently drop the item.
- **Recommended:** (a), before the deadline. SMS is the weakest
  option — avoid it if an authenticator app is available.
- **Tradeoffs:** a few minutes of your time and a recovery-code
  discipline. If the codes and the authenticator are both lost,
  recovery is a GitHub-support process, not something the team
  can help with. Enabling 2FA does not back anything up, fix
  monitoring lateness, or authorize real-data use.
- **Cost:** $0.
- **Product impact:** none on the product. The repo and pipeline
  gain their cheapest account-takeover control.
- **Engineering follow-up:** none — record one line in `PLAN.md`
  (date enabled, method used, recovery codes stored — no codes,
  no secrets in the record). Do not sign out of any other
  platform account to test this (standing sessions rule).
- **Exact next step:** enable it, then reply with the date and
  method.
- **Reply with:** `FR-20: 2FA enabled [date], authenticator app, recovery codes stored offline`.

### FR-21 — Confirm Netlify / Render / Supabase notification settings (D-14 / C-7)

- **What you must decide:** confirm (or change) the alert settings
  on each dashboard yourself — the team cannot confirm dashboard
  settings from here and must not claim they are on.
- **Why it matters:** only GitHub's failure emails are confirmed
  working (verified 2026-11-18). A failed deploy, a down database,
  or a usage-limit warning on Netlify, Render, or Supabase could
  go unnoticed until a user reports it. The monitoring workflow
  only probes `/health` + login — it does not cover platform
  events.
- **Options:** per platform — Netlify (`payablefix` site: deploy
  success + failure notifications to your email); Render
  (`payablefix` service: failed-deploys + service-suspension
  notifications); Supabase (project `ap-invoice-pilot`:
  inactivity-pause warnings + usage alerts). Confirm each, or
  record that the free tier does not offer it and the consequence.
  Do not enable notifications for the old failed service
  `ap-invoice-api` (FR-23).
- **Recommended:** enable all three to the same email you use for
  GitHub, so failure mail does not scatter across inboxes; the
  Supabase pause warning is the most valuable (a pause warning
  also signals the probes have stopped).
- **Tradeoffs:** a few minutes across three dashboards. A
  notification that never fires is not proof the system is
  healthy — the weekly manual checks stay.
- **Cost:** $0.
- **Product impact:** none — settings only. The founder hears
  about failures from the platform instead of discovering them a
  week later.
- **Engineering follow-up:** none — record one line per platform
  (setting, date confirmed, email it goes to) in `PLAN.md` or in
  `NOTIFICATION_SETTINGS.md`, updated by your confirmation.
  Never record a setting as "on" until you have confirmed it.
- **Exact next step:** reply with one line per platform.
- **Reply with:** `FR-21: Netlify on [date], Render on [date], Supabase on [date] — all to [email]`.

### FR-22 — Monitoring-schedule remedy (D-11 / C-9 / E-07)

- **What you must decide:** choose the remedy for the scheduled
  monitor running late or not at all, and apply or approve it:
  (a) re-save the schedule file (`.github/workflows/monitoring.yml`)
  via a PR — needs your merge approval (no content change;
  re-saving re-registers the schedule); or (b) toggle the workflow
  off and on in the Actions tab — your step. Then a 1-week
  adherence log (next 6–12 slots) to judge whether it worked.
- **Why it matters:** the automated health check is supposed to run
  every 6 hours (17 */6 UTC) but often runs late or not at all —
  GitHub's scheduler is best-effort. As of 2026-11-20: the 06:17
  UTC slot was the 5th miss; of the last 6 slots, 4 missed and 2
  fired late and passed. A missed slot is not an outage — it is a
  gap in coverage — but a gap that coincides with an outage means
  nobody is told. Until the schedule is reliable or the fallback
  is formalized, "monitored" is overstated. Detection window is
  up to 6 hours even when it works; there is no paging, SMS, or
  on-call — you are the whole escalation path.
- **Options:** (a) PR re-save. (b) Actions toggle. (c) Accept
  best-effort + manual fallback (manual dispatch: Actions →
  "Monitoring (6-hourly probe)" → Run workflow; or the manual
  checks in `HEALTH_CHECK_RUNBOOK.md`). (d) Direct an external-cron
  alternative (E-07 — no code change can make GitHub's scheduler
  reliable).
- **Recommended:** (b) first (immediate, your step, no code) —
  if the pattern continues, (a); record the 1-week log either way.
  Do not "catch up" by firing the workflow repeatedly (burns
  minutes, wakes Render, risks the login rate limit).
- **Tradeoffs:** (a) needs a PR + merge; (b) is instant but the
  same lateness may recur — GitHub may simply be best-effort here.
  (d) is the only option that removes the dependence, at the cost
  of a new dependency to run.
- **Cost:** $0 (~240 GitHub Actions minutes/month, well under the
  2,000-minute free allowance; ~30 Render instance-hours/month of
  the 750-hour allowance).
- **Product impact:** none on the product — monitoring only.
  GitHub disables scheduled workflows after 60 days without repo
  activity; any push re-enables the schedule.
- **Engineering follow-up:** prepare the re-save PR if (a) is
  chosen; record each missed/late slot + fallback used + result
  (one line in `PLAN.md`); run the 1-week adherence observation
  after the remedy.
- **Exact next step:** reply "(b) toggle applied [date]" or
  "(a) prepare the re-save PR".
- **Reply with:** `FR-22: (b) toggle applied [date]; 1-week log running`.

### FR-23 — Fate of the old failed Render service `ap-invoice-api` (D-13 / C-10)

- **What you must decide:** delete the failed old Render service
  `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`), or keep it (and
  why). The live API is the separate service `payablefix`
  (`srv-dbt2h6mi0phs73egp68g`), Free, Oregon, Auto-Deploy Off,
  live deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`.
- **Why it matters:** the old service is failed, not running, and
  serves no traffic — but its name still appears in the deployment
  docs and `render.yaml` still references it (stale: it also says
  the frontend runs on Vercel; it runs on Netlify). A stale failed
  service invites a misdirected redeploy and confuses every future
  operator. It is not a rollback target (those are the known-good
  deploys of `payablefix`).
- **Options:** (a) Delete it — after two checks: (1) nothing
  points at it as a live dependency (no dashboard, document,
  script, workflow, or env var references its ID or an
  `ap-invoice-api.onrender.com` URL as live); (2) no data lives
  only in it (no env-var value, log, or deploy artifact that
  exists nowhere else and is still needed — copy it to your secure
  store first, never into chat or a document). (b) Keep it, with
  a recorded reason and review date.
- **Recommended:** (a) delete after the two checks.
- **Tradeoffs:** deleting is irreversible for that service object,
  but it runs nothing and holds no unique value once the checks
  pass. Keeping costs nothing and keeps the confusion risk;
  "kept by default because nobody decided" is not a decision —
  the gate stays open until you decide either way.
- **Cost:** $0.
- **Product impact:** none — the live service is untouched.
  Verify afterwards: the service is gone, `payablefix` is
  untouched, `/health` still returns ok.
- **Engineering follow-up:** none by the team (Render dashboard,
  founder-only). Record the deletion (or the keep + reason +
  review date) in `PLAN.md` and close gate C-10. Do not rewrite
  history: launch/phase reports that mention `ap-invoice-api`
  remain as records.
- **Exact next step:** confirm the two checks, then delete in the
  dashboard (confirm the service ID before confirming — deleting
  the live `payablefix` service by mistake would be a SEV-1
  outage with no backup to restore from).
- **Reply with:** `FR-23: delete ap-invoice-api after checks 1+2 confirmed` (or `FR-23: keep, reason [reason], review [date]`).

### FR-24 — Coverage-gate policy (staged enforcement) + DOCS S-01 + DOCS S-09

- **Update (Final 21%, 2026-11-23):** sub-decision (a) is REPLACED
  by the Phase 8 staged proposal — the old floors (API ≥ 85%, web
  app/lib/components ≥ 80%, per-module floors) are withdrawn as
  unmeasured. Fresh measurement on Candidate A `d17a9c7` (Phase 8
  §9): API **91.0%** statements (3,037/3,338; 463 passed / 2 skipped
  / 0 failed), web **84.3%** app-only (145/145 vitest; 79.9%
  all-files). Five HIGH uncovered branches, all in the
  idempotent-replay and approval-validity posting paths (Phase 8
  §9.3) — P7 has since added tests for the replay paths on its own
  branch (7 new tests, full API 470/2/0), but that branch is not in
  the FR-02 tree. **No blocking percentage is in force today** —
  CI runs pytest/vitest with no coverage flags at all.
- **Update (Preflight, Wave 4, 2026-11-23):** unchanged decision.
  Coverage was NOT re-measured on the canonical tree `60e6e4e`
  (Gate G/G2 ran the suites without `--cov`); the operative figures
  remain the Phase 14 measurement on `ae0e757` (API 90%, web 83.87%
  stmts app-only). Stage 1 report-only is the operative proposal;
  Stage 3 (blocking) still needs this approval. Sub-decision (b)
  S-01: the password-literal location is still owed as a founder
  decision (Final 24% residual) — the literal is verified present
  in `scripts/db-start.sh:8` and `scripts/db-migrate.sh:8`; the value
  is deliberately NOT reproduced here.
- **What you must decide:** three sub-decisions. (a) Coverage
  floor policy, staged: Stage 1 report-only immediately (every
  release report states API + web coverage from a full run on the
  exact candidate tree, with the security-branch list refreshed;
  no run is blocked by the numbers — no approval needed, reporting
  only); Stage 2 warn (CI prints coverage; the release checklist
  flags a drop: API statements < 90%, web app-only statements
  < 80%, or any security-critical file dropping vs the previous
  release — warning only, the gate still passes on test results);
  Stage 3 block (API statements < 90% **or** web app-only
  statements < 80% **or** any HIGH §9.3 item still open **fails
  the release gate**). Stage 3 needs this approval; Stages 1–2 do
  not. (b) S-01: authorize moving the hardcoded superuser password
  literal out of the tracked repo into `.env` (touches
  `db-start.sh`, `db-migrate.sh`, Makefile, recovery docs), or
  accept it as local-only. (c) S-09: authorize validating the
  fresh-cluster `initdb` scratch procedure and writing it into
  `SETUP.md`, or accept the gap.
- **Why it matters:** (a) coverage has no gate, so it decays
  unnoticed and the figures go stale; the staged floors are
  calibrated to the measured values with headroom (API 90% vs
  measured 91.0%; web app-only 80% vs measured 84.3%). Per-file
  floors are NOT proposed: `supabase_auth.py` (76.7%) and
  `integrations/erp.py` (70.0%) would fail any uniform per-file bar
  today — the right fix is the targeted tests, not a bar the tree
  cannot meet. (b) A credential literal sits in the tracked repo
  (local-only cluster) — the only credential-shaped value in the
  repo. **Evidence updated (Phase 6): the literal is verified
  present in `scripts/db-start.sh:8` and `scripts/db-migrate.sh:8`
  (same value in both); the value is deliberately NOT reproduced
  here or in the Phase 6 report.** (c) A new developer cannot set
  up from the docs alone on a fresh machine.
- **Options:** (a) approve Stages 1–3 as stated / approve Stages
  1–2 only (Stage 3 later) / change the floors / decline. (b) Move
  the literal to `.env` / accept local-only. (c) Validate +
  document / accept the gap. Separately: approve or defer the
  targeted tests for the HIGH uncovered branches (Phase 8 §9.3) —
  the highest-value tests regardless of the floor decision.
- **Recommended:** (a) approve Stages 1–3 as stated (Stage 3 is the
  only part that needs you — Stages 1–2 proceed as reporting);
  (b) move the literal to `.env` (cheap, removes the only tracked
  credential); (c) validate + document (a new developer's first
  hour is worth the effort).
- **Tradeoffs:** a blocking gate fails releases that drop coverage
  — that is the point, but a Stage 3 block on a HIGH item can hold
  a release for a test, not a bug. Moving the literal touches
  startup scripts and needs the recovery path re-verified. The
  coverage-reporting changes (CI `--cov` + artifact upload) roughly
  double pytest wall time on the runner — report-only, no
  `--cov-fail-under` until Stage 3 is approved.
- **Cost:** $0.
- **Product impact:** none on the running product (CI + docs +
  local scripts only).
- **Engineering follow-up:** implement coverage reporting in CI
  (report-only) + Stage 2 warnings; add `--cov-fail-under` only
  after a Stage 3 approval; write the targeted HIGH-branch tests;
  move the literal + update scripts/docs + re-verify recovery;
  validate the `initdb` procedure and write it into `SETUP.md`
  (or record the accepted gap). **Do NOT do:** `--cov-fail-under`,
  `fail_ci_if_error`, or any coverage threshold in a workflow file
  without this approval; do not add coverage to `docker-smoke.yml`;
  do not exclude files from coverage to flatter the number.
- **Exact next step:** reply with one line per sub-decision.
- **Reply with:** `FR-24: (a) approve stages 1-3 as stated; (b) move literal to .env; (c) validate + document initdb`.

### FR-25 — P1 reliability follow-ups: R1 ownership, R3 design, R5 gate — CLOSED (Final 24%)

- **Status: CLOSED, no founder reply needed.** All three items finished as engineering in this program: (a) R1 closed as NOT REPRODUCED / likely false finding (coordinator decision, 30 attempts, pre-existing FOR UPDATE guard + posting re-check pin; test c1d8eb9); (b) R3 pool-starvation restructure done (180c713: release the DB connection + audit lock during extraction; test green); (c) R5 `render.yaml` gate done (bddb947: blueprint corrected + gate test 2 passed; `render-blueprint` job drafted on Candidate B). R2 and R4 were already agent-owned and are also done (C-15, C-08). This entry is kept as the record; do not re-ask it.

- **What you must decide:** (a) R1 fix ownership: assign the
  invoice-row lock fix in `decide_exception` (P0's file,
  `services/exceptions.py`) — who fixes it, and when. (b) R3
  design review: approve restructuring the upload so the pooled
  connection is released during extraction (plus a
  `statement_timeout` in the same restructure), or direct a
  different remedy. (c) R5: provide a Render-access validation
  route for `render.yaml` (a gate that runs — CI or a founder
  check), or accept that no gate exists.
- **Why it matters:** (a) R1 (Medium): concurrent approve + reject
  on different exceptions of one invoice can end `approved`
  despite a rejection — needs two approvers at the same moment;
  the probe did not reproduce it, but the code trace shows the
  invoice row is not locked. (b) R3 (Medium): demonstrated by
  probe — 5 concurrent uploads starve the 5-connection pool and
  block every other request including `/health`. (c) R5 (Low): a
  bad `render.yaml` value breaks the deploy with no gate catching
  it — and `render.yaml` is already stale (FR-23).
- **Options:** (a) assign to the owner of `services/exceptions.py`
  (P0's file) with a deterministic concurrency test as
  acceptance. (b) Approve the R3 restructure design, or direct an
  alternative (e.g. raise the pool size — say so explicitly; it
  treats the symptom). (c) Provide a validation route, or accept
  no gate.
- **Recommended:** (a) assign now, test must reproduce the race
  deterministically; (b) approve the restructure design (release
  the connection during extraction) + `statement_timeout`; (c)
  accept no automated gate for now, with a founder check of
  `render.yaml` at each release — revisit if a bad value ever
  ships.
- **Tradeoffs:** R1's fix touches the decision path — it needs the
  concurrency test, not just a code change. R3's restructure is
  the only remedy that removes the starvation; raising the pool
  moves the cliff. R5's validation needs Render access the team
  does not have.
- **Cost:** $0.
- **Product impact:** (a) closes a real race in the decision path.
  (b) stops uploads from blocking health checks. (c) none until
  a bad value ships.
- **Engineering follow-up:** R1 fix + deterministic concurrency
  test; R3 restructure + probe re-run showing the 6th request no
  longer 500s; R5 founder check at release (or the validation
  step, if provided).
- **Exact next step:** reply with the R1 owner, the R3 design
  verdict, and the R5 verdict.
- **Reply with:** `FR-25: R1 owner [name]; R3 restructure approved; R5 accept no gate, founder checks render.yaml at release`.
- **Note:** R2 (upload buffering — chunked read / Content-Length
  pre-check) and R4 (422 envelope — `RequestValidationError`
  handler in `main.py`) need no founder decision; they are
  agent-owned engineering follow-ups, recorded in §6 so they are
  not re-asked as founder items.

### FR-26 — Hosted OCR deployment option (E-05)

- **What you must decide:** pick a deployment option for OCR on
  hosted: (a) accept text-layer-only hosted (scanned invoices
  extract nothing — the demo cannot show OCR quality to a
  prospect with paper scans); (b) a separate OCR worker; (c) a
  paid Render tier; (d) an OCR API.
- **Why it matters:** OCR quality is proven locally (Tesseract
  34/34, fields 0.903; RapidOCR 17/17 variant-1, fields 0.941;
  0 false auto-approvals both engines) — but hosted OCR is
  disabled. A scanned invoice uploaded to the pilot extracts
  nothing. **Update (Final 24%):** the eval residuals are now
  RESOLVED (N-07: RapidOCR variant-2 run, Tesseract
  `layout_standard-2` re-run, header fixed; V1 200/200 perfect,
  RW RapidOCR recall 1.0, 0 false auto-approvals both engines +
  variant-2), and the memory evidence is CORRECTED (E-05:
  Tesseract ~139–150 MB — it FITS the 512 MB Render free tier,
  so a Tesseract-on-free-tier option is now plausible and should
  be weighed against (a)–(d); RapidOCR ~652 MB floor does not
  fit). The decision itself — pick an option — is unchanged.
- **Update (Final 21%, 2026-11-23) — EVIDENCE CORRECTION,
  FLAGged to the coordinator:** the deployment plan
  (`docs/ocr/OCR_DEPLOYMENT_PLAN.md` §2, C11E re-run 2026-11-22)
  measures Tesseract's **isolated** peak at **135–163 MB**
  (app + Tesseract ≈ 350 MB, plausibly fits the 512 MB Render
  free tier — needs a hosted smoke test first, not verified) and
  RapidOCR at **652 MB bare / ~850 MB combined** (does not fit).
  A "~600 MB Tesseract" figure also circulates, but it is the
  **whole harness-process peak** for a 98-case run (686 MB in
  `docs/evaluation/FINAL.md`), not the engine's own memory — the
  plan's §2 contradiction note resolves it explicitly, and reading
  it as "Tesseract needs ~600 MB" is wrong. **Do not decide this
  entry on the ~600 MB figure.** What is honest today: Tesseract
  on Render free is *plausible but unverified*; RapidOCR on Render
  free is *not viable*; any hosted OCR needs a founder-authorized
  hosted smoke test first (it touches the hosted service).
- **Update (Final 21%, Phases 15–16, 2026-11-23) — SECOND
  CORRECTION, both numbers kept with their conditions:** the
  Phase 3 OCR report (§6) ALSO measured oversized 600-DPI
  single-extraction peaks — Tesseract **452.1 MB** (single page)
  / **589.5 MB** (multipage), rasterisation-dominated. So the
  honest synthesis is: Tesseract plausibly fits 512 MB for
  NORMAL pages (~350 MB combined) but EXCEEDS it on oversized
  600-DPI scans. Neither "fits" nor "doesn't fit" is
  unconditionally true; the hosted smoke test in option (e) must
  include an oversized-scan case, not just normal pages.
  RapidOCR measured peak **783 MB** (growing over sequential
  extractions), budget ≥ 1 GB — unchanged.
- **Options:** (a)–(d) above, plus (e) a hosted Tesseract smoke
  test on a staging copy (install `tesseract-ocr`, set
  `OCR_ENGINE=tesseract`, upload 3–5 scanned synthetic invoices,
  record RSS/latency/quality; pass bar: RSS under 512 MB with
  headroom, no extraction regression vs local Tesseract) — a
  separate step that needs its own authorization before any
  enablement decision.
- **Recommended:** (a) for the first pilot (text-layer-only,
  stated honestly in the sales package) — the pilot's invoices
  can be required to be text PDFs; revisit (b)/(c)/(d)/(e) when a
  prospect's scans demand it. Do not pick (c)/(d) without a
  price, which needs your approval (FR-04 pattern — no spend by
  deciding). (e) is recommended as the *next* step only when a
  prospect's scans demand it, not now.
- **Tradeoffs:** (a) is free and honest but narrows the pilot.
  (b) is engineering effort without a new bill. (c)/(d) cost
  money or a new dependency, and need scoping before any number
  is quoted.
- **Cost:** $0 for (a)/(b); (c)/(d) paid — not authorized here.
- **Product impact:** (a) keeps hosted OCR off; the demo and
  pilot use text PDFs. Any other option changes the deployment.
- **Engineering follow-up:** acceptance — hosted OCR smoke: one
  scanned synthetic invoice, recall spot-check — once the chosen
  option is implemented.
- **Exact next step:** reply "(a)", "(b)", "(c)", or "(d)". Option (e) is a separate reply when scans demand it.
- **Reply with:** `FR-26: (a) text-layer-only hosted for the first pilot` (or, later, `FR-26: (e) authorize hosted Tesseract smoke test on staging only`).

### FR-27 — Real-data onboarding criteria + real-invoice validation protocol (E-08)

- **What you must decide:** approve the real-data onboarding
  checklist as the gate for the first real invoice — the full
  permission ladder, in order — and the real-invoice validation
  protocol (consent, anonymization, labelled spot-check set) to
  run on the pilot's first N invoices.
- **Why it matters:** this is the checklist that turns "the
  software is 79% complete" into "it may touch a real invoice".
  Every quality number today is synthetic-fixture-only; real
  invoices will be messier. The ladder (from
  `COMPLETION_SCORECARD.md` "Readiness is not permission") is:
  (1) OPEN-1 ruled — DONE (§3); (2) release approved (FR-02,
  FR-03) and merged; (3) deployment + hosted verification
  (Render first, then Netlify; production smoke checks pass);
  (4) recovery gate met (FR-01 + FR-04 — binary; until met,
  real-data readiness is effectively 0); (5) hosted
  session-expiry verified (FR-19); (6) currency policy +
  credit-note workflow specified (FR-06, FR-07, FR-08);
  (7) pilot terms agreed (FR-10) and price set (FR-11);
  (8) first ERP chosen (FR-12); (9) hosted hold lifted (FR-05).
  The pilot itself is: one company, one approver, up to two
  clerks, four weeks (standard 6–8 weeks per
  `PAID_PILOT_PREPARATION.md` §3 if the prospect's month-end
  must be covered), mock ERP unless a real one is agreed, no
  payment execution, no auto-approval. The validation protocol
  (E-08) measures recall / false-auto-approval on the pilot's
  first real invoices against a labelled spot-check set — it
  must be drafted before the pilot, not improvised on real data.
- **Options:** (a) Approve the ladder as stated (all nine rungs
  in order, no rung skippable without a recorded exception you
  name). (b) Amend it (name the rung and the change). (c) Add a
  protocol detail (how many invoices in the first spot-check set,
  who labels them, what anonymization is applied before any
  invoice leaves the customer's system).
- **Recommended:** (a), plus a first spot-check set of the
  pilot's first 20 real invoices, labelled by the customer's
  approver, with no invoice text leaving the system (extraction
  runs in the pilot tenant; only counts and reason codes are
  reported out).
- **Tradeoffs:** the ladder is strict by design — skipping a rung
  (e.g. real data before the backup drill) trades the one
  protection that cannot be rebuilt after a loss. The protocol
  costs the customer's approver labelling time; without it, real
  quality is unmeasured.
- **Cost:** $0.
- **Product impact:** none until the ladder is walked. After it,
  the first real invoice can be accepted — in its own tenant
  (never reuse the two pilot-user demo tenant for a customer),
  with RLS verified for the new tenant before data loads.
- **Engineering follow-up:** draft the validation protocol
  (consent, anonymization, labelled spot-check set) for your
  approval before the pilot; run the onboarding checklist
  (`ONBOARDING_CHECKLIST.md` Parts A–F) at pilot start; verify
  the audit chain weekly for the pilot tenant.
- **Exact next step:** reply "(a) approve the ladder as stated"
  (or your amendments) + the spot-check size.
- **Reply with:** `FR-27: (a) approve the ladder as stated; first spot-check set 20 invoices`.

### FR-28 — Security-disclosure contact route (approve before publishing)

- **What you must decide:** approve the security-disclosure contact
  route in the draft `SECURITY_DISCLOSURE_PROCESS.md` before it is
  published anywhere — who receives disclosures, and how.
- **Why it matters:** the disclosure process is a draft: proposed
  contact route, no bounty, no response-time promise, no pen test.
  Publishing a contact route that goes nowhere (or to the wrong
  person) is worse than publishing none — a researcher who reports
  a real issue and hears nothing will disclose elsewhere.
- **Options:** (a) Approve the proposed route as written. (b) Name
  a different route. (c) Do not publish a disclosure process yet.
- **Recommended:** (c) until the first pilot — the product has no
  public security contact surface yet, and a published route is a
  commitment to respond. Revisit at pilot time.
- **Tradeoffs:** (c) leaves no public route; a researcher has no
  channel. (a)/(b) create a response obligation with no
  response-time promise — which is honest but thin.
- **Cost:** $0.
- **Product impact:** none.
- **Engineering follow-up:** if approved, publish the route as
  specified; record the approval in `PLAN.md`.
- **Exact next step:** reply "(a)", "(b) [route]", or "(c)".
- **Reply with:** `FR-28: (c) do not publish a disclosure process yet`.

### FR-29 — Explainer checkpoint: fix the doc or build the review step (C-14)

- **What you must decide:** (a) correct the architecture doc where
  it disagrees with the product about explanations, or (b) build a
  real explanation-review step (a pending-explanation state that
  is tested).
- **Why it matters:** the architecture documentation and the
  product disagree about how explanations are reviewed — one of
  them is wrong, and a first customer's technical reviewer will
  find the disagreement. The product rule is fixed: AI reads and
  explains; deterministic code decides; humans approve; the LLM
  never decides approval, amounts, or permissions and has no
  write tools.
- **Options:** (a) or (b) above.
- **Recommended:** (a) — correct the doc. A review step is a
  product change for a documentation disagreement; build it only
  if a customer asks for explanation review as a feature.
- **Tradeoffs:** (a) is a doc fix. (b) adds a state machine and
  tests for a gap that may be purely documentary.
- **Cost:** $0.
- **Product impact:** (a) none on code. (b) adds a
  pending-explanation state.
- **Engineering follow-up:** (a) the focused doc correction; (b)
  the review step with tests (pending-explanation state tested).
- **Exact next step:** reply "(a)" or "(b)".
- **Reply with:** `FR-29: (a) correct the architecture doc`.

### FR-30 — Idempotency-key policy: retention, expiry, and UI retry (P7 / N-06 / O-1)

- **What you must decide:** (a) How long an idempotency key stays
  replayable, and what happens when a real provider's key expires
  while ours does not. (b) Whether to add a "Retry posting" UI
  action that reuses the stored key. (c) Key storage: keep keys in
  `erp_postings` (status quo) or build a dedicated
  `idempotency_keys` table.
- **Why it matters:** keys are ALREADY persisted — `erp_postings`
  has a unique `(tenant_id, idempotency_key)` and stores the full
  result payload, so a replay returns the stored draft and never
  double-posts (verified Phase 7, `docs/erp/PHASE7_ERP_VERIFICATION.md`
  §3). What is missing is policy, not storage: there is NO
  retention or expiry rule (posting rows, and therefore keys, are
  kept indefinitely), and the web UI mints a fresh random UUID per
  click with no "Retry posting" action — so a UI retry today is a
  fresh key (safe, but the failed row is not reused). A provider
  that expires keys earlier than we do could accept a "fresh" post
  we believe is a replay.
- **Update (Preflight, Wave 4, 2026-11-23):** §12 re-verified the
  storage on the final tree (focused ERP run 46/46): unique
  `(tenant_id, idempotency_key)` confirmed, no code change
  justified — the open part is still policy only (retention +
  UI retry), not storage. Unchanged decision.
- **Options:** (1) **(Recommended) Keep keys in `erp_postings`,
  add policy only:** keys replayable indefinitely until a retention
  rule is set; no new table; add the UI "Retry posting" action
  reusing the stored key. Cost $0. (2) Dedicated
  `idempotency_keys` table with `expires_at`: keys replayable for
  a fixed window (e.g. 30/90 days, to be named in the decision),
  then expired; a replay after expiry is refused and the operator
  posts with a fresh key after reconciling via `get_draft_status`.
  Needs a migration, RLS, tests, and an expiry/retention job.
  Cost $0 (local work). (3) Client-held keys only (no server
  persistence): **rejected** — a lost key cannot be replayed and
  the ambiguous provider-committed/local-not-committed case can
  double-post.
- **Recommended:** Option 1 now; revisit Option 2 when a specific
  customer + provider is selected, with the window set from that
  provider's documented key lifetime.
- **Tradeoffs:** Option 1 is the smallest safe step and keeps the
  verified guarantee (one row per key, replay never double-posts),
  but retention is unbounded and a provider-side expiry has no
  local answer yet. Option 2 bounds retention and gives a clean
  rule, but adds a second source of truth that can diverge from
  the posting row, and its window cannot be chosen sensibly until
  a provider is selected.
- **Cost:** $0 for the decision; Option 1 is no migration, no code
  beyond the UI action; Option 2 is a migration + RLS + tests +
  expiry handling.
- **Product impact:** none until implemented. After Option 1, a
  failed posting can be retried from the UI with the same key.
- **Engineering follow-up:** Option 1: add the UI "Retry posting"
  action (reuses the stored key) and record the retention question
  as open for the first real provider; no migration. Option 2:
  build the table + migration + RLS + expiry handling before any
  real posting. Deciding neither leaves the UI retry gap and
  indefinite retention open — recorded as known gaps, not blockers
  for the mock.
- **Exact next step:** reply with the option number.
- **Reply with:** `FR-30: approve Option 1 — keys stay in erp_postings, no new table; add UI Retry-posting action reusing the stored key; retention window decided at first real provider selection.`
  (Wave 4 correction: the old label `FR-P7-01:` was the Phase 7
  workstream tag, not the register number — the decision is FR-30.)

### FR-31 — Ratify the ERP posting retry policy (P7 / C-07)

- **What you must decide:** ratify the retry semantics Phase 7
  verified in code — transient failures retry with the same
  idempotency key (approval re-check re-run); permanent failures
  are never re-called by the adapter; no automatic in-request
  retry; a failed post leaves the invoice `approved` with a durable
  `failed` row and an `invoice_posted` audit event sequence that
  stays correct. This is the ratification of FR-08 sub-decision (5)
  ("manual retry only") with the verified semantics attached.
- **Update (Preflight, Wave 4, 2026-11-23):** §12 found TWO gaps
  in this entry's basis, and the ratification must carry them:
  (1) **"at most 3 attempts" is unscoped** — the design doc
  (`docs/erp/ADAPTER_CONTRACT.md` §4 / Phase 7 report) says
  "at most 3 attempts" without saying what an attempt is (human
  retries? adapter retries? in-request retries?) and the code
  imposes **no cap on human retries**; ratifying (a) as written
  would ratify a number the code does not enforce. The
  ratification must name the scope (recommendation: the "3"
  covers adapter in-request retries only, which are currently
  zero — no automatic in-request retry — and human retries stay
  uncapped and audited). (2) **Stale-evidence citation** — the
  "full API 470/2/0 on the P7 branch" figure below is P7-branch
  evidence, not final-tree evidence; the §12 focused run on the
  final tree is 46/46. Neither gap changes the recommended
  option (a), but (a) must be answered with the scope named.
- **Why it matters:** the semantics are implemented and tested
  (Phase 7 §1 items 5–6: `test_retry_after_transient_failure_posts_with_same_key`,
  `test_permanent_failure_is_not_retried`,
  `test_repeated_transient_failures_increment_attempts_and_sequence_audit`;
  full API 501 passed / 2 skipped / 0 failed on the canonical tree 60e6e4e (Gate G2 confirmation battery; 510/3/0 on the FR-40 hotfix tree 533d318)), but no founder has ever
  ratified them as policy. An unratified retry policy is a
  financial rule the code enforces without a recorded decision —
  exactly the gap the register exists to close. The related
  `get_draft_status` (C-07) is exercised by tests but deliberately
  NOT wired into the mock service path (the mock's store IS the
  draft record); for a real adapter it must be implemented against
  the provider and called before re-sending an unknown outcome —
  that wiring is a selection criterion (FR-12), not part of this
  ratification.
- **Options:** (a) Ratify as verified (manual retry only, same-key
  transient retry, permanent never re-called, no automatic retry).
  (b) Ratify with a change (name it — e.g. automatic retry with a
  named backoff, or a retry worker). (c) Decline — the implemented
  semantics stay unratified and the policy gap stays open.
- **Recommended:** (a). It matches the implemented, tested
  behaviour and the FR-08 proposal; (b) would need design (holding
  the invoice row lock + a pooled connection through backoff
  sleeps starves the 5-connection pool — a worker is a separate,
  unauthorized piece of work).
- **Tradeoffs:** (a) costs nothing and closes the policy gap. (b)
  buys hands-free recovery at the cost of a worker design and a
  double-posting risk analysis. (c) costs nothing and leaves the
  gap.
- **Cost:** $0.
- **Product impact:** none — the behaviour already ships in the
  P7 branch (not in the FR-02 tree; see FR-02 scope note).
- **Engineering follow-up:** record the ratification in `PLAN.md`
  and in `ADAPTER_CONTRACT.md` §4; no code change for (a).
- **Exact next step:** reply "(a) ratify as verified" or name the
  change.
- **Reply with:** `FR-31: (a) ratify retry policy as verified — manual retry only, same-key transient retry, permanent never re-called, no automatic retry`.

### FR-32 — Vendor-consistency leg in matching: compare the matched PO's vendor to the invoice's vendor (P6 / F-1)

- **What you must decide:** add a vendor-consistency leg to the
  four-leg match — the matched PO's `vendor_id` must equal the
  invoice's `vendor_id` — or leave matching as it is.
- **Why it matters:** the matcher has NO vendor-vs-PO check
  (`domain/matching.py` mentions `vendor_id` only at `:70`, `:97`,
  `:223` — the matched PO's `vendor_id` is never compared to the
  invoice's). This is a pre-existing gap, and it amplifies any
  PO-number confusion — including the repaired-PO case (FR-33): a
  wrong-PO clear currently needs only the PO number, SKUs, prices,
  quantities/GRN receipts, and contract prices to agree; vendor
  agreement is never required. A wrongly-matched invoice also
  reserves quantity on the wrong PO's lines (cumulative GRN
  accounting counts `matched` invoices). No correction was made in
  Phase 6: the repair is safe as designed (a wrong-PO clear still
  cannot move money without a human approval — there is no
  auto-approval anywhere, and posting requires status `approved`
  AND an approval record), and adding a vendor leg is a
  matching-behaviour change with eval implications.
- **Options:** (a) Add the leg: a PO whose vendor differs from the
  invoice's vendor does not match (new reason code or
  `PO_NOT_FOUND` treatment — design to specify), with an eval
  re-run. (b) Defer until a real wrong-vendor case exists.
  (c) Decline — record that vendor agreement is not a match
  requirement.
- **Recommended:** (a) as a scoped follow-up with an eval re-run —
  it is the cheapest structural narrowing of the wrong-PO
  conjunction — sequenced after the FR-02 release, not inside it.
- **Tradeoffs:** (a) needs a design decision on the failure mode
  (new reason code vs `PO_NOT_FOUND`), matching tests, and a full
  eval re-run (the leg changes match outcomes on the synthetic
  sets). (b)/(c) cost nothing and leave the gap; (c) also forecloses
  the fix without new evidence.
- **Cost:** $0 for the decision; (a) is a scoped engineering change
  + eval re-run.
- **Product impact:** none until implemented. After (a), invoices
  whose PO belongs to another vendor cannot clear on that PO.
- **Engineering follow-up:** if (a), design note (failure mode +
  reason code) + implementation + matching tests + eval re-run
  (V1 + RW sets) before merge.
- **Exact next step:** reply "(a)", "(b)", or "(c)".
- **Reply with:** `FR-32: (a) add vendor-consistency leg to matching, with eval re-run`.

### FR-33 — Consume the repaired-PO signal in match evidence (P6 / F-2)

- **What you must decide:** surface the repaired-PO signal so a
  reviewer can tell a repaired-PO clear from a verbatim-PO clear —
  e.g. a `po_number_repaired` flag in the match evidence, or
  surfacing `field_confidence["po_number"] == 0.85` — or leave the
  signal unconsumed.
- **Why it matters:** the OCR PO repair (`_repair_ocr_po_number`,
  `P0-` → `PO-`, OCR path only) records the repaired value at
  FALLBACK confidence 0.85, not EXACT 0.99 — but nothing consumes
  that signal: `_check_confidence` does not gate on `po_number`,
  0.85 is above the 0.70 threshold anyway, `confidence_min` is
  write-only, and `apply_ocr_confidence` cannot cap the repaired
  value (it looks up the repaired token among the OCR words, finds
  no match, and keeps the parse confidence). Net: the 0.85 is
  informational only — a repaired-PO clear and a verbatim-PO clear
  are indistinguishable in the match outcome. That is the design
  (the repair exists so these invoices match rather than failing
  safe), and it is safe — but the reviewer cannot see which kind
  of clear they are approving. The raw evidence IS preserved
  (`field_bbox["po_number"]` points at the printed misread token;
  the full extraction dict including `raw_text` is stored in
  `extraction_runs.raw_output` and surfaced on the invoice detail),
  so nothing is hidden — it is just not flagged.
- **Options:** (a) Surface a `po_number_repaired` flag (or the
  0.85 confidence) in the match evidence / invoice detail, so
  reviewers see it. (b) Defer — the raw evidence is recoverable
  and the repair is safe as designed. (c) Decline — record the
  signal as intentionally unconsumed.
- **Recommended:** (a) as a small follow-up — it is a display +
  evidence change, not a matching change, and it makes the
  repaired path auditable at a glance.
- **Tradeoffs:** (a) is small (evidence flag + UI line + tests)
  but touches the match-evidence contract; (b)/(c) cost nothing
  and leave reviewers to dig into `raw_output` to spot a repair.
- **Cost:** $0 for the decision; (a) is a small engineering change.
- **Product impact:** none on match outcomes — display/evidence
  only. A repaired-PO clear still clears; the reviewer just sees
  that it was repaired.
- **Engineering follow-up:** if (a), add the flag to the match
  evidence + invoice detail + tests; record the flag's meaning in
  `API.md` / `DATABASE.md`.
- **Exact next step:** reply "(a)", "(b)", or "(c)".
- **Reply with:** `FR-33: (a) surface a po_number_repaired flag in match evidence`.

### FR-34 — Netlify lock re-verification (founder-side, pre-merge) (P5)

- **What you must decide:** re-verify the Netlify auto-publishing
  lock yourself in the dashboard before any merge of the FR-02
  release — this is a founder-side step, not an agent assertion —
  and record the check.
- **Update (Preflight, Wave 4, 2026-11-23):** **still NOT
  re-verified.** Last verified read-only observation remains
  2026-11-21 ~01:41–01:43 PKT; the RC-3 "auto-publishing stays
  LOCKED" wording is still carried forward from that observation,
  NOT a fresh verification. This is a hard pre-merge precondition
  of FR-02 and a release blocker in the GO/NO-GO — it cannot be
  re-verified from this environment (no Netlify CLI, no connector,
  no dashboard access here). Founder dashboard action.
- **Update (Closure, 2026-11-25):** **PASSED 2026-11-24 17:50 PKT +
  post-publish re-verified — CLOSED.** Founder's own dashboard check
  2026-11-24 confirmed: published deploy `6b01eda00da4112d6b93b5c8` —
  MATCH; Auto Publishing Locked — YES; remaining credits 192.6/300.
  Agent read-only dashboard check the same day 17:50 PKT agreed on
  all three. Re-confirmed post-publish ("Auto Publishing Locked" +
  "Published main@f6487d4", lock STILL on). Record carried from
  `work/finalunblock-fr34-record` @ `006e758` into
  `FINAL_RELEASE_APPROVAL_CHECKLIST.md` Gate 1. Standing rule: re-verify
  fresh immediately before every future merge — a passed Gate 1 does
  not carry across days.
- **Why it matters:** the lock — not `[skip netlify]` — is what
  prevents an unapproved publish. With the lock ON, no push
  auto-publishes regardless of the marker. With the lock OFF, an
  unmarked push (the FR-02 code merge) would auto-publish
  immediately. The last **verified** read-only observation is
  **2026-11-21 ~01:41–01:43 PKT** (badge present, "Publishing is
  locked to this deploy", published deploy `6aff0d15` @ `e79a952`);
  the RC-3 package's "auto-publishing stays LOCKED" wording is
  carried forward from that observation, NOT a fresh verification.
  It **cannot** be re-verified read-only from this environment: no
  Netlify CLI, no Netlify connector, no dashboard access here.
  That is why this is your step.
- **Options:** (a) Verify now: Netlify dashboard → site
  `payablefix` → Deploys — the published deploy
  `6b01eda00da4112d6b93b5c8` must show the **"Auto Publishing
  Locked"** badge and the text **"Publishing is locked to this
  deploy"**; record the badge state + time in the execution ledger.
  (b) If the badge is absent, or publishing is locked to a
  different deploy: **STOP — do not merge**; fix the lock first
  and re-verify.
- **Recommended:** (a) immediately before the FR-02 merges; (b) is
  the stop condition, not an option to waive.
- **Tradeoffs:** a few minutes in the dashboard. Skipping it risks
  an unapproved publish of the release build — the one failure
  mode the whole release procedure is built to prevent.
- **Cost:** $0; your time.
- **Product impact:** none — a dashboard check only. No merge
  happens until it passes (FR-02 precondition).
- **Engineering follow-up:** none by the team — record the badge
  state + time in the execution ledger; if the check fails, the
  release stops and the coordinator is told.
- **Exact next step:** check the dashboard, then reply with the
  badge state and time.
- **Reply with:** `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8`.

### FR-35 — Hosted smoke-check acknowledgment: the bogus-login probe (P5)

- **What you must decide:** acknowledge the disclosed side effect
  of the one non-purely-read operation in release smoke — the
  deliberately invalid login check — and confirm it stays in the
  smoke procedure. This is a founder acknowledgment, recorded in
  the execution ledger, not a code approval.
- **Why it matters:** the check (`POST /api/v1/auth/login` with a
  nonexistent email) is the ONLY probe that proves the hosted auth
  configuration (password login disabled) has not drifted. A 200,
  401, 500, or timeout for a bogus login means password login was
  re-enabled or the auth path is down — a configuration-drift
  incident. It does **not** create a hosted `audit_events` row: in
  hosted mode the 403 fires before the rate limiter, before any
  SQL, and before any call into Supabase Auth (verified in code,
  Phase 5 §3.1; no `write_audit` call exists anywhere in the auth
  path). Its only hosted side effects are **two ephemeral Render
  log lines** (`http_request` INFO + `api_error` WARNING, code +
  status only — no email, no password, no token, no invoice data).
  The probe email never appears in any log or record. The same two
  lines are already produced every 6 hours by the monitoring probe,
  so keeping the check adds no new class of side effect. Two
  corrections to old reasoning: `MONITORING.md` §5 justified the
  probe by the rate limit — wrong mechanism (the probe never
  reaches the limiter); `docs/hosted-smoke-test.md` §B2 expects a
  wrong-password login to return 401 — stale for hosted mode, where
  the correct expectation is **403 FORBIDDEN "Password login is
  disabled"**.
- **Options:** (a) KEEP the check in hosted smoke, with the
  disclosed side-effect note and a recorded acknowledgment (one
  ledger line: "bogus-login probe run, 403 as expected, log lines
  only, no audit event"). (b) DROP the check from release smoke
  and accept the drift-detection gap until a real user tries it.
- **Recommended:** (a). The drift signal is worth two log lines.
- **Tradeoffs:** a purist "zero side effects" smoke would drop the
  check; the cost is an undetected auth-drift window. Keeping it
  keeps a disclosed, PII-free side effect that monitoring already
  produces.
- **Cost:** $0.
- **Product impact:** none — the probe writes no audit event, no
  session, no database row. Never probe with a pilot user's real
  email or password.
- **Engineering follow-up:** none — the acknowledgment is recorded
  in the execution ledger at smoke time (release smoke step 9).
- **Exact next step:** reply "(a) keep" or "(b) drop".
- **Reply with:** `FR-35: (a) keep the bogus-login check in hosted smoke; side effect acknowledged (two log lines only, no audit event)`.

### FR-36 — Discount support: discount line type vs negative-amount line

- **What you must decide:** how a discounted invoice is
  represented — (a) a discount line type with its own evidence,
  or (b) treat the discount as a line with a negative amount —
  or defer until a real customer invoice shows how discounts are
  printed.
- **Why it matters:** no discount field exists today. A discounted
  invoice's totals do not reconcile under the current arithmetic,
  so it fails the total check with `TOTAL_MISMATCH`
  (`docs/project/FINANCIAL_POLICY_OPTIONS.md` §8). This is a
  customer-dependent gap: it needs a real customer invoice showing
  how discounts are printed before the right representation can be
  chosen. Option (b) interacts with the negative-line rules
  (line quantities and unit prices cannot be negative today —
  `services/invoices.py:915/919`) and with the credit-note
  discussion (FR-07), so it is not a free choice.
- **Options:** (a) Discount line type with its own evidence.
  (b) Discount as a negative-amount line. (c) Defer until a real
  customer invoice is in hand.
- **Recommended:** (c) — defer. Choosing (a) or (b) without a real
  invoice to model would invent a representation no customer uses.
- **Tradeoffs:** (c) costs nothing and leaves discounted invoices
  failing safe with `TOTAL_MISMATCH` (an exception a human
  reviews, not a silent approval). (a) is the cleaner model but
  needs extraction + matching + UI work; (b) is smaller but bends
  the negative-line rules and risks confusion with credit notes.
- **Cost:** $0 for the decision; (a)/(b) are engineering effort
  after the decision.
- **Product impact:** none until implemented; discounted invoices
  keep failing safe to exceptions.
- **Engineering follow-up:** only after your approval (or a real
  invoice): implement the chosen representation with extraction,
  matching, and decision-guard tests.
- **Exact next step:** reply "(a)", "(b)", or "(c) defer".
- **Reply with:** `FR-36: (c) defer discount support until a real customer invoice shows how discounts are printed`.

### FR-37 — Rotated / skewed documents: reject vs deskew pre-pass

- **What you must decide:** for rotated or skewed scanned
  documents — (a) keep rejecting them (fail-closed to an exception
  for manual entry), or (b) build a deskew/upscale pre-pass so the
  OCR engines can read them.
- **Why it matters:** both OCR engines fail closed on skewed pages
  today: the `skew` eval cell scores line recall 0.000 (0/3) for
  both Tesseract and RapidOCR, and `poor_scan` scores 0.000 on
  fields and lines — with **0 false auto-approvals**; the failures
  surface as exceptions, not silent approvals
  (`docs/ocr/OCR_EVAL_27PCT.md`). Neither engine is usable as-is
  on 100-DPI blurred scans or skewed pages without a deskew/upscale
  pre-pass. The current behaviour is safe but narrow: a prospect
  whose scans are skewed gets no extraction at all, and the pilot
  stays text-layer-only on hosted in any case (FR-26).
- **Options:** (a) Keep rejecting (fail-closed, manual entry) —
  the safe status quo. (b) Build a deskew/upscale pre-pass
  (image preprocessing before OCR) with an eval re-run on the skew
  / poor-scan cells. (c) Defer until a prospect's scans demand it.
- **Recommended:** (c) — defer. The failure mode is safe, hosted
  OCR is off anyway (FR-26), and a pre-pass is real image-processing
  work with its own eval burden; build it when a prospect's scans
  demand it, not speculatively.
- **Tradeoffs:** (b) widens the readable set but adds a preprocessing
  step whose own failure modes (over-rotation, upscaling artefacts)
  need eval coverage; (a)/(c) cost nothing and keep skewed scans
  as manual-entry exceptions.
- **Cost:** $0 for the decision; (b) is a scoped engineering change
  + eval re-run.

### FR-38 — Admin-role scope: intended policy or over-permissive? (P13 legal review)

- **What you must decide:** is the admin role's current scope
  the intended policy, or is it over-permissive and in need of
  narrowing? The API truth (verified in candidate code,
  `services/exceptions.py:147-148, :214`): an admin may approve
  any PKR total (the approval-limit check is `role != "admin"`),
  reject any exception (the guards gate APPROVE only), upload /
  correct / rematch / read / download / export, post an invoice,
  and change matching tolerances (admin-only `PUT /settings`).
  The one limit that DOES bind admin: an admin cannot approve a
  foreign-currency invoice. Earlier docs overstated admin as
  "review-only" — that was wrong and is corrected in the Phase 13
  legal review.
- **Why it matters:** if the breadth is intended, nothing changes
  and the docs now state it honestly. If it is over-permissive,
  the next admin membership created inherits the full scope —
  including approving any PKR total and changing the matching
  tolerances that decide what counts as a match. No admin
  membership exists on hosted today, so nothing is exercised
  there yet; the decision is about the scope that will apply
  when the first admin is created.
- **Options:** (a) Intended policy — admin keeps the current
  scope; docs state it. (b) Narrow it — say which powers to
  remove (e.g. approval above a limit, tolerance changes, or
  posting), and whether narrowing applies to all admins or a
  new restricted admin role is needed. (c) Defer — keep the
  scope, revisit before the first admin membership is created.
- **Update (Preflight, Wave 4, 2026-11-23):** §11 (217 focused
  tests, `work/preflight-sec` @ `550c480`) re-verified the scope in
  code and **recommends (C) — defer new Admin memberships until
  this decision is made** (interim safety rule, recorded as gap
  N-16). That is a recommendation, not a decision: no Admin
  membership exists hosted yet, and none may be created until you
  answer. The 0 hits for FR-38 in the register on `ae0e757` were a
  register gap, now closed by this entry + N-16.
- **Recommended:** (a) or (c) — the scope is coherent for a
  two-person pilot (the founder is the admin), and narrowing
  before any admin exists is speculative. Do not pick (b)
  without naming the powers to remove. (§11's own recommendation
  is (C) as the interim rule — i.e. defer the first Admin
  membership until this is decided.)
- **Tradeoffs:** (a) accepts that one role holds every power
  except foreign-currency approval; (b) is a code + test change
  with its own verification gate.
- **Cost:** $0 for the decision; (b) is a scoped engineering
  change + full-suite re-run.
- **Product impact:** none until the first admin membership is
  created; then the decided scope applies.
- **Engineering follow-up:** if (a)/(c), record the decision in
  `PLAN.md` and keep the corrected docs. If (b), implement the
  narrowing with tests on a branch — it rides a later release,
  not this one.
- **Exact next step:** reply "(a) intended", "(b) narrow: <powers
  to remove>", or "(c) defer until first admin".
- **Reply with:** `FR-38: (a) admin scope intended as-is` (or
  `FR-38: (b) narrow admin: <powers>` / `FR-38: (c) defer until
  first admin`).
- **Product impact:** none until implemented; skewed scans keep
  failing safe to exceptions.
- **Engineering follow-up:** only after your approval: implement the
  pre-pass + re-run the skew/poor-scan eval cells + record the new
  recall figures.
- **Exact next step:** reply "(a)", "(b)", or "(c) defer".
- **Reply with:** `FR-37: (c) defer deskew pre-pass until a prospect's scans demand it`.

### FR-39 — Hosted migration authorization: pick the application channel for BOTH release migrations (D-9 / N-14)

- **Update (Production pilot release, 2026-11-24): both-migrations scope GIVEN + EXECUTED — CLOSED for the release migrations.** GIVEN in the final release authorization 2026-11-24 17:58 PKT; `20261123120000` + `20261123120001` applied hosted as ONE atomic transaction via the SQL Editor at 18:45 PKT; ledger 7 → 9 rows, both filenames present, duplicates 0, both proacls exactly `{postgres, service_role, ap_invoice_app}`, privilege matrix verified, migration `02` NOT re-applied; `/health` reads `schema_version: 20261123120002_auth_user_by_id_revoke_anon.sql` (execution ledger, Gate 3). **Never re-apply migrations `00` / `01` / `02` hosted.** What remains open is only the channel choice for FUTURE migrations (decision-package item 3.1; §1A A-3). The "still open" lines below are the pre-release record and are superseded for the release scope.
- **Update (Post-hotfix milestone, 2026-11-24): Path H scope GIVEN + executed.**
  `FR-39 (Path H scope): authorize applying ONLY
  20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor,
  with proacl re-check` — GIVEN 2026-11-24 ~06:29 PKT; `02` applied hosted
  ~06:32–06:36 PKT and verified ~06:36–06:38 PKT. **The both-migrations
  scope (`00` + `01`) is still open** — no channel authorization for it has
  been given, and neither file is applied hosted. Hosted ledger is now 7 rows
  (6 + `02`); the "6 migrations applied" figure in the body below is the
  2026-11-23 read-only check. Full record:
  `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.
- **What you must decide:** which channel applies the two release
  migrations to the hosted project `ap-invoice-pilot`, and authorize
  that application — as a decision SEPARATE from FR-02 (deployment
  approval), FR-01 (backup), and FR-05 (hold lift). The two files,
  in order, with checksums (verify with `sha256sum` before applying):
  (1) `supabase/migrations/20261123120000_decider_membership_lookup.sql`,
  sha256 `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a`
  (44 lines; creates SECURITY DEFINER `membership_for_user`);
  (2) `supabase/migrations/20261123120001_membership_lookup_revoke_anon.sql`,
  sha256 `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`
  (38 lines; revokes anon + authenticated EXECUTE on that function).
  File 2 must NEVER be applied before file 1, and neither file may be
  edited — `20261123120000` is byte-identical to the P6-01 file
  (sha256 `3964d3cf…` verified by Gate B).
- **Why it matters:** until a channel was picked, NEITHER migration could
  be applied hosted — so the P6-01 fix could not reach production and the
  N-12 fix could not either. The release scope is now decided and executed
  (Option A, SQL Editor, 2026-11-24 18:45 PKT — see the closure update at
  the top of this entry); the channel choice for FUTURE migrations is
  undecided (Gate B D-9, residual). And the new backend REQUIRES both migrations
  first: without them every ERP post 500s (the posting re-check calls
  `membership_for_user`, which did not exist hosted before the release).
  For the release migrations the channel was Option A (Supabase SQL Editor),
  which works as written today; Option B (`validate-hosted-supabase.sh`
  apply mode) is BLOCKED by a local-dev-only stub; `db-migrate.sh`
  must NEVER be used against hosted (hardcoded `127.0.0.1`, local
  databases, local superuser password). Hosted state verified
  read-only 2026-11-23: 6 migrations applied (all 2026-11-15
  13:16–13:17 UTC); `20261114130000_auth_stub.sql` correctly NOT
  applied; `membership_for_user` does not exist hosted yet.
- **Options:** (a) **Option A — Supabase SQL Editor (RECOMMENDED):**
  paste each file's entire contents (sha256-verified) into the
  dashboard SQL Editor as `postgres`, in order, then record both
  files in `public.schema_migrations` by hand (the editor does not
  do this automatically) — full steps in
  `docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md` §3/§6.
  (b) Option B — fix `validate-hosted-supabase.sh` apply mode first
  (remove the local-dev-only stub, re-verify the scripted path on a
  scratch target), then use it. (c) Defer — the release cannot deploy
  (the backend would 500 on ERP posts) and the P6-01 fix stays
  unshipped.
- **Recommended:** (a). It is the only channel that works as written
  today; (b) is a real engineering step with its own verification and
  should not hold the release hostage if (a) is acceptable.
- **Tradeoffs:** (a) is manual (paste + hand-recorded tracker rows)
  and needs the founder's dashboard (or an explicitly authorized
  operator session) — a typo in the tracker row breaks `/health`'s
  schema_version read. (b) is scripted and repeatable but does not
  exist yet. Either way the application is a hosted write — it needs
  this authorization, not just FR-02.
- **Cost:** $0.
- **Product impact:** after application + verification, the hosted
  database carries both functions and the new backend can post.
  Before it, deploying the FR-02 tree would break ERP posting.
- **Engineering follow-up:** apply in order via the chosen channel;
  verify sha256 before and after; verify the hosted proacl after
  application (must be `{postgres, ap_invoice_app, service_role}`
  — no `anon`, no `authenticated`); verify `/health` reports
  `20261123120001_membership_lookup_revoke_anon.sql`; record both
  files in `public.schema_migrations`; record the result (date,
  channel, proacl, health read) in `PLAN.md` and the execution
  ledger. If the proacl check fails, STOP — do not deploy.
- **Exact next step:** reply with the channel letter and
  "authorize applying both migrations hosted, in order, with the
  proacl re-check".
- **Reply with:** `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check` (or `FR-39: (b) fix apply mode first, then authorize` / `FR-39: defer`).

### FR-40 — Authorize the corrective migration for the live `auth_user_by_id` oracle (G-B2 / N-13)

- **Update (Post-hotfix milestone, 2026-11-24): the apply-hosted half is
  DONE.** FR-41 (a) GIVEN 2026-11-24 ~06:29 PKT; migration `20261123120002`
  applied hosted ~06:32–06:36 PKT; parent re-verified read-only ~06:36–06:38
  PKT — proacl `{postgres, service_role, ap_invoice_app}`, ledger 7 rows
  incl. `02`, `/health` still `v1+v2-applied`, counts unchanged, approver
  smoke passed. **G-B2 CLOSED; N-13 CLOSED.** The "NOT YET AUTHORIZED"
  split ruling below is superseded for the apply half; the prepare half
  (APPROVED 2026-11-23 20:28) stands as recorded. Full record:
  `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.
- **Founder ruling (2026-11-23 20:28 PKT, recorded verbatim from the
  Security-first final completion master directive): prepare the
  security correction locally = APPROVED; apply the correction to
  hosted Supabase = NOT YET AUTHORIZED.** This entry is therefore
  SPLIT: the **prepare-locally half is APPROVED** (the hotfix
  workstream `work/fr40-hotfix` builds the migration + registration +
  regression test locally, with its own verification gate — no hosted
  change, no merge, no deploy). The **apply-hosted half is NOT YET
  AUTHORIZED** and is now the separate decision **FR-41** below — it
  must not be treated as approved by this entry, and it must not be
  bundled into FR-02 (general release), FR-39 (channel choice), or
  FR-05 (hold lift). The options below are annotated to reflect the
  split; option (a)'s "apply hosted" leg now lives in FR-41.

- **What you must decide:** authorize engineering to BUILD (and then,
  via FR-39's channel, APPLY hosted) a corrective migration that
  revokes `anon` + `authenticated` EXECUTE on the SECURITY DEFINER
  function `auth_user_by_id` — a separate founder-authorized step,
  per Gate B. Building it without this authorization would pre-empt
  your call; not building it leaves a live oracle open.
- **Why it matters:** the sibling function `auth_user_by_id`
  (migration `20261115130000`, on `main` since 2026-11-15) ALREADY
  carries `anon` + `authenticated` EXECUTE on the hosted pilot today
  — proacl verified read-only 2026-11-23:
  `{postgres=X, anon=X, authenticated=X, service_role=X,
  ap_invoice_app=X}`. Its file revokes only from PUBLIC and grants
  only to `ap_invoice_app` — the same pattern as N-12. Through
  PostgREST RPC, an unauthenticated caller can pass any user UUID
  and receive that user's `(id, email)` — an id/email oracle over
  `auth.users`, bypassing the deliberate "no SELECT on `auth.users`
  for the app role" design. (`auth_user_credential`, which returns
  `password_hash`, does NOT exist hosted — its creation is guarded
  on the stub-only `password_hash` column — so no credential oracle
  exists.) The §11 review's "no HIGH-confidence vulnerability"
  verdict does NOT cover this surface: its F-14 row took the
  revoke-from-PUBLIC at face value and never checked the hosted
  proacl. User UUIDs + emails are the keys to targeted phishing and
  to the N-12 oracle's pair inputs.
- **Options:** (a) Authorize the corrective migration: a new guarded
  revoke migration (same pattern as `20261123120001` — revoke
  `anon` + `authenticated`, keep `postgres` / `ap_invoice_app` /
  `service_role`), registered in all four migration lists, with a
  regression test mirroring Gate B test 10; then apply hosted via
  the FR-39 channel and re-check the hosted proacl (must be
  `{postgres, ap_invoice_app, service_role}`). **— SPLIT 2026-11-23:
  the build leg of (a) is APPROVED (see the ruling above); the apply-hosted
  leg of (a) is now FR-41 and is NOT YET AUTHORIZED.** (b) Authorize the
  build but defer the hosted application (oracle stays live until
  the application is separately authorized). (c) Decline — the
  oracle stays live; record the accepted risk with a date.
- **Recommended:** (a). The fix shape is specified, the test pattern
  exists, and the exposure is live — not theoretical.
- **Tradeoffs:** (a) is a small scoped change (one migration + test)
  with its own verification gate; it rides a LATER release, not
  this one (adding it to `60e6e4e` would invalidate the Gate D
  rollback proof and the Gate G confirmation battery). (c) costs
  nothing and leaves an unauthenticated oracle on the pilot.
- **Cost:** $0.
- **Product impact:** none until applied; after application, anonymous
  PostgREST RPC calls to `auth_user_by_id` fail (they should never
  have succeeded — the app role calls it server-side only).
- **Engineering follow-up:** only after (a): build the migration +
  registration + test on a branch; run the Gate B-style red/green
  (simulated hosted grants → migration → ACL
  `{postgres, ap_invoice_app, service_role}`); apply hosted via the
  FR-39 channel; hosted proacl read-back; record in `PLAN.md` and
  the ledger. The hosted application itself is a hosted write —
  it needs the FR-39 channel authorization as well as this one.
- **Exact next step:** the prepare half is APPROVED — no reply needed
  for it. The still-open apply-hosted half is FR-41 below; reply there.
  (Historical reply line, now superseded by the split: "(a) authorize
  the G-B2 corrective migration".)
- **Reply with:** `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` (see FR-41 below).

### FR-41 — Authorize applying the prepared FR-40 corrective migration hosted, as a STANDALONE security hotfix (G-B2 / N-13) — CLOSED (Post-hotfix milestone, 2026-11-24)

- **Status: CLOSED, no founder reply needed.** Option (a) GIVEN 2026-11-24
  ~06:29 PKT — `FR-41: (a) authorize applying the prepared FR-40 hotfix for
  auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` —
  and EXECUTED ~06:32–06:36 PKT: migration `20261123120002` applied hosted
  via SQL Editor (Option A, runbook §H3), "Success. No rows returned",
  tracking INSERT done; parent independently re-verified read-only
  ~06:36–06:38 PKT (runbook §H4 steps 1–6 all pass — proacl
  `{postgres, service_role, ap_invoice_app}`, ledger 7 rows incl. `02`,
  `/health` still `v1+v2-applied`, counts unchanged 24 / 15 / 9 open / 6 / 2 /
  81, approver smoke passed). **G-B2 CLOSED; N-13 CLOSED.** FR-41 (b) was NOT
  given. This entry is kept as the record; do not re-ask it. Full record:
  `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.
- **What you must decide:** whether to apply the FR-40 corrective
  migration — the guarded revoke of `anon` + `authenticated` EXECUTE
  on `auth_user_by_id`, prepared locally on `work/fr40-hotfix` under
  the FR-40 approval of 2026-11-23 20:28 — to the hosted project
  `ap-invoice-pilot`, as a **standalone security hotfix**. This is a
  SEPARATE decision from FR-40 (which authorized only the local
  preparation), from FR-02 (the general release of `60e6e4e` — the
  hotfix must NOT be bundled into it, and approving it does not
  approve the release), from FR-39 (which only picks the channel —
  the channel choice does not itself authorize this application),
  and from FR-05 (lifting the financial-action hold — this hotfix
  changes no financial data and lifts nothing).
- **Why it matters:** the oracle is LIVE on the hosted pilot today:
  `auth_user_by_id` carries `anon` + `authenticated` EXECUTE
  (proacl verified read-only 2026-11-23:
  `{postgres=X, anon=X, authenticated=X, service_role=X,
  ap_invoice_app=X}`). Any unauthenticated internet caller can pass
  any user UUID to PostgREST RPC and receive that user's `(id,
  email)` — an id/email oracle over `auth.users`. User UUIDs + emails
  are the keys to targeted phishing and to the N-12 oracle's pair
  inputs. Every day without the hotfix, the exposure continues; the
  fix itself is one guarded migration with a regression test and a
  post-application proacl re-check.
- **Options:** (a) **Authorize the standalone hotfix application:**
  apply the prepared migration hosted via the FR-39 channel, in the
  exact form verified on `work/fr40-hotfix` (sha256-verified, no
  edits), then re-check the hosted proacl (must be `{postgres,
  ap_invoice_app, service_role}` — no `anon`, no `authenticated`)
  and verify `/health` still reports healthy. (b) Authorize the
  application only together with the FR-02 release (the oracle stays
  live until the release deploys — the release itself is still on
  hold, so this defers the fix indefinitely). (c) Decline the hosted
  application — the oracle stays live; record the accepted risk with
  a date.
- **Recommended:** (a). The hotfix is the smallest possible hosted
  change that closes a live exposure; it is independently verifiable
  (proacl read-back) and independently reversible (re-grant, or a
  compensating revoke migration); it touches no application code, no
  financial data, and no other migration. Bundling it into the
  general release (b) couples a security fix to a release that is on
  hold for unrelated reasons.
- **Tradeoffs:** (a) is a hosted write — it needs this authorization
  plus the FR-39 channel; the application session must run as
  `postgres` (founder-held dashboard/credentials; agents do not
  hold them). If the post-application proacl check fails, STOP — do
  not deploy anything on top of it. (b) costs nothing now and leaves
  the oracle live for as long as the release is held. (c) costs
  nothing and leaves the oracle live indefinitely.
- **Cost:** $0.
- **Product impact:** none on the application: anonymous PostgREST RPC
  calls to `auth_user_by_id` fail after application (they should
  never have succeeded — the app role calls it server-side only, as
  `ap_invoice_app`, and is unaffected by the revoke). No invoice,
  approval, or audit data changes.
- **Engineering follow-up:** only after (a): confirm the prepared
  migration on `work/fr40-hotfix` (sha256, registration in all four
  lists, regression test green with red/green demonstrated); apply
  hosted via the FR-39 channel; hosted proacl read-back; `/health`
  check; record the result (date, channel, proacl, health read) in
  `PLAN.md` and the execution ledger. The application must NOT be
  folded into the `60e6e4e` release tree or its rollback proof.
- **Exact next step:** reply with the option letter and
  "authorize applying the prepared FR-40 hotfix hosted, via the FR-39
  channel, with proacl re-check" (or "(b) with the FR-02 release" /
  "(c) decline, accepted risk").
- **Reply with:** `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` (or `FR-41: (b) with the FR-02 release` / `FR-41: (c) decline, accepted risk`).

---

## §3 — Decided (do not re-ask)
---

## §3 — Decided (do not re-ask)

| # | Decision | Ruling | Evidence |
|---|---|---|---|
| D-01 | OPEN-1: approved-invoice correction semantics | **DECIDED 2026-11-22 — Option A: approved invoices are TERMINAL for direct corrections.** Corrections and rematching of approved invoices return a controlled 409 (`INVOICE_TERMINAL`); figures, approval, and audit trail stay exactly as they were; no Admin bypass. Corrections still work for unapproved invoices. Implemented on `rc/27pct-code-candidate-a` @ `8dcb9a9` (full `8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`); full battery green (API 346/3/0, web 137/137, E2E 46/46, Docker green); 9-path mutation audit; ADR-0008. The (b) alternative (correctable with re-approval) is recorded as rejected in ADR-0008. The FUTURE workflow is FR-09 — a new decision, not a re-ask. | `FOUNDER_ACTION_PLAN.md` §1/§11; `REMAINING_GATES.md` OPEN-1; `FINAL_RELEASE_CANDIDATE_PACKAGE.md` Candidate 1A; `docs/adr/0008-approved-invoices-terminal.md` |
| D-02 | Live probe of INV-2026-207 | **DECIDED 2026-11-19 — live probe DECLINED.** Evidence instead: safe local reproduction with the exact hosted figures (403 for approver + admin) + read-only hosted inspection (still open/undecided, denominators unchanged). Do not re-ask the probe. The *disposition* of the invoice is still open — FR-14. | `REMAINING_GATES.md` G-2; `FOUNDER_ACTION_PLAN.md` §8/§11 |
| D-03 | GitHub upgrade for branch protection (D-08) | **DECIDED 2026-11-21 — upgrade DECLINED** (in the release approval). Branch protection / blocking required checks are unavailable on a free private repo (403). The procedural substitute is in force and worked for RC-2/RC-3: every release package must cite its check results. Revisit only if you re-open it (public repo vs Pro upgrade). | `REMAINING_GATES.md` M-6; `GAP_MATRIX_27_PERCENT.md` D-08; `FOUNDER_ACTION_PLAN.md` §11 |
| D-04 | Hosted financial-action hold | **DECIDED — hold is IN FORCE.** It is lifted only by your explicit statement, after verification (FR-05) — not by any percentage, battery, or merge. G-1 passed 2026-11-19; the hold did not lift with it. | `REMAINING_GATES.md` G-5; `FOUNDER_ACTION_PLAN.md` §11 |
| D-05 | `docs/validation-kit` branch | **DECIDED — stays unmerged.** The kit is used from its branch. Not a release candidate; do not merge it as part of FR-03. | `REMAINING_GATES.md` ("What is NOT a gate") |
| D-06 | Rollback targets for the Final 21% release | **DECIDED 2026-11-23 — COORDINATOR RULING (not a founder ruling).** Rollback targets are the RC-3 production deploys: Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`, Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. The pre-RC-3 deploys named in the Phase 5 brief (Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952`, Render `dep-dbvgqaks728c73e54bb0` @ `e79a952`) are RC-3's own rollback targets; rolling this release back to them would also undo RC-3. Do NOT re-open this. | Phase 5 `docs/project/RELEASE_PROCEDURE_21PCT.md` §2.3/§2.4 (D-8); `FINAL_RELEASE_APPROVAL_PACKAGE.md` rollback table; `RELEASE_CHECKLIST.md` §5 |

---

## §4 — Duplicates merged into this register

| Source items | Merged into | Reason |
|---|---|---|
| D-03 (GAP) = C-1 + C-2 (gates) = policy-paper decisions 1–8 = FD-P0-4 | FR-06 (currency/FX + limits + multi-tax), FR-07 (credit/debit notes), FR-08 (remaining 5 policy decisions) | One GAP item covered three decision areas; split by answerability, not duplicated |
| D-10 (GAP) = FD-P0-2 = K-1 + K-2 (P0 audit) | FR-16 | Same session-token exposure class, one architecture decision |
| D-11 (GAP) = C-9 (gates) = E-07 (GitHub schedule reliability) | FR-22 | Same monitoring remedy, three labels |
| D-14 (GAP) = C-7 (gates) | FR-21 | Same notification confirmation |
| D-13 (GAP) = C-10 (gates) | FR-23 | Same old-service fate |
| D-12 (GAP) = C-8 (gates) | FR-20 | Same 2FA item |
| D-16 (GAP) = E-06 (scratch slot) | FR-04 (with FR-01 as its dependent) | Same slot/Pro question; kept separate from FR-01 because it is a spend decision |
| D-02 (GAP) = G-3 (gates) | FR-01 (recovery acceptance criteria folded in from `RECOVERY_SPEC.md` §5 + `RESTORE_VERIFICATION.md`) | Same backup gate; criteria were scattered across two docs |
| D-05 (GAP) = C-4 (gates) | FR-10 (DPA/privacy/retention/deletion/counsel/subprocessors/notification terms in one entry) | One pilot-terms gate with four documents + three cross-cutting choices |
| D-04 (GAP) = C-3 (gates) | FR-11 (price + paid-pilot commercial terms together) | Price and pilot terms are decided in the same conversation; the pricing comparison and the pilot preparation doc overlap |
| D-06 (GAP) = G-2 disposition half | FR-14 (disposition only — the probe half is decided, §3 D-02) | The GAP item conflated the probe (decided) with the disposition (open); split |
| D-07 (GAP) = M-5 (gates) | FR-02 (code `df333b8`, pending Phase 14 re-confirmation) + FR-03 (docs `9b80d9f` + vehicle + C-01 + C-04) | One approval item per candidate — never a bundled approval; FR-02's head moved from `d17a9c7` to `df333b8` in this update, FR-03 unchanged |
| D-01 (GAP) = G-5 (gates) | FR-05 (lift decision; the in-force status is decided, §3 D-04) | Same hold, two aspects (current state vs lift) |
| D-15 (GAP) = G-4 (gates) | FR-19 | Same hosted check |
| D-09 (GAP) | FR-18 | No duplicate found; carried over whole |
| FD-P0-1 | FR-15 | No duplicate found; carried over whole |
| FD-P0-3 | FR-17 | No duplicate found; carried over whole |
| Coverage gates (stages 2–3) = C-09 | FR-24 (with S-01 + S-09) | Same policy question; the two DOCS items are small founder calls bundled for one reply |
| P1 R1 / R3 / R5 | FR-25 | Three follow-ups needing founder/coordinator assignment in one entry |
| E-01 = C-5; E-03 = C-6 | FR-13; FR-12 | Same interview / ERP items under two labels |
| E-05; E-08 | FR-26; FR-27 (onboarding criteria added — no prior single owner) | Carried over whole; FR-27 is new as a consolidated checklist |
| Security-disclosure route (P3 log) | FR-28 | No prior register owner; added so it is not lost |
| C-14 explainer checkpoint | FR-29 | No prior register owner; added so it is not lost |
| P1 F1 follow-up | Closed with OPEN-1 (§3 D-01) | The follow-up was the OPEN-1 conflict itself |
| P7 idempotency-key policy (N-06 / O-1) | FR-30 (FR-P7-01) | Storage verified already in `erp_postings`; the open part is policy (retention + UI retry), not storage |
| P7 retry semantics (C-07) | FR-31 | Semantics verified in code; the ratification is the decision — split from FR-08(5) so it is answerable on its own |
| P6 repaired-PO follow-ups (F-1, F-2) | FR-32 (vendor leg); FR-33 (repaired-PO signal) | Two follow-ups from one six-check verdict, split by answerability (matching change vs evidence change) |
| P5 Netlify lock re-verification | FR-34 | Was a pre-merge step inside FR-02; split out so the founder-side check is answerable and recordable on its own |
| P5 hosted smoke acknowledgment | FR-35 | Was a step inside the FR-02 smoke procedure; split out so the disclosed side effect gets its own acknowledgment |
| Discount support (policy paper §8) | FR-36 | Previously unowned in the register — the policy paper's discount section had no FR number |
| Rotated/skewed documents (OCR eval skew cell) | FR-37 | Previously unowned in the register — the eval finding had no FR number |
| `rc/27pct-code-candidate` @ `031c68d` | Superseded by `8dcb9a9` — do not merge | Listed in §5 |
| D-9 (GAP — hosted migration channel, N-14) | FR-39 | Gate B found the channel undecided (Option A works as written, Option B blocked by a local-dev-only stub); split out as its own decision so it is never bundled into FR-02 |
| G-B2 `auth_user_by_id` oracle (N-13) | FR-40 | Gate B found the live hosted oracle; the corrective migration is a separate founder-authorized step, not part of Gate B |
| FR-40 apply-hosted half (G-B2 / N-13) | FR-41 (NEW, FR-40 GAPS initial pass) | Founder's 2026-11-23 20:28 ruling approved preparing the correction locally but NOT applying it hosted; the hosted application is a separate decision so it is never bundled into FR-02 (general release), FR-39 (channel), or FR-05 (hold lift) |
| G-01 monitoring-value correction | Recorded fact, §6 — NOT a decision | The fix is already in the canonical tree (`60db429`); nothing for the founder to approve |

---

## §5 — Superseded / dropped (nothing dropped silently)

| Item | Status | Reason |
|---|---|---|
| Code candidate `rc/27pct-code-candidate` @ `031c68d` | **Superseded — do not merge** | OPEN-1 was resolved on the child branch `8dcb9a9`; merge that instead (FR-02) |
| Code candidate `work/24pct-c11e-po-normalization` @ `d17a9c7` | **Superseded as the release candidate — do not approve** | Superseded by the re-resolved combined tree `df333b8` (FR-02); the docker-smoke assertion in the earlier combined tree `53c7d3b` was wrong |
| Code candidate `work/21pct-final-integrated` @ `ae0e757` | **Superseded as the release candidate — do not approve** | Superseded by the canonical tree `60e6e4e` (FR-02, Wave 4): its monitoring allowlist named the superseded post-deploy value (G-01) and it lacks the Gate B registration fixes; Gate G + G2 verified `60e6e4e` instead |
| Docs candidate `work/24pct-docs-integration` @ `9b80d9f` | **Superseded as the docs candidate — do not approve** | Superseded by this branch `work/preflight-final-docs` (FR-03, Wave 4): stale package (names `ae0e757`), stale 89-gap register, stale scorecard weights, stale monitoring/canonical docs |
| Combined tree `53c7d3b` (tree `c18a1ff6…`) | **Superseded — do not approve** | Its merged `docker-smoke.yml` asserted `'v1+v2-applied'` while its `/health` returns a migration filename (P8 finding 1); re-resolved as `df333b8` |
| P2 OCR eval residuals (RapidOCR variant-2, Tesseract `layout_standard-2`, header n=2→n=1) | **RESOLVED (Final 24%)** — no longer an open follow-up | N-07: variant-2 run, `layout_standard-2` re-run, header fixed (see FR-26) |
| OPEN-1 option (b): approved correctable with re-approval | **Rejected alternative** | Founder ruled (a) 2026-11-22; recorded in ADR-0008 |
| D-08 branch protection via GitHub upgrade | **Decided — declined** (§3 D-03) | Founder declined 2026-11-21; procedural substitute in force |
| `docs/validation-kit` merge | **Decided — stays unmerged** (§3 D-05) | Prior decision; used from its branch |
| `netlify.toml` ignore rule | Deferred as a future improvement | Must never suppress real app changes; not a founder decision |
| PR #3 (project assessment) | Stays open and separate | A record, not a release |
| "Re-save the monitoring workflow" as an agent action | Not dropped — moved to FR-22 | Needs founder merge approval (PR) or the founder's toggle |
| R2 upload buffering, R4 422 envelope | Agent follow-ups (§6), not founder decisions | Owners are named in the gates table; no founder call needed |

---

## §6 — Engineering follow-ups needing NO founder decision (recorded so they are not re-asked)

| Item | Owner / acceptance |
|---|---|
| R2 upload buffering (`api/invoices.py`): chunked read / Content-Length pre-check, service check as defence in depth | Owner of `api/invoices.py`; test: oversize rejected with bounded memory + existing oversize test still passes |
| R4 422 envelope (`main.py`): `RequestValidationError` handler mapping to the standard envelope (`VALIDATION_ERROR`) | Owner of `main.py`; test asserting envelope shape + no echoed sentinel values (also C-08) |
| C-05 settings tolerance validation | Agent; range-validate server-side + tests + API.md |
| C-06 audit logging (downloads/exports/failed logins) | Agent; three audit events via `write_audit`, no PII in payloads |
| C-10 ruff format drift (26 files) | Agent; one formatting-only commit + `ruff format --check` in `make lint`/CI; full API suite green after |
| C-11 OCR eval residuals | Agent; score subtotal/currency/PO as fields; duplicate recall on RW set; Tesseract PSM tuning; PRICE_ABOVE_PO recall from 0.5 |
| C-12 stale deploy/ops docs | Agent; fix `render.yaml` (service name, hosting note) + RELEASE_CHECKLIST §6 (API-first order) + release-sequence monitoring note |
| C-13 stale product docs | Agent; focused corrections: PRD/DESIGN hosting + OCR answers, RULES §10, PLAN.md item 1, PROGRESS.md status |
| C-15 upload size check ordering (with R2) | Agent; Content-Length pre-check / capped streaming reader |
| C-16 audit-payload completeness (with B-08) | Agent; add total + currency (+ limit) to `exception_decided` payloads; record that backfill is impossible for past events |
| C-17 `docker-smoke` trigger (web-only) | Agent; (a) run on every push to `main` regardless of paths, or (b) an image-identity check job; record the choice; a web-only test push/merge proves the job runs + CI green |
| P2 OCR residuals | **RESOLVED (Final 24%)** — see §5 | RapidOCR variant-2 run, Tesseract `layout_standard-2` re-run, header fixed (N-07) |
| O-1 `Idempotency-Key` never stored; O-2 login timing oracle (dummy-hash verify); O-3 production `connect-src` lists `http://localhost:8000` | Observations, not vulnerabilities; O-3 folds into FR-17's pass. **Update (Final 21%):** O-1 is RESOLVED as a storage question — keys ARE stored in `erp_postings` (P7 §3); the open part is policy, FR-30. O-2 stays fixed (P6 re-verified). |
| P6-01 admin-post fix (Phase 6) | **IMPLEMENTED — no founder decision.** Migration `20261123120000_decider_membership_lookup.sql` (`membership_for_user` SECURITY DEFINER fn) + `repo.get_membership_for_user()`; admin posting an approver-approved invoice now returns 200 (was 403). 3 new integration tests; full API 469/2/0, web 145/145, E2E security 17/17 on `work/21pct-p6-security` @ `bb61f56`. **Not in the FR-02 tree `df333b8`** — rides a later merge (coordinator call). |
| P7 divergent-replay reconcile + blank-key 400 (Phase 7) | **IMPLEMENTED — no founder decision.** Replay of a stored `posted` row with the invoice still `approved` now flips the invoice + writes the `invoice_posted` event (`"reconciled": true`); whitespace-only `Idempotency-Key` now 400. 7 new tests; full API 470/2/0 on `work/21pct-p7-erp` @ `4b1d819`. **Not in the FR-02 tree `df333b8`** — rides a later merge (coordinator call). Policy halves are FR-30/FR-31. |
| P8 coverage reporting (Phase 8) | **REPORT-ONLY — no founder decision for Stage 1.** Coverage re-measured on `d17a9c7` (API 91.0%, web 84.3% app-only); staged floors proposed, Stage 3 needs FR-24. No workflow file was edited; no blocking gate exists. |
| C-01 / C-04 merges | Founder approvals, but filed under FR-03 (not separate register entries) |
| G-01 monitoring post-deploy value (Gate G) | **RECORDED FACT — no founder decision.** `monitoring.yml` on `4eab8b7` accepted `20261123120000…` as the post-deploy `schema_version`; the Gate B migration made `20261123120001…` the newest file, so the live value failed the probe. Fixed in `60db429` (allowlist now `{v1+v2-applied, 20261123120001…}`; old value REJECTED) and verified live in Gate G2 (ACCEPT/ACCEPT/REJECT). Follow-up owed after the deploy is confirmed live: narrow the allowlist to the filename only. |

---

## §7 — How to answer, and what happens next

1. Reply to each entry with its "Reply with" line (one line is
   enough). Answer in any order; the §1 priority order is the
   suggested order.
2. The coordinator records each ruling with its date in `PLAN.md`
   (and in this register's §3, moved from §2) and opens the
   engineering follow-up on the branch the ruling names.
3. Any approval that names a commit (FR-02, FR-03) is valid only
   for that exact commit — a changed tree needs re-verification
   on the new head before any green claim.
4. Anything you decline is recorded as declined with the date —
   not silently dropped, and not re-asked without new evidence.
5. This register lives at `docs/project/FOUNDER_DECISION_REGISTER.md`
   on branch `work/21pct-p11-register` (from
   `work/24pct-final-deliverables` @ `aea7a3f`; Final 21% Phase 11
   consolidation, 2026-11-23). It is a coordinator-facing
   consolidation, not a customer document:
   it names internal SHAs, service IDs, and draft positions that
   must not be shared outside the team.

**Counts:** 36 open decisions (FR-01–FR-41, FR-02, FR-03, FR-25, FR-34 + FR-41 closed; FR-39 open in residual form only) · 6 decided (§3) ·
36 reconciliation rows (§4) · 13 superseded/dropped with reason (§5).
(FR-34 closure 2026-11-25: −1 open (FR-34 PASSED 2026-11-24 17:50 PKT +
post-publish re-verified); standing re-verification rule carries forward.)
(Production pilot release 2026-11-24: −2 open (FR-02 + FR-03 given +
executed, merges `b421d0d` / `c0ef157`); FR-39 both-migrations scope given +
executed 18:45 PKT, ledger 7 → 9 — release scope closed, residual
future-channel choice stays open.)
(Post-hotfix milestone 2026-11-24: −1 open (FR-41 given + executed, G-B2
closed); FR-39 Path H scope given + executed, both-migrations scope still open.)
(FR-40 GAPS initial pass: +1 open (FR-41, split from FR-40 — FR-40's
prepare half APPROVED 2026-11-23 20:28, apply-hosted half now FR-41);
§1 re-prioritized by actual risk (FR-41/FR-40 first, then FR-39, FR-34,
FR-02, FR-03, FR-01, FR-04, FR-38, FR-05); +1 §4 row (FR-40 → FR-41).)
(Wave 4: +2 open (FR-39, FR-40); +3 §4 rows (D-9→FR-39, G-B2→FR-40,
G-01 recorded fact); +2 §5 rows (`ae0e757`, `9b80d9f` superseded).)
(Correction: the previous counts line said "25 reconciliation rows";
a fresh count of the §4 table finds 32 — 24 pre-existing + 8 added in
this update. The old figure undercounted; nothing was silently added.)
