# PayableFix — First Paying Customer Plan

**Scope:** the practical plan to move from synthetic demo to validated demand
and a paid pilot. **Status:** 2026-11-22. **Branch:**
`work/24pct-customer-readiness` (Final 24% program, workstream CUSTOMER,
§18 + §19).
**Wave 4 finalization (M8, FINALDOCS, 2026-11-24, `work/fr40-finaldocs`):**
this plan is finalized in place — 10-question discovery script (§5.13),
5-question validation script (§5.14), security-objection FAQ (§5.15),
buyer qualification checklist (§6.4), invoice-volume assumptions
(§B-19), in-plan onboarding checklist (§B-20), and the founder checklist
for the first five conversations (§13). No interview has been conducted;
no prospect has been contacted; the tracker stays EMPTY. Nothing in the
Wave 4 additions invents evidence, a price, or a commitment.
**Standing rule:** the founder leads prospect conversations personally. The
agent never conducts outreach, contacts a prospect, or interviews a customer.
Every outreach message in this document is a **DRAFT — NOT SENT**. No
outreach has been sent under this plan.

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

## 1. What this plan builds on (do not duplicate)

| Piece | Where it already lives | What this plan adds |
|---|---|---|
| Ideal customer profile (hypotheses) | `docs/validation/IDEAL_CUSTOMER_PROFILE.md` (`docs/validation-kit` branch) | §2 restates the profile in one page for the founder's use; the kit doc remains the source |
| Role question sets (clerk / manager / CFO) | `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` (same branch) | §5 gives the working question sets for the first 15 interviews; the kit guide remains the source |
| Outreach wording | `docs/validation/OUTREACH_MESSAGES.md` (same branch) | §4 gives the drafts for this program (first contact + pilot invitation); the kit is the approved wording source |
| Buyer hypotheses H-1–H-11 | `docs/commercial/BUYER_HYPOTHESES.md` (`docs/commercial-readiness` branch) | §8 maps each hypothesis to the interviews that test it |
| Qualification (must-haves / disqualifiers) | `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md` (same branch) | §6 applies it; the checklist remains the authority |
| Discovery call runbook | `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md` (P3, `work/27pct-p3-commercial` branch) | §5 follows its 20-minute structure |
| Recruitment criteria | `docs/commercial/RECRUITMENT_CRITERIA.md` (P3) | §3 applies it; not restated in full |
| Qualification scorecard (0–30) | `docs/commercial/QUALIFICATION_SCORECARD.md` (P3) | §6 uses its scoring; the scorecard remains the authority |
| Interview notes template | `docs/commercial/INTERVIEW_NOTES_TEMPLATE.md` (P3) | §10 uses it; not duplicated |
| Evidence tracker | `docs/commercial/EVIDENCE_TRACKER.md` (P3) | `CUSTOMER_VALIDATION_TRACKER.md` is this program's tracker; the two must agree (see §10) |
| Paid-pilot scope | `docs/commercial/PAID_PILOT_SCOPE.md` (`docs/commercial-readiness` branch) | Part II of this plan is the founder-ready pilot package built on it |
| Pilot preparation | `docs/commercial/PAID_PILOT_PREPARATION.md` (P3) | Part II §B-7 applies its preconditions; not repeated in full |
| Pricing discovery + models | `docs/commercial/PRICING_DISCOVERY.md`, `PRICING_MODELS_COMPARED.md` (commercial-readiness / P3) | Part II §B-12 restates the hypotheses; the discovery doc remains the process |
| ROI template | `docs/commercial/ROI_TEMPLATE.md` (`docs/commercial-readiness` branch) | Part II §B-13 reuses its formulas with a **different** synthetic example |
| Demo script (20 min) | `docs/validation/DEMO_SCRIPT.md`; `docs/demo/SALES_PACKAGE.md` (P3) | Part II §B-6 gives the condensed flow; the script remains the source |
| Security / legal pack | `docs/compliance/*` (P3) + `docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` (this workstream) | Part II §B-8 summarises the prerequisites; the compliance docs remain the source |

**Branch note (important for the coordinator):** the P3 commercial and
compliance files listed above live on `work/27pct-p3-commercial`
(and `rc/27pct-docs-candidate`). They are **not** on this branch's base
(`docs/master-completion-report` @ `9f695c8`), so this workstream did **not**
re-create them here — re-creating them would produce duplicate files at
integration. The new files from this workstream are listed in §11.

---

# PART I — CUSTOMER VALIDATION PLAN (§18)

## 2. Ideal customer profile (hypotheses — not facts)

Source: `docs/validation/IDEAL_CUSTOMER_PROFILE.md`. Every line below is a
hypothesis to be tested, not a fact about any real company.

### 2.1 The company

| Trait | Hypothesis |
|---|---|
| Size | 20–200 employees, or a finance team of 2–10 people. Below that, one person does everything and a tool is overhead. Above that, they usually already have an ERP module. |
| Buying pattern | Buys repeatedly from the same suppliers, **against purchase orders**. Without POs there is nothing to match against. |
| Invoice volume | **50–500 supplier invoices per month.** Below 50, the pain is small. Above 500, they need bulk automation we do not have. |
| Invoice format | Invoices arrive by email or PDF. Paper-only companies need scanning first, which we do not sell. |
| Geography | **Pakistan first**, then similar markets. The product's money is in PKR and local interviews are reachable. A starting point, not a limit. |
| Industry | Any industry that buys goods against POs — manufacturing, distribution, retail, construction supply, hospitality procurement. The pain is in the process, not the industry. |

### 2.2 Priority segments (test in this order)

1. **Manufacturers** — hypotheses H-1 (manual PO/delivery-note checking),
   H-2 (raw-material price drift), H-3 (month-end is the pain point).
2. **Wholesalers** — H-4 (duplicates are frequent), H-5 (volume, not
   complexity, is the problem).
3. **Distributors** — H-6 (goods-receipt gap), H-7 (audit trail matters
   most).

### 2.3 The people

| Role | Why they matter | What they evidence |
|---|---|---|
| **AP clerk / AP staff** (champion) | Lives with exceptions daily | Frequency, workaround pain, current process, volume |
| **Finance manager / Head of AP / Controller** (buyer or buyer-adjacent) | Feels the cost, owns the process | Severity in time/money, budget signal, trial criteria |
| **CFO / budget owner** (buyer) | Holds the budget | Buying authority, purchasing timeline, willingness to pay |

Hypothesis H-8: the clerk is the champion, the finance manager or CFO is
the buyer. A pilot needs **both** roles reachable, not one.

### 2.4 Anti-profile — who is NOT a customer

- No PO-based buying (pure expense / ad-hoc purchasing).
- A handful of invoices a month.
- Paper-only invoicing.
- No separate approver and no interest in segregation of duties.
- Anyone recruited with a promise of a free product, a payment, or a discount
  (biases answers and creates a commitment that does not exist).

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

**Stop rule per segment:** two consecutive interviews in a segment that
produce no evidence of the problem (no exceptions, no cost, no urgency) is a
finding **against** the segment — stop recruiting there; do not keep looking
for a friendlier interviewee.

**Sourcing (founder only):** the founder's own network and conversations.
No bought lists, no scraped contacts, no mass outreach. No agent outreach,
ever.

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

**Rules for every message:** one follow-up nudge at most; never a second.
Never contact a prospect the agent recruited. Never count a reply as
evidence of demand — only a completed, noted interview counts.

## 5. Interview questions

**Runbook:** `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md` (P3) — 20-minute
structure: opening + consent 2 min, warm-up 3 min, role questions 8 min,
problem severity 3 min, current process + volume 2 min, buying process 2 min
(only if the problem is real), close. Full role question sets:
`docs/validation/CUSTOMER_INTERVIEW_GUIDE.md`. The sets below are the
working sets for this program.

**Interviewer rules (load-bearing):** ask open questions; do not pitch; do
not correct the interviewee's process; do not quote a price; do not promise
a feature; write down their words, not your paraphrase; if they describe a
problem the product does not solve, write that down too.

### 5.1 Opening + consent (read or paraphrase — do not skip)

> "Thank you for the time. This is a discovery conversation, not a sales
> call — I want to understand how you handle supplier invoices today. May I
> take notes? [If recording: may I record, and is it all right if I use
> anonymised notes to improve the product?] You can stop or skip any
> question. Nothing you say will be quoted publicly or attributed to you or
> your company without your explicit permission."

### 5.2 Warm-up (all roles, 3 minutes)

1. "What is your role, and what does a typical month look like for you?"
2. "How big is the team that touches supplier invoices?"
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

### 5.7 Current-process mapping questions

1. "Map the journey of one invoice for me: arrival → check → exception →
   decision → payment. Who touches it at each step?"
2. "Where does it wait? What is the slowest step?"
3. "What tools do you use today — spreadsheets, email, your ERP, paper?"
4. "What does a 'good month' look like, and what does a bad one look like?"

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

### 5.10 Security concerns (ask; do not answer with promises)

1. "What would your security review need to see before we touched real
   invoices?"
2. "Is there data we must never receive — and where must your data stay?"
3. "Who would need to approve data sharing, and what does that process look
   like?"
4. "Has a vendor's security ever blocked a purchase for you? What happened?"

Record the exact requirement. Do not promise it on the call. Honest answers
are in `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md` (P3).

### 5.11 Buying authority, purchasing timeline, trial criteria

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

### 5.12 Willingness-to-pay questions (only after phases 1–4 of pricing discovery)

Pricing discovery process: `docs/commercial/PRICING_DISCOVERY.md` — cost of
the problem first, what they pay today, budget, value anchors, pilot fee
only after phases 1–4. **Never ask "what would you pay?" before the cost of
the problem is established.**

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

### 5.13 Ten-question discovery script (M8, Wave 4 — use in this order)

**Use when:** a first discovery conversation has to fit in 20 minutes and
the role sets in §5.3–§5.5 cannot all be run. These ten questions are drawn
verbatim from the role sets above — no new question is introduced here. Ask
in order; do not pitch; do not quote a price; write down their words.

1. "Walk me through the last supplier invoice that caused trouble — what happened?" (§5.2)
2. "How does an invoice reach you, and what do you check first?" (§5.3)
3. "How do you check an invoice against the purchase order? Against the goods-received note? Against the contract price?" (§5.3)
4. "What goes wrong most often — duplicates, price above PO/contract, quantity mismatch, PO not found, tax/total wrong, currency?" (§5.3)
5. "Tell me about the last duplicate invoice you caught — or one that got through. What happened next?" (§5.3)
6. "When something doesn't match, what do you do — who do you chase, and how long does it take?" (§5.3)
7. "What does an exception cost you — in staff time, in late payments, in money paid wrongly?" (§5.4)
8. "Have you ever paid a duplicate or an overpriced invoice? What did it cost, and what changed afterwards?" (§5.4)
9. "Who can approve what — are there approval limits? Can someone approve their own work?" (§5.4)
10. "What would need to be true for you to try a tool on real invoices for a few weeks?" (§5.4)

**Close (do not skip):** "Thank you — is there anything about how invoices
work here that I haven't asked and should know?" Then score within 24 hours
(§6) and file the notes template (§10). A "no problem found" answer to
questions 1–9 is evidence — record it, do not re-ask the question a
different way to get a better answer.

### 5.14 Five-question validation script (M8, Wave 4 — follow-up interviews)

**Use when:** a prospect scored 16–30 and returns for a follow-up (the 5
validation interviews). Each question tests one hypothesis from §8. Ask in
order; record verbatim answers; score against §6.

1. "Since we last spoke, has the invoice problem happened again — what did it cost this time?" (Tests: the problem recurs and has a nameable cost — hypotheses H-1/H-2.)
2. "If the product flagged exactly the exceptions you described — duplicates, overbilling, quantity mismatches — and nothing else, would your team use it every day?" (Tests: the four-leg match is the right scope — no feature is missing that would block daily use.)
3. "Who would need to approve a bounded paid pilot, and what would they need to see first?" (Tests: the buyer is reachable and the approval path is real — hypothesis H-6.)
4. "What security or data-protection requirement would stop a pilot if we could not meet it?" (Tests: the security prerequisites in B-8 are satisfiable or explicitly accepted as gaps.)
5. "If the pilot measures what you agreed (B-9) and meets them, would you convert to a paid subscription at the fee we agree — yes, no, or what would change your mind?" (Tests: conversion is real, not polite interest. A "yes" here is still not willingness to pay — only a signed agreement + paid fee is.)

**Validation rule:** an interview validates a hypothesis only when the
answer contains a specific fact (a number, a name, a date, a named
requirement). "Sounds good" validates nothing.

### 5.15 Security-objection FAQ (M8, Wave 4 — short honest answers)

**Source:** `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md` (P3) is the
full FAQ; the answers below are the short versions for a first
conversation. **Never promise a control that does not exist.** If the
prospect's requirement is not met, say so and record it as a gap (B-8).

| Objection | Honest short answer |
|---|---|
| "Where is our data stored, and who can see it?" | Supabase (PostgreSQL) + Render + Netlify, free tiers, region `ap-southeast-1`. Data is tenant-isolated (FORCE RLS, tested); only your tenant's users see your tenant's data. No human at PayableFix reads invoice content. |
| "Do you have a DPA / privacy terms?" | Drafts exist (DPA, privacy, retention, deletion) — none is agreed yet. They must be agreed before any real data (gate C-4), with counsel review (FR-10). |
| "What happens to our data if the pilot ends?" | Returned (CSV export, 10,000-row cap) and/or deleted at exit per the agreed terms (B-15/B-16). Nothing is kept by default. |
| "Is there a backup? What if the database is lost?" | **No hosted backup exists today** (gate G-3, FR-01 open). Local backup/restore drills pass on synthetic data only. A real-data pilot cannot start until the hosted backup gate is met — say this plainly. |
| "Who approves payments — can the tool pay an invoice by itself?" | Never. The tool flags exceptions and explains them; a human approver decides every exception. No payment execution, no auto-posting to your ERP without human approval, ever. |
| "Can someone approve their own work?" | No — separation of duties is enforced (an approver cannot approve their own upload). The admin role is broad (FR-38 open); no Admin membership is created until that is decided. |
| "Do you use our invoices to train AI?" | No. The LLM explains exceptions; it never decides approval, amounts, or permissions, has no write tools, and no document text is logged. The pilot runs with the LLM disabled if you prefer (`LLM_PROVIDER=none` is a supported mode). |
| "What about scanned invoices / OCR?" | The pilot is text-layer-only (FR-26): text PDFs extract; scanned images extract nothing on hosted. Say this before the pilot, not during it. |
| "How do we know approvals are recorded?" | Every state change writes a hash-chained audit event in the same transaction; the chain is verifiable (weekly verification, PASS on synthetic data). Audit events are append-only. |
| "What ERP do you integrate with?" | None in the default pilot scope. Reference data (POs, GRNs, contract prices) is loaded by import; posting to an ERP is human-approved only. The first target ERP is chosen from interview evidence (FR-12) — no vendor is assumed. |

## 6. Qualification criteria + problem-severity scores

**Authority:** `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md`
(must-haves / nice-to-haves / disqualifiers) and
`docs/commercial/QUALIFICATION_SCORECARD.md` (P3, scoring 0–3 per dimension,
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
interesting" has been scored wrong — re-score with evidence only.

### 6.4 Buyer qualification checklist (M8, Wave 4 — compact, per prospect)

**Authority:** `docs/commercial/PROSPECT_QUALIFICATION_CHECKLIST.md`
(P3) remains the authority; this checklist is the one-page working
version for the founder's use. All boxes must be true for a pilot
invitation (B-7); a failed disqualifier ends the prospect regardless
of score.

- [ ] **Named buyer:** a finance manager / CFO is identified, reachable, and engaged (not "someone in finance").
- [ ] **Named problem:** the prospect described a specific recent invoice problem in their own words, with a cost or a delay attached.
- [ ] **Volume fit:** 50–500 invoices/month with a meaningful exception rate (see §B-19 for the assumption and its limits).
- [ ] **Reference data exists:** POs + GRNs exist; contract prices maintained or patchy-but-named (scorecard dimension 5 ≥ 2).
- [ ] **Budget signal:** a budget line, or a named amount paid today for the manual work.
- [ ] **Buying path named:** who approves a pilot fee, and what they need to see first.
- [ ] **Security requirements named:** stated explicitly; satisfiable, or explicitly accepted as gaps (B-8).
- [ ] **No disqualifier:** none of the P3 checklist's disqualifiers applies (e.g. no POs at all, no buyer reachable, security review would block outright).
- [ ] **Score recorded:** total /30 + problem-severity /9, scored within 24 hours, with verbatim evidence quoted in the notes template.

## 7. What counts as validation (decision framework)

Source: `docs/validation/VALIDATION_SCORECARD.md` (decision framework) and
`docs/validation/PAID_PILOT_CRITERIA.md` (eight questions a paid pilot must
answer: problem frequency; financial cost and time spent; current
alternatives; urgency; buyer and purchasing authority; budget availability;
security and integration requirements; willingness to discuss a paid pilot).

| Outcome | Condition |
|---|---|
| **Continue — build the paid pilot** | At least one prospect at 24–30 with no disqualifier, named buyer, named budget signal, and the §9 gates met |
| **Narrow the customer segment** | One segment scores 7–9 severity repeatedly while others score 0–3 |
| **Improve a specific workflow** | Interviews agree on a missing workflow (e.g. a specific exception type) — record it; do not build it into the pilot scope silently |
| **Reconsider the value proposition** | Interviews show the problem is real but our framing is wrong (e.g. they care about audit, not speed) |
| **Stop / do not pilot** | Two consecutive interviews per segment with no felt problem, or no prospect above 16/30 after 10 discovery interviews |

**The framework does not decide:** the price, the first ERP, the currency
policy, or the credit-note workflow. Those are founder decisions (§9).

## 8. Hypotheses under test

From `docs/commercial/BUYER_HYPOTHESES.md` (H-1–H-11) and the ICP (§2).
Status of every hypothesis today: **untested — 0 interviews**.

| # | Hypothesis | Tested by interviews |
|---|---|---|
| H-1 | Manufacturers check invoices against POs and delivery notes by hand | 1–2 |
| H-2 | Raw-material price drift is a recurring exception (manufacturers) | 1–2 |
| H-3 | Month-end is the pain point, not the individual invoice | 1–2, 7–8 |
| H-4 | Wholesalers see duplicate invoices often | 3–4 |
| H-5 | Volume, not complexity, is the wholesaler's problem | 3–4 |
| H-6 | Distributors have the goods-receipt gap | 5–6 |
| H-7 | Distributors care most about the audit trail | 5–6 |
| H-8 | The clerk is the champion, the finance manager/CFO is the buyer | 7–10 |
| H-9 | (ICP) 50–500 invoices/month is where the pain justifies a tool | All |
| H-10 | (ICP) PO-based buying is the qualifying condition | All |
| H-11 | Teams can describe the cost of the problem in time or money | 7–10 |

Record held / broke / no evidence per hypothesis in
`CUSTOMER_VALIDATION_TRACKER.md` after each interview. If an interview
contradicts a hypothesis, note which one and how — do not quietly drop it.

## 9. Gates that must be met before any pilot is proposed

From `docs/commercial/PAID_PILOT_PREPARATION.md` §0 (P3). A pilot proposed
before these are met is a promise the product cannot keep.

| # | Gate | State today (2026-11-22) |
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

## 10. Interview evidence template + recording rules

**Template:** `docs/commercial/INTERVIEW_NOTES_TEMPLATE.md` (P3) — one copy
per interviewee, completed within 24 hours. **Tracker:**
`CUSTOMER_VALIDATION_TRACKER.md` (this folder) — one row per prospect, with
evidence quoted, not summarised into enthusiasm. The P3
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
| ERP / tools in use | Named by them |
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
companion is `docs/commercial/PAID_PILOT_PREPARATION.md` (P3); onboarding
runbook is `docs/commercial/ONBOARDING_CHECKLIST.md`.

## B-1. Pilot overview (DRAFT)

A bounded, paid, first-customer pilot: one customer organisation, one tenant,
a fixed set of users, a fixed invoice volume and period, success measures
agreed **before** the pilot starts, and a clean exit agreed in advance. The
pilot answers the eight questions in `docs/validation/PAID_PILOT_CRITERIA.md`
— above all: is the problem frequent and costly, is there a buyer and a
budget, and will the customer pay for the pilot and then for the product.

**Recommended duration (DRAFT): 6–8 weeks** (covers at least one month-end).
4 weeks is too short to see month-end; 12 weeks risks attention fade and
scope creep. Duration is agreed before the pilot starts and is not extended
silently — an extension is a new agreement.

**Recommended shape (DRAFT):** synthetic data first, then the customer's real
invoices **only** once every gate in §9 is met. No real data before the gates.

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

## B-4. Current supported features (verified state, 2026-11-22)

| Feature | State |
|---|---|
| Deterministic four-leg match (PO, GRN, contract price, tax/total) | Supported — deterministic code decides |
| AI explanation of exceptions | Supported — AI reads and explains; LLM never decides approval, amounts, or permissions; hosted config runs with `LLM_PROVIDER=none` (no invoice data sent to any LLM provider) |
| Human approval with reason + approval limits | Supported (demo limit PKR 500,000 is the demo's limit, not a customer's — the pilot limit is agreed per pilot) |
| Segregation of duties | Supported — approver cannot decide their own upload |
| Hash-chained audit trail + verification | Supported — weekly verification PASS on the demo (81 events, 2026-11-18); audit completeness target 100% |
| Tenant isolation (RLS, app role) | Implemented + tested; verified per new tenant before data loads |
| Invoice upload (PDF) + extraction | Supported locally (RapidOCR verified; Tesseract evaluated); **hosted OCR is NOT enabled** |
| Mock ERP posting | Supported — records a posting, never calls an external system |
| CSV export (10,000-row cap) | Supported — noted as the data-return format at exit |

## B-5. Current UNSUPPORTED features (state these honestly — do not hide them)

| Feature | State |
|---|---|
| **Real ERP integration** | **Not supported.** Mock ERP adapter only; no real ERP is connected. No vendor is assumed; the first target ERP is chosen from interview evidence (gate C-6). |
| **Hosted OCR** | **Not enabled.** OCR is verified locally only. |
| **Hosted backup / restore** | **Does not exist.** No backup of hosted data; no restore ever performed against the hosted project. RPO 24h / RTO 48h are provisional planning targets, not guarantees. Gate G-3 unmet. |
| **Credit-note workflow** | **Not supported.** No credit-note workflow is specified or built. Founder decision C-2 open. |
| **Currency policy / non-PKR invoices** | **Undecided.** The product refuses non-PKR invoices today; the currency policy is a founder decision (C-1) and is not set. |
| **Correction of approved invoices** | **Not supported (OPEN-1, Option A).** Approved invoices are terminal: an approved invoice cannot be corrected in the product. A genuine-correction workflow does not exist; if the customer needs one, it is a product decision, not a pilot workaround. |
| **MFA / SSO / JWT revocation** | **Not supported.** None exists; stated as a gap in the pilot agreement. |
| **Subprocessor DPAs** | **None in place** with Netlify, Render, Supabase, or GitHub. To be obtained or explicitly accepted on advice before real data (gate C-4). |
| **Certifications / pen test** | **None.** No SOC 2, no ISO 27001, no penetration test, no security audit. Do not claim any certification. |
| **Uptime SLA** | **None can be promised.** Hosting is on free tiers (Netlify / Render / Supabase); the demo sleeps after ~15 minutes idle. |
| **Payment execution / auto-posting / auto-approval** | **Not supported by design.** Nothing posts or pays without human approval. This is a product rule, not a gap. |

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
`docs/demo/SALES_PACKAGE.md` (P3).

## B-7. Pilot eligibility checklist (DRAFT — all must be true)

- [ ] Prospect scored 24–30 with no disqualifier (scorecard + checklist).
- [ ] Named buyer (finance manager / CFO) reachable and engaged.
- [ ] Named budget signal (a budget line, or a named amount paid today).
- [ ] PO-based buying; POs + GRNs exist; contract prices maintained or
      patchy-but-named (scorecard dimension 5 ≥ 2).
- [ ] 50–500 invoices/month with a meaningful exception rate.
- [ ] Security requirements named and satisfiable, or explicitly accepted as
      gaps (see B-8).
- [ ] All §9 gates met, or the specific unmet gate explicitly accepted by
      the founder, recorded, and disclosed to the prospect.
- [ ] Pilot success measures drafted for the prospect to agree — not imposed.

## B-8. Data requirements, security prerequisites, ERP integration requirements (DRAFT)

**Data requirements (per pilot, fill in):** which period, how many invoices,
which suppliers; POs, GRNs, and contract prices loaded and verified complete
enough to match against (incomplete reference data is recorded as a pilot
risk, not hidden); invoice files as PDF; a named data contact on the customer
side; data returned (CSV export, 10,000-row cap) and/or deleted at exit per
the agreed terms.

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

Full answers: `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md` (P3);
short answers: `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`;
addendum: `docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` (this
workstream).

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

**Acceptance rule (DRAFT):** the pilot is accepted if the agreed measures
meet the agreed thresholds. A pilot that "felt good" but measured nothing is
not accepted. A pilot that misses its measures is a finding — record it, do
not redefine the measures afterwards.

## B-10. Timeline proposal (DRAFT)

| Week | Activity |
|---|---|
| −2 to 0 | Proposal agreed; gates verified; DPA/terms agreed; tenant created and isolated; users created with agreed roles and limits; reference data loaded and verified; training delivered (clerk + approver separately) |
| 1 | Go-live on pilot data; first weekly check-in |
| 2–5 | Live operation; weekly check-ins (measures reviewed each week); audit-chain verification weekly |
| 6 | First month-end inside the pilot (standard 6–8 week pilot); month-end effect measured (M-6) |
| 7–8 | Close-out: measures judged against the agreed criteria; conversion or exit executed (§B-14, §B-15) |

Onboarding runbook: `docs/commercial/ONBOARDING_CHECKLIST.md` (Parts A–F).
Security slice: `docs/compliance/CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md`
(this workstream).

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
| Reference data incomplete (POs/GRNs/contract prices patchy) | False exceptions; low trust | Verify completeness before go-live; record gaps as pilot risks |
| Hosted backup not yet drilled | Customer data lost if the hosted project is lost | No real data until gate G-3 is met and drilled |
| Free-tier hosting (sleep, limits, no SLA) | Demo/API unavailable at a bad moment; no uptime promise | State plainly; keep the demo awake before calls; no SLA in the agreement |
| OCR quality on the customer's real invoices | Extraction errors; false exceptions | Synthetic data first; measure M-4 (false flags) during the pilot |
| Approved invoices are terminal (OPEN-1, Option A) | A genuine correction after approval has no product path | Disclose in the agreement; a correction workflow is a product decision, not a pilot workaround |
| No MFA/SSO; no subprocessor DPAs yet | Security review may block or slow the pilot | Name the gaps in the agreement; obtain DPAs or explicit acceptance before real data |
| Scope creep (pilot becomes the product) | 12-week drift; unpaid build work | Fixed duration; extension is a new agreement with the same (or newly agreed) criteria |
| Single-person dependency (founder-led everything) | Delays if the founder is unavailable | Weekly check-in cadence agreed in advance; named fallback contact |

## B-13. Pricing hypotheses + ROI calculator (HYPOTHESES — no price exists)

**Pricing hypotheses (to be tested in discovery — not facts).** Source:
`docs/commercial/PRICING_MODELS_COMPARED.md` (P3).

| # | Hypothesis | How it gets tested |
|---|---|---|
| PH-1 | The buyer pays for time saved on exceptions, not for invoices processed | Discovery: what does the manual work cost today (hours × hourly cost, duplicate payments, month-end delay)? |
| PH-2 | A small finance team will pay a flat monthly fee more readily than a per-invoice fee (predictability beats precision at small volume) | Discovery: budget shape — flat subscriptions or per-unit costs? |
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

| # | Input |
|---|---|
| I1 | Invoices per month |
| I2 | Invoices per month needing investigation |
| I3 | Staff hours per month checking and chasing |
| I4 | Fully loaded hourly cost (their figure) |
| I5 | Duplicate payments in the last year (count × amount each) |
| I6 | Price-above-contract overpayments in the last year |
| I7 | Lost early-payment discounts in the last year |
| I8 | Current tools cost per month |
| I9 | Finance-manager hours per month on invoice problems |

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

**What this example does not prove:** that any real company saves anything;
that the product catches any particular error; or that a price is justified.
It proves only the arithmetic.

## B-14. Trial-to-paid conversion criteria (DRAFT)

Conversion terms (fee, term, what is included) are written into the pilot
agreement **before** the pilot — they are not negotiated for the first time
at the end of it.

| Condition | Result |
|---|---|
| Pilot accepted (measures in B-9 met) | Convert to the agreed recurring model (recommended: per-organisation flat fee); data stays; onboarding continues |
| Pilot not accepted (measures missed) | Prospect may walk away with no further fee; founder and prospect agree in writing what was learned — the miss is a finding, not a dispute |
| Pilot stopped early (by either side) | Either side may stop with written notice (period agreed in advance, e.g. one week). Fees already paid are not refunded unless the pilot agreement says so — the refund position is agreed before the pilot, not at the exit |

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
  `TERMS_OF_SERVICE_ISSUES.md` (P3). **All legal documents are drafts
  requiring review. No legal document in this package is final.**

## B-16. Pilot termination conditions (DRAFT)

| Outcome | What happens |
|---|---|
| Pilot accepted (measures met) | Convert to the agreed recurring model; data stays; onboarding continues. |
| Pilot not accepted (measures missed) | Prospect may walk away with no further fee; learning recorded in writing. |
| Pilot stopped early (by either side) | Written notice (period agreed in advance, e.g. one week); refund position as agreed before the pilot. |
| Data at exit (any outcome) | Customer data returned (CSV export, 10,000-row cap noted) and/or deleted per the agreed retention/deletion terms. Audit events are preserved unless a separately authorised deletion is agreed (see `docs/compliance/RETENTION_POLICY_PROPOSAL.md`). The customer is told what was deleted, when, and what was kept (and why). The exit is recorded. |
| Termination for cause (e.g. data misuse, non-payment, security incident) | Terms to be set in the pilot agreement on professional advice; not defined here. |

## B-17. Support procedure (DRAFT)

| Item | Arrangement (DRAFT) |
|---|---|
| Support contact | Founder (named email/phone in the agreement). No support desk exists. |
| Support hours | Agreed per pilot; no 24/7 support is offered. |
| Response to a blocking problem | Founder-led; incident process in `docs/compliance/INCIDENT_RESPONSE_PLAN.md` (P3) + `docs/operations/INCIDENT_RUNBOOK.md`. Notification terms as agreed in B-15. |
| Response to a product question | Weekly check-in, or async by email; questions logged and answered in writing. |
| Bugs / wrong matches | Reported with the invoice + exception reference; investigated against the deterministic match (not the AI explanation — the explanation is not the decision). |
| Feature requests during the pilot | Recorded; not built during the pilot unless the founder agrees in writing. The pilot scope is fixed. |
| What support does NOT include | ERP integration work beyond the agreed scope; data recovery (no hosted backup exists until gate G-3 is met); any SLA or uptime guarantee. |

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

## B-19. Invoice-volume assumptions (M8, Wave 4 — labelled, not measured)

**These are planning assumptions, not findings. No interview has tested
them; the first interviews may break them.**

| Assumption | Value | Why it is assumed | What breaks it |
|---|---|---|---|
| Pilot prospect volume | **50–500 invoices/month** | Below 50, the exception volume is too small to measure a month-end effect (M-6); above 500, the pilot's manual reference-data loading does not scale. | A prospect below 50 with a severe duplicate problem is still a valid pilot (measure exceptions, not volume); a prospect above 500 needs a loading plan agreed in advance. |
| Exception rate | **Meaningful but unquantified** — the prospect must be able to name recent exceptions (duplicates, overbilling, quantity mismatches) | The product's value is exception handling; a prospect with no exceptions has no problem to solve. | A prospect who cannot recall a single exception is disqualified for now (§6.2: 0–3 severity). |
| Month-end concentration | Exceptions pile up at month-end (the pilot must cover at least one month-end — hence 6–8 weeks) | §5.3 question 7 ("What happens at month-end?") tests this in every interview. | A prospect with flat-through-the-month volume still pilots fine; the duration stays 6–8 weeks for the close-out measurement. |
| Reference-data completeness | POs + GRNs exist; contract prices maintained or patchy-but-named | Without POs/GRNs the four-leg match has nothing to match against (scorecard dimension 5). | Incomplete reference data is recorded as a pilot risk, not hidden (B-8); a prospect with no POs at all is disqualified. |

**Do not quote these numbers to a prospect as facts about their business.**
They are the founder's planning ranges; the prospect's real numbers come
from their answers (§5.8) and are recorded in the tracker.

## B-20. Onboarding checklist (M8, Wave 4 — in-plan summary)

**Authority:** `docs/commercial/ONBOARDING_CHECKLIST.md` (Parts A–F, P3)
is the full runbook; `docs/compliance/CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md`
is the security slice. This is the one-page working version. **No step
runs until the §9 gates for it are met — the hard real-data stop is
Stage 3.**

- [ ] **Agreement:** pilot agreement signed (scope B-3, duration B-10, fee set by the founder, success measures B-9 agreed, exit terms B-14/B-16, data terms B-15).
- [ ] **Gates verified:** DPA/terms agreed (C-4); hosted backup drill passed (G-3); hosted session-expiry verified (G-4); hold-lift decision recorded (G-5, FR-05).
- [ ] **Tenant:** new tenant created and isolated; tenant-isolation verified for the new tenant before data loads.
- [ ] **Users:** users created with agreed roles and limits; approver limits set (PKR 500,000 default unless agreed otherwise); SoD verified (approver cannot approve own upload).
- [ ] **Reference data:** POs, GRNs, contract prices loaded and verified complete enough to match against; gaps recorded as pilot risks.
- [ ] **Training:** clerk + approver trained separately (demo script B-6, synthetic data first); the unsupported features (B-5) disclosed in training, not discovered live.
- [ ] **Go-live:** first weekly check-in booked; measures baseline recorded (their current exception-handling time, their current month-end delay).
- [ ] **Weekly rhythm:** check-in + audit-chain verification weekly; measures reviewed each week; issues logged in writing.
- [ ] **Close-out:** measures judged against the agreed criteria (B-9); conversion or exit executed (B-14); data returned/deleted per the agreement.

---

## 11. Files created by this workstream + related documents

**New in this workstream (branch `work/24pct-customer-readiness`):**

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

**Reused, not duplicated:** P3 commercial kit (9 docs) and compliance kit
(18 docs) on `work/27pct-p3-commercial`; validation kit on
`docs/validation-kit`; commercial-readiness kit on
`docs/commercial-readiness`. See §1 for the map.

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

**Wave 4 (M8, 2026-11-24):** the plan is finalized as above (§5.13–§5.15,
§6.4, §B-19, §B-20, §13). The open items above are unchanged — none was
decided in Wave 4. The tracker (`CUSTOMER_VALIDATION_TRACKER.md`) stays
EMPTY: 0 interviews, 0 contacts, 0 commitments.

---

## 13. Founder checklist — first five conversations (M8, Wave 4)

**Use this before each of the first five discovery interviews. The
founder leads every conversation personally; the agent never contacts
a prospect. Interviews can begin before the production release — the
product is honestly described as a synthetic-data pilot, and no real
invoice onboarding is available or implied.**

### Before the conversation

- [ ] Prospect chosen from the recruitment criteria (§3) — role, segment, and volume fit checked, not guessed.
- [ ] Outreach sent is one of the §4 drafts, unedited except for the prospect's name/role/company — no price, no promise, no feature quoted.
- [ ] The 10-question script (§5.13) is printed/open; the notes template (`docs/commercial/INTERVIEW_NOTES_TEMPLATE.md`) is ready.
- [ ] Consent wording (§5.1) is ready to read or paraphrase — do not skip it.
- [ ] Nothing about the product's readiness is overstated: hosted backup does not exist, OCR is text-layer-only, no real ERP integration, no price exists.

### During the conversation

- [ ] Asked the ten questions in order; did not pitch; did not correct their process; did not quote a price; did not promise a feature.
- [ ] Wrote down their words, not paraphrases — including any problem the product does not solve.
- [ ] Asked the security question (§5.14 Q4 / §5.10) and recorded the requirement verbatim — did not answer with a promise.
- [ ] Closed with the open question (§5.13 close) and thanked them; confirmed whether anonymised notes may be used.

### Within 24 hours

- [ ] Notes filed in the template; score completed (§6: total /30 + severity /9) using their words only.
- [ ] One row added to `CUSTOMER_VALIDATION_TRACKER.md` (§1–§2) — including "no problem found" rows. The P3 evidence tracker updated to agree.
- [ ] Hypothesis outcomes recorded (§8: Held / Broke — with the verbatim evidence, not a summary).
- [ ] Decision logged (§4 of the tracker): next step for this prospect (follow-up / pilot preparation / keep / move on) with the reason.
- [ ] If this was conversation 1–5: after the fifth, re-read §7 (what counts as validation) before deciding whether the segment hypothesis holds — five conversations are the first checkpoint, not a verdict.
