# PayableFix — Value Proposition

**Status: PROPOSITION ONLY. Nothing in this document is proven by
customer evidence. Zero interviews have been conducted, zero
prospects have been contacted, and no price exists. This states what
the product is and who it is for, so that interviews can test it.**

## In plain English

PayableFix helps accounts payable teams catch supplier invoice
problems before payment. It checks every invoice against the
purchase order, the goods receipt, and the contract price. When
something does not match, it explains the problem in plain language
and sends it to the right person to approve. A human always makes
the final decision. The software never approves anything by itself,
and it never pays anyone.

## The problem it addresses

A finance team that buys against purchase orders receives invoices
that do not always match what was ordered, delivered, or agreed.
The same invoice arrives twice. A total does not match the purchase
order. A price is above the contract price. Goods were never
received, but the invoice arrived anyway.

Checking each invoice by hand takes time, and the check is only as
good as the person doing it on that day. When a mismatch slips
through, the company pays money it did not owe, pays the same
invoice twice, or pays late and damages a supplier relationship.

## What PayableFix does

Four things, in order:

1. **Match.** Each invoice is checked against the purchase order,
   the goods receipt, and the contract price, using exact decimal
   arithmetic. A mismatch becomes an exception with a named reason
   (for example, duplicate invoice, total mismatch, price above
   purchase order).
2. **Explain.** Each exception carries a plain-language explanation
   of what does not add up, with the numbers it was compared
   against. The explanation is generated from templates; no
   language model decides anything.
3. **Route for decision.** Exceptions go to a human approver with a
   configured approval limit. Nobody can approve their own work
   (segregation of duties), and nobody can approve above their
   limit. Approval of a foreign-currency invoice against a PKR
   limit, or of an invoice with a missing, zero, or negative total,
   is refused by the system.
4. **Record.** Every step — receipt, check, exception, decision —
   is written to an append-only, hash-chained audit trail that
   records who did what and when.

## What PayableFix does not do

- It does not post to any ERP. Postings go to a mock ERP adapter
  only. A customer who needs ERP posting today is not a fit yet.
- It does not pay suppliers or move money in any way.
- It does not approve anything automatically. There is no
  auto-approval.
- It does not read scanned paper invoices reliably on the hosted
  demo. Hosted extraction reads the text layer of PDFs only;
  scanned invoices need manual entry. (Measured overbilling recall
  on the realistic test set is 0.5833 against the project's own
  ≥0.95 gate — see the Phase A assessment.)
- It does not replace the customer's accounting package.

## Who it is for

A business that buys repeatedly from the same suppliers against
purchase orders, receives roughly 50–500 supplier invoices a month,
and has at least two people involved before an invoice is paid — a
clerk who checks and an approver who decides. See
`docs/validation/IDEAL_CUSTOMER_PROFILE.md` (branch
`docs/validation-kit`) for the full profile. Every part of that
profile is a hypothesis to be tested, not a proven fact.

## Who it is not for

- A company that buys ad-hoc on cards with no purchase orders.
- A company whose finance is fully outsourced.
- A large enterprise that needs ERP integration as a precondition.
- Anyone who wants the tool to approve invoices by itself.

## The one-line version

> PayableFix checks supplier invoices against the purchase order,
> the delivery, and the contract price, explains every mismatch in
> plain language, and makes sure a human — the right human, within
> their limit — decides, with a complete audit trail.

## What is proven, and what is not

| Claim | Status |
|---|---|
| The matching, approval, and audit features exist in code | Verified — 23 API routes, 10 web routes; API 252 passed / web 118 passed / E2E 39 passed in the Phase A baseline (2026-11-18) |
| False auto-approval rate is 0.0 in evaluation runs | Verified in evaluation, not in live use |
| The restricted demo works for two pilot users on synthetic data | Verified live 2026-11-17 |
| The security fixes for approval limits and logout (PR #4) work | Merged 2026-11-19 as PR #4 (`e79a952`), deployed on main @ `23d622d`, verified in the production release smoke test (2026-11-24); hosted approvals stay paused under the founder's financial-action hold |
| A real customer has this problem and will pay to solve it | **Not proven — zero interviews, zero prospects** |
| The product saves any amount of money or time | **Not measured — no figure exists** |

## Related documents

- `docs/validation/IDEAL_CUSTOMER_PROFILE.md` — the customer
  profile this proposition is aimed at (branch
  `docs/validation-kit`).
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the questions
  that test whether the problem is real (branch
  `docs/validation-kit`).
- `docs/commercial/BUYER_HYPOTHESES.md` — the pain-point
  hypotheses behind this proposition.
- `docs/completion/project-assessment.md` — the Phase A evidence
  for the "proven" column above (branch `docs/project-assessment`,
  draft PR #3).
