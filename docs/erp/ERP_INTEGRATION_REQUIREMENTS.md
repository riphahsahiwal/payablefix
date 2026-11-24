# ERP Integration Requirements — Founder's First-Customer Checklist

> **Status:** 2026-11-22, Final 24% workstream ERP, branch `work/24pct-erp`;
> updated 2026-11-23, Final 21% Phase 7, branch `work/21pct-p7-erp`.
> No real ERP is connected. The only adapter is the mock, which posts
> to our own database. Nothing in this document authorizes a real
> connection — that needs a founder decision for a specific customer
> and a specific provider, recorded with the exact scope. Use this
> checklist in vendor selection: a provider that fails a MUST item
> is disqualified; a provider that fails a SHOULD item needs a
> written workaround before selection.
>
> Verified behaviour in this document was read from the code and
> pinned by tests on this branch
> (`apps/api/tests/integration/test_erp_posting.py`,
> `test_p1_reliability.py`, `test_concurrency.py`,
> `test_erp_24pct.py`, `test_erp_p7.py`, and the posting re-check tests in
> `test_reliability.py`). Where a behaviour exists only for the mock,
> it says so. Do not quote mock behaviour as provider behaviour.
>
> Phase 7 changes (2026-11-23): the divergent replay state (§10.1)
> is CLOSED — a replay of a stored `posted` row now reconciles an
> invoice still `approved` (flips it to `posted` + writes the
> `invoice_posted` event, marked `"reconciled": true`, in the same
> transaction); a whitespace-only `Idempotency-Key` is now 400. New
> tests in `test_erp_p7.py`; `test_replay_of_stored_posted_row_does_not_call_adapter`
> now asserts the reconcile. Full detail:
> `docs/erp/PHASE7_ERP_VERIFICATION.md` (incl. the N-06 / O-1
> idempotency-key founder decision, FR-P7-01).

## 0. What exists today (mock only)

- Posting is draft-only: an approved invoice becomes a row in our
  own `erp_postings` table with a `MOCK-…` draft id. No request
  leaves the system, no money moves, no payment is executed.
- Approval is re-verified at posting time against the *current*
  total, currency, decider limit, segregation of duties, and
  rejected-exception state. A replay of an already-posted draft
  returns the stored draft without re-verification.
- Failed attempts are recorded (`erp_postings` status `failed` +
  `invoice_posting_failed` audit event); the invoice stays
  `approved`. Transient failures retry with the same key; permanent
  failures never re-call the adapter. There is no automatic
  in-request retry.
- Lock waits in the posting transaction are bounded
  (`lock_timeout` 10 s in the posting transaction, 5 s in the
  failure-recording connection); a timeout fails fast with 503
  `ERP_POSTING_LOCK_TIMEOUT` and records no failed attempt.
- The mock cannot time out, cannot produce a true unknown outcome
  (provider committed, response lost), and has no `void_draft`.
  `get_draft_status` (reconcile) and `health_check` exist on the
  mock (C-07) but answer from the mock's own store; a real adapter
  must implement them against the provider. Those are
  real-adapter requirements below, not implemented behaviour.

## 1. Provider selection — MUST (any miss disqualifies)

| # | Requirement | Why / how to verify |
|---|-------------|---------------------|
| 1.1 | Documented API with a sandbox/test environment reachable without touching the customer's live books. | Get sandbox credentials and a test company; create a draft there before any selection decision. |
| 1.2 | Idempotency: the provider deduplicates on a caller-supplied key, confirmed in writing (docs or a sandbox test). | Send the same key twice to the sandbox; assert one draft. Without this, a retried post can double-post. |
| 1.3 | A draft (or equivalent not-yet-final) state for bills. The adapter creates drafts only — never finalizes, never pays, never posts to a live ledger. | Confirm the API has a draft create endpoint and that finalization is a separate, human step in the provider. |
| 1.4 | Credentials the customer can issue with draft-only scope (create drafts + read draft status only), revocable without vendor support. | Customer issues the credential; verify in the sandbox that it cannot finalize/pay/delete. |
| 1.5 | `get_draft_status` (or equivalent) is implementable: given a draft id or our idempotency key, the provider answers exists / does not exist / unreachable. | Required for reconcile-before-retry (§4). A provider that cannot answer "did you commit this?" cannot be retried safely. |
| 1.6 | Founder approval for that customer and that provider, recorded with the exact scope (tenant, provider, draft-only). No connection is attempted, tested, or "just tried out" before that. | Written record; the per-tenant switch stays off until then. |

## 2. Provider selection — SHOULD

| # | Requirement |
|---|-------------|
| 2.1 | `health_check` implementable: a cheap read-only probe (auth + reachability) that creates, modifies, and reads no customer financial data. |
| 2.2 | `void_draft` supported, or a documented equivalent (delete/cancel a draft). If unsupported, the adapter must say so and the product must never pretend otherwise. |
| 2.3 | A named customer contact for mapping questions, sandbox draft confirmation, and test data (invoices, POs, vendors). |
| 2.4 | Field mapping agreed in writing: which of our fields go to which of theirs, including currency and tax treatment. PKR-only, no conversion — same as the approval rules. |
| 2.5 | Rollback/void procedure agreed (what happens to a draft created in error); data-retention and deletion expectations agreed. |
| 2.6 | Rate limits documented (requests/minute, burst, 429 behaviour, Retry-After header). |
| 2.7 | Webhook/event support for draft-status changes, if any — evaluated, not assumed; polling `get_draft_status` is the fallback. |

## 3. Idempotency keys

- [ ] Keys are client-generated random UUIDs, one per posting action; a retry reuses the stored key. The UI needs a "Retry posting" action that reuses the key instead of minting a fresh one (missing today — the UI mints a fresh UUID per click; a retry today is a fresh action, still safe but the failed row is not reused).
- [ ] Keys are scoped per tenant: unique `(tenant_id, idempotency_key)` in `erp_postings`; the same key string in another tenant is a different key.
- [ ] A key already used for a different invoice is 409 `IDEMPOTENCY_REPLAY_MISMATCH` — never silently apply one invoice's key to another.
- [ ] A replay returns the stored response with `replayed: true` and writes no second `invoice_posted` event.
- [ ] The key is never derived from the invoice total, the vendor, or any mutable field.
- [ ] Retention rule set before the first real provider: how long a key stays valid for replay, and which side wins if the provider-side key expires while ours does not. Posting rows are kept indefinitely today; no retention rule exists yet.
- [ ] Provider draft ids are provider-issued, never derived from our key (the mock's `MOCK-<sha256(key)>` draft id is mock-only and is the same across tenants for the same key string — acceptable for the mock, not a pattern for a real adapter).

## 4. Failure modes, reconciliation, and retry

- [ ] Failure classes are provider-independent: transient (timeout, connection error, provider 5xx / 429 — retryable with the same key) vs permanent (provider 4xx other than rate limiting, auth, validation — never re-attempted; a human fixes the cause first). Adapters signal failure by raising `ERPAdapterError(code, message, transient=…)`; any other exception is classified transient (`ERP_ADAPTER_ERROR`).
- [ ] **Reconcile before retry — the unknown-outcome rule.** A timeout after the provider may have committed is never blind-retried. First call `get_draft_status` with the same idempotency key: if the provider holds the draft, record it as a replay and stop; only if the provider holds nothing may the request be sent again, with the same key. The mock cannot produce this case (its insert lives in the posting transaction, so a raised adapter rolls it back); the service-level pre-check (an existing `posted` row replays without calling the adapter) is the mock's equivalent, pinned by `test_replay_of_stored_posted_row_does_not_call_adapter`.
- [ ] **Crash between database commit and external response.** Our `erp_postings` insert, invoice status flip, and `invoice_posted` audit event commit atomically in one transaction. If the response to the client is then lost, the client's retry with the same key replays the stored draft. **Phase 7 (2026-11-23): the divergent case is now closed locally** — if a `posted` row exists while the invoice is still `approved` (the real-adapter shape of provider-committed/local-not-committed), the replay flips the invoice to `posted` and writes the `invoice_posted` event (marked `"reconciled": true`) in the same transaction instead of returning "posted" while the invoice says "approved" (see `services/erp_posting.py::_reconcile_posted_invoice`, pinned by `test_erp_p7.py`). For a real adapter, the reconcile step above must also handle the case where the provider committed but our transaction did not: reconcile must record the provider-held draft, flip the invoice to `posted`, and write the audit event atomically — a replay must never return "posted" while the invoice row still says "approved".
- [ ] **No automatic in-request retry.** Retries are deliberate human actions reusing the stored key. A bounded automatic retry (at most 3 attempts per posting action including the first, exponential backoff with jitter, e.g. 1 s / 2 s / 4 s, transient only, same key) belongs in a future background worker that holds neither the invoice row lock nor a pooled request connection — that worker does not exist yet and is not authorized here. Holding the lock through backoff sleeps starves the 5-connection pool.
- [ ] A retry re-runs the full approval re-check (current total / currency / decider limit, segregation of duties, rejected exceptions) before touching the provider.
- [ ] A failed posting never changes the invoice status (it stays `approved`) and never writes a `posted` row. Every attempt writes an audit event (`invoice_posting_failed` with error code, transient flag, attempt count) in the same transaction as its `erp_postings` row, so the chain shows what was tried, not just what worked. If recording itself fails, the posting still fails with 502 — a failure to record never masks the failure (but then the attempt is visible only in the 502 response, not in the audit trail — see §9).
- [ ] Partial failures are visible: a failed row keeps `error`, `adapter_error_code`, `transient`/`permanent`, and an atomically incremented `attempts` count; concurrent failures on the same key cannot lose each other's count.
- [ ] Timeouts (starting values, tuned per provider): connect 5 s, read 30 s per attempt. A timeout is a transient failure in the unknown-outcome class, not proof of failure.

## 5. Timeouts and bounded waits (implemented for the mock path)

- [ ] Posting transaction: `lock_timeout` 10 s (invoice row `FOR UPDATE` + advisory lock). A timeout fails fast with 503 `ERP_POSTING_LOCK_TIMEOUT`; no failed row is recorded because no adapter attempt was made. Pinned by `test_post_fails_fast_when_invoice_row_locked` (RED before the fix: the post blocked >15 s; GREEN after: 503 in ~10 s, retry with the same key then posts).
- [ ] Failure-recording connection: `lock_timeout` 5 s on the `erp_postings` row lock, so recording can never hang the 502 response it follows.
- [ ] Pool borrow timeout is 30 s (5-connection pool); a lock timeout must stay well below it, and a real adapter's network timeouts must be bounded so a hung provider cannot hold a pooled connection indefinitely.
- [ ] No `statement_timeout` is set on the posting path today (open: add a bounded statement timeout as a follow-up once the slowest legitimate posting query is measured; a timeout mid-transaction must fail closed, not 500).

## 6. Lock ordering (deadlock prevention)

Verified by code reading + concurrency tests on this branch:

1. Posting locks the **invoice row** (`FOR UPDATE`) first, then takes the **advisory lock** on `(tenant, key)`, then inserts/updates the **`erp_postings` row**. It never locks exception rows (reads only).
2. Deciding locks **exception + invoice rows in one `FOR UPDATE` join** statement, so two decisions on different exceptions of the same invoice serialize on the invoice row (see §9, R1).
3. Field correction locks the **invoice row** first, then its lines — invoice-first, same as posting.
4. Failure recording runs on a **separate connection after the posting transaction has rolled back** — never inside it. Recording inside would deadlock: the failed row's `invoice_id` foreign key needs a `FOR KEY SHARE` lock on the invoice row the posting transaction holds `FOR UPDATE` (V1, 2026-11-22 — the pre-fix code hung the request forever; the fix is pinned by the prompt-completion timing tests in `test_erp_24pct.py`).
5. Any future adapter or worker must acquire locks in the same order (invoice → advisory → posting row) and must never record a failure from inside the posting transaction.

## 7. Data mapping

- [ ] Vendor: our vendor (name, tax id) → provider supplier/vendor record. Matching rule for existing vs new supplier agreed with the customer.
- [ ] Invoice header: invoice number, date, currency (PKR only), total — `Decimal`/`numeric` only, never floats, no conversion.
- [ ] Lines: SKU, quantity, unit price, amount, tax rate — mapped line by line; tax treatment (inclusive/exclusive) agreed.
- [ ] PO / GRN references: our matched PO and GRN numbers carried onto the draft where the provider supports references.
- [ ] Statuses: our `approved` → provider draft; our `posted` means "draft recorded with provider draft id" — it does not prove the provider still holds the draft (see reconciliation, §4).
- [ ] Rejected invoices are never posted; a rejected exception anywhere on the invoice blocks posting even if the invoice status says `approved`.

## 8. Auth, secrets, and tenant isolation

- [ ] Credentials are the customer's, issued per tenant, stored as secrets outside the repository, scoped to that tenant, never in code, logs, reports, or commits. No shared provider credential. Rotation/revocation procedure agreed.
- [ ] Least privilege: create drafts + read draft status only. No finalize, pay, delete, or modify-anything-else scope.
- [ ] Every posting query is tenant-scoped; `erp_postings` enforces FORCE RLS with a per-tenant policy (pinned: posted and failed rows are invisible across tenants).
- [ ] The service-role key is never used in browser code and never reaches an adapter.
- [ ] Never logged: document text, amounts, vendor data, tokens, credentials. Adapter error messages are truncated to 500 characters and must never contain document text or amounts.

## 9. Testing a real adapter must pass before live posting

- [ ] Sandbox: create a draft, replay the same key (one draft), mismatch key → 409, cross-tenant key isolation, second post with a new key → 409, adapter timeout → transient + recorded + retryable, permanent failure → never re-called, lost response → reconcile returns the stored draft, crash between commit and response → retry replays.
- [ ] Shadow mode first: sandbox drafts validated (field mapping, draft shape, idempotency on real provider responses) before any live posting; live posting is an explicit per-tenant switch, off by default.
- [ ] Concurrency: same-key race (one posts, one replays), different-key race (one posts, one 409), concurrent failures on one key (attempts counted, no deadlock), lock-contention timeout (503, retryable).
- [ ] Audit: hash chain verifies intact after success, failure, replay, and retry sequences; failed-before-posted ordering holds.
- [ ] Contract tests for the new adapter module under `integrations/`, following the mock's contract (`docs/erp/ADAPTER_CONTRACT.md`, `docs/erp/CONTRACT_TEST_PLAN.md`). The service layer (`services/erp_posting.py`) must not change to accommodate a provider; swapping providers means adding one module under `integrations/` and one entry in per-tenant configuration.
- [ ] CSV export remains the fallback for customers without an ERP API: a re-exported file must be reconciled by invoice number on the customer's side.

## 10. Known gaps / open items (not blockers for the mock, blockers for a real adapter)

1. **Divergent replay state (synthetic only) — CLOSED Phase 7 (2026-11-23, `work/21pct-p7-erp`).** If a `posted` row exists while the invoice is still `approved` — impossible through the mock flow (same transaction), producible only out-of-band — a replay now flips the invoice to `posted` and writes the `invoice_posted` event (`"reconciled": true`) in the same transaction. Restricted to status `approved`; a `posted` invoice replays unchanged and other statuses are left for an operator. Pinned by `test_erp_p7.py` (`test_replay_of_divergent_posted_row_reconciles_invoice_status`, `test_adapter_level_replay_also_reconciles_invoice_status`) and the updated `test_replay_of_stored_posted_row_does_not_call_adapter`.
2. **Failed-record loss.** If `record_posting_failure` itself fails (e.g. its 5 s lock timeout fires), the attempt is visible only in the 502 response; no audit event exists. A real adapter's operator runbook must treat an unrecorded 502 as "unknown — reconcile before retry".
3. **No statement_timeout on the posting path** (§5).
4. **No "Retry posting" UI action** reusing the stored key (§3).
5. **No retention rule for posting rows / idempotency keys** (§3).
6. **No circuit breaker.** The design doc's circuit-breaker claim is not implemented anywhere in `apps/api/src/`; a real adapter needs one (provider repeatedly failing → stop calling it for a cooldown period) before live use.
7. **No background retry worker** (§4) — retries are human actions today.
8. **No scheduled reconciliation** — reconciliation runs on demand from the invoice page; a schedule is agreed with the customer once a provider is live.
9. **Mock draft ids are derived from the key** (§3) — provider draft ids must be provider-issued.
10. **R1/R2/R3/R4/R5** (prior program findings): R1 has live evidence it does not reproduce — the concurrent decide probe in `test_erp_24pct.py` (5 rounds, approve + reject concurrently) ends `rejected` every time, and the posting re-check refuses an approved invoice with a rejected exception even if that state ever occurred. R2 (upload reads whole file before size check), R3 (5-connection pool starvation — demonstrated in the prior program; the posting lock_timeout bounds one R3-adjacent hang but does not fix pool starvation), R4 (422 envelope), R5 (`render.yaml` unvalidated) are outside the ERP posting path and remain open for their owners.
