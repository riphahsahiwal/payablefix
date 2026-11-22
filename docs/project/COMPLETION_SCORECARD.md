# PayableFix — Completion Scorecard

**Date:** 2026-11-22 (recalculated for the "Final 27%" program).
**Update 2026-11-22 ~12:30 PKT (OPEN-1 resolved, Option A):** Areas
1 and 3 moved (+2/+3); overall 75% → 76%; remainder 25% → 24%.
**Base:** `main` @ `23d622d` (RC-3) + the 27% program branches listed in
`MASTER_27_PERCENT_EXECUTION_REPORT.md` §2. **Previous scorecard:**
2026-11-18, base `main` @ `f2ced52`, overall 73%.
**Method:** UNCHANGED from the 2026-11-18 scorecard — the same 12 areas
scored 0–100 from the evidence in the master report; the same weights
summing to 100; the overall is the weighted mean. Scores describe the
**branch state** (code that exists and passes tests). Deployment is 0
for all new work. Nothing in this program was merged or deployed.

## Readiness is not permission

Read this scorecard as a measure of **software completeness on
branches**, not as authorization to handle real invoices. A
percentage here never grants operational permission: no score,
however high, authorizes real customer data, real money, real
ERP posting, or real invoices. Permission is a separate ladder,
granted only by explicit founder decisions, and it is currently
**not granted**:

1. **OPEN-1 ruling** — the founder decides whether an approved invoice
   is terminal or correctable with re-approval
   (`MASTER_27_PERCENT_EXECUTION_REPORT.md` §23). Until it is ruled
   on, the code candidate is not green.
2. **Release decision** — the founder approves a merge naming the exact
   commit (docs candidate `0b51182` is green now; the code candidate
   only after OPEN-1 is resolved and re-verified), then the merge order
   in `FINAL_RELEASE_CANDIDATE_PACKAGE.md`.
3. **Deployment + hosted verification** — Render first, then
   Netlify; the production smoke checks pass; the hosted
   financial-action hold is lifted only after verification.
4. **Recovery gate (binary)** — first hosted backup authorized
   and executed, RPO/RTO targets set, restore drilled and
   verified on a scratch target. Until this gate is met,
   real-customer readiness for real financial data is
   effectively **0**, whatever the 65% below says. (A local
   synthetic restore drill PASSED in this program — P1 — but a
   local drill is never a hosted restore.)
5. **Hosted session-expiry verification** — before any
   real-data use.
6. **Currency policy + credit-note workflow** — founder-specified;
   foreign-currency and zero/negative totals stay fail-closed
   until then.
7. **Pilot terms** — DPA, privacy, retention and deletion terms
   for the first real pilot; price set by the founder.

Until every rung is met, the demo stays synthetic-only, two
pilot users, mock ERP, and the hosted financial-action hold
stays in force. The "real-customer readiness" figure below is
**software completeness only** — it answers "how much of the
software exists", never "may it touch real invoices".

## How scores moved — the rule

A score moves ONLY where the evidence in this program supports it.
Founder/customer-gated items stay unmoved. No percentage was moved
toward 100% for presentation. Six areas moved; six did not. Every
move names its evidence (workstream log / candidate record / log file)
in the table below; the full evidence is in
`MASTER_27_PERCENT_EXECUTION_REPORT.md` §§13–20.

| # | Area | Weight | Before (2026-11-18) | Now (2026-11-22) | What the score rests on |
|---|---|---|---|---|---|
| 1 | Financial security | 15 | 88 | **90** | +2 (2026-11-22, OPEN-1 resolved). The conflict that cancelled P0's gains is gone: founder ruling Option A (approved terminal, 2026-11-22); P0's D-1/D-2/D-3/D-4 fixes + 22 adversarial tests + 4 new Option A tests, full API **346/3/0** on `rc/27pct-code-candidate-a` @ `8dcb9a9`, E2E 46/46, state-invariance proven by direct DB read-back (row byte-identical, approvals intact, no `invoice_fields_updated`). Capped: nonce-CSP not implemented (FD-P0-3); no JWT revocation; hosted session expiry unverified. |
| 2 | Authentication & sessions | 10 | 72 | **72** | No move. No HttpOnly/SSR, no JWT revocation, hosted session expiry unverified (B-01). P0's header E2E spec (6 passed incl. setup) is verification, not new capability. |
| 3 | Matching & exception workflows | 10 | 85 | **88** | +3 (2026-11-22, OPEN-1 resolved). Approved-correction semantics decided (Option A) and verified green — the workflow is no longer contradictory on the merged tree. P1's `FOR UPDATE` locks + terminal guard + P2's 5 frontend fixes + E2E 46/46 + a 9-path mutation audit (every path blocks with 409 or provably cannot alter an approved invoice). Capped: no genuine-correction workflow exists yet (future work, needs founder policy + fresh authorization); R1 race unfixed. |
| 4 | OCR & extraction | 8 | 82 | **82** | No move. P2's new 27pct eval confirms quality on a new dataset (Tesseract 34/34, fields 0.903; RapidOCR 17/17 variant-1, fields 0.941; 0 false auto-approvals both engines) but changes no capability; RapidOCR variant-2 unrun; hosted OCR still disabled; PR #8 still unmerged. |
| 5 | ERP & posting | 8 | 75 | **78** | +3. P1 F2: failed-post recording (`erp_postings` failed row + `invoice_posting_failed` audit event), 502 `ERP_POSTING_FAILED`, same-key retry, permanent-failure guard, advisory lock; V1 deadlock fixed; 6 new tests pass; full API 322/1/3 on `work/27pct-p1-reliability` @ `f95a841` (the 1 is a deleted scratch probe). Capped: no real provider, no adapter timeouts, no reconciliation, R1/R3 open. |
| 6 | Database, RLS & audit | 10 | 88 | **88** | No move. P1's locks + local drill are reliability, not RLS/audit; B-03 (bucket flag), B-04 (`/health` heuristic), B-08/C-16 (audit payloads lack decision-time total/currency) untouched. |
| 7 | Testing & verification | 10 | 80 | **84** | +4. Suite 274 → 317 tests (DOCS coverage run, 314/3/0, TOTAL 89%); API 336/3/0 on P0's branch; adversarial file 22/22; OCR eval both legs complete; local restore drill PASS (exit 0); E2E 46/46 on the code candidate, 39/39 on the docs candidate. Capped: coverage flat at 89%; no gate; OPEN-1 fails on the merged tree. |
| 8 | CI & DevOps | 5 | 78 | **79** | +1. P1 added 5 trigger paths to `docker-smoke.yml`; both candidates passed the local Docker gate (buildah). Capped: the trigger edit is parse-validated only (no CI run exists — branch pushes run no workflow); web-only releases still trigger no Docker evidence. |
| 9 | Backup & recovery | 10 | 25 | **35** | +10. Local restore drill PASSED (exit 0, scratch DB `ap_invoice_restore_drill`, audit chain intact for both tenants) + `scripts/restore-drill.sh` + `docs/recovery/` spec, verification doc, gap register. Capped hard: hosted backup still NOT implemented; the binary gate is still unmet, so effective real-data readiness stays 0. |
| 10 | Operations & monitoring | 5 | 70 | **70** | No move. P3's 10 ops docs improve documentation of monitoring, not monitoring itself; B-05/D-11/D-14 open; no fresh slot data. |
| 11 | Documentation & dev readiness | 4 | 85 | **90** | +5. P3: 39 files (+4,184 lines: 10 ops, 18 compliance, 9 commercial, 1 demo, 1 log); DOCS: 6 core docs reconciled to RC-3, ADRs 0001–0004 restored + 0007 new; INT-2: 65-file green docs candidate (docs-only guard PASS). Capped: unmerged; C-13 product docs, `DEPLOYMENT.md`, `render.yaml` still stale. |
| 12 | Customer validation & commercial | 5 | 30 | **33** | +3. P3 commercial kit (sales package, pricing models compared, pilot prep, discovery guide, qualification scorecard) + P2 policy paper (8 founder decisions with proposals). Capped: 0 interviews, no price, no pilot, evidence tracker empty — the validation sub-score is unchanged. |

**Weighted overall: 76%.**
(90×15 + 72×10 + 88×10 + 82×8 + 78×8 + 88×10 + 84×10 +
79×5 + 35×10 + 70×5 + 90×4 + 33×5) / 100 = 7,570 / 100 =
75.70. (Was 7,510 / 100 = 75.10 → 75% on 2026-11-22; 7,306 / 100 =
73.06 → 73% on 2026-11-18.)

**Derived figures (same definitions as the 2026-11-18 scorecard):**

- Core software complete: **83%** — mean of areas 1–8:
  (90 + 72 + 88 + 82 + 78 + 88 + 84 + 79) / 8 = 661 / 8 = 82.625.
  (Was 656 / 8 = 82.0% on 2026-11-22; 648 / 8 = 81% on 2026-11-18.)
- Full proposed product complete: **76%** — the weighted overall.
- Real-customer readiness: **65%** — weighted mean of the
  gating areas (1, 2, 9, 10, 12):
  (90×15 + 72×10 + 35×10 + 70×5 + 33×5) / 45 = 2,935 / 45 =
  65.22 → 65%. (Was 2,905 / 45 = 64.56 → 65%.) **This is software
  completeness only, not permission** (see "Readiness is not
  permission" above). **Caveat: backup is a binary
  gate (NOT IMPLEMENTED on hosted); until it is met, real-customer
  readiness for real financial data is effectively 0.**
- Path to first paying customer: **58%** — mean of 76, 33,
  and 65: 174 / 3 = 58.0 → 58%. (Was mean of 75, 33, and 65 = 57.67
  → 58%.) The founder's planning estimate was ~60%.

**Remainder: 100 − 76 = 24%.** Split by GAP-class counts among the
51 actionable gaps (B+C+D+E = 51, one fewer than the 52 counted on
2026-11-22 — OPEN-1, a D gap, is now closed; see `GAP_MATRIX_27_PERCENT.md`
and the execution report §6/§21): implementable engineering
(B+C = 28 gaps) 28/51 × 24 ≈ **13 points**; founder authorization
(D = 15 gaps) 15/51 × 24 ≈ **7 points**; real customer evidence
(E = 8 gaps) 8/51 × 24 ≈ **4 points**. 13 + 7 + 4 = 24. This is a
GAP-count approximation, stated as such — it counts gaps, not points —
and it excludes Class F (11 gaps, deferred by design, not part of the
24%).

**Headline measurements behind the scores (all 2026-11-22, local
unless noted):**

- API: 314 passed / 3 skipped / 0 failed with coverage on the DOCS
  branch (TOTAL 89%: 3,039 stmts, 275 missed, 922 branches, 131
  partial); **336 / 3 / 0** on the P0 branch; **342 / 1 / 3** on the
  code candidate (the 1 was OPEN-1); **314 / 3 / 0** on the docs
  candidate (exactly the main baseline); **346 / 3 / 0** on the
  Option A candidate `rc/27pct-code-candidate-a` @ `8dcb9a9`
  (2026-11-22, full suite 942 s, 0 failed — OPEN-1 resolved).
- Web: 129 passed (DOCS branch); **131 / 131** (P0 branch);
  **135 / 135** (P2 branch); **137 / 137** (code candidate and
  Option A candidate); coverage 79.88% statements, 73.38% branches,
  65.61% functions.
- E2E: **46 / 46** on the code candidate and on the Option A
  candidate (single clean run, 19.9 min, no reruns); **39 / 39** on
  the docs candidate (both as the restricted `ap_invoice_app` role).
- OCR: Tesseract 34/34 (fields 0.903, lines 0.840, 1 timeout error);
  RapidOCR 17/17 variant-1 (fields 0.941, lines 0.815); false
  auto-approval 0.0 on both engines.
- Restore: local synthetic drill PASSED (exit 0); hosted backup NOT
  implemented.
- Spend: **$0**. Nothing merged, nothing deployed.
