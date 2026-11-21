# PayableFix — Current-Workflow Questionnaire

**Scope:** the questions that establish how a prospect works today — asked
inside a discovery interview, scored afterwards. **Status:** 2026-11-22.
**Relationship to existing documents:** the validation kit interview guide
(`docs/validation/CUSTOMER_INTERVIEW_GUIDE.md`, §Current process and
workaround assessment; §Invoice volume and exception-frequency questions)
already asks the core workflow questions by role. This questionnaire is the
**structured capture form** for the answers: the same topics, organised so
the answers can be compared across prospects and fed into the ROI model
(`docs/commercial/ROI_TEMPLATE.md`) and the opportunity-cost assessment below.
Do not ask a question twice because it appears in two documents — ask once,
record once, in this form.

## Part A — Intake (how invoices arrive)

| # | Question | Answer (their words) |
|---|---|---|
| A1 | How do supplier invoices reach you — email, paper, portal, EDI, mixed? Proportions? | |
| A2 | How many supplier invoices per month (last 3 months, approximate)? | |
| A3 | How many suppliers? How many of them invoice against a PO? | |
| A4 | What proportion arrive as scanned paper vs PDF vs electronic? | |
| A5 | Who receives them first, and what do they do with them? | |

## Part B — Matching today (the work the product replaces)

| # | Question | Answer |
|---|---|---|
| B1 | How do you check an invoice against its PO today — system, spreadsheet, by eye? | |
| B2 | How do you check quantities against goods received (GRN / delivery note)? | |
| B3 | How do you check the price against the contract price? Is there a contract price list? | |
| B4 | How do you check tax and the invoice total? | |
| B5 | What happens when something does not match — who is told, how, and how long does it take to resolve? | |
| B6 | How do you spot a duplicate invoice today? Has one ever been paid twice? | |

## Part C — Exceptions (frequency and types)

| # | Question | Answer |
|---|---|---|
| C1 | How many exceptions per month (approximate)? Which types are most common — duplicate, price above PO/contract, PO not found, quantity mismatch, currency, missing information? | |
| C2 | Which exception type costs the most time? Which costs the most money? | |
| C3 | How long does the average exception take to resolve (minutes / hours / days)? | |
| C4 | Who resolves them — the clerk, the finance manager, the budget owner, the supplier? | |
| C5 | What happens to an exception nobody resolves — does it age, get paid anyway, get written off? | |

## Part D — Approval and payment today

| # | Question | Answer |
|---|---|---|
| D1 | Who approves an invoice for payment, and at what limit? Is there a second approver above a threshold? | |
| D2 | Is there segregation of duties — can the person who entered the invoice also approve it? | |
| D3 | How is the approval recorded — email, signature, system, nothing? Could you prove, a year later, who approved what and why? | |
| D4 | How are approved invoices posted to the ERP / accounts — manually, by import, by integration? Which ERP? | |
| D5 | What happens with a foreign-currency invoice today — who converts, at what rate, who approves? | |
| D6 | What happens with a zero or negative total (credit note)? | |

## Part E — Systems and data

| # | Question | Answer |
|---|---|---|
| E1 | Which ERP / accounting system do you use (name and version)? Who owns it internally? | |
| E2 | Do POs, GRNs, and contract prices live in that system, in spreadsheets, or on paper? How complete are they? | |
| E3 | What other tools touch invoices today (OCR, email, workflow)? What do they do well — and what falls through? | |
| E4 | Who in IT / security would need to approve a new tool, and what do they usually ask for? | |

## Opportunity-cost assessment (filled in after the interview, from Parts A–D)

Do not fill this in on the call. Use the prospect's own numbers — never ours.
If a number was not given, write "not given" — never invent it. Worked
formulas (in words) are in `docs/commercial/ROI_TEMPLATE.md`; this section is
the per-prospect capture.

| Input (their numbers only) | Value | Source (quote / question) |
|---|---|---|
| Invoices per month | | A2 |
| Exceptions per month | | C1 |
| Minutes to resolve one exception (average) | | C3 / B5 |
| Hours per month on exceptions (= exceptions × minutes ÷ 60) | | Calculated — show the arithmetic |
| Hourly cost of the person doing it (their figure, or "not given") | | Ask only if they offer it; never assume a salary |
| Monthly cost of exception handling (= hours × hourly cost) | | Calculated — show the arithmetic |
| Duplicate payments in the last 12 months (count + amounts, if they share them) | | B6 |
| Month-end delay caused by exceptions (days / hours) | | C5 / warm-up |
| Audit / compliance cost of the current process (if any — findings, rework) | | D3 |

**What this assessment does NOT prove:** it does not prove the product saves
that money. It proves what the problem costs today. The product's saving is a
separate claim that needs pilot evidence (see `PAID_PILOT_PREPARATION.md` —
success metrics are agreed before the pilot and measured during it). The ROI
template's worked example uses **illustrative numbers only** — never present
those numbers as a prospect's numbers.

## Red flags to note (not to argue about on the call)

- No POs / no GRNs / no contract prices (the product has nothing to match).
- Exceptions are "handled" by paying and sorting it out later (the control
  the product enforces is not valued).
- Nobody can say how many invoices or exceptions there are (volume fit cannot
  be assessed — score accordingly in `QUALIFICATION_SCORECARD.md`).
- The ERP is a system nobody internally owns (integration will stall).

## Related documents

- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` (role question sets).
- `docs/commercial/ROI_TEMPLATE.md` (formulas + illustrative worked example).
- `QUALIFICATION_SCORECARD.md`, `INTERVIEW_NOTES_TEMPLATE.md`,
  `EVIDENCE_TRACKER.md` (this folder).
