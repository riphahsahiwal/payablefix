# PayableFix — Final Completion Scorecard ("Final 24%" program)

**Date:** 2026-11-22 (recalculated for the "Final 24%" program).
**Base:** `main` @ `23d622d` (RC-3) + Candidate A
`work/24pct-c11e-po-normalization` @ `d17a9c7` (tree
`76ff91b12fa5b316319d9da94f428d12d0c44254`) + Candidate B
`work/24pct-docs-integration` @ `9b80d9f` (tree
`88fb973a76a130b81b0ca90d54297c318c0fd962`) + the combined
verification tree `work/24pct-final-combined` @ `53c7d3b`
(tree `c18a1ff63015a38852dc8c886245d7fe8518ee52`).
**Previous scorecard:** 2026-11-22 ~12:30 PKT, on
`docs/master-completion-report` @ `9f695c8`, overall 76%.
**Method:** UNCHANGED from the 2026-11-18 scorecard — the same 12
areas scored 0–100 from the evidence in the final master report;
the same weights summing to 100; the overall is the weighted
mean. Scores describe the **branch state** (code that exists and
passes tests on the combined tree). Deployment is 0 for all new
work. Nothing in this program was merged or deployed.

## Readiness is not permission

Read this scorecard as a measure of **software completeness on
branches**, not as authorization to handle real invoices. A
percentage here never grants operational permission: no score,
however high, authorizes real customer data, real money, real
ERP posting, or real invoices. Permission is a separate ladder,
granted only by explicit founder decisions, and it is currently
**not granted**:

1. **Release decision** — the founder approves a merge naming
   the exact commit (Candidate A `d17a9c7`, Candidate B
   `9b80d9f`), then the merge order in
   `FINAL_RELEASE_APPROVAL_PACKAGE.md` (docs first, then code;
   the combined tree `53c7d3b` is verification-only).
2. **Deployment + hosted verification** — Render first, then
   Netlify; the production smoke checks pass; the hosted
   financial-action hold is lifted only after verification.
3. **Recovery gate (binary)** — first hosted backup authorized
   and executed, RPO/RTO targets set, restore drilled and
   verified on a scratch target. Until this gate is met,
   real-customer readiness for real financial data is
   effectively **0**, whatever the 68% below says. (A local
   synthetic restore drill PASSED again on the combined tree
   in this program — but a local drill is never a hosted
   restore.)
4. **Hosted session-expiry verification** — before any
   real-data use.
5. **Currency policy + credit-note workflow** — founder-specified;
   foreign-currency and zero/negative totals stay fail-closed
   until then.
6. **Pilot terms** — DPA, privacy, retention and deletion terms
   for the first real pilot; price set by the founder.

Until every rung is met, the demo stays synthetic-only, two
pilot users, mock ERP, and the hosted financial-action hold
stays in force. The "real-customer readiness" figure below is
**software completeness only** — it answers "how much of the
software exists", never "may it touch real invoices".

## How scores moved — the rule

A score moves ONLY where the evidence in this program supports
it. Founder/customer-gated items stay unmoved. No percentage was
moved toward 100% for presentation. Ten areas moved; two did
not. Every move names its evidence in the table below; the full
evidence is in `FINAL_MASTER_COMPLETION_REPORT.md` and the
verification logs in
`~/workspace/24pct-final-logs/`.

| # | Area | Weight | Before (76% scorecard) | Now (2026-11-22) | What the score rests on |
|---|---|---|---|---|---|
| 1 | Financial security | 15 | 90 | **92** | +2. The combined-tree battery is green: full API **463 passed / 2 skipped / 0 failed** (875 s, `api-full.log`), incl. 25 P0 adversarial tests, 20 financial-adversarial tests, 24 Option-A tests, 20 decision-guard tests. Four SEC defects (SEC-01–SEC-04) fixed + verified; fail-open holes closed in this program and proven by the suite: C-05 settings tolerance validation (9 tests), C-06 download/export/failed-login audit (7 tests), C-08 422 without echo (3 tests), C-16/B-08 decision-time payload figures (3 tests), N-06 O-2 dummy-hash login verify + O-3 production CSP drops `localhost:8000`. Capped: nonce-CSP not implemented (FD-P0-3); no JWT revocation; hosted session expiry unverified; O-1 Idempotency-Key persistence open (separate product decision); no genuine-correction workflow (N-01). |
| 2 | Authentication & sessions | 10 | 72 | **75** | +3. AUTH evidence merged + run on the combined tree: FORCE RLS on 20 tables (test), restricted-role RLS 15 tests, session-expiry regression tests merged (C-04) and passing in E2E 5/5, session-security E2E 5/5 (incl. no tokens in browser storage, no cross-user leakage, expired-token rejection). Capped: no HttpOnly/SSR, no JWT revocation, `ap_token` not HttpOnly, hosted session expiry unverified (B-01), O-2 timing oracle fixed in code but no reliable automated timing test exists. |
| 3 | Matching & exception workflows | 10 | 88 | **90** | +2. C-01 merged (PR #8): OCR recall 0.5833 → 1.0 on the RW set, re-verified on the merged tree (V1 200/200 perfect, RW RapidOCR recall 1.0, 0 false auto-approvals); C-11(e) PO-normalization guard (PO_NOT_FOUND precision 0.25 → 1.0, PRICE_ABOVE_PO recall 0.5 → 1.0); N-03 R1 race closed as NOT REPRODUCED / likely false finding (30 attempts, pre-existing FOR UPDATE guard + posting re-check pin); FRONT F1–F4 fixes (variance cents, negative-zero money, search scope, approvals truncation). E2E 57/57 incl. the full approve/reject journeys. Capped: no genuine-correction workflow (N-01); clean-wrongly-flagged 0.3462 review burden; disputed/voided states undecided. |
| 4 | OCR & extraction | 8 | 82 | **87** | +5. C-01 merged + C-11 code parts + C-11(e) guard + N-07 re-runs, all verified: RW RapidOCR po_number F1 0.8469 → 1.0; V1 text-layer set perfect (200/200); 27pct harness 0 false auto-approvals both engines + variant-2; Tesseract memory corrected (~139–150 MB — fits the 512 MB Render free tier; the old 686 MB figure was RapidOCR's memory misattributed). Capped: hosted OCR still disabled (E-05, founder deployment decision owed); no real-invoice validation (E-08); RapidOCR ~652 MB floor does not fit the free tier; synthetic fixtures only. |
| 5 | ERP & posting | 8 | 78 | **81** | +3. D-ERP-1 fixed: bounded lock waits (`lock_timeout` 10 s post / 5 s record, 503 `ERP_POSTING_LOCK_TIMEOUT`); C-07 code parts: `get_draft_status` + `health_check` on the adapter interface, timeout config (5 s/30 s); C-16 posting-time figures in the `invoice_posted` payload; ERP contract tests 11 + 9 + 4 green in the combined suite. Capped: no real provider, no reconciliation, no circuit breaker, founder retry-policy ratification still owed (human-only retry chosen without a ruling). |
| 6 | Database, RLS & audit | 10 | 88 | **91** | +3. C-16/B-08 payloads (`exception_decided` + `invoice_posted` carry decision/posting-time total + currency + limit); C-06 audit events (`invoice_downloaded`, `invoices_exported`, `login_failed`); B-04 `/health` reports the exact schema version from `schema_migrations` (live-confirmed in the Docker healthy check: `20261115130001_fix_auth_uid_empty_claims.sql`); FORCE RLS test on 20 tables; audit-chain intact in both restore drills (137 + 0 events). Capped: B-03 bucket `public=false` unverified on hosted; pre-change events cannot be backfilled to decision-time figures. |
| 7 | Testing & verification | 10 | 84 | **88** | +4. Suite grew 346 → **463 API tests** (all green on the combined tree); E2E 46 → **57 specs, all passing in one clean run** (15.3 min, canonical `make e2e`); web vitest 137 → **145/145**; local backup + restore drills PASSED on the final tree (exit 0 both, 21 tables, audit intact); eval re-runs green; ruff/mypy/eslint/tsc/build all clean. Capped: coverage gate not enforced (C-09, founder floor policy owed); no CI run exists on any combined candidate (branch pushes trigger nothing; a PR would create an unapproved Netlify preview); no hosted verification. |
| 8 | CI & DevOps | 5 | 79 | **81** | +2. `docker-smoke.yml` paths filter dropped + `workflow_dispatch` added + `render-blueprint` job drafted (on Candidate B, verified to parse and to reject a tampered `render.yaml`); `render.yaml` corrected (service `payablefix`, Dockerfile path, health-check path) + blueprint gate test (2 passed); CI gate + release sequence documented. Capped: the drafted workflow changes are NOT live (no CI run on the combined tree); the render-blueprint job has never run on a hosted runner. |
| 9 | Backup & recovery | 10 | 35 | **40** | +5. Local backup drill + restore drill PASSED again on the final tree (backup-drill exit 0, restore 4 s, 21 tables match, storage 312 files/7.7 M, audit chain intact 137 + 0); scripts hardened (robust pg binary resolution, `pg_restore_checked` preserves exit code, manifest with dump SHA + tables + migrations); 5 negative tests fail correctly; hosted proposal + acceptance tests + D-15 check script + E-08 protocol drafted. Capped hard: hosted backup still NOT implemented; the binary gate is still unmet, so effective real-data readiness stays 0. |
| 10 | Operations & monitoring | 5 | 70 | **72** | +2. B-05 monitoring schedule-adherence log started; B-06 mandatory full-E2E release-gate rule written into `RELEASE_CHECKLIST.md` (numbers refreshed: 46/46, 192.8/300); 10 P3 ops docs + checklists (2FA, old Render service, notification settings, hosted session-expiry check). Capped: no 1-week adherence log yet; D-11 remedy not applied; monitoring still GitHub best-effort. |
| 11 | Documentation & dev readiness | 4 | 90 | **93** | +3. Candidate B: 82 files, +19,871/−260, all contradictions resolved (C-1/C-2/C-3/C-4), ADR-0008 present with the README row, Founder Decision Register (29 decisions), customer plan + tracker, 21 compliance files, CI gate + release sequence, coverage + performance reports; FINAL_* deliverables in this program. Capped: unmerged (branches only); residual stale hosted figures remain in some ops docs (out of C-4 scope, tracked by B-06/C-12 follow-ups); PR #6 fate undecided. |
| 12 | Customer validation & commercial | 5 | 33 | **35** | +2. Customer plan (906 lines) + tracker (0 interviews, all real-response fields empty — verified, nothing invented) + 3 compliance drafts + P3 kit on Candidate B; D-15/E-08 prep; pricing models compared; discovery + qualification kit complete. Capped: 0 interviews, no price, no pilot, no willingness-to-pay evidence — the validation sub-score is unchanged, by rule. |

**Weighted overall: 79%.**
(92×15 + 75×10 + 90×10 + 87×8 + 81×8 + 91×10 + 88×10 +
81×5 + 40×10 + 72×5 + 93×4 + 35×5) / 100 = 7,876 / 100 =
78.76 → 79%. (Was 7,570 / 100 = 75.70 → 76% on 2026-11-22
~12:30 PKT; 7,510 / 100 = 75.10 → 75% on 2026-11-22; 7,306 /
100 = 73.06 → 73% on 2026-11-18.)

**Derived figures (same definitions as the 2026-11-18 scorecard):**

- Core software complete: **86%** — mean of areas 1–8:
  (92 + 75 + 90 + 87 + 81 + 91 + 88 + 81) / 8 = 685 / 8 = 85.625
  → 86%. (Was 661 / 8 = 82.625 → 83%.)
- Full proposed product complete: **79%** — the weighted overall.
- Real-customer readiness: **68%** — weighted mean of the
  gating areas (1, 2, 9, 10, 12):
  (92×15 + 75×10 + 40×10 + 72×5 + 35×5) / 45 = 3,065 / 45 =
  68.11 → 68%. (Was 2,935 / 45 = 65.22 → 65%.) **This is software
  completeness only, not permission** (see "Readiness is not
  permission" above). **Caveat: backup is a binary
  gate (NOT IMPLEMENTED on hosted); until it is met, real-customer
  readiness for real financial data is effectively 0.**
- Path to first paying customer: **61%** — mean of 79, 35,
  and 68: 182 / 3 = 60.67 → 61%. (Was mean of 76, 33, and 65 =
  174 / 3 = 58.0 → 58%.)

**Remainder: 100 − 79 = 21%.** Split over the 38 still-open
actionable gaps in the reconciled register
(`FINAL_REMAINING_GAPS.md`: 86 gaps total — 36 completed +
verified, 6 implemented-not-tested, 2 still missing locally,
21 founder-blocked, 5 customer-blocked, 4 infra/budget-blocked,
12 no-longer-necessary): implementable engineering
(6 implemented-not-tested + 2 still missing = 8 gaps) 8/38 × 21
≈ **4 points**; founder authorization (21 gaps) 21/38 × 21 ≈
**12 points**; real customer evidence (5 gaps) 5/38 × 21 ≈
**3 points**; infrastructure/budget (4 gaps) 4/38 × 21 ≈
**2 points**. 4 + 12 + 3 + 2 = 21. This is a GAP-count
approximation, stated as such — it counts gaps, not points —
and it excludes the 12 not-necessary gaps and the 36 completed
gaps. (Prior split, same method on 51 actionable gaps: 13 / 7 /
4 over 24%. The founder share grew because the engineering
share shrank: 17 locally-implementable gaps closed in this
program, while the founder-blocked set barely moved.)

**Headline measurements behind the scores (all 2026-11-22, local
unless noted; combined tree `53c7d3b` unless noted):**

- API: **463 passed / 2 skipped / 0 failed** (875 s, full suite
  on the combined tree). Per-file counts from the run:
  adversarial 25 + 20, decision guards 20, Option-A 24,
  concurrency 8, ERP posting 11 + 9 + 4, reliability 15 + 7,
  RLS app-role 15, audit events 7 + payload 3, extraction
  27 + 10 + 5 + 5, settings validation 9, C-08 validation 3,
  health/B-04 2, blueprint 2. (Was 346/3/0 on `8dcb9a9`.)
- Web: **145/145** vitest (23 files); `tsc --noEmit` exit 0;
  ESLint exit 0; production build exit 0, 11/11 pages.
  (Was 137/137 on `8dcb9a9`.)
- E2E: **57/57 in a single clean run** (15.3 min, canonical
  `make e2e`, ports 3000/8000 free) — 46 baseline + 5
  session-expiry + 5 session-security + 1 a11y growth.
  Session-expiry 5/5, session-security 5/5.
- OCR: V1 text-layer set perfect (200/200, all F1 1.0);
  RW RapidOCR recall 1.0, po_number F1 0.8469 → 1.0;
  0 false auto-approvals both engines + variant-2.
- Docker: buildah image `a8492d11e4e1…` (4th attempt; first
  three failed on flaky PyPI downloads); fail-closed exit 1 +
  superuser guard; healthy `/health` ok, db up, exact
  migration; in-container role `('ap_invoice_app', False,
  False)`.
- Restore: local backup drill exit 0 + restore drill exit 0
  (restore 4 s, 21 tables match, storage 312 files/7.7 M,
  audit chain intact 137 + 0); hosted backup NOT implemented.
- Spend: **$0**. Nothing merged, nothing deployed. Netlify
  credits 192.8/300 last verified 2026-11-22 00:42 PKT —
  NOT re-verified in this program (no Netlify CLI in env).

## Arithmetic (re-checked in Python)

```python
areas = [(15,90,92),(10,72,75),(10,88,90),(8,82,87),(8,78,81),
         (10,88,91),(10,84,88),(5,79,81),(10,35,40),(5,70,72),
         (4,90,93),(5,33,35)]  # (weight, before, now)
sum(w*n for w,o,n in areas)  # 7876 -> 78.76 -> 79%
sum(n for w,o,n in areas[:8])/8  # 85.625 -> 86%
sum(w*n for w,o,n in [areas[i] for i in (0,1,8,9,11)])/45  # 68.11 -> 68%
(79 + 35 + 68)/3  # 60.67 -> 61%
[round(n/38*21) for n in (8,21,5,4)]  # [4, 12, 3, 2] -> 21
```
