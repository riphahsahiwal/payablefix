# Backup and restore — runbook

How backups work, how a restore is verified, and what the drill
proved. Local dev only: nothing here connects to a production or
staging database, and no production backup schedule exists yet — that
is a founder decision (see "Decisions needed").

## What must be backed up together

A restore is only complete when **both** halves come back:

1. **The database** — all tenant tables, including `audit_events`
   (the tamper-evident chain) and `schema_migrations`. Without the
   audit table a restore loses the evidence that decisions were made.
2. **The storage directory** (`apps/storage/`) — the uploaded invoice
   files. The database only stores their SHA-256 and path; the bytes
   live on disk (local dev) or in the storage bucket (production).
   A database-only restore leaves invoices pointing at files that do
   not exist.

Back up both in the same window and keep them paired (same timestamp
in the backup name). A database backup from Tuesday with storage from
Friday is not a restore — it is a mismatch.

## Drill (verified 2026-11-15)

Script: `scripts/backup-drill.sh` — run it any time; it only reads
the source database.

```
bash scripts/backup-drill.sh [source_db] [backup_dir]
# defaults: ap_invoice_dev, _bootstrap-logs/backup-drill
```

What it does:

1. Snapshots per-table row counts for all 21 public tables.
2. `pg_dump -Fc` the source DB; copies `apps/storage` to the backup dir.
3. Restores into a fresh database `ap_invoice_drill` (created, then
   dropped by the script's cleanup trap).
4. Verifies row counts match table by table.
5. Verifies every invoice with a recorded `storage_path`: the file
   exists in the restored storage copy and its SHA-256 equals the
   recorded `file_sha256`. Invoices with a SHA but no path (dev seed
   rows — no file was ever uploaded) are counted and reported, not
   treated as missing files; in production that count must be zero.
6. Verifies the audit hash chain (`verify_chain`) for every tenant
   in the restored database.

Result 2026-11-15 on the dev DB: **passed**. 21 tables, all counts
matched; 7 stored documents, 0 missing, 0 hash mismatches; audit
chain intact for the demo tenant (109 events checked). Backup
artifacts kept at `_bootstrap-logs/backup-drill/` (112 KB dump,
6.7 MB storage copy). Full log: `_bootstrap-logs/backup-drill2.log`.

## Drill (re-verified 2026-11-23, Phase 9 — Final 21%)

Re-ran fresh on branch `work/21pct-p9-backup` (from Candidate A
`d17a9c7`, 7 migrations), against a scratch source database built
from the branch's own migrations + seed (not the shared dev DB, so
the drill proves this branch exactly):

```
# 1. Build a branch-consistent scratch source (migrate + seed):
dropdb ap_invoice_p9_src; createdb ap_invoice_p9_src
AP_INVOICE_DBS=ap_invoice_p9_src bash scripts/db-migrate.sh   # 7 files
DATABASE_URL=<scratch superuser DSN> python scripts/seed.py    # 10.4 s

# 2. Backup drill (reads the source only; restores + verifies into ap_invoice_drill):
STORAGE_SOURCE=<main checkout>/apps/storage \
  bash scripts/backup-drill.sh ap_invoice_p9_src <backup_dir>

# 3. Restore drill (restores the backup dir as stored into ap_invoice_restore_drill):
bash scripts/restore-drill.sh <backup_dir> ap_invoice_p9_src <work_dir>
```

Measured 2026-11-23 (logs in `~/workspace/21pct-final-logs/p9/`):

- `backup-drill.sh`: **passed, exit 0** — wall 19 s, restore 7 s;
  dump 108K (`sha256 4572dbe7…`); storage 312 files / 7.7M;
  21 tables, counts matched; documents checked 1 (the synthetic
  fixture — all 22 seeded invoices have `storage_path` NULL, so the
  per-invoice linkage check covers the fixture only; the byte-level
  check covers all 312 files via `storage.sha256` in the restore
  drill), 0 missing, 0 mismatches, 0 out of scope; audit chain
  intact both tenants (66 + 0 events).
- `restore-drill.sh` on that backup: **passed, exit 0** — wall 13 s
  of script time, restore 6 s; manifest SHA matched; schema matched
  the repo (7 files); manifest check: all 21 tables matched,
  migrations matched; FORCE RLS + 21 policies; `storage.sha256`
  matched; documents checked 1, 0 missing, 0 mismatches,
  0 out of scope; audit chain intact both tenants (66 + 0 events).
- **Step 7 (new, Phase 9): RLS behaviour as the app role — ALL PASS
  in both drills:** app role holds SELECT on all 20 app tables;
  no-claims connection sees 0 invoices; demo-tenant claims see
  exactly their own invoices (23, including the drill fixture);
  the other tenant's probe invoice is denied; cross-tenant INSERT
  is denied (`InsufficientPrivilege`).

**Defect found and fixed in this re-run (read before any hosted
restore):** `pg_restore --no-owner --no-privileges` does **not**
restore the dump's GRANTs, so a restored database has zero table
ACLs and the app role gets `permission denied` on every query —
while every superuser-only check (counts, chain, FORCE RLS, policy
count) still passes. Proved 2026-11-23: source dev DB app-role
SELECT = true, restored DB = false, 0 tables with ACLs. Fix: both
drill scripts now re-apply the grants right after `pg_restore`
(`scripts/db-apply-app-role-grants.sql`, via
`apply_app_role_grants` in `scripts/pg-tools.sh`), and step 7
(`scripts/verify_restored_rls.py`) fails loudly if the grants are
ever missing again — verified red (step 7 exit 1, naming grants)
before the fix and green after. The hosted proposal now carries
the same step (Phase 2 step 3.2b): provisioning the target *before*
the restore does not survive it; grants are re-applied *after*.

**P6 migration caveat — CLOSED by the preflight re-run (see below,
2026-11-23):** the shared dev DB already carries
`20261123120000_decider_membership_lookup.sql` (P6), but this branch
— and the combined tree `work/21pct-final-combined` — do not contain
that migration file. A backup of the dev DB therefore fails
`restore-drill.sh` step 3 loudly (`FAIL: schema_migrations in the
restored DB does not match supabase/migrations/`, 8 files restored
vs 7 in the repo) — the divergence is caught, not silently restored.
The drill on this branch covers the 7 migrations it ships; **the
drill must be re-run after P6 is integrated** before anyone calls
the migration set covered. **Re-run done on the final tree
`ae0e757` (8 migrations incl. P6) — see "Drill (re-verified
2026-11-23, preflight — final tree)" below; the 8-vs-7 divergence
case above no longer applies to that tree.**

**Failure injection (all fail loudly, scratch DBs dropped after):**

| Case | Result |
|---|---|
| Truncated dump (1 KB) with the manifest SHA updated to match | `restore-drill.sh` exit 1 — `pg_restore: error: could not read from input file: end of file` + `ERROR: pg_restore reported an error restoring …` |
| Manifest missing one `[tables]` line (`invoices`) | exit 1 — `MISMATCH invoices: expected=None restored=22` + `FAIL: restored DB does not match the manifest` |
| Backup of the 8-migration dev DB vs the 7-migration repo | exit 1 at step 3 — version divergence caught (see P6 caveat above) |
| `pg_restore` into a DB that already has the P6 migration applied (no drop) | exit 1 — 144 `pg_restore: error` lines (`schema "auth" already exists`, `function "uid" already exists`, …). Recovery path: drop + re-create the target and restore again — never patch a half-restored DB in place |

Object-storage verdict (honest): byte-level coverage is complete —
`storage.sha256` verifies all 312 files in the backup. Per-invoice
linkage coverage is the synthetic fixture only (1 document), because
the seed writes `file_sha256` but `storage_path` NULL for every
seeded invoice; no seeded invoice ever had a real file to link.
That is the honest boundary of a local drill on synthetic data — in
production every path is under the one bucket and the check runs
with `--strict`.

## Drill (re-verified 2026-11-23, preflight — final tree)

Re-ran fresh on branch `work/preflight-backup` from the final
integrated tree `ae0e757` (tree `a61139be…`), against a
branch-consistent scratch source built from this tree's own 8
migrations + seed (not the shared dev DB, which has drifted to 35
invoices / 137 audit events under sibling preflight work — the drill
proves this tree exactly):

```
# 1. Build a branch-consistent scratch source (migrate + seed):
dropdb ap_invoice_preflight_src; createdb ap_invoice_preflight_src
AP_INVOICE_DBS=ap_invoice_preflight_src bash scripts/db-migrate.sh  # 8 files
cd apps/api
DATABASE_URL=<dev superuser DSN for ap_invoice_preflight_src> \
  PYTHONPATH=src ../../apps/api/.venv/bin/python ../../scripts/seed.py
cd ../..  # back to the repo root
# seeded: 22 invoices, 66 audit events, 2 tenants, 14 exceptions

# 2. Backup drill (reads the source only; restores + verifies into ap_invoice_drill):
STORAGE_SOURCE=<main checkout>/apps/storage \
  bash scripts/backup-drill.sh ap_invoice_preflight_src <backup_dir>

# 3. Restore drill (restores the backup dir as stored into ap_invoice_restore_drill):
bash scripts/restore-drill.sh <backup_dir> ap_invoice_preflight_src <work_dir>

# 4. Scheduled-backup run (the $0 manual path's mechanism, same source):
SRC_DB=ap_invoice_preflight_src STORAGE_SOURCE=<main checkout>/apps/storage \
  BACKUP_ROOT=<logs>/scheduled bash scripts/backup-scheduled.sh
```

Measured 2026-11-23 (logs in `~/workspace/preflight-final-logs/backup/`):

- `backup-drill.sh`: **passed, exit 0** — wall 56 s, restore 13 s;
  dump 108K (`sha256 ebe33090…`); storage 312 files / 7.7M;
  21 tables, counts matched; documents checked 1 (the synthetic
  fixture — all 22 seeded invoices have `storage_path` NULL, same
  boundary as Phase 9), 0 missing, 0 mismatches, 0 out of scope;
  audit chain intact both tenants (66 + 0 events).
- `restore-drill.sh` on that backup: **passed, exit 0** — wall 31 s,
  restore 6 s; manifest SHA matched (`ebe33090…`); schema matched
  the repo (**8 files, incl. P6 `20261123120000_decider_membership_lookup.sql`
  — the Phase 9 caveat is closed**); manifest check: all 21 tables
  matched, migrations matched; FORCE RLS + 21 policies;
  `storage.sha256` matched; documents checked 1, 0 missing,
  0 mismatches, 0 out of scope; audit chain intact both tenants
  (66 + 0 events).
- `backup-scheduled.sh`: **passed, exit 0** — wall 9 s; dump 108K
  (`sha256 7771cac1…` — a second dump of the same source; each backup
  self-describes via its own manifest SHA), storage 312 files /
  7.7M, manifest written, retention kept 1 of 1, `LATEST` refreshed.
- **Step 7 (RLS behaviour as the app role) — ALL PASS in both
  drills:** app role holds SELECT on all 20 app tables; no-claims
  connection sees 0 invoices; demo-tenant claims see exactly their
  own invoices (23, including the drill fixture); the other tenant's
  probe invoice is denied; cross-tenant INSERT is denied
  (`InsufficientPrivilege`).
- **Step-7 negative re-verified on this tree (grants gate still
  fails loudly):** restoring the same dump into a scratch DB
  *without* re-applying the grants, then running
  `scripts/verify_restored_rls.py`, exits 1 with
  `FAIL: app role holds SELECT on all public app tables (missing:
  approvals, audit_events, contract_prices, contracts,
  erp_postings...)` + `FAIL: grants missing — re-apply
  scripts/db-apply-app-role-grants.sql after pg_restore`; direct
  check confirms app-role SELECT on `invoices` is false in that
  state. The G-15 failure mode stays caught, not silently passed.
  Scratch DB dropped afterwards.

**Timings note:** the backup drill's 13 s restore (vs 3 s on the
FINAL-INT run of the same tree, logs 04/05 in
`~/workspace/21pct-final-logs/final/`) and 56 s wall are slower
than the earlier runs — the VM was under sibling preflight load
(apt replay + other workers' test runs) at the time. Timings on
dev-size data are measurements under load, not guarantees; a hosted
restore is dominated by provisioning and human time, not by these
seconds.

**Environment note (2026-11-23):** a VM replacement had wiped the
apt PostgreSQL 16 binaries and the `postgres` OS user before this
run. The system os-intent replay reinstalled `postgresql-16`
(16.15) and recreated `postgres` as uid 103 / gid 105, matching the
surviving `.pgdata` (103:105) — no ownership change was needed and
no sibling cluster was touched. The project cluster was already
running when checked (started by a sibling worker); the drills ran
against it without restarting it. The scratch source DB
(`ap_invoice_preflight_src`) was dropped after the drills; the
shared dev DB was never written to by this workstream.

**What this re-run does NOT prove:** still local synthetic data
only. No hosted backup, no hosted restore, no hosted verification
of any kind — the hosted gate stays open (see the proposal §7/§8).
The P6 caveat is closed for the local drill; the hosted gate is
unchanged.

## Scheduled backups (verified 2026-11-15, Phase 2 P4)

Script: `scripts/backup-scheduled.sh` — the script the pilot host's
cron runs (`scripts/backup-cron.txt`: daily 02:00 host time).
Each run creates `backups/backup-YYYYMMDD-HHMMSS/` with the `pg_dump
-Fc` dump, a copy of the storage directory, a `MANIFEST.txt` (dump
SHA-256, sizes, file counts) and a `storage.sha256` list, then prunes
to **7 daily + 4 weekly** copies and refreshes the `LATEST` symlink.
The script takes `PGURL` / `SRC_DB` / `STORAGE_SOURCE` /
`BACKUP_ROOT` from the environment (defaults: local dev) and never
contains a credential.

Verified locally on the dev DB (2026-11-15):

- Backup run: 1.3 s — dump 120 KB, storage 96 files / 6.8 MB,
  manifest written, retention kept 1 of 1.
- Restore from the produced backup into a scratch DB: **5 s**;
  full restore + verification **8 s** (dev data size: 21 tables,
  counts matched, manifest dump SHA matched, 8 stored documents
  0 missing / 0 hash mismatches, audit chain intact — demo tenant
  113 events checked).
- Retention pruning verified with 12 fake dated dirs + 1 real run:
  kept 9 (7 daily + 2 weekly), pruned 5 older/superseded ones; the
  weekly rule keeps the newest backup of each of the last 4 ISO
  weeks.

## Production backup plan (schedule ready, host pending)

When a hosted database exists, the same shape applies:

- **Database**: scheduled `pg_dump -Fc` via `scripts/backup-scheduled.sh`
  (or the host's managed backups — Supabase provides daily backups on paid plans, PITR on
  Pro). Keep 7 daily + 4 weekly copies (enforced by the script);
  test a restore monthly with the drill script against a scratch database.
- **Storage**: bucket versioning or a scheduled copy of the bucket
  (Supabase Storage has no built-in scheduled backup; copy objects
  to a second bucket or download them on the same schedule as the DB
  dump). Verify with the same SHA-256 check.
- **Secrets**: the backup must never contain `.env` or credential
  values — the dump holds data, not secrets. Store backup credentials
  in the password manager, not in the repo.
- **RTO / RPO — measured, not targeted:** on dev data a restore
  takes ~5 s and restore+verify ~8 s; the restore time on the pilot
  host will be dominated by host provisioning, not by the data
  (minutes, not hours, at pilot data sizes). With a daily schedule
  the worst-case data loss is up to 24 h (RPO). **The founder still
  sets the targets:** the RTO/RPO numbers above are measurements,
  not commitments — the pilot's RTO/RPO targets, the backup
  location, and who holds the backup credentials are founder
  decisions (see "Decisions needed").

## Decisions needed

- Hosted database + storage host (founder: hosted Supabase account).
- Backup schedule and retention (daily 02:00 + 7 daily / 4 weekly
  is the recommendation, implemented in `scripts/backup-scheduled.sh`
  — the founder confirms it when installing the cron).
- Who holds the backup credentials and where the backups live.
- RTO/RPO targets for the pilot (measured restore: ~5 s on dev
  data; the targets themselves are still the founder's call).
