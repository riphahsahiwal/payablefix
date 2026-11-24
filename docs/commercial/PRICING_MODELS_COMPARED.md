# PayableFix — Pricing Models Compared

**Scope:** pricing models for the first paid pilot and beyond — analysis only.
**Status:** 2026-11-22.
**The rule that governs all of this (from `PRICING_DISCOVERY.md`): no price
exists.** The founder sets the price (gate C-3), after discovery. **This
document publishes no prices and makes no binding offers.** Any number in this
document is either a model's structure or a clearly labelled hypothetical
illustration — never a price.
**Relationship to existing documents:** the discovery *process* (phases 1–5:
cost of the problem first, what they pay today, budget, value anchors, pilot
fee only after phases 1–4) is `docs/commercial/PRICING_DISCOVERY.md`
(`docs/commercial-readiness` branch). This document compares the *models* —
it does not repeat the discovery phases.

## Pricing hypotheses (to be tested in discovery — not facts)

| # | Hypothesis | How it gets tested |
|---|---|---|
| PH-1 | The buyer pays for time saved on exceptions, not for invoices processed | Discovery phase 1–2: what does the manual work cost today (hours × hourly cost, duplicate payments, month-end delay)? |
| PH-2 | A small finance team will pay a flat monthly fee more readily than a
      per-invoice fee (predictability beats precision at small volume) | Discovery phase 3–4: budget shape — do they budget flat subscriptions or per-unit costs? |
| PH-3 | The first customer will pay for a pilot only if success is measured and
      the exit is agreed in advance | Pilot willingness questions (validation kit `PAID_PILOT_CRITERIA.md` §8) + trial acceptance criteria (`BUYING_PROCESS_AND_OBJECTIONS.md` Part 3) |
| PH-4 | Per-exception pricing misaligns incentives (the product is paid more when
      the customer has more problems) | Test in discovery: ask whether they would prefer to pay for exceptions found or for exceptions resolved — record the answer, do not assume it |
| PH-5 | A setup fee is acceptable only if onboarding work is real and visible
      (data loading, PO/GRN/contract setup, training) | Discovery: ask what onboarding they expect and what they would pay for — do not assume a setup fee is welcome |

## Models compared

| Model | How it works | Pros | Cons | Fit for PayableFix now |
|---|---|---|---|---|
| **Per organisation (flat monthly/annual)** | One fee per customer organisation, regardless of volume | Predictable for the buyer; simple to sell, invoice, and support; matches PH-2 | A very small customer overpays relative to volume; a very large customer underpays (and may overload free-tier hosting) | **Best candidate for the first pilot** — simple, predictable, and the pilot's real question is "does it work", not "how many invoices" |
| **Per invoice processed** | Fee per invoice uploaded/matched | Scales with usage; feels fair at low volume | The buyer pays for invoices that matched cleanly (no work saved); incentivises the customer to upload less; metering and disputes over counts | Weak for now — metering, counting disputes, and the "pay for clean matches" problem; revisit when volume is proven |
| **Per exception handled** | Fee per exception raised/resolved | The buyer pays for the work the product does | Misaligned: the product earns more when the customer has more problems (PH-4); penalises the customer for bad supplier data; exception counts are contestable | **Not recommended** — the incentive problem is structural, not fixable by wording |
| **Tiered (volume bands)** | Flat fee per band (e.g. up to N invoices/month, then the next band) | Predictable within a band; scales with growth | Band edges create disputes ("we were 3 invoices over"); needs volume data to set the bands — no volume data exists yet | Candidate for after the first pilot, once real volume is known; bands must be set from pilot data, not guessed |
| **Paid pilot (fixed fee, fixed term)** | One fee for a bounded pilot (fixed duration, users, volume, success measures, exit criteria) | De-risks the first sale; the fee is for learning, not for a promise; clean exit | It is not a recurring model — the pilot must convert to one of the models above, or the customer churns at the end | **Recommended for the first customer** — this is the model the pilot preparation doc is built around |
| **Setup fee (one-off)** | One-off fee for onboarding (data loading, reference-data setup, training) | Pays for real onboarding work; signals the pilot is serious | Easily perceived as paying for the privilege of being the first customer; if onboarding is light, the fee is unjustifiable | Only if onboarding work is real and itemised — see the pilot preparation doc; never a hidden fee |

## Candidate recommendation (for the founder — not a decision)

1. **First customer: paid pilot, fixed fee, fixed term** (see
   `PAID_PILOT_PREPARATION.md`). The fee is set by the founder after pricing
   discovery (phases 1–4) — not by this document.
2. **Conversion after the pilot: per-organisation flat fee**, with tiers
   introduced only once pilot data shows the real volume distribution.
3. **Do not use:** per-exception pricing (misaligned incentives); per-invoice
   pricing before metering and counting are proven and agreed.
4. **Setup fee:** only as an itemised part of the pilot, if the onboarding
   work justifies it — decided per pilot, by the founder.

## Discovery questions (for the pricing conversation — after phases 1–4)

These supplement `PRICING_DISCOVERY.md`; ask them only after the cost of the
problem and what they pay today are established:

1. "Would a flat monthly fee or a per-invoice fee fit how you budget?"
2. "If we ran a bounded pilot — fixed weeks, fixed users, success measures
   agreed in advance — what would that be worth to you?" (Record the number
   as *their* anchor, not as a price.)
3. "What would make a pilot fee feel fair — and what would make it feel like
   paying to be a test subject?"
4. "After a pilot, would you rather pay flat, or by volume — and what volume
   would you expect?"
5. "Is there a setup or onboarding effort on your side that we should price
   honestly, rather than hide?"

## What not to do

- Do not publish a price list, a rate card, or a "starting at" figure.
- Do not make a binding offer — every fee is agreed per pilot, by the founder.
- Do not anchor on the ROI template's illustrative worked example — those
  numbers are labelled illustrative and belong to no customer.
- Do not offer a free pilot to overcome an objection (O-8) — pricing is a
  founder decision; a free pilot also removes the only honest signal of
  willingness to pay (see the validation kit `PAID_PILOT_CRITERIA.md`).
- Do not set tiers or bands from guessed volumes — pilot data first.

## Related documents

- `docs/commercial/PRICING_DISCOVERY.md` (discovery phases),
  `ROI_TEMPLATE.md` (formulas + illustrative example),
  `PAID_PILOT_SCOPE.md` (scope template)
  (`docs/commercial-readiness` branch).
- `PAID_PILOT_PREPARATION.md`, `BUYING_PROCESS_AND_OBJECTIONS.md`,
  `CURRENT_WORKFLOW_QUESTIONNAIRE.md` (this folder).
- `docs/validation/PAID_PILOT_CRITERIA.md` (the eight questions a paid pilot
  must answer, `docs/validation-kit` branch).
