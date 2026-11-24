# P1 Backend Reliability Review — PayableFix (2026-11-22)

Workstream P1, branch `work/27pct-p1-reliability`, base `main` @ `23d622d`
(RC-3). Every endpoint/workflow below was re-read against the code as
it stands on this branch. "Fixed" means changed + tested here.
"Reported" means written up with evidence and a proposed fix, but not
changed (wrong owner file, or needs a founder/design decision).
"Checked" means examined and found already safe, with the evidence.

## Summary

| # | Finding | Severity | Outcome |
|---|---|---|---|
| F1 | Correcting an approved invoice silently un-approved it | High | **Fixed** (409 `INVOICE_TERMINAL` + row lock) |
| F2 | ERP adapter failure was invisible (500, no record, no audit) | High | **Fixed** (failed-row + audit + same-key retry) |
| R1 | Concurrent approve + reject can end `approved` despite a rejection | Medium | Reported (P0 file, probe evidence) |
| R2 | Upload reads whole file into memory before the 10 MB check | Medium | Reported (router file, proposed patch) |
| R3 | 5-connection pool starves under 5 concurrent uploads | Medium | Reported (needs restructure, probe evidence) |
| R4 | 422s bypass the standard error envelope | Low | Reported (`main.py`, probe evidence) |
| R5 | `render.yaml` validated by no gate | Low | Reported (needs Render access) |

## Endpoint / workflow table

### POST /invoices (upload → extract → match → exceptions)

- Validation: extension allowlist, 10 MB cap, magic-byte check,
  duplicate SHA-256 (pre-check + `ON CONFLICT DO NOTHING` + re-read,
  race-tested). **Checked.**
- Resource exhaustion: whole file read into memory before the size
  check (R2). Extraction bounded at 120 s by `_extract_file`
  (thread + timeout, tested). A hung extractor fails the upload to
  `failed` / manual entry. **Checked, except R2.**
- Storage failure: bucket failure aborts the upload via
  `StorageUploadError`; the failure is audited on a separate
  connection (`record_storage_upload_failure`) because the upload
  transaction rolls back. **Checked.**
- Transaction: all DB writes in the caller's transaction; match +
  exceptions + audit written together. **Checked.**
- Concurrency: duplicate upload race covered by
  `test_concurrency.py` (one 202, one 409, one row). **Checked.**
- Audit consistency: `invoice_uploaded`, `extraction_completed` /
  `extraction_failed`, `exception_created`, `match_completed` all
  in-transaction with the advisory-locked chain writer. **Checked.**
- Pool: the upload holds a pooled connection through extraction
  (R3).
- Determinism: matching is deterministic code; money is `Decimal`
  throughout; no floats. **Checked.**

### GET /invoices, GET /invoices/{id}, GET /invoices/{id}/file

- Pagination: `limit` validated 1–100, opaque offset cursor.
  **Checked.**
- Export: capped at 10,000 rows (tested). **Checked.**
- File download: storage path resolved + confined to the storage
  dir; Supabase paths go through the private bucket download.
  **Checked.**
- Tenant authorization: every query tenant-scoped + RLS
  (FORCE RLS, app role). **Checked.**

### PATCH /invoices/{id}/fields (correction + rematch)

- Terminal states: posted/rejected were refused; **approved was
  not — F1, fixed.** Now posted/rejected/approved → 409.
- Line validation: negative qty/unit price rejected; tax rate
  0–100. Header totals: non-finite rejected at the Pydantic
  boundary (probe: `NaN`, `Infinity`, `1e999` all rejected with
  `ValidationError`); negative header totals accepted but fail
  closed at approval/posting (F1 guards) — product decision, not
  a fix (credit notes). **Checked.**
- Concurrency: no row lock before this branch — two corrections
  could interleave line DELETE + INSERT. **Fixed** (`FOR UPDATE` +
  serialization test).
- Audit: old → new values per field/line, one event per correction.
  **Checked.**
- Decided exceptions are kept (only open ones regenerated).
  **Checked.**

### POST /invoices/{id}/rematch

- Terminal states refused (approved/rejected/posted, tested).
  **Checked.** Row lock added (same as corrections). **Fixed.**

### POST /exceptions/{id}/decision (approve / reject)

- Read-only here (P0's file — `services/exceptions.py` NOT
  modified). Row lock on the exception (`FOR UPDATE`), replay of
  the identical decision, 409 on a different body, F1 guards
  (missing/zero/negative/non-finite total, currency, limit),
  SoD (uploader, last field editor), role check. **Checked.**
- Cross-exception race: **R1, reported** — the invoice row is not
  locked, so concurrent decisions on different exceptions can
  flip the invoice status inconsistently. Proposed fix: lock the
  invoice row at the start of `decide_exception`.

### POST /invoices/{id}/post (ERP posting)

- Idempotency: key required (400), mismatch 409, per-tenant
  scoping, replay returns stored draft, second key 409 via status
  gate; same-key and different-key races tested. **Checked.**
- Approval re-verification at posting time (current total /
  currency / decider limit, poster SoD). **Checked** (8 tests).
- Failure recording: **was missing — F2, fixed.** Adapter
  exceptions now record a `failed` posting row + audit event and
  fail closed with 502; transient failures retry with the same
  key; permanent failures are never re-attempted; no automatic
  in-request retries (see `docs/erp/ADAPTER_CONTRACT.md` §4).
- Adapter interface: mock only; `ERPAdapterError` is the
  provider-independent failure type. **Fixed** (added).

### GET /exceptions, /vendors, /purchase-orders, /goods-receipts, /contracts, /metrics, /settings, /audit

- Read-only services; pagination via the shared `_list` helper
  (limit/offset validated upstream). Metrics are aggregates over
  tenant-scoped tables. Settings upsert is admin-only (enforced
  in the API layer) and audited. Audit verify recomputes the
  chain. **Checked.** No write path here can create a financial
  action.

### Auth (POST /auth/login, token verification)

- Login rate limit 5/60 s per IP; JWKS fetch has a timeout;
  token subject validated as UUID; memberships always re-read
  from this project's DB; a token alone grants no tenant access.
  **Checked.** (E2E splits logins across invocations to stay
  inside the limit — documented in `ci.yml`.)

### Extraction (pdf / image / text / OCR)

- Timeout: 120 s wrapper around every extractor; tesseract has
  its own subprocess timeout; RapidOCR is covered by the wrapper.
  **Checked.**
- Non-finite values: `_num` can produce `Decimal('NaN')` from a
  document token, but `InvoiceExtraction` (Pydantic) rejects
  non-finite values and unparseable tokens fail the extraction
  into the `failed` / manual-entry path — never a 500, never a
  stored NaN reaching the matcher. **Checked** (probe + code read).
- No document text, tokens, or PII in logs (only ids + sizes).
  **Checked.**

### Cross-cutting

- Error responses: domain errors use the `{error: {code, message,
  details, request_id}}` envelope; unhandled exceptions become
  500 `INTERNAL_ERROR` with a correlation id and no stack trace.
  **Checked, except R4** (422 validation errors keep FastAPI's
  default `{"detail": ...}` shape).
- Timeouts on external calls: storage (urllib timeout), JWKS
  fetch (timeout), tesseract (subprocess timeout), extraction
  (120 s). No unbounded external call found. **Checked.**
- DB pool: 5 connections, 30 s borrow timeout (R3). No statement
  timeout is set — a pathological query could hold a connection
  indefinitely; the pool borrow timeout bounds the waiter, not
  the holder. Worth a follow-up (statement_timeout) in the R3
  restructure.
- Audit chain: per-tenant advisory lock serializes appends;
  `verify_chain` recomputes end to end; trigger blocks
  UPDATE/DELETE. Concurrent MCP reads tested (12 threads, chain
  intact). **Checked.**
- Deterministic calculations: money `Decimal` only; matching is
  pure; no LLM decision anywhere (LLM explains only).
  **Checked.**
- Large requests: upload 10 MB cap (R2 caveat); CSV export capped;
  list pagination capped at 100; no other unbounded response
  found. **Checked.**

## What was deliberately NOT changed

- `services/exceptions.py` (P0's decision guards) — R1 is reported
  with a probe and a proposed patch, not fixed.
- `api/invoices.py`, `api/exceptions.py`, `api/deps.py`, `main.py`,
  `db.py`, `config.py`, `storage.py` — outside this workstream's
  owned files. Findings in them (R2, R4, R3's restructure) are
  reported with exact proposed patches.
- No new migration: `erp_postings.status` is unconstrained `text`,
  so the `failed` state needed no schema change; the integration
  conftest's hardcoded migration list is untouched.
- No real ERP connection, no provider-specific code, no background
  retry worker, no automatic retries.
- No hosted backup/restore execution of any kind.
