# PayableFix — First-Customer Security FAQ

**Scope:** short, honest answers for a first conversation with a prospect's
finance manager, Head of AP, or technical/security reviewer. **Status:**
2026-11-23 (reconciled Phase 13).
**DRAFT — pending founder + professional review. Do not send these answers
to a prospect as agreed terms until reviewed and approved.**
**Rule:** these answers are the *short* version of
`SECURITY_QUESTIONNAIRE_RESPONSES.md`. If a prospect asks for more detail,
use that document — do not improvise a stronger answer.

## The questions prospects actually ask

**"Is our data safe with you?"**
Your data is isolated per tenant (row-level security on every table, enforced
through a restricted database role), sign-in is through Supabase Auth with
password login to the API disabled, every decision is recorded in a
hash-chained audit trail, and files live in a private bucket. What we will not
claim: we have no backup of hosted data yet, no penetration test, and no
certifications — those are gates we close in the pilot agreement before your
real data arrives, not things we pretend are done.

**"Do you use AI on our invoices — and does it decide anything?"**
An AI explains exceptions in plain language. It never decides approval,
amounts, or permissions, and it has no write access. The matching rules are
deterministic code (PO, goods-received note, contract price, tax/total), and a
human approves before anything posts. In the hosted demo the AI provider is
set to none; no invoice data is sent to any language-model provider.

**"Will it post to our ERP automatically?"**
No. Nothing posts without a human approval, and today the ERP adapter is a
mock — it records a posting and never calls an external system. A real ERP
connection is agreed with you, for your ERP, as part of the pilot — we do not
assume a vendor.

**"What happens if something goes wrong?"**
Decisions are fail-closed: an approver cannot approve above their limit, cannot
decide their own upload, cannot approve a non-PKR invoice, and zero/negative
totals cannot be approved. (Reject is not gated by those guards — an
authorised decider may still reject such an invoice; the guards protect
approval because approval authorises payment.) If the audit trail ever fails to verify, we pause the
system. Our incident process is documented, and the notification terms for
your data are set in the pilot agreement — we will not agree them after your
data arrives.

**"Where is our data, and who else touches it?"**
Web on Netlify, API on Render (Oregon), database/Auth/storage on Supabase
(ap-southeast-1). No DPA is in place with those providers yet — obtaining them
is part of the pilot agreement. No other third party touches your data: no
analytics, no LLM provider, no payment provider.

**"Is there a backup?"**
Not yet — that is honest, and it is why we will not take real data until a
backup is authorised, executed, and a restore is drilled and verified on a
scratch target. Our provisional targets are RPO 24h / RTO 48h; they are
planning targets, not guarantees.

**"Do you have SOC 2 / ISO 27001?"**
No. No certifications, no audits, no pen test. If your procurement requires
one, tell us early — it is a founder decision about scope, timing, and cost,
and we will not pretend otherwise to win the pilot.

**"Can we try it first?"**
Yes — a paid pilot on synthetic data first, then your real invoices only once
the gates above are met (backup, session-expiry verification, currency policy,
pilot terms, price). See `docs/commercial/PAID_PILOT_PREPARATION.md` and
`docs/demo/SALES_PACKAGE.md`. The founder leads prospect conversations
personally.

## If the prospect asks something not covered here

Do not improvise. Say: "I don't have a verified answer to that yet — I will
check and come back to you," and record the question in the interview notes
(`docs/commercial/INTERVIEW_NOTES_TEMPLATE.md`). An unanswered question is
better than an invented assurance.

## Related documents

- `SECURITY_QUESTIONNAIRE_RESPONSES.md` — the full answers.
- `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` (buyer's questions,
  `docs/commercial-readiness` branch).
- `docs/demo/SALES_PACKAGE.md` — the demo and objection handling.
