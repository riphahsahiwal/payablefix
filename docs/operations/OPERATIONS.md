# PayableFix — Operations

**Scope:** the restricted, synthetic-data-only internal demo. Two pilot users,
mock ERP only, no real invoices, no real payments, no charges.
**Status of this document:** 2026-11-23 (reconciled Phase 13 — the
2026-11-18 snapshot below is superseded where the figures differ; the
current figures are in `HEALTH_CHECK_RUNBOOK.md` and
`KNOWN_GOOD_DEPLOYMENTS.md`). It describes the system as it is
today, not as it should be for real customers.

## In one paragraph

PayableFix runs on three free services: Netlify (web), Render (API), and
Supabase (database, Auth, private file storage). Until 2026-11-18
nothing watched it automatically — if it broke, the first person to
notice was a pilot user or the founder. This operations set closes
that gap as far as free tiers allow: a 6-hourly automated check
(enabled 2026-11-18), a weekly manual review, platform email
notifications, and runbooks for the failures that matter. It does
**not** claim 24/7 monitoring, it does not back anything up
(backups are deferred by the founder), and it costs $0.

## Live system (verified 2026-11-22, RC-3 release — supersedes the
2026-11-18 figures below where they differ)

| Part | Where | State |
|---|---|---|
| Web | https://payablefix.netlify.app | HTTP 200; login page shows the PayableFix wordmark and tagline |
| API | https://payablefix.onrender.com | Live deploy `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`; Free, Oregon, autoDeploy off |
| API health | https://payablefix.onrender.com/health | `{"status":"ok","db":"up","schema_version":"20261125120002_set_approval_limit_revoke_anon.sql","llm_provider":"none","erp_adapter":"mock"}` (live value at the monitoring floor — see `MONITORING.md` §2 item 2) |
| Database/Auth/Storage | Supabase project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), ap-southeast-1, PostgreSQL 17.11 | `ACTIVE_HEALTHY`; Free, spend cap on |
| Repo | https://github.com/riphahsahiwal/payablefix (private) | `main` @ `db3fd9a`; hosted CI run 46044731539, 7/7 jobs success |
| Known-good web deploy | Netlify `f6487d4` (commit `f6487d4`) | Published 2026-11-24; rollback target |
| Known-good API deploy | Render `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2` | Live since 2026-11-27; rollback target |

Data at last check (2026-11-22, read-only): 24 invoices, 81 audit events,
15 exceptions (9 open), 21 vendors, 3 postings, 2 memberships. Storage
bucket `invoice-originals` is private, 3 objects. Audit hash chain
verified intact (`scripts/verify-audit-chain.py`, PASS, 81 events, the
append-only trigger blocks UPDATE).

Data at last check (2026-11-27 Gate 4 probe, read-only): 24 invoices,
82 audit events, 15 exceptions (9 open), 6 approvals, 2 memberships,
1 revoked token; INV-2026-207 open/undecided.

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
  costs. Includes the 6-hourly GitHub Actions check (enabled 2026-11-18)
  and the honest limits of the coverage.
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
- **CI:** GitHub Actions, 5 jobs (API lint/type/test, Web lint/test/
  build, secret scan, dependency audit (pip-audit), E2E smoke), runs on
  push to `main` and on pull requests. Green on the post-merge RC-3 run
  (44939877740, all 5 jobs success). Full E2E (39/39 on the RC-3
  candidate; 57 specs on the release candidate) runs locally only, not in
  CI — CI runs the approve/reject/login smoke specs. **P8 caveat:** no
  safe pre-merge hosted-CI route exists for the exact candidate (a PR
  also triggers an unapproved Netlify deploy preview), so the post-merge
  gate is hard: no deploy of any kind until it passes on the merged tree.
- **Free-tier safety:** no payment method is on file on Netlify (when
  credits run out, sites pause — they cannot charge). Render has no
  card on file for the free services (over-limit suspends instead of
  billing). Supabase spend cap is on.

## What is documented but not implemented

- **No alerting beyond platform email.** GitHub, Netlify, Render, and
  Supabase can each send email notifications; whether the founder's
  notification settings are on for each is **unconfirmed** (founder
  action, `MONITORING.md` §5). GitHub failure emails for the
  monitoring workflow were verified before activation (see `PLAN.md`).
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
- **`render.yaml` was corrected 2026-11-22** (it now names the live
  service `payablefix` and the frontend Netlify). Treat it as a
  blueprint reference, not as the live configuration — the live
  service was created manually in the dashboard, not from the
  blueprint. Confirm in the dashboard; do not assume it.

## What requires founder approval

- Enabling the scheduled monitoring workflow (and any secret it needs).
- Any production deploy, rollback, or configuration change.
- Any backup, restore drill, scratch project, or database work on the
  hosted project.
- Any new service, paid plan, or payment method.
- Any change to authentication, RLS, financial rules, or secrets.

## Current operational risks (top 5)

1. **No backup of hosted data.** If the Supabase project is deleted or
   its data is lost, every pilot decision and upload since seeding is
   gone. Re-seeding restores the seed data, not the pilot's work.
   Accepted by the founder; see `RECOVERY.md`.
2. **Detection window is 6 hours, not zero.** An outage between
   scheduled probes is invisible until the next probe (or a pilot
   user) reports it. The enabled 6-hourly check narrows the window
   to 6 hours; it does not close it.
3. **Supabase 7-day inactivity pause.** A quiet week pauses the
   project; the app then fails with database errors until the founder
   resumes it from the dashboard. Regular pilot use prevents this;
   the monitoring check also generates activity.
4. **Single owner, single point of failure.** Every recovery step
   needs the founder and his dashboard access. There is no second
   operator and no documented credential handover.
5. **Netlify credit exhaustion pauses the site.** 177.4 of 300 credits
   remain this period (last known; expires Dec 15, 2026 — recheck on
   the billing page); each production publish costs a flat 15.
   Credits reset Dec 15, 2026. A run of publishes (or a docs push
   that is not skipped) can pause all sites on the account with no
   warning beyond the dashboard.

## Free-tier limits (as published in the repo's launch plan)

| Service | Allowance | At the limit | Current use |
|---|---|---|---|
| Netlify Free | 300 credits/month; production deploy 15; 1 GB bandwidth 20; 10k requests 2; 1 GB-hour compute 10 | All sites pause until next cycle; no charge possible (no card on file) | 177.4/300 left (last known; expires Dec 15, 2026 — recheck the billing page) |
| Render Free | 750 instance-hours/month; 512 MB RAM; 0.1 CPU; 5 GB bandwidth; 500 build minutes | Services suspend for the rest of the month | 4.33/750 hours (Nov 17 figure — not re-checked since; confirm in the dashboard); service sleeps after ~15 min idle, first request can take minutes to wake |
| Supabase Free | 500 MB database; 1 GB storage; 5 GB egress; 50k monthly active users; no automatic backups | Project pauses after 7 days without activity; spend cap prevents charges | Within limits; data is kilobytes; spend cap on |
| GitHub Actions (private repo) | Published free allowance 2,000 minutes/month — confirm in Settings → Billing before enabling scheduled work | Extra minutes are billable (do not enable without checking) | CI ~80–190 min/mo (41 runs in Nov) + monitoring ~240 min/mo; Nov actual 705 min used, $0 billed (2026-11-18 reading — re-read before relying on it) |

## Cadence (summary)

- **Automated (enabled 2026-11-18):** GitHub Actions check every
  6 hours (`17 */6 * * *` UTC) — site, API health, auth-path probe,
  CI status.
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
