# PayableFix — Backup and recovery

**Scope:** the restricted, synthetic-data-only demo. **Status:** 2026-11-28
(re-checked: one hosted backup now exists — created 2026-11-25, already
stale; no hosted restore ever performed, capability NOT VERIFIED; 14
migration files in the repo, 13 applied on hosted).

## Recovery capability: NOT VERIFIED

There is **one hosted backup, and it is stale** — created 2026-11-25
(66 tables, 8 auth users, 23 storage files, 3.6 MB); it captured only
9 migrations vs 13 live, the daily schedule was never installed, and
**no restore has ever been performed against the hosted project**.
The local backup drill (2026-11-15) proved the tooling works on the
*dev* database; that does not prove a hosted restore works. Do not
tell anyone the demo is backed up as a standing capability. It is not.

**Founder decision (2026-11-16, still in force for further work):** beyond
the single 2026-11-25 backup, manual backups and restore drills need
explicit permission. Do not create backups, collect database
credentials, install backup infrastructure, create scratch projects, or
initiate a restore without explicit permission. This document audits
what exists, states what would be lost, and defines what a future
backup system must cover — it performs no backup itself.

## 1. Audit of the existing recovery documentation

| Document / tool | What it covers | Status |
|---|---|---|
| `docs/backup-restore.md` | Local backup + restore runbook; drill passed 2026-11-15 on the dev DB (21 tables, 7 stored documents, 0 missing, 0 hash mismatches; audit chain intact, 109 events) | Verified locally only. Nothing here touches the hosted database. |
| `scripts/backup-drill.sh` | Snapshots row counts, `pg_dump -Fc`, copies storage, restores into a fresh `ap_invoice_drill` DB, verifies counts, file SHA-256s, and the audit chain | Works on local dev DB only. Never run against the hosted project without approval. |
| `scripts/backup-scheduled.sh` + `scripts/backup-cron.txt` | Daily 02:00 backup script and its crontab (founder installs it on the pilot host) | **Not installed anywhere for the hosted project.** The cron entry was never installed by the agent and must not be. |
| `docs/pilot-backup-restore.md` + `docs/safe-restore-plan-2026-11-16.md` + `docs/first-backup-guide-2026-11-16.md` | Pilot restore procedure and planning | Planning documents from before launch; the restore they describe has never been executed against the hosted project. |
| `backups/backup-20261115-091805/` and `backup-20261115-091848/` (+ `LATEST` symlink) | Local dev-DB dump + storage copies from the Phase 4 drill | Local artifacts only. They contain dev data, not hosted pilot data, and must not be confused with a hosted backup. |
| `docs/pilot-rollback-incident-response.md` | Rollback (redeploy known-good) and incident response | Rollback is redeploy, not restore. It does not recover lost data. |

**Conclusion:** the *procedure* exists and is proven on a local
database. The *hosted* backup does not exist, and no hosted restore
has been attempted. The gap is not tooling — it is the founder's
deferred decision.

## 2. What can be recreated from GitHub and seed scripts

If the hosted project were lost entirely, this much comes back from
the repo alone (no backup needed):

- **All code:** the API, the web app, the migrations (7 files in
  `supabase/migrations/`), the tests, the configuration
  (`apps/web/netlify.toml`, `render.yaml` as a blueprint reference).
- **All configuration-as-code:** RLS policies, the append-only audit
  trigger, the app role definition (`scripts/db-create-app-role.sql`),
  the seed scripts (`scripts/seed.py`, `scripts/seed-hosted.py`).
- **The seeded dataset:** the synthetic seed data (invoices, vendors,
  POs, GRNs, contract prices) re-creates exactly by running the seed
  scripts against a fresh database.
- **The service wiring:** Netlify site settings, Render service
  settings, and Supabase project settings are dashboard state, not
  repo state — they must be recreated by hand from the deployment
  docs (`docs/DEPLOYMENT.md`, `docs/zero-budget-launch-plan.md`).
  Environment variable *names* are in the repo; their *values*
  (passwords, keys) are not and must come from the founder's secure
  store.

## 3. What would be permanently lost

**Never confuse re-seeding with restoring lost production records.**
Re-seeding recreates the *seed* data. It does not recreate anything
the pilot users did after seeding. If the hosted database were lost
today, all of this would be gone with no way back:

- Every invoice the pilot users uploaded (and its file in Storage).
- Every correction a pilot user made to invoice fields.
- Every exception decision (approve/reject), including who decided,
  when, and why.
- Every ERP posting (the `MOCK-` posting records).
- Every audit event recorded since seeding (the evidence that those
  decisions happened). The current chain is 81 events.
- The two pilot users' Auth identities and passwords as they exist
  today (recreating the accounts is possible; their existing
  sessions and password history are not).
- Any membership or role change made since seeding.

The seeded data itself would come back. The pilot's *work* would not.
That is the accepted risk while backups are deferred — it is recorded
here so the decision is made with eyes open, not discovered after a
loss.

## 4. Backup components needed for eventual real-data use

A complete backup must capture **all** of these together, in the same
window, or the restore is a mismatch:

1. **Database** — all tenant tables, including `audit_events` (the
   tamper-evident chain) and `schema_migrations`. A database-only
   backup is not a complete restore.
2. **Auth identities** — the Supabase Auth users (IDs, emails,
   roles). Auth data lives outside the application tables; a
   `pg_dump` of the app schema does not include it. The restore must
   recreate the same user IDs, or memberships and audit rows will
   point at nobody.
3. **Memberships, roles, and approval limits** — the `memberships`
   table (roles, `approval_limit` PKR 500,000) and `tenant_settings`.
4. **RLS policies and grants** — the policies themselves come back
   from the migrations in the repo, but the restore must verify
   they are actually applied (FORCE RLS, app-role grants) — see §5.
5. **Storage objects** — the `invoice-originals` bucket contents.
   The database stores only SHA-256 hashes and paths; the bytes live
   in the bucket. A database backup without the bucket leaves
   invoices pointing at files that do not exist.
6. **Configuration** — environment variable names and non-secret
   values (CORS origins, `APP_ENV=pilot`, `LLM_PROVIDER=none`,
   `ERP_ADAPTER=mock`, `STORAGE_BUCKET=invoice-originals`); secret
   values from the founder's secure store, never from a backup file.
7. **Encryption / signing dependencies** — the Auth JWKS endpoint
   (ES256 tokens verified via JWKS; no JWT secret is set) and the
   audit-chain hash function (SHA-256 over the canonical envelope —
   no key, but the verification code must be the same version that
   wrote the chain, or the chain will not verify).

## 5. Restore-verification criteria

A restore is not complete when the data loads. It is complete when
**all** of these pass on the restored copy:

1. Row counts match the backup manifest, table by table (the drill
   script does this).
2. Every invoice with a recorded `storage_path` has its file present
   in the restored bucket and its SHA-256 equals the recorded
   `file_sha256` (the drill script does this).
3. The audit hash chain verifies end-to-end
   (`scripts/verify-audit-chain.py` or `POST /api/v1/audit/verify`).
4. RLS holds: the cross-tenant tests pass against the restored
   database, and `scripts/validate-hosted-supabase.sh --check-only`
   reports FORCE RLS on and the app-role grants correct.
5. The two pilot users can sign in and see only their own tenant's
   data (smoke test §C).
6. The hosted smoke test (§B and §C) passes in full.
7. The restored data is *not* the seed data: pilot uploads,
   decisions, and postings made after seeding are present. If they
   are not, the restore recreated the seed, not the pilot's work —
   say so plainly.

## 6. Infrastructure limitations

- **No free Supabase project slot.** The founder's Supabase org
  already holds two active projects (CaseThread and the PayableFix
  pilot) against the two-project free allowance. There is nowhere
  free to restore *to* — a restore target would need a pause, a
  deletion, or a paid upgrade, each a founder decision. Do not
  assume a scratch project is available.
- **Supabase Free has no automatic backups and no point-in-time
  recovery.** The only backup is one somebody makes by hand.
- **No backup of Auth identities is provided by the free tier.**
  Auth users must be recreated or exported deliberately; they are
  not in `pg_dump`.
- **Render Free has no backups.** The API service is stateless and
  redeployable from Git; its state lives in Supabase, not on Render.
- **Netlify Free has no backups.** The web app is redeployable from
  Git; every deploy is kept and can be redeployed.
- **The local drill backups are not hosted backups.** Do not present
  `backups/backup-20261115-*` as evidence the pilot is backed up.

## 7. A safe future backup-and-restore drill (definition only — not approved)

When the founder approves a drill, it should run in this order.
Nothing below is authorised now.

1. **Agree the target first:** a scratch Supabase project (needs a
   free slot — see §6) or a local database. Never drill against the
   live pilot project.
2. **Take the backup with the existing tooling:**
   `scripts/backup-scheduled.sh` (database `pg_dump -Fc` + storage
   copy, paired by timestamp) plus an Auth user export from the
   dashboard. Record the manifest.
3. **Restore into the scratch target** using `docs/backup-restore.md`
   (or the drill script's restore path). Do not touch the live
   project.
4. **Verify with §5, all seven criteria.** Any failure stops the
   drill and is recorded; a drill that skips verification proves
   nothing.
5. **Destroy the scratch target afterwards** (it holds a copy of
   pilot data) and record the result: date, backup size, restore
   time, verification outcome.
6. **Decide the schedule from the drill result** — daily 02:00 is
   the proposed cadence in `scripts/backup-cron.txt`; the drill
   should confirm the backup actually completes inside that window
   before anyone installs the cron.

## 8. What to do if data is lost today

1. Tell the founder immediately. Do not attempt a restore, a
   re-seed, or a "fix" on your own.
2. Preserve what remains: pause the API, keep the logs, do not
   delete the project.
3. The founder decides: re-seed from the repo (seed data back,
   pilot work lost — say so plainly) or wait for a recovery option.
4. Record the loss and the decision in `PLAN.md`. A data loss that
   is not recorded will be misremembered as a backup that existed.
