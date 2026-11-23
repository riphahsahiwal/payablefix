# OCR and Resource Limits — PayableFix (FR-40 workstream ERP, Phase 11)

> **Program:** PayableFix SECURITY-FIRST FINAL COMPLETION (founder master
> directive 2026-11-23 20:28 PKT). **Workstream:** ERP (Phases 10 + 11 + 12).
> **Branch:** `work/fr40-erp`, **base:** `work/preflight-gate-g` @ `60e6e4e`
> (tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`), verified by this worker
> before any work. Main untouched @ `23d622d`.
> **Scope:** local verification only. No new large OCR evaluation sweep
> was run (the 508-run evidence stands); no paid compute was provisioned;
> no customer invoice was used; no hosted OCR was enabled. $0 spent.
> **Headline, unchanged: scanned OCR is NOT production-ready.**
> Overbilling recall is 0.75 (Tesseract) / ~0.5833 (RapidOCR) against a
> 0.95 production gate; hosted OCR stays DISABLED; text-layer extraction
> stays the hosted default. Nothing in this document changes that.
> **Method:** resource budgets were re-verified against the code on
> `60e6e4e` (what exists in code vs what is only documented). Line
> citations are to `60e6e4e` unless stated otherwise.
> **Evidence logs:** `~/workspace/fr40-final-logs/erp/` (numbered).
> Small focused re-check: the OCR unit suite was re-run after a
> VM/service restart interrupted the first attempt (log
> `04-ocr-unit-recheck.log` — see §1).

## 1. Small focused re-check (existing harness only)

Command (unit tests only — they never touch the DB, per
`apps/api/tests/conftest.py`; no test lock needed):

```text
.venv/bin/python -m pytest -q tests/unit/test_extraction_ocr.py
```

Result: **all 28 tests in the suite pass; 1 skipped (paddleocr not
installed — broken on this VM by design, see §3).** Three runs were
needed because the VM was in a degraded state:

1. First attempt, 2026-11-23 ~20:37 PKT: interrupted mid-run by the
   VM/service restart (15 passed + 1 skipped visible in the partial
   log before the kill; log `04-ocr-unit-recheck.log` was overwritten
   by run 2 — the partial count is recorded here, not in a file).
2. Clean re-run on the recovered VM, but with the `tesseract`
   system binary missing (wiped by the restart): **27 passed, 2
   skipped in 167.30s** — the extra skip was
   `test_real_tesseract_on_rendered_scan` ("tesseract binary not
   installed"). Tesseract 5.3.4 was then installed via apt (log
   `05-tesseract-install.log`; same version as the 2026-11-15
   measurements).
3. Full re-run with tesseract installed, under extreme VM load
   (load average 13.94–21.40, three sibling FR-40 batches
   contending): **1 failed, 27 passed, 1 skipped in 533.82s** — the
   failure was `test_real_tesseract_on_rendered_scan` hitting the
   300 s per-page tesseract timeout (`ExtractionError: tesseract
   timed out after 300s on p1.png`), the documented slow-cell
   behaviour under load (see §2: 218 s and 300 s timeouts seen
   under load 9.5–11.5). The whole suite ran ~2–3× slower than
   normal in this run, consistent with contention, not with a code
   defect: the failure mode is a timeout that fails into manual
   entry, exactly as designed.
4. Single-test re-check of `test_real_tesseract_on_rendered_scan`
   after the load dropped: **1 passed in 162.61s** (log
   `06-tesseract-single-recheck.log`, EXIT=0). The test itself is
   slow (162 s even uncontended — it renders a scan and runs real
   tesseract over it), which is why the 300 s timeout is reachable
   under load. This confirms the run-3 failure was environmental.

Net result for this workstream: **27 passed + the tesseract test
passing on re-check, 1 skipped (paddleocr).** The Phase 3 count
(27 passed, 1 skipped) is reproduced. Full-suite log for the
tesseract-installed run: `04-ocr-unit-recheck.log` (contains the
1-failed run; read it with the load context above — do not quote
its headline without the re-check).

## 2. Measured evidence carried forward (not re-measured here)

All figures below are Phase 3 (2026-11-22/23, worktree `24pct-ocr`
@ `b365b73`, report `docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md`)
and the C11E/27pct evals it reconciles, unless stated otherwise.
They are restated here so this document is self-contained; the
report is the source of record.

- **Safety holds everywhere measured: 0 false auto-approvals in all
  508 evaluated case-runs** (P2 34×2 engines + new 24pct set 22×2 +
  V1 200 + RW 98×2 = 68 + 44 + 200 + 196 = 508). Every failure mode
  found fails toward human review, never toward auto-clearing a
  wrong invoice — with one documented exception that is a product
  decision, not an OCR defect: a consistent credit note auto-clears
  by matcher design (report §5.3, Appendix A6).
- **Scan accuracy is far below the production gate on both
  engines.** RW set (98 cases each), fresh Phase 3 runs:
  Tesseract overbilling recall **0.75**, `PRICE_ABOVE_PO` recall
  **0.4167** (5/12), `PO_NOT_FOUND` precision 0.3333; RapidOCR
  overbilling **0.5833**, `PRICE_ABOVE_PO` recall **0.25**,
  `PO_NOT_FOUND` precision 0.25. Production gate: overbilling
  recall ≥ 0.95. Text-layer V1 (200 cases): all gates PASS
  (field F1 1.0 everywhere, lines 383/383, `PO_NOT_FOUND`
  precision 1.0, `PRICE_ABOVE_PO` recall 1.0, overbilling recall
  1.0, FAA 0.0).
- **Provenance note (P12 correction, carried):** the brief's
  "PO F1 0.8469" and "PRICE_ABOVE_PO recall 0.5" DO exist in the
  repo — `docs/ocr/OCR_EVAL_24PCT.md:28` on Candidate A (`d17a9c7`)
  records the C11E **pre-guard baseline** (po_number F1 0.8469;
  PRICE_ABOVE_PO recall 0.5), and line 99 shows the pre→post-guard
  table (PRICE_ABOVE_PO recall 0.5 → 1.0). Phase 3's claim that
  the figure "appears in NO record" was wrong — Phase 3 worked
  from `8dcb9a9` and did not search Candidate A. The "→1.0" side
  is the C11E post-guard result on the RW set, not an OCR
  improvement. Phase 3's fresh RapidOCR RW run measured
  PRICE_ABOVE_PO recall 0.25 vs the C11E pre-guard 0.5 — different
  runs/datasets; present both with provenance, never blend them.
- **Memory (peak RSS, Phase 3 §6):** bare Python 12.6 MB; app
  imported 62.9 MB; RapidOCR first extraction 679.6 MB →
  **783.4 MB after 5 sequential extractions** (growing,
  increments shrinking — leak vs allocator retention not
  distinguished); Tesseract 138.1 → **193.0 MB**; oversized
  600-DPI scan peaks **452 MB (Tesseract) / 700 MB (RapidOCR)**,
  multipage 589.5 MB (Tesseract). Realistic budgets: **≥1 GB
  RapidOCR, ~600 MB Tesseract single-worker — Render free
  (~512 MB) fits neither honestly.**
- **The Tesseract nuance (P11 resolution, preserved — neither
  "fits" nor "doesn't fit" is unconditionally true):**
  Tesseract's ISOLATED peak is 135–163 MB (P2/C11E re-runs;
  148 MB on the 2026-11-15 isolated measurement), so app +
  Tesseract ≈ 350 MB for NORMAL pages — plausibly inside 512 MB,
  but unproven without a hosted smoke test. The oversized-scan
  peaks above (452 MB single / 589.5 MB multipage, Tesseract)
  EXCEED 512 MB with the app. The 686 MB figure that circulated
  is the WHOLE HARNESS-PROCESS peak for the full 98-case RW run,
  not Tesseract's own peak — reading it as "Tesseract needs
  686 MB" is wrong (`docs/ocr/OCR_DEPLOYMENT_PLAN.md` §2, E-05
  resolution). Any hosted-OCR decision must carry BOTH numbers
  with their conditions.
- **Latency:** RapidOCR ~10–22 s/case; Tesseract ~2–3 s/case
  typical, with slow cells under load (44 s, 218 s seen; P2
  `layout_standard-2` TIMEOUT at 300 s under load 9.5–11.5).
- **Known harness/product gaps (Phase 3, not OCR defects):**
  no deskew anywhere (rotated docs unusable, fail closed —
  Tesseract 0/10 fields on rotated pages); repeated-SKU artifact
  (clean multi-line invoices flag `QTY_EXCEEDS_GRN` even with
  perfect text-layer extraction — generator/matcher artifact);
  `missing_vendor-1` clears on both engines (matcher gets the
  label vendor id, so vendor-extraction failures are invisible to
  the eval — production fails safe via `VENDOR_UNKNOWN`);
  discounts flag `TAX+TOTAL_MISMATCH` by design (no discount
  concept); concurrency and timeout-cleanup NOT measured.
- **Founder decisions still owed (from the Phase 3 report §8.2):**
  discount support, credit-note auto-clear, rotated documents
  (reject vs deskew). Hosting: keep the pilot on text layer; do
  not activate hosted OCR; concurrency-measured budget still
  needed. Real-doc validation still owed (`eval/run_real_docs.py`
  exists, unused — confirmed present on `60e6e4e`).

## 3. Code-vs-documentation gap table (`60e6e4e`)

"Implemented" means found in the code on `60e6e4e` with a file:line
citation. "Documented only" means the docs (or a code comment)
describe it but no code enforces it. "Proposed" means it appears
in this document's §4 as future work.

| # | Capability | Status on `60e6e4e` | Evidence |
|---|-----------|---------------------|----------|
| 1 | Text-layer extraction as hosted default | IMPLEMENTED (hosted config) | `render.yaml:9` (ADR-005) + `:36` `OCR_ENGINE: text_layer`; root `.env` `OCR_ENGINE=text_layer`; `apps/api/Dockerfile:3–7` installs no OCR packages. Scanned docs fail extraction with a clear error → manual-entry path (`extraction/pdf.py:137–141`) |
| 2 | Provider-independent extraction interface | IMPLEMENTED | `extraction/ocr.py:ocr_pages` dispatches on `settings.ocr_engine` (`rapidocr` / `tesseract` / `paddleocr` / `text_layer`); every engine returns the same `(pages, words)` shape the text-layer extractors produce, so parser + matching run unchanged with `method="ocr"` (module docstring) |
| 3 | Scan resolution bound (RENDER_DPI) | IMPLEMENTED, fixed value | `RENDER_DPI = 200` (`ocr.py:52`). 300 DPI was tried 2026-11-18 and REVERTED (RW eval worse: line accuracy 0.9709 → 0.9223) — recorded in the code comment. No per-input DPI cap: a large-format page still renders large at 200 DPI |
| 4 | Page-count limit | NOT IMPLEMENTED — no limit exists | Grep for `max_pages` / `page_count` / `MAX_PAGES` / page-count guards in `apps/api/src/ap_invoice/extraction/`: zero hits. `_render_page_images` renders every page (`ocr.py:76–93`) |
| 5 | Input page-dimension / resolution cap | NOT IMPLEMENTED | No cap on page pixel dimensions anywhere in the extraction path. The 10 MB upload cap (§3 #6) bounds file bytes, not rendered pixels |
| 6 | Upload file-size bound | IMPLEMENTED | `MAX_UPLOAD_BYTES = 10 * 1024 * 1024` (`services/invoices.py:45`); enforced in the route (`api/invoices.py:85–123`, `FILE_TOO_LARGE`) and the service (`services/invoices.py:607–608`) |
| 7 | Per-engine timeout (Tesseract) | IMPLEMENTED | `_TESSERACT_TIMEOUT_SECONDS = 300` per page invocation (`ocr.py:60`); `TimeoutExpired` → `ExtractionError` → manual entry (`ocr.py:236–241`). Per PAGE, not per document — a 50-page doc could run 50 × 300 s at the engine level (bounded at the request level by #8) |
| 8 | Per-document extraction timeout (request-level) | IMPLEMENTED, with a documented hole | `EXTRACTION_TIMEOUT_SECONDS = 120` (`services/invoices.py:51`); `_extract_file` runs the extractor on a single daemon worker thread and raises after 120 s (`invoices.py:233–260`). The docstring states the hole plainly: the timeout bounds the *request*, it cannot interrupt an in-process engine — the timed-out worker keeps running in the background until it finishes or the process exits. "A subprocess worker is the real fix for that; it is out of scope for this change." |
| 9 | RapidOCR / PaddleOCR call timeout | NOT IMPLEMENTED — unbounded calls | `ocr(str(img))` (`ocr.py:136`) and `ocr.predict(str(img))` (`ocr.py:449`) have no timeout argument. Only the §3 #8 request-level 120 s bound applies, with its documented hole |
| 10 | Memory isolation (engine in a separate process / bounded RSS) | NOT IMPLEMENTED | RapidOCR and PaddleOCR run in-process with lazy process-lifetime singletons (`_RAPID_OCR`, `_PADDLE_OCR`, `ocr.py:66–67`) — the same singletons behind the 679.6 → 783.4 MB growth over 5 sequential extractions (§2). Tesseract is a child process but its RSS is not bounded. No cgroup, `RLIMIT_AS`, or worker-process isolation exists in the extraction path |
| 11 | OCR concurrency bound | NOT IMPLEMENTED globally | `_extract_file` creates a NEW single-worker `ThreadPoolExecutor` per call (`invoices.py:250`) — `max_workers=1` serializes one extraction, it does not bound concurrent uploads. Two simultaneous scanned uploads run two extractions in the same process, sharing the §2 memory budget |
| 12 | Confidence-based human review hook | IMPLEMENTED, with coverage gaps (§3 #13–14) | `apply_ocr_confidence` caps field confidence by mean OCR word score (`ocr.py:482–534`); `_check_confidence` raises `LOW_CONFIDENCE_FIELD` below 0.70 (`domain/matching.py:486–506`, threshold `matching.py:135`) |
| 13 | `po_number` / `vendor_name` in the confidence gate | NOT IMPLEMENTED — gap (P6 follow-up F-2, still open) | `_check_confidence`'s required set is exactly `{invoice_number, invoice_date, currency, subtotal, tax_total, total}` (`matching.py:490–496`). `po_number` is NOT in it, so the repaired-PO FALLBACK 0.85 (§3 #15) is informational only: nothing distinguishes a repaired-PO clear from a verbatim-PO clear. `vendor_name` is likewise absent. Line fields are only flagged when the value is `None` (`matching.py:507–521`) — a present-but-sub-threshold line value is not flagged |
| 14 | `confidence_min` consumed by any decision | NOT IMPLEMENTED — write-only | `confidence_min = min(field_confidence.values())` is computed and stored (`services/invoices.py:813–832`); grep across `apps/api/src/` and `apps/web/` finds NO reader. Nothing gates on it |
| 15 | PO-repair guard (`_repair_ocr_po_number`) | IMPLEMENTED, OCR-only, bounded | `_parse.py:70` (exactly `^P0-(\d{4}-\d{4})$` → `PO-\1`), applied at `:352` only when `method == "ocr"`; repaired value reported at FALLBACK confidence 0.85 (`_parse.py:23,62`). Original preserved (`bbox_text=raw_po`; full extraction dict in `extraction_runs.raw_output`). P6 six-check verdict PASS (see §5) |
| 16 | Deskew (rotated documents other than 180°) | NOT IMPLEMENTED | Only the 180° retry exists (`extract_invoice_ocr`, `ocr.py:584–618`): a first pass with no fields / no lines is re-run rotated 180°. Any other rotation reads as garbage and fails closed. No deskew step anywhere in the extraction path |
| 17 | OCR failure monitoring (metrics / alerts) | NOT IMPLEMENTED | No OCR-specific metric, counter, or alert was found in the extraction or upload path (no logger calls in `extraction/ocr.py` or `extraction/pdf.py`; extraction errors surface only as failed uploads / manual-entry). A silent OCR degradation is visible only in per-upload failures, not in any monitor |
| 18 | Representative real-invoice eval data | NOT IMPLEMENTED — synthetic only | `eval/run_real_docs.py` exists but is unused (Phase 3 §8.2). No real customer document has ever been used; the 0.95 gate has never been measured on real docs |
| 19 | PaddleOCR as a working engine | NOT IMPLEMENTED on this VM | Runtime broken: PaddlePaddle 3.3.1 fails at inference with `NotImplementedError ... onednn ... PIR` (`ocr.py` module docstring). The `paddleocr` engine value is kept for environments where PaddlePaddle works; on this VM it raises a clear error. Unmeasured |
| 20 | Async OCR worker / queue | NOT IMPLEMENTED — documented plan only | OCR runs synchronously in the upload request (`docs/ocr/OCR_DEPLOYMENT_PLAN.md` §1). A worker is a separate design + hosting decision (§4) |

## 4. Future options (bounded; none authorized here)

Each option is a separate founder decision. None is implemented,
designed in detail, costed beyond the note given, or authorized by
this document.

| # | Option | What it would do | Cost / note |
|---|--------|------------------|-------------|
| O-1 | Bounded resolution | Cap rendered page dimensions (e.g. refuse or downscale pages above a max pixel count) before OCR, so an oversized scan cannot take the 452–700 MB path in §2 | $0 local work; needs the oversized-scan threshold measured, not guessed |
| O-2 | Page-count limit | Refuse (or split) documents above N pages at upload, with a clear manual-entry message | $0 local work; N must be set from the per-page memory/latency budget, not invented |
| O-3 | Per-engine timeouts | Give RapidOCR/PaddleOCR the same bounded-call treatment Tesseract has (§3 #7), instead of relying only on the request-level 120 s bound with its documented hole | $0 local work; needs an engine-level timeout mechanism (subprocess or ONNX session options) |
| O-4 | Memory isolation | Run OCR in a separate worker process with a bounded RSS (or a subprocess-per-document), so a runaway extraction cannot take the API worker down with it | $0 local work; the `_extract_file` docstring already names a subprocess worker as "the real fix" |
| O-5 | Concurrency bound | Bound simultaneous OCR extractions (global semaphore / queue) so concurrent scanned uploads cannot stack their memory budgets in one process | $0 local work; interacts with O-4 (a worker pool bounds this naturally) |
| O-6 | Confidence-based human review, completed | Add `po_number` (and `vendor_name`) to `_check_confidence`'s required set and flag present-but-sub-threshold line values — closing P6 follow-up F-2 and the §3 #13 gap | $0 local work; needs eval re-run (the gate behaviour changes for repaired-PO clears) |
| O-7 | Consume `confidence_min` or drop it | Either gate a decision on `confidence_min` or remove the write-only computation (§3 #14) so the stored value does not imply a check that never runs | $0 local work; a product decision either way |
| O-8 | Deskew or explicit reject | Either add deskew for rotated scans or keep the fail-closed reject and say so in the product copy — the current state (silent unreadability for non-180° rotation) is the worst of both | $0 local work for the reject wording; deskew needs an engine/library decision |
| O-9 | Accurate budgets | Publish the conditioned budgets from §2 (normal-page vs oversized-scan, per engine) as the single source of truth, replacing the unconditional "fits / doesn't fit" lines in code comments and the Dockerfile (§5) | $0 docs work |
| O-10 | Representative eval data | Run `eval/run_real_docs.py` on founder-supplied representative documents (never customer data without authorization) and measure overbilling recall against the 0.95 gate | $0 local work; needs founder-supplied documents + a decision on what "representative" means |
| O-11 | Concurrency + timeout-cleanup tests | Measure the two explicitly unmeasured items from Phase 3: concurrent-extraction memory and post-timeout worker cleanup | $0 local work; a test-design task, not a sweep |
| O-12 | Failure monitoring | Add an OCR failure counter / alert (or fold OCR failures into the existing monitoring) so a silent degradation is caught before a pilot user reports it | $0 local work; needs the monitoring owner + alert target named |
| O-13 | Hosted smoke test (Tesseract, Render free) | Install `tesseract-ocr` in the API image, set `OCR_ENGINE=tesseract` on a staging copy (never the live demo first), upload 3–5 scanned invoices, record RSS/latency/quality vs the local numbers. Pass bar: RSS stays under 512 MB with headroom, no extraction regression vs local Tesseract. If it fails, stop — the demo stays text-layer-only | $0 cash; needs a founder decision (it touches the hosted service) — `docs/ocr/OCR_DEPLOYMENT_PLAN.md` §4 step 1 |

## 5. Discrepancies found (this workstream, on `60e6e4e`)

- **D-OCR-1 — `pdf.py` docstring misstates the code default.**
  `extraction/pdf.py:6` says "with the default `text_layer` engine
  it raises ExtractionError". The code default is `rapidocr`
  (`config.py:131` — `ocr_engine: str = "rapidocr"`), and
  `.env.example:41` says `OCR_ENGINE=rapidocr`. Text-layer is the
  HOSTED setting (`render.yaml:36`) and the root `.env` setting
  (`OCR_ENGINE=text_layer`, verified by grep) — not the code
  default. A fresh checkout without a `.env` would run OCR
  (RapidOCR) by default. The docstring is wrong about the default;
  the hosted posture is still text-layer-only (nothing here changes
  it), but the docstring must not be quoted as the default.
- **D-OCR-2 — `ocr.py` docstring overstates the free-tier fit.**
  The module docstring calls Tesseract "the only one that fits the
  Render free tier (512 MB) alongside the API worker" —
  unconditional. That conflicts with (a) the deployment plan's own
  "Plausibly yes — needs a hosted smoke test first; not verified"
  (`OCR_DEPLOYMENT_PLAN.md` §2) and (b) the Phase 3 oversized-scan
  peaks (452 MB single / 589.5 MB multipage, Tesseract), which
  exceed 512 MB with the app. The docstring cites only the
  2026-11-15 normal-scan peaks (148 MB vs 652–693 MB). Correct
  statement: Tesseract plausibly fits 512 MB for NORMAL pages
  (~350 MB combined) and EXCEEDS it on oversized scans; neither
  engine is verified on the host.
- **D-OCR-3 — Deployment plan omits the oversized-scan figures.**
  `docs/ocr/OCR_DEPLOYMENT_PLAN.md` §2 (the E-05 resolution) does
  not mention the Phase 3 oversized 600-DPI peaks. A reader of the
  plan alone would conclude "Tesseract ≈ 350 MB, plausibly fits"
  without the exceedance case. The plan predates the Phase 3
  measurement; it needs the conditioned numbers (§2 of this
  document), not a rewrite of its conclusion.
- **D-OCR-4 — `ocr.py` docstring overstates the confidence gate.**
  "Below the matching threshold (0.70) that raises
  `LOW_CONFIDENCE_FIELD` and forces human review" reads as if every
  uncertain field is gated. In fact only the six required fields
  are gated, `po_number`/`vendor_name` are not (§3 #13), and
  line-field values are only flagged when missing. The gate is real
  but narrower than the docstring claims.
- **D-OCR-5 — P6 follow-up F-2 still open.** The repaired-PO
  FALLBACK 0.85 is informational only (§3 #13, #15). The P6
  six-check verdict on `_repair_ocr_po_number` still stands as
  PASS (OCR path only; never manufactures evidence; bounded +
  documented; original preserved; cannot change a decision
  improperly — a wrong-PO clear needs a genuine external
  `P0-YYYY-NNNN` reference + a same year+sequence `PO-…` in the
  tenant + all four legs agreeing, and even then no auto-approval
  exists). F-2 is a follow-up, not a defect — but it must be
  closed (O-6) before anyone claims the repaired-PO signal is
  consumed.
- **D-OCR-6 — Dockerfile comment repeats the unconditional fit
  claim.** `apps/api/Dockerfile:10–13`: "Tesseract measured 148 MB
  peak RSS … so an OCR-enabled image becomes plausible on the
  512 MB free tier". Same qualification missing as D-OCR-2
  (normal pages only; oversized scans exceed; no hosted smoke test
  has run). The Dockerfile itself is correct — no OCR packages are
  installed (`Dockerfile:3–7`) — only the comment overstates.
- **D-OCR-7 — Preflight §12-era premise error, already resolved.**
  Recorded here so it is not re-introduced: Phase 3's "PO F1
  0.8469 appears in NO record" was wrong (see §2 provenance note).
  This document uses the corrected provenance.
- **D-OCR-8 — No new execution-risk notice fired** in this
  workstream. (Recorded explicitly because the task's
  execution-risk boundary requires it: the previous authorization
  applied only to worktree `24pct-ocr`; nothing in this worktree
  triggered a notice.)

## 6. What this document does NOT claim

- It does NOT claim scanned OCR is production-ready (it is not:
  0.75 / 0.5833 vs the 0.95 gate).
- It does NOT claim any hosted recovery, hosted OCR enablement, or
  hosted smoke-test result (none exists).
- It does NOT claim the 508-run evidence was re-run (it was not;
  only the 28-test unit suite was re-checked — §1, completed
  2026-11-23: 27 passed + tesseract test passing on re-check,
  1 skipped).
- It does NOT claim the memory budgets are verified on the host
  (they are local-VM measurements; the hosted smoke test is O-13,
  unauthorised).
- It does NOT invent customer invoice benchmarks (none exist).
