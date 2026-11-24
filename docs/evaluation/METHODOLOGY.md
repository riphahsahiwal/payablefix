# PayableFix OCR evaluation — methodology

How the OCR/document-processing numbers in `BASELINE.md` and `FINAL.md`
were produced. Everything here is reproducible from the repository at
`ocr/eval-improvements` (from `main @ f2ced52`) with the commands below.
No production system, no hosted data, no real invoice was involved:
all cases are synthetic, generated locally.

## Datasets

Two frozen synthetic sets, both generated deterministically by
`eval/generator.py` and stored under `eval/datasets/` (gitignored —
regenerate them; the generator is committed):

| Set | Command | Seed | Cases | What it is |
|-----|---------|------|-------|------------|
| V1 (text layer) | `eval/generator.py --out eval/datasets/frozen_test` | 42 | 200 | Clean text-layer PDFs: every field present, correct totals, no faults. Proves the text-layer path and the matcher. |
| RW (realistic) | `eval/generator.py --rw --seed 43 --out eval/datasets/frozen_test_rw` | 43 | 98 | The same invoices rendered as scans, poor scans, rotations, layout variants and OCR-hostile faults. Proves the OCR path. |

RW variant families (case counts sum to 98):

| Family | n | Fault |
|--------|---|-------|
| layout-compact | 10 | tight table layout, wrapped cells |
| scan | 10 | clean rendered scans (image-only PDFs) |
| scan-poor | 10 | low-DPI / noisy scans |
| rotated | 6 | pages rotated 90° / 180° (text layer) |
| missing-fields | 12 | a header field absent (total, PO, tax, …) |
| ocr-errors | 10 | OCR-hostile glyphs: split rows, misread pipes, dropped digits |
| credit-note | 6 | negative totals (must fail closed for approval) |
| expired-contract | 6 | contract prices past their validity window |
| currency-mismatch | 6 | non-PKR currency |
| rounding | 8 | sub-cent rounding differences |
| zero-qty | 4 | zero-quantity lines |
| partial-grn | 6 | GRN covers only part of the invoice |
| duplicate-near | 4 | near-duplicate invoice numbers |

Each case carries a `labels.json` entry with the ground-truth header
fields, line items, and the expected exception reasons (or `[]` for a
clean invoice). The generator also renders the PDFs; the RW scans are
image-only PDFs produced by rasterising the text layer at 150 DPI.

## Harness

`eval/runner.py`, run from `apps/api` with `PYTHONPATH=src`
(`make eval` for V1, `make eval-rw` for RW, which regenerates the RW
set first). The runner:

1. Extracts each case's PDF with the production extraction code
   (`extract_invoice_pdf`: pdfplumber text layer → PyMuPDF fallback →
   OCR fallback; see `apps/api/src/ap_invoice/extraction/`).
2. Runs the deterministic four-leg matcher over the extracted fields
   (PO, GRN, contract price, tax/total) with the production matching
   code — no stub, no mock.
3. Scores extraction and matching against the labels, and writes a
   Markdown + JSON report to `eval/reports/<name>/YYYY-MM-DD.{md,json}`.

The runner needs no database: extraction and matching are pure
in-process functions. The full API integration suite was NOT run as
part of this work (it needs the shared test database and is run
serially by the parent agent).

The OCR engine is selected by the `OCR_ENGINE` environment variable
(`rapidocr` default, `tesseract`, `paddleocr`). The scratch driver
`_bootstrap-logs/tmp/eval_driver.py` (gitignored) runs the harness
with an explicit engine and prints wall time and peak RSS; it is not
part of the shipped code.

## Metrics and denominators

Field metrics (vendor, date, invoice number, total, tax) are computed
over the cases that produced an extraction. A case whose extraction
fails outright contributes no field counts — it is reported
separately as an extraction failure, so a high field F1 never hides
missed documents. (Baseline RW: field counts are over 92 cases; the
6 rotated extraction failures are excluded from field counts and
counted as failures instead.)

| Metric | Definition |
|--------|------------|
| Field precision / recall / F1 | Per header field, exact match against the label (vendor comparison is space-insensitive: OCR drops spaces, e.g. `AlphaSteelLtd`). |
| Line-item accuracy | Matched truth lines / total truth lines, over all extracted cases. A line matches when SKU, quantity, unit price and amount all agree. |
| Duplicate recall | Near-duplicate cases flagged as duplicates / near-duplicate cases. `None` when the set has no duplicate-fault cases (the RW set has none — `duplicate-near` cases test near-duplicate numbering, not duplicate detection). |
| **Overbilling recall** | Overbilling-fault cases where the matcher raised `PRICE_ABOVE_CONTRACT` / total overbilling cases. Denominator = 12 in the RW set (3 layout-compact, 2 scan, 3 rotated, 4 ocr-errors). Each recovered case is +0.0833. **Gate: ≥ 0.95.** |
| False auto-approval rate | Faulty cases the pipeline would auto-approve (outcome `clear` on a faulty case) / faulty cases. **Gate: exactly 0.0.** This is the safety metric: a miss that sends a bad invoice to payment is worse than a miss that sends it to review. |
| Clean wrongly flagged | Clean cases given any exception reason / clean cases. A review-burden metric, not a safety metric: these invoices go to a human, they are not auto-approved. |
| Per-reason precision / recall / F1 | Per exception reason code, over all cases. |

## Reason policies and gates

The runner checks reasons under a policy recorded per case
(`reason_policy` in the labels):

- `exact`: predicted reasons must equal the expected set.
- `ocr-tolerant` (used for the RW scan/OCR families): a faulty case
  passes if the prediction intersects the expected reasons **or** any
  of the fail-safe reasons `{LOW_CONFIDENCE_FIELD, PO_NOT_FOUND,
  VENDOR_UNKNOWN}` — i.e. the invoice still lands in human review
  with a reason that explains why it could not be trusted. A clean
  case passes only if its predicted reasons are a subset of the
  fail-safe set (a clean scan may legitimately be sent to review
  because OCR was unsure, but it must not be accused of a real
  fault such as `TAX_MISMATCH` or `TOTAL_MISMATCH`).

`reason_checks_pass` is true when every case passes its policy.
`failure_count` counts cases failing the policy; the fail-safe design
means `failure_count` can be 0 while per-reason recall is well below
1.0 — the per-reason metrics are the truth about what the matcher
actually detected, and they are always reported alongside the gates.

Gates (from `eval/runner.py`): field F1 ≥ 0.95 per field,
line accuracy ≥ 0.90, duplicate recall ≥ 0.98 (when applicable),
**overbilling recall ≥ 0.95**, **false auto-approval rate == 0**.
The 0.95 overbilling gate was not changed during this work.

## What the harness does NOT score

The runner scores vendor, date, invoice number, total and tax only.
It does **not** score subtotal, currency, or the PO reference as
fields — a wrong subtotal or currency is caught only indirectly,
through the reason codes (`TOTAL_MISMATCH`, `CURRENCY_MISMATCH`,
`PO_NOT_FOUND`). This is a known gap in the harness, recorded here
rather than patched mid-evaluation: adding scoring would change the
frozen metrics' meaning. See `FINAL.md` § "Still open".

The runner also does not record which OCR engine produced a report;
the engine is recorded in the driver's stdout and in the report
filenames used in this evaluation (`rw-baseline-rapidocr`,
`rw-fix123`, …). The assessment's §13D ask to record the engine in
the report itself remains open.

## Resource measurement

Wall time and peak RSS are measured by the scratch driver around the
whole harness run (including model load) with `resource.getrusage`.
RapidOCR loads its PP-OCR models once per process (~20 s, ~1.2 GB
peak RSS in-process — above the 512 MB Render free tier; OCR is
disabled on hosted, and this evaluation does not change that).
Tesseract runs as a child process; its isolated peak RSS is 148 MB
(measured separately, 2026-11-18).
