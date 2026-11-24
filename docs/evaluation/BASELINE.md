# PayableFix OCR evaluation — reproduced baseline (2026-11-18)

The starting point, reproduced from the frozen synthetic sets before
any fix was applied. Method, denominators and gates are defined in
`METHODOLOGY.md`. Nothing here is assumed: every number below was
measured in this session with `make eval` (V1) and the RW driver
(`eval/reports/rw-baseline-rapidocr/`).

## V1 — text-layer set (200 cases, seed 42)

The text-layer path was already perfect, and it stayed perfect
throughout. This is the control: it proves the parser and matcher
are sound, and that the RW misses below are OCR problems, not
matching problems.

| Metric | Value |
|--------|-------|
| Field F1 — vendor / date / number / total / tax | 1.0 / 1.0 / 1.0 / 1.0 / 1.0 (tp=200 each, fp=0, fn=0) |
| Line-item accuracy | 1.0 (383/383) |
| Duplicate recall | 1.0 |
| Overbilling recall | 1.0 |
| False auto-approval rate | 0.0 |
| Clean wrongly flagged | 0.0 |
| Extraction failures | 0 |
| Gates | all pass |
| Wall / peak RSS | 15.8 s / — |

Report: `eval/reports/v1-baseline/2026-11-18.{md,json}`.

## RW — realistic set (98 cases, seed 43, RapidOCR)

| Metric | Value |
|--------|-------|
| Field F1 — vendor / date / number / total / tax | 1.0 across the board (tp=92, fp=0, fn=0 — over the 92 cases that extracted; the 6 rotated extraction failures are excluded from field counts) |
| Line-item accuracy | 0.9271 (178/192) |
| Duplicate recall | None (no duplicate-fault cases in this set) |
| **Overbilling recall** | **0.5833 (7/12) — gate is ≥ 0.95: FAIL** |
| False auto-approval rate | 0.0 |
| Clean wrongly flagged | 0.359 |
| Extraction failures | 6 (all rotated cases, counted as *allowed* failures — see below) |
| Gates | FAA==0 pass, reason checks pass, no unexpected extraction failures pass |
| Wall / peak RSS | 419.3 s / 1230 MB |

Report: `eval/reports/rw-baseline-rapidocr/2026-11-18.{md,json}`.

### Per-reason metrics (the truth behind the gates)

| Reason | tp | fp | fn | Recall | Precision | F1 |
|--------|----|----|----|--------|-----------|----|
| PRICE_ABOVE_CONTRACT | 7 | 0 | 5 | 0.5833 | 1.0 | 0.7368 |
| PRICE_ABOVE_PO | 3 | 0 | 9 | 0.25 | 1.0 | 0.4 |
| PO_NOT_FOUND | 5 | 15 | 0 | 1.0 | 0.25 | 0.4 |
| LOW_CONFIDENCE_FIELD | 7 | 17 | 0 | 1.0 | 0.2917 | 0.4516 |
| CURRENCY_MISMATCH | 6 | 0 | 0 | 1.0 | 1.0 | 1.0 |
| TOTAL_MISMATCH | 6 | 0 | 0 | 1.0 | 1.0 | 1.0 |

`failure_count` is 0 despite the five missed overbilling cases: the
ocr-tolerant policy masks them (every miss still produced a fail-safe
reason — `LOW_CONFIDENCE_FIELD` or `PO_NOT_FOUND` — so the invoice
went to review, not to payment). That is why the false
auto-approval rate is 0.0 even with overbilling recall at 0.5833.
The safety net held; the detection did not.

### The 12 overbilling cases, one by one

Denominator: layout-compact-002/004/009 (text layer), scan-013/020,
rotated-031/032/033, ocr-errors-050/051/056/058. Seven passed, five
missed:

| Case | Outcome | Why |
|------|---------|-----|
| layout-compact-002/004/009 | pass (3/3) | Text layer; contract-price check is PO-independent. |
| scan-013/020 | pass (2/2) | PO misread as `P0-…` → `PO_NOT_FOUND`, but the contract lookup is by SKU only, so `PRICE_ABOVE_CONTRACT` still fired. |
| rotated-031/032/033 | **miss (3)** | Extraction failure: pdfplumber returns a 180°-rotated page character-reversed (`83.2120901:latoT`), the parse finds nothing, and the old code only fell back to PyMuPDF when pdfplumber returned *empty* pages — so the OCR fallback never ran either. |
| ocr-errors-050/051 | pass (2/2) | One line's SKU+price carried the finding even with `LAP-14` misread as `LAP-1` and a fuzzy total (`Tota1:`, confidence ~0.47–0.48). |
| ocr-errors-056/058 | **miss (2)** | Zero lines parsed: RapidOCR splits table rows so the tax% lands alone on the next line (`|18%`, `18%`, `)|18%`), the row joiner never re-joined it, and both rows of both invoices were dropped. |

### Other baseline facts

- The 6 extraction failures are the 3 rotated overbilling cases
  plus 3 clean rotated cases (034/035/036). They are *allowed*
  failures under the runner's policy, which is why
  `no_unexpected_extraction_failures` still passed.
- `PRICE_ABOVE_PO` recall 0.25: the PO check needs the PO number
  (via SKU or line number), and PO numbers are misread as `P0-…`
  often enough that 9 of 12 overbilling cases lost the PO leg. The
  contract leg (SKU-only) is what carries the overbilling gate.
- `PO_NOT_FOUND` precision 0.25 and `LOW_CONFIDENCE_FIELD`
  precision 0.2917: the fail-safe reasons fire broadly — on scans
  the total is frequently low-confidence (fuzzy `Tota1:` labels)
  and PO numbers are frequently misread. These are review-burden
  costs, not safety failures.
- Tesseract was **not** installed at baseline time (the binary had
  been removed by a VM replacement and the apt lock was held by
  another agent's stalled `apt-get update`); no Tesseract numbers
  exist for the baseline. RapidOCR was the only working engine.
- PaddleOCR's runtime is broken on this VM (OneDNN/PIR
  `NotImplementedError`); it was not measured either. The
  `paddleocr` engine value remains supported for environments
  where PaddlePaddle works.
