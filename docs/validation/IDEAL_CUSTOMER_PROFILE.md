# PayableFix — Ideal Customer Profile

**Status: HYPOTHESES ONLY. No customers have been confirmed. Every
statement below is a guess to be tested in interviews, not a fact
about the market.**

## In plain English

This document describes the kind of company we *think* PayableFix is
for: a business that buys from suppliers against purchase orders, gets
enough invoices that checking them by hand hurts, and has someone
whose job it is to approve payments.

None of it is proven. The interviews in the customer interview guide
exist to prove or disprove each line below. If the interviews say
otherwise, this document is wrong and must be rewritten — that is a
good outcome, because it stops us building for a customer who does
not exist.

## Why this profile, and what it is based on

PayableFix as built today does four things: it matches an invoice
against a purchase order, a goods receipt, and a contract price; it
explains the mismatch in plain language; it routes the exception to a
human approver with a limit; and it records every step in an audit
trail. It does not post to an ERP, it does not pay anyone, and it has
no price yet.

So the customer must be someone whose pain is exactly that matching
and approval work — and who can use the product without an ERP
integration, because there is not one.

## Firmographics — the company (hypothesis)

| Trait | Hypothesis | Why it matters |
|---|---|---|
| Size | 20–200 employees, or a finance team of 2–10 people | Below that, one person does everything and a tool is overhead. Above that, they already have an ERP module. |
| Buying pattern | Buys repeatedly from the same suppliers, against purchase orders | Without POs, there is nothing to match against and the core feature is useless. |
| Invoice volume | 50–500 supplier invoices per month | Below 50, the pain is small. Above 500, they need bulk automation we do not have. |
| Invoice format | Invoices arrive by email or PDF | Paper-only companies need scanning first, which we do not sell. |
| Geography | Pakistan first, then similar markets | The product's money is in PKR, the founder is in Pakistan, and local interviews are reachable. This is a starting point, not a limit. |
| Industry | Any industry that buys goods against POs — manufacturing, distribution, retail, construction supply, hospitality procurement | The pain is in the process, not the industry. Industry is a recruiting filter, not a product requirement. |

## The people — the roles (hypothesis)

| Role | Why they matter | What they care about |
|---|---|---|
| AP Clerk | Does the checking every day; feels the pain first | Fewer manual checks, clear explanations, less chasing |
| Finance Manager / Controller | Owns the process; measures the cost | Fewer errors, faster month-end, proof for auditors |
| CFO / budget owner | Decides whether to pay | Money saved, risk reduced, a number they can defend |

If a company has no separate approver — one person does everything —
the segregation-of-duties feature has no value there. That is a
disqualifier, not a detail.

## The problem — what must be true (hypothesis)

All four must be true for the company to be a good fit:

1. **Mismatches happen weekly.** Duplicate invoices, totals that do
   not match the PO, prices above the agreed contract price, or
   invoices for goods never received.
2. **Checking is manual.** Someone compares the invoice against the
   PO and the delivery note by hand, in email or a spreadsheet.
3. **Mistakes have cost money or time.** A duplicate payment, a late
   payment, a lost early-payment discount, or hours of chasing every
   month.
4. **Someone is accountable for it.** There is a person whose job
   gets harder when an invoice goes wrong — not just an annoyance,
   a responsibility.

If any one of these is false, the company is probably not a customer
yet, however friendly they are.

## What the customer must NOT need (disqualifiers)

These are not "later features". A company that needs any of these
today is the wrong customer for this version of PayableFix:

- Automatic posting into their ERP (we have a mock ERP only).
- Automatic payment execution (we never pay; a human approves).
- Real-time integration with their accounting system.
- Multi-currency or multi-entity consolidation.
- A tool that replaces their accounting package.
- Invoice scanning from paper as the main input.

If a prospect's first question is "does it connect to SAP / QuickBooks /
Xero?", the honest answer today is no, and they are not a fit yet.

## Buying hypothesis

- **Buyer:** the Finance Manager or CFO, not the clerk. The clerk
  is the user and the champion; the budget owner decides.
- **Budget:** a monthly software spend the finance manager can
  approve without a board decision — the exact amount is unknown and
  must be discovered in interviews, not assumed.
- **Decision test:** they will pay for a pilot only if they can name
  a number it has to save or a problem it has to remove. "It looks
  nice" is not a buying signal.
- **Sales cycle:** short — one or two conversations, then a small
  paid pilot with their own (synthetic or historical) data. If it
  needs a six-month procurement process, it is the wrong segment.

## Anti-profile — who is NOT a customer

- A freelancer or micro-business with a handful of invoices a month.
- A company that buys ad-hoc on cards with no purchase orders.
- A company whose finance is fully outsourced to an accountant who
  does the checking.
- A large enterprise with a procurement department and an existing
  AP automation suite — they will ask for integrations we do not have.
- Anyone who wants the tool to decide approvals by itself. Our rule
  is that a human approves; a buyer who wants auto-approval is
  buying a different product.

## How each hypothesis gets tested

| Hypothesis | Interview question that tests it | What would disprove it |
|---|---|---|
| 50–500 invoices/month is the sweet spot | "How many supplier invoices per month?" | Most prospects are under 20 or over 1,000 |
| PO-based buying is required | "Do you buy against purchase orders?" | Most prospects buy without POs |
| Mismatches happen weekly | "Tell me about the last invoice problem." | Problems are rare or trivial |
| Manual checking is the norm | "Walk me through how you check an invoice." | Most already have automated matching |
| A separate approver exists | "Who approves payments, and is there a limit?" | One person does everything |
| Pakistan first is reachable | Outreach response rate and interview quality | No replies, or all prospects want ERP integration |
| The CFO will pay for a pilot | "What would it have to prove before you pay?" | "We never pay for pilots" or no budget owner found |

## What to do with the results

- After 5 interviews, re-read this document and mark each hypothesis
  **confirmed**, **rejected**, or **unclear**, with the interview IDs
  as evidence.
- If a hypothesis is rejected, rewrite the profile — do not keep
  recruiting against a rejected profile.
- If most prospects fail the same disqualifier (for example, they all
  need ERP integration), that is a decision point, not a recruiting
  problem. See the decision framework in
  `docs/validation/VALIDATION_SCORECARD.md`.

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the questions that
  test these hypotheses.
- `docs/validation/VALIDATION_SCORECARD.md` — where the evidence is
  recorded.
- `docs/validation/PAID_PILOT_CRITERIA.md` — what a paying pilot
  customer must look like.
