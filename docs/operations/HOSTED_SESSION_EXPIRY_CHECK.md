# Hosted session-expiry check (D-15) — founder-performed script

**Status: script only — the check itself is NOT done.** It needs the
founder's hands in his own browser (the agent browser cannot delete
cookies, and the founder types the pilot credentials himself — the
agent never holds pilot passwords). Local regression tests exist
(`apps/web/e2e/session-expiry.spec.ts`, merged 2026-11-22, C-04);
this script is the hosted counterpart that proves the same behaviour
against production. B-02 (protected routes) and B-11 (CORS live
value) can ride in the same session.

## What "expiry" means here (read before running)

Production uses Supabase Auth. The browser holds an access token
(short-lived, ~1 h) plus a refresh token. The app restores the
session on load (`sb.auth.getSession()` in `apps/web/lib/auth.tsx`)
and Supabase **refreshes the access token automatically** while the
refresh token is valid — so merely waiting past the access-token
expiry does NOT log the user out; the session survives by design.
True expiry is observed only when the session itself is gone:

- **Path A (revocation):** sign the user out server-side (Supabase
  dashboard → Authentication → Users → the pilot user → Sign out),
  which revokes the refresh token; or
- **Path B (browser-side):** delete the session from browser storage
  (DevTools → Application → Cookies + Local Storage → delete the
  Supabase session entries and the `ap_token` cookie), which is what
  the local regression tests simulate with an expired token.

In both paths the expected outcome is the same: the app treats the
user as unauthenticated — the token is cleared and protected routes
redirect to `/login`. A failed session restore, or a 401 from
`GET /auth/me`, must never leave a signed-in-looking shell.

## Prerequisites

- Founder signed in to the Supabase dashboard (project
  `ap-invoice-pilot`) in one tab; the production site
  (https://payablefix.netlify.app) in another.
- Pilot credentials at hand (typed by the founder, never shared).
- A clock: note the time of each step (PKT) in the results table.

## Steps

### 1. Sign in and record the session (5 min)

1. Open https://payablefix.netlify.app/login and sign in as the
   Approver pilot user. Expect: the dashboard loads, role Approver,
   limit PKR 500,000.00.
2. Open DevTools → Application → Cookies → `payablefix.netlify.app`
   and note the `ap_token` cookie's presence. (It is a session
   cookie with no expiry of its own — the session's lifetime is the
   token's `exp` inside the JWT, read in the next sub-step.)
3. In DevTools → Console, decode the token's expiry (reading the
   payload needs no secret; the cookie is set via `document.cookie`,
   so it is JS-readable):
   `JSON.parse(atob(document.cookie.split('ap_token=')[1].split('.')[1]))`
   — record the `exp` value and convert it to a time
   (`new Date(exp * 1000)`). Record it in the table as "token exp".

### 2. API probe with the live token (2 min, optional but recommended)

4. In a terminal, call the API with the live token (copy it from the
   cookie in DevTools — the founder's own session token, never
   stored or shared):
   `curl -s https://payablefix.onrender.com/api/v1/auth/me -H "Authorization: Bearer <token>"`
   Expect: HTTP 200 with the user's email and memberships. Record
   the status.

### 3. Expire the session — Path A (revocation, preferred)

5. In the Supabase dashboard tab: Authentication → Users → the
   Approver pilot user → **Sign out** (revokes all refresh tokens
   for that user). Note the time.
6. Return to the production tab and reload `/invoices`.
   Expect: redirect to `/login`, the sign-in form is shown, no
   dashboard/invoice content renders. The `ap_token` cookie must be
   gone (DevTools → Application → Cookies).
7. Repeat the API probe from step 4 with the same (now revoked)
   token. Expect: HTTP 401. Record the status.

### 3-alt. Expire the session — Path B (browser-side, if Path A is unavailable)

5'. In the production tab: DevTools → Application → Storage → **Clear
   site data** (or delete the Supabase `sb-*-auth-token` entries in
   Local Storage and the `ap_token` cookie by hand). Note the time.
6'. Reload `/invoices`. Expect: the same redirect to `/login` and
   no app content, as in step 6.
7'. Repeat the API probe with the old token. Expect: HTTP 401
   (the token is expired or the session is gone server-side only if
   the refresh token was also revoked — if the API still returns
   200, the access token had not expired yet; wait past its `exp`
   from step 3 and retry).

### 4. Natural-expiry observation (optional, 1 h+ — run only if the founder wants it)

8. Sign in again, leave the tab open, and do nothing for longer
   than the access-token lifetime (the `exp` recorded in step 3).
   Then click to `/invoices` (or reload).
   Expect: the session **survives** — the dashboard loads without
   asking for credentials. This is correct behaviour (Supabase
   refresh), not a failure: it proves the refresh path works. If
   the app instead drops to `/login`, record it as a finding (the
   refresh path is broken), not as a pass.

### 5. Restore and finish

9. Sign in again as the Approver (and the Clerk, if the session was
   revoked for both — only revoke the user under test). Confirm the
   dashboard loads for each. The pilot is usable again.
10. Fill in the results table below and file it: paste it into the
    Founder Action Queue or the next progress entry, with the date.

## Results table (fill in during the check)

| Step | Time (PKT) | Observed | Expected | Pass? |
|---|---|---|---|---|
| 1. Sign-in, dashboard loads | | | Approver dashboard, limit PKR 500,000.00 | |
| 1. Token `exp` recorded | | exp = | (record only) | — |
| 2. API `/auth/me` with live token | | HTTP ___ | 200 | |
| 3/3'. Session expired (A/B) | | | | — |
| 6/6'. Reload `/invoices` | | | Redirect to `/login`, sign-in form, no app content, cookie gone | |
| 7/7'. API probe with old token | | HTTP ___ | 401 | |
| 8. Natural expiry (optional) | | | Session survives via refresh (dashboard loads) | |
| 9. Sign-in restored | | | Dashboard loads again | |

## Pass criteria

The check passes only if steps 6/6' **and** 7/7' both match
expected: the app redirects to `/login` with no app content, the
token is cleared, and the old token gets a 401 from the API. A
redirect without the API 401 (or vice versa) is a finding, not a
pass — record exactly what happened.

## If anything fails

- Note the exact observed behaviour, the time, and the role used.
- Do not retry by signing in and out repeatedly — the login rate
  limit (5 logins/60 s per IP) will 429 further attempts; wait a
  minute between tries.
- The check itself changes nothing in the product: revoking a
  pilot session only signs that pilot user out; signing in again
  restores access. No invoice, decision, or audit data is touched.
