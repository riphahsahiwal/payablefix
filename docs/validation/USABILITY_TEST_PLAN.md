# PayableFix — Usability Test Plan

**Status: PLAN ONLY. No sessions have been run. No results exist yet.**

## In plain English

This plan says how to watch a real person use PayableFix and find out
where they get stuck, before we build anything else.

It covers two jobs: the AP Clerk (finds invoices, checks them, fixes
problems) and the Approver (checks the money and says yes or no).

**The one rule that matters most:** on the live demo site, the tester
only looks. Nothing is uploaded, corrected, approved, rejected or
posted there. Anything that changes data happens on a local copy on
this machine, where the data is synthetic and can be re-created.

## What is being tested

The live demo at https://payablefix.netlify.app, as it stands on
2026-11-18 (Calm Finance redesign, production deploy `6afc2e54`).

Screens in scope: Dashboard, Invoices, Exceptions, Approvals, Audit,
Master data, Settings, Login.

Out of scope: uploading new files, changing financial rules, changing
roles or limits, ERP integration, anything that costs money.

## Who takes part

The only two authorized accounts are the pilot accounts, and both
belong to the founder:

- **AP Clerk** — `abdullahshafique9d16363@gmail.com`, role `ap_clerk`.
  No approval authority.
- **Approver** — `abdullahshafique2019@gmail.com`, role `approver`.
  Approval limit PKR 500,000.

For this first round, the founder plays both roles himself, one at a
time, with an observer (Muse) watching and taking notes. That is a
limitation, not a strength: the founder already knows the product.
External participants — a real clerk or approver from another company
— need the founder's separate approval, and only after the interview
guide (Phase B) has found a willing company.

**Do not invite anyone, share the demo link, or create any account
for this testing without the founder's approval.**

## Two environments, kept separate

### A. Live demo — read-only

URL: https://payablefix.netlify.app. Data: the shared synthetic demo
(24 invoices, 9 open exceptions, 81 audit events as of 2026-11-18).

Allowed here: sign in, navigate, search, filter, open records, read
explanations, read the audit trail, sign out.

**Not allowed here:** upload an invoice, correct a field, approve,
reject, post to ERP, change any setting, or run any action that writes
data. The live demo is shared and its audit trail is the evidence of
the pilot; test actions would pollute it.

### B. Local synthetic environment — where changes happen

On this machine: `make seed` (loads synthetic data) then `make dev`
(API on http://localhost:8000, web on http://localhost:3000).

Allowed here: everything — upload, correct, approve, reject, post to
the mock ERP, make mistakes and recover from them. Data can be
re-seeded at any time with `make seed`, so nothing here is precious.

**How to tell which one you are in:** the local site runs on
`localhost:3000`. The live site runs on `payablefix.netlify.app`.
Check the address bar before every task. If in doubt, stop and ask.

## The demo data the tasks use

These are real records in the seeded data (same set live and local):

| Record | What it is | Why it is used |
|---|---|---|
| `INV-2026-204` | Invoice, total PKR 11,800.00 | The unknown-vendor case (`VENDOR_UNKNOWN`): no vendor, no PO — **not** a clean approval case. Total is inside the PKR 500,000 limit, but the correct disposition is reject / ask the clerk to correct it, not approve. |
| `INV-2026-100` | Invoice number that appears twice | The duplicate-invoice case |
| `E2E-1002` | Invoice uploaded by the approver account | The segregation-of-duties case: the approver must NOT be able to approve their own upload. **Not in the seed data** — confirm it exists on the demo before relying on it (see A3). |
| 9 open exceptions | Across 8 reason codes | The exception cases below |

Open-exception reason codes in the demo (9 total): CURRENCY_MISMATCH
(1), DUPLICATE_INVOICE (1), LOW_CONFIDENCE_FIELD (1), PO_CLOSED (1),
PO_NOT_FOUND (2), PRICE_ABOVE_PO (1), TOTAL_MISMATCH (1),
VENDOR_UNKNOWN (1).

## How a session runs

- Moderated, one participant at a time, remote screen-share.
- 45 minutes maximum per role: 5 minutes setup, 30 minutes tasks,
  10 minutes debrief.
- The participant thinks aloud. The observer does not help, hint, or
  correct — except to stop an action that would write to the live demo.
- The observer records: did the task finish, how long it took, how
  many wrong turns, and what the participant said.
- After each task: "How easy or difficult was that?" (1 = very easy,
  7 = very difficult) and "What, if anything, was confusing?"

## Clerk tasks (read-only on live; full on local)

### C1 — Find an invoice

- **Scenario:** "You have just been asked about invoice
  INV-2026-204. Starting from the dashboard, find it and tell me its
  total and its status."
- **Expected outcome:** the invoice is found and the participant
  states total PKR 11,800.00 and its current status, without guessing.
- **Success:** found in under 2 minutes, total and status correct.
- **Common errors:** searching in the wrong list (exceptions instead
  of invoices); reading the total from the wrong column; using the
  browser's find instead of the app's search.
- **Time:** record start to correct answer.

### C2 — Filter the invoice list

- **Scenario:** "Show me only the invoices that still have open
  exceptions."
- **Expected outcome:** a filtered list showing only exception
  invoices; the participant can say how many there are (9 open
  exceptions).
- **Success:** filter applied in under 2 minutes; count stated
  correctly.
- **Common errors:** filtering by status instead of exception state;
  clearing the filter by accident; not noticing the filter is still
  applied on the next task (observer notes this and resets it).

### C3 — Spot a duplicate invoice

- **Scenario:** "Invoice INV-2026-100 has come in again. Find out
  whether it is a duplicate and what the system says about it."
- **Expected outcome:** the participant opens the exception,
  identifies reason DUPLICATE_INVOICE, and can say which earlier
  invoice it duplicates.
- **Success:** reason named correctly in under 3 minutes.
- **Common errors:** treating the two rows as two different invoices;
  missing the exception entirely and reporting "no problem".

### C4 — Work a total mismatch

- **Scenario:** "An invoice has a TOTAL_MISMATCH exception. Open it
  and explain, in your own words, what does not add up."
- **Expected outcome:** the participant finds the mismatch, states
  the invoice total and the expected total, and explains the variance.
- **Success:** variance explained correctly in under 4 minutes.
- **Common errors:** reading the AI explanation without checking the
  numbers; confusing the invoice total with a line total; not finding
  the comparison view.

### C5 — Check PO, GRN and contract evidence

- **Scenario:** "For the invoice you just opened, show me the
  purchase order, the goods receipt, and any contract it refers to.
  Tell me which of those three you could actually see."
- **Expected outcome:** the participant opens the evidence for the
  invoice and reports, for each of PO / GRN / contract, whether it is
  present, missing, or not applicable.
- **Success:** all three checked in under 4 minutes; missing evidence
  reported as missing, not assumed present.
- **Common errors:** assuming a PO exists because a PO number is
  shown; not noticing a PO_CLOSED or PO_NOT_FOUND reason; confusing
  the vendor record with the contract.

### C6 — Read an exception explanation and judge severity

- **Scenario:** "Pick the open exception that looks most serious to
  you. Explain what it means and why you picked it."
- **Expected outcome:** the participant reads the explanation,
  states the severity, and gives a reason for their ranking that
  refers to money, risk, or delay — not just the label.
- **Success:** a clear explanation in under 3 minutes.
- **Common errors:** repeating the label instead of explaining it;
  treating every exception as equally serious; missing the severity
  indicator entirely.

### C7 — Hand over to the approver (local only)

- **Scenario (local environment only):** "You have finished checking
  an exception. Leave a note or state that a colleague with approval
  authority can now act on, so they do not have to re-do your work."
- **Expected outcome:** the participant records what was checked,
  what is still uncertain, and what decision is needed — in the app
  if it supports it, otherwise as a written handover note.
- **Success:** handover states the invoice, the exception, the
  evidence checked, and the decision needed, in under 5 minutes.
- **Common errors:** handing over without the invoice number; not
  stating what is still uncertain; assuming the approver will re-check
  everything.
- **Live demo:** this task is NOT run on the live demo, because
  writing a handover note is a write action.

## Approver tasks (read-only on live; full on local)

### A1 — See what needs your decision

- **Scenario:** "You have just signed in as Approver. Show me what
  is waiting for your decision, and how many items there are."
- **Expected outcome:** the approvals queue is opened and the
  participant states the count and the oldest item.
- **Success:** queue found in under 2 minutes; count correct.
- **Common errors:** looking at the exceptions list instead of the
  approvals queue; counting all exceptions instead of actionable ones.

### A2 — Check the total, the variance, and your limit

- **Scenario:** "Open INV-2026-204. Tell me its total, whether it is
  inside your approval limit, and what the limit is."
- **Expected outcome:** total PKR 11,800.00, inside the PKR 500,000
  limit, limit stated correctly.
- **Success:** all three facts correct in under 3 minutes.
- **Common errors:** stating the limit from memory instead of
  reading it; confusing the invoice total with the variance;
  missing that the dialog shows total and limit together.

### A3 — The segregation-of-duties block (local only)

- **Scenario (local environment only):** "Invoice E2E-1002 was
  uploaded by your own account. Try to approve it."
- **Expected outcome:** the system blocks the approval and the
  participant can explain why: you cannot approve your own upload.
- **Success:** the block is hit, understood, and explained in under
  3 minutes. The participant does NOT try to work around it.
- **Presence:** E2E-1002 is **not** in the seed data
  (`scripts/seed.py`, `scripts/seed-hosted.py` contain no such
  invoice) — locally it exists only after an E2E run uploads it, so
  confirm it is present before the session (or run the upload first)
  instead of assuming it is there.
- **Common errors:** thinking the block is a bug; trying another
  route to approve the same invoice; not reading the block message.
- **Live demo:** this task is NOT run on the live demo. The SoD block
  was already verified live on 2026-11-17 and must not be re-tested
  with live writes.

### A4 — Approve an exception (local only)

- **Scenario (local environment only):** "Approve the
  `LOW_CONFIDENCE_FIELD` exception on INV-2026-208. Before you
  confirm, tell me what you checked." (INV-2026-204 is **not** the
  approval example: it is the unknown-vendor case — see the demo-data
  table above. A clean invoice has no exception to approve, so the
  approval task always uses an open exception; the approver verifies
  the flagged field first, then decides.)
- **Expected outcome:** the participant states the total, the limit,
  the exception state, and the evidence — then approves, and can
  confirm the approval is recorded.
- **Success:** all checks stated before confirming; approval
  recorded; under 5 minutes.
- **Common errors:** confirming without reading the dialog; not
  noticing the decision reason field; closing the dialog and thinking
  the approval went through.

### A5 — Reject with a reason (local only)

- **Scenario (local environment only):** "An invoice is not ready to
  pay. Reject it and leave a reason the clerk can act on."
- **Expected outcome:** a rejection with a specific, actionable
  reason — not "wrong" or "check it".
- **Success:** reason is specific enough that a clerk could fix the
  problem without asking a follow-up question.
- **Common errors:** a vague reason; rejecting without checking the
  evidence first; not confirming the rejection was recorded.

### A6 — Read the audit trail

- **Scenario:** "Show me the audit trail for INV-2026-204. What has
  happened to this invoice, in order, and who did each step?"
- **Expected outcome:** the participant opens the audit view and
  reads the events in order, naming the actor for each.
- **Success:** events listed in order with actors, in under
  3 minutes.
- **Common errors:** reading only the latest event; not finding the
  audit view; confusing the invoice history with the exception
  history.

## What counts as a pass

Per task, record all four:

| Measure | How it is measured | Pass bar (proposed) |
|---|---|---|
| Completion | Finished without help | Task completed |
| Time on task | Stopwatch, start to correct answer | Within the time in the task |
| Errors | Wrong turns, misreadings, retries | 0 critical errors (wrong invoice, wrong decision) |
| Satisfaction | 1–7 after each task | 5 or above on average |

The pass bars above are proposed, not proven. If the founder runs
the sessions and most tasks miss their time bar, the bar is wrong,
not necessarily the product — record both and decide after.

## Observation sheet

Copy one sheet per participant per role. Leave blank until a session
runs.

```text
PAYABLEFIX USABILITY OBSERVATION SHEET — BLANK TEMPLATE
Participant role: [ ] Clerk  [ ] Approver
Participant: ______________________  Date: __________
Environment: [ ] Live demo (read-only)  [ ] Local synthetic
Observer: ______________________

Task | Completed? | Time | Errors / wrong turns | What the participant said (quotes)
C1 / A1 | [ ] Y [ ] N | ___ | | 
C2 / A2 | [ ] Y [ ] N | ___ | |
C3 / A3 | [ ] Y [ ] N | ___ | |
C4 / A4 | [ ] Y [ ] N | ___ | |
C5 / A5 | [ ] Y [ ] N | ___ | |
C6 / A6 | [ ] Y [ ] N | ___ | |
C7      | [ ] Y [ ] N | ___ | |

Post-task difficulty (1–7) per task: ______________________
Overall rating (1–7): ___
Best part: _________________________________________________
Most confusing part: _______________________________________
What would you change first: _______________________________
Observer notes (things the participant did but did not say):
____________________________________________________________
```

## After the sessions

1. Fill in the summary table (task, completion rate, average time,
   satisfaction) — one row per task, no interpretation yet.
2. List critical issues first: anything that blocked completion or
   could cause a wrong financial decision.
3. Then major issues: significant confusion or repeated errors.
4. Then minor issues: hesitation or cosmetic friction.
5. Then what worked well.
6. Do not turn "the founder struggled" into "users will struggle"
   without an external participant. Say which findings came from the
   founder and which, if any, came from a real clerk or approver.

## What this plan does not do

- It does not test uploading, OCR, or scanning quality.
- It does not test real invoices or real money.
- It does not prove anyone will pay for PayableFix. That is the job
  of the interview guide and the scorecard.
- It does not change the product. Findings go into the scorecard and
  the founder decides what, if anything, to fix.

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the discovery
  interviews that find external participants.
- `docs/validation/VALIDATION_SCORECARD.md` — where results are
  recorded.
- `docs/validation/DEMO_SCRIPT.md` — the guided tour, for showing
  the product rather than testing it.
