# PayableFix — FR-13 Discovery Kit: Delivery Index (Founder-Led)

**Scope:** FR-13 (E-01). The complete founder-led discovery kit, in one
place. **Target: 10 discovery interviews + 5 follow-ups.**
**Status:** KIT DELIVERED — materials ready. No interview has been
conducted. **Evidence status: 0 interviews, 0 contacts, 0 commitments.**
Every commercial claim stays a labelled guess until the interviews happen.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Rule:** the founder conducts the interviews or explicitly authorizes
individual outreach. The team prepares materials only and never contacts
anyone. Interviews use no real customer data and can start before the
recovery gate completes.

## 1. Target customer profile

(Detail: `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` §2; hypotheses:
`docs/commercial/BUYER_HYPOTHESES.md` H-1–H-13. Summary only here.)

- **The company:** a PO-based finance team that checks supplier invoices
  against purchase orders and goods receipts by hand — manufacturer,
  wholesaler, or distributor, in that test order. Invoices arrive mostly
  by email or PDF. **Not the profile:** paper-only intake (scanning is
  the main input — disqualifier D8), no POs, or no human approval step.
- **The people:** the AP clerk is the champion (lives the manual work);
  the finance manager / controller or CFO is the buyer (signs and pays).
  A separate approver exists and segregation of duties matters (H-8, H-9).
- **Priority segments (test in this order):** manufacturers (raw-material
  price drift, month-end pain), wholesalers (duplicate invoices, volume),
  distributors (goods-receipt gap, audit trail).
- **Anti-profile:** no POs; invoices arrive on paper only; the buyer
  wants full automation with no human approval; the company will not pay
  for a pilot (free-pilot ask — see `OBJECTION_HANDLING_GUIDE.md` O-8).

## 2. Qualified prospect criteria

- `docs/commercial/RECRUITMENT_CRITERIA.md` — recruit R-1–R-7, prioritise
  within recruits, do-not-recruit list, how many and when to stop,
  sourcing (founder only).
- `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md` — must-haves
  (all required), nice-to-haves, disqualifiers (any one ends it).
- `docs/commercial/QUALIFICATION_SCORECARD.md` — 0–30 per prospect;
  problem-severity sub-score out of 9; **qualified = 24–30 with no
  disqualifier** (E-02). Record every score in
  `docs/commercial/EVIDENCE_TRACKER.md`.

## 3. Outreach messages (drafts — NOT SENT)

- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` §4: first contact —
  LinkedIn (§4.1), email (§4.2), WhatsApp introduction (§4.3); follow-up
  after a discovery interview, pilot invitation (§4.4); one follow-up
  nudge only (§4.5). **All drafts, not sent. Do not send without the
  founder's explicit authorization per outreach.**
- Follow-up message (after the interview): §4.4 — thank, restate their
  words (not ours), state the agreed next step, attach nothing that
  overstates the product. One nudge only (§4.5); no chasing after that.

## 4. Interview guide

- `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md` — before the call,
  consent and opening (2 minutes), the 20-minute structure, buying-process
  questions (only after severity is established), handling objections live,
  closing, after the interview.
- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` §5 — question sets per
  role (clerk §5.3, finance manager/controller §5.4, CFO §5.5), severity
  (§5.6), process mapping (§5.7), volumes (§5.8), ERP/software (§5.9),
  security (§5.10), authority/timeline/trial criteria (§5.11),
  willingness-to-pay (§5.12 — only after pricing-discovery phases 1–4),
  ten-question discovery script (§5.13, use in order), five-question
  follow-up script (§5.14).
- `docs/commercial/CURRENT_WORKFLOW_QUESTIONNAIRE.md` — Parts A–E
  (intake, matching today, exceptions, approval/payment today, systems).
- **Consent on every call (do not skip):** read or paraphrase the opening
  + consent (§5.1); notes within 24 hours; verbatim quotes and numbers
  only — "not given" where not given.

## 5. Qualification scorecard

- `docs/commercial/QUALIFICATION_SCORECARD.md` (0–30; severity sub-score
  /9). Score each prospect the same day as the interview; file the
  scorecard with the notes template (§6). A score without notes is not
  evidence.

## 6. Interview notes template

- `docs/commercial/INTERVIEW_NOTES_TEMPLATE.md` — header, verbatim problem
  quotes, current workflow, numbers (their numbers only), severity score,
  buying process, objections raised (verbatim, with the response given),
  hypotheses tested (which held, which broke), scorecard total, next step
  agreed, interviewer reflections (labelled as interpretation, not evidence).
- `docs/commercial/FEEDBACK_TEMPLATE.md` — feedback capture, mapped to
  the scorecard. File notes within 24 hours of the call.

## 7. Follow-up message

- After a discovery interview: FIRST_PAYING_CUSTOMER_PLAN §4.4 (pilot
  invitation once qualified) and §4.5 (one nudge only).
- Follow-up interviews (5): use the five-question validation script
  (§5.14). Score and file them the same way as discovery interviews —
  a follow-up is evidence only if it is noted and scored.

## 8. Demo script

- `docs/commercial/DEMO_NARRATIVE.md` — full narrative (dashboard → one
  duplicate end to end → evidence → approval dialog → audit trail →
  close with three questions, then stop). Numbers in the demo are
  synthetic data, 2026-11-18 — say so on screen.
- **Honest failure modes — say them before the audience finds them**
  (DEMO_NARRATIVE "Honest failure modes"): scanned invoices — "if your
  invoices arrive as scanned images rather than PDFs with a text layer,
  the hosted product cannot reliably read them; hosted OCR is disabled;
  measured recall on scanned-style documents is well below the 0.95
  gate." Also: no ERP posting, no payment execution, no auto-approval.
- **What not to show:** anything the product does not do, any real
  customer data (none exists), any price (none is set — see
  `FR11_PRICING_APPROVAL_PACK.md`).

## 9. Pilot proposal

- `docs/commercial/PAID_PILOT_SCOPE.md` — scope template per prospect;
  minimal first-paid-pilot proposal (4 weeks fixed, one company, one
  approver, up to two clerks); required vs deferrable; what the pilot is
  not; ending the pilot.
- `docs/commercial/PAID_PILOT_PREPARATION.md` — proposal structure,
  success metrics and acceptance criteria (M-1–M-6), duration options
  (4 weeks short / 6–8 weeks standard, recommended / 12 weeks extended),
  founder checklist before proposing, trial-to-paid framework, security
  prerequisites, contractual questions (resolve with the prospect +
  professional advice before signing).
- The pilot agreement itself is assembled per prospect under
  `docs/commercial/E02_CUSTOMER_ACQUISITION_AND_PAID_PILOT_SIGNING.md`
  — a demo, an expression of interest, or a verbal commitment is not a
  signed pilot.

## 10. Objection-handling guide

- `docs/commercial/OBJECTION_HANDLING_GUIDE.md` (**new in this stream**
  — the catalogue was previously scattered across
  `BUYING_PROCESS_AND_OBJECTIONS.md` Part 2, `DISCOVERY_INTERVIEW_GUIDE.md`,
  and `FIRST_PAYING_CUSTOMER_PLAN.md` §5.15). Consolidated responses,
  what never to promise, and when to escalate to the founder instead of
  answering on the call.

## 11. Execution order + tracking (target 10 + 5)

1. Recruit per `RECRUITMENT_CRITERIA.md` (founder only). 2. Run the
   guide (§4). 3. Score (§5) and file notes within 24h (§6).
4. Record every row in `docs/commercial/EVIDENCE_TRACKER.md`
   (prospect tracker, interview summary, hypotheses tested, decision log
   — all EMPTY today; counts > 0 are the completion evidence for E-01).
5. After the fifth interview: review per
   `FIRST_CUSTOMER_AND_RECOVERY_OPTIONS.md` §10 (first-five-interview
   founder checklist) — what held, what broke, whether to continue
   recruiting the same profile.
6. After 10 discovery + 5 follow-ups: the ERP tally
   (`EVIDENCE_TRACKER.md` §6) is the input to FR-12
   (`FR12_ERP_SELECTION_DEFERRAL.md`); pricing discovery phases 1–4 are
   the input to FR-11 (`FR11_PRICING_APPROVAL_PACK.md`).

**Completion evidence (E-01):** tracker rows + notes templates +
scorecards; counts > 0 (first batch of 10 / 3). **Founder reply:**
`FR-13: starting interviews, first batch of [10 / 3]`.

## 12. What this kit does not do

- It does not recruit, contact, or interview anyone.
- It does not claim any prospect response, commitment, or interview has
  happened — none has.
- It does not set a price, choose an ERP, or approve a pilot. Those are
  separate founder decisions (FR-11, FR-12, E-02).

## Related documents

- All files named in §§2–10 above; `docs/commercial/BUYER_HYPOTHESES.md`,
  `COMPETITIVE_POSITIONING.md`, `VALUE_PROPOSITION.md`, `ROI_TEMPLATE.md`,
  `PRICING_DISCOVERY.md`, `VALIDATION_RECONCILIATION.md`
- `docs/project/FOUNDER_DECISION_REGISTER.md` FR-13; decision package §5.2
