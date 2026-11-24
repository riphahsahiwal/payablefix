# OCR eval extension — 27% program (P2)

Dataset `27pct-ocr-v1`, seed 27: 34 scanned synthetic cases,
17 categories × 2 (clean variant-1 + faulty variant-2): layouts
(standard/compact/two-column/minimal), fonts (serif/mono),
poor_scan (100 DPI + blur + low contrast), skew (2°/5°), noise,
mixed_tax, multipage (12 lines over 2 pages), missing_values,
duplicate_totals, currency_usd, currency_aed, many_lines (12),
ambiguous_totals. Ground truth in `labels.json`, same shape as the
frozen set. Generator `eval/generator_27pct.py`, runner
`eval/run_27pct.py` + `eval/_ocr_worker_27pct.py` (one subprocess
per case × engine: honest per-case latency and peak RSS; no
database touched).

Run completed 2026-11-21 ~20:27 PKT (background run
`_tmp/run-ocr-27pct.sh`, logs `_tmp/ocr-tess.log`,
`_tmp/ocr-rapid.log`, completion marker `_tmp/ocr-27pct.done`).
Full per-category tables: `eval/reports/27pct/` (gitignored, local
only) — `27pct-ocr-2026-11-21-tess.md/.json` and
`27pct-ocr-2026-11-21-rapid.md/.json`. No blended accuracy number
is reported anywhere: one strong layout must not hide a weak one.

## Results

**Hard gate — false auto-approvals: 0 for both engines (must be 0).**

### Tesseract — 34/34 cases (all categories × 2 variants)

- Fields 149/165 (0.903), lines 89/106 (0.840). The totals exclude
  the one timeout case (see below); per-category recall in the
  report is computed over completed cases only.
- 1 error: `layout_standard-2` TIMEOUT after 300 s. Recorded as an
  error, NOT an engine verdict: the run shared the VM with other
  workstreams' pytest/Playwright (load 9.5–11.5 on 4 CPUs) and the
  first cases were starved (`layout_standard-1` took 44.4 s,
  `layout_compact-2` 218.2 s, while the same shapes later ran in
  3–6 s). Its category row (`layout_standard` field/line recall
  1.000) covers only the 1 completed case.
- Mean latency 31.3 s (300 s timeout included), max RSS ~150 MB.
- Weak cells: `poor_scan` field 0.000 / line 0.000 (both variants —
  the 100 DPI + blur + low-contrast render is unreadable);
  `skew` field 0.600 / line 0.000 (2°/5° skew defeats line
  matching); `multipage` line 0.667 (4/12 lines on variant-2);
  `layout_two_column` field 0.800 (one field lost to column order).
  Everything else: field recall 1.000, line recall 1.000.
- False exceptions (faulty variant flagged as an exception, which
  is the correct behaviour): `many_lines` 1/1, `multipage` 1/1,
  `poor_scan` 1/1, `skew` 1/1 — the fail-closed path works.

### RapidOCR — 17/17 cases (variant-1 only, clean)

- Fields 80/85 (0.941), lines 44/54 (0.815). No errors.
- Mean latency 18.7 s, max 31.0 s; max RSS ~766 MB (ONNX Runtime
  model load dominates; per-case time is steady at 15–20 s).
- Weak cells: `layout_minimal` line 0.000 (0/3 lines — minimal
  layout lines not matched despite all 5 fields found);
  `missing_values` line 0.000 (0/3); `skew` line 0.000 (0/3);
  `poor_scan` field 0.000 / line 0.000 (same unreadable render as
  Tesseract). Everything else: field recall 1.000, line recall
  1.000 (including `multipage` 12/12 and `many_lines` 12/12).
- Caveat: the RapidOCR report file's header says "n=2 per cell"
  (copied template text) — RapidOCR ran n=1 per cell (variant-1
  only). The numbers in it are the 17 variant-1 cases.

### Cross-engine read

- Both engines fail closed on `poor_scan` and `skew` (0 false
  auto-approvals; the failures surface as exceptions, not silent
  approvals). Neither engine is usable as-is on 100-DPI blurred
  scans or skewed pages without a deskew/upscale pre-pass.
- RapidOCR is steadier per-case (15–20 s) but ~5× the memory of
  Tesseract (~680 MB vs ~139 MB). Tesseract is faster on clean
  renders when the VM is quiet (2–6 s) but its latency collapses
  under CPU contention.
- Variant-2 (faulty) cases were only run under Tesseract; no
  RapidOCR variant-2 comparison exists — a follow-up run would
  need ~6 min of quiet VM time.

## Failure probes (both engines — identical)

- `probe_text_layer`: fail-safe — no readable text in PDF
  (scanned image; OCR is not enabled in the MVP text-layer path).
- `probe_corrupt`: fail-safe — ExtractionError, OCR found no
  readable text in the document (~0.6–0.9 s).
- `probe_paddleocr`: fail-safe — OCR engine 'paddleocr' is
  configured but the paddleocr package is not installed
  (PaddleOCR runtime is broken on this VM; see AGENTS.md).
- `probe_large` (oversized 600-DPI scan): ok — Tesseract 22.46 s,
  RapidOCR 14.3 s.
