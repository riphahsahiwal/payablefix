# PayableFix — ROI Calculation Template

**Status: TEMPLATE ONLY. No savings have been measured. No customer
has used the product. The worked example below uses numbers that are
clearly labeled as invented for illustration — they are not measured,
not observed, and not a promise. The only numbers that belong in a
real ROI calculation are the prospect's own numbers, given by them in
an interview.**

## What this template is for

A prospect who asks "what is this worth to us?" deserves an answer
built from their numbers, not ours. This template says which inputs
to collect, how the arithmetic works, and what the result does and
does not prove.

## Rule 1 — their numbers, never ours

- Every input must come from the prospect, in their own words,
  during an interview. If they cannot give a number, write "could
  not say" and leave the calculation incomplete.
- Never suggest a number to them and then use it as if it were
  theirs.
- Never fill in an input from another prospect, from the seed data,
  or from general industry figures.

## Inputs to collect

| # | Input | How to ask | Unit |
|---|---|---|---|
| I1 | Supplier invoices per month | "How many supplier invoices does your company handle in a typical month?" | invoices / month |
| I2 | Invoices needing investigation per month | "How many invoices each month need someone to investigate a mismatch or a missing document?" | invoices / month |
| I3 | Staff hours per month spent checking invoices and chasing missing information | "How much staff time goes into checking invoices and chasing missing information, roughly, in hours per week?" (multiply by ~4.3 for a month) | hours / month |
| I4 | Fully loaded hourly cost of the staff who check invoices | "What does an hour of your clerk's time cost the company, roughly, including overheads — or what is their monthly salary?" | currency / hour |
| I5 | Duplicate payments in the last 12 months | "Have you ever paid the same invoice twice? How many times in the last year, and for how much?" | count and amount |
| I6 | Other overpayments caught late or missed (wrong totals, prices above contract, goods never received) in the last 12 months | "Tell me about the most expensive invoice mistake in the last year. What was it, and what did it cost?" | amount |
| I7 | Late-payment costs in the last 12 months (fees, lost early-payment discounts, damaged terms) | "What does a late supplier payment cost you?" | amount |
| I8 | Current tool spend touching invoicing (accounting package, ERP module, scanning, approval tool) | "What do you pay for today that touches invoicing? Roughly what does it cost per month?" | currency / month |
| I9 | Hours per month the finance manager spends on invoice problems and month-end chasing | "How much of your time goes into invoice problems?" | hours / month |

If an input is "could not say", the calculation that depends on it
is marked "not calculable" — it is not estimated.

## Formulas, described in words

All formulas use the prospect's inputs only. Amounts are in the
prospect's currency; the template does not convert currencies.

**A. Annual cost of manual checking time**

- Take the staff hours per month spent checking and chasing (I3).
- Multiply by the hourly cost (I4) to get the monthly cost.
- Multiply by 12 for the annual cost.

**B. Annual cost of errors that were paid**

- Add the duplicate payments in the last 12 months (I5 amounts),
  the other overpayments (I6), and the late-payment costs (I7).
- This is the annual cost of errors. It is backward-looking: it is
  what they already lost, not what a tool would save.

**C. Total annual cost of the problem**

- Add A and B. This is the size of the problem in money, per year,
  as the prospect stated it.

**D. What PayableFix could plausibly affect**

- PayableFix can only affect the parts of the problem it touches:
  the time spent checking invoices that match cleanly (a share of
  A), and the errors its matching would have caught (a share of B).
- The share is NOT assumed by this template. It is agreed with the
  prospect after the demo, per exception type: for each exception
  type they had, would the product have caught it? Count the ones
  it would have caught, and the ones it would not.
- The affected amount is the share of A and B that corresponds to
  the exception types the product would have caught, as counted
  with the prospect — not a percentage picked by us.

**E. Cost of PayableFix**

- The price does not exist yet. Until the founder sets it, this
  line reads "price to be set by the founder". Do not invent a
  price to complete the calculation.
- The pilot fee, once set, goes here.

**F. Return**

- Return equals the affected amount (D) minus the cost of
  PayableFix (E), once both are known.
- Payback period equals the cost (E) divided by the affected amount
  per month (D divided by 12), once both are known.
- If either D or E is unknown, the return is "not calculable" —
  not zero, not estimated.

## Worked example — ILLUSTRATIVE NUMBERS ONLY

**Every number in this example is invented to show the arithmetic.
None of it was measured, observed, or stated by any real company.
Do not quote any of it to a prospect. Do not treat it as a result.**

Suppose a hypothetical company gave these (invented) inputs:

- I1: 200 invoices per month
- I2: 30 invoices a month need investigation
- I3: 40 staff hours a month checking and chasing
- I4: PKR 2,000 per hour (fully loaded, invented)
- I5: 2 duplicate payments in the last year, PKR 150,000 each
- I6: one price-above-contract overpayment, PKR 200,000
- I7: PKR 50,000 in lost early-payment discounts
- I8: PKR 30,000 a month on current tools
- I9: 10 finance-manager hours a month on invoice problems

Arithmetic, step by step:

- A. Manual checking time: 40 hours × PKR 2,000 = PKR 80,000 per
  month; × 12 = **PKR 960,000 per year**.
- B. Errors paid: (2 × PKR 150,000) + PKR 200,000 + PKR 50,000 =
  **PKR 550,000 in the last year**.
- C. Total annual cost of the problem: PKR 960,000 + PKR 550,000 =
  **PKR 1,510,000 per year** (as this hypothetical company stated
  it).
- D. Suppose, after the demo, the prospect and the founder agree
  the product would have caught both duplicates and the
  price-above-contract case, but not the lost discounts — and that
  clean matching would have removed half the checking time. Then
  the affected amount is half of A (PKR 480,000) plus the caught
  errors (PKR 500,000) = **PKR 980,000 per year**. The "half" and
  the "would have caught" are agreed with the prospect case by
  case; they are not assumed by the template.
- E. Price: **not set — "price to be set by the founder"**. The
  return cannot be computed until it is.
- F. Return: **not calculable** until the price exists.

Note what the example does not do: it does not claim PayableFix
saves PKR 980,000. It shows the size of the problem as stated, and
the part of it the product could plausibly touch if the prospect
agrees case by case. The actual saving depends on whether the
exceptions keep happening, whether the team actually uses the tool,
and whether the price is lower than the affected amount.

## Sensitivity — what changes the answer

- If the prospect's invoice volume is half the example, the time
  cost (A) roughly halves, but the error cost (B) may not — one
  duplicate payment dominates B.
- If the prospect cannot name any error cost (B is zero or "could
  not say"), the case rests entirely on time saved, and the pilot
  must prove the time saving.
- If the prospect's current tools already catch duplicates, the
  affected share of B shrinks, and the ROI case weakens. Record
  that honestly.
- The most sensitive input is usually I5/I6 — one large duplicate
  payment can exceed a year of time savings. Do not let a single
  incident carry the whole case unless the prospect says it is
  typical.

## What this template does not prove

- It does not prove PayableFix saves money. It sizes the problem.
- It does not prove the product would have caught a specific past
  error. That is judged case by case with the prospect, after the
  demo.
- It does not include the cost of setting up the product (loading
  purchase orders, goods receipts, and contract prices), the time
  to train users, or the cost of the pilot itself beyond its fee.
  Add those as costs when they are known.
- It does not account for errors the product itself could
  introduce, or for exceptions that need manual review (scanned
  invoices, missing evidence). Those are real costs of using the
  tool and must be counted when they are known.

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — where the inputs
  come from (branch `docs/validation-kit`).
- `docs/validation/PAID_PILOT_CRITERIA.md` — the eight evidence
  questions, including the cost-of-problem test (branch
  `docs/validation-kit`).
- `docs/commercial/PRICING_DISCOVERY.md` — how the price (input E)
  is discovered.
- `docs/commercial/PAID_PILOT_SCOPE.md` — what the pilot includes,
  so its cost is complete.
