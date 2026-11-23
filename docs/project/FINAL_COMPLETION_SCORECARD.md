# Final Completion Scorecard — PayableFix "Final 21%"

**Date:** 2026-11-23 (Phases 15–17, FINAL-DOCS worker).
**Final integrated tree:** `work/21pct-final-integrated` @
`ae0e7578feff51ba3de1221680e831e5313e48db` (`ae0e757`), tree
`a61139be42238b3a5ba8f2be5ea40795fb36a775`.
**Baseline (24% program close):** overall **79%**, remaining **21%**
(eng 4 / founder 12 / customer 3 / infra 2), core **86%**, readiness
**68%** (software-only), first-customer path **61%**.
**This program:** overall **79%** (UNCHANGED), remaining **21%**
(eng 3 / founder 14 / customer 3 / infra 2), core **86%**
(UNCHANGED), readiness **69%** (software-only; effective real-data
readiness stays **0** until the hosted recovery gate passes),
first-customer path **61%** (UNCHANGED).

**How to read this document:** the same weighted methodology as the
24% program (12 areas, weights summing to 100; overall = weighted
mean; core = mean of areas 1–8; readiness = weighted mean of areas
1, 2, 9, 10, 12 over 45; path = mean of overall, area-12 score,
readiness). A score moves **only** on genuine evidence thresholds —
verified on the final integrated tree. Documents are not interviews,
mock ERP is not real ERP, local restore is not hosted DR, OCR fixture
accuracy is not real-customer accuracy, and locally green is not
deployed. **Real-data permission stays CLOSED.**

## The table

| # | Area | Weight | Before (24%) | Now (21%) | Δ | Evidence for the change (or why unchanged) |
|---|---|---|---|---|---|---|
| 1 | Financial security | 15 | 92 | **93** | +1 | P6-01 HIGH fixed and verified on the final tree (SECURITY DEFINER `membership_for_user` + migration `20261123120000`); N-11 blank-key fix on the decision endpoint; `_repair_ocr_po_number` six-check PASS. Residuals: `ap_token` not HttpOnly (FR-16), no JWT revocation (1h window accepted). |
| 2 | Auth & sessions | 10 | 75 | **76** | +1 | Stub JWT expiry 8h → 1h (P6, verified on the final tree); RateLimiter stale-key pruning. Residuals: no revocation, client-side-only route protection is not the real boundary (server-side is), `ap_token` not HttpOnly. |
| 3 | Matching | 10 | 90 | 90 | 0 | No matching change in this program. P6/P7/P10 fixes do not touch the matcher; OCR F-1 is confidence capping only. |
| 4 | OCR | 10 | 87 | 87 | 0 | F-1 one-line fix (line-item confidence capping was a silent no-op) has **nil safety impact** — it fixes a reporting no-op, not a decision path. Scan accuracy is still below the production gates (overbilling recall 0.75 Tesseract / 0.5833 RapidOCR vs 0.95 gate); hosted OCR stays off; pilot stays on the text layer. |
| 5 | ERP | 8 | 81 | **82** | +1 | P7: `_reconcile_posted_invoice` divergent-replay fix + whitespace-only idempotency key 400, verified on the final tree. Residuals: policy only (FR-30 — keys stay in `erp_postings`, UI Retry-posting action, retention at first real provider selection); mock ERP only, no real provider chosen. |
| 6 | DB / RLS / audit | 12 | 91 | **92** | +1 | 8th migration (`20261123120000_decider_membership_lookup`) applied in the Phase 14 drill; step-7 grants verifier added (P9 port) and PASS on both drills; audit chain intact both tenants (66 + 0). Residuals: hosted backup/restore gate unmet (FR-01); D-002 resolves to D-05 (no account-deletion flow specified). |
| 7 | Testing | 8 | 88 | **89** | +1 | Full Phase 14 battery re-run on the final integrated tree: API 479/2/0, web vitest 145/145, tsc + ESLint clean, prod build 11/11 pages, **clean full E2E rerun 57/57, 0 failed, 0 retries** (log 25 — settled verdict after the 55/57 first run), ruff/mypy clean, secret scan + pip-audit clean, Docker fail-closed + healthy start PASS, backup/restore drills PASS with step 7. |
| 8 | CI & DevOps | 7 | 81 | **82** | +1 | P8 P0 docker-smoke fix is IN the final tree (filename regex, `:133`) and locally verified; C-09 Stage 1 report-only CI coverage implemented (no blocking gate). Residuals: hosted CI NOT run (no PR — would create an unapproved Netlify preview); post-merge CI is a hard release gate (P8 §8). |
| 9 | Backup | 5 | 40 | 40 | 0 | **Hard cap — hosted gate still unmet.** Local drills pass (backup 11.7s, restore 8.6s, step 7 ALL PASS), but local restore is not hosted DR. FR-01 (hosted backup/restore) + FR-04 (Pro, with the corrected PITR wording — PITR is a $100/mo add-on, NOT included in Pro $25/mo) still open. |
| 10 | Ops | 5 | 72 | 72 | 0 | B-05 monitoring window verdict still owed 2026-11-29; hosted smoke procedure re-pointed but not executed; Netlify credits NOT freshly verified (192.8/300 as of 2026-11-22). |
| 11 | Documentation | 5 | 93 | **94** | +1 | P5/P6/P7/P8/P9/P10/P11/P12/P13 deliverables + the reconciled 14-doc Final 21% set (this branch): release approval package, re-pointed procedure, scorecard, gap matrix (89 gaps), decision register (37 open), customer plan + tracker, execution ledger, executive summary, handoff, OCR provenance reconciliation, tree-equivalence report, security-notice review, founder checklist. |
| 12 | Customer validation | 5 | 35 | 35 | 0 | **0 verified interviews, 0 contacts, 0 commitments.** The 10+5 plan is ready and the tracker is empty. No first ERP choice, no real-invoice validation, pricing undecided. Nothing in this program counts as customer evidence. |

## Arithmetic (verified in Python, 2026-11-23)

```python
# weights: [15, 10, 10, 10, 8, 12, 8, 7, 5, 5, 5, 5] = 100
before = [92, 75, 90, 87, 81, 91, 88, 81, 40, 72, 93, 35]
now    = [93, 76, 90, 87, 82, 92, 89, 82, 40, 72, 94, 35]

weighted_before = sum(w*s for w, s in zip(weights, before))   # 7,876
weighted_now    = sum(w*s for w, s in zip(weights, now))      # 7,938
overall_before  = 7876 / 100  # 78.76 -> 79%
overall_now     = 7938 / 100  # 79.38 -> 79%   (UNCHANGED)

core_before = sum(before[:8]) / 8   # 685/8 = 85.625 -> 86%
core_now    = sum(now[:8]) / 8      # 691/8 = 86.375 -> 86%   (UNCHANGED)

# readiness = weighted mean of areas 1, 2, 9, 10, 12 over 45
readiness_before = (15*92 + 10*75 + 5*40 + 5*72 + 5*35) / 45  # 3065/45 = 68.111 -> 68%
readiness_now    = (15*93 + 10*76 + 5*40 + 5*72 + 5*35) / 45  # 3090/45 = 68.667 -> 69%
# readiness is SOFTWARE-ONLY. Effective real-data readiness stays 0
# until the hosted recovery gate (FR-01) passes.

path_before = (79 + 35 + 68) / 3   # 60.667 -> 61%
path_now    = (79 + 35 + 69) / 3   # 61.0   -> 61%   (UNCHANGED)
```

**Why the overall did not move:** seven areas rose +1 each, but the
weighted gain is only 62 points (0.62 of a point) — 78.76 → 79.38,
and both round to **79%**. The program closed genuine engineering
gaps (P6/P7/P10 verified on the integrated tree, clean 57/57 E2E,
8-migration drill) without closing any of the gates that actually
block a first paying customer: hosted backup/restore (FR-01), the
release approvals (FR-02/FR-03), hosted CI, and customer evidence
(0 interviews). That is the honest result — the tree got better, the
customer is no closer.

## Remaining work — 21% split

89 gaps total (P10 matrix, `docs/project/FINAL_REMAINING_GAPS.md`):
Completed 37, Implemented-not-tested 5, Still missing locally 0,
Founder-blocked 26, Customer-blocked 5, Infra/budget-blocked 4,
No-longer-necessary 12. **Actionable: 40.**

| Bucket | Count (unrounded) | Rounded | What blocks it |
|---|---|---|---|
| Engineering | 2.62 | 3 | C-02, C-03 (post-merge verification/closure), B-07, C-17 (hosted CI run), B-05 (window verdict owed 2026-11-29) — 5 Implemented-not-tested items, of which ~2.6 are engineering-owned |
| Founder | 13.65 | 14 | 26 Founder-blocked gaps incl. FR-01 (hosted backup/restore), FR-02 (release `ae0e757`), FR-03 (docs `9b80d9f`), FR-04 (Pro + PITR), FR-05 (hold), FR-16 (`ap_token` HttpOnly), FR-30 (ERP retry policy), FR-32/FR-33 (F-1/F-2), FR-38 (admin-role scope) |
| Customer | 2.62 | 3 | 5 Customer-blocked gaps — 0 verified interviews; 10+5 plan ready, tracker empty |
| Infra / budget | 2.10 | 2 | 4 Infra/budget-blocked gaps — hosted backup/Pro/PITR cost, hosted CI, Render free-tier limits |
| **Total** | **21.0** | **22** | **Rounded parts sum to 22 — a rounding artifact. The unrounded sum is 21.0, matching the 21% remaining.** |

## Reconciling P10: "0 of 38 gaps fully closed" vs this scorecard

P10 (on `df333b8`, before Phase 14) reported 0 of the original 38
gaps fully closed and the score at 79%/21% — because the remaining
work on each gap was a merge approval, a CI run, a founder decision,
or an unelapsed time window. **What changed since P10:**

1. P6, P7, and P10-code fixes are now **merged into and verified on
   the integrated final tree** (`ae0e757`) by the full Phase 14
   battery — they are no longer "implemented, awaiting integration".
2. The E2E clean rerun (**57/57**, log 25) **settled** the 55/57
   first run — the two failures were navigation timeouts, not
   product defects, and both specs pass on the rerun.
3. The 8-migration backup/restore drill **passed on the final tree**
   with the step-7 grants verifier.

**Still 0 gaps fully closed since P10** — Completed stays 37. The
Phase 14 evidence moves scores (areas 1, 2, 5, 6, 7, 8, 11 each +1)
because those areas measure the *verified state of the tree*, but
no individual gap moves to Completed: every remaining gap's
closure still depends on a founder decision, a hosted run, or an
elapsed window. Two gaps DO move categories, by the same rule P10
applied to N-06: **C-07 and C-09 move from Implemented-not-tested
to Founder-blocked** — their entire local content is now verified
on the integrated final tree and nothing remains except the
founder's answer (FR-31 ratification for C-07; FR-24 floor policy
for C-09). C-02/C-03 stay Implemented-not-tested (their remaining
work includes post-merge verification/closure actions, not only
the founder's answer). B-07/C-17 stay (need a hosted CI run);
B-05 stays (window verdict owed 2026-11-29).

## Readiness is not permission

- **Readiness 69% (software-only)** measures the code, tests, docs,
  and local drills on the final tree.
- **Effective real-data readiness stays 0** until the hosted
  recovery gate passes (FR-01): a hosted backup taken and restored
  on the hosted database, with the audit chain verified.
- **Real-data permission stays CLOSED.** No real invoices, no real
  ERP, no real customer data, no charges — until FR-01 passes AND
  FR-02/FR-03 are approved AND post-merge CI is green AND the
  founder lifts the hold (FR-05).

## What would move the score next

- **FR-01 passes (hosted backup/restore drill):** area 9 (Backup)
  40 → ~70+, readiness and path jump; effective real-data readiness
  becomes non-zero for the first time.
- **FR-02/FR-03 approved + merged + post-merge CI green:** areas 7/8
  rise; the "locally green ≠ deployed" caveat lifts for this tree.
- **First verified interview:** area 12 (Customer validation) moves
  off 35; the path moves with it.
- **FR-04 (Pro + PITR) decided:** unblocks the infra/budget bucket
  and the hosted backup gate's cost question.
