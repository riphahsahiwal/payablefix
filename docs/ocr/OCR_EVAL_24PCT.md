# OCR evaluation — reproduced (24% program, C11E)

**Branch:** `work/24pct-c11e-po-normalization` (from ENG candidate
`work/24pct-eng-candidate-a2` @ `f30a24e`). **Run date:** 2026-11-22.
**Runner:** C11E workstream. **$0 spent; synthetic invoices only;
no real customer data.**

This document reproduces the OCR evaluation on the C11E branch and
places the reproduced numbers side by side with the earlier numbers
(P2 / 27% program, `docs/ocr/OCR_EVAL_27PCT.md` and
`docs/evaluation/FINAL.md`, plus the ENG-RESUME re-runs of
2026-11-22). Discrepancies are explained, not smoothed over. The
one code change under measurement is the C-11(e) `P0-` → `PO-`
normalization guard (`apps/api/src/ap_invoice/extraction/_parse.py`,
`_repair_ocr_po_number`); everything else is the ENG candidate tree.

**Headline, read first:** zero false auto-approvals on every
harness in this document is a property of small synthetic sets, not
proof of broad accuracy. See §7 (limits) before quoting any number
from this page.

## 1. Results at a glance

| Harness | Reproduced here (C11E, post-guard) | Earlier (P2 / FINAL.md / ENG-RESUME) |
|---------|-------------------------------------|--------------------------------------|
| V1 text layer (200 cases) | All field F1 1.0, line accuracy 1.0, duplicate recall 1.0, overbilling recall 1.0, false auto-approval 0.0, gates PASS | Same: perfect throughout (FINAL.md `v1-final`; ENG-RESUME re-run 2026-11-22) |
| RW text layer (98 cases) | Not re-run in C11E (see §3) | 30 extraction failures, overbilling recall 0.5, FAA 0.0, gates FAILED — fails by construction, wrong engine |
| RW RapidOCR (98 cases) | po_number F1 **1.0** (98/0/0); all fields F1 1.0; line accuracy 0.9709; overbilling recall 1.0; FAA 0.0; gates PASS | po_number F1 0.8469 (83 tp, 15 fp/fn); PO_NOT_FOUND precision 0.25; PRICE_ABOVE_PO recall 0.5; otherwise same (ENG-RESUME 2026-11-22) |
| 27pct harness, both engines (34 cases × 2) | RapidOCR field recall **1.0 in every category except poor_scan (0.0)** (was 0.875–1.0 pre-guard); Tesseract field recall 0.625–1.0; **false auto-approvals 0**, 0 errors; Tesseract 135–164 MB RSS, RapidOCR ~681 MB (multipage 766.6 MB) | False auto-approvals 0, both engines (P2 2026-11-21; ENG-RESUME merged-tree re-run 2026-11-22) |
| 27pct variant-2, RapidOCR only (17 `-2` cases) | Field recall **1.0 in every category except poor_scan (0.0)**; fields 128/136, lines 41/54; **false auto-approvals 0**; header "(n=1 per cell)" | False auto-approvals 0 (ENG-RESUME 2026-11-22) |

## 2. V1 — text layer (200 cases, seed 42)

Command (from `apps/api`, `PYTHONPATH=src`):

```sh
python ../../eval/generator.py --out ../../eval/datasets/frozen_test
python ../../eval/runner.py
```

Log: `~/workspace/ap-invoice-exception-agent-worktrees/24pct-c11e-logs/eval-v1.log`.
Report: `eval/reports/2026-11-22.{md,json}` (gitignored, local only).

Result: **200 cases, 0 extraction failures, every field F1 1.0**
(vendor, date, number, total, tax, subtotal, currency, po_number),
line-item accuracy 1.0 (383/383), duplicate recall 1.0, overbilling
recall 1.0, false auto-approval rate 0.0, all measured gates PASS,
exit 0. Identical to the ENG-RESUME re-run and to FINAL.md
`v1-final`. The guard cannot change this set: it applies only when
`method == "ocr"`, and V1 is text-layer extraction — verified by the
unit test that a text-layer `P0-…` value is left verbatim
(`test_text_layer_p0_po_number_left_untouched`).

## 3. RW — text layer (98 cases, seed 43): fails by construction

**Not re-run in C11E.** The numbers below are ENG-RESUME's run
(`resume-eval-rw.log`, 2026-11-22 18:17–18:21 UTC), reproduced here
as the baseline because the dataset regenerates identically from
seed 43 and nothing in C11E touches the text-layer path.

Result: 98 cases, **30 extraction failures**, overbilling recall 0.5,
FAA 0.0, **gates FAILED** (`no_unexpected_extraction_failures`),
exit 2. Root cause: **wrong engine, not a code defect.** The root
`.env` sets `OCR_ENGINE=text_layer`, so the image-only PDFs
(scan 10, scan-poor 10, ocr-errors 10 — 30 cases) have no readable
text layer and the MVP text-layer path correctly refuses them ("no
readable text in PDF … OCR is not enabled in the MVP text-layer
path"). All other variants pass. This run is the control that proves
the RW set actually needs OCR; it is not a regression and must not
be read as one.

## 4. RW — RapidOCR (98 cases, seed 43): the guard's measured effect

Commands (from `apps/api`, `PYTHONPATH=src`):

```sh
python ../../eval/generator.py --rw --seed 43 --out ../../eval/datasets/frozen_test_rw
OCR_ENGINE=rapidocr python ../../eval/runner.py \
  --dataset ../../eval/datasets/frozen_test_rw \
  --out-dir ../../eval/reports/rw-rapidocr
```

Log: `~/workspace/ap-invoice-exception-agent-worktrees/24pct-c11e-logs/eval-rw-rapidocr.log`.
Report: `eval/reports/rw-rapidocr/2026-11-22.{md,json}`.
Baseline report (pre-guard, ENG-RESUME):
`~/workspace/ap-invoice-exception-agent-worktrees/24pct-eng/eval/reports/rw-rapidocr/2026-11-22.json`.

Result: **98 cases, 0 extraction failures, all gates PASS, exit 0.**
Overbilling recall 1.0 (12/12), duplicate recall n/a (no duplicate
cases in this set by design), false auto-approval rate 0.0,
line-item accuracy 0.9709 (200/206) — unchanged from baseline.

### Before / after (ENG-RESUME pre-guard → C11E post-guard)

| Metric | Before (pre-guard) | After (post-guard) |
|--------|--------------------|---------------------|
| po_number F1 (P / R) | 0.8469 (0.8469 / 0.8469), tp 83, fp 15, fn 15 | **1.0 (1.0 / 1.0), tp 98, fp 0, fn 0** |
| PO_NOT_FOUND precision (tp / fp) | 0.25 (5 / 15) | **1.0 (5 / 0)** |
| PRICE_ABOVE_PO recall (tp / fn) | 0.5 (6 / 6) | **1.0 (12 / 0)** |
| PRICE_ABOVE_CONTRACT | 1.0 (12/12) | 1.0 (12/12) — unchanged |
| LOW_CONFIDENCE_FIELD precision (tp / fp) | 0.3043 (7 / 16) | 0.3043 (7 / 16) — unchanged |
| CURRENCY_MISMATCH / TOTAL_MISMATCH | 1.0 (6/6 each) | 1.0 (6/6 each) — unchanged |
| failure_count (field + reason failures) | 15 | **0** |
| clean wrongly flagged | 0.3462 | 0.3333 |
| review-only cases | 9 | 17 |
| extraction failures | 0 | 0 |
| false auto-approval rate | 0.0 | 0.0 |

All other fields F1 1.0 before and after (vendor, date, number,
total, tax, subtotal, currency).

### What the review-only shift means (9 → 17)

"Review-only" means the predicted reasons are a subset of
`{LOW_CONFIDENCE_FIELD}` — no hard exception, just uncertainty
(`eval/runner.py`, outcome `"review"`). Before the guard, 8 of these
cases carried a hard `PO_NOT_FOUND` (the misread PO broke the PO
leg). After the guard the PO leg matches, and the only remaining
finding on those 8 is `LOW_CONFIDENCE_FIELD` from the fuzzy `Tota1:`
label (confidence ~0.47–0.48) — so they move from "exception,
accused of a missing PO" to "review, uncertain total". One clean
scan case now clears outright (scan variant clear 6 → 7). This is
the guard working as intended, not a review-burden regression: the
cases were already going to a human; they now go with the correct
reason. The residual review burden — about a third of clean scans
flagged, mostly `LOW_CONFIDENCE_FIELD` — is unchanged in kind.

### The P0 → PO finding and its fix (C-11(e))

The pre-guard evidence (ENG-RESUME, from the baseline report's
`all_failures` list): **all 15 po_number misses are exactly one
confusion** — extracted `'P0-2026-XXXX'` vs expected
`'PO-2026-XXXX'` — 10 in the `ocr-errors` variant and 5 genuine
RapidOCR misreads (`scan-013`, `scan-017`, `scan-019`, `scan-020`,
`scan-poor-025`). The gap doc (FINAL.md §"Failure examples") had
said explicitly **not** to normalize `P0-` → `PO-` without evidence,
and that the remedy was a PO-correction path in the UI; the evidence
now exists, and the coordinator authorized the guard.

The guard (`_repair_ocr_po_number` in
`apps/api/src/ap_invoice/extraction/_parse.py`):

- Repairs only a leading `P0-` followed by the system's PO-number
  shape, `P0-YYYY-NNNN` → `PO-YYYY-NNNN`.
- Applies **only in the OCR path** (`method == "ocr"`). Text-layer
  and user-typed values are never touched — a digital PDF that
  really says `P0-…` is reported verbatim.
- Short forms (`P0-1`) and off-shape values are left alone: no
  evidence covers them, and a genuine external PO could plausibly
  start `P0-`.
- No genuine `P0-` PO exists in this system (seed and generated POs
  are all `PO-…`: `PO-1`, `PO-2026-NNNN`), so the repair cannot
  rewrite a real PO number issued here.
- The repaired value is reported at FALLBACK confidence (0.85), not
  EXACT: it was repaired, not read verbatim.
- The exact PO lookup in matching stays exact, and the eval scorer
  stays exact — both are pinned by tests
  (`test_build_match_inputs_p0_po_number_finds_no_po`), so a misread
  that escapes the guard still fails safe to `PO_NOT_FOUND`, and a
  future guard regression is caught by this exact scoring.

**Honesty note on the 10 ocr-errors cases.** In that variant the
generator itself renders `P0-` into the PDF
(`eval/generator.py`, `po_render`), simulating the confusion at
render time — so for those 10, the guard is measured against a
simulated error, not an engine error. The independent evidence is
the 5 genuine RapidOCR misreads (rendered `PO-`, read `P0-`), which
the guard also fixes (all 5 now score correctly). The 15/15 figure
should be quoted with that split: 10 simulated + 5 genuine.

### Discrepancy vs FINAL.md (2026-11-18)

FINAL.md's RW table has no po_number row at all: the runner did not
score `po_number` until C-11(b) (2026-11-22, ENG candidate), which
added subtotal / currency / po_number to `FIELD_NAMES`. The 0.8469
was first measured in the ENG-RESUME re-run, not in the 27%
program's final numbers — so there is no FINAL.md po_number figure
to disagree with. FINAL.md's stated residuals that this guard
closes: failure example 1 (`PRICE_ABOVE_PO` recall 0.5) and the
`PO_NOT_FOUND` fp=15 part of failure example 3 (clean wrongly
flagged). Still open from FINAL.md: 6 of 206 lines wrong (SKU
truncation, low-confidence totals on poor scans) — line accuracy is
0.9709 before and after; the guard does not touch lines.

## 5. 27pct harness — both engines (34 cases × 2)

Dataset `27pct-ocr-v1`, seed 27: 17 categories × 2 variants
(clean variant-1 + faulty variant-2) — layouts
(standard/compact/two-column/minimal), fonts (serif/mono),
poor_scan (100 DPI + blur + low contrast), skew (2°/5°), noise,
mixed_tax, multipage (12 lines over 2 pages), missing_values,
duplicate_totals, currency_usd, currency_aed, many_lines (12),
ambiguous_totals. Generator `eval/generator_27pct.py`, runner
`eval/run_27pct.py` + `eval/_ocr_worker_27pct.py` (one subprocess
per case × engine: honest per-case latency and peak RSS; no database
touched). No blended accuracy is reported anywhere: one strong
layout must not hide a weak one.

### C11E re-run (post-guard, tag `c11e`, 2026-11-22)

Log: `~/workspace/ap-invoice-exception-agent-worktrees/24pct-c11e-logs/eval-27pct.log`.
Report: `eval/reports/27pct/27pct-ocr-2026-11-22-c11e.{md,json}`.

Result: **34 cases × 2 engines, 0 errors, hard gate false
auto-approvals: 0, exit 0.** Header correctly states "(n=2 per
cell)". All four probes: `probe_text_layer` / `probe_corrupt` /
`probe_paddleocr` fail-safe, `probe_large` ok (3.72 s).

- **RapidOCR field recall is now 1.0 in every category except
  `poor_scan` (0.0).** Pre-guard it was 0.875–1.0; every one of the
  14 pre-guard RapidOCR `po_number` misses is fixed by the guard
  (fields matched overall: 503/544 across both engines). The only
  remaining RapidOCR `po_number` misses are the two `poor_scan`
  cases, where the render is unreadable and *all* fields miss —
  not a PO confusion.
- **Tesseract field recall 0.625–1.000** (unchanged range): 1.0
  everywhere except `layout_minimal` 0.9375, `layout_two_column`
  0.875 (vendor misses, same as pre-guard), `skew` 0.625,
  `poor_scan` 0.0. Its `layout_minimal-2` `po_number` miss
  remains — but the probe below shows it is a digit-split misread,
  not `P0-`, so the guard was never expected to fix it.
- **Line recall is unchanged in kind** (RapidOCR: 1.0 except
  `layout_minimal` 0.3333, `layout_two_column` 0.5,
  `duplicate_totals` 0.6, `layout_compact` 0.8, `currency_aed` 0.75,
  `missing_values` 0.0, `skew` 0.0, `poor_scan` 0.0; Tesseract:
  1.0 except `multipage` 0.6667, `skew` 0.0, `poor_scan` 0.0).
  The guard does not touch lines, and no line number moved.
- **RSS:** Tesseract per-case max 135.3–163.5 MB (multipage cell
  163.5 MB); RapidOCR per-case max ~680–682 MB typical, multipage
  766.6 MB, poor_scan 622.7 MB, skew 672.5 MB. Tesseract mean
  latency 0.76–4.12 s per category; RapidOCR 9.57–22.32 s.

#### The two remaining Tesseract `po_number` misses are not the P0 confusion

Probed directly (Tesseract raw text → parser, 2026-11-22; probe
script `24pct-c11e-logs/probe-po.py`):

- **`layout_minimal-2`:** Tesseract read the line as `PO Number:
  PO-2026-391 1` — it split the last digit off with a space, so
  the parser captures `PO-2026-391` vs expected `PO-2026-3911`.
  A digit-splitting misread, not O→0. The guard correctly does
  not touch it: repairing a split digit would be guessing.
- **`skew-2`:** the skewed render defeats Tesseract's line
  reading — the raw text holds only `invoice Number:` (no value)
  and `po Number?`, so the parser captures the garbage token
  `Number` as the PO number. No `P0-` shape is present at all.

Both cases still fail safe (outcome `exception`, FAA 0). No guard
change is proposed for either: the first needs digit-join evidence
across more cases, the second needs de-skewing, and both are
separate work from C-11(e).

#### Run history (for the record)

The first C11E full run was killed mid-way by a VM replacement
(2026-11-22 ~23:03 PKT, SIGTERM at `layout_minimal-2`; the
replacement wiped `/usr`, including the tesseract binary and the
PostgreSQL binaries/user). The partial output before the kill
already showed the guard working (`layout_standard-2` rapidocr 8/8
fields, 7/8 pre-guard). Recovery: `apt-get update` (~15 min,
one index file failed, partial success) + `apt-get install
postgresql-16 postgresql-16-pgvector tesseract-ocr` (exit 0,
tesseract 5.3.4); the fresh postgres user came back as uid 103,
matching the surviving `.pgdata`, so no ownership change was
needed; `scripts/db-start.sh` exit 0. The relaunch (detached,
`setsid nohup`) then ran clean to exit 0. The killed partial run
produced no report file and is not quoted anywhere as a result.

### P2's numbers (for the side-by-side)

P2 ran this harness 2026-11-21 (`docs/ocr/OCR_EVAL_27PCT.md`;
reports `eval/reports/27pct/27pct-ocr-2026-11-21-{tess,rapid}.{md,json}`
in the `27pct-p2` worktree). **Hard gate — false auto-approvals: 0
for both engines.**

- **Tesseract — 34/34 cases.** Fields 149/165 (0.903), lines 89/106
  (0.840). 1 error: `layout_standard-2` TIMEOUT after 300 s
  (recorded as an error, not an engine verdict — the run shared the
  VM with other workstreams, load 9.5–11.5). Mean latency 31.3 s
  (timeout included), max RSS ~150 MB. Weak cells: `poor_scan`
  field 0.000 / line 0.000 (both variants — the 100 DPI + blur +
  low-contrast render is unreadable); `skew` field 0.600 / line
  0.000; `multipage` line 0.667; `layout_two_column` field 0.800.
  Everything else: field recall 1.000, line recall 1.000.
- **RapidOCR — 17/17 cases, variant-1 only (clean).** Fields 80/85
  (0.941), lines 44/54 (0.815). No errors. Mean latency 18.7 s, max
  31.0 s; max RSS ~766 MB (multipage cell peak; typical ~680–682
  MB). Weak cells: `layout_minimal` line 0.000 (0/3);
  `missing_values` line 0.000 (0/3); `skew` line 0.000 (0/3);
  `poor_scan` field 0.000 / line 0.000. Everything else: field
  recall 1.000, line recall 1.000 (including `multipage` 12/12 and
  `many_lines` 12/12).

### ENG-RESUME merged-tree re-run (pre-guard, 2026-11-22)

34 cases × 2 engines, tag `merged-tree`, **false auto-approvals: 0**,
exit 0. Tesseract `layout_standard-2` ran clean in 2.64 s (the cell
that timed out for P2 — N-07(2) closed). RapidOCR per-category field
recall 0.875–1.000 (the 0.875 cells are the single-field misses,
all `po_number`: `layout_standard-2`, `font_mono-1/2`, `skew-1/2`,
`noise-1/2`, `currency_usd-2`, `currency_aed-1/2`,
`many_lines-1/2`, `ambiguous_totals-1/2` — 14 RapidOCR cases with
`po_number: False` in `field_detail`); Tesseract field recall
0.625–1.000 (its misses: vendor on `layout_two_column-1/2` (7/8
each), `po_number` on `layout_minimal-2` (7/8), six misses including
`po_number` on `skew-2` (2/8), and `poor_scan` 0/8 on both
variants). Tesseract ~141 MB RSS; RapidOCR ~681 MB
(multipage 766.3 MB). All four probes fail-safe except
`probe_large: ok`. Header correctly stated "(n=2 per cell)" (N-07(3)
verified).

### Discrepancies vs P2, explained

- **RapidOCR ran n=1 per cell for P2, n=2 for ENG.** P2's rapid
  report header said "(n=2 per cell)" but only variant-1 cases ran
  (17 cases) — the hardcoded template text, N-07(3). The header is
  now computed from the data (`_cell_n_label`); ENG's full run says
  n=2, the variant-2 run says n=1. P2's rapid field/line totals
  (80/85, 44/54) cover variant-1 only and must not be compared
  directly with n=2 totals.
- **P2's Tesseract timeout is not an engine verdict.** It was
  load starvation (VM load 9.5–11.5, `layout_compact-2` at 218 s in
  the same run); ENG re-ran the same cell clean in 2.64 s and the
  C11E partial run saw it at 28.16 s. Tesseract latency varies with
  VM load; the accuracy numbers, not the timings, are the
  comparable result.
- **P2's RapidOCR max RSS ~766 MB vs ENG's ~681 MB** is the same
  engine: 766 MB is the multipage-cell peak (12 lines, 2 pages);
  ~680–682 MB is the typical per-case peak. Quote the range, not
  one number (see `docs/ocr/OCR_DEPLOYMENT_PLAN.md` §2).

## 6. 27pct variant-2 — RapidOCR only (17 `-2` cases)

Log: `~/workspace/ap-invoice-exception-agent-worktrees/24pct-c11e-logs/eval-27pct-v2.log`.
Report: `eval/reports/27pct/27pct-ocr-2026-11-22-c11e-variant-2.{md,json}`.

Result: **17 `-2` cases, RapidOCR only, 0 errors, hard gate false
auto-approvals: 0, exit 0.** Header correctly states "(n=1 per
cell)" — the N-07(3) header fix verified both ways (n=2 full run,
n=1 variant-2 run). Fields 128/136 (the 8 missing are `poor_scan`'s
8 fields — the unreadable render); lines 41/54.

Per-category field recall: **1.0 in every category except
`poor_scan` (0.0)** — the only `po_number` miss is `poor_scan-2`,
where all fields miss. Line recall: 1.0 except `layout_two_column`
0.0, `missing_values` 0.0, `skew` 0.0, `duplicate_totals` 0.3333,
`layout_compact` 0.5, `currency_aed` 0.5, `layout_minimal` 0.6667,
`poor_scan` 0.0. All four probes fail-safe except `probe_large: ok`
(3.54 s). RapidOCR per-case max RSS ~680–682 MB typical, multipage
766.0 MB, poor_scan 622.4 MB.

ENG-RESUME baseline (tag `variant-2`, 2026-11-22): same hard gate
(0 false auto-approvals, exit 0); `layout_standard` rapidocr was
0.875 field / 1.000 line pre-guard — now 1.0 / 1.0, the `po_number`
miss fixed by the guard.

## 7. Dataset limits — stated plainly

- **Size.** V1: 200 cases. RW: 98 cases. 27pct: 34 cases (17
  categories × 2). These are small sets: a 0.0 false auto-approval
  rate on 98 + 34 cases bounds the true rate only loosely, and a
  single new failure mode moves a per-category recall by 0.5 (n=2).
  **Do not treat zero false auto-approvals on these sets as proof of
  broad accuracy.**
- **Diversity.** All three sets are synthetic, rendered from a small
  number of templates (one invoice layout family with variant
  renderings: fonts, skew, noise, DPI, missing fields). Real
  supplier invoices differ in layout, fonts, languages, logos,
  stamps, handwriting, and faults. No real-document evaluation has
  been run.
- **Ground truth.** Labels are generated alongside the PDFs by the
  same generator that renders them (`labels.json`); there is no
  independent human labelling. Ground truth is exact by
  construction, which is also a weakness: it cannot contain the
  ambiguities real documents have (e.g. which of two totals is
  "the" total).
- **Separation.** The generator and the parser were built against
  the same templates — the parser is, in part, tested on documents
  shaped by its own assumptions. The `ocr-errors` variant goes
  further: it renders the `P0-` error the guard repairs, so 10 of
  the 15 repaired misses are a test of the simulation as much as of
  the engine (see §4 honesty note). The 5 genuine misreads are the
  independent part of the evidence. There is no held-out real set
  and no cross-template validation.
- **Fault coverage.** The RW set has no duplicate-fault cases
  (duplicate recall n/a); its `duplicate-near` cases test
  near-duplicate numbering, not duplicate detection. The 27pct set
  has no duplicate category at all. Overbilling is covered by 12
  RW cases (price-above-contract) and the 27pct faulty variants.
- **Engine coverage.** RapidOCR and Tesseract are measured.
  PaddleOCR is unmeasured on this VM (runtime broken); the
  `paddleocr` engine value is supported but unverified here, and
  the `probe_paddleocr` failure probe only checks that the
  fail-safe fires when the package is absent.
- **Environment variance.** Wall times vary run to run (FINAL.md
  records 294 s vs 669 s for the same RW path; P2's Tesseract
  timeout was load starvation). Latency figures are indicative, not
  SLOs. A VM replacement during the C11E 27pct run (2026-11-22
  ~23:03 PKT) killed the run mid-way and wiped `/usr` (tesseract
  binary, PostgreSQL binaries/user); the relaunch required an
  `apt-get` reinstall first — see the run history in §5.

## 8. Reproduction commands

All from `apps/api` with `PYTHONPATH=src`, using the worktree's
`.venv` (`apps/api/.venv` symlinked from the main checkout); API
tests wrapped in `flock ~/workspace/24pct-test-lock` (shared test
DB). Datasets and reports are gitignored; regenerate them with the
commands in §2/§4/§5 — do not copy them between worktrees.

- V1: §2. RW RapidOCR: §4. 27pct full: `python
  ../../eval/generator_27pct.py --out ../../eval/datasets/27pct_ocr
  --seed 27` then `python ../../eval/run_27pct.py --dataset
  ../../eval/datasets/27pct_ocr --engines tesseract,rapidocr --tag
  c11e --out ../../eval/reports/27pct`. Variant-2: same runner with
  `--engines rapidocr --cases <17 comma-separated -2 ids> --tag
  c11e-variant-2`.
- Tesseract must be installed (`apt-get install tesseract-ocr`)
  before any Tesseract run — VM replacements wipe `/usr`, and the
  harness reports a missing binary as an `ExtractionError` per case,
  not as a skipped engine. Verify with `tesseract --version`
  (5.3.4 here) before launching a long run.
