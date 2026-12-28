# PayableFix — Monitoring

## Check a missing run

**26 December 2026 · Owner demo**. Keep the app release separate from this
monitoring change. Use synthetic samples only.

1. Start with the silent Windows page. It checks public GitHub metadata every
   30 minutes while the PC is awake and signed in. If GitHub is unreachable,
   the page reports a reason without storing URLs, response bodies or errors.
   An unverified check leaves site health unknown.
2. Compare the [scheduled runs](https://github.com/riphahsahiwal/payablefix/actions/workflows/monitoring.yml)
   with `make monitor-public`. Each six-hour UTC window opens at 00:17,
   06:17, 12:17 or 18:17. The main workflow requests extra starts 34 and 82 minutes later.
   Only the earliest scheduled run in the window can probe. The selector
   checks again after a short delay if GitHub has yet to index that run.
   It refuses ambiguous history, an expired window and repeat attempts.
3. Windows can make one optional public login-page and API health check
   when a verified window still has no start after three hours. This requires
   owner approval and confirmed billing limits. Put `{"public_gets":true}` in
   the local `fallback.json` to enable it. Set the value to `false` to stop.
   A reservation prevents repeats. No sign-in, notifications or response
   bodies leave the local monitor. Review rate limits before any further check.
4. Use `make monitor-evidence` to inspect the actual probe jobs and three
   required steps. Count 28 consecutive successful closed windows. Local
   reads, duplicate workflow starts and manual dispatches cannot fill gaps.
   The command returns 1 for gaps and 2 for unusable input. Test with
   `make test-monitor` before updating the Windows installation. The tests
   use fake responses and never contact the live application.

The Pillow audit exception applied only to PR 19 and its immediate merge.
The application branch removes that exception. The release review checks the
full transfer of each job list, including compressed size and decoded size.
A partial HTTP response cannot prove that a probe ran.

## Verify a week before release review

Run `make monitor-evidence` on demand. This reads public GitHub metadata
only. It requests the schedule once, with one possible transport retry,
and up to 28 first-attempt job lists. Keep this separate from the silent
Windows poll. Check for **28 verified windows**. Exit 1 lists gaps and
exit 2 means the history could not be verified. A missing, skipped, late
or ambiguous job or step cannot establish coverage. Each qualifying job
must match the scheduled run, commit and branch. Its site, health and
auth checks must all finish successfully inside the job and window.

The health probe waits at least 90 seconds before retrying
a transient failure. It honors a longer numeric `Retry-After` through
180 seconds. Duplicate, nonnumeric (including HTTP dates), excessive
or out-of-window delays stop the check. HTTP 429 still stops immediately.
No response headers or bodies go into the report.

## Active schedule · 26 December 2026

The schedule gives GitHub three opportunities per six-hour window. The
second starts at 00:51, 06:51, 12:51 and 18:51 UTC. The third starts at
01:39, 07:39, 13:39 and 19:39 UTC, 98 minutes before the optional Windows
fallback becomes eligible. Only one scheduled run can probe the site. The windows
still open at 00:17, 06:17, 12:17 and 18:17 UTC. Check free runner and hosting capacity
again before publishing the application. Only CI and Docker run during branch review.

The previous schedule requested backup starts after 86 and 140 minutes. Today,
`--handoff` gives GitHub the first three hours. Every request must fit
before the Windows fallback becomes eligible. A late elected job fails
without sending traffic. A GitHub start already visible to Windows also
suppresses the fallback, so a late start can leave the window unobserved.
Check the actual job steps and retain that gap.

Scheduled API checks wait 15–45 seconds based on the run ID to spread
initial requests. A completed status line with an interrupted 200 response
ends the check. A 429 ends the job immediately. Its diagnostic reports
only whether the Render origin header was present and a bounded numeric
Retry-After delay in seconds. Dates, duplicates and invalid values display
as unknown. The header alone cannot identify which component throttled
the request. Do not use manual retries to replace missing evidence.

1. Each scheduled start reads GitHub Actions history from the UTC date
   containing the start of its window. At 00:08 UTC this includes yesterday.
   Weekly audits still read the entire period. The earliest scheduled
   creation time in the current window wins. GitHub run ID breaks ties.
   Unknown identity, an incomplete API response, a rerun or a stale window
   cannot authorize site traffic. The runner checks the deadline before
   each request, including retries and the auth check. Manual dispatch still needs separate
   approval and contributes no scheduled coverage.
   If a complete history lacks the newly started run, the selector waits
   five seconds and then another 15 seconds before its final read. Each
   read checks the full ordering again. A rate limit, incomplete history
   or expired window stops selection. These waits apply only to GitHub
   metadata. They add no requests to the site or API and cannot recover
   a window where GitHub dropped all three starts.
2. Only the selected job may check the site. If the first event never
   arrives, a later event can run the complete probe. A failed, queued
   or late start cannot be replaced with a passing duplicate. HTTP 429
   ends the API check immediately. Keep the service state unknown until
   a newer probe verifies it. The health probe retries only transport
   failures, HTTP 408, 500, 502, 503 or 504. A redirect or a denied
   request ends that check immediately. The maximum is three attempts.
3. Use complete, unmodified GitHub history including `display_title`,
   `id`, `run_attempt`, event and timestamps. The scorer excludes later
   guarded runs named `PayableFix scheduled check v2` in the same slot.
   Preserve the title and ordering contract when editing either side.
   A green workflow whose probe was skipped does not prove availability.
   If records were deleted or the history cannot be reconciled with
   actual job steps, treat coverage as unverified and investigate.
4. Windows retains its one optional pair of public reads per missing
   window. It separates the open result from the 28 closed results,
   keeps an unresolved rate limit visible across a window boundary
   and shows the earliest possible recovery of the rolling score.
   The date assumes every remaining window passes. A local result cannot
   backfill a missed scheduled check.

Before activation, update any old Windows reader that still fetches nine
days. At 12 starts per day it could exceed the 100-run page. The new
reader starts at midnight UTC on the date of the oldest required window.
It still rejects incomplete history. The extra scheduled events consume
GitHub runner time even when the site check is skipped.

After a separately approved activation, inspect all three opportunities
and verify that only one probe runs, including a case where the first
trigger is absent. Validate the window deadline and compare the Windows
history with actual job steps. Require 28 consecutive successful closed
windows. All three opportunities depend on GitHub's scheduler and public
history. The PC still needs power and connectivity. These limits remain.

## Silent Windows history · 19 December 2026

The page shows the local mode at the last refresh. **GitHub only** means
Windows reads public run history and sends no site requests. Prior site
receipts stay visible with their original timestamps. A missing start
shows **Delayed** at the first poll three hours into an open window.
The label stays in the poll history. A delayed start cannot count as
a missed window until the window closes. A failure or an active incident
keeps priority in the headline. Unavailable history leaves coverage unknown.

The latest local gap stays visible after Windows resumes. The page
estimates missed half-hour polls from elapsed time with five minutes
of tolerance. Check Windows power events and the scheduled trigger
for the actual cause and count. The card counts only GitHub windows
that closed between these two observations. If the history is unavailable
or too short, the page marks coverage unknown. A passed window records a
successful probe at one point in time. It cannot prove continuous uptime.

Keep the PC's power settings unchanged. After waking, confirm a fresh poll
and inspect any missed windows. Windows honors a valid API Retry-After
deadline on both HTTP 429 and 503, even across a window boundary.
The limit stays at one eligible pair of requests per missing window.

Use the existing limited-user task with the reviewed five files in one
private directory outside Git. Keep `monitor_silent.py` and
`silent-template.html` beside `monitor_watch.py`, `monitor_windows.py`
and `monitor_fallback.py`. The silent entry point is
`pythonw.exe -I -S -B monitor_silent.py`. A separate task is unnecessary.
Keep the existing fallback reservations, configuration and status.
Render the last saved reading with `--render-only` without probing the site.

Open `status.html` locally. The visible page can refresh from disk after
a poll is due. It flags stale data at 45 minutes and shows intervals of
at least 45 minutes in the history. The last 336 polls stay on this PC.
Silent delivery records no human acknowledgement and sends no message.
The owner must review results. A sleeping PC cannot observe a live outage.
The most recent local site sample can predate a successful scheduled job.
Compare timestamps before acting.

### Investigate a rate limit

1. Compare the sample timestamp with the poll time. Several polls can
   display the same HTTP 429. Preserve the receipt. Check provider
   events and request metrics for the matching interval if available.
   An HTTP status alone cannot identify the limiting service.
2. After a local API 429, Windows saves the observation time, a Boolean
   indicating whether the Render origin header was present and any
   usable wait deadline in `health-wait.json`. It saves no header values,
   request identifiers or response content. Header presence does not
   establish the cause. Keep this file through updates and restarts.
3. A future [Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3)
   date or delay in seconds defers the local pair of site checks. GitHub
   history polling continues. The first eligible poll after expiry still
   needs a missing scheduled run and an unused reservation. A missing
   or invalid header leaves the single-pair limit in place. A damaged
   wait record blocks new local requests until reviewed. No state is
   shared between Windows and GitHub. Delayed triggers can still overlap.
4. Only after separate approval for a manual diagnostic, validate the
   service, database, schema floor and disabled integrations. For a
   passing check, the operator can save a private `health-confirmation.json`
   containing exactly `checked_utc` (ISO time with offset), `status`
   (200) and `validation` (`ok`). The silent page shows this as an
   operator record only when it follows the rate limit and predates
   or matches the poll. It cannot change poll results, clear an
   incident, permit retries or improve scheduled coverage. A separate
   scheduled first-attempt success is the independent recovery signal.

The GitHub reader requests gzip, limits both wire and expanded data to
two million bytes and still validates the server timestamp and complete
scheduled response. A corrupt transfer or unsupported encoding leaves
coverage unverified. Keep the next poll and any fallback separate from
official coverage. No skipped window is backfilled.

The pop-up instructions below apply only to installations using
`monitor_watch.py` as their entry point. Never start both modes together.

## Independent check for missed runs · 19 December 2026

Use `make monitor-public` to read the required week of public GitHub
metadata for the PayableFix probe on main. No token or site request is
needed. The check evaluates the latest 28 **closed** six-hour UTC windows.
A manual run cannot replace a scheduled run. A failure, incomplete run,
rerun with uncertain first outcome or late finish prevents a pass. Treat
truncated pages, stale responses, rate limits and invalid timestamps as
unverified. Exit 0 means all closed windows passed, 1 indicates gaps or
failed checks, and 2 indicates the history could not be verified.

[GitHub schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
run on the default branch and can be delayed or dropped. The secondary
workflow shares that dependency. A missing run leaves availability unknown.
The site probe allows three attempts with two 90-second waits. It checks
the actual HTTP result before reading the response and prints no health
payload. It verifies the API service, schema marker, database and integration
settings. The schema marker alone cannot validate the full database ledger.

The optional independent Windows check runs a pinned copy of
`scripts/monitor_watch.py` beside `scripts/monitor_windows.py` and
`scripts/monitor_fallback.py` in a private
local folder. Use a signed-in, limited user and Python 3.12 or newer with
Tk. Launch with `pythonw.exe -I -S -B monitor_watch.py` every 30 minutes.
Only register a task with owner approval. A computer that is asleep,
offline or signed out cannot provide continuous coverage.

* Review `status.json` for the UTC check time, latest window, weekly coverage,
  incident and delivery. A new incident displays a local alert. Acknowledging
  it silences that incident. Unread gaps and failed public checks can repeat
  after an hour. A queued or running probe that has not finished in an hour
  triggers a separate warning without sending either public request.
  Unavailable history can repeat after six hours. A gap
  discovered after wake stays active until acknowledged or aged out of the
  report, unless a newer incident takes priority.
* Use `--test-alert` to check presentation separately. Only an explicit
  acknowledgement counts as receipt. The test cannot clear a real alert.
  Run this manually in the signed-in desktop session. The centered window
  allows ten minutes. The test replaces the previous receipt with a pending
  state before opening. Check the new start time and `received: true` in
  `test-alert.json`. A dismissal, timeout or display error exits with code 2.
  No email or external message is sent.
* If the check falls silent, inspect Windows Task Scheduler, network access
  and the last status time. Investigate failures independently. Run the
  offline tests with `make test-readiness` before replacing the pinned files.
  Stop the local task in Task Scheduler to suspend polling. No change to
  the primary GitHub schedule is required.

### Optional public checks for a delayed run

The default installation reads GitHub history only. After the owner approves
both public requests and verifies that overages cannot incur charges, place
`{"public_gets": true}` in `fallback.json` beside the installed scripts.
Set it to false to stop future site checks while keeping GitHub monitoring.
Never include a credential. Keep this folder outside the repository.
Only one boolean field is accepted. Missing, oversized, malformed or
ambiguous configuration keeps site checks off. Review bandwidth billing
separately from pipeline spending. A zero build limit does not cap
[outbound bandwidth](https://render.com/docs/outbound-bandwidth).

When a complete GitHub response shows **no scheduled run** three hours into
the current six-hour UTC window, the next poll reserves one check. It sends
one GET to the public login page and one to API health. It does not follow
redirects, retry a cold start, submit credentials or save response bodies.
The checks validate the visible login copy, API service, database, schema
floor and disabled integrations. A queued, failed or completed GitHub run
prevents the fallback. Unverified GitHub history generates its own alert.

Each new observation records the result, HTTP status when available and
elapsed milliseconds separately for each endpoint. The login socket timeout
is 25 seconds. API health allows 90 seconds for a [free service to wake
up](https://render.com/docs/free). These are socket limits. The Windows
task has a four-minute execution limit. The watcher rechecks the window
before sending a request. It does not print headers, payloads or exception
messages. Existing receipts remain valid and are never replayed. An older
`unavailable` result cannot identify the original error.

| Result | Follow-up |
|---|---|
| `timeout`, `connection`, `tls`, `dns` or `protocol` | Compare the time with provider events and local connectivity. Keep certificate verification on. |
| `rate_limited` or `server_error` | Check the HTTP status and hosting events. Wait for the next check. |
| `database`, `degraded`, `service`, `schema` or `integration` | Check service configuration and dependencies with approved read-only access. A 200 response alone cannot pass. |
| `redirect`, `http_error`, `size`, `invalid_json` or `login_copy` | Check the destination, response contract and login page. Do not follow redirects or assume partial data is valid. |
| `window_closed` or `unverified` | Preserve the reservation. The API was skipped at the deadline or the receipt could not be verified. |

Use `supplemental` in `status.json` to review the last 28 closed windows.
`attempted` counts complete local receipts including `failed` checks.
`additional_success` counts successful local pairs only when the scheduled
probe was absent. `unobserved` counts missing scheduled probes without
a complete local measurement. `unverified` counts unreadable or incomplete
reservations. A later scheduled success in the same slot cannot count twice.
The current window is outside these totals. An intervening GitHub read
failure preserves the previous alert receipt. An older success discovered
late cannot clear a newer failed local check in that window.

Inspect `observations/YYYYMMDDTHHMMZ.json` for each reserved UTC slot.
Keep the record in place, including after a crash. An incomplete record is
unverified. The next poll will not repeat those requests. A failed check
raises an alert and may reflect a cold start. Review the scheduled probe
independently. Public checks omit the authentication refusal test. They
never increase GitHub's 28-window score. This PC must be awake, online and
signed in to help during a delay. Earlier gaps cannot be backfilled.

## Earlier operating notes

**Scope:** the restricted, synthetic-data-only demo. **Status:** 2026-11-23
(reconciled Phase 13 — see
`docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` §21).
Most of what follows is a *design* plus manual checks. The automated
piece — a 6-hourly GitHub Actions check — is **enabled since
2026-11-18** (see §3). Nothing here claims 24/7 coverage.

## 1. What "monitoring" means here

Three layers, in order of strength:

1. **Platform notifications (built-in, free).** GitHub, Netlify, Render,
   and Supabase can email the founder on failures. This is the first
   layer to switch on — it costs nothing and needs no code.
2. **Scheduled probing (enabled 2026-11-18).** A lightweight GitHub
   Actions workflow every 6 hours that fetches the site and the API
   health endpoint and fails loudly when either is down. It is the
   only automation in this set.
3. **Manual review (weekly).** Dashboard quota checks and the
   read-only verification scripts. Some things cannot be probed from
   outside at all (RLS, Storage privacy, ERP idempotency) and stay
   manual by design.

**Honest coverage statement.** Even with all three layers, the demo is
*not* monitored 24/7. The automated check runs 4 times a day, so an
outage can sit unnoticed for up to 6 hours; manual checks add a weekly
safety net, not a real-time one. That is acceptable for a 2-user
synthetic demo with no SLA, and it is the most the free tier supports
without a paid monitor. Do not tell a pilot user — or a future customer
— that the system is monitored around the clock.

## 2. The 11 areas

### 1. Netlify website accessibility and authentication redirects

- **Check:** `GET https://payablefix.netlify.app/` returns 200;
  `GET /login` returns 200 and contains the PayableFix wordmark and
  the tagline "AI reads and explains. Deterministic code decides.
  Humans approve." The automated check greps the tagline only; the
  wordmark is verified by the manual browser check after a web
  release (see below).
- **Redirects, honestly:** the protected-route redirect (`/invoices`
  → `/login` when signed out) happens *client-side* in JavaScript,
  so a plain HTTP check cannot see it — `GET /invoices` without a
  cookie returns the app shell (HTTP 200). The HTTP check therefore
  proves the site serves, not that the redirect works. Full redirect
  verification needs a browser and is part of the hosted smoke test
  (`docs/hosted-smoke-test.md` §C) and the production verification
  already done 2026-11-17 (protected routes PASS). Do not claim an
  HTTP probe verifies the redirect.
- **Frequency:** every automated run; manual browser check after any
  web release.

### 2. Render API health (JSON database status and schema version)

- **Check:** `GET https://payablefix.onrender.com/health` returns
  200 with `{"status":"ok","db":"up","schema_version":<at-or-past-floor>,
  "llm_provider":"none","erp_adapter":"mock"}` — floor value
  (B-05 fix, 2026-11-28): `20261125120002_set_approval_limit_revoke_anon.sql`
  (the live Gate 4 migration). The probe accepts that value and any
  later migration filename: `/health` reports `max(filename)` from
  `public.schema_migrations`, and that max never moves backward, so a
  floor is monotone-safe and a future migration cannot re-break the
  schedule (the N-15 exact-filename assertion did exactly that after
  the Gate 2 / Gate 4 migrations — B-05 interim verdict FAIL). The
  transitional `v1+v2-applied` value and the superseded
  `20261123120000…` / `20261123120001…` / `20261123120002…` values are
  all rejected by the probe: a backend reporting any of them is missing
  a migration and must fail. (History: the two-value transitional
  allowlist lived in the workflow from Gate C through the FR-40
  hotfix; N-15 narrowed it to one filename once the deploy was
  confirmed live; B-05 replaced the filename with the floor.)
- **What each field means:** `status: ok` = service up *and* database
  reachable; `degraded` = service up but database down;
  `db: up/down` = the app-role database connection;
  `schema_version` = the latest applied migration filename (B-04;
  see the B-04 note below). A value below the floor — including
  the legacy `v1-not-applied` / `v1-applied` — means the migrations did
  not all apply; treat as an incident, not a warning. **B-04: the
  live value is the latest filename recorded in
  `public.schema_migrations` (floor
  `20261125120002_set_approval_limit_revoke_anon.sql`), and the
  probe accepts that value and any later one. The transitional
  `v1+v2-applied` value is rejected by the probe — a backend
  reporting it is running pre-B-04 code and is missing migrations.
  (The older paragraph here that said "the production value today is
  still `v1+v2-applied` and the probe keeps the old value until the
  B-04 deploy lands" described the pre-Gate-4 state and is
  superseded.)** `llm_provider: none` and `erp_adapter: mock` confirm the
  demo is in its approved configuration; any other value means the
  service is running with the wrong environment.
- **Cold starts:** the free service sleeps after ~15 minutes idle.
  The first request can take minutes to wake it. Every automated
  check therefore uses **bounded retries: up to 3 attempts, 90 seconds
  apart, 60-second timeout each**. A single slow first response is
  normal; three consecutive failures is an incident. Never treat one
  slow response as an outage, and never retry without a bound.
- **Frequency:** every automated run.

### 3. Supabase project health and potential inactivity pauses

- **Check:** project status is `ACTIVE_HEALTHY` (Supabase dashboard
  or Management API `GET /v1/projects/{ref}`) **and** `/health`
  reports `db: up`. Either one alone is not enough: the project can
  be healthy while the database connection fails, and vice versa.
- **Pause behaviour:** a Free project pauses after 7 days without
  activity. Symptoms: the API returns database errors while the web
  site still loads; `/health` reports `db: down` or times out.
  Recovery is a founder dashboard action (resume the project) —
  see `INCIDENT_RUNBOOK.md` (Supabase project pause).
- **Prevention is a side effect of monitoring:** each automated check
  hits `/health`, which runs `SELECT 1` through the app role — that
  counts as database activity and keeps the 7-day clock reset, as
  long as the checks keep running. A paused monitoring workflow
  (or a long gap between checks) lets the clock run. This is a
  benefit, not a keep-alive hack: the checks exist to detect
  failure, and their activity is a by-product. No separate
  keep-alive traffic is added.
- **Frequency:** project status weekly (manual); `db: up` every
  automated run.

### 4. Database connection through the restricted application role

- **Check:** `/health` `db: up` *is* this check — the API connects
  as the restricted `ap_invoice_app` role (never as a superuser),
  so a passing health check proves the app role can connect and
  query. A failing one means the role, the password, the pooler, or
  the database is broken — the runbook separates those cases.
- **Deeper check (founder-run, monthly or after any auth/RLS
  change):** `scripts/validate-hosted-supabase.sh --check-only`
  reports migration state, FORCE RLS state, app-role grants, and the
  Auth JWKS endpoint. It is read-only. It needs the hosted
  connection string, which the founder supplies at run time; it is
  never stored in the repo. Without `--check-only` the script
  *applies* missing migrations — never run it without that flag for
  a check.
- **Never** run a database modification as a monitoring action.

### 5. Unexpected authentication failures

- **What is monitored:** the auth *path* answering, not user
  credentials. The automated check performs one deliberately failing
  login (`POST /api/v1/auth/login` with a nonexistent email and a
  wrong password) and expects **403 FORBIDDEN** with the message
  "Password login is disabled: sign in through Supabase Auth."
  The hosted API has password login disabled (sign-in goes through
  Supabase Auth), so 403 is the correct answer — it proves the auth
  path is answering *and* that the disabled-password-login
  configuration is still intact. A 500, a timeout, a 401, or a 200
  for a bogus login is an incident: the auth path is down, or the
  configuration drifted (password login re-enabled).
- **Why this is safe:** the login rate limit is 5 attempts per
  60 seconds per IP and per email. One bogus login every 6 hours is
  far below it, and it uses a nonexistent email, so no real account
  is touched and no real password is tried. Never probe with a
  pilot user's real email or password, and never automate a
  successful login.
- **What the probe does NOT do:** it writes **no hosted audit event**.
  The email is nonexistent, so C-06's `login_failed` event (candidate
  only, known accounts only) does not fire. Its only hosted side effects
  are two ephemeral Render log lines (P5,
  `docs/project/RELEASE_PROCEDURE_21PCT.md` §3.1, on
  `work/21pct-p5-release`). Do not look for the probe in `audit_events` —
  it is not there, and its absence is not a gap.
- **What is NOT monitored automatically:** whether the two pilot
  users can sign in. Only they (or the founder, with their
  cooperation) can test that, and it is part of the post-release
  smoke test, not a probe. Repeated 401s from a *valid* session
  would appear in Render logs as `ApiError 401` lines — reviewing
  them is a manual weekly step, not an alert.
- **Frequency:** every automated run (bogus-login 403 probe);
  Render log review weekly.

### 6. Database RLS and tenant-isolation verification

- **Cannot be probed from outside.** An unauthenticated HTTP check
  cannot test row-level security — that is the point of it. RLS is
  verified in three places, none of them a live probe:
  1. **CI integration tests** (`tests/integration/test_rls.py`,
     `test_rls_app_role.py`, `test_security.py`) run on every push
     to `main` and every pull request. A change that breaks
     isolation fails CI before it can merge.
  2. **Hosted verification (Phase 4/5):** cross-tenant access was
     verified live against the hosted project before the demo
     opened; the record is in `docs/phase4-report-2026-11-15.md`.
  3. **Periodic founder-run check:**
     `scripts/validate-hosted-supabase.sh --check-only` reports
     FORCE RLS state and app-role grants (monthly or after any
     auth/RLS change).
- **If isolation is ever suspected broken, it is a SEV-1 incident**
  (see `INCIDENT_RUNBOOK.md`): pause the API first, investigate
  second. Do not attempt a live cross-tenant probe with pilot
  credentials.

### 7. Audit-chain integrity

- **Check:** `scripts/verify-audit-chain.py` — read-only. It fetches
  the tenant's audit events through the Supabase Management API,
  recomputes the hash chain with the application's own domain
  functions, checks event coverage for the seeded data, and confirms
  the append-only trigger blocks UPDATE (inside a rolled-back
  transaction; no write lands). Exit 0 only when the chain is
  intact. Last run 2026-11-18: **PASS, 81 events, chain intact**.
  The hosted count has since moved to 82 audit events (Gate 4 probe,
  2026-11-27) — that is growth from live use, not a chain break; the
  script itself was last run 2026-11-18.
- **Frequency:** weekly (manual, founder-run — it needs the
  connected Supabase PAT, which lives in the secure connector, not
  in the repo). Optionally add it to the scheduled workflow later;
  that needs the PAT as a GitHub secret, which is a founder
  decision, not a default.
- **Failure is SEV-1.** A broken chain means the evidence log can
  no longer be trusted. See the runbook.

### 8. Private invoice Storage

- **Check (manual):** the bucket `invoice-originals` is private;
  files are served only through signed URLs to an authenticated,
  tenant-scoped request. Verification is the hosted smoke test's
  file round-trip (upload → download → SHA-256 match) and a
  negative check: requesting an object URL without a token must
  fail. There is no automated probe — an automated probe would
  need an object path and a token, which is credential handling
  for no benefit on a synthetic demo.
- **Frequency:** after any storage or API change (smoke test);
  otherwise the configuration does not change on its own.
- **Exposure is SEV-1.** See the runbook.

### 9. Mock ERP configuration and posting idempotency

- **Check (code + tests, not a live probe):** `erp_adapter: mock`
  in `/health` confirms the configuration on every run. Idempotency
  is enforced in code — postings are idempotent on
  `(tenant_id, idempotency_key)`, a replay returns the original,
  and re-posting with a different key is blocked (409)
  (`services/erp_posting.py`, covered by tests).
- **Never probe this live.** A posting is a financial action; the
  release checklist explicitly forbids performing one merely to
  test. The smoke test covers the posting path once per release
  with synthetic data, and that is the only live exercise it gets.
- **Frequency:** `/health` field every automated run; idempotency
  tests in CI on every push.

### 10. Netlify credits, Render free-tier usage, and Supabase quotas

- **Check (manual, weekly):** the three dashboards. There is no
  API-based quota check in the automated workflow — billing APIs
  need tokens the workflow does not have, and a weekly human look
  is proportionate for a demo that changes slowly.
  - **Netlify:** Billing → General. Current: **177.4/300 credits
    remaining** (last known; expires 2026-12-15 — the balance is NOT
    shown on the deploys page, so re-read it on the billing/usage
    page before any publish). Each production publish costs a flat
    15 credits. Watch the balance before any release
    (`RELEASE_CHECKLIST.md`). At 0, all sites pause until the next
    cycle.
  - **Render:** service usage. Current: **4.33/750 free hours, as of
    Nov 17 — not re-checked since; confirm in the dashboard at the
    weekly check** (see `COLD_START_AND_RESOURCE_LIMITS.md`).
    Watch instance-hours (a second always-on service would not
    fit) and 5 GB bandwidth.
  - **Supabase:** project usage. Database is kilobytes against a
    500 MB limit; storage 1 GB; egress 5 GB; 50k monthly active
    users. Watch the 7-day inactivity pause (§3 above), not the
    size limits.
- **Unexpected consumption is an incident** (see the runbook):
  a sudden credit drop means a publish happened that nobody
  approved, or a deploy loop. The 15.2-credit drop of Nov 17 was
  investigated and explained (the release publish itself, 15
  credits, plus ~0.2 fractional use) — see
  `docs/ui-redesign/follow-up-findings-2026-11-17.md`.

### 11. GitHub CI failures and deployment status

- **Check (built-in):** GitHub notifies on failed workflow runs;
  Netlify and Render notify on deploy success/failure. These are
  the first alerts to confirm (see §5). The automated monitoring
  workflow is itself a GitHub Actions workflow, so its failures
  surface through the same channel.
- **Manual check:** `gh run list --branch main --limit 5` shows
  the last runs; the post-merge CI run on the RC-3 release
  (44939877740, 2026-11-22) is all 5 jobs success. A red run on `main`
  blocks the next release until it is fixed (`RELEASE_CHECKLIST.md`).
- **Deploy status:** Netlify deploys page (latest published deploy
  must be the known-good `f6487d4`); Render deploys page (latest live
  deploy must be `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`).
  Any other live deploy means something published that was not
  the approved release. Note: the `db3fd9a` Netlify auto-build
  CANCELED (build completed, deploy phase skipped) — there is no
  completed `db3fd9a` deploy and no preview URL for it; Gate 5 needs
  a manual build/retry (see `RELEASE_CHECKLIST.md` §6).

## 3. Scheduled check (enabled 2026-11-18)

A GitHub Actions workflow at `.github/workflows/monitoring.yml`,
enabled by founder approval on 2026-11-18 (PR #2, merge commit
`bba191c`, first manual run `44229618098` PASS; full record in
`PLAN.md`). The earlier draft lived at
`docs/operations/proposed-monitoring-workflow.yml`; it was moved,
not copied, so there is only one copy.

- **Schedule:** every 6 hours, off the hour (`17 */6 * * *` UTC —
  00:17, 06:17, 12:17, 18:17 UTC; 05:17, 11:17, 17:17, 23:17 PKT),
  plus manual dispatch. GitHub runs the schedule best-effort —
  scheduled runs fire late or not at all. Measured adherence is
  logged in `MONITORING_SCHEDULE_LOG.md` (B-05): baseline
  2026-11-18 → 2026-11-22 is 9 of 16 slots covered (56%), 7
  missed, delays 8–343 min (median 62 min). **Interim verdict
  (2026-11-27 ~17:44 UTC): FAIL** — 10 of 20 decided slots covered
  (50.0%), 10 missed; of the covered slots, 4 succeeded and 6 failed
  (all 6 failures are the stale schema assertion, fixed on `main` by
  the monitoring floor change in `db3fd9a`). Zero successful probes
  since 2026-11-24 09:57 UTC. The 1-week observation window runs
  2026-11-22 → 2026-11-29; the final 28-slot verdict is owed after
  the window completes 2026-11-29 17:17 PKT. The remedy is D-11,
  founder-owned.
- **Permissions** are read-only. The selection job checks out the scorer
  without persisting credentials. It requests Actions read access for
  the [workflow history API](https://docs.github.com/en/rest/actions/workflow-runs).
  Only the selection step receives the temporary job token in its environment.
  It refuses redirects. The public desktop check uses no credential.
  Review the HTTP status or error type if selection fails. A 403 can have
  several causes. Leave the window unverified until there is evidence.
- **Overlap:** `concurrency: group: monitoring-probe,
  cancel-in-progress: false` — a new scheduled run waits for a
  running one instead of overlapping it.
- **What it does (read-only):** fetches the Netlify site and `/login`
  (expects 200 + wordmark/tagline), fetches `/health` with bounded
  retries for cold starts (3 attempts, 90 s apart, 60 s timeouts),
  checks the `status`/`db`/`schema_version`/`llm_provider`/
  `erp_adapter` fields, performs one bogus-login probe expecting
  **403 FORBIDDEN** ("Password login is disabled" — the hosted API
  has password login disabled; see §2 item 5), and fails the run
  (non-zero exit) on any failure. It logs only URLs, status codes,
  and the health JSON — never credentials, tokens, or response
  bodies. Overall job timeout: 15 minutes.
- **Estimated usage:**
  - GitHub Actions: ~2 minutes per run × 4 runs/day × 30 days ≈
    **240 minutes/month**. CI on `main` adds roughly 80–190
    minutes/month (41 runs in November, most failing fast during
    the CI-red period). Total stays well under the published free
    allowance of 2,000 minutes/month for private repositories.
    Remaining free usage was confirmed on the billing page before
    activation (see `PLAN.md` for the figure).
  - Render: each run wakes the sleeping service; a wake keeps it up
    ~15 minutes, so ~4 wakes/day ≈ **30 instance-hours/month**
    of the 750-hour allowance. Negligible.
  - Supabase: each run issues a handful of reads (`SELECT 1` via
    `/health`); this also resets the 7-day inactivity clock
    (§2 item 3).
  - Netlify: 4 small page fetches per run ≈ 480 requests/month
    against a 10k-requests-per-2-credits allowance. Negligible.
  - **Cost: $0.** No new service, no paid monitor, no extra
    subscription.
- **Alert behaviour:** a failed run sends GitHub's built-in failure
  notification email to the founder's GitHub notification email
  (verified before activation — see §5 and `PLAN.md`). There is no
  paging, no SMS, no on-call rotation. The run's log names the
  failing check and the observed status, so the founder can open
  the runbook at the right section. A single failure caused by a
  Render cold start that clears on retry does not fail the run
  (bounded retries); three consecutive failures do.
- **Security implications:** the workflow needs no secret and no
  credential — it only fetches public URLs and performs one bogus
  login with a nonexistent email. It cannot read, modify, or delete
  anything. It does not log in as a pilot user and never touches
  production data. The only information it sends anywhere is the
  request itself.
- **Rollback plan:** disable it in one step — see §7. No dashboard
  change, no data change, no deploy. The manual checks in §4
  continue unchanged.
- **What it deliberately does not do:** no keep-alive pings beyond
  the checks themselves; no database writes; no logins with real
  credentials; no RLS/Storage/ERP probing (those stay manual, §2
  items 6, 8, 9); no auto-remediation of any kind.

## 7. How to disable monitoring immediately

No code change and no deploy are needed. Any of these stops the
scheduled runs at once (a run already in progress finishes):

1. **GitHub Actions UI (fastest):** open the repo →
   **Actions** → **"Monitoring (6-hourly probe)"** in the left
   sidebar → click **"..."** (top right) → **"Disable workflow"**.
   Scheduled runs stop immediately; manual runs are also blocked
   until it is re-enabled from the same menu.
2. **Delete the workflow file:** remove
   `.github/workflows/monitoring.yml` from `main` (a PR or a direct
   commit). The next push stops future scheduled runs.
3. **If GitHub itself is unreachable:** the checks simply do not
   run; nothing else depends on them. Fall back to the manual
   checks in §4 until access is restored.

To re-enable after disabling via the UI, use the same menu
("Enable workflow"). Disabling monitoring does not change the
application, the demo, or any billing — it only stops the probes.

## 4. Manual checks (weekly, ~15 minutes)

1. Open the three dashboards; record Netlify credits, Render hours,
   Supabase usage in the weekly note (a line in `PLAN.md` is enough).
2. `curl https://payablefix.onrender.com/health` — confirm `ok` /
   `up` / `schema_version` at or past the floor
   (`20261125120002_set_approval_limit_revoke_anon.sql` — B-05 replaced
   the N-15 exact filename with a floor; anything below it fails it) / `mock`.
3. `curl https://payablefix.netlify.app/login` — confirm 200.
4. Run `scripts/verify-audit-chain.py` — confirm PASS.
5. `gh run list --branch main --limit 5` — confirm green.
6. Skim Render logs for repeated 401/500 lines (unexpected auth
   failures, §2 item 5).
7. Confirm the live deploys are still the known-good ones (§2 item 11).

## 5. Built-in notifications to confirm (founder action)

These are dashboard settings, not code. Confirm each is on; the agent
cannot confirm them from here.

- **GitHub (verified 2026-11-18):** email notifications for failed
  workflow runs are on — Settings → Notifications, System →
  Actions: "Notify me: on GitHub, Email. (Failed workflows only)",
  notification email abdullahmughal1749@gmail.com. Scheduled-run
  failure mail goes to the workflow's creator (riphahsahiwal — the
  account that merged it), not to every watcher; the repo's watch
  state ("Participating" only) does not block it. GitHub disables
  scheduled workflows after 60 days without repository activity;
  any push re-enables the schedule.
- **Netlify:** deploy notifications for the `payablefix` site
  (Site settings → Notifications) — success and failure.
- **Render:** deploy and service notifications for the `payablefix`
  service (Account → Notifications, or the service's notification
  settings) — failed deploys and service suspension.
- **Supabase:** project notifications for the `ap-invoice-pilot`
  project — inactivity-pause warnings and usage alerts. Confirm the
  notification email is one the founder reads.

If any of these cannot be enabled on the free tier, record that here
rather than assuming it — the runbook's response times assume the
founder is told by email when something fails.

## 6. What monitoring does not cover

- Real-user login success (only pilot users can test it).
- RLS, Storage privacy, and ERP idempotency live (code + tests +
  periodic manual checks only).
- Log aggregation, error-rate alerting, or performance trending.
- Anything between the 6-hourly probes.
- Recovery itself (see `RECOVERY.md` — capability NOT VERIFIED).

## Stage A review changes, pending activation

The branch requests starts at minutes 17, 37 and 57 of UTC hours 00, 06, 12 and 18. This keeps three opportunities per window and leaves 140 minutes between the last requested start and the desktop handoff. GitHub can still delay or drop runs. Only a change to the default branch can activate these times.

The proposed Windows watcher allows its existing one-time supplemental check after a failed first attempt of the guarded main workflow created at or after the three-hour cutoff. At that point the enforced deadline prevents scheduled requests. An earlier start, retry, incomplete record or unknown workflow cannot claim this exception. Local records and the request reservation remain in force. A supplemental success never changes the scheduled result. Keep HTTP 429 visible and respect Retry-After. No local installation occurs on branch push.
