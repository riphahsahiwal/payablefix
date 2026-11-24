# PayableFix — Prospect Qualification Checklist

**Status: CHECKLIST ONLY. No prospect has been scored against it.
Use it after an interview, with the prospect's own words as
evidence. A prospect is qualified only when the must-haves are all
met and no disqualifier is present.**

## How to use this checklist

1. Complete it after the interview, not during it.
2. Every tick needs evidence — a quote, a number, or a named fact
   from the prospect. "Seems likely" is not evidence.
3. Score the eight pilot questions separately in
   `docs/validation/PAID_PILOT_CRITERIA.md` (branch
   `docs/validation-kit`); this checklist is the first filter, the
   eight questions are the pilot test.
4. Record the result in
   `docs/validation/VALIDATION_SCORECARD.md` (branch
   `docs/validation-kit`).

## Must-haves — all required

| # | Check | Evidence (their words / number) | Met? |
|---|---|---|---|
| M1 | Buys from suppliers against purchase orders (PO-based buying, not ad-hoc card spending) | | [ ] |
| M2 | Handles, supervises, or pays supplier invoices as part of their job | | [ ] |
| M3 | Receives at least 20 supplier invoices a month | Number given: ______ | [ ] |
| M4 | At least one exception type (duplicate, total mismatch, price above PO, missing PO, goods not received) happens monthly or more often | Frequency named: ______ | [ ] |
| M5 | Can name a real invoice incident — what happened, and what it cost in money or hours | Incident: ______ Cost: ______ | [ ] |
| M6 | At least two people touch an invoice before payment (a checker and an approver) | Roles named: ______ | [ ] |
| M7 | Invoices arrive by email or PDF for the most part (paper-only scanning is not the main input) | Arrival channel: ______ | [ ] |
| M8 | A named person with budget authority exists, or a meeting with them can be booked | Budget owner: ______ | [ ] |

If any must-have is not met, the prospect is not qualified for a
pilot. Thank them, record the outcome, and stop. A friendly
conversation is not a qualification.

## Nice-to-haves — strengthen the case, not required

| # | Check | Evidence | Met? |
|---|---|---|---|
| N1 | Has had an invoice dispute, duplicate payment, or late payment in the last 3 months | | [ ] |
| N2 | More than one person touches an invoice before it is paid, with a stated approval limit | Limit: ______ | [ ] |
| N3 | Has an auditor, or a supplier, who has asked for proof of an approval | | [ ] |
| N4 | Month-end is delayed by unresolved invoices | Days delayed: ______ | [ ] |
| N5 | Wants the problem fixed this quarter (urgency with a date or event) | Date/event: ______ | [ ] |
| N6 | Can name what they pay today for invoicing tools, and roughly what it costs | Current spend: ______ | [ ] |

## Disqualifiers — any one ends the qualification

| # | Disqualifier | Present? |
|---|---|---|
| D1 | Requires automatic posting into their ERP before trying anything | [ ] |
| D2 | Requires automatic payment execution | [ ] |
| D3 | Wants the tool to approve invoices by itself (auto-approval) | [ ] |
| D4 | Needs multi-currency or multi-entity consolidation now | [ ] |
| D5 | Wants a tool that replaces their accounting package | [ ] |
| D6 | Buys ad-hoc on cards with no purchase orders | [ ] |
| D7 | Finance is fully outsourced to an accountant who does the checking | [ ] |
| D8 | Invoices arrive on paper only and scanning is the main input | [ ] |
| D9 | Employee of a competing AP or invoicing product | [ ] |
| D10 | Friend or family of the team, for the first five interviews | [ ] |

If a disqualifier is present, record which one and why, and do not
open a pilot discussion. If most prospects fail on the same
disqualifier (for example, they all need ERP integration), that is a
decision point for the founder — see the scorecard's decision
framework — not a reason to keep recruiting the same profile.

## Outcome

- **Qualified for a pilot discussion:** all must-haves met, no
  disqualifier, and at least 6 of the 8 pilot questions in
  `PAID_PILOT_CRITERIA.md` score "evidence" (including buyer and
  willingness).
- **Demo only:** must-haves met, but the buyer or willingness
  evidence is missing. Offer a demo (see
  `docs/validation/DEMO_SCRIPT.md`), not a pilot discussion.
- **Not qualified:** any must-have missing or any disqualifier
  present. Record the reason and move on.
- **Revisit later:** the problem is real but the timing is wrong
  (no urgency, no budget this quarter). Record the date to revisit
  and stop.

## What this checklist does not do

- It does not set a price or approve a pilot. Price and pilot terms
  are founder decisions, after the eight pilot questions are
  answered.
- It does not approve real-data use. Real-data readiness is a
  separate future gate.
- It does not replace the interview. A checklist filled in without
  a conversation is a guess.

## Related documents

- `docs/validation/IDEAL_CUSTOMER_PROFILE.md` — the profile this
  checklist applies (branch `docs/validation-kit`).
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — where the
  evidence comes from (branch `docs/validation-kit`).
- `docs/validation/PAID_PILOT_CRITERIA.md` — the eight pilot
  questions (branch `docs/validation-kit`).
- `docs/validation/VALIDATION_SCORECARD.md` — where the result is
  recorded (branch `docs/validation-kit`).
- `docs/commercial/BUYER_HYPOTHESES.md` — the hypotheses behind
  the must-haves.
