# PayableFix — Sales Package (Synthetic-Data Demo)

**Scope:** the complete demo package for a prospect conversation — script,
scenarios, objections, limitations, FAQ, prep, follow-up, and speaking notes.
**Status:** 2026-11-22. **Production:** `main` @ `23d622d` (RC-3).
**Relationship to the existing demo documents (do not duplicate them):** the
demonstration *narrative* (five acts: dashboard → one exception → evidence →
decision → audit trail) is `docs/commercial/DEMO_NARRATIVE.md`, and the
20-minute screen-share *flow* is `docs/validation/DEMO_SCRIPT.md` — both on
unmerged branches (`docs/commercial-readiness`, `docs/validation-kit`). This
package **uses** those two documents for the flow and adds what they do not
contain: the scenario catalogue, the security/privacy talking points, the
objection handling, the limitations list, the buyer FAQ, the prep checklist,
the follow-up materials, and the founder speaking notes (including concise
versions per audience).
**Iron rules:** every demo is on synthetic data (local or the hosted demo);
**never modify hosted demo financial records** — no Approve/Reject clicked,
nothing typed in a decision dialog, no upload, no ERP posting, as a demo; the
hosted financial-action hold is in force. All claims must match the
implementation as it is, not as it will be.

## 1. Demo data (synthetic, hosted — read-only, 2026-11-22)

| Figure | Value |
|---|---|
| Invoices | 24 |
| Exceptions | 15 (9 open) |
| Dashboard split | Exception 8, Matched 12, Posted 3, Rejected 1 |
| Approvals | 6 |
| Memberships | 2 (clerk + approver) |
| Audit events | 81 (chain verified intact 2026-11-18) |
| Approver limit | PKR 500,000.00 |
| Headline exception | INV-2026-207 — USD, `CURRENCY_MISMATCH`, open/undecided |
| B1 example | INV-2026-204 — invoice total PKR 11,800.00 (decision section shows total + limit) |
| Duplicate example | INV-2026-100 (seed duplicate: same invoice number + vendor) |

If any of these figures has changed since 2026-11-22, re-verify with
SELECT-only queries before the demo and say so — never demo from stale numbers.

## 2. End-to-end demo script (20 minutes — the flow)

Follow `docs/validation/DEMO_SCRIPT.md` for the timed flow (0:00 set the
scene → 0:02 dashboard → 0:05 one exception → 0:09 evidence → 0:13 approval
→ 0:16 audit trail → 0:18 close) and `docs/commercial/DEMO_NARRATIVE.md` for
the narrative. The script below is the *spine* — the scenarios in §3 are the
branches you take when the audience asks "show me X".

1. **Set the scene (no screen-share yet, or dashboard only).** "Nine open
   exceptions, not twenty-four invoices — the work is the exceptions."
2. **Dashboard.** 24 invoices, 9 open, the split (Exception 8 / Matched 12 /
   Posted 3 / Rejected 1). Point at the work, not the totals.
3. **One exception, end to end.** The duplicate (INV-2026-100) or the
   currency mismatch (INV-2026-207) — whichever the audience's problem
   matches.
4. **The evidence.** Invoice detail: the matched PO / GRN / contract price,
   the variance, the reason code, the explanation in plain language.
5. **The decision.** The approval dialog: total, limit, SoD, reason — then
   **close the dialog without submitting**. Say so out loud: "I am not
   approving this — this is a demo on synthetic data."
6. **The proof.** The audit trail: the decision (or the absence of one) and
   the hash-chained events behind it.
7. **Close — three questions, then stop** (from the narrative): "What did you
   see that matches your month-end? What would you need to see to try this?
   Who else should see this?"

## 3. Sample scenarios (branch from the script when asked)

### S-1 — Currency mismatch (INV-2026-207)

Show the open USD exception. Say: "This invoice is in dollars. The product
flags it as a currency mismatch, and it stays open — an approver cannot
finally approve a non-PKR invoice, and Admin can only escalate and review it,
not approve it. That is enforced in code, not by policy." Do not attempt to
approve it. Do not convert it live. The currency policy (which currencies,
who converts, at what rate) is a founder decision that has not been made
(gate C-1) — say that.

### S-2 — Overbilling (price above PO / contract)

Show an exception with reason `PRICE_ABOVE_PO` or `PRICE_ABOVE_CONTRACT`.
Say: "The unit price is above the PO price (or the contract price). The
product flags the variance; a human decides whether the price is legitimate."
Local measurement (do not present as a hosted guarantee): overbilling recall
1.0 (12/12) on the local eval set, false auto-approval 0.0. Hosted OCR is
disabled — the figures in the demo come from extracted data, not from a live
OCR run.

### S-3 — Missing information (low confidence)

Show a `LOW_CONFIDENCE` exception (e.g. a missing total). Say: "When a field
is missing, the product does not guess — it flags low confidence and the
exception goes to a human. A null total reaches the decision as an open
exception; it is never silently approved." Zero/negative totals fail closed.

### S-4 — Approval limit (PKR 500,000)

Show the decision section on INV-2026-204: "Invoice total PKR 11,800.00 ·
Your approval limit is PKR 500,000.00." Say: "The limit is enforced by the
server, not the button. Above the limit, the API refuses — the button cannot
be worked around." Do not test the limit live by attempting an over-limit
approval — describe it; the SoD/limit tests are the evidence (E2E SoD case).

### S-5 — Rejection + escalation

Show the Rejected 1 case on the dashboard. Say: "A rejection is a decision,
recorded with a reason in the audit trail — not a deletion. If the approver
cannot decide (for example a non-PKR invoice), it escalates to Admin for
review — and Admin still cannot finally approve it. Escalation is review, not
a super-approval." Do not reject anything live as a demo.

### S-6 — Audit-trail walkthrough

Open the audit trail for one invoice. Say: "Every state change writes an
audit event in the same transaction as the change. The chain is hash-linked
and append-only — the database trigger blocks edits and deletes. We verify
the chain weekly; it was last verified intact on 2026-11-18 (81 events)."
Do not claim every *view* is audited — reads are not per-row audited.

### S-7 — Mock ERP posting

Say — do not do: "When an invoice is approved, posting writes a record
idempotently on the tenant and the idempotency key, and returns a mock draft
ID. It never calls an external system — there is no real ERP connected. A
replay returns the original instead of posting twice; re-posting with a
different key is blocked." **Never perform a posting as a demo.** A posting is
a financial action; the hold is in force. If the audience asks to see a
posting happen, show the Posted 3 already on the dashboard and explain the
idempotency from the code/tests — do not create a fourth.

### S-8 — Security / privacy talking points (short version)

- Tenant isolation: row-level security on every tenant table, enforced
  through a restricted database role; the API — not the UI — enforces it.
- Sign-in through Supabase Auth; password login to the API disabled; login
  rate-limited; Secure cookies; security headers incl. a production CSP
  without `unsafe-eval`.
- AI explains; deterministic code matches; humans approve. Hosted LLM is
  none — no invoice data goes to any language-model provider.
- Files live in a private bucket; no public URLs.
- Honest gaps (say them before the audience finds them — §5): no backup yet,
  no pen test, no certifications, no MFA/SSO, no JWT revocation, hosted
  session expiry unverified, monitoring is 6-hourly and best-effort.

## 4. Common objections (with the answer to give)

| Objection | Answer |
|---|---|
| "We already have OCR / an ERP." | "What still falls through to manual work? That gap is what this is for — it is not generic OCR; it is deterministic matching + human approval + audit trail." (See `docs/commercial/COMPETITIVE_POSITIONING.md`.) |
| "Does the AI decide?" | "No. It explains. Deterministic code matches; a human approves; the audit trail records it." |
| "Will it post automatically?" | "No. Nothing posts without a human approval, and today the ERP adapter is a mock." |
| "Is our data safe?" | The §3 S-8 points, then the honest gaps. Full answers: `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`. |
| "How much does it cost?" | "We haven't set a price yet — the pilot price comes from what we learn in discovery. What do you pay today for the manual work?" Never quote a price. |
| "Can it integrate with our ERP?" | "Which ERP — and what would a first integration need to do? No vendor is assumed; the first target is chosen from interview evidence." |
| "What if it gets it wrong?" | "The failure mode is a flagged exception for a human, not a wrong payment. A missing field is flagged low-confidence, not guessed." |
| "We need SOC 2 / a pen test." | "We don't have those. If procurement requires one, tell us early — it is a founder decision." |
| "Can we be your first customer?" | "That's why the first engagement is a paid pilot with success measures and exit criteria agreed before it starts." |

## 5. Product limitations (say them — do not let the audience discover them)

1. **Hosted OCR is disabled.** Extraction in the demo comes from data already
   in the system, not a live OCR run. Local overbilling recall is 1.0 on the
   eval set — a local measurement, not a hosted guarantee.
2. **No real ERP is connected.** Mock adapter only; no retries, timeouts, or
   circuit breaker on the adapter; no live PO/GRN lookup (matching reads
   POs/GRNs from the local database).
3. **Currency:** non-PKR invoices cannot be finally approved; zero/negative
   totals fail closed. No currency policy exists yet (gate C-1).
4. **No credit-note workflow** (gate C-2).
5. **No backup of hosted data; no restore ever performed** (gate G-3). RPO
   24h / RTO 48h are provisional targets, not guarantees.
6. **Auth gaps:** no MFA/SSO, no JWT revocation, no HttpOnly/SSR sessions,
   hosted session expiry unverified (gate G-4).
7. **No certifications, no pen test.**
8. **Free-tier limits:** Render sleeps after ~15 min idle (cold starts);
   Supabase pauses after 7 days without activity; Netlify credits 192.8/300
   remaining to Dec 14, 2026; monitoring is 6-hourly with observed missed/late
   slots. No uptime SLA can be promised.
9. **Matching reads reference data the customer provides.** Bad POs/GRNs/
   contract prices produce bad exceptions — the product does not detect that.
10. **Reads are not per-row audited.** The audit trail covers state changes,
    not views.

## 6. Buyer FAQ (short answers — detail in the compliance docs)

- **What does it do?** Extracts invoices, matches them deterministically
  against PO/GRN/contract price/tax-total, explains exceptions, routes them
  to a human approver, records everything in a hash-chained audit trail.
- **Who is it for?** PO-based finance teams (manufacturers, wholesalers,
  distributors) where a clerk does the work and a finance manager/CFO feels
  the cost. (Hypotheses — see `docs/commercial/BUYER_HYPOTHESES.md`.)
- **Who is it not for?** Teams with no PO-based buying, a handful of invoices
  a month, or no separate approver.
- **What does it cost?** No price is set. The pilot fee is agreed per pilot,
  by the founder, after discovery.
- **How long is a pilot?** 4, 6–8 (recommended), or 12 weeks — agreed before
  it starts, with success measures and exit criteria.
- **What happens to our data if we walk away?** Returned and/or deleted per
  the agreed terms (agreed before the pilot); audit events preserved unless
  a separately authorised deletion is agreed.
- **Where is our data?** Netlify (web), Render Oregon (API), Supabase
  ap-southeast-1 (database/Auth/storage). No DPA is in place with any of them
  yet — obtaining them is part of the pilot agreement.

## 7. Demo prep checklist (founder — before every demo)

- [ ] Wake the demo: one `curl https://payablefix.onrender.com/health`
      a few minutes before (Render sleeps after ~15 min idle). Confirm `ok` /
      `up` / `v1+v2-applied` / `none` / `mock`.
- [ ] Confirm the published deploys are still the known-good ones (Netlify
      `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render `dep-dc0jj5m1egvs7385fp1g`
      @ `804e36f`).
- [ ] Re-verify the demo figures with SELECT-only queries (24 / 15 / 9 open /
      6 / 2 / 81; INV-2026-207 open). If they changed, update §1 — never demo
      from stale numbers.
- [ ] Know the audience (which concise version below) and which scenario
      matches their problem.
- [ ] Decide in advance which exception to show (duplicate vs currency
      mismatch) — do not browse live looking for one.
- [ ] Have the limitations (§5) in mind, in order — say the relevant ones
      before the audience finds them.
- [ ] Have the follow-up materials (§8) ready to send.
- [ ] **Rehearse the close of the decision dialog without submitting.**
      The demo must end with the hosted records unchanged — verify counts
      after the demo with SELECT-only queries.

## 8. Follow-up materials (send after the demo)

1. This sales package (or the relevant concise version below) — not a deck
   that promises more than the product does.
2. The value proposition (`docs/commercial/VALUE_PROPOSITION.md`).
3. The first-customer security FAQ (`docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`)
   — if the audience asked security questions.
4. The paid-pilot scope (`docs/commercial/PAID_PILOT_SCOPE.md`) — only if the
   prospect asked about a pilot; the preparation doc
   (`docs/commercial/PAID_PILOT_PREPARATION.md`) is internal.
5. A one-paragraph summary of what was shown, in the prospect's words, plus
   the agreed next step and who owns it.
6. **Never send:** a price, a commitment, a customer list (none exists), a
   testimonial (none exists), or a claim about a certification, audit, backup,
   or SLA.

## 9. Founder speaking notes

**Opening (30 seconds):** "PayableFix takes the supplier invoices your team
already checks by hand, matches each one against its purchase order, its
goods-received note, and its contract price — deterministically, in code —
and puts only the exceptions in front of a human. The human approves. Every
decision is recorded in an audit trail you can verify. Nothing is
auto-approved, nothing posts automatically, and nothing is paid by the
product."

**The line to use when asked what the AI does:** "The AI reads and explains.
Deterministic code decides whether something is an exception. A human decides
whether it gets paid. Those are three different jobs, and we do not let one
do another's."

**The line to use when asked what it cannot do:** "It cannot approve a
non-PKR invoice, it cannot approve above your limit, it cannot decide its own
upload, and it cannot guess a missing total. When it does not know, it flags
it for a human. That is the design, not a limitation we are hiding."

**The close:** "What did you see that matches your month-end? What would you
need to see to try this? Who else should see this?" Then stop. Do not pitch
the pilot unless they ask.

## 10. Concise versions (one page each — use the one that fits the room)

### For the finance manager

The work is the exceptions, not the invoices: 9 open out of 24, and the
dashboard shows the split. One exception, end to end: the variance, the
reason, the evidence, the decision dialog (closed without submitting), the
audit trail. The question for you: how many hours a month does your team
spend on exactly this work today, and what does month-end cost you? Limits:
non-PKR cannot be finally approved, zero/negative totals fail closed, no
backup yet — the pilot agreement closes those gates before real data.

### For the Head of AP

This is the clerk's day, made visible: intake, matching against PO/GRN/
contract price, exceptions by type, who resolves them, how long they take.
Duplicates are flagged on invoice number + vendor; price above PO or contract
is flagged with the variance; a missing field is flagged low-confidence, not
guessed. Segregation of duties is enforced by the server: the person who
uploaded cannot decide it. The audit trail records every decision with actor
and reason. What it will not do: live OCR (disabled on hosted), a real ERP
connection (mock only), or a credit-note workflow (not specified yet).

### For the CFO

The commercial shape: a paid pilot, fixed term (6–8 weeks recommended), fixed
fee set after discovery, success measures agreed before it starts (handling
time, exceptions caught that the old process missed, audit completeness),
exit criteria agreed too — including data return/deletion. No price exists
yet; no recurring model is promised before the pilot measures something.
The risk shape, honestly: no backup yet, no certifications, no pen test, no
uptime SLA on free tiers — each is a gate in the pilot agreement, not a
surprise after signing. The product never executes a payment and never
auto-approves.

### For the technical / security reviewer

Architecture: Next.js on Netlify, FastAPI on Render (Oregon), Supabase
Postgres/Auth/Storage (ap-southeast-1). Tenant isolation: RLS + FORCE RLS on
all 20 tenant tables, restricted `ap_invoice_app` role, every query
tenant-scoped. Auth: Supabase Auth JWTs, password login disabled on the API
(bogus login → 403), rate limit 5/60 s, Secure cookies, CSP without
`unsafe-eval` in production. Audit: hash-chained, append-only, verified weekly
(last PASS 2026-11-18, 81 events). Money: `Decimal`/`numeric(18,4)` only.
Gaps, stated plainly: no JWT revocation, no MFA/SSO, no HttpOnly/SSR, hosted
session expiry unverified, no hosted backup, no pen test, no certifications,
no DPA with any subprocessor yet, bucket `public=false` externally unverified.
Full answers: `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md`.

## Related documents

- `docs/commercial/DEMO_NARRATIVE.md` (narrative),
  `VALUE_PROPOSITION.md`, `COMPETITIVE_POSITIONING.md`,
  `PAID_PILOT_SCOPE.md`, `ONBOARDING_CHECKLIST.md`
  (`docs/commercial-readiness` branch).
- `docs/validation/DEMO_SCRIPT.md` (20-minute flow),
  `CUSTOMER_INTERVIEW_GUIDE.md` (`docs/validation-kit` branch).
- `docs/commercial/PAID_PILOT_PREPARATION.md` (this worktree) — pilot
  preparation.
- `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md`,
  `SECURITY_QUESTIONNAIRE_RESPONSES.md`.
- `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` — the live deploys to verify
  before a demo.
