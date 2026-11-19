# PayableFix — Completion Scorecard

**Date:** 2026-11-18. **Base:** `main` @ `f2ced52`.
**Method:** 12 areas scored 0–100 from the evidence in
`MASTER_COMPLETION_REPORT.md`; weights sum to 100; overall is
the weighted mean. Scores describe the **branch state** (code
that exists and passes tests). Deployment is 0 for all new work.

## Readiness is not permission

Read this scorecard as a measure of **software completeness on
branches**, not as authorization to handle real invoices. A
percentage here never grants operational permission: no score,
however high, authorizes real customer data, real money, real
ERP posting, or real invoices. Permission is a separate ladder,
granted only by explicit founder decisions, and it is currently
**not granted**:

1. **Release decision** — founder approves the PR #4 release
   naming the exact commit `76254bf`, then the merge order in
   `RELEASE_APPROVAL_PACKAGE.md`.
2. **Deployment + hosted verification** — Render first, then
   Netlify; the production smoke checks pass; the hosted
   financial-action hold is lifted only after verification.
3. **Recovery gate (binary)** — first hosted backup authorized
   and executed, RPO/RTO targets set, restore drilled and
   verified on a scratch target. Until this gate is met,
   real-customer readiness for real financial data is
   effectively **0**, whatever the 62% below says.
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

| # | Area | Weight | Score | What the score rests on |
|---|---|---|---|---|
| 1 | Financial security | 15 | 88 | F1 guards complete, 20 tests, PR #4 @ `76254bf`; not deployed |
| 2 | Authentication & sessions | 10 | 72 | F3 fixed + F2 headers; no HttpOnly/SSR, no JWT revocation, hosted session expiry unverified |
| 3 | Matching & exception workflows | 10 | 85 | Lifecycle fixes + 15 tests; E2E 39/39 on the reliability branch (superuser caveat) and 39/39 on the local integration candidate as the app role |
| 4 | OCR & extraction | 8 | 82 | Recall 1.0 local; hosted disabled; PO recall 0.5; PaddleOCR unmeasured |
| 5 | ERP & posting | 8 | 75 | Mock contract tested 11/11; no real provider, no retries/timeouts |
| 6 | Database, RLS & audit | 10 | 88 | FORCE RLS, chain + lock; bucket `public` unverified |
| 7 | Testing & verification | 10 | 80 | Coverage 89% / 80.7%; smoke job validated in CI (run 4) and locally; combined candidate verification 311/2/0 + 120/120 + 39/39 |
| 8 | CI & DevOps | 5 | 78 | pip-audit + smoke jobs (smoke green in CI run 4); format drift unaddressed |
| 9 | Backup & recovery | 10 | 25 | Spec + checks + gaps written; nothing implemented; RPO 24h / RTO 48h set (provisional, 2026-11-19) |
| 10 | Operations & monitoring | 5 | 70 | Workflow live but scheduler late; Netlify/Render/Supabase alerting unconfirmed |
| 11 | Documentation & dev readiness | 4 | 85 | Overhaul done; PRD/DESIGN/RULES/PROGRESS still stale |
| 12 | Customer validation & commercial | 5 | 30 | Kit complete; zero interviews; no price; no pilot |

**Weighted overall: 73%.**
(88×15 + 72×10 + 85×10 + 82×8 + 75×8 + 88×10 + 80×10 +
78×5 + 25×10 + 70×5 + 85×4 + 30×5) / 100 = 7,306 / 100 =
73.06.

**Derived figures (arithmetic shown in the master report §27):**

- Core software complete: **81%** — mean of areas 1–8.
- Full proposed product complete: **73%** — the weighted overall.
- Real-customer readiness: **62%** — weighted mean of the
  gating areas (1, 2, 9, 10, 12). **This is software
  completeness only, not permission** (see "Readiness is not
  permission" above). **Caveat: backup is a binary
  gate (NOT IMPLEMENTED); until it is met, real-customer
  readiness for real financial data is effectively 0.**
- Path to first paying customer: **55%** — mean of 73, 30,
  and 62. The founder's planning estimate is ~60%.

**Headline measurements behind the scores:**

- API: 272 passed / 2 skipped (PR #4 head); 282 / 2 on the
  reliability branch; **311 / 2 on the local integration
  candidate** (PR #4 + PR #16 + reliability combined);
  coverage 89%.
- Web: 120 passed (PR #4 head); **120 / 120 on the
  candidate**; coverage 80.7% statements,
  72.9% branches, 65.3% functions.
- E2E: 39 passed (PR #4 head); **39 / 39 on the candidate,
  run as the restricted `ap_invoice_app` role**.
- OCR overbilling recall: 0.5833 → **1.0**; false
  auto-approval 0.0 throughout.
- Spend: **$0**. Nothing merged, nothing deployed.
