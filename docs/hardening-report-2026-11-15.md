# Product-Hardening Report — AP Invoice Exception Agent

**Date:** 2026-11-15 · **Scope:** the founder-ordered hardening phase (7 priorities),
accepted 2026-11-15 06:17 PKT · **Status: complete, validation re-run GREEN.
NOT production-ready. Nothing deployed.**

## In plain English

The app already worked end to end. This phase closed the seven gaps that
stood between "works in a demo" and "safe to pilot with a real team":
you can now correct any field on an invoice (including the PO number
and line prices) and the correction is recorded and re-checked; several
invoices can no longer silently over-bill the same purchase order; the
scanned-invoice engine was measured properly and a lighter, faster
option (Tesseract) was wired in; race conditions around duplicate
uploads, double approvals and double ERP postings were tested and two
real bugs were fixed; a backup was taken and restored successfully; a
security review found one serious issue (the app's database login
bypasses row-level security) with a defined fix; and a pilot
environment is fully prepared on paper — no servers started, no real
data touched.

Two things to be clear about. First, **this phase introduced a bug
itself** (a correction-form edit broke every duplicate upload) and the
phase's own later tests caught it — that is in the report because
hiding it would be worse than the bug. Second, **scanned-invoice
readiness is still not claimed**: the new engine was measured only on
nine synthetic scans, and it still misses overbilling on poor scans.
Real documents are needed before anyone calls OCR production-ready.

## Final validation numbers (re-run 2026-11-15 morning)

| Check | Result |
|---|---|
| `make lint` (ruff, mypy, eslint) | 0 errors |
| API suite | **174 passed, 1 skipped** (was 146; +28 new tests) |
| Web tests (Vitest) | **30 passed** |
| Playwright E2E | **18/18** (cold `.next` cache) |
| `make eval` (v1, 200 cases) | all gates pass (overbilling recall 1.0, false auto-approval 0.0) |
| `make eval-rw` (98 cases) | all gates pass (field F1 1.0, line accuracy 0.9271, false auto-approval 0.0) |
| `pnpm build` | exits 0 (11/11 pages) |

## What was verified (priority by priority)

### 1. Correction interface — complete
- The invoice detail form now edits the PO number, vendor, all header
  fields, and every line (add/remove lines), with per-line labels.
- Corrections are recorded in the audit trail with old → new values
  per field (`lines[n].<field>`, line added/removed markers); unchanged
  values record nothing.
- Every correction re-runs the deterministic match; a corrected total
  that no longer adds up immediately raises TOTAL_MISMATCH.
- Posted/rejected invoices refuse corrections (409 INVOICE_TERMINAL);
  negative quantities/prices and tax rates outside 0–100% are refused
  (400).
- Tests: 6 new integration tests, all passing.

### 2. Cumulative PO/GRN matching — complete
- The GRN check is now cumulative: this invoice's quantity plus all
  prior invoiced quantity for the same PO line must not exceed the
  quantity received (2% tolerance kept). Evidence shows the prior,
  cumulative and variance amounts.
- Prior invoices count in every status except `rejected` and `failed`
  — rejecting an invoice releases its reserved quantity. Credit notes
  sum with their sign.
- Engine version 0.3.0 → **0.4.0**.
- Tests: 4 unit + 4 integration tests, all passing.

### 3. Scanned invoices — measured, Tesseract wired, readiness NOT claimed
- Same 9 frozen scans through the app's own parse path:
  - **Tesseract 5.3.4:** lines 16/16, fields 27/36, ~2.6 s/page,
    148 MB peak RSS.
  - **RapidOCR:** lines 15/16, fields 27/36, ~10.2 s/page,
    652–693 MB peak RSS.
  - Both engines missed the same 9 header fields.
- Tesseract is wired as `OCR_ENGINE=tesseract` (subprocess, TSV word
  boxes → the same line shape as RapidOCR) with unit tests; the
  Dockerfile notes the exact future change (install `tesseract-ocr`,
  set the variable) — not applied.
- Hosting comparison (docs/ocr-comparison.md): Render free tier
  (512 MB) fits Tesseract in principle but not RapidOCR; Cloud Run's
  free tier covers roughly 60k pages/month; other free hosts either
  sleep, need a card, or are too small.
- **Not claimed:** production OCR readiness. The test set is nine
  synthetic scans. Overbilling recall on scans is 0.5833 — it fails
  safe (goes to review, never auto-approved), but a price fault can
  hide behind a `PO-` → `P0-` misread. A diverse real-world test plan
  is written (5+ real layouts, degradation cases, gates ≥0.95 line
  accuracy clean / ≥0.85 degraded, scan overbilling recall ≥0.90,
  false auto-approval 0.0) and needs real documents with your approval.

### 4. Concurrency and idempotency — tested, two real bugs fixed
- 7 new integration tests, all passing (each green across 3 runs):
  concurrent duplicate upload (one 202, one 409, one row); concurrent
  different invoices (both process); concurrent same decision (one
  records, one replays); concurrent conflicting decisions (200 + 409);
  repeated approval replays; concurrent same-key ERP post (one posts,
  one replays, one posting row); concurrent different-key ERP posts
  (200 + 409, never two postings).
- **Bug 1 — introduced by this phase, caught by these tests:** the
  priority-1 correction edit orphaned `DuplicateFileError.__init__`,
  so every duplicate upload raised a server error (500) instead of
  409. Fixed and covered by both the sequential and concurrent
  duplicate tests.
- **Bug 2:** concurrent ERP posts with different idempotency keys
  could both post from a stale invoice snapshot. Fixed with
  `SELECT … FOR UPDATE` on the invoice, a re-check for a completed
  posting before raising a conflict, and an `ON CONFLICT DO NOTHING`
  insert in `post_draft` that replays instead of erroring.

### 5. Backup and restore drill — PASSED
- `scripts/backup-drill.sh`: `pg_dump -Fc` + a copy of the document
  store, restored into a fresh database, then verified.
- All 21 table counts matched (invoices 29, audit events 109);
  7 stored documents verified by SHA-256 (0 missing, 0 mismatched);
  audit chain intact for the demo tenant (109 events).
- Finding: 22 of 29 dev invoices have a file hash but no stored file
  — those are seed rows that never had a file uploaded. In production
  that count must be zero; the drill script reports it.
- Runbook: docs/backup-restore.md (production backup plan, RTO/RPO
  left as founder decisions).

### 6. Security review — done, one HIGH finding
- Fixed: the app now refuses to start in production/staging/pilot
  with the default JWT secret or any secret under 32 bytes (4 unit
  tests); login rate limiting is now per-account as well as per-IP
  (the IP alone was bypassable because X-Forwarded-For is
  client-controlled; 1 integration test); `.env.example` no longer
  lists keys no code reads (the LLM ladder is not wired to any
  provider — the explainer is template-based inside the LangGraph
  flow).
- Verified sound: no login user-enumeration (same 401 either way);
  PBKDF2-HMAC-SHA256, 210k iterations, per-user salt, constant-time
  compare; role gates, segregation of duties, approval limits;
  app-layer tenant scoping; file downloads are tenant-scoped and
  confined to the storage directory; no stack traces in error
  responses; CORS from settings, no credentials; MCP server stdio-only,
  read-only, tenant-scoped, audited.
- **Open finding A (HIGH): the app connects to Postgres as the local
  superuser, and superusers bypass row-level security.** Tenant
  isolation therefore rests on app-level scoping, which is tested
  (5/5 cross-tenant tests) but is one layer, not two. Fix is a pilot
  step: non-superuser app role + FORCE RLS on all tenant tables, then
  re-run the cross-tenant tests as that role. Prerequisite recorded:
  the MCP store does not set an RLS context yet, so FORCE RLS would
  lock it out until it does. The app-role script is ready
  (`scripts/db-create-app-role.sql`).
- Other open findings: tokens are irrevocable with an 8-hour lifetime
  (MEDIUM — shorten for pilot); the in-memory rate limiter is
  per-process (LOW); demo accounts share `demo1234` (dev only — delete
  from any hosted database); no account lockout beyond rate limiting
  (LOW).
- Full write-up: docs/security-review.md.

### 7. Controlled pilot — prepared, nothing deployed
- docs/pilot-prep.md: scope (founder's team only, synthetic seed data,
  mock ERP, LLM off, OCR text-layer for round one), 9 founder steps in
  order, a 7-step smoke test, acceptance criteria, rollback =
  teardown.
- `.env.pilot.example` and `scripts/db-create-app-role.sql` ready.
- No hosted accounts created, no services started, no deploy.

## Validation re-run notes (honest account)

- A second VM replacement hit mid-run (~06:5x PKT; same signature as
  the 01:06 one — the `postgres` OS user wiped). Recovered the same
  way; the runtime's own replay had already restored the PostgreSQL
  binaries.
- The re-run then failed the audit E2E test twice. Diagnosed from the
  Playwright trace — **not an application bug**: the first navigation
  to `/invoices/[id]` after a fresh `next dev` start cold-compiles
  that route (~8.6 s on this VM), so the 10 s `toHaveURL` timeout in
  `e2e/helpers.ts` expired even though the upload had already
  returned 202. Fixed by raising the timeout to 30 s with a comment
  explaining why; re-run on a cold `.next` cache: **18/18 green**
  (the audit test took 49.7 s, confirming the navigation genuinely
  needs more than 10 s cold). Production builds pre-compile the route,
  so this is a dev-server-only race.
- E2E fixture PDFs are regenerated on every run with a new ReportLab
  timestamp and show dirty in git; they were reverted — the generator
  is the source of truth.

## Remaining limitations

- **Production OCR readiness is not claimed** (see §3). Synthetic
  scans only; scan overbilling recall 0.5833.
- **Dockerfile not build-verified.** The Docker daemon cannot start
  on this VM (no NET_ADMIN), so the image has never been built. Do not
  treat the Render blueprint as tested until it builds somewhere with
  a working daemon.
- **RLS bypassed by the superuser connection** (finding A above).
- **OCR runs synchronously inside the upload request.** A slow scan
  holds the request open; a worker/queue is still a future step.
- **Manual accessibility pass still open** (axe automated checks pass
  with 0 critical violations; a human pass has not been done).
- **Local JWT stub + disk storage are dev-only deviations** (unchanged
  from MVP). Hosted Supabase Auth/Storage replace them in the pilot.
- **No backup schedule exists yet** — the drill proves restore works;
  nothing schedules nightly dumps in production.
- Demo accounts share one password (`demo1234`); delete them from any
  hosted database.
- The decision endpoint validates an Idempotency-Key header but does
  not persist it; deduplication is by (decided_by, decision, reason).

## Decisions requiring your approval

1. **OCR host for scanned invoices.** Recommendation: Cloud Run free
   tier with Tesseract (fits the measured 148 MB; ~60k pages/month on
   the free allowance). Alternatives in docs/ocr-comparison.md.
   Blocks any scanned-invoice pilot.
2. **RLS app-role + FORCE RLS** (security finding A). The script is
   ready; applying it is a pilot step, plus the MCP RLS-context
   prerequisite.
3. **Pilot user list and approval limits** (who the pilot approvers
   are, their limits).
4. **RTO/RPO** for production backups.
5. **Supabase Auth vs the JWT stub** for pilot round one.
6. **Deploy approval** for the pilot itself (Render blueprint +
   Vercel web). Nothing deploys without it.
7. **Real documents for the OCR test set** (diverse layouts) — needed
   before any production OCR claim; only with your approval.

## Files changed in this phase (all committed locally, no remote)

- Correction interface: `services/invoices.py`, `api/invoices.py`,
  `invoices/[id]/page.tsx`, `tests/integration/test_corrections.py`
- Cumulative matching: `domain/matching.py`, `services/repo.py`,
  `services/invoices.py`, `tests/unit/test_matching.py`,
  `tests/integration/test_cumulative_matching.py`
- OCR: `extraction/ocr.py`, `config.py`, `.env.example`,
  `apps/api/Dockerfile` (comment only), `tests/unit/test_extraction_ocr.py`,
  `eval/compare_ocr.py`, `docs/ocr-comparison.md`
- Concurrency: `tests/integration/test_concurrency.py`,
  `services/repo.py`, `services/erp_posting.py`, `integrations/erp.py`
- Backup: `scripts/backup-drill.sh`, `docs/backup-restore.md`
- Security: `config.py`, `api/auth.py`, `.env.example`,
  `tests/unit/test_config.py`, `tests/integration/test_security.py`,
  `docs/security-review.md`
- Pilot: `docs/pilot-prep.md`, `.env.pilot.example`,
  `scripts/db-create-app-role.sql`
- E2E timeout fix: `apps/web/e2e/helpers.ts`
- Docs: `docs/PROGRESS.md`, `PLAN.md`, `MEMORY.md`,
  `docs/DEPLOYMENT.md`, `docs/deployment-architecture.md`,
  `eval/reports/2026-11-15.md`, `eval/reports/rw/2026-11-15.md`

## Bottom line

All seven hardening priorities are done and re-validated green. The
product is in the best shape it has been: corrections work end to
end, overbilling across invoices is caught, races are tested, a
backup restores, and the security posture is written down with its
one serious gap named. What stands between this and a pilot is
entirely on the founder's side: the seven decisions above, starting
with the OCR host and the deploy approval.
