# PayableFix — Recovery specification

**Scope:** the restricted, synthetic-data-only demo. **Status:** 2026-11-18.
This is a specification only. It authorises nothing and executes nothing.

## Read this first

**Hosted backup: NOT IMPLEMENTED. Hosted restore: NOT VERIFIED.**

There is no backup of the hosted pilot data and no restore has ever
been performed against the hosted project. The local backup drill
(2026-11-15) proved the tooling works on the *dev* database; that
does not prove a hosted restore works. Nothing in this document
changes that. The founder deferred backups and restore drills on
2026-11-16, and that decision is still in force.

This specification says exactly what a future backup system must
capture, in what order a restore must run, and how a restore is
proved — so that when the founder authorises the work, nobody has
to invent it under pressure. Every claim about what exists today
carries a status label:

- **VERIFIED** — checked against the live system or a passing drill.
- **LOCAL ONLY** — proven on the dev database, never against hosted.
- **NOT IMPLEMENTED** — does not exist.
- **NOT VERIFIED** — claimed somewhere, never checked.
- **BLOCKED** — needs a founder decision or authorisation first.

## 1. What recovery must cover

A restore is only complete when **all** of these come back together,
from the same backup window. A database-only restore is not a
restore: invoices would point at files that do not exist, and
memberships would point at users who do not exist.

| # | Component | Source of truth | Backup mechanism | Status today |
|---|---|---|---|---|
| 1 | PostgreSQL data — 20 tenant tables + `schema_migrations` | Supabase project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), ap-southeast-1, PostgreSQL 17.11 | `pg_dump -Fc`, `--schema=public`, from a machine that can reach the session pooler | NOT IMPLEMENTED (hosted); LOCAL ONLY (dev) |
| 2 | Auth identities — the two pilot users, with stable IDs | Supabase Auth (`auth.users`, managed schema) | Dashboard export / Management API user list, recorded by ID + email; passwords are never in a backup | NOT IMPLEMENTED |
| 3 | Memberships, roles, approval limits | `memberships` table (role + `approval_limit`, approver PKR 500,000) | Included in the database dump; restorable only **after** the Auth identities exist (foreign key to `auth.users`) | NOT IMPLEMENTED (hosted); LOCAL ONLY (dev) |
| 4 | RLS policies, grants, restricted role | Migrations (7 files in `supabase/migrations/`) + `scripts/db-create-app-role.sql` | Re-applied from the repo, then verified — never trusted from the dump alone | VERIFIED as code; NOT VERIFIED as applied-on-restore |
| 5 | Audit events — the tamper-evident chain | `audit_events` table (SHA-256 hash chain, append-only trigger) | Included in the database dump; verified after restore, never recomputed or rewritten | NOT IMPLEMENTED (hosted); LOCAL ONLY (dev) |
| 6 | Storage objects — uploaded invoice files | Bucket `invoice-originals` (private, 3 objects at last check) | Copy of the bucket on the same schedule as the database dump, paired by timestamp | NOT IMPLEMENTED |
| 7 | Environment configuration (names + non-secret values) | Dashboards (Netlify site, Render service, Supabase project) | Recorded as names in the repo (`docs/DEPLOYMENT.md`); values live in the founder's secure store | NOT IMPLEMENTED (no written record of the live values exists outside the dashboards) |
| 8 | Secrets (passwords, keys) | Founder's secure store only | **Never in a backup file.** Recreated from the secure store at restore time | BLOCKED (founder holds them; no handover documented) |
| 9 | Deployment (code + deploy targets) | GitHub repo `riphahsahiwal/payablefix`, `main` | Git itself; known-good deploys are Netlify `6afc2e54` and Render `dep-dbtscvh42hec73ascn9g` @ `5a32504` | VERIFIED |

Data at last check (2026-11-18, read-only): 24 invoices, 15
exceptions (9 open), 81 audit events, 21 vendors, 3 postings,
2 memberships. Seeded counts (what a re-seed recreates):
22 invoices, 14 exceptions, 66 audit events, 21 vendors,
60 purchase orders, 80 goods receipts, 15 contracts.

## 2. What exists today (inventory)

Everything below was read from the repo at `main` @ `f2ced52`.
Nothing was executed against any database for this specification.

| Document / tool | What it covers | Status |
|---|---|---|
| `docs/operations/RECOVERY.md` | Hosted recovery audit: what can be recreated, what would be lost, restore criteria, the safe future drill | Current and accurate. The authoritative statement that hosted recovery is NOT VERIFIED. |
| `docs/backup-restore.md` | Local backup + restore runbook; drill passed 2026-11-15 on the dev DB (21 tables, 7 stored documents, 0 missing, 0 hash mismatches; audit chain intact, 109 events) | LOCAL ONLY. Nothing here touches hosted. |
| `docs/pilot-backup-restore.md` | Hosted backup procedure (manual dump + scratch-project drill + verification) | Procedure written, never executed. Marked DEFERRED by the founder. Two instructions in it are now stale — see §8. |
| `docs/safe-restore-plan-2026-11-16.md` (v3) | Corrected restore plan: managed schemas excluded, schema/data/roles as three steps, two backup files | Procedure written, never executed. Marked DEFERRED. |
| `docs/first-backup-guide-2026-11-16.md` | First manual backup, step by step (15 minutes) | Procedure written, never executed. Marked DEFERRED. One step in it is stale and unsafe now — see §8. |
| `docs/hosted-smoke-test.md` §D | Backup and restore verification in checklist form | Marked deferred, not completed. |
| `scripts/backup-scheduled.sh` + `scripts/backup-cron.txt` | Daily 02:00 backup script (dump + storage + manifest, 7 daily + 4 weekly retention) and its crontab | LOCAL ONLY. Verified on the dev DB 2026-11-15 (backup 1.3 s; restore from it 5 s, restore + verify 8 s). Never installed for the hosted project; must not be without approval. |
| `scripts/backup-drill.sh` | Local drill: dump + storage copy, restore into `ap_invoice_drill`, verify counts, SHA-256s, audit chain | LOCAL ONLY. Passed 2026-11-15. Must never be pointed at the hosted project. |
| `scripts/verify-audit-chain.py` | Read-only audit verification: recomputes the chain, checks event coverage, probes the append-only trigger inside a rolled-back transaction | VERIFIED against hosted 2026-11-18 (PASS, 81 events). Takes `--project-ref` and `--tenant`. |
| `scripts/validate-hosted-supabase.sh` | Hosted read-only check (`--check-only`): migration state, FORCE RLS, app-role grants, Auth JWKS | VERIFIED as a tool. Without `--check-only` it *applies* missing migrations — never run it without that flag for a check. |
| `scripts/db-create-app-role.sql` | Creates the restricted `ap_invoice_app` role + grants (idempotent; does not rotate the password) | VERIFIED as code. Re-run against any restored database. |
| `scripts/seed.py` + `scripts/seed-hosted.py` | Re-creates the seeded dataset | VERIFIED as code. Re-seeding recreates seed data only — never pilot work, never identities (`auth.users` and `memberships` are explicitly excluded). |
| `scripts/pilot-users.template.sql` | Creates memberships for the pilot users from `auth.users` by email | Template only. Needs the real emails filled in by the founder. |
| `backups/backup-20261115-091805/` + `backup-20261115-091848/` (+ `LATEST`) | Local dev-DB dump + storage copies from the Phase 4 drill | LOCAL ONLY. Gitignored, on one machine's disk — not in the repo, not replicated. They are not hosted backups. |
| `docs/PROGRESS.md` | Records the founder's 2026-11-16 deferral decision | The decision record. Drill records belong here too, when a drill happens. |

## 3. Recovery order

When a restore is authorised, run it in this order. The order
matters: each step depends on the one before it.

1. **Tell the founder and stop.** Pause the API (Render dashboard)
   so no new decisions land mid-restore. Preserve the logs. Do not
   delete the project. No restore runs without the founder's
   explicit go-ahead for that restore.
2. **Agree the target first.** The restore target is always a
   **separate scratch project** — never the live pilot project.
   A restore overwrites the database it targets. The scratch
   project is created for the drill and deleted afterwards.
   (BLOCKED today: there is no free Supabase slot — the org
   already holds CaseThread and the pilot against the two-project
   free allowance. A scratch target needs a pause, a deletion, or
   a paid upgrade, each a founder decision.)
3. **Recreate the project skeleton.** New Supabase project, same
   region if possible. Apply the 7 migrations from the repo so the
   schema, RLS policies, triggers, and functions exist before any
   data lands.
4. **Recreate the restricted role.** Run
   `scripts/db-create-app-role.sql` against the scratch database.
   Roles are not in a `--schema=public` dump; without this step
   the API cannot connect and RLS is not enforced for the app.
5. **Restore the database dump.** `pg_restore` the custom-format
   dump. The dump holds data only — schema, roles, and grants
   come from steps 3–4. The dump tool must be PostgreSQL 17 or
   newer: the server is 17.11 and version 16 cannot back it up.
6. **Recreate the Auth identities — before the memberships.**
   Auth users live in the managed `auth` schema, which a
   `--schema=public` dump excludes. Recreate the two pilot users
   with their **original UUIDs** (from the Auth export taken with
   the backup), or every `memberships` row and every audit
   `actor_id` will point at nobody. Passwords are set fresh by
   the founder; password history is not recoverable.
7. **Restore the memberships.** They are in the dump, but they
   reference `auth.users` by foreign key — they only load once
   step 6 is done. Verify the approver limit is PKR 500,000 and
   the clerk has no approval authority.
8. **Restore the Storage objects.** Copy the bucket contents from
   the paired backup into the scratch project's
   `invoice-originals` bucket. A database restore without its
   files is incomplete: invoices would point at files that do
   not exist.
9. **Verify — all of it.** Run every check in
   `docs/recovery/RESTORE_VERIFICATION.md`. Any failure stops
   the restore. A restore that skips verification proves nothing.
10. **Re-point configuration.** Environment variables from the
    founder's secure store (names in `docs/DEPLOYMENT.md`):
    `DATABASE_URL` (app role, never superuser),
    `AUTH_PROVIDER=supabase`, `SUPABASE_URL`,
    `SUPABASE_ANON_KEY`, `SUPABASE_JWT_SECRET`,
    `LLM_PROVIDER=none`, `ERP_ADAPTER=mock`,
    `OCR_ENGINE=text_layer`, `CORS_ORIGINS`,
    `STORAGE_BUCKET=invoice-originals`, `APP_ENV=pilot`.
    Redeploy the API and the web app from the known-good commits.
11. **Smoke test, then founder decision.** Run
    `docs/hosted-smoke-test.md` in full against the restored
    copy. Only the founder decides whether the restored copy
    replaces the pilot — and only after the verification in
    step 9 passes.
12. **Destroy the scratch target** if it is not promoted, and
    record the result in `docs/PROGRESS.md`: date, backup
    timestamp, restore time, counts compared, audit-chain
    result, bucket-copy status. A drill with no written record
    did not happen.

## 4. Backup specification (what a backup set is)

A backup is not a dump. A backup set is four things, taken in the
same window and kept together under one timestamp:

1. **Database dump** — `pg_dump -Fc --schema=public`, taken with
   PostgreSQL 17+ tools from a machine that can reach the session
   pooler. (Direct `psql` from this VM is blocked by the egress
   proxy; the dump must be taken from the founder's machine or
   the Render service shell.)
2. **Storage copy** — every object in `invoice-originals`,
   downloaded or copied to a second bucket on the same schedule.
3. **Auth export** — the user list (ID, email, role) from the
   dashboard or Management API. No passwords, ever.
4. **Manifest** — timestamp, source project ref, dump SHA-256,
   dump size, storage file count and size, Auth user count, and
   per-table row counts. A backup without a manifest cannot be
   verified and must not be trusted.

**Rules.** Backups never contain `.env` or credential values. The
dump holds data, not secrets. Backup credentials live in the
password manager, never in the repo. Retention: 7 daily + 4 weekly
copies (already implemented in `scripts/backup-scheduled.sh` for
local use). The database backup and the storage copy must be from
the same window — a Tuesday dump with Friday files is a mismatch,
not a restore.

## 5. Restore specification

- The target is always a scratch project, never the live pilot.
- Schema, data, and roles are three separate steps (§3, steps 3–5).
  The Supabase CLI's own guidance confirms this split: the default
  dump contains neither data nor custom roles, and managed schemas
  (`auth`, `storage`) are excluded.
- The restore never rewrites the audit chain. The chain is verified
  after restore; if it does not verify, the restore failed.
- The restore never touches the live project, never runs a
  dashboard restore on the free tier (there is nothing to restore
  from), and never enables a paid add-on without founder approval.
- After a restore, the restored data must be checked against the
  backup manifest **and** against a fresh count from the pilot
  taken just before the drill — seeded counts alone are not enough
  once the pilot has been used (seeded: 22 invoices, 14 exceptions,
  66 audit events; live at last check: 24 invoices, 15 exceptions,
  81 audit events).

## 6. RPO and RTO — proposals, not guarantees

These are **proposals for the founder to set**. They are not
commitments, and no drill has measured the hosted numbers yet.

| Objective | Proposal | Basis |
|---|---|---|
| RPO (how much work can be lost) | **≤ 24 hours** | Daily 02:00 backup, the cadence already recommended in `scripts/backup-cron.txt`. With a dump after every pilot session, the worst case is one session's activity; with a weekly dump, one week's. |
| RTO (how long until a verified restored copy exists) | **≤ 4 hours wall-clock** from the founder's decision to a restored scratch project that has passed every check in `RESTORE_VERIFICATION.md` | The data itself is tiny: local restore measured ~5 s, restore + verify ~8 s at dev size. The time is dominated by scratch-project provisioning, dashboard steps, identity recreation, and verification — minutes for data, hours for the process around it. The first real drill replaces this proposal with a measured time. |

**Current state, plainly:** with no backup at all, the RPO today
is *everything since seeding* (unbounded) and the RTO is undefined.
That is the accepted risk while backups are deferred — recorded
here so the decision is made with eyes open, not discovered after
a loss.

## 7. Roles and approvals

- **The founder** holds every dashboard account, every password,
  and every decision: backup cadence, RPO/RTO targets, scratch
  target, paid upgrade, and any restore. There is no second
  operator and no documented credential handover — that is itself
  a gap (G-08 in `GAP_REGISTER.md`).
- **The agent** prepares checks and documentation and runs
  read-only verification. It never creates a backup, runs a
  restore, creates a scratch project, or touches a dashboard
  without the founder's explicit approval for that step.
- **Pilot users** report problems to the founder. They never touch
  a dashboard and never upload real data.

## 8. Contradictions found between existing docs

These were found by reading the documents against each other.
Each names the authoritative file. None of them was edited here —
the corrections belong to the streams that own those files.

### C-1. "Nightly pg_dump" that does not exist

- `DATABASE.md` §10 (on `main`): *"Nightly `pg_dump` via GitHub
  Action to encrypted artifact/storage; monthly restore drill
  documented in SETUP.md."*
- `SETUP.md` line 118 (on `main`): *"Backups/restore drill:
  `pg_dump` nightly; monthly restore to a scratch project and
  run `make test-api` against it."*
- Reality: no GitHub workflow performs a backup (checked
  `.github/workflows/` — no nightly backup job exists), no
  nightly dump runs, and the founder deferred backups on
  2026-11-16. `RECOVERY.md` says the opposite and is correct:
  *"There is no backup of the hosted data."*
- **Authoritative:** `docs/operations/RECOVERY.md` and the
  founder's 2026-11-16 deferral. The correction is already made
  on branch `docs/overhaul` (DATABASE.md §10 rewritten: no hosted
  backup, no nightly workflow, founder-deferred NOT VERIFIED) and
  must reach `main` through that branch — not by editing it here.

### C-2. "The pilot does not open until a backup exists" — but it did

- `scripts/backup-cron.txt`: *"the pilot does not open until a
  backup AND a verified restore exist."*
- Reality: the founder approved GO and the pilot opened on
  2026-11-17 with backups deferred. The cron file's gate was
  superseded by the founder's 2026-11-16 decision.
- **Authoritative:** the founder's decision (recorded in
  `docs/PROGRESS.md` and `docs/operations/RECOVERY.md`). The
  cron file's gate line should be annotated when the cron is
  next touched — not by installing the cron now.

### C-3. "Run the drill before the pilot opens" — the pilot is open

- `docs/pilot-backup-restore.md` step 2: *"Run the drill before
  the pilot opens, and repeat it monthly."*
- Reality: the pilot opened 2026-11-17 and no drill has run.
  The instruction is stale; the drill is now "when the founder
  authorises it", not "before opening".
- **Authoritative:** `docs/operations/RECOVERY.md` §7 (the drill
  definition, labelled not authorised).

### C-4. "Reset the database password first" — do not follow this now

- `docs/first-backup-guide-2026-11-16.md`: *"One password step
  first. The database password was rotated this morning and only
  the agent holds the new one, so the password you used before
  will not work. Reset it in the dashboard."*
- Reality: resetting the database password now would break the
  live API — its `DATABASE_URL` uses that password — until the
  Render service is reconfigured with the new one. The guide was
  written before launch; the password step is stale and unsafe
  to follow as written.
- **Authoritative:** do not reset the password as part of any
  backup. If a rotation is ever needed, it is a separate
  founder-approved change with the API reconfigured in the same
  sitting.

### C-5. Two artifact homes, neither in version control

- `docs/backup-restore.md`: drill artifacts kept at
  `_bootstrap-logs/backup-drill/`.
- `docs/operations/RECOVERY.md` §1: backup artifacts at
  `backups/backup-20261115-091805/` and
  `backups/backup-20261115-091848/` (+ `LATEST`).
- Reality: both locations exist on the main checkout's disk (the
  `backups/` copies were verified present there); both are
  gitignored and live on one machine only. They are different
  runs (drill vs scheduled-script runs), so this is a
  housekeeping gap, not a data contradiction — but a recovery
  that depends on files only one machine holds is fragile.
  See G-09 in `GAP_REGISTER.md`.

## 9. What this specification does not do

- It does not create a backup, run a restore, or create a scratch
  project. Execution needs separate founder authorisation.
- It does not claim the hosted pilot is backed up or recoverable.
  It is not, today.
- It does not change any existing runbook. Where this spec and an
  older document disagree, §8 names the authoritative one.
- It does not set RPO or RTO targets. §6 proposes them; the
  founder sets them.
