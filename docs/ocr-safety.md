# OCR safety (Phase 2 P5, 2026-11-15)

## Severely faded scans · 20 December 2026

Use the original PDF with selectable text when possible. For faint
paper, rescan the source at 200 DPI or higher. Check decimal points,
signs and every digit against the original. Enter verified values on
the existing invoice. Leave unreadable fields unresolved.

If OCR returns no text, request a fresh scan. If it reads fragments and
cannot identify the vendor, invoice number or total in either orientation,
request a fresh scan after the retry. Engine failures keep their own errors.

RapidOCR can request a rescan after one pass when an upright invoice
heading sits above several nearly white bands, at most two digits are
recognized and no core field or line can be read. A different orientation,
multiple pages or stronger ink keeps the usual retry path available.

On clearer scans a percent sign in a tax label can look like a digit.
RapidOCR checks one such label in three wider views. At least two must
read the percent sign and the same amount at 91% confidence or higher.
The remaining view must agree or repeat the original reading. Missing
glyphs, conflicting amounts or another tax label block the suggestion.
The original transcript remains available. Only the amount can be
suggested, with confidence capped at 0.50 for human review.

The RapidOCR CI jobs run `eval/check_rescans.py` after the usual
34 cases on each seed. Each damaged 100 DPI original must prompt a
rescan. Each independent 200 DPI capture keeps the same blur, contrast,
brightness and JPEG settings. It must reproduce all eight fields and
every scored line, respect the memory limit and keep faulty invoices
out of the clear path. The separate `recaptures.json` report contributes
no points to the original benchmark. These synthetic checks do not
qualify hosted OCR.

## Noisy totals and speed · 20 December 2026

On the second noisy scan in seed 8191, a speck between the total label
and the amount prevented parsing. The full scan test now requires an
exact printed total on every noise case, even if aggregate F1 passes.

RapidOCR can suggest a total for review only when the extra dot follows
the exact label and precedes a complete unsigned amount with two decimal
places. A visible gap must separate the six label characters from the
amount. Each printed digit and decimal point needs its own ink span.
Two crops must reproduce the original digits and decimal position with
at least 99% confidence and improve on the first reading. The original
text stays intact. A second total label, an existing parsed value or
conflicting evidence blocks the suggestion. The score stays at 0.50
and requires human review. No calculation supplies a missing amount.

The detector skips a band only if every pixel, including both overlaps,
is exactly white after normalization. Faded marks, noise and shadows still
run through inference. RapidOCR requests two CPU threads within a model
operation. Only one document at a time enters the worker. Compare the
same synthetic seeds and inspect the slowest cases as well as the median.

## RapidOCR memory checks · 23 December 2026

An initial review build reached 461.6 MiB. Release the previous detector
output as soon as its rows enter the shared map. On Linux with glibc,
return free native memory before loading the page and expanding each
nonblank band. Keep the same rows, context, recognition scale and limits.
Measure all five seeds and the separate recaptures after dependency changes.

The previous five Linux runs peaked above 767 MiB on ordinary scans.
Keep the hosted API on text extraction with manual entry for scans.
The review branch uses a 448 MiB regression limit per OCR worker.
The remaining 64 MiB of a 512 MiB instance is an allowance for testing.
Only measurements of the full API under concurrent load can establish
whether the service fits.

* Keep the 200 DPI PDF render and RapidOCR 1.4.4 recognition scale.
  The detector reads 384 rows at a time with up to 32 rows of context
  on either side. It joins the central scores into one map before finding
  boxes. Recheck the tensor shape and all five scan sets on upgrades.
* Serialize RapidOCR calls within each process. Release cached decoded
  PDF images between pages. Route pages over nine million rendered pixels
  or a 3 to 1 aspect ratio to manual entry before rasterization or decode.
  Each additional process still needs its own memory.
* The full scan evaluation with `--require-accuracy` checks peak resident
  memory on Linux for each case, a 600 DPI source and three successive
  reads in one worker. Missing readings or peaks above the limit fail
  the run. A separate process generates the large synthetic source and
  records its own peak. The worker still renders and reads the entire PDF.
  This sample cannot bound the cost of every compressed PDF.

## Scan regression checks · 20 December 2026

The review workflow measures both RapidOCR and Tesseract on two sets of
34 synthetic scans. Each engine must meet the targets on each set. The
full run requires all cases, at least 95% F1 for each core field, at least
90% line precision and recall, at least 95% recall on contract overbilling and zero
false clearances. It also runs the 200-invoice text benchmark. Neither
scan set establishes performance on new supplier layouts. A third
RapidOCR set (seed 48271) checks a skewed invoice identifier that the
original evaluation missed. A fourth set (seed 20261219) checks missing
rows on second pages. A fifth RapidOCR set uses seed 20261220.
Pair each expected line with at most one detected line using its number,
SKU, quantity, unit price and amount. Extra rows reduce precision and
missing rows reduce recall. Reject missing or inconsistent counts. Keep the hosted
pilot on manual entry for scans.

For a mixed-case invoice number beside a label, RapidOCR can read the
isolated identifier at two crop margins. Both must agree, exceed the
first score and reach at least 99% recognition confidence. Accept only
a one-letter case change. Keep the original text and corrected location,
cap confidence at 0.50 and require review. Never assume a supplier's
invoice numbers are uppercase or change any digit.

RapidOCR can read an incomplete printed grid a second time. It requires
five visible separators, a recognized header, six populated cells and
consistent quantities, prices and amounts. An intact earlier row must
remain present in order, including repeated products. The pass covers
up to 24 data rows and three million cropped pixels on a page. It uses
the loaded recognizer and maps the cell boxes back to the original page.

When a page omits the headings, the previous page must end with a
continuation notice naming this page. It must have one complete header
and readable rows with no intervening totals. The new grid must start
before other content. The previous header is only used to check the
rows. Every recovered value and its location come from the new page.
Repeated headers use the current page. All recovered rows need review.

Tesseract separates labeled fields across a wide gutter. For an uncertain
product code on a complete row, two cropped readings must agree on a
single changed character and improve confidence. The document budget
is 16 reads at two seconds each. No product dictionary fills in missing
characters. A split printed total requires a narrow gap on a common
baseline and a three-digit final group with two decimal places.

The parser caps the confidence of recovered table values and split
totals at 0.50. Review the originals, especially similar letters and
digits. Poor scans can still require manual entry. Run the complete
synthetic matrix before any future decision to change hosted OCR.

Scanned invoices are the one place the system can lose money
silently: if OCR misreads a price, the matcher may see a clean
invoice that is actually overbilled. This note states the pilot
default, what was verified about the fail-safe, and what must happen
before any OCR engine is called production-ready.

## Pilot default: text-layer only, scans go to manual entry

- `.env.pilot.example`, `render.yaml` and the Dockerfile all set
  `OCR_ENGINE=text_layer`. The image contains no OCR packages.
- A scanned (image-only) PDF under `text_layer` raises
  `ExtractionError` ("no readable text in PDF … OCR is not enabled
  in the MVP text-layer path"). The upload service stores it with
  status `failed` and an `extraction_failed` audit event — never
  matched, never auto-approved, never a 500. The clerk then enters
  the fields manually (PATCH `/invoices/{id}/fields` → re-match).
- Verified by `tests/integration/test_invoice_flow.py::
  test_upload_scanned_pdf_text_layer_goes_to_manual_entry` (new in
  P5): a real image-only PDF generated from a frozen case, uploaded
  through the real extractor with the engine forced to `text_layer`,
  lands as `failed` with the audit event present. The unit-level
  equivalents already existed (`test_scanned_pdf_without_ocr_raises`
  in `test_extraction_pdf.py` / `test_extraction_ocr.py`).

## Fail-safe verification (Tesseract, 2026-11-15)

The question the eval must answer is not "does OCR read prices
right" but "when OCR reads a price wrong, does the money still go
to a human?" Verified with a per-case probe over the 98-case RW set
(`_bootstrap-logs/tmp/p5-failsafe-probe.py`, engine Tesseract
5.3.4, run after reinstalling the binary — a VM replacement had
removed it):

- **0 false auto-approvals**: no faulty case was cleared.
- **4 cases where the expected fault was only partly flagged** —
  all `ocr-errors` price-above-contract cases where OCR read `PO-`
  as `P0-`, so the PO lookup failed and `PRICE_ABOVE_PO` was
  missed. In all 4, `PRICE_ABOVE_CONTRACT` was still caught (the
  contract check does not need the PO) and the outcome was
  `exception`. The fault was still flagged; a human still decides.
- **6 extraction failures, all rotated documents** (`rotated-031`
  … `036`): refused with "no invoice fields found", never guessed.
  These carry `allow_extraction_failure` in the labels — the
  system refusing to guess is the correct outcome.
- Low-confidence OCR also forces review: the matcher emits
  `LOW_CONFIDENCE_FIELD` whenever any field confidence is below
  the 0.70 threshold, and that alone routes the invoice to human
  review (unit test `test_ocr_low_confidence_forces_human_review`).

What this does NOT prove: the probe ran on synthetic documents.
Real supplier invoices have layouts, fonts and degradations the
generator never made. The recall numbers below are therefore
measurements on synthetic data, not a production claim.

## Recall numbers (synthetic RW set, 98 cases, Tesseract 5.3.4)

Fresh run 2026-11-15 ~15:26 (`eval/reports/rw/2026-11-15.json`,
`_bootstrap-logs/p5-eval-rw-tesseract2.log`, engine Tesseract,
run after the VM replacement killed the first attempt):

- False auto-approval **0.0** — the hard safety gate passes.
- Overbilling recall **0.75** (PRICE_ABOVE_CONTRACT 9/12;
  PRICE_ABOVE_PO recall 0.4167, 5/12) — better than the earlier
  0.5833, still below the 0.95 production-readiness threshold.
- Field F1: vendor 0.9783, date/number/total/tax 1.0; line-item
  accuracy 1.0; 6 extraction failures, all rotated documents
  (allowed, refused not guessed).
- **The RW `reason_checks_pass` gate FAILED** (1 reason failure):
  `scan-011`, a clean invoice, was flagged `TAX_MISMATCH`
  (Tesseract misread a tax figure), and two `ocr-errors` cases
  misread the vendor name ("TechSupply MPvt) Ltd"). All three are
  false POSITIVES — inconsistent numbers routed to human review,
  the safe direction — but the gate counts them, and the gate is
  not loosened to obtain green. The earlier 2026-11-15 report
  (overbilling recall 0.5833, all gates passed) ran under an
  engine that was never recorded — most likely RapidOCR — which
  read those three cases differently. Engine matters; the
  real-doc harness now records it in every report.
- Conclusion unchanged: **OCR is NOT production-ready.**
  Overbilling recall 0.75 < 0.95, and the reason gate fails on
  real OCR misreads. The pilot stays text-layer; scanned invoices
  stay on the manual-entry path until the real-document eval
  passes its gates.

## Real-document eval harness (no real docs used)

`eval/run_real_docs.py` runs the same gates over founder-provided
documents. It is the only supported way to measure OCR on real
invoices:

1. The founder puts the documents + `labels.json` in a directory
   **outside the repo** (e.g. `~/workspace/pilot-docs/round-1`).
   The harness refuses to run on a dataset inside the repo (exit 2)
   — real customer documents must never be committed.
2. `labels.json` follows `eval/real-docs-labels.template.json`:
   one entry per document with the file, the ground-truth fields
   and lines, the expected reason codes, and the match context
   (PO / GRNs / contract prices) from the founder's own records.
   The harness validates the schema before running (missing files,
   missing keys, duplicate case_ids fail fast, exit 1).
3. Run: `OCR_ENGINE=tesseract uv run python eval/run_real_docs.py
   --dataset ~/workspace/pilot-docs/round-1`. The report records
   the engine, the dataset name and the timestamp, and states a
   verdict: false auto-approval must be 0; overbilling recall must
   be ≥ 0.95 before OCR is called production-ready; a set with no
   overbilling cases cannot assess readiness at all.
4. The report lands in `eval/reports/real-docs/<date>.{json,md}`.
   Delete the dataset directory when the eval is done; never paste
   document contents into chats or tickets.

Two robustness fixes the harness forced (2026-11-15):

- `eval/runner.py` crashed with `TypeError` on a dataset with no
  duplicate / overbilling cases (`None >= 0.98`). The recall gates
  now report `"n/a (no … cases in this set)"` — never a vacuous
  pass, never a crash. Regression test:
  `test_run_eval_no_duplicate_or_overbilling_cases_is_not_a_crash`.
- The harness itself was tested end to end on 3 clean synthetic
  cases staged outside the repo: it ran, wrote the report, and
  correctly refused to call the set production-ready (exit 1,
  "CANNOT ASSESS: no overbilling cases in this set").

## What is still owed (founder decisions)

- **Real documents for the eval set** — only with founder approval
  (which suppliers, how many, redaction). The harness is ready;
  no real invoice has been used anywhere in this project.
- **OCR host** — the recommendation stands from hardening (Cloud
  Run free tier + Tesseract, ~60k pages/month within the free
  allowance); the Dockerfile has no OCR packages and the pilot
  image is text-layer only until the real-doc eval passes.
- **Overbilling recall ≥ 0.95 on real documents** is the gate for
  calling OCR production-ready. Until it passes, scanned invoices
  stay on the manual-entry path in the pilot.
