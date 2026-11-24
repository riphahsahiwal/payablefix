# PayableFix — Privacy Policy (DRAFT)

**Status: DRAFT — NOT an approved policy. NOT published. NOT in force.**
**Date:** 2026-11-22.
**Flag for professional review (mandatory before any customer use):** this
draft has had no legal review. It must be reviewed by an appropriately
qualified professional, adapted to the customer's jurisdiction and the pilot
agreement, and approved by the founder before it is shown to any customer or
published anywhere. **Do not copy this draft into a customer agreement,
website, or pilot document without that review and approval.**

**Scope of this draft:** the PayableFix product as built (web app + API +
Supabase). It is written for the future real-data case. Today the hosted demo
processes **synthetic test data only** and the only real personal data held is
the two pilot users' email addresses and Auth identities.

---

## DRAFT — PayableFix Privacy Policy

### 1. Who we are

[COMPANY NAME, ADDRESS, AND CONTACT DETAILS — TO BE COMPLETED BY THE FOUNDER.
Do not publish this draft with these fields blank.]

### 2. What data we collect

- **Invoice data you upload:** invoice files (PDF/images) and the fields
  extracted from them (invoice number, dates, line items, quantities, prices,
  totals, tax, currency, vendor references), plus the purchase orders,
  goods-received notes, and contract prices you provide for matching.
- **Exception and decision data:** exceptions raised by the deterministic
  matching rules, approve/reject decisions, the identity of the person who
  decided, and the audit events recording every state change.
- **Account data:** your name, work email address, role (clerk / approver /
  admin), and approval limit — as set up by your administrator.
- **Technical data:** request identifiers, error records, and platform logs.
  We do not log invoice document text, credentials, or tokens.

We do not collect payment card or bank account data. The product does not
execute payments.

### 3. How we use your data

- To match your invoices against your purchase orders, goods-received notes,
  and contract prices; to explain exceptions; and to record human approval
  decisions and post approved invoices to your ERP (mock adapter in the demo;
  your real ERP only under the pilot agreement).
- To maintain the audit trail of every decision.
- To operate, secure, and support the service.
- We do **not** use your data to train models, for marketing, or for any
  purpose other than providing the service you agreed to. The hosted
  configuration runs with no LLM provider (`LLM_PROVIDER=none`); no invoice
  data is sent to any language-model provider.

### 4. Who we share it with

- Our hosting providers, who store and serve the service on our behalf:
  Netlify (web hosting), Render (API hosting, Oregon), Supabase (database,
  authentication, and file storage, ap-southeast-1). **[DRAFT NOTE: no
  data-processing agreement is in place with any of these providers yet.
  This section must be completed — with the DPA position stated honestly —
  before the policy is used.]**
- Nobody else, unless required by law or agreed with you in writing.

### 5. Where your data is stored

[TO BE COMPLETED AFTER THE RESIDENCY POSITION IS VERIFIED AND AGREED. Do not
promise a country or region until it is verified — the web tier is served
through Netlify's global CDN by default.]

### 6. How long we keep it

[TO BE COMPLETED FROM THE APPROVED RETENTION POLICY — see
`RETENTION_POLICY_PROPOSAL.md`, currently a **DRAFT proposal**. Do not insert
a retention period here until the founder approves one on professional
advice.]

### 7. Your rights

[TO BE COMPLETED ON PROFESSIONAL ADVICE FOR THE APPLICABLE JURISDICTION —
access, correction, deletion, restriction, portability, and objection rights,
and how to exercise them. Note: the audit log is append-only by design; the
interaction between deletion rights and audit retention must be stated here
once it is decided — see `RETENTION_POLICY_PROPOSAL.md`.]

### 8. Security

Access is role-based and tenant-isolated (row-level security on every tenant
table, enforced through a restricted database role). Sign-in is through
Supabase Auth; password login to the API is disabled. Every state change is
recorded in a hash-chained, append-only audit trail. **[DRAFT NOTE: do not
add claims here about certifications, audits, encryption standards, or
guarantees — none have been verified. See `SECURITY_QUESTIONNAIRE_RESPONSES.md`
for what can honestly be said.]**

### 9. Incidents

If we discover a security incident affecting your data, we will tell you
[TO BE COMPLETED — notification timing and content are founder + legal
decisions, to be set in the pilot agreement before any real data is
processed. See `INCIDENT_RESPONSE_PLAN.md`.]

### 10. Changes to this policy

[TO BE COMPLETED — how changes are notified and when they take effect.]

### 11. Contact

[TO BE COMPLETED BY THE FOUNDER — the contact address for privacy questions
and rights requests.]

---

## What must happen before this draft is used

- [ ] Founder completes §§1, 5, 6, 7, 9, 10, 11.
- [ ] Professional (legal) review, and the reviewer's changes applied.
- [ ] Founder approval naming this document and version.
- [ ] Retention policy approved (`RETENTION_POLICY_PROPOSAL.md`).
- [ ] DPA position with Netlify / Render / Supabase resolved and stated
      honestly in §4.
- [ ] Record the approval in `PLAN.md`; update this document's status line
      from DRAFT to APPROVED with the date.

## Related documents

- `CUSTOMER_DATA_HANDLING_POLICY.md` — handling rules.
- `RETENTION_POLICY_PROPOSAL.md`, `DATA_DELETION_PROCEDURE_PROPOSAL.md` (DRAFTs).
- `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT).
- `PRIVACY_POLICY_DRAFT.md` (this file) — do not confuse this draft with an
  approved policy.
