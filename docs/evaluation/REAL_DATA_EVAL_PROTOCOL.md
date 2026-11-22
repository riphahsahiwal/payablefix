# Real-data eval protocol — DRAFT (E-08)

**Status: DRAFT protocol only. Not in force. Nothing in it is
executed until pilot time.** Execution requires, in order: D-05
(pilot terms — DPA / privacy / retention / deletion — approved,
professionally reviewed where the drafts say so), D-02 (hosted
backup + restore drill done, so real invoices are not held on a
system with no recovery path), and E-02 (a first pilot customer
exists and has given written consent for eval use). Until all three
hold, every quality number stays synthetic-only — the synthetic
baselines below are the only measurements that exist, and no real
customer data enters the repo, the eval sets, or any free LLM
endpoint.

## Purpose

Synthetic fixtures measure the system against invoices it was built
to read. Real invoices are messier — handwriting-adjacent layouts,
supplier-specific formats, scan artefacts the generator never
produces. This protocol measures the same metrics on the pilot's
first real invoices, so the first real customer is not the first
real test conducted blind: the numbers are reported with the same
definitions as the synthetic eval, and any gap between synthetic
and real is stated plainly instead of hidden behind the synthetic
headline.

## Scope: the pilot's first 20 invoices

- **N = 20** real invoices from the first pilot customer (the
  first 20 uploaded in the pilot, in upload order — no cherry
  picking). If fewer than 10 arrive in the pilot window, report
  the count and do not publish rates (a denominator under 10 makes
  recall figures meaningless).
- Invoices already in the exception queue count the same as clean
  ones: the set is the first 20, whatever their outcomes.
- The protocol covers extraction + matching quality only. It does
  not cover approval behaviour, ERP posting, or commercial terms.

## Consent and handling (before any invoice is touched)

1. **Written consent** from the pilot customer, scoped to eval use:
   their invoices may be processed by the pilot system and labelled
   for this eval. No training use, no sharing with third parties,
   no use beyond the pilot. (PRD: "real samples need written
   permission.")
2. **No free LLM endpoints.** Real invoice content never goes to a
   free-tier LLM API. Production runs with `LLM_PROVIDER=none`;
   the eval uses the same deterministic extraction + matching path
   as the synthetic runs.
3. **No copies outside the pilot.** Labels and measurements live in
   the pilot tenant (or a private file under the founder's control,
   never committed to the repo). No real invoice, label, or
   extracted field is added to `eval/datasets/` or any tracked file.
4. **Retention and deletion** follow the approved retention policy
   (D-05). When the pilot ends or the customer withdraws consent,
   the labels and any local copies are deleted per the deletion
   procedure; the deletion itself is recorded.
5. **Anonymization is not assumed.** Vendor names, invoice numbers
   and amounts are the match inputs — they cannot be stripped
   without destroying the measurement. The protection is access
   control + consent + deletion, not anonymization. If the customer
   requires anonymization, that is a separate negotiation before
   the eval starts, and any anonymized set is labelled as such
   (its numbers are not comparable to the raw set).

## Labelling (ground truth)

A human (founder or AP clerk — never the system) labels each of the
20 invoices from the source document, before seeing the system's
output:

- Header fields: vendor name, invoice date, invoice number, PO
  number, currency, subtotal, tax total, total — the same eight
  fields the synthetic runner scores (C-11(b)).
- Lines: line number, SKU, description, quantity, unit price,
  amount, tax rate (same shape as the synthetic labels).
- Expected outcome: the correct match result for that invoice
  (clean, or the exception reasons a human would raise), decided
  from the PO / GRN / contract price the customer supplies with the
  invoice. Where the customer cannot supply a PO/GRN/contract
  price, the invoice is labelled "no reference data" and excluded
  from the reason-recall denominators (but still counted for field
  and line accuracy).

Labels are recorded once, frozen before the eval run, and never
edited to match the system's output — a label changed after seeing
the output is not ground truth.

## Measurement (same definitions as the synthetic eval)

Run the eval runner's metric set over the 20 labelled invoices
(`docs/evaluation/METHODOLOGY.md` §metrics for the definitions):

| Metric | Synthetic baseline (for comparison) |
|---|---|
| Field F1 (8 fields) | 1.0 text-layer; 0.941 RapidOCR (fields) |
| Line-item accuracy | 1.0 text-layer; 0.815 RapidOCR |
| Per-reason precision / recall / F1 | PRICE_ABOVE_PO recall 0.5 (synthetic RW) |
| Duplicate recall | 1.0 (synthetic v1); n/a on synthetic RW |
| Overbilling recall | 0.5 PRICE_ABOVE_PO (synthetic RW) |
| False auto-approval rate | **0.0 (hard gate — must stay 0.0 on real data too)** |
| Clean wrongly flagged | 0.3462 (synthetic RW — review burden, not safety) |

Report the real numbers alongside the synthetic baselines with the
deltas. **No pass/fail gate is set for real data yet** — the only
hard rule is the false auto-approval rate: if it is not 0.0 on the
real set, that is a safety finding, the pilot stops auto-clearing,
and the founder is told immediately. Every other metric is reported,
not gated; a real-data field F1 below the synthetic baseline is
expected (messier input) and is reported as a gap with its causes,
not hidden.

## Execution steps (at pilot time only)

1. Confirm D-05, D-02, E-02 all hold (see above). If any does not,
   stop — do not start.
2. Collect the first 20 invoices + their PO/GRN/contract references
   from the customer, with written consent on file.
3. Label all 20 from the source documents (see "Labelling").
   Freeze the labels.
4. Run the invoices through the pilot system exactly as a pilot
   user would (upload → extraction → match → human review in the
   exception queue). Do not re-run, tune, or re-upload to improve
   the numbers — the eval measures the pilot as run.
5. Compute the metrics from the system's recorded outputs and the
   frozen labels. Do not hand-edit system outputs to match labels.
6. Write the results (template below) and file them with the pilot
   record. Tell the founder the false auto-approval rate first.

## Results template (fill in at pilot time)

| Item | Value |
|---|---|
| Pilot customer | (name — in the pilot record, not in the repo) |
| Invoices in set (N) | / 20 |
| Invoices with reference data (PO/GRN/contract) | / N |
| Field F1 (8 fields) | |
| Line-item accuracy | |
| Per-reason recall (worst reason) | |
| Duplicate recall | |
| Overbilling recall | |
| **False auto-approval rate** | (must be 0.0) |
| Clean wrongly flagged | |
| Main causes of real-vs-synthetic gaps | |
| Consent on file? (Y/N, date) | |
| Labels deleted after eval? (Y/N, date) | |
