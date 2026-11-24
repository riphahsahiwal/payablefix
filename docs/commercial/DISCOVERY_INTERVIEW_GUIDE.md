# PayableFix — Discovery Interview Guide (Commercial Call Runbook)

**Scope:** how a discovery call is run, start to finish. **Status:** 2026-11-22.
**Relationship to the other guides (read this first — do not duplicate):**
the *questions by role* live in `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md`
(on the `docs/validation-kit` branch, unmerged) — AP Clerk, Finance Manager /
Controller, and CFO / budget-owner question sets, plus problem-severity and
current-process assessments. This document does **not** repeat those question
sets. It covers what that guide does not: scheduling, consent, timing, roles
on the call, the flow around the questions, buying-process questions, handling
objections live, and handing the conversation to the founder.
**Standing rule:** the founder leads prospect conversations personally. The
agent never conducts outreach or interviews a prospect. This guide is for the
founder (and anyone he explicitly asks to join a call).

## Before the call

- [ ] **Recruit against the criteria** — see `RECRUITMENT_CRITERIA.md`. The
      person must match the ideal customer profile hypotheses (validation kit
      `IDEAL_CUSTOMER_PROFILE.md`; commercial kit `BUYER_HYPOTHESES.md`) — a
      call with the wrong person produces evidence about the wrong problem.
- [ ] **Send the purpose in advance, in one sentence:** "We are learning how
      finance teams handle supplier-invoice exceptions; we are not selling
      anything on this call." Do not send a deck, a price, or a demo link
      before the call — the call is for listening.
- [ ] **Prepare the notes template** — `INTERVIEW_NOTES_TEMPLATE.md`, one copy
      per interviewee, blank. Have the evidence tracker open
      (`EVIDENCE_TRACKER.md` — it stays empty until a real interview exists).
- [ ] **Confirm the demo is awake** if a demo may be shown afterwards (one
      `/health` fetch a few minutes before — Render sleeps after ~15 min idle;
      see `docs/demo/SALES_PACKAGE.md`). Never show the demo before the
      discovery questions are done — a demo first turns the call into a sales
      pitch and the answers become polite.
- [ ] **Decide who is on the call and why.** Founder leads. One note-taker at
      most. No observers who have not been introduced to the interviewee.

## Consent and opening (2 minutes)

Read or paraphrase — do not skip this, even with a friendly contact:

> "Thank you for the time. This is a discovery conversation, not a sales
> call — I want to understand how you handle supplier invoices today. May I
> take notes? [If recording: may I record, and is it all right if I use
> anonymised notes to improve the product?] You can stop or skip any question.
> Nothing you say will be quoted publicly or attributed to you or your company
> without your explicit permission."

- If they decline recording, take notes by hand and do not record.
- If they decline note-taking, do not take notes — listen, and write up the
  notes immediately after the call from memory, marked as such.
- **Never** promise confidentiality you cannot keep (e.g. "this stays between
  us" when notes go into a shared tracker). The honest promise is: notes are
  anonymised, not attributed, and not shared outside the founder's team
  without permission.

## The 20-minute structure (the questions live elsewhere)

| Block | Minutes | Purpose | Where the questions are |
|---|---|---|---|
| Opening + consent | 2 | Set the contract for the call | Above |
| Warm-up | 3 | Their role, their team, their month | Validation kit interview guide §Warm-up |
| Role questions | 8 | How exceptions happen, who decides, what hurts | Validation kit interview guide (role sets) |
| Problem severity | 3 | Is this a real, frequent, costly problem? | Validation kit §Problem severity assessment; scored in `QUALIFICATION_SCORECARD.md` |
| Current process + volume | 2 | How they work today, how many invoices/exceptions | `CURRENT_WORKFLOW_QUESTIONNAIRE.md` |
| Buying process (only if the problem is real) | 2 | Who decides, how buying works, what blocks it | `BUYING_PROCESS_AND_OBJECTIONS.md` — ask only after severity is established; never before |
| Close | — | Next step, permission to follow up | Below |

**Interviewer rules (from the validation kit guide, restated because they
are load-bearing):** ask open questions; do not pitch; do not correct the
interviewee's process; do not quote a price; do not promise a feature; write
down their words, not your paraphrase; if they describe a problem the product
does not solve, write that down too — it is evidence, not a failure.

## Buying-process questions (ask only after severity is established)

From `BUYING_PROCESS_AND_OBJECTIONS.md` — the short list for the call:

1. "When something like this gets bought, who is involved — and who has the
   final say?"
2. "What does the approval path look like — a form, a committee, a budget
   owner signing off?"
3. "Is there a budget this would come from, or would it need a new one?"
4. "What would need to be true for you to try this on real invoices for a
   few weeks?" (Trial acceptance — do not negotiate terms on the call; note
   the answer.)
5. "What would stop this — security review, IT, a competing priority, an
   existing tool?"

## Handling objections live

Objections on a discovery call are information, not resistance. Do not argue.
Use the pattern: **acknowledge → ask → note.**

| Objection | Response pattern | Note |
|---|---|---|
| "We already have an ERP / OCR tool." | "What does it do well — and what still falls through to manual work?" | The gap is the evidence. See `BUYING_PROCESS_AND_OBJECTIONS.md` §3. |
| "We don't have that problem." | "What does your month-end look like, then?" | If the problem genuinely does not exist, that disqualifies the prospect — record it, do not persuade. |
| "We can't share data / security won't allow it." | "What would your security review need to see?" | Note the exact requirement; do not promise it on the call. See `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md` for honest answers. |
| "How much does it cost?" | "We haven't set a price yet — the pilot price comes from what we learn in
   conversations like this. What do you pay today for the manual work?" | Never quote a price; no price exists (gate C-3). Use `PRICING_MODELS_COMPARED.md` only after the call, for analysis. |
| "Can you integrate with our ERP?" | "Which ERP — and what would a first integration need to do?" | No vendor is assumed; the first target ERP is chosen from interview evidence (gate C-6). |

## Closing the call

- Summarise in their words: "So the biggest pain is [their words] — have I
  got that right?"
- Ask the next-step question: "Would you be open to a short follow-up once
  we've spoken to a few more teams — and is there anyone else on your team
  who lives with this problem daily that I should talk to?"
- Thank them. Do not pitch the pilot on the discovery call unless they ask —
  if they ask, note the interest and say the founder will follow up with the
  pilot scope (see `PAID_PILOT_PREPARATION.md`).
- **Within 24 hours:** complete the notes template, score the prospect in
  `QUALIFICATION_SCORECARD.md`, and add one row to `EVIDENCE_TRACKER.md`.
  Notes written a week later are reconstruction, not evidence.

## After the interview

- Score severity (problem-severity score — see `QUALIFICATION_SCORECARD.md`).
- Record the evidence (or the absence of it) — a "no problem found" is
  evidence too, and it counts against the segment hypothesis.
- If the interview contradicts a buyer hypothesis (`BUYER_HYPOTHESES.md`),
  note which hypothesis and how — do not quietly drop the hypothesis.
- No interview is quoted publicly, attributed, or counted as a commitment,
  a sale, or willingness to pay. Willingness to pay is evidenced only by a
  signed pilot agreement and a paid pilot fee — never by a polite "sounds
  interesting" on a call.

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the role question sets
  (`docs/validation-kit` branch).
- `RECRUITMENT_CRITERIA.md`, `QUALIFICATION_SCORECARD.md`,
  `CURRENT_WORKFLOW_QUESTIONNAIRE.md`, `BUYING_PROCESS_AND_OBJECTIONS.md`,
  `INTERVIEW_NOTES_TEMPLATE.md`, `EVIDENCE_TRACKER.md` (this folder).
- `docs/commercial/VALUE_PROPOSITION.md`, `BUYER_HYPOTHESES.md`,
  `PROSPECT_QUALIFICATION_CHECKLIST.md` (commercial kit,
  `docs/commercial-readiness` branch).
