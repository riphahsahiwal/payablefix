# Progress Report — AP Invoice Exception Agent

Living report. Updated as milestones complete. The authoritative status
is the latest entry here plus `PLAN.md`.

## 2026-11-22 — RC-3 released; "Final 24%" program in progress

RC-3 released at `main` @ `23d622d` (2026-11-21). The "Final 24%"
program closes the remaining gaps toward release readiness, first
customer and commercial launch. Code candidate
`rc/27pct-code-candidate-a` @ `8dcb9a9` (verified green) is being
integrated with five streams (SEC hardening, AUTH/RLS tests, ERP,
frontend fixes, backup drills) plus the §16 ranked gap list, on
branch `work/24pct-eng-candidate-a2` (local only, no merge/deploy).
Status 2026-11-22: five merges clean; §16 ranks 1–19 done — incl.
OCR branch merged (C-01), tolerance validation (C-05), audit
payload + logging (C-16/C-06), E2E-gate rule (B-06), ERP adapter
completion (C-07), upload pre-check (C-15), 422 no-echo (C-08),
pool-starvation fix (N-04), exact `/health` schema version (B-04),
session-expiry tests merged (C-04), render.yaml corrected +
blueprint gate (N-05/C-12), login timing oracle + production CSP
(N-06), ruff format cleanup + enforcement (C-10), OCR eval code
residuals (C-11), coverage gate mechanism (C-09, floors proposed:
API 89%, web 79%), stale product docs (C-13, this update).
Remaining in §16: monitoring log (B-05), capstone integration
(N-02). Founder decisions still owed: CP-27 reviewer, hosted CI,
G-04, staging/restore, PR #18 merge.

Corrections to earlier entries: protected routes **PASS** (verified
live 2026-11-17 for both roles) — the "checked, not passed" line in
the 2026-11-17 entries below is superseded. The expired-session
browser outcome is still open (stub-mode regression tests merged
2026-11-22; hosted verification owed). Backup: the LOCAL restore
drill passed 2026-11-22; HOSTED backups remain deferred by founder.

## 2026-11-17 ~00:42 PKT — Founder APPROVED GO: restricted internal demo is OPEN

The founder explicitly approved opening PayableFix as a **restricted,
synthetic-data-only internal demo**. Scope (strict): the two existing
pilot users only (AP Clerk, Approver); synthetic data only; mock ERP
only — no real postings or payments; existing RLS, segregation of
duties, audit logging, and the PKR 500,000 approval limit; public
production login page, private deployment previews; free hosting only,
no paid upgrades; no new accounts, external invitations, or public
launch announcement. He acknowledged backup/restore are deferred
(synthetic pilot activity may be lost) and that the protected-route
and expired-session browser outcomes remain unconfirmed — they stay
documented and must be verified before any real-data use. **This is
NOT approval to onboard customers, process real invoices, connect a
real ERP, or incur charges. Do not expand the scope without his
explicit authorization.** Approval recorded in the GO/NO-GO report
§10 (`docs/final-go-no-go-report-2026-11-17.md`) and the launch
checklist. Operating instructions:
`docs/restricted-demo-operating-instructions-2026-11-17.md`. Live
URLs verified up at approval time: web https://payablefix.netlify.app
(login 200, pilot sign-in text), API https://payablefix.onrender.com
(/health `{"status":"ok","db":"up"}`).

## 2026-11-17 ~00:37 PKT — FINAL GO/NO-GO verification COMPLETE: verdict GO (founder approval still required)

All four founder tasks are done and verified, the role-display defect
is fixed and verified live for both accounts, and the final verification
battery passes. **Report: `docs/final-go-no-go-report-2026-11-17.md`
(verdict GO). The restricted demo is NOT open — it opens only on the
founder's explicit approval of this GO decision.**

**Role fix (commit `9799b28`, Netlify deploy `6afb534d90896e485e34b2f8`,
Published 00:02–00:03 PKT, 59 s):** the web `Me` type now matches
`GET /auth/me` (role nested under `memberships[]`); new
`lib/membership.ts` derives the displayed role from the active tenant's
membership (exactly one membership wins; zero or several show no role,
never another tenant's role) and maps raw roles to labels. Shell,
approvals page, and the settings admin gate all read through it.
Tests first (red): new `membership.test.tsx` (10 tests) + 4 Shell role
cases; web suite **59 passed** (was 45), `make lint` 0 errors (1
pre-existing warning), `pnpm build` exit 0. Server-side authorization,
RLS, limits, and SoD untouched. One real catch during the work: vitest
only includes `*.test.tsx`, so the regression file had to be renamed
from `.test.ts` (it silently never ran). **Live verification, both
accounts:** approver 00:08 PKT — "Role: Approver" + "Approval limit:
500000.0000"; clerk 00:37 PKT — "Role: AP Clerk", no limit line. Both
sign-outs returned to the login page.

**Final verification battery (00:05–00:25 PKT, 17 checks, 0 failed):**
project ACTIVE_HEALTHY, PG 17.11; counts unchanged (24 invoices, 81
audit, 15 exceptions / 9 open, 21 vendors, 2 memberships, 3 postings,
3 bucket objects); 6 migrations, no auth stub; FORCE RLS 20; DELETE
grants exactly {exceptions, invoice_lines, match_results}; RLS probe
(pilot sees 24/20/81, other tenant 0, no-context 0); exactly 2 Auth
users, both `updated_at` past the password baseline; approver limit
500000.0000, clerk no authority; self-registration disabled
(`disable_signup: true`); site_url is the Netlify origin; bucket
private; above-limit exception still open; SoD exception still open;
no invoice posted twice. Audit chain script PASS (81 events, trigger
blocks UPDATE). API /health 200 on first try; live sessions are 2
`ap_invoice_app` via the pooler. The authenticated API checks (clerk
403, limit 403, SoD 403, mock ERP idempotency) rest on the 23:13 PKT
battery — the API code and live Render deploy are unchanged since
(the only change is the web frontend).

**Founder tasks, all PASS:** (1) separate strong passwords — his
confirmation + both `updated_at` past baseline + both signed in with
the new passwords; (2) Netlify Production Public + Deploy Preview
Private — verified live in the dashboard; (3) approver web sign-in —
verified live twice, role label now correct; (4) Windows Narrator
walkthrough — his confirmation, PASSED, no blocking issues.

**Billing $0:** Netlify Free 239.5/300 credits; Render Free service,
6/750 hours, $0.00 unbilled/projected; Supabase org Free, spend cap
on, no invoices. Launch checklist: all four items PASS
(`docs/final-launch-checklist-2026-11-16.md`).

**Open items (not GO blockers):** protected-routes + expired-session
web outcomes remain *checked, not passed* (founder checked them
himself 22:46, never confirmed the outcome); mitigating evidence is
recorded in the GO/NO-GO report §7. Backup/restore remain DEFERRED
BY FOUNDER — no recovery readiness claimed.

## 2026-11-16 ~23:50 PKT — Approver web sign-in: sign-in/refresh/sign-out PASS; Role display BLANK (defect)

The founder signed in as the approver in the live
browser (23:49 PKT) and the browser verified: dashboard
loads (24 invoices, 9 open exceptions), refresh keeps
the session, sign-out returns to the login page. The
approver's `last_sign_in_at` independently verified:
2026-11-16 18:49:48 UTC (baseline 18:08:42) — the
sign-in really happened. **Defect: the dashboard's
"Role:" line is blank — it does not show "Approver".**
Cause: `Shell.tsx:69` renders `Role: {user.role}` from
a top-level `role` field (`Me`, types.ts:160), but the
API's `/auth/me` returns the role nested under
`memberships[]`, so `user.role` is undefined. The same
defect hides the role for the clerk too (the final
report's earlier claim that the clerk's role was visible
is withdrawn — it was never verified). The unit test
passes only because it renders Shell with a hardcoded
DEMO_USER that has a top-level role; it never exercises
the real `/auth/me` shape. **Impact: display only.**
Role enforcement is server-side and verified (§3 of the
report); no permission or data is affected. **Fix
proposed:** take the role (and approval limit) from the
first membership in the web app, add a regression test
with the real `/auth/me` shape, redeploy the web app on
Netlify. **Redeploy needs the founder's approval**
(no deploys without approval). Launch checklist item 3
is therefore a PARTIAL pass until the role displays.

## 2026-11-16 ~23:21 PKT — Final validation report ACCEPTED; launch checklist prepared

The founder **accepted the final hosted validation report
as a successful technical milestone**. The restricted demo
is **NOT yet approved to open**. He will complete the four
remaining founder tasks: (1) separate strong passwords,
(2) Netlify Deploy Preview visibility back to Private,
(3) approver web sign-in, (4) real screen-reader
walkthrough. **Final launch checklist prepared:**
`docs/final-launch-checklist-2026-11-16.md` — each item
with the exact verification method and the baselines
recorded tonight (approver `last_sign_in_at`
2026-11-16 18:08:42.936942+00, clerk 18:08:40.721174+00;
both `updated_at` 18:08:42/43 — all from the agent's
23:08 verification-battery session mint). Standing
conditions preserved: $0, synthetic-only, mock ERP,
text-layer OCR, RLS, audit integrity, human approval.
**Backup/restore remain DEFERRED BY FOUNDER** — no
recovery readiness claimed. After all four items pass
verification, the agent presents the final restricted-demo
launch decision for his explicit approval. No external
users invited automatically.

## 2026-11-16 ~23:13 PKT — Final hosted validation COMPLETE; report delivered for approval

Fresh verification battery (`_bootstrap-logs/tmp/verify-final.py`,
log `verify-final.log`): health ok/db up; project
ACTIVE_HEALTHY, PG 17.11; counts 23 invoices / 72 audit /
14 exceptions (9 open) / 21 vendors / 2 memberships /
2 postings at battery start; 6 hosted migrations, auth stub
absent; FORCE RLS 20; DELETE grants exact; RLS probe —
pilot member sees pilot rows only, 0 other-tenant rows,
no-context 0 rows; unauthenticated/invalid token 401;
clerk + approver memberships correct (limit 500000);
clerk decide 403; approver above-limit 403
APPROVAL_LIMIT_EXCEEDED; **segregation of duties verified**
— approver uploaded E2E-1002, forced TOTAL_MISMATCH, then
got 403 SEGREGATION_OF_DUTIES (that exception stays open
by design, one approver only); mock ERP — INV-2026-203
approved + posted (draft MOCK-A5A5091A4311), idempotent
replay, 409 on a new key, exactly 1 posting; storage
download byte-identical; /audit/verify intact (81).
Two battery checks first printed FAIL and were traced to
script-expectation bugs, not the pilot: the bucket held a
leftover Phase 4 test .txt (so 2 objects, not 1) and a
migration-name substring matched "auth" inside the
legitimate fix_auth_uid_empty_claims migration — both
re-verified by hand. Audit chain script: **PASS** (81
events, coverage complete, append-only trigger blocks
UPDATE). Billing re-verified (read-only browser check):
Render Hobby 4.98/750h, $0.00; Netlify Free 254.7/300
credits, no card; Supabase Free. The browser saw the
dashboard because its profile held the clerk's signed-in
session — not a leak; anonymous visitors still see only
the login page (verified 21:44). Final state: 24 invoices,
81 audit, 9 open exceptions, 3 postings, 3 bucket objects.
**Backup/restore DEFERRED BY FOUNDER (23:07)** — no
recovery readiness claimed. Final report:
`docs/hosted-validation-report-2026-11-16.md` — delivered
for his approval to open a restricted,
synthetic-data-only demo. Pilot NOT open. Still open
(founder-side): approver web sign-in, Netlify previews
back to Private, individual strong passwords, real
screen-reader walkthrough.

## 2026-11-16 ~23:07 PKT — FOUNDER DECISION: backup and restore DEFERRED

The founder decided **not** to perform the manual database
backup or the restore drill at this stage. He explicitly
accepts the risk of losing the current synthetic pilot
data. Backup and restore are **DEFERRED BY FOUNDER, not
completed** — no dump files, PostgreSQL installs, or
scratch Supabase projects are to be requested for them.
Backup/recovery readiness is **not** claimed anywhere.
The corrected restore procedure (v3, `-L` list selection,
Auth recovery) and the backup guide are retained
unchanged for when he asks for them. The PG 17 client
install on this VM is no longer needed and is dropped.
Remaining work: the hosted verification battery
(protected routes, expired-session handling, clerk and
approver permissions, RLS, audit integrity, mock ERP),
free-plan confirmation, then a final validation report
for his approval to open a restricted,
synthetic-data-only demo. The pilot is NOT open.

## 2026-11-16 ~22:46 PKT — Remaining web checks done by the founder himself

The founder checked the last two web items himself
(protected routes for an authenticated clerk;
expired-session handling). **Outcomes not confirmed by
him — recorded as checked, not passed.** The browser
task was closed as superseded — its cookie-clearing step
was no longer needed, and no session was left signed in.
The 6-point web checklist is founder-confirmed for
sign-in, dashboard, refresh/session persistence, and
sign-out (22:00); the protected-routes and
expired-session outcomes remain open until he confirms
whether they behaved as expected.

## 2026-11-16 ~22:32 PKT — Browser checks NOT performed: vault filled the approver account

The two remaining web checks (protected routes for an
authenticated clerk; expired-session handling) were
attempted twice and **not performed**. The browser's
credential service filled the login form with the
**approver** account (abdullahshafique2019@gmail.com) both
times, not the clerk. The browser correctly refused to
sign in as the approver and stopped with no session
created. No data was viewed, nothing was changed. The
vault holds exactly one saved login for
payablefix.netlify.app — the evidence (two fills with the
approver) says it is the approver's login, not the
clerk's. Fix: the founder saves the clerk's login via a
fresh secure-entry card (which replaces the saved login),
then the browser checks are retried. The clerk's own
login test (sign-in, dashboard, refresh, sign-out) was
already confirmed by the founder at 22:00.

## 2026-11-16 ~22:25 PKT — Restore procedure corrected on 7 points (founder review)

Verified against the PostgreSQL 17 `pg_restore` manual:
(1) **pg_restore has no `--exclude-table-data` option**
(that flag belongs to `pg_dump`) — the previous plan's
flag would have failed. The selection is now the
archive's own table of contents: `pg_restore --list`,
remove exactly the `schema_migrations` TABLE DATA line,
restore with `-L restore-list.txt` (Windows:
`findstr /V /L /C:"TABLE DATA public schema_migrations"`;
macOS/Linux: `grep -v`). (2) Archive description
corrected in both docs: a custom-format public-schema
archive contains **both schema definitions and data**;
the drill restores data only. (3) `schema_migrations`
data is excluded by that one list line, so it cannot be
inserted twice. (4) **Auth and membership recovery is now
a real procedure, not a "known gap":** a second backup
file (`payablefix-auth-2026-11-16.dump`, data-only,
`auth.users` + `auth.identities`) is restored first, so
the membership rows find their users and land with their
original IDs; verification requires exactly 2 users and 2
memberships in scratch plus a successful sign-in for each
user. If the Auth restore fails, the fallback (Admin API
re-create + remap) is reported as **PARTIAL**, never
complete. Recovery is complete only when every access
record is present. (5) No foreign-key operation is made
to fail on purpose; the only exclusion is the one list
line, written down in the procedure. (6) Verification
checklist made explicit: chain, RLS probe, counts
(incl. memberships), file SHA-256, both restore logs in
full with a 0-error expectation. (7) The two remaining
browser checks (protected routes for an authenticated
clerk, expired-session handling) are running in a browser
task as the clerk — report pending. PG 17 client install
on this VM is still blocked by the platform's own
package-recovery pass (apt lock held by its `apt-get
update`); the flag correction was verified from the
official PG 17 manual instead. No production deploys;
pilot unchanged; $0.

## 2026-11-16 ~22:00 PKT — Clerk web login test PASSED (founder); restore plan reconciled with Supabase's official CLI guidance

**Web sign-in test — PASSED, reported by the founder:**
sign-in, dashboard, refresh/session persistence, sign-out
all worked for the clerk on the public site. The 6-point
checklist is now 4 of 6 confirmed by the founder; still
open are protected-route behaviour for a signed-in user
(anonymous checks already proved `/invoices` and
`/exceptions` redirect to `/login`) and expired-session
handling. The pilot users' passwords were reset at his
request just before the test (Admin API, verified by a
password-grant sign-in for each); the value is not recorded
anywhere.

**Restore plan reconciled with the official Supabase CLI
reference (`supabase db dump`, read 2026-11-16).** Three
changes: (1) the backup is now `--schema=public
--no-owner --no-acl` — the CLI excludes managed schemas
(auth, storage, extension-created schemas) by default, so
the previous full-database dump (and its "expected"
managed-schema errors) is replaced by never dumping those
schemas at all. (2) Schema, data and roles are now three
separate steps, as the CLI treats them: the migrations
carry schema + roles + grants + policies into the scratch
project, the backup carries data only
(`pg_restore --data-only --exclude-table-data=
public.schema_migrations`). (3) The CLI's privilege note
explains the broad `anon`/`authenticated` grants found on
the pilot — tables inherit ALL privileges from the
target's default privileges, in both projects, so the
scratch verification expects the same pattern and the RLS
probe is the real test. A full-database archive (old
command) remains usable via the `-n public` restore
filter. **Archive inspection is still pending: no pilot
dump file has been shared yet** (only old local dev dumps
exist in the workspace). When the founder sends the
`.dump` file or its `pg_restore --list` output, the
inspection runs: the list must show only `public` objects
(tables, policies, data, migration records) and must show
no Auth users, no managed schemas and no custom role.
PG 17 client install attempted on this VM so the archive
can be inspected here (the installed tools are 16.15,
too old for a PG 17 archive). No production deploys made;
all services stay on free plans.

## 2026-11-16 ~21:55 PKT — Pilot users' passwords reset at the founder's request

The founder asked for both pilot users' passwords to be
reset to a single known password for the sign-in test. Done
via the Supabase Admin API (PUT /admin/users/{id}, HTTP
200 for both) and verified by a password-grant sign-in for
each user (HTTP 200, token issued, user ID matches). The
password value is not recorded here or anywhere else. The
two users can now sign in on the public login page with the
password the founder set. Note: it is a shared, simple
password, suitable only for this test — the pilot users
need individual strong passwords before the pilot opens.

## 2026-11-16 ~21:45 PKT — Backup guide corrected (PG 17 + Session pooler); safe restore plan written; public-exposure security verified

**Backup correction — the guide said PostgreSQL 16; the
server runs 17.11, and pg_dump 16 cannot dump a PG 17
server (it aborts on version mismatch).** The founder was
about to install the wrong version. The guide now requires
client tools **17 or newer** (Windows: PG 17 installer;
macOS: Homebrew libpq, version-checked; Linux: PGDG repo +
`postgresql-client-17`, since Ubuntu 24.04's own repo only
has 16). Backup and restore commands now use the
**Session pooler as primary** — `aws-0-ap-southeast-1.
pooler.supabase.com:5432`, user `postgres.<ref>`,
`sslmode=require`, connection-string form with `-W`
(password prompted, never in the command) — with the
direct host as fallback. Transaction pooler (6543) is
explicitly forbidden for dump/restore. New doc
`docs/safe-restore-plan-2026-11-16.md`: what `pg_dump -Fc`
contains (public schema + data, policies, FORCE RLS,
grants, triggers, managed schemas) and does NOT contain
(roles — `pg_dump` never dumps them; file bytes); the
scratch project must have `ap_invoice_app` pre-created
(NOLOGIN) + `GRANT ap_invoice_app TO postgres` before the
restore, or all 66 grants and the policies naming the role
fail; the restore log must be saved and every error
classified (expected: already-exists for Supabase-managed
schemas/extensions only; investigate: anything in
`public.`, anything naming the app role, any COPY/FK
failure, any permission error); known gaps (2 membership
rows fail on the auth.users FK — users are re-created and
memberships re-applied; storage.objects is metadata only —
the file is verified by SHA-256). Guide step order fixed:
the scratch ref goes to the agent BEFORE the restore runs.

**Public exposure verified (site made Public by the
founder ~21:42).** Anonymous browser check: `/` redirects
to `/login`, login page only; `/invoices` and `/exceptions`
redirect to `/login`; no data visible anywhere; wrong
password correctly rejected ("Invalid login credentials").
Anonymous API: 401 on every data endpoint. PostgREST as
anon: 0 rows on invoices, memberships, vendors,
audit_events, exceptions — RLS holds (the broad
anon/authenticated grants are the Supabase default and are
gated by the 21 policies). Storage as anon: list returns
`[]`, direct file URL 400. **Sign-up disabled by the
agent (Management API PATCH, verified true)** — no one can
self-register now that the login page is public. **Flag:**
Netlify shows Deploy Preview visibility **Public**, but
the founder's instruction was to keep previews private —
he must set previews back to Private via Edit visibility.
Production Public is the change he confirmed. Verdict
given: safe to expose the login page publicly; the pilot
stays closed until the sign-in test and the backup/restore
drill pass.

## 2026-11-16 ~17:45 PKT — Evening re-verification: state unchanged, chain PASS

Fresh checks (health, DB counts, sessions, Auth users, audit
chain, repo): /health `{"status":"ok","db":"up",
"schema_version":"v1+v2-applied"}`; counts unchanged since
the smoke test (23 invoices, 72 audit events, 9 open
exceptions, 2 postings, 2 memberships, 21 vendors);
`ap_invoice_app` sessions live; project ACTIVE_HEALTHY;
audit chain **PASS**; repo HEAD `9d76e77`, clean. No pilot
activity since noon — the two users' last sign-ins are the
agent's own smoke-test sessions (12:10 and 12:16 PKT), so
the founder's web sign-in round-trip is still outstanding.
**Observation:** the free Render instance took about 6
minutes of retries before the first health check answered
this evening (timeouts/502s while it woke). The pilot's
first request after idle can be slow — minutes, not
seconds — on the free tier. Still owed: the founder's web
sign-in round-trip, the first manual backup + restore
drill. **Pilot still NOT OPEN.**

## 2026-11-16 ~12:20 PKT — Memberships applied; hosted API smoke test PASSES; free plans re-verified

**Memberships applied (founder-confirmed PKR 500,000 limit).**
clerk abdullahshafique9d16363@gmail.com → `ap_clerk`, limit NULL;
approver abdullahshafique2019@gmail.com → `approver`, limit
500000.0000. Verified in the DB: exactly 2 memberships, no demo
accounts. The prepared SQL (`_bootstrap-logs/tmp/pilot-users-filled.sql`)
was applied through the Management API SQL endpoint.

**API smoke test — 20 checks, all PASS** (results in
`_bootstrap-logs/tmp/smoke-api-results.txt`; sessions minted via
Admin API magiclinks, no passwords used or needed):
unauthenticated/invalid-token → 401; `/auth/me` shows the right
tenant + role for clerk, approver and a temp other-tenant user;
clerk lists 22 seeded invoices and 10 open exceptions; exception
detail carries the template explanation ("Field total was
extracted with low confidence (0.5)…"); fresh upload of
`clean-1.pdf` → 202, matched cleanly (E2E-1001, PKR 11,800,
match clear, 0 exceptions); the uploaded original downloads
byte-identical (md5 match — proves the service-role key against
Storage end to end); clerk deciding → 403; approver approving
TAX_MISMATCH on INV-2026-202 (PKR 448,993) → 200, invoice
approved then posted to the mock ERP (draft MOCK-585681C592C7);
re-post with the same key → idempotent replay, with a different
key → 409, exactly 1 posting in the DB; approver approving
PRICE_ABOVE_PO on INV-2026-209 (PKR 638,641) → 403
APPROVAL_LIMIT_EXCEEDED — the PKR 500,000 limit is enforced;
audit verify → intact, 72 events; the temp other-tenant user
lists 0 invoices and gets 404 on the pilot invoice and its
file. Cleanup done: temp user + membership deleted,
memberships back to 2. Data after the test: 23 invoices,
72 audit events, 9 open exceptions, 2 postings, 1 file object
in the bucket.

**Audit-chain script fix** (`scripts/verify-audit-chain.py`): the
verdict required `posted == 1` (the seeded count), so it reported
FAIL after the smoke test legitimately posted a second invoice
even though the chain recomputed intact. It now compares the
posted count against the DB, like the decided check. Re-run:
**PASS** (72 events, chain intact, coverage complete,
append-only trigger blocks UPDATE).

**Auth config fix (hosted):** Supabase Auth `site_url` was still
`http://localhost:3000` with an empty redirect allowlist, so every
email sign-in link would have landed on a dead page. Set to
`https://payablefix.netlify.app` with the allowlist
`https://payablefix.netlify.app,http://localhost:3000`
(local dev kept). Verified by re-reading the config.

**Free plans re-verified 12:18–12:19 (browser, read-only):**
Render Hobby, live deploy `dep-dbtainbm8hqs73abmdog` (c767438,
11:57), 0.98/750 free hours, $0.00 unbilled and $0.00
projected, card on file (founder-added), 9 MB/5 GB bandwidth;
Netlify Free, 254.9/300 credits, published deploy 176f166
(03:00), site still Private, login page shows the pilot
sign-in text, no demo hint; Supabase Free (1 of 2 projects).
The four newer Netlify deploys (doc-only commits) are Canceled
by design — the published site is the tested 4833c42 build.

Still owed: the founder's web sign-in round-trip (6-point
login checklist — sign-in, sign-out, session persistence,
protected routes, expired session, tenant/role), his OS for
the exact backup commands, the first manual DB dump + storage
backup, and the restore drill in a scratch project. **Pilot
still NOT OPEN.**

## 2026-11-16 ~12:00 PKT — Database connection FIXED as the restricted role (pooler)

`docs/hosted-verification-report-2026-11-16.md` (state update).
The direct host (`db.<ref>.supabase.co:5432`) is not
reachable from Render — the Render value was proven exact
and the password proven correct (SCRAM), yet the app could
not connect. Switched DATABASE_URL to the pooler form with
the app role
(`postgresql://ap_invoice_app.<ref>:<16-char password>
@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres`,
port 5432 = session mode). Deploy `dep-dbtainbm8hqs73abmdog`
(commit `c767438`, 11:57, succeeded). **Verified live:**
/health reads `{"status":"ok","db":"up",
"schema_version":"v1+v2-applied"}` and the database shows
live `ap_invoice_app` sessions through the pooler (6/6
polls); the only `postgres` session is Supabase's internal
pg_net worker. The superuser connection is gone; row
security holds. The two chat-pasted passwords were never
used; the app-role password and the DB password were both
rotated by the agent and are stored only in mode-600 files.
Still owed from the founder: the PKR 500,000 approver
limit confirmation (memberships are prepared), then the
hosted smoke test and the first manual DB dump.

## 2026-11-16 ~11:35 PKT — Hosted verification: API up, DB down (never connected); pilot NOT OPEN

`docs/hosted-verification-report-2026-11-16.md` — the
founder configured the Render secrets and created the two
Auth users; verification ran the same morning. Live deploy
`26e7d20` (11:21, succeeded) answers /health but reports
db down; the app has NEVER connected (0 sessions as
ap_invoice_app) while the DB is healthy and the role can
log in — the pasted DATABASE_URL is wrong, most likely
the wrong password. Fix given to the founder (reset the
app-role password in the SQL editor, re-paste DATABASE_URL,
redeploy). PAT revocation CONFIRMED by the founder
(11:26). Users labelled: clerk
abdullahshafique9d16363@gmail.com, approver
abdullahshafique2019@gmail.com; filled membership SQL
prepared and pre-checked (admin block removed — no admin
user exists), NOT applied — PKR 500,000 limit confirmation
still owed. Supabase re-verified ALL PASS + chain PASS +
bucket private. Unauthenticated API call returns clean
401. Render billing $0.00 (0.12/750h); Netlify Free,
255/300 credits, published 176f166, Private. Smoke test
mostly NOT RUN; backup drill NOT RUN (needs his dump).
CORRECTION: the browser's "ashfaq-ahmed-muhammad/ap-invoice-api"
repo does not exist (GitHub 404); the deployed commit is
verified on riphahsahiwal/payablefix.

## 2026-11-16 ~03:05 PKT — Pilot launch execution: agent-side work complete; launch NOT OPEN

`docs/pilot-launch-execution-report-2026-11-16.md` — the
execution report for the founder's 02:56 order. Audit
re-run fresh: repo HEAD `176f166` pushed and clean,
Supabase ALL CHECKS PASS (replacement credential, healthy,
6 migrations, FORCE RLS 20, counts 22/66/0/21, JWKS ES256),
audit chain PASS, bucket private. Netlify 3 public-safe
vars set by the agent; site redeployed 03:00 (main@176f166)
and the login page now shows the pilot sign-in text, no
demo hint; credits 270/300. CORS_ORIGINS saved on Render
(Save only, no redeploy); 9 env keys present; the two
secrets still unset. Membership template re-confirmed
ready. CORRECTION: the org holds 1 Supabase project, not
2 — a scratch project for the restore drill fits the free
limit; the drill is still blocked on the dump, which this
VM cannot take (proxy-blocked direct Postgres). Smoke test
NOT RUN (API down + no pilot users). Launch NOT OPEN.

## 2026-11-16 ~02:55 PKT — Full launch report delivered (launch IN PROGRESS, not fully complete)

`docs/launch-report-2026-11-16.md` — the complete report of
the $0 launch so far, written at the founder's request:
Stages 1–2 done (GitHub verified; Render + Netlify live;
API down pending the two secrets), Stages 3–5 blocked on
the founder (secrets + Netlify vars + pilot emails + PAT
revocation). Live state re-checked for the report at
~02:52–02:53 PKT: remote HEAD `9feef0e`, API /health does
not answer (expected), Netlify 270/300 credits with the
fix deploy still published (four later doc-only pushes
were cancelled by Netlify, cost 0), site Private, env vars
unset. The final report (smoke-test results + pilot-open
decision) follows after the founder steps and verification.

## 2026-11-16 ~02:50 PKT — API URL renamed to `payablefix.onrender.com` (delete-and-recreate)

**Done:** The founder asked for the API at
`PayableFix.onrender.com`. Renaming the service to
`payablefix` in Settings changed the name but NOT the URL
(it stayed `ap-invoice-api-lwvy.onrender.com`) — the old
lesson confirmed live: a Render rename does not move the
slug. The old service (never ran, no data) was deleted and
a new Web Service named **`payablefix`** was created in the
same PayableFix workspace (repo main, Docker,
`apps/api/Dockerfile`, Oregon, Free, Auto-Deploy Off,
`/health`). The name was free — no suffix. Final service:
ID `srv-dbt2h6mi0phs73egp68g`, URL
**`https://payablefix.onrender.com`** (verified on the
service and Environment pages). The 8 non-secret env vars
are set; `DATABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` and
`CORS_ORIGINS` left unset. **First deploy FAILED (47.1s,
commit `8c670e2`), as expected:** the Docker build
succeeded, then the app exited at startup — "SUPABASE_
SERVICE_ROLE_KEY is required when STORAGE_BACKEND=supabase".
Not retried. Docs corrected to the new URL
(`docs/pilot-env-values.md`, `docs/zero-budget-launch-plan.md`
§9). **Next:** the founder pastes the two secrets in the
new service, then a redeploy; verify `GET
https://payablefix.onrender.com/health` → 200.

## 2026-11-16 ~02:40 PKT — STAGE 2 (Render, new workspace): API service CREATED in the PayableFix workspace; first deploy failed as expected

**Done:** After the founder added a card himself in the
PayableFix workspace (he clicked "Deploy web service" on the
already-configured form himself), the service was created:
**`ap-invoice-api`**, ID `srv-dbt2bqff3r2c73bnqv5g`, URL
**`https://ap-invoice-api-lwvy.onrender.com`** (Render
assigned a different suffix this time — `-lwvy`, not the old
service's `-ngrg`), plan **Free** ("Docker Free"; workspace
plan Hobby), repo `riphahsahiwal/payablefix` main, Docker,
`apps/api/Dockerfile`, Oregon, Auto-Deploy Off, `/health` —
all verified on the Settings page. The 8 non-secret env vars
are confirmed set; `DATABASE_URL`,
`SUPABASE_SERVICE_ROLE_KEY` and `CORS_ORIGINS` are not
present. Billing: card on file (founder-added), Free
Instance Hours **0 / 750**, unbilled $0.00, projected
November $0.00. The old workspace was not touched.

**First deploy FAILED (45.5s, commit `7545cfe`), as
expected:** the app raised a Settings validation error at
startup — "SUPABASE_SERVICE_ROLE_KEY is required when
STORAGE_BACKEND=supabase" — and exited before the health
check. This is the designed fail-closed behaviour, not a
bug. **Next:** the founder pastes `DATABASE_URL` +
`SUPABASE_SERVICE_ROLE_KEY` in the new service's dashboard,
then a redeploy; verify `GET /health` → 200. Docs corrected
to the `-lwvy` URL (`docs/pilot-env-values.md`,
`docs/zero-budget-launch-plan.md` §9). The old `-ngrg`
service still exists in "My Workspace" (failed, not
running); it is superseded, not deleted — the founder
decides what to do with it.

## 2026-11-16 ~02:30 PKT — STAGE 2 (Render workspace): new "PayableFix" workspace created — but Render demands a card to create ANY service; BLOCKED on a founder decision

**Done:** New workspace **`PayableFix`** created on the Hobby
(Free) plan — the creation form defaulted to Pro ($19/mo),
Hobby ($0/mo) was selected instead; Billing page verified:
Current Plan Hobby, Payment Method **"No card on file"**,
Free Instance Hours **0 / 750**, Included Services 0 / 25,
Current Month $0.00, no pending charges, no invoices. The
fresh 750-hour allowance solves the hours problem.

**Blocked:** In the new workspace, BOTH creation paths hit
the same card gate and stopped with no card entered:
(1) New > Blueprint opened the "Add Card" dialog before any
repo could be selected. (2) New > Web Service (manual) got
further — repo connected, service fully configured
(ap-invoice-api, Docker, `apps/api/Dockerfile`, Oregon, Free,
Auto-Deploy Off, `/health`, the 8 non-secret env vars
entered, secrets left unset) — but clicking "Deploy web
service" opened the same dialog. Render's dialog: "Add
credit card to verify your identity. To verify your card,
Render will perform a temporary authorization for $1 USD.
You won't be charged." So **no new service exists yet** in
the new workspace; the configured form sits unsaved in the
browser tab, ready to submit once a card is on file. The old
service and all Elarigent services in "My Workspace" were
not touched (verified afterwards: same 5 services, unchanged).

**Correction to the plan:** the pre-push audit's "Render
needs no card" claim was wrong for a NEW workspace — Render
requires a card for identity verification before the first
service is created, even on free. (The old workspace never
asked because a card was already on file there.) Every other
free backend host evaluated in the zero-budget plan also
asks for a card (Fly.io, Oracle, Cloud Run), so switching
hosts does not avoid this. **Founder decision owed:** (a)
he adds a card himself in the PayableFix workspace
(Billing > Add Card) — then the configured form is submitted
and the API deploys there; honest caveat: a card on file in
the new workspace weakens the "nothing can bill" guarantee
there exactly as in the old one (pilot bandwidth is
kilobytes, so no overage is expected, but the guarantee as
stated no longer holds); or (b) keep the API in the old
workspace — where the card is already on file and the
Blueprint works, but free hours are 628.48/750 and the
pilot suspends within ~a day.

## 2026-11-16 ~02:25 PKT — STAGE 2 (Netlify web): site created on Free; first deploy built but 404'd — cause found, fix pushed, redeploy verifying

**Done:** New Netlify account created via GitHub sign-in
(riphahsahiwal; onboarding: Work, Advanced, Web app, Product
Engineer, AI/code tool, company Elarigent, team blank). Site
**`payablefix`** created — URL
`https://payablefix.netlify.app` (the name was free; project ID
`8ec20a50-c953-4a24-a6d5-94c9c9282819`), repo
`riphahsahiwal/payablefix`, branch main, base `apps/web`,
build `pnpm build`, publish `.next`. Plan **Free, $0**
(300 credits/month, billing Nov 15 – Dec 14); **285/300
credits left** (15 used by the first production deploy). No
card was requested or added ("No credit card info saved").
Env vars confirmed unset (founder adds the three
`NEXT_PUBLIC_*` himself). First deploy (ID
`6afa2038c5366cf53bb20aa0`, published 02:12, build 41s):
"deploy completed successfully", production main @ `010bde2`,
121 files, 11 pages, no build error.

**Serving problem found and fixed:** the live site 404'd on
every page (/, /login, deploy preview) — even for the
signed-in owner, so it was NOT the Private setting. Cause:
Netlify did not run the Next.js Runtime — the deploy log
showed only "Detected 1 framework(s) 'next'", "0 new
function(s) to upload", and the raw `.next` directory (157
files, 114 MB) was published as a static site, so the
prerendered HTML sat under `.next/server/app/...` with
nothing serving it. The site was deliberately left Private
(the founder's rule: nothing public without his approval).
**Fix (commit `4833c42`, pushed):** pin the runtime
explicitly per Netlify support's own guidance for this exact
symptom — `@netlify/plugin-nextjs` 5.16.7 as a devDependency
in `apps/web/package.json` AND `[[plugins]]` in
`apps/web/netlify.toml`. Verified locally before pushing:
TOML parses, `pnpm build` exit 0, web tests 45/45, lint 0
errors (1 pre-existing warning). **VERIFIED LIVE 2026-11-16
~02:25 PKT:** the auto-deploy (main @ `4833c42`, published
02:24, build 1m1s) shows "Using Next.js Runtime - v5.16.7"
in the log, 1 function uploaded (`___netlify-server-handler`),
the Functions page lists "Next.js Server Handler" actively
running, and the live site renders the real app — `/`
redirects to `/login` with the sign-in form; the deploy
preview renders the same. **404 FIXED.** Credits now
**270/300** (15 used by this deploy). Site left Private.
Note: the login page currently shows the demo-accounts hint
— that is the stub-mode display because the three
`NEXT_PUBLIC_*` vars are still unset; it switches to the
pilot sign-in text once the founder adds them and the site
redeploys. **Lesson:** Netlify's auto-detection of the Next.js
Runtime can miss a monorepo (base `apps/web`) — never trust
it; declare the plugin explicitly and check for the
"Using Next.js Runtime - v5.x.x" log line after every deploy.

## 2026-11-16 ~02:05 PKT — STAGE 2 (Render API): service created on Free; first deploy failed as expected; BLOCKER FOUND — shared-workspace free hours nearly exhausted

**Done:** Blueprint `payablefix` applied from
`riphahsahiwal/payablefix` (main, commit `0593fec`). Service
`ap-invoice-api` created (ID `srv-dbt1s58ae00c739dvbdg`),
Docker, plan **Free** ($0/month, 0.1 CPU, 512 MB RAM), region
Oregon, branch main, Auto-Deploy Off, health check `/health`.
Render never asked for a credit card; no paid plan or second
service appeared. Non-secret env vars verified set (7 from
`render.yaml` + `SUPABASE_URL`, which the Blueprint did not
carry — the browser added it with "Save only", no redeploy).
`DATABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and
`CORS_ORIGINS` remain unset, as instructed.

**URL correction:** Render assigned
`https://ap-invoice-api-ngrg.onrender.com` (with a `-ngrg`
suffix), NOT `https://ap-invoice-api.onrender.com`. Docs
corrected (`docs/pilot-env-values.md`,
`docs/zero-budget-launch-plan.md` §9). Use the `-ngrg` URL
for `NEXT_PUBLIC_API_BASE_URL`.

**First deploy FAILED (51.8s), as expected:** the app exited
at startup with a Settings validation error — `SUPABASE_URL`
was not set at deploy time and `DATABASE_URL` is still
missing. No retry, nothing changed to make it start. Once the
founder pastes the two secrets, a redeploy is needed.

**BLOCKER — shared-workspace free hours:** the workspace
("My Workspace", Hobby) already runs the four Elarigent
services (elarigent, elarigent-status, elarigent-gateway,
elarigent-api). Billing shows Free Instance Hours **628.48 of
750 for November** — the 750-hour allowance is shared across
ALL free services in the workspace, not per service. At the
current burn (5 services), the remaining ~121 hours last about
a day; then every free service in the workspace suspends until
December 1. The pilot cannot run November on this workspace
as-is. Options: (a) a separate free Render workspace for
PayableFix (recommended — its own 750h, Elarigent untouched);
(b) suspend the Elarigent services (founder decision — they
currently have 0 env vars and cannot boot); (c) leave as is
(pilot suspends within ~a day). **Founder decision owed.**

**Card on file (correction to the $0 guarantee):** a payment
method (MasterCard ending 0412) was already on file in the
workspace before this work — I added none, and was never asked
for one. Billing shows $0.00 unbilled and $0.00 projected for
November. But with a card on file, the "nothing can bill"
guarantee is weaker for THIS workspace: overage bandwidth
($0.15/GB beyond 5 GB) could bill the card instead of
suspending. Pilot bandwidth is kilobytes, so no overage is
expected — but the guarantee as stated in the audit report
assumed no card on file, and that assumption is now wrong for
this workspace. A separate workspace (option (a)) would have
no card on file and restores the guarantee.

**Cost so far:** $0. **Remaining:** founder decision on the
workspace (see above); founder pastes the two secrets +
redeploy; Netlify site; pilot emails; PAT revocation; pilot
NOT open.

## 2026-11-16 ~02:00 PKT — STAGE 1 COMPLETE: private GitHub repo `payablefix` created and pushed (verified)

**Done:** repo `riphahsahiwal/payablefix` created PRIVATE
(`https://github.com/riphahsahiwal/payablefix`); all 41 local
commits pushed to `main`; remote HEAD = local HEAD
`c28aaf1`. The CI workflow file (`.github/workflows/ci.yml`)
is on the remote — the push initially failed because the `gh`
OAuth token lacked the `workflow` scope; the founder
authorized the scope himself in the browser (device code
+ password confirmation, success page shown), after which the
push succeeded.

**Independently verified:** fresh clone from GitHub — HEAD
matches, 41 commits, 541 files; secret scan of the CLONED
tree clean (0 Supabase tokens, 0 long JWTs); repo visibility
PRIVATE confirmed via API; workflow file present on remote.

**Cost:** $0 (GitHub private repos are free; no payment method
involved). **Failures/limitations:** one — the `workflow`
scope gap, resolved by the founder's click; no code or history
was changed to work around it. **Remaining:** Stage 2 (Render
Free API + Netlify Free web) — browser work started for the
Render blueprint; the two dashboard secrets (app-role
DATABASE_URL, service-role key) are founder-pasted; Stage 3
waits on the two pilot emails; PAT revocation still owed by
the founder; pilot NOT open.

## 2026-11-16 ~01:45 PKT — Pre-push audit PASS; free-tier deployment preparation complete (nothing created or pushed)

At the founder's order, the project was prepared for a free-tier
deployment and the repo was audited before pushing. **No external
action taken:** the GitHub repo was NOT created, nothing pushed,
nothing deployed, no account created, no payment method added.

**Audit PASS** (`docs/pre-push-audit-report-2026-11-16.md`):
40 commits, 540 tracked files, 5.38 MiB of objects, clean tree.
Full-history + current-tree scans: 0 Supabase PAT/secret-key
values, 0 publishable-key values, 0 long JWTs, 0 private keys /
AWS / GitHub tokens. `.example` files hold placeholders only.
No tracked file over 1 MB; no untracked files. `.gitignore`
verified (`.env`, `*.pem`/`*.key`, `.next`, `.venv`,
`_bootstrap-logs`, `eval/datasets`, `apps/storage`,
`e2e/.auth`, `.pgdata`, `backups`). Two noted, non-blocking
findings: (1) `demo1234` local-dev password in 25 files —
local-only, hashed, never created on hosted, login hint gated
to stub mode; (2) hosted project ref/URL in docs + tests —
public identifiers, not secrets; no real personal email in
the tree.

**Vendor verification (vendors' own pages):** Netlify pricing
page — "$0 forever", "cannot be exceeded or incur any costs",
commercial use allowed on Free (Netlify's own knowledge base);
Render's own site — "No credit card is required", suspend
instead of billing; Supabase pricing + docs — $0, 500 MB, pause
after 1 week idle, "Daily backups exist only on Pro, Team and
Enterprise". The three together run the pilot at $0/month with
no payment method on file — nothing can bill.

**Domain strategy added** (`docs/zero-budget-launch-plan.md`
§9): no domain purchase; pilot runs on provider subdomains
(Netlify `<site>.netlify.app`, Render
`ap-invoice-api.onrender.com`, Supabase project URL); custom
domain is a post-first-customer decision.

**Still founder-side, in order:** approve repo creation +
push (`payablefix`, private); pilot emails + PAT revocation;
Render approval; Netlify approval; RTO/RPO + backup decision;
screen-reader walkthrough. Exact next steps are in the audit
report §8.

## 2026-11-16 ~01:30 PKT — Resultant report delivered: strict $0 launch revision COMPLETE

Single resultant doc for the $0 revision task:
`docs/zero-budget-launch-report-2026-11-16.md` (committed
locally, never pushed). It consolidates the completed work —
Netlify Free replacing Vercel, the hosting comparison with
evidence, the $0 cost table, the verification battery (lint 0,
API 252/2, web 45, build 0, secret scan clean), the founder
actions still outstanding, and the honest caveats. Nothing
deployed, nothing pushed, no payment method added.

## 2026-11-16 ~01:10 PKT — Strict $0 launch: strategy revised, Netlify Free replaces Vercel; total cost $0/month

At the founder's firm order ($0/month until the first paying
customer, non-negotiable), the deployment and launch strategy
was revised. **No external action taken:** no account created,
nothing deployed, nothing pushed, no payment method added.

**Research (web, Oct–Nov 2026 reviews of the vendors' own
pricing/docs):** Netlify Free allows commercial use (no
personal-use restriction; the limit is the 300 monthly credits),
costs $0, needs no card, and cannot bill (no payment method on
file — at the cap every site pauses until the next cycle).
Cloudflare Pages Free also allows commercial use ($0, unlimited
bandwidth) but needs the `@cloudflare/next-on-pages` adapter —
a new dependency + build change + edge-runtime verification.
GitHub Pages is static-only and cannot serve the app's two
dynamic `[id]` routes without restructuring (confirmed from the
`pnpm build` route table: 9 routes static, 2 dynamic). Render
Free: no card, and the ToS/AUP do not prohibit commercial use —
but Render's own docs say "do not use for production"; a
2-user controlled pilot is not production, and the warning is
recorded honestly in the plan rather than hidden. Fly.io (card
+ auto-billing), Railway (no permanent free tier), Oracle
Always Free (card + self-managed VM), Cloud Run (billing
account + card), and Supabase Edge Functions (backend rewrite)
were all evaluated and rejected, with reasons in
`docs/zero-budget-launch-plan.md` §2.

**Architecture selected:** Supabase Free (unchanged) + Render
Free (unchanged) + **Netlify Free** for the web. Pilot usage
fits easily: under 100 of Netlify's 300 monthly credits; one
Render service ≈ 720–744 of 750 hours; Supabase usage is
kilobytes against 500 MB/1 GB/5 GB limits.

**Implemented locally:** `apps/web/netlify.toml` (Base
`apps/web`, `pnpm build`, publish `.next`, Node 22) — the only
new file; no code change, no new dependency. The app needs no
server runtime change: pages are client components fetching the
API + Supabase JS from the browser, with no server actions,
route handlers, middleware, or `next/image`. `.env.pilot.example`
fixed (dead `LLM_DAILY_CALL_CAP` removed — the app never reads
it; "Vercel dashboard" → "Netlify dashboard"). Live ops docs
fixed (pilot-prep, smoke test, onboarding, rollback,
observability, validator header). Dated reports keep their
historical Vercel text — they are records, not plans.

**Verified after the change:** TOML parses; web tests 45/45;
eslint 0 errors (1 pre-existing warning); `pnpm build` exit 0
(11 pages: 9 static, 2 dynamic).

**Documents:** new `docs/zero-budget-launch-plan.md` (final
architecture, hosting comparison, costs, limitations, deployment
steps, rollback, first-customer checklist, free-tier ops
strategy: manual backups/restore/storage backup, free
monitoring/logging, health checks, deployment workflow, quota
monitoring, recovery procedures). Updated: `PLAN.md`,
`docs/DEPLOYMENT.md`, `docs/deployment-architecture.md`,
`docs/founder-approval-checklist.md` (decision 11 superseded,
decision 12 = Netlify Free), `docs/pilot-env-values.md`,
`docs/FOUNDER-LAUNCH-PLAN.md` (§4.3, §7, readiness table, cost
summary, file map). Total cost: **$0/month** (was $20/month
with Vercel Pro). First paid steps after the first customer are
priced in the plan, not approved.

**Still founder-side, in order:** pilot emails + PAT
revocation, repo-name pick + GitHub push approval, Render
approval, Netlify approval, RTO/RPO confirmation, screen-reader
walkthrough. Each external step executes only on its own
explicit approval.

## 2026-11-16 ~01:00 PKT — Founder-guided deployment: preparation done; waiting on founder approvals (no external changes)

At the founder's order, deployment preparation ran with no external
action taken: no repo created, nothing pushed, no service created,
no payment, no account change. Inspection + verification only.

**Inspected:** repo at HEAD `04f72bd`, clean tree, still no remote;
`render.yaml` re-read (free, oregon, `autoDeploy: false`,
`APP_ENV=pilot`, `AUTH_PROVIDER=supabase`, `LLM_PROVIDER=none`,
`ERP_ADAPTER=mock`, `OCR_ENGINE=text_layer`,
`STORAGE_BACKEND=supabase`, `/health`); `pilot-env-values.md`
re-read; membership template re-read (targets seeded tenant,
fail-loud, placeholders only — ready for 1 clerk + 1 approver @
PKR 500,000 once the founder names the emails); checklist +
launch plan re-read (decisions 2, 3, 9, 10, 11 still open).

**Verified live tonight:** hosted readiness re-run — ALL CHECKS
PASS (replacement credential works, project ACTIVE_HEALTHY, 6
migrations, FORCE RLS 20, DELETE grants exactly the 3 tables,
counts 22/66/0/21, JWKS ES256). Env validator re-run with a
complete synthetic file — PASS (first attempt failed only because
the synthetic file omitted the `NEXT_PUBLIC_*` vars; full file
passes; synthetic file deleted). Credential files present, mode
600, lengths plausible (never printed). Code unchanged since the
Phase 5 battery — the verified test/eval numbers stand (API
252/2, web 45, build 0, eval v1 PASS, eval-rw gates PASS, E2E 32);
financial safety rules (deterministic matching, Decimal money,
mock ERP, human approval, audit chain) are intact by the
unchanged tree.

**Prepared:** `docs/github-repo-setup.md` — exact commands to
create the private repo and push (gh or dashboard + git), the
name check (both `payablefix` and `ap-invoice-exception-agent`
free under `riphahsahiwal`, checked read-only; `gh` 2.102.0
installed), verification steps, and the image + CLI alternative.
Nothing executed.

**Two doc corrections:** `LLM_DAILY_CALL_CAP` removed from
`pilot-env-values.md` — the app never reads that variable
(no match in src/tests/Makefile/scripts) and with
`LLM_PROVIDER=none` no LLM call can happen; setting it would do
nothing. Template comment fixed (demo accounts were never created
on hosted — the old "must be DELETED" wording was wrong).

**Founder actions now (in order):** Supabase — create the 2 Auth
users + revoke the exposed PAT; GitHub — pick the repo name and
approve the private repo + push; Render — approve blueprint +
secrets; Vercel — approve Pro $20/mo + project creation; confirm
RTO/RPO (RPO ≤ one session, RTO 4 h recommended) and the backup
decision. Each external step executes only on its own explicit
approval, then gets verified and recorded here.

## 2026-11-15 ~23:55 PKT — Founder Launch Execution Plan delivered; waiting on founder decisions (no deploy)

At the founder's order, Phase 5 was consolidated into a single
execution plan: `docs/FOUNDER-LAUNCH-PLAN.md`. It covers pilot
accounts, credential security, free-tier manual backups, Render +
Vercel deployment (prepare only), RTO/RPO recommendations, the
screen-reader walkthrough, the Vercel licensing verdict, and a
fresh final-readiness recheck — with a VERIFIED / NEEDS MY ACTION
/ NOT READY separation. Nothing deployed, nothing paid for, no
push. The plan is the live document; the Phase 5 decision report
stands as the record of what was verified then.

**Fresh recheck tonight (~23:55):** replacement credential works
(project read 200, ACTIVE_HEALTHY); 6 hosted migrations applied
(auth stub excluded); app role non-superuser/no-bypass; FORCE RLS
20; DELETE grants exactly {exceptions, invoice_lines,
match_results}; counts 22/66/0/21; bucket `invoice-originals`
private; JWKS answers (ES256); secret scan clean (no tokens, no
long JWTs in tracked files; `.env` ignored); tree clean at
`b3ab483`. Two check-script mistakes found and fixed (not product
bugs): the hosted migration table records `filename`, not
`migration_name`; the JWKS fetch needs retries (proxy truncates
responses).

**New blocker found in the recheck: the repo has no remote**
(36 local-only commits). Render Blueprints and Vercel imports
deploy from a connected Git repo, and there is none — the
blueprint cannot be applied until the founder approves either
(a) a private GitHub repo the history is pushed to once
(recommended), or (b) a prebuilt-image + CLI deploy. The launch
plan §4.1 carries this; decision 10 now includes it.

**Vercel verdict (verified against Vercel's fair-use guidelines
via multiple Nov 2026 pricing reviews quoting Vercel's own
docs): Hobby is NOT appropriate for this commercial pilot**
("Hobby teams are restricted to non-commercial personal use
only"). Pro is $20/month (1 seat + $20 credit); recommended
pilot cost is $20/month flat. New checklist decision 11.

**Checklist updates:** decision 3 rewritten (no automatic
backups on free — the old "daily backups / RPO ≤ 24 h" text was
wrong); decision 9 count corrected (16 automated a11y checks,
not 13); decision 10 gains the repo prerequisite; decision 11
added.

**Founder decisions outstanding (priority order):** (1) pilot
user list; (2) revoke the chat-exposed PAT; (3) backup decision
(manual dumps vs Pro); (4) Vercel plan (Pro recommended);
(5) deploy approval incl. the code path; (6) RTO/RPO targets
(recommended RPO ≤ one session, RTO 4 h); (7) screen-reader
walkthrough. Waiting on the founder — no further work until
decisions land.

## 2026-11-15 ~23:05 PKT — Phase 5: PayableFix Controlled Pilot Launch — technical work COMPLETE; founder decision report delivered, six founder actions outstanding

Phase 5 order (founder, 19:50 PKT): audit, founder onboarding prep,
security, deployment readiness, operational readiness docs, final
verification, founder decision report. All seven workstreams done.
Full report: `docs/phase5-founder-decision-report-2026-11-15.md`.
Nothing deployed, nothing paid for, no push.

**Audit fixes (all verified):** the pilot-users template created a
NEW tenant — now targets the existing seeded "PayableFix Pilot" by
name, fails loudly on a missing tenant or user, idempotent
(`ON CONFLICT DO NOTHING`); tested hosted-negative (friendly RAISE,
0 memberships) and local happy-path (count 6 unchanged, approver
limit 500000). Env validator now requires `STORAGE_BACKEND=supabase`
+ service-role key (rejects `sb_secret_` format). Checklist
decisions 1 + 6 closed; `pilot-env-values.md` "still open" tail
rewritten.

**Security:** replacement PAT verified in use (project read 200,
ACTIVE_HEALTHY). Secret scan clean: full Git history, tracked
files, logs — no `sbp_`/`sb_secret_`/`sb_publishable_`, no long
JWTs; `.env` gitignored; `.env.pilot.example` placeholders only.
**Still owed by the founder: revoke the chat-exposed PAT.**

**Deployment readiness re-verified live:** 6 migrations, FORCE RLS
on 20 tables, app role non-superuser/no-bypass, DELETE exactly
{exceptions, invoice_lines, match_results}; counts 22 invoices /
66 audit / 0 memberships / 21 vendors; audit chain PASS (trigger
re-checked); `render.yaml` confirmed (free, autoDeploy false).

**Operational docs (4 new, reviewed + corrected):**
`pilot-onboarding-guide.md`, `pilot-backup-restore.md`,
`screen-reader-checklist.md`, `pilot-rollback-incident-response.md`.
Corrections applied during review: backup doc + smoke-test §D
rewritten for the free-tier truth (below); onboarding guide fixed
(template note + `POST /api/v1/audit/verify` path); rollback doc
endpoint paths; screen-reader checklist counts (axe 4 tests, 16
automated checks total — the "5 tests / 13 total" in older docs was
a counting error; git history shows 4 axe tests since Phase 2 P4,
nothing lost).

**CORRECTION — Supabase free tier has NO automatic backups**
(verified against current pricing, Nov 2026). Daily backups with
7-day retention are Pro ($25/mo). The Phase 4 assumption of daily
hosted backups was wrong. Pilot backup is manual `pg_dump` from a
machine that can reach the DB (founder's machine or Render shell —
not this VM, proxy-blocked) + same-day bucket copy; RPO is "since
the last manual dump". Free projects also pause after 7 days
without activity. Paid options: Pro $25/mo (backups + no pause),
Render Individual $7/mo (no sleep), Vercel Pro $20/user/mo
(Hobby forbids commercial use — flagged as a founder decision).

**Final verification (this evening, after two VM replacements
wiped the Postgres packages; rebuilt from the apt cache, DB
restarted detached):** lint exit 0 (ruff + mypy clean, eslint 0
errors + 1 pre-existing warning); **API 252 passed / 2 skipped**
(first run showed 251/3 — one MCP test skipped on a transient
DB-unavailable fixture hit against the freshly restarted DB;
full re-run confirms 252/2, the Phase 4 baseline); web 45 passed;
`pnpm build` exit 0; eval v1 all gates PASS (FAA 0.0); eval-rw
gates PASS (FAA 0.0, reason checks pass) with overbilling recall
0.5833 on scans (measured, not gated — OCR stays NOT
production-ready, pilot stays text-layer); **E2E 32 passed**.

**Founder actions outstanding (priority order):** (1) pilot user
list (clerk + approver, limit 500,000 PKR starting point);
(2) revoke the chat-exposed PAT; (3) backup decision (manual
dumps vs Pro); (4) deploy approval (Render then Vercel, then
CORS + API redeploy); (5) RTO/RPO targets; (6) screen-reader
walkthrough before opening. After 1–4: agent runs the filled
membership SQL, supports the deploy, runs the hosted smoke test
incl. the 6-item login checklist + backup drill, closes Phase 5.

## 2026-11-15 ~19:05 PKT — Phase 4 hosted preparation COMPLETE; deployment + pilot users still need founder action

All five priorities from the founder's 18:45 follow-up order are done
and verified. Full report: `docs/phase4-report-2026-11-15.md`.

**Verified live:**
- **P1 storage wiring (commit `cf758d7`):** Supabase Storage backend
  (`STORAGE_BACKEND`, `SUPABASE_SERVICE_ROLE_KEY`, fail-closed at
  startup), tenant-scoped keys `{tenant_id}/{invoice_id}/{sha}{ext}`,
  no migration needed (`supabase:<key>` marker in `storage_path`).
  Live against the real bucket: upload → download byte-identical
  (md5 match), cross-tenant download 404 (never the bytes), deletion
  verified, bucket left with 0 file objects. Bucket failure fails the
  whole upload — no orphan invoice.
- **P2 hosted synthetic data:** 21 vendors, 60 POs, 80 GRNs, 15
  contracts, 22 invoices, 14 exceptions, 66 audit events — all counts
  match local; tenant renamed "PayableFix Pilot"; no demo accounts, no
  memberships. Isolation with populated data: pilot member sees pilot
  rows only, other tenant sees only its 1 vendor, no context sees 0.
- **P3 audit verification:** hosted hash chain intact (66 events
  recomputed with the app's own functions); coverage complete; the
  append-only trigger blocks UPDATE.
- **P4 operational validation:** `docs/hosted-smoke-test.md` — pre-deploy
  checks verified, deployed-API checks B1–B14, mandatory 6-item login
  checklist, backup/restore as a dashboard operation.
- **P5 deployment preparation:** `render.yaml` verified as a blueprint
  (free plan, autoDeploy off) and updated with the storage settings;
  Vercel needs no config file. Nothing created, nothing deployed.

**Final validation (re-run by the parent, not taken on trust):** lint
exit 0; **API 252 passed / 2 skipped** (was 232 — +16 unit, +4 mocked
integration storage tests); web 45 passed; eval v1 all gates pass;
eval-rw not re-run (no extraction/matching code changed; last state
FAA 0.0, recall 0.75, reason gate FAILED — gate not loosened, OCR
stays not production-ready).

**Still founder-side, in order:** (1) pilot user list (emails, roles,
approval limits — starting point one clerk, one approver, limit
500,000 PKR); (2) revoke the chat-exposed PAT in the dashboard;
(3) deploy approval (Render + Vercel); (4) RTO/RPO targets;
(5) real screen-reader walkthrough before opening. Later rounds only:
OCR host decision, real documents for the OCR eval set. After the
deploy: hosted smoke test incl. the 6-item login checklist, backup
drill, then Phase 4 closes.

## 2026-11-15 ~18:41 PKT — Phase 4 hosted pilot: platform verified, pilot data + deploy still open

Phase 4 (ordered 2026-11-15 17:56 PKT, restated 18:23 PKT) moved the
product from local MVP into a real hosted Supabase project. Full report:
`docs/phase4-report-2026-11-15.md`. Product name is now **PayableFix**.

**Verified live:** project `ap-invoice-pilot` (ref `aizmwpvdherbyuznpzur`,
Singapore, free Nano, Healthy); Management API token connected and
verified (project read 200); 6/6 migrations applied in order (local auth
stub correctly skipped); app role `ap_invoice_app` with FORCE RLS on 20
tables, DELETE exactly `{exceptions, invoice_lines, match_results}`;
tenant-isolation probe returns 0 rows with no context; real Supabase
Auth verified at API level (password grant 200, ES256 JWT matching JWKS,
`/api/v1/auth/me` 200 with membership, 403 without); private Storage
bucket `invoice-originals` created, unauthenticated access returns 400;
Render + Vercel values prepared in `docs/pilot-env-values.md`.

**Still open:** web UI login (environment-blocked; founder chose Option 2
— verify after the pilot deployment, with the mandatory 6-item login
checklist on the post-deploy smoke test; no tunnel, no deploy without
approval); storage API wiring (in progress, tests first, verified against
the real bucket); seeding + pilot accounts (needs the pilot user list);
audit hash-chain + upload/download verification on hosted; hosted smoke
test + backup drill; deploy approval not granted; the chat-exposed token
must be revoked in the dashboard.

## 2026-11-15 ~17:20 PKT — Phase 3 final validation complete; pilot waits on founder access + decisions

Phase 3 (ordered 2026-11-15 16:02 PKT) closed the remaining pilot
blockers that did not need the founder. Items 1–4 done and committed
(`4616a53`, `dc57a0b`, `815cede`, `9ed35cc`); item 5 is blocked on
founder access (no hosted Supabase project exists yet); items 6–8
are this validation, the doc updates and the approval checklist.

**What landed:**
- **Item 1 — web login on Supabase Auth:** `@supabase/supabase-js`
  2.119.0; session in a SameSite=Lax cookie (not localStorage),
  mirrored into the existing `ap_token` cookie; 15 new Vitest tests.
  Live verification still owed (item 5). The session cookie is the
  same exposure class as `ap_token` — HttpOnly SSR cookies remain
  a planned hardening, not done.
- **Item 2 — `render.yaml` APP_ENV fixed:** blueprint now sets
  `pilot`; `prod` added to the hosted set in `config.py` so the old
  value can never silently disable the guards again. 3 new config
  tests. Security finding G CLOSED.
- **Item 3 — structured logging:** JSON lines with request IDs,
  whitelisted fields, secret redaction; `/health` excluded; 11 new
  tests. Security finding H CLOSED; observability finding 1 done.
- **Item 4 — accessibility checks complete:** screen-reader tree
  audit (8 tests) + Tab order, 200% zoom + 320px reflow (4 tests),
  13/13 pass. Four real reflow defects fixed (scrolling tables,
  `.main` width:100%, grid `min-width: 0`, breaking file hashes).
  A real NVDA/VoiceOver walkthrough is still founder-side.
- **Item 5 — hosted validation script ready, unrun:**
  `scripts/validate-hosted-supabase.sh` (check-only + apply, drift
  guard on the migration list). Needs the founder's Supabase project.

**Final validation on the final tree:**
- `make lint` exit 0 (ruff + mypy + eslint + prettier).
- API tests: **232 passed, 1 skipped** (`p3-test-api-final.log`;
  the skip is the real-PaddleOCR test).
- Web tests: **45 passed** (`p3-test-web-final.log`).
- `make eval` (v1, 200 cases): all gates pass
  (`p3-eval-final.log`).
- `make eval-rw` under Tesseract 5.3.4 (98 cases): false
  auto-approval **0.0**, overbilling recall **0.75**, line accuracy
  1.0 — `reason_checks_pass` gate **FAILED** again (same 3 false
  positives as Phase 2: 1 clean scan TAX_MISMATCH + 2 vendor
  misreads). Gate NOT loosened; OCR stays not production-ready;
  pilot stays text-layer (`p3-eval-rw-final.log`,
  `eval/reports/rw/2026-11-15.json`).
- Playwright E2E: **32 passed (1 setup + 31 browser), 0 failed**
  (`p3-e2e-final3.log`). The first full run failed 4/32 — all four
  were my new specs re-uploading fixture files the older specs had
  already uploaded in the same run (duplicate 409, correct app
  behaviour, test-data collision). Fixed by extending the fixture
  generator to 11 files (`clean-8`–`clean-11` for the new specs)
  and re-running: 31/32. The last failure was a flaky swallowed
  click in `openExceptionFromInvoice` (React Query replaced the
  link node between the visibility check and the click); fixed
  with a 3-attempt retry loop. Third run: 32/32.
- `pnpm build` exit 0 (`p3-build-final.log`).

Approval checklist: `docs/founder-approval-checklist.md` — 10
founder decisions (Supabase project + access, pilot users/limits,
RTO/RPO, OCR host, real-doc eval set, file storage, token
lifetime, Phase 0 interviews, screen-reader walkthrough, deploy
approval) with options, cost ($0 throughout) and recommendations,
plus the exact remaining actions in order. Nothing is deployed;
no real data, no ERP connections, no paid resources.

## 2026-11-15 ~15:55 PKT — Phase 2 final validation complete; report written

**Final validation on the final tree (commits through `f6573ad`):**

- `make lint` exit 0 (ruff + mypy + eslint + prettier).
- API tests: **218 passed, 1 skipped** (282s, log
  `final-test-api.log`; the 1 skip is the real-PaddleOCR test,
  engine broken on this VM). 219 collected: +2 new P5 tests vs P2,
  and one real-engine OCR test that was skipped at P2 now passes
  (rapidocr/tesseract).
- Web tests: **30 passed** (`final-test-web.log`).
- `make eval` (v1, 200 cases): all gates pass — field F1 1.0,
  line accuracy 1.0, duplicate recall 1.0, overbilling recall 1.0,
  false auto-approval 0.0 (`final-eval.log`).
- `make eval-rw` under Tesseract 5.3.4 (98 cases): false
  auto-approval **0.0**, overbilling recall **0.75**, line accuracy
  1.0 — but the `reason_checks_pass` gate **FAILED** (1 clean scan
  falsely flagged TAX_MISMATCH + 2 vendor misreads; all false
  positives, safe direction). Gate NOT loosened; OCR stays not
  production-ready; pilot stays text-layer
  (`p5-eval-rw-tesseract2.log`, `eval/reports/rw/2026-11-15.json`).
- Playwright E2E: **20 passed (1 setup + 19 browser), 0 failed**
  (`final-e2e2.log`). The first attempt failed 2/20 because
  `pnpm build` had been run while `next dev` was serving, which
  corrupted the dev server's `.next` cache (all `/_next/static/*`
  404, no client JS at all). Root-caused with a browser probe,
  fixed by killing the servers, removing `.next`, and letting
  `make e2e` start its own servers; recorded in AGENTS.md.
- `pnpm build` exit 0 (`final-build.log`).
- VM replacement at ~15:09 PKT killed the first Tesseract eval-rw
  run and the in-flight API suite; Postgres/Tesseract reinstalled
  from the local apt cache, cluster + data intact, servers
  restarted, runs repeated — nothing lost.

Phase 2 report: `docs/phase2-report-2026-11-15.md`. Phase 2 is
COMPLETE as technical work; the pilot now waits on founder
decisions (deploy approval, live Supabase project + keys, pilot
users/limits, RTO/RPO, OCR host, real documents for the OCR eval,
`render.yaml` APP_ENV fix, web login wiring to Supabase Auth).

## 2026-11-15 ~14:30 PKT — Phase 2 production-readiness work complete (priorities 1–5), final validation pending

Founder order 2026-11-15 11:16 PKT: close the remaining technical
blockers before requesting deployment approval. Constraints: no
deploy, no real ERP, no payments, no real customer data, no
weakening of deterministic rules or human approval, no test/gate
loosening. All five priorities implemented and verified; work
committed locally (no push). Full write-up:
`docs/phase2-report-2026-11-15.md` (to be written at the end of the
final validation).

- **P1 — RLS app role + FORCE RLS (CLOSED).** Migrations
  `20261115130000_force_rls_app_role` (FORCE RLS on all 20 tenant
  tables; app role `ap_invoice_app`, DELETE scoped to
  `{invoice_lines, exceptions, match_results}`; MCP service user
  with unusable password) and `20261115130001_fix_auth_uid_empty_claims`
  (root cause: a committed `SET LOCAL` leaves
  `request.jwt.claims` as `''` for the rest of a pooled session).
  App runs as the app role; `DATABASE_URL` (app role) +
  `ADMIN_DATABASE_URL` (superuser, seed/migrations only). 12 new
  RLS app-role tests; API suite 185 passed, 2 skipped at P1
  re-validation. Commits `a46f62f`, `21c8a6b`, `c09e12d`.
- **P2 — Supabase Auth (CLOSED).** `supabase_auth.py` verifies both
  Supabase signing modes (HS256 via secret; ES256/RS256 via JWKS,
  1 h cache, stale-on-failure, unknown-kid refetch, fail-closed);
  checks signature, exp, `aud="authenticated"`,
  `iss={SUPABASE_URL}/auth/v1`. Stub refused in hosted envs; stub
  `/auth/login` returns 403 under Supabase Auth; memberships always
  from this project's DB under the caller's RLS context. Verified
  with locally signed tokens (no live project yet — founder step):
  15 unit + 12 integration tests. API suite 215 passed, 2 skipped.
  Commits `d5a5b98`, `c660029`, `655415b`. Open: the web login page
  still posts to the stub login — wiring to Supabase Auth is owed
  before pilot users can sign in via the web UI.
- **P3 — Docker build verified (CLOSED).** Dockerfile builds with
  buildah (`--isolation=chroot --storage-driver vfs`, docker
  format, 930 MB, HEALTHCHECK preserved). Plain `docker build` /
  `docker run` cannot execute on this VM — the sandbox blocks
  setns(2), proven empirically; registry pulls are flaky through
  the egress proxy (layers fetched with curl, hash-verified, and
  imported). One real bug found and fixed: the default storage dir
  resolved to `/storage` inside the image (Dockerfile now sets
  `STORAGE_DIR=/app/storage/invoice-originals`). Smoke-tested in
  the image: /health, login, list, upload → exception, file
  download byte-identical; pilot guard verified (stub refused in
  pilot; Supabase mode starts, login 403). Commit `2814a23`.
  **Pre-deploy fix flagged:** `render.yaml` sets `APP_ENV: prod`,
  which the startup guard does not recognise — change to
  `production` (or `pilot`) before applying the blueprint.
- **P4 — Pilot ops + accessibility (CLOSED).** `validate-pilot-env.sh`
  (fails on placeholders, superuser DB URL, non-pilot APP_ENV);
  `pilot-users.template.sql` (structure only, founder fills in);
  `backup-scheduled.sh` + `backup-cron.txt` (daily 02:00, 7 daily +
  4 weekly; restore 5 s, restore+verify 8 s on dev data, retention
  pruning verified); accessibility review (2 findings fixed:
  duplicate `<main>` landmarks on 9 pages; exceptions list linked
  by truncated UUID — now the invoice number; a11y spec now
  asserts zero violations at any impact, 5/5 pass); observability
  review (request IDs/health/metrics exist; gap: no application
  logging — recommendation, not implemented). Commit `6da5678`.
- **P5 — OCR safety (CLOSED).** Text-layer pilot default verified
  end to end (`.env.pilot.example`, `render.yaml`, Dockerfile all
  `text_layer`; new service-level test: a real image-only PDF
  uploads as `failed` + `extraction_failed` audit event under
  `text_layer`). Fail-safe probe over the 98-case RW set under
  Tesseract: 0 false auto-approvals; the 4 partly-missed faults
  (OCR read `PO-` as `P0-`) were still caught via
  `PRICE_ABOVE_CONTRACT` → exception; 6 rotated docs refused, not
  guessed. Fresh Tesseract RW eval (2026-11-15 ~15:26, after the
  first attempt died with a VM replacement): overbilling recall
  **0.75**, FAA **0.0**, line accuracy 1.0 — but the
  `reason_checks_pass` gate **FAILED** (1 clean scan falsely
  flagged TAX_MISMATCH + 2 vendor misreads; all false positives,
  safe direction, gate not loosened). Conclusion: OCR is NOT
  production-ready; pilot stays text-layer. Real-document eval
  harness `eval/run_real_docs.py` (refuses in-repo datasets,
  validates labels, records the engine, gates FAA 0 + overbilling
  recall ≥ 0.95); it found and fixed a real runner bug
  (None-recall `TypeError` on sets with no duplicate/overbilling
  cases — gates now report "n/a"). No real document has been used.
  Full write-up: `docs/ocr-safety.md`.

Still founder-side: pilot user list + approval limits, RTO/RPO
targets, deploy approval, real documents for the OCR eval set,
Phase 0 interviews, web login wiring to Supabase Auth, the
`render.yaml` APP_ENV fix, a live Supabase project + keys.

## 2026-11-15 ~08:00 PKT — Product-hardening phase complete, validation re-run GREEN

**Founder-ordered hardening (7 priorities), all done and re-validated.**
`make lint` 0 · API suite **174 passed, 1 skipped** (was 146 — +28 new
tests) · web tests **30 passed** · Playwright E2E **18/18** · `make eval`
(v1, 200 cases) all gates pass · `make eval-rw` (98 cases) all gates
pass · `pnpm build` exits 0. Full write-up:
`docs/hardening-report-2026-11-15.md`.

1. **Correction interface complete.** PO number, vendor, all header
   fields and a full line editor (add/remove lines) in the invoice
   detail form; terminal-state guard (posted/rejected → 409
   INVOICE_TERMINAL); line validation (negative qty/price, tax rate
   outside 0–100 → 400); audit payload now records old→new per field
   (`lines[n].<field>`, line added/removed markers); unchanged values
   record no change rows. 6 new integration tests, green.
2. **Cumulative PO/GRN matching.** This invoice's qty + prior invoiced
   qty per PO line must not exceed qty received (2% tolerance kept);
   prior invoices counted in every status except `rejected`/`failed`
   (rejection releases the reservation); credit notes sum signed.
   Engine version 0.3.0 → **0.4.0**. 4 unit + 4 integration tests,
   green.
3. **OCR compared head-to-head on the same 9 frozen scans.**
   Tesseract 5.3.4: lines 16/16, fields 27/36, ~2.6s/page, 148 MB peak
   RSS. RapidOCR: lines 15/16, fields 27/36, ~10.2s/page, 652–693 MB.
   Tesseract is now wired as an `OCR_ENGINE=tesseract` option
   (subprocess, TSV word boxes) with unit tests; the Dockerfile notes
   the exact future change (not applied). **Production OCR readiness
   is NOT claimed** — synthetic scans only; overbilling recall on
   scans stays 0.5833 (fails safe to review). See
   `docs/ocr-comparison.md`.
4. **Concurrency/idempotency tests (7, green).** Concurrent duplicate
   upload, concurrent different invoices, concurrent same/conflicting
   decisions, repeated approval replay, concurrent same-key and
   different-key ERP posts. Two real fixes: the priority-1 edit had
   orphaned `DuplicateFileError.__init__` (every duplicate upload
   500'd — caught by these tests); concurrent different-key ERP posts
   could both post (stale snapshot) — fixed with `FOR UPDATE` +
   re-check + `ON CONFLICT DO NOTHING` replay in `post_draft`.
5. **Backup/restore drill PASSED** (`scripts/backup-drill.sh`).
   21 tables, counts matched; 7 stored documents hash-verified;
   audit chain intact (109 events, demo tenant). Finding: 22 of 29 dev
   invoices have a SHA but no stored file (seed rows) — must be zero
   in production. Runbook: `docs/backup-restore.md`.
6. **Security review done** (`docs/security-review.md`). Fixed: JWT
   startup guard (production/pilot/staging refuse the default or a
   <32-byte secret; 4 unit tests); login rate limit now per-account as
   well as per-IP (X-Forwarded-For is client-controlled); `.env.example`
   trimmed of keys no code reads. Open: **RLS bypassed by the
   superuser DB connection (HIGH)** — app connects as the local
   Postgres superuser; fix is a pilot step (non-superuser app role +
   FORCE RLS; MCP store must set an RLS context first). Tokens
   irrevocable, 8h lifetime; in-memory rate limiter is per-process;
   demo accounts share `demo1234` (dev only).
7. **Pilot prep done, nothing deployed** (`docs/pilot-prep.md`,
   `.env.pilot.example`, `scripts/db-create-app-role.sql`). Scope:
   founder's team only, synthetic seed data, mock ERP, LLM none, OCR
   text_layer for round one. 9 founder steps in order; 7-step smoke
   test; rollback = teardown.

**Validation re-run notes.** A second VM replacement hit mid-run
(~06:5x PKT; same signature — `postgres` user wiped). Recovered the
same way (apt reinstall; the runtime's own replay had already
restored the binaries). The re-run then failed the audit E2E test
twice — diagnosed from the Playwright trace, **not a code bug**: the
first navigation to `/invoices/[id]` after a fresh `next dev` start
cold-compiles that route (~8.6s on this VM), so the 10s `toHaveURL`
timeout in `e2e/helpers.ts` expired even though the upload had
already returned 202. Fixed by raising the timeout to 30s with a
comment; re-run on a cold `.next` cache: **18/18 green** (audit test
49.7s, confirming the >10s navigation). E2E fixture PDFs are
regenerated per run with a new ReportLab timestamp — reverted from
the tree; only the generator is the source of truth.

## 2026-11-15 01:35 PKT — Final validation GREEN, all work committed

**Final validation (priority 7): everything green.**
`make lint` 0 · API suite **146 passed, 1 skipped** · web tests
**30 passed** · Playwright E2E **18/18** · `make eval` (v1, 200
cases) all gates pass · `make eval-rw` (98 cases) all gates pass ·
`pnpm build` (production) exits 0. Commits `bb88d02`, `2610c0f`,
`f9519b4`, `187eef5` (local only, no remote). Working tree clean.

**One real bug found by the final full-suite run and fixed:**
the MCP server hashed audit rows over the inner payload only, while
the API hashes the full envelope — so any MCP read broke the chain
the verify endpoint checks (`verify_chain` now returns intact over
mixed API+MCP rows; the MCP chain test verifies with the contract
formula). Full write-up in the final report:
`docs/final-validation-report-2026-11-15.md`.

**Environment note:** the VM was replaced ~01:06 PKT mid-validation
(PostgreSQL binaries + `postgres` user wiped; `.pgdata` survived).
Recovered by reinstalling postgresql-16 16.15 + `chmod 711
/home/hatch`; recovery steps added to AGENTS.md. The E2E run also
needed `make db-reset` first (pytest's conftest leaves the test DB
in the state where `db-start.sh` exits 3 — known quirk).

## 2026-11-15 01:00 PKT — Real-world eval GREEN, security done, ADR-005 decided (priorities 3–5)

**Real-world eval (priority 3): all measured gates PASS.**
`frozen_test_rw-v1` (seed 43, 98 cases, `make eval-rw`): false
auto-approval **0.0**, field F1 **1.0** on all five fields, line-item
accuracy **0.9271**, no unexpected extraction failures. The 6 rotated
cases fail extraction by design (fail-safe, allowed). The v1 frozen
set (200 cases) re-run as a regression: all gates pass, field F1 1.0,
line accuracy 1.0, duplicate recall 1.0, overbilling recall 1.0,
false auto-approval 0.0. Reports: `eval/reports/rw/2026-11-15.md`,
`eval/reports/2026-11-15.md`.

The road to green found and fixed two real OCR bugs (both in
`extraction/ocr.py::_join_split_rows`, both pinned by unit tests):
(1) a row cut mid-cell (`MS-PLT ...|71|8500.00|` with the amount on
the next line) was dropped, losing the line and producing spurious
TOTAL_MISMATCH + TAX_MISMATCH — fixed by merging trailing-pipe
fragments with their numeric continuation; (2) the table header's
orphaned `SKU` cell merged with the first data row, corrupting it
into a header-looking line the parser skipped — fixed by never
merging a bare `SKU` line. Line accuracy rose 0.8906 → 0.9271 across
the fixes. Also fixed in the runner: field scoring for deliberately
omitted fields (None == None now matches) and alphanumeric-only
vendor comparison (OCR drops punctuation). The production-faithful
PO lookup (by extracted PO number, not the label) exposed the
`PO-` → `P0-` OCR misread as PO_NOT_FOUND — a correct fail-safe,
not a guess; the remedy is a PO-number correction path in the UI,
which does not exist yet (known gap, see below). Credit-note minus
signs now parse (parser `_AMOUNT`/`_LINE_WS` gained `-?`).

**Security (priority 4): all TESTING.md §8 items implemented.**
`tests/integration/test_security.py` (8 tests, green) + a unit test:
prompt injection in a line description and in a vendor name changes
no decision (faulty invoice stays an exception with the price
reasons; the stored explanation never repeats the injected text);
magic-byte mismatch rejected for .pdf/.png; viewer cannot upload;
viewer/clerk cannot post to ERP; unauthenticated file download 401.
Existing coverage stands: RLS 5/5, SoD, approval limit, idempotent
replay, audit tamper detection, cross-tenant file 404.

**Production readiness (priority 5): ADR-005 decided.**
Public demo runs text-layer only on Render free tier
(`OCR_ENGINE=text_layer`); the OCR worker is deferred to a founder
decision on a ≥1 GB free host. Evidence: RapidOCR peak RSS 652 MB
bare / 693 MB in-app (measured 2026-11-15), exceeding Render free
tier's 512 MB. Delivered: `docs/adr/0005-worker-hosting.md`,
`docs/deployment-architecture.md` (topology, secrets inventory,
founder deploy steps), `apps/api/Dockerfile` (slim, no OCR packages,
non-root, `/health` check), `render.yaml` (blueprint, validated as
YAML, applies nothing). The Dockerfile is **not build-verified on
this VM** — the Docker daemon cannot start here (no NET_ADMIN) — so
the first `docker build` is a deploy-time step. No deploy, no paid
resource created. `docs/DEPLOYMENT.md` updated (migration order,
`make eval-rw`, OCR/hosting rows, env-var notes); `TESTING.md` §7/§7b/§8/§9
and `PLAN.md` (ADR-005, security suite) updated.

**Known gaps carried into the final report:** PO-number / line-price
correction missing from the UI (frequent OCR path, not an edge case);
OCR synchronous in the upload request; no backup/restore drill (M4);
local JWT stub + disk storage are dev-only (hosted deploy uses
Supabase Auth + Storage); document viewer does not embed the real
PDF; multiple-invoices-per-PO still uncovered by the eval harness;
overbilling recall on scans is 0.5833 (price faults hidden behind
PO misreads fail safe to review, never to clear).

## 2026-11-15 00:30 PKT — OCR done and verified (priority 2); E2E green (priority 1)

**Acceptance met: `pytest` 133 passed, 1 skipped; `make lint` clean
(ruff + mypy + eslint); live scanned-PDF + PNG uploads verified
against the running API. Commit `4d8774e` (local only, no remote).**

**E2E (priority 1, commit `533303f`):** Playwright 18/18 green —
login, upload-clear, duplicate, exception-approve (clerk SoD 403 →
approver approves → ERP post), reject, audit chain verify, errors,
a11y (0 critical). Two real product bugs found and fixed: no CORS
middleware; stale exceptions list on invoice detail. Also shipped:
migration `20261114130003_explanation_source` (exceptions carry
`llm`/`template` source; backfilled `template` under
`LLM_PROVIDER=none`).

**OCR (priority 2, commit `4d8774e`):** `OCR_ENGINE=rapidocr` by
default — RapidOCR runs the PP-OCR models locally via ONNX Runtime
(`rapidocr-onnxruntime==1.4.4`, `[project.optional-dependencies] ocr`
in `pyproject.toml`). The PaddleOCR cloud skills need a
`PADDLEOCR_ACCESS_TOKEN` that does not exist, and the local
`paddleocr` 3.7.0 + `paddlepaddle` 3.3.1 package installs but fails at
inference on this VM (`NotImplementedError ... onednn ... PIR`;
`FLAGS_use_onednn=0` and `FLAGS_enable_pir_api=0` both tried, no
effect). The `paddleocr` engine value stays supported in
`extraction/ocr.py` for environments where PaddlePaddle works; its
real-engine test skips on the known executor failure.

What OCR does: scanned PDFs and PNG/JPG go through the same
deterministic parser and matching rules as text-layer PDFs, with
`method="ocr"`; NFKC normalisation (full-width `）` → `)`,
`丨` → `|`); table rows split across 2–3 OCR lines are re-joined
(fixpoint); fuzzy `Total`/`Subtotal` labels (`Tota1`) parse at
GUESSED confidence; OCR recognition scores cap field confidence, so
uncertain fields fall below the 0.70 threshold and force review.

**Safety finding, fixed in the same commit:** live OCR on a generated
scan parsed 0 line items (row segmentation) while header totals were
internally consistent — and the matcher had NO zero-lines guard, so
such an invoice could have auto-cleared unverified. Added the guard
in `domain/matching.py`: zero parsed lines always produce
`LOW_CONFIDENCE_FIELD` (`field: lines`) → exception → human review.
Unit test `test_match_no_lines_never_clears` pins it.

**Live proof (running API, dev DB):** scanned PDF OD-8629 (Office
Depot PK, total 2,575,586.00) → `method: ocr`, both lines parsed
(PAP-A4 ×166, INK-BK ×162), status `exception` (unknown vendor/PO —
correct, the generated vendor is not in the seed). PNG upload of the
same invoice → same result. 100-DPI poor scan → total confidence
0.4694, `LOW_CONFIDENCE_FIELD`, status `exception` — never
auto-approved; the poor scan also misread SKU `PAP-A4` as `Paper`
at 0.91 confidence, which deterministic PO-line matching would
reject for a known PO (defence in depth: confidence catches
uncertainty, matching catches confident value errors).

**Test-harness bug found by the OCR run:** the integration conftest
hardcodes its migration list and was missing `0003`, so 15
integration tests 500d (`column "explanation_source" does not
exist`). Fixed in conftest; AGENTS.md records that the conftest
list and `scripts/db-migrate.sh` must be kept in sync with every
new migration.

**Known OCR limits:** synchronous in the upload request (seconds per
page); word boxes are split proportionally from line boxes (approximate
provenance); models download on first use; PaddleOCR proper is
unverified on this VM. Real-world accuracy (varied layouts, rotations,
poor scans) is priority 3 — the eval harness now has a rendered-scan
path to build on.

## 2026-11-14 18:55 PKT — Founder priorities done: RLS fix, real LangGraph, live workflow

**Acceptance met: `uv run pytest tests/ -q` 122 passed, 0 failed; `make lint` clean; `make ci` green; live end-to-end workflow demonstrated against real Postgres + live API.**

1. **RLS infinite recursion fixed.** Corrective migration `supabase/migrations/20261114130002_fix_memberships_rls.sql` (v1 untouched) drops and recreates `memberships_read_own` as `user_id = auth.uid()` only. Applied to both dev and test DBs; added to the test fixture's migration list. `tests/integration/test_rls.py` 5/5 pass: cross-tenant list/detail → empty/404, cross-tenant INSERT denied, own-tenant reads allowed.
2. **Real LangGraph integration.** `services/invoices.py::_explain` now builds the flat evidence `{"invoice_number","vendor_name","currency","findings":[{reason_code,evidence,variance_amount}]}` (with the key mappings the graph's sentence builder needs: `contract_ref`→`clause_ref`, `invoice_tax`→`tax_total`, `invoice_currency`→`currency`), calls `explain_exception(...)` then `confirm_explanation(..., approved=True)` before persisting. The duplicated local `_template_explanation` and its `PROPOSED_ACTIONS` table were **deleted** — no silent fallback remains. Live proof: "Unit price PKR 1,150.00 exceeds contract price PKR 1,000.00 (+15.0%) for RB-100 (contract cl.5.1)." + "Request a credit note for PKR 1,500.00 from the vendor." A test asserts the graph's exact sentence format.
3. **Live workflow verified** (`smoke-workflow.sh`, log in `smoke-workflow.log`): `make seed` → login clerk → upload `eval/datasets/samples/sample-03.pdf` (real PDF extractor: vendor Alpha Steel Ltd, invoice AS-2758, 2 lines, confidence 0.990) → PATCH po_number to seeded PO-2026-0001 → matched/clear → PATCH price 1150 → exception (PRICE_ABOVE_PO + PRICE_ABOVE_CONTRACT, graph explanation) → clerk decision 403 → approver approves both → approved → ERP post MOCK-38BA61681706, replay → `replayed: true` → `POST /audit/verify` intact (80 events).
4. **Earlier batches finished in the same pass:** txt import (`extract_invoice_txt`), integration-test `__init__.py`, 11 mypy errors (mypy clean, 37 files), PATCH fields accepts the frontend's exact shape (flat headers + lines without description/tax_rate) **and** `po_number` (found by the smoke test: `po_number` is not an invoices column — it lives in the extraction run's `raw_output`, so PATCH now updates it there; `get_invoice_detail` also exposes it), `GET /invoices/{id}/file` (live 200, application/pdf), metrics renamed to `counts_by_status`/`open_by_reason`, `match.findings` top-level, extraction `field_bbox`/`raw_text` in detail (raw_text now stored in `raw_output`), test expectation `1000` → `1000.0000`, `.github/workflows/ci.yml` written.
5. **Ruff: 0 errors** (was 75+). B008 → `Annotated[...]` across all API routers (FastAPI requires defaults outside `Annotated`: `Query()`/`Header()` carry no default inside, `= <default>` outside); BLE001 → justified `# noqa`; SIM102/SIM117/SIM101 fixed; `ruff format` applied.
6. **Caveats:** root `.env` `DATABASE_URL` still points at the dead Supabase-local port 54322 — one-line fix needed (`DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_dev`); all verification ran with `DATABASE_URL` exported in the shell. `make lint`/`make ci` need `uv` + `pnpm` on PATH (`~/.local/bin` + `~/.local/share/pnpm/bin`). `make ci`'s echo still says "E2E/eval/seed are NOT IMPLEMENTED" — stale Makefile text (seed IS implemented). All 5 eval sample PDFs are labelled clean; the price-above-contract case in the smoke run was produced via PATCH field correction, not a faulty sample PDF.

## 2026-11-14 18:15 PKT — Document AI complete and verified (M1/F2/F10)

- **Extraction + eval DONE and independently re-verified by the
  orchestrator:** `extraction/` (pdfplumber text layer + PyMuPDF
  fallback, per-field confidence + bbox), `eval/generator.py` (200
  frozen cases, 8 faults × 25, seed 42, `labels.json`), `eval/runner.py`.
  Re-ran: **19 unit tests passed**; `eval/reports/2026-11-14.md` shows
  all gates PASS — field F1 **1.0** on all five fields, line-item
  accuracy **1.0** (383/383), duplicate recall 1.0, overbilling recall
  1.0, **false auto-approval rate 0.0**. Honest scope: these are
  synthetic clean-layout PDFs — the numbers prove the pipeline on the
  frozen set, not real-world accuracy.
- **Bugs the eval caught and fixed:** generator printed 2dp but labelled
  4dp (24 mismatches); parser false-positive on prose invoice numbers;
  runner GRN linkage (first run: false auto-approval 0.1429 — fixed by
  passing PO-line ids; engine itself was correct).
- **Backend fixes forwarded** (in the backend agent's queue): `.txt`
  import name (`extract_invoice_txt`, not `extract_invoice_text`),
  integration-test relative import breaking `make test-api` collection,
  11 mypy errors. `psycopg-pool` added to `pyproject.toml` by the
  orchestrator and `uv sync` re-run (3.3.3 installed).
- **NOT done:** PaddleOCR runtime — by design for the MVP; PNG/JPG and
  scanned PDFs raise `ExtractionError` → manual entry. Adding OCR needs
  a founder decision (token + install).
- Backend, Frontend, AI/MCP agents still running.

## 2026-11-14 18:20 PKT — AI/MCP complete and verified (M3/F7/F8)

- **LangGraph explanations + MCP server DONE and re-verified:** 31
  unit tests passed on re-run (18 explainer + 13 MCP). Explainer is a
  real `StateGraph` (MemorySaver checkpoint, `gather_evidence →
  draft_explanation → human_review` via `interrupt()`); template path
  cites only evidence values (citation validator) and never changes a
  verdict/amount/permission. MCP server is `mcp` 2.3.0 (`FastMCP`
  renamed to `MCPServer` in that version) with exactly the six read-only
  tools from API.md §10; live stdio smoke (initialize + tools/list +
  tools/call) returned real invoice AS-2291 data. Every MCP call writes
  an audit row.
- **Backend fixes forwarded** (second batch): `_explain` passes the
  wrong evidence shape so the LangGraph graph never runs in the invoice
  flow (silent fallback); RLS infinite recursion in the v1
  `memberships_read_own` policy (needs a corrective migration, v1 is
  frozen); integration-test expectation `"1000"` vs `"1000.0000"`.
- Full suite at last AI/MCP check: **115 passed, 4 failed** — all 4
  backend-owned (the items above + earlier fixes). Backend agent still
  working through both fix batches; Frontend agent still running.

## 2026-11-14 18:50 PKT — MVP VERIFIED end to end (M1 + M2 + M3)

- **Backend complete:** `pytest tests/ -q` **122 passed, 0 failed**
  (re-run independently by the orchestrator); `make lint` clean
  (ruff 0 errors, mypy 37 files, eslint clean); `make ci` green
  (lint + 122 API + 30 web tests).
- **RLS fixed:** corrective migration
  `20261114130002_fix_memberships_rls.sql` drops the self-referencing
  `memberships_read_own` policy (`user_id = auth.uid()` only), applied
  to dev + test DBs; `test_rls.py` 5/5 — cross-tenant list empty,
  detail 404, INSERT denied, own-tenant reads allowed, API-level
  isolation.
- **LangGraph runs in the real flow:** `_explain` builds flat evidence
  and calls `explain_exception` + `confirm_explanation`; the duplicated
  local template was deleted. Live proof: stored exception text
  "Unit price PKR 1,150.00 exceeds contract price PKR 1,000.00
  (+15.0%) for RB-100 (contract cl.5.1)." — the graph's sentence
  format, asserted by test. Caveat: the v1 schema has no
  `explanation_source` column, so the API cannot yet return
  `explanation_source` as API.md §5 shows; add it in a later migration
  if the field is wanted.
- **Live workflow re-run by the orchestrator** (`smoke-workflow.sh`,
  log `_bootstrap-logs/my-smoke-run2.log`, exit 0): seed → clerk login
  → upload clean PDF (matched, 0 findings) → PATCH price 1150 →
  exception (PRICE_ABOVE_PO + PRICE_ABOVE_CONTRACT, graph explanation)
  → clerk decision 403 (segregation of duties) → approver approves
  both → approved → ERP post MOCK-38BA61681706, replay `replayed: true`
  (idempotent) → `POST /audit/verify` **intact, 80 events checked**.
  File download `GET /invoices/{id}/file` → 200 PDF.
- **Orchestrator fixes found during verification:** root `.env`
  `DATABASE_URL` pointed at database `postgres` on dead port 54322
  (seed failed `UndefinedTable`); fixed to
  `127.0.0.1:5432/ap_invoice_dev`, plus the same stale default in
  `config.py` and `.env.example`. `make seed` now works with no env
  export: 21 vendors, 60 POs, 80 GRNs, 15 contracts, 22 invoices,
  14 exceptions. Makefile CI echo corrected (seed/eval are implemented).
- **Still open:** `make e2e` (no Playwright journeys yet — the next
  verification step); PaddleOCR runtime (founder decision); Superpowers
  / Context7 / GitHub-Figma (pending user action); ADR-005; interviews;
  deployment (no deploy done — local only).
- Backend, Document AI, Frontend, AI/MCP agents all complete. Next:
  E2E journeys + security/a11y pass (M4), then deployment instructions
  (M5).

- **All screens DONE and re-verified:** 30/30 Vitest tests passed on
  re-run, `tsc --noEmit` clean, `pnpm lint` 0 errors, `pnpm build`
  passes with 11 routes (login, dashboard, invoices + detail, exceptions
  + detail, approvals, master data, audit, settings). App shell, auth
  provider, typed API client, evidence panel, audit timeline, keyboard
  shortcuts (J/K/A/R//), decision form with required reason +
  Idempotency-Key, CSV export via fetch+blob.
- **NOT yet verified live:** no page has run against a live API (backend
  was still scaffold when the frontend agent started); all tests use
  mocked fetch. Live smoke test is the orchestrator's next step once
  the backend fixes land.
- **NOT done:** Playwright E2E journey (no browser installed here —
  belongs to integration); true PDF embed — needs the backend's
  `GET /invoices/{id}/file` endpoint (requested from backend agent;
  viewer currently shows extracted text + bbox coordinates as text).
- Frontend open questions forwarded to backend: PATCH fields body shape
  (flat headers + lines array), metrics field names, exception
  `invoice_id`.
- Backend agent is the only one still running.

## 2026-11-14 18:24 PKT — Founder priority: RLS + real LangGraph + full workflow

- Founder asked for three items explicitly, in this order: (1) RLS
  infinite recursion fixed via corrective migration + tenant-isolation
  tests incl. cross-tenant access attempts; (2) LangGraph running in
  the real invoice flow (no silent template fallback); (3) complete
  workflow verified end to end (upload → extraction → matching →
  exception → explanation → human approval → audit log).
- Orchestrator confirmed the recursion in v1 §328: policy
  `memberships_read_own` queries `memberships` inside its own USING
  clause. Corrective migration must drop the self-reference (v1 is
  frozen). Priority message sent to the backend agent with exact
  acceptance criteria (`pytest tests/` 0 failures, `make lint` clean,
  `make ci` green, live workflow demonstrated with real output).
  Backend agent was already working on these items; it is actively
  running (last activity seconds ago). Orchestrator verifies the
  workflow itself once it reports.

- **Database blocker RESOLVED (free, no paid service):** local PostgreSQL
  16.15 installed via apt, verified live at `127.0.0.1:5432` with
  databases `ap_invoice_dev` / `ap_invoice_test` (user `postgres`).
  Docker daemon remains blocked in this VM (no `NET_ADMIN`); no hosted
  Supabase project was created (would need the founder's account).
  Local-dev deviations (JWT auth instead of Supabase Auth, disk storage
  instead of Supabase Storage) are documented in
  `docs/implementation-contract.md` §0–§1 and keep the Supabase schema
  unchanged, so the same migrations apply to real Supabase later.
- **Contract written:** `docs/implementation-contract.md` — DB/auth,
  canonical reason codes, match-engine + extraction + explainer + MCP
  interfaces, file ownership per agent, financial-safety rules.
- **Dependencies installed and verified:** API — psycopg 3.3.9, PyJWT
  2.15.1, pdfplumber 0.11.10, PyMuPDF 2.1, langgraph 1.2.22,
  langchain-core 1.8.0, mcp 2.3.0, reportlab 5.1.0, hypothesis
  6.170.15 (`uv sync` exit 0). Web — @tanstack/react-query 5.107.1,
  lucide-react 1.73.0 (`pnpm add` exit 0).
- **Four specialist agents dispatched in parallel** (exclusive file
  ownership, shared contract): Backend/Database (M1 core, auth, API,
  seed, CI), Document AI (extraction, synthetic generator, eval),
  Frontend (all screens), AI/MCP (LangGraph explanations, read-only
  MCP server). Each must run its own tests/lint and report exact
  results; nothing is claimed complete without verification.
- **Nothing is built yet beyond the scaffold.** No feature in PLAN.md
  has moved past "in progress". Next: integration + live end-to-end
  verification by the orchestrator once the agents report back.

## 2026-11-14 17:55 PKT — Bootstrap complete (previous phase)

See `docs/agent-setup-report.md` for the full bootstrap report.
