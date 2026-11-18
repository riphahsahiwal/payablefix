# PayableFix — Buyer Hypotheses

**Status: HYPOTHESES ONLY. Every statement below is a guess to be
tested in interviews. Nothing here is a fact about any real company
or market. Each hypothesis names the evidence that would confirm or
refute it, and the interview question that tests it. If the
interviews say otherwise, the hypothesis is wrong and must be
rewritten.**

## How to read this document

- **HYPOTHESIS** — a statement we believe but have not proven.
- **Why we believe it** — the product capability or reasoning
  behind the guess. This is not evidence.
- **Confirms it** — what a prospect would have to say or show.
- **Refutes it** — what would prove the hypothesis wrong.
- **Tested by** — the question in
  `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` (branch
  `docs/validation-kit`) that asks about it.

The interview guide's severity table (frequency, cost, pain,
workaround burden, urgency — each scored 1–3) is the scoring tool
for these hypotheses. A hypothesis is confirmed only by what
prospects say in their own words, with a named incident and a named
cost where the hypothesis claims one exists.

---

## Manufacturers

### H-1 — Manufacturers check invoices against purchase orders and delivery notes by hand

- **HYPOTHESIS:** In a manufacturing company of 20–200 people, the
  AP clerk compares each supplier invoice against the purchase order
  and the goods receipt note manually, in email or a spreadsheet,
  because the accounting package does not do the three-way match.
- **Why we believe it:** PayableFix's core feature is exactly that
  three-way match, and the product was built on the assumption that
  the check is manual. That assumption is unproven.
- **Confirms it:** A clerk walks through their last invoice and
  describes comparing it to a PO and a delivery note by hand.
- **Refutes it:** Most manufacturers interviewed already have an
  ERP or accounting module that does the match, or buy without POs.
- **Tested by:** Clerk set — "Walk me through the last supplier
  invoice you handled" and "How do you check that an invoice is
  correct?"

### H-2 — Raw-material price drift is a recurring exception

- **HYPOTHESIS:** Manufacturers regularly receive invoices priced
  above the agreed contract price (raw-material prices move, and
  suppliers invoice the new price before a new contract is agreed),
  and these are the exceptions that cost the most when missed.
- **Why we believe it:** The product has a contract-price check and
  a PRICE_ABOVE_PO reason code, and the seed data includes such a
  case. The seed data is invented; it proves the code path, not the
  market.
- **Confirms it:** A finance manager names a price-above-contract
  incident in the last year, with an amount.
- **Refutes it:** Prospects say prices are fixed per order and this
  almost never happens, or that the purchasing team catches it
  before finance sees it.
- **Tested by:** Finance Manager set — "Tell me about the most
  expensive invoice mistake in the last year."

### H-3 — Month-end is the pain point, not the individual invoice

- **HYPOTHESIS:** For manufacturers, the cost of invoice problems
  shows up at month-end — unresolved invoices delay the close, and
  the finance manager spends days chasing missing POs and delivery
  notes.
- **Why we believe it:** The product's exception queue is designed
  as "the work for today", and month-end delay is the most commonly
  cited AP pain in general accounts-payable writing. General writing
  is not evidence about these companies.
- **Confirms it:** A prospect describes a month-end delayed by
  unresolved invoices, with a number of days.
- **Refutes it:** Prospects close on time and say invoice problems
  are handled the same day they appear.
- **Tested by:** Finance Manager set — "What happens at month-end
  when invoices are still unresolved?"

---

## Wholesalers

### H-4 — Wholesalers see duplicate invoices often

- **HYPOTHESIS:** Wholesalers, who receive many invoices from the
  same suppliers in high volume, get the same invoice more than
  once — re-sent by email, re-issued after a query — and duplicate
  payment is their most feared invoice error.
- **Why we believe it:** Duplicate detection is one of the
  product's reason codes, and high-volume repeat-supplier buying is
  the pattern where duplicates are most plausible.
- **Confirms it:** A prospect names a duplicate payment in the last
  year, with the amount, or says duplicates arrive monthly.
- **Refutes it:** Prospects say their supplier portals prevent
  duplicates, or that they have never paid one twice.
- **Tested by:** Clerk set — "What do you do when the same invoice
  arrives twice?"; Finance Manager set — "Have you ever paid the
  same invoice twice?"

### H-5 — Volume, not complexity, is the wholesaler's problem

- **HYPOTHESIS:** For wholesalers the problem is the number of
  invoices to check (hundreds a month), not that any single invoice
  is complicated. They need the obviously-fine invoices to pass
  quickly so the exceptions get attention.
- **Why we believe it:** The product's dashboard is built around
  "exceptions are the work; everything else is already fine". The
  50–500 invoices/month band in the ideal customer profile comes
  from this guess.
- **Confirms it:** A prospect gives a monthly volume above 200 and
  says checking is the bottleneck, not deciding.
- **Refutes it:** Prospects handle fewer than 50 invoices a month,
  or say volume is fine and the problem is complex one-off invoices.
- **Tested by:** Warm-up — "How many supplier invoices does your
  company handle in a typical month?"; Finance Manager set —
  "How many invoices each month need someone to investigate?"

---

## Distributors

### H-6 — Distributors have the goods-receipt gap

- **HYPOTHESIS:** Distributors receive goods across multiple
  warehouses or branches, and the invoice often arrives before the
  goods receipt is recorded — so the finance team cannot tell
  whether the goods were received, and pays on trust or waits.
- **Why we believe it:** The product checks invoices against goods
  receipts, and the GRN is one of the four legs of the match. The
  multi-site version of this problem is a guess about how
  distributors operate.
- **Confirms it:** A prospect describes paying or delaying an
  invoice because the delivery note had not arrived from a branch.
- **Refutes it:** Prospects have a single site, or goods receipts
  are recorded the same day as delivery without exception.
- **Tested by:** Clerk set — "Walk me through the last supplier
  invoice"; "What do you do when the invoice total does not match
  the purchase order?"

### H-7 — Distributors care most about the audit trail

- **HYPOTHESIS:** Distributors, who deal with many suppliers and
  frequent price changes, care most about being able to prove
  afterwards who approved what and why — because supplier disputes
  about price and quantity are common.
- **Why we believe it:** The audit trail is the product's strongest
  implemented feature (hash-chained, append-only, verified in the
  Phase A audit). Whether distributors value it most is unproven.
- **Confirms it:** A finance manager says an auditor or a supplier
  has asked for proof of an approval, and describes what they had
  to produce.
- **Refutes it:** Prospects say disputes are settled by phone and
  nobody has ever asked for approval evidence.
- **Tested by:** Finance Manager set — "How do you prove,
  afterwards, who approved what and why? Has an auditor ever asked
  for that proof?"

---

## PO-based finance teams (all segments)

### H-8 — The clerk is the champion, the finance manager or CFO is the buyer

- **HYPOTHESIS:** The AP clerk feels the pain first and will
  champion a tool that makes checking easier, but the purchase
  decision is made by the finance manager or CFO, who needs a money
  number to defend.
- **Why we believe it:** This is the standard B2B buying pattern
  for a finance tool, and the ideal customer profile and interview
  guide are both built around it. Standard patterns are not
  evidence about these buyers.
- **Confirms it:** A clerk says "I would use it but my manager
  decides", and a finance manager or CFO names the approval process
  for a new software spend.
- **Refutes it:** The clerk can approve small software spends
  themselves, or the CFO never gets involved in operational tools.
- **Tested by:** CFO set — "If a tool solved this, who would decide
  to buy it?"; Finance Manager set — "What would a tool have to do
  for you to consider replacing or adding to that?"

### H-9 — A separate approver exists, and segregation of duties matters

- **HYPOTHESIS:** In the target companies, at least two people
  touch an invoice before payment — one checks, another approves —
  and the company cares that nobody approves their own work.
- **Why we believe it:** Segregation of duties is a core product
  control, verified live on the demo. Its value depends entirely on
  the customer having two roles.
- **Confirms it:** A prospect describes who approves payments and
  confirms a second person is involved, with a limit.
- **Refutes it:** Most prospects have one person doing everything,
  or say they do not care who approves what.
- **Tested by:** Finance Manager set — "Who can approve a payment,
  and is there a limit? What stops one person approving their own
  work?"

### H-10 — Mismatches happen at least monthly

- **HYPOTHESIS:** In the target companies, at least one exception
  type (duplicate, total mismatch, price above PO, missing PO,
  goods not received) occurs monthly or more often.
- **Why we believe it:** The paid-pilot criteria set monthly
  occurrence as the minimum bar for a pilot to show a result. That
  bar was chosen, not measured.
- **Confirms it:** A prospect names a frequency ("about five
  invoices a month arrive twice", "two or three mismatches every
  month-end").
- **Refutes it:** Most prospects say problems are rare or trivial.
- **Tested by:** Clerk set — "How often does something like that
  happen — weekly, monthly, rarely?"; interview volume questions.

### H-11 — The problem has a nameable cost

- **HYPOTHESIS:** Prospects can name what invoice problems cost
  them — a duplicate payment amount, hours per week of chasing, a
  lost early-payment discount — and that cost is large enough that a
  pilot fee would be a small fraction of it.
- **Why we believe it:** The paid-pilot criteria require a named
  cost before a pilot is believed. Whether prospects can actually
  name one is the test.
- **Confirms it:** A prospect states a money amount or hours per
  week, unprompted by us.
- **Refutes it:** Prospects cannot name any cost ("I don't know" is
  itself a useful answer — record it) or the named cost is trivial.
- **Tested by:** Finance Manager set — "How much staff time goes
  into checking invoices and chasing missing information, roughly,
  in hours per week?"; CFO set — "In the last year, how much money
  do you think invoice errors have cost the company?"

### H-12 — ERP integration is a want, not a precondition, for the first customers

- **HYPOTHESIS:** The first customers will accept a standalone tool
  (with manual export) for a pilot, and will not require ERP
  posting before trying it.
- **Why we believe it:** The product has no real ERP integration
  and cannot have one before a customer is identified, so the first
  pilot must be standalone or there is no first pilot. That is a
  constraint, not evidence.
- **Confirms it:** A prospect, after seeing the demo, agrees to a
  pilot knowing posting is manual.
- **Refutes it:** A majority of prospects say "does it connect to
  SAP / QuickBooks / Xero?" and stop there. That is a decision
  point (see the scorecard), not a recruiting problem.
- **Tested by:** Demo close — "What would you need to see before
  you would try this with your own invoices?"; CFO set —
  security/integration questions.

### H-13 — Scanned paper invoices are a minority of the intake

- **HYPOTHESIS:** In the target companies, most invoices arrive by
  email or PDF, and paper-only scanning is not the main input.
- **Why we believe it:** The hosted product reads text-layer PDFs
  only and cannot reliably read scans (overbilling recall 0.5833
  vs the ≥0.95 gate). If most intake were paper, the product could
  not serve these customers at all.
- **Confirms it:** A prospect says invoices arrive by email or PDF.
- **Refutes it:** Most prospects receive paper invoices that must
  be scanned first.
- **Tested by:** Clerk set — "Where do invoices arrive — email, a
  portal, paper, WhatsApp?"

## What to do with the results

- After 5 interviews, re-read each hypothesis and mark it
  **confirmed**, **rejected**, or **unclear**, with the prospect IDs
  as evidence. Record the outcome in
  `docs/validation/VALIDATION_SCORECARD.md` (branch
  `docs/validation-kit`).
- A rejected hypothesis is a useful result: rewrite the profile and
  the value proposition around what was actually said.
- If H-12 is rejected by a majority, the product cannot reach a
  first customer without an ERP integration, and that is a founder
  decision — not a reason to keep recruiting the same profile.
- If H-10 or H-11 is rejected by a majority, the problem is not
  worth building for in this segment (see the scorecard's
  "Reconsider the value proposition" outcome).

## Related documents

- `docs/validation/IDEAL_CUSTOMER_PROFILE.md` — the profile these
  hypotheses are drawn from (branch `docs/validation-kit`).
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the questions
  that test them (branch `docs/validation-kit`).
- `docs/validation/PAID_PILOT_CRITERIA.md` — what counts as
  evidence for a paid pilot (branch `docs/validation-kit`).
- `docs/commercial/VALUE_PROPOSITION.md` — the proposition these
  hypotheses support.
