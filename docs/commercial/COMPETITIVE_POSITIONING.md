# PayableFix — Competitive Positioning

**Status: FRAMEWORK ONLY. No competitor has been researched, no
competitor product has been used or compared, and no win against any
named product is claimed anywhere in this document. The positioning
below is a set of axes and questions to test in interviews — not a
claim that PayableFix is better than anything.**

## Why this document exists

Positioning is the answer to "why this product, for this customer,
instead of what they already do?" The honest answer today is
unknown, because no customer has been asked. This document sets out
the dimensions on which the answer could lie, what PayableFix can
truthfully say on each dimension, and what would have to be true
for the positioning to hold. It deliberately names no vendor and no
product.

## The alternatives a buyer already has

A prospect who does not buy PayableFix does not do nothing. They do
one of these:

1. **Manual checking** — email, spreadsheets, and a clerk comparing
   invoices to purchase orders and delivery notes by hand.
2. **Their accounting package or ERP's own AP module** — the
   matching and approval features of the system they already pay
   for.
3. **A standalone AP automation product** — a tool bought
   specifically to scan, match, and approve invoices.
4. **An outsourced accountant or bookkeeper** — a person or firm
   who does the checking for them.

PayableFix competes against all four, but in different ways. The
interviews must find out which of the four the prospect actually
uses, because the positioning is different against each.

## Positioning axes

Each axis is a dimension a buyer could care about. For each, the
document states what PayableFix can truthfully claim today, what it
cannot claim, and the question that would test whether the axis
matters to a buyer.

### Axis 1 — Human control vs automation

- **What PayableFix can say:** A human approves every decision.
  The software never approves anything by itself, never pays
  anyone, and the approval limit and segregation of duties are
  enforced by the system, not by policy alone.
- **What it cannot say:** That it is faster than full automation,
  or that it removes the human from the loop. It does not.
- **Test question:** "Would you want a tool that approves
  low-value invoices by itself, or do you want a human on every
  decision?" (A buyer who wants auto-approval is buying a
  different product — see the ideal customer profile's
  anti-profile.)

### Axis 2 — Depth of matching vs breadth of features

- **What PayableFix can say:** It does one job — the four-leg
  match (purchase order, goods receipt, contract price, tax/total),
  the explanation, the approval, and the audit trail — and it does
  that job with exact decimal arithmetic and a complete record.
- **What it cannot say:** That it does everything an AP suite
  does. It has no ERP posting, no payment execution, no scanning
  that meets its own quality gate, and no analytics beyond the
  dashboard.
- **Test question:** "Do you need one tool that does the whole
  payables process, or a tool that does the checking and approval
  well and leaves the rest to your existing system?"

### Axis 3 — Auditability

- **What PayableFix can say:** Every state change is written to an
  append-only, hash-chained audit trail in the same transaction,
  recording who did what and when. The chain is verifiable.
- **What it cannot say:** That it is certified, externally audited,
  or compliant with any specific standard. No certification or
  external audit exists.
- **Test question:** "Has an auditor ever asked you to prove who
  approved an invoice and why? What did you have to produce?"

### Axis 4 — Setup effort and time to first value

- **What PayableFix can say:** A pilot is one company, one
  approver, up to two clerks, with historical invoices loaded and
  one training session per user. No ERP integration is needed to
  start, because there is none to set up.
- **What it cannot say:** That setup is instant, or that it works
  with no data preparation. Purchase orders, goods receipts, and
  contract prices must exist as data before matching can work.
- **Test question:** "What would it take to get your purchase
  orders and delivery notes into a new tool? Who would do that
  work?"

### Axis 5 — Cost structure

- **What PayableFix can say:** There is no price yet, and none is
  quoted until pilot discussions reveal what the problem costs the
  buyer. The product runs on free-tier hosting today; no paid
  infrastructure is required for a pilot.
- **What it cannot say:** Any price, any saving, or that it is
  cheaper than any alternative. No cost comparison has been done.
- **Test question:** "What do you pay today for everything that
  touches invoicing — software, scanning, staff time — roughly, per
  month?" (Their number, not ours.)

### Axis 6 — Data control and trust

- **What PayableFix can say:** Data is tenant-isolated with
  row-level security on every table, the application role is
  restricted, and access is role-based. The hosted demo is
  synthetic data only.
- **What it cannot say:** That it offers a data-processing
  agreement, a privacy policy, a service-level agreement, or
  verified backups. None of those exist yet. Hosted backup and
  restore are deferred and not verified.
- **Test question:** "What would your IT or finance team need to
  know before any new tool touched invoice data — where it is
  stored, who can see it, how it connects?"

## The positioning statement (to be tested, not asserted)

> For a finance team that buys against purchase orders and checks
> invoices by hand, PayableFix is the checking and approval tool
> that catches mismatches before payment, explains each one in plain
> language, and proves who decided what — without removing the human
> from the decision, and without requiring an ERP integration to
> start.

Every clause of that statement maps to a hypothesis in
`docs/commercial/BUYER_HYPOTHESES.md` and a question in the
interview guide. If the interviews reject the clauses — if buyers
want auto-approval, or will not start without ERP posting — the
statement is wrong and must be rewritten.

## What PayableFix is not positioned as

- Not the cheapest option. No price exists, and cheapness is not
  the claim.
- Not the most automated option. Human approval is the point.
- Not an ERP replacement. It sits beside the accounting system.
- Not an enterprise suite. It is one job, for one team size
  (finance teams of 2–10 people, 50–500 invoices a month —
  hypothesis, not fact).

## How to use this in an interview

Do not present this framework to a prospect. Use the test questions
inside the normal interview flow, and record the answers in the
scorecard. After five interviews, re-read the axes and mark which
ones buyers actually cared about. The axes nobody mentioned are not
positioning — they are our preferences.

## Related documents

- `docs/commercial/BUYER_HYPOTHESES.md` — the hypotheses behind
  each axis.
- `docs/commercial/VALUE_PROPOSITION.md` — the one-page
  proposition.
- `docs/validation/IDEAL_CUSTOMER_PROFILE.md` — who the
  positioning is aimed at (branch `docs/validation-kit`).
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the questions
  that test the axes (branch `docs/validation-kit`).
