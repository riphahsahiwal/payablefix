# PayableFix — Qualification Scorecard

**Scope:** scoring a prospect after a discovery interview, so that prospects
can be compared on evidence instead of enthusiasm. **Status:** 2026-11-22.
**Relationship to existing documents:** the must-haves / nice-to-haves /
disqualifiers checklist is `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md`
(`docs/commercial-readiness` branch) — run that first; a prospect who fails
a disqualifier is out regardless of score. The problem-severity questions are
in `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` (§Problem severity
assessment). This scorecard turns those answers into numbers. The decision
framework the scores feed is `docs/validation/VALIDATION_SCORECARD.md`.

## How to score

- Score each dimension 0–3 after the interview, using the interviewee's own
  words (quote them in the notes template — `INTERVIEW_NOTES_TEMPLATE.md`).
- Score within 24 hours of the interview. Scores written later are
  reconstruction.
- If there is no evidence for a dimension, score 0 and write "no evidence" —
  never score on a guess, and never score on politeness.
- Total is out of 30. The total ranks prospects; it does not approve a pilot.
  A pilot needs the founder's decision plus the gates in
  `PAID_PILOT_PREPARATION.md`.

## Dimensions

| # | Dimension | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| 1 | **Problem frequency** | Exceptions are rare / cannot recall one | A few a year | Monthly | Weekly or more; month-end is dominated by them |
| 2 | **Problem severity (cost/time)** | No nameable cost | Annoyance, minutes | Hours per month, or a named money cost | Days per month, duplicate-payment risk, or a large named cost |
| 3 | **Current workaround pain** | Happy with the current process | Manual but tolerable | Spreadsheets / chasing suppliers / rework is resented | Workarounds are failing (missed duplicates, late payments, audit findings) |
| 4 | **Volume fit** | Handful of invoices/month | Tens/month | Hundreds/month | Hundreds+/month with a meaningful exception rate |
| 5 | **PO/GRN/contract data exists** | No POs, no GRNs | POs exist but are incomplete | POs + GRNs exist; contract prices patchy | POs + GRNs + contract prices maintained |
| 6 | **Buying authority reachable** | No buyer identified | A user with no buying influence | Finance manager reachable | Finance manager / CFO reachable and engaged |
| 7 | **Budget signal** | No budget and no willingness to discuss money | "Maybe someday" | A budget line exists that this could come from | Named budget / named amount they pay today for the manual work |
| 8 | **Security / integration fit** | Security review would block us outright (and we know why) | Unknown — review not yet discussed | Review needed; requirements named and look satisfiable | Requirements named and already satisfiable (see `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md`) |
| 9 | **Urgency** | No urgency; "nice to have" | Someday | This quarter | An event forces action (audit, growth, a duplicate payment that hurt) |
| 10 | **Pilot willingness** | Will not discuss a pilot | Willing to talk again | Willing to discuss a paid pilot | Willing to discuss a paid pilot **and** names the success measures they would accept |

## Problem-severity score (sub-score, for the record)

Dimensions 1 + 2 + 3 (frequency + severity + workaround pain), out of 9.
Record it separately — it is the cleanest single number for "does this
prospect feel the problem":

- **7–9:** severe, felt problem — the segment hypothesis is supported.
- **4–6:** real but moderate — worth a second conversation, not a pilot yet.
- **0–3:** no felt problem — the prospect (and possibly the segment) is
  disqualified for now; record it as evidence against the hypothesis.

## Interpreting the total (out of 30)

| Total | Meaning | Next step |
|---|---|---|
| 24–30 | Strong prospect | Founder follow-up; pilot preparation (`PAID_PILOT_PREPARATION.md`) |
| 16–23 | Promising | Second conversation; confirm the weak dimensions (usually budget, authority, or security) |
| 8–15 | Weak | Keep in the tracker; do not prioritise; re-test only if the segment hypothesis changes |
| 0–7 | Not a prospect | Record and move on. A low score is evidence, not a failure. |

**The score never overrides a disqualifier.** A prospect who fails any
disqualifier in the qualification checklist is out even at 30/30. A prospect
who scores 30/30 on politeness ("sounds interesting", no evidence quoted) has
been scored wrong — re-score with evidence only.

## Recording

One scorecard per prospect, filed with the interview notes. The totals go into
`EVIDENCE_TRACKER.md` (one row per prospect). The tracker stays **empty**
until a real interview exists — no prospect, no score, no row.

## Related documents

- `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md` (disqualifiers),
  `VALUE_PROPOSITION.md`, `BUYER_HYPOTHESES.md`
  (`docs/commercial-readiness` branch).
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` (severity questions),
  `VALIDATION_SCORECARD.md` (decision framework)
  (`docs/validation-kit` branch).
- `INTERVIEW_NOTES_TEMPLATE.md`, `EVIDENCE_TRACKER.md`,
  `CURRENT_WORKFLOW_QUESTIONNAIRE.md` (this folder).
