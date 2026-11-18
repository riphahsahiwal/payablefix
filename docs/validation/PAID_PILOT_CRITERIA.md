# PayableFix — Paid Pilot Criteria

**Status: CRITERIA ONLY. No price has been set. No pilot has been
agreed. No customer has expressed willingness to pay. Everything
below is a test to apply to real conversations, not a claim about
anyone.**

## In plain English

This document says what "a customer is willing to pay for a pilot"
actually has to look like before we believe it. A polite "sounds
interesting" does not count. A demo request does not count. What
counts is a named person, a named problem with a named cost, a budget
owner who has agreed to discuss terms, and a concrete next step with
a date.

It also says what a paid pilot would include — and what it would not
— so that if someone does say yes, we know what we are agreeing to.

**Price: to be decided.** There is no price for PayableFix today.
The price will be set from what pilot discussions reveal about the
cost of the problem — not invented here, and not copied from another
product. Do not quote any number to a prospect until the founder has
set it.

## The eight questions a paid pilot must answer

For each question: what evidence counts, and what does not.

### 1. Problem frequency

- **Counts as evidence:** the prospect names how often the problem
  happens — "about five invoices a month arrive twice", "every
  month-end we find two or three mismatches". A number, from them.
- **Does not count:** "it happens quite a lot", "all the time",
  "sometimes".
- **Minimum bar (proposed):** at least one exception type occurs
  monthly or more often. Below that, a pilot cannot show a result
  worth paying for.

### 2. Financial cost and time spent

- **Counts as evidence:** a money amount ("we paid an invoice twice
  last year, PKR 180,000") or hours ("my clerk spends a day a week
  chasing missing POs"). Their number, not ours.
- **Does not count:** "it wastes a lot of time", "it's expensive",
  or any figure we suggested to them.
- **Minimum bar (proposed):** the cost of the problem, as they state
  it, is large enough that a pilot fee would be a small fraction of
  it. If they cannot name a cost, the pilot has nothing to be
  measured against.

### 3. Current alternative solutions

- **Counts as evidence:** what they use today and what it costs —
  their accounting package, an ERP module, a scanning tool, manual
  checking — with a rough price.
- **Does not count:** "we just use Excel" with no sense of what
  that costs them in time.
- **Why it matters:** the pilot must be better than the alternative
  on the specific problem, not better in general. If the alternative
  is "a clerk who already catches everything", there is no pilot.

### 4. Urgency

- **Counts as evidence:** a date or an event — "we need this fixed
  before the next audit", "month-end is killing us", "our biggest
  supplier is threatening to stop supply".
- **Does not count:** "sometime this year", "when we get around to
  it", "it would be nice".
- **Minimum bar (proposed):** they want the pilot to start within
  4–6 weeks. Later than that, the problem is not urgent enough to
  pay for.

### 5. Buyer and purchasing authority

- **Counts as evidence:** a named person and role who approves the
  spend, and what their approval process is — "our CFO signs off
  under PKR X; above that it goes to the board".
- **Does not count:** "I think I can approve it", "my manager
  would probably agree", or talking only to someone with no budget.
- **Rule:** the pilot discussion must include the budget owner, or
  a meeting with them must be booked. A champion without a buyer is
  not a pilot.

### 6. Budget availability

- **Counts as evidence:** they say which budget it would come from
  and that money exists for it — "we have a software budget, and
  this fits in it" or "I would need a new budget line, and here is
  how that gets approved".
- **Does not count:** "we'll find the money if it works" with no
  budget named, or any price we suggested first.
- **Rule:** never name a price before they have named the cost of
  their problem. The price discussion starts from their number.

### 7. Security and integration requirements

- **Counts as evidence:** their actual requirements, stated by
  them — where data may be stored, who may see it, what system it
  must (or must not) connect to, what their IT team needs to review.
- **Does not count:** assuming their requirements from another
  company's.
- **Hard limits for a first pilot (as the product stands today):**
  - Synthetic or historical invoice data first; real live data only
    after the real-data readiness gate is separately approved.
  - No ERP integration — the pilot runs standalone or with manual
    export. A prospect who requires ERP posting is not a pilot
    candidate yet.
  - No automatic payment, no auto-approval. A human approves every
    decision.
  - Data stays in the existing hosted setup (Supabase + Render +
    Netlify, free tiers) unless the founder approves otherwise.

### 8. Willingness to discuss a paid pilot

- **Counts as evidence:** they ask what a pilot would cost, what
  it includes, or how long it runs — in their own words — or they
  agree to a meeting whose stated purpose is pilot terms.
- **Does not count:** "keep me posted", "send me some information",
  "let me think about it", or any enthusiasm expressed before they
  have seen the demo and named their problem.
- **Minimum bar (proposed):** they agree to a dated meeting to
  discuss pilot terms, with the budget owner present or invited.

## What a paid pilot would include (proposed terms)

These are the terms to put to a prospect — not terms already agreed
with anyone.

- **Duration:** 4 weeks, fixed. Long enough to see a month-end,
  short enough to stay cheap.
- **Scope:** one company, one approver, up to two clerks, historical
  or synthetic invoices only at first. Real live invoices only if
  the real-data readiness gate has been separately approved.
- **What we do:** set up their tenant, load their historical
  invoices, train the two users (one session each), and meet weekly
  for 30 minutes to review exceptions.
- **What they do:** use it for real invoice checking during the
  pilot, give feedback weekly, and name one person who owns the
  pilot on their side.
- **Success measures (agreed before the pilot starts):**
  - Exceptions caught that would otherwise have been missed, counted.
  - Time spent checking invoices, before and after, in hours.
  - At least one month-end completed using PayableFix.
  - A go / no-go decision at the end, in writing.
- **What it is not:** not a free trial, not a permanent deployment,
  not a promise of ERP integration, not a promise of any feature
  that does not exist today.
- **Price:** to be set by the founder from the pilot discussions.
  Until then, no number is quoted to anyone.

## What a paid pilot does NOT include

- No real-money payments through the product. Ever. PayableFix does
  not pay suppliers.
- No automatic approvals. A human approves every decision.
- No ERP posting. The mock ERP stays mock.
- No service-level promise (uptime, response time) beyond the free
  hosting that exists today.
- No exclusivity, no custom development, no data migration from
  their old system.

## Concrete next-step commitments

A pilot conversation is only real if it ends with one of these,
with a date:

1. A meeting booked with the budget owner to discuss pilot terms.
2. A written list of their security/integration requirements,
   provided by them.
3. A set of historical invoices (synthetic or anonymised) provided
   by them for a pilot setup.
4. A signed pilot agreement (once terms and price are set).

"Let's stay in touch" is not a commitment. Record it as "no next
step agreed" in the scorecard.

## How to use this document

1. After each interview, check the eight questions against what was
   actually said. Score each one: **evidence**, **partial**, or
   **no evidence**.
2. A prospect needs **evidence** on at least 6 of 8 — including
   questions 5 (buyer) and 8 (willingness) — before a pilot
   discussion is opened.
3. Do not open a pilot discussion with a prospect who scores
   **no evidence** on budget or buyer, however enthusiastic they are.
   Enthusiasm without a buyer is a demo, not a pilot.
4. Record the scores in `docs/validation/VALIDATION_SCORECARD.md`.

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — where the
  evidence for these eight questions comes from.
- `docs/validation/VALIDATION_SCORECARD.md` — where the scores are
  recorded and the continue / narrow / improve / reconsider decision
  is made.
- `docs/validation/DEMO_SCRIPT.md` — what a prospect sees before
  any pilot discussion.
- `docs/validation/OUTREACH_MESSAGES.md` — how prospects are
  invited, and what is never promised.
