# PayableFix — Master Engineering Completion Report

**Date:** 2026-11-18
**Base:** `main` @ `f2ced52` (`f2ced523a5cc1a8443db66354ce3fc8f0725fded`)
**Scope:** Phases 0–13 of the founder's master execution prompt
(2026-11-18 20:21 PKT). Local implementation only — **nothing in
this report was merged or deployed**. Every production change still
needs the founder's separate approval.
**Status labels used throughout:** PASS / FAIL / PARTIAL / NOT RUN /
BLOCKED. "Implemented" means code or documentation exists on a
branch and its tests pass locally; "verified" means it was checked
against live or local evidence named in the section; "deployed"
means it is running on the hosted pilot — nothing new in this
report is deployed.

## How to read this report

The plain-English summary is §1. Every other section leads with
what changed and then gives the evidence: exact file paths, test
counts, commit IDs, and branch names, so an engineer can reproduce
any claim. Where something is NOT verified, NOT RUN, or BLOCKED,
the report says so in those words — a missing check is never
described as a pass. Percentages are computed from the counts
shown next to them; the methodology is in §23. The restricted
demo (two pilot users, synthetic data only, mock ERP only) is the
only hosted state this report covers. No real customer data, no
real invoices, no real ERP connection, and no money moved at any
point.

## 1. Executive summary

PayableFix's restricted demo was already a working product before
this work began: the two pilot users could upload, match, approve,
and post synthetic invoices under the PKR 500,000 limit, with
segregation of duties and a hash-chained audit trail. What it was
not was safe enough to trust with real money: the approval path
had three fail-open holes, a failed sign-out silently left the
browser logged in, the test suite had never been measured for
coverage, OCR caught only 58% of overbilling, and the
documentation described a product that no longer existed.

This execution closed the safety holes in code, measured the
test suite for the first time, more than doubled OCR's overbilling
recall, and rewrote the stale documentation — all on isolated
branches, all with tests, none of it merged or deployed. The two
security blockers (F1 approval bypass, F3 failed sign-out) are
fixed and fully tested on draft PR #4, which is waiting for the
founder's release decision naming the exact commit `76254bf`.
The hosted pilot still runs the pre-fix code, so the founder's
hold on hosted approvals, rejections, and mock ERP postings stays
in force until that release is approved, deployed, and verified.

In one line: the software is substantially safer and better
measured than it was this morning, and it is still one approved
release away from being safe to use for real decisions.

**Headline numbers (all measured 2026-11-18, local unless noted):**

| Area | Before | After |
|---|---|---|
| API tests | 252 passed, 2 skipped | 272 passed, 2 skipped on PR #4 head `76254bf`; 282 passed, 2 skipped on the reliability branch (incl. the 11 ERP contract tests) |
| Web tests | 118 passed | 120 passed on PR #4 head; 116 passed on the coverage branch (2 known main flakes) |
| E2E | 39 passed | 39 passed on PR #4 head |
| API coverage | never measured | **89%** of statements |
| Web coverage | never measured | **80.7%** of statements, 72.9% branches, 65.3% functions |
| OCR overbilling recall | 0.5833 (7/12) | **1.0 (12/12)** with RapidOCR; 1.0 with Tesseract too |
| False auto-approval | 0.0 | 0.0 (unchanged — safety held while recall rose) |
| Decision-guard tests | 0 (bypasses reproduced, not blocked) | 20, all fail-closed |
| Hosted state | pre-fix code live | **unchanged** — no merge, no deploy, no charge |

**What still needs the founder:** the PR #4 release decision
(naming `76254bf`); the INV-2026-207 live guard probe (or the
read-only alternative); the first hosted backup and restore drill;
RPO/RTO targets; the monitoring-schedule remedy if the 18:17 UTC
slot also lands late or never fires; and every merge and deploy
of the eleven draft branches listed in §21. See §24 and §25 for
the full list.

## 2. Repository baseline

The work started from `main` @ `f2ced52` (merge commit of PR #2,
the monitoring enablement). Verified at the start of the
execution: the branch list on origin was `main`,
`security/f1-f3-fixes`, `docs/project-assessment`,
`docs/validation-kit`, `docs/operations-plan`,
`chore/session-expiry-test`, `feat/professional-ui-redesign`;
open PRs were #3 (draft, project assessment) and #4 (draft,
F1/F3 fixes); PRs #1 and #2 were merged. The main checkout
itself was on `security/f1-f3-fixes` @ `76254bf` — the PR #4 head
— and stayed there for the whole execution; all other work ran
in git worktrees under
`~/workspace/ap-invoice-exception-agent-worktrees/`, one branch
per stream, with exclusive file ownership per stream.

**Codebase shape at the baseline (from Phase 0 inspection):**

- Backend: FastAPI, `apps/api/src/ap_invoice/` — 23 API routes,
  services (`exceptions`, `invoices`, `erp_posting`, `audit_log`,
  `repo`, `readonly`), extraction package (`ocr`, `image`, `pdf`,
  `text`, `_parse`, `schemas`, `errors`), a mock ERP adapter
  (`integrations/erp.py`), and an MCP server (`mcp_server/`).
  Money is `Decimal` / Postgres `numeric(18,4)` throughout.
  Seven migrations (v1 core, auth_stub, tenant_settings,
  fix_memberships_rls, explanation_source, force_rls_app_role,
  fix_auth_uid_empty_claims).
- Frontend: Next.js, `apps/web/` — 10 web routes, Calm Finance
  UI, Supabase Auth (browser client), stub-JWT mode for local
  tests. 118 web tests, 18 test files.
- Evaluation: `eval/` — a frozen 200-case text-layer set and a
  98-case realistic set, with a runner and a reason-check gate.
- CI: `.github/workflows/ci.yml` — three jobs (api, web,
  secrets). No coverage measurement, no dependency audit, no
  E2E in CI. The monitoring workflow (`.github/workflows/
  monitoring.yml`, every 6 hours) was already live on `main`.
- No `TODO` / `FIXME` / `XXX` / `HACK` markers in app source
  (grep, 2026-11-18).

**Hosted baseline (unchanged by this execution):** Supabase
project `ap-invoice-pilot` (Free, ap-southeast-1, ACTIVE_HEALTHY);
Render service `payablefix` (`srv-dbt2h6mi0phs73egp68g`, live
deploy `dep-dbtscvh42hec73ascn9g` @ `5a32504`); Netlify site
`payablefix` (production deploy `6afc2e548dc8d7f505a6e0b1` @
`658e8b7`, published 2026-11-17 15:37 PKT); 24 hosted invoices,
9 open exceptions, 6 completed approvals, 2 memberships,
81 audit events. Netlify credits 223.6/300 (period Nov 15 –
Dec 14). The pilot's approver limit is PKR 500,000; the clerk
has no approval authority.

**What the baseline assessment (Phase A, draft PR #3) had
already established:** the demo was ~80% complete as a product
and ~25% customer-pilot ready (the auditor's labeled judgments,
not verified metrics); the five gap areas were hosted
backup/restore (blocked by the founder), OCR not production-ready,
materially stale documentation, verification debt, and ten low
findings F4–F10. The assessment's risk table R1–R15 is
reconciled against this execution's findings in §19.

## 3. Baseline vs final completion table

"Complete" here means implemented on a branch with passing tests
and the evidence named; it does not mean merged, deployed, or
customer-validated. Anything that needs a founder decision or a
hosted action is marked as such.

| Phase | Work | Baseline | Final | Evidence |
|---|---|---|---|---|
| 0 | Repo reconciliation | not done | **Complete** | Baseline matrix in `docs/project/EXECUTION_LEDGER.md`; `main` @ `f2ced52` verified |
| 1 | F1 approval guards + edge cases | 3 bypasses reproduced, 0 guards | **Complete** | 20 guard tests pass; PR #4 @ `76254bf`, CI green (run 44356068923) |
| 2 | Auth/session hardening (F3 + F2) | failed sign-out re-authenticated; no security headers; JS-readable cookies, no Secure flag | **Complete** | F3 on PR #4 (8 unit tests); F2 headers + Secure cookies on `security/f2-headers` @ `ea0015b`, headers verified live on a production build |
| 3 | Test stability + coverage + CI | coverage never measured; no pip-audit; no E2E in CI; 2 web flakes | **Complete** (CI validation pending) | API 89%, web 80.7% stmts; `fix/ci-coverage` @ `ae9d27e`; smoke job proven only when CI runs it on the draft PR |
| 4 | OCR improvement | overbilling recall 0.5833 | **Complete** | Recall 1.0 (RapidOCR and Tesseract); `ocr/eval-improvements` @ `ef86cbf`; hosted OCR stays disabled |
| 5 | Matching + exception workflows | rematch un-approved decided invoices; CSV export unbounded; no posting re-check | **Complete** | 5 fixes + 15 integration tests pass; `fix/matching-reliability` @ `b2c726f`; full API suite 271/2 green |
| 6 | ERP readiness | mock adapter only, no contract tests, design claims contradicted the code | **Complete** | Design + 11 contract tests pass (full suite 282/2); `docs/erp-design` @ `00320e3` |
| 7 | Database, RLS, audit, integrity | MCP audit write lacked the advisory lock; app-role RLS verified in Phase A | **Complete** | Lock added + 12-thread concurrency test passes; no migration introduced |
| 8 | Backup/restore readiness | no hosted backup; recovery docs contradicted each other | **Complete** (engineering-prepared only) | Spec + 20 verification checks + 16-gap register; `docs/backup-readiness` @ `7ca4e15`; hosted backup NOT IMPLEMENTED, restore NOT VERIFIED |
| 9 | Operations + monitoring | monitoring firing late; 9 small doc errors; stale release-sequence note | **Complete** | Review + 9 fixes; `docs/ops-review` @ `ef5502e`; 18:17 UTC slot MISSED (no run 22 min after the slot; third consecutive miss on schedule — miss, 3h25m late, miss; founder told 23:39 PKT) |
| 10 | Frontend quality (B1 flash) | exception detail showed "Invoice total —" while the invoice loaded | **Complete** | Fix + regression test; `fix/exception-total-flash` @ `33cb7c6`; E2E-level verification NOT RUN |
| 11 | Documentation overhaul | README/ARCHITECTURE/API/DATABASE/SETUP/TESTING/PLAN materially stale; ADRs 001–004/006 absent | **Complete** | 13 files rewritten + 4 ADRs; `docs/overhaul` @ `c17cd02`; PRD/DESIGN/RULES/PROGRESS still stale (out of scope) |
| 12 | Customer validation + commercial readiness | accepted kit in `docs/validation/`; no value prop, buyer hypotheses, ROI template, pilot scope, or procurement answers | **Complete** | 12 docs, 2,090 lines; `docs/commercial-readiness` @ `8f24d02`; zero interviews, no price — nothing fabricated |
| 13 | Nonfunctional quality | folded into the streams above | **Complete** | Reliability, performance (local measurements only), security review, and operational usability are covered in §8, §9, §11, §14, §15 |

**Not complete and not claimed complete:** any merge, any
deployment, hosted backup or restore, hosted session-expiry
verification, real-customer validation, a first paying customer,
and the monitoring-schedule remedy. Those are founder decisions
or hosted actions, listed in §24–§25.

## 4. Financial-security investigation (F1)

### What was wrong

`decide_exception`
(`apps/api/src/ap_invoice/services/exceptions.py`, on `main`)
checked the approval limit only when `role != "admin" and
approval_limit is not None and total is not None and total >
approval_limit` — and its SELECT never fetched the invoice's
currency. Three bypasses were reproduced locally in Phase A/B
with temporary probes (created, run, and deleted — not
committed):

- **F1a — NULL-limit approver:** an approver with no limit
  configured approved an invoice of ~PKR 1,298,000. The code
  treated a missing limit as "no limit applies", but the
  service docstring, the seed data, and the test fixtures all
  say a NULL limit means unlimited **only for admin**; for an
  approver it is a configuration accident.
- **F1b — NULL total:** an invoice with no total was approved
  by the seeded approver (limit PKR 500,000). A missing total
  reaches the decision path legitimately: extraction only
  requires an invoice number, so an invoice with no total is
  stored as NULL, matching flags it LOW_CONFIDENCE, and an open
  exception is created.
- **F1c — foreign currency:** a USD 400,000 invoice passed the
  PKR 500,000 limit numerically — 400,000 < 500,000 — although
  USD 400,000 is far more than PKR 500,000. The code compared
  unlike currencies as plain numbers because it never looked at
  the currency column. The seed itself contains such an invoice
  (USD INV-2026-207), so this was reachable through the normal
  pipeline, not an exotic edge.

No finding permits cross-tenant access, and no completed hosted
approval bypassed the limit (§6).

### The fix (PR #4, `security/f1-f3-fixes` @ `76254bf`)

All guards gate **APPROVE only**. REJECT stays usable for
authorized deciders (subject to the existing role and
segregation-of-duties checks) because rejection authorizes no
payment — this is what satisfies the founder's escalation
requirement, including for over-limit, missing-total,
foreign-currency, and zero/negative cases. Admin may reject or
defer foreign-currency invoices but can never approve them.

Guard order in `decide_exception`, inside
`if decision == "approve":`:

1. Total is NULL → 403 `INVOICE_TOTAL_MISSING`.
2. Total is non-finite (`is_finite()` check, added in the Phase 1
   edge-case pass after the red run caught it) or ≤ 0 → 403
   `INVOICE_TOTAL_INVALID`. Without the `is_finite()` check, an
   infinite total would have approved for admin, since no limit
   check applies to that role — and Postgres `numeric(18,4)`
   rejects infinite values at INSERT, so the check is defense in
   depth that becomes load-bearing if the column is ever widened
   (a schema-guarantee test pins this).
3. Approver limit is NULL, NaN, or non-finite → 403
   `APPROVAL_LIMIT_NOT_CONFIGURED`.
4. Currency is NULL or anything other than `SUPPORTED_CURRENCY =
   "PKR"` → 403 `CURRENCY_NOT_SUPPORTED`, for **every role
   including admin**. No exchange rate is invented anywhere.
5. Approver total > limit → 403 `APPROVAL_LIMIT_EXCEEDED`
   (unchanged from the original code; the check is strict `>`,
   so an at-limit approval of exactly PKR 500,000.00 succeeds).

Two founder policy decisions (2026-11-18 16:48 PKT) govern the
design and supersede the original PR #4 approach:

- **Foreign currency:** Admin is the escalation and review
  authority for unsupported foreign-currency invoices, but that
  is not authorization to bypass missing currency-conversion
  rules. Ordinary approvers cannot approve non-PKR invoices;
  admin cannot finalize approval of them either. **INV-2026-207
  stays open and undecided on production.**
- **Zero and negative totals:** ordinary payable-invoice approval
  requires a valid positive total. Zero or negative totals fail
  closed for approval under the current workflow, **including
  for admin**. Credit notes, adjustments, and zero-value
  documents need a separately specified workflow, which is not
  authorized now. (The hosted credit note CN-2026-001, PKR
  −201,231.30, is a legitimate credit note with no open
  exception; it was reviewed, not an exposure.)

No migration was needed. `decide_exception` has no other
callers, and its SELECT uses `FOR UPDATE`.

### Tests

`apps/api/tests/integration/test_decision_guards.py` — **20
tests**, each scenario using one inserted invoice + exception
(a failed approve leaves the exception open, so the same
exception then proves reject works):

- NULL-limit approver: approve → 403, reject → 200.
- NULL total: approver + admin approve → 403, approver reject
  → 200.
- USD 400,000: approver + admin approve → 403, admin reject
  → 200.
- NULL currency: approver + admin approve → 403, approver
  reject → 200.
- Zero total PKR: approver + admin approve → 403
  `INVOICE_TOTAL_INVALID`, approver reject → 200.
- Negative total PKR (−5,000): approver + admin approve → 403,
  approver reject → 200.
- Over-limit PKR 1,298,000: approver approve → 403
  `APPROVAL_LIMIT_EXCEEDED`, approver reject → 200.
- NaN total → 403, reject → 200.
- Infinity total: rewritten as a schema-guarantee test — INSERT
  raises `NumericValueOutOfRange` (infinite totals can never
  exist in the DB; if the column is ever widened the test fails
  loudly and the `is_finite()` check becomes load-bearing).
- NaN limit → 403 `APPROVAL_LIMIT_NOT_CONFIGURED`, reject → 200.
- Negative limit → 403; zero limit → 403.
- At-limit PKR 500,000.00 → approve 200.
- Under-limit valid PKR → 200; admin approves supported PKR
  → 200; clerk decision attempt → 403.
- USD 600,000 (above the numeric PKR limit) →
  `CURRENCY_NOT_SUPPORTED`, never compared to the PKR limit.
- Post-correction: NULL total → 403, then direct SQL UPDATE of
  the total to 100,000.00, approve → 200 (guards read the
  current total at decision time).
- Repeated decision: approve reason A → 200 replayed=False;
  different reason → 409 CONFLICT; same decision + reason →
  200 replayed=True.
- Concurrent decisions (approver + admin threads, Barrier(2),
  separate TestClients) → sorted statuses [200, 409].

**Red run (2026-11-18 ~20:53 PKT): 3 failed, 17 passed** — NaN
total, Infinity total (failed at INSERT), and NaN limit all
produced a 500 `decimal.InvalidOperation` at
`exceptions.py:239` (`total > approval_limit`) instead of a
fail-closed 403. **Green run after the fix: 20 passed.** The
full battery on `76254bf` is in §14.

## 5. Authentication investigation (F3 + F2 hardening)

### F3 — failed sign-out silently re-authenticated (blocker, fixed on PR #4)

`logout()` in `apps/web/lib/auth.tsx` cleared the `ap_token`
cookie synchronously but called `sb.auth.signOut()` with the
default `global` scope and swallowed errors. supabase-js
2.119.0's own source and docs confirm a failed global sign-out
returns an error and **keeps the local session**, so the mount
effect (`getSession` → `setToken` → `getMe`) silently
re-authenticated the user on the next load. Reproduced locally
in Phase A with a temporary vitest probe (deleted afterwards).
The risk needs a failed sign-out plus the same browser —
shared-device or flaky-network territory — but it is real: the
user believed they had signed out and had not.

**Fix (on PR #4):** `logout()` clears `ap_token` and UI state
synchronously, then `signOut()` (global); on error it falls
back to `signOut({ scope: "local" })`; if that errors it
removes the session cookie directly via
`cookieStorage.removeItem(SUPABASE_SESSION_COOKIE)`; a thrown
signOut is caught into the same chain. A NOTE comment
documents the JWT limitation (below). Unit tests in
`apps/web/__tests__/auth.test.tsx` (8/8 auth tests pass), and
the `login.spec.ts` E2E logout test was extended (same session,
no extra login — the API rate-limits logins at 5/60s): after
logout, `goto('/invoices')` redirects to /login and a reload
stays on /login.

**Honest boundary:** E2E runs in stub mode locally (no Supabase
client), so the F3 failed-network path is verified at unit level
with mocked supabase-js; E2E evidences the user-visible
outcome. Hosted session expiration is still **not
independently verified** (see §22).

### The four-way token distinction

The founder's prompt asked for the token picture to be stated
plainly, because "signed out" is not one thing:

1. **Local session destruction** — what `logout()` does now
   (cookies cleared, UI state cleared, local sign-out fallback).
   Verified by the tests above.
2. **Refresh-token invalidation** — a successful global
   `signOut()` tells Supabase to invalidate the refresh token.
   That only happens when the network call succeeds; the fix
   makes the failure path safe, it does not make the network
   reliable.
3. **Issued-JWT validity until expiry** — an access JWT already
   issued stays valid until it expires (Supabase default 1 hour,
   stub 8 hours). The API verifies tokens statelessly and keeps
   no revocation list, so **no sign-out in this system instantly
   revokes an issued JWT**. This is documented in the code, not
   fixed — fixing it would need a server-side revocation list,
   which is a design decision, not a bug fix.
4. **Server-side authorization per request** — every request is
   still authorized against the caller's membership, role, and
   tenant. A stale token for a user whose membership was removed
   gets nothing, because the authorization check runs on every
   request.

Nothing in this report claims instantaneous JWT revocation.

### F2 — browser security (small hardening, `security/f2-headers` @ `ea0015b`)

Phase A found two JS-readable cookies (`ap_token` via
`document.cookie`; the `sb-ap-invoice-auth-token` Supabase
session JSON), SameSite=Lax, no HttpOnly/Secure flags, **no CSP
or security headers anywhere**, and a long-lived rotating
refresh token. Zero XSS vectors were found
(`dangerouslySetInnerHTML` / `innerHTML` / `eval` absent; React
escapes by default). Supabase's own default browser storage
(localStorage) is the same exposure class. The real fix —
Supabase SSR with HttpOnly cookies — is an architecture change
and was **not** attempted; the prompt forbade a broad auth
rewrite, and it would have needed the founder's call anyway.

What was implemented instead (TDD, red → green):

- `apps/web/next.config.ts` — was completely empty of headers;
  now serves `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy:
  strict-origin-when-cross-origin`, `Permissions-Policy:
  camera=(), microphone=(), geolocation=()`, and an interim CSP
  (`default-src 'self'`; script/style `'self' 'unsafe-inline'`;
  `img-src 'self' data:`; `connect-src 'self'` + the Render API
  + localhost:8000 + `https://*.supabase.co`; `object-src
  'none'`; `base-uri 'self'`; `frame-ancestors 'none'`;
  `form-action 'self'`). `'unsafe-inline'` is required by
  Next.js without a nonce setup; the config comment documents
  this and names the nonce-based CSP as follow-up. A grep
  confirmed the app uses no external fonts or images.
- **Cookie Secure flag:** new `cookieSecureSuffix()` in
  `apps/web/lib/api.ts` returns `"; Secure"` only when
  `window.location.protocol === "https:"` (a Secure cookie set
  over HTTP is refused by browsers and would break local dev and
  E2E). Used by `setToken`/`clearToken` and by
  `cookieStorage.setItem`/`removeItem` in `lib/supabase.ts` —
  **deletions carry the same attributes, otherwise the browser
  keeps the Secure cookie**.
- **Tests:** 8 new — `cookies-secure.test.tsx` (4 tests, https via
  a jsdom environment docblock + a `document.cookie` assignment
  spy, since jsdom hides cookie attributes),
  `cookies-http.test.tsx` (3 tests: no Secure on http),
  `security-headers.test.tsx` (1 test importing next.config and
  asserting the header map). Red run: 5 failed / 3 passed (the 3
  http tests already passed). Green: targeted 23/23.
- **Live check:** all five headers served on /login (HTTP 200)
  from a production build (`next start` on port 3100, curl -I,
  server killed after).
- Full web suite on this branch: 124 passed / 2 failed — the 2
  failures are the known pre-existing main flakes (see §14),
  already fixed on PR #4 and deliberately not duplicated into
  this PR. ESLint clean on changed files; production build
  passes (11 routes).

## 6. Hosted exposure assessment

**No new hosted check was performed in this execution.** This
section restates the authorized read-only check from Phase B
(2026-11-18, SELECT-only, nothing changed) and what it means
now that the fixes exist on branches but are not deployed.

Phase B Part A ran via direct Supabase Management API calls
(SELECT-only; no write-attempting routines; no live approval,
rejection, upload, or ERP posting; aggregate counts and
synthetic identifiers only). Full report:
`docs/security/hosted-risk-check-2026-11-18.md` (on PR #4).

- Denominators: **24 invoices, 9 open exceptions (15 total),
  6 completed approvals, 2 memberships, 81 audit events.**
- At-risk invoices (2 of 24): **INV-2026-207** — USD, total
  342,694.42, status `exception`, risk non-PKR currency;
  **CN-2026-001** — PKR, total −201,231.30, status `matched`
  (a legitimate credit note; no open exception; reviewed, not
  an exposure). Zero NULL-total, NULL-currency, or zero-total
  invoices.
- **One live exposure:** open exception
  `3e5a80f2-f0fb-424d-959f-c317b1b1a1d4` on INV-2026-207, reason
  `CURRENCY_MISMATCH`, open since 2026-11-15 — numerically
  under the PKR 500,000 limit, so the ordinary approver could
  approve it under the currently deployed (pre-fix) code.
  **The founder's hold covers it: no approvals, rejections, or
  mock ERP postings on the hosted pilot until the fixes are
  deployed and verified, and INV-2026-207 stays open and
  undecided.** The agent told the founder it performs none of
  those actions and cannot *technically enforce* the prohibition
  without a forbidden production change — the hold rests on the
  pilot users. No breach has been reported.
- Memberships: approver limit **500,000.0000** (correct); clerk
  `ap_clerk` limit NULL (correct — clerks cannot decide).
  **Zero NULL-limit approvers on hosted** — the F1a risk is
  latent only.
- Completed approvals (6): INV-2026-200 PKR 213,247.00 approve
  ×2 (seed); INV-2026-201 PKR 578,743.98 reject ×2 (seed);
  **INV-2026-202 PKR 448,993.00 approve by the pilot approver
  (2026-11-16)**; **INV-2026-203 PKR 286,970.98 approve by the
  pilot approver (2026-11-16)**. **No completed approval
  bypassed the PKR 500,000 limit.**
- Audit evidence: all six decisions have matching
  `exception_decided` audit events (ids 59, 60, 62, 64, 70, 79);
  payloads record decision, reason, invoice id, approval id —
  **not** total or currency.
- Uncertainties (stated in the original report): decision-time
  totals/currencies **cannot be proven** — only current stored
  values exist; the four seeded approvals carry `decided_by =
  NULL` in `approvals` (their audit actor is the seed admin UUID
  `33333333-3333-4333-8333-333333333333`); the approver limit
  shown is the current value.

## 7. Security architecture

The architecture did not change shape in this execution; the
fixes hardened it in place. The pieces, as they stand after
this work (all on branches unless noted):

- **Money:** `Decimal` in Python, `numeric(18,4)` in Postgres.
  No floats anywhere near a financial decision. Approval
  limits, totals, and comparisons are all Decimal.
- **Tenancy:** every tenant table has RLS plus `FORCE RLS`;
  the API runs as the restricted `ap_invoice_app` role
  (verified: not superuser, no BYPASSRLS). Cross-tenant tests
  exist and pass. The app role holds UPDATE on `audit_events`,
  but append-only is enforced by a BEFORE UPDATE OR DELETE
  trigger — the earlier documentation claim that the role had
  no UPDATE grant was wrong and is corrected in the overhaul
  (§17).
- **Audit:** every state change writes an audit event in the
  same transaction; the chain is hash-linked with a
  `pg_advisory_xact_lock` taken before reading `prev_hash`.
  This execution closed the one place that skipped the lock:
  the MCP `_audit_tool_call` (`mcp_server/store.py`) did a
  plain SELECT then INSERT, so concurrent tool calls could fork
  the chain. It now takes the same advisory lock as
  `write_audit`, and a 12-thread concurrency test verifies the
  chain stays intact with exactly 12 `mcp_tool_call` rows.
- **Authorization:** role checks on every route (approver/admin
  for decisions and posting; clerk for upload/correction;
  viewer read-only); segregation of duties at decision time
  (uploader cannot decide their own invoice) and now at posting
  time too (poster cannot be the uploader or the last field
  editor — §8). Approval limits enforced at decision time and
  re-checked at posting time against current values.
- **Authentication:** Supabase Auth (browser client) + stub-JWT
  mode for local tests. Session handling is the known weak
  spot: JS-readable cookies, no HttpOnly, no SSR. The interim
  hardening is §5; the architectural fix (SSR HttpOnly cookies)
  is a founder decision, not attempted here.
- **Secrets:** none in source, CI logs, reports, or commits
  (secret scan clean on every branch — §15). Passwords and keys
  live in the Secure Vault and gitignored files outside the
  repo.
- **What is still weak, stated plainly:** no CSP nonce (interim
  CSP uses `'unsafe-inline'`); no JWT revocation list (issued
  tokens live until expiry); no password-reset flow in code
  (despite an old architecture claim); no MFA verification;
  rate limiting only on login (5/min per IP and per email) and
  upload (10/min per user); `/health` is unauthenticated and
  discloses internals; 422 responses echo submitted values;
  settings tolerances lack range validation; downloads, exports,
  and failed logins are not audit-logged. These are the Phase A
  F4–F10 findings; none was in this execution's scope except
  where a stream touched the same code. They are in the risk
  register (§19) and the backlog (§24), not silently dropped.

## 8. Backend engineering

### Reliability fixes (Phases 5 + 7, `fix/matching-reliability` @ `b2c726f`)

Five confirmed defects, each fixed with tests (the agent's
commit `68bf43a`, plus the parent's dict-row test fix
`b2c726f`):

1. **Rematch terminal-state guard.** `rematch_invoice`
   (`services/invoices.py`) had no terminal-state guard: it
   silently un-approved decided invoices, deleting their
   exceptions and overwriting their status. It now raises
   `RematchError("INVOICE_TERMINAL", 409)` for approved /
   rejected / posted invoices **before** deleting anything.
   The route mapping (4 lines in `api/invoices.py`,
   `except RematchError → ApiError`) was outside the brief's
   exclusive file list; the agent flagged it explicitly, and it
   mirrors the existing `CorrectionError` pattern. Tests: 4
   integration (one per terminal state asserting 409 + status
   unchanged, plus a control: rematch on an open-exception
   invoice still returns 200).
2. **CSV export cap.** `export_invoices_csv` fetched **all**
   tenant invoices unbounded (`fetchall()`). It now has
   `LIMIT CSV_EXPORT_MAX_ROWS` (10,000, newest first). Test: 1
   integration (constant monkeypatched to 2, 3 seeded invoices
   → exactly header + 2 rows).
3. **Posting-time approval re-check.** `erp_posting.post_invoice`
   previously checked only `invoice["status"] == "approved"`.
   It now runs `_verify_approval_still_valid()` before
   `post_draft` (replays of an already-posted draft are
   unaffected — no new financial action). The re-check enforces:
   poster SoD (uploader **and** last field editor → 403
   `SEGREGATION_OF_DUTIES` — the last-editor check is an
   extension of the brief, which named only poster ≠ uploader;
   it closes the same hole), an approval record must exist
   (`APPROVAL_NOT_FOUND`), the decider must still hold a tenant
   membership, then the F1 guards re-run against the **current**
   total/currency and the decider's **current** limit using the
   exact codes/messages from `decide_exception`
   (`INVOICE_TOTAL_MISSING`, `INVOICE_TOTAL_INVALID`,
   `APPROVAL_LIMIT_NOT_CONFIGURED`, `CURRENCY_NOT_SUPPORTED`,
   `APPROVAL_LIMIT_EXCEEDED`; admin exempt from the limit only).
   Tests: 8 integration (happy path posts once; total corrected
   above the limit; currency changed to USD; decider limit
   lowered; NULL total; zero total; poster-is-uploader —
   approver uploads, admin approves, approver posts;
   poster-is-last-editor — a real `write_audit` event is
   appended so the chain stays intact). All assert no
   `erp_postings` row is created.
   **Merge-time cleanup:** `SUPPORTED_CURRENCY = "PKR"` is
   defined locally in `erp_posting.py` with a comment that it
   must stay in sync with `services.exceptions.SUPPORTED_CURRENCY`
   — that constant exists only on PR #4's branch, not on the
   `f2ced52` base. Unify the duplicated constant when the
   branches merge.
4. **MCP audit advisory lock.** `_audit_tool_call`
   (`mcp_server/store.py`) took no lock before reading
   `prev_hash`, while `write_audit` takes
   `pg_advisory_xact_lock(hashtext(tenant_id))` first. It now
   takes the same lock. Test: 1 integration (12 concurrent
   `get_invoice_data` calls via threads + barrier, then
   `verify_chain` intact and exactly 12 `mcp_tool_call` rows).
   **Honest limit:** the red state for this fix was not
   executed (no DB run was permitted in that stream) — the
   defect is proven by reading, and the test guards against
   regression; the parent's full-suite run is its first
   execution.
5. **Extraction timeout.** `_extract_file` ran the extractor
   synchronously in the request path with no timeout. It now
   runs on a single daemon worker thread with
   `EXTRACTION_TIMEOUT_SECONDS = 120` (module constant,
   monkeypatchable); on timeout it raises `ExtractionError`,
   which the upload path already maps to status `failed`.
   Tesseract's `subprocess.run` gets a 300s/page timeout
   (`_TESSERACT_TIMEOUT_SECONDS`), with `TimeoutExpired` mapped
   to `ExtractionError`. Red → green verified locally by the
   agent (before: the hung-extractor test ran the full 10s
   sleep with no error, and the tesseract test propagated a raw
   `TimeoutExpired` with `timeout=None`; after: 4 passed).
   Incident during verification: the agent's first bound
   (60s/page) made the existing
   `test_real_tesseract_on_rendered_scan` fail under CPU
   contention (E2E + unit suite on 1.5 shared CPUs; a working
   run took >60s) — raised to 300s with a comment (kills hung
   processes, not slow ones); the test then passed in isolation.

**Verification by the parent:** the integration file
(`tests/integration/test_reliability.py`, 15 tests) first ran
**14 passed, 1 failed** — the last-editor SoD test crashed with
`TypeError: tuple indices must be integers or slices, not str`
at `audit_log.py:35`, because the test called `write_audit` on
a plain psycopg connection while `write_audit` reads
`row["hash"]` and needs the dict row factory (the convention
everywhere else in the suite). Test bug, not an implementation
bug; fixed on the branch (commit `b2c726f`) and re-run:
**15 passed**. Full API suite on the branch: **271 passed, 2
skipped, 0 failed (442.45 s); ruff clean; mypy clean (42
files).** Reconciliation vs the f2ced52 base (252 passed): +15
reliability integration tests + 4 extraction-timeout unit tests
= 271. The commit message on `68bf43a` says "14 new integration
tests" — the actual count is 15; the code is unaffected.

### Other backend notes

- The synchronous extraction path, the 5-connection pool, and
  the missing posting-time SoD/limit re-check were Phase A
  latent risks; the re-check and the timeout are fixed here,
  the pool size is unchanged (no evidence it is a problem at
  demo scale).
- The explainer's LangGraph "human checkpoint" is still
  auto-confirmed immediately (Phase A finding, not in scope).
- No schema migration was introduced anywhere in this
  execution. The integration conftest hardcodes the migration
  list; no new migration means no conftest change was needed.

## 9. Frontend engineering

No broad redesign was attempted — Calm Finance is the
baseline, and the founder's instruction was to fix only
defects affecting clarity, correctness, accessibility, or task
completion.

### B1 — exception-detail total flash (`fix/exception-total-flash` @ `33cb7c6`)

The known defect: the exception detail page showed "Invoice
total —" while the invoice finished loading. Root cause
(verified in Phase A): the detail page discarded
`isPending`/`isError` and rendered
`formatMoney(invoice?.total)`, while `exception.invoice_total`
already exists in the payload (`lib/types.ts:85`).

**Fix:** `apps/web/app/(app)/exceptions/[id]/page.tsx` line
140 — `const invoiceTotal = exception.invoice_total ??
invoice?.total;` (mirroring the existing `invoice_currency`
pattern). All four use sites switched (three Decision-section
branches + the `DecisionConfirm` `amountText`, lines 260, 269,
276, 286). The invoice fetch is still used for vendor name,
invoice number, and uploader — only the total stops depending
on it. No other page touched, no redesign. 2 files, +53/−4.

**Test:** new regression test in
`apps/web/__tests__/exception-detail.test.tsx` ("shows the
invoice total from the exception payload, not the invoice fetch
(B1)"): the exception carries `invoice_total: "1100000.0000"`
/ PKR while the invoice fetch returns no total; asserts
"Invoice total PKR 1,100,000.00" renders, no "Invoice total —"
appears, and the amount reaches the decision confirmation
dialog. Agent's evidence: red (1 failed / 5 passed) → green
(file 6/6); ESLint clean; production build passes; full web
suite on the branch 117 passed / 2 failed — the 2 failures are
the known pre-existing main flakes, proven pre-existing via a
stash re-run on clean main. **Parent verification:** commit
confirmed on origin; fix confirmed at line 140 with all four
use sites; re-ran `exception-detail.test.tsx` in the worktree —
**6 passed**. **E2E-level verification of the flash behavior
remains NOT RUN** — recorded as such; the fix is unit-verified.

### F2 headers and Secure cookies

Covered in §5 (branch `security/f2-headers`). The headers were
verified live on a production build. Dark-mode live render was
verified locally pre-merge in the earlier redesign work and was
not re-checked here; the verification browser cannot emulate
color schemes.

### What was not touched

No page was redesigned, no component library was changed, no
accessibility test was weakened (the a11y E2E spec still
asserts with axe; its flaky navigation was fixed with a retry
helper on PR #4, assertions unchanged). Financial truthfulness
in the UI: the decision dialog shows the total with the limit
and the reason before anything is submitted, and closes with
Back submitting nothing — verified live in the earlier
redesign verification.

## 10. Invoice matching rule-by-rule inventory

Matching itself was not reimplemented — it is well-tested, and
the prompt said not to reimplement well-tested functionality.
What this execution did was verify the lifecycle around it and
fix the holes in it. The matching rules, with their test
evidence:

| Rule | Behavior | Test evidence |
|---|---|---|
| Duplicate detection | Same invoice number + vendor flagged as a duplicate exception | E2E `duplicate.spec.ts`; seed INV-2026-100 |
| PO matching | Invoice lines matched against PO lines by SKU + price | Unit + integration matching tests; seed data |
| GRN matching | Quantities matched against goods-received notes | Same suite |
| Price above contract | Unit price above the contract price → `PRICE_ABOVE_CONTRACT` | Exception fixtures; the OCR eval's reason checks (§11) |
| Price above PO | Unit price above the PO price → `PRICE_ABOVE_PO` | Same |
| PO not found | PO reference matches nothing → `PO_NOT_FOUND` | Same |
| Low confidence | Missing fields (e.g. no total) → `LOW_CONFIDENCE` | The F1b path depends on this: a NULL total reaches decision as an open exception |
| Currency mismatch | Non-PKR invoice → `CURRENCY_MISMATCH` | Seed INV-2026-207 (USD); the F1c guard depends on it |
| Overbilling | Any of the above variances that overstate the payable amount | OCR eval: recall measured per reason (§11) |

**Lifecycle fixes in this execution (all §8):** rematch now
refuses terminal invoices (approved / rejected / posted) with
409 instead of silently un-approving them; posting re-verifies
the approval against current values; the audit chain is
protected under concurrency. Invalid transitions fail safely:
a decision on an already-decided exception returns 409
CONFLICT on a different reason, 200 replayed=True on the same
decision + reason (tested, §4).

**Known matching limits (not fixed, not hidden):** matching
reads POs/GRNs from the local DB — there is no live ERP lookup
(the adapter interface has no `get_po()`/`get_grn()` methods,
despite what the old architecture doc claimed; corrected in
§17). The CSV export cap (10,000 rows) is a reporting limit,
not a matching limit.

## 11. OCR and extraction

### Verdict

**The ≥0.95 overbilling-recall gate is ACHIEVED locally:
overbilling recall 1.0 (12/12) with RapidOCR, up from the
reproduced baseline 0.5833 (7/12). False auto-approval is still
0.0.** Hosted OCR stays **disabled** (RapidOCR runs ~1.3 GB
in-process against a 512 MB Render free tier); enabling it
needs a separate deployment decision. The threshold was not
changed and no evaluation fixture was modified to inflate
performance (empty diff under `eval/datasets/` vs `main`).

### Methodology

- Branch `ocr/eval-improvements`, commit `ef86cbf`, pushed.
  8 files, +1,063/−34. No PR created yet.
- Datasets (existing synthetic labeled fixtures, unchanged):
  V1 text-layer set (200 cases) and the RW realistic set (98
  cases, seed 43, RapidOCR). The runner, the seed, and the
  reason-check gates are the project's own eval harness — no
  installed OCR specialist skill exists, which is a recorded
  limitation of this stream.
- Environment: Tesseract 5.3.4 was installed via apt by this
  stream; a VM replacement mid-session killed the first
  combined eval at 394s (SIGTERM) and wiped /usr (tesseract +
  Postgres binaries); the eval was re-run cleanly.

### Baseline (reproduced, not inherited)

- V1 text layer (200 cases): all field F1 1.0, lines 383/383,
  duplicate recall 1.0, false auto-approval 0.0.
- RW realistic set (RapidOCR): overbilling recall **0.5833
  (7/12)**, field F1s 1.0 (tp=92, 6 rotated failures excluded),
  line accuracy 0.9271 (178/192), clean-wrongly-flagged 0.359,
  6 extraction failures (rotated). Per reason:
  PRICE_ABOVE_CONTRACT 7/12, PRICE_ABOVE_PO 3/12 (0.25),
  PO_NOT_FOUND precision 0.25, LOW_CONFIDENCE precision 0.29.
  Raw reports:
  `eval/reports/rw-baseline-rapidocr/2026-11-18.json`
  (recall 0.5833) and `eval/reports/rw-fix123/2026-11-18.json`
  (recall 1.0). Parent verification: both JSONs read directly;
  the touched unit tests re-run by the parent — **43 passed, 1
  skipped** (paddleocr skip only) — exactly matching the
  agent's claim.

### The three fixes, with measured deltas

- **Fix 1 — orphan tax% row join + 4-part row parsing**
  (`ocr.py`, `_parse.py`): recall → 0.75 (9/12), lines →
  0.9583, clean-flagged → 0.3462. A Fix-1 regression on
  `ocr-errors-053` (a `」18%` line merged into the next row,
  fabricating SKU `」18%`) was found by the eval run and fixed
  by generalising the orphan pattern to any non-alphanumeric
  leading characters and excluding rate fragments from the
  bare-token rule, pinned by a regression test.
- **Fix 2 — text-layer fallback chain** (`pdf.py`):
  pdfplumber → PyMuPDF → OCR-only-if-no-text. Rotated text
  PDFs recovered; extraction failures 6 → 0.
- **Fix 3 — OCR 180° retry + table-header recognition by
  column labels** (`ocr.py`, `_parse.py`): upside-down
  image-only scans rescued; also fixed the `SKUI` header
  misread and aligned the `ocr_stub` fixture with the new
  `rotate_180` signature.

**Combined (RapidOCR): recall 1.0 (12/12), line accuracy
0.9709 (200/206), field F1s all 1.0 (tp=98), false
auto-approval 0.0, clean-wrongly-flagged 0.3462, all gates pass;
294.5s, 1,277 MB.**

### Experiments

- **(a) 300 DPI renders: WORSE everywhere** (lines 0.9223,
  invoice number `OD-8331` → `0D-8331`, clean-flagged 0.4231,
  `reason_checks_pass` false) — **reverted to 200 DPI**, negative
  result recorded in a code comment and in `FINAL.md`.
- **(b)/(e) Tesseract 5.3.4:** recall 1.0, lines **1.0
  (206/206)**, faster (158.9s vs 294.5s), lighter (686 MB vs
  1,277 MB), PO recall 0.667 vs 0.5, LOW_CONFIDENCE false
  positives 3 vs 16 — but vendor F1 0.9796 (`MPvt)` misread ×2)
  and one spurious TAX_MISMATCH on clean scan-011, so
  `reason_checks_pass` is false. **No multi-engine fallback
  was implemented** (the zero-lines trigger fires on zero RW
  cases — nothing to rescue); Tesseract is documented as a
  validated alternative; **the default stays RapidOCR**.
- **(c) Number/currency normalisation: not implemented** — no
  amount digit confusions were observed; normalising `P0-` →
  `PO-` would invent a PO reference.

### Residuals (honest)

- PRICE_ABOVE_PO recall 0.5 (a PO misread as `P0-…` fails
  safe to review, not to approval).
- 6/206 lines still wrong (SKU truncation `LAP-14` →
  `LAP-1`).
- Clean-wrongly-flagged 0.3462 — a review burden, not a safety
  issue: wrongly flagged clean invoices go to a human, they
  are not auto-approved.
- V1 re-run after all fixes: still perfect (11.2s, 120 MB).
- Eval trio written: `docs/evaluation/METHODOLOGY.md`,
  `BASELINE.md`, `FINAL.md`.
- Still open: record the OCR engine in eval reports; score
  subtotal / currency / PO as fields; duplicate recall
  unmeasured on RW; PaddleOCR unmeasured on this VM (its
  runtime is broken here — onednn/PIR NotImplementedError);
  Tesseract PSM tuning not attempted.

## 12. ERP and posting

### Current state (mock adapter only — never a live integration)

The adapter is `ap_invoice/integrations/erp.py::post_draft`:
it writes an `erp_postings` row idempotently on
`(tenant_id, idempotency_key)` (unique constraint; INSERT uses
ON CONFLICT DO NOTHING so concurrent same-key posts serialize
and the loser re-reads the winner's row as a replay), returns
a deterministic draft_id (`"MOCK-" + sha256(idempotency_key)
[:12]`), and never calls any external system. The
`erp_adapter` config value is inert — only echoed in `/health`
(`main.py:186`); nothing switches on it.

### Vendor-neutral design (`docs/erp-design` @ `00320e3`)

`docs/erp/INTEGRATION_DESIGN.md` (8 sections) and
`docs/erp/CONTRACT_TEST_PLAN.md`:

1. **The approval core never knows which ERP it talks to.**
   The service layer owns the transaction, the idempotency
   record, the status change, and the audit event; a provider
   adapter owns only the provider call and returns a normalized
   result. Swapping providers never touches `decide_exception`,
   matching, or audit code.
2. **Provider idempotency support is a disqualifier, not a
   nice-to-have.** Delivery is at-least-once; safety depends on
   passing our key to the provider and letting it deduplicate.
3. **Unknown outcome means reconcile before retrying, never
   blind-retry.** A `get_draft_status` check first; only if the
   provider holds nothing may the request be sent again, with
   the same key.
4. Failure / retry / timeout spec, state transitions +
   reconciliation (including shadow mode and the CSV / file-export
   fallback), security model, first-provider selection
   criteria, and blocked items are all specified in the design
   doc. No real external ERP connection exists and none is
   claimed; provider-specific integration is **blocked until
   the first customer and a target ERP are identified** — the
   founder's interviews determine the first target, and no
   vendor (SAP, Oracle, Odoo, QuickBooks, Xero, Dynamics) is
   assumed.

Honest gaps recorded in the design doc: ARCHITECTURE.md §14.4
(on `main`) described an adapter interface with `get_po()` /
`get_grn()` — neither exists as an adapter method (POs/GRNs
are read from the local DB by matching code); it claimed
retries with exponential backoff and circuit breakers on the
ERP adapter — no retry queue or circuit breaker exists
anywhere in `apps/api/src/`; no dedicated posting test file
existed (posting tests were scattered across
`test_concurrency.py`, `test_invoice_flow.py`,
`test_security.py`). The architecture doc was corrected on the
overhaul branch (§17).

### Contract tests (on `fix/matching-reliability`, 11 tests, 11 passed)

`apps/api/tests/integration/test_erp_posting.py` — the file the
plan proposed, written against the reliability branch's merged
behavior (the plan said "after the reliability branch merges";
writing them on the branch itself is equivalent and they are
verified with the branch):

- Replay returns the stored draft (same draft_id, one row,
  still posted); replay through a fresh client keeps one draft;
  missing key → 400 `VALIDATION_ERROR`, no row.
- Same key, different invoice → 409
  `IDEMPOTENCY_REPLAY_MISMATCH`, B stays approved, one row.
- Key reuse across tenants: both posts succeed (keys are
  per-tenant); the mock draft_id is key-derived, so the same
  key yields the same draft_id in both tenants — asserted as
  expected mock behavior, with the two posting rows
  distinguished by invoice_id.
- Second post with a new key → 409 `CONFLICT` (the status
  gate, not the key).
- Cross-tenant post → 404 `NOT_FOUND`; posting rows invisible
  to the other tenant's app-role read (RLS).
- Successful post writes one `invoice_posted` event with
  `draft_id` + `adapter: "mock"`, chain intact; replay writes
  no second event; clerk post → 403, no post event, no row.
- Two test bugs were found and fixed by the parent (test-side,
  not implementation): a second upload in one test collides on
  the fixed vendor tax_id `NTN-1000000` (invoice B is now a
  direct-SQL fixture), and the cross-tenant draft_id assertion
  was wrong for the key-derived mock draft_id.
- **Not implementable against the current code** (recorded in
  the test file header): failed-post recording (no
  `invoice_post_failed` event exists), adapter timeouts (the
  mock makes no network call and cannot time out), retry bounds
  (there is no retry loop — a failed post stays failed until a
  human retries it). The plan's §5 presumes a retry mechanism
  that does not exist; adding retries is a design decision for
  the founder, not a test to write against missing code.
- The different-key concurrency race is not duplicated here —
  it is already covered by
  `test_concurrency.py::test_concurrent_posts_different_keys_both_rejected_after_first`.

Full API suite including these 11 tests: **282 passed, 2 skipped
(446.66s); ruff clean; mypy clean (42 files).** The file is
committed on the branch (`c96ffac`).

## 13. Database and storage

- **Schema:** 7 migrations, no new migration in this execution.
  All 20 tenant tables have RLS + `FORCE RLS`; the API runs as
  the restricted `ap_invoice_app` role. Cross-tenant queries
  and unauthorized mutations are covered by `test_rls.py` and
  `test_rls_app_role.py` (both pass in the full suite).
- **Audit integrity:** append-only via a BEFORE UPDATE OR
  DELETE trigger; hash chain with the advisory lock (§7); the
  one un-locked writer (MCP) is fixed (§8). `verify_chain`
  passes on every suite that exercises it. No production
  audit history was rewritten, and no production write-probe
  was disguised as SELECT-only — the only hosted queries were
  the Phase B read-only check (§6).
- **Storage:** invoice files live in a Supabase bucket. The
  bucket's `public=false` setting was listed in Phase A as
  REQUIRES_EXTERNAL_VALIDATION and remains unverified (it needs
  a hosted check the founder has not authorized in this
  execution). Uploads are buffered before the size check (F4
  finding, not fixed). The hosted CORS value was also listed as
  requiring external validation; the Render CORS setting is
  production-only per the earlier verification, and the live
  value was not re-read here.
- **Data integrity notes:** seed inserts 22 invoices (the
  docstring claiming 24 is stale — corrected in the overhaul);
  hosted 24 = seed 22 + 2 live uploads. `/health`'s
  `schema_version` is a table-existence heuristic, not a
  migration-version read. The `jobs` table exists and no code
  uses it (ADR-006 was dropped for that reason).

## 14. Testing

### Complete matrix (all measured 2026-11-18, local)

| Suite | Branch / commit | Result | Notes |
|---|---|---|---|
| API (full) | PR #4 head `76254bf` | **272 passed, 2 skipped** (656s) | Skips: paddleocr not installed; live hosted-bucket test |
| API (full) | `fix/matching-reliability` @ `b2c726f` | **271 passed, 2 skipped** (442.45s) | +15 reliability + 4 timeout tests vs the 252 base |
| API (full) | reliability + contract tests (`c96ffac`) | **282 passed, 2 skipped** (446.66s) | Ruff clean; mypy clean (42 files) |
| API coverage | PR #4 head `76254bf` | **89%** statements | 2,965 stmts, 260 missed, 890 branches, 128 partial |
| API unit (timeout file) | reliability | 4 passed | Red → green verified by the agent |
| API unit (OCR touched) | `ocr/eval-improvements` | 43 passed, 1 skipped | Re-run by the parent |
| Web (full) | PR #4 head `76254bf` | **120 passed** | 42s |
| Web (full) | `fix/ci-coverage` | 116 passed, 2 failed | The 2 known pre-existing main flakes |
| Web (full) | `security/f2-headers` | 124 passed, 2 failed | Same 2 flakes; 8 new header/cookie tests pass |
| Web (full) | `fix/exception-total-flash` | 117 passed, 2 failed | Same 2 flakes; B1 regression test passes (6/6 file) |
| Web coverage | `fix/ci-coverage` | **80.7% stmts, 72.9% branches, 65.3% functions** | 3,063/3,796 stmts; 40 files |
| Web (B1 file, parent re-run) | `fix/exception-total-flash` | 6 passed | Re-run by the parent |
| E2E | PR #4 head `76254bf` | **39 passed** (27.2 min) | Log `docs/security/evidence/e2e-rev3-run1-2026-11-18.log` |
| E2E | reliability branch | **39 passed** (9.1 min) | Run 2, log `_bootstrap-logs/tmp/e2e-reliability-run2.log`; run 1 failed at globalSetup (worktree had no `.env`, fixed by symlink). **See the _ROOT caveat below — this run's server connected as the superuser, so it is functionally passing but NOT RLS evidence.** |
| E2E | `fix/config-root-env-path` @ `36dbe0d` (as app role, 2026-11-19) | **38 passed, 1 failed** (15.5m) | Log `_bootstrap-logs/tmp/e2e-config-root-run1.log`. The 1 failure is `a11y.spec.ts:55` — the known raw-click race (toHaveURL timeout on the exceptions list); this branch lacks PR #4's retry fix. Role verified three ways: globalSetup readiness check, settings probe (DSN user `ap_invoice_app`), and `pg_stat_activity` showing the server's pool backends as `ap_invoice_app`. **This run is the live-server RLS evidence; the §23 caveat is lifted.** |
| E2E | `integration-candidate` @ `77c2cd2` (as app role, 2026-11-19) | **39 passed, 0 failed** (10.0m) | Log `_bootstrap-logs/tmp/e2e-candidate-run1.log`. The clean confirmation: PR #4 + PR #16 + reliability combined, server as the app role, a11y:55 passing under PR #4's retry fix. **Combined verification COMPLETE.** |
| Web (full) | `fix/matching-reliability` | **116 passed, 2 failed** | The 2 known pre-existing main flakes |
| API (full) | `fix/config-root-env-path` (first run) | **253 passed, 1 failed, 2 skipped** (1297.32s) | The 1 failure was `test_storage.py::test_supabase_backend_requires_service_role_key` — it started failing because the server now actually reads the real `.env` (which carries a service role key); fixed by isolating the test's Settings from the ambient `.env` |
| API (full) | `fix/config-root-env-path` @ `36dbe0d` (re-run, 2026-11-19 ~01:45 PKT) | **261 passed, 2 skipped, 0 failed** (394.39s) | Reconciles exactly: 252 base + 5 config tests + 4 role tests; skips are paddleocr + live hosted-bucket. Log `_bootstrap-logs/tmp/api-config-root-rerun.log` |
| API (full, CI) | `fix/config-root-env-path` @ `36dbe0d` — run 44393218661 | **259 passed, 4 skipped, 0 failed** (39.19s) | All 3 CI jobs success. Extra skips vs local: the CI-only cluster test + the tesseract test (no binary on the runner); 263 collected in both environments |
| API (targeted) | `fix/config-root-env-path` | **31 passed** | `test_config` + `test_storage` + `test_db_role` + `test_rls_app_role` (the 16 RLS-file errors in that run were the local cluster being down after a VM replacement, not the code) |
| API (targeted) | `fix/config-root-env-path` (post-CI-fix) | **47 passed** | `test_db_role` + `test_rls_app_role` + `test_config` + `test_storage`; CI simulation (`CI=true`) 3 passed / 1 skipped |
| Web (targeted) | PR #4 head `76254bf` (2026-11-19) | **14 passed (2 files)** | The two exact files that failed on the reliability branch (`exception-detail`, `invoices`) pass here — PR #4's flake fixes confirmed, no duplication |
| E2E (B1 flash) | — | **NOT RUN** | Unit-verified only |
| Eval (OCR) | `ocr/eval-improvements` | Recall 1.0, FAA 0.0 | §11 |
| Lint / types | all branches | ruff + mypy clean; eslint clean on changed files | `make lint` runs only `ruff check` + `mypy` — **not** `ruff format --check`; under ruff 0.17.5, 26 files "would be reformatted" (24 pre-existing drift on `main`) |
| Secret scan | all branches | clean | CI's exact patterns; earlier broader grep hits were env-var names in docs and a fake JWT in gitignored scratch |
| pip-audit | local, 2026-11-18 | **No known vulnerabilities found** | Now a CI job (§15) |

**E2E count resolution (recorded for the record):** 38 spec
tests + 1 auth-setup test = 39 listed. The old "40/40" claim
is withdrawn — it miscounted two `.test()` regex calls in
`screen-reader.spec.ts`. The E2E run-1 a11y:55 failure's trace
was lost when an isolated rerun overwrote `test-results/`
(recorded in the assessment as a process mistake); the
isolated rerun passed and run 2 was 39/39. On PR #4 the
a11y:55 navigation flake was fixed with a retry helper
(`openFirstExceptionFromList`, mirroring the existing
`openExceptionFromInvoice` pattern), axe assertions unchanged.

**Web flakes — investigated against clean main, fixed on PR
#4 (not duplicated elsewhere):** a clean-main run reproduced
both flakes (118 passed, 2 failed). (a)
`exception-detail.test.tsx` "shows the template banner…":
fetch hops exceeded the default 1000ms `waitFor` under parallel
load → that test's `waitFor` given `{ timeout: 5000 }`. (b)
`invoices.test.tsx` oversize test: builds an 11 MB `File` in
jsdom, timed out at 5000ms (2,515ms in isolation; the app check
is a cheap `file.size > MAX_BYTES`) → 15s test timeout.
Assertions unchanged; no test weakened or skipped.

**The `_ROOT` finding — what the E2E evidence does and does not
prove (2026-11-19):** `apps/api/src/ap_invoice/config.py`
resolved the repository root one directory too few
(`parents[3]` = `apps/`), so the local server never read the
repo-root `.env` and silently ran on the built-in defaults —
including the **superuser** DATABASE_URL. Every local/E2E run
therefore connected as the Postgres superuser, bypassing RLS,
while the API test suite (which builds its DSNs from `.env`
directly) correctly used the app role. Hosted is unaffected
(Render env vars take precedence). The fix is on branch
`fix/config-root-env-path` (draft PR #16) with regression tests
and a startup guard that refuses a silent superuser default.
**Consequence, stated plainly:** all prior E2E passes —
including the 39/39 on the reliability branch and the 39/39 on
PR #4 — are functionally valid but are NOT evidence that RLS
holds through the live server. The API-level RLS tests (app
role, cross-tenant reads blocked, no-context sees nothing) are
unaffected and remain the RLS evidence. The full E2E re-run
under the app role is owed before any claim that RLS is verified
end-to-end. The scorecard (§23) areas 6 and 7 carry this caveat
and are marked under review until that re-run lands.

**What the numbers do not prove:** a coverage percentage is
not a security claim. The 89% API figure includes error paths
that are executed but whose *behavior* is only pinned where a
test asserts it. The decision guards, the posting re-check,
and the audit chain are pinned by assertion, not by coverage
alone. No suite was reported as passing on a subset: every
"passed" line above is a full-suite run on the named branch.

**Test inventory correction:** the reliability agent's commit
message says "14 new integration tests" — the actual count is
15 (4 rematch + 1 CSV + 8 posting + 1 MCP-concurrency + 1
upload-timeout). The code is unaffected; the correct number is
used everywhere in this report.

## 15. CI and DevOps

**CI as it stands on `main` (`f2ced52`):** three jobs (api with
a Postgres 16 service container; web; secrets). The api job
runs `uv sync --frozen --extra dev --extra ocr` (the `--extra
ocr` was a fix — CI used to miss it), then the API suite, then
`ruff check` + `mypy`; the web job runs vitest + eslint + the
production build; the secrets job runs the secret-scan
patterns. CI runs on pushes to `main` and on PRs.

**Changes on `fix/ci-coverage` @ `ae9d27e` (5 files):**

- **`pip-audit` job:** runs `uv run --with pip-audit pip-audit`
  in `apps/api`. A finding fails the job. Verified locally:
  no known vulnerabilities found. (Why `uv run --with` and not
  `uvx`: `uvx pip-audit` audits an empty ephemeral environment
  and would always pass.)
- **`e2e-smoke` job:** runs `login`, `exception-approve`, and
  `reject` specs on every PR against a Postgres service
  container. `apps/web/e2e/global.setup.ts` skips `db-start.sh`
  when `CI_E2E=1` (the service DB is already up; `DATABASE_URL`
  points at it). The full 39-test suite stays a manual release
  gate — it takes ~27 min locally and would cost ~10x the
  smoke job's minutes per PR. The smoke job is **validated by
  CI itself when this branch's draft PR is created**; if it
  fails there, the fix belongs on this branch. That validation
  has not happened yet.
- **Web coverage dependency:** `@vitest/coverage-v8` 3.2.4 as a
  devDependency. Gotcha recorded: the text reporter prints
  nothing on this setup, and the JSON report is only written
  if `--coverage.reportOnFailure` is passed when tests fail.
- **YAML validated after the edit** (5 jobs: api, web, secrets,
  pip-audit, e2e-smoke). Gotcha: writing the file, the
  `POSTGRES_PASSWORD:` line lost its leading indentation —
  fixed with `sed` to exactly 10 spaces; always re-parse YAML
  after edits containing password-like values.

**Free-minutes budget:** November actual 705 min used, $0
billed (2,000-min allowance). Monitoring adds ~240 min/mo; CI
~80–190 min/mo. The smoke job is estimated at ~6–10 min per
run; at ~15 PR runs/mo that is ~90–150 min/mo — the total
stays well inside the allowance. No paid CI usage was incurred
or is proposed.

**DevOps notes:** `make lint` does not run `ruff format
--check` (26 files would be reformatted, 24 of them
pre-existing drift on `main` — not reformatted in any PR
here). The E2E global setup runs `bash scripts/db-start.sh`
locally; in CI the service container replaces it. Deploy
previews: `[skip netlify]` does **not** skip deploy previews
for pushes containing application code — PR #4 built previews
despite the marker. Previews were **not published**; published
production is unchanged at `6afc2e54`. Netlify credits
223.6/300; a production publish costs a flat 15 credits, and a
rollback publish costs another 15.

## 16. Backup and recovery

**Current state, stated plainly: HOSTED BACKUP: NOT
IMPLEMENTED / DEFERRED. HOSTED RESTORE: NOT VERIFIED. REAL
CUSTOMER DATA GATE: BLOCKED.** With no backup at all, RPO
today is everything since seeding (unbounded) and RTO is
undefined. Nothing in this execution changes that — and
nothing here executed a backup, export, restore, drill, or
scratch-project creation, per the founder's deferral
(2026-11-16).

**What was delivered (engineering-prepared, not operationally
complete):** branch `docs/backup-readiness` @ `7ca4e15`, 3 new
files under `docs/recovery/`, 909 insertions, no existing file
touched:

- **RECOVERY_SPEC.md** — the 9 components a restore must
  cover together (Postgres data, Auth identities with stable
  IDs, memberships/limits, RLS + app role, audit chain, Storage
  objects, env config, secrets, deployment); a 12-step recovery
  order (founder stop → scratch target → migrations → app role
  → data dump → Auth identities **before** memberships →
  storage → full verification → config → smoke test → founder
  decision → destroy scratch + record); the backup-set
  definition (dump + storage copy + Auth export + manifest,
  same window, never contains secrets); restore rules; roles
  and approvals; 5 contradictions in the existing docs (§8).
- **RESTORE_VERIFICATION.md** — 20 checks (A-1…G-2) with exact
  command/query shape and pass criteria, including the
  open-exception set with INV-2026-207 staying open and
  undecided; scratch project only; read-only except the trigger
  probe inside a rolled-back transaction.
- **GAP_REGISTER.md** — 16 gaps (G-01…G-16), each labeled
  BLOCKED / NOT IMPLEMENTED / NOT VERIFIED with what unblocks
  it.

**Proposals, not guarantees (the founder sets them):** RPO ≤
24 hours (daily 02:00 backup, the cadence already in
`scripts/backup-cron.txt`); RTO ≤ 4 hours wall-clock from the
founder's decision to a restored scratch project passing every
check (basis: local restore measured ~5s, restore+verify ~8s
at dev size; the time is dominated by provisioning, dashboard,
identity, and verification work; the first real drill replaces
it with a measured time).

**Top gaps:** G-01 no hosted backup exists (BLOCKED —
unblocked by the founder authorising the first manual backup
or a Pro upgrade, $25/mo); G-02 no hosted restore ever
executed (BLOCKED); G-03 no free Supabase slot for a scratch
target (BLOCKED — the org holds CaseThread + the pilot against
the 2-project free allowance); G-04 no Auth export procedure
tested (NOT IMPLEMENTED); G-05 no bucket-copy mechanism (NOT
IMPLEMENTED); G-06 backup-credential holder/location undecided
(BLOCKED); G-07 RPO/RTO targets undecided (BLOCKED); G-08
single owner, no handover (BLOCKED); G-09 backup artifacts on
one machine's disk (NOT IMPLEMENTED); G-10/G-11 stale
backup/monitoring claims in DATABASE.md §10 / SETUP.md /
OPERATIONS.md (corrections already on `docs/overhaul`); G-12/
G-13 superseded "pilot does not open until backup exists" /
"drill before opening" lines; G-14 no backup-failure alerting;
G-15 identity-restore procedure unwritten; G-16 no hosted
retention rule.

**Contradictions found (both sides quoted in the spec):** C-1
"nightly pg_dump" that does not exist (DATABASE.md §10 +
SETUP.md vs RECOVERY.md "There is no backup of the hosted
data" + the founder's deferral); C-2
`scripts/backup-cron.txt` "the pilot does not open until a
backup AND a verified restore exist" — but the pilot opened
2026-11-17 with backups deferred (the founder's decision is
authoritative); C-3 `docs/pilot-backup-restore.md` step 2 "run
the drill before the pilot opens"; C-4
`docs/first-backup-guide-2026-11-16.md` "reset the database
password first" — do NOT follow now (it would break the live
API's DATABASE_URL until Render is reconfigured); C-5 two
artifact homes (`_bootstrap-logs/backup-drill/` vs
`backups/backup-20261115-091805/` + `-091848/`), both on the
main checkout's disk, both gitignored, different runs
(housekeeping gap, not a data contradiction).

## 17. Documentation

Branch `docs/overhaul`, HEAD `c17cd02` (original commit
`7260da3`; follow-ups `b494a40`, `523ca62`, `c17cd02`). 13
files changed, 606 insertions / 278 deletions; commit messages
carry `[skip netlify]`; secret-scan patterns run over all 13
files: clean. No tests run on this branch (shared test DB
contention — per the brief).

**Rewritten:** README.md (full rewrite — live restricted demo,
Netlify not Vercel, RapidOCR locally / text-layer hosted /
template-only explanations, live URLs, the 2 pilot users +
PKR 500,000 limit, mock ERP, the financial-action hold +
INV-2026-207, honest limitations; the false LICENSE claim
removed); ARCHITECTURE.md (full rewrite — §11 corrected to the
truth: JS-readable cookies, SameSite=Lax, no HttpOnly/Secure,
no CSP/headers, no @supabase/ssr, no middleware; Google
sign-in / password reset / account deletion claims removed;
the F3 defect described as-is on `main` with a PR #4 pointer;
§7 LLM ladder = not implemented, template-only; Vercel →
Netlify; no staging; synchronous extraction; no
Langfuse/circuit breakers; the `jobs` table unused;
render.yaml staleness noted; §14.4 corrected in `c17cd02` —
the adapter interface is `post_draft` only, no `get_po()` /
`get_grn()`, no retry queue or circuit breaker, with a pointer
to `docs/erp/INTEGRATION_DESIGN.md`; §14.3 OCR recall
corrected 0.5833 → 1.0 with the hosted-disabled reason); API.md
(full rewrite — all 23 routes enumerated from the routers;
rate limits corrected: login 5/min per IP **and** per email,
upload 10/min per user, no general 120/min; nonexistent error
codes `422 EXTRACTION_FAILED` / `503
DEPENDENCY_UNAVAILABLE` removed; the invented `sort`
parameter removed; F1 fail-open edges on `main` + PR #4 pointer
documented; the Idempotency-Key-required-but-not-stored-for-
decisions nuance; the missing rematch terminal-state guard
flagged; CSV export flagged unbounded; settings PUT flagged
not range-validated); DATABASE.md (§8 conflation fixed: seed
loads 22 invoices, not a "200-invoice labelled set" — that is
the eval frozen set; 20 demo-tenant + 1 other-tenant vendors =
21; §4 corrected: the app role DOES hold UPDATE on
`audit_events`, append-only is enforced by the BEFORE UPDATE
OR DELETE trigger; §10 corrected: no hosted backup, no nightly
pg_dump workflow, founder-deferred NOT VERIFIED; the
optimistic-concurrency claim removed — no `version` column);
SETUP.md (Docker paragraph corrected — the daemon runs,
`setns` is the blocker; env table rewritten with a "keys the
code does NOT read" list; `supabase start` →
`scripts/db-start.sh`; PaddleOCR → RapidOCR); TESTING.md (CI
rewritten to the real 3 jobs; E2E count corrected to 39;
coverage targets labeled targets, not measured gates; the
`.env.test` claim removed); PLAN.md (re-baselined: demo live;
protected routes **PASS** 2026-11-17 replacing "checked, not
passed"; expired-session still unverified; F1–F11 table
corrected); MONITORING.md (sections reordered 1,2,3,7,4,5,6 →
1–7, pure move); OPERATIONS.md (monitoring "enabled 2026-11-18
(PR #2, `bba191c`)").

**ADRs written to `docs/adr/`** (a deviation from the brief's
`docs/architecture/` — accepted, because the repo AGENTS.md,
the ADR index, ARCHITECTURE §17, and existing ADR-0005 all use
`docs/adr/`): `0001-ai-reads-deterministic-decides.md`,
`0002-supabase-netlify-free-tier.md` (records the Vercel →
Netlify amendment 2026-11-16), `0003-llm-ladder.md` (status
"Accepted as design, **not implemented**"),
`0004-mock-erp-first.md` (mock implemented; ERPNext not
started). **ADR-006 dropped** (the jobs table exists, no code
uses it — evidence too thin).

**Follow-ups by the parent:** `b494a40` (ADR index corrected;
MONITORING.md credits 223.7 → **223.6/300**; OPERATIONS.md repo
`main` @ `145bfd0` → `f2ced52` and the "enabling the scheduled
monitoring workflow" line removed from the founder-approval
list — already enabled); `523ca62` (MONITORING.md §3 note
rewritten with the corrected late-run diagnosis); `c17cd02`
(ARCHITECTURE.md §14.4/§14.3 corrections above).

**Still stale, out of the original brief's scope** (note here,
fix if cheap): PRD.md, DESIGN.md, RULES.md, repo MEMORY.md,
and docs/PROGRESS.md carry stale material; PLAN.md "Next
steps" item 1 still references the settled backup decision.

## 18. Customer validation

**Nothing was validated with a customer in this execution.**
Zero interviews, zero prospect conversations, zero willingness
to pay, zero paying customers. Everything in this section is
preparation — and it is labeled as such wherever it appears.

Branch `docs/commercial-readiness`, commit `8f24d02`, pushed.
12 new files, 2,090 lines, all under `docs/commercial/`, no
existing file touched, commit carries `[skip netlify]`. The
accepted kit in `docs/validation/` remains the single home for
validation (per the Phase A §12 reconciliation — the master
prompt's `docs/customer-validation/` largely duplicates it and
was **not** created; only the FEEDBACK_TEMPLATE is genuinely
new, and it should move into `docs/validation/` when the kit
merges):

- **VALUE_PROPOSITION** — claims-clean, with a proven-vs-not-
  proven table.
- **BUYER_HYPOTHESES** — 13 hypotheses (H-1–H-13), each labeled
  with the evidence that would confirm or refute it.
- **DEMO_NARRATIVE** — synthetic seed numbers only (24
  invoices, 9 open exceptions, INV-2026-204 PKR 11,800.00,
  INV-2026-100 duplicate, E2E-1002 SoD block, PKR 500,000
  limit); honest failure modes included.
- **COMPETITIVE_POSITIONING** — 6 axes, no vendor named, no
  asserted wins.
- **PROSPECT_QUALIFICATION_CHECKLIST** — 8 must-haves, 6
  nice-to-haves, 10 disqualifiers.
- **ROI_TEMPLATE** — inputs + formulas in words; the worked
  example uses clearly-labeled **invented** numbers (PKR
  2,000/hr, 2× PKR 150,000 duplicates, PKR 200,000 overpayment,
  PKR 50,000 discounts, PKR 30,000/mo tools) — flagged twice
  as invented, never to be quoted; the return is "not
  calculable" until the founder sets a price.
- **PAID_PILOT_SCOPE** — minimal pilot: 4 weeks, 1 company, 1
  approver, up to 2 clerks; Required vs Deferrable per the
  master prompt (verified backup/recovery is Required before
  real financial data).
- **PROCUREMENT_SECURITY_QUESTIONNAIRE** — 33 questions
  answered from Phase A evidence, honest NO / NOT VERIFIED
  throughout: no DPA, no SLA, no hosted backup, no restore
  verification, no CSP, no password reset, no MFA verification,
  no pen test, no dependency scanning in CI (now fixed as a CI
  job — §15 — but the questionnaire predates it and should be
  updated when the branch merges).
- **PRICING_DISCOVERY** — questions only, "never name a price
  first". **No price exists anywhere in the kit.**
- **ONBOARDING_CHECKLIST** — Parts A–F; every Part A item is
  Blocked or a Founder decision.
- **FEEDBACK_TEMPLATE** — with field-to-scorecard mapping,
  prospect IDs only, no contact details.
- **VALIDATION_RECONCILIATION** — `docs/validation/` wins as
  the single home; `docs/customer-validation/` not created.

The founder's earlier decisions still govern: he leads the
initial prospect conversations personally; the validation
branch stays unmerged; the tracker stays empty until he
supplies real findings; no agent-sent outreach; the
~60%-to-first-paying-customer figure is his planning estimate,
never a verified metric.

## 19. Security and reliability risk register

Reconciliation of the Phase A risk table (R1–R15) with this
execution's findings. "Now" is the branch state; "hosted"
is what is actually live, which is the pre-fix code.

| ID | Risk | Baseline | Now (branches) | Hosted |
|---|---|---|---|---|
| R1 | Approval-limit bypass (F1) | HIGH — reproduced | **Fixed** — 20 guard tests, PR #4 | Still exposed until the release deploys; hold in force |
| R2 | Failed sign-out re-auth (F3) | HIGH — reproduced | **Fixed** — fallback chain + tests, PR #4 | Still exposed until the release deploys |
| R3 | JS-readable session cookies, no CSP (F2) | Medium | **Reduced** — headers + Secure flag; no HttpOnly/SSR | Unchanged (headers are web-tier, deploy with the F2 branch) |
| R4 | OCR overbilling missed | HIGH (recall 0.5833) | **Reduced** — recall 1.0 local; hosted OCR disabled | Unchanged (text-layer only) |
| R5 | No hosted backup / restore | HIGH | **Unchanged** — spec + gaps written; still NOT IMPLEMENTED | Unchanged |
| R6 | Rematch un-approves decided invoices | Medium (latent) | **Fixed** — 409 guard + tests | Exposed until the reliability branch merges/deploys |
| R7 | Posting without re-check | Medium (latent) | **Fixed** — re-check + 8 tests | Exposed until the reliability branch merges/deploys |
| R8 | MCP audit chain fork | Low (latent) | **Fixed** — advisory lock + concurrency test | Exposed until the reliability branch merges/deploys |
| R9 | Unbounded CSV export | Low | **Fixed** — 10,000-row cap + test | Exposed until the reliability branch merges/deploys |
| R10 | Hung extractor hangs the request | Low | **Fixed** — 120s timeout + tests | Exposed until the reliability branch merges/deploys |
| R11 | No password-reset flow | Low | **Unchanged** — absent in code; doc claim removed | Unchanged |
| R12 | No JWT revocation | Low | **Unchanged** — documented, not implemented | Unchanged |
| R13 | Settings tolerances unvalidated | Low | **Unchanged** | Unchanged |
| R14 | No audit for downloads/exports/failed logins | Low | **Unchanged** | Unchanged |
| R15 | Stale documentation misleads operators | Medium | **Fixed** — overhaul on `docs/overhaul` | Docs are not deployed; the live product docs are the branch |

**New risks introduced by this execution:** none known. The
one design decision that adds risk if done wrong is the
duplicated `SUPPORTED_CURRENCY` constant (§8) — a future edit
to one copy and not the other would silently split the
currency policy. It is a merge-time cleanup item, not a live
risk today (both copies say "PKR").

**Risks this execution deliberately did not take:** no
production change of any kind; no retry loop added to posting
(§12); no multi-engine OCR fallback (the trigger fires on zero
cases); no SSR auth rewrite (§5); no coverage gate set (§14).

## 20. Cost and resource assessment

**Spend in this execution: $0.** No paid tier, no paid API, no
payment method added, no production publish. Every branch
commit that touched application code built a Netlify deploy
preview (the `[skip netlify]` marker does not suppress
previews); previews are **not published** and cost fractional
credits against the 223.6/300 balance — the balance was last
verified read-only 2026-11-18 12:38 PKT and has not been
re-read since (no publish happened in between, so no 15-credit
charge occurred). No real-time billing claim is made beyond
that.

**Resource use (local, measured):** full API suite ~7–10 min
per run on 1.5 shared CPUs; E2E ~27 min; OCR combined eval
294.5s / 1,277 MB (RapidOCR) and 158.9s / 686 MB (Tesseract);
web suite ~40–75s. GitHub Actions: November actual 705 min
used, $0 billed, 2,000-min allowance; the new CI jobs add an
estimated ~90–150 min/mo (smoke job) plus minutes for
pip-audit — inside the allowance (§15). Supabase Free: the org
holds 2 projects (CaseThread + pilot) against the 2-project
allowance — **no free slot exists** for a scratch restore
target (Phase 8 gap G-03). Render Free: 512 MB, which is why
hosted OCR is infeasible without a deployment decision.

**Future costs the founder must decide on (none approved):**
a Supabase Pro upgrade ($25/mo) would unblock the scratch
project and automatic backups; a Netlify production publish
costs a flat 15 credits each (rollback another 15); a paid OCR
API is not needed (local engines suffice); a JWT revocation
list and SSR auth work are engineering time, not money.

## 21. PR and commit inventory

All branches are pushed to `riphahsahiwal/payablefix`. None
is merged. PRs #3 and #4 stay open and separate, per the
founder's instruction. Draft PRs #5–#16 were created for the
new streams (each with the §19 body sections: Purpose /
Changes / Files / Tests / Results / Risks / Rollback /
Required approvals / Remaining limitations). The table below
is the inventory at 2026-11-19 ~01:3x PKT; the ledger holds
the per-phase detail.

| Branch | Head | Contents | CI | PR |
|---|---|---|---|---|
| `docs/project-assessment` | `1330f56` | Phase A assessment + E2E log | green (44247582824) | **#3 (draft, open)** |
| `security/f1-f3-fixes` | `76254bf` | F1 guards (20 tests) + F3 sign-out + flake fixes + release sequence | green (44356068923) | **#4 (draft, open)** — release ask must name `76254bf` |
| `security/f2-headers` | `ea0015b` | Security headers + Secure cookies + 8 tests | not run on a PR yet | **#5 (draft)** |
| `fix/matching-reliability` | `c96ffac` | 5 reliability fixes + 15 integration tests + 4 timeout unit tests + 11 ERP contract tests | green (44365168054); full suite 282 passed / 2 skipped; E2E 39/39 (superuser caveat, §14) | **#15 (draft)** — body still says E2E NOT RUN; needs updating |
| `ocr/eval-improvements` | `ef86cbf` | 3 OCR fixes + eval trio docs | not run on a PR yet | **#8 (draft)** |
| `docs/overhaul` | `c17cd02` | 13 rewritten docs + 4 ADRs | not run on a PR yet | **#6 (draft)** |
| `docs/commercial-readiness` | `8f24d02` | 12 commercial docs (2,090 lines) | not run on a PR yet | **#7 (draft)** |
| `docs/backup-readiness` | `7ca4e15` | Recovery spec + 20 checks + 16 gaps | not run on a PR yet | **#9 (draft)** |
| `docs/ops-review` | `ef5502e` | Monitoring review + 9 doc fixes | not run on a PR yet | **#10 (draft)** |
| `docs/erp-design` | `00320e3` | Integration design + contract test plan | not run on a PR yet | **#11 (draft)** |
| `fix/exception-total-flash` | `33cb7c6` | B1 fix + regression test | not run on a PR yet | **#12 (draft)** |
| `fix/ci-coverage` | `8b9af84` | Coverage baseline doc + pip-audit + E2E smoke jobs + coverage dep + login rate-limit split (run-3 fix) | **run 4 (44390399428) GREEN** — approve/reject 4/4, login 5/5; runs 1–3 failed on the smoke job, each on a distinct root cause, all fixed | **#13 (draft)** — body updated through run 4 |
| `fix/config-root-env-path` | `36dbe0d` | `_ROOT` fix + startup guard + role tests + readiness check + TEST_ENVIRONMENT.md | **CI run 44393218661 GREEN** (API 259/4, ruff clean, web + secret scan success); local suite **261 passed / 2 skipped / 0 failed** (394.39s); fail-closed demonstrated live; **app-role E2E 38/39 (15.5m) — the 1 failure is the known a11y:55 flake, fixed on PR #4** | **#16 (draft)** — body updated with the suite + CI + E2E results |
| `integration-candidate` (LOCAL ONLY, not pushed) | `77c2cd2` | PR #4 `76254bf` + PR #16 `36dbe0d` + reliability `c96ffac`; both merges clean, zero textual conflicts; `SUPPORTED_CURRENCY` unified (erp_posting imports it from services.exceptions) | ruff clean, mypy clean (42 files), import identity verified (`SUPPORTED_CURRENCY is S2`); **combined verification COMPLETE: API 311 passed / 2 skipped / 0 failed (671.11s); web 120/120 (50.2s); E2E 39 passed / 0 failed (10.0m)** | none — local candidate for combined verification only |
| `docs/master-completion-report` | `14f6de5` | This report + `EXECUTION_LEDGER.md` | green (44365247106, 44365280025) | **#14 (draft)** — body updated through the 2026-11-19 ~01:3x status note |
| `docs/validation-kit` | `2f87084` | Accepted validation kit (pre-existing) | n/a (docs) | none — stays unmerged |
| `docs/operations-plan` | `8d5b83d` | Operations plan (pre-existing) | n/a (docs) | none |
| `chore/session-expiry-test` | `7d046d2` | 5 session-expiry regression tests (pre-existing) | local only | none — merge into the next justified release, merge commit not squash |

**Expected merge conflicts (for the founder's awareness, not
yet encountered):** PR #4 and `fix/exception-total-flash`
both touch `apps/web/__tests__/exception-detail.test.tsx`
(PR #4 changed a `waitFor` timeout; B1 added a test) — a
small, mechanical conflict. PR #4 and
`fix/matching-reliability` both touch the currency/limit
policy area (`exceptions.py` vs `erp_posting.py` — different
files, but the duplicated `SUPPORTED_CURRENCY` must be unified
at merge time). No other overlaps: the docs branches touch
only docs, F2 touches web config + lib, ci-coverage touches
CI + E2E setup.

## 22. Deployment readiness

**Release candidate for the security patch:** PR #4 head
**`76254bf`** (CI green, run 44356068923). The release
sequence is `docs/security/release-sequence-2026-11-18.md` (on
the PR #4 branch). Preconditions: founder approval naming the
exact commit `76254bf`; CI green (met); Netlify balance
checked (223.6/300, verified 2026-11-18 12:38 PKT).
**Merge with a merge commit, not squash; the merge message
must NOT contain `[skip netlify]`.** Render manual redeploy
first (Auto-Deploy Off), verify the deploy commit + `/health`;
Netlify auto-publishes on merge — verify Published + Next.js
Runtime/functions. **Estimated Netlify credit impact: 15
credits for the production publish (223.6/300 → ~208.6); a
rollback publish costs another 15.** Rollback targets: Render
`dep-dbtscvh42hec73ascn9g` @ `5a32504`; Netlify
`6afc2e548dc8d7f505a6e0b1` @ `658e8b7`, via dashboard redeploy
per RELEASE_CHECKLIST §5/§8. Hosted smoke tests per
RELEASE_CHECKLIST §7 (all read-only + the approval-dialog
check closed without submitting; SoD check on E2E-1002; CORS
re-verified live).

**The one F1-specific live check — attempting an approval on
INV-2026-207's open exception expecting a 403 with no state
change — is a RECOMMENDATION requiring the founder's explicit
approval as part of the release, not yet approved.** The
read-only alternative (verify the exception stays open and
undecided, and verify the guard in a staging-equivalent local
run) is presented alongside it in the release sequence doc.
Standing rule: no real financial action is performed merely
to test a release.

**Release order after PR #4 (proposed, founder decides):**
1. PR #4 (`76254bf`) — the security patch; Render first, then
   Netlify; verify; lift the hosted hold only after the
   verification passes.
2. PR #16 (`36dbe0d`) — the `_ROOT` / database-role fix. It
   changes what the server connects as, so it belongs early:
   once merged, every later release's live checks run against
   the app role. Full local suite DONE (261/2/0) + CI GREEN
   (run 44393218661) + app-role E2E DONE (38/39, the 1 failure
   the known a11y:55 flake fixed on PR #4).
3. `fix/matching-reliability` (+ the ERP contract tests) —
   E2E done (39/39 on its own branch, superuser caveat — the
   app-role evidence now exists on PR #16's branch); merge
   after PR #4 so the `SUPPORTED_CURRENCY` unification
   happens on top of the merged guard code (already unified
   in the local integration candidate).
4. `security/f2-headers` + `fix/exception-total-flash` —
   independent web changes; can go with or after (3).
5. `fix/ci-coverage` — CI-only; merge whenever, but its smoke
   job should be green on its own PR first (run 4 GREEN, 44390399428).
6. Docs branches (`docs/overhaul`, `docs/backup-readiness`,
   `docs/ops-review`, `docs/erp-design`,
   `docs/commercial-readiness`, this report) — merge with
   `[skip netlify]` in their messages; they change no
   application code, but verify the marker's actual behavior
   first (it does not suppress previews for code changes, and
   these branches contain none).

**What is NOT ready:** hosted session-expiry verification
(local stub-mode tests only; the verification browser cannot
delete cookies); the monitoring scheduler's lateness — now a
confirmed pattern, not a one-off: the 06:17 UTC slot never
fired, the 12:17 UTC run landed 3h25m late and passed, and
the 18:17 UTC / 23:17 PKT slot on 2026-11-18 produced no run
22 minutes after its slot (checked 23:37 and 23:39 PKT via
the GitHub API; a late run could still appear, as the 12:17
precedent shows). The founder was told at 23:39 PKT; the
remedy is re-saving the workflow file via a PR (needs his
approval to merge) or toggling the workflow off/on in the
Actions tab (his step) — neither applied yet. GitHub Actions
schedules are best-effort, not guaranteed-time monitoring;
the `chore/session-expiry-test` merge (next justified
release); any real-data use (backup gate, §16).

## 23. Production and customer-readiness scorecard

**Methodology (reproducible):** 12 areas, each scored 0–100
from the evidence cited in this report — not from code size,
test counts alone, or optimism. Weights sum to 100. Overall =
weighted mean. Every score is for the **branch state** (code
that exists and passes tests); deployment is 0 for all new
work, and §22 covers that separately. A score is a judgment
anchored to named evidence; the basis column is the audit
trail.

| # | Area | Weight | Score | Basis |
|---|---|---|---|---|
| 1 | Financial security | 15 | 88 | F1 guards complete + 20 tests (§4); not deployed; hosted still pre-fix |
| 2 | Authentication & sessions | 10 | 72 | F3 fixed + F2 headers (§5); no HttpOnly/SSR, no JWT revocation, hosted session expiry unverified |
| 3 | Matching & exception workflows | 10 | 85 | Lifecycle fixes + 15 tests (§8, §10); E2E on the reliability branch 39/39 (superuser caveat, §14) |
| 4 | OCR & extraction | 8 | 82 | Recall 1.0 local (§11); hosted disabled; PO recall 0.5; PaddleOCR unmeasured |
| 5 | ERP & posting | 8 | 75 | Mock contract tested 11/11 (§12); no real provider, no retries/timeouts |
| 6 | Database, RLS & audit | 10 | 88* | FORCE RLS, chain + lock (§7, §13); bucket `public` unverified |
| 7 | Testing & verification | 10 | 80* | Coverage 89% / 80.7% (§14); smoke job green in CI (run 4); local smoke re-run owed; E2E gaps noted |
| 8 | CI & DevOps | 5 | 78 | pip-audit + smoke jobs (§15); smoke job green in CI (run 4); format drift unaddressed |
| 9 | Backup & recovery | 10 | 25 | Spec + checks + gaps written (§16); nothing implemented; RPO/RTO undecided |
| 10 | Operations & monitoring | 5 | 70 | Workflow live but scheduler late (§9/§22); Netlify/Render/Supabase alerting unconfirmed |
| 11 | Documentation & dev readiness | 4 | 85 | Overhaul done (§17); PRD/DESIGN/RULES/PROGRESS still stale |
| 12 | Customer validation & commercial | 5 | 30 | Kit complete (§18); zero interviews; no price; no pilot |

**Weighted overall: 73.06 → 73%.**
Arithmetic: (88×15 + 72×10 + 85×10 + 82×8 + 75×8 + 88×10 +
80×10 + 78×5 + 25×10 + 70×5 + 85×4 + 30×5) / 100 = 7,306 /
100 = 73.06.

**\* Caveat on areas 6 and 7 — LIFTED 2026-11-19 ~03:09 PKT:** the
`_ROOT` finding (§14) meant every local E2E pass ran with the
server connected as the superuser, so the live-server RLS
evidence those scores assumed did not exist yet. That evidence
now exists: the full E2E re-run under the app role on
`fix/config-root-env-path` @ `36dbe0d` finished **38 passed, 1
failed (15.5m)** — the single failure is `a11y.spec.ts:55`, the
known raw-click navigation race on the exceptions list, which
this branch does not contain the PR #4 retry fix for; it is a
UI flake, not a config or RLS failure, and every
approval/SoD/audit/tenant journey passed. The server's role was
verified three ways: the readiness check in globalSetup asserts
it, the settings probe shows the DSN user `ap_invoice_app`,
and `pg_stat_activity` during the run showed the server's pool
backends connected as `ap_invoice_app` (role flags
`rolsuper=f, rolbypassrls=f, rolcanlogin=t, rolcreatedb=f,
rolcreaterole=f`). The scores stand; the clean confirmation
has since landed — the integration candidate's E2E finished
**39 passed, 0 failed (10.0m)** on 2026-11-19, with the
a11y:55 flake passing under PR #4's retry fix.

**What 73% means and does not mean:** it is the state of the
software on branches, measured against the evidence above.
It is not a deployment score (that is 0 for the new work), not
a customer-readiness score (that is lower — §27), and not a
promise. The two lowest areas — backup (25) and commercial
validation (30) — are both gated on founder decisions, not on
engineering effort, which is why the overall cannot rise much
without them.

## 24. Remaining tasks backlog

**P0 — must happen before any real-data use:**

- **P0-1** Founder release decision on PR #4 naming the exact
  commit `76254bf`, then merge (merge commit, no `[skip
  netlify]`), Render redeploy, Netlify publish, hosted smoke
  tests, and verification. *Approval required: founder.
  Spending: 15 Netlify credits.*
- **P0-2** INV-2026-207 live guard probe (attempt an approval
  expecting 403, no state change) **or** the read-only
  alternative — founder chooses as part of the release.
  *Approval required: founder. Spending: $0.*
- **P0-3** First hosted backup + restore drill, with RPO/RTO
  targets set. *Approval required: founder (backup execution
  + RPO/RTO + scratch target — no free Supabase slot; may need
  Pro $25/mo). Spending: $0–25/mo, founder decides.*
- **P0-4** Hosted session-expiry verification before any
  real-data use (a real browser sign-out + expiry check).
  *Approval required: founder (needs his browser or a
  verified method). Spending: $0.*

**P1 — engineering reliability:**

- **P1-1** E2E run on `fix/matching-reliability` (39 tests)
  before its merge; web suite re-run on that branch.
  *Approval required: none (local). Spending: $0.*
- **P1-2** Merge `fix/matching-reliability` (+ contract
  tests) after P0-1; unify the duplicated
  `SUPPORTED_CURRENCY` constant at merge time. *Approval
  required: founder (merge). Spending: 15 Netlify credits if
  it triggers a production publish.*
- **P1-3** Merge `security/f2-headers` and
  `fix/exception-total-flash`; resolve the
  `exception-detail.test.tsx` merge conflict with PR #4.
  *Approval required: founder (merge). Spending: 15 credits
  per production publish.*
- **P1-4** Create the draft PR for `fix/ci-coverage` and let
  CI validate the E2E smoke job; fix it on the branch if it
  fails. *Approval required: none (draft PR). Spending: $0
  (previews are fractional).*
- **P1-5** E2E-level verification of the B1 flash fix.
  *Approval required: none (local). Spending: $0.*
- **P1-6** Decide on a coverage gate (and per-module floors
  for `exceptions.py`, `invoices.py`, `audit_log.py`,
  `integrations/erp.py`) using the §14 baseline. *Approval
  required: founder (policy). Spending: $0.*
- **P1-7** Narrow the web coverage `include` to
  app/lib/components so e2e helpers and configs stop diluting
  the total. *Approval required: none. Spending: $0.*

**P2 — product capability:**

- **P2-1** Formal currency policy (which currencies, who
  converts, at what rate, who approves) and a credit-note /
  adjustment workflow for zero/negative totals — both
  founder-specified, neither authorized yet. *Approval
  required: founder (policy + scope). Spending: $0.*
- **P2-2** Failed-post recording (`invoice_post_failed` audit
  event) and adapter timeout/retry design — the contract test
  plan's §3–§5 items that cannot be written against the
  current code. *Approval required: founder (design decision).
  Spending: $0.*
- **P2-3** Password-reset flow (the code has none despite the
  old architecture claim) and MFA verification. *Approval
  required: founder (scope). Spending: $0.*
- **P2-4** JWT revocation list or SSR HttpOnly cookies (the
  architectural auth fix). *Approval required: founder
  (architecture). Spending: $0.*
- **P2-5** Record the OCR engine in eval reports; score
  subtotal / currency / PO as fields; measure duplicate recall
  on RW; Tesseract PSM tuning. *Approval required: none
  (local). Spending: $0.*
- **P2-6** Fix the remaining stale docs (PRD, DESIGN, RULES,
  PROGRESS, PLAN.md "Next steps" item 1). *Approval required:
  none. Spending: $0.*

**P3 — commercial readiness:**

- **P3-1** Founder leads the first prospect conversations
  (10 + 5 discovery interviews per his earlier decision);
  record real findings in the validation scorecard.
  *Approval required: founder (he does the interviews).
  Spending: $0.*
- **P3-2** Set a price (pricing discovery framework is ready;
  no price exists). *Approval required: founder. Spending:
  $0.*
- **P3-3** DPA / privacy / retention / deletion terms for a
  paid pilot; pilot agreement terms. *Approval required:
  founder. Spending: $0 (until legal help is needed).*
- **P3-4** Confirm Netlify / Render / Supabase notification
  settings (only GitHub's are verified). *Approval required:
  founder (his accounts). Spending: $0.*
- **P3-5** Monitoring-schedule remedy if the 18:17 UTC slot
  also lands late or never fires (re-save the workflow file
  via PR, or toggle off/on). *Approval required: founder (PR
  route). Spending: $0.*
- **P3-6** GitHub 2FA before 2026-12-08. *Founder-side.
  Spending: $0.*
- **P3-7** Decide the fate of the old failed Render service
  `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`). *Approval
  required: founder. Spending: $0.*

## 25. What cannot be completed autonomously

- **Merges and deployments.** Every branch in §21 needs the
  founder's approval to merge, and every production deploy
  needs a separate approval. The agent cannot merge PR #4, the
  reliability branch, or any other branch on its own.
- **Hosted changes of any kind.** No production Supabase,
  Auth, RLS, env var, migration, or config change; no hosted
  backup, export, restore, or scratch project; no hosted
  financial decision or mock ERP posting.
- **Real-customer validation.** No interviews, no prospect
  contact, no outreach, no customer accounts, no real
  invoices, no willingness-to-pay claim. The founder leads
  prospect conversations personally.
- **Money and policy.** No price, no currency policy, no
  credit-note workflow, no DPA/SLA, no RPO/RTO targets, no
  paid tier or payment method. All are founder decisions.
- **Hosted verification that needs his hands or his accounts.**
  Hosted session expiry, the live guard probe on INV-2026-207,
  notification settings on Netlify/Render/Supabase, GitHub 2FA,
  and any sign-in the agent cannot do without him.
- **Secrets.** No credential rotation, no password handling,
  no production secret changes.

## 26. Recommended remaining execution roadmap

1. **Security-patched demo (next).** Founder approves PR #4
   naming `76254bf` → merge → Render redeploy → Netlify
   publish → hosted smoke tests → live guard probe (or
   read-only alternative) → lift the hosted hold. The demo is
   then safe for the two pilot users to use for real decisions
   on synthetic data.
2. **Reliable restricted pilot.** Merge the reliability branch
   (after its E2E run), the F2 headers, and the B1 fix; enable
   the CI smoke job; run the first hosted backup and restore
   drill with founder-set RPO/RTO. The pilot is then
   operationally sound, not just functionally complete.
3. **Customer-discovery validation.** The founder runs the
   discovery interviews; findings go into the scorecard; the
   price, the first target ERP, and the pilot scope are set
   from real evidence, not hypotheses.
4. **First qualified paid pilot.** One company, one approver,
   up to two clerks, four weeks, DPA and retention terms in
   place, backup/recovery verified before any real financial
   data lands.
5. **First real-data customer.** Real invoices, real ERP
   (the first provider chosen from the interviews), posting
   with the re-check live, monitoring and weekly operational
   reviews running.
6. **Repeatable SaaS operations.** Coverage gates, full E2E in
   CI if the budget allows, retry/timeout hardening, SSR auth,
   and the remaining P2/P3 backlog — in that order, each on its
   own approval.

## 27. Final verdict

**Is the demo safe for the existing two pilot users?**
Yes — **after** the PR #4 release is approved, deployed, and
verified. Today, on the live code, the F1 exposure on
INV-2026-207 is still open and the hosted hold must stay in
force. The software on the branch is safe; the software on
the server is not yet.

**Is it safe for real invoices?** **No.** Not until the
backup/restore gate is met (P0-3), hosted session expiry is
verified (P0-4), and the currency policy + credit-note
workflow exist (P2-1). Real financial data before those is a
founder decision the agent recommends against.

**Is the financial-action hold still required?** **Yes** —
until the PR #4 release is deployed and the hosted smoke
tests + guard probe pass. It lifts only when the founder
explicitly lifts it after successful verification.

**Can the founder begin customer discovery?** **Yes.** The
kit is ready (§18), the demo narrative is honest, and nothing
in discovery needs a code change. He leads the conversations
personally.

**What should be approved next?** In order: (1) the PR #4
release naming `76254bf`; (2) the INV-2026-207 live guard
probe or the read-only alternative; (3) the draft PRs for the
ten new branches so their CI runs; (4) the first hosted backup
+ RPO/RTO targets.

**Completion percentages (all derived from the §23 scorecard
arithmetic, shown so they can be checked):**

- **Core software complete: 81%.** Mean of scorecard areas
  1–8 (financial security 88, auth 72, matching 85, OCR 82,
  ERP 75, DB/RLS/audit 88, testing 80, CI 78) = 648 / 8 =
  81.0%. The core — upload, match, decide, post, audit — is
  implemented and tested on branches; what is missing is
  deployment and the auth gaps (password reset, JWT
  revocation). The reliability branch's E2E run (39/39) and
  the integration candidate's combined verification
  (API 311/2/0, web 120/120, E2E 39/39 as the app role) are
  now done — see `RELEASE_APPROVAL_PACKAGE.md`.
- **Full proposed product complete: 73%.** The weighted
  overall of all 12 areas (§23). The product as proposed
  includes backup/DR, real ERP, and commercial readiness —
  all of which score low because they are gated on founder
  decisions, not engineering.
- **Real-customer readiness: 62% (weighted mean of the
  gating areas — with a hard-gate caveat).** Areas 1, 2, 9,
  10, 12 weighted: (88×15 + 72×10 + 25×10 + 70×5 + 30×5) /
  45 = 2,790 / 45 = 62.0%. **The average hides a binary
  gate:** backup is NOT IMPLEMENTED, and until it is, real-
  customer readiness for real financial data is effectively
  0 regardless of the average. Read the 62% as "the
  surrounding controls are mostly in place" and the gate as
  "the one missing control blocks everything". **Readiness is
  not permission:** the 62% measures software completeness
  only. It grants no operational permission to handle real
  invoices — that needs the separate permission ladder in
  `COMPLETION_SCORECARD.md` ("Readiness is not permission")
  and `RELEASE_APPROVAL_PACKAGE.md`, none of whose rungs are
  met yet.
- **Path to first paying customer: 55%.** Mean of the full
  product (73), commercial readiness (30), and
  real-customer readiness (62) = 165 / 3 = 55.0%. The
  founder's own planning estimate is ~60% — the two figures
  are close, and the difference is the backup gate and the
  zero-interview commercial score. Neither figure is a
  promise; both say the same thing in different words: a
  little over half the path is done, and the remaining half is
  mostly founder decisions and real-world validation, not
  code.

**Final word.** This execution did what it was asked to do:
it fixed the safety holes in code, measured what had never
been measured, and wrote down — plainly, with evidence — what
is still missing and who has to decide it. At the time of
writing, nothing was merged, nothing was deployed, nothing
was charged, and nothing was claimed that the evidence does
not support.

**Update 2026-11-19 — the release happened.** The founder
approved the PR #4 security-only release naming `76254bf`,
and it was executed the same day: merged as `e79a952`
(parents `f2ced52` + `76254bf`); Render deploy
`dep-dbvgqaks728c73e54bb0` live, Netlify deploy `6aff0d15`
published; read-only smoke passed (approver login, limit
PKR 500,000.00, 24 invoices / 9 open exceptions,
INV-2026-207 still open/undecided, no financial action);
exactly 15 Netlify credits (208.3/300 remaining); $0 spent.
The hosted financial-action hold **stays in force** — the
demo is safer, not yet cleared for real invoices. Full
record: `RELEASE_APPROVAL_PACKAGE.md` §13 and
`EXECUTION_LEDGER.md`. The next release candidate
(PR #16 + reliability) was built and verified on `release/rc-2`
@ `cb32584` (API 311/2/0, web 120/120, E2E 39/39 as the app role,
lint/types/build/secret-scan clean; package
`RELEASE_APPROVAL_PACKAGE_RC2.md`), approved under Option 1
(post-merge CI), merged to main `ad3a7d0` with tree exactly equal to
rc-2 and post-merge CI green — **but the Render deploy FAILED**:
PR #16's `_ROOT` fix (`parents[4]`) crashes at import in the Docker
image layout (`/app/src/...`, `IndexError: 4`). Production is safe on
the previous deploy `e79a952`; a fix round plus a fresh release
approval are owed. Full record: `RELEASE_APPROVAL_PACKAGE_RC2.md`
§13 and `EXECUTION_LEDGER.md`.

**Update 2026-11-21 — the RC-2 Docker fix is verified and packaged.**
The founder authorized a fix round on 2026-11-20 14:07 PKT (no revert of
main, no merge or deploy until a separate approval). The `_ROOT` lookup
is now deterministic in both layouts (`_find_project_root()`: repo
marker, else the Docker app home `/app`), the fail-closed superuser
guard unchanged. Corrective PR #17, head `deadc91` (5 files, +260/−16),
draft, MERGEABLE/CLEAN. Full verification on that head: API 315 passed /
2 skipped / 0 failed; web 120/120; E2E 39/39 as `ap_invoice_app`; ruff
+ mypy (`src`) + ESLint + tsc + production build + secret scan clean;
the production Docker image built and started locally twice (import OK
with `_ROOT=/app`, fail-closed without `DATABASE_URL`, live `/health`
with db up, container role `('ap_invoice_app', False, False)`). GitHub
CI is green on the PR head: run 44813285399 (Secret scan, Web, API) and
run 44813285251 — the new mandatory `docker-smoke` gate, which builds
the real image, proves the fail-closed case, starts the container as
the restricted role, and checks `/health` and the role in CI. Three VM
replacements hit the round (binaries, buildah, and built images wiped);
each was recovered the same way and the evidence re-verified — recorded
as environmental instability, not application defects, per the
founder's ruling. Main is still `ad3a7d0`, production still runs
`e79a952`, Netlify publishing still locked (`6aff0d15` @ `e79a952`,
208.1/300 credits, $0). The Recovery Approval Package
(`RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md`) is ready for the founder's
review; the merge and deployment still need his separate approval.

**2026-11-21 — RC-2 RECOVERY RELEASED.** The founder approved the
controlled merge + backend-only deployment of PR #17 at 11:21 PKT and
it is now live. PR #17 (`deadc91`) merged as `804e36f` (tree identical
to the `deadc91` tree); post-merge CI green on both workflows (CI
44875341925, Docker smoke 44875341913); Render deploy
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f` live with a clean startup log and
`/health` ok; read-only smoke and SELECT-only DB checks confirm zero
state change (24 invoices, 15 exceptions / 9 open, 6 approvals, 2
memberships, 81 audit events; INV-2026-207 still open and undecided).
Production now runs `804e36f`. $0 spent; Netlify still locked on
`6aff0d15` @ `e79a952`, no publish. The financial-action hold remains
ACTIVE. Full outcome in `RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md`
§12; no further release is authorized without a separate approval.

**2026-11-21 — RC-3 PREPARATION COMPLETE, awaiting founder approval.** The
founder accepted the RC-2 recovery release and authorized RC-3 preparation
at 20:45 PKT. The candidate `release/rc-3` @ `90ea8ac` (tree `78316c03…`)
combines PR #5 (F2 security headers + Secure cookie flag), PR #12 (B1
exception total) and PR #13 (coverage baseline + pip-audit + E2E smoke CI)
onto production `804e36f`, with one merge conflict resolved in
`e2e/global.setup.ts` and three candidate-only fixes. Verification found
two genuine defects and fixed them on the candidate: the F2 CSP without
`'unsafe-eval'` broke `next dev` hydration (CI e2e-smoke failed, local E2E
6/39 — fixed with a development-only exception, production policy
unchanged), and the E2E login helper's rate-limit retry never fired on an
ambiguous `alert` locator (fixed; the retry is now proven to fire).
Verification: API 315/2/0, web 129/129, E2E effectively 39/39 (38/39 full
run + login 5/5 + retry-proof 5/5), lint/types/build/secret scan clean,
and CI green on the exact head `90ea8ac` (run 44930425865, all 5 jobs
including E2E smoke 9/9). This closes gate M-4 (B1 at E2E level).
`apps/api` is byte-identical to production, so no backend redeploy is
needed; a Netlify publish is required for the shipped web code (15 credits,
208/300 remaining, lock holds). The package
(`RELEASE_APPROVAL_PACKAGE_RC3.md`) waits on the founder's separate
merge/deployment approval naming `90ea8ac`. The financial-action hold
remains ACTIVE; INV-2026-207 stays open and undecided.

**2026-11-22 — RC-3 RELEASED.** The founder conditionally approved RC-3 at
`90ea8ac` (00:09 PKT), choosing to merge the combined PR #18 once rather
than the three constituent PRs plus cherry-picks. PR #18 merged as
`23d622d` (tree identical to the candidate tree `78316c03…`); post-merge
CI green on the exact head (run 44939877740, all 5 jobs; docker-smoke
did not run by trigger design — a web-only merge, image unchanged).
Netlify deploy `6b01eda00da4112d6b93b5c8` (main @ `23d622d`) published
~00:19 PKT; the 15-credit deduction had not yet posted at 00:27 PKT
(expected 192.9/300 once it does). Read-only smoke and SELECT-only DB
checks confirm zero state change (24 invoices, 15 exceptions / 9 open,
6 approvals, 2 memberships, 81 audit events; INV-2026-207 still open
and undecided); the live CSP carries no `unsafe-eval`, the B1 total
renders on the exception detail, and sign-out plus protected redirects
work. $0 spent. The financial-action hold remains ACTIVE. Full outcome
in `RELEASE_APPROVAL_PACKAGE_RC3.md` §10. PRs #5, #12 and #13 show as MERGED in GitHub — their commits reached
main through #18, not by separate merges. No further release is authorized without
a separate approval.
