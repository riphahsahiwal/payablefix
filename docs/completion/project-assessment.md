# PayableFix — Project Assessment (Phase A)

**Status: BASELINE ASSESSMENT ONLY. No code was changed for this
document. No production changes were made. This is the audit the
founder ordered before any further implementation.**

- Date: 2026-11-18
- Branch: `docs/project-assessment` (from `main` @ `f2ced52`)
- Method: read-only inspection of the whole repository by 8 parallel
  domain reviewers, plus fresh test, lint, and build runs by the
  parent agent. No tests were run by the reviewers; all pass/fail
  claims in this document come from the parent agent's own runs in
  §5, or are explicitly marked as unverified.
- Status labels used: VERIFIED · IMPLEMENTED_NOT_VERIFIED ·
  PARTIALLY_IMPLEMENTED · NOT_IMPLEMENTED · BLOCKED_BY_FOUNDER ·
  REQUIRES_EXTERNAL_VALIDATION

## In plain English

PayableFix is a real, working product for its current job — a
restricted demo for two people with synthetic data. The invoice
checking, approval limits, segregation of duties, and audit trail
all exist in code and are substantially tested.

It is not yet a product you can sell. Five things stand in the way:
two security blockers — the approval limit can be bypassed when an
invoice has no total or a foreign currency, and a failed sign-out
can leave the user signed in; there is no hosted backup (if the
hosted database vanished, the pilot's work would be gone); scanned
invoices cannot be read reliably enough yet; the documentation
describes an older version of the product in several important
places; and nobody outside the team has used it or been asked
whether they would pay for it.

The rest of this document is the evidence for that summary, section
by section, with file names and line numbers so any claim can be
checked.

## 1. Executive summary

### What is true

- All 23 API routes and all 10 web routes exist in code.
- The financial controls exist in code: Decimal-only money, approval
  limits, segregation of duties, hash-chained append-only audit,
  tenant isolation through RLS.
- The Calm Finance UI exists on every route, with loading, error,
  and empty states.
- The test suite exists in source: 254 API cases, 118 web cases,
  38 E2E cases (see §5 for what actually passed when run).
- The 6-hourly monitoring workflow is enabled and its first manual
  run passed.
- The validation kit (7 documents) exists on its branch and is
  honestly labelled blank. Zero interviews, zero prospects, zero
  price.

### What is not true (or not yet true)

- The product is not backed up on hosted infrastructure. The founder
  deferred hosted backups and restores, and that decision is still in
  force. This is the single largest risk.
- Scanned invoices are not production-ready. Overbilling recall on
  the realistic test set is 0.5833 (and 0.75 on an unpreserved
  rerun) against the project's own ≥0.95 gate. Hosted runs
  text-layer only, so scans land as `failed` and need manual entry.
- The documentation is materially stale. The README still says
  pre-MVP, Vercel, PaddleOCR, and a hosted LLM. PLAN.md contradicts
  itself. API.md omits routes and misstates limits.
- Three security findings need fixing, two of them blockers (see
  §6): the approval limit check fails open on a null limit, a null
  total, or a foreign currency (an ordinary approver can approve an
  over-limit amount — confirmed by local regression runs); and a
  failed sign-out leaves the Supabase session alive so the next page
  load silently re-authenticates (confirmed by local reproduction).
  The third is the JavaScript-readable token cookies with no
  Content-Security-Policy — real, but needing an XSS hole that does
  not exist.
- No coverage is measured anywhere. E2E and the evaluation harness
  do not run in CI.

### Overall judgment (auditor judgment, not a measured metric)

- The restricted synthetic demo as a product: **~80% complete**.
- Customer-pilot readiness: **~25%**.
- The gap between the two numbers is the work that matters: backup
  and recovery, OCR production-readiness, hosted session
  verification, external validation, and documentation accuracy.

## 2. Features implemented

Everything below was found in code by the audit, with the evidence
noted. "Implemented" means the code exists; whether it passes its
tests is §5, and whether it is verified live is §5 and the
unverified-items register.

### Authentication and authorization — VERIFIED in code

- Supabase Auth verification: HS256 via secret, ES256/RS256 via
  JWKS, checking signature, expiry, audience, and issuer
  (`apps/api/src/ap_invoice/supabase_auth.py`).
- Password login refused with 403 when the hosted provider is
  Supabase; stub auth locked out of hosted environments at startup.
- Tenant comes from the user's memberships; the `X-Tenant-ID` header
  must match one of them. Every router sets the RLS context before
  querying.
- Role gating: decisions and ERP posting require Approver or Admin;
  settings changes require Admin.
- Clerk cannot approve: router-level role check plus a service-level
  re-check. Approvers cannot approve their own uploads: the decider
  may not be the uploader or the last field editor, enforced with a
  row lock.
- Invalid tokens are rejected: missing, malformed, forged, and
  expired tokens all fail closed in both auth providers.

### Invoice processing — VERIFIED in code

- Upload with a 10 MB cap, extension allowlist, magic-byte check,
  SHA-256 dedupe (second upload of the same file returns 409).
- Text-layer extraction plus four OCR engine values in code
  (`rapidocr`, `tesseract`, `paddleocr`, `text_layer`); default is
  `rapidocr` locally, `text_layer` on hosted.
- Deterministic four-leg matching (PO, GRN, contract price,
  tax/total) as a pure function with no I/O, no LLM, and no
  randomness. Eleven reason codes.
- Duplicate detection in three layers: file hash, same
  vendor + invoice number + total, and the matching engine's
  `DUPLICATE_INVOICE` reason.
- Exception review, approval, and rejection, with the approval
  dialog showing the invoice total, the approver's limit, and the
  reason together.
- Mock ERP adapter only: deterministic `MOCK-<hash>` draft ids,
  idempotency keys, no HTTP call to any real ERP.

### Money and audit — VERIFIED in code

- Money is Decimal-only: floats are rejected, amounts quantize to
  4 decimal places, the database stores `numeric(18,4)`.
- Every state change writes an audit event in the same transaction.
  Events are hash-chained (`SHA256(prev_hash || canonical_json)`),
  a trigger blocks UPDATE and DELETE on the audit table, and a
  verification endpoint exists.
- The MCP server exposes six read-only, tenant-scoped tools, and
  every call is audited with the same chain formula.

### Storage — VERIFIED in code

- Private bucket `invoice-originals`, tenant-scoped keys, no signed
  or public URL ever minted. Downloads go through an authenticated
  API route after a tenant-scoped lookup; a cross-tenant request
  returns 404, indistinguishable from not-found.

### Frontend — VERIFIED in code

- All 10 routes: dashboard, invoices, invoice detail, exceptions,
  exception detail, approvals, audit, master-data, settings, login.
- Calm Finance token system in `globals.css`, with the design-system
  document matching the CSS.
- 320px reflow fixes present. Loading, error, and empty states on
  all routes. Keyboard navigation on the exceptions queue (J/K/A/R),
  skip link, visible focus, ARIA live regions and labels.
- Money formatting: null shows "—", two decimal places, US-style
  grouping (explicitly not lakh/crore), amounts kept as strings.
- Dates render in the viewer's local zone with the zone named.

### Monitoring — VERIFIED in code

- GitHub Actions workflow `.github/workflows/monitoring.yml`:
  schedule `17 */6 * * *` UTC plus manual dispatch, minimal
  permissions, no overlapping runs, 15-minute job timeout, no
  secrets. It checks the Netlify site and login page, the Render
  health endpoint (all five fields), and the auth path expecting
  403. First manual run `44229618098` passed (recorded in
  PLAN.md/MONITORING.md; live fact requires external validation).

### Documentation that is current

- `MEMORY.md` is the most current root document (chronology through
  the 2026-11-18 monitoring enablement).
- The `docs/operations/` set (OPERATIONS, MONITORING,
  INCIDENT_RUNBOOK, RECOVERY, RELEASE_CHECKLIST) is current overall
  and honest about its limits, including the 6-hour detection window
  and no claim of 24/7 coverage.
- The production-verification report is honest about what it did not
  check (expired session not performed, dark mode not checkable live,
  no production screenshots as files).
- The validation kit (7 files, branch `docs/validation-kit`) states
  in every header that no interviews, sessions, prospects, or results
  exist.

## 3. Features partially implemented

### General rate limiting — PARTIALLY_IMPLEMENTED

Only login (5 per minute per IP and per email) and upload (10 per
minute per user) are limited. The 120 requests-per-minute general
limit that API.md claims does not exist. The limiter is in-memory,
per-process, and resets on restart.

### Error envelope — PARTIALLY_IMPLEMENTED

The API's error envelope applies everywhere except 422 validation
errors, which return FastAPI's default shape. API.md does not state
this exception. The 429 response carries `retry_after_seconds` in
the body but no `Retry-After` header.

### Terminal-state guard — PARTIALLY_IMPLEMENTED

Correcting invoice fields refuses posted or rejected invoices, but
re-running the match does not: it can delete open exceptions and
re-run on a posted or rejected invoice, overwriting its status.

### Explainer checkpoint — PARTIALLY_IMPLEMENTED

The explanation agent has a human-checkpoint step, but the code
auto-confirms it immediately. No API route exposes the confirmation
to a human. Text-only impact, but the safety narrative overstates
the control.

### Dark mode — PARTIALLY_IMPLEMENTED

The full dark token set exists and dark-mode accessibility tests
exist, but there is no in-app toggle (operating-system setting
only), dark tests cover only 3 of 9 routes, and the production dark
render has never been seen live.

### Session expiry — PARTIALLY_IMPLEMENTED

Expiry is enforced on sign-in and on page load, but a session that
expires mid-use shows error boxes on data queries instead of
redirecting to login. There is no global 401 handler. The regression
tests for this exist only on the unmerged branch
`chore/session-expiry-test`, in stub mode only, and hosted Supabase
session expiry has never been verified live.

### Monitoring coverage — PARTIALLY_IMPLEMENTED

The 6-hourly probe checks three endpoints. It does not measure
latency, storage availability, error-rate trends, failed uploads,
matching failures, rate-limit events, or resource use. Those are
manual weekly checks at best. Notifications are email-only, and the
Netlify, Render, and Supabase notification settings are unconfirmed.

### Evaluation harness — PARTIALLY_IMPLEMENTED

The harness computes field precision/recall, line-item accuracy,
per-reason scores, duplicate recall, overbilling recall, and the
false-auto-approval rate. It does not compute the manual-review rate,
exceptions per 100 invoices, latency percentiles, LLM cost per
invoice, or duplicate precision, although the docs name them. The
engine used is not recorded in eval reports. The realistic test
set's failure list is empty even where the recall numbers show
misses, because the tolerant scoring policy counts a fail-safe as a
pass.

### Database details — PARTIALLY_IMPLEMENTED

- The app role holds UPDATE on `audit_events`; the append-only
  trigger is the only barrier to audit edits. The docs wrongly say
  no UPDATE grant exists.
- The `/health` schema version is a table-existence heuristic, not
  a ledger check; a half-applied migration set can still report
  `v1+v2-applied`.
- The seed script will wipe any database its connection string
  points at; it checks nothing about the target.
- One applied migration was edited after it was applied, against
  the forward-only rule (a guarded no-op locally, but the drift is
  masked by the test setup rebuilding from scratch).
- The migration list exists in three places (deploy script, test
  setup, one-off hosted scripts) instead of one.

## 4. Features not implemented

Checked and absent — the audit looked for each of these and did not
find it.

### Backup and recovery — NOT_IMPLEMENTED as a hosted capability (BLOCKED_BY_FOUNDER)

- No hosted backup exists. No hosted restore has ever been performed.
- No backup policy, restore runbook, or recovery test report exists
  under `docs/operations/` (the files the master prompt asks for do
  not exist yet).
- No RPO or RTO targets exist. No encryption of backup files is
  specified anywhere. Retention (7 daily + 4 weekly) exists only in
  a local script that has never been installed for the hosted
  project.
- Local scripts and a local drill exist and passed locally in
  2026-11-15 (counts matched, document hashes matched, audit chain
  intact, restore about 5 seconds). That proves the local procedure
  works on dev data. It proves nothing about the hosted project.
- If the hosted database vanished today, everything since seeding
  would be permanently lost: uploads, files, corrections, decisions,
  ERP postings, audit events, Auth identities, and membership
  changes. Only the seed data is recreatable.
- A structural blocker: there is no free Supabase project slot for
  a restore target. The organisation already holds CaseThread and
  the PayableFix pilot against the 2-project free allowance. A
  restore target needs a pause, a deletion, or a paid upgrade — each
  a founder decision.

### Evaluation documentation — NOT_IMPLEMENTED

- `docs/evaluation/` does not exist. No EVALUATION_PLAN.md,
  RESULTS.md, or FAILURE_ANALYSIS.md. The closest equivalents are
  the eval README, the test-plan document, and per-run report files.
- Due-date extraction does not exist anywhere in the code, the eval,
  or the docs. Subtotal, currency, and PO reference are extracted
  but never scored.
- The matching contract README that the project's own AGENTS.md
  tells developers to read does not exist.

### ERP integration — NOT_IMPLEMENTED (by design for the MVP)

- No real ERP adapter exists. No integration contract document
  exists (`docs/architecture/ERP_INTEGRATION_STRATEGY.md` is absent).
  No sandbox, no posting to a real ERP, no reconciliation with a
  real system.

### Commercial readiness — NOT_IMPLEMENTED

- **No price is set.** A repo-wide search finds no product price, no
  per-seat, per-invoice, or per-month figure, no tiers, and no
  subscription amount. The paid-pilot criteria document states twice
  that the price is to be decided. PKR 500,000 is the approver
  limit — a financial control, not a price.
- No service-level agreement (explicitly disclaimed), no contract or
  terms of service, no privacy policy, no data-processing agreement,
  no acquisition channel, no sales process, no cost-at-scale model.

### Frontend gaps — NOT_IMPLEMENTED

- Backlog item B1 is not fixed: the exception-detail page still
  shows "Invoice total —" while the invoice loads. The fix already
  exists in the codebase in principle (the exception object carries
  `invoice_total` and the list page uses it); the detail page never
  reads it.
- No global error boundary, no offline handling, no in-app theme
  toggle, no global 401/session-expiry interceptor.
- The invoice-detail page silently renders "No exceptions on this
  invoice" if the exceptions fetch fails, and the exceptions list
  silently drops the segregation-of-duties detail if that fetch
  fails. The server still enforces both; the user just is not told.

### Testing and CI gaps — NOT_IMPLEMENTED

- No coverage is measured anywhere: no coverage flags, no coverage
  service, no coverage gate in CI. The coverage targets exist only
  as prose in RULES.md and TESTING.md.
- E2E does not run in CI. The evaluation harness does not run in
  CI. The false-auto-approval = 0 hard gate is not enforced on any
  merge.
- No dependency-vulnerability scanning runs in CI (`pip-audit` is a
  dev dependency that is never invoked; no `npm audit`; no
  Dependabot step). The secret scan is a five-pattern grep, not a
  scanner.
- No standalone TypeScript check step in CI; type safety rests on
  the production build's implicit check.

### Documentation gaps — NOT_IMPLEMENTED

- Root `PROGRESS.md` does not exist (only `docs/PROGRESS.md`, whose
  latest entry is 2026-11-17 00:42).
- Architecture decision records 001–004 and 006 do not exist,
  although the index claims them as accepted. Only 0005 exists.
- The Postman collection, the `docs/flows/` diagrams, the
  `docs/img/` screenshots, and the `LICENSE` file the README points
  to are all absent.
- The follow-up findings and backlog documents exist only on the
  unmerged branch `chore/session-expiry-test`; the validation kit
  exists only on `docs/validation-kit`. Neither is findable from
  `main`.

## 5. Verified functionality (fresh runs, 2026-11-18)

This section is the parent agent's own evidence, run fresh for this
assessment. Everything else in this document is audit evidence from
reading code and docs.

**TEST RESULTS — FINAL for this assessment.** All suites were run
fresh on 2026-11-18. API, web, lint, and build are complete. E2E
was run twice (see below).

### Completed runs

- **E2E run 2: 39 passed, 0 failed** (11.2 minutes, exit 0, no
  retries, no flaky tests). Command: `make e2e`. Full output
  preserved at `docs/completion/evidence/e2e-run2-2026-11-18.log`.
  This is the authoritative E2E result.
- **E2E run 1: 38 passed, 1 failed** (11.9 minutes). The single
  failure was `e2e/a11y.spec.ts:55` — "exception detail page has no
  accessibility violations". An isolated rerun of that one test
  **passed** (2 passed: setup + the test, 1.1 minutes), and run 2
  passed it as part of the full suite. The failure did not
  reproduce. Its failure output and trace were lost — the isolated
  rerun overwrote the `test-results/` directory that held them, a
  process mistake recorded here so it is not repeated: preserve
  `test-results/` before any rerun. Run 1's verdict is therefore:
  **one unreproduced a11y failure, not a confirmed defect**. If it
  recurs, the full log must be kept and the violation named before
  any fix is attempted.
- **API tests: 252 passed, 2 skipped, 0 failed** (254 collected).
  Command: `make test-api` (run from the repo root; runs pytest in
  `apps/api`). Duration 308 seconds. The 2 skips are both
  environment-gated and expected: the PaddleOCR test (PaddleOCR is
  not installed on this VM) and the live hosted-bucket test (needs
  hosted credentials; run via `run-live-storage-test.py` only).
  This supersedes the "251 passed / 3 skips" figure quoted in
  earlier documents — the fresh run is authoritative. The earlier
  run of the same command that showed 1 failure and 94 errors was
  invalid: the local database was down (see the environment note).
- **Web tests: 118 passed, 0 failed** (18 files). Command:
  `make test-web`. Duration about 36 seconds.
- **Lint: clean.** `ruff check` passed; `mypy` passed on 42 source
  files; `eslint` passed with no output. Command: `make lint`.
- **Production build: passed.** All 11 routes built (dashboard,
  invoices, invoice detail, exceptions, exception detail, approvals,
  audit, master-data, settings, login). Command: `pnpm build` in
  `apps/web`. The build is also the effective type check, since CI
  has no standalone `tsc` step.

### Count discrepancies resolved by running

- **Web 116 vs 118:** resolved in favour of 118. The audit's static
  count of `it()` sites found 116; the runner reports 118 passed.
  The two extra cases come from `it.each` expansion the static count
  missed. The reported "118/118" is correct.
- **E2E 40 vs 38:** resolved in favour of 38 spec tests. The audit's
  grep found 38 real `test('…')` calls; the "40" came from counting
  two `.test()` regex calls in `screen-reader.spec.ts` (lines 207,
  211) as tests. The runner lists 39 tests because it also counts
  the auth-setup test (`auth.setup.ts:21`, "authenticate roles").
  The true count is **38 spec tests + 1 setup test = 39 listed**.
  Report them separately: **spec tests 38/38 passed (run 2);
  setup test 1/1 passed**. The earlier "40/40" claim is withdrawn
  — it was a miscount, and run 1 was not 40/40 in any case.

### Environment note (2026-11-18)

A VM replacement had again removed the PostgreSQL binaries and the
`postgres` OS user while the data directory survived. The first API
test run therefore failed with 94 connection errors (all
"Connection refused") and is not a valid result. The runtime's own
package replay restored PostgreSQL; the local cluster was restarted
with `scripts/db-start.sh` (migrations up to date) and the suite was
re-run. This is the third occurrence of the same failure mode; the
recovery path is documented in `~/AGENTS.md`.

## 6. Security assessment

The audit followed the security-review discipline: high-confidence
findings only, data flow researched before flagging. No Critical or
High findings. Three Medium findings are the material items. Two of
them — F1 and F3 — are flagged as **security blockers** under the
founder's criterion (a confirmed unauthorized financial decision,
and confirmed access to protected data after logout), with the exact
scope and the containment recommendation stated in each finding.
F2 is Medium and not a blocker: it needs an XSS hole that does not
exist.

### The seven verification properties

1. **Clerk cannot approve — VERIFIED.** Router role check plus
   service re-check.
2. **Approvers cannot exceed their limits — NOT HELD in the edge
   cases (see F1).** The check exists for the normal path and is
   covered by an existing test, but a null limit, a null total, or
   a foreign currency each bypasses it — all three confirmed by
   local regression runs.
3. **Users cannot access another tenant's data — VERIFIED in code.**
   Tenant-scoped queries, RLS on all 20 tables with FORCE RLS, a
   non-superuser app role, and the RLS context set in every router.
   Hosted wiring needs external confirmation.
4. **Users cannot approve their own uploads — VERIFIED.** Uploader
   and last field editor are both blocked, with a row lock.
5. **Expired sessions cannot access protected routes — VERIFIED in
   code, NOT VERIFIED live on hosted Supabase.** Expiry is enforced
   by the token verifier; the frontend treats a failed session check
   as unauthenticated and redirects. Live hosted behaviour has never
   been verified.
6. **Invalid tokens are rejected — VERIFIED.** Missing, malformed,
   forged, and expired tokens fail closed in both providers.
7. **Unauthorized document access is blocked — VERIFIED at the API
   layer.** Downloads require an authenticated, tenant-scoped
   lookup. The bucket's `public=false` setting is a dashboard value
   with no expression in the repo and needs external confirmation.

### Findings

**F1 — SECURITY BLOCKER. Approval-limit check fails open on a null
limit, a null total, and any non-PKR currency.**
Endpoint: `POST /api/v1/exceptions/{id}/decision`
(`apps/api/src/ap_invoice/api/exceptions.py:73-92`). Service:
`decide_exception` (`apps/api/src/ap_invoice/services/exceptions.py:
104-179`); the limit arrives from the caller's membership row
(`apps/api/src/ap_invoice/api/deps.py:134-139`). The check
(lines 170-179) only fires when the limit and the total are both
non-null, and it never looks at currency (the SELECT at lines
125-131 fetches invoice number, total, and uploader — no currency).

Three edges, each confirmed by a safe local regression run
(temporary pytest file against the local test database, deleted
afterwards, not committed — see evidence below):

- **F1a — null limit.** A fresh approver membership with
  `approval_limit = NULL` approved an invoice totalling about
  PKR 1,298,000 (contract price 10,000, invoice unit price 11,000):
  `200 {"status":"approved","decision":"approve","audit_event_id":6}`.
  The seeded approver (limit PKR 500,000) is correctly blocked on
  the same invoice (`APPROVAL_LIMIT_EXCEEDED`, covered by the
  existing test `test_decision_approval_limit`). A null-limit
  approver is silently unlimited.
- **F1b — null total.** An invoice with `total = NULL` and an open
  exception was approved by the seeded approver (limit PKR 500,000):
  `200 {"status":"approved","decision":"approve","audit_event_id":1}`.
  A missing required amount must not result in an unauthorized
  approval — here it does.
- **F1c — foreign currency.** An invoice with currency USD and total
  400,000 was approved by the seeded approver:
  `200 {"status":"approved","decision":"approve","audit_event_id":1}`.
  USD 400,000 is worth far more than PKR 500,000 at any realistic
  rate, but the numeric comparison (400,000 < 500,000) passes it.

**Does a null limit intentionally mean unlimited, and for whom?**
No — not for approvers. The documented intent is that only admin is
unlimited: the service docstring says "the invoice total must be
within their approval limit (admin exempt)", the seed gives admin a
NULL limit and the approver PKR 500,000.00, and the hosted pilot's
approver limit is PKR 500,000. NULL is the correct value for admin
(exempt by the `role != "admin"` guard) and for clerk/viewer (who
cannot decide at all). For an approver, NULL is an accident of the
nullable column plus the `approval_limit is not None` guard — nothing
in the code or docs says it means unlimited, and nothing validates
that an approver has a limit. No code path creates memberships (no
membership endpoint, no INSERT in `src/`), so a null-limit approver
can only arise from a manual database row — a latent risk, not an
active hosted exposure: the hosted pilot has exactly 2 memberships
with correct limits. The fix must make NULL a hard stop for
approvers, not a pass.

**Can a null total reach a decision through the normal flow?**
Yes — end to end, with no direct database access. Extraction only
requires `invoice_number`; a missing total is stored as NULL
(`_dec(None)` returns None, `services/invoices.py:666`, and the
column is nullable — migration v1 line 127). The matching engine
then flags the missing total as `LOW_CONFIDENCE`
(`domain/matching.py`, `_check_confidence`: any required field with
a null value produces a finding), which creates an open exception
through the normal upload → extract → match pipeline. The approver
then decides on that exception with no amount check. A missing
total is a routine extraction outcome, not an edge case.

**Can a foreign-currency total reach a decision?** Yes. Matching
emits `CURRENCY_MISMATCH` when the invoice currency differs from
the PO currency (`domain/matching.py:241`), and the seed itself
contains a USD invoice (INV-2026-207, "Currency mismatch (USD
invoice against a PKR PO)"). The decide path never reads the
currency, so any non-PKR total below 500,000 numerically passes a
PKR 500,000 limit.

**Financial effect.** Approving the last open exception flips the
invoice to `approved` in the same transaction, making it eligible
for ERP posting. The posting step still needs a separate human POST,
but the approval gate — the control that was bypassed — is the one
that is supposed to stop an over-limit invoice.

**Containment (for founder approval, before any fix lands).**
(1) A read-only hosted check for open exceptions on invoices with
a NULL total or a non-PKR currency, to establish whether any
qualifying invoice is currently open on hosted — this assessment
did not query hosted data, so current hosted exposure is
REQUIRES_EXTERNAL_VALIDATION. (2) Do not create approver
memberships with a NULL limit, and audit the membership table for
nulls (founder action). (3) The fail-closed fix is the first item
of the execution plan (§13.A): require a non-null limit for
non-admin approvers, require a non-null total before approval, and
compare amounts only in PKR (or refuse non-PKR decisions until a
conversion rule exists).

**F2 — Medium, NOT a security blocker. Access and refresh tokens
live in JavaScript-readable cookies.**

**Where tokens are stored.** Two cookies, both set with
`document.cookie` (JavaScript-readable by construction):
- `ap_token` (`apps/web/lib/api.ts:30-36`): the access token the API
  client sends. Attributes: `SameSite=Lax`, path-wide, session
  lifetime (no Max-Age/Expires — closing the browser clears it).
  No `HttpOnly`, no `Secure`. The file header says so explicitly:
  "DEMO-ONLY: this is not an HttpOnly cookie, so JavaScript can
  read it" and "Never store the token in localStorage" — localStorage
  is not used for tokens anywhere.
- `sb-ap-invoice-auth-token` (`apps/web/lib/supabase.ts:55-72`): the
  Supabase session JSON (access token **and refresh token**), held
  through a cookie-backed storage adapter instead of localStorage.
  Same attributes: `SameSite=Lax`, path-wide, session lifetime, no
  `HttpOnly`, no `Secure`. The header documents it as "the accepted
  trade-off of the existing token/cookie architecture".

**How tokens are transmitted.** `apiFetch` (`lib/api.ts`) adds
`Authorization: Bearer <token>` on every API call. The cookies
themselves are never sent to the API: the API is a different origin
(Render) from the web app (Netlify), and the client sends no
credentials mode — the token reaches the API only in the header.
The cookies authenticate only to the web origin.

**Content Security Policy and headers.** None. `next.config.ts`
sets only `reactStrictMode: true`; `netlify.toml` has no headers
section. There is no Content-Security-Policy, no
X-Content-Type-Options, no frame-ancestors — only Next.js/Netlify
defaults. A Content-Security-Policy is the single most effective
mitigation for the XSS class this finding depends on, and it is
absent.

**Token lifetime.** Supabase access tokens use Supabase's default
expiry (3,600 seconds; the hosted project's Auth setting was not
read — external validation). The refresh token is long-lived and
rotates under `autoRefreshToken: true` — it stays valid until
revoked. Stub-mode tokens last 8 hours
(`jwt_expiry_hours: int = 8`, `apps/api/src/ap_invoice/config.py:56`).
Theft window: an access token alone is worth at most 1 hour
(Supabase) or 8 hours (stub); a stolen refresh token is worth
fresh access tokens indefinitely, until revoked. The refresh token
in a JavaScript-readable cookie is the multiplier.

**Actual XSS exposure.** No XSS vector was found. Zero
`dangerouslySetInnerHTML`, `innerHTML`, `document.write`, or
`eval(` in `apps/web/app`, `lib`, or `components`, and React escapes
rendered text by default, so user-controlled strings (invoice
numbers, vendor names, reasons) render as text. Exploitation needs
an XSS hole first — through a future code change, a dependency, or
a new renderer — and none exists today. That is why this is Medium
and not High, and not a blocker.

**Normal Supabase behavior vs an exploitable weakness.** This is
Supabase's standard browser-auth exposure, not an exotic flaw.
`supabase-js`'s default storage is `localStorage`, which is also
JavaScript-readable; the app's cookie storage is the same exposure
class, marginally better (origin-scoped cookies, `SameSite=Lax`,
session lifetime, no localStorage). The HttpOnly pattern
(`@supabase/ssr`) is the recommended hardening, not the default.
ARCHITECTURE.md §11 claims secure HttpOnly cookies via Supabase SSR
helpers — that claim is wrong today, and the code headers say so.
The weakness is real and documented in the code as a planned
hardening (`docs/implementation-contract.md` §6), but it is not
currently exploitable without an XSS hole.

**Fix options (no rewrite recommended without this analysis).**
(a) Add the `Secure` flag (one line; hosted is HTTPS, but local
development is HTTP, so it needs to be environment-conditional or
local login breaks). (b) Add a Content-Security-Policy and security
headers (defense-in-depth against the XSS class; moderate effort —
the policy must allow the app's own scripts/styles and the API
origin; risk is breaking the app if the policy is too strict).
(c) Supabase SSR HttpOnly cookies (the real fix: tokens never
readable by JavaScript; complexity is real — middleware plus a
server/client split, the `apiFetch` Bearer flow changes to a
cookie-based or server-proxy flow, the stub-mode flow needs a
parallel HttpOnly path, and the E2E auth setup needs updating;
compatibility: the API already verifies Supabase JWTs, so the token
format does not change — only how the browser carries it). Do (a)
and (b) first; treat (c) as a deliberate architecture change with
its own review, not a quick patch.

**F3 — SECURITY BLOCKER (bounded scope). Logout can leave the
Supabase session alive, and the next page load silently
re-authenticates the user.**

**Exact implementation.** `apps/web/lib/auth.tsx:103-112`:
`logout()` clears the API token synchronously (`clearToken()`) and
sets the user to undefined, then calls `sb.auth.signOut()` with no
options and swallows any error (`.catch(() => {})`).

**What the library actually does.** Installed `supabase-js`
2.119.0 (`GoTrueClient.js`, `_signOut`): the default scope is
`global`. Its own documentation states: "With the default `global`
scope, `signOut()` while offline returns an error and keeps the
user signed in. To sign out regardless, fall back to
`signOut({ scope: 'local' })` when the call returns an error."
The code confirms it: on a non-401/403/404 error (network failure,
5xx) it returns early **without removing the local session**; the
session is removed only when the server revocation succeeds or the
server says the session is already gone. The app therefore calls
the one variant that can fail while keeping the session, and
ignores the failure.

**Three layers, distinguished.**
- *Local credential cleanup:* `ap_token` is always cleared
  synchronously, even when sign-out fails. The earlier audit wording
  ("the local session survives") was imprecise: the API token is
  gone, but the **Supabase session cookie**
  (`sb-ap-invoice-auth-token`) survives a failed sign-out, because
  only `signOut()` removes it and the failed call does not.
- *Refresh-token revocation:* server-side, global scope (revokes
  all sessions on all devices), best-effort, errors swallowed. On
  failure the refresh token is **not** revoked.
- *Previously issued JWT validity:* an access token stays valid
  until it expires, whatever sign-out does. The library documents
  this: "the access token JWT will be valid until it's expired.
  When the user signs out, Supabase revokes the refresh token and
  deletes the JWT from the client-side. This does not revoke the
  JWT and it will still be valid until it expires." Supabase access
  tokens default to 1 hour (hosted setting not read); stub tokens
  last 8 hours (`jwt_expiry_hours: int = 8`). The API verifies
  tokens statelessly (signature, expiry, audience, issuer —
  `supabase_auth.py:163`) and keeps no revocation list, so it
  cannot tell a signed-out token from a live one.

**Can users still access protected data after signing out?**
(a) Failed sign-out, same browser, next page load: **yes —
reproduced locally.** A temporary vitest test (deleted afterwards,
not committed) modelled the failed global sign-out — `signOut`
resolving with an error while `getSession` keeps returning the
session, exactly as the real client behaves. After `logout()`,
a fresh provider mount restored the user (clerk@demo.test); the
test asserting the user stays undefined **failed**. The mount
effect (`auth.tsx`, `getSession` → `setToken` → `getMe`) is the
silent re-authentication path. (b) Successful sign-out, copied
JWT used directly against the API: **yes, until expiry** (1 hour
Supabase, 8 hours stub) — standard JWT behaviour, not a defect in
the sign-out code, but a window the design accepts. (c) Stub mode
(local dev / E2E only): no server revocation exists at all;
logout is client-side only and the 8-hour token remains valid —
never hosted, but the window is the longest.

**Scope and containment.** The blocker is bounded: it needs a
failed sign-out network call **and** the same browser afterwards,
so it is a shared-device / flaky-network risk rather than a remote
exploit. For a 2-user restricted demo on trusted devices the
practical exposure is small, but the mechanism is confirmed and
the founder's criterion (access to protected data after logout)
is met. Containment for founder approval: on sign-out error, fall
back to `signOut({ scope: 'local' })` — which removes the local
session before the network call, per the library's own guidance —
and/or unconditionally remove the session cookie on logout, and
surface a sign-out failure to the user instead of swallowing it.
Note the semantic change: `local` scope signs out only this
device, while the current `global` default signs out all devices;
the fix should choose deliberately, not silently.

**F4 — Low. Uploads are fully buffered in memory before the 10 MB
check.** The file is read before any size check; rejection happens
later. Authenticated-only and rate-limited, so Low.

**F5 — Low. Rate limiting covers only login and upload.** No limits
on decisions, postings, patches, `/auth/me`, lists, or downloads.
The limiter is in-memory and per-process. The client IP is taken
from `X-Forwarded-For`, which the client controls — the per-email
key is the real backstop.

**F6 — Low. Unauthenticated `/health` discloses internals.** It
returns database status, schema version, LLM provider, and ERP
adapter with no auth. Intentional liveness probe; minor disclosure
only.

**F7 — Low. 422 validation errors echo submitted values.** The
default FastAPI 422 body includes the submitted input, including on
the login endpoint. Self-echo only.

**F8 — Low. No password-reset flow exists in code**, although
ARCHITECTURE.md §11 promises a Supabase email reset flow. No reset
link on the login page, no reset route. A locked-out pilot user
depends on a manual or dashboard reset.

**F9 — Low. Settings tolerances lack range validation.** Only the
confidence threshold is range-checked; negative price, quantity, or
amount tolerances are accepted and stored. Admin-only endpoint.

**F10 — Low. Downloads, CSV exports, and failed logins are not
audit-logged.** State-change audit coverage itself is complete; these
read and failed-auth events are not recorded.

### Areas reviewed with no finding

All 18 authenticated routes use the auth context or role checks;
only `/health` and `POST /auth/login` are unauthenticated. All
data-layer queries are parameterized; the only f-string SQL
interpolates fixed fragments or hardcoded names from internal
callers, never user input. No XSS vector found. CSRF is mitigated by
bearer-token auth with no credentialed cookies. Upload validation
(extension allowlist, 10 MB cap, magic-byte check, content-addressed
paths, per-tenant dedupe) holds. Secrets: `.env` is gitignored, the
example file holds placeholders only, the dev JWT secret is public
by design and refused in hosted environments. Unhandled exceptions
return a generic error with only a request id. CORS origins come
only from configuration with localhost as the default. Stub-mode
passwords use PBKDF2-HMAC-SHA256 with per-user salt and 210,000
iterations.

### Unverified (security)

Hosted CORS value, bucket `public=false`, hosted database wiring
(is the live connection really the app role, with the same RLS and
FORCE RLS state?), hosted Supabase session expiry and refresh,
pilot membership rows, and dependency vulnerabilities (no CVE claims
are made; `pip-audit` is a dev dependency but is not run in CI, and
there is no `npm audit` or Dependabot step).

## 7. Technical debt

1. **Synchronous OCR in the request path (highest operational
   risk).** No timeout on extraction; a 5-connection pool; a few
   concurrent multi-page uploads can exhaust connections and exceed
   Render's free-tier request timeouts. No queue or worker exists.
2. **Rematch can resurrect terminal invoices** (see §3).
3. **Explainer checkpoint auto-confirmed** (see §3).
4. **MCP audit-chain race:** the MCP audit writer reads the previous
   hash without the advisory lock the API writer uses, so concurrent
   calls risk a forked chain.
5. **Storage dual-write:** the local disk file is always written
   first, then Supabase; on a database rollback the local file
   remains as an orphan that is never cleaned up, and no code ever
   deletes files.
6. **CSV export is unbounded** — no limit and no rate limit.
7. **In-memory rate limiter** (single-process, resets on restart).
8. **Default dev JWT secret lives in the repo;** the hosted lockout
   is denylist-based (it lists the environments where stub auth is
   refused) instead of allowlist-based (only `dev`/`test` permit
   stub).
9. **No posting-time re-check** of segregation of duties or limits
   (latent today — no other path to `approved` exists).
10. **Stale documentation everywhere** (see §9 and §11) — the docs
    describe a product that no longer matches the code in material
    places.
11. **Three overlapping chronologies** (PLAN.md, MEMORY.md,
    `docs/PROGRESS.md`) that drift independently.
12. **Hardcoded migration list** in the integration-test setup: the
    next migration must be added by hand or integration tests fail
    with 500s (this already happened once, 15 failures).
13. **No service-layer unit tests:** the service and data layers are
    exercised only indirectly through HTTP integration tests.
14. **Thin web tests** for master-data (GRN and contracts tabs),
    settings, login, and audit.

## 8. Operational risks

1. **Hosted data loss with no recovery** (see §4). The largest risk.
2. **Netlify credit exhaustion pauses the site.** Balance at last
   check 223.7 of 300 credits for the period ending Dec 14, 2026;
   each production publish costs a flat 15 credits. No card is on
   file, so no charge is possible — the site simply stops.
3. **Render free tier sleeps after about 15 minutes idle;** cold
   starts take roughly 30–60 seconds, and the first request after a
   sleep is slow. Two always-on Render services would barely fit the
   750 instance-hour monthly allowance.
4. **Supabase free tier pauses after 7 days without activity** and
   has no automatic backups and no point-in-time recovery. The
   monitoring health checks act as activity, which is the current
   mitigation.
5. **No free Supabase project slot** for a restore target or a
   scratch project (see §4).
6. **Monitoring detects failure at most every 6 hours,** and only
   for three endpoints. There is no paging, no SMS, no on-call —
   email only, and only the GitHub failure-mail path is verified.
7. **Single owner, single point of failure:** every dashboard, every
   password, every resume, every approval is founder-only. No second
   operator, no credential handover.
8. **Log retention is undefined;** Render's log-stream retention is
   not stated anywhere, and there is no log aggregation.
9. **Rollback targets are pinned to the 2026-11-17 deploys** and
   their currency needs external confirmation.
10. **The live Render service was created manually, not from the
    blueprint,** so the health-check configuration on the live
    service is unconfirmed, and `render.yaml` itself is stale in
    three places (service name, Vercel instead of Netlify, OCR
    engine value).

## 9. Customer-readiness gaps

1. **No external validation at all:** 0 interviews, 0 usability
   sessions, 0 prospects, 0 pilots, no price. The ideal customer
   profile is hypotheses only.
2. **No backup and no restore target** — a hard blocker for any
   real-data use.
3. **Hosted session expiry, dark mode, and production screenshots**
   are all unverified — pre-conditions for real-data use.
4. **OCR is not production-ready:** text-layer only on hosted, scans
   go to manual entry, realistic-set recall far below the gate, and
   no real-document evaluation has ever run.
5. **The LLM is template-only:** no extraction or explanation LLM
   exists, so product copy must not imply LLM extraction.
6. **No ERP integration:** mock only. A customer needing posting to
   a real ERP cannot use it.
7. **Monitoring is 6-hourly, not real-time,** with no live probe for
   RLS, storage, or ERP idempotency. Acceptable for a 2-user demo,
   not a customer SLA.
8. **No price, no SLA, no data-processing agreement, no cost-at-scale
   model** — commercial readiness is at the hypotheses-and-blank-
   tracker stage.
9. **Root docs mislead a new reader:** the README says pre-MVP and
   planning, Vercel, PaddleOCR, and a hosted LLM; the PRD and PLAN
   timelines pre-date the live demo.
10. **Frontend items that should close before any real-customer use:**
    the B1 loading flash, the session-expiry live verification and
    the merge-blocked tests, the JavaScript-readable token storage,
    and the two silent-error branches.

## 10. Dependencies and blockers

### Founder-gated (do not start without approval)

- Hosted backup and restore (needs RPO/RTO targets, retention,
  encryption, a credential holder, and the Supabase-slot decision).
- OCR worker and hosted OCR enablement (needs a host with at least
  1 GB of memory and a founder decision).
- Real-document evaluation (needs founder approval and permitted
  documents).
- Real ERP integration (needs authorisation plus an ERP instance and
  credentials).
- Any LLM enablement (no client exists; needs a build decision).
- The `netlify.toml` ignore rule (recommended, explicitly not
  implemented).
- Merging the session-expiry tests (held for the next justified
  release; must use a merge commit, not squash, so the
  `[skip netlify]` marker cannot skip a release deploy).
- The old failed Render service's fate.

### Needs external validation (live or hosted state, not verifiable by reading)

Hosted approver-limit value; hosted OCR engine value; hosted
audit-chain intactness; whether the MCP server is deployed on
hosted; the 2-user demo scope (no code enforces it); the monitoring
first-run pass and next-run timing; GitHub notification delivery and
billing figures; Netlify credits, Render deploy, and Supabase health
as they stand today; Render health-check config on the live service;
rollback-target currency; bucket `public=false`; hosted CORS value;
hosted database role wiring; hosted Supabase session expiry and
refresh; pilot membership rows; dark-mode production render;
production screenshots as files; a real screen-reader walkthrough
(founder-side); GitHub 2FA by 2026-12-08.

### Code-level dependencies

Pooled Postgres (5 connections); Supabase Auth JWKS endpoint;
Supabase Storage service-role key when the storage backend is
Supabase; a system `tesseract` binary if that engine is selected;
`rapidocr-onnxruntime` if RapidOCR is selected; `pymupdf` and
`pdfplumber` for the text layer. Most Python dependencies are
unpinned ranges with the lockfile pinning the actual versions.

## 11. Estimated completion by category

Auditor judgment from the inventories above — not a measured metric.
"Complete" means implemented in code; it does not mean verified live
or tested.

| Category | Estimate | Basis |
|---|---|---|
| Core product (auth, roles, upload, match, exceptions, decisions, audit, storage) | ~90% | 23/23 routes, 10/10 web routes, all financial controls in code; gaps are the partial items (rematch guard, MCP race, dual-write, CSV export, viewer role) |
| Financial safeguards | ~85% | Decimal money, limits, SoD, audit chain all in code; the deductions are the F1 fail-open edges and no posting-time re-check |
| Security posture | ~70% | 5 of 7 verification properties verified in code; 2 security blockers (F1, F3) + 1 Medium (F2) + 7 Low findings; hosted wiring unverified; no password reset; no dependency scanning in CI |
| Database / RLS | ~90% | 20/20 tables RLS + FORCE RLS; audit chain formula verified; deductions: UPDATE grant on audit events, null-tenant jobs policy, seed destructiveness, heuristic health version |
| Testing (existence) | ~80% | API 254 cases, web 118, E2E 38 in source; deductions: no coverage measurement, E2E and eval not in CI, thin master-data/settings/login tests, service-layer unit-test gap |
| Testing (verification) | ~85% | API 252/254 run fresh (2 environment-gated skips), web 118/118, E2E 39/39 on rerun (run 1 had 1 unreproduced a11y failure); deductions: eval never run fresh here, RLS cross-tenant tests not re-run, no coverage measured |
| Monitoring / observability | ~50% | 6-hourly probe of 3 endpoints works; latency, storage, error trends, failed uploads, rate-limit events, and resource use all unmonitored; email-only alerting; 2 of 4 notification layers unconfirmed |
| Backup / recovery | ~20% | Local scripts + local drill pass; hosted backup never created, hosted restore never performed, no RPO/RTO, no encryption — founder-gated |
| Invoice processing / evaluation | ~60% | Harness + frozen and realistic datasets + perfect frozen-set scores; deductions: OCR not production-ready (0.5833/0.75 vs ≥0.95), due date missing, unscored fields, no `docs/evaluation/` trio, engine unrecorded, failure gallery policy-masked |
| Frontend / usability | ~85% | All routes, states, design system, accessibility provisions in code; deductions: B1, session-expiry live gap, dark-mode live gap, viewport assertions only at 640/320px, no global 401 handler, no error boundary |
| Customer validation | ~10% | Kit written (7 docs, unmerged) and honestly labelled blank; 0 interviews, 0 sessions, 0 prospects, no price |
| ERP integration readiness | ~15% | Mock adapter with idempotency in code; no real adapter, no contract document, no sandbox |
| Documentation accuracy | ~55% | Operations docs and MEMORY current; README, PRD, PLAN, ARCHITECTURE, DATABASE, SETUP, TESTING, and API.md all stale in material places; 3 overlapping chronologies; ADRs mostly absent |
| Commercial readiness | ~10% | ICP hypotheses + paid-pilot criteria exist (branch-only); no price, SLA, contract, privacy/DPA, acquisition, or cost-at-scale model |

## 12. Overlaps and duplications

1. **`docs/validation/` vs the requested `docs/customer-validation/`.**
   The validation kit already exists on branch `docs/validation-kit`
   (7 files, unmerged); `docs/customer-validation/` does not exist.
   - `INTERVIEW_GUIDE.md` — duplicate, do not create. The kit's
     customer interview guide already covers it.
   - `USABILITY_TEST_PLAN.md` — duplicate, do not create. Same
     filename and purpose.
   - `FEEDBACK_TEMPLATE.md` — genuinely new, create it (a thin
     one-page capture form feeding the scorecard; the kit has only
     observer notes and scorecard columns, neither a reusable form).
   - `PILOT_SUCCESS_CRITERIA.md` — substantial overlap, merge, do
     not create as a fourth file. The paid-pilot criteria document
     already defines the 8 evidence questions, proposed pilot terms,
     and success measures, and the scorecard defines the decision
     framework. A separate file would create a third home for the
     same thresholds and they will drift.
   - Recommendation: keep the 7-file kit as the single home. Do not
     create `docs/customer-validation/` as a parallel directory. If
     the master prompt's path is required, move or rename the two
     duplicates into it rather than copying.
2. **Operations docs restate the same live facts** (2 users,
   PKR 500,000, mock ERP, no backup, known-good deploys, 223.7/300
   credits, the 403 probe) across five documents, and they drift
   independently — OPERATIONS.md still says monitoring is "not yet
   enabled", PLAN.md still says protected routes are "checked, not
   passed" while its own 2026-11-18 entry says they passed. There is
   no single source of truth for live numbers.
3. **UI-redesign reports restate each other** (report, fix-round
   report, quality-pass report, production-verification report,
   before-after review) plus PLAN, MEMORY, and PROGRESS retellings
   of the same gates. The production-verification report is the
   authoritative live record; the earlier ones are historical.
4. **Pre-launch operations docs are superseded but kept** (rollback,
   backup-restore, safe-restore plan, first-backup guide) alongside
   the `docs/operations/` set. OPERATIONS.md itself warns parts are
   stale, but a reader can still follow a stale pre-launch doc.
5. **PLAN.md vs MEMORY.md vs `docs/PROGRESS.md`** are three
   overlapping chronologies; the third stops at 2026-11-17 00:42.
6. **The validation kit duplicates PLAN.md's M0 interview task**
   without PLAN.md referencing the branch — the work exists but is
   invisible from the plan.
7. **The credit-drop explanation lives in three places** (follow-up
   findings on an unmerged branch, MONITORING.md, INCIDENT_RUNBOOK)
   — consistent, but the canonical explanation sits on an unmerged
   branch.
8. **Doc files on branches, not on `main`:** the follow-up findings
   and backlog exist only on `chore/session-expiry-test`; the
   validation kit only on `docs/validation-kit`. PLAN and MEMORY cite
   both as if they were on `main`.

## 12b. Prioritized risk table

Ordered by severity, then by how directly the risk touches money
or data. "Blocker" means the founder's criterion is met (a
confirmed unauthorized financial decision, or confirmed access to
protected data after logout). Likelihood is judged for the current
restricted 2-user demo, not for a public launch.

| # | Risk | Severity | Likelihood (demo) | Impact | Status / evidence |
|---|---|---|---|---|---|
| R1 | F1: approval-limit check fails open (null limit, null total, foreign currency) — an ordinary approver can approve an over-limit amount | **Blocker** | Medium — null total is a routine extraction outcome; foreign-currency invoices exist in the seed; null-limit approver needs a manual row | Unauthorized financial decision; invoice flips to `approved` and becomes postable | Confirmed by local regression (3 × 200 approved); hosted exposure needs a read-only check |
| R2 | F3: failed sign-out leaves the Supabase session alive; next load silently re-authenticates | **Blocker** (bounded) | Low — needs a failed sign-out network call plus the same browser afterwards | Protected data accessible after logout on a shared/flaky device | Confirmed by local reproduction (vitest); library source agrees |
| R3 | No hosted backup, no restore target, no RPO/RTO | High | Low per day, total over time — any hosted data loss is permanent | Loss of all pilot work: uploads, decisions, postings, audit trail | Confirmed; BLOCKED_BY_FOUNDER (deferred) — no action without approval |
| R4 | OCR not production-ready (overbilling recall 0.5833 vs ≥0.95 gate); scans fail on hosted | High for real use | Certain for scanned invoices | Scanned invoices need manual entry; realistic-set recall far below gate | Confirmed from preserved reports; engine never recorded |
| R5 | F2: tokens in JavaScript-readable cookies, no CSP, refresh token long-lived | Medium | Low — needs an XSS hole that does not exist | Full session theft if XSS ever appears; refresh token extends the window indefinitely | Confirmed in code; no XSS vector found; standard Supabase browser pattern |
| R6 | Synchronous OCR in the request path, no timeout, 5-connection pool | Medium | Medium under concurrent uploads | Request timeouts, pool exhaustion, failed uploads | Confirmed in code |
| R7 | Rematch can resurrect terminal invoices (no terminal-state guard) | Medium | Low — needs a manual rematch on a posted/rejected invoice | Posted/rejected invoice re-opened; exceptions deleted and re-run | Confirmed in code |
| R8 | Documentation materially stale (README, PRD, PLAN, API.md, ARCHITECTURE, DATABASE, SETUP) | Medium | Certain — a new reader is misled today | Wrong decisions by new readers; API.md misstates limits and omits routes | Confirmed by audit |
| R9 | No coverage measurement; E2E and eval not in CI; no dependency scanning in CI | Medium | Certain — drift is undetected | Regressions ship silently; vulnerable dependencies unnoticed | Confirmed in code/CI |
| R10 | Monitoring is 6-hourly, email-only, 3 endpoints; no latency/storage/error-trend coverage | Medium | Medium | Failures detected up to 6 hours late; some failure classes invisible | Confirmed in code |
| R11 | Single owner, single point of failure (all dashboards, passwords, approvals founder-only) | Medium | Low per day | Any founder unavailability blocks recovery and decisions | Confirmed |
| R12 | MCP audit-chain race (no advisory lock on the MCP writer) | Low | Low — needs concurrent MCP calls | Forked audit chain; verification failures | Confirmed in code |
| R13 | No password-reset flow (despite ARCHITECTURE.md §11 promising one) | Low | Low — 2 pilot users | Locked-out user depends on a manual/dashboard reset | Confirmed in code |
| R14 | B1 loading flash ("Invoice total —") on exception detail | Low | Certain on slow loads | Cosmetic; confusing amount display while loading | Root cause confirmed in code; fix exists in principle |
| R15 | Free-tier limits (Netlify credits, Render sleep, Supabase pause) | Low | Low now (223.7/300 credits; monitoring keeps Supabase active) | Site pauses or sleeps; no charge possible (no card) | Confirmed; stop-and-report rule applies |

## 13. Proposed execution plan

This plan is a proposal for the founder's approval. Nothing in it
is authorised by this assessment. It is split into five phases so
each can be approved, executed, and verified separately. Security
blockers come first; founder-gated items are last and only on
explicit approval.

### A. Verified security fixes (first — contains R1, R2, R5)

1. **F1 fail-closed (blocker R1).** Require a non-null approval
   limit for every non-admin approver; require a non-null invoice
   total before any approval; compare amounts only in PKR (refuse
   non-PKR decisions, or convert under a documented rule, until a
   conversion rule exists). Add the three regression tests from the
   Phase A probes as permanent tests (null-limit approver,
   null-total invoice, foreign-currency invoice), plus a
   database-level guard (a CHECK constraint or a NOT NULL on the
   approver limit, decided at implementation time). Verify with the
   full API suite and the three new tests.
2. **F3 logout (blocker R2).** On sign-out error, fall back to
   `signOut({ scope: 'local' })` and/or unconditionally remove the
   session cookie; surface a sign-out failure to the user instead
   of swallowing it. Decide deliberately between `local` scope
   (this device only) and `global` scope (all devices). Add the
   Phase A reproduction as a permanent test (failed sign-out, then
   fresh mount, user stays signed out). Document the JWT-validity
   window (1 hour Supabase, 8 hours stub) as an accepted limitation.
3. **F2 hardening (R5).** Add the `Secure` flag to both token
   cookies (environment-conditional so local HTTP development keeps
   working); add a Content-Security-Policy and security headers to
   the web app; correct ARCHITECTURE.md §11 (it claims HttpOnly
   cookies that do not exist). The Supabase SSR HttpOnly-cookie
   migration is a separate, deliberately reviewed change — not part
   of this phase — with the benefits, complexity, and compatibility
   analysis in §6.F2.
4. **Remaining Low findings.** F7 (422 envelope without input
   echo), F9 (tolerance range validation), F10 (audit events for
   downloads, exports, and failed logins), F8 (password-reset flow
   or a documented dashboard procedure). F4–F6 are accepted as Low
   with a written rationale, or fixed if cheap.
5. **Containment verification (before the fixes land, founder
   approval needed).** A read-only hosted check for open exceptions
   on invoices with a NULL total or a non-PKR currency, plus an
   audit of the membership table for NULL approver limits. No
   hosted writes; report only.

### B. Reliability and test coverage (R6, R7, R9, R12, R14)

1. Rematch terminal-state guard; MCP audit-call advisory lock; an
   extraction timeout plus a worker plan (the ADR-005 follow-up);
   a CSV export limit; a posting-time segregation-of-duties and
   limit re-check; replace the denylist-based stub lockout with an
   allowlist.
2. B1 one-line fix (render from `exception.invoice_total`); a
   global 401 handler; error branches for the two silent-failure
   fetches; a global error boundary; dark-mode accessibility
   coverage for the remaining 6 routes; viewport assertions at 768,
   1024, 1280, 1440, and 390px.
3. Coverage measurement with the RULES.md targets enforced; E2E and
   eval jobs in CI; a standalone `tsc` step; dependency scanning in
   CI (`pip-audit` / `pnpm audit` or Dependabot); upload-rate-limit
   and service-layer unit tests; the migration list as a single
   source of truth. The E2E run-1 a11y flake is watched, not chased:
   if it recurs, preserve the trace and name the violation first.

### C. Documentation maintenance (R8)

1. Rewrite the README to describe the product as it is: live
   restricted demo, Netlify, text-layer OCR on hosted, template-only
   explanations. Re-baseline the PRD and PLAN timelines. Fix PLAN.md's
   internal contradiction and its stale F1–F11 table.
2. Correct SETUP.md, DATABASE.md (§8 conflation, §10 backup claim,
   §4 grant claim), and API.md (missing routes, rate-limit claim,
   error-envelope exception, stale examples). Write the missing
   ADRs or drop them from the index. Fix the MONITORING.md section
   ordering and the OPERATIONS.md "not yet enabled" line.
3. Make the validation kit and the follow-up/backlog documents
   findable from `main` (merge or link the branches), so B1 and the
   credit explanation are not stranded on unmerged branches.
   Branch suggestion: `docs/project-assessment-followup` (docs only).

### D. OCR and real-customer readiness (R4, R3, R10, R11, R15)

1. **Evaluation first.** Record the OCR engine in eval reports;
   re-run the realistic set under a known engine and preserve the
   report; write the `docs/evaluation/` trio; add due-date
   extraction or record it as a deliberate non-goal; score subtotal,
   currency, and PO reference; write the missing
   `domain/matching/README`.
2. **OCR production-readiness (founder-gated).** An OCR worker and
   hosted OCR enablement need a host with at least 1 GB of memory
   and a founder decision; a real-document evaluation needs founder
   approval and permitted documents. The ≥0.95 overbilling-recall
   gate stays until the founder changes it.
3. **Backup and recovery (founder-gated, R3).** Hosted backup and
   restore need RPO/RTO targets, retention, encryption, a
   credential holder, and the Supabase-slot decision. Nothing here
   starts without approval; the deferral stands until then.
4. **Monitoring and operations (R10, R11, R15).** Extend the probe
   beyond 3 endpoints (latency, storage, error trends) or record
   why not; confirm the Netlify, Render, and Supabase notification
   settings; name a second operator or record the single-owner risk
   as accepted; keep the free-tier stop-and-report rule.

### E. Customer validation (founder-led)

Merge the validation kit, resolving the
`docs/customer-validation/` overlap as in §12 (create only
`FEEDBACK_TEMPLATE.md`; merge pilot success criteria into the
paid-pilot criteria document). The founder conducts the first
interviews personally. The scorecard is populated only with genuine
outcomes. No price is set in this phase — price comes from pilot
discussions, as the kit already states.

### What this plan deliberately does not include

- No rewrite of the application and no framework change.
- No weakening of RLS, tenant isolation, financial rules,
  authorization, or audit integrity.
- No real ERP posting, external LLM processing, or scanned-document
  OCR without separate approval.
- No paid services, subscriptions, or payment methods.
- No production deployment, merge to `main`, or production
  configuration change without founder approval.

## Appendix — Unverified items register

None of the following was verified by this audit or by the fresh
runs in §5. They need live or external checks, and this assessment
makes no claim about them.

- All test pass claims beyond the runs in §5 (eval frozen-set
  scores; RLS cross-tenant test results).
- All live hosted state: health, invoice/audit/exception counts,
  Netlify credits, Render usage, Supabase health, CI status, the
  monitoring run `44229618098` pass, GitHub billing figures.
- Hosted membership rows, the approver-limit value, and "exactly 2
  memberships".
- Hosted OCR engine value; hosted audit-chain intactness; whether
  the MCP server is deployed on hosted.
- GitHub notification delivery; Netlify, Render, and Supabase
  notification settings.
- Render health-check configuration on the live service;
  rollback-target currency.
- Bucket `public=false`; hosted CORS value; hosted database role
  wiring.
- Hosted Supabase session expiry and refresh; dark-mode production
  render; production screenshots as files.
- Founder decisions and approvals (demo GO, redesign merge,
  monitoring enablement, validation-kit acceptance) — recorded in
  PLAN.md and MEMORY.md; no approval artifact was read.
- Pilot user identities and email addresses — document assertions
  only.
- The poor-scan confidence figure (0.4694), the 0.8906 line-accuracy
  run output, and the per-case OCR comparison log.
- Whether the live Render service is `payablefix` with the stated
  deploy (docs claim; not checked here).

---

*End of assessment. No code was changed. No production changes were
made. The next step is the founder's decision on the execution plan
in §13.*
