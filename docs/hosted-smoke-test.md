# Hosted smoke-test procedure — PayableFix pilot

Prepared 2026-11-15 (Phase 4, priority 4). **Historical note (2026-11-23):
the opening line below ("the pilot is NOT deployed yet") is the
2026-11-15 pre-deploy record — the pilot deployed 2026-11-16/17 and RC-3
is live (`main` @ `23d622d`). Section A is the pre-deploy verification
record; for the current live state use `docs/operations/
HEALTH_CHECK_RUNBOOK.md`. Section B/C remain the hosted checks, with the
P5 corrections applied (B2, and the release-smoke scope — see
`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.2).** Run the sections in
order after the deploy; do not skip a section because an earlier one passed.

Project: `ap-invoice-pilot` (ref `aizmwpvdherbyuznpzur`,
`https://aizmwpvdherbyuznpzur.supabase.co`). All hosted DB reads in this
document go through the Management API SQL endpoint — direct `psql` is
blocked by this VM's egress proxy.

## A. Verified now (pre-deploy) — re-run after any hosted change

| # | Check | How | Expected | Status |
|---|---|---|---|---|
| A1 | Project healthy | `GET /v1/projects/{ref}` via the vault PAT | `ACTIVE_HEALTHY`, ap-southeast-1 | ✅ 2026-11-15 |
| A2 | Migrations applied | `SELECT filename FROM public.schema_migrations` | 6 files, stub skipped | ✅ 2026-11-15 |
| A3 | App role + FORCE RLS | Role flags, `FORCE RLS` count, DELETE grants | `rolsuper=f`, `rolbypassrls=f`, 20 tables, DELETE exactly `{exceptions, invoice_lines, match_results}` | ✅ 2026-11-15 |
| A4 | Seeded data present | `scripts/seed-hosted.py` counts | 21 vendors, 60 POs, 80 GRNs, 15 contracts, 22 invoices, 14 exceptions, 66 audit events | ✅ 2026-11-15 |
| A5 | Tenant isolation, populated | `_bootstrap-logs/tmp/hosted-isolation-check.py` (one-off; temp user deleted after) | Pilot member sees pilot rows only; other-tenant member sees only its 1 vendor; no context sees 0 | ✅ 2026-11-15 |
| A6 | Audit hash chain intact | `python3 scripts/verify-audit-chain.py` (via `uv run` from `apps/api`) | `AUDIT VERIFICATION: PASS`, 66 events | ✅ 2026-11-15 |
| A7 | Storage bucket private | Unauthenticated list + public URL | Both HTTP 400, no contents | ✅ 2026-11-15 |
| A8 | Auth API level | Password grant + `/api/v1/auth/me` against the local API in pilot env | 200, ES256 JWT, membership enforced (403 without) | ✅ 2026-11-15 |
| A9 | Storage API wiring | Live test in `apps/api/tests/integration/test_storage_supabase.py` | Upload → bucket object → download byte-identical → deletion verified; cross-tenant download denied | In progress (P1) |

Seeded invoice originals: seeded rows have `storage_path = NULL`
(the local seed never writes a file), so their documents are NOT in
the bucket and their downloads 404 by design. Download verification
applies to NEW uploads through the API (A9 + B4).

## B. Requires the deployed API (Render `payablefix`)

Run against the deployed API URL with a pilot account (founder creates
the auth users first; memberships from `scripts/pilot-users.template.sql`).

| # | Check | Expected |
|---|---|---|
| B1 | `GET /health` | 200, no auth required |
| B2 | Login with a wrong password | 401, no token — **in stub/local mode only**. On hosted (`AUTH_PROVIDER=supabase`) the correct expectation is **403 FORBIDDEN "Password login is disabled"** (the endpoint refuses before any credential is checked; it writes no audit event — see `docs/project/RELEASE_PROCEDURE_21PCT.md` §3.1). A 401 on hosted means the configuration drifted. |
| B3 | Login with a pilot account, then `GET /api/v1/auth/me` | 200, user + membership; token `aud=authenticated` |
| B4 | Upload a clean synthetic PDF as the clerk | 202, invoice created, file in bucket under `{tenant_id}/{invoice_id}/{sha}.pdf`; download via the API returns byte-identical content (compare md5) |
| B5 | Upload the same file again | 409 duplicate (not a second invoice) |
| B6 | Upload a scanned/image-only PDF (text-layer mode) | 202 + status `failed` + "OCR is not enabled" + `extraction_failed` audit event; nothing auto-approved |
| B7 | Match outcome on the seeded data | Seeded invoices keep their statuses (11 matched, 9 exception, 1 approved, 1 rejected, 1 posted — the approved invoice *is* the posted one: the seed approves it, then posts it, so 11 + 9 + 1 rejected + 1 posted = 22 seeded); no invoice flips without an upload or a decision |
| B8 | Decide an open exception as the approver (within limit) | 200, exception `approved`, `exception_decided` audit event, invoice status updates |
| B9 | Decide as the clerk, and approve above the approver limit | Both 403 |
| B10 | Cross-tenant download: tenant B user requests tenant A invoice file | 403 or 404, never the file |
| B11 | Upload/download audit events | Every B4/B6 upload has `invoice_uploaded`; every download is served only through the authenticated endpoint (no public bucket URL works). In the candidate (C-06) each download also writes an `invoice_downloaded` audit event — in production `23d622d` it does not. |
| B12 | Re-run `scripts/verify-audit-chain.py` after B4–B10 | `PASS`, event count grown by the new events, chain intact |
| B13 | Rate limits | 6th login in 60s → 429 (per IP and per email) |
| B14 | Structured logs on Render | One JSON line per request (request_id, method, path, status); no tokens, filenames, or document text in the logs |

## C. Requires the deployed web (Netlify) — MANDATORY login checklist

Founder decision 2026-11-15 (Option 2): the web login is verified only
after the deployment. All six are mandatory — the pilot does not open
with any of them failing.

| # | Check | Expected |
|---|---|---|
| C1 | Supabase sign-in | Pilot user signs in with email + password; dashboard loads; session cookie set |
| C2 | Sign-out | Session cleared; protected pages redirect to `/login`; the old token no longer works |
| C3 | Session persistence after refresh | Reload the dashboard — still signed in, no second login |
| C4 | Protected routes | `/invoices`, `/exceptions`, `/dashboard` without a session redirect to `/login` |
| C5 | Expired-session handling | With an expired token (wait out the 3600s lifetime, or revoke the session in the dashboard) the app returns to `/login` with a clear message instead of a blank page or a crash |
| C6 | Tenant and role authorization | Clerk sees the pilot tenant's data only; approver sees the same tenant; a user with no membership gets a 403 page, not another tenant's data; the viewer role cannot see decide/post controls |

Also run the E2E suite against the pilot URL (the same specs as local,
with the hosted seed): login, dashboard, invoice list/detail, exception
decide, upload flow. Note the E2E login rate limit (5/60s) — the suite
reuses one session, do not add per-test logins.

## D. Backup and restore verification

> **DEFERRED BY FOUNDER — 2026-11-16 ~23:07 PKT.** The
> founder decided not to perform the manual database
> backup or the restore drill at this stage, and explicitly
> accepts the risk of losing the current synthetic pilot
> data. This section is **deferred, not completed** — do
> not present it as done, and do not claim backup or
> recovery readiness. The checks below are retained for
> when he asks for them.

**Corrected 2026-11-15 (Phase 5): the Supabase FREE tier has NO
automatic backups** — daily backups with 7-day retention are a Pro
feature ($25/month). The pilot project is on the free Nano plan, so
there is no Supabase backup schedule to confirm and no dashboard
restore to run. The hosted backup is a manual `pg_dump` taken from
a machine that can reach the database (the founder's machine or the
Render shell); this VM cannot run `pg_dump` against the hosted DB
(egress proxy). Full procedure: `docs/pilot-backup-restore.md`.

| # | Check | How | Expected |
|---|---|---|---|
| D1 | No automated backup on free | Dashboard → Database → Backups | No schedule shown — the expected state on free, not a failure. Record the finding and the founder's decision (manual dumps, or Pro). |
| D2 | Manual dump exists | A `pg_dump` taken from a machine with DB access, same day as the bucket copy | Dump file recorded in `docs/PROGRESS.md` with date + bucket object count |
| D3 | Restore drill (founder-side) | Restore the manual dump into a **scratch project** (never over the pilot project); verify counts + audit chain | Scratch project comes up with the seeded tables and the 66 audit events; run `scripts/verify-audit-chain.py --project-ref <scratch-ref>` against it → `PASS` |
| D4 | Restore timing | Time the drill | Record wall-clock restore time; pilot RTO/RPO targets are a founder decision (checklist item 3) — local restore measured ~5s at dev size, hosted restore time is whatever the drill measures |
| D5 | Point-in-time recovery | Dashboard → Database → Backups | Not available on free — record it as not available; do not enable it without approval (Pro feature) |

The local backup scripts (`scripts/backup-scheduled.sh`,
`scripts/backup-drill.sh`) cover the self-managed local Postgres only;
they do not back up the hosted project and must not be pointed at it.

## E. What this procedure does NOT cover

- Real supplier invoices, real ERP postings, real payments — all out
  of scope for the pilot (mock ERP only, synthetic data only).
- Scanned-invoice OCR — text-layer only; scans go to manual entry.
- Load or performance testing — the free tier is not load-tested.
- A second region or high availability — single-region pilot.
