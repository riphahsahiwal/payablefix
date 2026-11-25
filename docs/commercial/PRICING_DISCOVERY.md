# PayableFix — Pricing Discovery Framework

**Status: QUESTIONS ONLY. No price is set anywhere in this document
or anywhere else in the project. No price may be quoted to a
prospect until the founder sets one from the answers these questions
produce. The framework's job is to discover what the problem costs
the buyer — the price follows from that, it does not precede it.**

## The rule that governs all of this

**Never name a price before the prospect has named the cost of their
problem.** The price discussion starts from their number. If we name
a number first, we anchor the conversation to our guess instead of
their cost — and we learn nothing.

This applies to the pilot fee as well as to any subscription. Until
the founder sets a price, every answer to "what does it cost?" is:
"That is decided after we understand what the problem costs you.
There is no price list yet."

## Phase 1 — The cost of the problem (ask first, always)

These questions come from the interview guide and the paid-pilot
criteria. They are asked before any mention of money for PayableFix.

1. "In the last year, how much money do you think invoice errors,
   duplicate payments, or late-payment problems have cost the
   company?" (An honest "I don't know" is a useful answer — record
   it. Do not suggest a figure.)
2. "How much staff time goes into invoice checking and exception
   handling, in hours per month, across the team?"
3. "What does a late supplier payment cost you — fees, lost
   discounts, damaged terms?"
4. "Tell me about the most expensive invoice mistake in the last
   year. What was it, and what did it cost?"
5. "How many invoices each month need someone to investigate a
   mismatch or a missing document?"

Record their numbers in their words. These numbers are the inputs
to `docs/commercial/ROI_TEMPLATE.md`.

## Phase 2 — What they pay today

6. "What do you pay for today that touches invoicing — accounting
   software, an ERP module, scanning, an approval tool? Roughly
   what does it cost per month?"
7. "Have you ever paid for a tool specifically to check invoices?
   What happened to it — still in use, or cancelled? Why?"
8. "If you stopped paying for your current invoicing tools tomorrow,
   what would break first?"
9. "What does an hour of your clerk's time cost the company,
   roughly, including overheads — or what is their monthly salary?"

The purpose is to learn the shape of their current spend: whether
they already pay for software (so a new tool replaces or adds to a
known budget), or whether the cost is entirely staff time (so the
case must be made in hours saved).

## Phase 3 — Budget and buying process

10. "If a tool solved this, who would decide to buy it — you, the
    finance manager, or someone else? Who else would have to agree?"
11. "What is the process for approving a new software spend — a
    purchase order, a budget line, a board sign-off?"
12. "Is there a budget this could come from today, or would it need
    a new budget decision?"
13. "What is the largest software spend you can approve without
    going higher?" (Ask only of the budget owner, and only after the
    problem cost is established. Do not ask this of a clerk.)
14. "What would the tool have to prove before you would pay for a
    trial? A number, a time saving, a specific problem solved?"

## Phase 4 — Value anchors (their words, not ours)

15. "If this worked as shown in the demo, what would it have to
    save or remove for you to consider it worth paying for?"
16. "Would you rather pay for the number of invoices checked, the
    number of users, or a flat amount per month — and why?" (This
    asks about the shape of pricing, not the amount. Do not attach
    numbers to the shapes.)
17. "What would make you stop paying — what would have to break or
    fail for you to cancel?"
18. "Is there a cheaper way you have already considered for solving
    this — a spreadsheet, a different tool, hiring someone? What
    stopped you?"

## Phase 5 — The pilot fee (only after Phases 1–4)

The pilot fee is discussed only when the prospect has named a
problem cost, a buyer exists, and they have asked about a pilot
(see the eight questions in
`docs/validation/PAID_PILOT_CRITERIA.md`).

19. "What would a four-week pilot have to prove for the fee to feel
    fair to you?"
20. "If the pilot proved what you asked for, what would you expect
    the ongoing cost to look like — the same as the pilot, more,
    less?" (Again: the shape, not the amount.)
21. "Who else needs to agree the pilot fee, and what do they need to
    see first?"

At this point, stop asking and report the answers to the founder.
**The founder sets the price.** The agent does not set it, suggest
it, or quote it.

## What not to do

- Do not name any price, range, or "typical" figure. There is none.
- Do not quote a competitor's price, or say "we are cheaper than
  X". No cost comparison has been done.
- Do not offer a discount, a free period, or a free trial to close
  a conversation. The pilot is paid by design; a free trial is a
  founder decision, not a negotiating concession.
- Do not use the PKR 500,000 approver limit as a price signal. It
  is a financial control (the maximum one approver may approve),
  not a price, and quoting it as one would be misleading.
- Do not present the ROI template's illustrative example as a real
  case. The example numbers are invented.
- Do not ask "would you pay PKR X?" with X invented by us. That
  plants a number and corrupts the answer.

## How the price gets set (founder decision)

After enough interviews, the founder decides the price from:

1. The problem costs prospects actually named (Phase 1), not
   averages from general writing.
2. What prospects already pay for adjacent tools (Phase 2).
3. The approval threshold in their buying process (Phase 3).
4. What the pilot must prove for the fee to feel fair (Phase 5).
5. The product's own cost of serving a pilot (hosting is free-tier
   today; support time is the founder's time).

The price is recorded in `docs/validation/PAID_PILOT_CRITERIA.md`
("Price: to be decided") once set — not in this document, so there
is exactly one place where the price lives.

## After the price is set

- Update `PAID_PILOT_CRITERIA.md` with the price and the date it
  was set, and the evidence it was based on (prospect IDs, not
  names in the repo).
- The price is quoted only by the founder, in a pilot discussion,
  to a qualified prospect.
- If a prospect's problem cost is far below the price, the honest
  answer is that the product is not worth it for them — say so
  rather than discounting on the spot.

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the interview
  questions Phases 1–3 draw from (branch `docs/validation-kit`).
- `docs/validation/PAID_PILOT_CRITERIA.md` — the eight evidence
  questions and the single home for the price once set (branch
  `docs/validation-kit`).
- `docs/commercial/ROI_TEMPLATE.md` — the arithmetic that turns
  Phase 1 answers into a problem size.
- `docs/commercial/PAID_PILOT_SCOPE.md` — what the pilot fee buys.
