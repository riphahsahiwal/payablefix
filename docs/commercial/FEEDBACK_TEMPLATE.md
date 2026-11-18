# PayableFix — Feedback Capture Form

**Status: BLANK FORM. One page per conversation or session. Fill it
in within 24 hours, in the participant's own words. This form is the
single step between a conversation and the validation scorecard: a
completed form maps directly onto one scorecard row, so nothing is
lost or reinterpreted between the two.**

## How this form maps to the scorecard

| Form field | Scorecard column |
|---|---|
| Prospect ID, role, industry | Prospect ID, Role, Industry |
| Invoices per month | Invoices / month |
| Primary problem (their words) | Primary problem (their words) |
| Evidence or example | Evidence or example |
| Current workaround | Current workaround |
| Buying authority | Buying authority |
| Commercial interest | Commercial interest |
| Agreed next step | Agreed next step |
| Severity scores | Interview summary (problem severity totals) |
| Usability observations (if a session ran) | Usability observations; usability results table |

---

```text
PAYABLEFIX FEEDBACK FORM — ONE PAGE
=====================================

Prospect ID: P-___     Date: __________     Interviewer: __________
Participant role: [ ] AP Clerk  [ ] Finance Manager / Controller
                  [ ] CFO / budget owner  [ ] Other: __________
Industry (their words): ____________________
Company size (if given): ____________________
Type: [ ] Research interview  [ ] Demo  [ ] Usability session
Environment (if usability): [ ] Live demo (read-only)
                            [ ] Local synthetic
Session ID (if usability): U-___

1. INVOICES PER MONTH (their number, or "could not say"): __________

2. PRIMARY PROBLEM — in their words, one sentence:
   _______________________________________________________________

3. EVIDENCE OR EXAMPLE — the specific incident they described:
   What happened: _______________________________________________
   When: _______________  Cost (money or hours, their words):
   _______________________________________________________________

4. HOW OFTEN — [ ] Weekly  [ ] Monthly  [ ] Rarely / never
   [ ] Could not say

5. CURRENT WORKAROUND — what they do today instead:
   _______________________________________________________________
   Most tedious part: ____________________________________________

6. CURRENT TOOLS AND SPEND — what they use, what it costs:
   _______________________________________________________________

7. BUYING AUTHORITY — who decides a spend (name the role):
   _______________________________________________________________
   Approval process (if described): _____________________________

8. COMMERCIAL INTEREST — only one, on what they actually said:
   [ ] none   [ ] curious   [ ] wants demo
   [ ] wants paid pilot discussion
   Their words for it: ___________________________________________

9. AGREED NEXT STEP — concrete step with a date, or "none agreed":
   _______________________________________________________________

10. PROBLEM SEVERITY — score what you heard (1–3 each):
    Frequency: ___  Cost: ___  Pain: ___  Workaround burden: ___
    Urgency: ___  TOTAL: ___ / 15
    (Strong 12–15 with a named incident and cost; below 8 is not a
    problem worth building for. See the interview guide.)

11. USABILITY OBSERVATIONS — only if a session ran:
    Tasks completed: ___ / 7   Avg time per task: __________
    Overall rating (1–7): ___
    Critical issues (blocked completion / could cause a wrong
    financial decision): ________________________________________
    Major issues (significant confusion / repeated errors):
    ____________________________________________________________
    What worked well: ____________________________________________

12. VERBATIM QUOTES — their words, not our summary:
    "___________________________________________________________"
    "___________________________________________________________"

13. OBSERVER NOTES — things they did but did not say:
    _______________________________________________________________

14. WHAT WE SHOULD DO NEXT WITH THIS PROSPECT:
    [ ] Record in scorecard and stop (no next step agreed)
    [ ] Book a demo (see DEMO_SCRIPT.md)
    [ ] Open a pilot discussion (only if 6 of 8 pilot questions
        score "evidence", including buyer and willingness)
    [ ] Revisit later on: __________ (date)

Filled in by: __________________  Date filled in: __________
```

## Rules for completing the form

1. **Their words first.** A quote beats a summary. If they did not
   say it, do not write it as if they did.
2. **"Could not say" is a valid answer.** Never guess a number for
   them, and never fill in a number later from another interview.
3. **Politeness is not interest.** Do not mark "wants demo" or
   "wants paid pilot discussion" unless they asked for it in their
   own words.
4. **One form per conversation.** A second conversation with the
   same person gets a second form with the same prospect ID.
5. **File it the same day.** Copy the row into
   `docs/validation/VALIDATION_SCORECARD.md` (branch
   `docs/validation-kit`) and keep the completed form with the
   interview notes. Do not store prospect contact details in the
   repository — names, emails, and phone numbers stay with the
   founder.
6. **No prospect contact details in this form.** Use the prospect
   ID (P-01, P-02, …). The mapping from ID to person lives outside
   the repo, with the founder.

## Related documents

- `docs/validation/VALIDATION_SCORECARD.md` — where the completed
  form lands (branch `docs/validation-kit`).
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the severity
  table and the questions behind fields 1–10 (branch
  `docs/validation-kit`).
- `docs/validation/USABILITY_TEST_PLAN.md` — the tasks behind
  field 11 (branch `docs/validation-kit`).
- `docs/validation/PAID_PILOT_CRITERIA.md` — the eight questions
  behind field 14 (branch `docs/validation-kit`).
- `docs/commercial/VALIDATION_RECONCILIATION.md` — where this form
  lives and why.
