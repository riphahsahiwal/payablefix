# PayableFix hosted verification report (2026-11-16, ~11:35 PKT)

**UPDATE 12:00 PKT — the database connection is FIXED.**
The direct host is not reachable from Render (the saved
value was proven exact and the password proven correct,
yet the app could not connect). The connection was
switched to the Supabase pooler with the app role, and it
is verified live: `/health` reads database "up" and the
database shows live `ap_invoice_app` sessions. The
superuser connection is gone and row security holds.
Details in §10. Everything else in this report still
stands. The pilot is still NOT OPEN — the smoke test and
the backup drill are still to run.

**Pilot: NOT OPEN. One fault blocks everything else.**
The API is deployed and answers, but it has never
connected to the database. The database itself is healthy,
the website is configured, and both pilot users exist.
Until the database connection is fixed, the smoke test
cannot run and the pilot cannot open.

## Short version

The founder pasted the Render secrets and created the two
Supabase users. The API redeployed at 11:21 and starts
cleanly, and its billing is $0. But its health check says
the database is down. The check found the app has never
connected — zero sessions — while the database is up, the
app role exists and can log in. So the connection string
as pasted is wrong, most likely the wrong password. The
fix is on the founder's side (reset the app-role password
in the Supabase SQL editor, re-paste the connection
string, redeploy). The exposed token is revoked — the
founder confirmed it. The two users are labelled (clerk
and approver), the membership file is prepared and
pre-checked, and it waits only on the founder confirming
the PKR 500,000 approver limit. The smoke test is mostly
not run. The backup drill is not run. Cost is $0.

## 1. Render API — deployed, not healthy

- **Service:** `payablefix`, Free, Oregon, Auto-Deploy
  Off, health check `/health`,
  `https://payablefix.onrender.com`.
- **Live deploy:** `dep-dbta1q3bc2fs73digetg`, commit
  `26e7d20`, "Deploy succeeded | Live", 11:21:28 AM,
  manually deployed by the founder from the dashboard.
  It is the post-secrets deploy: the earlier deploy
  failed at startup for the missing service key, while
  this one starts cleanly with no settings error.
- **Health (checked 11:22 and 11:31):**
  `{"status":"degraded","service":"ap-invoice-api",
  "llm_provider":"none","erp_adapter":"mock",
  "db":"down","schema_version":"v1-not-applied"}`.
  HTTP 200 in about a second.
- **Logs (11:21–11:26, read-only):** no database error
  appears anywhere in the last 24 hours. The health
  check catches its own failure silently, so the cause
  never reaches the logs. The only errors are the old
  02:48 deploy (missing service key) and 404s for `/`
  and `/.well-known/poppy.json` (probes, not the app).
  The instance failed twice on Render's own health
  check timing out after 5 seconds (11:24, 11:26) and
  recovered — consistent with the free tier's slow cold
  start, not a separate fault.
- **Correction:** an earlier browser read showed the
  service's repo as `ashfaq-ahmed-muhammad/ap-invoice-api`.
  That repository does not exist (GitHub returns 404).
  The deployed commit `26e7d20` is verified on
  `riphahsahiwal/payablefix` with its exact message.
  The service runs our code from our repo; the repo
  name in that read was a misread.
- **Environment:** 11 keys present, including
  `DATABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and
  `CORS_ORIGINS`. Values are masked in the dashboard
  and were not viewed.

## 2. Database connection — the blocking fault

Evidence, in order:

- The database is up. The readiness check passes every
  item (see §6), and a direct count returns 22 invoices.
- The app role `ap_invoice_app` exists, can log in, is
  not a superuser, cannot bypass row security, and has
  no connection limit.
- **The app has never connected.** A live session check
  returns zero sessions for `ap_invoice_app`. The
  connection fails before or at authentication, and it
  fails fast (the health check answers in ~1 second),
  which points at the credentials or the host in the
  connection string, not a network timeout.
- The most likely cause is the wrong password: the
  database (postgres) password used for the app-role
  user. The app-role password lives in a file the
  founder cannot read, so whatever he pasted came from
  elsewhere.

**Fix (founder-side; do not send the password in chat):**

1. In the Supabase dashboard, open the SQL editor and
   run:
   `ALTER ROLE ap_invoice_app WITH PASSWORD
   'a-new-password-you-choose';`
2. In Render, open the `payablefix` service >
   Environment, and set `DATABASE_URL` to exactly:
   `postgresql://ap_invoice_app:<that-new-password>
   @db.aizmwpvdherbyuznpzur.supabase.co:5432/postgres`
   (user `ap_invoice_app`, not `postgres`; direct host,
   not the pooler).
3. Save it — the service redeploys. The health check
   should then read `"db":"up"` and
   `"schema_version":"v1+v2-applied"`.

**Service key:** the app boots past the settings check
that requires the key, and the same key was used
successfully for the Auth Admin API (the user listing
in §6). That proves the key is valid for Auth. Whether
it works for file storage is proven only by the upload
step of the smoke test, which is blocked until the
database is up.

## 3. Exposed token — revoked

The founder confirmed at 11:26 PKT that the token
pasted in chat on 2026-11-15 is revoked. That is his
word from the dashboard, not an independent check from
here — the token list is only visible in the dashboard,
and this machine never stored the exposed value, so it
cannot test it. The replacement credential works
(verified live in every readiness check). Pilot access
is no longer blocked on rotation.

## 4. Pilot accounts — prepared, not applied

- **Clerk:** abdullahshafique9d16363@gmail.com
  (Auth user `fec72fec-...`, created 06:00 UTC,
  confirmed and signed in 06:04 UTC).
- **Approver:** abdullahshafique2019@gmail.com
  (Auth user `6df25251-...`, created 05:59 UTC,
  confirmed and signed in 06:03 UTC).
- Both users exist in `auth.users`, the tenant
  "PayableFix Pilot" (`11111111-...`) exists, and
  neither user has a membership yet. All three facts
  were checked directly against the hosted database.
- The filled membership file is prepared
  (`_bootstrap-logs/tmp/pilot-users-filled.sql`, not
  committed) and pre-checked: clerk gets `ap_clerk`
  with a NULL limit, approver gets `approver` with
  `500000`. The template's admin block was removed —
  the pilot has two users and no admin Auth user
  exists, so the block would have raised and failed
  the whole transaction.
- **NOT applied.** The founder's order requires his
  confirmation of the PKR 500,000 approver limit
  before it runs. That confirmation is still owed.

## 5. Supabase — verified

Re-checked fresh this morning (readiness script, audit
chain script, bucket list, Auth Admin API):

- Project `ap-invoice-pilot`, ACTIVE_HEALTHY,
  Singapore, Free plan. 6 migrations applied, auth
  stub excluded. Forced row security on 20 tables.
  Delete rights exactly the three allowed tables.
  Counts 22 invoices / 66 audit events / 0 memberships
  / 21 vendors. JWKS returns ES256 keys.
- **Audit chain: PASS.** 66 events, coverage complete,
  append-only trigger verified.
- **Bucket `invoice-originals`: private.**
- **Auth:** the two users above are the only Auth
  users in the project.

## 6. Smoke test — mostly NOT RUN

What was checked without pilot users:

- `/health` — answers, degraded (see §1).
- Unauthenticated API call (`GET /api/v1/invoices`,
  no token) — **401** with a clean JSON error
  (`UNAUTHENTICATED`, "Missing bearer token"), no
  data leaked.
- Website sign-in page — renders the pilot sign-in
  text (verified 03:00; no change since).
- JWKS — ES256 keys returned.

What is **not run** (blocked): login, logout, session
persistence, protected routes as a signed-in user,
role-based access, tenant isolation through the API,
invoice upload and download, exception detection,
approval and segregation of duties, ERP mock posting
and idempotency, audit verification through the API,
and error handling. Every one of these needs a running
API with a live database, and most need the two
memberships. The local test battery (API 252 passed,
web 45, E2E 32) is green on this code, but that is
local proof, not hosted proof, and is not presented
as such.

## 7. Backup — guide ready, drill NOT RUN

The drill has not run. It needs a database dump, and
this machine cannot take one: direct Postgres
connections from here are blocked by the egress proxy
(verified in Phase 4), and the Render free tier offers
no shell or one-off job to run the dump from.

**First backup — founder's steps:**

1. From a machine that can reach the database (your
   own machine), run:
   `pg_dump -h db.aizmwpvdherbyuznpzur.supabase.co
   -p 5432 -U postgres -d postgres -Fc -W
   -f payablefix-pilot-2026-11-16.dump`
   (`-W` prompts for the database password; do not put
   it in the command.) If you no longer have the
   database password, reset it first in the Supabase
   dashboard (Database settings > Reset database
   password).
2. Copy the file bucket the same day (dashboard
   download, or the Storage API list-and-download with
   the service key). Record the object count and a
   SHA-256 spot check.
3. Record the date, filename, size, and row counts
   (invoices 22, audit events 66 as of today).

**Restore drill (agent-side, once the dump exists):**
a scratch project fits the free limit — the
organisation holds 1 of 2 allowed projects. The dump
is restored into the scratch project (never over the
pilot), then row counts and the audit-chain script are
run against it and the time is recorded as the real
recovery time. Until the first dump exists, there is
no recovery point; re-seeding is the only fallback,
and it loses every pilot decision since seeding.

## 8. Free plans and charges — $0, verified

| Service | Plan | Verified |
|---|---|---|
| Render, PayableFix workspace | Hobby (Free) | 0.12/750 hours, $0.00 unbilled, $0.00 projected for November; bandwidth 9 MB / 5 GB; 1/25 services; card on file (founder-added) |
| Netlify `payablefix` | Free | Published deploy main@`176f166` (03:00); 255/300 credits remain (45.1 used); site still Private |
| Supabase `ap-invoice-pilot` | Free | Plan Free via the Management API; 1 of 2 project slots used |
| **Total** | | **$0/month** |

No paid plan, add-on, or upgrade was activated. No new
charges on any service. The card on file in the
PayableFix workspace weakens the "nothing can bill"
guarantee (an overage could bill instead of
suspending); pilot traffic is kilobytes, so no overage
is expected.

## 9. Remaining blockers and decisions

**Founder:**

1. **Fix `DATABASE_URL`** (§2): reset the app-role
   password in the SQL editor, re-paste the connection
   string, let it redeploy. Everything after this is
   blocked on this step.
2. **Confirm the PKR 500,000 approver limit.** The
   memberships are prepared and pre-checked; they run
   the moment you confirm.
3. **Take the first manual database dump** (§7) and
   copy the file bucket the same day.

**Agent, once the above are done:**

4. Re-check `/health` (expect `db: up`,
   `v1+v2-applied`) and the live sessions as
   `ap_invoice_app`.
5. Apply the two memberships and verify one row per
   user, approver limit 500000.
6. Run the full hosted smoke test (§6) and record
   every result.
7. Run the restore drill into a scratch project,
   timed, and record the real recovery time.
8. Issue the final report. The pilot opens only when
   every critical check passes and the founder
   approves the results.

## 10. Update 12:00 PKT — database connection FIXED

What happened after §2 was written:

- The founder delegated full execution ("do all things
  by yourself, i trust on you") and pasted a second
  postgres pooler URL with a different password in
  chat. Neither pasted password is used — both are
  treated as exposed.
- The agent rotated both credentials itself through the
  Supabase Management API: the app-role password
  (ALTER ROLE, HTTP 201) and the database password
  (PATCH, HTTP 200). The new values live only in
  mode-600 files on this machine
  (`~/workspace/ap-invoice-pilot-app-role-pw.txt`,
  `~/workspace/ap-invoice-pilot-db-pw.txt`); they were
  never printed in chat, never stored in memory, and
  never put in the repo.
- The first corrected value (direct host, app role)
  was saved in Render and deployed
  (dep-dbtac3l6e07s73bt3an0, c767438, succeeded), but
  the health check still read database down and zero
  `ap_invoice_app` sessions appeared. A SCRAM-SHA-256
  check proved the database side correct — the stored
  hash matches the fresh password — so the saved value
  was first suspected mistyped. The password was
  shortened to 16 characters and re-set (SCRAM match
  confirmed).
- The value was then set twice more (deploys
  dep-dbtaedjbc2fs73djf0b0 11:48 and dep-dbtagdm1egvs73fthqd0
  11:52, both succeeded) and verified character by
  character, including revealing the saved secret — it
  matches exactly, and the password matches the
  database. The app code is a plain
  `psycopg.connect(settings.database_url)` and the
  health check fails fast (no hang). Conclusion: the
  DIRECT host (`db.<ref>.supabase.co:5432`) is not
  reachable from Render, while the pooler host is
  proven reachable (the app connected through it as
  postgres).
- **Fix applied:** DATABASE_URL switched to the pooler
  form with the app role —
  `postgresql://ap_invoice_app.<ref>:<password>
  @aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres`
  (port 5432 = session mode; the `<user>.<ref>` form
  is required by the pooler). No password change.
  Deploy `dep-dbtainbm8hqs73abmdog` (commit `c767438`,
  11:57, succeeded, 23.3s).
- **Verified live (12:00, re-checked 12:04):**
  `/health` reads `{"status":"ok","db":"up",
  "schema_version":"v1+v2-applied"}`; the database
  shows live `ap_invoice_app` sessions through the
  pooler (6/6 polls at 12:00; 2 sessions at 12:04);
  the only `postgres` session is Supabase's internal
  pg_net worker. The superuser connection is gone and
  row security holds.

§2's founder-side fix steps are superseded — the fix
was done by the agent under the founder's delegation.
What remains is §9 items 2 (confirm the PKR 500,000
approver limit), 3 (first manual dump), 4–8 (re-check,
memberships, smoke test, restore drill, final report).

## Appendix — evidence

- API: `https://payablefix.onrender.com` (live deploy
  `dep-dbta1q3bc2fs73digetg`, commit `26e7d20`).
- Website: `https://payablefix.netlify.app`
  (published `176f166`, Private).
- Database/Auth/Storage:
  `https://aizmwpvdherbyuznpzur.supabase.co`.
- Code: `https://github.com/riphahsahiwal/payablefix`
  (private, main, HEAD `26e7d20`).
- Sources: `docs/PROGRESS.md` (stage log),
  `docs/hosted-smoke-test.md` (the pending
  verification), `docs/pilot-backup-restore.md`
  (backup procedure), `scripts/pilot-users.template.sql`
  (membership template), the prepared filled file in
  `_bootstrap-logs/tmp/pilot-users-filled.sql`.
