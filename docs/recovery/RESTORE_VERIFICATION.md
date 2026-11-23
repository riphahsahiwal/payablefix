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
| 1 | Row counts match the backup manifest, table by table | Compare per-table counts in the restored DB against the manifest's `[tables]` section (`scripts/restore-drill.sh` step 3b, `--check-manifest`); `scripts/backup-drill.sh` §4 compares against the live source DB as well | `scripts/restore-drill.sh` / `scripts/backup-drill.sh` |
| 2 | Every invoice with a recorded `storage_path` has its file present in the restored bucket and its SHA-256 equals the recorded `file_sha256` | Hash every restored file and compare | `scripts/restore-drill.sh` §5 (also checks the backup's `storage.sha256` list) |
| 3 | The audit hash chain verifies end to end | `verify_chain` for every tenant | `scripts/restore-drill.sh` §6 / `scripts/verify-audit-chain.py` / `POST /api/v1/audit/verify` |
| 4 | RLS holds: FORCE RLS on, app-role grants correct, policies present | `relforcerowsecurity` on every public table; policy count matches the source; cross-tenant tests pass against the restored DB | `scripts/restore-drill.sh` §4 (FORCE RLS + policy count) + **§7 (Phase 9): `scripts/verify_restored_rls.py` proves it behaviourally — app-role grants gate, own-tenant visible, cross-tenant read/write denied, no-claims sees nothing**. The grants are re-applied after `pg_restore` (`scripts/db-apply-app-role-grants.sql`): without that step a restored DB has zero table ACLs and the app role cannot read it, while the superuser checks still pass — proved 2026-11-23. For a hosted restore the full cross-tenant suite still runs as well |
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
- 2026-11-22 (`scripts/restore-drill.sh`, P1 branch): **passed**
  (3rd run; runs 1–2 failed on script bugs, fixed in-slot) — see
  `docs/project/27PCT_P1_LOG.md` "Drill evidence".
- 2026-11-22 (`scripts/backup-drill.sh`, 24% backup workstream,
  **before** the script fixes): **failed, exit 1** — the storage
  copy held 0 files (a symlinked storage dir was copied as a link)
  and all 13 invoices with a recorded file were reported MISSING
  (their `storage_path` values point at another worktree's storage
  dir; the dev DB is shared across worktrees). Row counts matched
  (21 tables); the audit-chain step was never reached. This failure
  drove the 24% fixes: `cp -aL`, in-scope vs out-of-scope
  classification, and a synthetic fixture invoice in the drill DB.
- 2026-11-22 (24% backup workstream, **after** the fixes):
  `backup-drill.sh` **passed, exit 0** (restore 7 s; 21 tables;
  dump 124K; storage 312 files / 7.7M; documents checked 1 — the
  fixture — 0 missing, 0 mismatches, 13 out of scope; audit chain
  intact both tenants, 136 + 0 events);
  `backup-scheduled.sh` **passed, exit 0** (dump 124K; manifest
  with `[tables]` + `[migrations]`; kept 1 of 1);
  `restore-drill.sh` on that backup **passed, exit 0** (restore
  12 s; manifest SHA matched; schema matched the repo, 7 files;
  manifest check: all 21 tables matched, migrations matched;
  FORCE RLS + 21 policies; storage.sha256 matched; documents
  checked 1, 0 missing, 0 mismatches, 13 out of scope; audit chain
  intact both tenants, 136 + 0 events). Negative tests
  (`restore-drill-neg-*.log`): corrupt dump, tampered manifest SHA,
  tampered manifest counts, deleted storage file — each must fail
  with a nonzero exit; outcomes in
  `docs/recovery/RECOVERY_ACCEPTANCE_TESTS.md` §5.
- **Limitation (honest, still true):** the 13 ambient invoices with
  a recorded file are out of scope for a worktree backup — their
  files live in another worktree's storage dir, so the drill
  reports them, not verifies them. The only in-scope document the
  drill verifies is the synthetic fixture. That is the honest
  boundary of a local drill on a shared dev DB; in production every
  path is under the one bucket and the check runs with `--strict`.
- 2026-11-23 (Phase 9, Final 21%, branch `work/21pct-p9-backup`):
  both drills **passed, exit 0**, on a branch-consistent scratch
  source (7 migrations + seed: 22 invoices, 66 audit events, 2
  tenants) — `backup-drill.sh` wall 19 s / restore 7 s, dump 108K,
  storage 312 files / 7.7M, 21 tables, documents 1 (fixture), chain
  intact 66 + 0; `restore-drill.sh` wall 13 s / restore 6 s, schema
  7 files, FORCE RLS + 21 policies, `storage.sha256` matched, chain
  intact 66 + 0. **New step 7 (RLS behaviour as the app role) ALL
  PASS in both drills** (20 tables granted; no-claims 0; own-tenant
  23 incl. fixture; cross-tenant read + INSERT denied). **Defect
  found + fixed:** `pg_restore --no-privileges` drops all GRANTs
  (restored DB: 0 table ACLs, app role `permission denied` on every
  query, superuser checks still green) — grants are now re-applied
  after `pg_restore` and step 7 fails loudly without them (verified
  red, then green). **Failure injection, all exit 1 with a named
  failure:** truncated dump with matching SHA; manifest missing one
  `[tables]` line; 8-migration dev backup vs 7-migration repo
  (P6 migration **not** covered on this branch — re-run the drill
  after P6 integration); `pg_restore` into a DB with the P6
  migration already applied (144 errors). Per-invoice linkage
  coverage is the fixture only (seeded invoices have
  `storage_path` NULL); byte-level coverage is all 312 files.
  Logs: `~/workspace/21pct-final-logs/p9/` (`02`, `03`, `07` red,
  `08`, `09`, `10`–`15`).

None of the above is a hosted restore. The recovery gate stays OPEN.
