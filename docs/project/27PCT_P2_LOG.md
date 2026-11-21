# 27% Program — Workstream P2 log (MVP completeness)

Branch: `work/27pct-p2-mvp` (from `origin/main` 23d622d). Worktree:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-p2`.
All work local/synthetic; no merge, no deploy, no hosted changes,
no spend. Financial-action hold stays active.

## OCR evaluation extension — DONE (both legs complete)

- Generator: `eval/generator_27pct.py` (seed 27) — 34 scanned
  synthetic cases, 17 categories × 2 (clean + faulty): layouts
  (standard/compact/two-column/minimal), fonts (serif/mono),
  poor_scan (100 DPI + blur + low contrast), skew (2°/5°), noise,
  mixed_tax, multipage (12 lines over 2 pages), missing_values,
  duplicate_totals, currency_usd, currency_aed, many_lines (12),
  ambiguous_totals. Ground truth in `labels.json`, same shape as
  the frozen set, so the frozen-set scoring helpers apply.
- Runner: `eval/run_27pct.py` + `eval/_ocr_worker_27pct.py`
  (one subprocess per case × engine: honest per-case latency and
  peak RSS; no database touched, no test slot needed for the eval).
  Aggregates PER CATEGORY — no blended accuracy number.
- Failure probes: text-layer refusal on a scan, corrupt PDF,
  PaddleOCR engine, oversized 600-DPI scan.
- Status: COMPLETE 2026-11-21 ~20:27 PKT (background run
  `_tmp/run-ocr-27pct.sh`; logs `_tmp/ocr-tess.log`,
  `_tmp/ocr-rapid.log`; marker `_tmp/ocr-27pct.done`). The run
  finished after the implementation agent ended; verified by the
  P2 verification agent against the JSON reports
  (`eval/reports/27pct/27pct-ocr-2026-11-21-{tess,rapid}.json` —
  gitignored, local only) and the logs. Summary committed as
  `docs/ocr/OCR_EVAL_27PCT.md`.
- **Tesseract, 34/34 cases:** fields 149/165 (0.903), lines
  89/106 (0.840); 1 error — `layout_standard-2` TIMEOUT after
  300 s under VM load 9.5–11.5 (contention artifact, recorded as
  an error, NOT an engine verdict). Mean 31.3 s (timeout
  included), max RSS ~150 MB. Weak cells: `poor_scan` 0.000/0.000,
  `skew` field 0.600 / line 0.000, `multipage` line 0.667,
  `layout_two_column` field 0.800; all else field 1.000.
- **RapidOCR, 17/17 variant-1 cases:** fields 80/85 (0.941),
  lines 44/54 (0.815); no errors. Mean 18.7 s, max RSS ~766 MB.
  Weak cells: `layout_minimal` line 0.000, `missing_values` line
  0.000, `skew` line 0.000, `poor_scan` 0.000/0.000; all else
  field 1.000. Caveat: the RapidOCR report file's header says
  "n=2 per cell" (template text) — it ran n=1 per cell.
- **Hard gate — false auto-approvals: 0 for both engines.**
  All four failure probes fail-safe on both engines
  (text_layer, corrupt, paddleocr; large probe ok).
- Two generator bugs found and fixed during the run: (1) scan PDFs
  were built with pixel dims as point dims, inflating pages ~2.8x
  (4595×6498 px renders); (2) `_extend_lines` dropped the
  price/total faults it was built with.
- Open: RapidOCR variant-2 (faulty) cases were never run — no
  cross-engine faulty comparison exists; needs ~6 min of quiet VM.

## Frontend quality audit — DONE (fixes verified by unit tests)

Audit covered login/logout, dashboard, invoice list/detail, upload,
exception list/detail, approval/rejection dialogs, escalation, audit
history, ERP posting status, error/loading/empty states,
filters/search, export, validation, permission indicators,
responsiveness, keyboard nav, accessibility, performance — by
reading every page/component plus the existing test suite.
Demonstrable bugs found and fixed (red-green, TDD):

1. `formatMoney` routed Decimal strings through `Number()`, losing
   exact cents past float precision (e.g. `123456789012345678.90`
   rendered as `...680.00`). Fixed with exact digit-by-digit
   formatting (half-up at 2dp) in `apps/web/lib/api.ts`.
2. Invoices list showed "Unknown vendor" while the vendors lookup
   was still loading — a loading state misread as a data fact.
   Now shows "Loading…" until the lookup resolves.
3. Exception detail passed the still-loading invoice currency to
   the evidence panel, so evidence money rendered with no currency
   code although the exception already carries `invoice_currency`.
   Now passes the exception currency (B1 pattern).
4. Invoices list said "Showing N invoices." with no hint more pages
   exist when `next_cursor` is set. Now states more match.
5. Dashboard "Flagged overcharge" labelled a mixed-currency sum as
   PKR (the API sums PRICE_ABOVE_CONTRACT variances across all
   currencies with no currency filter). The card now shows the
   value with no currency code and states the sum is not converted.

No other demonstrable bugs found; audit observations recorded in the
final report (e.g. `formatVariance` QTY wording, EvidencePanel
duplicate-candidate currency — noted, not changed: no failing
reproduction, changing them would be speculative).

### Verification (full run vs rerun — distinguished)
- FULL vitest run: 22 files, **135/135 pass** (2026-11-21 ~20:06 PKT,
  before the tsc typing fix to the new test file).
- FULL vitest RE-RUN by the verification agent on the final tree:
  22 files, **135/135 pass** (2026-11-21 ~21:55 PKT, log
  `_tmp/vitest-full.log`).
- RERUN of `__tests__/p2-frontend-fixes.test.tsx` after the fix:
  **6/6 pass** (red phase: 5 of 6 failed first — 4 for the bugs,
  1 for a test that initially asserted the wrong element; corrected
  to target the evidence panel, then failed correctly).
- `tsc --noEmit`: clean (re-verified 2026-11-21 ~21:56 PKT, log
  `_tmp/tsc.log`). `eslint` on all changed web files + new
  test/spec: clean (log `_tmp/eslint.log`).
- E2E new spec `apps/web/e2e/p2-frontend-fixes.spec.ts` (2 tests,
  seeded data only, no fixture upload) — VERIFIED 2026-11-21
  ~21:52 PKT: **2/2 pass** (log `_tmp/e2e-p2-rerun2.log`),
  after two fixes by the verification agent (see below).
  First run 1/2: the USD test's raw `getByText('INV-2026-207')`
  click hit the row's /invoices/… link and was swallowed by a
  React Query re-render (the documented AGENTS.md gotcha) — fixed
  by navigating with the shared `openExceptionFromInvoice`
  retry helper. Second run exposed a wrong expectation: the test
  asserted `USD 342,694.42` inside the Evidence section, but the
  CURRENCY_MISMATCH evidence for INV-2026-207 holds no money keys
  (only po_number / po_currency / invoice_currency), so that
  string can never appear there — the 342,694.42 figure is the
  seeded invoice total, rendered on the page's "Invoice total"
  line from the same exception-carried currency. The assertion
  was moved there (evidence still asserts `USD` + `Invoice
  Currency`); the unit test already covers the evidence-panel
  money path deterministically (`invoice_tax: "100.00"` →
  "USD 100.00" with the invoice fetch never resolving). Both
  failures were test bugs, not app bugs: the diff was verified
  against the seeded DB (invoice total 342694.42 USD, evidence
  as above) before correcting the test.
- DEMO PRE-FLIGHT: `docs/demo/demo-walkthrough.sh` run 2026-11-21
  ~21:54 PKT against the E2E dev servers: **PRE-FLIGHT OK**
  (exit 0, log `_tmp/demo-preflight.log` — API up, web up, demo
  clerk login ok, metrics 22 invoices / 10 open exceptions).
  Two doc nits fixed on the evidence: "24 seeded invoices" →
  "22" in `DEMO_EXPERIENCE.md` and `demo-walkthrough.sh` (seed
  output: 22 invoices).

## Demo experience — DONE (docs + checker script)

- `docs/demo/DEMO_EXPERIENCE.md`: 10-minute founder walkthrough
  (dashboard → upload → invoice detail → exceptions why/what-next
  → decide as approver → audit → mock ERP post → the USD
  INV-2026-207 fail-closed case), with demo accounts, what the demo
  deliberately does NOT show, and reset instructions.
- `docs/demo/demo-walkthrough.sh`: pre-flight checker (API/web/demo
  login/metrics), local only, never seeds/truncates/posts.
  `bash -n` syntax check passed. Live run VERIFIED 2026-11-21
  ~21:54 PKT: PRE-FLIGHT OK, exit 0 (log `_tmp/demo-preflight.log`).

## Financial policy options — DONE

- `docs/project/FINANCIAL_POLICY_OPTIONS.md`: 20 topics reviewed
  against `matching.py` / `decide_exception` / `erp_posting.py`,
  classified (1) supported / (2) required for MVP / (3)
  customer-dependent / (4) deferred, with options, consequences,
  tests needed, and PROPOSAL defaults. 8 founder decisions
  consolidated at the end (credit notes, multi-tax, approval levels,
  disputed/voided, reopenings, ERP retry, pilot limits, approvable
  currencies). No accounting policy invented; non-PKR approvals stay
  fail-closed.

## Files changed (so far)
- `eval/generator_27pct.py`, `eval/run_27pct.py`,
  `eval/_ocr_worker_27pct.py` (new)
- `apps/web/lib/api.ts`, `apps/web/app/(app)/page.tsx`,
  `apps/web/app/(app)/invoices/page.tsx`,
  `apps/web/app/(app)/exceptions/[id]/page.tsx` (fixes)
- `apps/web/__tests__/p2-frontend-fixes.test.tsx` (new, 6 tests)
- `apps/web/e2e/p2-frontend-fixes.spec.ts` (new, 2 tests)
- `docs/demo/DEMO_EXPERIENCE.md`, `docs/demo/demo-walkthrough.sh`
  (new), `docs/project/FINANCIAL_POLICY_OPTIONS.md` (new)
- `docs/project/27PCT_P2_LOG.md` (this file)
- `docs/ocr/OCR_EVAL_27PCT.md` (OCR summary; per-category tables
  in gitignored `eval/reports/27pct/`)

## Verification fixes (by the verification agent, 2026-11-21)
- `apps/web/e2e/p2-frontend-fixes.spec.ts`: USD test now navigates
  via `openExceptionFromInvoice` (retry helper) instead of a raw
  text click on the invoice number (wrong link + swallowed click);
  the exact-amount assertion moved from the Evidence section
  (which holds no money keys for this exception) to the page's
  "Invoice total USD 342,694.42" line. Both were test bugs;
  no app code changed in verification.
- `docs/demo/DEMO_EXPERIENCE.md`, `docs/demo/demo-walkthrough.sh`:
  "24 seeded invoices" → "22" (seed output + live metrics).

## Blockers / founder decisions needed
- 8 founder decisions in the policy paper (see above).
- OCR: RapidOCR variant-2 (faulty) cases never run; Tesseract
  `layout_standard-2` has no result (300 s timeout under VM load).
  Neither blocks the P2 verdict; both are recorded as open gaps
  in `docs/ocr/OCR_EVAL_27PCT.md`.
