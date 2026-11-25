# PayableFix — Synthetic-Data Demo Pack

> **DRAFT — for founder review only. $0 preparation. Limitations disclosed throughout. Not a binding offer. Everything in this pack is SYNTHETIC demo data. No real company, supplier, invoice, or money is involved. Never present this demo as a real customer deployment.**
>
> Sources: `docs/validation/DEMO_SCRIPT.md` (minute-by-minute script) and `docs/commercial/DEMO_NARRATIVE.md` (narrative arc; synthetic figures as of 2026-11-18). Before any demo, verify the numbers on the live site — if they have changed, say the real numbers out loud; never correct the screen to match this document.

## 1. What this pack is

A ready-to-run demo using ONLY the existing seeded synthetic fixtures. No real customer data, no live invoices, no ERP connection. The demo proves one thing: **an invoice problem is found, explained, and decided by the right human, with proof.**

## 2. The seeded synthetic dataset (reuse — do not invent new figures)

From `DEMO_NARRATIVE.md` (2026-11-18; re-verify live before presenting):

| Figure | Value (synthetic) |
|---|---|
| Invoices on the dashboard | 24 |
| Open exceptions | 9 |
| Vendors | 21 |
| Invoice to approve (clean case) | INV-2026-204, total PKR 11,800.00 |
| Duplicate case | Invoice INV-2026-100, appears twice |
| Segregation-of-duties case | Invoice E2E-1002, uploaded by the approver's own account — system blocks self-approval |
| Approver limit | PKR 500,000 |

All figures are synthetic. Say so at the start of every demo: *"Everything you see today is synthetic demo data. No real money, no real company."*

## 3. Demo runbook (20 minutes)

| Min | Act | What to show | What to say |
|---|---|---|---|
| 0–2 | **Open + disclosure** | Dashboard | "Everything is synthetic demo data. PayableFix checks invoices against POs, goods receipts and contract prices, explains mismatches, and routes them to a human. A human always approves — the system never pays." |
| 2–5 | **Act 1 — the shape of the work** | Dashboard: 24 invoices, 9 open exceptions | "Nine open exceptions. That is the whole job for today. The other 15 are already fine — checked, nothing wrong." Do not list all nine. |
| 5–11 | **Act 2 — one problem, end to end** | Duplicate exception, INV-2026-100 | Open the duplicate. Show the plain-language explanation: same invoice number, same supplier, same total, received twice. Show the evidence (PO, GRN, contract price) beside it. |
| 11–15 | **Act 3 — the decision** | Approve INV-2026-204 (PKR 11,800.00) | Approve it as the approver. Show the audit trail entry: who approved, when, why. Then show E2E-1002: the system blocks the approver from approving their own upload (segregation of duties), and the PKR 500,000 approver limit. |
| 15–18 | **Act 4 — what it is not** | — (talk, no screen) | Read the limitations block in §4 verbatim. Invite the prospect to name an invoice problem from their own last month: "Would this have caught it?" |
| 18–20 | **Close** | — | "If this looks useful, the next step is a 20-minute discovery conversation about your workflow — not a sale. A pilot, if we ever get there, is a fixed-fee 4-week engagement on historical or synthetic data, with success measures and an exit agreed in advance." |

## 4. Limitations to state in every demo (verbatim)

> This demo runs on synthetic data in a pilot-stage product. PayableFix reads text-layer PDFs only — hosted OCR is disabled, so scanned paper invoices need manual entry. It works in PKR only. There is no live ERP integration (mock ERP only) — it does not post to your accounting system and never executes a payment. Hosted approvals, rejections and postings stay paused under a financial-action hold. Our hosted backup-and-restore drill has not yet passed, so we do not take live customer data yet. A first pilot would run on historical or synthetic data, with the fee agreed in writing before it starts.

## 5. Core flow covered

Upload → AI explanation → deterministic decision → human approval. Concretely:

1. **Upload** — a text-layer PDF invoice is uploaded and extracted (deterministic extraction; AI explains, code decides).
2. **AI explanation** — the mismatch is explained in plain language (duplicate, total vs PO, price vs contract, goods not received).
3. **Deterministic decision** — the four-leg match (PO, GRN, contract price, tax/total) is computed by code, not by the AI; the AI never decides approval, amounts, or permissions.
4. **Human approval** — the exception routes to an approver with a limit; segregation of duties blocks self-approval; every step writes a hash-chained audit row in the same transaction.

## 6. Demo failure plan

- If the live site figures differ from §2, say the live numbers out loud — never correct the screen to match this document.
- If the site is down or a step fails, say so plainly, show the narrative from `DEMO_NARRATIVE.md` as a storyboard, and offer to re-run the live demo. Do not fake a working screen.
- If the prospect asks for ERP integration, auto-payment, multi-currency, or scanned-paper intake: the honest answer is **no, not today** — record it as a disqualifier or a decision point, do not promise it.
