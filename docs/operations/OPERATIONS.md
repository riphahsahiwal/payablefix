# PayableFix — Operations

**Scope:** the restricted, synthetic-data-only internal demo. Two pilot users,
mock ERP only, no real invoices, no real payments, no charges.
**Status of this document:** 2026-11-18. It describes the system as it is
today, not as it should be for real customers.

## In one paragraph

PayableFix runs on three free services: Netlify (web), Render (API), and
Supabase (database, Auth, private file storage). Nothing watches it
automatically right now — if it breaks, the first person to notice is a
pilot user or the founder. This operations set closes that gap as far as
free tiers allow: a 6-hourly automated check (proposed, not yet enabled),
a weekly manual review, platform email notifications, and runbooks for
the failures that matter. It does **not** claim 24/7 monitoring, it does
not back anything up (backups are deferred by the founder), and it costs
$0.

## Live system (verified 2026-11-18)

| Part | Where | State |
|---|---|---|
| Web | https://payablefix.netlify.app | HTTP 200; login page shows the PayableFix wordmark and tagline |
| API | https://payablefix.onrender.com | Live deploy `dep-dbtscvh42hec73ascn9g` @ `5a32504`; Free, Oregon, autoDeploy off |
| API health | https://payablefix.onrender.com/health | `{"status":"ok","db":"up","schema_version":"v1+v2-applied","llm_provider":"none","erp_adapter":"mock"}` |
| Database/Auth/Storage | Supabase project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), ap-southeast-1, PostgreSQL 17.11 | `ACTIVE_HEALTHY`; Free, spend cap on |
| Repo | https://github.com/riphahsahiwal/payablefix (private) | `main` @ `145bfd0`; CI green (last 3 runs) |
| Known-good web deploy | Netlify `6afc2e548dc8d7f505a6e0b1` (commit `658e8b7`) | Published 2026-11-17 15:37 PKT; rollback target |
| Known-good API deploy | Render `dep-dbtscvh42hec73ascn9g` @ `5a32504` | Live since 2026-11-17 03:14 UTC; rollback target |

Data at last check (2026-11-18, read-only): 24 invoices, 81 audit events,
15 exceptions (9 open), 21 vendors, 3 postings, 2 memberships. Storage
bucket `invoice-originals` is private, 3 objects. Audit hash chain
verified intact (`scripts/verify-audit-chain.py`, PASS, 81 events, the
append-only trigger blocks UPDATE).

## Who does what

There is one owner: **the founder**. He holds every dashboard account,
resets passwords, resumes a paused Supabase project, and approves every
production change. The agent (Muse) prepares checks and documentation,
runs read-only verification, and drafts changes — it never changes a
dashboard, a secret, a deployment, or the database without his explicit
approval for that step.

Pilot users report problems to the founder with what they did and what
they saw. They never touch a dashboard, never retry a payment or a
posting more than once, and never upload real data.

## Documents in this set

- **`MONITORING.md`** — what is checked, how often, by what, and what it
  costs. Includes the proposed 6-hourly GitHub Actions check (not yet
  enabled) and the honest limits of the coverage.
- **`INCIDENT_RUNBOOK.md`** — severity levels and step-by-step response
  for each failure type. Security, tenant-isolation, and audit-integrity
  failures are critical.
- **`RECOVERY.md`** — what can be recreated, what would be lost, what a
  real backup system needs, and the restore-verification criteria.
  Recovery capability is labelled **NOT VERIFIED** (see below).
- **`RELEASE_CHECKLIST.md`** — the checks before and after any release,
  including the Netlify credit review and the known-good rollback target.

Related documents that already exist (read these first for detail):
`docs/restricted-demo-operating-instructions-2026-11-17.md` (pilot rules),
`docs/hosted-smoke-test.md` (post-deploy checks),
`docs/pilot-rollback-incident-response.md` (pre-launch rollback notes —
parts are stale; the live service names and deploy IDs in this set
supersede it), `docs/observability-review.md` (logging and monitoring
gaps as of 2026-11-15), `docs/backup-restore.md` (local drill only).

## What already exists (implemented, verified)

- **Health endpoint** (`GET /health`, no auth): service up, database
  reachable, schema version. Implemented in
  `apps/api/src/ap_invoice/main.py`. Render uses it as its health-check
  path in `render.yaml` (whether the live service has it configured in
  the dashboard is unconfirmed — see "Documented but not implemented").
- **Request IDs and redacted JSON logging:** every request gets a
  `req_<12 hex>` ID, returned on responses and in error envelopes;
  logs redact Bearer tokens and secrets (`apps/api/src/ap_invoice/
  logging.py`). No log aggregation — logs live in Render's log stream.
- **Audit trail:** every state change writes an `audit_events` row in
  the same transaction; `POST /api/v1/audit/verify` checks the hash
  chain; `scripts/verify-audit-chain.py` verifies it read-only against
  the hosted database. Chain verified intact 2026-11-18.
- **RLS and tenant isolation:** every tenant table has row-level
  security, forced through the `ap_invoice_app` role; cross-tenant
  tests in `apps/api/tests/integration/test_rls.py` and
  `test_rls_app_role.py`; the hosted smoke test verified isolation
  live in Phase 4/5.
- **Segregation of duties and approval limit:** enforced in code
  (approver cannot decide an exception on an invoice he uploaded or
  last edited; limit PKR 500,000); verified live 2026-11-17.
- **Mock ERP idempotency:** postings are idempotent on
  `(tenant_id, idempotency_key)` — a replay returns the original
  instead of posting twice (`services/erp_posting.py`); re-posting
  with a different key is blocked (409).
- **Private storage:** bucket `invoice-originals` is private; files
  are never exposed via a public URL.
- **Login rate limiting:** 5 attempts per 60 seconds per IP and per
  email (`api/auth.py`).
- **CI:** GitHub Actions, 3 jobs (API lint/type/test, Web lint/test/
  build, secret scan), runs on push to `main` and on pull requests.
  Green on the last 3 runs. E2E (40/40) runs locally only, not in CI.
- **Free-tier safety:** no payment method is on file on Netlify (when
  credits run out, sites pause — they cannot charge). Render has no
  card on file for the free services (over-limit suspends instead of
  billing). Supabase spend cap is on.

## What is documented but not implemented

- **No external uptime monitoring.** Nothing probes the site or the
  API on a schedule. The proposed 6-hourly GitHub Actions check
  (`MONITORING.md` §3, workflow draft in
  `docs/operations/proposed-monitoring-workflow.yml`) is written but
  **not enabled** — it needs founder approval and no secret is stored
  anywhere for it.
- **No alerting beyond platform email.** GitHub, Netlify, Render, and
  Supabase can each send email notifications; whether the founder's
  notification settings are on for each is **unconfirmed** (founder
  action, `MONITORING.md` §5).
- **No log aggregation or retention policy.** Accepted for a synthetic
  pilot; revisit before real data.
- **No automated rollback.** Rollback is a manual dashboard action
  (redeploy the known-good deploy). No migration rollback automation
  exists — migrations are additive only.
- **No backup of the hosted data.** Deferred by the founder
  (`RECOVERY.md`). The local backup drill (2026-11-15) proved the
  tooling works on the dev database; it has never run against the
  hosted project and must not without approval.
- **Render health-check configuration on the live service is
  unconfirmed.** `render.yaml` declares `/health`, but the live
  service was created manually in the dashboard, not from the
  blueprint. Confirm in the dashboard; do not assume it.
- **`render.yaml` is stale in places:** it names the service
  `ap-invoice-api` (live name is `payablefix`) and says the frontend
  runs on Vercel (it runs on Netlify). Treat it as a blueprint
  reference, not as the live configuration.

## What requires founder approval

- Enabling the scheduled monitoring workflow (and any secret it needs).
- Any production deploy, rollback, or configuration change.
- Any backup, restore drill, scratch project, or database work on the
  hosted project.
- Any new service, paid plan, or payment method.
- Any change to authentication, RLS, financial rules, or secrets.
- Merging the `docs/operations-plan` branch (this set) into `main`.

## Current operational risks (top 5)

1. **No backup of hosted data.** If the Supabase project is deleted or
   its data is lost, every pilot decision and upload since seeding is
   gone. Re-seeding restores the seed data, not the pilot's work.
   Accepted by the founder; see `RECOVERY.md`.
2. **No automated detection.** An outage between manual checks is
   invisible until a pilot user reports it. The proposed 6-hourly
   check narrows this to a 6-hour window; it does not close it.
3. **Supabase 7-day inactivity pause.** A quiet week pauses the
   project; the app then fails with database errors until the founder
   resumes it from the dashboard. Regular pilot use prevents this;
   the monitoring check also generates activity.
4. **Single owner, single point of failure.** Every recovery step
   needs the founder and his dashboard access. There is no second
   operator and no documented credential handover.
5. **Netlify credit exhaustion pauses the site.** 223.7 of 300 credits
   remain this period; each production publish costs a flat 15.
   Credits reset Dec 15, 2026. A run of publishes (or a docs push
   that is not skipped) can pause all sites on the account with no
   warning beyond the dashboard.

## Free-tier limits (as published in the repo's launch plan)

| Service | Allowance | At the limit | Current use |
|---|---|---|---|
| Netlify Free | 300 credits/month; production deploy 15; 1 GB bandwidth 20; 10k requests 2; 1 GB-hour compute 10 | All sites pause until next cycle; no charge possible (no card on file) | 223.7/300 left (period Nov 15 – Dec 14, 2026); 5 production deploys used |
| Render Free | 750 instance-hours/month; 512 MB RAM; 0.1 CPU; 5 GB bandwidth; 500 build minutes | Services suspend for the rest of the month | 4.33/750 hours (Nov 17); service sleeps after ~15 min idle, first request can take minutes to wake |
| Supabase Free | 500 MB database; 1 GB storage; 5 GB egress; 50k monthly active users; no automatic backups | Project pauses after 7 days without activity; spend cap prevents charges | Within limits; data is kilobytes; spend cap on |
| GitHub Actions (private repo) | Published free allowance 2,000 minutes/month — confirm in Settings → Billing before enabling scheduled work | Extra minutes are billable (do not enable without checking) | CI only: ~3 runs/week, ~1.5 min per job |

## Cadence (summary)

- **Automated (proposed, not enabled):** GitHub Actions check every
  6 hours — site, API health, auth-path probe, CI status.
- **Manual, weekly:** dashboard quota review (Netlify/Render/
  Supabase), audit-chain verification script, deploy list review.
- **Manual, monthly or after any auth/RLS change:**
  `scripts/validate-hosted-supabase.sh --check-only` (founder-run,
  needs the hosted connection string; read-only).
- **On every release:** `RELEASE_CHECKLIST.md`.
- **On any failure:** `INCIDENT_RUNBOOK.md`.

## Rules that never change for this demo

- $0. No paid plans, no paid services, no payment methods.
- Synthetic data only. No real invoices, no real ERP, no real payments.
- Two pilot users. No new accounts, no invitations, no self-registration.
- Nothing is auto-approved; a human approves before any ERP posting;
  every state change is audited.
- No destructive recovery action without founder approval.
- Never log credentials, tokens, invoice contents, or personal data.
