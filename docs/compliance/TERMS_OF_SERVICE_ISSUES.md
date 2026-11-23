# PayableFix — Terms-of-Service Issues Checklist

**Scope:** issues to resolve before any Terms of Service (ToS) is drafted,
approved, or shown to a customer. **Status:** 2026-11-23 (reconciled
Phase 13).
**DRAFT — checklist only, pending suitable (professional) review. This is
a checklist, not a ToS.** No ToS exists. Nothing here is legal advice and
nothing here binds anyone. Every item needs a founder decision and
professional review before a ToS is produced. Do not show this checklist
to a customer as if it were terms.

## Issues to decide (founder + professional review)

### Scope and parties

- [ ] Who is the contracting entity (company name, address, registration)?
      The founder completes this; the agent does not invent it.
- [ ] Who is the customer (the business, not the individual user)? Are
      individual users bound, or only the customer's organisation?
- [ ] What exactly is the service (invoice exception management with
      deterministic matching, human approval, mock-or-real ERP posting)? The
      ToS must describe what the product **does** — including that the LLM
      explains but never decides, and that nothing is auto-approved — not a
      broader promise.
- [ ] Is the first engagement a paid pilot under a separate pilot agreement,
      with the ToS applying after? (See `docs/commercial/PAID_PILOT_SCOPE.md`
      on the `docs/commercial-readiness` branch and
      `docs/commercial/PAID_PILOT_PREPARATION.md` in this worktree.)

### Acceptable use and customer duties

- [ ] Synthetic vs real data: the ToS must state what the customer may upload
      (real invoices only under an agreed pilot) and that uploading real
      personal data of third parties without a lawful basis is the customer's
      responsibility.
- [ ] The customer must provide accurate POs, GRNs, and contract prices —
      matching is only as good as the reference data. State the consequence
      honestly: bad reference data produces bad exceptions, and the product
      does not detect that.
- [ ] No uploading of payment credentials, no use of the product to execute
      payments (it does not execute payments), no attempt to bypass
      segregation of duties, approval limits, or tenant isolation.
- [ ] No reverse-engineering, no automated scraping, no load that exceeds the
      free-tier limits the service runs on (until hosting changes).

### Service levels — what NOT to promise

- [ ] **No uptime SLA.** The service runs on free tiers: Render sleeps after
      ~15 min idle, Supabase pauses after 7 days without activity, monitoring
      is 6-hourly with observed missed/late slots. Any SLA would be false.
      The ToS must state availability is best-effort unless and until hosting
      changes and an SLA is agreed.
- [ ] **No backup guarantee.** No hosted backup exists; RPO 24h / RTO 48h are
      provisional planning targets, not guarantees. The ToS must not promise
      backup, restore, or data recovery until gate G-3 is met.
- [ ] **No support response-time promise** until the founder sets one. Today
      the founder is the whole support path.
- [ ] **No accuracy guarantee for OCR/extraction.** Hosted OCR is disabled;
      the pilot runs on the text layer. On scans, measured overbilling
      recall is 0.75 (Tesseract) / 0.5833 (RapidOCR) against the 0.95
      production gate — OCR is **not** production-ready, and the "1.0"
      figure is the text-layer V1 set (200/200), which contains no OCR
      (`docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md`, 2026-11-23). The ToS
      must not state an extraction accuracy.

### Liability, warranties, and disclaimers

- [ ] Warranty disclaimer for the free-tier / pilot nature of the service
      (professional advice on wording).
- [ ] Liability cap — founder + professional advice. No figure is proposed here.
- [ ] The deterministic-matching disclaimer: the product flags variances
      against the customer's own reference data; it does not verify the
      underlying commercial truth of an invoice, and the human approver
      remains responsible for the decision.
- [ ] Currency: non-PKR invoices cannot be finally approved (Admin is
      escalation/review only); zero/negative totals fail closed. The ToS must
      state the supported-currency position once gate C-1 (currency policy)
      is decided — do not write the ToS before C-1.

### Data, privacy, and security

- [ ] Incorporate (by reference) the approved privacy policy and DPA — both
      are currently drafts (`PRIVACY_POLICY_DRAFT.md`,
      `DATA_PROCESSING_AGREEMENT_STARTER.md`). The ToS cannot be finalised
      before they are.
- [ ] Subprocessors: Netlify, Render, Supabase — with the honest statement
      that no DPA is in place with any of them yet (see
      `INFRASTRUCTURE_AND_SUBPROCESSORS.md`).
- [ ] Data residency: no commitment until verified (see the privacy-policy draft §5).
- [ ] Incident notification: timing and content to be set in the pilot
      agreement (see `INCIDENT_RESPONSE_PLAN.md`).

### Fees, term, termination

- [ ] Price: **none exists** (gate C-3 — founder sets the price). No ToS can
      state fees until C-3 is decided. Do not publish prices or make binding offers.
- [ ] Paid-pilot fee, duration, and what happens at the end (see
      `docs/commercial/PAID_PILOT_PREPARATION.md`): trial-to-paid framework,
      exit criteria, and what happens to the customer's data at exit — all
      founder decisions.
- [ ] Termination for breach, and the data-return/deletion position on
      termination (links to the approved retention/deletion documents, once
      approved).
- [ ] Free-tier change: if hosting moves off free tiers, who bears the cost
      and how the customer is told — founder decision.

### Governing law and disputes

- [ ] Governing law and jurisdiction — founder + professional advice. No
      jurisdiction is assumed here (the founder is in Pakistan; the product
      is Pakistan-focused later — neither fact decides the governing law).

## Order of work (do not draft the ToS first)

1. Founder decides: currency policy (C-1), credit-note workflow (C-2), price
   (C-3), pilot terms (C-4), first target ERP (C-6).
2. Retention + deletion proposals approved (or explicitly rejected and rewritten).
3. Privacy policy + DPA starter reviewed by a professional and approved.
4. This checklist completed item by item, with the decisions recorded.
5. Only then is a ToS drafted — by or with a professional — and approved by
   the founder naming the document and version.

## Related documents

- `PRIVACY_POLICY_DRAFT.md`, `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFTs).
- `CUSTOMER_DATA_HANDLING_POLICY.md`, `INFRASTRUCTURE_AND_SUBPROCESSORS.md`.
- `docs/project/REMAINING_GATES.md` — gates C-1–C-6, G-3, G-5.
