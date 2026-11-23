# Phase 6 security — authentication residuals (Final 21% program)

Branch `work/21pct-p6-security` (from Candidate A `d17a9c7`). Author: Phase 6
worker, 2026-11-23. Every residual below was verified from the code on this
branch — the 24% program's list was NOT trusted blindly, and two of its items
turned out to be already fixed (O-2, O-3). No authentication rewrite was
performed: moving to HttpOnly server-side sessions is an architectural
migration, documented in §2, not implemented here.

Threat-model key: the pilot has exactly 2 users, synthetic data only, mock
ERP, no real customer data. The realistic attacker is (a) a network
eavesdropper / operator of a malicious site the user visits, or (b) a
signed-in low-privilege user (viewer/clerk) probing for escalation. There is
no anonymous internet attacker who can reach the API without a token: every
route except `POST /auth/login` and `GET /health` requires a verified Bearer
token (`apps/api/src/ap_invoice/api/deps.py:get_current_user`), and
authorization is re-read from `memberships` on every request.

## §1 — Per-issue table

| # | Issue | Threat model | Server-side mitigation already in place | Reproduced? | Fixed in Phase 6? | Tests |
|---|---|---|---|---|---|---|
| 1 | `ap_token` is JavaScript-readable (not HttpOnly) — `apps/web/lib/api.ts:setToken` (`document.cookie`, no `HttpOnly`); Supabase session JSON also JS-readable in `sb-ap-invoice-auth-token` (`apps/web/lib/supabase.ts:cookieStorage`) | XSS in the app origin (or a malicious browser extension) reads a live access token and calls the API as the victim until expiry | API re-checks memberships per request (`deps._load_user`); token carries no role claim (`test_p0_adversarial.py:test_role_claim_in_token_is_ignored`); membership removal 403s a live token immediately (`test_session_security.py:test_membership_removal_blocks_existing_token`); CSP pins `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'` and (production) no `unsafe-eval` (`apps/web/next.config.ts`); React auto-escapes output. None of this stops a token read *after* XSS executes — it bounds the blast radius and the window | Yes — verified in code + E2E: `apps/web/e2e/security-headers.spec.ts` asserts the cookie is "not HttpOnly" | **No — architectural migration, see §2.** Deliberately not implemented: it changes the auth flow for every page (SSR cookie handling, middleware refresh, token sync) and cannot be done safely as a side change | Existing E2E pin (`security-headers.spec.ts:78`) + unit pins (`__tests__/cookies-secure.test.tsx`, `cookies-http.test.tsx`) kept green |
| 2 | JWT expiry + refresh behaviour | Stolen token usable until expiry; stub had no refresh at all | Stub tokens: `exp` required (`auth.py:decode_token`, `options={"require": ["exp", "sub"]}`); exp-less tokens rejected (`test_p0_adversarial.py:test_token_without_expiry_is_rejected`); expired tokens 401 (`test_session_security.py:test_expired_stub_token_is_rejected`). Supabase mode: GoTrue 1 h access tokens + rotating refresh tokens, `autoRefreshToken: true` (`lib/supabase.ts`) | Yes — stub lifetime was 8 h (`config.py:jwt_expiry_hours = 8`) vs Supabase 1 h | **Yes — stub lifetime 8 h → 1 h** (`config.py:jwt_expiry_hours = 1`; docstrings in `auth.py`, `api/auth.py`, `lib/auth.tsx` updated). Safe: stub is dev/E2E only, hosted runs are Supabase mode and unaffected; integration `tokens` fixture logs in fresh per test, so no suite test can outlive the token; E2E logs in once per run via `auth.setup.ts` (suite runs well under 1 h) | New `tests/unit/test_p6_security.py::test_stub_token_lifetime_is_one_hour` — RED (28800 s) before, GREEN (3600 s) after |
| 3 | No explicit JWT revocation (no server-side revocation list) | A copied access token stays usable after sign-out / password change until expiry | Refresh-token revocation on sign-out: `sb.auth.signOut()` global scope revokes the refresh token server-side (`lib/auth.tsx:logout`); a revoked/removed membership 403s a live token immediately because authorization is re-read per request (`test_session_security.py:test_membership_removal_blocks_existing_token`); role changes take effect on the next request with the same token (`test_role_promotion_takes_effect_without_relogin`). What remains is the access-token window itself: 1 h in both providers after the Phase 6 change. A revocation list would require server-side session state on every request — an architectural change, not a patch | Yes — documented in code (`lib/auth.tsx` NOTE F3) and verified: no revocation store exists anywhere in `apps/api/src` | **No — accepted residual, window now 1 h.** Building a revocation list (DB table + per-request check + cleanup) is out of scope for this workstream and would add a DB read to the hot auth path; the 1 h bound + membership re-check is the mitigation | Existing `test_session_security.py` (3 tests) re-run green in the full suite |
| 4 | Client-side-only route protection (no Next.js middleware; `Shell` redirects when `user === undefined`) | Unauthenticated visitor opens a protected URL and sees data | No data is ever served client-side: every page loads through `apiFetch` with the Bearer token, and the API 401s without a valid token on every data route (all routers use `Depends(get_context)` / `require_roles` — verified by grep over `apps/api/src/ap_invoice/api/*.py`; `GET /health` is the only public data-less endpoint). The client redirect is UX, not the security boundary; a garbage `ap_token` is treated as unauthenticated and cleared (E2E `security-headers.spec.ts:122`) | Yes — verified: no `middleware.ts` exists; all API routes carry auth deps | **No fix needed — the premise is wrong.** The protection is server-side; the client redirect is cosmetic. Documented here so the finding is closed on evidence, not on assertion | Existing E2E `security-headers.spec.ts` (garbage token, sign-out lockout) + API `test_security.py` unauthenticated checks |
| 5 | Failed sign-out behaviour | Sign-out fails (network error / storage failure) and the session survives in the browser | `logout()` clears `ap_token` + UI state synchronously *before* the network call, then retries `signOut({scope: "local"})` and finally removes the session cookie directly (`lib/auth.tsx:104-147`). A failed server sign-out cannot leave the browser signed in; worst case the refresh token is not revoked server-side, bounded by the 1 h access-token window + membership re-check | Verified in code; E2E `security-headers.spec.ts:105` covers the happy path | **No code change** — the fallback chain already covers the failure modes. No testable failure was found | E2E sign-out test re-run (see §4) |
| 6 | Timing oracle (O-2) | Login timing reveals whether an email exists | **Already fixed in the 24% program:** `verify_password` uses `hmac.compare_digest` (`auth.py:66`); unknown emails pay the same PBKDF2 work via a dummy hash computed once at import (`api/auth.py:_DUMMY_PASSWORD_HASH`, `login()`); the dummy preimage can never authenticate (`test_login_timing_n06.py`) | Re-verified in code + tests; NOT reproduced as a live timing difference (no reliable automated timing test exists — see that file's header; the manual median-comparison procedure is documented there) | **No change** — already fixed. Closed on re-verification, not on trust | `test_login_timing_n06.py` (2 tests) re-run green in the full suite |
| 7 | Token handling in browser memory/storage | Token exfiltrated from storage by XSS or another origin | Tokens are never in `localStorage` (explicitly forbidden, `api.ts` header; `supabase.ts` uses a cookie-backed adapter instead). The remaining exposure is the JS-readable cookies (issue #1) — same precondition (XSS in origin), same mitigation. `getToken()` reads the cookie per request; no token is kept in a module-level variable or logged (login logs user id only, `api/auth.py`) | Yes — grep confirms no `localStorage` token use in `apps/web/lib` or `apps/web/app` | **No separate fix** — subsumed by issue #1's migration | `__tests__/supabase.test.tsx` (session cookie behaviour) green |
| 8 | Secure + SameSite cookie attributes | Token sent over plain HTTP (network sniffing) or attached to a cross-site request (CSRF) | `Secure` is set on HTTPS (`api.ts:cookieSecureSuffix`, `supabase.ts:cookieStorage`) and the deletion carries the same attributes or the browser keeps the cookie; `SameSite=Lax` on both cookies; API uses Bearer auth, not cookie auth, so there is no cookie-based CSRF surface at all (`main.py` comment). Verified by automated browser instrumentation in the 24% program (AUTH worker) and pinned by `__tests__/cookies-secure.test.tsx` / `cookies-http.test.tsx` | Verified in code + unit tests | **No change** — attributes are correct for both HTTP (dev) and HTTPS (hosted) | `cookies-secure` (4) + `cookies-http` tests green |
| 9 | Supabase Auth constraints (JWKS, algorithms, issuer) | Forged / cross-project / algorithm-confusion token accepted | `verify_supabase_token` (`supabase_auth.py`): `alg` allow-listed (HS256 with project secret, ES/RS via JWKS — never a JWKS key as an HMAC secret, so no confusion); `aud == "authenticated"`, `iss == {SUPABASE_URL}/auth/v1`, `exp`/`sub`/`aud`/`iss` required; unknown `kid` forces one JWKS refetch (rotation); JWKS cached 1 h, stale copy reused only on fetch failure — bounded risk because tokens expire in 1 h anyway; stub and Supabase tokens can never verify under each other's verifier | Verified by reading `supabase_auth.py` + `tests/unit/test_supabase_auth.py` (incl. tampered-token rejection) | **No change** — no gap found. Stale-JWKS reuse is accepted (documented here) because its worst case is a ≤1 h acceptance of a token signed with a just-rotated-out key | `tests/unit/test_supabase_auth.py` green |
| 10 | Production CSP | `localhost:8000` in production `connect-src` lets a malicious site call a developer's localhost API with credentials (O-3) | **Already fixed:** `apps/web/next.config.ts` gates `http://localhost:8000` (and `unsafe-eval`) behind `NODE_ENV === "development"`; production `connect-src` is `'self' https://payablefix.onrender.com https://*.supabase.co` | Re-verified in code; production-branch test exists | **No change** — already fixed. Closed on re-verification | `__tests__/security-headers.test.tsx:48` ("production connect-src has no localhost:8000 (O-3)") green; dev-branch test (keeps localhost for `next dev` + E2E) green |
| 11 | Unauthorized API access (general) | Unauthenticated / wrong-tenant / wrong-role caller reads or mutates data | Every router requires auth (see issue #4); tenant scoping via RLS context + `tenant_id` on every query; cross-tenant reads are 404 (`test_p0_adversarial.py`, `test_rls.py`, `test_rls_app_role.py`); role gates on every mutation (`require_roles`); CORS allow-list from `CORS_ORIGINS` (default localhost only, `config.py:133`), no credentials mode (Bearer auth); login rate-limited 5/60 s per IP *and* per email (`api/auth.py`) | Verified by grep + suite | **One narrow hardening (see §3): rate-limiter pruning.** Otherwise no change | Full API suite re-run (see §4) |
| 12 | S-01 — superuser password literal in tracked scripts | Credential in version control; anyone with repo access gets the local superuser password | Local-only cluster (never hosted); the value is never printed/logged; flagged in SETUP §4a | Verified: literal present in `scripts/db-start.sh:8` and `scripts/db-migrate.sh:8` (same value in both). **The value is deliberately NOT reproduced anywhere in this document or the report.** | **No change — founder decision owed.** Moving it to `.env` changes every provisioning script + the Makefile + the documented recovery path. Documented only, per the brief | None (blocked on founder decision) |

## §2 — HttpOnly SSR session migration (NOT implemented — founder decision required)

**Current state:** access token in JS-readable `ap_token` cookie + Supabase
session JSON in JS-readable `sb-ap-invoice-auth-token` cookie; API auth is
`Authorization: Bearer <token>` read from `document.cookie`.

**Required steps (estimate, not a plan):**
1. Add a Next.js route handler / middleware that exchanges the Supabase
   session for HttpOnly `Secure; SameSite=Lax` cookies (Supabase SSR
   `@supabase/ssr` `createServerClient`), and a server-side token-refresh
   path (middleware `getSession` + refresh on expiry).
2. Change `apiFetch` to same-origin calls that rely on the cookie (or a
   BFF route that attaches the Bearer token server-side) — the API is on a
   different origin (`payablefix.onrender.com` vs Netlify), so plain
   cookie auth needs either CORS `credentials: true` + `Access-Control-
   Allow-Credentials` on the API or a Next.js rewrite/proxy to the API.
3. Remove the `ap_token` mirror (`lib/supabase.ts:mirrorSessionToApiToken`,
   `lib/api.ts:setToken/getToken`) and the cookie-backed storage adapter;
   update E2E `auth.setup.ts` (storageState currently sets `ap_token`
   directly) and every test that asserts the cookie is JS-readable
   (`security-headers.spec.ts:78`, `cookies-*.test.tsx`,
   `supabase.test.tsx`).
4. Re-run the full E2E security suite + a manual sign-in/sign-out/
   refresh/expiry pass in both stub and Supabase modes.

**Risks:** cross-origin cookie auth (CORS credentials) is the hard part —
getting it wrong breaks hosted login entirely or silently downgrades to
unauthenticated; the stub provider (local dev/E2E) has no SSR session
concept and needs its own equivalent or a dev-only exception; refresh
failures in middleware can log users out on every navigation if the
refresh path is wrong.

**Founder decision needed:** approve the migration as a separate workstream
with its own E2E verification gate. No code in this branch moves toward it.

## §3 — Fixes actually implemented in this branch

1. **Stub JWT lifetime 8 h → 1 h** (`apps/api/src/ap_invoice/config.py`,
   docstrings in `auth.py`, `api/auth.py`, `apps/web/lib/auth.tsx`,
   `docs/implementation-contract.md` §1).
   Rationale in §1 row 2.
2. **RateLimiter prunes stale keys** (`apps/api/src/ap_invoice/api/deps.py:
   RateLimiter.check`). Before: `_hits` grew forever — one entry per
   distinct login IP/email ever seen. After: every `check()` drops keys
   with no hits inside the window. Bounded by in-window activity, not by
   history. The sweep is O(keys in window) per call; the dict only ever
   holds keys seen since the last prune. Behaviour for legitimate callers
   is unchanged (same limits, same 429s).
3. **P6-01 — admin could not post an approver-approved invoice
   (HIGH-confidence finding, found during 6.2 re-verification).**
   The posting re-check (`services/erp_posting._verify_approval_still_
   valid`) validates that the *decider* of the latest approval still
   holds a membership — but it looked the decider up through
   `repo.get_memberships(conn, decider_id)`, a plain SELECT on
   `public.memberships` under the *poster's* RLS context. The
   memberships policy (`20261114130002`) only ever shows a user their
   OWN rows, so the lookup returned nothing whenever the poster was
   not the decider. An admin posting an invoice the approver approved
   therefore failed with 403 and the false message "The original
   decider no longer has a membership in this tenant" — while the
   decider's membership was intact. In effect only the original
   decider could ever post, which no design document states and the
   route (approver + admin) contradicts; in the 2-user pilot it means
   an approved invoice is unpostable whenever its approver is
   unavailable. No test had ever posted as admin successfully (the
   only admin-post test expected a 403 for SoD), so the suite never
   caught it. Fix, following the existing SECURITY DEFINER pattern
   (`auth_user_by_id`, migration 20261115130000):
   - new migration `supabase/migrations/20261123120000_decider_
     membership_lookup.sql`: `public.membership_for_user(p_user_id,
     p_tenant_id)` returns exactly that pair's `(role,
     approval_limit)`; EXECUTE revoked from PUBLIC, granted to
     `ap_invoice_app`; the function cannot enumerate memberships —
     the caller already knows both ids from the approvals row it
     read under its own RLS context;
   - the migration is registered in all three hardcoded lists
     (`scripts/db-migrate.sh`, integration conftest apply + record
     lists — see AGENTS.md gotcha);
   - `services/repo.get_membership_for_user()` wraps the function;
     `_verify_approval_still_valid` uses it for the decider lookup
     (the only cross-user `get_memberships` call in the codebase;
     all other callers query the current user and are unaffected).
   The viewer-posting test's history is worth recording: when the
   route guard was temporarily opened to `viewer` during sensitivity
   checking, the viewer post STILL 403d — via this same RLS artefact.
   After the fix the route role gate is the sole enforcer for
   viewer/clerk posting, and the test is genuinely sensitive to it
   (re-verified by repeating the temporary route opening after the
   fix and watching the test fail; mutation restored afterwards).
4. **Docs correction:** `ARCHITECTURE.md` §11 previously claimed the
   frontend "uses secure, HttpOnly, SameSite=Lax cookies via the Supabase
   SSR helpers" — false. Corrected to describe the actual cookie
   architecture and point at this document.

## §6 — OCR PO-number repair: six-check verdict (follow-up, 2026-11-23)

Candidate A `d17a9c7` DOES contain `_repair_ocr_po_number`
(`apps/api/src/ap_invoice/extraction/_parse.py:70`, applied at `:352`).
The Phase 3 OCR report's "no PO repair exists" claim was scoped to the
`8dcb9a9` branch and is true there; it is NOT true of the combined tree.
The six §3.1 checks, run against this implementation:

| # | Check | Verdict | Evidence |
|---|---|---|---|
| 1 | OCR path only | **PASS** | Repair is gated on `method == "ocr"` at `_parse.py:352` (`repaired = _repair_ocr_po_number(raw_po) if method == "ocr" else None`). Callers: `extraction/ocr.py:541` (`method="ocr"`), `extraction/pdf.py:76` and `extraction/text.py:27` (`method="text_layer"`); `parse_invoice_text` defaults to `"text_layer"` (`_parse.py:284`); `method` is also `"manual"` for typed values (schema, `schemas.py:50`) which never reach the parser. Tests: `test_text_layer_p0_po_number_left_untouched` (verbatim `P0-…`, 0.99 EXACT) vs `test_ocr_p0_po_number_normalized_to_po` (repaired, 0.85 FALLBACK). |
| 2 | Never manufactures unsupported financial evidence | **PASS** | The repair rewrites one character of a *reference identifier* (`P0-` → `PO-`), never an amount, quantity, currency or date. It can only take effect when the repaired value exactly matches an existing PO (`repo.get_po_by_number`, exact `po_number = %s` within tenant, `services/repo.py:112-124`); anything else fails safe to `PO_NOT_FOUND`. Evidence base is stated in the code comment (`_parse.py:44-51`): all 15 po_number misses in the RW RapidOCR eval 2026-11-22 (frozen_test_rw-v1, seed 43) are exactly this one confusion. |
| 3 | Transformations bounded and documented | **PASS** | Exactly one transformation: `^P0-(\d{4}-\d{4})$` → `PO-\1` (`_PO_OCR_MISREAD`, `_parse.py:67`; function `:70-75`). Short forms (`P0-1`) and off-shape values (`P0-2026-184`, `P0-2026-18499`) are left verbatim — pinned by `test_ocr_short_p0_number_not_normalized` and `test_ocr_p0_wrong_shape_not_normalized`. Bounds and rationale are documented in the comment block (`_parse.py:44-69`), including the premise that no genuine `P0-` PO exists in this system (seed `scripts/seed.py:217` and eval `eval/generator.py:172` issue only `PO-2026-NNNN`). |
| 4 | Original extraction evidence preserved | **PASS** | The repaired value is stored with `bbox_text=raw_po` (`_parse.py:357`), so `field_bbox["po_number"]` points at the *printed* (misread) token. The full extraction dict — including `raw_text` (the OCR text, with `P0-…` verbatim), `field_confidence` (`po_number: 0.85`) and `field_bbox` — is stored in `extraction_runs.raw_output` (`services/invoices.py:844-856`, via `model_dump`, `:227-228`) and surfaced on the invoice detail (`:941-943`). A reviewer can always recover what the document actually said. |
| 5 | Confidence / fallback status recorded — and what gates on it | **PASS, with a finding recorded, not a defect** | The repaired value is recorded at FALLBACK `0.85`, not EXACT `0.99` (`_parse.py:22-24`, `:357`). BUT: (a) `_check_confidence` (`domain/matching.py:488-523`) gates only invoice_number, invoice_date, currency, subtotal, tax_total, total + line qty/unit_price/amount — `po_number` is NOT in the required set, so the 0.85 never produces `LOW_CONFIDENCE_FIELD`; (b) `0.85 > 0.70` anyway, so even if it were included it would pass the threshold; (c) `confidence_min` (`services/invoices.py:813`, min over all fields) is write-only — nothing in the API or web reads it; (d) `apply_ocr_confidence` (`extraction/ocr.py:469-540`) cannot cap the repaired value, because it looks up the *repaired* token among the OCR words, finds no match, and keeps the parse confidence (`:509-517`). Net: the 0.85 is informational only — nothing distinguishes a repaired-PO clear from a verbatim-PO clear in the match outcome. That is the design (the repair exists so these invoices match rather than failing safe), and it is safe for the reason in check 6 — but the signal is unconsumed, and that is recorded here rather than silently assumed. |
| 6 | Cannot change a deterministic financial decision improperly | **PASS, with the money risk assessed explicitly** | YES — a repaired PO that exactly matches a real PO lets the four-leg match run, and if all four legs agree the outcome is `clear` → status `matched` (`services/invoices.py:572`). Pinned by the new test `test_repaired_p0_po_number_clears_when_all_legs_agree` (OCR → clear; text-layer control → `PO_NOT_FOUND`). Money risk: a *wrong*-PO clear requires (i) a genuine external `P0-YYYY-NNNN` PO reference on a real document, (ii) a `PO-YYYY-NNNN` PO with the same year+sequence in this tenant, (iii) that PO's SKUs, unit prices (0% tolerance), quantities/GRN receipts (2% tolerance) and the invoice vendor's contract prices all agreeing with the invoice within tolerances. In the pilot (system-issued `PO-…` only, synthetic data) (i) cannot arise from system data. AND the residual is bounded even if it did: there is **no auto-approval anywhere** (`services/exceptions.py:7`); posting requires status `approved` AND an approval record (`_verify_approval_still_valid` raises `APPROVAL_NOT_FOUND` 403 otherwise, `services/erp_posting.py`), and the only transition to `approved` is approving all open exceptions — a `matched` invoice has none, so a wrong-PO clear alone cannot post a draft to ERP. Two secondary effects are real and are recorded as follow-ups, not corrections: (a) the matcher has **no vendor-vs-PO check** (`domain/matching.py` mentions `vendor_id` only at `:70`, `:97`, `:223` — the matched PO's `vendor_id` is never compared to the invoice's), which widens the wrong-PO conjunction slightly; (b) a wrongly-matched invoice reserves quantity on the wrong PO's lines (cumulative GRN accounting counts `matched` invoices, `matching.py:206`). No correction was made: the repair is safe as designed, and adding a vendor leg is a matching-behaviour change with eval implications, for a separate decision. |

**Overall verdict: six-check PASS, no correction implemented.** The
repair is bounded, evidence-backed, exact-lookup, raw-evidence
preserving, and cannot move money without a human approval. Guard
tests: repair scope/shape (`test_extraction_ocr.py`: 5 tests),
lookup exactness (`test_build_match_inputs_p0_po_number_finds_no_po`,
which constructs the misread directly, bypassing the parser), and
now the repaired-path pin (`test_repaired_p0_po_number_clears_when_
all_legs_agree`, 27 passed / 1 skipped in `test_extraction_ocr.py`).

**Follow-ups for the coordinator (not P6 corrections):** (F-1) consider
a vendor-consistency leg in matching (`po.vendor_id` vs
`invoice.vendor_id`) — pre-existing gap, amplifies any PO-number
confusion, needs eval re-run; (F-2) consider consuming the repaired-PO
signal (e.g. surfacing `field_confidence["po_number"] == 0.85` /
a `po_number_repaired` flag in the match evidence) so reviewers can
tell a repaired-PO clear from a verbatim one.

## §4 — Verification (this branch, `work/21pct-p6-security`)

- New unit tests `apps/api/tests/unit/test_p6_security.py` (3 tests):
  `test_stub_token_lifetime_is_one_hour` (RED before fix: 28800 s;
  GREEN after: 3600 s), `test_rate_limiter_prunes_stale_keys` (RED
  before, GREEN after), `test_rate_limiter_keeps_active_keys` (guard
  against over-pruning, green throughout). Run: `3 passed`.
- New integration tests `apps/api/tests/integration/test_p6_security.py`
  (3 tests): viewer ERP post 403 + approver rematch on approved 409 +
  admin posts approver-approved invoice 200 (P6-01 — RED before the
  fix with 403 "The original decider no longer has a membership in
  this tenant", GREEN after; all 3 passed together in 16.43 s). The
  viewer-post test's sensitivity to the route guard was verified by
  temporarily opening the post route to `viewer` AFTER the fix and
  watching it fail (the viewer post then succeeded with 200 and a
  mock draft id; mutation restored afterwards — `git diff` clean).
  Before the fix the same mutation still passed, via the RLS artefact
  P6-01 removed — see §3 item 3.
- Web vitest (full suite): `145 passed` (23 files). Auth-surface
  subset (`supabase`, `cookies-secure`, `cookies-http`,
  `security-headers`, `auth`): `29 passed`. Web `tsc --noEmit`
  clean, `eslint` on the touched files clean.
- API lint/typecheck on all changed sources: `ruff check` clean,
  `ruff format --check` clean, `mypy` clean.
- Full API suite: `469 passed, 2 skipped, 0 failed` in 24:05
  (`flock ~/workspace/21pct-test-lock`,
  `~/workspace/21pct-final-logs/p6-api-full.log`; baseline was 463
  passed + 2 skipped — the +6 are the new P6 tests). A first attempt
  with system python failed at collection (5 `ModuleNotFoundError`s:
  `reportlab`/`pdfplumber` not installed system-wide); re-run with
  the venv python (pyproject + lock verified identical) passed.
  (Shared-lock note: the run queued behind the P8 coverage run and
  the INT combined-tree run; a runtime restart mid-program killed
  the Postgres cluster and the in-flight mutation check — the
  cluster was recovered with `scripts/db-start.sh` (the `pg_ctl:
  command not found` error did not recur on retry; no apt reinstall
  was needed) and the new migration was applied to the dev + test
  DBs via the worktree's `scripts/db-migrate.sh`.)
- E2E security specs (`security-headers`, `session-security`,
  `session-expiry`, `--project=chromium`): **17 passed, 0 failed**
  in 5.0 m (`~/workspace/21pct-final-logs/p6-e2e-security.log`) —
  this is the live-browser validation of the 1 h stub-token change
  (sign-in, refresh-persists-session, expiry redirect, sign-out
  lockout, garbage-token handling, CORS). First attempt failed in
  `globalSetup` (`make-fixtures.py`: `reportlab` missing from the
  worktree venv created by plain `uv run`); fixed with `uv sync
  --extra dev --extra ocr` in the worktree (no product change) and
  re-run green.
- Focused re-runs: `test_session_security.py`, `test_login_timing_n06.py`,
  `test_sec_option_a.py`, `test_sec_financial_adversarial.py`,
  `test_decision_guards.py`, `test_concurrency.py`, `test_p0_adversarial.py`,
  `test_erp_posting.py`, `test_reliability.py` — all included in the
  full-suite run above; no regressions (see coordinator report for counts).

## §5 — Deliberately NOT fixed (summary)

- HttpOnly sessions (issue #1 / §2) — architectural migration, founder
  decision required.
- JWT revocation list (issue #3) — server-side session state, out of
  scope; bounded to 1 h + per-request membership re-check.
- S-01 password literal (issue #12) — founder decision owed; document
  only.
- Client-side route protection (issue #4) — no fix needed; the boundary
  is server-side, verified.
- Stale-JWKS reuse (issue #9) — accepted; worst case bounded by the 1 h
  token lifetime.
- `X-Forwarded-For` trust for the login rate limit — the header is
  client-controlled, but the per-email limit (5/60 s) blocks
  single-account brute force regardless of IP rotation; the per-IP limit
  is defense-in-depth, not the control. Noted, not changed.
