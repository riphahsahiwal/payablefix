# PayableFix — Customer Onboarding Readiness Checklist

**Status: CHECKLIST ONLY. No customer has been onboarded. No pilot
has been agreed. Each item states whether it is ready, blocked, or
a founder decision — do not mark an item ready unless the evidence
for it exists.**

## How to use this checklist

- One copy per pilot customer, filled in when a pilot is agreed.
- "Ready" means the evidence exists (a test, a commit, a live
  verification, or a written term). "Blocked" means a named
  dependency is missing. "Founder decision" means only the founder
  can do or approve it.
- A pilot must not start with any item in Part A marked Blocked.

## Part A — Preconditions (all must be Ready before onboarding starts)

| # | Item | Status today | Evidence needed to mark Ready |
|---|---|---|---|
| A1 | F1/F3 security fixes (PR #4) merged, deployed, and verified live, including the post-release smoke test | **Ready** — merged 2026-11-19 as PR #4 (`e79a952`); live on the current deploys (Netlify `f6487d4`, Render `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2` — both contain PR #4); production smoke test passed 2026-11-24 (historical). Note: `main` is now `db3fd9a` and its Netlify auto-build CANCELED, with the Gate 5 publish held (MFA enrollment + publish authorization) — that does not affect A1, because the F1/F3 fixes are already live on both services. The Nov 24 deploy refs (`23d622d`, Netlify `6b05992b`, Render `dep-dc2pc0jrjlhs73ddj880`) are superseded history, not the live deploys. | Merge commit; Render + Netlify deploy verification; smoke test passed |
| A2 | Hosted financial-action hold lifted by the founder after the release verification | **Blocked** (hold in force since 2026-11-18) | Founder's explicit lift, recorded with date |
| A3 | Pilot agreement signed, including scope, fee, duration, success measures, and go / no-go terms | **Founder decision** (no terms exist yet) | Signed agreement on file |
| A4 | Price set by the founder and quoted only by the founder | **Founder decision** (no price exists) | Price recorded in `docs/validation/PAID_PILOT_CRITERIA.md` with date and evidence |
| A5 | Data-handling terms exist in writing (what data is loaded, where it is stored, retention, deletion, who can see it) | **Blocked** (no DPA, privacy policy, retention, or deletion terms exist) | Written terms agreed with the customer |
| A6 | Real-data readiness gate decided: synthetic/historical data only, or live data approved | **Founder decision** | Written gate decision; if live data, A7 must be Ready |
| A7 | Hosted backup exists AND a restore into a scratch target has been drilled and passed | **Blocked — founder authorization required** (one hosted backup exists, created 2026-11-25, already stale — 9 migrations captured vs 13 live; no restore ever drilled; recovery NOT VERIFIED) | Drill report with all seven restore-verification checks passed |
| A8 | Customer's security/integration requirements received from them in writing and checked against the questionnaire | **Not started** (no customer yet) | Their written requirements + completed `PROCUREMENT_SECURITY_QUESTIONNAIRE.md` |
| A9 | No disqualifier from the qualification checklist applies to this customer | **Not started** | Completed `PROSPECT_QUALIFICATION_CHECKLIST.md` with no disqualifier |

## Part B — Tenant and user setup

| # | Item | Status today | Evidence needed to mark Ready |
|---|---|---|---|
| B1 | Tenant created for the customer, isolated by row-level security, verified by a cross-tenant check | **Ready in code** (RLS on all 20 tables + FORCE RLS; cross-tenant tests exist) | Tenant ID recorded; isolation check run for this tenant |
| B2 | User accounts created by the founder (no self-registration): one approver, up to two clerks | **Ready in process** (accounts are founder-created today) | Accounts listed by role; no extra accounts |
| B3 | Approval limit configured for the approver, explicitly, in PKR; clerk has no approval authority | **Ready in code** (limit enforced server-side; NULL limit fails closed after PR #4) | Limit value recorded; verified by a decision attempt |
| B4 | Segregation of duties confirmed for the customer's users (nobody approves their own upload) | **Ready in code** (verified live on the demo for E2E-1002 — note: E2E-1002 is not seeded, so confirm it still exists on the hosted demo before relying on it) | SoD check run for this tenant's users |
| B5 | Login tested for each user (sign in, protected routes, sign out) | **Ready in process** (live verification done for the pilot roles) | Each user signs in once and signs out; result recorded |
| B6 | Password-reset path agreed (reset flow exists on `main` — Supabase-native, Phase 4a — but is not yet on the published frontend `f6487d4`, which predates Phase 4a; until Gate 5 publishes `db3fd9a`, the live path is still manual/dashboard reset by the founder) | **Founder decision** (document the manual procedure, or wait for the Gate 5 publish to bring the self-service flow live) | Written procedure the founder can run, or Gate 5 publish confirmation |

## Part C — Data loading

| # | Item | Status today | Evidence needed to mark Ready |
|---|---|---|---|
| C1 | Customer provides historical invoices, purchase orders, goods receipts, and contract prices (synthetic or anonymised first) | **Not started** | Files received; count recorded |
| C2 | Data validated before loading: totals present and positive, currency stated (PKR for approval), invoice numbers unique | **Ready in code** (matching and decision guards; missing/zero/negative totals fail closed for approval) | Validation report for the loaded set |
| C3 | Data loaded into the customer's tenant only; row counts reconciled against what was sent | **Ready in process** (seed/load procedures exist locally) | Reconciliation: sent vs loaded counts match |
| C4 | Matching run over the loaded data; exceptions reviewed with the customer before the pilot clock starts | **Ready in code** (matching engine verified in the Phase A baseline) | Exception count and reason breakdown shared with the customer |
| C5 | No real live invoices loaded unless the real-data gate (A6) was approved | **Blocked by A6** | Gate decision on file |

## Part D — Training and go-live

| # | Item | Status today | Evidence needed to mark Ready |
|---|---|---|---|
| D1 | Clerk training session held (one session): find an invoice, work an exception, check PO/GRN/contract evidence, hand over to the approver | **Ready in material** (tasks C1–C7 in `docs/validation/USABILITY_TEST_PLAN.md`) | Date, attendee, and questions recorded |
| D2 | Approver training session held (one session): approvals queue, total vs limit, SoD block, reject with a reason, audit trail | **Ready in material** (tasks A1–A6 in the usability test plan) | Date, attendee, and questions recorded |
| D3 | Weekly 30-minute review meeting scheduled (same time each week, 4 weeks) | **Not started** | Calendar invites sent |
| D4 | Support route agreed: who the customer contacts, and how fast they get an answer (no SLA is promised) | **Founder decision** (founder-only support today) | Contact and expected response written down — without promising an SLA |
| D5 | Go-live decision recorded: pilot clock starts on a named date | **Not started** | Date recorded in the pilot scope |

## Part E — During the pilot (weekly)

| # | Item | Done week 1 | Week 2 | Week 3 | Week 4 |
|---|---|---|---|---|---|
| E1 | Exceptions caught that would otherwise have been missed, counted | [ ] | [ ] | [ ] | [ ] |
| E2 | Time spent checking invoices, before and after, in hours | [ ] | [ ] | [ ] | [ ] |
| E3 | Feedback received from clerk and approver (use `FEEDBACK_TEMPLATE.md`) | [ ] | [ ] | [ ] | [ ] |
| E4 | Defects found that block the agreed scope, fixed or recorded | [ ] | [ ] | [ ] | [ ] |
| E5 | Month-end completed using PayableFix (week 4) | — | — | — | [ ] |

## Part F — Pilot close

| # | Item | Status |
|---|---|---|
| F1 | Success measures from the pilot scope filled in with actual numbers | [ ] |
| F2 | Go / no-go decision recorded in writing, with reasons | [ ] |
| F3 | If go: continuing terms agreed separately (price, data terms); real-data use still needs its own gate | [ ] |
| F4 | If no-go: customer data handled exactly as agreed (retention / deletion); tenant closed; reasons recorded in the scorecard | [ ] |
| F5 | Lessons recorded: what worked, what blocked, what to change before the next pilot | [ ] |

## What this checklist does not do

- It does not approve a pilot, set a price, or accept real data.
  Those are founder decisions (A3, A4, A6, A7).
- It does not replace the pilot scope. The scope
  (`docs/commercial/PAID_PILOT_SCOPE.md`) is the agreement; this
  checklist is the execution record.
- It does not promise any service level. Support is the founder,
  with no SLA.

## Related documents

- `docs/commercial/PAID_PILOT_SCOPE.md` — the pilot agreement
  this checklist executes.
- `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md` — the
  filter applied before onboarding (item A9).
- `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` — the
  answers checked against the customer's requirements (item A8).
- `docs/commercial/FEEDBACK_TEMPLATE.md` — the weekly feedback
  form (item E3).
- `docs/validation/USABILITY_TEST_PLAN.md` — the training task
  material (branch `docs/validation-kit`).
