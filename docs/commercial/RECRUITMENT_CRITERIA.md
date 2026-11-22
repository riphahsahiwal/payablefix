# PayableFix — Recruitment Criteria (Discovery Interviews)

**Scope:** who to talk to in discovery, and who not to waste a call on.
**Status:** 2026-11-22.
**Standing rule:** the founder leads prospect conversations personally. The
agent never recruits, contacts, or interviews a prospect. This document is
the founder's checklist for choosing who to approach.
**Relationship to existing documents:** the ideal customer profile hypotheses
live in `docs/validation/IDEAL_CUSTOMER_PROFILE.md` (`docs/validation-kit`
branch) and the segment hypotheses in
`docs/commercial/BUYER_HYPOTHESES.md` (`docs/commercial-readiness` branch).
This document does not restate them — it turns them into recruit / do-not-
recruit criteria.

## Recruit — all of these should be true

| # | Criterion | Why it matters |
|---|---|---|
| R-1 | The person handles supplier invoices (or approves them) **weekly or more often** | Infrequent handlers cannot describe the problem from experience. |
| R-2 | Their company buys against purchase orders (PO-based buying) | The product matches against POs/GRNs/contract prices. No POs, no match. |
| R-3 | They can name a recent exception (duplicate, price above PO/contract, PO
      not found, quantity mismatch, currency issue) from memory | A problem they cannot recall is not a problem they feel. |
| R-4 | A separate approver exists (or should) — segregation of duties is a real
      concern, not an abstraction | SoD is a core product control; if nobody cares, the value proposition is weaker. |
| R-5 | They are the person who does the work (clerk / AP staff) **or** the person
      who feels the cost (finance manager / Head of AP / CFO) | Both roles are needed across the interview set — but each interview must be with someone who lives the problem, not someone who has heard of it. |
| R-6 | The company is in a segment in the buyer hypotheses (manufacturers,
      wholesalers, distributors — PO-based finance teams) | The hypotheses are what is being tested; recruiting outside them tests nothing. |
| R-7 | They can speak for 20 minutes and are willing to be quoted only
      anonymously (no public attribution without explicit permission) | A 20-minute call is the format; attribution is never assumed. |

## Prioritise — within the recruits, talk first to

1. Teams that describe month-end as the pain point (hypothesis H-3).
2. Teams that see duplicates often (H-4) or have a goods-receipt gap (H-6).
3. Teams where the clerk is reachable as the champion and a finance manager
   or CFO is reachable as the buyer (H-8) — both roles, not one.
4. Teams that can describe the cost of the problem in time or money (H-11) —
   without a nameable cost, pricing discovery has nothing to anchor on.

## Do NOT recruit

| # | Exclusion | Why |
|---|---|---|
| X-1 | Companies with no PO-based buying (pure expense / ad-hoc purchasing) | The product has nothing to match against. |
| X-2 | Companies that process a handful of invoices a month | The exception volume cannot justify the product; the ROI model has no inputs. |
| X-3 | People who do not touch AP (e.g. general IT, sales) | They cannot evidence the problem. |
| X-4 | Anyone recruited with a promise of a free product, a payment, or a
      discount | It biases the answers and creates a commitment that does not exist. |
| X-5 | Anyone contacted by the agent | The founder leads prospect conversations personally. No agent outreach. |

## How many, and when to stop

- **Target for the first round:** enough interviews to test each segment
  hypothesis at least twice (two manufacturers, two wholesalers, two
  distributors, across clerk and manager roles). The exact number is the
  founder's call — the validation scorecard's decision framework
  (`docs/validation/VALIDATION_SCORECARD.md`) is what the results feed.
- **Stop recruiting a segment** when two consecutive interviews in it produce
  no evidence of the problem (no exceptions, no cost, no urgency) — that is
  a finding against the segment, not a reason to keep looking for a friendlier
  interviewee.
- **Never** count a recruited-but-not-interviewed person as evidence, and
  never count a polite "sounds interesting" as willingness to pay.

## Sourcing (founder only)

The founder sources interviewees through his own network and conversations.
No bought lists, no scraped contacts, no mass outreach. The validation kit's
outreach messages (`docs/validation/OUTREACH_MESSAGES.md`) are the approved
wording for first contact — do not improvise a new pitch.

## Related documents

- `docs/validation/IDEAL_CUSTOMER_PROFILE.md`, `OUTREACH_MESSAGES.md`
  (`docs/validation-kit` branch).
- `docs/commercial/BUYER_HYPOTHESES.md`, `PROSPECT_QUALIFICATION_CHECKLIST.md`
  (`docs/commercial-readiness` branch).
- `DISCOVERY_INTERVIEW_GUIDE.md`, `QUALIFICATION_SCORECARD.md`,
  `EVIDENCE_TRACKER.md` (this folder).
