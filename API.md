# API: PayableFix — AP Invoice Exception Agent

## Synthetic evidence review · 2026-12-25

The [review guide](docs/evidence-review.md) describes the isolated fixture, roles
and input columns. The OpenAPI paths below share `/api/v1/research`. Send a
session plus `X-Company-ID` matching the acting tenant. The browser proxy
checks CSRF on POST and passes this company as `X-Tenant-ID`. The API
checks membership independently. Commands require an `Idempotency-Key`
of 1–128 characters scoped to actor and tenant. Previews are read only.

| Method and path | Request and result |
| --- | --- |
| GET `/accounting` | Synthetic example with date, eleven CSV sources and ten reports. Requires reviewer membership. |
| POST `/accounting` | Read-only preview with `as_of` (YYYY-MM-DD) and `files` (CSV text keyed by source). Returns the input and recalculated `reports`. Both routes use private, no-store responses. See [input rules](docs/accounting-review.md). |
| POST `/batches/check` | `files` map of CSV text, `as_of` and boolean `complete` → company, cutoff, counts, column mapping and canonical case digest |
| POST `/batches` | Admin command with the same input plus `digest` → 201 with batch and case IDs |
| GET `/batches/{batch_id}` | Admin receives the publication summary |
| GET `/cases` | Latest versions, UUID cursor, limit 1–100, optional state `hold` or `no_line_flag`, currency PKR |
| GET `/cases/{case_id}` | Current sources, line calculations, flags, rule and revision |
| GET `/cases/{case_id}/history` | Revisions ordered from first to last. The latest entry includes a read-only `hypothetical` projection of missing receipt units, removed and remaining flags and PKR amounts. Null when unavailable. No change to the evidence digest. |
| POST `/cases/{case_id}/receipts/check` | Admin preview with `version`, `as_of` and `receipts` CSV → proposed amounts, current version, changed indicator and digest |
| POST `/cases/{case_id}/refresh` | Admin command with the same input plus `digest` → latest revision |
| POST `/cases/{case_id}/notes` | Reviewer command with `version`, `kind` and 1–500 character `message` → 201, next revision with the same evidence |

Use ISO timestamps with seconds and explicit offsets for `as_of`, such as
`2026-12-11T02:00:00Z`. Each new receipt event requires a later cutoff.
A replay leaves the original cutoff intact. The API stores source time
in UTC separately from the timestamp of each action.

Choose `evidence_requested`, `disputed` or `reviewed` for the note kind.
Amounts are decimal strings or null. Expect 400 for absent command keys,
401 for an absent session, 403 for forbidden roles, 404 for disabled or
inaccessible resources, 409 for a stale version, conflicting identity or
key reuse with a different payload, and 422 for malformed input.

## Recovery image · 2026-12-19

The [separate recovery image](docs/operations/RECOVERY_BUILD.md) exposes only `GET /health`, `GET /api/v1/auth/me` and `POST /api/v1/auth/logout`. Health adds `mode=recovery` and `financial_action_hold=true` and returns 503 if the database is down. Session authentication, MFA and logout use the ordinary handlers. Other application requests return 403 with `FINANCIAL_ACTION_HOLD` in the standard error envelope. Browser preflight is handled separately. Interactive docs and OpenAPI are disabled for this target. The normal API contract is unchanged.

## Review branch changes · 2026-12-18

### Approved examples and cleanup · 2026-12-19

An active trial uses `GET /api/v1/evaluation/samples` to list available practice invoice IDs and labels. Non-trial requests receive 403. The server rejects trial file submissions to `POST /api/v1/invoices` with 403 `TRIAL_SAMPLES_ONLY` before storage or extraction. File and preview routes use the existing membership checks and audit. Earlier trial records without originals remain unavailable.

Program administrators and evaluation operators can use `GET /api/v1/evaluation/trials/{tenant_id}/receipt` to reconcile an ambiguous deletion response. The response contains the trial ID, deletion time and row counts from the caller’s own program audit. HTTP 404 means the workspace has no receipt. Reconcile with the due list before repeating any operation.

The following paths are relative to `/api/v1`. These contracts describe the review build. For release evidence use the exact commit in CI. Earlier deployment notes below are historical.

| Route | Access and behavior |
|---|---|
| `GET /auth/me` | Returns the effective boolean `financial_action_hold` alongside the user and memberships. |
| `POST /exceptions/{id}/decision` and `POST /invoices/{id}/post` | While held, an otherwise valid and authorized request receives HTTP 403 with `error.code = FINANCIAL_ACTION_HOLD`. Applies to approvals, rejections, mock posting and replays. Role, authentication and input checks still apply. |
| `POST /evaluation/invites` | Non-trial administrator or evaluation operator. The invite code is issued once. Use separate codes for the two seats. |
| `POST /evaluation/redeem` | One valid unused invitation per redemption. Returns the tenant, email, role and shared trial expiry. |
| `GET /evaluation/trials` | Program staff only. Includes the server-computed retention date and `retention_due`. |
| `DELETE /evaluation/trials/{tenant_id}` | Program staff only. A trial still within its retention period returns 409 `RETENTION_PENDING`. A successful purge returns deleted row counts and leaves an audit receipt in the caller's tenant. |
| `GET` or `POST /evaluation/feedback` | Trial members. Records stay in the submitting company. |
| `GET /evaluation/feedback/all` | Non-trial administrators and evaluation operators only. |

Database cleanup and provider cleanup have different scopes. Follow the [retention checklist](docs/testing/REVIEW_PHASES_1_5.md) to account for identity, storage and backup copies.

**Status of this document:** rewritten 2026-11-18 (docs overhaul), updated 2026-11-28 for `main` @ `db3fd9a`. **Phase 4a merged to `main` (`1a3a9ee`):** adds `POST /auth/logout` (token revocation), `PUT /memberships/{user_id}` (admin approval-limit management), 403 `MFA_REQUIRED` on every authenticated request for AAL1 approvers/admins in Supabase mode, and 401 `TOKEN_REVOKED` for logged-out tokens; the approval limit now binds admin exactly as approvers. The API half is live on the Render `b95c7c2` build (logout evidenced hosted 2026-11-27); the web BFF/SSR half is not yet on the published frontend `f6487d4`, which predates Phase 4a. Every route below was enumerated from the FastAPI routers in `apps/api/src/ap_invoice/api/` on `main` — 28 routes. OpenAPI is generated by FastAPI and served at `/docs`; it is the source of truth for schemas. This document is the human contract: roles, limits, and behaviour the generated schema does not show.

**No Postman collection exists.** The previous version linked `docs/postman/ap-agent.postman_collection.json` (TBD); that file was never created. Do not link it until someone writes it.

## 1. Base URLs

| Env | URL |
|---|---|
| dev | `http://localhost:8000/api/v1` |
| prod (demo) | `https://payablefix.onrender.com/api/v1` |

There is no staging environment.

## 2. Authentication

- `Authorization: Bearer <access JWT>` — a Supabase Auth JWT (hosted) or a stub JWT (local dev, 1 h — Wave 4 correction: P6 changed the stub expiry 8 h → 1 h; the old 8 h figure was stale).
- `X-Tenant-ID` — must match one of the caller's memberships. Every request is tenant-scoped; the API sets the RLS context from the authenticated user before querying, and every router re-checks the tenant.
- `X-Request-ID` (optional) — the server generates a `req_<12 hex>` ID if absent and returns it on responses and in error envelopes.
- `Idempotency-Key` (required on `POST /exceptions/{id}/decision` and `POST /invoices/{id}/post`; missing → 400 `VALIDATION_ERROR`).

**Hosted login is disabled on the API.** `POST /auth/login` returns **403 FORBIDDEN** when `AUTH_PROVIDER=supabase` — sign-in happens through the web app's server login route (`POST /api/auth/login`), which calls Supabase Auth server-side. Locally (`AUTH_PROVIDER=stub`) it accepts email/password and returns a JWT. There is no password-reset endpoint on the API itself; reset is Supabase-native through the web routes (`POST /api/auth/reset-request`, `POST /api/auth/reset-confirm`) — see ARCHITECTURE.md §11. There is no self-registration endpoint.

**Phase 4a auth additions (merged to `main`).** `POST /auth/logout` revokes the presented token (see §5). A revoked token answers **401 `TOKEN_REVOKED`** on every later request, including requests from a user whose membership has since been removed (revocation is checked before membership). In Supabase mode, an approver or admin whose session is at AAL1 answers **403 `MFA_REQUIRED`** on every authenticated request until the second factor is completed.

The web reset-request route returns 400 `VALIDATION_ERROR` for malformed
email addresses before contacting the provider. The hosted web sign-in
route distinguishes rate limits (429) and unavailable authentication (502)
from rejected credentials (401). Neither failure creates a session.

## 3. Versioning

URL major version (`/v1`). Additive changes allowed within a version; breaking changes require `/v2` and a 90-day overlap. (No `/v2` exists.)

## 4. Endpoints

28 routes on `main`. "Roles" means the backend role check; the frontend's role checks are informational only.

| Method | Path | Purpose | Roles |
|---|---|---|---|
| POST | `/auth/login` | Stub password login (local only; 403 on hosted) | public (rate-limited) |
| POST | `/auth/logout` | Revoke the presented token (Phase 4a) | any authenticated user |
| GET | `/auth/me` | Current user + memberships | any authenticated user |
| PUT | `/memberships/{user_id}` | Set a user's approval limit (Phase 4a) | admin only |
| POST | `/invoices` | Upload invoice (multipart, 202 Accepted) | clerk, approver, admin |
| GET | `/invoices/export` | CSV export of the tenant's invoices (capped at 10,000 rows) | any authenticated user |
| GET | `/invoices` | List (filter/sort/paginate) | any authenticated user |
| GET | `/invoices/{id}` | Detail incl. lines, extraction, match | any authenticated user |
| GET | `/invoices/{id}/file` | Download the stored original | Authenticated member of this tenant |
| GET | `/invoices/{id}/preview?field=total` | PNG of the original page with a stored field highlighted | Authenticated member of this tenant |
| PATCH | `/invoices/{id}/fields` | Correct extracted fields (re-runs match) | clerk, approver, admin |
| POST | `/invoices/{id}/rematch` | Re-run match | clerk, approver, admin |
| POST | `/invoices/{id}/post` | Post draft to mock ERP | approver, admin |
| POST | `/invoices/{id}/link-original` | Link a credit note to its original invoice | clerk, approver, admin |
| POST | `/invoices/{id}/dispute` | Mark invoice disputed (blocks posting/decisions) | approver, admin |
| POST | `/invoices/{id}/void` | Void invoice (terminal; releases reserved quantities) | approver, admin |
| GET | `/exceptions` | List queue | any authenticated user |
| GET | `/exceptions/{id}` | Detail + evidence + explanation | any authenticated user |
| POST | `/exceptions/{id}/decision` | Approve/reject | approver, admin |
| GET | `/vendors` | Master data (read-only) | any authenticated user |
| GET | `/purchase-orders` | Master data (read-only) | any authenticated user |
| GET | `/goods-receipts` | Master data (read-only) | any authenticated user |
| GET | `/contracts` | Master data (read-only) | any authenticated user |
| GET | `/audit` | Audit events (paginated) | any authenticated user |
| POST | `/audit/verify` | Verify hash chain | any authenticated user |
| GET | `/metrics/summary` | Dashboard numbers | any authenticated user |
| GET | `/settings` | Matching tolerances, thresholds | any authenticated user |
| PUT | `/settings` | Update tolerances, thresholds | admin only |
| GET | `/health` | Liveness + schema version (no `/api/v1` prefix) | public |

Notes on the table:

- **Upload is the only 202.** Everything else returns 200 on success (or 400/401/403/404/409 as below).
- **There is no `DELETE` endpoint** for any resource. Corrections replace lines; re-match drops open exceptions and the match result for one invoice. Decided exceptions are history and are kept.
**PUT `/settings` accepted ranges (C-05, server-validated; out-of-range → `400 VALIDATION_ERROR`, nothing stored):** `price_tolerance_pct` and `qty_tolerance_pct` are fractions, `0`–`1` inclusive (`1` = 100%); `amount_tolerance` is an absolute amount, `0`–`1000000` inclusive; `confidence_threshold` is `0`–`1`. Non-finite values are rejected. Defaults: price `0`, qty `0.02`, amount `0.01`, confidence `0.70`.
- **CSV export is capped at 10,000 rows** (`CSV_EXPORT_MAX_ROWS` in `services/invoices.py`), newest first. The whole response is built in memory, so the cap is a safety bound, not a page — callers needing the full history should page the list endpoint.
- **`/health` has no `/api/v1` prefix** and no auth: `GET /health` returns `{"status": "ok"|"degraded", "service": "ap-invoice-api", "llm_provider": "none", "erp_adapter": "mock", "db": "up"|"down", "schema_version": <latest applied migration filename>}`. Since B-04, `schema_version` is the latest filename in `public.schema_migrations` — the live value is at or past the monitoring floor `20261125120002_set_approval_limit_revoke_anon.sql` (see `docs/operations/MONITORING.md` §2 item 2); the table-existence heuristic (`v1-not-applied` / `v1-applied` / `v1+v2-applied`) is only the fallback when the tracker table is absent. (Wave 4 correction — the old heuristic-only description was stale since B-04.)

## 5. Endpoint details

### Auth

**POST /auth/login** — stub only. Body: `{ "email", "password" }`. Success: `{ "access_token", "token_type": "bearer" }` (stub JWT, 1 h — Wave 4 correction: P6 changed the stub expiry 8 h → 1 h; `config.py:118`). Wrong credentials → 401 `UNAUTHENTICATED`. No membership → 403 `FORBIDDEN` ("User has no tenant membership"). Hosted (`AUTH_PROVIDER=supabase`) → 403 `FORBIDDEN` before any credential is checked. Rate limit: 5/min per IP **and** 5/min per email.

**GET /auth/me** — returns the user with memberships (tenant ids, roles, approval limits). 401 without a valid token; 401 `TOKEN_REVOKED` for a logged-out token; 403 `MFA_REQUIRED` in Supabase mode when an approver/admin session is at AAL1.

**POST /auth/logout** (Phase 4a) — revokes the presented token: its `jti` is recorded in `public.revoked_tokens` and every later request with it answers 401 `TOKEN_REVOKED`. The endpoint has no `get_current_user` dependency, so it works for MFA-pending and membership-removed tokens too. Response: `{ "revoked": true }` when a token was revoked, `{ "revoked": false }` when there was no token or no `jti` to revoke (missing/garbage token → 200, never 500). Idempotent: a second logout inserts nothing and writes no second audit event. Each successful revocation writes one `user_logged_out` audit event per tenant. Tokens without a `jti` cannot be revoked this way; their 1 h expiry still bounds them.

### Memberships (Phase 4a)

**PUT /memberships/{user_id}** — admin only. Sets a user's approval limit for the tenant in `X-Tenant-ID`. Body: `{ "approval_limit": "500000.00" | null }` (`null` removes the limit — fail-closed, since a NULL limit blocks approval). Rules, all fail-closed: the caller cannot set their own limit (403); the caller must hold a finite limit (a NULL-limit admin cannot grant any limit, 403); the new limit must not exceed the caller's own limit (403); the target must be a member of the tenant (404 otherwise). The change is applied by the SECURITY DEFINER function `set_approval_limit` and writes an `approval_limit_changed` audit event in the same transaction. The seeded demo admin limit is PKR 10,000,000.00.

### Invoices

**POST /invoices** (multipart `file`) → `202 Accepted`
```json
{ "id": "inv_01HZX...", "status": "uploaded", "file_sha256": "9f2c...e1", "duplicate_of": null }
```
Validation, in order: extension allowlist (`.pdf`, `.png`, `.jpg`, `.jpeg`, `.txt`) → 400 `UNSUPPORTED_FILE_TYPE`; size ≤ 10 MB → 400 `FILE_TOO_LARGE`; magic-byte check (PDF must start `%PDF`, etc.) → 400 `UNSUPPORTED_FILE_TYPE`. Same SHA-256 already stored for this tenant → `409 DUPLICATE_FILE` with `details.duplicate_of`. Extraction runs **synchronously in the same request**; an extraction failure does **not** fail the upload — the invoice is stored with `status: "failed"` and an `extraction_runs` row records the error, and a clerk corrects the fields manually via `PATCH /fields`. There is no `422 EXTRACTION_FAILED` error code anywhere in the code; the previous version's claim was wrong.

Rate limit: 10 uploads/min per user (429 `RATE_LIMITED` with `Retry-After`).

**GET /invoices** — filters: `status`, `vendor_id`, `date_from`, `date_to`, `q` (search). Cursor pagination (§7). Response: `{ "items": [...], "next_cursor": "..." | null }`.

**GET /invoices/{id}** → `200`
```json
{
  "id": "inv_01HZX...", "status": "exception",
  "vendor": { "id": "ven_12", "name": "Alpha Steel Ltd" },
  "invoice_number": "AS-2291", "invoice_date": "2026-11-02", "currency": "PKR",
  "subtotal": "1250000.0000", "tax_total": "212500.0000", "total": "1462500.0000",
  "lines": [{ "line_no": 1, "sku": "RB-12MM", "qty": "100", "unit_price": "12500.0000",
              "amount": "1250000.0000", "field_confidence": { "unit_price": 0.97 } }],
  "match": { "outcome": "exception", "engine_version": "0.5.0", "rules_version": "2026.11.25" },
  "document_type": "invoice", "original_invoice_id": null,
  "latest_posting": { "status": "failed", "idempotency_key": "...",
    "attempts": 1, "transient": true, "error_code": "ERP_TIMEOUT" } | null,
  "extraction": { "po_number_repaired": false, "po_number_raw": null }
}
```
Money is always a decimal string with 4 places, never a JSON float. `document_type` is `invoice` or `credit_note` (negative-total rows). `latest_posting` is the most recent row in `erp_postings` for the invoice, or `null`; the web UI offers a same-key retry only when its `status` is `failed` and `transient` is true — a permanent failure is never re-called. `extraction.po_number_repaired` is true only when the PO number was repaired from an OCR misread; the verbatim value is `po_number_raw` (FR-33). Invoice `status` also admits `disputed` (decisions and posting return 409 `INVOICE_DISPUTED`) and `voided` (terminal; decisions, patch and rematch return 409 `INVOICE_TERMINAL`; voiding a posted invoice returns 409 `INVOICE_STATUS_TRANSITION`). Unknown id, or an id from another tenant → 404 `NOT_FOUND` (the API does not distinguish the two).

**GET /invoices/{id}/file** returns the original bytes to a member of the invoice tenant. Other tenants receive 404.

**GET /invoices/{id}/preview?field=total** takes a key from `extraction.field_bbox`, including keys like `lines.2.sku`. The page index in the stored box is zero-based. The UI labels the first page as page 1. A missing field or file returns 404. Unsupported or oversized previews return 422. Successful previews use the original download audit path and private, no-store caching.

**PATCH /invoices/{id}/fields** records the submitted non-null field names as reviewed in the audit event. Supplying lines replaces the submitted line set. A rematch retains low confidence on unconfirmed values. The original extraction remains available as evidence.

**PATCH /invoices/{id}/fields** — correct extracted fields (clerk+). Re-runs the match and re-explains. The decider for a later decision may not be the last field editor (segregation of duties covers editors, not just the uploader). Posted, rejected, and approved invoices cannot be corrected (409 `INVOICE_TERMINAL`); a genuinely wrong approved invoice has no correction path today — see ADR-0008.

**POST /invoices/{id}/rematch** — re-run the match (clerk+). Drops the open exceptions and match result for the invoice and recomputes them. Decided exceptions are kept. **Terminal invoices cannot be rematched**: `approved`, `rejected`, and `posted` invoices return 409 `INVOICE_TERMINAL` (reliability fix, `fix/matching-reliability` @ `68bf43a`).

**POST /invoices/{id}/post** — post a draft to the mock ERP (approver/admin; `Idempotency-Key` required). Idempotency is on `(tenant_id, idempotency_key)`: replaying the same key returns the original posting (`replayed: true`); the same key for a different invoice → 409. The mock returns a deterministic `MOCK-<hash>` draft id. No real ERP is ever contacted. **Retry semantics (FR-30/FR-31):** the web UI's "Retry posting (same key)" re-posts with the stored key from `latest_posting` — only for a transient failure (`status: failed`, `transient: true`). A permanent failure is never re-called with the same key; the fix-then-fresh-key path is a new Post. There is no automatic retry anywhere; every attempt is a row in `erp_postings` and an audit event.

**POST /invoices/{id}/link-original** (FR-07) — link a credit note to its original invoice (clerk+; body `{ "original_invoice_id": "<uuid>" }`). Validates: the invoice is a credit note, it is not already linked, the original belongs to the same vendor, the original is `approved` or `posted`, the credit amount does not exceed the original total, and the credit note's number is not already used against the same original (409 `CREDIT_NOTE_DUPLICATE`). The link is immutable once set (409 `CREDIT_NOTE_ALREADY_LINKED`). Other 409s: `NOT_A_CREDIT_NOTE` (the invoice is not a credit note), `ORIGINAL_NOT_APPROVED`, `CREDIT_NOTE_AMOUNT_EXCEEDS_ORIGINAL`. A credit note whose arithmetic reconciles is forced to `CREDIT_NOTE_REVIEW` and never auto-clears. Deciding a credit-note exception re-validates the link and amount at both chain steps: an unlinked credit note → 409 `CREDIT_NOTE_NOT_LINKED`; an admin deciding before any approver approval → 403 `CREDIT_NOTE_REQUIRES_APPROVER`; an original that has stopped being approved/posted → 409 `CREDIT_NOTE_ORIGINAL_NOT_APPROVED`.

**POST /invoices/{id}/dispute** (FR-08) — mark an invoice `disputed` (approver/admin; no body). A disputed invoice blocks decisions and posting (409 `INVOICE_DISPUTED`) but keeps its reserved quantities. Disputing a terminal invoice → 409 `INVOICE_TERMINAL`; disputing an already-disputed invoice → 409 `INVOICE_STATUS_TRANSITION`. The transition writes an `invoice_disputed` audit event.

**POST /invoices/{id}/void** (FR-08) — void an invoice (approver/admin; no body). `voided` is terminal: decisions, field patch and rematch all return 409 `INVOICE_TERMINAL`, and voiding releases the invoice's reserved quantities for later invoices (reserved-quantity computation excludes `voided` rows). Voiding a `posted` invoice is refused (409 `INVOICE_STATUS_TRANSITION`); voiding an already-voided invoice → 409 `INVOICE_STATUS_TRANSITION`. The transition writes an `invoice_voided` audit event.

### Exceptions

**GET /exceptions** — filters: `status`, `reason_code`. Cursor pagination (§7).

**GET /exceptions/{id}** → `200`
```json
{
  "id": "exc_77", "reason_code": "PRICE_ABOVE_CONTRACT", "severity": "high",
  "variance_amount": "150000.0000",
  "evidence": { "invoice_line": 1, "invoice_unit_price": "12500.0000",
                "contract_price": "11000.0000", "contract_ref": "C-2026-04 cl.5.2",
                "valid_from": "2026-01-01", "valid_to": "2026-12-31" },
  "agent_explanation": "Unit price 12,500 exceeds contract price 11,000 (+13.6%) for RB-12MM.",
  "explanation_source": "template",
  "proposed_action": "Request credit note for 150,000 from vendor.",
  "status": "open"
}
```
`explanation_source` is `template` unless an allowed heading was selected for an active synthetic trial. In that case the service records `llm` on the exception and its creation event. The underlying explanation and action still come from the rules.

**POST /exceptions/{id}/decision** (`Idempotency-Key` header required) — approve or reject an open exception. Body:
```json
{ "decision": "reject", "reason": "Vendor to issue corrected invoice at contract rate." }
```
→ `200` `{ "exception_id": "exc_77", "status": "rejected", "audit_event_id": 10492 }`

Checks, in order: exception exists and is open (else 404, or 409 `CONFLICT` if already decided); role is approver or admin (else 403 `FORBIDDEN` — clerks and viewers cannot decide); segregation of duties — the decider may not be the uploader or the last field editor (403 `SEGREGATION_OF_DUTIES`); approval limit (approve only — see below); a reason is required (empty reason → 400 `VALIDATION_ERROR`).

**Approval constraints (read this before relying on the endpoint).** The guards are fail-closed (F1, merged 2026-11-19 as PR #4). They gate **approve only** — rejection authorizes no payment, so an authorized decider may still reject an invoice whose approval is blocked (role and segregation-of-duties checks still apply). For `decision: "approve"`, checked in order after role and SoD:

1. invoice total is NULL → 403 `INVOICE_TOTAL_MISSING` ("correct the invoice before approving");
2. total is non-finite (NaN/Infinity — storable in a `numeric` column, and a raw comparison would raise instead of failing closed) or ≤ 0 → 403 `INVOICE_TOTAL_INVALID` (zero/negative totals need a separate credit-note workflow, not yet specified);
3. the decider's limit is NULL or non-finite → 403 `APPROVAL_LIMIT_NOT_CONFIGURED` (Phase 4a: this binds **admin too** — the pre-4a admin exemption from the limit is removed; a NULL-limit admin cannot approve anything);
4. currency is NULL or not PKR → 403 `CURRENCY_NOT_SUPPORTED` (no conversion is performed anywhere; reject or defer foreign-currency invoices instead);
5. total exceeds the decider's limit → 403 `APPROVAL_LIMIT_EXCEEDED` (Phase 4a: applies to admin as well as approvers).

Admin is bound by the limit exactly like approvers (Phase 4a change), and is bound by segregation of duties as well; admin was never exempt from the total/currency checks, and may reject (never approve) a foreign-currency invoice. The same limit + currency checks are re-applied at posting time (`services/erp_posting.py`), so an invoice that passed the decision check cannot be posted after its currency changes or after the decider's limit is lowered — and the decider must still hold approver/admin role at posting time (a demoted decider → FORBIDDEN). The hosted at-risk case INV-2026-207 (USD 342,694.42, open `CURRENCY_MISMATCH` exception) stays open and undecided under the financial-action hold — it cannot be approved by anyone while the hold is in force, and could not be approved even after the hold lifts (non-PKR).

Replay semantics: the `Idempotency-Key` header is required but is **not** stored for decisions. Replaying the exact same decision (same decider, same decision, same reason) on an already-decided exception returns the stored approval with `replayed: true`; a different decision or reason on a decided exception → 409 `CONFLICT`.

**Rematch is terminal-state guarded.** `POST /invoices/{id}/rematch` on an `approved`, `rejected`, or `posted` invoice returns 409 `INVOICE_TERMINAL` (reliability fix, `fix/matching-reliability` @ `68bf43a`); the decision history is kept and the invoice cannot re-enter the exception flow. Before that fix, rematch on a decided invoice recomputed the match — that gap is closed.

### Master data, audit, metrics, settings

- **GET /vendors, /purchase-orders, /goods-receipts, /contracts** — read-only lists, same pagination as §7. No write endpoints exist for master data in the MVP.
- **GET /audit** — audit events for the tenant, paginated. **POST /audit/verify** — recomputes the hash chain and reports intact/broken. The chain formula is `SHA256(prev_hash || canonical_json(event))`; a trigger blocks UPDATE and DELETE on `audit_events`.
- **GET /metrics/summary** — dashboard numbers (invoice counts, open exceptions, flagged overcharge). Labels are counts and sums from the database, not savings claims.
- **GET /settings** — current matching tolerances (any role). **PUT /settings** — admin only; updates tolerances such as price tolerance and confidence threshold. Settings values **are** range-validated (C-05, `api/readonly.py:180-196`): pcts 0–1, amount 0–1,000,000, confidence 0–1; out-of-range or non-finite values return 400 `VALIDATION_ERROR` and nothing is stored. The older "not range-validated" sentence in this section was pre-C-05 and is superseded.

## 6. Standard error format

```json
{ "error": { "code": "STRING_CODE", "message": "Human readable", "details": {}, "request_id": "req_..." } }
```

| HTTP | Codes (verified in code) |
|---|---|
| 400 | `VALIDATION_ERROR`, `UNSUPPORTED_FILE_TYPE`, `FILE_TOO_LARGE` |
| 401 | `UNAUTHENTICATED`, `TOKEN_REVOKED` (Phase 4a: token was logged out) |
| 403 | `FORBIDDEN`, `MFA_REQUIRED` (Phase 4a: approver/admin at AAL1 in Supabase mode), `SEGREGATION_OF_DUTIES`, `APPROVAL_LIMIT_EXCEEDED`, `APPROVAL_LIMIT_NOT_CONFIGURED`, `CURRENCY_NOT_SUPPORTED`, `INVOICE_TOTAL_MISSING`, `INVOICE_TOTAL_INVALID`, `APPROVAL_NOT_FOUND` (posting without an approval) |
| 404 | `NOT_FOUND` |
| 409 | `DUPLICATE_FILE`, `CONFLICT`, `IDEMPOTENCY_REPLAY_MISMATCH`, `INVOICE_TERMINAL` (rematch on an approved, rejected, or posted invoice; field-correction on a posted, rejected, or approved invoice) |
| 422 | Pydantic request-validation errors: `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}` — field names + generic messages only, submitted values are never echoed (C-08). `EXTRACTION_FAILED` does not exist: an extraction failure is an invoice `status: "failed"`, not an error response. || 429 | `RATE_LIMITED` (with `Retry-After`) |
| 429 | `RATE_LIMITED` (with `Retry-After`) |

What the previous version got wrong here: no HTTP 422 response carries an `EXTRACTION_FAILED` code (extraction failure is an invoice `status: "failed"`, not an error response) — `EXTRACTION_FAILED` exists only as an internal extraction error code (`extraction/errors.py`), never as an HTTP response — and `503 DEPENDENCY_UNAVAILABLE` does not exist either (no 503 path is coded; a database failure surfaces as a 500). 422s from FastAPI's own request validation go through `validation_error_handler` (C-08): field names + generic messages in the error envelope, submitted values never echoed.

## 7. Pagination, filtering, sorting

Cursor pagination: `?limit=25&cursor=<opaque>` (limit 1–100, default 25; out-of-range limit → 400 `VALIDATION_ERROR`; bad cursor → 400 `VALIDATION_ERROR`). The cursor is an opaque base64 offset. Response: `{ "items": [...], "next_cursor": "..." | null }` — there is no `total` in the response envelope. Filters per endpoint: invoices `status`, `vendor_id`, `date_from`, `date_to`, `q`; exceptions `status`, `reason_code`, `q`.

Invoice lists accept `sort=-created_at` (newest first, the default) or `sort=created_at` (oldest first). IDs break ties in the same direction. The exception queue searches invoice number, invoice ID and reason before applying pagination. The optional `q` accepts up to 200 characters. Results are newest first, with ID as the tie breaker. These query parameters appear in the FastAPI OpenAPI schema. Clients should restart pagination whenever a filter or sort changes.

## 8. Rate limits

**There is no general rate limit.** The previous version's "120 req/min/user general" was wrong — no such limiter exists in the code. The only limits are:

| Endpoint | Limit | Key |
|---|---|---|
| `POST /auth/login` | 5 attempts / 60 s | per IP **and** per email |
| `POST /invoices` | 10 uploads / 60 s | per user |

Both are in-memory sliding windows in a single process (`api/deps.py: RateLimiter`) — they reset on restart and do not share state across instances. `429` includes a `Retry-After` header. The login probe in the monitoring workflow (one bogus login every 6 h with a nonexistent email) is far below the limit by design.

## 9. Real-time

The web app polls, nothing pushes. The invoice-detail page refetches every 2 s while the invoice status is `uploaded` or `extracting`, and stops once it settles. There is no Server-Sent Events endpoint (`/invoices/{id}/events` does not exist) and no webhook. Do not document them as v2 promises without a decision.

## 10. MCP tools (read-only; separate server `mcp_server/`)

| Tool | Input | Output |
|---|---|---|
| `get_invoice` | `invoice_id` | extracted fields + status |
| `get_purchase_order` | `po_number` | PO + lines |
| `get_goods_receipts` | `po_number` | GRNs + lines |
| `get_contract_price` | `vendor_id, sku, on_date` | agreed price + clause ref |
| `check_duplicate` | `vendor_id, invoice_number, total` | candidate duplicates |
| `get_exception_evidence` | `exception_id` | evidence bundle |

No write tools. Every call is audited with the same hash-chain formula as API writes, and tenant-scoped. The MCP server runs over stdio (`apps/api/src/ap_invoice/mcp_server/`); it is a product component, not a developer tool — see [ARCHITECTURE.md](ARCHITECTURE.md) §19.

## Synthetic accounting downloads

POST `/api/v1/research/accounting/export` uses the accounting preview session restrictions. Supply the same as_of and files plus report (table key) and kind (pdf or xlsx). The server recomputes the complete selected table and returns JSON with base64 content and private, no-store caching. UI filters are excluded. Invalid report selections fail validation.

### Synthetic accounting reports for operator review

The research accounting preview adds aging and signals. Both keys work with the existing accounting/export request and its role checks. Aging groups positive balances by customer and currency. On hold overlaps the age columns. Signals include repeated amount and date combinations plus existing holds. Settlements add Possible orphan as an advisory field. See [operator handoff](docs/release-review-20-29.md).

### Credit exposure

The synthetic accounting reports and existing export endpoint also accept exposure as a report key. Percentages refer to positive balances per currency. The signals table includes journal and account holds and repeated journal patterns. See [review checklist](docs/final-review.md).

### Stage A review signals

The existing accounting preview and report exports include repeated payment instructions and possible journal reversals. These are advisory. No permissions, financial actions, database objects or API routes changed.

### Synthetic reconciliation

The research accounting response now includes `reports.reconciliation`. Each currency has its own receivables and incoming cash comparison. The `cash` report adds the exact decimal string `Proposed amount`. Repeated source, page and coordinates hold all affected scan rows. The existing report selector accepts `reconciliation` for PDF and XLSX. The existing OpenAPI dictionary schema, role checks and private caching remain unchanged. See the [review guide](docs/c1-c2-review.md).
