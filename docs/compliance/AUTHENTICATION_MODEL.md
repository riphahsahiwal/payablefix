# PayableFix — Authentication Model

**Scope:** the product as built (production `main` @ `23d622d`, RC-3;
candidate `work/21pct-final-combined` @ `df333b8` where noted).
**Status:** 2026-11-23 (reconciled Phase 13 — see
`docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` §21).

## Model in one paragraph

Sign-in goes through **Supabase Auth**. The hosted API has **password login
disabled** — `POST /api/v1/auth/login` with any credentials returns
**403 FORBIDDEN** ("Password login is disabled: sign in through Supabase
Auth."). The browser holds a Supabase session (Secure cookie on `https:`);
the API verifies the JWT. There is no second authentication system, no
bypass account, and no shared demo login.

## Components

| Component | What it does | Verified state |
|---|---|---|
| Supabase Auth | Issues and verifies JWTs; owns the two pilot-user identities | Live on project `ap-invoice-pilot`; JWKS endpoint reported by the founder-run `--check-only` validation |
| Password login (API) | Disabled on hosted | Bogus-login probe expects 403; a 200/401 for a bogus login is SEV-1 configuration drift |
| Session cookies | Supabase session cookies use the Secure suffix on `https:` (`cookieSecureSuffix()` returns `"; Secure"` only on `https:`; set and delete paths carry identical attributes, so sign-out clears the Secure cookie) | RC-3; live Secure-flag inspection was NOT possible in the controlled browser (DevTools unavailable) — see Limitations |
| Sign-out | F3 fix: a failed sign-out no longer silently re-authenticates the browser (blocker fixed on PR #4, merged) | Verified live in RC-3 smoke (sign-out works; signed-out `/invoices` → `/login`) |
| Login rate limiting | 5 attempts per 60 s per IP and per email (`api/auth.py`) | Implemented; a user who retries a wrong password 5 times is locked out for a minute, not broken |
| Security headers (F2) | Five security headers incl. CSP; production CSP `script-src 'self' 'unsafe-inline'` — **no `unsafe-eval`**; `connect-src` covers the Render API and Supabase Auth | RC-3; verified live on `/login` headers 2026-11-22. `'unsafe-eval'` is allowed in development only (`next.config.ts` gates it) — a production-mode server built from the candidate served the CSP without it |
| Protected routes | Signed-out access to protected routes redirects to `/login` (client-side JavaScript redirect) | Verified live 2026-11-17 (protected routes PASS) and in RC-3 smoke. An HTTP probe cannot verify this — it needs a browser |
| JWT revocation | **No revocation list for access tokens.** An access token stays usable until it expires (1 h, both providers). What does exist: sign-out revokes the refresh token server-side (Supabase Auth, global scope), and removing a membership blocks a live token immediately, because authorisation is re-read from `memberships` on every request (P6 §1 row 3, `work/21pct-p6-security`). Do not claim an access token can be killed on demand. | Known gap (scorecard area 2, 72/100). Do not claim sessions can be revoked server-side. |
| MFA / SSO | **None.** No MFA, no SSO, no enterprise identity provider. | Known gap. Do not claim otherwise to a customer. |
| HttpOnly / SSR session handling | **Not implemented** (scorecard area 2 notes "no HttpOnly/SSR"). Moving to HttpOnly server-side sessions is a future architectural migration (P6 §2, `work/21pct-p6-security`), not a patch — it changes the auth flow for every page and needs founder approval as a separate workstream. **P6 did narrow the window:** the stub (local-dev only) token lifetime went 8 h → 1 h, matching Supabase's 1 h access tokens; that change is on the P6 branch, pending integration — the candidate still issues 8 h stub tokens, and hosted runs (Supabase mode) are unaffected either way. | Known gap. State it plainly in any security questionnaire. |

## The four-way token distinction (from the master report §5)

The codebase distinguishes four token/session concepts; confusing them caused
the F3 bug. Any future auth work must re-read `MASTER_COMPLETION_REPORT.md`
§5 ("The four-way token distinction") and `ARCHITECTURE.md` §11 before
changing auth code. In short: the Supabase Auth session, the API's view of
the session, the browser cookie carrying it, and the (disabled) password-login
path are separate things — fixing one does not fix the others.

## Limitations — state these honestly to any reviewer

1. **Hosted session expiry is unverified** (gate G-4 — must be verified in a
   real browser before any real-data use).
2. **No JWT revocation, no MFA, no SSO.**
3. **No HttpOnly/SSR session handling.**
4. Live Secure-flag inspection was not possible in the controlled browser
   during RC-3 verification.
5. Only GitHub's failure-notification emails are verified as on; Netlify /
   Render / Supabase notification settings are unconfirmed (gate C-7).
6. There is no second operator: password resets and Auth configuration
   changes are founder-only, in the Supabase dashboard.

## Operational rules

- Never disable authentication, weaken the rate limit, or create a bypass
  account to "fix" an outage.
- Never probe with a pilot user's real email or password; never automate a
  successful login.
- A forgotten password is reset by the founder in the Supabase dashboard;
  never share passwords in chat.
- An auth outage is SEV-2 (`INCIDENT_RUNBOOK.md` §3); a bogus login
  succeeding is SEV-1 — pause the API at once.

## Related documents

- `ACCESS_CONTROL_MATRIX.md`, `TENANT_ISOLATION_MODEL.md`.
- `docs/operations/HEALTH_CHECK_RUNBOOK.md` Check 4 (auth-path probe).
- `docs/operations/INCIDENT_RUNBOOK.md` §3 (authentication outage).
- `ARCHITECTURE.md` §11 (repo root) — read before changing auth.
