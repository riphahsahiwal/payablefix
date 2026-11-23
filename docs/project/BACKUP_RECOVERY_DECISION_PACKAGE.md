# Backup and Recovery Decision Package — PayableFix (FR-40 workstream ERP, Phase 12)

> **Program:** PayableFix SECURITY-FIRST FINAL COMPLETION (founder master
> directive 2026-11-23 20:28 PKT). **Workstream:** ERP (Phases 10 + 11 + 12).
> **Branch:** `work/fr40-erp`, **base:** `work/preflight-gate-g` @ `60e6e4e`
> (tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`), verified by this worker
> before any work. Main untouched @ `23d622d`.
> **Status of this document:** SUPERSEDES the preflight §14 backup
> decision package — `docs/backup-restore.md` +
> `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md` as updated by preflight
> §14 @ `49d27d2` (drills re-run on `ae0e757`, pricing re-verified
> 2026-11-23). Two things make the supersession necessary, not
> cosmetic: (1) BOTH files on this branch (`60e6e4e`) are the
> PRE-preflight versions — the branch's own
> `HOSTED_RECOVERY_PROPOSAL.md` still conflates PITR into Pro (see
> §17 D-BKP-1) and its `backup-restore.md` lacks the Phase 9 +
> preflight drill sections (188 + 93 lines behind `49d27d2`); (2)
> pricing is re-verified again here, 2026-11-23, against Supabase's
> own docs (§5–§6, with sources + dates). Do not treat the branch's
> stale copies as current: this document is the authority, and any
> integration must carry it forward, not the older files.
> **Scope:** decision package only. No hosted backup was taken, no
> hosted restore was performed or drilled, no paid plan was
> subscribed to, no cron was installed. $0 spent. Real customer
> financial data remains prohibited. FR-01 remains the mandatory
> real-data gate; FR-04 (paid infrastructure) is NOT authorized.
> **Method:** local tooling re-verified against the code on `60e6e4e`;
> local drill evidence is cited from the coordinator-verified runs
> that already cover this tree (Gate G2, §2) — this workstream did
> NOT re-run the drills. Pricing re-verified against Supabase's
> public pricing/docs on 2026-11-23 (§5–§6). Line citations are to
> `60e6e4e` unless stated otherwise.
> **Evidence logs:** `~/workspace/fr40-final-logs/erp/` (numbered).

## 1. What "recovered" means (acceptance bar, unchanged)

A hosted recovery is complete only when ALL of the following are
true on the restored target — the same bar as the local drill, plus
the two criteria only a human can check (carried from the §14
proposal §1; the bar itself is not re-decided here):

1. The backup's manifest SHA-256 matches the dump on disk.
2. `pg_restore` succeeds into the target (any failure stops the
   recovery; a half-restored database is dropped and the restore
   starts again from scratch).
3. `schema_migrations` in the restored DB matches the repo exactly
   (version compatibility — a restore from an older migration set
   against newer code silently changes behaviour).
4. Per-table row counts match the manifest's `[tables]` section.
5. FORCE RLS is on for every public app table (except
   `schema_migrations`, migration bookkeeping) and the RLS policy
   count matches the source.
6. Every stored file's SHA-256 matches its recorded `file_sha256`,
   and the storage copy matches the backup's `storage.sha256` list.
7. The audit hash chain verifies end to end for every tenant.
8. The pilot users can sign in and see only their own tenant's data.
9. The hosted smoke test passes in full.
10. The restored data is **not** the seed data: pilot uploads,
    decisions, and postings made after seeding are present. If they
    are not, the restore recreated the seed, not the pilot's work —
    say so plainly and do not call the recovery complete.

Criteria 1–7 are executable by the drill scripts today (locally).
Criteria 8–10 need a human with the pilot users' credentials and
are never automated. The full acceptance-test design is in
`docs/recovery/RECOVERY_ACCEPTANCE_TESTS.md`.

**What must be backed up together.** A restore is only complete
when all three halves come back, from the same window, kept paired
(same timestamp in the backup name):

1. **The database** — all tenant tables, including `audit_events`
   (the tamper-evident chain) and `schema_migrations`. Without the
   audit table a restore loses the evidence that decisions were made.
2. **The storage directory / bucket** — the uploaded invoice files
   (`invoice-originals` bucket hosted, `apps/storage/` local). The
   database only stores their SHA-256 and path; the bytes live
   elsewhere. A database-only restore leaves invoices pointing at
   files that do not exist.
3. **Auth identities** — user IDs, emails, roles. Auth lives
   outside the app schema and is **not** in `pg_dump`
   (`docs/recovery/RECOVERY_SPEC.md:24`). A DB-only restore leaves
   memberships and audit rows pointing at nobody and users unable
   to sign in.

A database backup from Tuesday with storage from Friday is not a
restore — it is a mismatch.

## 2. Local drill evidence (what the tooling has actually done)

Local synthetic drills only — **none of this is a hosted recovery.**
This workstream did not re-run the drills; the evidence below is
carried from the runs that already cover the relevant trees, and
the coverage boundary is stated for each.

| Date / tree | Drill | Result |
|---|---|---|
| 2026-11-15 (dev DB) | `backup-drill.sh` | Passed — 21 tables, counts matched; 7 stored documents, 0 missing, 0 mismatches; audit chain intact (demo tenant, 109 events). |
| 2026-11-15 (dev DB) | Scheduled backup + restore | Passed — restore 5 s, restore+verify 8 s; 8 documents, 0 missing, 0 mismatches; audit chain intact (113 events). |
| 2026-11-23, Phase 9, branch `work/21pct-p9-backup` from Candidate A `d17a9c7` (7 migrations) | `backup-drill.sh` + `restore-drill.sh` + step 7 (RLS as app role) | Passed — branch-consistent scratch source (22 invoices, 66 audit events, 2 tenants). `backup-drill.sh` exit 0 (wall 19 s, restore 7 s; dump 108K, sha `4572dbe7…`; storage 312 files / 7.7M; 21 tables; documents 1 fixture, 0 missing/mismatch, 0 out of scope; chain intact 66 + 0). `restore-drill.sh` exit 0 (wall 13 s, restore 6 s; schema 7 files; 21 tables; FORCE RLS + 21 policies; `storage.sha256` matched; chain intact 66 + 0). Step 7 ALL PASS. **Defect found + fixed:** `pg_restore --no-owner --no-privileges` does NOT restore GRANTs (see §12). Failure injection, all exit 1 with a named failure (truncated dump; manifest missing a `[tables]` line; 8-migration dev backup vs 7-migration repo — version divergence caught; restore into a DB with P6 already applied — 144 errors). |
| 2026-11-23, preflight §14, branch `work/preflight-backup` from `ae0e757` (8 migrations incl. P6) | `backup-drill.sh` + `restore-drill.sh` + `backup-scheduled.sh` + step-7 negative | Passed — branch-consistent scratch source rebuilt from the tree's own 8 migrations + seed (22 invoices, 66 audit events, 2 tenants, 14 exceptions; shared dev DB NOT used — it had drifted to 35 invoices / 137 audit events). `backup-drill.sh` exit 0 (wall 56 s, restore 13 s — slower under sibling load; dump 108K, sha `ebe33090…`; storage 312 files / 7.7M; 21 tables; documents 1 fixture, 0/0/0; chain intact 66 + 0). `restore-drill.sh` exit 0 (wall 31 s, restore 6 s; schema **8 files incl. P6 — the Phase 9 caveat is closed**; 21 tables; FORCE RLS + 21 policies; `storage.sha256` matched; chain intact 66 + 0). `backup-scheduled.sh` exit 0 (wall 9 s; dump 108K, sha `7771cac1…`; retention kept 1 of 1). Step 7 ALL PASS in both drills. Step-7 negative re-verified: restore without grants → verifier exit 1 naming grants. |
| 2026-11-23, Gate G2, **on `60e6e4e` (9 migrations)** | Full confirmation battery incl. backup + restore drills | **Backup + restore drills exit 0** (coordinator-verified, `~/workspace/preflight-coordinator-state.md` Gate G2 row; API 501/2/0, web 145/145, E2E 57/57 first run, 9 migrations apply cleanly + idempotent). This is the drill evidence for THIS tree. The per-drill timings/counts for G2 are in the Gate G2 logs (`~/workspace/preflight-final-logs/gate-g2/`), not re-read here. |

**Honest boundary of every local drill above:** per-invoice
linkage coverage is the synthetic fixture only (1 document),
because the seed writes `file_sha256` but `storage_path` NULL for
every seeded invoice; no seeded invoice ever had a real file to
link. Byte-level coverage is complete (`storage.sha256` verifies
all 312 files). In production every path is under the one bucket
and the check runs with `--strict`.

**Timings note:** the backup drill's 13 s restore (vs 3 s on the
FINAL-INT run of the same tree) and 56 s wall were measured under
sibling preflight load. Timings on dev-size data are measurements
under load, not guarantees; a hosted restore is dominated by
provisioning and human time, not by these seconds.

## 3. Manual backup — the $0 path (Option A, recommended until the first paying customer)

Mechanism (all present on `60e6e4e`, verified by reading the
scripts):

- **Script:** `scripts/backup-scheduled.sh` — the script the pilot
  host's cron runs (`scripts/backup-cron.txt`: daily 02:00 host
  time). Each run creates `backups/backup-YYYYMMDD-HHMMSS/` with
  the `pg_dump -Fc` dump, a copy of the storage directory
  (`cp -aL`, so symlinked storage copies real files), a
  `MANIFEST.txt` (dump SHA-256, sizes, file counts,
  `storage_source`, `[tables]` counts, `[migrations]`) and a
  `storage.sha256` list, then prunes to **7 daily + 4 weekly**
  copies (`KEEP_DAILY` / `KEEP_WEEKLY` in the script) and refreshes
  the `LATEST` symlink. The script takes `PGURL` / `SRC_DB` /
  `STORAGE_SOURCE` / `BACKUP_ROOT` from the environment (defaults:
  local dev) and never contains a credential.
- **Verified locally:** backup run 1.3 s (2026-11-15, dev data:
  dump 120 KB, storage 96 files / 6.8 MB); retention pruning
  verified with 12 fake dated dirs + 1 real run (kept 9 — 7 daily
  + 2 weekly — pruned 5 older/superseded ones; the weekly rule
  keeps the newest backup of each of the last 4 ISO weeks).
  Preflight re-run on `ae0e757`: exit 0, wall 9 s, dump 108K,
  storage 312 files / 7.7M, manifest written, retention kept 1
  of 1, `LATEST` refreshed.
- **What it does NOT do:** it does not back up Auth identities
  (separate dashboard export, §7), does not encrypt the backup
  (§8), does not alert on failure (§15 G-12), and does not copy
  the backup anywhere else (§15 G-07). The cron is NOT installed
  until the founder authorises it (`backup-cron.txt` carries a
  GATE SUPERSEDED note: the pilot opened 2026-11-17 with backups
  deferred by founder decision; "Do not treat this file as proof
  a backup runs").
- **Credential:** `PGURL` must be a backup role with SELECT on all
  tables. The app role `ap_invoice_app` can dump the data; the
  superuser is NOT needed and must not be used from a cron job
  (`backup-cron.txt`). The password lives in the host's own
  credential store, never in the file or the repo.
- **RPO with a daily 02:00 schedule:** worst case up to 24 h (a
  loss just before the next run). A missed day doubles the RPO
  window — a missed backup is never silently skipped (RECOVERY_SPEC
  §6: alert the founder the same day).
- **Effort:** ~30 min once (install cron) + ~1 h/month drill +
  incident time. $0 cash.

## 4. Local scratch restore (the drill, proven locally)

Mechanism (present on `60e6e4e`):

- **Scripts:** `scripts/backup-drill.sh` (reads the source only;
  restores + verifies into `ap_invoice_drill`) and
  `scripts/restore-drill.sh` (restores a stored backup dir into a
  scratch DB). Both use `pg_restore_checked`
  (`scripts/pg-tools.sh:56`) — preserves `pg_restore`'s exit code
  and fails on any `pg_restore: error` line (the old `| grep -v
  warning || true` pipeline swallowed failures; fixed after a
  negative test, regression-tested).
- **Verification steps (each gates the next):** manifest SHA check;
  `pg_restore`; schema version vs repo; per-table counts vs
  manifest; storage SHA-256 list check; document linkage check
  (`scripts/verify_restored_documents.py` — exits 1 when 0
  documents were checked, so a silent 0-document pass cannot
  recur; `--strict` fails on any out-of-scope row, the production
  shape); audit chain verification; step 7 — RLS behaviour as the
  app role (`scripts/verify_restored_rls.py`).
- **Failure injection (all fail loudly, scratch DBs dropped
  after):** truncated dump (with manifest SHA updated to match);
  manifest missing one `[tables]` line; backup of the 8-migration
  dev DB vs the 7-migration repo (version divergence caught);
  `pg_restore` into a DB that already has the migration applied
  (144 errors — recovery path: drop + re-create the target, never
  patch a half-restored DB in place). Five tampered copies in the
  24% workstream (corrupt dump with/without matching manifest SHA,
  tampered manifest SHA, tampered manifest counts, deleted storage
  file) — all exit 1 with a named failure.
- **What the drill does NOT prove:** still local synthetic data
  only. No hosted backup, no hosted restore, no hosted verification
  of any kind — the hosted gate stays open.

## 5. Supabase Pro daily backups (Option B) — pricing re-verified 2026-11-23

**Verification date: 2026-11-23. Sources (all read 2026-11-23):**

- Supabase Docs, "Database Backups",
  https://supabase.com/docs/guides/platform/backups (page updated
  2026-11-12; crawled 2026-11-23 15:35 UTC): "We automatically
  back up all Pro, Team, and Enterprise Plan projects on a daily
  basis." "Pro Plan projects can access the last 7 days of daily
  backups. Team Plan projects can access the last 14 days …
  Enterprise … up to 30 days." "We recommend that free tier plan
  projects regularly export their data using the Supabase CLI `db
  dump` command and maintain off-site backups." Restoration: "The
  project is inaccessible during this process, so plan for
  downtime beforehand. Downtime depends on the size of the
  database."
- Supabase KB, "How much does a database-only Supabase project
  cost?", https://supabase.com/kb/faqs/platform/database-only-cost:
  "On the Pro plan, one database-only project costs $25 a month
  before any extra usage. That includes $10 a month in compute
  credits, which covers a project on Micro compute (1 GB of RAM),
  along with 8 GB of disk, 250 GB of egress, daily backups kept
  for 7 days, and email support. Pro projects don't pause."
- Corroboration (independent summaries checked 2026-11-23, all
  agreeing on $25/mo + $10 credit + daily backups kept 7 days):
  bytebase.com Supabase-vs-AWS pricing (updated Oct 2026);
  coderacle.com Supabase pricing explained (prices from
  supabase.com/pricing, Oct 2026); backupdrill.com Supabase
  backup guide (Aug 2026).

**What Pro buys:** $25/mo per organisation (plan fee; compute is
billed on top per project, by the hour, minus the $10/mo compute
credit — the credit covers exactly one project on Micro, which is
why a single-project Pro bill is $25). Managed daily database
backups kept 7 days; no pausing; 8 GB disk, 250 GB egress, 100 GB
file storage, 100,000 MAU, email support. A second project (e.g.
a scratch restore target on the same Pro org) adds its own compute
from ~$10/mo.

**What Pro does NOT buy (the part most often misread):**

- It does **not** include point-in-time recovery — PITR is a
  separate per-project add-on (§6). The branch's own
  `HOSTED_RECOVERY_PROPOSAL.md` (pre-preflight version) still
  lists "Supabase Pro (managed daily backups + point-in-time
  recovery)" as one row — that is wrong on this branch (see §17
  D-BKP-1).
- It covers the **database only**: not the Storage bucket objects
  and not Auth identities, which still need the manual steps in
  §1/§7.
- Its 7-day retention means a loss discovered after 7 days has no
  backup at all.
- It does **not** shrink RPO below a day: worst case is still up
  to 24 h.
- Restore is a managed dashboard operation, but verification +
  re-pointing still take human time; hosted RTO is unmeasured
  under every option.

**Status: Paid — NOT authorized.** Nothing here subscribes,
requests, or recommends subscribing now. Pro is listed so the
founder can see it and decline it.

## 6. PITR as a separately priced add-on (Option C) — pricing re-verified 2026-11-23

**Verification date: 2026-11-23. Sources (all read 2026-11-23):**

- Supabase Docs, "Database Backups",
  https://supabase.com/docs/guides/platform/backups (updated
  2026-11-12; crawled 2026-11-23 15:35 UTC), §Pricing: "Pricing
  depends on the recovery retention period." 7 days $0.137/hr
  ~$100/mo; 14 days $0.274/hr ~$200/mo; 28 days $0.55/hr
  ~$400/mo. "By default, we back up WAL files at two-minute
  intervals… Overall, in the worst case scenario, PITR achieves a
  Recovery Point Objective (RPO) of two minutes." Restoration is
  to any second in the window; the project is inaccessible during
  the restore.
- Supabase Docs, "Manage Point-in-Time Recovery usage",
  https://supabase.com/docs/guides/platform/manage-your-usage/point-in-time-recovery
  (updated 2026-10-23): PITR is charged by the hour — "you are
  charged for the exact number of hours that PITR is active for a
  project"; a partial hour is charged as a full hour. Its worked
  example totals **$130** (Pro $25 + Small compute $15 − $10
  credit + 7-day PITR $100).
- Corroboration: backupdrill.com Supabase PITR guide (Nov 2026)
  — "Since November 2026 its docs say PITR is available on all
  compute sizes, so a project on Micro can turn it on without a
  compute upgrade"; one Pro project with 7-day PITR "roughly
  $125/month, with the plan's $10 in compute credits covering the
  default Micro instance. Supabase's own billing example comes to
  $130 because it puts the project on Small compute."
  dreamhost.com Supabase cost guide (prices checked Oct 21, 2026)
  — the older position: "it needs at least Small compute", $130
  total. The Micro-vs-Small question is genuinely unresolved
  between sources published weeks apart; the honest figure is the
  range below, and the exact figure must be re-checked on the
  pricing page before any purchase.

**What PITR buys:** restore the database to any second in its
window (WAL archived every ~2 min; worst-case RPO ~2 min per
Supabase's own docs — a vendor claim, NOT measured here). It
replaces daily backups once enabled (it does not add to them).
Billed hourly in arrears per project; turning it on briefly to
test it still costs money (partial hour = full hour).

**What PITR does NOT buy:** it covers the **database only** (not
Storage, not Auth — same manual steps as Option B). It does not
remove the need for the AT-R1 hosted restore drill. It does not
give a measured hosted RTO.

**Cost (estimates, not quotes — Supabase sets these prices):**

| Item | Cost |
|---|---|
| Pro (one project, Micro compute, $10 credit covers compute) | $25/mo |
| PITR add-on, 7-day window | +$100/mo |
| **Pro + 7-day PITR, Micro compute** | **~$125/mo** |
| **Pro + 7-day PITR, Small compute ($15)** | **~$130/mo** (Supabase's own worked example) |
| PITR 14-day window | +$200/mo (Pro + 14d ≈ $225–230/mo) |
| PITR 28-day window | +$400/mo (Pro + 28d ≈ $425–430/mo) |

**Status: Paid — NOT authorized.** Nothing here subscribes,
requests, or recommends subscribing now.

## 7. Object-storage backup requirements

- **Requirement (RECOVERY_SPEC §1–§2):** the `invoice-originals`
  bucket is copied on the same schedule as the DB dump, and
  verified with the same SHA-256 check. Supabase Storage has no
  built-in scheduled backup; the copy goes to a second bucket or
  is downloaded on the same schedule as the DB dump.
- **Current state (GAP_REGISTER G-11, open):** NO hosted
  bucket-copy mechanism exists. The requirement is stated, but no
  second bucket, download script, or object-count record exists
  for the pilot. A DB-only restore leaves invoices pointing at
  files that do not exist.
- **Locally:** `apps/storage/` is copied with `cp -aL` and verified
  via `storage.sha256` (§4). The hosted equivalent (bucket copy +
  object list) is unwritten work, not a script.
- **Pairing rule:** DB dump + storage copy + Auth export from the
  same window, one timestamp, one manifest. A mismatch is not a
  restore.
- **Founder decision owed:** authorise the first manual backup
  (which includes the bucket-copy step) or approve building a copy
  mechanism. Until then, every paid option in §5–§6 still leaves
  the storage half uncovered.

## 8. Auth identities

- **Requirement:** Auth identities are not in `pg_dump`. The Auth
  export procedure + holder must be decided in advance (GAP_REGISTER
  G-04; proposal Phase 0.5). The export is handled like a backup
  (same access control, same retention) and destroyed with the
  scratch target after a drill.
- **Procedure status (G-13, open):** no procedure exists that
  recreates Auth identities with stable UUIDs (dashboard creation
  with a chosen UUID, or Management API creation).
  `scripts/seed-hosted.py` never touches `auth.users`.
- **Effort when it exists:** ~15 min dashboard export per drill
  (RECOVERY_SPEC). The Auth export ages faster than the DB backup,
  so it is refreshed on the same schedule as the drill.
- **Founder decision owed:** approve the Auth export procedure +
  holder (FR-01's package, §16).

## 9. Encryption

- **Managed backups (Options B/C):** encryption is the vendor's
  (Supabase-operated backups). No encryption claim is verified
  here against a Supabase source — do not quote one from this
  document.
- **Manual $0 path (Option A): NO encryption step exists.** Grep
  of `scripts/backup-scheduled.sh`, `scripts/backup-drill.sh`,
  `scripts/restore-drill.sh`, `scripts/pg-tools.sh` on `60e6e4e`
  finds no `gpg` / `openssl` / encryption step: dumps and storage
  copies sit as plain files on the host volume. Their protection
  is whatever the host volume's access control provides — which
  is not documented anywhere in the repo. This is a gap, not a
  finding of a breach: while the pilot holds synthetic data only,
  the exposure is bounded; before the first real-data backup, the
  founder must decide whether backup encryption (e.g. age/gpg on
  the dump + storage copy, with the key held separately from the
  backup) is required, and who holds the key.
- **In transit:** `pg_dump` runs over the database connection;
  no separate transport-encryption claim is made here.
- **Secrets rule (standing):** the backup must never contain
  `.env` or credential values — the dump holds data, not secrets.
  Backup credentials live in the password manager, never in the
  repo.

## 10. Access control

| Credential / access | Held by | Used for | Notes |
|---|---|---|---|
| Supabase dashboard access (founder's account) | Founder | Confirming loss, provisioning the scratch target, Auth export, re-pointing | Never shared in chat; the agent never signs in as the founder. Sessions are never signed out (standing rule). |
| Backup-role database DSN (read-only dump role) | Founder-named operator, password manager | `scripts/backup-scheduled.sh` (`PGURL`) | Not the app role (`ap_invoice_app` has no backup privilege); never the service-role key. |
| Supabase Management API token (scoped) | Founder-named operator | Hosted verification (`scripts/verify-audit-chain.py`) | Scoped token, not a classic full-access token. |
| Render dashboard access | Founder | Pausing the API, re-pointing env vars | Redeploy is the rollback for bad code, not a data recovery. |
| Netlify dashboard access | Founder | Re-pointing the frontend | Stateless; redeployable from Git. |
| Password manager (backup credentials + Auth export) | Founder-named holder | Storing backup credentials and the Auth export | The backup itself never contains `.env` or credential values. |

**What this package does not do:** it does not request, collect,
store, or rotate any credential. Each credential above is supplied
by the founder at the step that needs it, through the approved
secure flow, and only for that step. **No backup credential holder
is named today (GAP_REGISTER G-06)** — without one, backups cannot
be taken even if the schedule is approved.

## 11. RPO / RTO — provisional targets, NOT achieved guarantees

**Provisional targets RPO 24 h / RTO 48 h are planning targets,
not verified guarantees and not commitments.** The founder sets
the targets. Until the founder sets targets, there is no pass/fail
on RPO/RTO — only measurements.

| Quantity | Measured / stated | Status |
|---|---|---|
| Local restore (dev data) | ~5 s restore, ~8 s restore+verify (2026-11-15); 3–13 s restore across later drills (slower end under sibling load) | Measured on dev data only; describes the data, not a hosted recovery |
| Local drill wall time | 13–56 s of script time (2026-11-23 runs) | Measured under load; not a guarantee |
| Hosted RTO (any option) | Unmeasured | A hosted recovery is dominated by provisioning, dashboard access, the Auth export, and human decision time, not by dump size. The AT-R1 drill measures it; until it runs, every hosted RTO is "unmeasured" |
| RPO, daily schedule (Options A/B) | Up to 24 h worst case | Follows from the schedule, not a measurement |
| RPO, PITR (Option C) | ~2 min worst case (WAL every ~2 min) | Vendor claim from Supabase's own docs (§6), NOT measured here |
| RPO/RTO pass marks | None exist | The provisional 24 h / 48 h are not used as pass marks |

**What "passed" looks like for RPO/RTO (when targets exist):**
RPO passes when the measured loss window (newest verified backup
→ loss) is within the founder-set RPO target, with the lost work
named. RTO passes when the measured time from loss confirmation
to the hosted smoke test passing is within the founder-set RTO
target. If they miss, the targets or the schedule change — the
numbers are not adjusted to fit.

## 12. Audit-chain restoration + application-role grants

- **Audit chain:** verified end to end for every tenant after
  restore in every local drill (§2 — 66 + 0 events on the
  branch-consistent sources; 109/113 events on the 2026-11-15 dev
  runs). The chain is append-only (trigger blocks UPDATE/DELETE);
  a restore that cannot verify the chain is not complete (§1
  criterion 7).
- **The grants finding (Phase 9, proven locally — read before any
  hosted restore):** `pg_restore --no-owner --no-privileges`
  does **not** restore the dump's GRANTs, so a restored database
  has zero table ACLs and the app role gets `permission denied`
  on every query — while every superuser-only check (counts,
  chain, FORCE RLS, policy count) still passes. Proved 2026-11-23:
  source dev DB app-role SELECT = true, restored DB = false, 0
  tables with ACLs. Fix: both drill scripts re-apply the grants
  right after `pg_restore`
  (`scripts/db-apply-app-role-grants.sql`, via
  `apply_app_role_grants` in `scripts/pg-tools.sh`), and step 7
  (`scripts/verify_restored_rls.py`) fails loudly if the grants
  are ever missing again — verified red (step-7 verifier exit 1,
  naming grants) before the fix and green after, and re-verified
  on `ae0e757` in the preflight run. **Provisioning the target
  *before* the restore does not survive it; grants are re-applied
  *after*.** The hosted procedure carries the same step.
- **Step 7 (RLS behaviour as the app role) — ALL PASS in both
  preflight drills:** app role holds SELECT on all 20 app tables;
  no-claims connection sees 0 invoices; demo-tenant claims see
  exactly their own invoices (23, including the drill fixture);
  the other tenant's probe invoice is denied; cross-tenant INSERT
  is denied (`InsufficientPrivilege`).

## 13. Restore validation (the hosted drill's checklist)

The AT-R1 hosted restore drill (founder-approved scratch target)
must pass all ten §1 criteria, with the log, the backup used, the
target, the restore time, and the per-criterion evidence recorded.
**Failure is a result, not a delay:** if any criterion fails, the
recovery is NOT complete, the app is NOT re-pointed, and the
failure (which criterion, with the log) is reported the same day.
Full design: `docs/recovery/RECOVERY_ACCEPTANCE_TESTS.md`.

Hosted restore order (each step gates the next; stop at the first
failure):

- **Phase 0 (before anything is lost):** founder confirms schedule
  + retention (daily 02:00, 7 daily + 4 weekly); names the backup
  location + credential holder; sets RPO/RTO targets; decides the
  restore-target question (no free slot — §15 G-03); approves the
  Auth export procedure + holder; approves the first hosted
  restore drill naming the exact backup + target; operator installs
  the daily cron and confirms the first three scheduled runs
  produce a manifest + `storage.sha256` + `LATEST` symlink.
- **Phase 1 (loss confirmed, 0–30 min):** confirm the loss
  (dashboard, `/health` db:down, Render logs); tell the founder;
  pause the API; preserve logs; **do not delete anything**.
  Inventory the newest verified backup and the data written after
  it (the RPO window — that work is lost and must be named, not
  hidden).
- **Phase 2 (target, founder decision, same day):** founder
  confirms the restore target (scratch project). **Never drill
  against the live pilot project.** Provision the target from the
  repo (migrations, RLS, app role). Record the decision, the
  backup, and the target in `PLAN.md` before the restore starts.
- **Phase 3 (restore, order matters):** manifest SHA check (3.1);
  `pg_restore` (3.2 — drop + re-create on part-way failure, never
  patch a half-restored DB); **re-apply app-role grants AFTER
  `pg_restore`** (3.2b, §12); schema + counts (3.3); storage
  restore + SHA check (3.4); Auth identities (3.5); RLS + grants
  then audit chain (3.6); smoke-test as the pilot users (3.7).
- **Phase 4 (return to service):** re-point the app (Render env
  vars, Netlify); run the hosted smoke test in full; tell the
  pilot users what was recovered and what was lost (the RPO window,
  by name — invoice numbers / decisions / postings, not "some
  data"); destroy the scratch target afterwards if it was a drill;
  record the result and schedule the next drill.

## 14. Recovery costs — options compared

Prices re-verified 2026-11-23 (§5–§6). All figures are estimates,
not quotes. **No option has been measured on hosted
infrastructure: no hosted backup exists and no hosted restore has
ever run. RPO 24 h / RTO 48 h are planning targets, NOT achieved
guarantees, under every option.**

| Option | Cash cost | What it covers | Realistic RPO | Realistic RTO | Effort |
|---|---|---|---|---|---|
| **A. Free-tier manual dumps** (this package's path) | **$0** | DB (`pg_dump -Fc`) + Storage copy + Auth export — but only when all three are done in the same window, by hand, on schedule | Up to 24 h with the daily 02:00 schedule (worst case = a loss just before the next run) | Unmeasured on hosted infra; local script time is seconds, hosted time is provisioning + human time | ~30 min once (install cron) + ~1 h/month drill + incident time |
| **B. Supabase Pro daily backups** | **$25/mo** per org (one Micro project; a scratch-target project adds compute from ~$10/mo) | **Database only**, daily snapshot, kept 7 days. Does **not** cover Storage objects or Auth identities — the manual steps in §1/§7 remain | Up to 24 h — Pro does **not** shrink RPO below a day | Unmeasured; restore is a managed dashboard operation, but verification + re-pointing still take human time | Low ongoing (managed backups); the Storage + Auth steps and §1 verification still apply |
| **C. Pro + PITR add-on** | **~$125–130/mo** for one project ($25 Pro + $100 PITR, 7-day window; $200/14 d, $400/28 d) — $125 on Micro compute ($10, covered by Pro's $10/mo credit), $130 on Small compute ($15) per Supabase's own worked example; the Micro-vs-Small question is unresolved between sources (§6), so the range is the honest figure until re-checked at purchase time | **Database only**, restore to any second in its window; replaces daily backups once enabled. Still no Storage/Auth cover | Minutes (WAL archiving, ~2 min worst case per Supabase's docs — vendor claim, not measured here) — the only option that materially shrinks RPO | Unmeasured; PITR restore is managed, human + verification time still dominates | Low ongoing; same manual Storage/Auth steps |
| **D. $0 alternatives** (considered, not the primary path) | **$0** | See below — none adds coverage beyond A | Same as A | Same as A | Varies |

**Option D, in detail (why none of these is a shortcut):**

- *A second free organisation for a scratch target:* does not
  work — the 2-active-project limit follows the owner across
  organisations.
- *Pausing a live project to free a slot:* paused projects do not
  count toward the limit, so pausing CaseThread would free a slot —
  but it takes another live product offline. A founder decision
  with its own cost, not a free lunch; only as a deliberate,
  time-boxed drill decision, never as a standing arrangement.
- *A local Postgres copy as a second backup location:* $0 (a second
  copy of the dump + storage on another volume the founder already
  has). Covers the G-07 single-location risk for the DB + files, but
  it is still a manual-dump copy — same RPO, and restoring from it
  still needs a hosted target.
- *Supabase CLI `supabase db dump` on a schedule:* the same
  manual-dump mechanism as Option A, a different invocation; no
  additional coverage.

**What no option buys:** no option covers Storage objects or Auth
identities automatically — every option still needs the manual
bucket copy and Auth export in §1/§7. No option removes the need
for the AT-R1 hosted restore drill, and no option has a measured
hosted RTO. Option B's 7-day retention also means a loss
discovered after 7 days has no backup at all; Option C's value
only exists once losing a day of work is worth $100/mo to the
business.

**Recommendation (not an authorization):** stay on Option A until
the first paying customer; revisit Option B when real-data pilot
work exists and the founder accepts $25/mo; consider Option C only
when a day of lost work is worth $100/mo. Nothing here authorizes
spending, a paid tier, or a hosted restore — each remains a separate
founder decision (§16).

## 15. The $0 manual-backup alternative, stated plainly (for founder evaluation)

Option A above IS the $0 alternative. For the founder's evaluation,
here is exactly what it does and does not guarantee — no equivalent
recovery guarantees are claimed:

**It guarantees (when the schedule is installed and the drills are
done):** a daily `pg_dump -Fc` of the database + a storage copy +
a manifest with SHAs, kept 7 daily + 4 weekly, restorable into a
scratch database with the §4 verification passing — as proven on
local synthetic data (§2). The tooling is proven; the schedule is
not running.

**It does NOT guarantee:** that a backup exists on any given day
(no cron installed, no failure alerting — G-12); that a hosted
restore works (never drilled — G-02); that a restore target exists
(no free slot — G-03); that users can sign in after a restore (no
Auth export procedure — G-04/G-13); that the backup survives a
host-level loss (single location — G-07); that the backup files
are encrypted (§9 — no encryption step); that the RPO/RTO targets
are met (no targets set — G-05; hosted RTO unmeasured — §11); or
that anyone other than the founder can run the recovery (single
owner — G-14).

A founder choosing Option A is choosing a $0 mechanism with known,
listed gaps — not a recovery guarantee. The gaps close only
through the decisions in §16, in order.

## 16. Operational limitations + founder decisions needed

Open gaps (`docs/recovery/GAP_REGISTER.md`, all open on `60e6e4e`):

| Gap | What it means | Closes when |
|---|---|---|
| G-01 | No hosted backup exists | Founder approves schedule + location + credential holder (FR-01's package) |
| G-02 | No hosted restore has ever been performed | Founder approves a hosted drill with the exact backup + target named |
| G-03 | No free Supabase slot for a restore target | Founder decides pause / delete / paid |
| G-04 | Auth identities are not in `pg_dump` | Founder approves the Auth export procedure + holder |
| G-05 | RPO / RTO targets are not set | Founder sets the targets |
| G-06 | Backup credentials have no holder | Founder names the holder + location |
| G-07 | No backup of the backup (single location) | Founder decides whether a second copy is needed before the first real-data pilot |
| G-08 | `render.yaml` is validated by no gate | Founder Render access for a validation route |
| G-09 | Retention pruning deletes old backups irreversibly | Founder confirms the retention rule (7 daily + 4 weekly) |
| G-10 | Local drill backups are sometimes mistaken for hosted backups | Standing rule: never present a local drill as a hosted restore |
| G-11 | No hosted bucket-copy mechanism exists | Founder authorises the first manual backup (incl. bucket copy) or approves building a copy mechanism |
| G-12 | No backup-failure alerting mechanism exists | Founder installs the schedule (G-01) and confirms the mail target delivers |
| G-13 | Identity restore procedure unwritten | One authorised drill (G-02) that writes the procedure down from what actually worked |
| G-14 | Single owner, no credential handover | Founder names a second trusted person, or a written handover kept somewhere he designates |

**Founder decisions in order (each separate; approving one does
not approve the others):**

| # | Decision | Maps to |
|---|---|---|
| F-01 | Backup schedule + retention (daily 02:00, 7 daily + 4 weekly) | FR-01's package (real-data gate) |
| F-02 | RPO / RTO targets | FR-01's package |
| F-03 | Backup location + credential holder | FR-01's package |
| F-04 | Restore target: pause / delete / paid (no free slot today) | FR-01's package (+ FR-04 if paid) |
| F-05 | Auth export procedure + holder | FR-01's package |
| F-06 | First hosted restore drill, naming the exact backup + target | FR-01 (the hosted gate itself) |
| F-07 | Second backup copy: yes / no | FR-01's package |
| F-08 | Retention rule confirmation (pruning deletes irreversibly) | FR-01's package |

FR-01 remains the mandatory real-data gate: real-data permission
stays CLOSED until the authorized hosted recovery gate passes (a
hosted restore drill, verified against all acceptance criteria in
`RECOVERY_ACCEPTANCE_TESTS.md`, on a founder-approved scratch
target). FR-04 (Pro $25/mo, PITR $100/mo add-on) is NOT authorized.
Nothing in this package approves any of F-01–F-08 — it only lists
them, in the order they are needed.

## 17. Discrepancies found (this workstream, on `60e6e4e`)

- **D-BKP-1 — The branch's own recovery proposal is stale and
  wrong on pricing.** `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md`
  on `60e6e4e` is the 2026-11-22 version: its §5 row reads
  "Supabase Pro (managed daily backups + point-in-time recovery)"
  as a single paid item, i.e. it still presents PITR as part of
  Pro. That was corrected by preflight §14 (`49d27d2`: PITR is a
  separate $100/mo add-on; Pro $25 does NOT include it) — but the
  correction never reached this branch, because the preflight
  branches were never merged into the code line. Anyone reading
  the branch's copy today would budget Pro as if it included
  PITR. This document (§5–§6) is the corrected authority; the
  branch copy must not be quoted for pricing.
- **D-BKP-2 — The branch's `backup-restore.md` lacks the Phase 9
  + preflight drill evidence.** `git diff 49d27d2 -- 
...[truncated 10432 chars]