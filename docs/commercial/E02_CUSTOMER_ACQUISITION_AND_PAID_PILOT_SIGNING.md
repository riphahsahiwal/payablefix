# PayableFix — E-02 Customer Acquisition + Paid-Pilot Signing Process

**Scope:** E-02. The complete process from first contact to a signed,
paid pilot — and what counts as the first paying customer. **Status:**
PROCESS DOCUMENT. No prospect exists; no part of this process has been
executed.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews, 0 contacts, 0 commitments, 0 paying
customers, 0 pilot agreements signed.

## 1. The milestone, stated plainly (what counts — and what does not)

**The first paying customer milestone is claimed only when ALL THREE
are true:**
1. A **qualified prospect** (qualification score 24–30, no disqualifier)
   with a **named buyer** and a **named budget signal**; AND
2. A **signed paid-pilot agreement** (signed by both sides, fee and
   duration and conversion terms in writing); AND
3. **Payment received** for the pilot fee (fee in hand, not invoiced,
   not promised, not "processing").

**What does NOT count — none of these is the milestone, however encouraging:**
- A demo delivered, however well it went.
- An expression of interest, a verbal commitment, a "yes, let's do it"
  on a call, or a LinkedIn reply.
- A qualified prospect with no signed agreement.
- A signed agreement with no payment received.
- A free pilot (no payment exists by definition — see O-8).

If anyone reports the milestone on weaker evidence, correct it in the
same turn: the milestone is the three-part test above, nothing less.

## 2. Stage gates (in order — a stage is not entered until the previous stage's evidence exists)

| Stage | Exit evidence | Owner |
|---|---|---|
| **S1 — Recruit** | Prospects recruited per `RECRUITMENT_CRITERIA.md` (founder only; outreach messages are drafts, not sent, until the founder authorizes each one) | Founder |
| **S2 — Discover** | 10 discovery interviews conducted with the guide, notes filed within 24h, scorecards scored, tracker rows recorded (`FR13_DISCOVERY_KIT_INDEX.md`) | Founder (leads) |
| **S3 — Qualify** | Each prospect scored 0–30; qualified = 24–30 with no disqualifier, named buyer, named budget signal (`PROSPECT_QUALIFICATION_CHECKLIST.md`, `QUALIFICATION_SCORECARD.md`) | Founder |
| **S4 — Follow up** | 5 follow-up interviews (five-question script); pilot invitation sent only to qualified prospects (FIRST_PAYING_CUSTOMER_PLAN §4.4; one nudge only, §4.5) | Founder |
| **S5 — Propose** | Pilot proposal assembled per prospect (`PAID_PILOT_SCOPE.md` + `PAID_PILOT_PREPARATION.md`): scope, 4-week duration (working proposal), users/data, success measures M-1–M-6 agreed in advance, exit criteria, fee (FR-11 — founder-set), refund position (non-refundable unless the agreement says otherwise) | Founder |
| **S6 — Agree terms** | Pilot terms agreed: DPA/privacy/retention/deletion per FR-10 (counsel-reviewed or a recorded decision to proceed without counsel); subprocessor position resolved (FR-10 Q6); incident-notification terms set | Founder + counsel (FR-10) |
| **S7 — Sign** | Paid-pilot agreement signed by both sides. The agreement states: fee, duration, conversion to flat per-organisation subscription, what the pilot is not (no payment execution, no auto-approval, mock ERP unless a real adapter is agreed, text-layer PDFs only — see §4), success measures, exit/termination conditions, data retention + deletion position, support procedure | Founder (signs) |
| **S8 — Pay** | Pilot fee received. Record: amount, date, method (counts only — no account details in any doc). The milestone is claimable only now | Founder |
| **S9 — Onboard** | FR-27 ladder walked (§1 of `FR27_REAL_DATA_ONBOARDING_LADDER.md` — including recovery gate FR-01, price FR-11, terms FR-10, hold lifted FR-05 last); fresh pilot tenant, RLS verified before data loads; consent in writing (§3 of that pack); onboarding checklist Parts A–F | Founder |

**Blocked stages today:** S5–S9 are blocked by open founder decisions
(FR-10, FR-11, FR-12, FR-01, FR-05) and by zero interviews (S2). S1–S2
can start now — interviews use no real customer data and do not wait for
the recovery gate. No stage is skipped: a pilot proposed before S2–S3
evidence exists is a guess, not a qualification.

## 3. Who does what (and who does not contact anyone)

- **The founder** recruits, interviews, qualifies, proposes, negotiates,
  and signs. The founder conducts interviews or explicitly authorizes
  individual outreach.
- **The team (agents)** prepares materials only and never contacts any
  prospect, customer, vendor, or adviser.
- **Counsel** (if engaged under FR-10) reviews and rewrites the pilot
  terms. Counsel is engaged only by a separate founder decision after a
  fee quote (`FR10_PILOT_TERMS_REVIEW_PACKAGE.md` §4).

## 4. What the prospect is told, honestly, before signing (disclosure checklist)

Every item below must be stated to the prospect before S7 — check each
one off per prospect; a signed agreement without these disclosures is a
mis-selling risk, not a win.

- [ ] **Scan limitation.** Hosted product reads text-layer PDFs only;
  hosted OCR is disabled; scanned invoices need manual entry. Measured
  overbilling recall on scanned-style documents is well below the 0.95
  gate (Tesseract 0.75, RapidOCR 0.5833). The 1.0 figure is the
  text-layer synthetic figure.
- [ ] **No ERP posting.** Approvals produce a mock ERP draft, not a real
  posting. No real adapter exists. No payment execution, no auto-approval.
- [ ] **No reference customer.** They would be the first pilot customer.
  0 paying customers today.
- [ ] **Synthetic numbers are synthetic.** Demo numbers (200/200 text-layer
  set) are measured on fixtures, not real invoices. Real quality is
  measured on their first 20 labelled invoices (recall ≥ 0.95,
  false auto-approval 0.0) with the stop rules in the validation protocol.
- [ ] **No certifications.** No SOC 2 / ISO 27001 / pen test; no uptime
  SLA; no OCR accuracy guarantee; no DPA in place with any subprocessor
  until FR-10 resolves it (state the position as it stands at signing).
- [ ] **Pilot shape.** One company, one approver, up to two clerks, four
  weeks (working proposal); success measures and exit agreed in advance;
  fees non-refundable unless the agreement says otherwise.
- [ ] **Data terms.** What is processed, what leaves the system (counts
  and reason codes only), labelling by their approver, withdrawal rights,
  retention + deletion position as agreed under FR-10.

## 5. Tracker + records (where the evidence lives)

- `docs/commercial/EVIDENCE_TRACKER.md` — prospect tracker (§1/§2),
  interview summary, hypotheses tested, decision log. Completion evidence
  for E-02: tracker §5 counts (qualified prospect recorded with buyer,
  budget signal, agreement) **plus** the signed agreement **plus** the
  payment record. Tracker rows alone never prove the milestone.
- `docs/project/CUSTOMER_VALIDATION_TRACKER.md` — validation tracking
  (kept consistent with the evidence tracker; if they disagree, the
  evidence tracker governs and the disagreement is recorded).
- **Records kept per pilot:** signed agreement (filed, not pasted into
  any doc), payment record (amount + date + method — no account details),
  consent form, disclosure checklist (§4) as signed off, onboarding
  checklist run, validation report (counts + reason codes only).

## 6. If a prospect says no (or goes quiet)

- Record the outcome verbatim in the notes template + tracker (a "no"
  with a reason is evidence; a silent prospect is a non-response, not a
  rejection — record it as such after the one nudge in §4.5).
- A declined pilot is not a failed milestone — it is a data point for
  FR-11 (price) and FR-13 (profile). Do not re-approach with a free
  pilot (O-8) or a discount decided on the call.
- The process restarts at S1 with the next recruit. The 10 + 5 target
  counts interviews, not signings — a signing is the milestone, the
  interviews are the evidence base.

## Related documents

- `docs/commercial/FR13_DISCOVERY_KIT_INDEX.md` (S1–S4),
  `PAID_PILOT_SCOPE.md`, `PAID_PILOT_PREPARATION.md` (S5),
  `FR10_PILOT_TERMS_REVIEW_PACKAGE.md` (S6),
  `FR11_PRICING_APPROVAL_PACK.md` (S5 fee),
  `FR27_REAL_DATA_ONBOARDING_LADDER.md` (S9),
  `OBJECTION_HANDLING_GUIDE.md`
- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` (Part I validation plan,
  Part II paid-pilot package), `FOUNDER_DECISION_REGISTER.md` FR-13/FR-11/FR-10,
  decision package §§5.2, 5.4
