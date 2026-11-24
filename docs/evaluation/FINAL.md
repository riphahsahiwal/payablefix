# PayableFix OCR evaluation — final results (2026-11-18)

## Verdict: gate achieved

**Overbilling recall 1.0 (12/12) with RapidOCR, up from the reproduced
baseline of 0.5833 (7/12). The ≥ 0.95 gate is met, with false
auto-approval still at 0.0.** No invoice that should have been caught
was auto-approved in any run, before or after the fixes.

The gate was achieved by fixing the extraction path, not by changing
the matcher, the fixtures, or the gate. Every fix below was measured
on the frozen RW set (98 cases, seed 43) with the harness in
`METHODOLOGY.md`; the numbers are the harness's own output, and the
reports are preserved under `eval/reports/`.

## Results at a glance (RW set, 98 cases)

| Metric | Baseline (RapidOCR) | Fix 1 only | Fixes 1+2+3 (RapidOCR) | Fixes 1+2+3 (Tesseract) | 300 DPI experiment |
|--------|--------------------|------------|------------------------|-------------------------|-------------------|
| Overbilling recall | 0.5833 (7/12) | 0.75 (9/12) | **1.0 (12/12)** | 1.0 (12/12) | 1.0 (12/12) |
| Field F1 (vendor/date/number/total/tax) | 1.0 (tp=92) | 1.0 | **1.0 (tp=98)** | 0.9796 / 1.0 / 1.0 / 1.0 / 1.0 | 0.9898 number |
| Line-item accuracy | 0.9271 (178/192) | 0.9583 (184/192) | **0.9709 (200/206)** | **1.0 (206/206)** | 0.9223 (190/206) |
| Extraction failures | 6 | — | **0** | 0 | 0 |
| False auto-approval | 0.0 | 0.0 | **0.0** | 0.0 | 0.0 |
| Clean wrongly flagged | 0.359 | 0.3462 | 0.3462 | 0.3205 | 0.4231 |
| Reason checks pass | true | **false** (regression) | **true** | false | false |
| Wall / peak RSS | 419.3 s / 1230 MB | 669.3 s / 1302 MB | 294.5 s / 1277 MB | 158.9 s / 686 MB | 317.0 s / 1307 MB |

Report files: `eval/reports/rw-baseline-rapidocr/`,
`eval/reports/rw-fix1-orphan-tax/`, `eval/reports/rw-fix123/`,
`eval/reports/rw-fix123-tesseract/`,
`eval/reports/rw-fix123-dpi300/`, `eval/reports/v1-final/`
(all `2026-11-18.{md,json}`).

The V1 text-layer set (200 cases) stayed perfect throughout: all
field F1 1.0, line accuracy 1.0 (383/383), duplicate recall 1.0,
overbilling recall 1.0, false auto-approval 0.0, clean wrongly
flagged 0.0 — re-verified after all fixes (`v1-final`, 11.2 s,
120 MB). No text-layer regression.

## What changed, one fix at a time

### Fix 1 — orphan tax% rows + 4-part row parsing (overbilling +0.1667)

**Problem.** In `ocr-errors-056/058`, RapidOCR splits table rows so
the tax% lands alone on the next line (`|18%`, `18%`, `)|18%`), and
the row joiner never re-joined it — both rows of both invoices were
dropped, so no price finding could fire.

**Change** (`extraction/ocr.py`, `extraction/_parse.py`).
`_join_split_rows` gains an orphan-tax% rule: a line holding nothing
but a rate joins the row above it (guarded: the row above must
contain a pipe, no colon, and not already end with `%`). The
stray characters OCR reads for the pipe are stripped in the join.
`_parse_line_row` gains a 4-part branch: when the last cell holds
`amount rate%` (OCR dropped the pipe between amount and tax rate),
split it; the first cell still splits as SKU + description.

**Measured delta (RW, RapidOCR).** Overbilling recall 0.5833 →
0.75 (9/12, +2 cases as predicted); line accuracy 0.9271 → 0.9583
(184/192, +6 lines); clean wrongly flagged 0.359 → 0.3462; false
auto-approval still 0.0.

**Regression found by the same run, then fixed.** Clean case
`ocr-errors-053` newly failed `reason_checks_pass`: it predicted
spurious `TAX_MISMATCH` + `TOTAL_MISMATCH`. Root cause, from the
raw OCR dump: the line `」18%` (OCR read the pipe as a CJK closing
bracket) was left floating by the orphan rule — which did not
recognise `」` — and the pre-existing bare-token rule then merged it
with the *next* row, fabricating SKU `」18%` with that row's amounts.
The new 4-part branch made the fabricated row parseable, which is
what turned a dropped row into a wrong row. Fix: the orphan pattern
now accepts any non-alphanumeric leading characters (so new pipe
misreads are covered without enumerating glyphs), and the bare-token
rule explicitly excludes rate-fragment lines. Regression test
`test_join_split_rows_orphan_cjk_bracket_joins_row_above` pins the
053 shape; the case is clean again in the final run. **Fix 1 was not
shipped until this was understood and fixed.**

Tests: 3 new tests in `tests/unit/test_extraction_ocr.py`, red →
green (the first implementation attempt passed the join assertions
but parsed only 1/2 lines — that failure drove the 4-part branch).

### Fix 2 — text-layer fallback chain (rotated PDFs)

**Problem.** pdfplumber returns a 180°-rotated page's text
character-reversed (`83.2120901:latoT`), so the parse finds nothing
— but the old code only fell back to PyMuPDF when pdfplumber
returned *empty* pages, so the OCR fallback never ran and the case
failed outright. PyMuPDF reads the same page perfectly (it honours
`/Rotate`).

**Change** (`extraction/pdf.py`). `extract_invoice_pdf` now tries
engines in order until one yields an invoice-like parse —
pdfplumber, then PyMuPDF when the first parse finds no invoice
fields — then OCR **only when the PDF has no readable text at all**.
A document whose text layer exists but parses to no invoice fields
in either engine still raises `ExtractionError`; OCR is deliberately
not run on it, so a non-invoice upload fails fast instead of paying
for an OCR pass.

**Measured delta.** Combined with Fixes 1 and 3 (see below):
rotated-031/032/033 recover, and the 3 clean rotated cases extract
instead of counting as allowed failures. Extraction failures 6 → 0;
the line denominator grows 192 → 206 because rotated cases now
contribute lines.

Test: `test_rotated_pdf_falls_back_to_pymupdf_text` in
`tests/unit/test_extraction_pdf.py`, red → green (red was
`ExtractionError` at `_parse.py:451`).

### Fix 3 — OCR 180° retry + header recognition by column labels

**Problem.** An upside-down image-only scan reads correctly per
character but in reverse line order, so the table header comes
after its rows and the table never opens (first pass: header fields
+ 0 lines).

**Change** (`extraction/ocr.py`). `extract_invoice_ocr` retries
once, rotated 180° (Pillow rotates the rendered PNG), when the
first pass raises `ExtractionError` (no core fields) **or** returns
header fields but zero lines. The retry is kept only if it parses
lines — an upright document is never replaced by its rotated
misread. Engine errors and empty OCR output do not trigger a retry.

**Second defect found while debugging the test.** The retry's OCR
output was in the right order but still parsed 0 lines: the header
had been read as `SKUI` (the pipe became an `I`, the space was
lost), and the header regex `SKU(?![A-Za-z])` never matched.
**Change** (`extraction/_parse.py`): the table is also recognised
by its column labels (`Description … Qty … Unit Price`), so the
header survives the `SKU` token being misread entirely.

**Measured delta.** The rotation test passes; the RW rotated family
is 3 clear / 3 exception / 0 extraction failures. No separate RW
delta is attributable to Fix 3 alone — the RW rotated cases are
text PDFs rescued by Fix 2 before OCR runs. Fix 3 covers real
upside-down image-only scans, verified by the unit test only.

Tests: `test_rapidocr_upside_down_scan_retries_rotated` (red →
green, twice — the first retry trigger was too narrow, then the
header defect was found and fixed), plus
`test_table_header_with_ocr_misread_sku_still_opens_table`.
A test-only fix fell out of this work: the `ocr_stub` fixture's
lambda took only `path`, but `_ocr_pass` now calls `ocr_pages`
with `rotate_180=` — the stub was aligned with the real signature
(4 tests failed until that was fixed; the stub ignores the flag).

### Experiment (a) — 300 DPI renders: tried, measured, REVERTED

Hypothesis: finer renders help RapidOCR distinguish `O` from `0`
in PO numbers and stop truncating SKUs. **Result: worse on every
axis.** Line accuracy 0.9709 → 0.9223; one invoice number newly
misread (`OD-8331` → `0D-8331`, field number F1 0.9898); clean
wrongly flagged 0.3462 → 0.4231; `reason_checks_pass` false
(`scan-poor-025` gained a spurious `TAX_MISMATCH` +
`TOTAL_MISMATCH`); wall 317 s, peak RSS 1307 MB. Finer renders do
not fix RapidOCR's `O`/`0` confusions; they add noise. Reverted to
200 DPI (`RENDER_DPI = 200`); the negative result is recorded in a
comment at the constant and in the `rw-fix123-dpi300` report.

### (b) Tesseract config tuning: considered, not pursued

Tesseract 5.3.4 was installed late in the session (see
"Environment notes") and measured with its existing default,
PSM 6 (`tesseract <png> stdout --psm 6 tsv`). The defects observed
under Tesseract are character confusions — `(` read as `M`
(`TechSupply MPvt) Ltd`), and one line-level misread behind a
spurious `TAX_MISMATCH` on clean `scan-011` — not page-segmentation
failures, which is what PSM changes address. No PSM variant was
tried; there was no evidence it would address the observed defects.

### (c) Number / currency normalisation: not implemented, with reason

No digit confusions in amounts were observed in any run (total/tax
F1 1.0 in every run). The observed confusions are `P0-` for `PO-`,
`Tota1`/`Subtota1` (already handled by fuzzy label regexes), and
pipe misreads (handled above). Normalising `P0-` → `PO-` was
explicitly rejected: it would invent a PO reference the document
does not contain. The runner's production-faithful behaviour stands:
a misread PO is `PO_NOT_FOUND`, which the tolerant policy counts as
a legitimate fail-safe (the invoice goes to review).

### (e) Multi-engine fallback ordering: NOT implemented, with evidence

`eval/compare_ocr.py` on 9 scan cases: RapidOCR lines 15/16, fields
27/36, 107.4 s; Tesseract lines 16/16, fields 27/36, 87.0 s.
A full RW run with Tesseract (Fixes 1–3 applied):

| Metric | RapidOCR | Tesseract |
|--------|----------|-----------|
| Overbilling recall | 1.0 | 1.0 |
| Line-item accuracy | 0.9709 (200/206) | **1.0 (206/206)** |
| Field F1 vendor | 1.0 | 0.9796 (2 misreads: `MPvt)`) |
| PRICE_ABOVE_PO recall | 0.5 (6/12) | 0.6667 (8/12) |
| LOW_CONFIDENCE fp | 16 | 3 |
| Clean wrongly flagged | 0.3462 | 0.3205 |
| Reason checks pass | **true** | false (1 spurious `TAX_MISMATCH` on clean scan-011) |
| Wall / peak RSS | 294.5 s / 1277 MB | 158.9 s / 686 MB |

The engines are complementary — neither dominates. A fallback was
not implemented because the trigger with evidence (a parse yielding
zero lines) fires on **zero** RW cases after Fixes 1–3: there is
nothing for it to rescue, and the gate is already achieved by the
primary engine alone. A "best of both" merge would need an
unvalidated per-case scoring rule and would double OCR cost on
triggered cases. What the evidence supports: **Tesseract is a
validated alternative engine** — faster, lighter, perfect lines,
better PO recall — with two known costs (the `MPvt)` vendor
misread on 2 ocr-errors cases; one spurious `TAX_MISMATCH` on a
clean scan). Engine choice stays a configuration decision
(`OCR_ENGINE`); the default remains RapidOCR because it is the only
engine whose full-set run passes every gate including
`reason_checks_pass`.

## Final numbers per field (RW set, RapidOCR — the shipped default)

| Field | Precision | Recall | F1 | tp | fp | fn |
|-------|-----------|--------|----|----|----|----|
| vendor | 1.0 | 1.0 | 1.0 | 98 | 0 | 0 |
| date | 1.0 | 1.0 | 1.0 | 98 | 0 | 0 |
| invoice number | 1.0 | 1.0 | 1.0 | 98 | 0 | 0 |
| total | 1.0 | 1.0 | 1.0 | 98 | 0 | 0 |
| tax | 1.0 | 1.0 | 1.0 | 98 | 0 | 0 |

Per-reason (RapidOCR, final): `PRICE_ABOVE_CONTRACT` 12/12
(recall 1.0, precision 1.0); `PRICE_ABOVE_PO` 6/12 (recall 0.5);
`PO_NOT_FOUND` tp=5 fp=15 (precision 0.25);
`LOW_CONFIDENCE_FIELD` tp=7 fp=16 (precision 0.3043);
`CURRENCY_MISMATCH` 6/6; `TOTAL_MISMATCH` 6/6. `failure_count` 0,
`review_only` 9, `false_clear` 0 in every variant family.

## Failure examples (what still goes wrong)

These are the honest residuals after all fixes, RapidOCR:

1. **`PRICE_ABOVE_PO` recall 0.5 (6/12).** PO numbers misread as
   `P0-…` break the PO leg of the match (the PO lookup needs an
   exact PO number). Fail-safe: the case is still flagged
   `PO_NOT_FOUND` and goes to review; the contract leg catches the
   overbilling itself. Not a safety issue; it is a review-burden
   and a detection-completeness issue. C-11(e) investigation
   (2026-11-22): the exact-match guard is deliberate and is now
   pinned by `test_build_match_inputs_p0_po_number_finds_no_po` —
   fuzzy PO matching could match the WRONG PO (a money risk), so no
   `P0-` → `PO-` normalization was added; the remedy stays a
   PO-correction path in the UI.
2. **6 of 206 lines still wrong** (line accuracy 0.9709). The
   known shapes: SKU truncation (`LAP-14` → `LAP-1` — the line
   still parses, but the SKU is wrong so that line's contract
   lookup fails) and low-confidence totals on poor scans.
3. **Clean wrongly flagged 0.3462.** About a third of clean scans
   are sent to review, mostly `PO_NOT_FOUND` (misread PO) and
   `LOW_CONFIDENCE_FIELD` (fuzzy `Tota1:` labels, confidence
   ~0.47–0.48). These invoices are not auto-approved and not
   accused of a real fault; a human clears them. It is the price
   of the fail-safe design on noisy scans.
4. **Tesseract-only:** one spurious `TAX_MISMATCH` on clean
   `scan-011` (all lines and amounts parse correctly under
   Tesseract; the mismatch comes from a line-level tax read), and
   2 vendor misreads (`TechSupply MPvt) Ltd`). These are why the
   default stays RapidOCR.

## C-11 code residuals — implemented 2026-11-22 (no eval re-run)

The numbers above are unchanged: the eval re-runs that would
measure these are blocked (OCR eval reproduction — see N-07), so
only the code parts landed here, each pinned by a unit test:

- **(b) Field scoring extended.** The runner now scores
  `subtotal`, `currency` and `po_number` alongside
  vendor/date/number/total/tax (`eval/runner.py`, `FIELD_NAMES` +
  `_field_matches`; exact match for `po_number`, no
  normalization). The v1 text-layer run still scores F1 1.0 on all
  eight fields.
- **(c) Duplicate recall on the RW set.** The metric code already
  exists in the runner (`duplicate_recall` from duplicate-fault
  cases); the 27pct RW set produces no duplicate-fault cases by
  design (`FAULTS_SECOND` is only price-above-contract /
  total-mismatch), so the value stays n/a on RW until a dataset
  revision adds duplicate cases. No runner change was needed.
- **(d) Tesseract PSM tuning.** The PSM is now a setting
  (`tesseract_psm`, default 6 — the measured value); tuning to
  another value is a future eval run, not a config guess.
- **N-07(3) header fix.** The 27pct report header now states the
  per-cell n that actually ran (`_cell_n_label`) instead of the
  hardcoded "n=2 per cell" template text (RapidOCR ran n=1).
  N-07(1)–(2) — the RapidOCR variant-2 run and the Tesseract
  `layout_standard-2` re-run — are still owed and still need a
  quiet-VM eval window.

## Resource usage

| Run | Wall | Peak RSS |
|-----|------|----------|
| V1 text layer (200 cases) | 11.2 s | 120 MB |
| RW RapidOCR, baseline | 419.3 s | 1230 MB |
| RW RapidOCR, Fix 1 only | 669.3 s | 1302 MB |
| RW RapidOCR, Fixes 1+2+3 | 294.5 s | 1277 MB |
| RW RapidOCR, 300 DPI | 317.0 s | 1307 MB |
| RW Tesseract, Fixes 1+2+3 | 158.9 s | 686 MB |
| Engine comparison (9 cases) | RapidOCR 107.4 s / Tesseract 87.0 s | 965 MB (process; Tesseract isolated peak 148 MB) |

Wall times vary run to run (the Fix-1 run's 669 s vs the final
run's 294 s on the same code path is unexplained variance — system
load and a concurrent apt install are the likely contributors; the
accuracy numbers, not the timings, are the comparable result).
RapidOCR's in-process peak RSS (~1.3 GB, model load included) is
above the 512 MB Render free tier — OCR is disabled on hosted and
this work does not change that. Tesseract is far lighter (148 MB
isolated) and faster, which is part of the case for it as an
alternative engine where a local binary is available.

## Deployment-readiness decision

**The 0.95 overbilling gate is met on the frozen synthetic set, for
both available engines, with false auto-approval at 0.0.** That is
the decision this evaluation was asked for, and it is a pass.

It is not a claim that OCR is production-ready for real customers:

- **Text-layer PDFs are supported.** The V1 set is perfect and the
  fallback chain (pdfplumber → PyMuPDF → OCR) now handles rotated
  text pages.
- **Scanned invoices are supported with human review as the
  backstop.** Overbilling is caught (12/12), nothing faulty is
  auto-approved (0.0), but roughly a third of clean scans are
  wrongly flagged for review and the PO leg of the match is right
  only half the time on overbilling cases. A scanned invoice with
  an uncertain field must go to manual entry/review; uncertain
  fields are flagged, never silently accepted.
- **No fabricated monetary data.** Every amount in every report is
  extracted or it is absent; a missing total fails the match
  closed. Nothing in this work invents, estimates, or rounds an
  amount into existence.
- **Hosted OCR stays disabled.** This evaluation changes local
  extraction code only. Enabling OCR on hosted would need the
  deployment decision (engine choice, memory budget — RapidOCR
  needs ~1.3 GB in-process — and the hosted fallback policy), which
  is outside this workstream.
- **No real-document evaluation has been run.** The frozen sets are
  synthetic, generated from the same templates the parser was
  built against. Real supplier invoices will differ in layout,
  fonts, and faults; the numbers above are a lower bound on
  real-world error, not a guarantee.

## Still open

From the assessment's §13D, recorded rather than fixed mid-flight:

1. **Record the OCR engine in eval reports.** The runner still
   does not record which engine produced a report; the engine is
   in the driver's stdout and in the report directory names used
   here. A runner change is needed.
2. **Score subtotal, currency, and PO reference as fields.** The
   runner scores vendor/date/number/total/tax only; a wrong
   subtotal or currency is caught only indirectly through reason
   codes. Adding scoring would change the frozen metrics' meaning
   and was not done here.
3. **Duplicate recall is unmeasured on the RW set** (no
   duplicate-fault cases; `duplicate-near` tests near-duplicate
   numbering, not duplicate detection). V1 measures it at 1.0.
4. **PaddleOCR remains unmeasured on this VM** (runtime broken:
   OneDNN/PIR `NotImplementedError`); the `paddleocr` engine value
   stays supported for environments where PaddlePaddle works.
5. **Tesseract PSM tuning not attempted** (see (b) above).
6. **No multi-engine fallback** (see (e) above).

## Verification (this branch)

- Unit tests touched: `test_extraction_ocr.py`,
  `test_extraction_pdf.py`, `test_extraction_text.py`,
  `test_eval_runner.py` — **43 passed, 1 skipped** (the skip is
  the paddleocr test; the tesseract test now runs since the binary
  is installed).
- API lint: `ruff check` clean, `mypy` clean (42 source files).
  `make lint`'s web step (eslint) could not run in this worktree —
  `node_modules` was never installed there and no web files were
  touched.
- V1 eval re-run after all fixes: still perfect (see above).
- Integration suite NOT run (forbidden in this workstream — shared
  test database; the parent runs it serially).
- No merge, no deploy, no production change, no hosted OCR enabled.
  $0 spent: no paid APIs, no new paid dependency (tesseract is a
  free system package; Pillow was already installed).

## Environment notes (for reproducibility)

- A VM/service replacement during the session killed the first
  combined RW eval at 394 s (SIGTERM) and wiped the
  system-installed packages — including the tesseract binary that
  had just been installed and the PostgreSQL binaries. Worktree
  files, the venv, and the datasets (all under `$HOME`) survived.
  The eval was re-run cleanly afterwards.
- The tesseract install was blocked twice by package-manager locks
  held by other work (another agent's `apt-get update`, then a
  system os-intent replay); it succeeded on retry. Tesseract
  5.3.4, `/usr/bin/tesseract`. Because VM replacements wipe
  `/usr`, a future session must reinstall it before any Tesseract
  run — the tesseract unit test skips cleanly when the binary is
  absent.
- `process.kill` on a hung session tears down its whole process
  tree including detached descendants — do not use it on a session
  whose tree holds a server.
