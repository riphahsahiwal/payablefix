# Session revocation limits — what HttpOnly does and does not give

**Phase 4a (FR-16), branch `work/final-p4a-session`. Read this before
claiming anything about session security.**

## What changed

- Sessions live in HttpOnly cookies the server sets (SSR, option (b)).
  (On `main`; the published frontend `f6487d4` predates this change
  and still uses the browser client — see `ARCHITECTURE.md` §11 for
  the deployment split.)
- Logout revokes: `POST /auth/logout` records the access token's
  revocation key — its `jti` when present, else its `session_id`
  (real GoTrue tokens carry `session_id`, not `jti`) — in
  `public.revoked_tokens`; every authenticated request checks the
  list first and answers 401 `TOKEN_REVOKED`. A refresh mints a new
  access token with the SAME `session_id`, so revoking the session
  kills the refreshed tokens too. In Supabase mode the logout route
  also signs out globally, revoking the refresh token.
- Tokens last 1 h (stub) / 1 h (Supabase access token).

## What HttpOnly actually protects against

- **JavaScript theft (XSS).** A script running in the page cannot
  read `document.cookie` for `ap_token` (HttpOnly) or the Supabase
  session cookies, so an XSS hole cannot exfiltrate the session
  token the way the old JS-readable cookie could be stolen.
- **Web-storage theft.** No token is ever written to localStorage
  or sessionStorage, so storage-reading attacks find nothing.

## What it does NOT protect against — do not claim otherwise

1. **A token copied by any other means stays usable until it
   expires or is revoked.** HttpOnly stops *JavaScript* from
   reading the cookie; it does nothing about a cookie value copied
   from DevTools, a proxy log, a leaked `Authorization` header, a
   compromised device, or a user pasting a token. "HttpOnly" is not
   "unstealable".
2. **Logout revokes only the token presented at logout time — plus
   any refreshed token from the same session.** If an attacker
   copied the access token *before* the user logged out, that copy
   is revoked by the logout (its revocation key is the one
   recorded) — and so is any *refreshed* access token minted from
   the same session, because it carries the same `session_id`. But
   a *different* session for the same user (another device, another
   sign-in) is NOT revoked by that logout. There is no "revoke all
   sessions for this user" endpoint; the Supabase global sign-out
   revokes the refresh token of the session it signs out, not every
   session the user ever had.
3. **A stolen refresh token can mint fresh access tokens** until
   the global sign-out revokes it (Supabase mode). The access-token
   revocation list does not cover refresh tokens.
4. **Tokens with NEITHER `jti` NOR `session_id` cannot be revoked.**
   Such a token is not in the list and is not treated as revoked;
   only its 1 h expiry bounds it. Before the Gate 4 fix this
   covered every real GoTrue token (they carry `session_id`, not
   `jti`); the fix keys revocation on `session_id` when `jti` is
   absent, so the residual is now only tokens minted with neither
   claim. `create_token` always sets `jti`, and GoTrue always sets
   `session_id`, so a token minted after this change is revocable.
5. **Revocation is checked before membership, not instead of it.**
   A revoked token answers 401 even if the membership was already
   removed; a valid token for a removed membership answers 403.
   Both are enforced; neither implies the other.
6. **The revocation list itself is bounded.** Rows expire with the
   token (`expires_at` = the token's own expiry); the delete policy
   permits deleting expired rows only, so a live revocation cannot
   be removed by the app role. A row is never kept past the token's
   expiry, because after expiry the token is dead anyway.

## What to say, and what not to say

## Gate 4 hosted-evidence limits (2026-11-27)

Logout revocation was evidenced hosted on 2026-11-27 (Gate 4 probe:
hosted `revoked_tokens` count 1; a logged-out token answers 401
`TOKEN_REVOKED`). That evidence has two limits — do not over-claim
it:

1. **Expired-row pruning is not demonstrable hosted.** The delete
   policy permits deleting *expired* revocation rows only, so a live
   revocation cannot be removed by the app role — but no hosted
   demonstration of pruning exists (it would require observing an
   expired row being deleted on the hosted project, which has not
   been done). The pruning rule is code + policy, not hosted evidence.
2. **Old-token re-presentation after logout is untested hosted.**
   Nobody has taken a token, logged out, and then re-presented the
   old token against the hosted API to observe the 401. The 401 path
   is unit/integration-tested locally; the hosted re-presentation
   check is still owed (post-Gate 5, on the published site).

- Say: "Logout revokes the session token; stolen tokens are usable
  for at most 1 hour; HttpOnly stops JavaScript from reading the
  session cookie."
- Do NOT say: "HttpOnly cookies give immediate revocation of every
  stolen token", "sessions are unstealable", or "logout kills all
  sessions". None of those is true.
