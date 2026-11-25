# PayableFix — FR-11 Pricing: Approval Pack + Provisional PKR Recommendation

**Scope:** FR-11 (D-04). Commercial structure approval + provisional PKR
pricing recommendation. **Status:** APPROVAL PACK for the founder.
**No price in this document is approved pricing.** The recommendation in
§3 is a hypothesis to test in discovery, not a price, not an offer, and
not a rate card. Do not publish it, quote it to a prospect, or put it in
a proposal until the founder confirms the actual fee.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews, 0 contacts, 0 commitments, 0 paying
customers. No willingness-to-pay evidence exists. Every input assumption
in §3 is marked PROVISIONAL and lists what discovery must confirm.

## 1. Commercial structure (recommended for founder approval)

| Element | Recommendation | Source |
|---|---|---|
| First customer | **Paid pilot, fixed fee, fixed term** — one fee for a bounded pilot (fixed duration, users, volume, success measures, exit criteria) | `PRICING_MODELS_COMPARED.md` (candidate recommendation 1); FR-11 register |
| Pilot duration (working proposal) | **Four weeks** as the working proposal; standard 6–8 weeks where the prospect's month-end must be covered; 12 weeks extended only by agreement. Duration is agreed before the pilot starts and is not extended silently — an extension is a new agreement | `PAID_PILOT_SCOPE.md` Part 2 (4 weeks fixed); `PAID_PILOT_PREPARATION.md` §3 |
| After conversion | **Flat per-organisation subscription** (one fee per customer organisation, regardless of volume). Tiers only once pilot data shows the real volume distribution — bands must be set from pilot data, not guessed | `PRICING_MODELS_COMPARED.md` (candidate recommendation 2) |
| Per-exception pricing | **No.** Structural misalignment: the product earns more when the customer has more problems (hypothesis PH-4) | `PRICING_MODELS_COMPARED.md` |
| Per-invoice pricing | **No, for now.** Metering and counting disputes; the buyer pays for clean matches (no work saved). Revisit when volume is proven | `PRICING_MODELS_COMPARED.md` |
| Setup fee | **Only when separately itemised** — onboarding work that is real and visible (data loading, PO/GRN/contract setup, training). Never a hidden fee; never charged for light onboarding | FR-11 register; `PRICING_MODELS_COMPARED.md` |
| Refunds | Fees already paid are **not refunded unless the pilot agreement says so** — agreed before the pilot, not at the exit | FR-11 register |
| Free pilot | **No.** A free pilot removes the only honest signal of willingness to pay | `PRICING_MODELS_COMPARED.md` ("What not to do"); O-8 |

**Founder reply format:** `FR-11: paid pilot fee [amount], [4/6-8/12]
weeks, converts to flat per-organisation fee; fees non-refundable unless
the agreement says otherwise`. Completion evidence: the founder's reply
recorded with the fee, pilot duration, and conversion terms; price
recorded in the product docs.

## 2. Cost basis (what the recommendation is built on — estimates, not quotes)

Source: `docs/project/COST_AND_FREE_TIER_REVIEW.md` §9 (public pricing
pages, Nov 2026, marked as estimates; nothing authorized or spent).

| Cost rung | Estimate (USD/mo) | When it bites |
|---|---|---|
| Supabase Pro (daily backups 7 days, 8 GB, never pauses) | $25 | The hosted backup gate (FR-01/FR-04) — the first real cost conversation; Pro itself is a founder spend decision, not yet made |
| Render Starter (API always-on, still 512 MB) | $7 | First live demo / pilot where a 1-min cold start is unacceptable |
| Netlify Personal (1,000 credits) | $9 | Only if publish cadence + traffic outgrow 300 free credits/mo (one publish = 15 credits) |
| **Realistic first rungs together** | **$41/mo** | Personal + Starter + Pro |
| Worst case, all first rungs at once (incl. Render Standard $25 for >512 MB) | ~$61–66/mo | Only if OCR moves into the API service (deferred) — not the pilot case |
| Stays $0 regardless | Docs, code, local test DBs, eval harness, GitHub, CI | — |

**What the fee must cover:** the paid rungs above once triggered, plus
founder time across a 4-week pilot (onboarding, reference-data setup,
labelling support, weekly reviews, pilot-close reporting — roughly
15–20 founder hours; no hourly rate is assumed or stated here because
none has been evidenced). The pilot fee is revenue, not spend; it is set
by the founder after discovery, never invented on a call.

## 3. Provisional PKR pricing recommendation (HYPOTHESIS — not approved pricing)

### Assumptions (all PROVISIONAL — each must be confirmed, see §4)

| # | Assumption | Status |
|---|---|---|
| A1 | USD → PKR conversion at **PKR 280 per USD**, for arithmetic only | PROVISIONAL — confirm the rate at the pricing date; do not treat 280 as a market fact |
| A2 | Monthly operating cost once paid rungs trigger: $41/mo ≈ **PKR 11,500/mo** (worst case $66 ≈ PKR 18,500/mo) | From §2 estimates (Nov 2026 public pricing); re-check before pricing |
| A3 | A first-pilot fee should be roughly **3 months of the conversion subscription** (pilot premium for onboarding + bounded learning + exit work) | Working rule, not evidence — discovery must confirm or break it |
| A4 | A Pakistani PO-based finance team with a named manual-cost problem will pay a flat monthly fee more readily than a per-unit fee (PH-2) | Hypothesis PH-2, untested — 0 interviews |
| A5 | The pilot customer is a manufacturer / wholesaler / distributor with email-or-PDF intake and a finance manager or CFO buyer (FR-13 profile) | Profile hypothesis, untested |
| A6 | No setup fee in the central recommendation — onboarding for the first pilot is founder time bundled into the pilot fee, itemised separately only if the onboarding work justifies it | Per §1; discovery must confirm what onboarding they expect |

### Recommendation (hypothesis)

| Item | Recommended hypothesis | Range to test in discovery |
|---|---|---|
| **4-week paid pilot, fixed fee** | **PKR 150,000** (one fee, 4 weeks, one company, one approver, up to two clerks, success measures + exit agreed in advance) | PKR 100,000 – 200,000 |
| **Conversion: flat per-organisation subscription** | **PKR 50,000 / month** | PKR 40,000 – 75,000 / month |
| Setup fee | PKR 0 in the central case; itemised separately only if onboarding work justifies it | — |

**Arithmetic check (so the founder can see the reasoning, not because
the numbers are facts):** PKR 50,000/mo is ~4.3× the PKR 11,500/mo
operating cost at A2 — the multiple pays for founder time, support, and
the bounded pilot risk the subscription does not carry. PKR 150,000 is
3× the monthly subscription (A3). At the top of the range (PKR 75,000/mo)
the multiple is ~6.5×; at the bottom (PKR 40,000/mo) it is ~3.5×. If
discovery shows the operating-cost basis (A2) is wrong, the multiples
move with it — the recommendation is anchored to the cost basis, not to
a round number.

**What this recommendation is not:** it is not the Solo $49 placeholder
(that figure belongs to a different product's ladder and is NOT approved
for PayableFix — decision package §5.1); it is not derived from any
customer's stated willingness to pay (none exists); it is not a rate
card; it must not be quoted to a prospect.

## 4. What discovery must confirm (falsification conditions)

Run pricing discovery phases 1–4 (`PRICING_DISCOVERY.md`) before any
fee is set, in order: (1) cost of the problem, (2) what they pay today,
(3) budget and buying process, (4) value anchors in their words — the
pilot fee only after phases 1–4 (`PRICING_MODELS_COMPARED.md`
discovery questions).

| Check | Confirms | If it fails |
|---|---|---|
| Their manual cost (hours × hourly cost, duplicate payments, month-end delay) exceeds the pilot fee by a clear multiple | A3, and that the pilot fee is worth discussing at all | Revise the fee down or decline the prospect — do not discount on the call |
| Their stated willingness-to-pay anchor (their number, recorded as theirs) is at or above PKR 100,000 for the pilot | The range in §3 | If anchors cluster below PKR 50,000/mo, the §3 recommendation is **wrong** and must be rewritten from discovery evidence, not defended |
| They budget flat subscriptions (not per-unit costs) | A4 / PH-2 | If they budget per-unit, revisit per-invoice — do not force flat |
| A named buyer + named budget signal exist | E-02 qualification | Without both, no pilot is proposed regardless of price |
| What onboarding they expect and would pay for | A6 (setup-fee position) | If onboarding is light, no setup fee — ever, for that pilot |
| FX reality at pricing date | A1 | Recompute PKR figures at the confirmed rate; record the rate and date |

**Rule:** the price is set by the founder after discovery (gate C-3).
If discovery contradicts §3, discovery wins and §3 is revised in writing
with the new evidence cited. Never revise the recommendation to match a
single prospect's anchor without recording that it was their anchor.

## 5. Scan-limitation disclosure in pricing conversations

The price conversation must not imply the product reads scans: state
with the fee that the hosted product reads text-layer PDFs only, hosted
OCR is disabled, and scanned invoices need manual entry (measured
overbilling recall on scanned-style documents: Tesseract 0.75, RapidOCR
0.5833 vs the 0.95 gate). A prospect whose intake is mostly scanned
paper is disqualified for the first pilot (D8) — do not price around it.

## Related documents

- `docs/commercial/PRICING_DISCOVERY.md` (phases 1–5),
  `PRICING_MODELS_COMPARED.md`, `ROI_TEMPLATE.md`,
  `PAID_PILOT_SCOPE.md`, `PAID_PILOT_PREPARATION.md`
- `docs/project/COST_AND_FREE_TIER_REVIEW.md` §9 (cost basis);
  `FOUNDER_DECISION_REGISTER.md` FR-11; decision package §5.1
- `docs/commercial/FR13_DISCOVERY_KIT_INDEX.md` (discovery that sets the price),
  `E02_CUSTOMER_ACQUISITION_AND_PAID_PILOT_SIGNING.md` (signing)
