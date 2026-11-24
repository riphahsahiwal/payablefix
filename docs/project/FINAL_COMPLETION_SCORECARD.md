# Final Completion Scorecard — PayableFix "Final 21%" (Preflight re-issue)

**Date:** 2026-11-23 (Preflight FINAL PRE-RELEASE VERIFICATION, Wave 4).
**Final canonical tree:** `work/preflight-gate-g` @
`60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da` (`60e6e4e`), tree
`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`. It is `ae0e757` + Gate B
(migration `20261123120001` + 14 tests) + Gate C (monitoring allowlist)
+ the Gate G fixes in `60db429` (G-01 monitoring post-deploy value
`20261123120000` → `20261123120001`, EXE001, format nit) + the Gate G
test-verification record (`60e6e4e`). The Gate G2 confirmation doc lives
on `work/preflight-gate-g2` @ `31f1381` — referenced, not merged into
this tree (adding anything to `60e6e4e` would invalidate the Gate D
rollback proof and the Gate G confirmation battery).
**Baseline (24% program close):** overall **79%**, remaining **21%**
(eng 4 / founder 12 / customer 3 / infra 2), core **86%**, readiness
**68%** (software-only), first-customer path **61%**.
**Final 21% program (Phases 15–16, on `ae0e757`):** overall **79%**
(UNCHANGED), remaining **21%** (eng 3 / founder 14 / customer 3 /
infra 2), core **86%** (UNCHANGED), readiness **69%** (software-only;
effective real-data readiness stays **0** until the hosted recovery
gate passes), first-customer path **61%** (UNCHANGED).
**This preflight re-issue (Wave 4, on `60e6e4e`):** overall **79%**
(79.38 → 79.13, UNCHANGED rounded), remaining **21%** (eng 4 /
founder 13 / customer 2 / infra 2), core **86%** (86.375 → 86.125,
UNCHANGED rounded), readiness **68%** (68.67 → 68.22, software-only;
effective real-data readiness stays **0**), first-customer path
**61%** (61.0 → 60.67, UNCHANGED rounded).

**How to read this document:** the same weighted methodology as the
24% program (12 areas, weights summing to 100; overall = weighted
mean; core = mean of areas 1–8; readiness = weighted mean of areas
1, 2, 9, 10, 12 over 45; path = mean of overall, area-12 score,
readiness — all three inputs rounded, as in the prior scorecards).
A score moves **only** on genuine evidence thresholds — verified on
the final canonical tree. Documents are not interviews, mock ERP is
not real ERP, local restore is not hosted DR, OCR fixture accuracy
is not real-customer accuracy, and locally green is not deployed.
**Real-data permission stays CLOSED.**

## CORRECTION — the printed weight column was wrong (Wave 4)

The scorecard's printed weight column never reproduced its own
published figures. With the printed weights
`[15, 10, 10, 10, 8, 12, 8, 7, 5, 5, 5, 5]` the 24% scores sum to
**8,111** (81.11%), not the published 7,876 (78.76%), and the Final
21% scores sum to **8,176**, not the published 7,938 (79.38%).
The weights the sums were actually computed with — the **executed
weights** — are `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]`, which
reproduce every published figure exactly: 7,876 → 7,938 → 7,913
(see the arithmetic below). The table below prints the executed
weights. Six areas were misprinted: area 4 (10 → **8**), area 6
(12 → **10**), area 7 (8 → **10**), area 8 (7 → **5**), area 9
(5 → **10**), area 11 (5 → **4**). Areas 1, 2, 3, 5, 10, 12 were
printed correctly (15, 10, 10, 8, 5, 5). No score changes because
of this correction — only the weight column and the arithmetic note
change. (Found by Preflight §15; the §15 register carries the same
note.)

## The table

| # | Area | Weight | Before (21%, `ae0e757`) | Now (preflight, `60e6e4e`) | Δ | Evidence for the change (or why unchanged) |
|---|---|---|---|---|---|---|
| 1 | Financial security | 15 | 93 | **93** | 0 | Gate B found TWO HIGH function-ACL findings in the credited P6-01 fix surface. G-B1 (`membership_for_user` invocable by hosted `anon`/`authenticated` via PostgREST RPC — fixed by corrective migration `20261123120001`, 14/14 tests) is built + verified locally but still unapplied hosted and unmerged — and the function does not exist hosted yet, so it has no live exposure; tracked by N-12, still founder-blocked. G-B2 (pre-existing sibling `auth_user_by_id`, a live unauthenticated id/email oracle) is **REMEDIATED LIVE 2026-11-24** (post-hotfix milestone): migration `20261123120002` applied hosted via SQL Editor ~06:32–06:36 PKT (FR-41 (a) + FR-39 (Path H scope) given ~06:29 PKT), proacl re-checked `{postgres, service_role, ap_invoice_app}`, `/health` still `v1+v2-applied`, counts unchanged, approver smoke passed; **N-13 CLOSED** — first gap closed since the Final 21% program (full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`). Area 1 recovers 92 → 93 per the milestone scorecard's pre-written rule. The §11 "no HIGH" verdict remains SUPERSEDED as a historical statement about that review's coverage of the function-ACL surface. P6-01 itself still fixed and verified. Residuals: `ap_token` not HttpOnly (FR-16), no JWT revocation (1h window accepted). |
| 2 | Auth & sessions | 10 | 76 | **76** | 0 | No change. Stub JWT expiry 1h (P6, verified); RateLimiter stale-key pruning. Residuals: no revocation, client-side-only route protection is not the real boundary (server-side is), `ap_token` not HttpOnly. Hosted session-expiry check (FR-19) still never run. |
| 3 | Matching | 10 | 90 | 90 | 0 | No matching change in this program. FR-32 (vendor-consistency leg) and FR-33 (repaired-PO signal) still undecided. |
| 4 | OCR | 10 | 87 | 87 | 0 | No OCR change in this program. Scan accuracy still below the production gates (overbilling recall 0.75 Tesseract / 0.5833 RapidOCR vs 0.95 gate); 0 false auto-approvals in 508 case-runs does NOT prove zero real-world risk; neither engine fits the Render free tier honestly (Tesseract ~600 MB, RapidOCR ≥ 1 GB vs ~512 MB); `_repair_ocr_po_number` exists on the final tree (OCR-only, fallback 0.85) but NOT on `8dcb9a9`; hosted OCR stays off; pilot stays on the text layer. |
| 5 | ERP | 8 | 82 | **82** | 0 | No ERP change in this program. §12 re-verified the P7 policy on the final tree (focused run 46/46; unique `(tenant_id, idempotency_key)` confirmed; no code change justified). Residuals: the "at most 3 attempts" design-doc wording is unscoped (code imposes no cap on human retries — FR-31 must note it); FR-31 cites stale P7-branch evidence; mock ERP only, no real provider chosen. |
| 6 | DB / RLS / audit | 10 | 92 | **92** | 0 | No score change — the RLS policies, FORCE RLS, and hash chain are intact — but the migration count moves: **9 migration files** in the canonical tree (7 prior + `20261123120000` + `20261123120001`); all 9 apply cleanly in order on an empty scratch DB (Gate G/G2, idempotent re-run); Gate B 14/14 + B-04 health 2/2 in the full suite; backup/restore drills PASS with step 7 on the 9-migration tree. Residuals: hosted backup/restore gate unmet (FR-01); D-002 resolves to D-05 (no account-deletion flow specified). |
| 7 | Testing | 10 | 89 | **89** | 0 | Gate G full battery on `4eab8b7`: API **500/2/0** (48:23), web vitest **145/145**, tsc + ESLint clean, prod build 11/11 pages, **E2E 57/57 run 2** (27.0m; run 1 interrupted by a runtime restart), ruff/mypy clean, secret scan + pip-audit clean, Docker gate green. Gate G2 confirmation battery on the exact canonical tree `60e6e4e`: API **501/2/0** (37:14), web 145/145, **E2E 57/57 FIRST run** (25.5m), ruff format + mypy 0/42 + secret scan + pip-audit clean, Docker PASS, monitoring live ACCEPT/ACCEPT/REJECT, drills PASS — **ZERO failures**. npm audit BLOCKED in both batteries (egress proxy 403 — not a PASS). |
| 8 | CI & DevOps | 5 | 82 | **81** | −1 | G-B3: `migrate-ci.py` was missing `20261123120000` from its migration list — the CI smoke on the release candidate would have failed 42883 (function absent). Fixed in Gate B (both migrations now in all 4 lists). Residuals: hosted CI NOT run on any candidate tree (no PR — would create an unapproved Netlify preview); post-merge CI is a hard release gate (FINAL_CI_RELEASE_GATE.md — 7 jobs across CI + docker-smoke, all must conclude success+completed on the merge SHA); branch protection is a procedural substitute (GitHub 403 on the free private repo). |
| 9 | Backup | 10 | 40 | 40 | 0 | **Hard cap — hosted gate still unmet.** Local drills pass on the 9-migration tree (Gate G/G2, step 7 ALL PASS, audit chain intact 137 events), but local restore is not hosted DR. FR-01 (hosted backup/restore) + FR-04 (Pro, with the corrected PITR wording — PITR is a $100/mo add-on, NOT included in Pro $25/mo; Pro + 7-day PITR ≈ $125–130/mo) still open. RPO 24h / RTO 48h are planning targets, never claimed as met. |
| 10 | Ops | 5 | 72 | **71** | −1 | N-15: `monitoring.yml` on `ae0e757` asserted `schema_version == 'v1+v2-applied'` while B-04 reports the migration filename — the standing probe would have failed 4×/day from the deploy onward. Fixed on Gate C (two-value allowlist) and corrected by G-01 (`60db429`: post-deploy value is now `20261123120001…`, superseded `20261123120000` REJECTED, verified live in Gate G2). The fix is unmerged, and the defect was in the credited tree — hence −1. B-05 monitoring window verdict still owed 2026-11-29 (2 window rows logged); hosted smoke procedure re-pointed but not executed; Netlify credits NOT freshly verified (192.8/300 as of 2026-11-22). |
| 11 | Documentation | 4 | 94 | **94** | 0 | The 16-artifact final set on this branch (this scorecard, the §15 94-gap register, the §16 register with 39 open decisions incl. FR-39/FR-40, the corrected monitoring/canonical/approval artifacts, the GO/NO-GO, the staged-merge + tree-equality records, the handoff, the draft final report) supersedes the Final 21% 14-doc set — but documentation alone does not raise the score: the three area scores above moved on adverse evidence, and no doc closes a gate. |
| 12 | Customer validation | 5 | 35 | 35 | 0 | **0 verified interviews, 0 contacts, 0 commitments.** The §17 plan is ready (6–8-week pilot recommended, founder decides; acceptance tests T-1–T-10; staged onboarding Stages 0–7 with a hard real-data stop at Stage 3; pricing all PROPOSED with amounts blank) and the tracker is empty. No first ERP choice, no real-invoice validation, pricing undecided. Nothing in this program counts as customer evidence. |

## Arithmetic (verified in Python, 2026-11-23)

```python
# EXECUTED weights (corrected printed column): [15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5] = 100
weights = [15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]
before = [93, 76, 90, 87, 82, 92, 89, 82, 40, 72, 94, 35]   # Final 21% on ae0e757
now    = [92, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]   # Preflight on 60e6e4e

weighted_before = sum(w*s for w, s in zip(weights, before))   # 7,938
weighted_now    = sum(w*s for w, s in zip(weights, now))      # 7,913
overall_before  = 7938 / 100  # 79.38 -> 79%
overall_now     = 7913 / 100  # 79.13 -> 79%   (UNCHANGED rounded; -25 points = -0.25)

core_before = sum(before[:8]) / 8   # 691/8 = 86.375 -> 86%
core_now    = sum(now[:8]) / 8      # 689/8 = 86.125 -> 86%   (UNCHANGED rounded)

# readiness = weighted mean of areas 1, 2, 9, 10, 12 over 45
# (executed weights: area 1 = 15, area 2 = 10, area 9 = 10, area 10 = 5, area 12 = 5)
readiness_before = (15*93 + 10*76 + 10*40 + 5*72 + 5*35) / 45  # 3090/45 = 68.667 -> 69%
readiness_now    = (15*92 + 10*76 + 10*40 + 5*71 + 5*35) / 45  # 3070/45 = 68.222 -> 68%
# readiness is SOFTWARE-ONLY. Effective real-data readiness stays 0
# until the hosted recovery gate (FR-01) passes.

# path = mean of (overall rounded, area-12 score, readiness rounded) — same
# rounded-input convention as the prior scorecards
path_before = (79 + 35 + 69) / 3   # 61.0   -> 61%
path_now    = (79 + 35 + 68) / 3   # 60.667 -> 61%   (UNCHANGED rounded)

# The printed-weight correction, for the record:
printed = [15, 10, 10, 10, 8, 12, 8, 7, 5, 5, 5, 5]
# printed weights x 24% scores [92,75,90,87,81,91,88,81,40,72,93,35] = 8,111 (81.11%),
# NOT the published 7,876 — the printed column never reproduced the figures.
# executed weights x the same scores = 7,876 (78.76%) — exact.
```

**Why the overall did not move (rounded):** three areas fell −1 each
on verified adverse evidence (Gate B HIGHs, the G-B3 registration
gap, the N-15 monitoring defect) — a weighted loss of 25 points
(0.25 of a point), 79.38 → 79.13, and both round to **79%**. The
preflight made the tree *better verified* (Gate G + G2 batteries,
rollback proven, monitoring fixed) while finding that three credited
areas were weaker than the Final 21% scorecard claimed. That is the
honest result — the verification got stricter, the customer is no
closer.

## Remaining work — 21% split

94 gaps total (§15 register, `docs/project/FINAL_REMAINING_GAPS.md`):
Completed 38, Implemented-not-tested 5, Still missing locally 0,
Founder-blocked 30, Customer-blocked 5, Infra/budget-blocked 4,
No-longer-necessary 12. **Actionable: 44** (5 + 0 + 30 + 5 + 4).
Two gaps moved in the FR-40 GAPS initial pass (N-12, N-15:
implemented-not-tested → founder-blocked — verified on the integrated
tree `60e6e4e`, nothing left except founder/hosted steps); one gap moved
in the FR-40 GAPS2 pass (N-13: still missing → founder-blocked — fix built
+ tested on `533d318`, nothing left except FR-41 + FR-39 channel + hosted
proacl re-check). **Post-hotfix milestone 2026-11-24: N-13 CLOSED** (first
gap closed since the Final 21% program — FR-41 (a) + FR-39 (Path H scope)
given, `02` applied hosted, proacl re-checked); Completed 37 → **38**,
Founder-blocked 31 → **30**. (The counts line above previously carried the
GAPS 1/30 split; the GAPS2 baseline was 0/31 — corrected here, then the
closure applied.)

| Bucket | Gaps | Share of 45 actionable | 21% split (unrounded) | Rounded | What blocks it |
|---|---|---|---|---|---|
| Engineering | 5 (implemented-not-tested) | 5/44 | 5/44 × 21 = 2.39 | 2 | B-05 (window verdict owed 2026-11-29), B-07/C-17 (hosted CI run), C-02/C-03 (post-merge verification/closure) |
| Founder | 30 | 30/44 | 30/44 × 21 = 14.32 | 14 | 30 Founder-blocked gaps incl. FR-01 (hosted backup/restore), FR-02 (release `949a5ba`), FR-03 (docs, this branch), FR-39 (hosted migration channel, D-9 — Path R scope still open; Path H scope decided + executed 2026-11-24), FR-04 (Pro + PITR), FR-05 (hold), FR-16 (`ap_token` HttpOnly), FR-30 (ERP retry policy), FR-32/FR-33 (F-1/F-2), FR-38 (admin-role scope). N-13 (G-B2) CLOSED 2026-11-24 — no longer in this bucket. |
| Customer | 5 | 5/44 | 5/44 × 21 = 2.39 | 2 | 5 Customer-blocked gaps — 0 verified interviews; §17 plan ready, tracker empty |
| Infra / budget | 4 | 4/44 | 4/44 × 21 = 1.91 | 2 | 4 Infra/budget-blocked gaps — hosted backup/Pro/PITR cost, hosted CI, Render free-tier limits |
| **Total** | **44** | — | **21.0** | **20** | **Rounded parts sum to 20 — rounding artifact (unrounded parts sum to 21.00); see the GAPS2 note below.** |

## Reconciling the Final 21% scorecard vs this re-issue

The Final 21% scorecard (on `ae0e757`) reported seven areas +1 and
overall 79.38. This re-issue keeps the same methodology and the same
executed weights, and moves three areas −1 on preflight evidence
that postdates it:

1. Area 1, 93 → 92: Gate B G-B1 (HIGH, in the credited P6-01 fix)
   + G-B2 (HIGH, live hosted). The §11 "no HIGH-confidence
   vulnerability" verdict is superseded for the function-ACL
   surface — stated explicitly in the §11 review's own terms and
   in `FINAL_REMAINING_GAPS.md` N-12/N-13.
2. Area 8, 82 → 81: G-B3 — `migrate-ci.py` was missing
   `20261123120000`; the CI smoke on the release candidate would
   have failed 42883. Fixed in Gate B; the gap was in the credited
   tree.
3. Area 10, 72 → 71: N-15 — `monitoring.yml` rejected the
   post-deploy `schema_version`. Fixed by Gate C + G-01; the
   defect was in the credited tree.

**Still 0 of the original 89 gaps fully closed since the Final 21%
program** — Completed stays 37. The preflight evidence moves scores
because areas measure the *verified state of the tree*, and the
verification found the tree weaker than credited in exactly these
three places — while also proving the rollback, the monitoring fix,
and the full battery on the exact canonical tree.

## Re-verification — FR-40 GAPS initial pass (2026-11-23, no score change)

The sums were re-run in Python with the executed weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` and the unchanged area
scores `[92, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]`:
overall 7,913 / 100 = **79.13 → 79%**; core 689 / 8 = **86.125 →
86%**; readiness 3,070 / 45 = **68.22 → 68%**; path (79 + 35 + 68) / 3
= 182 / 3 = **60.67 → 61%**. No area score moves in this pass:
- Area 1 stays 92 — N-12's fix is verified on the integrated tree,
  but G-B2 (N-13) is still a live hosted oracle and the fix is still
  unmerged.
- Area 8 stays 81 — the G-B3 registration fix is verified, but hosted
  CI has still never run on any candidate tree.
- Area 10 stays 71 — the N-15 monitoring fix is verified on the
  integrated tree, but it is still unmerged, and the B-05 window
  verdict is still owed (2026-11-29).

The remainder split moves only because two gaps changed buckets
(N-12, N-15 → founder-blocked): engineering 4 → **3**, founder 13 →
**14**, customer 2, infra 2. No score was raised for documents alone.

## Re-verification — FR-40 GAPS2, Milestone 2 (2026-11-23/24, no score change)

The sums were re-run in Python with the executed weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` and the unchanged area
scores `[92, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]` (log
`~/workspace/fr40-final-logs/gaps2/04-scorecard-recompute.log`):
overall 7,913 / 100 = **79.13 → 79%**; core 689 / 8 = **86.125 →
86%**; readiness 3,070 / 45 = **68.22 → 68%**; path (79 + 35 + 68) / 3
= 182 / 3 = **60.67 → 61%**. No area score moves in this pass:
- Area 1 stays 92 — N-13's fix is built + tested on `533d318`, but G-B2
  is still a live hosted oracle and the fix is still unmerged.
- Area 8 stays 81 — hosted CI has still never run on any candidate tree.
- Area 10 stays 71 — the N-15 monitoring fix is still unmerged, and the
  new D-GAPS2-1 allowlist fix (post-deploy value `20261123120001…` →
  `20261123120002…`, test 9/9) is on this unmerged branch only.
- The remainder split moves only because one gap changed buckets (N-13 →
  founder-blocked): engineering 3 → **2**, founder 14 (unchanged),
  customer 2, infra 2. The rounded parts now sum to **20** (unrounded
  parts sum to 21.00) — a rounding artifact, stated honestly; the table
  above reflects it.
- Header note: this document's header line ("remaining 21% (eng 4 /
  founder 13 / customer 2 / infra 2)") is the §15 split, while the table
  has since moved twice (GAPS: eng 3 / founder 14; GAPS2: eng 2 /
  founder 14). The header line is left as the historical §15 statement;
  this section states the current split. No score was raised for
  documents alone.

## Re-verification — FR-40 post-hotfix milestone (2026-11-24, area 1 recovers)

Full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. FR-41 (a) + FR-39 (Path H
scope) GIVEN 2026-11-24 ~06:29 PKT; migration `20261123120002` applied hosted
via SQL Editor ~06:32–06:36 PKT ("Success. No rows returned", ledger INSERT
done); parent independently re-verified read-only ~06:36–06:38 PKT — runbook
§H4 steps 1–6 all pass (proacl `{postgres, service_role, ap_invoice_app}`,
ledger 7 rows incl. `02`, `/health` still `v1+v2-applied`, counts unchanged
24 / 15 / 9 open / 6 / 2 / 81, approver smoke passed). N-13 CLOSED against its
acceptance criterion; G-B2 CLOSED against Gate B §6.

The sums were re-run in Python with the executed weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` and the area scores
`[93, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]` (area 1 only moves):
overall 7,928 / 100 = **79.28 → 79%** (UNCHANGED rounded; was 79.13);
core 690 / 8 = **86.25 → 86%** (UNCHANGED rounded); readiness 3,085 / 45 =
**68.56 → 69%** (was 68.22 → 68% — moves, because area 1 is a readiness
input; effective real-data readiness stays **0** until FR-01 passes); path
(79 + 35 + 69) / 3 = 183 / 3 = **61.0 → 61%** (UNCHANGED rounded).
- Area 1 recovers 92 → 93 — the live HIGH (G-B2) is closed by independent
  hosted read-back, and G-B1 has no live hosted exposure (the function does
  not exist hosted yet; its fix is built + tested, still unapplied/unmerged,
  tracked by N-12 which stays founder-blocked). This follows this document's
  own milestone rule ("FR-41 (a) + FR-39 channel, then hosted proacl re-check
  passes: M-1 becomes 'remediated live'; N-13 closes; area 1 recovers") and
  restores the level credited in the Final 21% program — it does not exceed it.
  Counter-reading, recorded honestly: the "What would move the score next"
  section splits the recovery as "part" (FR-39 + both migrations) and "the
  rest" (FR-40). If the coordinator rules the single point required BOTH
  events, area 1 reverts to 92 (overall 79.28 → 79.13, still 79% rounded;
  readiness 69% → 68%). The overall headline is 79% under either reading.
- Areas 2–12 unchanged. The remainder split moves only because one gap closed
  (N-13 → Completed): actionable 45 → **44**; eng 2 / founder 14 / customer 2 /
  infra 2 rounded (unrounded 2.39 / 14.32 / 2.39 / 1.91 = 21.00; parts sum to
  20 — rounding artifact). Counts: 38/5/0/30/5/4/12 = 94.
- M-1 is now "remediated live"; M-2 is 1 (N-13 — first gap closed since the
  Final 21% program). No score was raised for documents alone: the move rests
  on the hosted remediation + independent proacl read-back.

## Readiness is not permission

- **Readiness 68% (software-only)** measures the code, tests, docs,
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
- **FR-39 (hosted migration channel) + both migrations applied
  hosted:** the P6-01 fix actually reaches production; area 1
  recovers part of its −1 once the hosted proacl re-check passes.
- **FR-40 (G-B2 corrective migration) built + applied hosted — DONE 2026-11-24:**
  the live id/email oracle closed (proacl re-checked `{postgres,
  service_role, ap_invoice_app}`); area 1 recovered 92 → 93. The FR-39 +
  both-migrations item above still stands for G-B1/N-12 (migration `01`
  still unapplied hosted). See the post-hotfix re-verification section
  below for the recovery rule and its counter-reading.
- **First verified interview:** area 12 (Customer validation) moves
  off 35; the path moves with it.
- **FR-04 (Pro + PITR) decided:** unblocks the infra/budget bucket
  and the hosted backup gate's cost question.

---

## MILESTONE SCORECARD — Accelerated Completion (Wave 4, 2026-11-24)

**This section is SEPARATE from the historical weighted scorecard
above. The weighted scorecard is UNCHANGED: overall 79% (79.13),
core 86% (86.125), readiness 68% (68.22, software-only), path 61%
(60.67), executed weights `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]`.
Nothing below moves those figures. A milestone is counted only on
verified evidence — never count planned work as completed, a local
hotfix as remediated live, a candidate as deployed, or a prepared
tracker as validation.**

| # | Milestone | Status (Wave 4) | Evidence |
|---|---|---|---|
| M-1 | FR-40 hotfix verified-local | **REMEDIATED LIVE** (2026-11-24) | Migration `20261123120002` (sha256 `f92eceea…`); FR-40 suite 10/10; focused regression 81/0; full API 510/3/0 on `533d318`; Wave 3 battery API 511/3/0, E2E 57/57, Docker + drills PASS on the exact tree `4d21cad` / `e4ba3cde…`; Phase 16 rollback RED→GREEN→RED→GREEN. **Applied hosted 2026-11-24 ~06:32–06:36 PKT** (SQL Editor, Option A; FR-41 (a) + FR-39 (Path H scope) given ~06:29 PKT); **verified ~06:36–06:38 PKT**: proacl `{postgres, service_role, ap_invoice_app}` (anon + authenticated gone), ledger 7 rows incl. `02`, `/health` still `v1+v2-applied`, counts unchanged (24 / 15 / 9 open / 6 / 2 / 81), approver smoke passed. N-13 CLOSED. Full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. |
| M-2 | Engineering gaps completed + verified (this milestone) | **1** | **N-13 CLOSED 2026-11-24** — first gap closed since the Final 21% program (FR-41 (a) + FR-39 (Path H scope) given; `02` applied hosted; proacl re-checked). D-GAPS2-1 allowlist fix closes no register gap. Counts: 38/5/0/30/5/4/12 = 94; 44 actionable. |
| M-3 | Canonical release (final hotfix tree passes mandatory gates) | **YES — local gates only** | `4d21cad` / `e4ba3cde…` passes the mandatory local battery (§11 of `FINAL_TEST_VERIFICATION.md`); Gate D Git rollback proven (`3e508b4` for the broader tree; Phase 16 for the hotfix). Hosted CI never run; hosted gates NOT passed. |
| M-4 | Production release | **NOT deployed** | `main` @ `23d622d` unchanged; Netlify `6b01eda00da4112d6b93b5c8`; Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`; hold ACTIVE. Path H verdict superseded (executed 2026-11-24); Path R verdict still NO-GO. |
| M-5 | Hosted recovery | **NOT demonstrated** | Local backup/restore drills PASS (synthetic data only). No hosted backup exists; no hosted restore ever performed. FR-01 + FR-04 open. Effective real-data readiness stays **0**. |
| M-6 | Customer discovery | **0 / 10 interviews** | Tracker EMPTY; 0 contacts, 0 commitments. Plan ready (`FIRST_PAYING_CUSTOMER_PLAN.md` Part I); interviews are founder-led and can begin before production release. |
| M-7 | Customer validation | **0 / 5** | 0 follow-up interviews; 0 hypotheses tested with real evidence. Tracker EMPTY. |
| M-8 | Paid pilot | **No commitment** | No pilot agreement, no paid pilot fee, no price (FR-11 open). Pilot package finalized as drafts only (`FIRST_PAYING_CUSTOMER_PLAN.md` Part II); 6–8-week duration subject to founder approval; pricing hypotheses labelled UNAPPROVED. |

### Remainder split — current (corrects the §15 header line)

The header line above ("remaining 21% (eng 4 / founder 13 / customer 2 /
infra 2)") is the **§15 split**. The CURRENT split, after the GAPS
(N-12, N-15 → founder-blocked) and GAPS2 (N-13 → founder-blocked)
bucket moves, was **eng 2 / founder 14 / customer 2 / infra 2**
(unrounded parts 2.33 / 14.47 / 2.33 / 1.87 = 21.00; rounded parts sum
to 20 — a rounding artifact, stated honestly in the table above).
Post-hotfix milestone 2026-11-24 (N-13 → Completed): actionable 45 → 44;
unrounded parts now 2.39 / 14.32 / 2.39 / 1.91 = 21.00; rounded split
unchanged at eng 2 / founder 14 / customer 2 / infra 2 (parts sum to 20 —
same rounding artifact; see the post-hotfix re-verification section).
**Post-hotfix milestone (2026-11-24):** N-13 closed, so the actionable
set is 44 and the unrounded parts are 2.39 / 14.32 / 2.39 / 1.91 = 21.00;
the rounded split is unchanged (eng 2 / founder 14 / customer 2 / infra 2,
parts sum to 20 — rounding artifact). Counts: 38/5/0/30/5/4/12 = 94.
The header line is left as the historical §15 statement; this section
states the current split. No score was raised for documents alone.

### What would move the milestone scorecard next

- **DONE 2026-11-24 — FR-41 (a) + FR-39 channel, then hosted proacl re-check passes:**
  M-1 is now "remediated live"; N-13 closed (first gap closed since
  the Final 21% program); area 1 recovered 92 → 93. See the post-hotfix
  re-verification section below and `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.
- **FR-34 → FR-02 → FR-03 → FR-39 → staged merges → post-merge CI
  green → migrations applied + proacl re-check → Render redeploy →
  Netlify publish → smoke:** M-4 becomes "deployed (synthetic demo
  only)"; M-3's hosted gates close.
- **FR-01 passes (hosted backup/restore drill):** M-5 becomes
  "demonstrated"; area 9 (Backup) 40 → ~70+; effective real-data
  readiness becomes non-zero for the first time.
- **First verified interview:** M-6 moves off 0/10; area 12 moves
  off 35.
- **Signed pilot agreement + paid pilot fee:** M-8 moves to
  "committed"; the first paying customer exists.
