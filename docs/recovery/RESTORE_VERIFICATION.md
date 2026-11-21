# Restore Verification — PayableFix (P1, 2026-11-22)

A restore is not complete when the data loads. It is complete when
**all** of these pass on the restored copy. Any failure stops the
restore and is recorded; a restore that skips verification proves
nothing.

These are the seven criteria from `docs/operations/RECOVERY.md` §5,
made executable. `scripts/restore-drill.sh` automates criteria 1–6
against a local scratch database; criterion 7 needs a human with the
pilot users' credentials and is never automated.

## The seven criteria

| # | Criterion | How it is checked | Tool |
|---|---|---|---|
| 1 | Row counts match the backup manifest, table by table | Compare per-table counts in the restored DB against the counts recorded at backup time | `scripts/backup-drill.sh` §4 (source present) / `scripts/restore-drill.sh` (manifest SHA + table presence; counts against the source DB where it is available) |
| 2 | Every invoice with a recorded `storage_path` has its file present in the restored bucket and its SHA-256 equals the recorded `file_sha256` | Hash every restored file and compare | `scripts/restore-drill.sh` §5 (also checks the backup's `storage.sha256` list) |
| 3 | The audit hash chain verifies end to end | `verify_chain` for every tenant | `scripts/restore-drill.sh` §6 / `scripts/verify-audit-chain.py` / `POST /api/v1/audit/verify` |
| 4 | RLS holds: FORCE RLS on, app-role grants correct, policies present | `relforcerowsecurity` on every public table; policy count matches the source; cross-tenant tests pass against the restored DB | `scripts/restore-drill.sh` §4 (FORCE RLS + policy count); full cross-tenant suite for a hosted restore |
| 5 | The pilot users can sign in and see only their own tenant's data | Sign in as each pilot user; list invoices/exceptions; assert tenant isolation | Manual smoke test (hosted only) |
| 6 | The hosted smoke test passes in full | `docs/hosted-smoke-test.md` | Manual (hosted only) |
| 7 | The restored data is *not* the seed data: pilot uploads, decisions, and postings made after seeding are present | Spot-check named pilot records (invoice numbers, decisions, `MOCK-` postings) against the pre-loss record | Manual — if they are not present, the restore recreated the seed, not the pilot's work; say so plainly |

## Additional checks (this workstream)

| # | Check | Why |
|---|---|---|
| 8 | Manifest dump SHA-256 matches the dump file on disk | A corrupt dump must be caught before `pg_restore`, not during it |
| 9 | `schema_migrations` in the restored DB matches `supabase/migrations/` exactly | Version compatibility: a restore from an older migration set against newer code (or vice versa) silently changes behaviour. The audit chain verifies with the code that wrote it — a version mismatch is a reason to stop, not to proceed |
| 10 | `storage.sha256` list matches the restored storage copy | Catches a partial or stale storage copy independently of the DB hashes |

## What "verified" means for each artifact

- **Backup directory:** `MANIFEST.txt` (dump SHA-256, sizes, file
  counts) + `storage.sha256` + the `LATEST` symlink. A backup
  directory without a manifest is not a verified backup — it is a
  pile of files.
- **Drill run:** date, backup used (exact directory), restore time,
  per-criterion pass/fail, and the log file. The log is kept with
  the backup record, not in chat.
- **Hosted restore:** all seven criteria above, plus the founder's
  approval naming the exact backup and the exact target, recorded
  before the restore starts.

## Local drill evidence

- 2026-11-15 (`scripts/backup-drill.sh`, dev DB): **passed** — 21
  tables, counts matched; 7 stored documents, 0 missing, 0 hash
  mismatches; audit chain intact (demo tenant, 109 events).
- 2026-11-15 (scheduled backup + restore, dev DB): **passed** —
  restore 5 s, restore+verify 8 s; 8 stored documents, 0 missing,
  0 hash mismatches; audit chain intact (113 events).
- 2026-11-22 (`scripts/restore-drill.sh`, this branch): see
  `docs/project/27PCT_P1_LOG.md` "Drill evidence" (filled in after
  the verification slot).

None of the above is a hosted restore. The recovery gate stays OPEN.
