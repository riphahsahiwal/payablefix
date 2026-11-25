# PayableFix — Sales Presentation (Slide Deck)

> **DRAFT — for founder review only. $0 preparation. Limitations disclosed throughout. Not a binding offer. No customer evidence is claimed. Every number about the product's current state is from the verified 2026-11-25 position; every price is PROVISIONAL and requires founder confirmation.**
>
> How to use: one slide per section below. Present in order; read the limitations slide (slide 8) out loud in every presentation.

---

## Slide 1 — Title

**PayableFix — AI reads and explains; deterministic code decides; humans approve.**

Invoice verification and accounts-payable exception management for PO-based finance teams in Pakistan.

*Founder: Abdullah Shafique, Founder & CEO of Elarigent (Pakistan).*

---

## Slide 2 — The problem

Supplier invoices arrive by email or PDF. Someone checks each one by hand against the purchase order, the goods receipt, and the contract price.

- Duplicate invoices get paid twice.
- Totals don't match the PO; prices sit above the agreed contract price.
- Invoices arrive for goods never received.
- Month-end slows down while finance chases paper, and nobody can prove afterwards who approved what and why.

If mismatches happen weekly and checking is manual, this is your problem. If they don't, PayableFix is not for you — and we'll tell you so.

---

## Slide 3 — The product

PayableFix checks every supplier invoice against four things — purchase order, goods receipt, contract price, tax/total — explains any mismatch in plain language, routes the exception to a human approver with a limit, and records every step in a hash-chained audit trail.

- **AI reads and explains.** The explanation is plain language, with the evidence beside it.
- **Deterministic code decides.** The match is computed by code, not by the AI. The AI never decides approval, amounts, or permissions.
- **Humans approve.** A human always approves. The system never pays anyone, never posts to your ERP. Segregation of duties blocks self-approval.

---

## Slide 4 — How it works (the core flow)

1. **Upload** — a text-layer PDF invoice is uploaded and extracted.
2. **Match** — code checks it against the PO, GRN, contract price and totals.
3. **Explain** — mismatches are explained in plain language: duplicate, total vs PO, price vs contract, goods not received.
4. **Approve** — the exception goes to the right approver, within their limit; every step is written to the audit trail in the same transaction.

A demo of this flow takes 20 minutes, on synthetic data, with nothing of yours on screen.

---

## Slide 5 — Who it is for

- Businesses in Pakistan that buy repeatedly from the same suppliers, against purchase orders.
- Roughly 50–500 supplier invoices a month, a finance team of 2–10 people, and a separate approver.
- Manufacturing, distribution, retail and pharmacy chains — the pain is in the process, not the industry.

**Not for:** companies that need ERP integration today, automatic payments, multi-currency consolidation, or scanning from paper as the main input. We will say so plainly if that's you.

---

## Slide 6 — The pilot offer (4-week fixed-fee paid pilot)

- **Duration:** 4 weeks, fixed. Long enough to cover a month-end, short enough to stay cheap.
- **Scope:** one company, one approver, up to two clerks; historical or synthetic invoices only at first.
- **What we do:** set up your tenant, load historical invoices, train users (one session per role), meet weekly for 30 minutes.
- **What you do:** use PayableFix for real invoice checking during the pilot, give feedback weekly, name one person who owns the pilot.
- **Success measures agreed before the start:** exceptions caught that would otherwise have been missed (counted); time spent checking invoices, before and after (hours); at least one month-end completed using PayableFix; a go / no-go decision at the end, in writing.
- **Fee:** fixed fee for the pilot, agreed in writing before it starts. **[PROVISIONAL — founder confirmation required; see the pricing sheet.]**
- **After the pilot:** conversion to a flat per-organisation monthly subscription — no per-exception pricing, ever.

---

## Slide 7 — What the pilot is not

- Not a free trial, not a permanent deployment, not a promise of ERP integration, not a promise of any feature that does not exist today.
- Not a service-level promise (uptime, response time) beyond the free hosting that exists today.
- No exclusivity, no custom development, no data migration from your old system.
- A free pilot is not offered: a paid pilot is the honest signal that the problem is worth solving.

---

## Slide 8 — Limitations and prerequisites (read out loud)

- Text-layer PDFs only. Hosted OCR is disabled; scanned paper invoices need manual entry.
- PKR only. Mock ERP only — no live integration with your accounting system; no automatic posting, no payment execution.
- Hosted approvals, rejections and postings stay paused under a financial-action hold.
- Our hosted backup-and-restore drill has not yet passed, so we do not take live customer data yet; the pilot runs on historical or synthetic data.
- Fees already paid are not refunded unless the pilot agreement says so — agreed before the pilot, not at the exit.

---

## Slide 9 — Next steps

1. **20-minute discovery conversation** about how you check invoices today — research, not a sale.
2. **20-minute synthetic demo** of the core flow (upload → explanation → decision → approval).
3. **Qualification + pilot scope** — we agree success measures, the fee, and the exit in writing.
4. **4-week paid pilot** on historical or synthetic data.

*Contact: Abdullah Shafique, Founder & CEO of Elarigent. No customer names, no savings figures, and no claims beyond what is verified are made in this deck.*
