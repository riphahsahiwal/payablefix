# PayableFix — Paid Pilot Scope

**Status: TEMPLATE AND PROPOSAL ONLY. No pilot has been agreed. No
price has been set. No customer has expressed willingness to pay.
The scope below is a proposal to put to a prospect who has passed
the qualification checklist and the eight pilot questions — not
terms already agreed with anyone.**

## Part 1 — Scope template (fill in per prospect)

Copy this section for each pilot candidate and fill it in from what
they actually said. Do not copy the proposal numbers below into a
real scope without checking them against the prospect.

| Item | To fill in |
|---|---|
| Prospect (ID from the scorecard) | |
| Company, industry, size | |
| Pilot owner on their side (name and role) | |
| Budget owner (name and role) | |
| Start date / end date | |
| Users (roles and count) | |
| Invoice volume in scope (per month) | |
| Data provided by them (historical invoices, POs, GRNs, contracts — synthetic or anonymised) | |
| Success measures agreed before the start (see Part 2) | |
| Pilot fee | **To be set by the founder — no number is quoted until then** |
| Go / no-go decision date and form (in writing) | |
| What happens to their data at the end (retention / deletion) | **To be defined — no data-handling terms exist yet** |

## Part 2 — Minimal first-paid-pilot proposal

This is the smallest pilot that can still prove something. It is
built from the paid-pilot criteria in
`docs/validation/PAID_PILOT_CRITERIA.md` (branch
`docs/validation-kit`) and the Required / Deferrable split the
founder's master prompt defines. The final scope is driven by
actual customer requirements — if a prospect needs something in the
Deferrable list before they will pilot, that is a decision point,
not a reason to silently promise it.

### Duration

- **4 weeks, fixed.** Long enough to see a month-end, short enough
  to stay cheap.

### Users and data

- One company, one approver, up to two clerks.
- Historical or synthetic invoices only at first. Real live invoices
  only if the real-data readiness gate has been separately approved
  by the founder.
- Purchase orders, goods receipts, and contract prices provided by
  the customer (historical or anonymised), loaded by us.

### What we do

- Set up their tenant, load their historical invoices, train the
  users (one session per role).
- Meet weekly for 30 minutes to review exceptions.
- Fix defects found during the pilot that block the pilot's agreed
  scope. New features are not built during the pilot.

### What they do

- Use PayableFix for real invoice checking during the pilot.
- Give feedback weekly.
- Name one person who owns the pilot on their side.

### Success measures (agreed before the pilot starts)

- Exceptions caught that would otherwise have been missed, counted.
- Time spent checking invoices, before and after, in hours.
- At least one month-end completed using PayableFix.
- A go / no-go decision at the end, in writing.

### What the pilot is not

- Not a free trial, not a permanent deployment, not a promise of
  ERP integration, not a promise of any feature that does not exist
  today.
- Not a service-level promise (uptime, response time) beyond the
  free hosting that exists today.
- No exclusivity, no custom development, no data migration from
  their old system.

## Part 3 — Required vs Deferrable

### Required for the first paid pilot

These must be true before the first paying pilot customer is
accepted. If any one is not true, the pilot does not start.

1. **Secure approval controls.** The F1/F3 security fixes are merged
   (2026-11-19, PR #4, `e79a952`), deployed (main @ `23d622d`), and
   verified live, including the post-release smoke test (2026-11-24).
   Hosted approvals, rejections, and postings stay paused under the
   founder's financial-action hold until the founder lifts it.
   (Founder decision 5.1/5.2.)
2. **Reliable invoice review.** The matching, explanation,
   approval, and audit features work as verified in the Phase A
   baseline, and the pilot's agreed scope uses only features that
   exist and are tested. Scanned invoices are handled by manual
   entry, stated honestly — not by OCR that has not met its gate.
3. **Tenant isolation.** The customer's data is isolated by
   row-level security on every table, with the restricted
   application role, and verified by the existing cross-tenant
   tests. No customer ever sees another customer's data.
4. **Audit evidence.** Every state change writes an audit event in
   the same transaction, hash-chained, and the chain verifies. The
   pilot's decisions are provable afterwards.
5. **Customer data controls.** Roles, approval limits, and
   segregation of duties are configured for the customer's users;
   who can see and decide what is written down before the pilot
   starts; data handling, retention, and deletion terms for the
   customer's data exist in writing before their data is loaded.
   (Terms do not exist yet — this is a founder task before the
   first pilot.)
6. **Verified backup and recovery before real data.** A hosted
   backup exists, a restore into a scratch target has been drilled
   and passed, and the recovery point and time objectives are
   written down. Until then, the pilot uses synthetic or historical
   data only — never live invoices. (Founder authorization
   required; see dashboard item 5.3.)

### Deferrable — not required for the first paid pilot

These are explicitly not blockers. A prospect who requires one of
them as a precondition is not a first-pilot candidate (see the
qualification checklist disqualifiers); the requirement is recorded
and becomes a roadmap decision, not a pilot promise.

1. **Advanced OCR.** Scanned-invoice reading that meets the ≥0.95
   overbilling-recall gate. Deferred: manual entry covers the
   pilot, and OCR work waits for customer discovery to establish
   its value and for permission to use an appropriate evaluation
   dataset.
2. **Multiple ERP integrations.** Any real ERP posting. Deferred:
   the pilot runs standalone or with manual export; the mock ERP
   stays mock.
3. **Enterprise analytics.** Reporting, dashboards beyond the
   existing one, trend analysis, and export analytics. Deferred.
4. **Advanced AI features.** Anything beyond the template-only
   explainer — including any language-model feature that touches
   decisions. Deferred: the rule stands that AI reads and explains,
   deterministic code decides, and humans approve.
5. **Broad customer self-service onboarding.** Self-registration,
   self-serve tenant creation, and public signup. Deferred: the
   pilot is set up by us, for one customer at a time. There is no
   self-registration in the product, and none is planned for the
   first pilot.

## Part 4 — What the pilot does NOT include

- No real-money payments through the product. Ever. PayableFix
  does not pay suppliers.
- No automatic approvals. A human approves every decision.
- No ERP posting. The mock ERP stays mock.
- No service-level promise beyond the free hosting that exists
  today.
- No exclusivity, no custom development, no data migration from
  their old system.

## Part 5 — Ending the pilot

- At the end of week 4, the go / no-go decision is recorded in
  writing, with the success measures from Part 2 filled in.
- **Go:** the terms of a continuing subscription are agreed
  separately, including price (set by the founder) and the
  data-handling terms. A go does not automatically start real-data
  use — that gate is separate.
- **No-go:** the customer's data is handled exactly as agreed in
  the scope template (retention / deletion), their tenant is
  closed, and the reasons are recorded in the scorecard. A no-go
  is a result, not a failure — it is recorded honestly.

## Related documents

- `docs/validation/PAID_PILOT_CRITERIA.md` — the eight evidence
  questions and the proposed pilot terms this scope is built from
  (branch `docs/validation-kit`).
- `docs/validation/VALIDATION_SCORECARD.md` — where the pilot
  outcome is recorded (branch `docs/validation-kit`).
- `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md` — the
  filter applied before a pilot discussion is opened.
- `docs/commercial/ONBOARDING_CHECKLIST.md` — the setup steps for
  a pilot once agreed.
- `docs/commercial/PRICING_DISCOVERY.md` — how the pilot fee is
  discovered (no price is set in this document).
