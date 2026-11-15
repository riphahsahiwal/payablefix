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

## Production backup plan (not yet in place)

When a hosted database exists, the same shape applies:

- **Database**: scheduled `pg_dump -Fc` (or the host's managed
  backups — Supabase provides daily backups on paid plans, PITR on
  Pro). Keep 7 daily + 4 weekly copies; test a restore monthly with
  this drill script against a scratch database.
- **Storage**: bucket versioning or a scheduled copy of the bucket
  (Supabase Storage has no built-in scheduled backup; copy objects
  to a second bucket or download them on the same schedule as the DB
  dump). Verify with the same SHA-256 check.
- **Secrets**: the backup must never contain `.env` or credential
  values — the dump holds data, not secrets. Store backup credentials
  in the password manager, not in the repo.
- **RTO / RPO** (to be set by the founder): with daily dumps the
  worst-case data loss is up to 24 h (RPO) and a restore is a
  `pg_restore` + storage copy, measured at ~10 s locally for this
  data size (RTO minutes, dominated by host provisioning).

## Decisions needed

- Hosted database + storage host (founder: hosted Supabase account).
- Backup schedule and retention (daily is the recommendation).
- Who holds the backup credentials and where the backups live.
- RTO/RPO targets for the pilot.
