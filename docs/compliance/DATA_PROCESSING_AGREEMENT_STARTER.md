# PayableFix — Data-Processing-Agreement Starter

**Status: DRAFT STARTER — NOT an agreement. NOT signed with anyone. NOT in force.**
**Date:** 2026-11-22.
**Flag for professional review (mandatory before any customer use):** this
starter has had no legal review. It is a list of clauses to discuss with a
lawyer, not a DPA. It must be rewritten by an appropriately qualified
professional, adapted to the customer's jurisdiction and contracts, and
approved by the founder before it is shown to any customer. **Do not send
this starter to a customer as if it were a DPA.**

## Purpose

When the first real-data pilot is agreed, the customer (controller) and
PayableFix (processor) need a data-processing agreement covering the points
below. This starter lists what must be in it, and what the honest answer is
today for each point. Anything marked "not yet" is a gap to close before real
data — not a clause to hide.

## Clauses to include (checklist for the lawyer)

### 1. Parties and roles

- [ ] Controller: the customer (legal name, address — to be completed per pilot).
- [ ] Processor: PayableFix / the founder's company (legal name, address — to
      be completed by the founder).
- [ ] Roles stated: customer is controller of the invoice and approver data;
      PayableFix is processor, processing only on the customer's documented
      instructions.

### 2. Subject matter, duration, nature, and purpose

- [ ] Subject matter: invoice files and extracted fields, POs, GRNs, contract
      prices, exceptions, decisions, approvals, mock/real ERP posting records,
      audit events (see `DATA_INVENTORY.md`).
- [ ] Duration: the pilot term (see `docs/commercial/PAID_PILOT_PREPARATION.md`).
- [ ] Purpose: invoice exception management with deterministic matching and
      human approval — nothing else. No training use, no secondary use.

### 3. Types of personal data and categories of data subjects

- [ ] Personal data: approver/clerk names and work email addresses; supplier
      contact details contained in invoices (if any — to be confirmed per
      pilot: the demo's synthetic invoices contain no real personal data).
- [ ] Data subjects: the customer's finance staff; supplier contacts named on
      invoices.
- [ ] **Honest position today:** no real personal data of any customer exists
      in the system. The categories above are what a pilot *would* involve.

### 4. Processor obligations

- [ ] Process only on documented instructions; notify the controller if an
      instruction appears to infringe data-protection law (wording per lawyer).
- [ ] Confidentiality: personnel (today: the founder only) bound by
      confidentiality.
- [ ] Security measures: the measures in `SECURITY_QUESTIONNAIRE_RESPONSES.md`
      — stated as they are, not as certifications. **Do not warrant SOC 2,
      ISO 27001, or any audit — none exists.**
- [ ] Subprocessor handling: see §5 below.
- [ ] Assistance with data-subject rights, breach notification, and impact
      assessments — timing and content to be agreed (see
      `INCIDENT_RESPONSE_PLAN.md`; notification duties for real data are
      undecided today).

### 5. Subprocessors

- [ ] List: Netlify (web), Render (API, Oregon), Supabase (database/Auth/
      storage, ap-southeast-1). See `INFRASTRUCTURE_AND_SUBPROCESSORS.md`.
- [ ] **Honest position today: no DPA is in place with any subprocessor.**
      The DPA must state how this is handled: either DPAs are obtained before
      real data, or the customer explicitly accepts the position, on advice.
      Do not list a subprocessor as "under DPA" when it is not.
- [ ] Change procedure: how the customer is told of a new subprocessor and
      whether they may object — to be agreed.

### 6. International transfers

- [ ] Transfer positions per provider (Render: Oregon; Supabase:
      ap-southeast-1; Netlify: global CDN by default). **No transfer
      assessment has been performed.** The DPA must state the transfer
      mechanism (or state that none is agreed yet) honestly — do not promise
      a residency or a transfer mechanism that has not been verified.

### 7. Security measures (to be stated as they are)

- Tenant isolation: RLS + FORCE RLS on all 20 tenant tables; restricted
  `ap_invoice_app` role; every repo query tenant-scoped.
- Authentication: Supabase Auth; password login disabled on the hosted API;
  login rate limit 5 per 60 s; Secure cookies; F2 security headers; CSP
  without `unsafe-eval` in production.
- Audit: hash-chained, append-only audit trail; every state change in the
  same transaction.
- **Stated gaps (must not be omitted):** no access-token revocation list
  (sign-out revokes the refresh token server-side; membership removal blocks
  a live token immediately — P6 §1 row 3); no MFA/SSO; no HttpOnly/SSR
  session handling (the migration is a future architectural decision — P6
  §2, founder approval required as a separate workstream); hosted session
  expiry unverified (gate G-4); no hosted backup (gate G-3); no penetration
  test; no certifications. A DPA that omits known gaps misleads the customer.

### 8. Breach notification

- [ ] Timing, content, and contact route — founder + legal decision, to be
      set before real data. **This starter makes no claim about any specific
      regulatory deadline.**
- [ ] Internal procedure: `INCIDENT_RESPONSE_PLAN.md`.

### 9. Audit rights

- [ ] Customer audit / inspection rights — to be agreed. Honest position: the
      customer can be given the verification evidence that exists (CI runs,
      smoke-test records, audit-chain verification output); there is no
      third-party audit report to share, because no audit has been performed.

### 10. Return and deletion at end of term

- [ ] Return/deletion of customer data at pilot end — to be agreed, and linked
      to the approved retention/deletion documents. Today both are **DRAFT
      proposals** (`RETENTION_POLICY_PROPOSAL.md`,
      `DATA_DELETION_PROCEDURE_PROPOSAL.md`). The DPA cannot promise a
      deletion procedure that has not been approved.
- [ ] Audit events: the append-only trigger means audit rows are preserved
      unless a separately authorised deletion is agreed (see the retention
      proposal's tension §1). State the position explicitly.

### 11. Term, termination, governing law

- [ ] To be completed by the lawyer with the founder (see
      `TERMS_OF_SERVICE_ISSUES.md`).

## What must happen before this starter is used

- [ ] Professional (legal) review and rewrite.
- [ ] Founder approval naming this document and version.
- [ ] Retention + deletion proposals approved.
- [ ] Subprocessor DPA position resolved and stated honestly.
- [ ] Incident-notification timing/content decided.
- [ ] Record the approval in `PLAN.md`.

## Related documents

- `DATA_INVENTORY.md`, `INFRASTRUCTURE_AND_SUBPROCESSORS.md`,
  `SECURITY_QUESTIONNAIRE_RESPONSES.md`.
- `INCIDENT_RESPONSE_PLAN.md`, `RETENTION_POLICY_PROPOSAL.md`,
  `DATA_DELETION_PROCEDURE_PROPOSAL.md` (DRAFTs).
- `PRIVACY_POLICY_DRAFT.md` (DRAFT).
