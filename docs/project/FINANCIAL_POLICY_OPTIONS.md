# Financial Policy Options — PayableFix (P2, 27% program)

Date: 2026-11-22. Scope: business rules the code either enforces,
leaves open, or has not decided. Sources: `apps/api/src/ap_invoice/
domain/matching.py` (Tolerances, reason codes, `match_invoice`,
`decide_exception` fail-closed guards), `services/exceptions.py`,
`services/erp_posting.py`, `DATABASE.md`, PRD. Nothing here changes
code: items marked (2) need a founder decision before implementation;
items marked PROPOSAL are recommendations, not policy.

Classification: **(1)** already supported · **(2)** required for the
current MVP · **(3)** dependent on the first customer's processes ·
**(4)** deferred beyond the first pilot.

## What the system already decides (ground rules, do not re-litigate here)

- Deterministic code decides; the LLM only explains; humans approve.
- Money is `Decimal`/`numeric`; tolerances today: price 0%, qty 2%,
  amount 0.01, confidence threshold 0.70.
- Approval is fail-closed: missing/zero/negative/non-finite total,
  non-PKR (or missing) currency, approver without an explicitly
  configured limit, or total above the limit all block APPROVE for
  every role including admin. Admin is exempt from the *limit* only.
  REJECT is never blocked by these guards (it authorises no payment).
- Zero/negative totals are credit notes or adjustments and need a
  separately specified workflow (stated in `decide_exception`).
- No currency conversion anywhere; foreign-currency invoices escalate
  to admin (who may reject or defer, never approve).
- Segregation of duties: uploader / last field editor cannot decide.
- Only `approved` invoices post to ERP; posting is idempotent and
  re-verifies the approval is still valid.

## Options table

### 1. Unsupported currencies
- **(1) Supported as fail-closed.** Non-PKR vs a PKR PO raises
  `CURRENCY_MISMATCH` (medium severity); approval is blocked for all
  roles. INV-2026-207 (USD 342,694.42) is the live example: open,
  undecided, admin is escalation/review only.
- Open question: which currencies, if any, may ever be approved, and
  by whom? **PROPOSAL (2):** keep fail-closed for the first pilot;
  any approved currency needs a per-currency approver list from the
  founder, not an engineering default.

### 2. Currency conversion
- **(3) Customer-dependent.** No conversion exists; none is proposed
  for MVP. Options: (a) no conversion ever — non-PKR invoices are
  rejected or paid outside the system; (b) convert at the SBP rate on
  the invoice date, recorded with rate + source in the audit event;
  (c) convert at the payment date rate. Each changes the payable
  amount, so the choice is the customer's finance policy, not a code
  default. Tests needed: rate-source recording, rounding, re-match
  after a rate change. **PROPOSAL:** (a) for the first pilot.

### 3. Credit notes
- **(2) Required for MVP — as a defined workflow, not as silent
  approval.** Today a credit note (negative total) cannot be approved
  at all: the fail-closed guard blocks it, which is safe but leaves
  the clerk with no path. Options: (a) treat a credit note as its own
  document type with a separate approval chain (approver + admin);
  (b) net it against the original invoice and approve the net;
  (c) keep blocking and handle credit notes outside the system.
  **PROPOSAL:** (a), with the credit note linked to the original
  invoice id in evidence. Tests needed: negative-total guard
  exemption scoped to the credit-note type only; SoD still applies;
  audit shows the linkage.

### 4. Debit notes
- **(4) Deferred.** Same shape as credit notes with the sign
  reversed; no customer has asked for it. Revisit only with a
  credit-note workflow to mirror.

### 5. Duplicate invoices
- **(1) Supported.** `DUPLICATE_INVOICE` (same vendor + number +
  total + date as an earlier invoice) forces an exception; the
  duplicate link is shown on the invoice detail page. Exact-match
  only: near-duplicates (same number, different total) are not
  flagged as duplicates — they surface through the totals/price
  checks instead.
- **(3)** Whether fuzzy duplicates (same vendor + amount within a
  window, different number) should also flag is customer-dependent;
  false positives here block legitimate resubmissions.

### 6. Partial payments
- **(4) Deferred.** The system has no payment execution and no
  partial-payment state; an invoice is approved in full or not at
  all. Partial payment needs a payment ledger, which is out of MVP
  scope by design (no payment execution is a standing rule).

### 7. Taxes
- **(1) Supported, narrowly.** Tax total is recomputed at the
  contract rate (18% in the seed data) with a 0.01 tolerance;
  mismatch raises `TAX_MISMATCH`. Mixed tax lines (e.g. GST + WHT
  on one invoice) are NOT modelled: the parser takes the `Tax (…%)`
  line, and a second tax line is ignored (see OCR eval
  `docs/ocr/OCR_EVAL_27PCT.md`, mixed_tax category).
- **(2) Required for MVP:** a founder ruling on whether WHT-style
  second tax lines must be recognised before the first pilot, or
  whether such invoices go to manual review with a `TAX_MISMATCH`
  explanation. **PROPOSAL:** manual review + a clear explanation for
  now; multi-tax support is a (3) once a customer shows a real
  multi-tax invoice.

### 8. Discounts
- **(3) Customer-dependent.** No discount field exists; a discounted
  invoice whose lines sum above the printed total raises
  `TOTAL_MISMATCH`. Options: (a) a discount line type with its own
  evidence; (b) treat the discount as a line with a negative amount.
  Needs a real customer invoice showing how discounts are printed.

### 9. Rounding
- **(1) Supported.** Amount tolerance 0.01; tax/total printed to
  2dp. Rounding differences at or below one paisa-equivalent pass;
  anything larger is an exception. No change proposed for MVP.

### 10. PO mismatches
- **(1) Supported.** `PO_NOT_FOUND`, `PO_CLOSED`, `PRICE_ABOVE_PO`,
  `QTY_EXCEEDS_GRN` (cumulative across invoices, prior invoiced
  quantities reserved until rejection). A missing PO number is an
  exception, never an auto-match.

### 11. Missing supplier info
- **(1) Supported.** Unknown vendor → `VENDOR_UNKNOWN` + `PO_NOT_FOUND`;
  the invoice cannot clear. The clerk corrects the vendor manually
  (PATCH fields → re-match), which is audited.

### 12. Multiple approval levels
- **(2) Required for MVP — decision, not code.** Today one approver
  (within limit, not the uploader) decides. Options: (a) single level
  (current) for the pilot; (b) two levels above a threshold (e.g.
  > PKR 500,000 needs approver + admin); (c) amount-banded levels.
  **PROPOSAL:** (a) for the first pilot, with the threshold question
  (b) put to the founder before the second customer. Tests needed for
  (b): second-decision state machine, SoD across levels, audit chain
  across both decisions.

### 13. Delegated approvals
- **(4) Deferred.** No delegation exists; an absent approver blocks
  the queue. Delegation needs time-boxed grants + audit, and is a
  known SoD risk (delegate must not be the uploader). Do not build
  until a customer names the delegation pattern they use.

### 14. Approval limits
- **(1) Supported.** Per-membership limit (approver PKR 500,000 in
  seed); admin exempt from the limit only. An approver with no limit
  configured cannot approve anything (fail-closed). The UI shows the
  limit on the decision screen; the server enforces it.
- **(2)** The founder must confirm the pilot limits per approver
  (the 500,000 seed value is demo data, not policy).

### 15. Disputed / voided invoices
- **(2) Required for MVP — as a status, not a decision path.**
  Today an invoice can be rejected, but there is no "disputed" or
  "voided" state: a supplier dispute after approval has no
  representation, and a voided invoice still counts its quantities
  as reserved until rejected. Options: (a) add `disputed`/`voided`
  invoice states that release reserved quantities and block ERP
  posting; (b) handle disputes as a rejection reason only.
  **PROPOSAL:** (a), minimal: voided releases quantities, disputed
  blocks posting, both are audited state changes. Tests needed:
  quantity release on void, posting blocked while disputed,
  re-match behaviour.

### 16. Exception reopenings
- **(2) Required for MVP — decision needed.** Today decisions are
  final: a decided exception returns 409 on a new decision, and
  only an exact replay by the same decider is accepted. There is no
  reopen. Options: (a) keep final (current) — a wrong decision is
  corrected by a new exception/credit note, not by editing history;
  (b) admin-only reopen with a mandatory reason, writing a new
  audit event that references the original decision. **PROPOSAL:**
  (a) for the first pilot — reopening rewrites an audited decision
  and weakens the audit trail; revisit only if a customer requires
  it, as (b) with a separate design review.

### 17. ERP posting failures
- **(1) Supported, narrowly.** Posting is idempotent; only approved
  invoices post; the approval is re-verified at post time; a failed
  post leaves the invoice `approved` (not `posted`) with an error.
  What is missing: a retry policy and an operator-visible posting
  status history beyond the latest result.
- **(2)** For the pilot: the UI already shows ERP posting status on
  the invoice detail page; the founder should confirm the retry
  rule (manual retry only, never automatic repost — automatic
  reposting risks double-posting into the customer's ERP).
  **PROPOSAL:** manual retry only.

### 18. Approval-limit displays
- **(1) Supported.** See §14. Note for the demo: the seed approver
  limit (PKR 500,000) is demo data; the UI must never present seed
  values as policy (see `docs/demo/DEMO_EXPERIENCE.md`).

### 19. Invoice date / backdating
- **(3) Customer-dependent.** No rule today on invoice dates in the
  future or far in the past. Whether to flag future-dated or
  stale-dated invoices is the customer's AP policy. **PROPOSAL:**
  no rule for the first pilot; record the question for onboarding.

### 20. Tolerances per customer
- **(3) Customer-dependent.** Tolerances are per-tenant settings in
  the database (price 0%, qty 2%, amount 0.01, confidence 0.70)
  and are already tenant-scoped, so a per-customer setting is a
  configuration change, not a code change. The founder/customer must
  approve any loosening: raising a tolerance is a financial-policy
  change, not a tuning knob.

### 21. Approved-invoice correction (OPEN-1 — DECIDED 2026-11-22)
- **DECIDED — Option A: approved invoices are terminal for direct
  correction.** `PATCH /api/v1/invoices/{id}/fields` and rematch on
  an `approved` invoice are refused with 409 `INVOICE_TERMINAL`;
  the invoice keeps its status, figures, and approval rows, and no
  `invoice_fields_updated` event is written for the blocked attempt.
  There is no admin bypass — the guard is a state rule in the
  service layer, not a role rule. Posting an approved invoice is
  unchanged (the normal flow, re-verified at post time). Full
  record: `docs/adr/0008-approved-invoices-terminal.md`.
- **Rejected alternatives:** (b) correctable-with-re-approval — the
  approval is a point-in-time decision on the figures as they stood,
  and a status flip plus a correction audit event is not an explicit
  invalidation of the prior approval; (c) silent reopen — the prior
  approval is never explicitly invalidated at all.
- **Open follow-up (not decided here):** a genuinely wrong approved
  invoice has no correction path today. A future un-approve /
  re-approval workflow must explicitly invalidate the prior
  approval, preserve the audit history, and require fresh
  authorization (SoD + fail-closed guards). Posted-invoice
  corrections are a separate accounting workflow requiring customer
  requirements + founder policy.
- **SEC hardening, 24% program (2026-11-22, ADR-0008):** the terminal
  rule also covers decisions — an open exception on an approved or
  posted invoice cannot be decided (409 `INVOICE_TERMINAL`); deciding
  it would silently un-approve the invoice. Rejected invoices are
  not covered (deciding their remaining open exceptions is the
  normal flow). Corrections are validated fail-closed before any
  write (400 `VALIDATION_ERROR`): money fields must be finite,
  non-negative and fit `numeric(18,4)`; currency a 1–3 character
  code; vendor must exist in the tenant; line tax rate is a fraction
  in 0..1. Zero totals stay storable but unapprovable (F1).

## Founder decisions needed (consolidated)

1. Credit-note workflow: (a) separate approval chain, (b) netting,
   or (c) outside the system? (Proposal: a.)
2. Multi-tax (WHT) invoices: manual review, or modelled before the
   pilot? (Proposal: manual review.)
3. Approval levels: single level for the pilot, or a second level
   above a threshold? (Proposal: single level.)
4. Disputed/voided states: add them, or rejection-reason only?
   (Proposal: add minimal states.)
5. Exception reopening: keep decisions final, or admin-only reopen?
   (Proposal: keep final.)
6. ERP posting retry: manual only? (Proposal: manual only.)
7. Pilot approval limits per approver (seed 500,000 is demo data).
8. Any currency ever approvable, and by whom? (Proposal: none in
   the first pilot — fail-closed stands.)
9. ~~Approved-invoice correction (OPEN-1)~~ — **DECIDED 2026-11-22:
   Option A, approved is terminal** (see §21 and ADR-0008).
   Follow-up still open: the un-approve / re-approval workflow, and
   posted-invoice corrections as a separate accounting workflow.

## Implemented policy — Phase 5 (2026-11-25, `work/final-p5-financial`)

The founder decisions in the final decision package (FR-06, FR-07,
FR-08) are implemented in migration
`20261125120000_p5_financial_policy.sql` and the matching engine
v0.5.0 / rules 2026.11.25. This section records what was built; the
options and proposals above are history and are not rewritten.

- **FR-06 — PKR-only pilot (decision 8).** No currency conversion.
  Any non-PKR invoice is `CURRENCY_MISMATCH`, even against a PO in
  the same foreign currency. Multi-tax invoices route to manual
  review as `TAX_MISMATCH` (decision 2 — see FR-08). Unsupported
  currencies and multi-tax cases never auto-clear and never post.
  `INV-2026-207` (USD 342,694.42, seeded synthetic) stays open and
  undecided as the guard-test artifact for this rule (FR-14).
- **FR-07 — credit notes (decision 1).** A credit note is an invoice
  row with `document_type = 'credit_note'`, a negative total, and a
  link to its original invoice (`original_invoice_id`, immutable
  once set). It never auto-clears: a reconciling credit note is
  forced to `CREDIT_NOTE_REVIEW`. Approval is a two-step chain —
  approver first, then admin, by two different users; the amount is
  re-validated at both steps (|credit| ≤ original total, PKR,
  original still approved/posted). Duplicates (same number against
  the same original) are refused. Credit notes never post to the ERP.
  **Debit notes are deferred** (FR-07 scope): no debit-note document
  type exists; a genuine customer requirement re-opens it.
- **FR-08 — financial-policy bundle (decisions 2–7, six items).**
  - (2) Multi-tax: manual review (covered by FR-06).
  - (3) Approval levels: single level for the pilot.
  - (4) Disputed/voided: minimal states added. `disputed` blocks
    decisions and posting (409 `INVOICE_DISPUTED`) but keeps reserved
    quantities; `voided` is terminal (409 `INVOICE_TERMINAL`) and
    releases reserved quantities; a posted invoice cannot be voided.
  - (5) Exception reopening: decisions stay final.
  - (6) ERP posting retry: manual only (FR-30/FR-31).
  - (7) Approval limits: per-membership configured values; the seed
    PKR 500,000 is demo data, not policy. No default was invented.
  - **Count note.** The decision package says FR-08 is "5 decisions"
    and "accept all four proposals", while the Founder Decision
    Register says "five sub-decisions (decisions 2–7)". Decisions
    2–7 are **six** items, so "five" is wrong in both places. There
    are **five** options-paper proposals across them (§7 multi-tax,
    §12 single level, §15 disputed/voided, §16 decisions final,
    §17 manual retry); the package's "four proposals" counts the
    four in FR-08's own authorization wording (multi-tax is counted
    under FR-06(d)), and decision 7 (limits) has no proposal — its
    values are founder-set. Nothing was invented to fill a gap.
- **FR-09 / FR-36 / FR-37 — explicitly deferred.** Approved invoices
  remain final (ADR-0008 Option A, FR-09); unsupported discount cases
  fail safely into review via `TOTAL_MISMATCH` (FR-36); unsupported
  documents get safe rejection/manual handling, no deskew (FR-37).
  Trigger for each: a genuine customer requirement / customer
  invoice evidence.
- **FR-26 — scan limitation.** Text-layer PDFs only for the first
  pilot; hosted OCR stays disabled. The commercial, onboarding and
  demo docs were re-checked 2026-11-25 and already disclose this
  honestly (no overclaim found); nothing was corrected.
- **FR-29 — explainer checkpoint.** The architecture docs were
  correct; the stale claim lived in `docs/agents/ai-mcp-engineer.md`
  and is fixed there. No explanation-review workflow was built.

Full per-item evidence: `docs/project/PHASE5_FINANCIAL_POLICY_RECORD.md`.
