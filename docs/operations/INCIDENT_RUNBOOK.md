# PayableFix — Incident runbook

**Scope:** the restricted, synthetic-data-only demo. **Status:** 2026-11-23
(reconciled Phase 13 — deploy IDs corrected to the RC-3 known-good; see
`docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` §21).
Read the severity first, then the incident. Every response starts the
same way: **stop the harm, preserve the evidence, tell the founder**.
Nothing here authorises a destructive recovery action — deletion,
database writes to "fix" data, and restores are founder-only decisions.

**Verification after an incident:** re-opening uses the corrected release
smoke (`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.2, P5) — read-only
plus the founder's own sign-in and the disclosed bogus-login probe. Do
NOT run `docs/hosted-smoke-test.md` §B and §C wholesale as reopening
verification: §B contains uploads (B4/B5/B6) and a live decision (B8),
which are state-changing and prohibited by the financial-action hold.
Those items belong to pilot validation, a separate founder-authorized
activity.

## 0. How to use this runbook

1. **Identify:** what is the symptom, and which check caught it?
   Write down the time, the URL, the exact error or status, and the
   request ID if the app returned one (every error envelope carries
   a `request_id` — quote it; it is how a failure is traced in the
   Render logs).
2. **Contain:** stop the harm from spreading. For the demo this
   usually means pausing the API or unpublishing the site (see
   "Taking the demo offline fast" below). Containment never deletes
   anything.
3. **Tell the founder:** what happened, what you did, and what is
   still unknown. Pilot users tell the founder exactly what they did
   and what they saw; they do not diagnose and they do not retry a
   payment or posting more than once.
4. **Investigate:** use the checks in `MONITORING.md` and the logs.
   Never log credentials, tokens, invoice contents, or personal data
   while investigating.
5. **Resolve:** fix the cause, re-run the corrected release smoke (see
   the note at the top of this runbook), and only then reopen the demo.
   Record what happened in `PLAN.md` so the next incident starts from a
   fact, not a memory.

**Taking the demo offline fast** (containment, founder or agent on
founder instruction only):

1. **API:** in the Render dashboard, suspend the `payablefix`
   service. Browser calls then fail closed; no upload, decision, or
   posting can happen while it is suspended.
2. **Web:** in the Netlify dashboard, unpublish the `payablefix`
   site. The login page stops answering.
3. Tell the pilot users the demo is paused and why, in plain
   language. Do not leave them guessing whether their last action
   went through.
4. Do not delete anything. Pausing preserves the evidence (logs,
   audit events, the database) for the investigation. Deletion is a
   separate, founder-only decision.

## Severity levels

| Level | Meaning | Examples | Response |
|---|---|---|---|
| **SEV-1 Critical** | Trust or safety is broken, or data may be exposed or lost. Demo stays closed until resolved and verified. | Tenant-isolation failure; audit-chain failure; private file-access exposure; database connection down with data at risk; Supabase project deleted | Contain immediately (pause API/site). Founder decides every next step. No recovery action without his approval. |
| **SEV-2 Major** | The demo is unusable, but trust is intact. | Application unavailable; authentication outage; failed deployment that is now live; Supabase project paused | Contain if the cause is unknown. Founder-led fix; smoke test before reopening. |
| **SEV-3 Minor** | Degraded or confusing, but the demo works and data is safe. | Incorrect approval permissions on one exception; unexpected billing/consumption; a failed deploy that never went live | Diagnose, fix in the normal release flow, verify. Demo can stay open unless the founder says otherwise. |
| **SEV-4 Low** | Cosmetic or informational. | A single slow cold start; a stale dashboard number; a docs error | Record it; fix with the next justified change. |

Security, tenant-isolation, and audit-integrity failures are always
SEV-1. When in doubt between two levels, take the higher one.

## 1. Application unavailable (SEV-2)

**Symptoms:** the site or the API does not answer; `/health` times out
or returns 5xx; pilot users see connection errors.

**Identify:**
- `curl https://payablefix.netlify.app/login` — 200 means the site
  serves; anything else is the site.
- `curl https://payablefix.onrender.com/health` — with bounded
  retries (3 attempts, 90 s apart). One slow first response is a
  cold start (free services sleep after ~15 min idle), not an outage.
- Check the Netlify deploys page: is the published deploy still
  `f6487d4`? Check the Render deploys page: is the live deploy
  still `dep-dc4r94lg1s2s73fheccg`? A different live deploy means
  something published that was not the approved release.

**Contain:** if the cause is unknown and the app is serving errors,
pause the API (Render suspend) so no partial action can land.

**Investigate:** Render logs (service → Logs) for the time of the
first failure; look for startup errors, out-of-memory kills (512 MB
limit), or database connection errors. Check Supabase project status
(`ACTIVE_HEALTHY`?) — a paused project looks like an API outage.

**Resolve:** the fix depends on the cause — redeploy the known-good
deploy (see "Rollback" below), resume the Supabase project, or fix
the code and release through `RELEASE_CHECKLIST.md`. Re-run the
hosted smoke test §B and §C before reopening.

## 2. Database connection down (SEV-1 if data is at risk, else SEV-2)

**Symptoms:** `/health` reports `db: down` or `status: degraded`;
the API returns database errors; the site loads but every action
fails.

**Identify:** distinguish the three causes before acting:
- **Supabase paused:** project status is not `ACTIVE_HEALTHY`
  (see §10).
- **Wrong credentials or role:** the app role `ap_invoice_app`
  cannot connect (password rotated, pooler down, grants changed).
  The health check is the evidence — it connects as that role.
- **Database itself down:** Supabase status page / project status
  shows an outage.

**Contain:** pause the API. A database that cannot be written to
must not accept uploads or decisions that cannot be recorded —
every state change must write its audit event in the same
transaction, and a half-recorded action is worse than a refused one.

**Investigate:** Render logs for connection errors; Supabase
dashboard for project status and database health; confirm no
migration or grant changed recently (`git log` on
`supabase/migrations/`).

**Resolve:** founder action only — resume the project, restore the
credential through the secure route, or wait out a Supabase outage.
Do **not** "fix" the database by writing to it, and do **not** run
`scripts/validate-hosted-supabase.sh` without `--check-only` unless
the founder explicitly approves a migration repair. Re-run the
smoke test before reopening.

## 3. Authentication outage (SEV-2)

**Symptoms:** pilot users cannot sign in with known-good passwords;
login returns 500s or timeouts; or the opposite — a bogus login
returns 200 or 401 (password login is disabled on the hosted API, so
any success or 401 means the configuration changed, which is SEV-1).

**Identify:**
- The monitoring probe (one bogus login expecting **403 FORBIDDEN**,
  "Password login is disabled") distinguishes the cases: 403 =
  auth path answering with the correct configuration; 500/timeout
  = auth or database down; 200 or 401 for a bogus login =
  configuration drift (password login re-enabled or auth path
  changed) — SEV-1, contain immediately.
- Check `/health` (`db: up`?) — most auth failures are database
  failures wearing an auth costume.
- Check the login rate limiter: 5 attempts per 60 s per IP/email.
  A user who retried a wrong password 5 times is locked out for a
  minute, not broken. Wait 60 s and try once.

**Contain:** if verification is broken (bogus login succeeds), pause
the API at once. If users simply cannot sign in, containment is
usually unnecessary — nothing harmful can happen while nobody can
get in.

**Investigate:** Render logs for `ApiError` lines around the login
attempts (quote the `request_id`); Supabase Auth status (JWKS
endpoint reachable? — `scripts/validate-hosted-supabase.sh
--check-only` reports it); confirm no Auth configuration changed.

**Resolve:** founder action — password reset in the Supabase
dashboard for a forgotten password (never share passwords in chat);
resume the project if paused; fix the code and release if the bug
is in the app. Verify with the smoke test §C login checklist before
reopening. **Never** disable authentication, weaken the rate limit,
or create a bypass account to "fix" an outage.

## 4. Tenant-isolation failure (SEV-1)

**Symptoms:** a user sees another tenant's invoices, exceptions, or
files; a cross-tenant request returns 200 instead of 403/404; CI
reports an RLS test failure.

**Identify:** note exactly what was seen, by whom, and which
request (URL, time, `request_id`). Do not repeat the probe to "be
sure" — one sighting is enough to act.

**Contain immediately:** pause the API (Render suspend). Do not
wait for confirmation. Isolation is the control the whole demo
rests on; while it is in doubt, nothing may be served.

**Investigate (founder-led):** which table, which policy, what
changed. Check `git log` for recent changes to
`supabase/migrations/`, `apps/api/src/ap_invoice/api/`, and the
RLS tests. Run the RLS integration tests locally
(`apps/api/tests/integration/test_rls.py`,
`test_rls_app_role.py`) — they must pass before anything reopens.
If the hosted database itself is suspect, the founder runs
`scripts/validate-hosted-supabase.sh --check-only` (FORCE RLS
state, app-role grants).

**Resolve:** fix the policy or the code, pass CI, release through
`RELEASE_CHECKLIST.md`, re-run the hosted isolation verification
(Phase 4 procedure) and the smoke test. Record the incident and
the fix. A tenant-isolation failure is never "fixed" by deleting
the data that proved it.

## 5. Audit-chain failure (SEV-1)

**Symptoms:** `scripts/verify-audit-chain.py` exits non-zero; the
chain does not recompute; `POST /api/v1/audit/verify` reports a
mismatch; the append-only trigger no longer blocks UPDATE.

**Identify:** run the verification script and keep its full output.
Note which event (if any) fails and whether the failure is a hash
mismatch (tampering or a bug in the hash path) or a coverage gap
(an event missing for a known invoice/exception).

**Contain:** pause the API. A broken chain means the evidence log
cannot be trusted; no further decisions should be recorded until
the cause is known.

**Investigate (founder-led):** was there a migration, a code change
to `domain/audit.py`, or a manual database write? The audit table
is append-only by trigger — a successful UPDATE or DELETE is
itself evidence of a trigger failure. Check `git log` for the
audit code and migrations. Do not "repair" the chain by editing
audit rows — that destroys the evidence.

**Resolve:** only the founder decides. The usual outcome is to fix
the code that broke the hash path, verify the chain from the
earliest event forward, and record the incident. If the chain
cannot be verified, the demo stays closed and the recovery options
in `RECOVERY.md` apply. The only hosted backup is the single 2026-11-25
one, already stale — there is no restore to fall back on (see
`RECOVERY.md` — capability NOT VERIFIED).

## 6. Private file-access exposure (SEV-1)

**Symptoms:** an invoice file opens without sign-in; a bucket
object URL works for an unauthenticated request; a file is
reachable from another tenant.

**Identify:** note the exact URL, who accessed it, and whether a
token was present. Do not share the URL further and do not test
it from additional accounts.

**Contain immediately:** pause the API (file serving goes through
it) and, if the exposure is via a direct storage URL, tell the
founder so the object can be handled in the Supabase dashboard.
Do not delete the object until the investigation is done — it is
evidence.

**Investigate (founder-led):** which object, which bucket policy,
what changed. The bucket `invoice-originals` is private by
design; exposure means a policy, a signed-URL leak, or a code
path serving files without an auth check. Check `git log` for
`apps/api/src/ap_invoice/storage.py` and the download endpoint.

**Resolve:** fix the serving path or the policy, verify with the
smoke test file round-trip plus the negative check (object URL
without a token must fail), and record the incident. If a real
document was exposed, that changes the severity and the
notification duty — for this synthetic demo, the exposure is of
test data, but the same procedure applies.

## 7. Incorrect approval permissions (SEV-3, SEV-1 if exploited)

**Symptoms:** a clerk can open a decision control; an approver can
decide an exception on an invoice he uploaded (SoD bypass); an
approver can decide above the PKR 500,000 limit; a decision is
recorded that should have been blocked.

**Identify:** note the user, the invoice, the exception, and what
the UI allowed. Check whether a decision was actually recorded
(audit events) or only displayed (a UI bug with no recorded effect).

**Contain:** if a decision was recorded that should have been
blocked, pause the API and tell the founder. If it is display-only
(the button shows but the API rejects it — the server is the
enforcement point), the demo can stay open while it is fixed.

**Investigate:** the API is the enforcement point, not the UI.
Check the decision endpoint's role, SoD, and limit checks
(`services/exceptions.py`, the decide path) and the membership
(`role`, `approval_limit`) for the user. A permission bug in the
UI alone is SEV-3; a permission bug in the API is SEV-1.

**Resolve:** fix in code, pass the SoD and limit tests, release
through the checklist, verify with the smoke test (including the
E2E-1002 SoD case — not seeded, so confirm it still exists on the
hosted demo first: the approver must still be blocked on his own
upload). If a wrong decision was recorded, only the founder
decides how to handle it — the audit row is not edited to hide it.

## 8. Failed deployment (SEV-3 if it never went live, SEV-2 if it did)

**Symptoms:** a Netlify or Render deploy fails; or a deploy
succeeds but the smoke test fails on it.

**Identify:** which deploy (ID, commit, time), which step failed
(build, deploy, health check), and whether the live site/API
changed. A failed build that never published changes nothing —
that is SEV-3. A published deploy that fails the smoke test is
SEV-2.

**Contain:** if the bad deploy is live, roll back (below). If it
never went live, leave the live deploy alone and diagnose the
build.

**Rollback — web (Netlify):** in the dashboard, open Deployments,
find the known-good deploy `f6487d4` (commit `f6487d4`), redeploy
it. Re-run the corrected release smoke (see the note at the top of this
runbook) before reopening.

**Rollback — API (Render):** in the dashboard, open Deploys, find
the known-good deploy `dep-dc4r94lg1s2s73fheccg` (@ `b95c7c2`),
redeploy it. Wait for healthy, check `GET /health`, re-run the corrected
release smoke before reopening.

**Resolve:** fix the cause (usually a code or dependency issue —
check CI first; CI runs the same lint/test/build steps), release
through the checklist. Do not change environment variables as part
of a rollback unless the bad deploy itself changed them. Do not
redeploy repeatedly to "see if it works" — each production publish
costs 15 Netlify credits.

## 9. Unexpected billing or free-tier consumption (SEV-3)

**Symptoms:** Netlify credits drop sharply; Render hours jump;
Supabase usage spikes; a service suspends or pauses unexpectedly.

**Identify:** check the three dashboards and match the consumption
to a cause: a production publish (15 Netlify credits each), a
deploy loop, a traffic spike, or a runaway check. The Nov 17
15.2-credit drop was investigated and explained (the release
publish itself) — do not re-investigate it; the record is in
`docs/ui-redesign/follow-up-findings-2026-11-17.md`.

**Contain:** no containment needed for consumption alone — but if
a deploy loop is running, stop it (cancel the deploys in the
dashboard) before it burns the remaining credits.

**Investigate:** Netlify deploys page (list every deploy in the
window, with status and commit); Render deploys and usage; Supabase
usage. Match each credit/hour to a deploy or to traffic.

**Resolve:** stop the cause (cancel a loop, add `[skip netlify]`
to docs-only commits, batch releases). If credits hit zero, the
sites pause until the next cycle (Dec 15, 2026) — there is no way
to buy more on the free plan and no payment method on file, so
there is no charge to dispute. Tell the pilot users the demo is
paused and why. Never add a payment method to "fix" a pause.

## 10. Supabase project pause (SEV-2)

**Symptoms:** the site loads but every action fails with database
errors; `/health` reports `db: down` or times out; project status
is not `ACTIVE_HEALTHY`.

**Identify:** confirm the pause in the Supabase dashboard (project
status) rather than assuming it — a database error can also be a
credential or pooler problem (§2).

**Contain:** usually unnecessary — a paused database refuses
connections, so nothing harmful can be recorded. Tell the pilot
users the demo is paused and why.

**Investigate:** when was the last activity? The 7-day inactivity
clock resets on any database activity; the 6-hourly monitoring
check keeps it reset. A pause after a quiet week is
expected behaviour, not a bug.

**Resolve (founder action):** resume the project from the Supabase
dashboard (Projects → select `ap-invoice-pilot` → Resume). Wait for
`ACTIVE_HEALTHY`, check `/health` (`db: up`), re-run the smoke
test §B and §C. If pauses keep happening, the fix is more regular
activity (the monitoring check) or a conversation about whether
the demo needs a different home — not a paid upgrade without
approval.

## After every incident

1. Record it in `PLAN.md`: what happened, when, the severity, the
   cause, the fix, and what would have caught it sooner.
2. If the runbook was wrong or incomplete, fix the runbook in the
   same change — a runbook that misleads is worse than none.
3. If the incident exposed a missing check, add the check to
   `MONITORING.md` (and, if it is automated, to the workflow draft)
   rather than relying on memory next time.
