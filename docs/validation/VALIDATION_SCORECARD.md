# PayableFix — Validation Scorecard

**Status: BLANK TRACKER. No prospects, interviews, or results have
been recorded. Every row below is empty until real work happens.**

## In plain English

This is the one place where validation results live. Each company we
talk to gets one row. Each usability session gets one row. When there
are enough rows, the decision framework at the bottom says what to do
next — keep going, narrow the focus, fix a workflow, or rethink the
whole idea.

The rule for this document: only genuine outcomes go in. A polite
conversation is not interest. A demo request is not a pilot. A pilot
is not a paying customer. Write what actually happened, in the
participant's own words, or leave the cell blank.

## Prospect tracker — blank

Copy one row per prospect. Do not fill in a row from memory of a
different conversation.

| Prospect ID | Role | Industry | Invoices / month | Primary problem (their words) | Current workaround | Interview date | Evidence or example | Usability observations | Buying authority | Commercial interest | Agreed next step |
|---|---|---|---|---|---|---|---|---|---|---|---|
| _P-01_ | | | | | | | | | | | |
| _P-02_ | | | | | | | | | | | |
| _P-03_ | | | | | | | | | | | |
| _P-04_ | | | | | | | | | | | |
| _P-05_ | | | | | | | | | | | |

### How to fill in each column

- **Prospect ID:** P-01, P-02, and so on, in the order first
  contacted. Never reuse an ID.
- **Role:** AP Clerk, Finance Manager / Controller, or CFO / budget
  owner — the role of the person interviewed, not the company.
- **Industry:** their industry, as they describe it.
- **Invoices / month:** a number they gave. If they could not say,
  write "could not say". Never guess.
- **Primary problem:** one sentence, in their words. If they did not
  name a problem, write "no problem named".
- **Current workaround:** what they do today instead — spreadsheets,
  manual double-checking, chasing suppliers. If none, write "none".
- **Interview date:** the date it happened. Not the date it was
  booked.
- **Evidence or example:** the specific incident they described —
  "paid invoice X twice in March", "month-end delayed 3 days". A
  quote beats a summary.
- **Usability observations:** only if they also did a usability
  session. Otherwise leave blank.
- **Buying authority:** can this person approve a spend, or who can?
  Write the name of the role that decides, not "yes" or "no".
- **Commercial interest:** only one of these four, and only on the
  strength of what they said:
  - `none` — no interest expressed.
  - `curious` — wants to hear more, no commitment.
  - `wants demo` — asked to see the product.
  - `wants paid pilot discussion` — asked what a pilot would cost
    or what its terms are.
- **Agreed next step:** the concrete step agreed with them, with a
  date — or "none agreed". "Stay in touch" is not a step.

## Usability results — blank

Copy one row per usability session.

| Session | Role | Date | Environment | Tasks completed | Avg time per task | Critical issues | Major issues | Overall rating (1–7) |
|---|---|---|---|---|---|---|---|---|
| _U-01_ | | | | _/7_ | | | | |
| _U-02_ | | | | _/7_ | | | | |

A critical issue is anything that blocked completion or could cause a
wrong financial decision. A major issue is significant confusion or
repeated errors. Record the issue in the participant's words first,
then the observer's interpretation — and label which is which.

## Interview summary — blank

Update after each interview. Numbers only from completed interviews.

- Interviews completed: 0
- Prospects contacted: 0
- Response rate: — (no data)
- Interviews by role: Clerk 0, Finance Manager 0, CFO 0
- Problem severity totals: strong 0, moderate 0, weak 0
  (see the severity table in the interview guide)
- Prospects with a named incident and a named cost: 0
- Prospects who asked for a demo: 0
- Prospects who asked about a paid pilot: 0
- Prospects with an agreed next step: 0

## Decision framework

Read this only after at least 5 interviews are complete. Deciding
earlier is guessing with a sample of one or two.

The thresholds below are **proposed**, for the founder to approve or
change. They are decision aids, not evidence.

### Continue — build the paid pilot

All of these:

- At least 5 interviews complete, across at least 2 roles.
- At least 3 prospects named a specific incident with a real cost
  (money or hours).
- At least 3 prospects have weekly or monthly exception problems.
- At least 2 prospects asked for a demo or a paid-pilot discussion.
- At least 1 prospect can name the person who would approve the
  spend.
- No single disqualifier (ERP integration required, auto-approval
  wanted) appears in a majority of interviews.

Action: define the paid pilot (see `PAID_PILOT_CRITERIA.md`),
recruit 1–2 pilot customers, and stop building new features until
the pilot runs.

### Narrow the customer segment

If the problem is real but only for a subset — for example, only
companies above 200 invoices a month, or only one industry, or only
companies with a separate approver:

- Rewrite `IDEAL_CUSTOMER_PROFILE.md` to that subset, with the
  interview IDs as evidence.
- Recruit the next 5 interviews only inside the narrowed segment.
- Do not keep recruiting the broad profile hoping for a different
  answer.

### Improve a specific workflow

If interviews and usability sessions agree that one workflow is the
blocker — for example, nobody can find the PO evidence, or the
approval dialog is confusing:

- Name the one workflow. Only one.
- Fix that workflow, then re-test it with the same tasks before
  building anything else.
- Do not start a second fix until the first is re-tested.

### Reconsider the value proposition

If any of these:

- Fewer than 2 of 5 prospects name a real problem with a real cost.
- Most prospects already have automated matching, or buy without
  purchase orders.
- Most prospects need ERP integration or auto-payment as a
  precondition.
- Nobody will discuss a paid pilot after seeing the demo.

Action: stop and rethink before building more. Options are a
different customer, a different problem in the same companies, or
pausing PayableFix development. This is a founder decision, not a
default to "build more features".

### What the framework does not decide

- It does not set a price. Pricing comes from the pilot discussions,
  not from this scorecard.
- It does not approve real-data use. Real-data readiness is a
  separate future gate (see below).
- It does not approve outreach beyond the interviews already
  approved.

## Real-data readiness — separate future gate

**Not part of this validation.** Using real customer invoices needs
its own decision, and it is not made here. The items below are
recorded so nobody mistakes validation progress for real-data
readiness.

Known gaps as of 2026-11-18 (from the project record, not from
interviews):

- Backup and restore are **deferred** by founder decision. No
  backups exist for the hosted demo, and no restore has been drilled
  there. Real customer data must not be loaded until a backup and
  restore procedure exists and has been tested.
- Hosted Supabase session expiration is **not independently
  verified** (local stub-mode tests only).
- The restricted demo is synthetic data only, mock ERP only, two
  pilot users only.
- No data-processing, retention, or deletion terms exist for real
  customer data.

When the founder decides to open this gate, those items become their
own task list. Until then, every interview, demo, and pilot uses
synthetic data only.

## Related documents

- `docs/validation/USABILITY_TEST_PLAN.md` — how usability results
  are produced.
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — how interviews
  are run and scored.
- `docs/validation/IDEAL_CUSTOMER_PROFILE.md` — who to recruit.
- `docs/validation/PAID_PILOT_CRITERIA.md` — what a paid pilot
  requires.
