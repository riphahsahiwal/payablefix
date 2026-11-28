# PayableFix — Demonstration Narrative

**Status: NARRATIVE ONLY. No demo has been given. The numbers below
are the live demo's synthetic data as of 2026-11-18. Before any demo,
verify the numbers on the live site — if they have changed, say the
real numbers out loud. Never correct the screen to match this
document.**

This is the story version of the 20-minute demo in
`docs/validation/DEMO_SCRIPT.md` (branch `docs/validation-kit`).
The script is the minute-by-minute plan; this document is the
narrative arc — what the audience should understand by the end, and
in what order.

## The one job on screen

Everything in the demo serves one idea: **an invoice problem is
found, explained, and decided by the right human, with proof.**

The audience is a finance person who checks invoices for a living.
They do not care about the architecture. They care about three
questions:

1. Would this have caught the problem I had last month?
2. Would it have been faster than how I check today?
3. Can I prove afterwards who approved it and why?

The demo answers those three questions with one real case on
screen, then shows the controls that make the answer trustworthy.

## The numbers in the demo (synthetic data, 2026-11-18)

- **24 invoices, 9 open exceptions, 20 vendors** on the dashboard. (The database holds a 21st vendor in the second, isolation-test tenant — it does not appear on the demo dashboard.)
- The clean-evidence invoice: **INV-2026-101** (read its total off the screen).
- The unknown-vendor case: **INV-2026-204, total PKR 11,800.00** (no vendor, no PO — **not** an approval example).
- The duplicate case: invoice number **INV-2026-100**, which
  appears twice.
- The segregation-of-duties case: invoice **E2E-1002**, uploaded by
  the approver's own account — the system blocks the approver from
  approving it. **Confirm E2E-1002 still exists on the hosted demo
  before the call: it is not part of the seed data** (uploaded during
  hosted validation; a re-seed wipes it). If it is gone, say so and
  skip it.
- The approver limit: **PKR 500,000**.

All of it is synthetic. Say so at the start. Nothing shown involves
real money, a real company, or a real supplier.

## Act 1 — The work is nine things, not twenty-four (dashboard)

Open on the dashboard. The point is the shape of the work: 24
invoices came in, and 9 of them need a human. The other 15 are
already fine — the system checked them and found nothing wrong.

Say it plainly: "Nine open exceptions. That is the whole job for
today."

Do not list all nine. Let the audience read the list for a moment.
The list itself is the product's promise: nothing hides, and the
work is countable.

## Act 2 — One problem, end to end (the duplicate)

Open the duplicate-invoice exception for INV-2026-100.

Read the explanation out loud, in plain language. Show that the
same invoice number appears twice. Show the comparison: what the
invoice says versus what the records say.

Then say what would have happened without the check: "Without this,
this is the invoice that gets paid twice."

Open one total-mismatch exception as well, and show the variance —
the invoice total against the expected total, and by how much they
differ. Two exceptions are enough. The point is the pattern, not
the count.

## Act 3 — The evidence (invoice detail)

On INV-2026-101 (clean), show the evidence the decision rests on: the
purchase order it refers to, the goods receipt (what was actually
delivered), and the contract price it is checked against — all three
matching. Then, briefly, open INV-2026-204 and show the opposite: no
vendor, no purchase order, no goods receipt, no contract price — the
evidence is the absence itself, and the exception is `VENDOR_UNKNOWN`.
Do not present 204 as an invoice with a PO, GRN, and contract to show:
it has none.

Where evidence is missing, say it is missing. Do not skip past a
gap and hope nobody notices. The honest sentence is: "Every
decision here is made from evidence you can see. If the evidence is
not there, the product says so instead of guessing."

## Act 4 — The decision (approval dialog)

Open the approvals queue as the Approver. Open INV-2026-204 and
show the decision dialog: the invoice total (PKR 11,800.00), the
approval limit (PKR 500,000), and the reason the invoice is here —
`VENDOR_UNKNOWN`: no vendor record, no purchase order. This is a
dialog demo, **not** an approval example: the correct disposition for
an unknown vendor is reject (or send it back for correction), not
approve.

**Do not approve it live.** This is a shared demo and an approval
is a write. Say: "I am not going to approve this on the shared demo
— but this is the moment where the approver sees the total, the
limit, and the reason together, and then decides."

Then show the segregation-of-duties block on E2E-1002: "This one was
uploaded by my own account, so the system will not let me approve
it. That is deliberate — nobody approves their own work."

If they ask what happens on approval, describe it: the approval is
recorded in the audit trail with who approved it and when. Do not
perform the approval to demonstrate it.

## Act 5 — The proof (audit trail)

Open the audit view for INV-2026-204 and read the events in order:
received, checked, exception raised, viewed, and so on. Point out
that every step records who did it and when.

The closing line for this act: "If an auditor asks who approved
this and why, this is the answer — not a spreadsheet someone filled
in afterwards."

## Close — three questions, then stop

Stop sharing. Ask:

1. "What did you see that matches a problem you have today?"
2. "What did you see that does not match how you work?"
3. "What would you need to see before you would try this with your
   own invoices?"

Then stop. Do not pitch a price — there is not one yet. Do not
offer a trial on the spot — a trial needs the founder's decision and
the paid-pilot criteria in
`docs/validation/PAID_PILOT_CRITERIA.md` (branch
`docs/validation-kit`).

The only next step you may offer: "Can I send you a short note with
what we discussed, and would you be open to a follow-up once we have
the pilot terms worked out?" If they say yes, write it down with a
date. If they say no, thank them and stop.

## Honest failure modes — say them before the audience finds them

A demo that hides the product's limits loses the trust the audit
trail just built. If any of these come up, say them plainly:

- **Scanned invoices.** "If your invoices arrive as scanned
  images rather than PDFs with a text layer, the hosted product
  cannot read them reliably yet — those need manual entry. Our
  measured recall on scanned-style documents is well below the
  standard we set for ourselves." (Overbilling recall 0.5833 vs
  the ≥0.95 gate, Phase A assessment.)
- **No ERP posting.** "This does not post into your accounting
  system. Approvals are recorded here; posting is a manual step,
  or a mock posting in the demo."
- **Free-tier hosting.** "The demo runs on free hosting. If it is
  slow to wake, that is the hosting sleeping when idle, not the
  product." Do not refresh repeatedly.
- **A number differs from this document.** Say the real number out
  loud and keep going. Never correct the screen to match the
  script.
- **They ask for a feature that does not exist** (auto-payment,
  scanning, ERP integration): say "that does not exist today" and
  write down the request. Do not promise it.
- **The approval they just saw is not a payment.** The product
  never pays anyone. An approval is permission to pay, recorded
  with evidence — the money still moves through the company's own
  payment process.

## What not to show

- The login page as a feature. Signing in is not a demo.
- Settings, master data, or admin screens, unless asked.
- The local environment. It is for testing, not for showing.
- Any real invoice, real company name, or real financial data.
- The monitoring workflow, the GitHub repo, or the infrastructure.
- Any savings figure, customer name, or claim about what the
  product would save them. There is no measured saving to quote.

## Related documents

- `docs/validation/DEMO_SCRIPT.md` — the minute-by-minute plan
  (branch `docs/validation-kit`).
- `docs/validation/USABILITY_TEST_PLAN.md` — testing the product,
  as opposed to showing it (branch `docs/validation-kit`).
- `docs/validation/PAID_PILOT_CRITERIA.md` — what happens if they
  want a pilot (branch `docs/validation-kit`).
- `docs/commercial/FEEDBACK_TEMPLATE.md` — the one-page form for
  recording what they said after the demo.
