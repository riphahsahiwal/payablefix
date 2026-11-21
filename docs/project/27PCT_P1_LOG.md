# 27% — P1 Backend Reliability + ERP + Backup/DR + CI — Work Log

Workstream: P1-RELIABILITY. Branch: `work/27pct-p1-reliability`
(checked out at `~/workspace/ap-invoice-exception-agent-worktrees/27pct-p1`).
Base: `origin/main` @ `23d622d` (RC-3). No merge, no deploy, no customer
contact, no spend. Hosted data is synthetic only; financial-action hold
ACTIVE. No hosted backup/restore execution — preparation only.

## Full-run vs rerun

- Every count below is labelled FULL (whole API suite, `pytest -q`) or
  RERUN (subset / single file re-run after a fix). A rerun never stands
  in for a full run.

## Review (read, not changed)

Reviewed end-to-end (see `27PCT_P1_RELIABILITY_REVIEW.md` for the full
endpoint-by-endpoint table):

- `services/invoices.py` (upload, extraction timeout, match, corrections,
  rematch, export), `services/erp_posting.py`, `services/exceptions.py`
  (read-only — P0's file, NOT modified), `services/readonly.py`,
  `services/repo.py`, `services/audit_log.py`, `integrations/erp.py`,
  `extraction/` (timeout behaviour), `api/invoices.py`,
  `api/exceptions.py`, `api/deps.py`, `main.py`, `db.py`, `storage.py`,
  `supabase_auth.py`, `config.py`, `.github/workflows/ci.yml`,
  `docker-smoke.yml`, `monitoring.yml`, `render.yaml`,
  `apps/api/Dockerfile`, `docs/backup-restore.md`,
  `docs/operations/RECOVERY.md`, `scripts/backup-drill.sh`,
  `scripts/backup-scheduled.sh`, ERP design docs from branch
  `docs/erp-design` (`docs/erp/INTEGRATION_DESIGN.md`,
  `docs/erp/CONTRACT_TEST_PLAN.md` — copied into `docs/erp/` here).

## Findings fixed on this branch (red → green, tests first)

### F1. Correcting an approved invoice silently un-approved it

- `patch_invoice_fields` refused posted/rejected invoices (409
  `INVOICE_TERMINAL`) but ACCEPTED approved ones: the correction
  re-ran the match and overwrote the status to `matched`/`exception`
  while the `approvals` rows stayed — an approved invoice lost its
  approval with no reversal record. `rematch_invoice` already
  refused approved invoices, so the two paths disagreed.
- Fix: `approved` joins the terminal set in `patch_invoice_fields`
  (same code, same 409). No new workflow is invented: what should
  happen when an approved invoice genuinely needs correction is a
  founder decision (see "Founder decisions needed").
- Tests: `test_p1_reliability.py::test_patch_approved_invoice_refused_409`
  (status stays `approved`, exceptions stay `approved`).
- Also: `patch_invoice_fields` and `rematch_invoice` now lock the
  invoice row (`FOR UPDATE`), so two concurrent corrections/rematches
  serialize instead of interleaving line DELETE + INSERT.
- Test: `test_p1_reliability.py::test_concurrent_patches_serialize_lines`
  (two simultaneous patches, different lines; final lines are exactly
  one of the two sets, never mixed; two `invoice_fields_updated`
  audit events).

### F2. ERP posting failures were invisible (no record, no audit, 500)

- Before: if the ERP adapter raised, the request failed with an
  unhandled 500, the invoice stayed `approved` with no trace of the
  attempt, and the operator could not see why — or that a retry was
  safe. The contract test plan (§3/§5/§7 on `docs/erp-design`)
  already specified this behaviour as "written only once
  failed-attempt recording exists".
- Fix (provider-independent, mock-safe, no migration — `erp_postings.status`
  is unconstrained `text`, so `failed` needs no schema change):
  - `integrations/erp.py`: new `ERPAdapterError(code, message,
    transient=True)` — the error type every real adapter raises;
    `post_draft` now distinguishes `posted` rows (replay) from
    `failed` rows (re-post by UPDATE, exactly-once per key) and
    serializes attempts per key with a transaction advisory lock.
  - `services/erp_posting.py`: an adapter exception is recorded on
    its own committed connection (`record_posting_failure`, same
    pattern as the existing `record_storage_upload_failure`) as an
    `erp_postings` row with `status='failed'` (error, transient /
    permanent, attempt count) plus an `invoice_posting_failed` audit
    event; the request then fails closed with 502
    `ERP_POSTING_FAILED` and the invoice stays `approved`.
  - Retry with the SAME key re-verifies the approval against the
    current total/currency/decider limit, then re-attempts; on
    success the failed row becomes `posted` (one row per key, ever).
  - A PERMANENT failure (`transient=False`, e.g. provider 4xx) is
    never re-attempted: a retry with the same key returns 502
    without calling the adapter again. A fresh key is a fresh
    action and may post.
  - No automatic in-request retries: holding the invoice row lock
    and a pooled DB connection through backoff sleeps would starve
    the 5-connection pool (see finding R3). Retries are human
    actions from the invoice page, reusing the stored key.
  - True "unknown outcome" (provider committed, response lost)
    cannot be produced by the mock — the mock's insert lives in
    the same transaction, so a raised adapter rolls it back and
    the retry is an ordinary transient retry. Reconciliation via
    `get_draft_status` before retry stays a real-adapter
    requirement (see `docs/erp/ADAPTER_CONTRACT.md` §5).
- Tests (`test_p1_reliability.py`):
  `test_failed_post_records_failed_attempt_and_keeps_invoice_approved`,
  `test_retry_after_transient_failure_posts_with_same_key`,
  `test_permanent_failure_is_not_retried`,
  `test_failed_post_then_fresh_key_posts`,
  `test_adapter_raise_after_insert_retries_to_posted`,
  `test_failed_post_audit_chain_intact`.

## Findings reported, NOT fixed (out of owned files / needs a decision)

### R1. Concurrent approve + reject on different exceptions can end `approved` despite a rejection — P0 file, NOT fixed

- `services/exceptions.py::decide_exception` locks only the
  exception row (`FOR UPDATE`). Two decisions on DIFFERENT
  exceptions of the same invoice run concurrently; each counts the
  open exceptions after its own update and flips the invoice
  status. If the reject commits between the approver's exception
  update and its open-count query, the approver counts 0 open and
  flips the invoice to `approved` — overwriting the rejection.
  The rejection stays recorded in `approvals`, but the invoice
  status contradicts it.
- Evidence: the race probe was run once in the verification slot
  and did NOT reproduce the bug (final status `'rejected'`,
  correct for that interleaving — see "Probes" below). The
  "deterministic reproduction" wording in an earlier draft of this
  log was written before any run and is withdrawn: the race is
  timing-dependent, and this single attempt is not reproduction
  evidence either way. Proposed fix (for P0 / the owner of
  `decide_exception`): lock the invoice row
  (`SELECT ... FOR UPDATE` on `invoices`) at the start of
  `decide_exception`, so decisions on one invoice serialize; the
  open-count + status flip then always see a consistent state. No
  other file needs to change.
- Severity: medium. Requires two approvers acting on the same
  invoice at the same moment; single-approver flows are unaffected.

### R2. Upload reads the whole file into memory before the size check — router file, NOT fixed

- `api/invoices.py::upload_invoice` does `content = file.file.read()`
  (unbounded) and only then does `process_upload` check
  `MAX_UPLOAD_BYTES` (10 MB). A multi-hundred-MB upload exhausts
  memory before the check runs. Proposed fix (owner of
  `api/invoices.py`): read in chunks and abort once `MAX_UPLOAD_BYTES
  + 1` bytes are seen, before calling the service. `process_upload`
  keeps its check as defence in depth.

### R3. Pool starvation: 5 concurrent uploads block every other request — needs a design decision, NOT fixed

- The DB pool is 5 connections (`db.py`: `_MAX_CONNECTIONS = 5`,
  borrow timeout 30 s) and the upload endpoint holds one connection
  for the whole synchronous upload — including extraction, bounded
  at 120 s. Five concurrent uploads (or slow extractions) exhaust
  the pool; a sixth request waits 30 s, then fails with an
  unhandled 500 (`queue.Empty`). The health endpoint uses the same
  pool, so it degrades too.
- Evidence: starvation probe (scratch test, run once in the
  verification slot, NOT committed — see "Probes"). Proposed fix:
  split the upload so the connection is released during extraction
  (validate + insert, release, extract, re-acquire, match) — a
  transaction-boundary change that needs a design review, not a
  one-line patch. NOT attempted here.

### R4. 422 validation errors bypass the standard error envelope — `main.py`, NOT fixed

- Pydantic request-body validation failures return FastAPI's
  default `{"detail": [...]}` shape, not the `{error: {code,
  message, details, request_id}}` envelope (API.md §6). Verified
  by probe (no DB): `PatchFieldsRequest` rejects non-finite
  Decimals (`NaN`, `Infinity`, `1e999`) with a `ValidationError`
  — the value never reaches the service — but the client sees a
  422 in the non-envelope shape. Proposed fix (owner of `main.py`):
  add a `RequestValidationError` handler mapping to the envelope
  with code `VALIDATION_ERROR`.
- Checked and already safe (no fix needed): non-finite money values
  cannot reach the matching engine via PATCH (Pydantic rejects
  them) or via extraction (`_num` → `InvoiceExtraction` Pydantic
  validation rejects non-finite; unparseable tokens fail the
  extraction into the `failed` / manual-entry path). Negative
  header totals via PATCH are accepted but fail closed downstream
  at approval/posting (F1 guards); changing that is a product
  decision (credit notes), not a reliability fix.

### R5. `render.yaml` is validated by no gate

- `render.yaml` sets the Render service's Dockerfile path, health
  check, and env vars (incl. `ERP_ADAPTER`, `OCR_ENGINE`) — a bad
  value breaks the deploy — but no workflow reads it. `docker-smoke`
  builds the image but does not apply the blueprint. Recorded in
  the CI section below; validating a Render blueprint needs the
  founder's Render access and is not a $0 local check.

## CI trigger-coverage audit

- `.github/workflows/docker-smoke.yml` push + PR triggers had paths
  `apps/api/**` only. A change can affect backend startup without
  docker-smoke running when it touches:
  - `supabase/migrations/**` (a broken migration breaks the
    `db-migrate.sh` step and container startup; the API pytest job
    applies only the hardcoded conftest list, so it can miss a
    migration entirely),
  - `scripts/db-migrate.sh`, `scripts/db-create-app-role.sql`
    (run verbatim by docker-smoke steps),
  - `apps/api/pyproject.toml`, `apps/api/uv.lock` (the Dockerfile
    installs from them; a broken lock breaks the image build).
- Fix on this branch: those five paths added to BOTH the push and
  the pull_request triggers of `docker-smoke.yml`. YAML validated
  locally (parse check, no CI run — see Limitations).
- Still uncovered: `render.yaml` (R5); branch pushes never run
  docker-smoke (push trigger is `main` only + PRs — CI cannot run
  on a branch push, so this branch's workflow edit is verified by
  parse only, not by a CI run); `scripts/migrate-ci.py` (used by
  the `e2e-smoke` job, not docker-smoke — a break there fails the
  E2E job, which does run on PRs).
- Flakiness taxonomy (from repo history + this review): product
  (real race / state bug — R1, F1), test (fixture reuse, stale
  pins, timezone-hardcoded assertions), env (VM replacement wiping
  Postgres binaries/users, `/tmp` 512 MB tmpfs, system cluster
  shadowing port 5432), network (registry pulls through the egress
  proxy, Docker setns blocked), rate limit (login 5/60 s, upload
  10/60 s), DB contention (5-connection pool, R3). No broad retries
  exist in any workflow (grep: no `retry` step) — do not add any;
  retries would hide genuine failures (notably R1/F1-class races).

## Backup / DR preparation (no hosted execution)

- New: `docs/recovery/RECOVERY_SPEC.md` (architecture, scope,
  retention proposal 7 daily + 4 weekly, auth/config recovery,
  encryption/access-control requirements, recovery ordering,
  failure procedures, rollback/recovery decision tree, effort +
  $0 options and limits, founder approvals/resources/costs/access
  needed before the first real-data pilot),
  `docs/recovery/RESTORE_VERIFICATION.md` (the 7 hosted
  verification criteria from `docs/operations/RECOVERY.md` §5,
  made executable by `scripts/restore-drill.sh`),
  `docs/recovery/GAP_REGISTER.md` (recovery gate stays OPEN —
  no hosted backup exists, no restore has ever run against the
  hosted project, no free Supabase slot for a restore target,
  Auth identities are not in `pg_dump`).
- New: `scripts/restore-drill.sh` — restores a backup directory
  (as produced by `scripts/backup-scheduled.sh`) into a scratch
  LOCAL database and verifies row counts, file SHA-256s, the audit
  hash chain, RLS spot-check, and `schema_migrations` version
  match. Local synthetic data only; never touches hosted data.
- Local synthetic restore drill: run in the verification slot
  (see "Drill evidence" below). A local drill is NEVER presented
  as a hosted restore.
- Tabletop exercise: `docs/recovery/RECOVERY_SPEC.md` appendix —
  hosted-DB-loss scenario walkthrough with decisions and timings.
- Provisional targets RPO 24 h / RTO 48 h are planning targets,
  not guarantees (founder sets the targets).

## Verification fixes (found + fixed in the verification slot, 2026-11-22)

### V1. Recording a failed ERP post INSIDE the posting transaction deadlocked every adapter failure — fixed

- The GREEN run of the 7 new tests hung: `test_failed_post_records_
  failed_attempt_and_keeps_invoice_approved` never returned (killed
  after ~20 min at 2/7 dots). Lock evidence (`pg_blocking_pids`,
  `pg_locks`): the `record_posting_failure` INSERT on its own
  connection waited on `transactionid` held by the still-open
  posting transaction. Mechanism: `post_invoice` holds the invoice
  row `FOR UPDATE`; the failed row's `invoice_id` foreign key
  (`erp_postings_invoice_id_fkey`) needs a `FOR KEY SHARE` lock on
  that same row, so the separate-connection INSERT blocks forever
  while the request thread waits for it — an application-level
  deadlock Postgres cannot detect (the holder is idle, not
  lock-waiting). Every adapter failure would have hung the request
  instead of returning 502.
- Fix (follows the existing `record_storage_upload_failure`
  pattern exactly): `post_invoice` no longer records; the adapter
  error travels out on `PostingError.adapter_error`, and the
  `POST /invoices/{id}/post` route records it via
  `record_posting_failure` AFTER the `with get_conn()` block has
  exited and the transaction has rolled back (row lock released).
  Files: `services/erp_posting.py` (`PostingError.adapter_error`,
  docstrings) + `api/invoices.py` (route handler — the same place
  the storage-failure recording already lives). After the fix the
  7 tests pass in 67 s (RERUN) and the FULL suite passes (see
  Test results). The route file is outside this workstream's owned
  files, but this is a fix to P1's own F2 implementation in the
  exact spot the established pattern already uses — not a new
  finding in that file.

### V2. Test helper `_posting_row` used a plain cursor with `dict(row)` — fixed

- The first post-fix GREEN run went 5 failed / 2 passed, all five
  with `ValueError: dictionary update sequence element #0 has
  length 6; 2 is required` at `test_p1_reliability.py:52`:
  `dict()` on a psycopg3 tuple row. The 502s and the failed-row
  counts had already passed; only the row-reading helper was
  broken. Fix: `row_factory=dict_row` (the pattern
  `test_reliability.py:325` already uses). After the fix: 7/7
  pass.

### V3. `restore-drill.sh` step 4 failed every faithful restore — fixed

- First drill run failed at step 4: "a public table in the
  restored DB does not have FORCE RLS". Cause: the check required
  FORCE RLS on EVERY public table, but the source dev DB itself
  does not force RLS on `public.schema_migrations` (migration
  bookkeeping, not tenant data) — a faithful restore reproduces
  that. Fix: exclude `schema_migrations` from the check (+ header
  comment). Second run then failed at step 5: `sha256sum:
  backups/.../storage.sha256: No such file or directory` — the
  script `cd`s into the drill storage copy before reading the
  list, so a relative backup path stops resolving. Fix:
  canonicalize `BACKUP_DIR` to absolute at startup. Third run:
  drill PASSED end to end (see Drill evidence).

## Drill evidence

- Backup (local synthetic dev DB only, 2026-11-22 01:52 PKT):
  `bash scripts/backup-scheduled.sh` with
  `STORAGE_SOURCE=/home/hatch/workspace/ap-invoice-exception-agent/apps/storage`
  (override REQUIRED — the worktree has no `apps/storage`, so the
  default run fails at the storage copy with `cp: cannot stat
  '.../apps/storage'`; the pg_dump half had already succeeded.
  Worktree gap, recorded — the script's default assumes a
  checkout with storage present). Result: `BACKUP OK` —
  `backups/backup-20261121-205243`, dump 112 K, sha256
  `52f9695d4042127553d1f938fe6b413b171e7536f3e6759e54a87074e62b1ecc`,
  storage 312 files / 7.7 M, manifest + storage.sha256 written.
  `backups/` is gitignored; the backup itself is NOT committed.
- Restore drill (same backup, 2026-11-22 01:52–01:54 PKT):
  `bash scripts/restore-drill.sh backups/backup-20261121-205243`
  — **PASSED** (exit 0, log
  `_bootstrap-logs/p1-restore-drill3.log`): (1) manifest SHA
  matches; (2) pg_restore into scratch DB
  `ap_invoice_restore_drill`, 8 s; (3) schema_migrations matches
  the repo (7 files); (4) FORCE RLS on all public app tables, 21
  policies (matches source); (5) storage copy matches
  storage.sha256; (6) audit hash chain intact for both tenants
  (tenant `1111…` 66 events, tenant `2222…` 0 events). Scratch
  DB dropped afterwards (verified: no `*restore*` database
  remains). Two earlier drill runs failed on script bugs, fixed
  in the slot (V3 above); the passing run is the third, on the
  same backup.
- Limitation (honest): step 5's per-invoice hash check covered
  0 documents — the dev DB's 22 invoices record a `file_sha256`
  but `storage_path IS NULL`, so no invoice row points at a file
  to check. The 312-file storage.sha256 list check passed, but
  the invoice↔file linkage was not exercised by this drill.
- A local synthetic drill is NEVER presented as a hosted
  restore. The hosted recovery gate stays OPEN (see
  `docs/recovery/GAP_REGISTER.md`).

## Probes (scratch tests, run once, NOT committed)

- Decision race probe (`test_p1_probe_decision_race.py`): ran
  once inside the FULL suite run (2026-11-22 ~01:41 PKT).
  Result: **race NOT reproduced** — the probe FAILED its own
  assertion: final invoice status `'rejected'` (exceptions
  `['approved', 'rejected']`), i.e. the correct outcome for that
  interleaving, not the `'approved'`-despite-rejection the probe
  asserts. The log's earlier "deterministic reproduction" wording
  was written before any run and is corrected here: the race is
  timing-dependent and did not reproduce in this single attempt.
  R1 stays a REPORTED finding on code reading (no invoice-row
  lock in `decide_exception`), without live reproduction evidence
  from this slot. Probe file deleted before commit.
- Pool starvation probe (`test_p1_probe_pool_starvation.py`): ran
  once inside the FULL suite run. Result: **starvation
  demonstrated** — test PASSED: five concurrent slow uploads held
  the pool and the sixth request returned 500 (its own
  assertions: sixth == 500, uploads all 202). Probe file deleted
  before commit.

## Test results

- RED (2026-11-22 01:05 PKT, implementation stashed, new tests in
  place; log `_bootstrap-logs/p1-red.log`): collection
  `ImportError: cannot import name 'ERPAdapterError' from
  'ap_invoice.integrations.erp'` — the whole new test module
  fails to import without the implementation. Honest scope: this
  RED proves the tests depend on the new F2 symbol; the F1-only
  assertion failure mode (PATCH on an approved invoice returning
  200 pre-fix) was NOT separately observed, because the module
  cannot import without the F2 symbol. Backup patch of the
  implementation saved first at
  `~/workspace/27pct-p1-backup.patch` (561 lines); stash pop
  restored the diff byte-identical (320 insertions, 66 deletions
  before the verification fixes below).
- GREEN, single file (RERUN, 2026-11-22 01:21 PKT, log
  `_bootstrap-logs/p1-green2.log`): **7 passed, 0 failed in
  67.11 s** (`tests/integration/test_p1_reliability.py`). The
  first post-fix attempt (log `p1-green.log`) went 5 failed / 2
  passed on the `_posting_row` test-helper bug (V2) and is
  superseded; an earlier attempt before the V1 fix hung on test
  3 (deadlock, killed after ~20 min at 2/7) and is superseded.
- FULL API suite (FULL, 2026-11-22 01:36–01:51 PKT, log
  `_bootstrap-logs/p1-full.log`): **1 failed, 322 passed, 3
  skipped, 877.18 s** (`pytest -q`, `PYTHONPATH=src`,
  `TMPDIR` under the worktree). The single failure is the
  scratch decision-race probe (R1 not reproduced — see Probes),
  which is deleted before commit, NOT a product test. All 7 new
  P1 tests pass inside the full run; the pool-starvation probe
  passes inside it too. No other failures.
- FULL attempt 1 (2026-11-22 01:22–01:33 PKT): killed by a VM
  replacement mid-run (runtime restart; Postgres binaries +
  `postgres` user wiped, cluster recovered per AGENTS.md —
  apt reinstall, `postgres` uid 999, `.pgdata` already 999:993,
  both DBs READY). The partial log showed ~30% progress with
  two `F` markers in the stream but no summary, so the two
  failures are UNIDENTIFIED — the clean re-run above (1
  failure, the race probe) is the authoritative result; the
  extra `F` in the killed run is not explained by it and may
  have been a flake under pre-restart load or restart-related.
- ruff (CI scope, `ruff check src tests`, log
  `_bootstrap-logs/p1-ruff.log`): **clean, exit 0** ("All checks
  passed!").
- mypy (CI scope, `mypy src`, log `_bootstrap-logs/p1-mypy.log`):
  **clean, exit 0** ("Success: no issues found in 42 source
  files").
- docker-smoke.yml: YAML parse-validated locally (both push and
  PR triggers carry all 7 paths incl. the 5 new ones). No CI run
  — branch pushes run no workflow (push trigger is `main` only).
- Web checks NOT run: no frontend code changed (no vitest /
  eslint / tsc — out of scope for this workstream).

## Files changed

- `apps/api/src/ap_invoice/services/invoices.py` — F1: approved
  joins the terminal set in `patch_invoice_fields`; `FOR UPDATE`
  row lock in `patch_invoice_fields` + `rematch_invoice`.
- `apps/api/src/ap_invoice/integrations/erp.py` — F2:
  `ERPAdapterError`, advisory-locked `post_draft`, failed-row
  re-post by UPDATE.
- `apps/api/src/ap_invoice/services/erp_posting.py` — F2:
  `record_posting_failure`, same-key retry, permanent-failure
  guard; V1: failure recorded by the route, not the service
  (`PostingError.adapter_error`).
- `apps/api/src/ap_invoice/api/invoices.py` — V1 only: the
  `POST /invoices/{id}/post` route records the failed attempt
  after rollback (same pattern as the upload route's storage
  failure recording).
- `apps/api/tests/integration/test_p1_reliability.py` — 7 new
  tests (F1 × 2, F2 × 5); V2: `_posting_row` uses `dict_row`.
- `.github/workflows/docker-smoke.yml` — 5 new trigger paths
  (push + PR).
- `docs/erp/ADAPTER_CONTRACT.md`, `docs/erp/CONTRACT_TEST_PLAN.md`,
  `docs/erp/INTEGRATION_DESIGN.md` — ERP design docs (copied from
  branch `docs/erp-design`).
- `docs/recovery/RECOVERY_SPEC.md`,
  `docs/recovery/RESTORE_VERIFICATION.md`,
  `docs/recovery/GAP_REGISTER.md` — recovery preparation.
- `docs/project/27PCT_P1_LOG.md` (this file),
  `docs/project/27PCT_P1_RELIABILITY_REVIEW.md` — review + log.
- `scripts/restore-drill.sh` — new; V3: `schema_migrations`
  excluded from the FORCE RLS check, `BACKUP_DIR` canonicalized
  to absolute.
- NOT committed: the two scratch probe files (deleted — see
  Probes); `backups/` (gitignored, local drill artifact);
  `_bootstrap-logs/` (gitignored, verification logs);
  `apps/api/.venv`, `apps/web/node_modules` (symlinks, untracked).

## Blockers

- None open for this branch. Environment incident during
  verification (VM replacement ~01:33 PKT, 2026-11-22): Postgres
  binaries + `postgres` user wiped mid-FULL-run; recovered by
  apt reinstall (`postgres` uid 999, `.pgdata` already 999:993),
  both DBs READY. The killed FULL attempt is superseded by the
  clean re-run (see Test results).

## Founder decisions needed

1. What happens when an APPROVED invoice needs a field correction?
   (F1 blocks it today. Options: keep blocked and define an
   "un-approve" / re-approval workflow, or allow correction with
   automatic approval reset + re-approval. Founder decides.)
2. RPO 24 h / RTO 48 h targets, backup location, who holds backup
   credentials, and the hosted backup schedule (7 daily + 4 weekly
   proposed) — all still owed before the first real-data pilot.
3. A free Supabase slot (or paid upgrade, or pause/deletion) for a
   restore target — none exists today.
4. `render.yaml` validation route (needs Render access).
5. R1 fix ownership + R3 upload restructure design review.
