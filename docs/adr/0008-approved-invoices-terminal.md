# ADR-0008: Approved invoices are terminal for direct correction

**Status:** Decided 2026-11-22 (founder ruling, OPEN-1 Option A)
**Date:** 2026-11-22

## Context

OPEN-1 was the 27% program's one blocking item: a cross-workstream
semantic conflict over what happens when an approved invoice is
corrected afterwards (found in INTEGRATION-1, documented in
`docs/project/MASTER_27_PERCENT_EXECUTION_REPORT.md` §23).

- `origin/main` (23d622d) `services/invoices.py::patch_invoice_fields`:
  only `posted`/`rejected` are terminal; **approved is correctable by
  design** — the correction re-runs the match, drops the invoice back
  to `exception`, and the correction is written to the audit trail as
  `invoice_fields_updated`. P0's D-4 finding records this as by-design
  and its adversarial test asserted it.
- P1 `services/invoices.py::patch_invoice_fields`: **`approved` joins
  the terminal set** (409 `INVOICE_TERMINAL`), plus a `FOR UPDATE` row
  lock. P1's log (F1) calls the main behaviour a defect — "an approved
  invoice lost its approval with no reversal record" — and notes
  `rematch_invoice` already refused approved invoices, so the two
  paths disagreed. P1's own test
  (`test_patch_approved_invoice_refused_409`) asserts the new
  behaviour, and P1's log explicitly flags the genuine-correction
  workflow as a founder decision.
- Both tests could not pass simultaneously; the merged tree
  (`rc/27pct-code-candidate` @ `031c68d`) carries P1's stricter guard
  (it is the code that merged) and P0's test failed against it:
  `PATCH /api/v1/invoices/{id}/fields` on an approved invoice returns
  409 `INVOICE_TERMINAL`, while the test expected 200, a drop back to
  `exception`, and a refused post.

P1's framing is contestable — corrections write
`invoice_fields_updated` audit events and the invoice drops to
`exception`, so posting is refused until a human re-approves (which
the P0 D-2 posting re-verification enforces); the approval is not
lost silently, it is reset with an audit trail. But the conflict is
a design decision about a financial invariant (whether an approved
invoice's figures may be changed after approval, and if so by what
workflow), which belongs to the founder. Neither resolution is free:
keeping P1's guard means updating a P0 adversarial test, and
reverting to main's behaviour means dropping P1's F1 guard. The
founder ruled on 2026-11-22: **Option A — approved is terminal.**

## Decision

**Approved invoices are terminal for direct correction (Option A).**

- `PATCH /api/v1/invoices/{id}/fields` on an `approved` invoice is
  refused with **409 `INVOICE_TERMINAL`**; the invoice keeps its
  status, its figures, and its approval rows. No
  `invoice_fields_updated` audit event is written for the blocked
  attempt.
- `POST /api/v1/invoices/{id}/rematch` on an `approved` invoice is
  refused with the same 409 `INVOICE_TERMINAL`.
- **Decisions on an approved or posted invoice are refused too
  (SEC hardening, 24% program, 2026-11-22).** An open exception on
  an approved/posted invoice is inconsistent state — no API path
  can create one, because correction and rematch refuse terminal
  invoices — and deciding it would silently un-approve the
  invoice: a reject flips it to `rejected` (a posted invoice back
  out of the ERP flow) with no invalidation of the prior approval.
  `decide_exception` therefore refuses with 409 `INVOICE_TERMINAL`
  when the invoice is `approved` or `posted`, for every role.
  `rejected` invoices are NOT covered: deciding their remaining
  open exceptions is the normal flow (decisions recorded, invoice
  stays `rejected`).
- **Correction values are validated fail-closed before any write
  (SEC hardening, 24% program, 2026-11-22).**
  `patch_invoice_fields` refuses with 400 `VALIDATION_ERROR`:
  header money fields (`subtotal`, `tax_total`, `total`) and line
  `qty` / `unit_price` / `amount` must be finite, non-negative and
  fit `numeric(18,4)`; `currency` must be a 1–3 character code
  (`char(3)`); a corrected `vendor_id` must exist in the tenant
  (otherwise the FK rejects the UPDATE with an unhandled 500);
  line `tax_rate` is a fraction in 0..1 — the old 0..100 bound
  contradicted both the column (`numeric(5,4)`, max < 10) and the
  engine, which multiplies by the rate directly, so a rate of 50
  was an unhandled DB-overflow 500. Non-finite values sent over
  HTTP are already refused at the schema layer (Pydantic 422
  `finite_number`); the service check is defense in depth for
  non-HTTP callers. Zero stays storable: approval of a zero total
  stays blocked at the decision guard (F1).
- The terminal set is `posted`, `rejected`, `approved` on both
  paths. The guard sits in the service layer
  (`services/invoices.py::patch_invoice_fields`,
  `services/invoices.py::rematch_invoice`), behind a `FOR UPDATE`
  row lock, before any mutation — and it takes no role, so there is
  **no admin bypass**: an admin correcting an approved invoice gets
  the same 409.
- Posting an approved invoice is unchanged and remains the normal
  flow: posting re-verifies the approval at post time (D-2).
- The P0 adversarial test that asserted the opposite
  (`test_correcting_approved_invoice_clears_approved_status_and_blocks_posting`)
  was rewritten to assert Option A and renamed
  `test_correcting_approved_invoice_is_refused_409_and_state_unchanged`,
  with added pins for rematch refusal, unapproved-invoice correction
  still succeeding, and the admin no-bypass case.

## Rejected alternatives

- **(b) Correctable with re-approval.** Revert P1's guard change in
  `patch_invoice_fields` only (posted/rejected stay terminal), keep
  the `FOR UPDATE` lock, and update P1's
  `test_patch_approved_invoice_refused_409` to assert the
  correction-then-re-approval flow. Rejected because an approval is
  a point-in-time decision on the figures as they stood: changing
  the figures underneath it leaves approval rows standing for
  figures nobody approved, and the "re-approval" reset is only
  visible as a status flip plus an audit event, not as an explicit
  invalidation of the prior approval.
- **(c) Silent reopen.** Allow correction of an approved invoice to
  drop it back to `exception` with no reversal record beyond the
  correction audit event. Rejected for the same reason as (b), more
  strongly: the prior approval is never explicitly invalidated, so
  a reviewer cannot tell from the approval record itself that the
  figures it authorised are no longer the figures on the invoice.

## Consequences

- A genuinely wrong approved invoice has **no correction path
  today**. Correcting one requires a separate un-approve /
  re-approval workflow, which does not exist yet and must be
  specified before it is built. Any such workflow must:
  - explicitly invalidate the prior approval (not merely flip the
    invoice status);
  - preserve the full audit history (the original approval, the
    invalidation, and the fresh approval must all remain readable);
  - require fresh authorization — the corrected figures are approved
    by a human who did not shape them (segregation of duties
    applies), within their approval limit, under the same fail-closed
    guards (F1).
- **Posted-invoice corrections are a separate accounting workflow**,
  not part of this decision. A posted invoice has already produced
  an ERP draft; correcting it touches the customer's books, so it
  needs customer requirements and founder policy before any design
  (credit-note / adjustment workflows in
  `docs/project/FINANCIAL_POLICY_OPTIONS.md` §3 are the adjacent
  open questions, not a decision).
- The disputed/voided invoice states proposed in
  `FINANCIAL_POLICY_OPTIONS.md` §15 remain the natural home for
  "this approved invoice is wrong" handling if the founder wants a
  status for it before the un-approve workflow exists; that is a
  separate decision, not taken here.
- Tests: `test_p0_adversarial.py` (Option A pins) and
  `test_p1_reliability.py` (`test_patch_approved_invoice_refused_409`,
  `test_rematch_approved_invoice_refused_409`) pin this behaviour.
  The 24% SEC hardening adds `test_sec_option_a.py` (every field
  route × clerk/approver/admin, repeated + concurrent attempts,
  re-upload, phantom-exception decisions, cross-tenant, audit
  integrity) and `test_sec_financial_adversarial.py` (correction
  validation, posting re-verification against NaN/NULL limits,
  settings as an indirect route). Any future un-approve workflow
  must update these tests explicitly and deliberately — never
  silently weaken them.
