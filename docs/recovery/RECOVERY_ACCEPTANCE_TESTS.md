# Recovery Acceptance Tests — PayableFix (24% backup workstream, 2026-11-22)

**Status:** design only. These tests define what "passed" looks like
for the hosted backup gate. **No hosted test in this document has
been run** — the local results in §6 are the tooling's behaviour on
synthetic data, and a local pass is never presented as a hosted pass.

**Real-data permission remains blocked** until the authorized hosted
gate passes: the hosted backup test (§2) and the hosted restore drill
(§3) both green on a founder-approved scratch target, with the
evidence recorded per test. The provisional RPO 24 h / RTO 48 h are
planning targets, not pass marks, until the founder sets them (§4).

Companion documents: `HOSTED_RECOVERY_PROPOSAL.md` (exact steps,
risks, credentials, costs) and `docs/recovery/RESTORE_VERIFICATION.md`
(the seven criteria, made executable). The gap register
(`docs/recovery/GAP_REGISTER.md`) stays open until these tests pass
hosted.

## 1. Test inventory

| ID | Test | Level | Founder approval needed |
|---|---|---|---|
| AT-B1 | Scheduled backup produces a complete, verifiable backup dir | Hosted | Schedule + location + holder (F-01/F-03) |
| AT-B2 | Retention pruning keeps 7 daily + 4 weekly, deletes nothing inside the window | Hosted (same runs as AT-B1) | Retention confirmation (F-08) |
| AT-B3 | A backup older than the window is pruned, and the prune is logged | Hosted | Retention confirmation (F-08) |
| AT-R1 | Hosted restore drill: dump + storage + Auth into a scratch target | Hosted | Target decision (F-04) + drill approval naming backup + target (F-06) |
| AT-R2 | Restore from a corrupt dump fails loudly and falls back | Hosted (same drill window as AT-R1) | Drill approval (F-06) |
| AT-R3 | Restore ordering: DB → storage → Auth → verify → re-point | Hosted (AT-R1) | Drill approval (F-06) |
| AT-R4 | Version compatibility: restored `schema_migrations` = repo | Hosted (AT-R1) | Drill approval (F-06) |
| AT-R5 | Failure handling: half-restored target is dropped and rebuilt, never patched in place | Hosted (AT-R1, induced) | Drill approval (F-06) |
| AT-S1 | Secrets/config recovery: app re-points from repo + secure store, never from a backup file | Hosted (AT-R1) | — (procedure check) |
| AT-T1 | RPO measured: loss window vs founder-set target | Hosted (AT-R1) | RPO target (F-02) |
| AT-T2 | RTO measured: loss confirmation → smoke test passing vs founder-set target | Hosted (AT-R1) | RTO target (F-02) |
| AT-L1–L4 | Local drill equivalents (tooling proof) | Local | None (already run — §6) |

## 2. Hosted backup tests (AT-B1–B3)

### AT-B1 — scheduled backup produces a complete backup dir

- **Setup:** daily cron installed on the pilot host
  (`scripts/backup-cron.txt` → `scripts/backup-scheduled.sh`),
  `PGURL` set to the backup-role DSN, `BACKUP_ROOT` set to the
  approved host volume. Three consecutive scheduled runs.
- **Procedure:** after each run, inspect the new
  `backups/backup-YYYYMMDD-HHMMSS/` dir. Do not run any restore yet.
- **Pass criteria (all, per run):**
  - `MANIFEST.txt` exists with `dump_sha256`, `dump_size`,
    `storage_source`, `storage_files`, `storage_size`,
    `[tables]` (21 tables, counts ≥ 0) and `[migrations]`
    (exactly the repo's migration files).
  - `sha256sum` of the dump file equals `dump_sha256` in the manifest.
  - `storage.sha256` verifies (`sha256sum -c` in the storage copy:
    0 missing, 0 mismatched).
  - The `LATEST` symlink points at the newest backup dir.
  - The backup contains no `.env` file and no credential value
    (grep the manifest + dump listing for credential key names;
    the dump holds data, not secrets).
  - The run is recorded with its log; a failed run alerts the
    founder the same day (a missed day doubles the RPO window —
    never silently skipped).
- **Fail examples:** manifest missing a section; SHA mismatch;
  `storage.sha256` failure; `LATEST` stale; a credential found in
  the backup; a missed run with no alert.
- **Evidence to record:** backup dir names, manifest contents,
  `sha256sum -c` output, cron log.

### AT-B2 — retention keeps 7 daily + 4 weekly

- **Setup:** the backup root holds ≥ 12 dated backup dirs (real
  runs, or the verified pruning logic from the 2026-11-15 check:
  12 fake dated dirs + 1 real run kept 9, pruned 5).
- **Pass criteria:** after a scheduled run, the 7 most recent
  backups remain, plus the newest backup of each of the last 4 ISO
  weeks; nothing inside the window is deleted; the prune list is
  logged.
- **Fail examples:** a backup inside the window deleted; a weekly
  representative missing; pruning not logged.

### AT-B3 — pruning of an expired backup is logged and irreversible-by-design

- **Procedure:** confirm one backup older than the window is pruned
  by the script (not by hand) and the prune appears in the run log.
- **Pass criteria:** the pruned dir is gone, the log names it, and
  no backup inside the window was touched.
- **Note:** pruning deletes irreversibly — that is why the retention
  rule is a founder-confirmed policy (F-08), not an operator
  preference.

## 3. Hosted restore drill (AT-R1–R5, AT-S1)

Run on the founder-approved **scratch** target, never the live pilot
project, with the exact backup and target named in the approval
before the restore starts. The drill restores a backup taken by
AT-B1.

### AT-R1 — hosted restore drill (the gate test)

- **Procedure:** follow `HOSTED_RECOVERY_PROPOSAL.md` §2 Phases 1–4
  exactly, in order. Record the wall-clock time of every phase.
- **Pass criteria — all ten must pass, no exceptions:**
  1. Manifest dump SHA-256 matches the dump on disk.
  2. `pg_restore` succeeds into the scratch target.
  3. `schema_migrations` in the restored DB matches the repo exactly.
  4. Per-table row counts match the manifest's `[tables]` section.
  5. FORCE RLS on for every public app table (except
     `schema_migrations`); RLS policy count matches the source.
  6. Every stored file's SHA-256 matches its recorded
     `file_sha256`; the storage copy matches `storage.sha256`.
  7. Audit hash chain verifies end to end for every tenant
     (`verify_chain` / `POST /api/v1/audit/verify`).
  8. Pilot users sign in and see only their own tenant's data.
  9. Hosted smoke test passes in full.
  10. Pilot uploads, decisions, and postings made after seeding are
      present (named records, not "the data looks right"). If they
      are not, the restore recreated the seed — **fail**, say so
      plainly, do not re-point the app.
- **Fail examples:** any criterion above fails; any criterion is
  skipped "to save time"; the app is re-pointed before all ten pass.
- **Evidence to record:** date, backup used (exact dir), target,
  restore time per phase, per-criterion pass/fail with output, the
  full log, the scratch target's destruction afterwards.

### AT-R2 — corrupt backup fails loudly and falls back

- **Procedure:** during the drill window, present a backup whose
  dump SHA does not match its manifest (tampered copy, scratch
  only). Attempt the restore.
- **Pass criteria:** the drill refuses the corrupt backup at the SHA
  check (before `pg_restore`), falls back to the previous day's
  backup within retention, and records the corrupt one. The
  fallback restore then passes AT-R1 criteria 1–10.
- **Fail examples:** the corrupt backup is restored anyway; the
  failure is discovered during `pg_restore` instead of before it;
  no fallback exists within retention.

### AT-R3 — restore ordering

- **Procedure:** observe (do not shortcut) the Phase 3 order: DB →
  storage → Auth → RLS/chain verify → smoke test as pilot users →
  re-point.
- **Pass criteria:** each step's verification passes before the next
  step starts; Auth is restored before any sign-in check (a DB-only
  restore must not be called complete — memberships and audit rows
  would point at nobody).
- **Fail examples:** storage restored before the DB; sign-in tested
  before Auth restore; re-point before verification.

### AT-R4 — version compatibility

- **Procedure:** during the drill, check `schema_migrations` in the
  restored DB against the repo (AT-R1 criterion 3) **and** against
  the manifest's `[migrations]` list (three-way).
- **Pass criteria:** all three agree (7 files at the current
  migration set). A mismatch stops the restore — it is a reason to
  stop, not to proceed.
- **Fail examples:** restored DB has an older/newer migration set
  than the code; the mismatch is noted but the restore continues.

### AT-R5 — failure handling (half-restored target)

- **Procedure:** induce a failure mid-restore on the scratch target
  (e.g. kill `pg_restore` part-way, or restore from a truncated
  dump copy — scratch only).
- **Pass criteria:** the operator stops, drops the scratch target,
  re-creates it, and restores again from the same backup; the second
  attempt passes AT-R1 criteria 1–10. No blind retry against the
  half-restored database. Two failures → escalate to the founder
  with the log.
- **Fail examples:** retrying against the half-restored DB; patching
  the half-restored DB by hand; proceeding with verification skipped.

### AT-S1 — secrets / configuration recovery

- **Procedure:** re-point the app at the restored target using only
  the repo (`render.yaml`, `netlify.toml`, migration files) plus
  secret values from the founder's secure store.
- **Pass criteria:** the app starts and passes the hosted smoke test
  without any secret being read from a backup file; no credential
  value appears in a backup artifact, a log, or chat; the backup-role
  DSN used for the backup is not the app role and not the
  service-role key.
- **Fail examples:** a secret copied out of a backup; the service-role
  key used for the restore; a credential pasted in chat or a log.

## 4. RPO / RTO measurement (AT-T1, AT-T2)

**Until the founder sets targets, there is no pass/fail here — only
measurements.** The provisional 24 h / 48 h are planning targets,
not pass marks.

### AT-T1 — RPO measured

- **Measure:** the loss window = time between the newest verified
  backup (AT-B1) and the loss. List the pilot work in that window
  by name (invoice numbers, decisions, postings) — that work is
  lost and must be reported, not hidden.
- **Pass (once a target is set):** measured loss window ≤ founder-set
  RPO target. If it misses, the schedule changes (or the target
  does) — the numbers are not adjusted to fit.

### AT-T2 — RTO measured

- **Measure:** wall-clock time from loss confirmation
  (proposal Phase 1.1) to the hosted smoke test passing
  (Phase 4.2), with per-phase timings.
- **Pass (once a target is set):** measured time ≤ founder-set RTO
  target. Local data-size timings (restore 7–12 s on dev data) are
  **not** the RTO: a hosted recovery is dominated by provisioning,
  access, and human decision time.
- **What "passed" looks like:** a drill record that states the
  measured RPO and RTO next to the founder-set targets, with the
  lost work named and the per-phase timings attached. A record that
  claims "RTO met" without timings is not evidence.

## 5. Local drill equivalents (AT-L1–L4) — tooling proof, already run

These prove the **tooling** on synthetic data. They do not satisfy
any hosted test above.

| ID | Local equivalent | Result 2026-11-22 (24% workstream) | Log |
|---|---|---|---|
| AT-L1 | `backup-drill.sh` end to end (dump + restore + verify) | **Passed, exit 0** — 21 tables, counts matched; dump 124K, sha `318d8172…`; storage 312 files / 7.7M; restore 7 s; documents checked 1 (fixture), missing 0, mismatches 0, out of scope 13; audit chain intact tenant `1111…` 136 events, tenant `2222…` 0 events | `backup-drill-24pct.log` |
| AT-L2 | `backup-scheduled.sh` produces a cron-shaped backup | **Passed, exit 0** — dump 124K, sha `b9989783…`; storage 312 files / 7.7M; manifest with `[tables]` + `[migrations]`; kept 1 of 1, pruned 0 | `backup-scheduled-24pct.log` |
| AT-L3 | `restore-drill.sh` on the AT-L2 backup | **Passed, exit 0** — manifest SHA matched; restore 12 s; schema matched repo (7 files); manifest check: all 21 tables matched, migrations matched (7 files); FORCE RLS + 21 policies; storage.sha256 matched; documents checked 1 (fixture), missing 0, mismatches 0, out of scope 13; audit chain intact both tenants (136 + 0 events) | `restore-drill-24pct.log` |
| AT-L4 | Negative tests (failure handling must fail) | **Results below** — each tampered copy must fail `restore-drill.sh` with a nonzero exit and a named failure | `restore-drill-neg-*.log` |
| AT-L5 | RLS behaviour as the app role in the restored DB (Phase 9, 2026-11-23) | **Passed, exit 0, in both drills** — new step 7 (`scripts/verify_restored_rls.py`): grants gate (app role holds SELECT on all 20 app tables), no-claims sees 0 invoices, demo-tenant claims see exactly their own invoices, other-tenant probe invoice denied, cross-tenant INSERT denied (`InsufficientPrivilege`). Before the grants fix the same step **failed, exit 1**, naming the missing grants — the red run that proved the check catches the defect (see §5 P9 notes). Standalone test: `scripts/tests/test_verify_restored_rls.sh` (3 checks, 0 failures) | `08-backup-drill-green.log`, `09-restore-drill-green.log`, `07-restore-drill-red.log`, `15-rls-test-rerun.log` |

### AT-L4 negative-test outcomes (2026-11-22, all measured)

| Tamper | Expected failure | Measured |
|---|---|---|
| Corrupt dump (truncated to 1 KB, manifest SHA untouched) | SHA check fails → drill exits nonzero before `pg_restore` | **exit 1** — `FAIL: manifest sha b9989783… != actual 7a84b914…` (`restore-drill-neg-corrupt-dump.log`) |
| Corrupt dump (truncated to 1 KB, manifest SHA updated to match) | `pg_restore` fails → drill exits nonzero **with** a diagnostic | **exit 1** — `pg_restore: error: could not read from input file: end of file` + `ERROR: pg_restore reported an error restoring …` (`restore-drill-neg2-matching-sha.log`). First run of this case exposed a real bug: `pg_restore_checked` used `cmd; rc=$?`, which under `set -e` exits the shell before `rc` is read, so the drill died with no diagnostic. Fixed (`|| rc=$?`) with a regression test (`test_pg_tools.sh`, set -e case) and re-verified — this is the second run. |
| Tampered manifest `dump_sha256` (all zeros) | Step 1 SHA check fails → drill exits nonzero before `pg_restore` | **exit 1** — `FAIL: manifest sha 0000… != actual b9989783…` (`restore-drill-neg-tampered-sha.log`) |
| Tampered manifest `[tables]` count (`invoices` 35 → 36) | Step 3b manifest check fails → drill exits nonzero | **exit 1** — `MISMATCH invoices: expected=36 restored=35` + `FAIL: restored DB does not match the manifest` (`restore-drill-neg-tampered-counts.log`) |
| Deleted storage file (`storage.sha256` unchanged) | Step 5 `sha256sum -c` fails → drill exits nonzero | **exit 1** — `./invoice-originals/13abeb4e….pdf: FAILED open or read` + `FAIL: storage copy does not match storage.sha256` (`restore-drill-neg-deleted-file.log`) |

All five negative runs dropped their scratch databases afterwards
(verified: no `*drill*` / `*restore*` database remains). A negative
test that passes is a drill-script defect, not a pass.

### AT-L1–L5, Phase 9 re-run (2026-11-23, Final 21%)

Branch `work/21pct-p9-backup` (from Candidate A `d17a9c7`), fresh
branch-consistent scratch source (7 migrations + seed: 22 invoices,
66 audit events, 2 tenants). Logs in
`~/workspace/21pct-final-logs/p9/`.

| ID | Result 2026-11-23 |
|---|---|
| AT-L1 | `backup-drill.sh` **passed, exit 0** — wall 19 s, restore 7 s; dump 108K, sha `4572dbe7…`; storage 312 files / 7.7M; 21 tables matched; documents checked 1 (fixture), missing 0, mismatches 0, out of scope 0; audit chain intact both tenants (66 + 0 events) |
| AT-L3 | `restore-drill.sh` on that backup **passed, exit 0** — wall 13 s script time, restore 6 s; manifest SHA matched; schema matched repo (7 files); manifest check: all 21 tables matched, migrations matched (7 files); FORCE RLS + 21 policies; storage.sha256 matched; documents checked 1, 0 missing, 0 mismatches, 0 out of scope; audit chain intact both tenants (66 + 0 events) |
| AT-L5 | Step 7 in both drills **passed** (see table above). The pre-fix `restore-drill.sh` run **failed, exit 1**, at step 7 with `FAIL: grants missing — re-apply scripts/db-apply-app-role-grants.sql after pg_restore` — the red run that proved the check works before the grants fix landed |
| AT-L4 | Four fresh failure-injection cases, **all exit 1 with a named failure**: (1) truncated dump (1 KB) with the manifest SHA updated to match → `pg_restore: error: could not read from input file: end of file` + `ERROR: pg_restore reported an error restoring …`; (2) manifest missing the `invoices` `[tables]` line → `MISMATCH invoices: expected=None restored=22` + `FAIL: restored DB does not match the manifest`; (3) backup of the 8-migration dev DB vs the 7-migration repo → step 3 `FAIL: schema_migrations in the restored DB does not match supabase/migrations/` (both lists printed) — the P6 migration is **not** covered on this branch and the drill must be re-run after P6 integration; (4) `pg_restore` into a DB with the P6 migration already applied (no drop) → exit 1, 144 `pg_restore: error` lines (`schema "auth" already exists`, `function "uid" already exists`, …); recovery path is drop + re-create + restore again, never patching in place |

**Defect found in this re-run (fixed in-slot):** `pg_restore
--no-owner --no-privileges` does not restore GRANTs — the restored
DB had 0 table ACLs and the app role got `permission denied` on
every query (source dev DB: SELECT = true; restored: false), while
all superuser-only checks passed. Fix: `scripts/db-apply-app-role-grants.sql`
+ `apply_app_role_grants` in `scripts/pg-tools.sh`, called by both
drill scripts right after `pg_restore`, and the step-7 grants gate
in `scripts/verify_restored_rls.py`. The hosted proposal now
carries the same step (§2 step 3.2b).

**Honest limits, still true:** per-invoice linkage coverage is the
synthetic fixture only (seeded invoices have `storage_path` NULL);
byte-level coverage is all 312 files via `storage.sha256`. No P9
result is a hosted result — AT-B1–B3 / AT-R1–R5 / AT-T1–T2 remain
unrun, and RPO 24 h / RTO 48 h remain planning targets, not
achievements, on hosted infrastructure.

## 6. Resource + time estimates (local, measured; hosted, estimated)

| Item | Measured (local) | Estimated (hosted) |
|---|---|---|
| `pg_dump -Fc` (dev data) | ~1 s (dump 124K) | Minutes at most at pilot scale; dominated by host, not data |
| `pg_restore` into scratch DB | 7 s (`backup-drill.sh`), 12 s (`restore-drill.sh`) | Minutes; host provisioning dominates |
| Full restore + verification (local) | < 1 min of script time (plus lock waits in the shared-dev environment) | Provisioning + Auth export + human checks dominate; measure in the AT-R1 drill, do not guess |
| Phase 9 re-run (2026-11-23, branch-consistent scratch source) | `backup-drill.sh` wall 19 s / restore 7 s; `restore-drill.sh` wall 13 s script time / restore 6 s (wall-clock 1301 s including a ~21 min wait for the shared test lock held by another worker's suite — lock waits are not drill time) | Same as above; the lock wait is a local-shared-environment artefact, not a recovery cost |
| Monthly local drill (operator) | ~1 h incl. verification + record | Same locally; the hosted drill adds founder-decision + provisioning time (AT-T2 measures it) |
| Storage copy (312 files / 7.7M) | < 1 s local copy | Bucket copy time depends on the provider; measured in AT-R1 |

## 7. What this design does not cover

- **Real customer data:** no test here uses real customer data. The
  pilot data is synthetic; the first real-data pilot needs the hosted
  gate (AT-B1 + AT-R1) green first.
- **Hosted Auth export procedure:** the procedure itself (who
  exports, where it is stored, how often) is a founder decision
  (F-05); AT-R1 assumes it exists and tests that the restore uses it.
- **Second backup copy:** whether an off-host copy is needed is a
  founder decision (F-07); no test here assumes one exists.
- **Supabase Pro / PITR:** not assumed, not tested, not authorized.
  If the founder ever approves Pro, its managed backups become a
  second backup mechanism with their own acceptance test — not a
  replacement for AT-B1/AT-R1.
