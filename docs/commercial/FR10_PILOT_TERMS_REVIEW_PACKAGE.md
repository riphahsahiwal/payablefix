# PayableFix — FR-10 Pilot Terms: Review Package for Qualified Legal Review

**Scope:** FR-10 (D-05). Pilot terms only — DPA, privacy, retention, deletion.
**Status:** REVIEW PACKAGE — prepared for the founder. **Nothing in this
package is legally approved, agreed, or in force.** The four drafts listed
in §1 are drafts. They must not be shown to a customer as agreed terms.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews, 0 contacts, 0 commitments, 0 paying
customers. No customer has seen any of these drafts.

## 1. What exists (the review basis)

| # | Document (path) | Status on `main` | What it is |
|---|---|---|---|
| 1 | `docs/compliance/DATA_PROCESSING_AGREEMENT_STARTER.md` | DRAFT STARTER, no legal review | Clause checklist for a DPA (parties/roles, subject matter, data types, processor obligations, subprocessors, transfers, security, breach, audit, return/deletion, term/governing law) |
| 2 | `docs/compliance/PRIVACY_POLICY_DRAFT.md` | DRAFT, no legal review | 11-section privacy policy draft (collection, use, sharing, storage, retention, rights, security, incidents, changes, contact) |
| 3 | `docs/compliance/RETENTION_POLICY_PROPOSAL.md` | DRAFT PROPOSAL, no legal review | Retention proposal; audit events + invoices + files + posting records at life-of-relationship + **7 years (placeholder, not a legal conclusion)**; auth identities 30 days after leaving |
| 4 | `docs/compliance/DATA_DELETION_PROCEDURE_PROPOSAL.md` | DRAFT, no legal review | 5-step deletion procedure (receive/validate, founder authorisation, identify scope, delete, verify/record); audit events are NOT deleted in a routine deletion |
| 5 | `docs/compliance/TERMS_OF_SERVICE_ISSUES.md` | Issues checklist, no legal review | Decisions a ToS must cover (scope, acceptable use, service levels NOT to promise, liability, data, fees/term/termination, governing law) — explicitly: do not draft the ToS first |
| 6 | `docs/compliance/INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Inventory, 2026-11-22 | Subprocessor inventory. **No DPA is in place with any provider listed.** |
| 7 | `docs/compliance/CUSTOMER_DATA_HANDLING_POLICY.md` | Policy (synthetic data today) | Handling rules; preconditions before real data |

**Recommendation carried from the decision package (not a decision):**
approve drafts 1–4 only as the *basis* for qualified legal review and
rewrite — never as agreed terms. This package prepares that review; it
does not perform it and does not substitute for it.

## 2. What is missing (do not hide these from counsel)

1. **No legal review of any kind** has been performed on any draft.
2. **No counsel is engaged or named.** No fee is quoted anywhere.
3. **No governing law / jurisdiction is chosen.** The drafts leave it open;
   the customer is expected to be in Pakistan (founder's market) but no
   pilot customer's jurisdiction is known — no customer exists yet.
4. **No subprocessor DPA exists** (Netlify, Render, Supabase). Honest
   positions today: no DPA in place with any subprocessor; no transfer
   assessment performed (Render: Oregon; Supabase: ap-southeast-1;
   Netlify: global CDN); no SOC 2 / ISO 27001 / pen test exists and none
   may be warranted.
5. **The 7-year audit figure is a placeholder**, not a legal conclusion.
6. **The audit-permanence vs deletion-rights tension is unresolved.**
   The audit log is append-only by trigger — a deletion request reaching
   audit events cannot be honoured by editing the chain without destroying
   the evidence. Options (i)/(ii)/(iii) in §3, Q5 — none chosen.
7. **No incident-notification timing, content, or contact route** is set
   for real data (FR-10(f)).
8. **No data-subject-rights procedure** exists beyond the deletion
   proposal (access, correction, objection — unaddressed).
9. **No signed terms exist with anyone.** There is no pilot agreement to
   attach these terms to yet (see `E02_CUSTOMER_ACQUISITION_AND_PAID_PILOT_SIGNING.md`).
10. **No company legal name / address is recorded** for the processor
    party — the founder must supply it (the DPA starter leaves it blank).

## 3. Exact questions for counsel (send these verbatim with the drafts)

- **Q1 — Review basis.** Are drafts 1–4 a sound basis for pilot terms, or
  does any of them need to be discarded and rewritten from scratch?
- **Q2 — DPA completeness.** What is missing from the DPA starter for a
  controller–processor agreement covering invoice files, extracted fields,
  POs, GRNs, contract prices, exceptions, decisions, approvals, ERP
  posting records, and audit events — processed only on documented
  instructions, with no training or secondary use?
- **Q3 — Privacy policy.** Is the privacy draft adequate for the pilot's
  actual collection (approver/clerk names and work emails; supplier
  contact details where present on invoices), and what must change before
  it is published?
- **Q4 — Retention figure.** Is life-of-relationship + 7 years for audit
  events, invoices, exceptions, decisions, approvals, files, and posting
  records defensible for a Pakistani pilot customer, or should the figure
  be different? What, if anything, requires longer?
- **Q5 — Audit vs deletion.** Which option should the contract adopt:
  (i) keep audit events with actor identities pseudonymised; (ii) keep
  the events but delete the link to the person; or (iii) treat audit
  retention as overriding deletion for the retention period, and say so
  in the contract? What does each option require us to build or to stop
  promising?
- **Q6 — Subprocessors.** For Netlify (web), Render (API, Oregon), and
  Supabase (ap-southeast-1): must we obtain DPAs (or equivalents) from
  each before real data, or may the customer explicitly accept the
  position on advice? Is a transfer assessment required, and what must
  it cover?
- **Q7 — Incident notification.** What breach/incident notification
  timing, content, and contact route should the pilot agreement promise
  for real data — and what must we NOT promise (no response-time promise
  exists today)?
- **Q8 — Deletion in practice.** Does the 5-step deletion procedure
  (founder authorisation, scope identification, deletion, verification,
  audit-chain re-verification) satisfy a deletion request, including for
  backup copies once backups exist — or must backups age out, and within
  what window?
- **Q9 — ToS order of work.** The issues checklist says do not draft the
  ToS first. What should the pilot agreement contain instead, and in what
  order should the ToS follow?
- **Q10 — What we must stop saying.** Are there statements in the drafts
  or in the sales kit (`docs/commercial/`) that overstate our position
  (security, retention, deletion, subprocessors) and must be corrected
  before any customer sees them?

## 4. Fee-quote request (text to send — DO NOT send without a founder decision)

> Subject: Fixed-fee quote request — review of pilot data terms for a
> B2B invoice-verification pilot (PayableFix)
>
> We are preparing a first paid pilot with one customer (one company,
> one approver, up to two clerks, four weeks; real supplier invoices
> processed in a single-tenant hosted system). We have four draft
> documents (data-processing-agreement starter, privacy-policy draft,
> retention proposal, deletion-procedure proposal) plus a terms-of-service
> issues checklist and a subprocessor inventory (Netlify, Render,
> Supabase — no subprocessor DPA in place). None has had legal review.
>
> Please quote a fixed fee (and timeline) for: (1) reviewing the four
> drafts and the issues checklist; (2) rewriting them into pilot-ready
> terms, including the subprocessor position and incident-notification
> terms; (3) answering the ten questions listed in our review package
> (retention figure, audit-vs-deletion tension, governing law /
> jurisdiction for a Pakistani pilot customer); (4) one round of
> revisions after our comments. Please also state: your relevant
> experience, any conflicts, what you need from us to start, and whether
> any part of the work would be charged hourly instead of fixed-fee.
>
> No engagement is agreed by this request. We will confirm in writing
> before any work starts.

**Record:** no counsel fees are authorized. Engaging any paid adviser —
including the adviser this text is sent to — needs a **separate founder
decision** after the quote is received. Obtaining a quote commits nothing.
Do not present the quote request as an engagement.

## 5. What the founder must decide (FR-10 reply)

1. Approve drafts 1–4 as the review basis (or direct changes / reject).
2. Engage counsel for the review — and name the adviser — or proceed
   without counsel (recorded decision, with the exposure stated).
3. The 7-year figure: accept, change, or leave to counsel (recommended:
   leave to counsel — see Q4).
4. The audit-vs-deletion tension: option (i)/(ii)/(iii), or leave to
   counsel (recommended: leave to counsel — see Q5).
5. Subprocessor DPAs: obtain before real data, or explicit customer
   acceptance on advice (Q6).
6. Incident-notification timing, content, and contact route (Q7).

**Reply format:** `FR-10: engage counsel to review the four drafts;
7-year figure and audit-vs-deletion tension left to counsel` (or the
founder's amendments). Completion evidence: signed/agreed terms, or a
recorded decision to proceed without counsel; counsel review outcome
recorded if engaged.

## 6. What this package does not do

- It does not approve any draft, agree any term, or authorize showing a
  draft to a customer.
- It does not name, contact, or engage counsel.
- It does not set governing law, retention, or notification terms.
- It does not change any existing draft — the drafts stay as they are
  until counsel rewrites them or the founder directs changes.

## Related documents

- `docs/compliance/DATA_PROCESSING_AGREEMENT_STARTER.md`,
  `PRIVACY_POLICY_DRAFT.md`, `RETENTION_POLICY_PROPOSAL.md`,
  `DATA_DELETION_PROCEDURE_PROPOSAL.md`, `TERMS_OF_SERVICE_ISSUES.md`,
  `INFRASTRUCTURE_AND_SUBPROCESSORS.md`, `CUSTOMER_DATA_HANDLING_POLICY.md`
- `docs/project/FOUNDER_DECISION_REGISTER.md` FR-10;
  `~/workspace/release-exec-logs/decision-package/FINAL_DECISION_PACKAGE.md` §4.2
- `docs/commercial/E02_CUSTOMER_ACQUISITION_AND_PAID_PILOT_SIGNING.md`
  (the pilot agreement these terms attach to)
