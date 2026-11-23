# Real-data validation protocol (E-08) — DRAFT

**Status:** DRAFT for founder approval (FR-27). DO NOT EXECUTE.
Execution waits for: the full FR-27 permission ladder (all nine
rungs, in order), a pilot customer with real invoices, and that
customer's consent. No real customer data exists today; nothing
in this document authorizes collecting, loading, or measuring
any.
**Scope:** the pilot's first real invoices, in the pilot
customer's own tenant (never the two pilot-user demo tenant).
Synthetic-only rule stays in force until the ladder is walked.

## Why this protocol exists

Every quality number the product quotes today is measured on
synthetic fixtures: overbilling recall 1.0 and 0 false
auto-approvals on the RW set, V1 text-layer set 200/200 perfect,
clean-wrongly-flagged 0.3462 (review burden, not safety). Real
invoices will be messier — different layouts, scan quality,
vendor naming, tax treatments — and the first real customer is
the first real test. This protocol measures, on real invoices,
whether the synthetic numbers hold, before real data is trusted
for decisions at any scale.

## Preconditions (all must hold before step 1)

1. FR-27 ladder walked in order: OPEN-1 ruled; release approved
   (FR-02, FR-03) and merged; deployment + hosted verification
   passed; recovery gate met (FR-01 + FR-04 — binary); hosted
   session-expiry verified (FR-19); currency policy + credit-note
   workflow specified (FR-06, FR-07, FR-08); pilot terms agreed
   (FR-10) and price set (FR-11); first ERP chosen (FR-12);
   hosted hold lifted (FR-05).
2. Pilot customer signed (one company, one approver, up to two
   clerks, four weeks — see FR-27).
3. Written consent from the customer covering exactly §1 below
   (what is measured, what leaves their system — nothing but
   counts and reason codes — and who sees the report).
4. The pilot tenant is created fresh with RLS verified for the
   new tenant BEFORE any data loads (FR-27 product impact).

## §1 — Consent (what the customer agrees to)

- The pilot's first 20 real invoices (the first spot-check set;
  size per FR-27 recommendation — the founder may amend the
  number when approving FR-27) are processed through the normal
  pipeline (extraction → deterministic match → exception review
  → human approval) in the pilot tenant.
- Labelling: the customer's approver labels each invoice's
  correct outcome (which exceptions, if any, are real; the true
  vendor, PO, quantities, prices, totals) — the approver is the
  ground truth, not the system.
- Anonymization: NO invoice text, vendor name, amount, or
  document image leaves the customer's system. Extraction runs
  inside the pilot tenant; only aggregate counts and reason
  codes are reported out (§4). Any invoice the customer marks
  sensitive is excluded from the set and replaced by the next
  invoice (record the exclusion count, not the reason).
- The customer may withdraw any invoice from the set at any time
  before the report is written; withdrawn invoices are deleted
  from the labelled set and their counts removed.

## §2 — The labelled spot-check set

- **Set:** the pilot's first 20 real invoices, in arrival
  order (no cherry-picking — the first 20 are the set, even if
  some are messy). Excluded/sensitive invoices are replaced by
  the next arrival, in order.
- **Labelling (by the customer's approver, before seeing the
  system's verdict where possible):** for each invoice — true
  vendor, true PO number, true line quantities / unit prices /
  amounts, true subtotal / tax / total, and the true exception
  list (which of DUPLICATE_INVOICE, VENDOR_UNKNOWN,
  PO_NOT_FOUND, PO_CLOSED, CURRENCY_MISMATCH,
  PRICE_ABOVE_CONTRACT, PRICE_ABOVE_PO, QTY_EXCEEDS_GRN,
  TAX_MISMATCH, TOTAL_MISMATCH, LOW_CONFIDENCE_FIELD apply, or
  "clean").
- **Storage:** labels live in the pilot tenant only, in a form
  the approver can audit (one row per invoice: invoice id,
  label, labeller, timestamp). Labels are never exported.

## §3 — Measurement (same gates as the synthetic eval)

Run the system's verdict for each of the 20 against the label
(the eval harness's scoring, applied to real invoices — do not
invent new gates for the first run):

| Metric | Gate (same as synthetic) | What it means |
|---|---|---|
| Overbilling recall | ≥ 0.95 | Of the truly-overbilled invoices, how many the system flagged (any exception, not silent `clear`) |
| False auto-approval rate | 0.0 | Invoices the system cleared (`matched`) that were in fact wrong — the safety gate; any value above 0 stops the pilot (§5) |
| Per-reason recall | reported, no gate on first run | Which reasons the system catches vs misses on real layouts (expect PRICE_ABOVE_PO / PO_NOT_FOUND to be the weak cells, as on synthetic scans) |
| Clean-wrongly-flagged | reported, no gate | Review burden on real invoices (synthetic: 0.3462) — the number that sizes the approver's workload |

- **Do not re-tune on this set.** The 20 invoices are a
  measurement, not training data. If the gates fail, the
  response is §5 (stop + decide), not a quiet threshold change
  or a matcher tweak against the set. Any tuning afterwards uses
  a FRESH set, never this one (a spent set is never re-used for
  tuning — same rule as the synthetic TEST corpus).
- **OCR note:** record the extraction method per invoice
  (text-layer vs OCR engine) and the engine used; OCR misses on
  real scans are expected to concentrate in `PO_NOT_FOUND`
  (the `P0-` confusion) and `LOW_CONFIDENCE_FIELD`.

## §4 — Reporting (counts and reason codes only)

The report that leaves the pilot tenant contains ONLY:

- The four metrics above (counts + rates), per-reason
  recall table, extraction-method split.
- The number of invoices excluded as sensitive (count only).
- The number of labelling disagreements resolved (count only)
  and how (approver's label is final).

It contains NO invoice text, vendor names, amounts, PO
numbers, document images, or per-invoice detail. The full
per-invoice comparison stays inside the pilot tenant, visible
to the customer's approver and the founder only.

## §5 — Stop rules (decided before the first invoice)

- **False auto-approval > 0:** STOP real-data processing
  immediately. No further real invoices are processed until the
  founder decides (fix + re-measure on a fresh set, or end the
  pilot). The cleared-but-wrong invoice is handled as a
  genuine-correction case (N-01 workflow, once it exists; until
  then, outside the system with a recorded reason).
- **Overbilling recall < 0.95:** do not expand beyond the 20.
  The pilot continues on the 20 only (review-heavy), or pauses,
  at the founder's decision. Record the miss pattern
  (which reasons, which layouts) as the tuning input — for a
  fresh set, not this one.
- **Gates pass:** the pilot may proceed to its normal volume,
  with weekly re-measurement on the next 20-invoice window
  (same metrics, same reporting rule) for the pilot's duration.

## §6 — After the pilot

- The labelled set is retained per the agreed retention policy
  (FR-10) or deleted at the customer's request — the customer's
  call, recorded in writing.
- The metrics (not the invoices) feed the product's quality
  record: synthetic numbers stay labelled synthetic; real
  numbers are reported separately, with the set size (n=20) and
  the pilot's industry stated, never blended into a single
  headline.
- Any matcher/extraction change motivated by the real-data
  findings is validated on a fresh synthetic run AND a fresh
  real set before it ships.

## Execution checklist (at pilot time, not now)

- [ ] FR-27 ladder complete (all nine rungs, recorded)
- [ ] Customer consent in writing (§1)
- [ ] Pilot tenant created, RLS verified before data loads
- [ ] First 20 invoices identified in arrival order
- [ ] Labels recorded by the approver (§2)
- [ ] Metrics computed (§3), report written (§4)
- [ ] Stop rules applied (§5), founder decision recorded
