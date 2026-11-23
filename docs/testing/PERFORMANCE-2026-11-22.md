# Performance review — 2026-11-22

Plain-English summary first: nothing in this review proved a defect
that needs fixing. The production web bundle is small (104–194 kB
first load per route), the lint/type gates are clean, OCR and upload
memory are bounded by measured caps, and every list query is
`LIMIT`ed. The live API numbers (§3a: 2.15 s cold startup,
11–17 ms median GETs on the 22-invoice seed) were measured in
the granted test slot. The numbers below are all measured on
this VM against the local synthetic dataset (22 invoices) — they
say nothing about enterprise scale, and no claim in this report
should be read as one. One number could not be measured locally
(Docker image size — no image exists here) and is marked where
it belongs.

Environment: worktree `work/27pct-docs-metrics` @ `23d622d`,
2026-11-22. Local VM, synthetic data only (seed: 22 invoices, 20
vendors, 60 POs, 80 GRNs, 15 contracts).

## 1. Frontend bundle (measured)

Command: `pnpm build` in `apps/web` (no dev server running; the
build replaces `.next`).

- Next.js 15.5.29, compiled in 72 s, 11 static pages generated.
- First Load JS per route: `/` 189 kB, `/approvals` 188 kB,
  `/audit` 117 kB, `/exceptions` 193 kB, `/exceptions/[id]`
  194 kB, `/invoices` 123 kB, `/invoices/[id]` 128 kB, `/login`
  174 kB, `/master-data` 115 kB, `/settings` 183 kB, `/_not-found`
  104 kB. Shared by all routes: 103 kB (54.2 kB + 46.6 kB chunks
  + 1.92 kB other).
- Verdict: no bloat red flag — every route is under 200 kB first
  load. No optimization proposed. The two heaviest routes
  (`/exceptions/[id]`, `/exceptions`) carry the decision form +
  evidence panel; that is the product's core screen, not dead
  weight.

## 2. Lint, types, unit tests (measured)

- API: `ruff check src tests` — all checks passed.
  `mypy src` — no issues in 42 source files.
- Web: `pnpm lint` (eslint) — clean. `tsc --noEmit` — clean.
- Web unit tests: 129/129 pass in a plain run (126.7 s); see
  `docs/testing/COVERAGE-2026-11-22.md` for the coverage-mode
  flakiness note (1–3 timeout failures under v8 instrumentation,
  0 without it).

## 3. API response times, list/dashboard/exception queries, large exports, server startup

Measured 2026-11-22 in the granted test slot against the local
dev server (`ap_invoice_dev`, app role `ap_invoice_app`,
seeded synthetic data: 22 invoices — confirmed by
`GET /api/v1/metrics/summary`, `invoices_total: 22`). Server
started cold with `PYTHONPATH=src .venv/bin/python -m uvicorn
ap_invoice.main:app --host 127.0.0.1 --port 8000` (no `--reload`),
one login as the seeded demo approver
(`approver@demo.test`, stub auth, local demo only), then three
timed repetitions of each read-only GET. No writes, no hosted
calls. Server log:
`_bootstrap-logs/tmp/api-perf-server.log`; server stopped
afterwards, port 8000 free.

### 3a. Live measurements (test slot)

- Server startup (cold `uvicorn`, time to first `/health` ok):
  **2.15 s**. `/health` body: `{"status":"ok","service":
  "ap-invoice-api","llm_provider":"none","erp_adapter":"mock",
  "db":"up","schema_version":"v1+v2-applied"}`.
- Login (`POST /api/v1/auth/login`, demo approver): 200 in
  0.614 s (single login; the login rate limit is 5/min/IP).
- `GET /api/v1/invoices` (seeded 22 invoices): 200, 13,006
  bytes; reps 0.037 / 0.017 / 0.013 s, **median 0.017 s**.
- `GET /api/v1/metrics/summary`: 200, 365 bytes; reps 0.021 /
  0.011 / 0.010 s, **median 0.011 s**. Body confirms the seed:
  `invoices_total: 22`, `counts_by_status: {posted: 1, matched:
  11, rejected: 1, exception: 9}`, `exception_rate: 0.409`,
  `open_exceptions: 10`.
- `GET /api/v1/exceptions`: 200, 11,148 bytes; reps 0.012 /
  0.015 / 0.016 s, **median 0.015 s**.
- `GET /api/v1/invoices/export` (22 rows; cap 10,000): 200,
  2,110 bytes CSV; reps 0.018 / 0.013 / 0.017 s, **median
  0.017 s**.
- First repetition is consistently the slowest (cold caches /
  warm-up); medians above are the representative figures. All
  four endpoints answer in under 40 ms even on the coldest rep,
  on the 22-invoice seed. No slow endpoint was found at this
  scale — which is expected: 22 rows cannot distinguish an
  indexed query from a scan (see §9.4).
- Slow-request / timeout behaviour: extraction is bounded by a
  120 s request timeout (`EXTRACTION_TIMEOUT_SECONDS`,
  `services/invoices.py:51`); Tesseract by a 300 s subprocess
  timeout (`extraction/ocr.py:58`). No slow-request log
  threshold exists; see §6.

## 4. Database indexes (verified in the migrations)

9 indexes, all in `supabase/migrations/20261114120000_v1_core_schema.sql`:

| Index | Columns |
|---|---|
| `invoices_tenant_status_idx` | `invoices (tenant_id, status)` |
| `invoices_tenant_vendor_number_idx` | `invoices (tenant_id, vendor_id, invoice_number)` |
| `invoices_fuzzy_duplicate_idx` | `invoices (tenant_id, vendor_id, invoice_number, total)` |
| `invoice_lines_invoice_idx` | `invoice_lines (invoice_id)` |
| `exceptions_tenant_status_idx` | `exceptions (tenant_id, status)` |
| `po_lines_po_sku_idx` | `po_lines (po_id, sku)` |
| `contract_prices_lookup_idx` | `contract_prices (contract_id, sku, valid_from)` |
| `audit_events_tenant_idx` | `audit_events (tenant_id, id)` |
| `jobs_ready_idx` | `jobs (status, run_after)` |

Every list/detail query in `services/` carries an explicit
`LIMIT`/`OFFSET` (list endpoints cap at 100 per page; CSV export
caps at 10,000 rows). No missing-index defect was found on the
seeded dataset. At larger volumes the queries to watch first are
the dashboard aggregates in `services/readonly.py`
(`metrics_summary`: three grouped scans over `invoices` /
`exceptions` by tenant) — they have the tenant filter and the
indexes above, but no `EXPLAIN ANALYZE` was run at scale because
the dataset is 22 invoices; see §6.

## 5. OCR, upload, and export memory (measured / bounded)

- **OCR (measured 2026-11-15, `docs/ocr-comparison.md`):**
  RapidOCR 652–693 MB peak RSS, ~10.2 s/page (15/16 fields);
  Tesseract 148 MB peak, ~2.6 s/page (16/16 fields). Combined
  API + RapidOCR worker ≈ 850 MB — above Render Free's 512 MB,
  which is why hosted extraction is text-layer only (ADR-005).
  No defect proven; no optimization implemented. The unverified
  follow-up stands: ORT memory-arena tuning might trim the
  RapidOCR floor, but it must be measured on the target host,
  not assumed.
- **Upload:** the API reads the whole file into memory
  (`file.file.read()`, `api/invoices.py:83`), bounded by the
  10 MB size cap — acceptable; no streaming change proposed.
  Extraction runs synchronously in the upload request, so a
  10 MB scanned PDF can hold a request for the extraction
  duration (bounded by the 120 s timeout, after which the
  invoice is stored with `status: "failed"`).
- **CSV export:** capped at 10,000 rows, newest first, built in
  memory (`StringIO`). The cap is the bound; a tenant with more
  than 10,000 invoices silently gets the newest 10,000 — callers
  needing full history must page the list endpoint. No change.

## 6. Docker image size, server startup, timeouts

- **Docker image size: not measured locally.** No image exists
  on this VM (`buildah images` is empty) and no image was built
  here — building pulls `python:3.12-slim` + the `uv` image
  through the egress proxy and was not attempted in this
  workstream. The size must come from the `docker-smoke` CI job,
  which builds the production image on every PR touching
  `apps/api/**`. Dockerfile analysis only: `python:3.12-slim`
  base, `uv sync --frozen --no-dev` (no OCR extra — text-layer
  only), non-root `appuser` (uid 10001), `/health` HEALTHCHECK
  (30 s interval, 5 s timeout, 20 s start period). No size claim
  is made here.
- **Server startup:** measured in the test slot (§3a): cold
  `uvicorn` to first `/health` 200 in **2.15 s**.
- **Timeouts in code:** extraction 120 s (request-bounded;
  in-process engines cannot be interrupted, so the timeout bounds
  the request, not the work — see the comment at
  `services/invoices.py:197-218`); Tesseract subprocess 300 s;
  login rate limit 5/min/IP + 5/min/email; upload 10/min/user;
  HEALTHCHECK timeout 4 s. No request-level timeout is configured
  on the uvicorn server itself, and there is no slow-request log
  threshold — a hung non-extraction request would sit until the
  client gives up. That is a known gap, not a measured defect:
  no such hang was observed.

## 7. Frontend rendering performance

Not measured with Lighthouse in this workstream (needs the live
dev servers + a browser run; the E2E suite owns the browser
matrix). What the code shows:

- The invoice-detail page refetches every 2 s while the invoice
  status is `uploaded` or `extracting`, then stops — bounded
  polling, not a runaway loop.
- Lists are TanStack Query cached; there is no virtualization —
  fine at 22 invoices, worth revisiting if a tenant has
  thousands (the list endpoint pages at 100, the UI paginates
  with cursors).
- No `dangerouslySetInnerHTML` / `innerHTML` / `eval` in the web
  app (verified by grep), so there is no obvious render-path
  hazard from raw HTML injection.

## 8. Scaling constraints (what would need to change for larger customers)

These are design limits, not defects at current scale:

1. **Synchronous extraction in the upload request.** One slow
   scan blocks one worker process for up to 120 s. At volume
   this needs the deferred async worker (ADR-005) or a
   per-request concurrency limit — today there is neither, and
   the `jobs` table exists but no code uses it (ADR-006 dropped).
2. **In-memory rate limiter** (`api/deps.py`: single-process
   sliding window, resets on restart, no shared state). Fine for
   one Render instance; breaks under multiple instances.
3. **In-memory CSV export** (10,000-row cap). Full-history
   export for a large tenant needs streaming or a background
   job.
4. **No read replica / no caching layer.** Dashboard aggregates
   run against the primary on every load. Fine at 22 invoices;
   at thousands of invoices per tenant, add a summary cache or
   materialized counts before adding hardware.
5. **Render Free sleeps after ~15 min idle** (first request after
   a pause can take minutes) and Supabase Free pauses after a
   week of inactivity; the monitoring probe mitigates, it does
   not remove the constraint.
6. **No paid monitoring.** Observability is structured JSON logs
   + the 6-hourly GitHub probe. Any larger customer needs real
   alerting (a founder decision — see REMAINING_GATES C-7).

## 9. Recommendations

1. **No optimization to implement from this review.** No
   measurement proved a defect, and every bound above is either
   a cap, a timeout, or a documented constraint.
2. **Measure the Docker image size in CI** (add a size line to
   the `docker-smoke` job output, or record it in the release
   package) — the only number this report could not produce.
3. **Add a slow-request log line** (e.g. log requests over 5 s
   at warning level) — cheap, no behaviour change, and it would
   make the next perf review evidence-based instead of
   code-reading-based.
4. **Re-run §3a on a larger synthetic dataset** (1,000+ invoices)
   before any real-customer load claim; 22 invoices cannot
   distinguish an indexed query from a scan.
