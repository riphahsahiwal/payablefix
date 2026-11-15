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
