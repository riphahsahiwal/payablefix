# PayableFix — Screen-Share Demo Script

**Status: SCRIPT ONLY. No demo has been given. The flow below uses
only the live demo data that exists today.**

## In plain English

This is a 20-minute guided tour of PayableFix for someone who asked
to see it — usually after a research interview. It shows one real
invoice problem, from arrival to approval, and then stops. It does
not show every screen, it does not claim anything the product cannot
do, and it does not ask for money.

Run the demo on the live demo site (https://payablefix.netlify.app),
signed in as the Approver. Do not run it on a local copy — the
audience needs to see the real hosted product.

**Before the call:** sign in, open the dashboard, and confirm the
numbers are the ones below. If the demo data has changed, say so at
the start — do not pretend the numbers are the ones in this script.

## Demo data (live, as of 2026-11-18)

- 24 invoices, 9 open exceptions, 20 vendors. (The database holds a
  21st vendor in the second, isolation-test tenant — it does not
  appear on the demo dashboard, which is tenant-scoped.)
- The invoice to show for clean evidence: **INV-2026-101** (a clean
  invoice — read its total off the screen).
- The unknown-vendor case: **INV-2026-204**, total **PKR 11,800.00**
  (no vendor, no PO — **not** a clean approval case).
- The duplicate case: invoice number **INV-2026-100**, which appears
  twice.
- The segregation-of-duties case: invoice **E2E-1002**, uploaded by
  the approver's own account — the system blocks the approver from
  approving it. **Confirm E2E-1002 still exists on the hosted demo
  before the call: it is not part of the seed data** (it was uploaded
  during hosted validation, and a re-seed wipes it). If it is gone,
  say so and skip it — do not claim the block on an invoice that is
  not there.
- The approver limit: **PKR 500,000**.

## The 20-minute flow

### 0:00–0:02 — Set the scene (no screen-share yet, or dashboard only)

Say, in your own words:

> "PayableFix helps accounts payable teams catch invoice problems
> before payment. It checks every invoice against the purchase
> order, the goods receipt, and the contract price. When something
> does not match, it explains the problem in plain language and
> sends it to the right person to approve. A human always makes the
> final decision — the software never approves anything by itself.
> Everything is synthetic demo data today, and nothing I show you
> involves real money."

Do not say: "AI-powered" as a headline, any savings figure, any
customer name, or that the product integrates with their ERP. It
does not.

### 0:02–0:05 — The dashboard

Show the dashboard. Point out:

- How many invoices there are, and how many have open exceptions.
- That the exceptions are the work: everything else is already fine.
- Click into the exceptions list. Stop talking and let them read it
  for a moment.

Say: "Nine open exceptions. That is the whole job for today — nine
things that need a human to look at."

### 0:05–0:09 — One exception, end to end

Open the duplicate-invoice exception for INV-2026-100.

- Read the explanation out loud, in plain language.
- Show that the same invoice number appears twice.
- Show the comparison: what the invoice says versus what the
  records say.
- Say what would happen without this: "Without the check, this is
  the invoice that gets paid twice."

Then open a total-mismatch exception and show the variance: the
invoice total against the expected total, and by how much they differ.

Keep it to two exceptions. The point is the pattern, not the count.

### 0:09–0:13 — The evidence

On the invoice detail for INV-2026-101 (clean), show:

- The purchase order it refers to.
- The goods receipt — what was actually delivered.
- The contract price it is checked against.
- Where evidence is missing, say it is missing. Do not skip past a
  gap and hope nobody notices.

Then, briefly, open INV-2026-204 and show the opposite: no vendor,
no purchase order, no goods receipt, no contract price — the
evidence is the absence itself, and the exception is
`VENDOR_UNKNOWN`. Do not present 204 as an invoice with a PO, GRN,
and contract to show: it has none.

Say: "Every decision here is made from evidence you can see. If the
evidence is not there, the product says so instead of guessing."

### 0:13–0:16 — The approval

Open the approvals queue as the Approver.

- Open INV-2026-204. Show the decision dialog: the invoice total
  (PKR 11,800.00), the approval limit (PKR 500,000), and the reason
  the invoice is here — `VENDOR_UNKNOWN`: no vendor record, no
  purchase order. This is a dialog demo, **not** an approval example:
  the correct disposition for an unknown vendor is reject (or send
  it back for correction), not approve.
- **Do not approve it live.** This is a shared demo and an approval
  is a write. Instead, say: "I am not going to approve this on the
  shared demo — but this is the moment where the approver sees the
  total, the limit, and the reason together, and then decides."
- Show the segregation-of-duties block on E2E-1002: "This one was
  uploaded by my own account, so the system will not let me approve
  it. That is deliberate — nobody approves their own work."

If they ask "what happens if you do approve it?", answer from the
local environment afterwards, or describe it: the approval is
recorded in the audit trail with who approved it and when. Do not
perform the approval to demonstrate it.

### 0:16–0:18 — The audit trail

Open the audit view for INV-2026-204.

- Read the events in order: received, checked, exception raised,
  viewed, and so on.
- Point out that every step records who did it and when.
- Say: "If an auditor asks who approved this and why, this is the
  answer — not a spreadsheet someone filled in afterwards."

### 0:18–0:20 — Close

Stop sharing. Ask:

- "What did you see that matches a problem you have today?"
- "What did you see that does not match how you work?"
- "What would you need to see before you would try this with your
  own invoices?"

Then stop. Do not pitch a price — there is not one yet. Do not offer
a trial on the spot — a trial needs the founder's decision and the
paid-pilot criteria in `docs/validation/PAID_PILOT_CRITERIA.md`.

**The only next step you may offer:** "Can I send you a short note
with what we discussed, and would you be open to a follow-up once
we have the pilot terms worked out?" If they say yes, write it down
with a date. If they say no, thank them and stop.

## If something goes wrong live

- **The site is slow or the API is cold:** say so plainly — "the
  free hosting sleeps when idle, it takes a few seconds to wake" —
  and wait. Do not refresh repeatedly.
- **A number differs from this script:** say the real number out
  loud and keep going. Never correct the screen to match the script.
- **You click the wrong thing:** say so, go back, and continue.
  Pretending it did not happen is worse than the mistake.
- **They ask about a feature that does not exist** (ERP posting,
  auto-payment, scanning): say "that does not exist today" and write
  down the request. Do not promise it.

## What not to show

- The login page as a feature. Signing in is not a demo.
- Settings, master data, or admin screens, unless asked.
- The local environment. It is for testing, not for showing.
- Any real invoice, real company name, or real financial data.
  Everything shown is synthetic.
- The monitoring workflow, the GitHub repo, or the infrastructure.
  The audience cares about their invoices, not our hosting.

## Related documents

- `docs/validation/USABILITY_TEST_PLAN.md` — testing the product,
  as opposed to showing it.
- `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` — the conversation
  that usually comes before a demo.
- `docs/validation/PAID_PILOT_CRITERIA.md` — what happens if they
  want a pilot.
