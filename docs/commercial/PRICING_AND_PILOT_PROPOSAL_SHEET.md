# PayableFix — Pricing and Pilot Proposal Sheet

> **DRAFT — for founder review only. $0 preparation. Limitations disclosed throughout. Not a binding offer. EVERY FIGURE ON THIS SHEET IS PROVISIONAL and requires founder confirmation before it is quoted to any prospect. Do not publish this sheet, quote it, or put it in a proposal until the founder confirms the actual fee.**
>
> Basis: `docs/commercial/FR11_PRICING_APPROVAL_PACK.md` (FR-11, 2026-11-25) and `docs/commercial/PRICING_MODELS_COMPARED.md`. Evidence status: 0 interviews, 0 contacts, 0 commitments, 0 paying customers. No willingness-to-pay evidence exists.

## 1. Commercial structure (recommended, not decided)

| Element | Position |
|---|---|
| First customer | Paid pilot, fixed fee, fixed term |
| Pilot duration (working proposal) | **4 weeks** (standard 6–8 weeks where the prospect's month-end must be covered; 12 weeks extended only by agreement) |
| After conversion | Flat per-organisation subscription (one fee per organisation, regardless of volume); tiers only once pilot data shows the real volume distribution |
| Per-exception pricing | **No** — structural misalignment (the product earns more when the customer has more problems) |
| Per-invoice pricing | **No, for now** — metering and counting disputes; revisit when volume is proven |
| Setup fee | Only when separately itemised; PKR 0 in the central case |
| Free pilot | **No** — a free pilot removes the only honest signal of willingness to pay |
| Refunds | Fees already paid are not refunded unless the pilot agreement says so |

## 2. Provisional figures (hypothesis — NOT approved pricing)

| Item | Provisional figure | Range to test in discovery |
|---|---|---|
| **4-week paid pilot, fixed fee** | **PKR 150,000** (one fee, 4 weeks, one company, one approver, up to two clerks, success measures + exit agreed in advance) | PKR 100,000 – 200,000 |
| **Conversion: flat per-organisation subscription** | **PKR 50,000 / month** | PKR 40,000 – 75,000 / month |
| Setup fee | PKR 0 in the central case | — |

**Arithmetic (so the founder can see the reasoning, not because the numbers are facts):** operating cost once paid rungs trigger is ~$41/mo ≈ PKR 11,500/mo at the provisional PKR 280/USD rate (Supabase Pro $25 + Render Starter $7 + Netlify Personal $9; all estimates from public pricing pages, Nov 2026, nothing authorised or spent). PKR 50,000/mo is ~4.3× that cost basis; PKR 150,000 is 3× the monthly subscription. If discovery shows the cost basis is wrong, the multiples move with it.

**⚠️ Discrepancy to resolve:** the task brief mentioned a "provisional PKR 10,000/mo pilot hypothesis". That figure does **not** appear in the FR-11 pack and is inconsistent with it (PKR 10,000/mo would be below the ~PKR 11,500/mo operating-cost basis alone). This sheet follows FR-11. The founder should confirm which figure, if either, is the intended hypothesis — do not quote either until he does.

## 3. Cost basis ($0 now; paid rungs deferred until revenue)

| Item | Cost now | When it bites |
|---|---|---|
| Docs, code, local test DBs, eval harness, GitHub, CI | $0 | — |
| Supabase Pro (daily backups, 8 GB, never pauses) | $0 now; $25/mo when triggered | Hosted backup gate (FR-01/FR-04) — founder spend decision, not yet made |
| Render Starter (API always-on) | $0 now; $7/mo when triggered | First live demo/pilot where a 1-min cold start is unacceptable |
| Netlify Personal | $0 now; $9/mo when triggered | Only if publish cadence + traffic outgrow 300 free credits/mo |
| **Realistic first rungs together** | **$41/mo once triggered** | — |

The pilot fee is revenue, not spend; it is set by the founder after discovery, never invented on a call. Founder time across a 4-week pilot (onboarding, reference-data setup, weekly reviews, pilot-close reporting) is roughly 15–20 hours; no hourly rate is assumed because none has been evidenced.

## 4. What the pilot fee covers (proposal)

- Tenant setup and loading of historical/synthetic invoices, POs, GRNs and contract prices.
- User training (one session per role).
- Weekly 30-minute review meetings (4 total).
- Fixing defects that block the agreed pilot scope. New features are not built during the pilot.
- Pilot-close report and the written go / no-go decision.

## 5. Limitations stated with the price

The price conversation must state with the fee: the hosted product reads text-layer PDFs only; hosted OCR is disabled and scanned invoices need manual entry; PKR only; mock ERP only (no live integration, no posting, no payment); hosted approvals/rejections/postings stay paused under the financial-action hold; the hosted backup-and-restore drill has not yet passed, so no live customer data is taken in the first pilot. A prospect whose intake is mostly scanned paper is disqualified for the first pilot — do not price around it.

## 6. How the fee is set (founder decision)

Run pricing discovery phases 1–4 (`PRICING_DISCOVERY.md`) in order — (1) cost of the problem, (2) what they pay today, (3) budget and buying process, (4) value anchors in their words — and set the pilot fee only after phases 1–4. If discovery contradicts §2, discovery wins and §2 is revised in writing with the new evidence cited. Founder reply format: `FR-11: paid pilot fee [amount], [4/6-8/12] weeks, converts to flat per-organisation fee; fees non-refundable unless the agreement says otherwise`.
