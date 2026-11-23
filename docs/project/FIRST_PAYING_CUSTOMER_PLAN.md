# PayableFix — First Paying Customer Plan

**Scope:** the practical plan to move from synthetic demo to validated demand
and a paid pilot. **Status:** 2026-11-23 (Preflight §17 revision).
**Branch:** `work/preflight-customer` (Preflight "FINAL PRE-RELEASE
VERIFICATION" program, §17 first-customer preparation), from
`work/24pct-final-deliverables` @ `0e3322a`.
**Standing rule:** the founder leads prospect conversations personally. The
agent never conducts outreach, contacts a prospect, or interviews a customer.
Every outreach message in this document is a **DRAFT — NOT SENT**. No
outreach has been sent under this plan.

## What changed in Phase 12 (2026-11-23) vs the 24% version

1. **This plan is now executable from this file alone.** The 24% version
   pointed at load-bearing files that are NOT on this branch
   (`docs/validation/*` on `docs/validation-kit`;
   `BUYER_HYPOTHESES.md`, `PROSPECT_QUALIFICATION_CHECKLIST.md`,
   `PRICING_DISCOVERY.md`, `ROI_TEMPLATE.md`, `PAID_PILOT_SCOPE.md`,
   `ONBOARDING_CHECKLIST.md` on `docs/commercial-readiness`). A founder
   working from this branch could not open them. The checklists, the
   eight pilot questions, the pricing-discovery phases, and the pilot
   scope template are now inlined here (§6.4, §6.5, §5.14, §B-3a).
   The off-branch files remain the sources; this plan no longer depends
   on the founder chasing branches.
2. **Hypothesis numbering corrected.** The 24% §8 renumbered the kit's
   hypotheses: its H-9/H-10/H-11 did not match
   `docs/commercial/BUYER_HYPOTHESES.md`. This revision adopts the
   kit's canonical numbering H-1–H-13, adds the two hypotheses the 24%
   version omitted (H-12 ERP-standalone, H-13 scans-minority), and
   records the confirm/refute test for each (§8). The tracker §3 is
   updated to match.
3. **ICP made specific and labelled.** §2 now separates KNOWN (verified
   product facts) from HYPOTHESIS (everything about the market), adds
   AP-team shape, ERP-in-use (unknown — listen-for list), arrival
   channels, the "four must-be-true" problem test, and the full
   disqualifier list D1–D10.
4. **OCR claims corrected against the candidate.** The brief's
   "Tesseract ~600 MB" is wrong: measured Tesseract is ~135–164 MB
   per case (app + engine ≈ 350 MB, plausibly fits 512 MB — hosted
   smoke test still needed). RapidOCR is ~652 MB bare / ~693 MB
   in-app / ~850 MB combined — does not fit 512 MB Render free.
   Scan overbilling recall measured 0.583–0.75 pre-guard (miss
   25–42%); RapidOCR post-guard reached 1.0 on the RW set but the
   C11E re-run still showed PRICE_ABOVE_PO recall 0.5 — scan OCR is
   NOT proven. Pilot default is text-layer PDFs; scans are handled by
   manual entry, not OCR (§B-4, §B-5). Sources: Appendix A.
5. **Interview scripts given timings.** A minute-by-minute 20-minute
   discovery script (§5.0) and a 30-minute validation/follow-up script
   (§5.15) are added; the 24% version had question sets but no
   follow-up script and no timings. ERP discovery (§5.9), AP workflow
   (§5.7), and buying-authority (§5.11) question sets are expanded.
6. **Security objections answered honestly in one place** (§5.13):
   each likely objection mapped to the honest answer, grounded in the
   verified product (Appendix A) — including data residency, no DPA
   yet, no hosted backup, no MFA/SSO/JWT revocation, 1-hour JWT
   expiry, no certifications, `LLM_PROVIDER=none`, mock ERP only.
7. **Qualification made usable.** The full must-have / nice-to-have /
   disqualifier checklist is inlined (§6.4); the M3 floor (≥20
   invoices/month) is reconciled with the ICP sweet spot (50–500);
   a worked synthetic scoring example is added (§6.6).
8. **Pilot package reconciled.** Duration: the 24% plan said 6–8 weeks
   while `PAID_PILOT_SCOPE.md` says 4 weeks fixed — this revision
   recommends 6–8 weeks, records the conflict, and leaves the choice
   to the founder (§B-1). Scope template (§B-3a), Required vs
   Deferrable (§B-5a), expanded conversion criteria (§B-14a),
   onboarding requirements (§B-10a), and an expanded support plan
   (§B-17) are added.
9. **Part III is new: a founder action plan** — ordered steps the
   founder can execute personally, with what to prepare, what to ask,
   what to record, and which decision each interview informs. No
   additional product engineering is needed to start it.

## What changed in Preflight §17 (2026-11-23) vs the Phase 12 version

1. **Interview calendar added (§3a).** The plan had waves and a founder
   action plan but no calendar to execute against. §3a is a
   founder-executable calendar: 15 dated slots (10 discovery + 5
   follow-up), all EMPTY, with scheduling rules and a 24-hour write-up
   slot per interview. The tracker gains the same calendar (§10).
2. **Pilot duration: both options now specified in full (§B-1a).**
   Phase 12 recorded the conflict (scope doc 4 weeks fixed vs
   preparation doc 6–8 weeks) and recommended 6–8 weeks, but only the
   6–8-week timeline existed in the package. §B-1a now specifies the
   4-week option week by week, what each option can and cannot measure,
   and the recommendation reasoning grounded in implementation and
   integration scope (fixed ~2-week pre-live work, month-end coverage,
   read-only ERP-import fit, exception-sample size). Recommendation
   stays 6–8 weeks; the founder still decides — the conflict is NOT
   closed by this revision.
3. **Pilot objectives made explicit (§B-1b).** B-1 stated the purpose;
   the six objectives (O-P1–O-P6) are now listed so the pilot can be
   judged against them at close.
4. **Acceptance tests added (§B-9a).** B-9 had success measures but no
   procedures to run. §B-9a lists the ten concrete tests (audit-chain
   verification, SoD/limit/non-PKR/zero-total refusals, CSV export,
   cross-tenant isolation, session expiry, M-7 completeness, measure
   computation from audit timestamps) with when each runs and what
   evidence is recorded.
5. **Staged onboarding procedure added (§B-10b).** B-10a summarised the
   runbook's Parts A–F. §B-10b is the staged procedure (Stages 0–7)
   with entry/exit criteria per stage and the hard real-data stop: NO
   real invoices until Stage 3 exits — security gates passed, hosted
   backup/restore authorised and demonstrated, contracts in place, ERP
   requirements defined, founder's explicit real-data permission, and
   financial-action restrictions separately reviewed.
6. **Pricing options specified (§B-13a).** B-13 had hypotheses PH-1–PH-5
   and a candidate recommendation but no per-model option sheets. §B-13a
   specifies each model the task requires — subscription (flat
   per-organisation), per-invoice, per-exception, paid-pilot fixed fee,
   setup/integration fee, tiered (future) — with structure, transparent
   assumptions, what validates it, and the price-setting formula with
   amounts left blank. Every model is labelled PROPOSED, not validated;
   no amount in this document is a price and no binding offer is made.
7. **AP workflow questionnaire referenced (§5.7, §1).**
   `docs/commercial/CURRENT_WORKFLOW_QUESTIONNAIRE.md` (Parts A–E) is
   on this branch and covers the structured workflow questionnaire, but
   the Phase 12 plan never referenced it. It is now in the §1 map and
   cited at §5.7.
8. **Corrections (Appendix B):** compliance-kit count 20 → 21 (D-§17-1);
   §5.14 Q19 reworded off the "four-week pilot" anchor (D-§17-3);
   header branch updated (D-§17-4). No interviews, contacts,
   commitments, prices, or real data added — the tracker still reads 0
   everywhere, re-confirmed in this revision.

## What changed in FR-40 GAPS initial pass (2026-11-23) vs the Preflight §17 version

No substance change — this is a re-verification pass, not a rewrite.
Re-checked against the canonical tree `work/preflight-gate-g` @
`60e6e4e` (tree `d5db9edd…`) and the Gate G2 confirmation battery:

1. **Zero interviews re-confirmed.** The tracker
   (`CUSTOMER_VALIDATION_TRACKER.md`) was read in full again: every
   real-response table (§1, §2, §6, §7, §8) has no rows; §5 counts all
   zero; §10 calendar all slots EMPTY. Still 0 verified interviews,
   0 contacts, 0 commitments, 0 paying customers, no selected first
   real ERP, no approved pricing.
2. **Plan sections verified present (finalized for this pass):** ideal
   customer profile (§2, hypotheses labelled, not facts); buyer
   qualification (§6 + scorecard); recruitment templates (§4, DRAFTS
   NOT SENT); interview questions (§5, incl. AP invoice-volume,
   exception-handling time, ERP discovery, competitive alternatives,
   security concerns, budget ownership); pain measurement (§6
   problem-severity scores); ROI calculator (§B-13, their numbers
   never ours, worked example labelled invented); pilot success
   metrics (§B-9 M-1–M-7 + §B-9a tests T-1–T-10); pilot duration
   (§B-1a + §B-10: 6–8 weeks recommended vs 4 weeks — founder
   decides, conflict NOT closed); pricing hypotheses (§B-13 PH-1–PH-5
   + §B-13a per-model sheets, every model PROPOSED, amounts blank /
   TO BE SET by the founder — no price exists); paid-pilot proposal
   (§B-1–§B-18 + §B-18 assembly checklist); conversion-to-paid
   checklist (§B-14 + §B-14a); founder action list (Part III Steps
   0–7 + "What the founder does NOT need to wait for" — executable
   before real-data authorization).
3. **One stale reference corrected (Appendix A V-9):** the JWT-expiry
   row cited "the final integrated tree `ae0e757`" — superseded. The
   1-hour expiry was re-verified on the canonical tree `60e6e4e`
   (`apps/api/src/ap_invoice/config.py:118`, `jwt_expiry_hours: int
   = 1`) and the row now names `60e6e4e`. No other Appendix A claim
   needed a correction in this pass (Appendix A was verified against
   Candidate A `d17a9c7` by method; the Gate G/G2 batteries are the
   evidence for the canonical tree).
4. **No outreach, no interviews, no accounts, no promises.** Nothing
   in this pass contacts a customer or prospect, fabricates an
   interview, creates a real customer account, or promises an
   unverified integration or OCR capability. The full verification
   log is Appendix C.

## 0. Evidence status — read this first

- **Verified real interviews to date: 0.** No discovery interview and no
  follow-up interview has been conducted. The 10 discovery + 5 follow-up
  interviews in this plan are a **PLAN, not done**.
- **No demand, revenue, or commitment has been verified.** Nothing in this
  document is evidence of demand. Willingness to pay is evidenced only by a
  signed pilot agreement and a paid pilot fee — never by a polite "sounds
  interesting" on a call.
- **Prospect shortlist:** an earlier shortlist exists (27 full / 3 partial /
  0 unverifiable, per the program brief). Its location in the repo was **not
  verified by this workstream** and **no prospect on it has been contacted**.
  Do not treat the shortlist as contacted, interested, or qualified.
- **Financial-action hold: ACTIVE.** Hosted backup gate unmet, so real-data
  readiness is 0. No real customer data may be processed until the gates in
  §9 are met.
- **Pricing: NOT decided.** Founder decision D-04 is open. No price exists.
  Every number in this document that looks like a price is a labelled
  hypothesis or a synthetic illustration — never a price.
- **Tracker:** `CUSTOMER_VALIDATION_TRACKER.md` (same folder) is the single
  record of real responses. It is empty, and it stays empty until a real
  interview exists.

## 0a. How to tell KNOWN from HYPOTHESIS in this document

| Label | Meaning | Example |
|---|---|---|
| **KNOWN** | Verified against the candidate code/docs (Appendix A) or a live check recorded in the program | "Approved invoices are terminal (409 INVOICE_TERMINAL)" |
| **HYPOTHESIS** | A guess about a real company or the market; untested until an interview tests it | "Manufacturers check invoices against POs by hand" |
| **DRAFT** | A proposed term, template, or message; not agreed with anyone | Every pilot term in Part II; every outreach message |
| **SYNTHETIC** | Invented numbers used only to show arithmetic | The ROI worked example (§B-13) |

If a sentence in this plan carries no label, treat it as HYPOTHESIS when it
is about a customer or the market, and as DRAFT when it is about a pilot
term. Nothing about a real company is KNOWN today — there are 0 interviews.

## 1. What this plan builds on (do not duplicate)

| Piece | Where it already lives | What this plan adds |
|---|---|---|
| Ideal customer profile (hypotheses) | `docs/validation/IDEAL_CUSTOMER_PROFILE.md` (`docs/validation-kit` branch — **not on this branch**) | §2 restates the profile in full, with KNOWN/HYPOTHESIS labels; the kit doc remains the source |
| Role question sets (clerk / manager / CFO) | `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` (same branch — **not on this branch**) | §5 gives the working question sets for the first 15 interviews, now with timings; the kit guide remains the source |
| AP workflow questionnaire (intake / matching today / exceptions / approval / systems) | `docs/commercial/CURRENT_WORKFLOW_QUESTIONNAIRE.md` (**on this branch**, 106 lines) | §5.7 cites it as the structured questionnaire for the current-process mapping; Parts A–E + opportunity-cost assessment + red flags. The plan's §5.7 questions are the working set; the questionnaire is the fuller instrument — use either, record in the tracker either way |
| Outreach wording | `docs/validation/OUTREACH_MESSAGES.md` (same branch — **not on this branch**) | §4 gives the drafts for this program (first contact + pilot invitation + referral ask); the kit is the approved wording source |
| Buyer hypotheses H-1–H-13 | `docs/commercial/BUYER_HYPOTHESES.md` (`docs/commercial-readiness` branch — **not on this branch**) | §8 maps each hypothesis to the interviews that test it, with confirm/refute tests; the kit numbering is now used exactly |
| Qualification (must-haves / disqualifiers) | `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md` (same branch — **not on this branch**) | §6.4 inlines the full checklist M1–M8 / N1–N6 / D1–D10; the checklist remains the authority |
| Discovery call runbook | `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md` (**on this branch**) | §5.0 gives the timed 20-minute script; the runbook remains the authority on flow |
| Recruitment criteria | `docs/commercial/RECRUITMENT_CRITERIA.md` (**on this branch**) | §3 applies it; not restated in full |
| Qualification scorecard (0–30) | `docs/commercial/QUALIFICATION_SCORECARD.md` (**on this branch**) | §6 uses its scoring; the scorecard remains the authority |
| Interview notes template | `docs/commercial/INTERVIEW_NOTES_TEMPLATE.md` (**on this branch**) | §10 uses it; not duplicated |
| Evidence tracker | `docs/commercial/EVIDENCE_TRACKER.md` (**on this branch**) | `CUSTOMER_VALIDATION_TRACKER.md` is this program's tracker; the two must agree (see §10) |
| Paid-pilot scope | `docs/commercial/PAID_PILOT_SCOPE.md` (`docs/commercial-readiness` branch — **not on this branch**) | Part II of this plan is the founder-ready pilot package built on it; the scope template is inlined at §B-3a |
| Pilot preparation | `docs/commercial/PAID_PILOT_PREPARATION.md` (**on this branch**) | Part II §B-7 applies its preconditions; not repeated in full |
| Pricing discovery + models | `docs/commercial/PRICING_DISCOVERY.md`, `PRICING_MODELS_COMPARED.md` (commercial-readiness / **on this branch** respectively) | §5.14 inlines pricing-discovery phases 1–5; Part II §B-13 restates the hypotheses; the discovery doc remains the process |
| ROI template | `docs/commercial/ROI_TEMPLATE.md` (commercial-readiness branch — **not on this branch**) | Part II §B-13 reuses its formulas with a **different** synthetic example, plus a blank worksheet |
| Demo script (20 min) | `docs/validation/DEMO_SCRIPT.md` (`docs/validation-kit` branch — **not on this branch**); `docs/demo/SALES_PACKAGE.md` | Part II §B-6 gives the condensed flow; the script remains the source |
| Security / legal pack | `docs/compliance/*` (**on this branch**, 21 files — corrected in Preflight §17; the Phase 12 plan said 20) + `docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` | Part II §B-8 summarises the prerequisites; §5.13 gives the honest answers; the compliance docs remain the source |
| Onboarding runbook | `docs/commercial/ONBOARDING_CHECKLIST.md` (commercial-readiness branch — **not on this branch**) | §B-10a summarises Parts A–F with per-item status; the checklist remains the runbook |

**Branch note (corrected in Phase 12):** the 24% version said the P3
commercial and compliance files live on `work/27pct-p3-commercial` and are
not on this branch. On this branch (`work/24pct-final-deliverables` @
`0e3322a`) the commercial and compliance kits **are** present
(`docs/commercial/` has 9 files; `docs/compliance/` has 21 files —
corrected in Preflight §17 from the Phase 12 count of 20; the count is 21
on `aea7a3f` too, so Phase 12 miscounted rather than the branch changing). What is
still NOT on this branch is `docs/validation/` (the whole validation kit)
and six `docs/commercial/` files
(`BUYER_HYPOTHESES.md`, `PROSPECT_QUALIFICATION_CHECKLIST.md`,
`PRICING_DISCOVERY.md`, `ROI_TEMPLATE.md`, `PAID_PILOT_SCOPE.md`,
`ONBOARDING_CHECKLIST.md`, plus `VALUE_PROPOSITION.md`,
`COMPETITIVE_POSITIONING.md`, `DEMO_NARRATIVE.md`, `FEEDBACK_TEMPLATE.md`,
`PROCUREMENT_SECURITY_QUESTIONNAIRE.md`,
`VALIDATION_RECONCILIATION.md`). The load-bearing content of those files
is inlined in this plan so the founder does not need them to execute.

---

# PART I — CUSTOMER VALIDATION PLAN (§18)

## 2. Ideal customer profile (hypotheses — not facts)

Source: `docs/validation/IDEAL_CUSTOMER_PROFILE.md`. Every line about a
customer below is a HYPOTHESIS to be tested, not a fact about any real
company. Lines marked KNOWN are verified product facts that constrain
who can use the product at all.

### 2.0 What is KNOWN vs HYPOTHESIS (read before recruiting)

| # | Statement | Status | Source |
|---|---|---|---|
| K-1 | The product matches an invoice against a PO, a goods receipt, and a contract price; it explains the mismatch; a human approves; every step is audit-logged | **KNOWN** | Candidate code: four-leg match, SoD, hash-chained audit (Appendix A) |
| K-2 | The product does NOT post to an ERP, does NOT pay anyone, has NO real ERP integration (mock adapter only) | **KNOWN** | `apps/api/src/ap_invoice/integrations/erp.py` (mock) |
| K-3 | The product refuses non-PKR invoices for approval and refuses zero/negative totals; approved invoices are terminal (no correction path) | **KNOWN** | `services/exceptions.py` (`SUPPORTED_CURRENCY = "PKR"`; 409 INVOICE_TERMINAL, ADR-0008 Option A) |
| K-4 | The product reads text-layer PDFs reliably (V1 200/200, all F1 1.0); scan OCR is NOT proven (overbilling recall 0.583–0.75 pre-guard; see §B-4) | **KNOWN** | `docs/evaluation/FINAL.md`; `docs/ocr/OCR_EVAL_24PCT.md` |
| K-5 | There is no hosted backup, no DPA with any subprocessor, no MFA/SSO/JWT revocation, no certification, no uptime SLA | **KNOWN** | Program state; FAQ; code grep (Appendix A) |
| K-6 | No price exists; no pilot terms are agreed; 0 interviews exist | **KNOWN** | §0 |
| H-A | Companies of 20–200 people, buying against POs, feel this pain weekly and will pay for a pilot | **HYPOTHESIS** | Tested by interviews 1–15 |

**Consequence of K-1–K-5:** the customer must be someone whose pain is
exactly the matching-and-approval work, who can use the product WITHOUT
an ERP integration, WITHOUT scan OCR, and WITHOUT multi-currency — and
who will accept the §9 gates (backup, terms, price) before real data.
A prospect who needs any K-2/K-3/K-5 item today is the wrong customer
for this version, however friendly they are.

### 2.1 The company

| Trait | Hypothesis | Why it matters |
|---|---|---|
| Size | **20–200 employees, or a finance team of 2–10 people.** Below that, one person does everything and a tool is overhead. Above that, they usually already have an ERP module. | HYPOTHESIS. Test: ask headcount and finance-team size in warm-up (§5.2). Disproved if most prospects are under 20 or over 1,000 employees. |
| Buying pattern | Buys repeatedly from the same suppliers, **against purchase orders**. Without POs there is nothing to match against. | HYPOTHESIS (H-10 in kit numbering is the frequency claim; PO-based buying itself is must-have M1, §6.4). |
| Invoice volume | **50–500 supplier invoices per month** is the sweet spot. Below 50, the pain is small. Above 500, they need bulk automation we do not have. | HYPOTHESIS (H-9 in the 24% numbering; in kit numbering the volume claim is part of H-5). Qualification floor is lower: M3 requires ≥20/month (§6.4) — a prospect at 20–49/month can qualify but is outside the sweet spot; record that. |
| Invoice format | Invoices arrive by email or PDF for the most part. Paper-only companies need scanning first, which we do not sell. | HYPOTHESIS (H-13). Test: "Where do invoices arrive — email, a portal, paper, WhatsApp?" (§5.3). |
| Geography | **Pakistan first**, then similar markets. The product's money is in PKR and local interviews are reachable. A starting point, not a limit. | HYPOTHESIS. Test: outreach response rate and interview quality. Note: PKR-only approval (K-3) already restricts the first customer to PKR invoicing in practice, whatever their geography. |
| Industry | Any industry that buys goods against POs — manufacturing, distribution, retail, construction supply, hospitality procurement. The pain is in the process, not the industry. | HYPOTHESIS. Industry is a recruiting filter, not a product requirement. Priority order for testing is §2.2. |

### 2.2 Priority segments (test in this order)

1. **Manufacturers** — hypotheses H-1 (manual PO/delivery-note checking),
   H-2 (raw-material price drift), H-3 (month-end is the pain point).
2. **Wholesalers** — H-4 (duplicates are frequent), H-5 (volume, not
   complexity, is the problem).
3. **Distributors** — H-6 (goods-receipt gap), H-7 (audit trail matters
   most).

### 2.3 The people — AP team shape (hypothesis)

| Role | Team shape | Why they matter | What they evidence |
|---|---|---|---|
| **AP clerk / AP staff** (champion, user) | 1–2 clerks who do the daily checking; in a 2–10 person finance team they are the ones who live with exceptions | Lives with exceptions daily | Frequency, workaround pain, current process, volume, arrival channels |
| **Finance manager / Head of AP / Controller** (buyer or buyer-adjacent) | Owns the AP process; usually the clerk's manager; holds or influences the software budget | Feels the cost, owns the process | Severity in time/money, budget signal, trial criteria, approval limits |
| **CFO / budget owner** (buyer) | Holds the budget; may be the same person as the finance manager in a 20–50 person company — record that when it is so | Holds the budget | Buying authority, purchasing timeline, willingness to pay |
| **ERP / IT owner** (gatekeeper, not a buyer) | Whoever owns the accounting system — sometimes the finance manager, sometimes IT, sometimes an external accountant | Can block a pilot on security/integration grounds | ERP in use, export capability, security-review process |

Hypothesis H-8: the clerk is the champion, the finance manager or CFO is
the buyer. A pilot needs **both** roles reachable, not one. Hypothesis H-9
(kit numbering): at least two people touch an invoice before payment, and
the company cares that nobody approves their own work. **If a company has
no separate approver — one person does everything — the
segregation-of-duties feature has no value there. That is a disqualifier
(D-checklist M6, §6.4), not a detail.**

### 2.4 ERP in use (UNKNOWN — to be discovered, not assumed)

**KNOWN:** the product has no real ERP integration (K-2). **HYPOTHESIS
(H-12):** the first customers will accept a standalone tool (manual
export) for a pilot and will not require ERP posting before trying it.
That hypothesis is a constraint turned into a guess — it is exactly what
the interviews must test, because if it is wrong there is no first
pilot without an ERP integration, and that is a founder decision.

Listen for, and record verbatim in the tracker (§6 of the tracker), which
of these the prospect uses — do not prompt with the list unless they
cannot name it:

- SAP, Oracle, Microsoft Dynamics, Odoo, QuickBooks, Xero, Sage,
  Zoho Books, Tally, or a local/Pakistani accounting package — plus
  version/edition if they know it.
- "No ERP — spreadsheets / email / paper" is itself an answer: record it.
- Also record: who owns the ERP, whether POs/GRNs live in it, whether it
  can export POs, GRNs, and contract prices (CSV? API? manual?), and
  whether it already does any invoice matching (see §5.9).

**The first target ERP is chosen from interview evidence (gate C-6). No
vendor is assumed in this plan.**

### 2.5 The problem — four things that must ALL be true (hypothesis)

All four must be true for the company to be a good fit. If any one is
false, the company is probably not a customer yet, however friendly they
are:

1. **Mismatches happen weekly** (H-10). Duplicates, totals that do not
   match the PO, prices above the agreed contract price, or invoices for
   goods never received.
2. **Checking is manual.** Someone compares the invoice against the PO
   and the delivery note by hand, in email or a spreadsheet.
3. **Mistakes have cost money or time** (H-11). A duplicate payment, a
   late payment, a lost early-payment discount, or hours of chasing
   every month.
4. **Someone is accountable for it.** There is a person whose job gets
   harder when an invoice goes wrong — not just an annoyance, a
   responsibility.

### 2.6 Anti-profile — who is NOT a customer

- No PO-based buying (pure expense / ad-hoc purchasing).
- A handful of invoices a month (below the M3 floor of 20/month).
- Paper-only invoicing (H-13 fails; scanning is the main input).
- No separate approver and no interest in segregation of duties.
- Anyone recruited with a promise of a free product, a payment, or a
  discount (biases answers and creates a commitment that does not exist).
- A company whose finance is fully outsourced to an accountant who does
  the checking.
- A large enterprise with a procurement department and an existing AP
  automation suite — they will ask for integrations we do not have.
- Anyone who wants the tool to decide approvals by itself. Our rule is
  that a human approves; a buyer who wants auto-approval is buying a
  different product.
- An employee of a competing AP/invoicing product (D9, §6.4).

The full disqualifier list D1–D10 is in §6.4. **If a prospect's first
question is "does it connect to SAP / QuickBooks / Xero?", the honest
answer today is no — and they are not a fit yet (H-12).**

## 3. Target roles, prioritised (first 15 interviews)

**Plan (not done): 10 discovery interviews + 5 follow-up interviews.**
Recruit against `RECRUITMENT_CRITERIA.md` (R-1–R-7); do not recruit against
X-1–X-5.

| Wave | # | Who | Purpose |
|---|---|---|---|
| Discovery 1 | 1–2 | AP clerk, manufacturer | H-1, H-2, H-3; frequency + workaround pain |
| Discovery 1 | 3–4 | AP clerk, wholesaler | H-4, H-5; duplicate frequency |
| Discovery 1 | 5–6 | AP clerk, distributor | H-6, H-7; goods-receipt gap |
| Discovery 1 | 7–8 | Finance manager / Head of AP (any of the three segments) | Cost of the problem, budget signal |
| Discovery 1 | 9–10 | Finance manager + CFO (one each, best-scoring segments) | Buying authority, timeline, willingness to pay |
| Follow-up | 11–15 | The 5 most promising discovery interviewees (scorecard 16+, no disqualifier) | Confirm weak dimensions, trial criteria, pilot success measures, pricing discovery phases 1–4 |

**Mid-program review (new in Phase 12): after interview 5, stop and
re-read §2 and §8.** Mark each hypothesis confirmed / rejected / unclear
with the interview IDs as evidence. If a hypothesis is rejected, rewrite
the profile — do not keep recruiting against a rejected profile. If most
prospects fail the same disqualifier (e.g. they all need ERP integration),
that is a decision point for the founder, not a recruiting problem.

**Stop rule per segment:** two consecutive interviews in a segment that
produce no evidence of the problem (no exceptions, no cost, no urgency) is a
finding **against** the segment — stop recruiting there; do not keep looking
for a friendlier interviewee.

**Sourcing (founder only):** the founder's own network and conversations.
No bought lists, no scraped contacts, no mass outreach. No agent outreach,
ever.

### 3a. Interview calendar — founder-executable (new in Preflight §17)

**Status: EMPTY — no interview is scheduled.** Copy this table into the
tracker (§10) when the first date is set; the tracker is the record, this
table is the plan. A slot is filled only when a real person has agreed a
real time. Do not fill slots with names of people who have not agreed.

**Scheduling rules:**

- Discovery interviews are 20 minutes (§5.0); follow-ups are 30 minutes
  (§5.15). Book a 30-minute write-up block within 24 hours of each call —
  the notes template, scorecard, checklist, and tracker row all happen
  there, not "later".
- No more than 2 interviews per week: the founder also runs the business,
  and each interview costs ~1 hour including write-up. At that pace the
  10 discovery interviews take ~5 weeks and the 5 follow-ups ~3 weeks.
- Waves follow Part III: interviews 1–2 first (manufacturers, clerks),
  then 3–6, then the review after interview 5 (Part III Step 3) before
  booking 7–10. Do not pre-book interviews 7–10 before the review —
  the review may change the segment or role mix.
- Follow-ups (11–15) are booked only with the 5 most promising discovery
  interviewees (scorecard 16+, no disqualifier) — never pre-booked with
  someone who has not been interviewed.
- One follow-up nudge at most (§4.5); never a second. A "no" or a
  non-reply is recorded as such; the slot stays empty and the next
  prospect is approached.
- If a call runs over, the severity block (§5.6) must not be cut (§5.0).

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

## 4. Outreach messages — DRAFTS, NOT SENT

**Status: DRAFT — NOT SENT. No message below has been sent to anyone.**
Approved wording source: `docs/validation/OUTREACH_MESSAGES.md`. Use that
kit's wording for first contact; the drafts below are this program's
adaptations of it. The founder sends every message personally. Never quote a
price, never promise a feature, never send a deck or a demo link before the
call.

### 4.1 First contact — LinkedIn (DRAFT — NOT SENT)

> Hi [name] — I'm building a tool that helps finance teams catch supplier
> invoice exceptions (duplicates, price-above-PO, missing goods receipts)
> before they get paid. I'm not selling anything — I'm learning how teams
> handle this today. Would you have 20 minutes to tell me how your team
> deals with invoice exceptions? No preparation needed, and nothing you say
> will be quoted publicly. — Abdullah

### 4.2 First contact — email (DRAFT — NOT SENT)

> Subject: 20 minutes on how your team handles invoice exceptions?
>
> Hi [name],
>
> I'm Abdullah, founder of PayableFix. We're learning how finance teams
> handle supplier-invoice exceptions — duplicates, prices above the purchase
> order, goods received but not matched.
>
> This is a discovery conversation, not a sales call. I'd like 20 minutes
> to hear how your team works today: what goes wrong, what it costs, and
> what you do about it. No deck, no price, no demo — just listening.
>
> Would [day/time options] work? If there's someone on your team who lives
> with this daily, I'm glad to speak with them instead, or as well.
>
> Thank you,
> Abdullah

### 4.3 First contact — WhatsApp introduction (DRAFT — NOT SENT)

> Hi [name], Abdullah here — I'm researching how finance teams handle
> supplier invoice exceptions (duplicates, price mismatches, missing
> receipts). Not a sales message — I'd value 20 minutes of your experience
> if you're open to it. Happy to work around your schedule.

### 4.4 Follow-up — after a discovery interview, pilot invitation (DRAFT — NOT SENT)

> Hi [name] — thank you for the conversation on [date]. What you described
> about [their words, one line] is exactly the problem we're working on.
>
> When we're ready to run a first paid pilot — a bounded few weeks on your
> invoices, with success measures we agree in advance and a clean exit if
> it doesn't work — would you be open to hearing the scope? No commitment
> now; I'd send the proposal and you decide with your team.
>
> Thanks again, Abdullah

### 4.5 Follow-up nudge — one, only (DRAFT — NOT SENT)

> Hi [name] — just floating this back up in case it got buried. Still glad
> of 20 minutes if you're open to it, and equally fine if the timing isn't
> right — just let me know either way. Thanks, Abdullah

### 4.6 Referral ask — after a good interview, or when the contact is the wrong person (DRAFT — NOT SENT, new in Phase 12)

> Thank you again for the 20 minutes. One more ask: is there someone else
> you know — in manufacturing, wholesale, or distribution — whose team
> checks supplier invoices against purchase orders by hand? I'm speaking
> to a few teams to understand the problem properly, and an introduction
> would help more than anything. No sales pitch to them either — the same
> 20-minute conversation. — Abdullah

Use 4.6 when the interviewee is not the right person (wrong segment, no
POs) but was generous with their time, or at the close of a strong
interview. A referred interview counts exactly like any other — it still
needs the notes template and the scorecard within 24 hours.

### 4.7 Thank-you + demo invitation — after a discovery interview, only if they asked to see it (DRAFT — NOT SENT, new in Phase 12)

> Hi [name] — thank you for the conversation on [date]. You asked to see
> how the checking works, so I'd like to show you a 20-minute demo on
> made-up data — not your invoices. It shows the matching, the exception
> list, and who approves what. Would [day/time options] work? — Abdullah

Never send 4.7 unprompted. The demo comes after the discovery questions,
never before them — a demo first turns the call into a sales pitch.

**Rules for every message:** one follow-up nudge at most; never a second.
Never contact a prospect the agent recruited. Never count a reply as
evidence of demand — only a completed, noted interview counts. Never
quote a price (none exists), never promise a feature, never send a deck
or a demo link before the call.

## 5. Interview questions

**Runbook:** `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md` — 20-minute
structure: opening + consent 2 min, warm-up 3 min, role questions 8 min,
problem severity 3 min, current process + volume 2 min, buying process 2 min
(only if the problem is real), close. Full role question sets:
`docs/validation/CUSTOMER_INTERVIEW_GUIDE.md`. The sets below are the
working sets for this program.

**Interviewer rules (load-bearing):** ask open questions; do not pitch; do
not correct the interviewee's process; do not quote a price; do not promise
a feature; write down their words, not your paraphrase; if they describe a
problem the product does not solve, write that down too.

### 5.0 The 20-minute discovery script (new in Phase 12 — minute by minute)

| Clock | Block | Do this | Questions |
|---|---|---|---|
| 0:00–0:02 | Opening + consent | Read §5.1. Confirm notes/recording permission. One sentence of purpose; no deck, no price, no demo. | §5.1 |
| 0:02–0:05 | Warm-up | Role, team size, headcount; the last invoice that caused trouble. | §5.2 (Q1–Q3) |
| 0:05–0:13 | Role questions | Their role's set only — clerk §5.3, manager §5.4, or CFO §5.5. Pick the 4–5 most relevant; do not rush through all 7. | §5.3 / §5.4 / §5.5 |
| 0:13–0:16 | Problem severity | Frequency, cost, worst case, current fix — and whether the fix works. Score these answers later in §6. | §5.6 (Q1–Q4) |
| 0:16–0:18 | Current process + volume | One-invoice journey; tools; monthly volume + exception volume. | §5.7 + §5.8 |
| 0:18–0:20 | Buying process — ONLY if the problem is real | Who decides, approval path, budget, what would stop this. If the problem is not real, skip this block and close. | §5.11 (Q1–Q4) |
| 0:20 | Close | Summarise in their words; ask the next-step question (§4.6 referral ask if fitting). Thank them. Do not pitch the pilot unless they ask. | DISCOVERY_INTERVIEW_GUIDE §Closing |

**If the call runs over:** the severity block (§5.6) is the one that must
not be cut — it is what the scorecard scores. Cut role questions first.
**If they ask about price:** "We haven't set a price yet — the pilot
price comes from what we learn in conversations like this. What do you
pay today for the manual work?" (§5.13). **If they ask about ERP
integration:** "Which ERP — and what would a first integration need to
do?" Then ask §5.9. **Within 24 hours:** notes template, scorecard,
tracker row (§10).

### 5.1 Opening + consent (read or paraphrase — do not skip)

> "Thank you for the time. This is a discovery conversation, not a sales
> call — I want to understand how you handle supplier invoices today. May I
> take notes? [If recording: may I record, and is it all right if I use
> anonymised notes to improve the product?] You can stop or skip any
> question. Nothing you say will be quoted publicly or attributed to you or
> your company without your explicit permission."

### 5.2 Warm-up (all roles, 3 minutes)

1. "What is your role, and what does a typical month look like for you?"
2. "How big is the team that touches supplier invoices?" (Record headcount
   and finance-team size — tests the §2.1 size hypothesis.)
3. "Walk me through the last supplier invoice that caused trouble — what
   happened?"

### 5.3 AP clerk question set

1. "How does an invoice reach you, and what do you check first?"
2. "How do you check an invoice against the purchase order? Against the
   goods-received note? Against the contract price?"
3. "What goes wrong most often — duplicates, price above PO/contract,
   quantity mismatch, PO not found, tax/total wrong, currency?"
4. "Tell me about the last duplicate invoice you caught — or one that got
   through. What happened next?"
5. "When something doesn't match, what do you do — who do you chase, and how
   long does it take?"
6. "Who approves an exception, and what do they need to see before they
   decide?"
7. "What happens at month-end — does the work pile up? What gets delayed?"

### 5.4 Finance manager / Controller question set

1. "How do you know the invoice numbers you pay are right?"
2. "What does an exception cost you — in staff time, in late payments, in
   money paid wrongly?"
3. "Have you ever paid a duplicate or an overpriced invoice? What did it
   cost, and what changed afterwards?"
4. "Who can approve what — are there approval limits? Can someone approve
   their own work?"
5. "When auditors ask about invoice approvals, what do you show them?"
6. "What would need to be true for you to try a tool on real invoices for a
   few weeks?"

### 5.5 CFO / budget-owner question set

1. "How much of your finance team's time goes into checking invoices?"
2. "What is the cost of getting an invoice wrong — and has it happened?"
3. "Is there a budget this kind of tool would come from, or would it need a
   new one?"
4. "When something like this gets bought, who is involved — and who has the
   final say?"
5. "What would stop this — security review, IT, a competing priority, an
   existing tool?"

### 5.6 Problem-severity questions (score in §6)

1. "How often does this happen — weekly, monthly, a few times a year?"
2. "What does it cost in hours per month? Can you name a money cost?"
3. "What is the worst case you have seen?"
4. "What do you do today to stop it happening — and is that working?"

**What counts as evidence here:** a number from them ("about five invoices
a month arrive twice", "my clerk spends a day a week chasing missing
POs"). "It happens quite a lot" / "it's expensive" does NOT count — ask
once for a number, and if they cannot give one, record "could not say".
A named incident with a named cost is the strongest single piece of
evidence in the whole program.

### 5.7 Current-process mapping + AP workflow questions (expanded in Phase 12)

**Structured instrument (on this branch):**
`docs/commercial/CURRENT_WORKFLOW_QUESTIONNAIRE.md` — Parts A–E (intake,
matching today, exceptions, approval and payment today, systems and data)
plus an opportunity-cost assessment (filled in after the interview, from
Parts A–D) and a red-flags list. Use the questionnaire when the interviewee
will walk through the workflow in order; use the question set below when
the conversation is freer. Either way, record the same fields in the
tracker (§10 / tracker §2a): arrival channels, exception types and
frequency, who decides, what tools, what the ERP does and does not do.

1. "Map the journey of one invoice for me: arrival → check → exception →
   decision → payment. Who touches it at each step?"
2. "Where does it wait? What is the slowest step?"
3. "What tools do you use today — spreadsheets, email, your ERP, paper?"
4. "What does a 'good month' look like, and what does a bad one look like?"
5. "When an exception is raised, who is told, and how — email, chat, a
   phone call, a shared sheet?" (Tests whether an exception queue would
   fit their workflow or fight it.)
6. "How long does an exception usually sit before someone decides it —
   hours, days, until month-end?" (This is the baseline for pilot
   measure M-1; without it the pilot cannot show a time saving.)
7. "What happens to an invoice nobody can match — is it paid anyway, held,
   or sent back to the supplier?" (Tests fail-closed behaviour in their
   process; a "paid anyway" answer is important evidence.)
8. "At month-end, what is the close process — who chases what, and how
   many days does the close slip when invoices are unresolved?"
   (Tests H-3; record days delayed, not just "it slips".)

### 5.8 AP invoice volume + exception volume questions

1. "How many supplier invoices do you process in a typical month?"
2. "How many of those need investigation — an exception of some kind?"
3. "Of those, how many are duplicates? Price above PO/contract? Quantity
   mismatch? PO not found?"
4. "How does the volume change at month-end or in peak season?"
5. "How many people work on exceptions, and how many hours a week?"

### 5.9 Existing ERP + software questions

1. "Which ERP or accounting system do you use, and what does it do for
   invoices today?"
2. "Does it match invoices to POs and goods receipts? What still falls
   through to manual work?"
3. "Do you use an OCR or invoice-scanning tool? What does it get wrong?"
4. "What would a first integration need to do — and what would you never let
   a tool do automatically?"
5. "Who owns the ERP — and who would need to approve a new connection?"

### 5.9b ERP discovery questions (new in Phase 12 — ask the manager/CFO, not the clerk)

1. "Which ERP or accounting system, and which version or edition — and
   roughly how long have you used it?" (Record vendor + version verbatim
   for the tracker §6 tally.)
2. "Do your POs, goods receipts, and contract prices live in the ERP, in
   spreadsheets, or on paper? Which of the three is the messiest?"
3. "Can the ERP export POs, goods receipts, and contract prices — as a
   file, a report, or an API? Who would do that export?"
4. "Does the ERP do any invoice matching today — two-way, three-way, or
   none? What still falls through to manual work?"
5. "After an invoice is approved here, how does it get into the ERP
   today — typed in, imported, or posted automatically?"
6. "If a new tool checked invoices but did NOT post to the ERP — someone
   typed the approved result in by hand — would that be acceptable for
   a few weeks, or a blocker?" (This is the H-12 test. Record the
   answer verbatim; a "blocker" answer is evidence against H-12, not a
   failed interview.)
7. "What would a first integration need to do — read-only import of POs
   and receipts, or posting as well — and what would you never let a
   tool do automatically?"
8. "Who owns the ERP, and who would need to approve a new connection —
   IT, the vendor, finance, or all three? How long does that approval
   usually take?"

### 5.10 Security concerns (ask; do not answer with promises)

1. "What would your security review need to see before we touched real
   invoices?"
2. "Is there data we must never receive — and where must your data stay?"
3. "Who would need to approve data sharing, and what does that process look
   like?"
4. "Has a vendor's security ever blocked a purchase for you? What happened?"

Record the exact requirement. Do not promise it on the call. Honest answers
are in `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md` and §5.13 below.

### 5.11 Buying authority, purchasing timeline, trial criteria (expanded in Phase 12)

1. "When something like this gets bought, who is involved — and who has the
   final say?"
2. "What does the approval path look like — a form, a committee, a budget
   owner signing off?"
3. "Is there a budget this would come from, or would it need a new one?"
4. "What would the purchasing timeline be — this quarter, next, someday?"
5. "What would need to be true for you to try this on real invoices for a
   few weeks?" (Trial acceptance — note the answer; do not negotiate terms.)
6. "What would you need to see in a trial to say 'this works'?"
7. "What would stop this — security review, IT, a competing priority, an
   existing tool?"
8. "What is the largest software spend you can approve without going
   higher?" (Ask only of the budget owner, and only after the problem
   cost is established. Do not ask this of a clerk.)
9. "If the pilot worked, who approves the ongoing cost — the same person,
   or someone higher?"

### 5.12 Willingness-to-pay questions (only after phases 1–4 of pricing discovery)

Pricing discovery process: §5.14 — cost of the problem first, what they pay
today, budget, value anchors, pilot fee only after phases 1–4. **Never ask
"what would you pay?" before the cost of the problem is established.**

1. "What do you pay today for the manual work — in staff time, in tools?"
2. "Would a flat monthly fee or a per-invoice fee fit how you budget?"
3. "If we ran a bounded pilot — fixed weeks, fixed users, success measures
   agreed in advance — what would that be worth to you?" (Record the number
   exactly; it is a statement, not a commitment.)
4. "What would make a pilot fee feel fair — and what would make it feel
   unfair?"
5. "If the pilot works, what happens next on your side — who approves the
   ongoing cost?"

**A stated number is not willingness to pay.** Willingness to pay is
evidenced only by a signed pilot agreement and a paid pilot fee.

### 5.13 Security objections + honest answers (new in Phase 12)

Ground: `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md` (short answers),
`docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md` (full answers), and
the verified product facts in Appendix A. **Rule: if the prospect asks
something not covered here, say "I don't have a verified answer to that
yet — I will check and come back to you," and record the question. An
unanswered question is better than an invented assurance. Never improvise
a stronger answer.**

| # | Objection / question | Honest answer (say this) | Status |
|---|---|---|---|
| O-1 | "Is our data safe with you?" | "Your data is isolated per tenant — row-level security on every table, enforced through a restricted database role. Sign-in is through Supabase Auth. Every decision is recorded in a hash-chained audit trail, and files live in a private bucket. What I will not claim: we have no backup of hosted data yet, no penetration test, and no certifications — those are gates we close in the pilot agreement before your real data arrives, not things we pretend are done." | KNOWN (RLS + app role + audit verified; backup/certs absent — Appendix A) |
| O-2 | "Do you use AI on our invoices — and does it decide anything?" | "An AI explains exceptions in plain language. It never decides approval, amounts, or permissions, and it has no write access. The matching rules are deterministic code — PO, goods-received note, contract price, tax/total — and a human approves before anything posts. In the hosted demo the AI provider is set to none; no invoice data is sent to any language-model provider." | KNOWN (`LLM_PROVIDER=none` default; explainer has no write tools) |
| O-3 | "Will it post to our ERP automatically?" | "No. Nothing posts without a human approval, and today the ERP adapter is a mock — it records a posting and never calls an external system. A real ERP connection is agreed with you, for your ERP, as part of the pilot — we do not assume a vendor." | KNOWN (mock ERP only) |
| O-4 | "What happens if something goes wrong?" | "Decisions are fail-closed: an approver cannot approve above their limit, cannot decide their own upload, cannot approve a non-PKR invoice, and zero/negative totals are refused. If the audit trail ever fails to verify, we pause the system. Our incident process is documented, and the notification terms for your data are set in the pilot agreement — we will not agree them after your data arrives." | KNOWN (fail-closed guards in `services/exceptions.py`) |
| O-5 | "Where is our data, and who else touches it?" | "Web on Netlify, API on Render (Oregon), database/Auth/storage on Supabase (ap-southeast-1). No DPA is in place with those providers yet — obtaining them is part of the pilot agreement. No other third party touches your data: no analytics, no LLM provider, no payment provider." | KNOWN (hosting per FAQ; DPA absent — gate C-4) |
| O-6 | "Is there a backup?" | "Not yet — that is honest, and it is why we will not take real data until a backup is authorised, executed, and a restore is drilled and verified on a scratch target. Our provisional targets are RPO 24h / RTO 48h; they are planning targets, not guarantees." | KNOWN (no hosted backup — gate G-3) |
| O-7 | "Do you have SOC 2 / ISO 27001?" | "No. No certifications, no audits, no pen test. If your procurement requires one, tell us early — it is a founder decision about scope, timing, and cost, and we will not pretend otherwise to win the pilot." | KNOWN (none exist) |
| O-8 | "Do you have MFA / SSO?" | "No — not today. Sign-in is password-based through Supabase Auth, tokens expire after 1 hour, and there is no MFA, no SSO, and no token revocation list. If your security review requires MFA or SSO, that is a gap we would need to close or you would need to accept explicitly before real data." | KNOWN (no MFA/SSO/revocation in code; JWT 1h expiry — Appendix A) |
| O-9 | "Can we try it first?" | "Yes — a paid pilot on synthetic data first, then your real invoices only once the gates are met: backup, session-expiry verification, currency policy, pilot terms, price. The pilot is paid by design; a free trial is a founder decision, not something I can offer on this call." | DRAFT (gates §9; pilot terms Part II) |
| O-10 | "What if we approve something wrong?" | "An approved invoice is locked — it cannot be corrected in the product afterwards. That is deliberate: approval is terminal. If a figure is genuinely wrong after approval, there is no correction workflow yet; that would be a product decision, not a pilot workaround. I am telling you this now so it is in the agreement, not discovered later." | KNOWN (Option A, 409 INVOICE_TERMINAL) |
| O-11 | "Can it read our scanned invoices?" | "Honestly, not reliably. It reads PDFs with a text layer very well. Scanned paper invoices are read by OCR, and our own measurements show OCR misses a quarter to two-fifths of overbilling cases on scans — so for a pilot we use text-layer PDFs, and scanned invoices are entered by hand. If most of your invoices are scans, tell me — that changes whether the pilot fits." | KNOWN (eval numbers §B-4; H-13) |

### 5.14 Pricing research — questions, not prices (new in Phase 12)

Source: `docs/commercial/PRICING_DISCOVERY.md` (phases 1–5, questions
1–21), inlined here because that file is not on this branch. **No price is
set. No price may be quoted to a prospect until the founder sets one from
the answers these questions produce. The governing rule: never name a price
before the prospect has named the cost of their problem.**

**Phase 1 — The cost of the problem (ask first, always).** Asked before
any mention of money for PayableFix.

1. "In the last year, how much money do you think invoice errors,
   duplicate payments, or late-payment problems have cost the company?"
   (An honest "I don't know" is a useful answer — record it. Do not
   suggest a figure.)
2. "How much staff time goes into invoice checking and exception handling,
   in hours per month, across the team?"
3. "What does a late supplier payment cost you — fees, lost discounts,
   damaged terms?"
4. "Tell me about the most expensive invoice mistake in the last year.
   What was it, and what did it cost?"
5. "How many invoices each month need someone to investigate a mismatch or
   a missing document?"

**Phase 2 — What they pay today.**

6. "What do you pay for today that touches invoicing — accounting
   software, an ERP module, scanning, an approval tool? Roughly what
   does it cost per month?"
7. "Have you ever paid for a tool specifically to check invoices? What
   happened to it — still in use, or cancelled? Why?"
8. "If you stopped paying for your current invoicing tools tomorrow, what
   would break first?"
9. "What does an hour of your clerk's time cost the company, roughly,
   including overheads — or what is their monthly salary?"

**Phase 3 — Budget and buying process.**

10. "If a tool solved this, who would decide to buy it — you, the finance
    manager, or someone else? Who else would have to agree?"
11. "What is the process for approving a new software spend — a purchase
    order, a budget line, a board sign-off?"
12. "Is there a budget this could come from today, or would it need a new
    budget decision?"
13. "What is the largest software spend you can approve without going
    higher?" (Budget owner only, and only after the problem cost is
    established. Never ask a clerk.)
14. "What would the tool have to prove before you would pay for a trial?
    A number, a time saving, a specific problem solved?"

**Phase 4 — Value anchors (their words, not ours).**

15. "If this worked as shown in the demo, what would it have to save or
    remove for you to consider it worth paying for?"
16. "Would you rather pay for the number of invoices checked, the number
    of users, or a flat amount per month — and why?" (Shape, not amount.
    Do not attach numbers to the shapes.)
17. "What would make you stop paying — what would have to break or fail
    for you to cancel?"
18. "Is there a cheaper way you have already considered for solving this
    — a spreadsheet, a different tool, hiring someone? What stopped you?"

**Phase 5 — The pilot fee (only after Phases 1–4, and only when the
prospect has named a problem cost, a buyer exists, and they have asked
about a pilot).**

19. "What would a pilot have to prove for the fee to feel fair
    to you?" (Do not anchor a duration in the question — the pilot
    duration is agreed with the prospect from §B-1a; the Phase 12
    wording asked about "a four-week pilot" while this plan recommends
    6–8 weeks. Corrected in Preflight §17, D-§17-3.)
20. "If the pilot proved what you asked for, what would you expect the
    ongoing cost to look like — the same as the pilot, more, less?"
    (Shape, not amount.)
21. "Who else needs to agree the pilot fee, and what do they need to see
    first?"

**What not to do:** do not name any price, range, or "typical" figure;
do not quote a competitor's price or say "we are cheaper than X" (no cost
comparison has been done); do not offer a discount, a free period, or a
free trial to close a conversation (the pilot is paid by design; a free
trial is a founder decision); do not use the PKR 500,000 approver limit as
a price signal — it is a financial control (the maximum one approver may
approve), not a price, and quoting it as one would be misleading; do not
present the ROI template's illustrative example as a real case; do not ask
"would you pay PKR X?" with X invented by us.

**How the price gets set (founder decision, after enough interviews):**
from (1) the problem costs prospects actually named (Phase 1); (2) what
prospects already pay for adjacent tools (Phase 2); (3) the approval
threshold in their buying process (Phase 3); (4) what the pilot must prove
for the fee to feel fair (Phase 5); (5) the product's own cost of serving
a pilot (hosting is free-tier today; support time is the founder's time).
The price is recorded in exactly one place once set — the founder decides
where; the discovery doc suggests the pilot-criteria doc.

### 5.15 Validation (follow-up) interview script — 30 minutes (new in Phase 12)

For interviews 11–15, with the 5 most promising discovery interviewees
(scorecard 16+, no disqualifier). Purpose: confirm the weak dimensions,
agree trial criteria and pilot success measures, and run pricing discovery
phases 1–4. Do NOT re-run the discovery script — they have already answered
it.

| Clock | Block | Do this |
|---|---|---|
| 0:00–0:03 | Reconnect | Thank them; recap their words from interview 1 ("Last time you said … — have I got that right?"); correct the recap if they correct you. |
| 0:03–0:10 | Weak dimensions | Revisit the 2–3 lowest-scored dimensions from their scorecard (usually budget, authority, or security). Ask the specific questions that would move each score — e.g. security: §5.10; authority: §5.11 Q8–Q9; budget: §5.14 Phase 3. |
| 0:10–0:18 | Trial criteria + success measures | "What would you need to see in a trial to say 'this works'?" Then walk the B-9 measures (M-1–M-6) one by one: "Would you accept this measure? What threshold would you set?" Record THEIR thresholds, not ours. |
| 0:18–0:25 | Pricing discovery phases 1–4 | §5.14 Q1–Q18, in order. Skip any phase already answered in interview 1. Do NOT reach Phase 5 (pilot fee) unless they ask about a pilot. |
| 0:25–0:28 | Demo (only if they asked) | 20-minute demo does not fit — show ONE exception end-to-end (§B-6, 0:05–0:16 beats only), on synthetic data. Confirm the demo is awake first (`/health` fetch — it sleeps after ~15 min idle). |
| 0:28–0:30 | Close | "If we sent a pilot proposal with the measures we just agreed, who else would need to see it?" Agree the next step in their words, with owner + date. |

**After the follow-up:** re-score the prospect (the scorecard can move up
or down), update the tracker row, and update the hypothesis table (§8)
for any hypothesis this interview tested. A follow-up that lowers a score
is evidence, not a failure.

## 6. Qualification criteria + problem-severity scores

**Authority:** `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md`
(must-haves / nice-to-haves / disqualifiers — inlined at §6.4 because that
file is not on this branch) and
`docs/commercial/QUALIFICATION_SCORECARD.md` (scoring 0–3 per dimension,
total out of 30). Run the checklist first — a prospect who fails a
disqualifier is out regardless of score.

### 6.1 Scorecard dimensions (0–3 each, total /30)

| # | Dimension | 0 | 3 |
|---|---|---|---|
| 1 | Problem frequency | Rare / cannot recall one | Weekly or more; month-end dominated by exceptions |
| 2 | Problem severity (cost/time) | No nameable cost | Days per month, duplicate-payment risk, or a large named cost |
| 3 | Current workaround pain | Happy with the current process | Workarounds failing (missed duplicates, late payments, audit findings) |
| 4 | Volume fit | Handful of invoices/month | Hundreds+/month with a meaningful exception rate |
| 5 | PO/GRN/contract data exists | No POs, no GRNs | POs + GRNs + contract prices maintained |
| 6 | Buying authority reachable | No buyer identified | Finance manager / CFO reachable and engaged |
| 7 | Budget signal | No budget, will not discuss money | Named budget / named amount paid today for the manual work |
| 8 | Security / integration fit | Security review would block us outright | Requirements named and already satisfiable |
| 9 | Urgency | No urgency; "nice to have" | An event forces action (audit, growth, a duplicate payment that hurt) |
| 10 | Pilot willingness | Will not discuss a pilot | Willing to discuss a paid pilot **and** names the success measures they would accept |

Full 0–1–2–3 anchors per dimension: `QUALIFICATION_SCORECARD.md`.

### 6.2 Problem-severity score (sub-score, /9)

Dimensions 1 + 2 + 3. **7–9:** severe, felt problem — segment hypothesis
supported. **4–6:** real but moderate — second conversation, not a pilot.
**0–3:** no felt problem — prospect (and possibly segment) disqualified for
now; record as evidence against the hypothesis.

### 6.3 Interpreting the total (/30)

| Total | Meaning | Next step |
|---|---|---|
| 24–30 | Strong prospect | Founder follow-up; pilot preparation (Part II) |
| 16–23 | Promising | Second conversation; confirm the weak dimensions |
| 8–15 | Weak | Keep in the tracker; do not prioritise |
| 0–7 | Not a prospect | Record and move on — a low score is evidence, not a failure |

**Scoring rules:** score within 24 hours of the interview, using the
interviewee's own words. No evidence for a dimension = 0 and "no evidence".
Never score on a guess or on politeness. A 30/30 built on "sounds
interesting" has been scored wrong — re-score with evidence only. **The
score never overrides a disqualifier** — a prospect who fails any
disqualifier in §6.4 is out even at 30/30.

### 6.4 Qualification checklist — must-haves, nice-to-haves, disqualifiers (inlined in Phase 12)

Source: `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md`. Complete
after the interview, not during it. Every tick needs evidence — a quote, a
number, or a named fact from the prospect. "Seems likely" is not evidence.

**Must-haves — all required:**

| # | Check | Evidence (their words / number) | Met? |
|---|---|---|---|
| M1 | Buys from suppliers against purchase orders (PO-based buying, not ad-hoc card spending) | | [ ] |
| M2 | Handles, supervises, or pays supplier invoices as part of their job | | [ ] |
| M3 | Receives at least 20 supplier invoices a month | Number given: ______ | [ ] |
| M4 | At least one exception type (duplicate, total mismatch, price above PO, missing PO, goods not received) happens monthly or more often | Frequency named: ______ | [ ] |
| M5 | Can name a real invoice incident — what happened, and what it cost in money or hours | Incident: ______ Cost: ______ | [ ] |
| M6 | At least two people touch an invoice before payment (a checker and an approver) | Roles named: ______ | [ ] |
| M7 | Invoices arrive by email or PDF for the most part (paper-only scanning is not the main input) | Arrival channel: ______ | [ ] |
| M8 | A named person with budget authority exists, or a meeting with them can be booked | Budget owner: ______ | [ ] |

If any must-have is not met, the prospect is not qualified for a pilot.
Thank them, record the outcome, and stop. A friendly conversation is not
a qualification.

**Reconciliation (Phase 12):** M3's floor is ≥20 invoices/month, while the
ICP sweet spot is 50–500 (§2.1). Both stand: 20 is the floor below which
there is not enough volume to show a result; 50–500 is where the pain is
hypothesised to justify a tool. A prospect at 20–49/month who meets every
other must-have qualifies — record them as "qualified, below sweet spot"
and watch whether their severity score supports or weakens the 50–500
band. A prospect above 500/month also qualifies on M3 — record them as
"qualified, above sweet spot" and note the bulk-automation risk (§2.1).

**Nice-to-haves — strengthen the case, not required:**

| # | Check | Evidence | Met? |
|---|---|---|---|
| N1 | Has had an invoice dispute, duplicate payment, or late payment in the last 3 months | | [ ] |
| N2 | More than one person touches an invoice before it is paid, with a stated approval limit | Limit: ______ | [ ] |
| N3 | Has an auditor, or a supplier, who has asked for proof of an approval | | [ ] |
| N4 | Month-end is delayed by unresolved invoices | Days delayed: ______ | [ ] |
| N5 | Wants the problem fixed this quarter (urgency with a date or event) | Date/event: ______ | [ ] |
| N6 | Can name what they pay today for invoicing tools, and roughly what it costs | Current spend: ______ | [ ] |

**Disqualifiers — any one ends the qualification:**

| # | Disqualifier | Present? |
|---|---|---|
| D1 | Requires automatic posting into their ERP before trying anything | [ ] |
| D2 | Requires automatic payment execution | [ ] |
| D3 | Wants the tool to approve invoices by itself (auto-approval) | [ ] |
| D4 | Needs multi-currency or multi-entity consolidation now | [ ] |
| D5 | Wants a tool that replaces their accounting package | [ ] |
| D6 | Buys ad-hoc on cards with no purchase orders | [ ] |
| D7 | Finance is fully outsourced to an accountant who does the checking | [ ] |
| D8 | Invoices arrive on paper only and scanning is the main input | [ ] |
| D9 | Employee of a competing AP or invoicing product | [ ] |
| D10 | Friend or family of the team, for the first five interviews | [ ] |

If a disqualifier is present, record which one and why, and do not open a
pilot discussion. If most prospects fail on the same disqualifier (for
example, they all need ERP integration), that is a decision point for the
founder — not a reason to keep recruiting the same profile.

**Outcome:**

- **Qualified for a pilot discussion:** all must-haves met, no
  disqualifier, and at least 6 of the 8 pilot questions in §6.5 score
  "evidence" (including buyer and willingness).
- **Demo only:** must-haves met, but the buyer or willingness evidence is
  missing. Offer a demo (§B-6), not a pilot discussion.
- **Not qualified:** any must-have missing or any disqualifier present.
  Record the reason and move on.

### 6.5 The eight questions a paid pilot must answer (inlined in Phase 12)

Source: `docs/validation/PAID_PILOT_CRITERIA.md`. For each question: what
evidence counts, and what does not. A polite "sounds interesting" does not
count. A demo request does not count. What counts is a named person, a
named problem with a named cost, a budget owner who has agreed to discuss
terms, and a concrete next step with a date.

| # | Question | Counts as evidence | Does NOT count | Minimum bar (proposed) |
|---|---|---|---|---|
| 1 | Problem frequency | The prospect names how often the problem happens — "about five invoices a month arrive twice", "every month-end we find two or three mismatches". A number, from them. | "It happens quite a lot", "all the time", "sometimes". | At least one exception type occurs monthly or more often. Below that, a pilot cannot show a result worth paying for. |
| 2 | Financial cost and time spent | A money amount ("we paid an invoice twice last year, PKR 180,000") or hours ("my clerk spends a day a week chasing missing POs"). Their number, not ours. | "It wastes a lot of time", "it's expensive", or any figure we suggested to them. | The cost of the problem, as they state it, is large enough that a pilot fee would be a small fraction of it. If they cannot name a cost, the pilot has nothing to be measured against. |
| 3 | Current alternative solutions | What they use today and what it costs — their accounting package, an ERP module, a scanning tool, manual checking — with a rough price. | "We just use Excel" with no sense of what that costs them in time. | The pilot must be better than the alternative they already have — record what that alternative is and what it costs. |
| 4 | Urgency | A date or an event forcing action (audit, growth, a duplicate payment that hurt). | "Someday", "nice to have". | An event or a date exists — see scorecard dimension 9. |
| 5 | Buyer and purchasing authority | A named buyer (finance manager / CFO) and a named approval path for a new software spend. | "Someone in finance decides" with no name and no path. | Buyer named and reachable; approval path described (§5.11). |
| 6 | Budget availability | A named budget line this could come from, or a named amount paid today for the manual work / adjacent tools. | "There might be budget". | Budget signal recorded (§5.14 Phase 3). |
| 7 | Security and integration requirements | Requirements named in their words (§5.10), checked against §5.13 — satisfiable, or explicitly accepted as gaps. | "Security will sort it out" with no requirement named. | Requirements named; no outright block (scorecard dimension 8 ≥ 1). |
| 8 | Willingness to discuss a paid pilot | They agree to discuss a paid pilot AND name the success measures they would accept (scorecard dimension 10 = 3). | "Sounds interesting", a demo request, a polite yes to "keep in touch". | Discussed AND measures named. Willingness to pay itself is evidenced only by a signed pilot agreement and a paid pilot fee. |

### 6.6 Worked scoring example — SYNTHETIC, invented to show the arithmetic (new in Phase 12)

Suppose a hypothetical manufacturer AP clerk said (all invented): 300
invoices/month, ~45 need investigation; duplicates arrive "two or three
times a month" and one duplicate payment of PKR 100,000 got through last
year; checking is by hand against POs in spreadsheets; month-end slips
2 days; POs exist, GRNs are patchy, contract prices are in the purchasing
manager's head; the finance manager is reachable but the CFO has not been
met; no budget discussed; security review not discussed; they would "talk
again" but have not discussed a pilot.

| Dim | Score | Why (their words, invented) |
|---|---|---|
| 1 Frequency | 2 | Monthly duplicates named ("two or three times a month") — monthly, not weekly |
| 2 Severity | 2 | Hours per month + one named money cost (PKR 100,000 duplicate) — not "days per month" |
| 3 Workaround pain | 2 | Manual checking resented, month-end slips — workarounds not yet failing outright |
| 4 Volume fit | 2 | Hundreds/month (300) with a meaningful exception rate |
| 5 PO/GRN/contract data | 1 | POs exist but incomplete; GRNs patchy; contract prices not maintained |
| 6 Buying authority | 2 | Finance manager reachable; CFO not yet met |
| 7 Budget signal | 0 | No budget, money not discussed — "no evidence" |
| 8 Security/integration | 1 | Unknown — review not yet discussed |
| 9 Urgency | 1 | "Someday" — no event or date forcing action |
| 10 Pilot willingness | 1 | Willing to talk again; pilot not discussed |
| **Total** | **14/30** | **Weak** — keep in the tracker; do not prioritise. Severity sub-score 2+2+2 = **6/9** (real but moderate — second conversation, not a pilot). |

What would move this prospect: the follow-up interview (§5.15) targeting
dimensions 5, 7, 8, 9, 10 — contract-price data, a budget signal, the
security requirements, an urgency event, and pilot measures. **None of
the numbers above are real. Do not quote them to a prospect.**

## 7. What counts as validation (decision framework)

Source: `docs/validation/VALIDATION_SCORECARD.md` (decision framework) and
`docs/validation/PAID_PILOT_CRITERIA.md` (eight questions a paid pilot must
answer — §6.5 above).

| Outcome | Condition |
|---|---|
| **Continue — build the paid pilot** | At least one prospect at 24–30 with no disqualifier, named buyer, named budget signal, and the §9 gates met |
| **Narrow the customer segment** | One segment scores 7–9 severity repeatedly while others score 0–3 |
| **Improve a specific workflow** | Interviews agree on a missing workflow (e.g. a specific exception type) — record it; do not build it into the pilot scope silently |
| **Reconsider the value proposition** | Interviews show the problem is real but our framing is wrong (e.g. they care about audit, not speed) |
| **Stop / do not pilot** | Two consecutive interviews per segment with no felt problem, or no prospect above 16/30 after 10 discovery interviews |

**The framework does not decide:** the price, the first ERP, the currency
policy, or the credit-note workflow. Those are founder decisions (§9).
**Decision points in the founder action plan (Part III):** after interview
5 (re-read hypotheses), after interview 10 (continue / narrow / stop), and
after interview 15 (pilot go / no-go per prospect).

## 8. Hypotheses under test (CORRECTED in Phase 12 — kit numbering H-1–H-13)

From `docs/commercial/BUYER_HYPOTHESES.md` (H-1–H-13 as numbered there).
Status of every hypothesis today: **untested — 0 interviews**.

**Correction note:** the 24% version of this table used different meanings
for H-9, H-10, and H-11 (50–500 band / PO-based buying / nameable cost)
and omitted H-12 and H-13. The kit is the authority: H-9 is the separate
approver, H-10 is monthly frequency, H-11 is nameable cost, H-12 is
ERP-standalone acceptance, H-13 is scans-minority. The 50–500 band and
PO-based buying remain in the plan as ICP statements (§2.1) and
must-have M1 (§6.4), not as H-9/H-10. Any scores recorded against the
24% numbering must be re-mapped before use — none exist yet (0
interviews), so no re-mapping is needed.

| # | Hypothesis | Confirms it | Refutes it | Tested by interviews |
|---|---|---|---|---|
| H-1 | Manufacturers check invoices against POs and delivery notes by hand | A clerk walks through their last invoice and describes comparing it to a PO and a delivery note by hand | Most manufacturers already have an ERP/accounting module that does the match, or buy without POs | 1–2 |
| H-2 | Raw-material price drift is a recurring exception (manufacturers) | A finance manager names a price-above-contract incident in the last year, with an amount | Prices are fixed per order and this almost never happens, or purchasing catches it before finance sees it | 1–2 |
| H-3 | Month-end is the pain point, not the individual invoice | A prospect describes a month-end delayed by unresolved invoices, with a number of days | Prospects close on time and say invoice problems are handled the same day they appear | 1–2, 7–8 |
| H-4 | Wholesalers see duplicate invoices often | A prospect names a duplicate payment in the last year, with the amount, or says duplicates arrive monthly | Supplier portals prevent duplicates, or they have never paid one twice | 3–4 |
| H-5 | Volume, not complexity, is the wholesaler's problem | A prospect gives a monthly volume above 200 and says checking is the bottleneck, not deciding | Prospects handle fewer than 50 invoices a month, or say volume is fine and the problem is complex one-off invoices | 3–4 |
| H-6 | Distributors have the goods-receipt gap | A prospect describes paying or delaying an invoice because the delivery note had not arrived from a branch | Single site, or goods receipts recorded the same day as delivery without exception | 5–6 |
| H-7 | Distributors care most about the audit trail | A finance manager says an auditor or a supplier has asked for proof of an approval, and describes what they had to produce | Disputes are settled by phone and nobody has ever asked for approval evidence | 5–6 |
| H-8 | The clerk is the champion, the finance manager/CFO is the buyer | A clerk says "I would use it but my manager decides", and a finance manager/CFO names the approval process for a new software spend | The clerk can approve small software spends themselves, or the CFO never gets involved in operational tools | 7–10 |
| H-9 | A separate approver exists, and segregation of duties matters | A prospect describes who approves payments and confirms a second person is involved, with a limit | Most prospects have one person doing everything, or say they do not care who approves what | 7–10 |
| H-10 | Mismatches happen at least monthly | A prospect names a frequency ("about five invoices a month arrive twice", "two or three mismatches every month-end") | Most prospects say problems are rare or trivial | All |
| H-11 | The problem has a nameable cost | A prospect states a money amount or hours per week, unprompted by us | Prospects cannot name any cost ("I don't know" is itself a useful answer — record it) or the named cost is trivial | 7–10 |
| H-12 | ERP integration is a want, not a precondition, for the first customers | A prospect, after seeing the demo, agrees to a pilot knowing posting is manual | A majority say "does it connect to SAP / QuickBooks / Xero?" and stop there — that is a founder decision point, not a recruiting problem | 7–15 (demo close + §5.9b Q6) |
| H-13 | Scanned paper invoices are a minority of the intake | A prospect says invoices arrive by email or PDF | Most prospects receive paper invoices that must be scanned first | All (warm-up + §5.3 Q1) |

Record held / broke / no evidence per hypothesis in
`CUSTOMER_VALIDATION_TRACKER.md` after each interview. If an interview
contradicts a hypothesis, note which one and how — do not quietly drop it.
**After 5 interviews, re-read each hypothesis and mark it confirmed,
rejected, or unclear, with the prospect IDs as evidence** (§3
mid-program review; Part III step 4).

## 9. Gates that must be met before any pilot is proposed

From `docs/commercial/PAID_PILOT_PREPARATION.md` §0. A pilot proposed
before these are met is a promise the product cannot keep.

| # | Gate | State today (2026-11-23) |
|---|---|---|
| 1 | Hosted backup + restore authorised, executed, drilled (RPO 24h / RTO 48h are provisional targets, not guarantees) — G-3 | **Not met** — no hosted backup exists |
| 2 | Hosted session expiry verified in a real browser — G-4 | **Not met** — unverified |
| 3 | Hosted financial-action hold lifted explicitly by the founder — G-5 | **Not met** — hold still in force |
| 4 | Currency policy specified by the founder — C-1 | **Not met** |
| 5 | Credit-note workflow specified by the founder — C-2 | **Not met** |
| 6 | Price set by the founder — C-3 / D-04 | **Not met** — no price exists |
| 7 | Pilot terms agreed (DPA / privacy / retention / deletion) — C-4 | **Not met** — all are drafts |
| 8 | First target ERP chosen from interview evidence — C-6 | **Not met** — no vendor assumed |
| 9 | At least one qualified prospect (24–30, no disqualifier) with a named buyer and a named budget signal | **Not met** — no interviews exist |

If any gate is unmet and the founder still wishes to proceed, the specific
unmet gate must be explicitly accepted by the founder, recorded, and
disclosed to the prospect — never hidden.

**Note (Phase 12):** `docs/commercial/ONBOARDING_CHECKLIST.md` Part A
item A1 still cites "F1/F3 security fixes (draft PR #4)" as blocked.
That predates RC-3, in which the security fixes shipped; the gates in
this §9 are the authority, not that checklist item. Do not treat A1 as
an open gate.

## 10. Interview evidence template + recording rules

**Template:** `docs/commercial/INTERVIEW_NOTES_TEMPLATE.md` — one copy
per interviewee, completed within 24 hours. **Tracker:**
`CUSTOMER_VALIDATION_TRACKER.md` (this folder) — one row per prospect, with
evidence quoted, not summarised into enthusiasm. The
`docs/commercial/EVIDENCE_TRACKER.md` must agree with it — a prospect
recorded in one must be recorded in the other with the same scores, or the
discrepancy must be explained. Do not maintain two different truths.

**Minimum evidence record per interview (copy into the tracker):**

| Field | Content |
|---|---|
| Date, segment, role interviewed | Factual |
| Problem found? (yes/no + their words) | Verbatim quote |
| Problem-severity score (/9) + qualification total (/30) | Scored within 24h |
| Cost named? (hours/month, money) | Their numbers only |
| Volume (invoices/month, exceptions/month) | Their numbers only |
| ERP / tools in use | Named by them (vendor + version for the tracker §6 tally) |
| Arrival channels (email / PDF / portal / paper / WhatsApp) | Their words (tests H-13) |
| Security requirements named | Exact requirement |
| Buyer identified? Budget signal? | Named person / named budget or "none" |
| Pilot willingness | Their words; a pilot is discussed only if they ask or severity is established |
| Disqualifier? | Pass / fail + which one |
| Next step agreed | In their words, with owner + date |
| Hypotheses held / broke | H-numbers + evidence |

**Negative evidence counts:** an interview that finds no problem is recorded
with "no problem found" — it counts against the segment hypothesis. Notes
written more than 24 hours after the interview must be marked "written from
memory on <date>" — they are reconstruction, not evidence. No interview is
quoted publicly, attributed, or counted as a commitment, a sale, or
willingness to pay.

---

# PART II — PAID-PILOT PACKAGE (§19)

**Status of everything in Part II: DRAFT.** Every proposed term below is a
**DRAFT** for the founder's decision. No term is agreed with any customer,
no price is set, and no contractual document has been sent externally. The
scope source is `docs/commercial/PAID_PILOT_SCOPE.md`; the preparation
companion is `docs/commercial/PAID_PILOT_PREPARATION.md`; onboarding
runbook is `docs/commercial/ONBOARDING_CHECKLIST.md`.

## B-1. Pilot overview (DRAFT)

A bounded, paid, first-customer pilot: one customer organisation, one tenant,
a fixed set of users, a fixed invoice volume and period, success measures
agreed **before** the pilot starts, and a clean exit agreed in advance. The
pilot answers the eight questions in §6.5 — above all: is the problem
frequent and costly, is there a buyer and a budget, and will the customer
pay for the pilot and then for the product.

**Recommended duration (DRAFT): 6–8 weeks** (covers at least one month-end).
4 weeks is too short to see month-end reliably; 12 weeks risks attention
fade and scope creep. Duration is agreed before the pilot starts and is not
extended silently — an extension is a new agreement.

**Duration conflict, recorded (Phase 12):** `PAID_PILOT_SCOPE.md` Part 2
proposes "4 weeks, fixed — long enough to see a month-end, short enough to
stay cheap", while `PAID_PILOT_PREPARATION.md` §3 recommends 6–8 weeks
standard and calls 4 weeks "too short to see month-end". This plan follows
the preparation doc (6–8 weeks) because a 4-week pilot only sees a
month-end if it happens to straddle one, and the pilot's key measure (M-6,
month-end effect) cannot be measured otherwise. **The founder decides:**
6–8 weeks (this plan's recommendation) or 4 weeks (the scope doc). Record
the decision and the reason; do not leave two durations in the package.

**Recommended shape (DRAFT):** synthetic data first, then the customer's real
invoices **only** once every gate in §9 is met. No real data before the gates.

### B-1a. Pilot duration — the two options in full (new in Preflight §17)

**The conflict, restated:** `PAID_PILOT_SCOPE.md` (off-branch, scope doc)
proposes "4 weeks, fixed — long enough to see a month-end, short enough to
stay cheap", while `PAID_PILOT_PREPARATION.md` §3 (on this branch) lists
Short 4 weeks / Standard 6–8 weeks (recommended) / Extended 12 weeks and
calls 4 weeks "too short to see month-end". Both options below are specified
in full so the founder chooses between real packages, not slogans. The
12-week extended option is NOT specified here — it is in the preparation
doc (§3) and is only relevant if a prospect's monthly cycle needs two
month-ends to judge; nothing in the interviews so far (0 interviews) says
that.

**Fixed pre-live work — the same under either option.** Before the pilot
clock starts, the same work happens and takes the same time: proposal
agreed; §9 gates verified; DPA/terms agreed; tenant created and RLS
isolation verified by a cross-tenant check; users created with agreed
roles and limits; reference data (POs, GRNs, contract prices) loaded and
verified complete enough to match against; training delivered (clerk +
approver separately). In practice that is ~2 weeks of elapsed time
(B-10, weeks −2 to 0), because it waits on the customer (data export,
sign-off, diaries) as much as on us. That fixed cost is the heart of the
recommendation: it is 50% overhead on a 4-week live window and 25–33% on
a 6–8-week one.

**Option A — 4-week pilot (DRAFT).**

| Week | Activity |
|---|---|
| −2 to 0 | Pre-live work (above). The pilot clock has not started. |
| 1 | Go-live on pilot data; first weekly check-in; training follow-up Q&A. |
| 2–3 | Live operation; weekly check-ins (measures reviewed each week); audit-chain verification weekly. |
| 4 | Close-out week: measures judged against B-9; conversion or exit executed (§B-14, §B-15). |

What Option A can measure: M-1 (exception handling time, on ~1 month of
exceptions), M-3 (audit completeness — 100% is checkable in any window),
M-4 (false flags, on a small sample), M-5 (adoption), M-7 (reference-data
completeness). What it CANNOT reliably measure: **M-6 (month-end effect)
— only if the 4 weeks happen to straddle a month-end**, and even then the
"before" baseline is the prospect's memory, not a measured month; and
**M-2 (exceptions caught that the old process missed)** — at the ICP sweet
spot of 50–500 invoices/month, 4 weeks yields roughly 50–500 invoices and
only the exceptions among them; a low exception month proves nothing about
catch rate, and the false-flag rate (M-4) is judged on a handful of cases.
What else is lost: no buffer week — if reference data turns out patchy in
week 1 (M-7 below threshold), the fix eats the measurement window instead
of a buffer week; a read-only ERP import, if agreed, has no safe fit
(scope it, build it, verify it, then measure — that alone is most of 4
weeks); and the conversion decision is taken under time pressure in week
4, with 3 weekly check-ins of evidence. **Use Option A only if** the
prospect has a clear, narrow scope AND a fast decision path AND agrees in
writing that M-6 is waived (not measured) unless the window straddles a
month-end — record that waiver in the agreement, do not discover it at
close-out.

**Option B — 6–8-week pilot (DRAFT, RECOMMENDED).**

| Week | Activity |
|---|---|
| −2 to 0 | Pre-live work (above). The pilot clock has not started. |
| 1 | Go-live on pilot data; first weekly check-in; training follow-up Q&A. |
| 2–5 | Live operation; weekly check-ins (measures reviewed each week); audit-chain verification weekly. Reference-data gaps found in week 1–2 are fixed in a buffer week without losing the measurement window. |
| 6 | First month-end inside the pilot (standard 6–8 week pilot); month-end effect measured (M-6) against the baseline the prospect named in discovery (§5.7 Q8, §5.6). |
| 7–8 | Close-out: measures judged against the agreed criteria; conversion meeting (§B-14a, week 7–8); conversion or exit executed (§B-14, §B-15). A read-only ERP import, if agreed, is scoped in weeks −2–0, built and verified in weeks 1–2, and measured in weeks 3–6. |

What Option B measures that A cannot: M-6 at a real month-end (the pain
point H-3 claims is the whole problem — a pilot that never sees a
month-end cannot test the central hypothesis); M-2 on 6–8 weeks of
exceptions (a usable sample at 50–500 invoices/month); M-4 on enough
flagged cases to judge a rate rather than a handful; and a trend across
6–8 weekly check-ins instead of 3. What it costs: the prospect's sustained
attention for two months, and two more weeks of founder support time
(weekly check-ins, weekly audit verification) — both real costs, stated
here rather than hidden.

**Recommendation (DRAFT — founder decides): 6–8 weeks (Option B), for
five reasons grounded in implementation and integration scope:**

1. **Fixed pre-live work dominates a short pilot.** ~2 weeks of
   tenant/reference-data/training/DPA work precedes either option. On a
   4-week live window that is half the engagement spent before any
   measurement; on 6–8 weeks it is a quarter to a third.
2. **The core hypothesis needs a month-end.** H-3 says month-end is the
   pain point. A 4-week pilot sees a month-end only by luck of timing;
   Option B guarantees one. A pilot that cannot test H-3 cannot answer
   the eight questions (§6.5).
3. **Integration scope does not fit in 4 weeks.** If the customer
   requires even a read-only import of POs/GRNs/contract prices, that
   needs scoping, build, and verification before measurement can start.
   Option A forces a choice between measuring and integrating; Option B
   fits both (weeks 1–2 build/verify, weeks 3–6 measure). If no
   integration is agreed, this reason falls away — but it cannot be
   known until the interviews (gate C-6).
4. **Sample size.** M-2 and M-4 are rates. At the ICP sweet spot, 4 weeks
   of exceptions is a small denominator; 6–8 weeks roughly doubles it.
   A conversion decision taken on a handful of flagged cases is a guess
   with a signature on it.
5. **Buffer.** Reference data is patchy in the real world (scorecard
   dimension 5 exists because of it). Option B absorbs a week of
   reference-data repair; Option A spends its measurement window on it.

**What would change the recommendation:** if the prospect's scope is
genuinely narrow (one supplier set, complete reference data already
exported, fast decision path) AND they accept the M-6 waiver in writing,
Option A is a legitimate cheaper pilot — say so in the proposal and price
it accordingly (§B-13a). If the prospect needs two month-ends to judge,
the 12-week extended option (preparation doc §3) applies instead. **The
founder decides and records the decision and the reason; do not leave two
durations in the package.** The duration question in pricing discovery
(§5.14 Q19) is worded without a duration anchor for exactly this reason.

### B-1b. Pilot objectives (DRAFT — new in Preflight §17)

The pilot exists to answer these six objectives. The close-out (§B-14a)
judges each one, in writing, from the B-9 measures — not from how the
pilot "felt".

| # | Objective | Judged by |
|---|---|---|
| O-P1 | Confirm the problem is frequent and costly in this customer's own operation (not in our hypothesis) | M-1, M-2, M-6 + the discovery baseline (§5.6–§5.8) |
| O-P2 | Show a time saving on exception handling that the customer agrees is real | M-1 (audit timestamps, not memory) |
| O-P3 | Show the audit trail is complete and verifiable for every decision | M-3 (100%) + acceptance test T-1 (§B-9a) |
| O-P4 | Show the customer's team actually uses the product for the work (not around it) | M-5 + weekly check-in record |
| O-P5 | Establish the conversion terms (fee model, users, limits) on evidence, not on a guess | §B-14 + §B-13a pricing model chosen from discovery evidence |
| O-P6 | Produce the evidence the founder needs to set the price (D-04/C-3) and choose the first ERP (C-6) | Tracker §7 pricing-discovery record + §6 ERP-vendor tally |

A pilot that meets O-P1–O-P4 but leaves O-P5/O-P6 unanswered has not
finished — the conversion meeting (§B-14a) is where those two close.

## B-2. Buyer problem statement (DRAFT — fill in with their words)

> "We check supplier invoices against purchase orders, goods-received notes
> and contract prices by hand. Exceptions — duplicates, prices above the PO
> or contract, quantity mismatches, POs not found — are found late or missed,
> month-end piles up, and we cannot always prove who approved what."

The proposal must carry the problem **in the prospect's own words**, quoted
from the interview notes — not our value proposition. If the prospect's words
differ from the paragraph above, theirs replace it.

## B-3. Product scope (DRAFT)

**What the pilot includes:**

- Invoice upload (PDF) and extraction; deterministic four-leg match — PO,
  goods-received note, contract price, tax/total.
- Exception list with plain-language AI explanation of each exception.
- Human approval / rejection with reason, approval limits, and segregation
  of duties (an approver cannot decide their own upload).
- Hash-chained audit trail for every decision, verifiable with the audit
  verification script.
- Dashboard and exception review for the pilot's users, in their own tenant.
- Weekly check-in with the founder (measures reviewed, not just "how is it
  going").
- Training for clerk and approver (separately — they use different parts of
  the product).

**What the pilot does NOT include (see B-5):** payment execution,
auto-approval, real ERP integration unless explicitly agreed, OCR accuracy
guarantees, uptime SLA, credit-note handling, non-PKR invoices.

### B-3a. Scope template — fill in per prospect (inlined in Phase 12)

Source: `docs/commercial/PAID_PILOT_SCOPE.md` Part 1. Copy this section
for each pilot candidate and fill it in from what they actually said. Do
not copy proposal numbers below into a real scope without checking them
against the prospect.

| Item | To fill in |
|---|---|
| Prospect (ID from the tracker) | |
| Company, industry, size | |
| Pilot owner on their side (name and role) | |
| Budget owner (name and role) | |
| Start date / end date | |
| Users (roles and count) | One company, one approver, up to two clerks (proposal) |
| Invoice volume in scope (per month) | |
| Data provided by them (historical invoices, POs, GRNs, contracts — synthetic or anonymised) | |
| Success measures agreed before the start (see B-9) | |
| Pilot fee | **To be set by the founder — no number is quoted until then** |
| Go / no-go decision date and form (in writing) | |
| What happens to their data at the end (retention / deletion) | **To be defined — no data-handling terms exist yet** |

## B-4. Current supported features (verified state, 2026-11-23 — see Appendix A)

| Feature | State |
|---|---|
| Deterministic four-leg match (PO, GRN, contract price, tax/total) | Supported — deterministic code decides |
| AI explanation of exceptions | Supported — AI reads and explains; LLM never decides approval, amounts, or permissions; hosted config runs with `LLM_PROVIDER=none` (no invoice data sent to any LLM provider) |
| Human approval with reason + approval limits | Supported (demo limit PKR 500,000 is the demo's limit, not a customer's — the pilot limit is agreed per pilot) |
| Segregation of duties | Supported — approver cannot decide their own upload (verified live on the demo for E2E-1002; enforced in code) |
| Hash-chained audit trail + verification | Supported — weekly verification PASS on the demo (81 events, 2026-11-18); audit completeness target 100% |
| Tenant isolation (RLS, app role) | Implemented + tested; RLS enabled on all tables with policies; verified per new tenant before data loads |
| Invoice upload (PDF) + extraction | **Supported for text-layer PDFs** — V1 text-layer set 200/200, all field F1 1.0, overbilling recall 1.0. Scanned PDFs are NOT a supported pilot input (see B-5). |
| Mock ERP posting | Supported — records a posting, never calls an external system |
| CSV export (10,000-row cap) | Supported — noted as the data-return format at exit |

## B-5. Current UNSUPPORTED features (state these honestly — do not hide them)

| Feature | State |
|---|---|
| **Real ERP integration** | **Not supported.** Mock ERP adapter only; no real ERP is connected. No vendor is assumed; the first target ERP is chosen from interview evidence (gate C-6). |
| **Hosted OCR / scan reading** | **Not enabled, and not proven.** OCR is verified locally only. Measured on rendered scans: overbilling recall 0.583–0.75 pre-guard (i.e. 25–42% of overbilling missed); RapidOCR post-guard reached overbilling recall 1.0 on the 98-case RW set, but the C11E re-run still showed PRICE_ABOVE_PO recall 0.5 — scan OCR is run-dependent and NOT proven. **Pilot rule: text-layer PDFs only; scanned invoices are entered by hand (manual entry), not read by OCR.** |
| **OCR hosting fit** | **Neither engine fits Render free honestly as a single worker.** Tesseract: ~135–164 MB per case, app + engine ≈ 350 MB — plausibly fits 512 MB for normal pages, but oversized 600-DPI scans peak 452–590 MB (Phase 3 report §6), so it EXCEEDS 512 MB on oversized scans; no hosted smoke test has verified either case. RapidOCR: ~652 MB bare / ~693 MB in-app / ~850 MB combined — does not fit 512 MB. (Correction: the "Tesseract ~600 MB" figure in circulation is the whole eval-runner-process peak, not the engine.) |
| **Hosted backup / restore** | **Does not exist.** No backup of hosted data; no restore ever performed against the hosted project. RPO 24h / RTO 48h are provisional planning targets, not guarantees. Gate G-3 unmet. |
| **Credit-note workflow** | **Not supported.** No credit-note workflow is specified or built. Founder decision C-2 open. |
| **Currency policy / non-PKR invoices** | **Undecided.** The product refuses non-PKR invoices for approval today; the currency policy is a founder decision (C-1) and is not set. |
| **Correction of approved invoices** | **Not supported (OPEN-1, Option A).** Approved invoices are terminal: an approved invoice cannot be corrected in the product (409 INVOICE_TERMINAL, all roles including Admin). A genuine-correction workflow does not exist; if the customer needs one, it is a product decision, not a pilot workaround. |
| **MFA / SSO / JWT revocation** | **Not supported.** None exists; JWTs expire after 1 hour and there is no revocation list — a token stays valid until expiry. Stated as a gap in the pilot agreement. |
| **Password-reset flow** | **Not supported in code.** Reset is manual/by the founder (per ONBOARDING_CHECKLIST B6) — agree the procedure in writing before the pilot. |
| **Subprocessor DPAs** | **None in place** with Netlify, Render, Supabase, or GitHub. To be obtained or explicitly accepted on advice before real data (gate C-4). |
| **Certifications / pen test** | **None.** No SOC 2, no ISO 27001, no penetration test, no security audit. Do not claim any certification. |
| **Uptime SLA** | **None can be promised.** Hosting is on free tiers (Netlify / Render / Supabase); the demo sleeps after ~15 minutes idle. |
| **Payment execution / auto-posting / auto-approval** | **Not supported by design.** Nothing posts or pays without human approval. This is a product rule, not a gap. |

### B-5a. Required vs Deferrable for the first paid pilot (inlined in Phase 12)

Source: `docs/commercial/PAID_PILOT_SCOPE.md` Part 3.

**Required — must be true before the first paying pilot customer is
accepted. If any one is not true, the pilot does not start:**

1. Secure approval controls in force (fail-closed guards, SoD, limits,
   PKR-only approval) — verified live on the demo and in the candidate.
2. Reliable invoice review — the matching, explanation, approval, and
   audit features work as verified; the pilot's agreed scope uses only
   features that exist and are tested. Scanned invoices are handled by
   manual entry, not OCR.
3. All §9 gates met (or the specific unmet gate explicitly accepted by
   the founder, recorded, and disclosed to the prospect).
4. Pilot terms agreed (DPA / privacy / retention / deletion) — gate C-4.
5. Price set by the founder — gate C-3.
6. At least one qualified prospect (24–30, no disqualifier) with a named
   buyer and a named budget signal.

**Deferrable — not needed for the first pilot, and not promised in it:**

- Real ERP integration (read-only import or posting).
- OCR for scanned invoices (manual entry instead).
- Credit-note workflow.
- Multi-currency approval.
- MFA / SSO.
- Any uptime SLA.
- Custom development, exclusivity, data migration from their old system.

**If a prospect needs something in the Deferrable list before they will
pilot, that is a decision point, not a reason to silently promise it.**
Record it and bring it to the founder.

## B-6. Demo script (condensed — full script: `docs/validation/DEMO_SCRIPT.md`)

20-minute screen-share flow, on synthetic data (or the prospect's agreed
pilot data only). Never show the demo before the discovery questions are
done. Confirm the demo is awake before the call (one `/health` fetch — the
hosted demo sleeps after ~15 minutes idle).

| Time | Beat | What to show / say |
|---|---|---|
| 0:00–0:02 | Set the scene | No screen-share yet, or dashboard only. One sentence: what the product does and does not do. |
| 0:02–0:05 | The dashboard | Volumes, open exceptions, where the work sits. |
| 0:05–0:09 | One exception, end to end | Upload → extraction → match → exception raised. |
| 0:09–0:13 | The evidence | PO, GRN, contract price, tax/total — the four legs, side by side. |
| 0:13–0:16 | The approval | Approver decides with a reason; limits and SoD enforced; show what is refused (above limit, own upload, non-PKR, zero/negative total). |
| 0:16–0:18 | The audit trail | Hash-chained events; verify the chain live. |
| 0:18–0:20 | Close | Summarise in their words; ask the next-step question. Do not pitch the pilot unless they ask. |

**If something goes wrong live:** say so, do not improvise a workaround on
the call, and note it. **Do not show:** real customer data, any other
tenant, the service-role key, or any credential. Full script and failure
handling: `docs/validation/DEMO_SCRIPT.md`; scenarios and objection handling:
`docs/demo/SALES_PACKAGE.md`.

## B-7. Pilot eligibility checklist (DRAFT — all must be true)

- [ ] Prospect scored 24–30 with no disqualifier (scorecard + checklist).
- [ ] Named buyer (finance manager / CFO) reachable and engaged.
- [ ] Named budget signal (a budget line, or a named amount paid today).
- [ ] PO-based buying; POs + GRNs exist; contract prices maintained or
      patchy-but-named (scorecard dimension 5 ≥ 2).
- [ ] 50–500 invoices/month with a meaningful exception rate (or
      qualified outside the sweet spot with the reason recorded, §6.4).
- [ ] Security requirements named and satisfiable, or explicitly accepted as
      gaps (see B-8).
- [ ] All §9 gates met, or the specific unmet gate explicitly accepted by
      the founder, recorded, and disclosed to the prospect.
- [ ] Pilot success measures drafted for the prospect to agree — not imposed.

## B-8. Data requirements, security prerequisites, ERP integration requirements (DRAFT)

**Data requirements (per pilot, fill in):** which period, how many invoices,
which suppliers; POs, GRNs, and contract prices loaded and verified complete
enough to match against (incomplete reference data is recorded as a pilot
risk, not hidden); invoice files as PDF (text-layer PDFs only — scans by
manual entry, §B-5); a named data contact on the customer side; data returned
(CSV export, 10,000-row cap) and/or deleted at exit per the agreed terms.

**Security prerequisites (state today → for the pilot):**

| Prerequisite | State today | For the pilot |
|---|---|---|
| DPA / privacy / retention / deletion terms | All drafts, none approved | Must be agreed before real data (gate C-4) |
| Subprocessor DPAs (Netlify / Render / Supabase) | None in place | Position stated honestly in the pilot agreement |
| Hosted session-expiry verification | Unverified (gate G-4) | Verified before real data |
| Tenant isolation | Implemented + tested | Verified for the new tenant before data loads |
| Audit-chain verification | Weekly, PASS (81 events, 2026-11-18) | Run for the pilot tenant; verified at pilot close |
| Incident-notification terms | Undecided for real data | Agreed in the pilot agreement (timing, content, contact) |
| MFA / SSO / JWT revocation | None | Stated as gaps; prospect accepts explicitly or no real-data pilot |
| Backup / restore | None hosted (gate G-3) | Authorised, executed, drilled before real data |

Full answers: `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md`;
short answers: `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`;
addendum: `docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md`.

**ERP integration requirements (DRAFT):** no real ERP integration is in the
default pilot scope. If the customer requires one: the ERP vendor and version
are named by the customer; the first integration is read-only reference-data
import (POs, GRNs, contract prices) unless otherwise agreed; no posting to
the ERP without human approval, ever; the integration owner on each side is
named; the effort is estimated before the pilot agreement is signed, not
discovered during it. The first target ERP is chosen from interview evidence
(gate C-6) — no vendor is assumed in this package.

## B-9. Acceptance criteria + success measurements (DRAFT — agree before the pilot starts)

Agreed **before** the pilot starts, in writing, in the prospect's words
wherever possible. Measured during the pilot — never estimated afterwards.

| # | Measure | How it is measured | Accept threshold (fill in per pilot) |
|---|---|---|---|
| M-1 | Exception handling time | Time from exception raised to decision, per exception, from the audit trail (timestamps) — not from memory | From ___ min to ___ min average |
| M-2 | Exceptions caught that the old process missed | Count of duplicates / overbilling the product flagged that the prospect confirms their old process would have missed | At least ___ |
| M-3 | Audit completeness | Share of decisions with actor + reason + hash-chained audit event | 100% |
| M-4 | False flags | Share of flagged exceptions the prospect judges not to be real exceptions | Below ___% (a high false-flag rate is a finding, not a tuning exercise on the pilot's data) |
| M-5 | User adoption | Share of the pilot's exceptions decided in the product (vs worked around outside it) | At least ___% |
| M-6 | Month-end effect | Change in month-end close time / delay attributable to exceptions (their measure) | ___ (their words) |
| M-7 | Reference-data completeness (new in Phase 12) | Share of pilot invoices with a PO, GRN, and contract price available to match against | At least ___% — below it, M-2/M-4 cannot be read honestly; record the gap as a pilot finding |

**Acceptance rule (DRAFT):** the pilot is accepted if the agreed measures
meet the agreed thresholds. A pilot that "felt good" but measured nothing is
not accepted. A pilot that misses its measures is a finding — record it, do
not redefine the measures afterwards.

### B-9a. Acceptance tests — procedures, not just measures (new in Preflight §17)

The B-9 measures say *what* is judged; these tests say *how* it is checked.
Run them as written, record the result (pass/fail + evidence) in the pilot
record, and attach the record to the conversion meeting (§B-14a). A test
that fails is a finding, not a reason to skip the test. Tests T-2–T-5 are
refusal tests: they prove the fail-closed guards by attempting the refused
action on synthetic data in the pilot tenant — never on the customer's real
invoices, and never by bypassing the UI.

| # | Test | When | Procedure (in the pilot tenant) | Expected result | Evidence recorded |
|---|---|---|---|---|---|
| T-1 | Audit-chain verification | Weekly + at close | Run the audit verification script against the pilot tenant's events | PASS, 100% of decisions with actor + reason + chained event (M-3) | Script output + event count |
| T-2 | SoD refusal | Go-live | Approver attempts to decide an exception on an invoice they uploaded themselves | Refused (segregation of duties; Appendix A V-3) | Refusal message + audit event showing the attempt was refused, not decided |
| T-3 | Limit refusal | Go-live | Approver attempts to approve an exception above their agreed limit | Refused (limit enforced; the demo limit PKR 500,000 is NOT the pilot limit — the pilot limit is agreed per pilot, §B-8) | Refusal message + the agreed limit as written in the agreement |
| T-4 | Non-PKR refusal | Go-live | Attempt approval of a non-PKR invoice | Refused (PKR-only approval; Appendix A V-2) | Refusal message |
| T-5 | Zero/negative-total refusal | Go-live | Attempt approval of a zero- or negative-total invoice | Refused | Refusal message |
| T-6 | Data return | Close-out | CSV export of the pilot tenant's data | Export completes within the 10,000-row cap (Appendix A V-6); contents reconcile to the loaded counts | Row counts, loaded vs exported |
| T-7 | Cross-tenant isolation | Before real data loads | From the pilot tenant, attempt to read the demo tenant's (or any other tenant's) data | No rows visible (RLS + restricted app role; Appendix A V-8) | The check as run + result |
| T-8 | Session expiry | Before real data loads (once gate G-4 is verified) | Use a token older than 1 hour | Rejected; sign-in required (JWT 1h expiry; Appendix A V-9) | Result of the check; if G-4 is unverified, record "not run — gate G-4 open" rather than assuming it passes |
| T-9 | Reference-data completeness | Before go-live + weekly | Compute M-7: share of pilot invoices with a PO, GRN, and contract price available | At or above the agreed threshold; below it, M-2/M-4 cannot be read honestly — record the gap as a pilot finding | M-7 value per week |
| T-10 | Measure computation from evidence | At close | Recompute M-1 from audit-trail timestamps (not from anyone's memory) and M-2 from the flagged-exception list the prospect confirmed | Values match the weekly check-in record; any mismatch is explained in writing | Recomputed values + the weekly record |

**What these tests do not prove:** that the matching is right on the
customer's real invoices (that is what M-2/M-4 measure during the pilot),
or that the product is secure in general (no pen test exists — §B-5).
They prove the agreed guards behave as agreed, in this tenant, before the
customer relies on them.

## B-10. Timeline proposal (DRAFT)

**Standard timeline (6–8-week pilot, Option B — recommended, §B-1a):**

| Week | Activity |
|---|---|
| −2 to 0 | Proposal agreed; gates verified; DPA/terms agreed; tenant created and isolated; users created with agreed roles and limits; reference data loaded and verified; training delivered (clerk + approver separately) |
| 1 | Go-live on pilot data; first weekly check-in |
| 2–5 | Live operation; weekly check-ins (measures reviewed each week); audit-chain verification weekly |
| 6 | First month-end inside the pilot (standard 6–8 week pilot); month-end effect measured (M-6) |
| 7–8 | Close-out: measures judged against the agreed criteria; conversion or exit executed (§B-14, §B-15) |

**4-week variant (Option A, §B-1a):** weeks −2 to 0 as above; week 1
go-live; weeks 2–3 live operation; week 4 close-out. No month-end week is
scheduled — M-6 is measured only if the window straddles a month-end, and
the M-6 waiver (§B-1a) is recorded in the agreement if it does not.

Onboarding runbook: `docs/commercial/ONBOARDING_CHECKLIST.md` (Parts A–F).
Security slice: `docs/compliance/CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md`.

### B-10a. Onboarding requirements (summarised in Phase 12 from ONBOARDING_CHECKLIST.md Parts A–F)

One copy of the checklist per pilot customer, filled in when a pilot is
agreed. "Ready" means the evidence exists; "Blocked" means a named
dependency is missing; "Founder decision" means only the founder can do
or approve it. **A pilot must not start with any Part A item Blocked.**

| Part | What it covers | Status today (2026-11-23) |
|---|---|---|
| A — Preconditions | Security fixes live, hold lifted, agreement signed, price set, data-handling terms, real-data gate decided, hosted backup + restore drilled, customer security requirements received, no disqualifier | All Blocked / Founder decision — no customer yet; see §9 gates (authoritative; checklist item A1's PR #4 reference is stale, §9 note) |
| B — Tenant and user setup | Tenant created + RLS isolation verified by a cross-tenant check; accounts founder-created (one approver, up to two clerks); approver limit set explicitly in PKR; SoD confirmed; login tested per user; password-reset procedure agreed (manual — no reset flow exists in code) | Ready in code/process; per-pilot evidence still to be recorded |
| C — Data loading | Historical invoices, POs, GRNs, contract prices received; validated before loading (totals present and positive, currency stated, invoice numbers unique); loaded into the customer's tenant only with counts reconciled; matching run and exceptions reviewed with the customer before the pilot clock starts; no live invoices unless the real-data gate was approved | Ready in code/process; not started per customer |
| D — Training and go-live | Clerk training (one session: find an invoice, work an exception, check PO/GRN/contract evidence, hand over to the approver); approver training (one session: approvals queue, total vs limit, SoD block, reject with a reason, audit trail); weekly 30-minute review scheduled; support route agreed (no SLA promised); go-live date recorded | Training material ready (usability test plan tasks); sessions not held |
| E — Weekly during the pilot | Weekly 30-minute review (measures reviewed); audit-chain verification weekly; defects that block the agreed scope fixed; new features NOT built during the pilot | Process defined; not started |
| F — Pilot close | Measures judged against B-9; go / no-go decision in writing; conversion or exit executed (§B-14, §B-16); data returned/deleted per agreed terms; exit recorded | Process defined; not started |

### B-10b. Staged onboarding procedure (new in Preflight §17)

The runbook summary above (B-10a) says what each part covers; this
procedure says in what order, with what entry and exit criteria, and who
signs each stage off. **The hard rule: NO real invoices enter the system
until Stage 3 exits.** Synthetic data is used for every stage before that.
A stage exits only when its exit criteria are met and the evidence is
recorded — "nearly ready" is not an exit.

| Stage | What happens | Entry criteria | Exit criteria (all required) | Owner + evidence |
|---|---|---|---|---|
| 0 — Agreement | Pilot agreement signed: scope (§B-3a), duration (§B-1a), fee (§B-13a, set by the founder), success measures + thresholds (B-9), acceptance tests (B-9a), exit + data terms (B-16), support (B-17), liability/governing law (B-15, on professional advice) | Prospect qualified (§B-7); §9 gates met or the specific unmet gate explicitly accepted by the founder, recorded, and disclosed to the prospect | Signed agreement on file; every §B-18 checklist item ticked | Founder; signed agreement + completed §B-18 checklist |
| 1 — Tenant + users | Customer tenant created (never the demo tenant); RLS isolation verified by cross-tenant check (T-7); accounts founder-created (one approver, up to two clerks per the proposal); approver limit set explicitly in PKR; SoD confirmed; login tested per user; password-reset procedure agreed in writing (manual — no reset flow exists in code, §B-5) | Stage 0 exited | T-7 passed; every pilot user has logged in; limits as agreed; reset procedure written down | Founder; T-7 result + login confirmations |
| 2 — Synthetic rehearsal | Synthetic invoices + reference data loaded into the customer tenant; matching run; exceptions reviewed with the customer; acceptance tests T-2–T-5 run (refusals); training delivered — clerk session and approver session separately (§B-10a Part D); weekly check-in time agreed | Stage 1 exited | Matching + exceptions reviewed and understood by the customer; T-2–T-5 passed; both training sessions held; check-in scheduled | Founder; rehearsal record + T-2–T-5 results + training record |
| 3 — Real-data gate check (**hard stop**) | Every precondition for real data is checked, in writing, before any real invoice is loaded: (a) hosted backup/restore authorised AND demonstrated (gate G-3 — a restore drilled on a scratch target, not just a backup taken); (b) hosted session expiry verified (gate G-4, test T-8); (c) DPA / privacy / retention / deletion terms agreed (gate C-4); (d) currency policy (C-1) and credit-note workflow (C-2) specified; (e) ERP requirements defined — which ERP, which version, read-only import or posting, who owns the connection (gate C-6); (f) **founder grants explicit real-data permission** (a named decision, not implied by signing the pilot); (g) financial-action restrictions separately reviewed — the hold (G-5) position stated for this pilot, approver limits set, and what may NOT be approved or posted named | Stages 0–2 exited | All of (a)–(g) evidenced in writing; any item not met is explicitly accepted by the founder, recorded, and disclosed to the prospect — never hidden | Founder; gate checklist with one evidence line per item (a)–(g) |
| 4 — Real-data load | Historical invoices, POs, GRNs, contract prices received; validated before loading (totals present and positive, currency stated, invoice numbers unique); loaded into the customer's tenant only, counts reconciled; matching run and exceptions reviewed with the customer before the pilot clock starts | Stage 3 exited | Loaded counts reconcile to received counts; M-7 computed; gaps recorded as pilot risks, not hidden | Founder; load reconciliation + M-7 value |
| 5 — Go-live | Pilot clock starts (week 1, §B-10); training follow-up Q&A; first weekly check-in | Stage 4 exited | Go-live date recorded; users working in the product | Founder + customer pilot owner; go-live record |
| 6 — Weekly operation | Weekly 30-minute reviews (measures reviewed, §B-17); audit-chain verification weekly (T-1); defects blocking the agreed scope fixed; new features NOT built during the pilot; M-7 recomputed weekly | Stage 5 exited | Weekly records filed; T-1 passed each week | Founder; weekly records |
| 7 — Close-out | Measures judged against B-9; acceptance tests T-1, T-6, T-9, T-10 run; conversion meeting (§B-14a, week 7–8); conversion or exit executed (§B-14, §B-16); data returned (CSV, 10,000-row cap) and/or deleted per agreed terms; customer told what was deleted, when, and what was kept (and why); exit recorded in the tracker | Pilot term reached, or early stop with the agreed notice | Go / no-go decision in writing; exit executed; tracker updated | Founder with the prospect; close-out record |

**If Stage 3 fails:** the pilot does not proceed to real data. The options
are (i) run the pilot on synthetic data only, with that limitation written
into the agreement, or (ii) pause until the failed item is closed. There
is no third option in which real data is loaded "temporarily" while a gate
is open.

## B-11. Roles and responsibilities (DRAFT)

| Responsibility | Owner |
|---|---|
| Tenant + user setup, reference-data loading | Founder (agent prepares; founder executes/authorises) |
| Weekly check-in with the prospect (measures reviewed) | Founder |
| Health checks + monitoring | Founder (see `docs/operations/HEALTH_CHECK_RUNBOOK.md`); note the probe's limits — missed/late slots happen |
| Incident response (if any) | Founder-led; see `docs/operations/INCIDENT_RUNBOOK.md` and `docs/compliance/INCIDENT_RESPONSE_PLAN.md` |
| Audit-chain verification (weekly) | Founder-run, read-only |
| Data handling (no data leaves the system; no LLM provider; mock ERP unless a real one is agreed) | Founder + agent (agent read-only) |
| Pilot close (measures judged; exit executed) | Founder, with the prospect |
| Customer side: named data contact, named approver(s), weekly attendee | Customer (named in the agreement) |

## B-12. Implementation risks (DRAFT — disclose, do not hide)

| Risk | Effect if it happens | Mitigation / disclosure |
|---|---|---|
| Reference data incomplete (POs/GRNs/contract prices patchy) | False exceptions; low trust | Verify completeness before go-live; record gaps as pilot risks; measure M-7 |
| Hosted backup not yet drilled | Customer data lost if the hosted project is lost | No real data until gate G-3 is met and drilled |
| Free-tier hosting (sleep, limits, no SLA) | Demo/API unavailable at a bad moment; no uptime promise | State plainly; keep the demo awake before calls; no SLA in the agreement |
| OCR quality on the customer's real invoices | Extraction errors; false exceptions | Text-layer PDFs only in the pilot; scans by manual entry; measure M-4 (false flags) during the pilot |
| Approved invoices are terminal (OPEN-1, Option A) | A genuine correction after approval has no product path | Disclose in the agreement (§5.13 O-10); a correction workflow is a product decision, not a pilot workaround |
| No MFA/SSO; no subprocessor DPAs yet | Security review may block or slow the pilot | Name the gaps in the agreement; obtain DPAs or explicit acceptance before real data |
| Scope creep (pilot becomes the product) | 12-week drift; unpaid build work | Fixed duration; extension is a new agreement with the same (or newly agreed) criteria |
| Single-person dependency (founder-led everything) | Delays if the founder is unavailable | Weekly check-in cadence agreed in advance; named fallback contact |

## B-13. Pricing hypotheses + ROI calculator (HYPOTHESES — no price exists)

**Pricing hypotheses (to be tested in discovery — not facts).** Source:
`docs/commercial/PRICING_MODELS_COMPARED.md`.

| # | Hypothesis | How it gets tested |
|---|---|---|
| PH-1 | The buyer pays for time saved on exceptions, not for invoices processed | Discovery: what does the manual work cost today (hours × hourly cost, duplicate payments, month-end delay)? |
| PH-2 | A small finance team will pay a flat monthly fee more readily than a per-invoice fee (predictability beats precision at small volume) | Discovery: budget shape — flat subscriptions or per-unit costs? (§5.14 Q16) |
| PH-3 | The first customer will pay for a pilot only if success is measured and the exit is agreed in advance | Pilot willingness questions + trial acceptance criteria |
| PH-4 | Per-exception pricing misaligns incentives (the product is paid more when the customer has more problems) | Ask whether they would prefer to pay for exceptions found or resolved — record the answer, do not assume it |
| PH-5 | A setup fee is acceptable only if onboarding work is real and visible (data loading, PO/GRN/contract setup, training) | Ask what onboarding they expect and what they would pay for — do not assume a setup fee is welcome |

**Candidate recommendation (for the founder — not a decision):** first
customer — paid pilot, fixed fee, fixed term. Conversion after the pilot —
per-organisation flat fee, with tiers only once pilot data shows the real
volume distribution. **Do not use:** per-exception pricing (misaligned
incentives); per-invoice pricing before metering and counting are proven and
agreed. Setup fee only as an itemised part of the pilot, if the onboarding
work justifies it. **The fee is set by the founder after pricing discovery
(phases 1–4) — not by this document. No binding offer is made here.**

### ROI calculator (formula + worked synthetic example)

Source of the formulas: `docs/commercial/ROI_TEMPLATE.md`. Rule 1 of that
template governs: **their numbers, never ours.** The worked example below
uses **invented numbers to show the arithmetic only. None of it was measured,
observed, or stated by any real company. Do not quote any of it to a
prospect. Do not treat it as a result.** (It deliberately uses different
inputs from the template's own illustrative example.)

**Inputs (collect from the prospect, in their words):**

| # | Input | How to ask |
|---|---|---|
| I1 | Invoices per month | "How many supplier invoices does your company handle in a typical month?" |
| I2 | Invoices per month needing investigation | "How many invoices each month need someone to investigate a mismatch or a missing document?" |
| I3 | Staff hours per month checking and chasing | "How much staff time goes into checking invoices and chasing missing information, roughly, in hours per week?" (multiply by ~4.3 for a month) |
| I4 | Fully loaded hourly cost (their figure) | "What does an hour of your clerk's time cost the company, roughly, including overheads — or what is their monthly salary?" (If they give a monthly salary, derive the hourly figure with them: salary ÷ working hours in the month, plus overheads as they state them. Never derive it silently and present it as theirs.) |
| I5 | Duplicate payments in the last year (count × amount each) | "Have you ever paid the same invoice twice? How many times in the last year, and for how much?" |
| I6 | Price-above-contract overpayments in the last year | "Tell me about the most expensive invoice mistake in the last year. What was it, and what did it cost?" |
| I7 | Lost early-payment discounts in the last year | "What does a late supplier payment cost you?" |
| I8 | Current tools cost per month | "What do you pay for today that touches invoicing? Roughly what does it cost per month?" |
| I9 | Finance-manager hours per month on invoice problems | "How much of your time goes into invoice problems?" |

If an input is "could not say", the calculation that depends on it is
marked "not calculable" — it is not estimated. Never fill in an input from
another prospect, from the seed data, or from general industry figures.

**Formulas:**

- A. Manual checking time per year = I3 × I4 × 12.
- B. Errors paid in the last year = I5 + I6 + I7.
- C. Total annual cost of the problem = A + B.
- D. Affected amount = the share of A the prospect agrees the product would
  remove + the errors the prospect agrees the product would have caught
  (agreed case by case with the prospect; never assumed).
- E. Price: **not set — "price to be set by the founder"**.
- F. Return: **not calculable** until the price exists.

**Worked synthetic example — ILLUSTRATIVE NUMBERS ONLY (invented):**

Suppose a hypothetical company gave these (invented) inputs: I1: 300
invoices/month; I2: 45/month need investigation; I3: 60 staff hours/month;
I4: PKR 1,500/hour (fully loaded, invented); I5: 1 duplicate payment in the
last year, PKR 100,000; I6: one price-above-contract overpayment,
PKR 75,000; I7: PKR 25,000 in lost early-payment discounts; I8: PKR 20,000/
month on current tools; I9: 8 finance-manager hours/month.

- A. Manual checking time: 60 hours × PKR 1,500 = PKR 90,000/month;
  × 12 = **PKR 1,080,000 per year**.
- B. Errors paid: PKR 100,000 + PKR 75,000 + PKR 25,000 =
  **PKR 200,000 in the last year**.
- C. Total annual cost of the problem: PKR 1,080,000 + PKR 200,000 =
  **PKR 1,280,000 per year** (as this hypothetical company stated it).
- D. Suppose, after the demo, the prospect and the founder agree the product
  would have caught the duplicate and the price-above-contract case, but not
  the lost discounts — and that clean matching would have removed half the
  checking time. Then the affected amount is half of A (PKR 540,000) plus the
  caught errors (PKR 175,000) = **PKR 715,000 per year**. The "half" and the
  "would have caught" are agreed with the prospect case by case; they are not
  assumed by the template.
- E. Price: **not set**. The return cannot be computed until it is.
- F. Return: **not calculable** until the price exists.

Arithmetic re-checked in Phase 12: 60 × 1,500 = 90,000; × 12 = 1,080,000;
100,000 + 75,000 + 25,000 = 200,000; 1,080,000 + 200,000 = 1,280,000;
540,000 + 175,000 = 715,000. All correct.

**What this example does not prove:** that any real company saves anything;
that the product catches any particular error; or that a price is justified.
It proves only the arithmetic.

**Blank worksheet (copy per prospect — new in Phase 12):**

| Input | Their number (their words) | Source (interview # + date) |
|---|---|---|
| I1 invoices/month | | |
| I2 needing investigation/month | | |
| I3 staff hours/month | | |
| I4 hourly cost (their figure) | | |
| I5 duplicate payments (count × amount) | | |
| I6 other overpayments | | |
| I7 late-payment costs | | |
| I8 current tools/month | | |
| I9 finance-manager hours/month | | |
| A = I3 × I4 × 12 | | |
| B = I5 + I6 + I7 | | |
| C = A + B | | |
| D = agreed share of A + agreed caught errors | | |
| E price | NOT SET | |
| F return | NOT CALCULABLE | |

**Sensitivity note:** D is the fragile number — it depends on the agreed
share of A and the agreed caught errors. Show the prospect D under two
agreed shares if they ask (e.g. "if clean matching removed a quarter of
checking time" vs "if it removed half"), and record which share THEY
agreed, not the larger one. A return built on an unagreed share is not a
return.

### B-13a. Pricing options — structures with transparent assumptions (new in Preflight §17)

**Status of every option below: PROPOSED, not validated.** No price
exists (gate C-3 / D-04 open; §0). No amount in this section is a price,
no rate card exists, and nothing here is a binding offer — every fee is
agreed per pilot, by the founder, after pricing discovery (§5.14
phases 1–4). The models are compared in
`docs/commercial/PRICING_MODELS_COMPARED.md` (on this branch); this
section turns that comparison into per-model option sheets the founder
can decide between. **Amounts are deliberately left blank:** the
price-setting formula for each model names its inputs, and the inputs
are filled from discovery evidence (problem cost named, current spend
named, approval threshold, pilot-fee anchor) — not from this document.

**Assumptions shared by all models (transparent, and the reason they are
stated):** hosting costs $0 today (Netlify / Render / Supabase free
tiers — no uptime SLA can be promised on them, §B-5); support time is the
founder's time (no support desk, §B-17); the first customer's volume is
the ICP sweet spot 50–500 invoices/month (§2.1) until pilot data says
otherwise; the product's cost of serving a pilot is therefore dominated
by founder hours (onboarding, weekly check-ins, data loading), not by
infrastructure; no payment provider is connected yet, so invoicing and
collection are manual until the founder chooses one.

| Model | Structure (PROPOSED) | Transparent assumptions | What validates it (discovery test) | Recommendation status |
|---|---|---|---|---|
| **Subscription — per-organisation flat fee (monthly / annual)** | One fee per customer organisation, regardless of volume; same fee for every user in the tenant. Annual option (if offered) is the monthly fee × 12 less any discount the founder agrees — no discount is assumed here. | Predictability is what a small finance team budgets for (PH-2). Volume does not drive our cost at pilot scale (hosting $0; founder time is roughly flat per customer). A very small customer (20–49/month) overpays relative to volume; a very large one (>500/month) underpays and may overload free-tier hosting — both are recorded, not solved, by this model. | §5.14 Q16 (flat vs per-invoice vs per-user shape); Phase 3 approval threshold; the prospect's current subscription habits (Phase 2). | **Best candidate for conversion after the pilot** (`PRICING_MODELS_COMPARED.md`). Price-setting formula: flat fee = (founder hours per customer-month × agreed hourly value) + hosting ($0 today) + margin, checked against the problem cost (C, §B-13) — the fee must be a small fraction of C or the prospect will not renew. Amounts: TO BE SET by the founder. |
| **Per-invoice pricing** | Fee per invoice uploaded/matched in the month. | Scales with usage and feels fair at low volume — but the buyer pays for invoices that matched cleanly (no work saved), which is the model's known weakness; it incentivises the customer to upload less; and counts are contestable unless metering and counting are proven and agreed. | Metering exists and is agreed (count definition, what counts as "processed", how disputes are settled); prospect prefers per-unit budgeting (§5.14 Q16). | **Weak for now — do not use** until metering/counting are proven and agreed. Revisit when pilot data shows the real volume distribution. Price-setting formula: per-invoice fee = flat-fee equivalent ÷ expected monthly volume — i.e. derived from the flat fee, not set independently. Amounts: TO BE SET by the founder. |
| **Per-exception pricing** | Fee per exception raised (or per exception resolved). | The buyer pays for the work the product does — but the product then earns more when the customer has more problems (PH-4): misaligned incentives, structural, not fixable by wording; penalises the customer for bad supplier data; exception counts are contestable (what counts as an exception, who judges a false flag — M-4). | Ask whether they would prefer to pay for exceptions found or resolved (§5.12, PH-4 test) — record the answer, do not assume it. | **Not recommended — do not use.** Listed here so the founder can see it was considered and rejected, not because it is on offer. No price-setting formula is given for a model that is not offered. |
| **Paid-pilot pricing (fixed fee, fixed term)** | One fee for the bounded pilot: fixed duration (§B-1a), fixed users, fixed volume, success measures (B-9), acceptance tests (B-9a), exit criteria (§B-16). Payable as agreed in the pilot agreement (timing + refund position set before the pilot, §B-15). | The fee is for learning, not for a promise — it de-risks the first sale for both sides and is the only honest signal of willingness to pay (a free pilot removes that signal). It is not a recurring model: the pilot must convert to a subscription (or the customer churns at the end). Cost base is the founder's onboarding + support hours for the pilot term plus $0 hosting. | §5.14 Phase 5 (Q19–Q21) — only after phases 1–4, and only when the prospect has named a problem cost, a buyer exists, and they have asked about a pilot. | **Recommended for the first customer.** Price-setting formula: pilot fee = (onboarding hours + weekly check-in hours × pilot weeks) × agreed hourly value, checked against the problem cost (C) and the pilot-fee anchor the prospect named (Q19) — the fee must feel fair against what the pilot has to prove, not against our hours alone. Amounts: TO BE SET by the founder. |
| **Setup / integration pricing (one-off)** | One-off fee for onboarding work, itemised: data loading, PO/GRN/contract setup, training, and — if agreed — a read-only ERP import. Each item priced separately so the customer sees what they pay for. | Acceptable only if the onboarding work is real and visible (PH-5). Easily perceived as paying for the privilege of being the first customer; if onboarding is light, the fee is unjustifiable. Never a hidden fee, never bundled silently into the pilot fee. | Discovery: ask what onboarding they expect and what they would pay for (§5.12 / `PRICING_MODELS_COMPARED.md` Q5) — do not assume a setup fee is welcome. | **Only as an itemised part of the pilot, if the onboarding work justifies it** — decided per pilot, by the founder. Price-setting formula: setup fee = Σ (itemised hours × agreed hourly value) per item; an item with no hours behind it is not charged. Amounts: TO BE SET by the founder. |
| **Tiered pricing (volume bands, future)** | Flat fee per band (e.g. up to N invoices/month, then the next band). | Predictable within a band and scales with growth — but band edges create disputes ("we were 3 invoices over"), and bands need volume data to set. No volume data exists yet (0 interviews). | Pilot data: the real volume distribution across pilot customers. | **Candidate for after the first pilot only.** Bands must be set from pilot data, not guessed. No formula until the data exists. |

**How the founder chooses (after discovery, not before):** (1) the pricing
shape the prospect prefers (§5.14 Phase 4, Q16); (2) the problem cost they
named (Phase 1 — the fee must be a small fraction of C); (3) what they
already pay for adjacent tools (Phase 2); (4) their approval threshold
(Phase 3); (5) the pilot-fee anchor they named (Phase 5, Q19). The chosen
model and the set amounts are recorded in exactly one place once set — the
founder decides where (the discovery doc suggests the pilot-criteria doc);
until then, every figure in a proposal is blank. **What not to do** (from
`PRICING_MODELS_COMPARED.md`): do not publish a price list, a rate card,
or a "starting at" figure; do not make a binding offer; do not anchor on
the ROI template's illustrative example; do not offer a free pilot to
overcome an objection; do not set tiers or bands from guessed volumes.

## B-14. Trial-to-paid conversion criteria (DRAFT)

Conversion terms (fee, term, what is included) are written into the pilot
agreement **before** the pilot — they are not negotiated for the first time
at the end of it.

| Condition | Result |
|---|---|
| Pilot accepted (measures in B-9 met) | Convert to the agreed recurring model (recommended: per-organisation flat fee); data stays; onboarding continues |
| Pilot not accepted (measures missed) | Prospect may walk away with no further fee; founder and prospect agree in writing what was learned — the miss is a finding, not a dispute |
| Pilot stopped early (by either side) | Either side may stop with written notice (period agreed in advance, e.g. one week). Fees already paid are not refunded unless the pilot agreement says so — the refund position is agreed before the pilot, not at the exit |

### B-14a. Conversion meeting agenda (new in Phase 12 — DRAFT)

Hold in pilot week 7–8, with the pilot owner and the budget owner present.
Do not hold it with the clerk alone — the clerk cannot approve the ongoing
cost.

1. Read back the B-9 measures and the measured values, one by one, from the
   pilot record (not from memory).
2. For each measure: met / missed / not measurable — and if not measurable,
   why (e.g. M-7 reference-data completeness below threshold).
3. Read back the conversion terms as written in the pilot agreement (fee,
   term, what is included) — do not renegotiate them here unless both sides
   agree in writing to do so.
4. If accepted: confirm the recurring fee, the start date, the users and
   limits, and the data-retention terms going forward. Record in writing.
5. If not accepted: agree in writing what was learned, execute the exit
   (§B-16), and record the outcome in the tracker — a missed pilot is a
   finding, not a dispute.
6. Either way: ask "what would you change about the pilot itself?" and
   record the answer — it is the most useful feedback the program will get.

## B-15. Contractual issues (DRAFT — founder + professional advice before signing)

- Who is the contracting entity on each side (names, addresses)?
- What is the pilot fee, when is it payable, and is any part refundable?
- What is the pilot term, and how is it extended (if at all)?
- What are the success measures and the acceptance rule (B-9)?
- What happens to the customer's data at exit (B-16)? What is returned, what
  is deleted, what is kept and why?
- What are the incident-notification terms (timing, content, contact)?
- What is the liability position (cap, exclusions) — founder + professional
  advice; **no figure is proposed here**.
- What is the governing law / jurisdiction — founder + professional advice.
- What is excluded (payment execution, auto-approval, real ERP integration
  unless agreed, OCR accuracy guarantees, uptime SLA — none can be promised
  on free tiers)?
- DPA / privacy / retention / deletion terms — see
  `docs/compliance/DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT),
  `PRIVACY_POLICY_DRAFT.md` (DRAFT), `RETENTION_POLICY_PROPOSAL.md` (DRAFT),
  `DATA_DELETION_PROCEDURE_PROPOSAL.md` (DRAFT), and
  `TERMS_OF_SERVICE_ISSUES.md`. **All legal documents are drafts
  requiring review. No legal document in this package is final.**

## B-16. Pilot termination conditions (DRAFT)

| Outcome | What happens |
|---|---|
| Pilot accepted (measures met) | Convert to the agreed recurring model; data stays; onboarding continues. |
| Pilot not accepted (measures missed) | Prospect may walk away with no further fee; learning recorded in writing. |
| Pilot stopped early (by either side) | Written notice (period agreed in advance, e.g. one week); refund position as agreed before the pilot. |
| Data at exit (any outcome) | Customer data returned (CSV export, 10,000-row cap noted) and/or deleted per the agreed retention/deletion terms. Audit events are preserved unless a separately authorised deletion is agreed (see `docs/compliance/RETENTION_POLICY_PROPOSAL.md`). The customer is told what was deleted, when, and what was kept (and why). The exit is recorded. |
| Termination for cause (e.g. data misuse, non-payment, security incident) | Terms to be set in the pilot agreement on professional advice; not defined here. |

## B-17. Support procedure (DRAFT — expanded in Phase 12)

| Item | Arrangement (DRAFT) |
|---|---|
| Support contact | Founder (named email/phone in the agreement). No support desk exists. |
| Support hours | Agreed per pilot; no 24/7 support is offered. **DRAFT expectation (founder to confirm):** founder replies within one business day for non-blocking questions; blocking problems (pilot cannot proceed) get a same-day response during agreed hours. These are expectations, not an SLA — no SLA is promised. |
| Response to a blocking problem | Founder-led; incident process in `docs/compliance/INCIDENT_RESPONSE_PLAN.md` + `docs/operations/INCIDENT_RUNBOOK.md`. Notification terms as agreed in B-15. **Escalation:** if the founder is unavailable, the named fallback contact (agreed in advance, B-12) tells the customer the expected wait — silence is not an answer. |
| Response to a product question | Weekly check-in, or async by email; questions logged and answered in writing. |
| Bugs / wrong matches | Reported with the invoice + exception reference; investigated against the deterministic match (not the AI explanation — the explanation is not the decision). **Bug-report format:** invoice number, exception ID, what was expected, what happened, and the PO/GRN/contract evidence the customer used. |
| Feature requests during the pilot | Recorded; not built during the pilot unless the founder agrees in writing. The pilot scope is fixed. |
| Onboarding support | Clerk and approver training (separate sessions, §B-10a Part D); one follow-up Q&A in week 1. |
| What support does NOT include | ERP integration work beyond the agreed scope; data recovery (no hosted backup exists until gate G-3 is met); any SLA or uptime guarantee; password resets beyond the agreed manual procedure (§B-5). |

## B-18. Proposal assembly checklist (founder, per prospect)

- [ ] Problem stated in the prospect's own words (interview notes).
- [ ] Scope from B-3, with the B-5 unsupported features disclosed, not hidden.
- [ ] Success measures + acceptance criteria drafted (B-9) for the prospect
      to agree.
- [ ] Duration agreed (B-10); fee set by the founder (no price exists until
      then).
- [ ] Security prerequisites reviewed (B-8); gaps stated as gaps.
- [ ] Exit + termination terms drafted (B-14, B-16), including data
      return/deletion.
- [ ] Support procedure agreed (B-17).
- [ ] Demo prepared and rehearsed (B-6) — synthetic data, or the prospect's
      agreed pilot data only.
- [ ] No outreach, no invented evidence: the proposal cites only real
      interviews, real scores, and real product behaviour.

---

## 11. Files created / changed by this workstream + related documents

**This workstream (branch `work/24pct-customer-readiness`, Final 24%):**

- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` — this file (Parts I + II).
- `docs/project/CUSTOMER_VALIDATION_TRACKER.md` — the interview tracker
  (empty; zero verified interviews).
- `docs/compliance/DATA_SECURITY_SUMMARY.md` — one-page consolidated
  security summary for a first customer (new synthesis; details stay in the
  P3 compliance docs).
- `docs/compliance/CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` — per-pilot
  onboarding security steps.
- `docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` — §20 coverage
  map: each required item → the P3 file that covers it → status → gaps.

**Phase 12 (branch `work/21pct-p12-customer`, 2026-11-23) — this revision:**

- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` — revised in place (see
  "What changed in Phase 12" at the top; no duplicate created).
- `docs/project/CUSTOMER_VALIDATION_TRACKER.md` — revised in place
  (hypotheses H-1–H-13, ERP-vendor tally, pricing-discovery record,
  decisions-informed log; still empty — zero interviews).
- No other files created. No code changed. No deploy, no merge.

**Preflight §17 (branch `work/preflight-customer`, 2026-11-23) — this
revision:**

- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` — revised in place (see
  "What changed in Preflight §17" at the top; no duplicate created):
  interview calendar (§3a), both pilot-duration options in full with
  scope-grounded recommendation (§B-1a), pilot objectives (§B-1b),
  acceptance tests (§B-9a), 4-week timeline variant (§B-10), staged
  onboarding procedure with hard real-data stop (§B-10b), pricing
  options (§B-13a), questionnaire reference (§1, §5.7), corrections
  (Appendix B).
- `docs/project/CUSTOMER_VALIDATION_TRACKER.md` — revised in place:
  counts re-confirmed at 0, interview calendar added (§10), change log
  updated; still empty — zero interviews, zero contacts, zero
  commitments.
- No other files created. No code changed. No deploy, no merge, no
  outreach, no customer contact, no real data.

**Reused, not duplicated:** commercial kit (9 files on this branch) and
compliance kit (21 files on this branch — corrected in Preflight §17 from
the Phase 12 count of 20); validation kit on
`docs/validation-kit`; six commercial files on
`docs/commercial-readiness` whose load-bearing content is now inlined here
(§1). See §1 for the map.

## 12. Open items for the founder (not decided here)

- D-04 / C-3: set the price (only after pricing discovery phases 1–4).
- C-1: currency policy. C-2: credit-note workflow. C-6: first target ERP
  (from interview evidence).
- G-3: authorise hosted backup + restore drill. G-4: verify hosted session
  expiry. G-5: lift the financial-action hold explicitly.
- C-4: approve the DPA / privacy / retention / deletion drafts (with
  professional advice).
- Review and approve this plan and the pilot package terms before any
  prospect sees them.
- **New in Phase 12 — decide:** pilot duration, 6–8 weeks (this plan's
  recommendation) or 4 weeks (the scope doc) — see §B-1a. **Preflight
  §17 adds:** both options are now specified in full with scope-grounded
  reasoning; the recommendation is unchanged (6–8 weeks) and the
  decision is still owed — this revision does not close it.
- **New in Preflight §17 — decide:** pricing model + amounts (D-04/C-3),
  from pricing-discovery evidence (§B-13a) — which of subscription /
  per-invoice / paid-pilot / setup applies to the first customer, and the
  set amounts. Per-exception is NOT on offer (rejected, §B-13a).
- **New in Preflight §17 — approve:** the acceptance tests (§B-9a) and
  the staged onboarding procedure with its hard real-data stop (§B-10b)
  before either is used with a prospect.
- **New in Phase 12 — confirm:** support response expectations in §B-17
  (one business day / same-day for blocking problems, as expectations not
  an SLA) and the named fallback contact for when the founder is
  unavailable.
- **New in Phase 12 — confirm:** the pilot rule that scanned invoices are
  entered by hand, not read by OCR (§B-5).

---

# PART III — FOUNDER ACTION PLAN (new in Phase 12)

**What this is:** the ordered steps the founder executes personally to run
the 10 + 5 interview program and reach a pilot decision — without waiting
for any additional product engineering. Nothing in this part needs code,
a deploy, a merge, or a purchase. Every step names what to prepare, what
to ask, what to record, and which decision the step informs. Time budget:
about 1 hour per interview including notes and scoring (20–30 minutes on
the call, 20–30 minutes writing up and scoring within 24 hours), plus one
2-hour review after interview 5 and one 2-hour review after interview 10.

## Step 0 — Prepare (once, before any outreach; ~2 hours)

**Prepare:**

- [ ] Read §2 (ICP), §5.0 (discovery script), §5.13 (honest security
      answers), and §6.4 (checklist). Print or keep open the notes
      template (`docs/commercial/INTERVIEW_NOTES_TEMPLATE.md`) and the
      scorecard (`docs/commercial/QUALIFICATION_SCORECARD.md`).
- [ ] Decide the prospect list from your own network: manufacturers,
      wholesalers, distributors who buy against POs. Do NOT buy a list
      or scrape contacts. Note the earlier shortlist (27 full / 3 partial
      / 0 unverifiable) — its location is unverified; if you use it,
      record where it came from.
- [ ] Check the demo is awake before any demo is shown (one `/health`
      fetch — it sleeps after ~15 minutes idle). Do this before each
      demo call, not once.
- [ ] Decide how you will take notes (typed during the call, or written
      up immediately after). Notes written more than 24 hours after the
      interview must be marked "written from memory on <date>".

**Decision this informs:** none yet — preparation only. If you cannot
name at least 5 plausible prospects from your network, that is itself a
finding: record it and tell the coordinator; the program cannot start
without a list.

## Step 1 — Send the first outreach (Wave 1: interviews 1–2, manufacturers, AP clerks)

**Prepare:** one prospect name, one channel (LinkedIn §4.1, email §4.2,
or WhatsApp §4.3). **Send:** the draft yourself, personally. One
follow-up nudge at most (§4.5); never a second.

**Ask (on the call):** the 20-minute script (§5.0) with the clerk set
(§5.3). **Record (within 24 hours):** notes template, scorecard
(§6.1–§6.3), checklist (§6.4), one tracker row (§10), hypotheses held /
broke (§8).

**Decision this informs:** H-1, H-2, H-3 (do manufacturers check by hand?
is price drift real? is month-end the pain?). A "no problem found" here
counts against the segment — record it, do not re-recruit the same
segment looking for a friendlier answer.

## Step 2 — Wave 1 continued (interviews 3–6: wholesalers, distributors, AP clerks)

Same as Step 1, with the wholesaler set (H-4, H-5) and the distributor set
(H-6, H-7). Use the referral ask (§4.6) at the close of any good
interview — a referred clerk counts exactly like any other.

**Decision this informs:** which segment, if any, feels the problem
(§7 "narrow the segment" outcome). If two consecutive interviews in a
segment produce no evidence of the problem, stop recruiting that segment
(§3 stop rule).

## Step 3 — Mid-program review (after interview 5; ~2 hours)

**Prepare:** the 5 tracker rows, the 5 scorecards, and §8. **Do:**

- [ ] Re-read each hypothesis H-1–H-13 and mark it confirmed / rejected /
      unclear, with the interview IDs as evidence.
- [ ] Re-read the ICP (§2): is the 20–200 / 50–500 band holding, or are
      most prospects outside it? Rewrite the profile if a hypothesis is
      rejected — do not keep recruiting against a rejected profile.
- [ ] Count disqualifiers: if most prospects fail on the same one (e.g.
      D1 ERP integration), that is a founder decision point, not a
      recruiting problem — record it for the coordinator.
- [ ] Decide whether to adjust the remaining 5 discovery interviews
      (different segment mix, different role mix) and record why.

**Decision this informs:** continue as planned / narrow the segment /
reconsider the value proposition (§7). This review is the point of the
first 5 interviews — skipping it wastes the second 5.

## Step 4 — Wave 2 (interviews 7–10: finance managers + CFO)

**Ask:** the manager set (§5.4) and CFO set (§5.5), plus buying authority
(§5.11) and pricing discovery phases 1–3 (§5.14 Q1–Q14). Do NOT run
phase 4–5 yet unless the prospect asks about a pilot.

**Record:** as in Step 1, plus the ERP discovery set (§5.9b) — vendor +
version go in the tracker §6 tally — and the ROI inputs (I1–I9, §B-13)
wherever the prospect can give them. "Could not say" is a valid answer;
record it.

**Decision this informs:** H-8, H-9, H-11 (buyer/champion split, separate
approver, nameable cost); the price inputs (phases 1–3); the first-target-ERP
evidence (gate C-6); the currency/credit-note pressure (do prospects need
non-PKR or credit notes? — gates C-1/C-2).

## Step 5 — Review after interview 10 (~2 hours)

**Decide, on evidence:**

| Outcome | Condition | Next step |
|---|---|---|
| Continue to follow-ups | At least one prospect at 16+ with no disqualifier | Step 6 — pick the 5 most promising for follow-up interviews |
| Narrow the segment | One segment scores 7–9 severity repeatedly, others 0–3 | Follow-ups only in the strong segment |
| Stop / do not pilot | No prospect above 16/30 after 10 discovery interviews, or two consecutive no-problem interviews per segment | Stop. Record the finding; do not pilot. Bring the evidence to the coordinator. |

**Also record:** the price inputs gathered so far (phases 1–3) and the ERP
vendor tally — both feed founder decisions D-04/C-3 and C-6, which are
still open.

## Step 6 — Follow-up interviews (interviews 11–15, 30 minutes each)

**Ask:** the validation script (§5.15) — weak dimensions first, then trial
criteria and B-9 success measures (record THEIR thresholds), then pricing
discovery phases 1–4 (§5.14 Q1–Q18). Demo only if they asked (§4.7), one
exception end-to-end, synthetic data.

**Record:** re-score the prospect (scores can move down as well as up),
update the tracker row, update the hypothesis table (§8).

**Decision this informs:** pilot willingness per prospect (§6.5 Q8);
trial acceptance criteria; the pilot success measures and thresholds
(B-9); the pricing shape (phase 4 — flat vs per-invoice vs per-user).

## Step 7 — Pilot go / no-go per prospect (after interview 15)

For each follow-up prospect, check the §B-7 eligibility checklist and the
§9 gates. A pilot is proposed only when both are met (or the specific
unmet gate is explicitly accepted by the founder, recorded, and disclosed
to the prospect). Assemble the proposal with §B-18. **Do not propose a
pilot on the follow-up call itself** — send the written proposal (§B-3a
scope template + B-9 measures + B-17 support + B-16 exit) and let them
decide with their team.

**Decisions this informs:** the first paid pilot (who, what scope, what
measures); the price (D-04/C-3, from phases 1–4 evidence); the first
target ERP (C-6); whether the pilot duration is 6–8 or 4 weeks (§B-1).

## What the founder does NOT need to wait for

- No code, no merge, no deploy, no new feature — the product as it stands
  (Appendix A) is sufficient for discovery interviews and for a demo on
  synthetic data.
- No price decision before the interviews — the price is set FROM the
  interviews (§5.14), not before them.
- No ERP decision before the interviews — the first ERP is chosen FROM
  the interviews (gate C-6).
- No legal review before the interviews — the DPA/privacy/retention terms
  are needed before real data, not before conversations.
- The §9 gates block the PILOT (real data), not the INTERVIEWS. Interviews
  can and should start while the gates are still open.

---

# APPENDIX A — Phase 12 verification log (product claims checked against the candidate)

**Candidate checked:** `work/24pct-c11e-po-normalization` @ `d17a9c7`
(Candidate A). Method: `git grep` / `git show` on that branch; no code
was run and no hosted state was re-verified — live/hosted facts below are
carried from the program record and labelled as such.

| # | Claim used in this plan | Source (candidate branch unless noted) | Result |
|---|---|---|---|
| V-1 | Approved invoices are terminal; correction/decision on an approved invoice returns 409 INVOICE_TERMINAL for every role incl. Admin | `apps/api/src/ap_invoice/services/exceptions.py:25,194–212` ("refused (409 INVOICE_TERMINAL, ADR-0008 Option A)"); `apps/api/src/ap_invoice/api/invoices.py:349` | VERIFIED |
| V-2 | PKR-only approval; no currency conversion | `apps/api/src/ap_invoice/services/exceptions.py:20–21,41` (`SUPPORTED_CURRENCY = "PKR"`); `apps/api/src/ap_invoice/services/erp_posting.py:74` | VERIFIED |
| V-3 | Segregation of duties: uploader cannot decide their own invoice's exceptions | `apps/api/src/ap_invoice/services/exceptions.py:4,218–224` (`SEGREGATION_OF_DUTIES`); live demo check E2E-1002 (program record) | VERIFIED (code + prior live check) |
| V-4 | Mock ERP only; no network call; no real ERP | `apps/api/src/ap_invoice/integrations/erp.py:1–3,62,69` ("Mock ERP adapter… makes no network call"); live `/health` showed `erp_adapter: mock` (program record) | VERIFIED |
| V-5 | `LLM_PROVIDER=none` default; no invoice data sent to any LLM provider in hosted config | `apps/api/src/ap_invoice/agent/explainer.py:8,21,380`; live `/health` showed `llm_provider: none` (program record) | VERIFIED |
| V-6 | CSV export cap 10,000 rows | `apps/api/src/ap_invoice/services/invoices.py:56` (`CSV_EXPORT_MAX_ROWS = 10000`) | VERIFIED |
| V-7 | Demo approver limit PKR 500,000 (demo membership data, not a product price or a customer limit) | `apps/web/lib/membership.ts:52`; `docs/FOUNDER-LAUNCH-PLAN.md:153`; live demo "Approval limit: 500000.0000" (program record) | VERIFIED — demo limit only |
| V-8 | RLS enabled on all tables with policies; restricted app role | `supabase/migrations/20261114120000_v1_core_schema.sql:304–315` (`enable row level security`); 22 policy matches in that migration; `apps/api/tests/integration/test_rls*.py` | VERIFIED |
| V-9 | JWTs expire after 1 hour; no MFA / SSO / token revocation in the code | `apps/api/src/ap_invoice/config.py` (`jwt_expiry_hours = 1`, P6 stub change 8h → 1h; Supabase access tokens are also 1h with rotating refresh); grep for `revok|mfa|sso|totp` in `apps/api/src` returned no matches | VERIFIED (absence by grep + expiry by code) — **CORRECTED Final 21% Phases 15–16: was "8 hours" in the P12 draft, verified against `d17a9c7`; P6 changed the stub to 1h and the final integrated tree `ae0e757` carries 1h** — **CORRECTED FR-40 GAPS 2026-11-23: `ae0e757` is superseded; 1h re-verified on the canonical tree `60e6e4e` (`config.py:118`)** |
| V-10 | Text-layer extraction V1 200/200: all field F1 1.0, line accuracy 1.0, overbilling recall 1.0, false auto-approval 0.0 | `docs/evaluation/FINAL.md` (`v1-final`); `docs/ocr/OCR_EVAL_24PCT.md:26,46–47` | VERIFIED |
| V-11 | Scan OCR overbilling recall 0.583–0.75 pre-guard (miss 25–42%) | `docs/evaluation/FINAL.md:20` (overbilling recall 0.5833 / 0.75 across runs) | VERIFIED |
| V-12 | RapidOCR post-guard overbilling recall 1.0 on RW 98-case set, BUT C11E re-run PRICE_ABOVE_PO recall 0.5 | `docs/ocr/OCR_EVAL_24PCT.md:28,97–98` (po_number F1 0.8469; PRICE_ABOVE_PO recall 0.5 in the C11E re-run column) | VERIFIED — scan OCR NOT proven; both numbers are in the same table |
| V-13 | Tesseract ~135–164 MB per case; app + engine ≈ 350 MB; plausibly fits 512 MB for normal pages, EXCEEDS it on oversized 600-DPI scans (452–590 MB, Phase 3 report §6); hosted smoke test still needed | `docs/ocr/OCR_DEPLOYMENT_PLAN.md:41` (135.3–163.5 MB C11E re-run; ~150 MB isolated; app + Tesseract ≈ 350 MB) | VERIFIED — corrects the "Tesseract ~600 MB" figure; oversized-scan nuance added Final 21% Phases 15–16 |
| V-14 | RapidOCR ~652 MB bare / ~693 MB in-app / ~850 MB combined; does not fit 512 MB Render free | `docs/ocr/OCR_DEPLOYMENT_PLAN.md:40` (652 MB bare, 693 MB in-app, ~850 MB combined; multipage peak 766.6 MB) | VERIFIED |
| V-15 | The ~600–686 MB Tesseract figure is the whole eval-runner-process peak, not the engine | `docs/ocr/OCR_DEPLOYMENT_PLAN.md:44–58` (§E-05 contradiction: 686 MB is the whole runner process; per-case engine RSS is ~139–150 MB) | VERIFIED — discrepancy explained |
| V-16 | Hash-chained audit trail; audit events written per state change | `apps/api/src/ap_invoice/services/audit_log.py:6` (`prev_hash`); AGENTS.md rule 4; demo audit chain PASS 81 events 2026-11-18 (program record, not re-verified by this worker) | VERIFIED in code; 81-event count carried from program record |
| V-17 | ROI worked-example arithmetic (§B-13): 60×1,500=90,000; ×12=1,080,000; 100k+75k+25k=200k; total 1,280,000; 540k+175k=715k | Recomputed by hand in Phase 12 | VERIFIED |
| V-18 | No hosted backup exists; hold still in force; no price; 0 interviews | Program state (§0); no hosted backup in any branch doc; tracker empty | VERIFIED (state, not code) |

**Claims NOT re-verified by this worker (carried from the program record,
labelled as such in the plan):** "weekly audit verification PASS (81
events, 2026-11-18)"; "Render sleeps after ~15 minutes idle"; "Supabase
ap-southeast-1 / Render Oregon"; "demo's PKR 500,000 limit verified live".
If the coordinator needs any of these re-checked live, that is a separate
live-verification task, not a docs task.

---

# APPENDIX B — Preflight §17 verification log (2026-11-23)

**Worker:** §17 first-customer preparation, branch
`work/preflight-customer` from `work/24pct-final-deliverables` @ `0e3322a`
(tree `e7062b3f…`, verified before editing; the assigned worktree did not
exist and was created with `git worktree add -b work/preflight-customer
0e3322a`). Method: read the plan (1,814 lines) and tracker (228 lines) in
full; checked every on-branch file claim with `ls` / `git ls-tree`; read
`docs/commercial/PAID_PILOT_PREPARATION.md` (§3 duration options),
`PRICING_MODELS_COMPARED.md` (models + recommendations), and
`CURRENT_WORKFLOW_QUESTIONNAIRE.md` (Parts A–E) on this branch. No code
was run, no hosted state was re-verified, no customer was contacted, no
interview was conducted, no price was set, no commitment was made.

| # | Discrepancy / gap found | Evidence | Action in this revision |
|---|---|---|---|
| D-§17-1 | Compliance-kit count wrong: plan said 20 files | `ls docs/compliance/` = 21 files; `git ls-tree` on both `aea7a3f` and `0e3322a` = 21 — Phase 12 miscounted, the branch did not change | Corrected to 21 in §1, the branch note, and §11 |
| D-§17-2 | AP workflow questionnaire on-branch but unreferenced | `docs/commercial/CURRENT_WORKFLOW_QUESTIONNAIRE.md` (106 lines, Parts A–E + opportunity-cost + red flags) exists on this branch; the plan's §1 map and §5.7 never mentioned it | Added to the §1 map and cited at §5.7 |
| D-§17-3 | §5.14 Q19 anchored "a four-week pilot" while the plan recommends 6–8 weeks | Plan §5.14 Q19 vs §B-1 recommendation | Reworded without a duration anchor; the duration is agreed from §B-1a |
| D-§17-4 | Header branch stale | Header named `work/21pct-p12-customer` from `aea7a3f` | Updated to `work/preflight-customer` from `0e3322a` |
| D-§17-5 | Pilot-duration conflict recorded but only one option specified | §B-1 recommended 6–8 weeks; the 4-week option had no week-by-week spec, no statement of what it cannot measure, and no scope-grounded reasoning | §B-1a specifies both options in full + recommendation reasoning (fixed ~2-week pre-live work, month-end coverage, ERP-import fit, sample size, buffer). **Conflict NOT closed: the founder still decides.** |
| D-§17-6 | Pricing: hypotheses only, no per-model option sheets | §B-13 had PH-1–PH-5 + candidate recommendation; the required models (subscription, per-invoice, per-exception, paid-pilot, setup/integration) had no structure/assumption/validation sheets | §B-13a added; every model PROPOSED, not validated; amounts blank (TO BE SET by the founder) |
| D-§17-7 | Acceptance: measures only, no test procedures | §B-9 listed M-1–M-7 with thresholds; nothing said how acceptance is checked | §B-9a added (tests T-1–T-10, when each runs, expected result, evidence recorded) |
| D-§17-8 | Onboarding: summary only, no staged procedure with a hard real-data stop | §B-10a summarised runbook Parts A–F; no entry/exit criteria per stage, no explicit real-data gate check | §B-10b added (Stages 0–7; Stage 3 hard stop: backup demonstrated, session expiry verified, contracts in place, ERP defined, explicit founder real-data permission, financial-action restrictions reviewed) |
| D-§17-9 | No founder-executable interview calendar | Part III had steps but no dated calendar to execute against | §3a added (15 slots, all EMPTY) + tracker §10 |
| D-§17-10 | Tracker "Related documents" cited P3 files as on `work/27pct-p3-commercial` | `DISCOVERY_INTERVIEW_GUIDE.md`, `RECRUITMENT_CRITERIA.md`, `QUALIFICATION_SCORECARD.md`, `INTERVIEW_NOTES_TEMPLATE.md`, `EVIDENCE_TRACKER.md` all exist in `docs/commercial/` on this branch (verified by `ls`) | Corrected in the tracker to "on this branch" |

**Verified unchanged in this revision (re-checked, not assumed):** tracker
0 interviews / 0 contacts / 0 commitments — every real-response table
(§1, §2, §6, §7, §8) has no rows; hypothesis table H-1–H-13 all 0 tested;
counts §5 all zero; no price exists; financial-action hold ACTIVE;
real-data permission CLOSED; no ERP vendor assumed; no binding commercial
commitment anywhere in the package.

---

# APPENDIX C — FR-40 GAPS initial-pass verification log (2026-11-23)

**Worker:** GAPS workstream, branch `work/fr40-gaps` (from
`work/preflight-final-docs` @ `134c619`). Method: read the plan and the
tracker in full; checked the named sections exist and say what the task
requires; re-verified the one stale tree reference (V-9) against the
canonical tree `60e6e4e` by `git show`. No code was run, no hosted state
was re-verified, no customer was contacted, no interview was conducted,
no price was set, no commitment was made.

| # | Check | Result |
|---|---|---|
| C-1 | Tracker real-response tables (§1, §2, §6, §7, §8) | All EMPTY — no rows. 0 interviews, 0 contacts, 0 commitments re-confirmed |
| C-2 | Tracker §5 counts | All zero (discovery 0, follow-up 0, contacted 0, qualified 0, buyers 0, budget signals 0, agreements 0, fees paid 0, "no problem" 0) |
| C-3 | Tracker §10 interview calendar | All 15 slots EMPTY; both reviews NOT DONE; pilot go/no-go NOT DONE |
| C-4 | Ideal customer profile (§2) | Present; hypotheses labelled, KNOWN-vs-HYPOTHESIS separated (§0a) |
| C-5 | Buyer qualification (§6 + scorecard) | Present (problem-severity /9, qualification /30, disqualifiers) |
| C-6 | Recruitment templates (§4) | Present; marked DRAFTS, NOT SENT |
| C-7 | Interview questions (§5) | Present, incl. invoice-volume, exception-handling time, ERP discovery (§5.9b), competitive alternatives, security concerns, budget ownership |
| C-8 | Pain measurement (§6) | Present (severity scores + cost-naming questions) |
| C-9 | ROI calculator (§B-13) | Present; "their numbers, never ours"; worked example labelled invented, do-not-quote |
| C-10 | Pilot success metrics (§B-9 + §B-9a) | Present (M-1–M-7 measures + T-1–T-10 acceptance tests) |
| C-11 | Pilot duration (§B-1a + §B-10) | Both options specified; 6–8 weeks recommended, 4-week variant specified; founder decides — conflict NOT closed |
| C-12 | Pricing hypotheses (§B-13 + §B-13a) | Present; PH-1–PH-5 + per-model sheets, every model PROPOSED, amounts blank / TO BE SET by the founder; no price exists |
| C-13 | Paid-pilot proposal (§B-1–§B-18) | Present; assembly checklist §B-18 per prospect |
| C-14 | Conversion-to-paid checklist (§B-14 + §B-14a) | Present |
| C-15 | Founder action list executable before real-data authorization (Part III + "What the founder does NOT need to wait for") | Present (Steps 0–7; interviews NOT blocked by §9 gates) |
| C-16 | Appendix A V-9 stale tree reference (`ae0e757`) | CORRECTED — 1h re-verified on `60e6e4e` (`config.py:118`); row updated |
| C-17 | §9 gates before any pilot is proposed | All 9 NOT MET (backup, session expiry, hold, currency, credit-note, price, pilot terms, ERP, qualified prospect) — unchanged |

**Verified unchanged in this revision (re-checked, not assumed):** 0
interviews / 0 contacts / 0 commitments; no price exists;
financial-action hold ACTIVE; real-data permission CLOSED; no ERP
vendor assumed; no binding commercial commitment anywhere in the
package; pilot duration conflict still open (founder decides).
