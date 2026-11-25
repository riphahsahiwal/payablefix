# Session revocation limits — what HttpOnly does and does not give

**Phase 4a (FR-16), branch `work/final-p4a-session`. Read this before
claiming anything about session security.**

## What changed

- Sessions live in HttpOnly cookies the server sets (SSR, option (b)).
- Logout revokes: `POST /auth/logout` records the access token's `jti`
  in `public.revoked_tokens`; every authenticated request checks the
  list first and answers 401 `TOKEN_REVOKED`. In Supabase mode the
  logout route also signs out globally, revoking the refresh token.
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
2. **Logout revokes only the token presented at logout time.**
   If an attacker copied the access token *before* the user logged
   out, that copy is revoked by the logout (its `jti` is the one
   recorded) — but a *different* token for the same user (another
   device, another session, a refreshed token) is NOT revoked by
   that logout. There is no "revoke all sessions for this user"
   endpoint; the Supabase global sign-out revokes the refresh token
   of the session it signs out, not every session the user ever had.
3. **A stolen refresh token can mint fresh access tokens** until
   the global sign-out revokes it (Supabase mode). The access-token
   revocation list does not cover refresh tokens.
4. **Tokens without a `jti` cannot be revoked.** Older tokens (and
   any token minted without a JWT ID) are not in the list and are
   not treated as revoked; only their 1 h expiry bounds them.
   `create_token` now always sets `jti`, so this shrinks to zero
   for new tokens, but a token minted before this change is
   unrevocable.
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

- Say: "Logout revokes the session token; stolen tokens are usable
  for at most 1 hour; HttpOnly stops JavaScript from reading the
  session cookie."
- Do NOT say: "HttpOnly cookies give immediate revocation of every
  stolen token", "sessions are unstealable", or "logout kills all
  sessions". None of those is true.
