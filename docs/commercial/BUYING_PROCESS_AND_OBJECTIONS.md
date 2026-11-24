# PayableFix — Buying Process and Objections

**Scope:** how a prospect buys, what blocks a purchase, and how to handle
objections honestly. **Status:** 2026-11-22.
**Relationship to existing documents:** pricing discovery questions live in
`docs/commercial/PRICING_DISCOVERY.md` (phases 1–5 — ask about the cost of
the problem first, always); the security/integration questions a buyer will
ask are in `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md`, answered
in `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md` and shortened in
`docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`. This document adds the
buying-process questions, the objection catalogue, and the trial acceptance
criteria — it does not repeat the pricing phases or the security answers.

## Part 1 — Buying-process questions (ask after severity is established)

Ask these only once the prospect has shown a real, felt problem. Asked too
early, they turn a discovery call into a sales call.

| # | Question | What the answer tells you |
|---|---|---|
| P1 | "When something like this gets bought, who is involved — and who has the final say?" | The buying committee; whether the person you are talking to can buy. |
| P2 | "What does the approval path look like — a form, a committee, a budget owner signing off?" | The steps and the time a purchase takes. |
| P3 | "Is there a budget this would come from, or would it need a new one?" | Whether money exists or must be created (a new budget is a slower, harder sale). |
| P4 | "What have you bought in this area before, and how did that go?" | Procurement friction, past scars, and the standard they will hold you to. |
| P5 | "What would need to be true for you to try this on real invoices for a few weeks?" | Trial acceptance (see Part 3) — in their words. |
| P6 | "What would stop this — security review, IT, a competing priority, an existing tool, timing?" | The blockers, named by the buyer (see Part 2). |
| P7 | "Who else should I talk to before we discuss a pilot?" | The rest of the committee — and whether the interviewee will introduce you. |

Record the answers verbatim in `INTERVIEW_NOTES_TEMPLATE.md`. A buying process
described vaguely ("I think finance handles it") is a weak signal — score
dimension 6 (buying authority) accordingly in `QUALIFICATION_SCORECARD.md`.

## Part 2 — Security and integration objections (catalogue)

An objection is information. Acknowledge, ask, note — do not argue, do not
promise. The honest answer for each is given; use it verbatim where quoted.

| # | Objection (their words) | What it usually means | Honest answer |
|---|---|---|---|
| O-1 | "We already have an ERP / OCR tool." | The problem may already be "solved" — or the existing tool leaves the exception work manual. | "What does it do well — and what still falls through to manual work?" The gap is the evidence. Positioning: PayableFix is not generic invoice OCR — it is deterministic matching + human approval + audit trail (see `docs/commercial/COMPETITIVE_POSITIONING.md` and `VALUE_PROPOSITION.md`). |
| O-2 | "We don't have that problem." | Either true (disqualifier — record it) or the problem is invisible to this person (ask about month-end). | "What does your month-end look like, then?" Do not persuade. |
| O-3 | "Security won't allow a new tool / we can't share data." | A real gate: security review, data residency, DPA. | "What would your security review need to see?" Note the exact requirement. Honest answers: `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`. Do not promise a DPA, a residency, or a certification that does not exist. |
| O-4 | "How much does it cost?" | They are testing whether this is a sales call, or they genuinely need a number. | "We haven't set a price yet — the pilot price comes from what we learn in conversations like this. What do you pay today for the manual work?" Never quote a price — none exists (gate C-3). |
| O-5 | "Can you integrate with our ERP?" | Integration is the assumed precondition — test whether it is (hypothesis H-12 says it is a want, not a precondition, for first customers). | "Which ERP — and what would a first integration need to do?" No vendor is assumed; the first target ERP is chosen from interview evidence (gate C-6). A CSV / file-export fallback exists in the ERP design; a live integration does not. |
| O-6 | "We need SOC 2 / ISO 27001 / a pen test." | Procurement has a checklist the product does not meet. | "We don't have those — no certifications, no pen test. If your procurement requires one, tell us early; it is a founder decision about scope, timing, and cost." Do not imply one is coming unless the founder has decided it. |
| O-7 | "What if the AI gets it wrong?" | They think the AI decides. It does not. | "The AI explains; deterministic code matches; a human approves. Nothing is auto-approved, and the audit trail records who decided what. The failure mode is a flagged exception for a human — not a wrong payment." |
| O-8 | "We can't be your first customer." | First-customer risk aversion. | "That's fair — that's why the first engagement is a paid pilot on your terms, with success measures agreed before it starts and exit criteria agreed too." (See `PAID_PILOT_PREPARATION.md`.) Do not offer a free pilot to overcome this — pricing is a founder decision. |
| O-9 | "Our invoices are in [another language / currency]." | Currency/language scope. | "Today the product finally approves PKR invoices only — non-PKR cannot be finally approved, and that is enforced in code. If your volume is non-PKR, say so — it decides whether you are a fit now or later." (Gate C-1.) |
| O-10 | "We need it to handle credit notes / zero totals." | Credit-note workflow. | "Zero and negative totals fail closed today — they are refused, not guessed at. A credit-note workflow is a separate specification the founder must approve (gate C-2)." |

## Part 3 — Trial acceptance criteria (to be agreed with the prospect, not imposed)

A trial (paid pilot) is accepted only if the following are agreed **before**
it starts. The criteria below are the template — the prospect's own words
fill them in (see `PAID_PILOT_PREPARATION.md` for the full preparation):

| # | Criterion | Agreed value (fill in per prospect) |
|---|---|---|
| T-1 | Duration | ___ weeks (options in the pilot preparation doc) |
| T-2 | Invoice volume in the trial | ___ invoices (real, agreed scope) |
| T-3 | Users | Clerk ___ ; Approver ___ ; Admin/escalation ___ |
| T-4 | Success measure 1 — exception handling time | From ___ minutes to ___ minutes per exception (measured, not estimated) |
| T-5 | Success measure 2 — exceptions caught | ___ duplicates / overbilling cases caught that the old process missed (counted, not claimed) |
| T-6 | Success measure 3 — audit completeness | 100% of decisions recorded with actor + reason + hash-chained audit event (verifiable) |
| T-7 | Security prerequisites met | DPA / privacy / retention / deletion terms agreed; subprocessor position stated; session-expiry verified (gates C-4, G-4) |
| T-8 | Exit criteria | What happens at the end if it works / if it does not — including data return/deletion (agreed in advance) |
| T-9 | Price / fee | Agreed by the founder (gate C-3) — **never left blank and never invented on the call** |

**Trial acceptance is judged on the agreed measures, measured during the
trial.** A trial that "felt good" but measured nothing is not accepted — it is
an anecdote. A trial that misses its measures is a finding, not a failure to
hide.

## Related documents

- `docs/commercial/PRICING_DISCOVERY.md` (pricing phases),
  `PROCUREMENT_SECURITY_QUESTIONNAIRE.md` (buyer's security questions),
  `COMPETITIVE_POSITIONING.md`, `VALUE_PROPOSITION.md`
  (`docs/commercial-readiness` branch).
- `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md`,
  `FIRST_CUSTOMER_SECURITY_FAQ.md`.
- `PAID_PILOT_PREPARATION.md`, `PRICING_MODELS_COMPARED.md`,
  `DISCOVERY_INTERVIEW_GUIDE.md` (this folder).
