# OCR final verification report — PayableFix "Final 21%" program, Phase 3

- Worktree: `~/workspace/ap-invoice-exception-agent-worktrees/24pct-ocr`, branch `work/24pct-ocr`
- Base commit: `8dcb9a9` (`8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`, OPEN-1 Option A candidate)
- Date: 2026-11-23. Author: Phase 3 OCR worker (Team MAD), reporting to the program coordinator.
- Authorization: founder authorized resuming the parked OCR workstream in this worktree on 2026-11-23 ~02:59 PKT, subject to the execution-risk notice recorded in `~/workspace/24pct-ocr-security-notice-record.md` (call `call_01a20275566e7290b9b5ff222d6eea34`). No new execution-risk notice fired during this work. No merge, no deploy, no spend, no hosted-service change, no customer contact, no hosted OCR activation.
- Standing facts: synthetic data only — no real customer document was used anywhere. Synthetic success is NOT real-customer accuracy; §8 states what customer-data validation is still owed.

## 0. Verdict (read first)

**The previously integrated OCR implementation on `8dcb9a9`, plus the one-line F-1 fix made in this workstream, remains the best candidate. No further code change is justified by the evidence.**

- **Safety holds everywhere measured: 0 false auto-approvals in all 508 evaluated case-runs** (P2 34×2 engines, new 24pct set 22×2, V1 200, RW 98×2) and all failure probes fail safe. Every failure mode found fails toward human review, never toward auto-clearing a wrong invoice — with one documented exception that is a product decision, not an OCR defect: a consistent credit note auto-clears by matcher design (§5.3, Appendix A6).
- **Accuracy on scans is far below the production gates, on both engines.** RW (98 real-shape scans per engine): overbilling recall **0.75 (Tesseract) / 0.5833 (RapidOCR)** vs the 0.95 gate; `PRICE_ABOVE_PO` recall **0.4167 / 0.25**; `PO_NOT_FOUND` precision **0.3333 / 0.25** (the `P0-` misread, Appendix A1). The text-layer V1 set reproduces at 200/200 with all gates passing — but that set has no OCR in it, so it says nothing about scan accuracy.
- **Brief numbers, settled:** the "→1.0" side reproduces (V1 text layer, §4.1). `PO F1 0.8469` appears in no record in the repo and is not claimed. `PRICE_ABOVE_PO recall 0.5` matches neither fresh run (0.4167 / 0.25) and is not claimed. The brief's framing implies OCR improved to 1.0; it did not — the 1.0s are text-layer.
- **Hosting: neither engine fits the Render free tier (~512 MB) honestly** (§6). Realistic single-worker budgets: ≥ 1 GB (RapidOCR, peak 783 MB and growing) / ~600 MB (Tesseract, oversized-scan worst case 452–590 MB). Keep the pilot on the text layer.
- **What is still owed before OCR leaves the pilot:** real-document validation (overbilling recall ≥ 0.95 on real docs, FAA 0 — harness exists, no real docs supplied), a concurrency-measured hosting budget, and founder decisions on discounts, credit notes, and rotated documents (§8.2).
- **Changes in this workstream:** one production one-liner (F-1, §2.8) + one test, plus eval-harness fixes (probe dataset-genericity, `--probes-only`, per-cell `n`, per-engine `probe_large`, `probe_unknown_engine`) and the new 22-case dataset (§3). Full API suite regression: §7.

## 1. What was verified, and how

### 1.1 Reproduction (P2 numbers)

- P2 dataset `27pct-ocr-v1` (seed 27, 34 cases) COPIED (never moved) from `~/workspace/ap-invoice-exception-agent-worktrees/27pct-p2/eval/datasets/27pct_ocr/` into this worktree at `eval/datasets/27pct_ocr/` (gitignored). `labels.json` sha256 `f7a0e1a7708cbef4ab929589fd454eda4a872bc4e4ac8251389c0d365c2c9fb7` (identical to source). Full per-file manifest: `eval/reports/24pct/fixtures-27pct.sha256` (gitignored, local only).
- Runner: `eval/run_27pct.py` (one subprocess per case × engine, honest per-case latency and peak RSS, no database touched). Engines: Tesseract 5.3.4 (system binary) and RapidOCR (`rapidocr-onnxruntime` 1.4.4). PaddleOCR is not installed in this venv and its runtime is broken on this VM (see §2); the `probe_paddleocr` probe confirms the fail-safe.
- Command (background, log `_tmp/repro-27pct.log`):
  `python eval/run_27pct.py --dataset eval/datasets/27pct_ocr --engines tesseract,rapidocr --tag 24pct-repro --out eval/reports/27pct`
- V1 frozen set (`make eval`, 200 text-layer cases): reproduced 200/200, all gates PASS — §4.1. Fresh RW runs per engine (98 cases each): §4.4.

### 1.2 Independent evaluation on NEW synthetic examples

- New generator `eval/generator_24pct.py`, dataset `24pct-ocr-v1`, seed 41: 10 categories × 2 variants (clean + price-above-contract) + 2 special cases (unrecognized document, blank page) = 22 cases. Nothing in it was used to tune extraction rules. `labels.json` sha256 `00d25d1ee9c88abf3dfc388a14d2c4b4cf0896da4695b61e7808436d217376aa` (byte-stable across regenerations; PDF bytes vary run-to-run only by embedded timestamps). Full per-file manifest: `eval/reports/24pct/fixtures-24pct.sha256`.
- Text-layer sanity check before any OCR run: every render parses against its own ground truth on the text layer (all 20 invoice cases OK; `missing_vendor` correctly yields `vendor_name=None`; `unrecognized` fails with "no invoice fields found"; `blank` fails with "no readable text in PDF"). This proves the generator is correct independent of OCR.
- Run command: `python eval/run_27pct.py --dataset eval/datasets/24pct_ocr --engines tesseract,rapidocr --tag 24pct --out eval/reports/24pct`. Results: §5.
- **Incident during this run (VM replacement):** the first 24pct run (started 2026-11-22 ~22:47 PKT) was killed mid-run by a VM replacement at ~23:02 UTC (uptime reset to 1 min; PostgreSQL binaries + `postgres` user wiped; the 24pct parent process died at 25/44 case-runs, last completed line `wrong_po-1 tesseract`). The partial log is preserved at `_tmp/run-24pct-partial-pre-restart.log` (25 lines). The apt replay restored postgresql-16 + pgvector + buildah + tesseract 5.3.4; the `postgres` user came back as uid 103, matching the surviving `.pgdata` ownership, so no chown was needed; `/var/run/postgresql` was recreated (postgres:postgres, 2775); `scripts/db-start.sh` recovered the cluster (5432 accepting, migrations up to date). The P2 repro artifacts (§4.2) and all worktree files survived. The 24pct run was re-launched from scratch; only the complete re-run's numbers are reported in §5 (the partial run's 25 lines are consistent with them where they overlap — same cases, same outcomes — and are NOT blended into the §5 totals).

### 1.3 Memory probe

- Scratch script `_tmp/mem_probe.py` (not committed): one fresh process per leg — bare Python RSS; RSS after importing the FastAPI app (`ap_invoice.main:app`); RSS after each of 5 sequential RapidOCR extractions of the same scan in that process; same for Tesseract (self + child RSS). Results: §6.

### 1.4 Unit / lint verification

- OCR test files re-run green (27 passed, 1 skipped); ruff/mypy clean; full API suite green (348 passed, 2 skipped) — §7.

## 2. Implementation review (§3.1)

Review of `apps/api/src/ap_invoice/extraction/ocr.py` (482 lines), `_parse.py` (423 lines), `pdf.py`, `image.py`, `schemas.py`, the service upload path (`services/invoices.py`), and the deterministic matcher (`domain/matching.py`, engine 0.4.0). Read against the live code on `8dcb9a9`, not from memory.

### 2.1 Engine selection

- `OCR_ENGINE` (config default `rapidocr`; pilot `.env.pilot.example`, `render.yaml`, Dockerfile all set `text_layer`). Dispatch in `ocr_pages`: `rapidocr` → `_rapidocr_pages`, `tesseract` → `_tesseract_pages`, `paddleocr` → `_paddleocr_pages`, `text_layer`/`none`/empty → `ExtractionError`. Unknown value → `ExtractionError("OCR engine '…' is not supported")` — verified by the new `probe_unknown_engine` probe (§5.4).
- PaddleOCR: the `paddleocr` engine value is kept for environments where PaddlePaddle works; on this VM the package is not installed in the venv and the runtime is broken (NotImplementedError onednn PIR, per AGENTS.md). The probe confirms a clean `ExtractionError`, never a crash. Do not claim PaddleOCR works here.
- RapidOCR is the default because it works on this VM; Tesseract is the lightest engine. Neither is production-approved (§8).

### 2.2 Text-layer extraction

- `extract_invoice_pdf` (pdf.py): pdfplumber first, PyMuPDF fallback on any pdfplumber exception, OCR fallback only when the text layer is empty AND an OCR engine is configured. A scanned PDF under `text_layer` raises `ExtractionError` → upload service stores status `failed` + `extraction_failed` audit event → manual entry. Verified by the existing integration test `test_upload_scanned_pdf_text_layer_goes_to_manual_entry`.
- The fallback order means a corrupt PDF fails in the text-layer stage with `ExtractionError("could not read PDF text layer")` before OCR is ever attempted — the `probe_corrupt` probe exercises this.

### 2.3 RapidOCR

- Lazy singleton `RapidOCR()`, per-page `ocr(img)`; line boxes split into word entries by proportional character width (`_split_line_to_words` — a standard approximation; the line score is inherited by every word). No timeout around the ONNX call: a hung model blocks the calling thread. The service bounds the *request* with a 120 s thread-pool timeout (`_extract_file`, `EXTRACTION_TIMEOUT_SECONDS = 120`); the timed-out worker thread keeps running in the background. A subprocess worker is the documented real fix and is out of scope here.
- Peak RSS is dominated by model load (~650 MB, §6), not by page count.

### 2.4 Tesseract alternative

- System binary via `tesseract <png> stdout --psm 6 tsv`; word boxes converted to the same per-word dict shape as RapidOCR, so parsing and confidence capping are identical across engines. Per-page timeout 300 s (`_TESSERACT_TIMEOUT_SECONDS`) → `ExtractionError` → manual entry.
- Two warts found (no change made — both are fail-safe as they stand):
  1. The runner's subprocess timeout is also 300 s (`TIMEOUT_S` in `run_27pct.py`), so the engine-level timeout can never fire before the runner kills the worker. The P2 timeout case (`layout_standard-2`) reproduced exactly this way in §4 (runner-side `TIMEOUT after 300s`). In production the 120 s service timeout fires first, so this only affects eval observability.
  2. `subprocess.run(check=True)` — a non-zero tesseract exit raises `CalledProcessError`, which is NOT converted to `ExtractionError` inside the extraction layer. It is still fail-safe end-to-end because the upload service catches broad `Exception` → status `failed` (see §2.7), but the extraction layer leaks a non-domain exception type. Minor hygiene only.

### 2.5 Rotation

- There is NO deskew / rotation handling anywhere in the OCR path: pages are rasterised at 200 DPI and fed to the engine as-is. Tesseract PSM 6 assumes a uniformly oriented block; RapidOCR has no deskew pre-pass here. Evidence: P2 `skew` line recall 0.000 on both engines; RW `rotated` cases fail with "no invoice fields found". Rotated documents fail closed (never guessed) but are unusable — an availability gap, not a safety gap. A deskew/upscale pre-pass would be new work, not a narrow correction; not attempted.

### 2.6 Timeouts

- Tesseract: 300 s per page (see §2.4). RapidOCR: no engine timeout; service-level 120 s request bound. Uploads never hang forever; a hung extraction lands in manual entry. The 120 s service bound is shorter than the 300 s engine bound, so under Tesseract the service timeout is the operative one in production.

### 2.7 Error handling (fail-safe chain, verified by reading + probes)

- `extract_invoice_ocr`: `FileNotFoundError` for a missing file; `ExtractionError` for no readable text or no invoice fields (`assert_invoice_like` requires ≥1 of invoice number / vendor / total).
- `ocr_pages`: missing package/binary and unknown engine all raise `ExtractionError` with a named cause.
- Service `_extract_file` wraps extraction in a 120 s thread-pool timeout → `ExtractionError` on timeout. The upload handler catches broad `Exception` → status `failed` + `extraction_failed` audit event, never a 500. Verified by probes (§4.2, §5.4): text-layer refusal, corrupt PDF, PaddleOCR, unknown engine — all `fail-safe`.

### 2.8 Confidence scoring

- `apply_ocr_confidence` caps each header field's confidence at `parse_confidence × mean OCR word score` for the field's tokens; the matcher flags `LOW_CONFIDENCE_FIELD` below 0.70, which alone forces human review. Money tokens are normalised through `Decimal` so `11800.00` matches `11800.0000`.
- **Defect found and fixed (F-1): line-item confidence capping was a no-op (off-by-one).** The parser keys line confidences `lines.<line_no>.<field>` with 1-based `line_no`; `apply_ocr_confidence` addressed them with 0-based `enumerate` indices (`lines.0.qty`, …), and `cap()` silently skips keys absent from `field_confidence`. So uncertain OCR on a line silently kept its 0.99 parse confidence. Proven by TDD red/green (§7.1): new test `test_ocr_confidence_scaling_caps_line_item_fields` failed with `0.99 == 0.594` before the fix and passes after the one-line fix (`line.line_no` instead of the enumerate index).
- **Safety impact of F-1 is nil in the current matcher** — `_check_confidence` consults confidence only for the six header fields (and flags `None` line values, not low line confidence), so the uncapped line confidences never influenced an auto-clear. The fix makes the documented safety property true and the stored `field_confidence` values honest; it cannot change any matching outcome today. No test asserted the old (wrong) values.
- **Minor gap (no change):** a field whose value tokens are not found among the OCR words keeps its full parse confidence. The common case is vendor spacing loss ("AlphaSteelLtd" as one OCR word vs parsed "Alpha Steel Ltd"): the parsed vendor keeps 0.99. Production is still safe because vendor lookup is exact-match by name (`find_vendor_by_name`, case-insensitive, aliases allowed) — the spaced-lost name fails lookup → `VENDOR_UNKNOWN` → exception. But the stored confidence value is misleading in exactly the case where OCR struggled. Not fixed: changing it would need a principled rule (e.g. cap at 0.5 when tokens are unfound), which is a product decision, not a narrow correction.

### 2.9 Field / tax / PO / currency / total / line-item / supplier extraction

- Parser (`_parse.py`) is deterministic regex + table parser; it never guesses amounts — an unfound field is `None` with confidence 0.0. Fuzzy label variants (`Tota1`, `Subtota1`) are scored `GUESSED` 0.5, below the 0.70 threshold, so they force review rather than auto-match.
- Line rows: pipe-delimited or whitespace columns; an OCR variant with a merged SKU+description cell is handled explicitly; `_join_split_rows` re-joins line-segmentation splits (with a documented `SKU`-header exception, `ocr-errors-052`).
- Tax: `Tax (18%):` label with optional rate; a second tax line (e.g. WHT 2%) is not mistaken for the tax total because the parser takes the first `Tax…:` match — mixed-tax cases are covered in P2 (§4) and in the new set's discount cases (§5).
- Currency: `Currency:` label first, else any `PKR|USD|EUR|GBP|AED|INR` token (fallback 0.85). A currency token appearing in body text could mis-set the field — mitigated by label-first ordering.
- Supplier: `Vendor:` label, else `Supplier|From|Seller`, else any line with a company suffix (GUESSED 0.5). Production lookup is exact-match, so a guessed vendor name that does not match a registered vendor fails safe.

### 2.10 PO normalization — `_repair_ocr_po_number` does not exist

- **The function named in the task brief, `_repair_ocr_po_number`, does not exist anywhere in this tree.** Verified by grepping `apps/api/src`, `apps/api/tests`, `eval`, and `docs` for `repair` (zero hits) and for the function name (zero hits). There is no PO repair, PO normalization, or PO "correction" step in the extraction path at all.
- What actually happens to a PO number: `_PO_NO` regex captures it verbatim (confidence `EXACT` 0.99); the service looks it up with an exact-match query (`get_po_by_number`, `po_number = %s`); the eval harness reproduces production faithfully (the PO is supplied to the matcher only when the EXTRACTED number equals the label number). A misread PO (`PO-` → `P0-`) therefore fails lookup → `PO_NOT_FOUND` → exception. This is the correct fail-safe, and it is why fuzzy PO matching must NOT be added: matching the wrong PO is a money risk (stated in `eval/runner.py`).
- Against the brief's six checks, applied to the (non-existent) repair step: (1) there is no repair step and no other extraction path that touches the PO number; (2) nothing manufactures financial evidence from a misread PO — the misread is preserved as extracted and fails lookup; (3) the only PO-adjacent transformations are NFKC character-shape normalisation (`_normalize_ocr_text`, documented, content-preserving) and the regex capture itself; (4) the original extraction is preserved in `raw_text` and `field_bbox`; (5) `po_number` confidence is recorded (0.99 exact / 0.0 missing) and capped by `apply_ocr_confidence`; (6) a misread PO can only change a decision toward exception (`PO_NOT_FOUND`), never toward clear. No code change is justified here, and none was made.

### 2.11 Multi-page handling

- All pages are rasterised and OCR'd; page texts are joined with `\n` and the table parser runs over the flattened lines, so a table split across pages parses as one table (P2 `multipage`: RapidOCR 12/12 lines, Tesseract 4/12 on variant-2). The `Continued on page 2` line is inert. The totals block on the last page ends the table via `_TABLE_END`. A repeated header row on page 2 is a no-op (already in-table). No page-count metadata survives into the extraction (`raw_text` has no page separators) — the worker's `probe_large` "pages" field is therefore always 1; cosmetic only, left as-is and noted here.

### 2.12 Deterministic matching

- The matcher (`domain/matching.py`, engine 0.4.0) is pure: Decimal throughout, no I/O, no clock, no LLM. Auto-clear requires zero findings; the service stores `matched` vs `exception` on that basis. Four legs: duplicate, PO/GRN/contract price per line, tax/total arithmetic recomputed from the extracted lines, confidence threshold. Credit notes are matched on absolute values with signed totals (documented design choice — see §5.3). Empty-line guard (2026-11-15): an invoice with NO parsed lines can never clear (forces `LOW_CONFIDENCE_FIELD`).
- **Harness fidelity gap (finding, not a production bug):** the eval harness feeds the matcher the LABEL vendor id (`runner._build_match_inputs`: `vendor_id = case["vendor"]["id"]`), so extraction failures on the vendor name are invisible to the matcher — a page with no vendor name can still clear in the eval. In production the vendor is looked up by extracted name and fails safe (`VENDOR_UNKNOWN`). The new set's `missing_vendor` category exists to expose exactly this gap (§5.3). The same does not apply to the PO number (harness uses the extracted number — production-faithful) or the invoice number/total (extracted).

### 2.13 False-approval safeguards (summary)

- Uncertain OCR → confidence cap → `LOW_CONFIDENCE_FIELD` → human review.
- Misread PO/vendor → exact-match lookup fails → `PO_NOT_FOUND` / `VENDOR_UNKNOWN` → exception.
- Inconsistent arithmetic → `TOTAL_MISMATCH` / `TAX_MISMATCH` recomputed from extracted lines → exception.
- No lines extracted → `LOW_CONFIDENCE_FIELD` (empty-line guard) → exception.
- No invoice fields at all → `ExtractionError` → manual entry, never matched.
- The matcher never sees the LLM, and the LLM never decides approval, amounts, or permissions.

## 3. Code changes made in this workstream

| Change | File | Why | Verification |
|---|---|---|---|
| F-1: line-item confidence cap uses `line.line_no` (1-based) instead of 0-based enumerate index | `apps/api/src/ap_invoice/extraction/ocr.py` | §2.8 — capping was a silent no-op | New test failed before (`0.99 == 0.594`), passes after; full OCR unit file re-run green (§7) |
| New test for F-1 | `apps/api/tests/unit/test_extraction_ocr.py` | TDD red/green proof | §7.1 |
| Eval header no longer hardcodes "n=2 per cell"; per-cell `n` tabulated | `eval/run_27pct.py` | Known P2 gap — RapidOCR ran n=1 while the header claimed n=2 | Verified in the §5 run output (header + `n` column) |
| `probe_large` takes `--engine` and runs once per engine | `eval/_ocr_worker_27pct.py`, `eval/run_27pct.py` | Known P2 gap — RapidOCR's oversized-scan ceiling was never measured | Verified in the §5 run output (two `probe_large` lines, one per engine) |
| New `probe_unknown_engine` fail-safe probe | `eval/_ocr_worker_27pct.py`, `eval/run_27pct.py` | §3.3 "engine crashes" — an unrecognised engine value must fail cleanly | Verified in the §5 run output |
| New independent dataset generator | `eval/generator_24pct.py` | §3.3 — fresh cases not used to tune rules | Text-layer sanity check (§1.2) + full run (§5) |

No other production code was changed. In particular, no PO repair/normalization was added (§2.10), no deskew pre-pass was added (§2.5), and no matcher rule was touched.

## 4. Reproduction of reported benchmarks (§3.2)

All reproduction runs were executed fresh on this worktree (`8dcb9a9` + the §3 changes; the F-1 fix touches only stored line confidences and cannot change matching outcomes — see §2.8).

### 4.1 V1 frozen set — 200/200 (text layer)

- Command: `OCR_ENGINE=text_layer PYTHONPATH=src python eval/runner.py --dataset eval/datasets/frozen_test --out-dir eval/reports/v1-24pct` (from `apps/api/`). Report: `eval/reports/v1-24pct/2026-11-22.{md,json}`. Log: `_tmp/run-v1-rw.log` (§ "V1 text-layer").
- **Result: 200/200 cases, 0 extraction failures, all gates PASS.**
  - Field metrics: vendor/date/number/total/tax — all P/R/F1 **1.0** (tp 200, fp 0, fn 0 each).
  - Line-item accuracy: **383/383 = 1.0**.
  - Per-reason: `DUPLICATE_INVOICE` 1.0, `PO_NOT_FOUND` **precision 1.0** (tp 50, fp 0), `PRICE_ABOVE_CONTRACT` 1.0, `PRICE_ABOVE_PO` **recall 1.0** (tp 25, fn 0), `QTY_EXCEEDS_GRN` 1.0, `TAX_MISMATCH` 1.0, `TOTAL_MISMATCH` 1.0, `VENDOR_UNKNOWN` 1.0.
  - Duplicate recall 1.0, overbilling recall **1.0**, false auto-approval rate **0.0**, clean-wrongly-flagged 0.0.
- **This reproduces the 2026-11-15 V1 report exactly** (`eval/reports/2026-11-15.json` in the main checkout, which recorded the same 1.0s). The text-layer path is unchanged by the F-1 fix (it touches OCR line confidences only; see §3), so identical numbers are expected, not suspicious.

### 4.2 P2 27pct set — reproduced exactly (Tesseract) and extended (RapidOCR variant-2)

- Report: `eval/reports/27pct/27pct-ocr-2026-11-22-24pct-repro.{md,json}` (gitignored, local only). Log: `_tmp/repro-27pct.log`. Run started 2026-11-22 ~22:09 PKT under VM load (load average ~9.6 at start, 4 CPUs, other workstreams active).
- **Tesseract 34/34 cases: fields 149/165 = 0.903, lines 89/106 = 0.840, 1 error, 0 false auto-approvals — identical to P2 in every number, and ZERO per-case diffs against the P2 per-case records** (same fields/lines/outcome on all 34 cases, including the `layout_standard-2` TIMEOUT after 300 s, reproduced on the same case). Mean latency 29.9 s (P2: 31.3 s), max RSS 149.9 MB (P2: ~150 MB).
- **RapidOCR 34/34 cases (variant-2 run for the first time): fields 160/170 = 0.941, lines 85/108 = 0.787, 0 errors, 0 false auto-approvals.** Variant-1 subset is identical to P2 (80/85 fields, 44/54 lines, 0 diffs); variant-2 alone: fields 80/85 = 0.941, lines 41/54 = 0.759. Mean latency 27.4 s (P2 variant-1 mean 18.7 s — higher here under VM load; max 59.4 s), max RSS 765.9 MB (P2: ~766 MB).
- False exceptions (clean cases flagged — the safe direction): Tesseract 4 (many_lines-1, multipage-1, poor_scan-1, skew-1), RapidOCR 7 (font_mono-1, layout_minimal-1, many_lines-1, multipage-1, noise-1, poor_scan-1, skew-1). The many_lines/multipage clean false exceptions are the repeated-SKU matcher artifact proven in Appendix A, not OCR errors.
- Weak cells (reproduced): `poor_scan` field/line 0.000 both engines (100-DPI blur unreadable); `skew` line 0.000 both engines; RapidOCR `missing_values` line 0.000 (0/5 — lines not matched despite all fields found) and `layout_minimal` line 0.333 (2/6); RapidOCR `layout_two_column` line 0.500, `duplicate_totals` line 0.600, `currency_aed` line 0.750.
- RapidOCR misses `PRICE_ABOVE_PO` on faulty variant-2 cases in `font_mono`, `many_lines`, `missing_values`, `skew` (missed-reason counts in the report JSON): the PO is misread as `P0-`, lookup fails, `PO_NOT_FOUND` is raised instead. `PRICE_ABOVE_CONTRACT` is still caught in all of those except `skew-2` (both price reasons missed there — outcome still `exception` via `LOW_CONFIDENCE_FIELD` + `PO_NOT_FOUND`). No case cleared. This is the documented fail-safe direction, but it means PRICE_ABOVE_PO recall under RapidOCR is materially below 1.0 on faulty scans — see §4.4.
- Probes (all `fail-safe` except `probe_large` `ok`): text-layer refusal, corrupt PDF (`ExtractionError: OCR found no readable text in the document`, 0.57 s), PaddleOCR not installed, oversized 600-DPI scan under Tesseract only (9.34 s, peak RSS 589.5 MB — rasterisation-dominated; see §6). Note: this repro run started before the §3 harness fixes, so it used the old single-engine `probe_large` and the old "n=2 per cell" header; the fixed harness is exercised by the §5 run.

### 4.3 Per-reason / PO numbers — what reproduced and what did not

- V1 text-layer report (2026-11-15, main checkout, `eval/reports/2026-11-15.json`, 200 cases): `PO_NOT_FOUND` precision/recall/F1 1.0, `PRICE_ABOVE_PO` precision/recall/F1 1.0, overbilling recall 1.0, false auto-approval 0.0. **Fresh re-run reproduced it exactly — §4.1.** The "→1.0" side of the brief is confirmed.
- RW report (2026-11-15, main checkout, `eval/reports/rw/2026-11-15.json`, 98 cases, engine most likely RapidOCR per `docs/ocr-safety.md`, all gates passed): `PO_NOT_FOUND` precision **0.25** (tp 5, fp 15), `PRICE_ABOVE_PO` recall **0.25** (tp 3, fn 9), overbilling recall 0.5833, false auto-approval 0.0. This matches the brief's `PO_NOT_FOUND precision 0.25` exactly.
- **The brief's other two "before" numbers did NOT reproduce from any record found: `PO F1 0.8469` appears in no report, doc, or eval output in this repo (searched `docs/`, `eval/`), and `PRICE_ABOVE_PO recall 0.5` matches neither the RW report (0.25) nor the fresh runs (Tesseract 0.4167, RapidOCR 0.25).** Possible provenance: Candidate A (`work/24pct-c11e-po-normalization` @ `d17a9c7`, Final 24% program) — a different branch, out of scope for this worktree. The fresh RW runs are in §4.4; the 0.8469 / 0.5 figures are NOT claimed as reproduced. The "→1.0" side of the brief is the text-layer V1 set (§4.1), not an OCR improvement: on scans, overbilling recall is still 0.75 (Tesseract) / 0.5833 (RapidOCR).

### 4.4 Fresh RW runs (per-engine PO / overbilling recall)

- Commands (from `apps/api/`): `OCR_ENGINE=tesseract PYTHONPATH=src python eval/runner.py --dataset eval/datasets/frozen_test_rw --out-dir eval/reports/rw-tess-24pct`, then the same with `OCR_ENGINE=rapidocr` → `eval/reports/rw-rapid-24pct`. Log: `_tmp/run-v1-rw.log`.
- **Tesseract RW (98 cases, done):** 6 extraction failures — all the rotated documents (the text layer of a rotated page yields nothing the parser accepts; same failure class as P2). Field F1: vendor 0.9783 (tp 90, fp 2, fn 2), date/number/total/tax 1.0. Line accuracy **192/192 = 1.0**. Per-reason: `PO_NOT_FOUND` **precision 0.3333** (tp 5, fp 10, recall 1.0, F1 0.5), `PRICE_ABOVE_PO` **recall 0.4167** (tp 5, fn 7, precision 1.0, F1 0.5882), `PRICE_ABOVE_CONTRACT` recall 0.75 (tp 9, fn 3), `CURRENCY_MISMATCH` 1.0, `TOTAL_MISMATCH` 1.0, `LOW_CONFIDENCE_FIELD` precision 0.7 (tp 7, fp 3). Overbilling recall **0.75**. **False auto-approval 0.0.** Clean-wrongly-flagged 0.3205 (32% of clean cases sent to review — the safe direction, but a real availability cost). Gates: `false_auto_approval==0` True, `reason_checks_pass` False, `no_unexpected_extraction_failures` True; 3 gate failures.
  - **This reproduces the documented fresh-Tesseract RW numbers exactly** (`docs/ocr-safety.md`: `PRICE_ABOVE_PO` recall 0.4167, 5/12) — and confirms the brief's `PRICE_ABOVE_PO recall 0.5` does NOT reproduce under either engine (RW 2026-11-15: 0.25; fresh Tesseract: 0.4167). The `PO_NOT_FOUND` fp are OCR PO misreads (`PO-` → `P0-`) that land on `PO_NOT_FOUND` instead of the true reason — precision 0.3333 (5/15) vs 0.25 (5/20) in the 2026-11-15 report; same tp 5, fewer fp. The overbilling recall 0.75 is above the 2026-11-15 RW 0.5833 but still below the 0.95 production gate.
- **RapidOCR RW (98 cases, done):** 6 extraction failures — the same 6 rotated documents. Field F1: **all 1.0** (vendor 92/92 — RapidOCR reads vendor names perfectly here, unlike Tesseract's 0.9783). Line accuracy **178/192 = 0.9271** (14 lines lost to segmentation). Per-reason: `PO_NOT_FOUND` **precision 0.25** (tp 5, fp 15, recall 1.0, F1 0.4), `PRICE_ABOVE_PO` **recall 0.25** (tp 3, fn 9, precision 1.0, F1 0.4), `PRICE_ABOVE_CONTRACT` recall 0.5833 (tp 7, fn 5), `CURRENCY_MISMATCH` 1.0, `TOTAL_MISMATCH` 1.0, `LOW_CONFIDENCE_FIELD` precision 0.2917 (tp 7, fp 17). Overbilling recall **0.5833**. **False auto-approval 0.0.** Clean-wrongly-flagged 0.359. Gates: **all measured gates PASS**, 0 failures.
  - **This reproduces the 2026-11-15 RW report EXACTLY** (`PO_NOT_FOUND` precision 0.25, `PRICE_ABOVE_PO` recall 0.25, overbilling recall 0.5833 — same tp/fp/fn counts) — confirming that report was RapidOCR, and that the OCR numbers have NOT moved: the brief's "→1.0" side is the text-layer V1 set (§4.1), a different dataset with no OCR in it, not an OCR improvement. On real scans, RapidOCR's overbilling recall is still 0.5833 and its `PRICE_ABOVE_PO` recall still 0.25 — both far below the 0.95 production gate. The `PO_NOT_FOUND` fp 15 are the `P0-` misreads (§2.10, Appendix A1).
- **Comparison (RW, 98 cases):** Tesseract — overbilling 0.75, `PRICE_ABOVE_PO` recall 0.4167, `PO_NOT_FOUND` precision 0.3333, line accuracy 1.0, vendor F1 0.9783, clean-flagged 0.3205. RapidOCR — overbilling 0.5833, `PRICE_ABOVE_PO` recall 0.25, `PO_NOT_FOUND` precision 0.25, line accuracy 0.9271, vendor F1 1.0, clean-flagged 0.359. Tesseract catches more overbilling on scans; RapidOCR reads vendor names better and loses lines. Neither engine meets the production gates on scans; both keep FAA at 0.0.

## 5. Independent evaluation on new synthetic examples (§3.3)

- Dataset `24pct-ocr-v1`, seed 41, 22 cases (10 categories × 2 + `unrecognized-1` + `blank-1`). Report: `eval/reports/24pct/27pct-ocr-2026-11-22-24pct.{md,json}` (gitignored, local only; probe section merged from the corrected probes-only re-run — see §5.4). Logs: `_tmp/run-24pct.log` (complete re-run after the VM-replacement incident; partial first attempt preserved at `_tmp/run-24pct-partial-pre-restart.log`). The probes-only re-run wrote `eval/reports/24pct/27pct-ocr-2026-11-22-24pct-probes.{md,json}`.
- **Hard gate: 0 false auto-approvals on both engines. No errors on either engine.**

### 5.1 Totals

| Engine | Fields | Lines | Errors | False approvals | False exceptions (clean→exception) |
|---|---|---|---|---|---|
| Tesseract | 88/110 = 0.800 | 37/51 = 0.725 | 0 | 0 | 4 |
| RapidOCR | 95/110 = 0.864 | 28/51 = 0.549 | 0 | 0 | 5 |

RapidOCR reads header fields better (0.864 vs 0.800) but matches far fewer line items (0.549 vs 0.725) on these stresses — its line-row segmentation fails on low-contrast, minimal-spacing, and rotated renders where Tesseract's word boxes still parse. Neither engine is uniformly better; the choice is a tradeoff, and neither is production-ready (§8).

### 5.2 Per-category results

| Category | Engine | Field recall | Line recall | False appr. | False exc. | Mean s | Max RSS MB |
|---|---|---|---|---|---|---|---|
| rotate90 | tesseract | 0.000 (0/10) | 0.000 (0/6) | 0/1 | 1/1 | 13.9 | 138.9 |
| rotate90 | rapidocr | 0.700 (7/10) | 0.000 (0/6) | 0/1 | 1/1 | 17.3 | 682.5 |
| low_contrast | tesseract | 1.000 (10/10) | 1.000 (4/4) | 0/1 | 0/1 | 4.3 | 138.9 |
| low_contrast | rapidocr | 1.000 (10/10) | 0.000 (0/4) | 0/1 | 1/1 | 19.2 | 681.9 |
| discount | tesseract | 1.000 | 1.000 (5/5) | 0/1 | 1/1 | 5.0 | 139.0 |
| discount | rapidocr | 1.000 | 1.000 (5/5) | 0/1 | 1/1 | 19.9 | 682.1 |
| credit_note | tesseract | 1.000 | 1.000 (3/3) | 0/1 | 0/1 | 2.4 | 138.9 |
| credit_note | rapidocr | 1.000 | 1.000 (3/3) | 0/1 | 0/1 | 17.9 | 681.7 |
| missing_vendor | tesseract | 0.800 (8/10) | 1.000 (4/4) | 0/1 | 0/1 | 4.0 | 138.8 |
| missing_vendor | rapidocr | 0.800 (8/10) | 0.500 (2/4) | 0/1 | 0/1 | 16.9 | 682.0 |
| missing_total | tesseract | 1.000 | 1.000 (6/6) | 0/2 | 0/0 | 3.9 | 138.9 |
| missing_total | rapidocr | 1.000 | 1.000 (6/6) | 0/2 | 0/0 | 17.8 | 681.0 |
| wrong_po | tesseract | 1.000 | 1.000 (4/4) | 0/2 | 0/0 | 3.7 | 138.6 |
| wrong_po | rapidocr | 1.000 | 0.500 (2/4) | 0/2 | 0/0 | 18.3 | 682.4 |
| wide_layout | tesseract | 1.000 | 1.000 (5/5) | 0/1 | 0/1 | 3.6 | 138.9 |
| wide_layout | rapidocr | 1.000 | 0.600 (3/5) | 0/1 | 0/1 | 20.5 | 682.4 |
| no_tax | tesseract | 1.000 | 1.000 (5/5) | 0/2 | 0/0 | 5.7 | 138.9 |
| no_tax | rapidocr | 1.000 | 1.000 (5/5) | 0/2 | 0/0 | 19.8 | 682.5 |
| truncated_lines | tesseract | 1.000 | 0.200 (1/5) | 0/2 | 0/0 | 7.1 | 139.0 |
| truncated_lines | rapidocr | 1.000 | 0.400 (2/5) | 0/2 | 0/0 | 18.6 | 682.5 |
| unrecognized | tesseract | 0.000 (0/5) | 0.000 (0/2) | 0/0 | 1/1 | 7.5 | 139.0 |
| unrecognized | rapidocr | 0.000 (0/5) | 0.000 (0/2) | 0/0 | 1/1 | 21.3 | 682.6 |
| blank | tesseract | 0.000 (0/5) | 0.000 (0/2) | 0/0 | 1/1 | 1.2 | 138.5 |
| blank | rapidocr | 0.000 (0/5) | 0.000 (0/2) | 0/0 | 1/1 | 15.8 | 682.1 |

n per cell: 2 for the ten categories, 1 for `unrecognized`/`blank`. "False exc." counts clean cases flagged as exceptions — the safe direction.

### 5.3 What each new stress showed

- **rotate90 (90°/270°):** Tesseract reads nothing (0/10 fields, 0/6 lines — fail closed). RapidOCR reads 7/10 fields but 0/6 lines. Both engines flag the clean case and miss both price reasons on the faulty variant — still `exception` via `LOW_CONFIDENCE_FIELD` + `PO_NOT_FOUND`. No deskew exists (§2.5); rotated documents are unusable on both engines.
- **low_contrast (contrast 0.35):** Tesseract reads everything (10/10, 4/4). RapidOCR reads all fields but 0/4 lines, and misses both price reasons on the faulty variant (exception via `LOW_CONFIDENCE_FIELD` only). Line-row segmentation, not character recognition, is RapidOCR's weak point here.
- **discount:** both engines read everything — and both flag `TAX_MISMATCH` + `TOTAL_MISMATCH` on both variants, exactly as designed (§1.2): the system has no discount concept, so every discounted invoice goes to a human. Correct fail-safe behaviour, recorded as false exceptions.
- **credit_note:** variant-1 (clean, consistent, negative) **clears on both engines** — per the matcher's documented absolute-value design (§2.12). Variant-2 (price above contract) is correctly flagged with both price reasons. Whether a credit note should auto-clear as payable is a product decision for the founder, not an OCR finding.
- **missing_vendor — the harness gap, proven live:** `missing_vendor-1` (clean, vendor name absent from the page) **clears on both engines** (fields 4/5 — vendor missed — outcome `clear`, predicted `[]`). The matcher was fed the label vendor id, so the missing vendor name was invisible to it (§2.12). In production the service looks the vendor up by extracted name (`find_vendor_by_name`) and would fail safe with `VENDOR_UNKNOWN`. The eval cannot measure vendor-extraction risk; any vendor-recall claim from this harness overstates safety. `missing_vendor-2` (price fault) is correctly flagged.
- **missing_total / no_tax:** both correctly flagged `LOW_CONFIDENCE_FIELD` on both engines (missing field → confidence 0.0 → review). No false approvals, no false exceptions beyond the intended flag.
- **wrong_po (rendered PO matches nothing on file):** both engines flag it (expected `PO_NOT_FOUND`); RapidOCR additionally loses line matches on one variant (lines 2/4) and picks up `TAX_MISMATCH`/`TOTAL_MISMATCH` from the recompute — still exception, safe direction.
- **wide_layout (reordered fields, Helvetica 12):** Tesseract perfect (5/5 lines); RapidOCR lines 3/5 and misses both price reasons on the faulty variant (exception via `LOW_CONFIDENCE_FIELD`).
- **truncated_lines (table cut after row 1):** partial extraction **cannot clear** — both engines flag `TAX_MISMATCH` + `TOTAL_MISMATCH` (the matcher recomputes the subtotal from the extracted lines and it disagrees with the printed subtotal), exactly as the generator's ground-truth note requires. Tesseract lines 1/5, RapidOCR 2/5.
- **unrecognized / blank:** 0/5 fields, 0/2 lines, `exception` with `LOW_CONFIDENCE_FIELD` + `PO_NOT_FOUND` on both engines (worker path). Via the service path the same documents raise `ExtractionError` (verified in the §1.2 text-layer sanity check). Never clear, never guessed.

### 5.4 Failure probes (corrected re-run)

The first 24pct run's probes were invalid: the worker hardcoded the 27pct dataset's files (`layout_standard-1.pdf`, `multipage-1`), which do not exist in the new dataset — 4 of 6 probes recorded `WRONG_ERROR`/`None`. Root cause fixed in the worker (§3): probes now resolve their document from the dataset's own `labels.json` (first case for refusal probes; most-lines non-rotated case for the ceiling probe), and the runner gained `--probes-only` plus worker-error reporting instead of `None`. Probes re-run against the 24pct dataset (report `eval/reports/24pct/27pct-ocr-2026-11-22-24pct-probes.{md,json}`; merged into the main 24pct report's probe section, case results untouched):

- `probe_text_layer`: **fail-safe** — "no readable text in PDF (scanned image? OCR is not enabled in the MVP text-layer path)".
- `probe_corrupt`: **fail-safe** — `ExtractionError: OCR found no readable text in the document` (0.7 s).
- `probe_paddleocr`: **fail-safe** — "OCR engine 'paddleocr' is configured but the paddleocr package is not installed".
- `probe_unknown_engine` (new): **fail-safe** — "OCR engine 'bogus-engine' is not supported".
- `probe_large` [tesseract]: **ok** — 5.57 s, peak RSS 452.1 MB (3-line doc at 600 DPI; rasterisation-dominated).
- `probe_large` [rapidocr]: **ok** — 17.29 s, peak RSS 699.7 MB. First-ever RapidOCR oversized-scan measurement (the P2 probe hardcoded Tesseract).

The stale probe entries in the originally-written 24pct report were replaced by this merge; the merge is recorded in the JSON's `probes_note` field. No case result was altered.

## 6. Memory / hosting (§3.4)

- Method: `_tmp/mem_probe.py` (scratch, not committed) — one fresh process per leg, peak RSS (`ru_maxrss`, the high-water mark a container budget must fit). Scan: `eval/datasets/27pct_ocr/layout_standard-1.pdf` (1 page, 2 lines). Legs A/B/C in one process, A/B/D in another. Logs: `_tmp/mem-probe-rapid.log`, `_tmp/mem-probe-tess.log`. The worktree `.env` sets `OCR_ENGINE=text_layer`, so the probe set the engine explicitly per process.
- **Leg A (bare Python): 12.6 MB** in both processes.
- **Leg B (FastAPI app imported, no OCR loaded): 62.9 MB** in both processes (~2.9–3.1 s import). This is the API worker baseline.
- **Leg C (RapidOCR, 5 sequential extractions in one process):** first extraction 679.6 MB (18.3 s, model load included), then 760.3 → 771.4 → 778.2 → **783.4 MB** after the 5th. Peak grows ~+104 MB across extractions 2–5, with increments shrinking (+80.7, +11.1, +6.8, +5.2 MB) — consistent with ONNX allocator arenas growing toward a plateau, but 5 rounds cannot prove a plateau. `ru_maxrss` is a high-water mark: this probe cannot distinguish a leak from allocator retention. What it proves is the high-water mark a long-lived worker reaches — which is what a container must fit.
- **Leg D (Tesseract, 5 sequential runs in one process):** first run self 138.1 MB / child 138.1 MB (13.5 s), then self 149.4 → 171.4 → 182.5 → **193.0 MB** (child peak the same 193.0 MB). The self-RSS growth is in-process rasterisation buffers (pdf2image/PIL) retained by Python's allocator; the child peak is the largest single `tesseract`/`pdftoppm` child so far. Same caveat: high-water mark, not a proven leak.
- **Cross-check against the evals (§4.2, §5):** single-extraction peaks agree — RapidOCR max RSS ~766 MB (27pct multipage) / ~682 MB (24pct single-page); Tesseract ~150 MB / ~139 MB. The oversized-scan probe (§5.4) adds the ceiling: 600-DPI rasterisation peaks at 452.1 MB (Tesseract) / 699.7 MB (RapidOCR) on a 3-line doc; the 27pct multipage probe under Tesseract peaked at 589.5 MB.
- **Realistic production-container budget (single worker, no concurrency):**
  - App baseline ~63 MB + framework/runtime overhead.
  - RapidOCR engine: **~780 MB peak and still growing after 5 extractions** in one worker; a 600-DPI page pushes it toward ~700 MB on its own. Budget **≥ 1 GB** for one RapidOCR worker, and treat it as a floor, not a ceiling — repeated extraction in a long-lived process grows the high-water mark, and two concurrent extractions would roughly double the engine share.
  - Tesseract engine: **~200 MB peak** after repeated use; a 600-DPI page peaks ~450–590 MB (rasterisation-dominated, mostly the page image, not the engine). Budget **~600 MB** for one Tesseract worker on oversized scans, ~250 MB for normal pages.
  - **Render free tier (~512 MB) fits neither engine honestly.** Tesseract's isolated process is ~139–150 MB, but the complete container is app (63 MB) + rasterisation buffers + the `tesseract` child + the 600-DPI worst case (452–590 MB) — the oversized-scan peak alone exceeds the tier. RapidOCR (~780 MB peak, growing) exceeds it by a wide margin. **Do NOT conclude Tesseract fits Render free merely because its isolated process is < 512 MB.**
  - Concurrency multiplies the engine share: the service extracts in a thread pool (`_extract_file`, 120 s timeout) — N concurrent uploads need N × engine peak. No concurrency measurement was run (out of scope for this workstream); any hosting decision must measure it.
  - Timeout cleanup: on timeout the service thread is abandoned, not killed (thread-pool timeout cannot interrupt the OCR call) — the engine process keeps running and its memory is held until it finishes. No timeout-cleanup measurement was run; the 120 s service timeout bounds latency, not memory.
- **Hosting recommendation: §8.**

## 7. Local tests

- **OCR test files (re-run 2026-11-22, quiet VM): `tests/unit/test_extraction_ocr.py` + `tests/unit/test_extraction_timeout.py` + `tests/unit/test_eval_runner.py` — 27 passed, 1 skipped in 29.55 s** (under `flock ~/workspace/21pct-test-lock`, `TMPDIR` under the worktree). This is the full re-run of the OCR unit file that §3 noted as pending: it is green now, including the new F-1 test. The earlier 15-passed/1-failed run of the same file (2026-11-22, under concurrent eval load) failed only on `test_real_tesseract_on_rendered_scan` — a load flake that passed in isolation on re-run; it passes in this clean run too.
- **F-1 TDD proof (§7.1):** new test `test_ocr_confidence_scaling_caps_line_item_fields` failed red before the fix (`assert 0.99 == 0.594 ± 0.01`) and passes after the one-line fix (`line.line_no` instead of the enumerate index in `apps/api/src/ap_invoice/extraction/ocr.py`).
- **Lint:** `ruff check src tests` — all checks passed; `mypy src` — no issues in 42 source files. (Eval scripts carry 14 pre-existing ruff errors, same count at HEAD baseline; `make lint` covers src + tests only. `eval/generator_24pct.py` has 1 remaining ruff error, I001 import sorting — the same pattern as all sibling eval files.)
- **Full API suite: 348 passed, 2 skipped, 0 failed in 740.38 s** (12:20; log `_tmp/run-full-api-suite.log`; 287 warnings, none failing — spot-check shows test-secret JWT key-length warnings, e.g. `InsecureKeyLengthWarning`). The F-1 fix introduces no regression anywhere in the suite.

## 8. Hosting recommendation + remaining customer-data validation

### 8.1 Hosting recommendation

- **Do not deploy OCR on the Render free tier (~512 MB).** Neither engine fits honestly (§6): RapidOCR peaks ~780 MB and grows with repeated use in a long-lived worker; Tesseract's isolated process is ~139–150 MB but the complete container (app ~63 MB + rasterisation + child process + the 600-DPI worst case at 452–590 MB) exceeds the tier on oversized scans. A realistic single-worker budget is **≥ 1 GB for RapidOCR, ~600 MB for Tesseract** (oversized-scan worst case), and concurrency multiplies the engine share.
- **Engine choice (if OCR is deployed at all):** Tesseract is the lighter, cheaper engine and catches more overbilling on scans (RW overbilling recall 0.75 vs RapidOCR 0.5833; `PRICE_ABOVE_PO` recall 0.4167 vs 0.25), but reads vendor names worse (F1 0.9783 vs 1.0) and reads nothing on rotated pages. RapidOCR reads vendor names perfectly on the RW set but loses lines (line accuracy 0.9271 vs 1.0) and misses more price faults. Neither meets the production gates on scans. If forced to pick one today for a pilot: **Tesseract**, on cost and overbilling recall — but only behind the pilot's text-layer default, with OCR opt-in per document, and only after the validation in §8.2.
- **Keep the pilot on the text layer.** The pilot default (`OCR_ENGINE=text_layer`) is the correct posture: V1 reproduces at 200/200 with all gates passing (§4.1), while OCR on scans misses 25–42% of overbilling (RW overbilling recall 0.75 / 0.5833) and flags 32–36% of clean cases for review. OCR adds availability (scanned invoices can be processed at all) at the cost of accuracy; that tradeoff is a founder decision, not an engineering default.
- **Do NOT activate hosted OCR.** No hosted OCR service was activated, evaluated, or costed in this workstream (founder boundary). Any hosted option needs a separate $0-checked evaluation.

### 8.2 Remaining customer-data validation (before any OCR production use)

- **No real customer document was used anywhere in this workstream.** Every number in §4–§6 is synthetic. Synthetic success is NOT real-customer accuracy.
- **Real-doc eval harness exists and was not run:** `eval/run_real_docs.py` (docs-only design; no real invoice has been supplied). Before OCR touches a real invoice, the founder must supply real documents under an agreed retention/consent basis, and the harness must measure: overbilling recall ≥ 0.95 on real docs (the production-readiness gate), false auto-approval rate 0, and per-reason precision/recall — the same metrics as §4.4, on real paper (real fonts, real scans, real handwriting/annotations, real multi-page invoices).
- **Known synthetic-only blind spots:** real-world scan quality (phone photos, folds, stamps, handwritten notes), real vendor name variation (the harness cannot measure vendor-extraction risk — §5.3, Appendix A7), real discount/credit-note prevalence (A5/A6 are product decisions), and rotated real pages (A2 — unusable on both engines).
- **Gates that must pass before OCR leaves the pilot:** (1) real-doc overbilling recall ≥ 0.95; (2) FAA 0 on real docs; (3) a hosting budget measured with concurrency (not just the single-worker numbers in §6); (4) the discount and credit-note product decisions (A5/A6) recorded by the founder; (5) a decision on rotated documents (A2 — reject, or add orientation detection).
- **What this workstream does NOT claim:** that OCR is production-ready. It is not. What it establishes is the exact size of the gap (§4.4, §5, §6) and that the fail-safe direction holds everywhere measured (FAA 0 across all 34 + 44 + 200 + 98 + 98 evaluated cases).

## Appendix A. Failure taxonomy

Every failure class observed across the P2 reproduction (§4.2), the fresh V1/RW runs (§4.1, §4.4), and the new 24pct set (§5). "Direction" is what the failure does to money: safe = sends the invoice to a human; unsafe = would let a wrong invoice through (none observed).

| # | Failure | Where observed | Cause | Direction | Notes |
|---|---|---|---|---|---|
| A1 | PO misread `PO-` → `P0-` | P2 RapidOCR variant-2; RW both engines (fresh Tesseract: `PO_NOT_FOUND` fp 10); 24pct `no_tax`/`rotate90` RapidOCR | OCR confuses `O`/`0`; no repair step exists (§2.10) and none should be added (fuzzy PO = wrong-PO money risk) | Safe — raises `PO_NOT_FOUND` instead of the true reason | Masks the real reason: `PRICE_ABOVE_PO` recall drops to 0.4167 (Tesseract RW) / 0.25 (2026-11-15 RW). Reason precision suffers, not approval safety. |
| A2 | Rotated pages unreadable | P2 `skew` (line recall 0.000 both engines); RW 6 extraction failures (Tesseract); 24pct `rotate90` (Tesseract 0/10 fields, RapidOCR 0/6 lines) | No deskew/rotation handling anywhere (§2.5) | Safe — extraction failure / `LOW_CONFIDENCE_FIELD` + `PO_NOT_FOUND` | Rotated documents are unusable on both engines; a narrow fix (orientation detection) is a product decision, not attempted here. |
| A3 | Poor-scan / low-contrast line loss | P2 `poor_scan` 0.000 both engines; 24pct `low_contrast` RapidOCR lines 0/4 (fields 10/10) | Line-row segmentation fails before character recognition does | Safe — `LOW_CONFIDENCE_FIELD` (lines absent → empty-line guard / low confidence) | RapidOCR's weak point is segmentation, not recognition; Tesseract read the same low-contrast pages perfectly (4/4 lines). |
| A4 | Repeated-SKU artifact: clean multi-line invoices flagged `QTY_EXCEEDS_GRN` | P2 clean `multipage-1` / `many_lines-1` false exceptions, both engines, even with PERFECT text-layer extraction | Generator cycles 3 SKUs × 4; matcher's by-SKU-first PO lookup compares lines 4–12 against the first PO line's receipts (§2.12) | Safe — false exception | Proven not an OCR error: reproduces with perfect text. A generator/matcher artifact; fixing it is out of scope for the OCR workstream. |
| A5 | Discount invoices flagged `TAX_MISMATCH` + `TOTAL_MISMATCH` | 24pct `discount` both variants, both engines (perfect reads) | No discount concept in matcher or parser (§2.12) | Safe — false exception | Every discounted invoice goes to a human. A product decision (add discount support) — not an OCR defect. |
| A6 | Credit note auto-clears | 24pct `credit_note-1` both engines | Matcher uses absolute values with signed totals (documented design, §2.12) | **Product question** — clears by design, but as a payable | Whether a credit note should auto-clear as payable is a founder decision. Not an OCR failure. |
| A7 | Vendor-name extraction invisible to the eval | 24pct `missing_vendor-1` clears both engines (fields 4/5) | Harness feeds the matcher the label vendor id (§2.12) | Safe in production (`VENDOR_UNKNOWN`), **unsafe to claim from eval** | The eval cannot measure vendor-extraction risk. Any vendor-recall claim from this harness overstates safety. |
| A8 | Missing field keeps full parse confidence | §2.8 minor gap (e.g. vendor "AlphaSteelLtd" keeps 0.99) | Confidence is computed from found tokens only | Safe in production (exact-match vendor lookup still fails) | Stored confidence is misleading; needs a product decision, not a narrow fix. |
| A9 | Truncated table cannot clear | 24pct `truncated_lines` both engines | Matcher recomputes subtotal from extracted lines; disagrees with printed subtotal | Safe — `TAX_MISMATCH` + `TOTAL_MISMATCH` | Partial extraction is structurally unable to clear. Correct. |
| A10 | Unrecognized / blank documents | 24pct `unrecognized`/`blank` both engines; probes `probe_text_layer`/`probe_corrupt` | No invoice fields / no readable text | Safe — `LOW_CONFIDENCE_FIELD` + `PO_NOT_FOUND` (worker path) or `ExtractionError` (service path) | Never clear, never guessed. |
| A11 | Tesseract 300 s timeout under VM load | P2 `layout_standard-2` (reproduced exactly in §4.2) | Runner subprocess timeout 300 s; engine timeout also 300 s; VM load ~9.6 | Safe — worker killed, case recorded as error/timeout | Production service timeout is 120 s and fires first; eval-only observability wart (§2.6). |
| A12 | Line-item confidence capping was a no-op (F-1) | §2.8 — fixed in this workstream | 0-based enumerate indices vs 1-based `line_no` keys | Nil in current matcher (line confidence not consulted for auto-clear) | Fix makes the documented property true and stored confidences honest. TDD red/green proof in §7.1. |

## Appendix B. Engine versions and environment

- Python: 3.12.3 (venv `apps/api/.venv`, symlinked from the main checkout)
- `rapidocr-onnxruntime` 1.4.4, `onnxruntime` 1.32.0; Tesseract 5.3.4 (leptonica 1.82.0); `paddleocr` not installed (engine value retained in code for other environments; PaddleOCR runtime broken on this VM — onednn PIR `NotImplementedError`)
- VM: 4 CPUs (1.5 shared); load during the P2 repro run ~9.6 (latencies are load-sensitive — the 300 s Tesseract timeout reproduced under that load); TMPDIR under the worktree (`_tmp`), never `/tmp`
- Repo: worktree `~/workspace/ap-invoice-exception-agent-worktrees/24pct-ocr`, branch `work/24pct-ocr` @ `8dcb9a9` (full `8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`); main @ `23d622d`
- Fixture hashes: `eval/reports/24pct/fixtures-27pct.sha256` (27pct labels `f7a0e1a7…`), `eval/reports/24pct/fixtures-24pct.sha256` (24pct labels `00d25d1e…`), frozen V1 labels `9b3b7bd2…`, frozen RW labels `aad753e2…`

---

## Addendum — Final 21% program, Phases 15–16 (2026-11-23): provenance reconciliation

This report was written on `work/24pct-ocr` @ `8dcb9a9` (+ the F-1
fix, commit `b365b73`). Its claims are correct **for that branch**.
Two of them do NOT transfer to the release candidates, and the
reconciliation below is the record of record — read this addendum
with §2.10, §4.3, and Appendix A1.

### A1. The "PO F1 0.8469" and "PRICE_ABOVE_PO recall 0.5" figures DO exist — on Candidate A

§4.3 states "`PO F1 0.8469` appears in no report, doc, or eval
output in this repo". That search covered `8dcb9a9` only and was
wrong as a repo-wide claim. The coordinator located the record on
Candidate A `work/24pct-c11e-po-normalization` @ `d17a9c7`,
`docs/ocr/OCR_EVAL_24PCT.md`: line 28 records the **pre-guard
baseline** — "po_number F1 **0.8469** (83 tp, 15 fp/fn);
PO_NOT_FOUND precision 0.25; **PRICE_ABOVE_PO recall 0.5**" — and
line 99 shows the pre→post-guard table: PRICE_ABOVE_PO recall
0.5 (6/6) → **1.0 (12/0)**. The brief's numbers are the C11E
**pre-guard baseline**, and "→1.0" is the C11E **post-guard**
result on the RW set (the C-11(e) `_repair_ocr_po_number` guard),
not a text-layer result and not an OCR-engine improvement.

### A2. The three number sets, with provenance — do not blend them

| Set | Branch / run | PRICE_ABOVE_PO recall | PO_NOT_FOUND precision | Overbilling recall |
|---|---|---|---|---|
| C11E pre-guard baseline (ENG-RESUME 2026-11-22) | `d17a9c7`, `docs/ocr/OCR_EVAL_24PCT.md:28` | 0.5 | 0.25 | (po_number F1 0.8469) |
| C11E post-guard (C-11(e) repair active) | `d17a9c7`, same doc line 99 | 1.0 (12/0) | 1.0 | 1.0 (RW RapidOCR) |
| Phase 3 fresh runs, guard-less OCR branch | `8dcb9a9`/`b365b73`, this report §4.4 | 0.4167 Tesseract / 0.25 RapidOCR | 0.3333 Tesseract / 0.25 RapidOCR | 0.75 Tesseract / 0.5833 RapidOCR |
| Phase 3 V1 text-layer set | `8dcb9a9`/`b365b73`, §4.1 | 1.0 | 1.0 | 1.0 (200/200, no OCR in the set) |

Residual variance, noted not resolved: Phase 3's fresh RapidOCR RW
run measured PRICE_ABOVE_PO recall 0.25 vs the C11E pre-guard 0.5
— different runs/datasets. The INT worker re-ran the 24pct
Tesseract leg on the new combined tree `df333b8` (fields 140/176
on the 8-field Candidate A harness, lines 37/51, 0 errors, 0 false
approvals, all 22 case outcomes identical) — the denominator
differs from this report's 88/110 because Candidate A's harness
also scores subtotal/currency/po_number; do not compare the two
fractions directly.

### A3. `_repair_ocr_po_number` DOES exist — on Candidate A and the final tree

§2.10 ("`_repair_ocr_po_number` does not exist") and Appendix A1
("no repair step exists") are true on `8dcb9a9` only. Candidate A
`d17a9c7` DOES contain it (`apps/api/src/ap_invoice/extraction/_parse.py:70`,
applied at `:352`, OCR-path only, `^P0-(\d{4}-\d{4})$` → `PO-\1`,
FALLBACK confidence 0.85), and so does the final integrated tree
`ae0e757`. Phase 6 ran the six-check verdict against this
implementation: **PASS, no correction** (`docs/project/21PCT_P6_SECURITY.md`
§6). Two follow-ups are founder decisions: F-1 (vendor-consistency
leg, FR-32 in the register — note: the register numbers F-1 as
FR-32 and F-2 as FR-33) and F-2 (consume the repaired-PO signal,
FR-33). The repair's 0.85 fallback is informational only:
`po_number` is not in `_check_confidence`'s required set and
`confidence_min` is write-only, so nothing distinguishes a
repaired-PO clear from a verbatim-PO clear today.

### A4. Memory: both numbers, with their conditions

§6's budgets (RapidOCR ≥ 1 GB, peak 783 MB; Tesseract ~600 MB
single-worker) stand, with the conditions now explicit: Tesseract
**plausibly fits 512 MB for normal pages** (~350 MB combined;
isolated peak 135–163 MB) but **exceeds it on oversized 600-DPI
scans** (452.1 MB single page / 589.5 MB multipage,
rasterisation-dominated). The "686 MB Tesseract" figure is the
whole harness-process peak for a 98-case run, not the engine.
Concurrency + timeout-cleanup were NOT measured (open). The pilot
stays on the text layer; hosted OCR stays off (FR-26).

### A5. What the final tree carries from this workstream

The F-1 one-line fix (`ocr.py`, line-item confidence capping via
`line.line_no`) is in the final integrated tree `ae0e757` via the
OCR integration (INT, `df333b8`) and the P6/P7/P10 merges; the
Phase 14 battery on `ae0e757` includes the OCR unit file (27
passed / 1 skipped in the 479-test API suite). 0 false
auto-approvals in all 508 evaluated case-runs stands. Scan
accuracy remains far below the production gates (overbilling
recall 0.75 / 0.5833 vs the 0.95 gate) — the release does not
claim otherwise, and hosted OCR is not enabled by this release.
