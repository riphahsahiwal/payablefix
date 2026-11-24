# P0 Security Audit — PayableFix "Final 27%" Program

- **Workstream:** P0-SECURITY · **Branch:** `work/27pct-p0-security`
- **Base:** `origin/main` @ `23d622d` (RC-3, released 2026-11-22)
- **Date:** 2026-11-22 · **Auditor:** workstream agent P0-SECURITY
- **Scope:** directive §6 (a)–(e): decision guards, adversarial
  privilege-escalation / state-transition tests, auth/session audit,
  RC-3 cookie/CSP verification gap, multi-tenancy proofs.
- **Method:** full data-flow trace before flagging (per
  `security-review` skill); every defect below has a failing test
  written first (TDD red) and a minimal fix. HIGH-confidence findings
  only. Test evidence:
  `apps/api/tests/integration/test_p0_adversarial.py` (22 tests),
  `apps/web/e2e/security-headers.spec.ts` (5 tests),
  `apps/web/__tests__/security-headers.test.tsx` (+2 tests).

## Summary

- **Findings:** 4 (2 High, 2 Medium) — all fixed on this branch with
  red-green proof (D-1/D-2/D-3 by the implementation pass, D-4 found
  and fixed in the verification pass — see below).
- **Known accepted risks:** 2 (not fixed here; founder-gated
  follow-ups, see §5).
- **Observations:** 3 (not vulnerabilities; recorded for follow-up).
- **Risk level after fixes:** Low for the audited surfaces.
- **No high-confidence vulnerabilities remain open** in the audited
  code on this branch. Verified: full API suite 336 passed / 3
  skipped / 0 failed, vitest 131/131, E2E security-headers 5/5 +
  login 5/5 (see `docs/project/27PCT_P0_LOG.md` for exact counts
  and log paths).

## Findings

### [D-1] Rejected invoice resurrected to `approved` by a later approval (High)

- **Location:** `apps/api/src/ap_invoice/services/exceptions.py`
  (`decide_exception`, invoice-status flip block)
- **Confidence:** High — reproduced by test, proven by code trace.
- **Issue:** Rejecting any exception flips the invoice to `rejected`
  immediately, but the remaining open exceptions stay decidable.
  Approving the last open exception then flips the invoice to
  `approved` (`open_count == 0` → `approved`), silently overriding
  a human's refusal. The rejected invoice becomes payable/postable
  again with no new approval of the rejected item and no marker
  that a refusal was overridden.
- **Impact:** A single approver can undo another approver's
  rejection. The invoice can then be posted to ERP (see D-2).
- **Evidence:** `test_p0_adversarial.py::
  test_reject_then_approve_second_exception_keeps_invoice_rejected`
  — reject exc 1 → invoice `rejected`; approve exc 2 as admin →
  200; invoice status becomes `approved` on the `23d622d` baseline
  (RED), stays `rejected` after the fix (GREEN).
- **Fix (this branch):** the approve path flips the invoice to
  `approved` only when no exception on it is `rejected` and the
  invoice is not `posted`. The approval decision itself is still
  recorded (audit-complete); only the invoice-level outcome is
  held at `rejected`. No new policy invented: "rejecting any
  exception flips it to rejected" was already the stated rule;
  this makes the refusal stick.
- **Alternative considered (founder decision FD-P0-1):** 409 on any
  decision for a terminal invoice's open exceptions. Stricter, but
  strands those exceptions open in the queue forever.

### [D-2] Posting re-verification trusted status + latest approval only (High)

- **Location:** `apps/api/src/ap_invoice/services/erp_posting.py`
  (`_verify_approval_still_valid`)
- **Confidence:** High — reproduced by test with a directly
  constructed inconsistent state.
- **Issue:** The posting check verified the latest `approve` row,
  the decider's current membership/limit, and the current
  total/currency — but never asked whether any exception on the
  invoice had been rejected. An invoice in the inconsistent state
  (`approved` + one rejected exception — reachable via D-1, or via
  any future path that writes the status) posted successfully.
- **Impact:** A financially refused invoice could be posted to ERP
  as a draft.
- **Evidence:** `test_p0_adversarial.py::
  test_posting_refused_when_any_exception_rejected` — direct-SQL
  state (`approved` invoice, one `approved` + one `rejected`
  exception, both approval rows present) → POST returns 200 with a
  draft on baseline (RED), 403 `EXCEPTION_REJECTED` with no
  `erp_postings` row and no `invoice_posted` audit event after the
  fix (GREEN).
- **Fix (this branch):** `_verify_approval_still_valid` refuses
  (403, `EXCEPTION_REJECTED`) when any exception on the invoice is
  `rejected`. Defense in depth for D-1: the two checks are
  independent, so either one alone blocks the payment path.

### [D-3] Stub JWT decode accepted tokens with no `exp` claim (Medium)

- **Location:** `apps/api/src/ap_invoice/auth.py` (`decode_token`,
  stub branch)
- **Confidence:** High — PyJWT accepts exp-less tokens unless
  `require` is set; reproduced by test.
- **Issue:** `jwt.decode(...)` was called without
  `options={"require": ["exp", "sub"]}`. A token minted without an
  `exp` claim verified successfully and never expired. (Exploiting
  it still needs the signing secret — the dev secret is public
  knowledge, but stub mode is dev/test only and hosted runs are
  forced to Supabase Auth — so the practical severity is Medium,
  not High.)
- **Evidence:** `test_p0_adversarial.py::
  test_token_without_expiry_is_rejected` — hand-built token with
  `sub`/`email`/`iat` but no `exp`, signed with the real secret →
  200 on `/auth/me` on baseline (RED), 401 after the fix (GREEN).
- **Fix (this branch):** stub decode now requires `exp` and `sub`,
  matching the Supabase path (which already requires
  `exp`/`sub`/`aud`/`iss`). `create_token` always sets both, and
  no existing test mints exp-less stub tokens (verified by grep).

### [D-4] Correcting an approved invoice 500s on a foreign-key violation (High)

- **Location:** `apps/api/src/ap_invoice/services/repo.py`
  (`delete_open_exceptions_and_matches`), reached from
  `services/invoices.py::patch_invoice_fields` (and `rematch_invoice`).
- **Confidence:** High — reproduced by test in the verification
  pass; not found in the implementation pass because the
  correction test itself was written against the intended
  behaviour and failed for this reason.
- **Issue:** the helper deleted ALL `match_results` for the
  invoice while decided exceptions — kept as history by design —
  still reference them via `exceptions.match_result_id`. Approved
  invoices are correctable by design (only `posted`/`rejected`
  are terminal), so every correction of an approved invoice, and
  of any invoice with a decided exception, failed with
  `ForeignKeyViolation: exceptions_match_result_id_fkey` (HTTP
  500). A clerk could not correct a figure on an approved
  invoice at all.
- **Impact:** availability/integrity of the correction flow, not
  a privilege escalation — but a 500 on a routine clerk action
  that the audit had claimed worked ("correction of an approved
  invoice drops it back to `exception`") while it in fact never
  could.
- **Evidence:** `test_p0_adversarial.py::
  test_correcting_approved_invoice_clears_approved_status_and_blocks_posting`
  — PATCH fields on an approved invoice → 500 on the pre-fix
  tree, 200 + status `exception` + posting 409 after the fix.
- **Fix (verification pass):** the `match_results` DELETE now
  keeps rows still referenced by a remaining exception
  (`NOT EXISTS` on `exceptions.match_result_id`). Decided
  exceptions keep their match cover; unreferenced results are
  still removed before the re-match.

## Verified sound (no finding — checked, not assumed)

- **F1 decision guards** (`services/exceptions.py`): NULL/zero/
  negative/NaN totals, NULL/NaN/negative/zero limits, non-PKR and
  NULL currency (incl. admin), over-limit, exact-limit boundary —
  all fail closed for APPROVE for every role; REJECT stays usable.
  Covered by `test_decision_guards.py` (21 tests) + new §3 tests.
- **Segregation of duties:** uploader and last-field-editor bars
  apply to every role incl. admin, at decision time (from the audit
  trail) and at posting time; new tests prove the uploader-approver
  and last-field-editor-approver cases.
- **Concurrency:** `SELECT … FOR UPDATE` serializes decisions;
  new test races approve-vs-reject → exactly one 200, one 409, one
  approvals row, one audit event. Replay returns the stored
  approval with no second row/event. ERP posting is idempotent per
  key with per-tenant scoping (existing tests).
- **Terminal states:** rematch refuses approved/rejected/posted
  invoices (409); correction refuses posted/rejected (409) but
  re-opens an approved invoice — it drops back to `exception`
  and blocks posting until re-approved (new test; this path
  500s before the D-4 fix). `delete_open_exceptions_and_matches`
  keeps decided exceptions as history.
- **Audit trail:** every decision/posting/correction writes its
  audit row in the same transaction; per-tenant advisory lock
  serializes chain appends; DELETE on `audit_events` is not
  granted to the app role (pre-covered), and an UPDATE through
  the app role touches 0 rows — there is no UPDATE policy on
  `audit_events` under FORCE RLS, with the
  `audit_events_no_update` trigger as backstop (CORRECTED in
  verification: UPDATE *is* granted by `db-create-app-role.sql`,
  so the block is RLS, not the grant — the test now asserts
  `rowcount == 0` + payloads unchanged) — and the chain still
  verifies afterwards.
- **Auth:** role comes from the memberships table, never from token
  claims (new test forges a `role: admin` claim — still 403);
  forged/wrong-secret/expired tokens 401; revoked membership
  revokes decision power immediately (re-read per request);
  cross-tenant decision/detail are 404 (no existence leak);
  `X-Tenant-ID` cannot escalate into an unmembered tenant;
  login failures are indistinguishable for unknown email vs wrong
  password (same 401 envelope); login rate limit is 5/60 s per IP
  AND per email (IP rotation does not bypass the per-account
  limit); `client_ip` trusts `X-Forwarded-For` only for the IP
  bucket, which the per-email bucket backstops.
- **Config fail-closeds:** no silent superuser default (validator
  + `_find_project_root` test); stub provider refused outside dev
  unless a ≥32-byte secret is set, and then only with
  `AUTH_PROVIDER=supabase` enforced for hosted envs;
  `render.yaml` sets `APP_ENV=pilot` + `AUTH_PROVIDER=supabase`.
- **CORS:** origins from `CORS_ORIGINS` (default localhost:3000
  only), no `allow_credentials` (Bearer auth, no cookie auth to
  the API); allowed headers are exactly `Authorization`,
  `Content-Type`, `Idempotency-Key`, `X-Request-ID`.
- **Storage:** object keys are tenant-scoped
  (`{tenant_id}/{invoice_id}/{sha}{ext}`); every access goes
  through the API download endpoint with tenant checks
  (cross-tenant download is 404, pre-covered).
- **No dangerous sinks found:** no `eval`/`exec`/shell calls on
  user input, no `dangerouslySetInnerHTML`, no inline `<script>`
  in app code, all SQL parameterised, money is `Decimal`/`numeric`
  only, the LLM has no write tools and never decides approval.

## Known accepted risks (not fixed here — founder-gated follow-ups)

### [K-1] Auth tokens are JS-readable cookies (XSS can steal a live session)

- **Location:** `apps/web/lib/api.ts` (`ap_token`, `SameSite=Lax`,
  session, not HttpOnly) and `apps/web/lib/supabase.ts`
  (`sb-ap-invoice-auth-token`, same exposure class, holds the
  Supabase refresh token).
- **Status:** Known, documented in code (`lib/api.ts` header,
  `lib/supabase.ts` header) and in `docs/implementation-contract.md
  §6` as a deliberate demo trade-off; the planned hardening is
  Supabase SSR (HttpOnly) cookies, a separate architecture change.
- **Verification (this workstream):** the live browser spec asserts
  the actual attributes (`SameSite=Lax`, `Path=/`, session-lived,
  `Secure` false on HTTP, `httpOnly` false) and that no Supabase
  session cookie exists in stub mode — so the risk is pinned as
  the known state, not assumed away. No localStorage is used for
  tokens anywhere (grep-verified).
- **Founder decision FD-P0-2:** approve the HttpOnly SSR migration
  as its own scoped change.

### [K-2] No token revocation — a logged-out token stays valid until expiry

- **Location:** `apps/web/lib/auth.tsx` (F3 note), `api/auth.py`.
- **Status:** Known, documented. Logout revokes the Supabase
  refresh token server-side (global scope, with local-scope
  fallback) and clears local state, but an already-issued access
  JWT (8 h stub / 1 h Supabase) still verifies until it expires;
  the API keeps no revocation list. Standard stateless-JWT
  behaviour. Mitigated by short Supabase expiry (1 h) in hosted
  mode; the stub's 8 h window is dev-only. A revocation list /
  shorter stub expiry is a design decision, not taken here.

## Observations (not vulnerabilities)

- **O-1 — `Idempotency-Key` value is never stored.** The decision
  endpoint requires the header but idempotency is enforced by the
  (decider, decision, reason) replay rule, not by the key. Same-key
  different-body requests are treated as independent decisions
  (except via the replay/409 rules). No security impact found;
  the key is effectively advisory. If strict key semantics are
  wanted, that is a product change (persist keys).
- **O-2 — Login timing oracle.** For an unknown email the endpoint
  skips the PBKDF2 verify, so the response is measurably faster
  than for a known email with a wrong password. The response body
  does not leak (identical 401 envelope, new test). Fix is a
  dummy-hash verify on the unknown-user path; not implemented
  because no reliable automated test exists for a timing property
  (TDD rule). One-line follow-up.
- **O-3 — Production `connect-src` still lists `http://localhost:8000`.**
  Seen in the live Netlify CSP. Harmless in practice (a user's
  browser reaching their own localhost:8000), but it is a dev
  origin in a production policy and should be dropped in a
  production-only CSP pass.

## §4 — CSP / cookies: RC-3 verification gap closed

- **Live production CSP (curl, 2026-11-22, Netlify deploy
  `6b01eda00da4112d6b93b5c8` @ `23d622d`):**
  `Content-Security-Policy: default-src 'self'; script-src 'self'
  'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src
  'self' data:; font-src 'self'; connect-src 'self'
  https://payablefix.onrender.com http://localhost:8000
  https://*.supabase.co; object-src 'none'; base-uri 'self';
  frame-ancestors 'none'; form-action 'self'` — **no
  `unsafe-eval`**. Also present live: `X-Content-Type-Options:
  nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy:
  strict-origin-when-cross-origin`, `Permissions-Policy:
  camera=(), microphone=(), geolocation=()`, HSTS (Netlify).
- **Test-environment automation (no DevTools):**
  - `apps/web/e2e/security-headers.spec.ts` (Playwright, 5 tests):
    live hardening headers on document responses; live `ap_token`
    attributes; logout deletes the cookie and protected routes
    stay locked; garbage token → `/login` + token cleared;
    unauthenticated/garbage-Bearer API calls → 401. The dev-server
    CSP is pinned as containing `unsafe-eval` (the deliberate
    `next dev` exception) so a change to it fails loudly.
  - `apps/web/__tests__/security-headers.test.tsx` (+2 tests):
    production branch of `next.config.ts` contains no
    `unsafe-eval` and pins the residual `script-src 'self'
    'unsafe-inline'`; dev branch keeps the `unsafe-eval`
    exception. (Vitest runs with `NODE_ENV=test`, so the static
    import exercises the production branch.)
  - Pre-existing jsdom cookie tests (`cookies-secure` /
    `cookies-http`) still pass and cover the `Secure`-on-HTTPS
    behaviour the Playwright HTTP run cannot.
- **Residual `unsafe-inline`:** Next.js needs it for its own
  inline scripts/styles without a nonce setup. The policy pins
  `object-src`, `base-uri`, `frame-ancestors` and the exact
  `connect-src` origins, but does not stop XSS by itself. This is
  stated in `next.config.ts`, not hidden.
- **Nonce-based CSP — feasibility assessment (NOT implemented):**
  the documented Next.js 15 path is real and applicable: generate
  a per-request nonce in `middleware.ts`, forward it via the
  `x-nonce` request header (Next.js applies it to its own scripts)
  plus the `Content-Security-Policy` response header, use
  `script-src 'nonce-…' 'strict-dynamic'`, keep `style-src
  'unsafe-inline'` (inline style attributes cannot take a nonce),
  ship `Content-Security-Policy-Report-Only` first. Costs that
  block doing it inside this workstream: (1) reading the nonce
  with `headers()` opts every matched route out of static
  rendering (all pages dynamic); (2) a new `middleware.ts` +
  root-layout change, outside this stream's file ownership;
  (3) it needs a production-build verification pass
  (`next build` + `next start` + full E2E) that cannot run
  against the shared E2E ports in this slot. Verdict: feasible
  as a scoped follow-up with a Report-Only rollout — founder
  decision FD-P0-3, with the spike steps recorded here.
  **Production security was NOT weakened to get E2E passing:**
  the dev-only `unsafe-eval` exception predates this workstream
  (RC-3) and the production policy is unchanged.

## §5 — Auth / session audit (detail)

- Login: stub only; refused with 403 when `AUTH_PROVIDER=
  supabase`. Rate-limited before authentication (failed attempts
  count). No session is created server-side; the JWT is the
  session. `GET /auth/me` re-validates the token + memberships.
- Logout: clears `ap_token` + UI state synchronously, then
  Supabase `signOut()` (global scope) with local-scope fallback
  and direct cookie removal on failure (unit-tested, incl. both
  scopes failing). E2E proves the cookie is gone and routes stay
  locked. Remote sign-out failure cannot leave a usable local
  session: the token cookie is cleared first and independently.
- Token refresh: Supabase mode auto-refreshes via supabase-js and
  mirrors the fresh access token into `ap_token`
  (`onAuthStateChange` `TOKEN_REFRESHED`); stub mode has no
  refresh — the 8 h token simply expires and the client redirects
  to `/login` (proven by the garbage-token E2E test, which
  exercises the same `getMe`-failure path). Expired sessions are
  401s at the API (new unit-level test on crafted tokens).
- Unauthorized route access: no Next.js middleware exists; route
  protection is client-side (`AuthProvider` + per-page redirect)
  backed by API 401s. A direct navigation without a valid token
  redirects to `/login` (E2E-proven). Deep-linking a protected
  URL with a forged token is stopped by the API, not the router —
  acceptable because no protected data is rendered without an API
  call, but it means the login redirect is UX, not a security
  boundary. Noted, not changed.
- Cookie attributes: see §4. `Secure` is set exactly when the page
  is served over HTTPS (`cookieSecureSuffix`); the deletion
  carries the same attributes, including `Secure` on HTTPS, or
  the browser would keep the cookie (pre-existing jsdom tests).
- Supabase Auth verification: ES256/RS256 via JWKS (cached 1 h,
  stale-on-failure, one refetch on unknown `kid`), legacy HS256
  only when `SUPABASE_JWT_SECRET` is set (else fail closed);
  checks signature, `exp`, `aud == "authenticated"`,
  `iss == {SUPABASE_URL}/auth/v1`; unsupported `alg` (incl.
  `none`) rejected. Covered by existing
  `test_supabase_auth.py` / `test_auth_supabase.py`, unchanged.

## §6 — Multi-tenancy proofs (detail)

- App role: not superuser, no `BYPASSRLS`, can log in
  (pre-covered); `FORCE ROW LEVEL SECURITY` on every RLS-enabled
  tenant table (migration `20261115130000`).
- New proofs this workstream: cross-tenant approvals + audit
  events are invisible through the app role with another tenant's
  context (0 rows); cross-tenant exception detail/decision are
  404 at the API; an app-role UPDATE of `audit_events` touches
  0 rows (no UPDATE policy under FORCE RLS; DELETE not granted)
  with the chain still verifying.
- Pre-covered, re-verified by reading: no-context sees zero rows;
  no-context INSERT fails closed; cross-tenant UPDATE affects 0
  rows; file download cross-tenant is 404; ERP idempotency keys
  are per-tenant; MCP service user cannot log in and resolves
  tenants by membership only.
- Tenant isolation depends on `set_rls_context` (`SET LOCAL`) on
  every request; pooled connections cannot leak identity because
  the setting is transaction-scoped and `auth.uid()` treats the
  post-commit empty string as NULL (migration `20261115130001`).

## Founder decisions needed

- **FD-P0-1:** "Rejection is final" (Fix D-1/D-2) vs the stricter
  409-on-terminal-invoice-decisions alternative.
- **FD-P0-2:** HttpOnly SSR cookie hardening (K-1) as a scoped
  follow-up.
- **FD-P0-3:** Nonce-based CSP spike (middleware + Report-Only
  rollout + production-build E2E).
- **FD-P0-4:** Zero/negative totals (credit notes, adjustments)
  still have no approved workflow — unchanged; needs a separately
  specified workflow before any such invoice can be approved or
  posted.
