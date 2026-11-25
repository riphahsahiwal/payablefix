# PayableFix — Objection-Handling Guide (Discovery + Demo)

**Scope:** FR-13 (E-01). Consolidated objection responses for founder-led
discovery interviews and demos. **Status:** guide for the founder's use
on live calls — the founder answers; nothing here authorizes anyone else
to contact a prospect.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews conducted. No objection below has been
raised by a real prospect yet — these are prepared responses to objections
the kit anticipates (from `BUYING_PROCESS_AND_OBJECTIONS.md` Part 2,
`DISCOVERY_INTERVIEW_GUIDE.md`, `FIRST_PAYING_CUSTOMER_PLAN.md` §5.15).
Record the verbatim objection and the response actually given in the
interview notes template for every live occurrence.

## How to use this guide on a call

1. **Ask, don't argue.** Every response below starts with a question.
   The gap is the evidence; the objection is data, not resistance.
2. **Never promise what is not true.** The "never say" line under each
   objection is a hard rule. If you are unsure, say "I don't know — I'll
   confirm and come back to you" and record it as an open item.
3. **Escalate, don't improvise.** Anything marked **founder decision**
   (price, pilot terms, legal terms, ERP choice) is not decided on the
   call. Record it and answer after the call.
4. **The scan limitation is stated proactively** (O-5), before the
   prospect discovers it — never wait to be asked.

## The objections

### O-1 — "We already have an ERP / OCR tool."
- **Say:** "What does it do well — and what still falls through to manual
  work?" PayableFix is not generic invoice OCR — it is deterministic
  matching + human approval + audit trail. The gap between their tool and
  the manual exception work is the evidence.
- **Never say:** that their tool is bad, or that PayableFix replaces
  their ERP. It does not — there is no real ERP posting today (mock only).

### O-2 — "We do our matching by hand and it works."
- **Say:** "Walk me through the last month-end — how many invoices, how
  many exceptions, how long did the exceptions take?" Record their
  numbers (hours, duplicate payments, month-end delay). Do not supply
  numbers for them.
- **Never say:** a time-saving figure. No ROI number exists until their
  numbers are in the ROI template.

### O-3 — "We need ERP integration before we can try anything."
- **Say:** "Which system, and what would the pilot need to prove without
  it?" Record the system for the ERP tally (FR-12 input). The pilot runs
  on mock ERP unless a real adapter is agreed — say that plainly. If ERP
  integration is a precondition for them, they are not a first-pilot
  prospect; record it and move on.
- **Never say:** that an adapter exists, is quick, or is promised for
  their system. No real adapter exists; the scope is
  `E04_ADAPTER_IMPLEMENTATION_SCOPE.md` (scope only, not built).

### O-4 — "How secure is it? Where is our data?"
- **Say:** "Hosted on Netlify (web), Render (API, Oregon), Supabase
  (ap-southeast-1). Here is the procurement/security questionnaire with
  the honest answers." Use
  `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` — including
  §11, what we cannot answer yet. Do not improvise a security answer.
- **Never say:** SOC 2, ISO 27001, pen test, uptime SLA, or any
  certification. None exists. No DPA is in place with any subprocessor
  (FR-10 must resolve this before real data).
- **Escalate:** any security requirement the questionnaire cannot answer
  is recorded verbatim and answered after the call, not on it.

### O-5 — "What about scanned paper invoices?"
- **Say (proactively, before being asked):** "The hosted product reads
  text-layer PDFs only; hosted OCR is disabled. Scanned invoices need
  manual entry. Measured overbilling recall on scanned-style documents
  is well below the 0.95 gate — Tesseract 0.75, RapidOCR 0.5833 on the
  realistic scan set. The 1.0 figure is the text-layer synthetic figure."
  Then ask what proportion of their intake is scanned (questionnaire A4).
- **Never say:** that OCR "mostly works", that a scan "should be fine",
  or any OCR accuracy guarantee. If scanned paper is their main input,
  they are disqualified for the first pilot (disqualifier D8) — say so
  honestly rather than selling around it.

### O-6 — "Who approves, and can it pay automatically?"
- **Say:** "A human approves every exception — the system never approves
  on its own, and it never executes a payment. Approvals produce a mock
  ERP draft today, not a real posting." Segregation of duties: the
  approver is separate from the clerk; record how their approval works
  today.
- **Never say:** auto-approval, auto-posting, or payment execution.
  None exists and none is promised.

### O-7 — "What does it cost?"
- **Say:** "The pilot is a fixed fee for a fixed term, agreed per pilot
  after we understand the cost of the problem — I don't have a price to
  give you on this call." Then run pricing discovery phases 1–4
  (`PRICING_DISCOVERY.md`): cost of the problem first, what they pay
  today, budget and buying process, value anchors in their words. The
  pilot fee only after phases 1–4.
- **Never say:** any number — no price exists (FR-11). Do not quote the
  provisional PKR recommendation in `FR11_PRICING_APPROVAL_PACK.md` to
  a prospect: it is a founder hypothesis, not approved pricing. Do not
  anchor on the ROI template's illustrative worked example.

### O-8 — "Give us a free pilot and we'll try it."
- **Say:** "A paid pilot is how we both know it's worth doing — the fee
  is for a bounded pilot with success measures agreed in advance and a
  clean exit. What would make a pilot fee feel fair?" Record their answer.
- **Never say:** yes to a free pilot. Do not offer a free pilot to
  overcome an objection — pricing is a founder decision, and a free pilot
  removes the only honest signal of willingness to pay. Escalate to the
  founder if they insist; the answer is not decided on the call.

### O-9 — "What happens to our data when the pilot ends?"
- **Say:** "Deletion follows the agreed retention and deletion terms in
  the pilot agreement — the customer's call, recorded in writing. Audit
  events are append-only; the retention-vs-deletion position is set in
  the pilot terms before real data." Do not promise a deletion the
  retention decision forbids.
- **Never say:** "we delete everything immediately" or any deletion
  timeline. The retention figure (7-year placeholder) and the
  audit-vs-deletion option are for counsel (FR-10, Q4–Q5) — undecided.

### O-10 — "Can we see a reference customer?"
- **Say:** "No — there isn't one yet. You would be the first pilot
  customer, and the pilot is structured for that: bounded scope, agreed
  success measures, clean exit, and the terms above."
- **Never say:** any reference, testimonial, or implied existing customer.
  0 paying customers, 0 pilots signed. Do not soften this.

### O-11 — "Your demo numbers look too good."
- **Say:** "They're synthetic — 200/200 on the text-layer set, measured
  on fixtures, not real invoices. Real invoices will be messier, which is
  why the first 20 real invoices are a labelled measurement, not a
  promise." Point to the validation protocol's gates (recall ≥ 0.95,
  false auto-approval 0.0) and stop rules.
- **Never say:** that synthetic results predict their results, or blend
  synthetic and real numbers into one headline.

## After the call

- Record every objection verbatim + the response given in the interview
  notes template (§6, `INTERVIEW_NOTES_TEMPLATE.md`).
- Record any promise made ("I'll confirm…") as an open item with an
  owner (the founder) and a date — and close it before the next contact.
- If an objection recurs across interviews, add it here with the wording
  prospects actually used — do not rewrite the catalogue from memory.

## Related documents

- `docs/commercial/BUYING_PROCESS_AND_OBJECTIONS.md` (Part 2 catalogue,
  Part 3 trial acceptance criteria), `DISCOVERY_INTERVIEW_GUIDE.md`,
  `PROCUREMENT_SECURITY_QUESTIONNAIRE.md`, `VALUE_PROPOSITION.md`
- `docs/commercial/FR13_DISCOVERY_KIT_INDEX.md` (the kit this belongs to),
  `FR11_PRICING_APPROVAL_PACK.md`, `FR10_PILOT_TERMS_REVIEW_PACKAGE.md`
- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` §5.15
