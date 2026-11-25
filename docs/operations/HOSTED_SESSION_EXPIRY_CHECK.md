# Hosted session-expiry check — step-by-step script (D-15 / G-4)

**Status:** PREP ONLY — the script is written; the check itself is
founder-blocked (FR-19). Do NOT run this against hosted on agent
initiative. The founder performs it in his own browser, or
explicitly authorizes an agent session to run it.
**Time:** ~10 minutes of founder time + a 1-hour wait (the Supabase
access-token lifetime) that needs no attention.
**Read-only:** the check observes; it changes no configuration, no
data, and no session except the private-window sign-in it creates
for the probe (which the founder may close afterwards).

## What it proves

- **B-01 (P0):** an expired hosted access token is actually
  rejected by the API, and a protected route stops serving data
  on a stale session.
- **B-02 (rides along):** the session cookie carries the `Secure`
  flag in a real browser on HTTPS.
- **B-11 (rides along):** the hosted CORS setting rejects a
  cross-origin call from a non-allowed origin.

Local regression tests for the same behaviour exist
(`apps/web/e2e/session-expiry.spec.ts`, C-04, 5 specs, merged on
the combined tree) — this script is the hosted counterpart, not a
replacement.

## Background the founder needs (one paragraph)

Hosted runs Supabase Auth: access tokens live 1 hour, refresh
tokens renew them silently (`autoRefreshToken`). So "the session
persisted past 1 hour" is EXPECTED (the refresh token did its
job) and is not a failure. The failure this check hunts is the
opposite: a token whose `exp` has passed being ACCEPTED anyway —
by the API, or by a protected page that serves data without a
valid token. To test that cleanly, the script captures the access
token, waits past its expiry, and replays the OLD token against
the API from a context that cannot refresh it.

## Prerequisites

- Founder signed in to the pilot in his normal browser (do NOT
  sign out of any account for this check).
- A private/incognito window for the probe sign-in (keeps the
  probe session separate from the founder's main session).
- DevTools open in the private window (F12 → Console +
  Application tabs).
- A terminal with `curl` for the API replay (or DevTools Console
  `fetch` — either works; `curl` keeps the replay out of the
  browser's refresh path entirely).

## Steps

### 1. Sign in (private window) and record the token expiry — T0

1. In the private window, open https://payablefix.netlify.app and
   sign in as either pilot user.
2. Open DevTools → Application → Cookies →
   `https://payablefix.netlify.app`. Find the Supabase session
   cookie (`sb-<project-ref>-auth-token`) and the `ap_token`
   cookie. Record:
   - `ap_token` present? (yes/no)
   - `Secure` flag on each cookie? (yes/no — this is the B-02
     read-back; on HTTPS it must be yes)
   - `SameSite` value on each cookie (expect `Lax`)
3. In DevTools → Console, run:
   `JSON.parse(atob(document.cookie.split('; ').find(c => c.startsWith('ap_token=')).split('=')[1].split('.')[1]))`
   — that is the access-token payload (a JWT; decoding it needs
   no secret). Record the `exp` claim as a clock time (UTC+5) and
   the `sub` (user id, first 8 chars only — never paste a full
   token into any record).
   - T0 (sign-in time, PKT): ____
   - `exp` (PKT): ____ (expect T0 + ~1 hour)
4. Copy the FULL access-token value into the terminal (not into
   any shared doc): in the Console,
   `copy(document.cookie.split('; ').find(c => c.startsWith('ap_token=')).split('=')[1])`
   then in the terminal `OLD_TOKEN=$(pbpaste)` (macOS) or paste
   into `OLD_TOKEN='...'` manually. The token value must never be
   written to a file, a chat message, or this record — it lives
   only in the terminal's memory for step 3.

### 2. Use the app normally until past `exp` (wait, no action)

- Keep the private window open (or close it — the token value is
  already captured in the terminal). No action is needed until
  the clock passes `exp`.
- Note: the app will silently refresh its session during this
  window. That is expected and does not affect step 3, because
  step 3 replays the OLD token, which no refresh can rescue.

### 3. Replay the OLD token against the API — expect 401

After the clock has passed `exp` (at least 5 minutes past, to
clear clock-skew doubt), in the terminal:

```sh
curl -s -o /dev/null -w '%{http_code}\n' \
  -H "Authorization: Bearer $OLD_TOKEN" \
  https://payablefix.onrender.com/api/v1/invoices
```

Record the status code and the time (PKT):

- Expected: **401** (expired token rejected).
- **FAIL if 200** (or any 2xx): an expired token is still
  accepted — stop, record the exact time + status, and report it
  as a B-01 failure. Do not proceed to step 4 as if it passed.

Then confirm a CURRENT token still works (sanity — proves the
API itself is up and the 401 above is about expiry, not an
outage): in the private window's Console,
`fetch('https://payablefix.onrender.com/api/v1/invoices', {headers: {Authorization: 'Bearer ' + document.cookie.split('; ').find(c => c.startsWith('ap_token=')).split('=')[1]}}).then(r => r.status)`
— expect 200 (or 401 only if the session genuinely expired
without refresh, which would itself be a finding — record it).

### 4. Protected route on the stale session — expect redirect

1. In the private window, open a protected route directly:
   https://payablefix.netlify.app/invoices (or the app home
   `https://payablefix.netlify.app/`).
   - Expected: the page loads normally (the live session
     refreshed) OR redirects to `/login` if the refresh failed.
     Record which happened. A redirect here is NOT a failure by
     itself — it means the refresh path did not renew; note it
     and check step 3's sanity call to tell the two apart.
2. To test the stale-session path specifically: open a NEW
   private window, paste the OLD token into `ap_token` via the
   Console (`document.cookie = 'ap_token=' + '<old-token>' +
   '; path=/; SameSite=Lax'`) — or simply reuse the step-3
   terminal result, which is the authoritative API-side proof —
   and open a protected route. Expected: redirect to `/login`
   and no invoice data rendered. Record the outcome.

### 5. CORS probe (B-11, rides along)

In a tab on an UNRELATED origin (e.g. https://example.com),
DevTools → Console:

```js
fetch('https://payablefix.onrender.com/api/v1/invoices', {mode: 'cors'})
  .then(r => 'UNEXPECTED: ' + r.status)
  .catch(e => 'rejected: ' + e.message)
```

Record the outcome:

- Expected: the request is rejected (no
  `Access-Control-Allow-Origin` for `example.com`) — a CORS
  error in the console.
- **FAIL if the response succeeds with data:** the API accepts
  cross-origin calls from an arbitrary origin — record the exact
  response status and report it as a B-11 failure.

## Recording the result

Append a dated entry to this file (or to the release package)
with: date/time (PKT), pilot user role used, T0, `exp`, step-3
status, step-4 outcome, B-02 flags, B-11 outcome, and PASS/FAIL
per item. Suggested one-line verdict:

`HOSTED-SESSION-CHECK 2026-__-__ : B-01 <PASS|FAIL> (old token -> <status> at <time> PKT); B-02 <PASS|FAIL> (Secure=<yes|no>); B-11 <PASS|FAIL> (<outcome>).`

## What this script does NOT do

- It does not sign anyone out, revoke any token, change any
  setting, or touch any data. The private-window probe session
  can be closed (or left to expire) afterwards.
- It does not test token revocation after sign-out (no revocation
  list exists — D-10/FR-16) or the refresh-token lifetime; those
  are separate decisions.
- It does not authorize any agent to run it. An agent run needs
  the founder's explicit authorization for that session (FR-19
  option (b)).

## Result log

### 2026-11-25 ~04:05 PKT — curl-level probes only (Phase 4a agent)

Read-only curl probes, no sign-in, no founder password, no session
tokens. The interactive steps (private-window sign-in, old-token
replay) remain **founder-blocked** — this entry records only what
curl can prove.

- **Site headers** (`GET https://payablefix.netlify.app/`, 200):
  enforced CSP `default-src 'self'; script-src 'self'
  'unsafe-inline'; … connect-src 'self'
  https://payablefix.onrender.com https://*.supabase.co` — **no
  localhost in production connect-src**; HSTS, `nosniff`, `DENY`,
  `strict-origin-when-cross-origin`, `camera=(), microphone=(),
  geolocation=()` all present. **No
  `Content-Security-Policy-Report-Only` header** — expected: the
  Report-Only nonce CSP is Phase 4a, branch-only, undeployed.
- **API health** (`GET https://payablefix.onrender.com/health`,
  200): `{"status":"ok","service":"ap-invoice-api","llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"20261123120002_auth_user_by_id_revoke_anon.sql"}`.
  Note: the health endpoint is at `/health`, not `/api/v1/health`
  (that path 404s). The hosted schema version is pre-Phase-4a —
  the hosted DB does **not** have the 4a migrations (no production
  migration has been run).
- **CORS (B-11, curl-level):** preflight from
  `Origin: https://payablefix.netlify.app` → 200 with
  `access-control-allow-origin: https://payablefix.netlify.app`.
  Preflight from `Origin: https://example.com` → 400 with **no**
  `access-control-allow-origin` — a foreign origin gets no access.
  B-11 holds at the header level.
- **B-01 / B-02 (interactive): NOT PERFORMED** — still
  founder-blocked (private-window sign-in + 1 h wait + old-token
  replay). No verdict on hosted token expiry or the Secure flag on
  the hosted session cookie from this entry.

`HOSTED-SESSION-CHECK 2026-11-25 (curl only): B-01 NOT PERFORMED (founder-blocked); B-02 NOT PERFORMED (founder-blocked); B-11 PASS (foreign origin -> no ACAO); headers PASS (no localhost in prod connect-src, no Report-Only header yet — 4a undeployed).`
