# ERP Adapter Contract — what is implemented (P1, 2026-11-22)

This document pins the adapter contract **as implemented in code**
on branch `work/27pct-p1-reliability`. The design document
(`INTEGRATION_DESIGN.md`) states intent; where the two disagree,
this file wins — it was written against the code and the tests.

No real ERP is connected. The only adapter is the mock, which posts
to our own database. Nothing in this document authorizes a real
connection — that needs a founder decision for a specific customer
and provider (see §8 of the design doc).

## 1. Adapter interface (implemented)

`apps/api/src/ap_invoice/integrations/erp.py`:

| Operation | Status |
|---|---|
| `post_draft(conn, tenant_id, invoice_id, idempotency_key, invoice_number) -> dict` | Implemented (mock). Returns `{"posted": bool, "draft_id": str, "adapter": "mock", "invoice_id": str, "invoice_number": str, "replayed": bool}`. |
| `ERPAdapterError(code, message, transient=True)` | Implemented. The error type every adapter raises (see §2). |
| `get_draft_status(conn, tenant_id, draft_id)` | Implemented (mock, C-07): reads the mock's own `erp_postings` store — `{"draft_id", "status", "invoice_id", "adapter"}` or `None` when no draft exists. A real adapter MUST ask the provider instead; the local store is not the provider's truth. Required before retrying an unknown outcome (§5). |
| `void_draft(provider_draft_id)` | NOT implemented — optional per provider (§6 of the design doc). Only a real adapter can implement this (no provider exists yet). |
| `health_check(conn)` | Implemented (mock, C-07): verifies the `erp_postings` store is reachable, returns `{"adapter": "mock", "ok": true}`. A real adapter must probe the provider instead, without touching customer financial data. |

The service layer (`services/erp_posting.py::post_invoice`) owns the
transaction, the idempotency record, the invoice status change, and
the audit event. The adapter owns only the provider call and returns
a normalized result. A real adapter is one module under
`integrations/`; swapping providers must never mean editing
`decide_exception`, the matching engine, or the audit code.

`erp_adapter` defaults to `"mock"` (`config.py`) and nothing switches
on it — it is echoed in `/health` only. There is no provider
selection today because there is only one adapter.

## 2. Failure classes (implemented)

Adapters signal failure by **raising** `ERPAdapterError`, never by
returning a half-built result.

- `ERPAdapterError(code, message, transient=True)` — transient:
  the attempt may be retried with the same key (timeout, connection
  error, provider 5xx / 429). `code` is the provider-independent
  failure class (`ERP_TIMEOUT`, `ERP_UNAVAILABLE`,
  `ERP_ADAPTER_ERROR` for an unwrapped exception); it is stored in
  the failed posting row and the audit event. The message is
  truncated to 500 characters and must never contain document text,
  amounts, vendor data, tokens, or credentials.
- `ERPAdapterError(code, message, transient=False)` — permanent:
  retrying the same request would fail the same way (provider 4xx
  other than rate limiting, authentication failure, malformed
  request, provider-side validation). A human must fix the cause
  first. A retry with the same key returns 502 without calling the
  adapter again.
- Any other exception from an adapter is classified transient
  (`ERP_ADAPTER_ERROR`) — retrying a human-approved post with the
  same key is safe because the adapter is idempotent on the key,
  and the failure is recorded either way.

Validation failures (missing key 400, not authorized 403, not found
404, key mismatch / wrong status 409) are answers, not outages, and
are raised as `PostingError` before the adapter is ever called.

## 3. What happens to state on failure (implemented)

- The invoice stays `approved`. A failed posting never changes the
  invoice status and never writes a `posted` row.
- The attempt is recorded by `record_posting_failure` on its own
  committed connection (the posting transaction rolls back, so the
  record cannot live in it — the same pattern as
  `record_storage_upload_failure`):
  - an `erp_postings` row with `status='failed'` under the same
    `(tenant_id, idempotency_key)`, response
    `{"posted": false, "adapter": "mock", "invoice_id": ...,
    "error": ..., "adapter_error_code": ..., "transient": bool,
    "permanent": bool, "attempts": n}` (attempt count incremented
    atomically, so concurrent failures cannot lose each other's
    count; a `posted` row is never overwritten);
  - an `invoice_posting_failed` audit event (same transaction as
    the row, so the chain shows what was tried, not just what
    worked). If recording itself fails, the posting still fails
    with 502 — a failure to record never masks the failure.
- The request fails closed with 502 `ERP_POSTING_FAILED` and the
  envelope message tells the operator to retry with the same key.
  An adapter failure is never a 500.

## 4. Retry policy (implemented — human retries, no automatic loop)

- A retry reuses the **same idempotency key** and re-runs the full
  approval re-check (current total / currency / decider limit, SoD)
  before touching the adapter. On success the `failed` row is
  UPDATED to `posted` in the same transaction as the invoice
  status change — exactly one row per key, ever.
- A fresh key is a fresh posting action and may post (the failed
  attempt does not poison the invoice).
- **No automatic in-request retries.** The design doc proposes
  bounded automatic retries with exponential backoff (1s, 2s, 4s).
  That loop is deliberately NOT implemented in the request path:
  the post holds the invoice row lock (`FOR UPDATE`) and one of
  the 5 pooled DB connections for its whole duration, so sleeping
  through backoff would starve the pool (see the reliability
  review, finding R3) and hold the lock while a failing provider
  is hammered. Automatic retries belong in a future background
  worker that does not hold the request's lock or connection —
  that worker does not exist yet and is not authorized here. Until
  then, retries are deliberate human actions from the invoice page.
- The contract test plan's "adapter called exactly 3 times" test
  therefore maps to three human POSTs with the same key, not to
  one POST with an internal loop. The one-failure-then-success case
  is pinned by `test_retry_after_transient_failure_posts_with_same_key`.

## 5. Reconcile before retry (design requirement for real adapters)

- **Unknown outcome** — the request timed out after the provider
  may have committed. **Never blind-retry an unknown outcome.**
  First call `get_draft_status` (or the provider's equivalent)
  with the same idempotency key: if the provider holds the draft,
  record it as a replay and stop; only if the provider holds
  nothing may the request be sent again, with the same key.
- The mock cannot produce a true unknown outcome: its insert lives
  in the same transaction as the rest of the post, so a raised
  adapter rolls the insert back and the retry is an ordinary
  transient retry (pinned by
  `test_adapter_raise_after_insert_retries_to_posted`). Its
  `get_draft_status` (C-07) answers from the mock's own store, so
  the reconcile step is exercisable against the mock — but the
  mock's stored row can never disagree with the provider, because
  there is no provider. A real adapter MUST implement
  `get_draft_status` against the provider and the reconcile
  step before it is allowed to retry — that is a selection
  criterion, not an implementation detail.
- The second line of defence is the invoice status gate: once an
  invoice is `posted`, a second attempt with a *new* key is refused
  with 409 `CONFLICT`.

## 6. Idempotency rules (implemented, unchanged)

- The web UI generates a fresh random UUID per click. A *retry*
  must reuse the stored key — the "Retry posting" UI action does
  not exist yet (the UI mints a fresh key per click); until it
  does, a retry from the UI is a fresh key, which still posts as
  a fresh action and is safe, but the failed row is not reused.
- The key is scoped to its tenant (unique `(tenant_id,
  idempotency_key)`); the same key string in another tenant is a
  different key.
- A key already used for a *different* invoice is 409
  `IDEMPOTENCY_REPLAY_MISMATCH`.
- A replay returns the stored response with `replayed: true` and
  writes no second `invoice_posted` event.
- The key is never derived from the invoice total, the vendor, or
  any other mutable field.
- Posting rows are kept indefinitely. No retention rule exists yet;
  one must be set before the first real provider (a provider-side
  key may expire while ours does not).

## 7. Posting state transitions (implemented)

- Invoice: `matched` → `exception` → `approved` → `posted`;
  `rejected` is terminal. Correcting an approved invoice is
  refused (409 `INVOICE_TERMINAL`, P1) and rematching one is
  refused — the approval is a point-in-time decision.
- `erp_postings.status`: `posted` | `failed`. `failed` is not
  terminal for the invoice (it stays `approved` and can be
  retried). `voided` is a future value for providers that support
  cancelling a draft.

## 8. Synthetic integration fixtures (how to exercise this)

No real provider, no sandbox, no credentials. The contract is
exercised with the mock + monkeypatched failures:

- `apps/api/tests/integration/test_p1_reliability.py` — failure
  recording, same-key retry, permanent failure, fresh-key post,
  raise-after-insert, audit-chain intactness.
- `apps/api/tests/integration/test_erp_posting.py` — replay,
  mismatch, per-tenant scoping, second-post conflict, cross-tenant
  404, RLS invisibility, audit evidence.
- `apps/api/tests/integration/test_concurrency.py` — same-key race
  (one posts, one replays), different-key race (one posts, one
  409).
- To simulate a new failure class, monkeypatch
  `ap_invoice.integrations.erp.post_draft` to raise
  `ERPAdapterError(code, message, transient=...)` (see
  `_fail_then_delegate` in `test_p1_reliability.py`).

## 9. Provider-selection checklist (decision requirements)

No provider is selected until the founder approves a specific
customer + provider. The target must clear every bar — a miss on
any of the first four disqualifies it:

1. Documented API with a sandbox/test environment reachable
   without touching the customer's live books.
2. Idempotency support: the provider deduplicates on a
   caller-supplied key (confirmed in writing — docs or a test),
   or provides an equivalent safe mechanism. Without this, the
   provider is disqualified.
3. A draft (or equivalent not-yet-final) state for bills. No
   draft state, no integration. The adapter creates drafts only —
   never finalizes, never pays, never posts to a live ledger.
4. Credentials the customer can issue with draft-only scope
   (create drafts + read draft status only), revocable without
   vendor support. Stored as secrets outside the repo, scoped to
   that tenant, never in code, logs, reports, or commits.
5. `get_draft_status` (reconcile) + `health_check` (read-only
   probe, no customer financial data) implementable against the
   provider's API; timeouts agreed (proposed defaults: connect
   5 s, read 30 s per attempt — starting values, tuned per
   provider).
6. A named customer contact for mapping questions + sandbox draft
   confirmation, and test data (invoices, POs, vendors) for the
   sandbox.
7. Field mapping agreed (which of our fields go to which of
   theirs, including currency and tax treatment); PKR-only, no
   conversion, same as the approval rules.
8. Rollback/void procedure agreed (what happens to a draft created
   in error); data-retention and deletion expectations agreed.
9. Shadow mode first: sandbox drafts validated before any live
   posting; live posting is an explicit per-tenant switch.
10. Founder approval for that customer and that provider, recorded
    with the exact scope. No connection is attempted, tested, or
    "just tried out" before that.
