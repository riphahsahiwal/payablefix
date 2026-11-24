# ERP Mock-Adapter Contract Test Plan

> **Status 2026-11-22 (P1 workstream, branch `work/27pct-p1-reliability`):**
> this plan was copied in from branch `docs/erp-design`. Items marked
> IMPLEMENTED below are pinned by tests on this branch
> (`apps/api/tests/integration/test_p1_reliability.py` unless noted).
> Still open: the §4 timeout tests (the mock makes no network call
> and cannot time out — a real adapter timeout is needed first) and
> in-request automatic retries (§5 — deliberately NOT implemented;
> see `docs/erp/ADAPTER_CONTRACT.md` §4 for why, and how the plan's
> "3 attempts" test maps to human retries instead).

This is a plan, not implemented tests. The tests will be written
after branch `fix/matching-reliability` merges, against the merged
code — several of them pin behavior that only exists on that branch
(the posting-time approval re-check, the CSV cap). Do not write
these tests against `main` (`f2ced52`) and expect them to pass.

Existing coverage (already in the suite — do not duplicate it):

- `test_concurrency.py::test_concurrent_same_key_erp_post_one_posting`
  — two simultaneous posts with the same key produce one posting.
- `test_concurrency.py::test_concurrent_posts_different_keys_both_rejected_after_first`
  — two simultaneous posts with different keys: the first posts,
  the second is refused.
- `test_invoice_flow.py::test_decision_flow_approve_and_post` —
  approve then post, happy path.
- `test_security.py::test_viewer_cannot_post_to_erp_403` and
  `test_clerk_cannot_post_to_erp_403` — only approver roles may post.
- On `fix/matching-reliability` (8 tests, already written there):
  posting-time re-check — total corrected above the limit, currency
  changed to USD, decider limit lowered, NULL total, zero total,
  poster-is-uploader, poster-is-last-editor, and the happy path.
  Those tests stay on that branch; this plan does not rewrite them.

## 1. Idempotency replay

- `test_post_replay_returns_stored_draft`
  Post once, post again with the same key. Assert: second response
  has `replayed: true`, the same `draft_id`, still exactly one
  `erp_postings` row, the invoice is still `posted`, and no second
  `invoice_posted` audit event was written.
- `test_post_replay_after_restart_keeps_one_draft`
  Same as above, but the second post happens after a fresh request
  (new connection). Assert the same stored result is returned —
  idempotency must survive the request boundary, not just live in
  memory.
- `test_missing_idempotency_key_is_400`
  Post without the `Idempotency-Key` header. Assert 400
  `VALIDATION_ERROR` and no `erp_postings` row.

## 2. Mismatch (409)

- `test_same_key_different_invoice_is_409`
  Post invoice A with key K, then post invoice B with key K.
  Assert 409 `IDEMPOTENCY_REPLAY_MISMATCH`, invoice B is not
  posted, and no `erp_postings` row exists for (tenant, K, B).
- `test_key_reuse_across_tenants_is_isolated`
  Post invoice A in tenant 1 with key K, then post an invoice in
  tenant 2 with the same key K. Assert the tenant-2 post succeeds
  (keys are scoped per tenant) and tenant 1's row is untouched.

## 3. Duplicate-posting prevention

- `test_second_post_with_new_key_is_409_conflict`
  Post invoice A (key K1, now `posted`), then post invoice A again
  with a fresh key K2. Assert 409 `CONFLICT` — the status gate,
  not the key, refuses it — and still exactly one posting row.
- `test_concurrent_posts_same_invoice_different_keys_one_wins`
  Two simultaneous posts on the same invoice with different keys.
  Assert exactly one succeeds, the other is 409, and exactly one
  `erp_postings` row exists. (The same-key race is already covered;
  this is the different-key race on one invoice.)
- `test_failed_post_leaves_no_posted_row`
  Force the adapter to fail (monkeypatched mock raising). Assert:
  no `erp_postings` row with status `posted`, the invoice is still
  `approved`, and a failed attempt is recorded (see §7 — this
  test is written only once failed-attempt recording exists).
  **IMPLEMENTED 2026-11-22** as
  `test_p1_reliability.py::test_failed_post_records_failed_attempt_and_keeps_invoice_approved`.

## 4. Timeout

- `test_adapter_timeout_is_transient_not_posted`
  Monkeypatch the adapter to sleep past the timeout. Assert the
  request fails with a timeout error (not a 500), the invoice is
  still `approved`, and no `posted` row exists. This test is
  written only once a real adapter timeout exists — the mock
  makes no network call and cannot time out.
- `test_timeout_after_commit_reconciles_before_retry`
  Adapter commits but the response is lost (monkeypatched to raise
  after inserting). Assert a retry with the same key returns the
  stored draft as a replay instead of creating a second draft.
  (This is the "unknown outcome" class in the design doc, §4.)

## 5. Retry bounds

- `test_transient_failure_retries_at_most_three_times`
  Adapter fails transiently twice, then succeeds. Assert the post
  eventually succeeds and the adapter was called exactly 3 times,
  all with the same idempotency key.
  **PARTLY IMPLEMENTED 2026-11-22:** the three attempts are human
  retries (three POSTs, same key), not an in-request automatic
  retry loop — see `ADAPTER_CONTRACT.md` §4 for why no automatic
  loop exists. `test_retry_after_transient_failure_posts_with_same_key`
  pins the one-failure-then-success case (adapter called twice,
  same key); the twice-then-success case is the same path with one
  more failure and is not duplicated.
- `test_permanent_failure_is_not_retried`
  Adapter fails permanently (provider 4xx). Assert the adapter was
  called exactly once and the error is surfaced to the user.
  **IMPLEMENTED 2026-11-22** as
  `test_p1_reliability.py::test_permanent_failure_is_not_retried`.
- `test_no_retry_without_idempotency_key`
  A request with no key fails before any adapter call. Assert the
  adapter was never called (no automatic retry on a non-idempotent
  request).

## 6. Tenant isolation

- `test_post_other_tenants_invoice_is_404`
  Post an invoice belonging to another tenant (same key, valid
  approver in this tenant). Assert 404 and no posting row.
- `test_posting_row_is_invisible_across_tenants`
  Post in tenant 1, then read `erp_postings` as tenant 2's app
  role. Assert zero rows visible (RLS), matching the existing RLS
  test style.

## 7. Audit evidence

- `test_successful_post_writes_invoice_posted_event`
  Post once. Assert one `invoice_posted` audit event in the same
  transaction, carrying `draft_id` and `adapter: "mock"`, and the
  hash chain still verifies.
- `test_replay_writes_no_second_post_event`
  Post twice with the same key. Assert exactly one
  `invoice_posted` event total.
- `test_failed_post_writes_failed_attempt_event`
  Force the adapter to fail. Assert an `invoice_post_failed` (or
  equivalent) audit event exists with the error, and the chain
  still verifies. Written only once failed-attempt events exist.
  **IMPLEMENTED 2026-11-22** as
  `test_p1_reliability.py::test_failed_post_records_failed_attempt_and_keeps_invoice_approved`
  (event is `invoice_posting_failed`) and
  `test_retry_after_transient_failure_posts_with_same_key`
  (chain verified intact after failure + retry).
- `test_post_by_non_approver_is_rejected_and_not_audited_as_post`
  Post as clerk. Assert 403 and no `invoice_posted` event (the
  rejection itself may be logged by the access log, but it must
  not appear as a posting).

## Ordering and ownership

Write these after `fix/matching-reliability` merges, in
`apps/api/tests/integration/test_erp_posting.py` (new file — no
dedicated posting test file exists today; the current posting
tests live in `test_concurrency.py`, `test_invoice_flow.py`, and
`test_security.py`). Run them with the full API suite; the
integration suite shares one test database, so they run serially
with the rest of the suite, never in parallel with another API
run.
