# PayableFix — Customer Validation Tracker

**Scope:** the single record of what customer evidence exists for the First
Paying Customer program. **Status:** 2026-11-23 (Preflight §17 revision;
re-confirmed FR-40 GAPS initial pass, same day — still zero everywhere).
**Branch:** `work/preflight-customer` (Preflight "FINAL PRE-RELEASE
VERIFICATION" program, §17 first-customer preparation), from
`work/24pct-final-deliverables` @ `0e3322a`.

## ⚠ STATUS: ZERO VERIFIED INTERVIEWS

**No interviews have been conducted. No customers have been contacted. No
commitments, prices, demand findings, or willingness-to-pay findings exist.**

- **Verified real interviews to date: 0** — 0 discovery, 0 follow-up.
- The plan for 10 discovery + 5 follow-up interviews is in
  `FIRST_PAYING_CUSTOMER_PLAN.md` (§3). It is a **plan, not done**.
- **Every real-response field in this tracker is EMPTY.** The tables below
  contain no rows, no names, no quotes, no scores, and no numbers from any
  real person or company.
- **Do not invent any.** A row is added only after a real, founder-led
  interview, with the notes filed
  (`docs/commercial/INTERVIEW_NOTES_TEMPLATE.md`, P3) and the scorecard
  completed (`docs/commercial/QUALIFICATION_SCORECARD.md`, P3).
- The earlier prospect shortlist (27 full / 3 partial / 0 unverifiable, per
  the program brief) is **not** recorded here: no prospect on it has been
  contacted, so there is nothing to record. Its location in the repo was not
  verified by this workstream. Do not treat the shortlist as contacted,
  interested, or qualified, and do not add its names to this tracker.
- This tracker is not a CRM, a pipeline, or a forecast. A row is evidence of
  a conversation, not of a sale.

## How to add a row (founder only)

1. Conduct the interview (founder-led; see
   `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md`, P3, and
   `FIRST_PAYING_CUSTOMER_PLAN.md` §5).
2. Complete the notes template within 24 hours. Notes written later must be
   marked "written from memory on <date>" — they are reconstruction, not
   evidence.
3. Score the prospect (`QUALIFICATION_SCORECARD.md`): problem-severity
   score out of 9, qualification total out of 30, disqualifier pass/fail.
4. Add exactly one row to §1 below, with the evidence quoted — not
   summarised into enthusiasm.
5. If the interview produced no evidence of a problem, add the row anyway
   and write "no problem found" — negative evidence counts.
6. Update §2 (interview summary), §3 (hypotheses tested), and §4 (decision
   log) in the same sitting.
7. Keep the P3 `docs/commercial/EVIDENCE_TRACKER.md` in agreement — a
   prospect recorded here must be recorded there with the same scores, or
   the discrepancy must be explained. Do not maintain two different truths.

## Rules that protect the evidence

- **Real responses vs hypotheses are kept separate.** §1–§2 hold real
  responses only (currently none). §3 lists hypotheses as *to be tested*;
  the Held / Broke columns are empty until an interview tests them.
- **Anonymisation:** prospects are recorded by segment + role only (e.g.
  "Manufacturer — AP clerk"). Company names and personal names are removed
  before sharing beyond the founder's team. No interview is quoted publicly
  or attributed without the interviewee's explicit permission.
- **No second-hand claims.** "Someone told me manufacturers have this
  problem" is not evidence. Only interviews conducted and noted count.
- **No polite-counting.** A polite "sounds interesting" is not willingness
  to pay, not a commitment, and not a sale. Willingness to pay is evidenced
  only by a signed pilot agreement and a paid pilot fee.
- **No scoring on guesses.** If there is no evidence for a scorecard
  dimension, score 0 and write "no evidence". Never score on politeness.
- **A low score is evidence, not a failure.** Record it and move on.

---

## §1. Prospect tracker (EMPTY — no rows)

| # | Date | Prospect (anonymised: segment + role only) | Problem-severity score (out of 9) | Qualification total (out of 30) | Disqualifier? | Key quote (verbatim) | Next step |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |

*No rows. No interviews have been conducted.*

## §2. Interview summary (EMPTY — no rows)

| # | Date | Role interviewed | Segment | Problem found? | Cost named? | Budget signal? | Pilot willingness? | Volume (invoices/month) | Exceptions/month | ERP in use | Security requirements named |
|---|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | — | — | — |

*No rows. No interviews have been conducted.*

### §2a. Per-interview evidence record (template — copy once per interview)

*No interviews. When the first interview happens, copy this block once and
fill it in. Until then it stays blank.*

| Field | Real response (EMPTY until a real interview) |
|---|---|
| Date, segment, role interviewed | |
| Problem found? (yes/no + their words) | |
| Key quote (verbatim) | |
| Problem-severity score (out of 9) | |
| Qualification total (out of 30) | |
| Cost named? (hours/month, money) | |
| Volume (invoices/month, exceptions/month) | |
| Exception types seen (duplicates / price above PO / quantity mismatch / PO not found / other) | |
| Current process (arrival → check → exception → decision → payment) | |
| Arrival channels (email / PDF / portal / paper / WhatsApp) | |
| ERP / tools in use (vendor + version) | |
| Security requirements named (exact requirement) | |
| Buyer identified? (name/role or "none") | |
| Budget signal? (named budget/amount or "none") | |
| Purchasing timeline? | |
| Trial criteria (what they would need to see) | |
| Willingness to pay (their words; a stated number is a statement, not a commitment) | |
| Disqualifier? (pass / fail + which one) | |
| Next step agreed (in their words, owner + date) | |
| Hypotheses held / broke (H-numbers + evidence) | |
| Notes filed (template + date) | |

## §3. Hypotheses tested (TO BE TESTED — no tests run)

The hypotheses below are from `docs/commercial/BUYER_HYPOTHESES.md`
(H-1–H-13 as numbered there — see `FIRST_PAYING_CUSTOMER_PLAN.md` §8).
They are **hypotheses, not findings**. The Held / Broke columns are empty
because no interview has tested any of them.

**Correction (Phase 12, 2026-11-23):** the 24% version of this table used
different meanings for H-9/H-10/H-11 and omitted H-12/H-13. This revision
adopts the kit's canonical numbering and adds H-12 (ERP-standalone) and
H-13 (scans-minority). No interviews exist yet, so no recorded result
needed re-mapping.

| Hypothesis | Interviews testing it | Held | Broke | No evidence |
|---|---|---|---|---|
| H-1 — Manufacturers check invoices against POs and delivery notes by hand | 0 | — | — | — |
| H-2 — Raw-material price drift is a recurring exception (manufacturers) | 0 | — | — | — |
| H-3 — Month-end is the pain point, not the individual invoice | 0 | — | — | — |
| H-4 — Wholesalers see duplicate invoices often | 0 | — | — | — |
| H-5 — Volume, not complexity, is the wholesaler's problem | 0 | — | — | — |
| H-6 — Distributors have the goods-receipt gap | 0 | — | — | — |
| H-7 — Distributors care most about the audit trail | 0 | — | — | — |
| H-8 — The clerk is the champion, the finance manager/CFO is the buyer | 0 | — | — | — |
| H-9 — A separate approver exists, and segregation of duties matters | 0 | — | — | — |
| H-10 — Mismatches happen at least monthly | 0 | — | — | — |
| H-11 — The problem has a nameable cost | 0 | — | — | — |
| H-12 — ERP integration is a want, not a precondition, for the first customers | 0 | — | — | — |
| H-13 — Scanned paper invoices are a minority of the intake | 0 | — | — | — |

*Interviews testing each hypothesis: 0. Held: 0. Broke: 0.*

## §4. Decision log

See §8 (Decisions informed by evidence) — the Phase 12 log. No decisions
have been taken on customer evidence, because no customer evidence exists.
Founder decisions that do not rest on customer evidence belong in
`FOUNDER_DECISION_REGISTER.md`, not here.

## §5. Counts (all zero — verified 2026-11-22, re-confirmed 2026-11-23, re-confirmed again 2026-11-23 in Preflight §17 by reading every real-response table in this tracker — §1, §2, §6, §7, §8 — all have no rows, re-confirmed again 2026-11-23 in the FR-40 GAPS initial pass)

| Measure | Count |
|---|---|
| Discovery interviews conducted | **0** |
| Follow-up interviews conducted | **0** |
| Prospects contacted | **0** |
| Prospects qualified (24–30, no disqualifier) | **0** |
| Named buyers identified | **0** |
| Budget signals recorded | **0** |
| Pilot agreements signed | **0** |
| Pilot fees paid | **0** |
| Interviews finding "no problem" | **0** |

## §6. ERP-vendor tally (EMPTY — no interviews; new in Phase 12)

One row per prospect, filled from their answer to §5.9b Q1–Q2 of the plan
(vendor + version, where POs/GRNs/contract prices live, export capability).
This tally is the evidence for gate C-6 (first target ERP). Do not prompt
with the vendor list — record what they name. "No ERP — spreadsheets /
email / paper" is itself an answer: record it.

| # | Prospect (anonymised) | ERP / accounting system (vendor + version) | POs / GRNs / contract prices live in | Export possible? (CSV / API / manual / no) | Does it match invoices today? | Standalone pilot acceptable? (H-12) |
|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — |

*No rows. No interviews have been conducted.*

## §7. Pricing-discovery record (EMPTY — no interviews; new in Phase 12)

One row per prospect per phase (§5.14 of the plan). Record their words and
numbers only; "could not say" is a valid entry. **No price exists.** A
number recorded here is a statement from a prospect, not a price, not a
commitment, and not willingness to pay.

| # | Prospect (anonymised) | Phase 1 — problem cost named? | Phase 2 — current spend named? | Phase 3 — budget / approval threshold? | Phase 4 — pricing shape preferred? | Phase 5 — pilot-fee discussion? |
|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — |

*No rows. No interviews have been conducted.*

## §8. Decisions informed by evidence (EMPTY — no decisions taken on evidence; new in Phase 12)

A decision is recorded here only when it rests on a tracker row above.
Founder decisions that do NOT rest on customer evidence (e.g. OPEN-1
Option A) belong in `FOUNDER_DECISION_REGISTER.md`, not here.

| Date | Decision | Evidence relied on (tracker rows) | Decided by |
|---|---|---|---|
| — | — | — | — |

*No decisions have been taken on customer evidence, because no customer
evidence exists.*

## §9. Change log

| Date | Change | By |
|---|---|---|
| 2026-11-22 | Tracker created (Final 24% program, workstream CUSTOMER, §18). Hypotheses H-1–H-11; counts all zero. | 24% CUSTOMER workstream |
| 2026-11-23 | Phase 12 revision: hypothesis table corrected to kit numbering H-1–H-13 (H-9/H-10/H-11 meanings corrected; H-12/H-13 added); §6 ERP-vendor tally, §7 pricing-discovery record, §8 decisions-informed log added; status date and branch updated. No rows added — still zero interviews, zero contacts, zero commitments. | Phase 12 worker (`work/21pct-p12-customer`) |
| 2026-11-23 | Preflight §17 revision: counts re-confirmed at 0 by reading every real-response table (§1, §2, §6, §7, §8 — no rows); interview calendar added (§10, all slots EMPTY); status date and branch updated to `work/preflight-customer` from `0e3322a`; "Related documents" corrected — the P3 commercial files are on this branch, not on `work/27pct-p3-commercial` (D-§17-10). No rows added — still zero interviews, zero contacts, zero commitments. | Preflight §17 worker (`work/preflight-customer`) |
| 2026-11-23 | FR-40 GAPS initial-pass re-verification: counts re-confirmed at 0 by reading every real-response table (§1, §2, §6, §7, §8 — no rows) and the §10 calendar (all slots EMPTY); status date updated. No rows added — still zero interviews, zero contacts, zero commitments. | GAPS worker (`work/fr40-gaps`) |

## §10. Interview calendar (EMPTY — no interview scheduled; new in Preflight §17)

The founder-executable calendar from `FIRST_PAYING_CUSTOMER_PLAN.md` §3a.
A slot is filled only when a real person has agreed a real time. The plan
§3a holds the scheduling rules (20-minute discovery / 30-minute follow-up,
30-minute write-up block within 24 hours, max 2 interviews per week, no
pre-booking interviews 7–10 before the review after interview 5,
follow-ups only with the 5 most promising discovery interviewees, one
follow-up nudge at most). **All slots below are EMPTY.**

| Slot | Wave / step | Who (segment + role) | Date + time | Channel | Status | Write-up done (within 24h)? |
|---|---|---|---|---|---|---|
| 1 | Wave 1 / Step 1 | Manufacturer — AP clerk | | | EMPTY | — |
| 2 | Wave 1 / Step 1 | Manufacturer — AP clerk | | | EMPTY | — |
| 3 | Wave 1 / Step 2 | Wholesaler — AP clerk | | | EMPTY | — |
| 4 | Wave 1 / Step 2 | Wholesaler — AP clerk | | | EMPTY | — |
| 5 | Wave 1 / Step 2 | Distributor — AP clerk | | | EMPTY | — |
| — | **Review after interview 5** | Part III Step 3 (~2 hours) | | | NOT DONE | — |
| 6 | Wave 1 / Step 2 | Distributor — AP clerk | | | EMPTY | — |
| 7 | Wave 2 / Step 4 | Finance manager / Head of AP | | | EMPTY | — |
| 8 | Wave 2 / Step 4 | Finance manager / Head of AP | | | EMPTY | — |
| 9 | Wave 2 / Step 4 | Finance manager | | | EMPTY | — |
| 10 | Wave 2 / Step 4 | CFO | | | EMPTY | — |
| — | **Review after interview 10** | Part III Step 5 (~2 hours) | | | NOT DONE | — |
| 11 | Follow-up / Step 6 | (most promising discovery interviewee) | | | EMPTY | — |
| 12 | Follow-up / Step 6 | (most promising discovery interviewee) | | | EMPTY | — |
| 13 | Follow-up / Step 6 | (most promising discovery interviewee) | | | EMPTY | — |
| 14 | Follow-up / Step 6 | (most promising discovery interviewee) | | | EMPTY | — |
| 15 | Follow-up / Step 6 | (most promising discovery interviewee) | | | EMPTY | — |
| — | **Pilot go / no-go** | Part III Step 7 (per prospect) | | | NOT DONE | — |

## Related documents

- `FIRST_PAYING_CUSTOMER_PLAN.md` — the validation plan + paid-pilot
  package (this folder).
- `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md`,
  `RECRUITMENT_CRITERIA.md`, `QUALIFICATION_SCORECARD.md`,
  `INTERVIEW_NOTES_TEMPLATE.md`, `EVIDENCE_TRACKER.md` (**on this
  branch** — corrected in Preflight §17; the Phase 12 revision cited
  `work/27pct-p3-commercial`, but all five files are in
  `docs/commercial/` on this branch).
- `docs/validation/VALIDATION_SCORECARD.md` (decision framework),
  `CUSTOMER_INTERVIEW_GUIDE.md` (role question sets)
  (`docs/validation-kit` branch).
- `docs/commercial/BUYER_HYPOTHESES.md`,
  `PROSPECT_QUALIFICATION_CHECKLIST.md`
  (`docs/commercial-readiness` branch).
