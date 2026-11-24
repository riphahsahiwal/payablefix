# Phase 7 — Mock ERP Safeguards Verification (Final 21%)

> **Branch:** `work/21pct-p7-erp` (from Candidate A `d17a9c7`).
> **Scope:** mock ERP only. No real ERP is connected, and nothing in
> this document authorizes one. Synthetic data only.
> **Status:** VERIFIED — see the table. Run logs:
> `~/workspace/21pct-final-logs/p7/` (`erp-p7-green3.log` for the
> focused run, `full-api.log` for the full suite).

## 1. Verification table (reproduced, not trusted)

New tests: `apps/api/tests/integration/test_erp_p7.py` (7 tests).
Pre-existing suites re-run for the baseline:
`test_erp_posting.py`, `test_erp_24pct.py`,
`test_erp_adapter_c07.py`, `test_p1_reliability.py` — **31 passed**
before any change. Focused GREEN run after the fix:
**16 passed** (`test_erp_p7.py` 7/7 + `test_erp_24pct.py` 9/9).
Full API suite on this branch: **470 passed, 2 skipped, 0 failed**
(25:52; `full-api.log`) — baseline on `d17a9c7` was 463 passed,
2 skipped, so +7 is exactly the 7 new Phase 7 tests.

| # | Safeguard | Verified? | Tests | Evidence |
|---|-----------|-----------|-------|----------|
| 1 | Deadlock prevention, concurrent postings of different invoices | YES | `test_concurrent_posts_different_invoices_both_post_no_deadlock` | 16-passed run; both 200, 2 rows, audit chain intact |
| 2 | Deadlock prevention, concurrent post + decision, same invoice | YES | `test_concurrent_post_and_decision_same_invoice_no_deadlock` | 16-passed run; serializes, ≤1 posting, consistent final state |
| 3 | Lock acquisition order (invoice → advisory → posting row; decide locks exception + invoice in one join; posting never locks exception rows) | YES (code reading + tests 1–2) | — (order is a code property; the races above are the executable check) | `services/erp_posting.py`, `services/exceptions.py` `decide_exception`, `services/repo.py` `get_invoice_with_lines` |
| 4 | Lock timeouts (10 s posting txn, 5 s failure recording) → 503 `ERP_POSTING_LOCK_TIMEOUT`, no failed row | YES (pre-existing) | `test_post_fails_fast_when_invoice_row_locked` (`test_erp_24pct.py`) | Baseline run: 31 passed |
| 5 | Failed-post recording: durable `failed` row + `invoice_posting_failed` audit event, queryable by `(tenant_id, idempotency_key)`, invoice stays `approved`, no automatic repeat financial action | YES | `test_failed_post_record_is_queryable_by_key` (+ pre-existing `test_failed_post_records_failed_attempt_and_keeps_invoice_approved`) | 16-passed run; row carries error code, transient flag, attempts=1 |
| 6 | Retry semantics: transient retries with same key (approval re-check re-run); permanent never re-calls adapter; no automatic in-request retry | YES (pre-existing) | `test_retry_after_transient_failure_posts_with_same_key`, `test_permanent_failure_is_not_retried`, `test_repeated_transient_failures_increment_attempts_and_sequence_audit` | Baseline run: 31 passed; contract §4 |
| 7 | Idempotency: same key twice → one posting, second is a safe replay, no second audit event | YES (pre-existing) | `test_post_replay_returns_stored_draft`, `test_concurrent_same_key_erp_post_one_posting`, `test_replay_writes_no_second_post_event` | Baseline run: 31 passed |
| 8 | Ambiguous response / crash between DB commit and external response: reconcile-before-retry | YES — gap found + fixed (see §2.1) | `test_adapter_raise_after_insert_retries_to_posted` (pre-existing); new `test_replay_of_divergent_posted_row_reconciles_invoice_status`, `test_adapter_level_replay_also_reconciles_invoice_status` | RED before fix (invoice stayed `approved`, 0 events); GREEN after (16-passed run) |
| 9 | Duplicate posting prevention (same invoice, different key → 409; same key, different invoice → 409; cross-tenant isolation) | YES (pre-existing) | `test_second_post_with_new_key_is_409_conflict`, `test_same_key_different_invoice_is_409`, `test_key_reuse_across_tenants_is_isolated` | Baseline run: 31 passed |
| 10 | Posting audit events: correct sequencing (failed-before-posted), same-transaction with the state change | YES (pre-existing) | `test_repeated_transient_failures_increment_attempts_and_sequence_audit`, `test_successful_post_writes_invoice_posted_event` | Baseline run: 31 passed |
| 11 | Tenant enforcement (RLS on posted + failed rows) | YES (pre-existing) | `test_posting_row_is_invisible_across_tenants`, `test_failed_posting_row_is_invisible_across_tenants` | Baseline run: 31 passed |
| 12 | Approval re-check at posting time (SoD, approval record, no rejected exception, decider membership, F1 guards) | YES (pre-existing) | `test_erp_posting.py` re-check tests + `test_post_refused_when_invoice_approved_despite_rejected_exception` | Baseline run: 31 passed |
| 13 | Rollback behaviour on failure (invoice stays `approved`, no `posted` row, attempt recorded on a separate connection) | YES (pre-existing) | `test_failed_post_completes_promptly_deadlock_fix`, `test_failed_post_records_failed_attempt_and_keeps_invoice_approved` | Baseline run: 31 passed |
| 14 | Whitespace-only `Idempotency-Key` rejected (400) | YES — gap found + fixed (see §2.2) | `test_whitespace_only_idempotency_key_is_400` | RED before fix (posting created under `"   "`); GREEN after (16-passed run) |

## 2. What was found and fixed

### 2.1 Divergent replay state — FIXED (was §10.1 open gap)

**Finding.** If a `posted` row existed while the invoice was still
`approved` — impossible through the mock flow (one transaction),
producible out-of-band, and the exact shape of a real adapter's
crash-between-provider-commit-and-local-commit — `post_invoice`
returned the stored draft as a replay but left the invoice
`approved` and wrote no `invoice_posted` event. The API answered
"posted" while the invoice row said "approved". The old behaviour
was pinned by `test_replay_of_stored_posted_row_does_not_call_adapter`
(asserting zero audit events); that test is updated to assert the
reconcile.

**Fix (provider-independent, no new financial assumption).** When a
replay serves a stored `posted` row and the invoice is still
`approved`, the same transaction flips the invoice to `posted` and
writes the `invoice_posted` audit event (payload carries
`"reconciled": true` plus the same posting-time figures as a fresh
post), then returns the replay. No adapter call is made; no
re-verification is run — the financial action already happened, the
flip only completes its local record. Restricted to status
`approved`: a `posted` invoice replays unchanged (no second event),
and any other status (e.g. `rejected`) is left untouched for an
operator — flipping those would invent a posting outcome for an
invoice the business never approved for posting.

**Tests.** `test_replay_of_divergent_posted_row_reconciles_invoice_status`
(out-of-band row, pre-check path),
`test_adapter_level_replay_also_reconciles_invoice_status`
(row appears between pre-check and adapter call),
`test_replay_of_posted_row_on_posted_invoice_writes_no_second_event`
(guard).

### 2.2 Whitespace-only idempotency key — FIXED

**Finding.** The post route checked `if not idempotency_key`, so a
header of `"   "` was accepted as a key and a posting was created
under it.

**Fix.** The route now rejects blank/whitespace-only keys with 400
`VALIDATION_ERROR`, same code as a missing key. No length cap was
added: the column is `text`, there is no overflow risk, and an
invented cap could reject a future provider's longer keys — key
format policy is a founder decision (§4).

**Tests.** `test_whitespace_only_idempotency_key_is_400`.

### 2.3 `get_draft_status` is defined but never called by production code

`integrations/erp.py::get_draft_status` (C-07) is exercised by
`test_erp_adapter_c07.py` but no service path calls it. For the
mock this is correct, not a bug: the mock's store IS the draft
record, so the service-level pre-check (an existing `posted` row
replays without calling the adapter) is the reconcile, and a
provider commit the mock never made cannot be discovered by
querying the mock. Wiring a call that can never trigger would be
dead code. For a real adapter, calling `get_draft_status` before
retrying an unknown outcome is a selection criterion
(`ADAPTER_CONTRACT.md` §5, checklist §4) — the adapter must
implement it against the provider, and the service must call it
before re-sending. Deliberately left unwired for the mock; recorded
here so a real-adapter implementation does not assume the service
already reconciles.

## 3. Idempotency-key persistence — options (N-06 / O-1)

**Current state (verified in code).** Keys are ALREADY persisted:
`public.erp_postings` has `unique (tenant_id, idempotency_key)` and
stores the full result payload in `response` (`posted`/`failed`,
`draft_id`, error code, transient flag, attempt count). A replay
returns the stored response; a `failed` row is updated in place to
`posted` on a successful retry — exactly one row per key, ever.
Keys are client-generated (the web UI mints a fresh random UUID per
click, `apps/web/lib/api.ts::newIdempotencyKey`); the API requires
the `Idempotency-Key` header (400 if missing/blank after §2.2).
There is NO separate key table, no server-side key generation, and
no retention/expiry rule. What is missing is therefore not storage
but policy: how long a key stays replayable, what happens when a
provider-side key expires while ours does not, and how a retry
reuses the stored key from the UI.

### Option A — Keep keys in `erp_postings` (status quo, recommended)

- **Data model:** no change. The posting row IS the key record:
  unique `(tenant_id, idempotency_key)`, result payload in
  `response`, `status` posted/failed.
- **Crash/duplicate/retry:** crash after commit → retry with the
  same key replays the stored row (§2.1 closes the divergent case);
  duplicate concurrent posts serialize on the invoice row lock +
  advisory lock + `ON CONFLICT DO NOTHING`; retry after a transient
  failure updates the same row to `posted`; permanent failure blocks
  re-attempt with the same key (fresh key required).
- **Failure cases:** a key used for a different invoice is 409
  `IDEMPOTENCY_REPLAY_MISMATCH`; a provider-side key expiry (real
  adapter) has no local answer yet — needs the retention decision
  (§4). Keys live as long as posting rows (indefinite today).
- **Cost:** $0, no migration, no code.

### Option B — Dedicated `idempotency_keys` table (unique key + result payload + expiry)

- **Data model:** new table, e.g. `(tenant_id, key, scope,
  request_hash, response, status, expires_at)`, unique
  `(tenant_id, key)`; `erp_postings` references it or the service
  checks the key table before the adapter call. Needs a migration,
  RLS + test, and conftest migration-list updates (see `AGENTS.md`
  gotcha: the integration conftest hardcodes the migration list).
- **Crash/duplicate/retry:** same guarantees as A for posting, plus
  (a) keys can be scoped to operations other than posting (decisions
  already have their own replay via `approvals`; uploads via file
  hash), (b) `expires_at` gives a principled replay window, (c)
  `request_hash` can detect a key reused with a different payload.
- **Failure cases:** two sources of truth (key table vs posting
  row) can diverge — e.g. key row committed, posting row rolled
  back — so every write must be in one transaction or the key table
  must be the only writer; adds a join to every posting path and a
  new retention job. Buys nothing for the mock, where the only
  idempotent operation is posting and the posting row already is
  the record.
- **Cost:** $0 (local work only) but a migration + RLS + tests +
  a retention/expiry job to design; real benefit only arrives with
  a second idempotent operation or a provider key-expiry rule.

### Option C — No persistence; client-held keys only

- **Data model:** no server record; the client keeps the key and
  re-sends it; the server deduplicates only within a short
  in-memory window (or not at all).
- **Crash/duplicate/retry:** a client that loses the key (browser
  crash, new device, lost response with no stored key) cannot
  replay — it must mint a fresh key, and the server cannot tell a
  retry from a fresh action. Duplicate posting prevention then
  depends entirely on the invoice-status gate (second post with a
  new key is 409 once the invoice is `posted`) — which fails in
  exactly the ambiguous case (provider committed, local invoice
  still `approved`), where a fresh key would double-post. This
  option is unsafe for any financial posting and is rejected.
- **Cost:** $0, but removes the safety the current system already
  has. Not viable.

### Recommendation

**Option A (status quo) as the default.** The key is already
persisted with its result in `erp_postings`; no new table is
justified while posting is the only idempotent operation and the
mock is the only adapter. Adopt Option B only if/when a founder
decision (a) sets a replay/retention window a table must enforce,
or (b) a second idempotent operation needs shared key storage, or
(c) a real provider's key-expiry semantics require `expires_at`.
**Implement nothing new for storage in this phase** — the correct
answer is "decide first, implement after" for the policy bits
(retention window, provider expiry, UI retry reusing the stored
key). The two code changes in §2 are the provider-independent
parts that were safe to implement now.

## 4. Founder decision — idempotency-key retention & retry policy (N-06 / O-1)

> **For the register (`FOUNDER_DECISION_REGISTER.md`). Lift verbatim.**

**Question.** How long should an idempotency key stay replayable,
what happens when a real provider's key expires while ours does
not, and how does a retry reuse the stored key — for ERP posting
(and, by extension, any future idempotent operation)?

**Background.** Keys are already persisted in `erp_postings`
(unique `(tenant_id, idempotency_key)` + stored result payload);
a replay returns the stored draft and never double-posts. No
retention or expiry rule exists: posting rows (and therefore keys)
are kept indefinitely. The web UI mints a fresh random UUID per
click and has no "Retry posting" action that reuses the stored key,
so a UI retry today is a fresh key (safe, but the failed row is not
reused). The mock's draft ids are derived from the key
(`MOCK-<sha256(key)>`); a real adapter must use provider-issued ids.

**Options.**
1. **(Recommended) Keep keys in `erp_postings`, add policy only:**
   keys replayable indefinitely until a retention rule is set;
   no new table. Add a "Retry posting" UI action that reuses the
   stored key. Cost $0.
2. **Dedicated `idempotency_keys` table with `expires_at`:**
   keys replayable for a fixed window (e.g. 30/90 days, to be
   named in the decision), then expired; a replay after expiry is
   refused and the operator posts with a fresh key after
   reconciling via `get_draft_status`. Needs a migration, RLS,
   tests, and an expiry/retention job. Cost $0 (local work).
3. **Client-held keys only (no server persistence):** rejected —
   a lost key cannot be replayed and the ambiguous
   provider-committed/local-not-committed case can double-post.

**Tradeoffs.** Option 1 is the smallest safe step: it keeps the
guarantee already verified (one row per key, replay never
double-posts) and defers the expiry question until a real provider
is chosen, when the provider's own key lifetime is known. Its risk
is unbounded retention: keys accumulate forever, and a provider
that expires keys earlier than we do could accept a "fresh" post
we believe is a replay. Option 2 bounds retention and gives the
operator a clean rule, but adds a second source of truth that can
diverge from the posting row, and its window cannot be chosen
sensibly until a provider is selected.

**Recommendation.** Option 1 now; revisit Option 2 when a specific
customer + provider is selected, with the window set from that
provider's documented key lifetime.

**Consequences of deciding.** Option 1: engineering adds the UI
"Retry posting" action (reuses the stored key) and records the
retention question as open for the first real provider; no
migration. Option 2: engineering builds the table + migration +
RLS + expiry handling before any real posting. Deciding neither
leaves the UI retry gap and indefinite retention open — both are
recorded as known gaps, not blockers for the mock.

**Exact approval wording (reply with one line).**
`FR-P7-01: approve Option 1 — keys stay in erp_postings, no new table; add UI Retry-posting action reusing the stored key; retention window decided at first real provider selection.`

## 5. Deliberately left unimplemented

- **`get_draft_status` wiring in the service retry path** (§2.3):
  correct for the mock to leave unwired; a real adapter must
  implement it against the provider and the service must call it
  before re-sending an unknown outcome.
- **No automatic in-request retry / background retry worker:**
  holding the invoice row lock + a pooled connection through
  backoff sleeps starves the 5-connection pool (contract §4). A
  worker is a separate, unauthorized piece of work.
- **No circuit breaker:** claimed in the design doc, implemented
  nowhere; a real adapter needs one before live use.
- **No `statement_timeout` on the posting path:** open follow-up
  once the slowest legitimate posting query is measured.
- **No "Retry posting" UI action:** frontend work; the API already
  supports same-key retry. Covered by the founder decision (§4).
- **No retention rule for posting rows / keys:** founder decision
  (§4). Posting rows are kept indefinitely today.
- **No key length cap:** an invented cap could reject a future
  provider's keys; only blank keys are rejected (§2.2). The same
  blank-key pattern also exists on the decision endpoint
  (`api/exceptions.py`) — out of this phase's ERP scope, noted
  for the owner.
- **No `void_draft`, no scheduled reconciliation, no provider
  selection:** all require a specific customer + provider and a
  founder decision; none is authorized here.
- **Mock draft ids derived from the key:** mock-only; a real
  adapter must use provider-issued ids.
