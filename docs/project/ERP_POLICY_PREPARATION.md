# ERP Policy Preparation — PayableFix (FR-40 workstream ERP, Phases 10–12)

> **Program:** PayableFix SECURITY-FIRST FINAL COMPLETION (founder master
> directive 2026-11-23 20:28 PKT). **Workstream:** ERP (Phases 10 + 11 + 12).
> **Branch:** `work/fr40-erp`, **base:** `work/preflight-gate-g` @ `60e6e4e`
> (tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`), verified by this worker
> before any work. Main untouched @ `23d622d`.
> **Scope:** mock ERP only. No real ERP is connected, no automatic posting
> retry worker was built, no financial action was taken, no hosted change
> was made, $0 spent. Synthetic data only.
> **Status of this document:** SUPERSEDES `docs/erp/PHASE12_ERP_POLICY.md`
> (preflight-erp @ `995f9f9`, carried into the docs line by Wave 4
> `caffa78`). That document is NOT on this branch — the code line
> `60e6e4e` never contained it — so there is no second active ERP policy
> doc on this branch. Where this document changes or corrects the
> preflight doc, the change is listed in §9 with its reason. The
> preflight doc remains the evidence for the `ae0e757` tree; this
> document is the authority for `60e6e4e` and for the FR-30/FR-31
> decisions as they now stand.
> **Method:** every safeguard below was re-verified against the actual
> code on `60e6e4e` by code reading plus a fresh focused test run (§1).
> Line citations are to `60e6e4e` unless stated otherwise.
> **Evidence logs:** `~/workspace/fr40-final-logs/erp/` (numbered).

## 1. Focused test evidence (fresh, on `60e6e4e`)

Command (under `flock ~/workspace/fr40-test-lock`, `PYTHONPATH=src`,
`TMPDIR` under the worktree, symlinked `.env` / `.venv` /
`node_modules` from the main checkout):

```text
.venv/bin/python -m pytest -q \
  tests/integration/test_erp_p7.py \
  tests/integration/test_erp_posting.py \
  tests/integration/test_erp_24pct.py \
  tests/integration/test_erp_adapter_c07.py \
  tests/integration/test_p1_reliability.py \
  tests/integration/test_concurrency.py
```

Result: **46 passed, 0 failed, 89 warnings in 1123.58s (0:18:43),
PYTEST_EXIT=0** — clean re-run on the recovered cluster, log
`~/workspace/fr40-final-logs/erp/03-focused-erp.log`. The total
matches the preflight §12 per-file tally exactly (7 + 11 + 9 + 4 +
7 + 8 = 46: `test_erp_p7.py` 7, `test_erp_posting.py` 11,
`test_erp_24pct.py` 9, `test_erp_adapter_c07.py` 4,
`test_p1_reliability.py` 7, `test_concurrency.py` 8). The run was
serialized through `flock ~/workspace/fr40-test-lock` behind two
sibling FR-40 batches (the "fin" batch finished 169 passed in
1:12:17 before this run acquired the lock); the 18:43 duration
reflects VM contention, not test slowness. Warnings are
environmental only: `PytestDeprecationWarning`
(`asyncio_default_fixture_loop_scope` unset, pre-existing config
noise) and `InsecureKeyLengthWarning` (25-byte test HMAC key,
test-env only). No FAILED/ERROR lines in the log. This run is the
evidence for §2's "PASS" verdicts in this document.

Incident during this workstream: a VM/service restart at ~20:37 PKT
(15:37 UTC) SIGTERM-killed the first queued run (log
`03-focused-erp.log` was still 0 bytes — the run had not started;
it was waiting on the test lock held by a sibling FR-40 workstream)
and wiped the PostgreSQL binaries + `postgres` user again. Cluster
recovery per `~/AGENTS.md` is COMPLETE (see §10 for the full
record): the project cluster is up on 5432 and `check_test_env`
reports READY for both `ap_invoice_dev` and `ap_invoice_test` as
`ap_invoice_app`. The §1 run above is the clean re-run on the
recovered cluster.

## 2. Per-safeguard verification table (`60e6e4e`)

All 14 P7 safeguards re-verified on `60e6e4e`, plus the §12 extras
(key reuse, replay semantics, lock ordering, statement timeouts,
audit sequencing, ambiguous results). "P7" = verified by P7 and
re-confirmed here by the passing test on this tree; "§12" = check
first added by the preflight §12 workstream, re-confirmed here.

| # | Safeguard | Verdict | Test evidence (46-run) / code location on `60e6e4e` |
|---|-----------|---------|------------------------------------------------------|
| 1 | Deadlock prevention, concurrent posts of different invoices | PASS | `test_concurrent_posts_different_invoices_both_post_no_deadlock` (P7 file); both post, no deadlock |
| 2 | Deadlock prevention, concurrent post + decision, same invoice | PASS | `test_concurrent_post_and_decision_same_invoice_no_deadlock` (P7 file); serializes, ≤1 posting |
| 3 | Lock acquisition order: posting locks invoice row `FOR UPDATE` first, then the per-key advisory lock inside `post_draft`, then the posting row; decide locks exception + invoice in one join `FOR UPDATE`; posting never locks exception rows | PASS (code reading + tests 1–2 as the executable check) | `services/erp_posting.py:436` (`lock_timeout` set before the invoice lock), `services/repo.py:277` (`FOR UPDATE`), `integrations/erp.py:150` (`pg_advisory_xact_lock(hashtext(...))`), `services/exceptions.py:164` (join `FOR UPDATE`). No cycle exists: the only row both paths lock is the invoice row, and neither path takes the other's lock while holding it |
| 4 | Lock timeouts: 10 s posting txn, 5 s failure recording → 503 `ERP_POSTING_LOCK_TIMEOUT`, no failed row recorded | PASS | `test_post_fails_fast_when_invoice_row_locked` (`test_erp_24pct.py`); `_LOCK_TIMEOUT = "10s"`, `_RECORD_LOCK_TIMEOUT = "5s"` (`erp_posting.py:71–72`) |
| 5 | Failed-post recording: durable `failed` row + `invoice_posting_failed` audit event, queryable by `(tenant_id, idempotency_key)`, invoice stays `approved`, no automatic repeat financial action | PASS | `test_failed_post_record_is_queryable_by_key` (P7 file) + `test_failed_post_records_failed_attempt_and_keeps_invoice_approved`; `record_posting_failure` (`erp_posting.py:245`) runs on its own connection after the posting txn rolls back — recording inside the txn would deadlock on the invoice row lock (module docstring). Route calls it at `api/invoices.py:385`, after the rollback |
| 6 | Retry safety: transient retries with the same key (approval re-check re-run); permanent failures never re-call the adapter; no automatic in-request retry | PASS | `test_retry_after_transient_failure_posts_with_same_key`, `test_permanent_failure_is_not_retried`, `test_repeated_transient_failures_increment_attempts_and_sequence_audit`; contract §4 |
| 7 | Idempotency: same key twice → one posting, second is a safe replay, no second `invoice_posted` event | PASS | `test_post_replay_returns_stored_draft`, `test_concurrent_same_key_erp_post_one_posting`, `test_replay_writes_no_second_post_event` |
| 8 | Ambiguous response / crash between DB commit and external response: reconcile-before-retry | PASS for the mock; OPEN as policy for a real provider (§7) | `test_adapter_raise_after_insert_retries_to_posted`; `_reconcile_posted_invoice` (`erp_posting.py:354`, called at `:467` and `:563`) flips a still-`approved` invoice + writes the event (`"reconciled": true`) when a stored `posted` row is replayed. The mock cannot produce a true unknown outcome (its insert lives in the same txn), so the real-provider case is a selection/policy question, not a tested behaviour |
| 9 | Duplicate posting prevention: same invoice + different key → 409; same key + different invoice → 409; cross-tenant isolation | PASS | `test_second_post_with_new_key_is_409_conflict`, `test_same_key_different_invoice_is_409`, `test_key_reuse_across_tenants_is_isolated` |
| 10 | Posting audit events: correct sequencing (failed-before-posted), same-transaction with the state change | PASS (sequencing re-checked) | `test_repeated_transient_failures_increment_attempts_and_sequence_audit`, `test_successful_post_writes_invoice_posted_event`. Sequencing mechanism: `write_audit` (`services/audit_log.py:18`) takes a per-tenant advisory lock (`audit_log.py:29`), reads the chain tail, and inserts in the same txn as the state change; the hash chain is append-only (trigger blocks UPDATE/DELETE) |
| 11 | Tenant enforcement (RLS on posted + failed rows) | PASS | `test_posting_row_is_invisible_across_tenants`, `test_failed_posting_row_is_invisible_across_tenants`; `erp_postings` has FORCE RLS + the `erp_postings_tenant` policy (`20261114120000_v1_core_schema.sql:375`, `20261115130000_force_rls_app_role.sql:99`) |
| 12 | Approval re-check at posting time (SoD, approval record, no rejected exception, decider membership, F1 guards) | PASS | `test_erp_posting.py` re-check tests + `test_post_refused_when_invoice_approved_despite_rejected_exception`; `_verify_approval_still_valid` (`erp_posting.py:104`) incl. the P6 SECURITY DEFINER `membership_for_user` lookup |
| 13 | Rollback behaviour on failure (invoice stays `approved`, no `posted` row, attempt recorded on a separate connection) | PASS | `test_failed_post_completes_promptly_deadlock_fix`, `test_failed_post_records_failed_attempt_and_keeps_invoice_approved` |
| 14 | Whitespace-only `Idempotency-Key` rejected (400) | PASS | `test_whitespace_only_idempotency_key_is_400` (P7 file); route check `api/invoices.py:369` (`if not idempotency_key or not idempotency_key.strip()`). The same pattern on the decision endpoint (`api/exceptions.py:82`) — confirmed present on `60e6e4e` |
| 15 | Key reuse (§12): a retry reuses the stored key; a fresh key is a fresh action and may post after a failure; the UI has no "Retry posting" action | PASS (behaviour) / OPEN (UI action — FR-30) | API supports same-key retry (tests in #6). UI mints a fresh random UUID per click: `apps/web/lib/api.ts:86` (`newIdempotencyKey`), called fresh in `apps/web/app/(app)/invoices/[id]/page.tsx:152` (`postInvoiceToErp(id, newIdempotencyKey())`). Grep for "retry posting" / "retry post" across `apps/web/app`, `components`, `lib`: zero hits — no Retry action exists. A UI retry today is therefore a fresh key: safe, but the failed row is not reused |
| 16 | Replay semantics (§12): replay returns the stored response with `replayed: true`; a `posted` row is never overwritten by failure recording; a failed row is updated in place to `posted` on a successful retry — exactly one row per key, ever | PASS | `test_post_replay_returns_stored_draft`, `test_replay_of_divergent_posted_row_reconciles_invoice_status`, `test_adapter_level_replay_also_reconciles_invoice_status`, `test_replay_of_posted_row_on_posted_invoice_writes_no_second_event` (all P7 file); `record_posting_failure` returns early on a `posted` row (`erp_posting.py:293`) and its upsert is guarded by `WHERE erp_postings.status = 'failed'` |
| 17 | Statement timeouts (§12) | OPEN — no hazard found, no timeout set | **No `statement_timeout` exists anywhere** in `apps/api/src` or `supabase/migrations/` (grep, zero hits, re-checked on `60e6e4e`). What bounds the posting path today: `lock_timeout` 10 s / 5 s bounds lock *waits*, not statement *execution*. No hazard was found: every posting-path statement is an indexed lookup — invoice by PK, `erp_postings` by the unique `(tenant_id, idempotency_key)`, audit tail by `audit_events_tenant_idx (tenant_id, id)` (`20261114120000_v1_core_schema.sql:297`). A statement timeout is a defence-in-depth item for the first real adapter, not a fix for a live defect: its value must be set from a measured slowest legitimate posting statement, which does not exist yet. See §8 and residual R-3 |
| 18 | Audit sequencing (§12): failed events precede the posted event for the same key; a replay writes no second event; a reconcile writes exactly one event marked `"reconciled": true` | PASS | Tests in #10 and #16; `_reconcile_posted_invoice` writes the event in the same txn as the flip, so a replay never answers "posted" while the invoice row says "approved" |

## 3. Idempotency-key persistence — re-verified (no redundant storage built)

The preflight §12 headline finding holds verbatim on `60e6e4e`.
Keys are **already persisted**; there is no storage gap to fill and
no separate key table was built:

- Schema (`supabase/migrations/20261114120000_v1_core_schema.sql:214`):
  `erp_postings` has `idempotency_key text not null` and
  `unique (tenant_id, idempotency_key)`, plus a `response jsonb`
  column holding the full result payload (`posted`/`failed`,
  `draft_id`, error code, transient flag, attempt count).
- A replay returns the stored response; a `failed` row is updated
  in place to `posted` on a successful retry; exactly one row per
  key, ever (§2 #16).
- Keys are client-generated (UI mints a fresh random UUID per click,
  `apps/web/lib/api.ts:86`); the API requires the `Idempotency-Key`
  header (400 if missing or blank, §2 #14).
- There is NO separate key table, no server-side key generation, and
  no retention/expiry rule. Posting rows — and therefore keys — are
  kept indefinitely.
- `get_draft_status` (`integrations/erp.py:76`) is implemented on the
  mock (C-07) but has **no production caller** — only tests call it
  directly (grep across `apps/api/src`: zero callers, re-checked on
  `60e6e4e`). For the mock this is correct, not a bug (the mock's
  store IS the draft record); for a real adapter, calling it before
  re-sending an unknown outcome is a selection criterion (§7, §8 of
  `docs/erp/ADAPTER_CONTRACT.md`).

What is missing is therefore policy, not storage: how long a key
stays replayable, what happens when a provider-side key expires
while ours does not, and how a retry reuses the stored key. That
is FR-30 (§5).

## 4. Provider-neutral contract (condensed, for the first real ERP selection)

Carried forward from `docs/erp/ADAPTER_CONTRACT.md` §9 and
`docs/erp/ERP_INTEGRATION_REQUIREMENTS.md` §§1–2 (both on `60e6e4e`).
No provider is selected, no connection is attempted, tested,
or "just tried out" before a founder decision for a specific
customer + provider, recorded with the exact scope (tenant,
provider, draft-only). A miss on any MUST item disqualifies the
provider.

**MUST (any miss disqualifies):**
1. Documented API with a sandbox/test environment reachable without
   touching the customer's live books.
2. Idempotency support: the provider deduplicates on a
   caller-supplied key, confirmed in writing (docs or a sandbox
   test — send the same key twice, assert one draft). Without this,
   a retried post can double-post.
3. A draft (or equivalent not-yet-final) state for bills. The
   adapter creates drafts only — never finalizes, never pays, never
   posts to a live ledger.
4. Credentials the customer can issue with draft-only scope (create
   drafts + read draft status only), revocable without vendor
   support. Stored as secrets outside the repo, scoped to that
   tenant, never in code, logs, reports, or commits.
5. `get_draft_status` (or equivalent) implementable: given a draft
   id or our idempotency key, the provider answers exists / does
   not exist / unreachable. A provider that cannot answer "did you
   commit this?" cannot be retried safely.
6. Founder approval for that customer and that provider, recorded
   with the exact scope. The per-tenant switch stays off until then.

**SHOULD (a miss needs a written workaround before selection):**
`health_check` implementable as a cheap read-only probe (no customer
financial data); `void_draft` supported or a documented equivalent
(if unsupported, the adapter must say so and the product must never
pretend otherwise); a named customer contact for mapping questions,
sandbox confirmation, and test data; field mapping agreed in writing
(PKR-only, no conversion); rollback/void procedure agreed; rate
limits documented (requests/minute, burst, 429, Retry-After);
webhook/event support evaluated, not assumed (polling
`get_draft_status` is the fallback).

**Adapter interface a real provider must satisfy**
(`integrations/erp.py`, `ADAPTER_CONTRACT.md` §1): `post_draft`
(idempotent on the key), `ERPAdapterError(code, message,
transient)` (raise, never return a half-built result; transient =
may retry with the same key; permanent = human fixes the cause
first), `get_draft_status` (against the provider, not the local
store), `health_check` (read-only probe). Timeouts: connect 5 s,
read 30 s per attempt (config `erp_connect_timeout_seconds` /
`erp_read_timeout_seconds`, `config.py:88–89`; starting values,
tuned per provider — today config-only, the mock makes no network
call). `void_draft` is optional per provider. The service layer
owns the transaction, the idempotency record, the invoice status
change, and the audit event; the adapter owns only the provider
call. Swapping providers must never mean editing
`decide_exception`, the matching engine, or the audit code.

**Decision questions for the first real ERP selection** (to be
answered per customer + provider, before any connection):
1. Which provider, and which customer tenant? (Exact scope for the
   founder decision.)
2. Does the provider deduplicate on a caller-supplied idempotency
   key, and what is the key's lifetime on the provider side? (Sets
   the FR-30 retention window — see §5.)
3. How does the provider answer "did you commit this?" — by key, by
   draft id, or not at all? What does it return when the draft is
   in an unexpected state (e.g. finalized by someone else)?
4. What is the provider's timeout / 429 / 5xx behaviour, and what
   does a timeout mean there (committed, not committed, or
   unknowable)?
5. Is there a draft state, and is finalization a separate human step
   in the provider? Can the issued credential finalize, pay, or
   delete — and if so, can it be narrowed?
6. Is `void_draft` (or delete/cancel) supported? What is the
   agreed procedure for a draft created in error?
7. What are the provider's data-retention and deletion expectations,
   and who is the named customer contact for mapping questions and
   sandbox confirmation?
8. What does shadow mode look like for this provider (sandbox drafts
   validated before any live posting), and what are the explicit
   criteria for flipping the per-tenant live switch?
9. Who resolves an unknown outcome (§7), and is fresh-key posting
   blocked while one is open?
10. What is the per-attempt timeout budget, and who owns tuning it?

## 5. FR-30 — Idempotency-key policy: exact recommendation + approval wording

**Recommendation: Option 1 — keep keys in `erp_postings`, policy
only (no new table).** Re-verified on `60e6e4e` (§3): the key
is already persisted with its result; no new table is justified
while posting is the only idempotent operation and the mock is the
only adapter. Revisit Option 2 (dedicated `idempotency_keys` table
with `expires_at`) only when (a) a founder decision sets a
replay/retention window a table must enforce, or (b) a second
idempotent operation needs shared key storage, or (c) a real
provider's key-expiry semantics require `expires_at` — with the
window set from that provider's documented key lifetime.

Options considered (same as P7 §3, re-confirmed):
1. **(Recommended) Keep keys in `erp_postings`, add policy only:**
   keys replayable indefinitely until a retention rule is set; no
   new table; add a "Retry posting" UI action reusing the stored
   key. Cost $0.
2. **Dedicated `idempotency_keys` table with `expires_at`:** keys
   replayable for a fixed window (e.g. 30/90 days, to be named in
   the decision), then expired; a replay after expiry is refused
   and the operator posts with a fresh key after reconciling via
   `get_draft_status`. Needs a migration, RLS, tests, and an
   expiry/retention job. Cost $0 (local work). Its risk is a second
   source of truth that can diverge from the posting row, and its
   window cannot be chosen sensibly until a provider is selected.
3. **Client-held keys only (no server persistence): REJECTED** — a
   lost key cannot be replayed and the ambiguous
   provider-committed/local-not-committed case can double-post.

**Exact approval wording — lift verbatim into the Founder Decision
Register (FR-30).** This is the wording in the register on the docs
line (`work/preflight-final-docs` @ `134c619`, §FR-30), including
the Wave 4 label correction: the reply label is `FR-30:`, not
`FR-P7-01:` (`FR-P7-01` was the Phase 7 workstream tag, not the
register number — the preflight §12 doc's §5 still used the old
label; see §9 D-ERP-7).

> `FR-30: approve Option 1 — keys stay in erp_postings, no new table; add UI Retry-posting action reusing the stored key; retention window decided at first real provider selection.`

**Consequences of deciding Option 1:** engineering adds the UI
"Retry posting" action (reuses the stored key) and records the
retention question as open for the first real provider; no
migration. Deciding neither leaves the UI retry gap and indefinite
retention open — recorded as known gaps, not blockers for the mock.
**Risk carried by Option 1:** unbounded retention, and a provider
that expires keys earlier than we do could accept a "fresh" post
we believe is a replay. That risk is bounded at selection time by
decision question 2 in §4 (provider key lifetime sets our window).

**Technical vs accounting-policy split for FR-30:** the storage
decision (keys stay in `erp_postings`) is a TECHNICAL decision —
already implemented, verified in §3, no founder judgement needed
beyond ratification. The retention window and the UI retry action
are POLICY/PRODUCT decisions — they need the founder because they
set how long a financial action stays replayable and what an
operator is offered. The two must not be bundled: a founder who
approves Option 1 is ratifying the storage, not setting a window.

## 6. FR-31 — Retry policy: exact recommendation + approval wording

**Recommendation: (a) ratify the retry policy as verified, WITH
the attempt scope named.** Manual retry only; transient failures
retry with the same idempotency key (approval re-check re-run
first); permanent failures are never re-called by the adapter; no
automatic in-request retry; no automatic/background retry worker;
a failed post leaves the invoice `approved` with a durable
`failed` row and an `invoice_posting_failed` audit event, and the
audit sequence stays correct (failed before posted). Verified on
`60e6e4e` (§2 #6, #10, #13, #18).

**Scope naming (required — see §9 D-ERP-1):** the "3 attempts"
figure in the design docs covers ADAPTER IN-REQUEST retries only,
which are currently ZERO (no automatic in-request retry exists).
HUMAN retries with the same key are UNCAPPED and audited — the
code imposes no maximum (`record_posting_failure` increments
`attempts` without a bound, `erp_posting.py:313–314`; no
max-attempt check exists in `post_invoice`). Ratifying (a) as
written without this scope would ratify a number the code does
not enforce. The register on the docs line (`134c619`, FR-31
update) already carries this scope requirement; this document
supplies the exact wording.

**Exact approval wording — lift verbatim into the Founder Decision
Register (FR-31):**

> `FR-31: (a) ratify retry policy as verified — manual retry only, same-key transient retry, permanent never re-called, no automatic retry; "3 attempts" scopes to adapter in-request retries only (currently zero); human retries uncapped and audited`

**What (a) does NOT ratify (founder must be aware):**
- It does **not** ratify an attempt cap. Human retries with the
  same key are currently **uncapped** — see the scope naming above.
  This is safe against double-posting (same key → one row, §2
  #16); the cost of uncapped retries is provider load and noise
  only. A cap, if wanted, is a separate decision (FR-31 option
  (b)).
- It does **not** cover unknown outcomes (timeout after the provider
  may have committed). The mock cannot produce one, and no policy
  for it is ratified here — that is §7, a separate decision.
- It does **not** authorize a retry worker. Any automatic retry
  (option (b) in the register) needs a worker design — holding the
  invoice row lock + a pooled connection through backoff sleeps
  starves the 5-connection pool — plus a double-posting risk
  analysis. That worker does not exist and is not authorized here.

**Technical vs accounting-policy split for FR-31:** the retry
mechanics (same-key transient retry, permanent never re-called,
no in-request loop) are TECHNICAL facts — implemented and tested.
Ratification is a POLICY act: the founder records that these
mechanics are the approved financial-control behaviour. The
attempt-cap question is an ACCOUNTING-policy question (how many
times may an operator re-attempt a financial post before a human
gate intervenes?) and is NOT answered by (a); it stays open as
option (b).

## 7. Ambiguous real-provider posting results — options, recommended default, founder-must-decide

**No policy is invented here.** The mock cannot produce a true
unknown outcome, so there is no implemented behaviour to ratify
and no code change was made. What follows is the decision the
founder must make before the first real provider posts anything.
Carried from preflight §12 §7, re-verified unchanged on `60e6e4e`
(no code in this area changed between `ae0e757` and `60e6e4e`).

### 7.1 Outcome taxonomy (what "ambiguous" means)

| # | Outcome | How it arises (real adapter) | What the system knows today |
|---|---------|------------------------------|-----------------------------|
| U-1 | **Known failed** — provider answered, no commit | Provider 4xx/5xx with a definitive "not created" answer | Recorded as `failed` with code + transient flag; retry rules in §6 apply |
| U-2 | **Unknown** — timeout / connection lost after the request may have committed | Read timeout (30 s), connection reset, provider 5xx after commit, crash between provider commit and local commit | **Nothing distinguishes this from U-1 today.** `ERPAdapterError` has no "unknown" class; a timeout is classified transient (`ERP_TIMEOUT`) and a same-key retry re-sends. The provider's idempotency key is the only defence — and only if the provider honours it (MUST item 2, §4) |
| U-3 | **Provider committed, local row missing/divergent** | Provider commit succeeded; local `erp_postings` row was never written (crash before local commit) or the invoice is still `approved` with a stored `posted` row | The stored-row half is reconciled by `_reconcile_posted_invoice` (§2 #8). The missing-row half has no local record at all — only a provider-side query (`get_draft_status`) can discover it |
| U-4 | **Reconcile itself unreachable** | `get_draft_status` times out or errors; provider cannot answer "did you commit this?" | No answer exists. Any retry is a gamble; any wait is unbounded |
| U-5 | **Provider key expired** | Provider no longer honours the idempotency key while our row still treats it as replayable | Local replay says "posted" (stored draft); provider treats a re-send as new. Divergent truth between the two systems |

### 7.2 Options (for U-2/U-3/U-4; U-1 is settled by §6, U-5 by FR-30)

**Option A — Operator-resolved, fail-closed (RECOMMENDED DEFAULT).**
An unknown outcome is recorded as a distinct outcome (not
overloaded onto plain `failed`), the invoice stays `approved`,
and **no retry with any key is allowed until an operator resolves
it**: the operator checks the provider (dashboard/API) and records
the resolution — draft exists → record as a replay (reconcile);
draft absent → retry with the same key. A fresh-key post while an
unknown outcome is open is blocked (a fresh key could double-post
if the provider committed the first attempt — the exact hole in
today's "fresh key is a fresh action" rule, which is only safe
because the mock never commits ambiguously).

**Option B — Automatic reconcile-then-retry.**
The service calls `get_draft_status` before every same-key retry
of an unknown outcome; if the provider holds the draft, replay and
stop; only if the provider holds nothing is the request re-sent,
with the same key. No human in the loop for the reconcile step;
the operator sees the result. Requires the provider to implement
MUST item 5 (§4) and a sandbox contract test proving the
reconcile path against that provider.

**Option C — Fail-closed manual-only, no provider query.**
An unknown outcome is treated as permanently blocked: the operator
must reconcile out of band (provider dashboard) and the system
never re-sends. Safest against double-post, slowest recovery, and
the system offers no in-product resolution path.

**Option D — Time-boxed auto-reconcile worker.**
A background job sweeps unknown rows, calls `get_draft_status`,
and reconciles or retries. Presented for completeness only: a
worker is a separate, unauthorized piece of work and is NOT
recommended as the first answer — it adds the double-posting
surface of Option B plus scheduling, observability, and
ownership questions.

### 7.3 Failure cases each option must survive

1. Timeout after provider commit, response lost (U-2): A and C
   never re-send blindly; B re-sends only after a negative
   provider answer; D as B, unattended.
2. Provider 5xx after commit (U-2): same as (1) — a 5xx is not
   proof of non-commit.
3. Crash between provider commit and local commit (U-3): A
   resolves by operator lookup; B by `get_draft_status`; C leaves
   the draft orphaned in the provider until a human finds it.
4. Reconcile unreachable (U-4): A and C wait for a human; B must
   treat "cannot answer" as "do not re-send" (never as "absent");
   D must back off, not retry.
5. Provider key expired (U-5): only FR-30's retention window +
   provider-lifetime answer (§4 question 2) bounds this; none of
   A–D fixes it alone.
6. Provider returns success with an unexpected draft id, or a
   draft in an unexpected state (e.g. finalized by someone else):
   record the provider's answer verbatim; do not overwrite the
   stored draft id silently; surface to the operator.

### 7.4 Data-model implications

- **Option A:** no migration. The outcome classification lives in
  the existing `response` jsonb (`response.outcome = "unknown"`,
  alongside `transient`/`permanent`); the fresh-key block while an
  unknown outcome is open is new code (a guard in `post_invoice`
  + a 409 code); the operator resolution action is a new endpoint
  + UI surface (post-decision work). The `failed` status value is
  unchanged.
- **Option B:** no migration. The service must call
  `get_draft_status` before re-attempting an unknown outcome (new
  code at the first real adapter) + a sandbox contract test per
  provider proving the reconcile path. The adapter contract §5
  ("reconcile before retry") becomes an enforced service step,
  not just a selection criterion.
- **Option C:** no migration, no new code beyond recording the
  unknown outcome distinctly. The cost is operational: every
  unknown outcome is a manual ticket.
- **Option D:** new worker + scheduling + ownership + monitoring;
  the largest scope, and the only option that needs infrastructure
  beyond the posting path.
- In **none** of the options is a new table required. A dedicated
  `idempotency_keys` table (FR-30 Option 2) is a retention
  question, not an ambiguity question, and must not be conflated
  with it.

### 7.5 What the founder must decide (before the first real posting)

1. Who resolves an unknown outcome — operator only (A/C), automatic
   reconcile with operator visibility (B), or a worker (D)?
2. Is fresh-key posting blocked while an unknown outcome is open?
   (Recommended: yes — fail closed. A "no" keeps today's fresh-key
   hole for real providers.)
3. Does the unknown outcome get its own durable state (an `outcome`
   value in the stored response + a distinct audit event) or stay
   overloaded onto `failed`? (Recommended: its own value — an
   operator cannot triage what the system does not distinguish.)
4. Is automatic reconcile (B) ever allowed, or operator-only
   forever? If B, which providers qualify (only those passing a
   sandbox reconcile test)?
5. What is the escalation path when reconcile itself is unreachable
   (U-4) — how long before a human is paged, and who is that human?

**Technical vs accounting-policy split for §7:** the taxonomy
(U-1–U-5) and the failure cases (§7.3) are TECHNICAL facts about
distributed posting. Which option (A–D) governs, who resolves, and
whether fresh-key posting is blocked are ACCOUNTING-policy
decisions — they allocate the double-posting risk between
automation and a named human, and only the founder can allocate
that risk. Record this as its own founder decision (suggested
title: "Ambiguous real-provider posting results — resolution
policy"); it is not part of FR-30/FR-31.

## 8. Code changes: none justified

No production code was changed in this workstream. Each candidate
was considered and rejected on the evidence:

| Candidate | Why not implemented |
|---|---|
| Redundant idempotency-key storage (separate table) | Keys already persist (§3). Building a second store would create the divergence risk P7 documented, with no behaviour to pin. FR-30 decides first. |
| Automatic posting retry worker | Explicitly unauthorized by the task and by FR-31 option (b)'s own analysis (pool starvation + double-posting analysis owed). No worker was built, designed, or scheduled. |
| `statement_timeout` on the posting path | No hazard found (§2 #17): all posting-path statements are indexed lookups. A value picked without a measured slowest legitimate statement would be invented policy, and there is no failing test that demonstrates the hazard (TDD: no red, no green). Recommended instead: measure the slowest legitimate posting statement under load at the first real adapter and set `SET LOCAL statement_timeout` from that measurement (candidate starting value: 30 s, matching `erp_read_timeout_seconds` — a starting value, not a decision). |
| Wiring `get_draft_status` into the service retry path | Correct for the mock to leave unwired (§3): the mock's store IS the draft record, so the call could never trigger. Wiring it now would be dead code that a future real adapter might mistake for a working reconcile. It becomes mandatory work at the first real adapter (Option B, §7.4). |
| An `ERP_UNKNOWN_OUTCOME` error class / unknown-outcome guard | Inventing the class would invent the policy (§7 is undecided). The class, the guard, and the resolution path belong to the decision in §7.5, not to this verification. |
| "Retry posting" UI action | This is FR-30 Option 1's engineering follow-up. Implementing it before the founder approves Option 1 would prejudge the decision. |
| Circuit breaker | Claimed in the design doc, implemented nowhere (P7 §5; `docs/erp/ERP_INTEGRATION_REQUIREMENTS.md:150`, `docs/erp/INTEGRATION_DESIGN.md:89–90` — the design doc itself records the gap). A real adapter needs one before live use — but its thresholds are per-provider and it cannot be tested against the mock. Recorded as residual R-2, not built here. |
| Key length cap | Rejected as in P7: the column is `text`, there is no overflow risk, and an invented cap could reject a future provider's longer keys. Only blank keys are rejected (§2 #14). |

## 9. Discrepancies found (this workstream, on `60e6e4e`)

- **D-ERP-1 — "At most 3 attempts" STILL unscoped (open since
  preflight §12).** `docs/erp/INTEGRATION_DESIGN.md:272` still says
  "At most **3 attempts** per posting action, including the first"
  under "Retry policy (bounded, always)", without scoping it, on
  `60e6e4e`. The code still imposes **no** cap on human retries
  (verified: no max-attempt check in `erp_posting.py`;
  `attempts` increments unboundedly at `:313–314`). The preflight
  doc recommended the final-docs worker amend §4 to scope the
  bound to the future worker — that amendment was NEVER made: the
  file does not exist on the docs line (`134c619` has no
  `docs/erp/INTEGRATION_DESIGN.md`), so no Wave 4 edit could have
  touched it. `docs/erp/ERP_INTEGRATION_REQUIREMENTS.md` §4
  correctly scopes the 3-attempt bound to the *future background
  worker*; `ADAPTER_CONTRACT.md:107` / `CONTRACT_TEST_PLAN.md:100`
  map "adapter called exactly 3 times" to three human POSTs, which
  is consistent with uncapped human retries only if "3" is read as
  the test scenario, not a limit. Resolution: either amend
  `INTEGRATION_DESIGN.md` §4 to scope the bound to the future
  worker (one sentence, matching the requirements doc), or the
  founder adds a cap as FR-31 option (b). Until then, FR-31 (a)
  must be ratified WITH the scope named (§6) — ratifying it
  unscoped would ratify a number the code does not enforce.
- **D-ERP-2 — FR-31 register evidence, partly resolved by Wave 4.**
  The preflight doc noted the register's FR-31 entry cited
  "full API 470/2/0 on the P7 branch". The register on the docs
  line (`134c619`, FR-31 update) now flags this itself as a stale
  citation and points at the §12 focused run (46/46 on `ae0e757`).
  This document's §1 now replaces that pointer with the fresh 46/46
  run on `60e6e4e` (46 passed, 0 failed, 1123.58s, log
  `03-focused-erp.log`). The register on THIS branch (`60e6e4e`) is
  older still — see D-ERP-5.
- **D-ERP-5 — Code-line founder register predates FR-30/FR-31.**
  `docs/project/FOUNDER_DECISION_REGISTER.md` on `60e6e4e` has 29
  FR headings (FR-01–FR-29); FR-30 and FR-31 do not exist on this
  branch. The docs line (`134c619`) has 40 headings including
  FR-30/FR-31 with the exact wording used in §5–§6. Any merge of
  this branch must carry the docs-line register forward, not this
  branch's copy — approving from this branch's register alone
  would lose FR-30/FR-31. This is a known branch-divergence
  consequence of the docs/code split, not a new defect, but it is
  recorded here because this document's §5–§6 wording is sourced
  from the docs line, not from any file on this branch.
- **D-ERP-6 — Preflight §12 line citations re-checked: all hold
  on `60e6e4e`.** `_reconcile_posted_invoice` def `:354`, calls
  `:467`/`:563`; `_LOCK_TIMEOUT`/`_RECORD_LOCK_TIMEOUT` `:71–72`;
  `record_posting_failure` `:245`; route record call
  `api/invoices.py:385`; blank-key checks `api/invoices.py:369`
  and `api/exceptions.py:82`; advisory lock
  `integrations/erp.py:150`; `repo.py:277` `FOR UPDATE`;
  `exceptions.py:164` join `FOR UPDATE`; v1 unique constraint
  `20261114120000_v1_core_schema.sql:224`; `erp_postings_tenant`
  policy `:375`. No citation drift between `ae0e757` and
  `60e6e4e` in the ERP surface.
- **D-ERP-7 — Preflight §12 §5 used the superseded FR label.**
  The preflight doc's FR-30 wording used the reply label
  `FR-P7-01:` and stated it "needs no change". Wave 4 corrected
  the register label to `FR-30:` (`134c619`, FR-30 entry). This
  document uses the corrected label (§5). The substance of the
  wording is unchanged.
- **D-ERP-8 — Preflight §12 §2 #3's "posting never locks
  exception rows" re-confirmed.** `post_invoice` touches only the
  invoice row (`FOR UPDATE`), the `erp_postings` row, and the audit
  advisory lock; the exception table is read only inside
  `_verify_approval_still_valid` via plain SELECTs (no lock).
  `decide_exception` locks exception + invoice in one join
  (`exceptions.py:164`). No lock cycle exists on `60e6e4e`.
- **D-ERP-9 — No new execution-risk notice fired** in this
  workstream. (Recorded explicitly because the task's
  execution-risk boundary requires it: the previous authorization
  applied only to worktree `24pct-ocr`; nothing in this worktree
  triggered a notice.)

## 10. Incidents during this workstream

- **VM/service restart wiped PostgreSQL binaries + the `postgres`
  user (again).** At ~20:37 PKT (15:37 UTC) the queued focused run
  was SIGTERM-killed before starting (still waiting on the test
  lock) and the cluster was down (`check_test_env: NOT READY`,
  connection refused; `id postgres: no such user`;
  `/usr/lib/postgresql/` absent). Recovery per `~/AGENTS.md`
  COMPLETED: the system os-intent replay recreated the `postgres`
  user with uid 103 / gid 105 (matching the surviving `.pgdata`
  103:105 and the sibling `p0-test-db/data` 103:105 — no `chown`
  was needed and none was done); its `apt-get update` ran ~14 min
  through the proxy and finished; `postgresql-16` installed
  (`/usr/lib/postgresql/16/bin/` present); the auto-started system
  cluster `16/main` was DOWN (no shadowing); the project cluster
  is running (PID 11922, port 5432) and `check_test_env` reports
  READY for `ap_invoice_dev` and `ap_invoice_test` as
  `ap_invoice_app`. The §1 batch then ran cleanly (46 passed).
  Side effect of the recovery: the `tesseract` system binary was
  also missing after the restart; `tesseract-ocr` 5.3.4 was
  installed via apt for the Phase 11 re-check (log
  `05-tesseract-install.log`). No data was lost; no migration or
  schema change was made during recovery.

## 11. Residual risks (in priority order)

- **R-1 — Unknown outcomes have no policy and no distinguishing
  state (§7).** The largest open ERP risk. A real adapter's timeout
  is classified transient today and a same-key retry re-sends; the
  only defence is the provider's idempotency key. Mitigation until
  decided: MUST items 2 and 5 (§4) disqualify providers that cannot
  deduplicate or answer "did you commit this?". Owner: founder
  (§7.5).
- **R-2 — No circuit breaker.** Claimed in the design doc,
  implemented nowhere. A real adapter needs one before live use;
  thresholds are per-provider. Owner: first real adapter.
- **R-3 — No `statement_timeout` on the posting path (§2 #17).**
  Bounded lock waits only; execution unbounded. Current risk is low
  (all statements indexed); measure and set at the first real
  adapter. Owner: first real adapter.
- **R-4 — Indefinite key retention + provider key expiry (FR-30).**
  Keys accumulate forever; a provider expiring keys earlier than we
  do is unhandled until the retention window is set at selection.
  Owner: founder (FR-30).
- **R-5 — No "Retry posting" UI action (FR-30).** A UI retry today
  mints a fresh key: safe, but the failed row is not reused and the
  operator gets no guidance. Owner: founder (FR-30) → engineering.
- **R-6 — Uncapped manual retries (D-ERP-1).** Safe against
  double-posting, but unbounded provider load from a human
  retrying a persistently-transient failure. Owner: founder
  (FR-31 option (b) if a cap is wanted).
- **R-7 — Mock draft ids are derived from the key
  (`MOCK-<sha256(key)>`).** Mock-only; a real adapter must use
  provider-issued ids. Owner: first real adapter.
- **R-8 — `get_draft_status` unwired in the service path (§3).**
  Correct for the mock; a selection criterion for a real adapter.
  Owner: first real adapter (Option B, §7.4).

## 12. Open items for the coordinator / final worker

1. FR-30 and FR-31 wording in §5–§6 is confirmed accurate on
   `60e6e4e` (with the §6 scope naming added); the register edit
   belongs on the docs line, which already carries both entries
   (`134c619`) — no register edit is needed from this workstream
   except carrying the §6 scope wording into the FR-31 entry.
2. The §7.5 unknown-outcome decision is owed before the first real
   posting; it is not part of FR-30/FR-31 and should be recorded
   as its own founder decision (suggested title: "Ambiguous
   real-provider posting results — resolution policy").
3. D-ERP-1: amend `INTEGRATION_DESIGN.md` §4 to scope the
   3-attempt bound to the future worker (one sentence, matching
   the requirements doc) — still unmade anywhere; do not let the
   register keep citing the unscoped figure.
4. D-ERP-5: the code-line register on `60e6e4e` lacks FR-30/FR-31;
   any integration must carry the docs-line register forward.
5. No code, migration, RLS, or workflow file was changed in this
   workstream; this branch contains exactly the three new
   decision-preparation documents (`ERP_POLICY_PREPARATION.md`,
   `OCR_RESOURCE_LIMITS.md`, `BACKUP_RECOVERY_DECISION_PACKAGE.md`
   in `docs/project/`). The full test suite was not re-run (no
   shared code touched); the focused 46-test run (§1: 46 passed,
   0 failed, 1123.58s, log `03-focused-erp.log`) is the evidence.
