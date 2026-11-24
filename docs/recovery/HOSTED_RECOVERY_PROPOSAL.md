# Hosted Recovery Proposal — PayableFix (24% backup workstream, 2026-11-22)

**Updated 2026-11-23 (preflight §14):** drills re-run on the final
tree `ae0e757` (8 migrations incl. P6 — the Phase 9 P6 caveat is
closed for the local drill); pricing re-verified against Supabase's
own docs on 2026-11-23 (see §5 and §9 — Pro + 7-day PITR is
~$125–130/mo, not a single figure; the $5 spread is the Micro vs
Small compute question). Nothing else in this proposal's status
changes: **no hosted backup exists, no hosted restore has ever run,
and the hosted gate stays open.**

**Status:** proposal only — founder decision required before anything in
this document is executed. **No hosted backup exists, no hosted restore
has ever run, and no step below has been performed.** The local drills
cited here prove the tooling on synthetic data only; a local drill is
**not** a hosted recovery, and this proposal does not claim otherwise.

**Real-data permission remains blocked** until the authorized hosted
gate passes (a hosted restore drill, verified against all acceptance
criteria in `RECOVERY_ACCEPTANCE_TESTS.md`, on a founder-approved
scratch target). Nothing in this document authorizes a hosted backup,
a hosted export, a hosted restore, or any change to the hosted
Supabase project.

**Provisional targets RPO 24 h / RTO 48 h are planning targets, not
verified guarantees and not commitments.** The founder sets the
targets. Measured local timings (restore 7–12 s on dev data) describe
the data, not the hosted operation: a hosted recovery is dominated by
provisioning, access, and human decision time, not by dump size.

Prior art this proposal builds on (read first):

- `docs/recovery/RECOVERY_SPEC.md` (P1) — what must be backed up,
  retention proposal, failure procedures, tabletop exercise.
- `docs/recovery/RESTORE_VERIFICATION.md` — the seven verification
  criteria, made executable by `scripts/restore-drill.sh`.
- `docs/recovery/GAP_REGISTER.md` — the open gaps; this proposal
  closes none of them by itself. Every gap stays open until the
  founder decision + verified hosted drill named in the register.
- `docs/backup-restore.md` (PR #9 draft, `docs/backup-readiness`
  branch) — the backup/restore runbook and the decisions still needed.
- `docs/operations/RECOVERY.md` §1/§3/§5 — scope, what is lost
  without a backup, recovery ordering.

## 1. What "recovered" means

A hosted recovery is complete only when **all** of the following are
true on the restored target — the same bar as the local drill, plus
the two criteria only a human can check:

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
Criteria 8–10 need a human with the pilot users' credentials and are
never automated. The full acceptance-test design is in
`RECOVERY_ACCEPTANCE_TESTS.md`.

## 2. Exact steps (hosted recovery, in order)

Each step gates the next. Stop at the first failure; do not skip
verification to save time.

### Phase 0 — Before anything is lost (preparation, founder-approved)

| Step | Action | Owner |
|---|---|---|
| 0.1 | Founder confirms the backup schedule + retention: daily 02:00 host time, 7 daily + 4 weekly (implemented in `scripts/backup-scheduled.sh`, `scripts/backup-cron.txt`). | Founder |
| 0.2 | Founder names the backup location (host volume) and the credential holder. Backup credentials live in the password manager, never in the repo. The backup must never contain `.env` or credential values. | Founder |
| 0.3 | Founder sets the RPO / RTO targets (provisional 24 h / 48 h until set). | Founder |
| 0.4 | Founder decides the restore-target question: there is **no free Supabase slot** today (CaseThread + PayableFix use the two-project free allowance). A scratch target needs a pause, a deletion, or a paid upgrade — each a founder decision. No hosted drill can run until this is decided. | Founder |
| 0.5 | Founder approves the Auth export procedure + holder. Auth identities are **not** in `pg_dump`; a DB-only restore leaves memberships and audit rows pointing at nobody. | Founder |
| 0.6 | Founder approves the first hosted restore drill, naming the exact backup and the exact target, with the acceptance criteria in `RECOVERY_ACCEPTANCE_TESTS.md` attached. | Founder |
| 0.7 | Operator installs the daily cron on the pilot host (`scripts/backup-cron.txt`) and confirms the first three scheduled runs produce a manifest + `storage.sha256` + `LATEST` symlink. | Operator (founder-named) |

### Phase 1 — Loss confirmed (0–30 min)

| Step | Action |
|---|---|
| 1.1 | Confirm the loss: Supabase dashboard, API `/health` (db:down), Render logs. Tell the founder the loss is confirmed. |
| 1.2 | Pause the API. Preserve logs. **Do not delete anything** — not the project, not the backups, not the logs. |
| 1.3 | Inventory: the newest verified backup (dump + storage + manifest + Auth export, all from the same window), its timestamp, and the data written after it (the RPO window — that work is lost and must be named, not hidden). |

### Phase 2 — Target (founder decision, same day)

| Step | Action |
|---|---|
| 2.1 | Founder confirms the restore target (scratch Supabase project per the Phase 0.4 decision). **Never drill against the live pilot project.** |
| 2.2 | Provision the target from the repo: migrations, RLS, app role (`scripts/db-migrate.sh`, `scripts/db-create-app-role.sql` equivalents for the hosted project). |
| 2.3 | Record the decision, the backup, and the target in `PLAN.md` before the restore starts. |

**Correction (Phase 9, 2026-11-23 — local drill finding):** provisioning
the target *before* the restore is not enough. `pg_restore
--no-owner --no-privileges` does not restore the dump's GRANTs, so a
restored database has zero table ACLs and the app role gets
`permission denied` on every query — while every superuser-only
check (counts, chain, FORCE RLS, policy count) still passes. The
local drill proved this: source dev DB app-role SELECT = true,
restored DB = false, 0 tables with ACLs; the drill now fails loudly
on it (step 7) instead of passing. **The grants must be re-applied
AFTER `pg_restore`** (step 3.2b below), and the restore is not
complete until the app role can actually read its own tenant's data
(step 3.6 / criterion 5 covers this; the drill's step 7 automates
it locally).

### Phase 3 — Restore (order matters)

| Step | Action | Verify before proceeding |
|---|---|---|
| 3.1 | Check the manifest SHA-256 against the dump on disk. A mismatch means: do **not** restore from it; fall back to the previous day's backup (within retention) and record the corrupt one. | §1 criterion 1 |
| 3.2 | Restore the database (`pg_restore` from the `pg_dump -Fc` dump) into the target. | §1 criterion 2; drop and re-create the target if it fails part-way — never retry blindly against a half-restored database. Two failures → escalate to the founder with the log. |
| 3.2b | **Re-apply the app-role grants AFTER `pg_restore`** (`scripts/db-apply-app-role-grants.sql` — grants-only, no password, no role creation; the role itself is cluster-level and already exists). Provisioning the target before the restore does not survive it: `pg_restore --no-privileges` drops the GRANTs. Skip this and the app cannot read the restored database at all. | Step 3.6 grant check; §1 criterion 5. Local proof: Phase 9 drill step 7 fails loudly without this step; re-verified on the final tree `ae0e757` in the 2026-11-23 preflight run (verifier exit 1, naming grants). |
| 3.3 | Verify schema version (`schema_migrations` = repo) and row counts (manifest `[tables]`). | §1 criteria 3–4 |
| 3.4 | Restore storage (bucket copy) and verify every file's SHA-256 + the `storage.sha256` list. | §1 criterion 6 |
| 3.5 | Restore Auth identities (same user IDs, or memberships and audit rows point at nobody). The Auth export is handled like a backup (same access control, same retention) and destroyed with the scratch target after a drill. | §1 criterion 8 (sign-in) |
| 3.6 | Verify RLS + grants (FORCE RLS on, app-role grants correct), then the audit hash chain end to end. | §1 criteria 5, 7 |
| 3.7 | Smoke-test as the pilot users: sign in, see only their own tenant's data; confirm pilot uploads, decisions, and postings made after seeding are present. | §1 criteria 8–10 |

### Phase 4 — Return to service

| Step | Action |
|---|---|
| 4.1 | Re-point the app (Render env vars, Netlify) at the restored project. |
| 4.2 | Run the hosted smoke test in full (`docs/hosted-smoke-test.md`). |
| 4.3 | Tell the pilot users what was recovered and what was lost (the RPO window, by name — invoice numbers / decisions / postings, not "some data"). |
| 4.4 | Destroy the scratch target afterwards if it was a drill (it holds a copy of pilot data). For a real recovery the restored project **becomes** the live project; record that. |
| 4.5 | Record the result: date, backup used, restore time, per-criterion pass/fail, and the log file. Schedule the next drill. Revisit the backup schedule (is daily enough, or does the RPO need to shrink?). |

## 3. Credentials required (none are collected by this proposal)

| Credential / access | Held by | Used for | Notes |
|---|---|---|---|
| Supabase dashboard access (founder's account) | Founder | Confirming loss, provisioning the scratch target, Auth export, re-pointing | Never shared in chat; the agent never signs in as the founder. Sessions are never signed out (standing rule). |
| Backup-role database DSN (read-only dump role) | Founder-named operator, password manager | `scripts/backup-scheduled.sh` (`PGURL`) | Not the app role (`ap_invoice_app` has no backup privilege); never the service-role key. |
| Supabase Management API token (scoped) | Founder-named operator | Hosted verification (`scripts/verify-audit-chain.py`) | Scoped token, not a classic full-access token. |
| Render dashboard access | Founder | Pausing the API, re-pointing env vars | Redeploy is the rollback for bad code, not a data recovery. |
| Netlify dashboard access | Founder | Re-pointing the frontend | Stateless; redeployable from Git. |
| Password manager (backup credentials + Auth export) | Founder-named holder | Storing backup credentials and the Auth export | The backup itself never contains `.env` or credential values. |

**What this proposal does not do:** it does not request, collect,
store, or rotate any credential. Each credential above is supplied by
the founder at the step that needs it, through the approved secure
flow, and only for that step.

## 4. Risks

| # | Risk | Impact | Mitigation in this proposal |
|---|---|---|---|
| R-01 | No free Supabase slot for a restore target | There is nowhere free to restore *to*; a drill or a real recovery stalls at Phase 2 | Phase 0.4: founder decides pause / delete / paid **before** a loss, not during one. |
| R-02 | No hosted backup exists today | Total loss of all pilot work since seeding (uploads, decisions, postings, audit events) | Phase 0.1–0.7: install the schedule first; the gate stays closed until three scheduled runs are verified. |
| R-03 | Auth identities are not in `pg_dump` | A DB-only restore leaves users unable to sign in and audit rows pointing at nobody | Phase 0.5 + step 3.5: Auth export procedure + holder decided in advance; the export ages faster than the DB backup, so it is refreshed on the same schedule as the drill. |
| R-04 | Backup + storage from different windows | A database from Tuesday with storage from Friday is a mismatch, not a restore | Paired backup dirs (one timestamp, manifest + `storage.sha256`); step 3.4 verifies the pairing. |
| R-05 | Corrupt / tampered dump discovered at restore time | Restore cannot proceed from that backup | Step 3.1 SHA check before `pg_restore`; fall back to the previous day's backup within retention; record the corrupt one. |
| R-06 | Restore fails part-way | A half-restored database is worse than no database | Step 3.2: drop and re-create the target, restore again from the same backup; two failures → escalate with the log. |
| R-07 | Verification skipped under time pressure | A restore that skips verification proves nothing; the app could be re-pointed at corrupt or cross-tenant data | Every step gates the next; §1 criteria are acceptance criteria, not aspirations — see `RECOVERY_ACCEPTANCE_TESTS.md`. |
| R-08 | Retention pruning deletes the only good backup | Irreversible loss of the fallback | Retention (7 daily + 4 weekly) is a founder-confirmed policy, not an operator preference; pruning is enforced by the script, never by hand. |
| R-09 | Single backup location | A host-level loss takes the backups with the data | Founder decision (GAP_REGISTER G-07): whether a second copy is needed before the first real-data pilot. |
| R-10 | RPO window misunderstood as "complete" | Pilot work done after the last backup is silently treated as recovered | Phase 1.3 + 4.3: the lost window is inventoried and reported by name; criterion 10 exists to catch a restore that only recreated the seed. |
| R-11 | `render.yaml` validated by no gate | A restore that re-points the app could fail on a config the drill never exercised | Recorded as GAP_REGISTER G-08; a Render validation route needs founder Render access (reliability review R5). |
| R-12 | Operator runs a restore against the live project | Live pilot data destroyed by the drill itself | Phase 2.1: never drill against the live pilot project; the target is named in the founder's approval before the restore starts. |

## 5. Costs ($0 vs paid — all figures are estimates, not quotes)

| Item | Cost | Basis |
|---|---|---|
| Daily scheduled backup (cron + `pg_dump -Fc` + storage copy) | **$0** | Runs on the pilot host's existing volume; ~1.3 s on dev data. No new service. |
| Monthly local restore drill (scratch DB, synthetic data) | **$0** | ~1 h operator time incl. verification + record; local Postgres, no cloud spend. |
| Auth export per drill | **$0** | ~15 min dashboard export (founder/operator). |
| Scratch Supabase project for a hosted drill | **$0 only if a free slot exists**; otherwise a founder decision (pause / delete / paid) | The org already holds two projects against the two-project free allowance — **no free slot exists today**. |
| Supabase Pro (managed daily backups) | **Paid — NOT authorized** | **Re-verified 2026-11-23 (preflight):** Pro is **$25/mo per organisation** and includes **daily database backups kept 7 days** — it does **not** include point-in-time recovery, and its backups cover the **database only**: not the Storage bucket objects and not Auth identities, which still need the manual steps in §2. The $25 covers one project on Micro compute ($10/mo compute, offset by the $10/mo compute credit included in Pro); a second project (e.g. a scratch restore target on the same Pro org) adds its own compute from ~$10/mo. Sources: Supabase pricing page via independent summaries checked Nov 2026 (fastero.com, checked 12 Nov 2026; coderacle.com; putthrough.com, prices from supabase.com/pricing 13 Oct 2026) — all agree on $25/mo + $10 compute credit + daily backups kept 7 days; Supabase's own database-only cost FAQ (supabase.com/kb/faqs/platform/database-only-cost) confirms one database-only Pro project costs $25/mo. Pro pricing is set by Supabase, not by this proposal; the founder decides if and when. No paid tier is requested here. |
| Supabase PITR add-on (point-in-time recovery) | **Paid — NOT authorized** | **Re-verified 2026-11-23 (preflight) against Supabase's own docs:** PITR is **not** part of Pro. It is a separate per-project add-on at **$100/mo for a 7-day window** ($200 for 14 days, $400 for 28 days; $0.137 / $0.274 / $0.55 per hour, billed hourly in arrears, a partial hour charged as a full hour), on top of Pro — so Pro + 7-day PITR is **~$125–130/mo for one project** (see the Micro vs Small note below). It replaces daily backups once enabled, restores the database to any second in its window (WAL archived every ~2 min), and still covers the **database only** (not Storage, not Auth). Sources: Supabase docs "Database Backups" (supabase.com/docs/guides/platform/backups) and "Manage Point-in-Time Recovery usage" (supabase.com/docs/guides/platform/manage-your-usage/point-in-time-recovery, updated 2026-10-23), both read 2026-11-23; corroborated by backupdrill.com PITR guide (Nov 2026) and fastero.com (checked 12 Nov 2026). **Micro vs Small:** Supabase's own worked example totals **$130** (Pro $25 + Small compute $15 − $10 credit + PITR $100); on Micro compute ($10, covered by the credit) the total is **$125**. Older guidance said PITR needs at least Small compute; a Nov 2026 source (backupdrill.com) reports Supabase's docs now allow PITR on all compute sizes including Micro — so the honest range is $125–130/mo, and the exact figure must be re-checked on the pricing page before any purchase. All figures are estimates, not quotes. |
| Second backup copy (off-host) | **$0 if the founder provides existing storage; otherwise undecided** | GAP_REGISTER G-07 — founder decision; no provider is named or costed here. |
| Operator time (install cron, monthly drill, incident restore) | **$0 in cash; ~30 min once + ~1 h/month + incident time** | Founder/operator time, not a vendor charge. |

**Standing rule:** $0 spend unless the founder explicitly approves.
Nothing in this proposal spends money, starts a paid tier, or asks
the founder to. Any paid option above is listed so the founder can
see it and decline it, not as a recommendation.

## 6. Acceptance criteria — what "passed" looks like

Full design in `RECOVERY_ACCEPTANCE_TESTS.md`. In short:

- **Hosted backup gate (Phase 0):** three consecutive scheduled
  runs each produce a complete backup dir (dump + storage +
  `MANIFEST.txt` with `[tables]` + `[migrations]` + `storage.sha256`
  + `LATEST` symlink), and each verifies (manifest SHA, counts,
  storage list) — all $0, all recorded with logs.
- **Hosted restore drill (Phase 3–4, founder-approved scratch
  target):** all ten §1 criteria pass, with the log, the backup used,
  the target, the restore time, and the per-criterion evidence
  recorded. **RPO and RTO are then measured, not targeted:** the
  drill records the actual data-loss window (last backup → loss) and
  the actual time from loss confirmation to the hosted smoke test
  passing. Those measurements are reported against the founder-set
  targets; if they miss, the targets or the schedule change — the
  numbers are not adjusted to fit.
- **What "passed" looks like for RPO/RTO:** RPO passes when the
  measured loss window (time between the newest verified backup and
  the loss) is within the founder-set RPO target, with the lost work
  named. RTO passes when the measured time from loss confirmation
  (Phase 1.1) to the hosted smoke test passing (Phase 4.2) is within
  the founder-set RTO target. Until the founder sets targets, there
  is no pass/fail on RPO/RTO — only measurements. The provisional
  24 h / 48 h are not used as pass marks.
- **Failure is a result, not a delay:** if any criterion fails, the
  recovery is NOT complete, the app is NOT re-pointed, and the
  failure (which criterion, with the log) is reported the same day.

## 7. What remains blocked (founder authorization needed)

| # | Decision | Why it blocks |
|---|---|---|
| F-01 | Backup schedule + retention (daily 02:00, 7 daily + 4 weekly) | Without it, no hosted backup is ever taken (G-01). |
| F-02 | RPO / RTO targets | Without them, nobody can say whether daily is good enough (G-05). |
| F-03 | Backup location + credential holder | Without them, backups cannot be taken even if the schedule is approved (G-06). |
| F-04 | Restore target: pause / delete / paid (no free slot today) | Without it, there is nowhere to restore *to* (G-03). |
| F-05 | Auth export procedure + holder | Without it, a restore leaves users unable to sign in (G-04). |
| F-06 | First hosted restore drill, naming the exact backup + target | Without it, the hosted gate cannot pass (G-02). |
| F-07 | Second backup copy: yes / no | Single location is a single point of failure (G-07). |
| F-08 | Retention rule confirmation (pruning deletes irreversibly) | A wrong rule deletes the only good backup (G-09). |

Each decision is separate. Approving one does not approve the
others, and none of them is approved by this proposal — it only lists
them, in the order they are needed.

## 8. Local drill evidence (what the tooling has actually done)

Local synthetic drills only — **none of this is a hosted recovery:**

| Date | Drill | Result |
|---|---|---|
| 2026-11-15 | `backup-drill.sh` (dev DB) | Passed — 21 tables, counts matched; 7 stored documents, 0 missing, 0 mismatches; audit chain intact (demo tenant, 109 events). |
| 2026-11-15 | Scheduled backup + restore (dev DB) | Passed — restore 5 s, restore+verify 8 s; 8 documents, 0 missing, 0 mismatches; audit chain intact (113 events). |
| 2026-11-22 | `restore-drill.sh` (P1, local synthetic) | Passed (3rd run; runs 1–2 failed on script bugs, fixed in-slot) — manifest SHA matched; restore 8 s; schema matched (7 files); FORCE RLS + 21 policies; storage.sha256 matched; audit chain intact both tenants (66 + 0 events). Limitation: per-invoice check covered **0 documents** (all dev invoices had `storage_path` NULL). |
| 2026-11-22 | `backup-drill.sh` baseline re-run (24% workstream, before fixes) | **Failed, exit 1** — storage copy held 0 files (symlinked storage copied as a link) and all 13 invoices with a recorded file were reported MISSING (their paths point at another worktree's storage dir). Row counts matched (21 tables); audit chain never reached. This failure is what the script improvements in §9 address. |
| 2026-11-22 | `backup-drill.sh` + `backup-scheduled.sh` + `restore-drill.sh` (24% workstream, after fixes) | **Passed** — `backup-drill.sh` exit 0 (restore 7 s, first post-fix run; **6 s on the final-tree re-run**); `backup-scheduled.sh` exit 0 (dump 124K, storage 312 files / 7.7M); `restore-drill.sh` exit 0 (restore 12 s, first post-fix run; **6 s on the final-tree re-run**). Negative tests: five tampered copies (corrupt dump with/without matching manifest SHA, tampered manifest SHA, tampered manifest counts, deleted storage file) — **all exit 1 with a named failure**; see `RECOVERY_ACCEPTANCE_TESTS.md` §5. One fix landed after the first post-fix run: `pg_restore_checked` used `cmd; rc=$?`, which under `set -e` kills the shell before the diagnostic prints (found by the corrupt-dump-with-matching-SHA case, which failed silently); fixed with `|| rc=$?` + a set -e regression test, then both positive drills re-run green on the final tree. Logs below. |
| 2026-11-23 | `backup-drill.sh` + `restore-drill.sh` (Phase 9, Final 21%, branch `work/21pct-p9-backup` from Candidate A `d17a9c7`) | **Passed** — branch-consistent scratch source (7 migrations + seed: 22 invoices, 66 audit events, 2 tenants). `backup-drill.sh` exit 0 (wall 19 s, restore 7 s; dump 108K, sha `4572dbe7…`; storage 312 files / 7.7M; 21 tables; documents 1 fixture, 0 missing/mismatch, 0 out of scope; chain intact 66 + 0). `restore-drill.sh` exit 0 (wall 13 s script time, restore 6 s; SHA matched; schema 7 files; 21 tables; FORCE RLS + 21 policies; `storage.sha256` matched; documents 1, 0/0/0; chain intact 66 + 0). **New step 7 (RLS behaviour as the app role) ALL PASS in both drills** (20 tables granted; no-claims sees 0; own-tenant 23 incl. fixture; cross-tenant read + INSERT denied). **Defect found + fixed:** `pg_restore --no-privileges` drops all GRANTs — a restored DB had 0 table ACLs and the app role got `permission denied` on every query while all superuser checks passed. Fixed by re-applying grants after `pg_restore` (`scripts/db-apply-app-role-grants.sql`) + step 7 failing loudly without them (verified red, then green). **Failure injection, all exit 1 with a named failure:** truncated dump with matching SHA (`pg_restore: error: could not read from input file`); manifest missing one `[tables]` line (`MISMATCH invoices: expected=None restored=22`); 8-migration dev backup vs 7-migration repo (step 3 version-divergence failure — the P6 migration is **not** covered on this branch; re-run the drill after P6 integration); `pg_restore` into a DB with the P6 migration already applied (144 errors, objects already exist). **Caveat:** per-invoice linkage coverage is the fixture only (seeded invoices have `storage_path` NULL); byte-level coverage is all 312 files. Logs: `~/workspace/21pct-final-logs/p9/02-backup-drill.log`, `03-restore-drill.log`, `07-restore-drill-red.log`, `08-backup-drill-green.log`, `09-restore-drill-green.log`, `10-fi1-corrupt-dump.log`, `11-fi2-missing-table-line.log`, `12-fi3-dev-backup.log`, `13-fi3-version-divergence.log`, `14-fi4-restore-into-newer.log`, `15-rls-test-rerun.log`. |
| 2026-11-23 | `backup-drill.sh` + `restore-drill.sh` (FINAL-INT, Phase 14, final tree `ae0e757` / `a61139be…`) | **Passed** — first drill run on the final integrated tree (8 migrations incl. P6). `backup-drill.sh` exit 0 (backup 11.7 s wall, restore 3 s; step 7 ALL PASS). `restore-drill.sh` exit 0 (restore 8.6 s wall, restore 4 s; step 7 ALL PASS; audit chain intact both tenants 66 + 0; manifest SHA matched). Logs: `~/workspace/21pct-final-logs/final/04-backup-drill-step7.log`, `05-restore-drill-step7.log` (logs 01/02 are superseded pre-step-7 runs). |
| 2026-11-23 | `backup-drill.sh` + `restore-drill.sh` + `backup-scheduled.sh` + step-7 negative (preflight §14, final tree `ae0e757` / `a61139be…`, branch `work/preflight-backup`) | **Passed** — branch-consistent scratch source rebuilt from this tree's own 8 migrations + seed (22 invoices, 66 audit events, 2 tenants, 14 exceptions; the shared dev DB was not used — it had drifted to 35 invoices / 137 audit events under sibling preflight work). `backup-drill.sh` exit 0 (wall 56 s, restore 13 s — slower than FINAL-INT's 3 s under sibling load; dump 108K, sha `ebe33090…`; storage 312 files / 7.7M; 21 tables; documents 1 fixture, 0/0/0; chain intact 66 + 0). `restore-drill.sh` exit 0 (wall 31 s, restore 6 s; SHA matched; schema **8 files incl. P6 — the Phase 9 P6 caveat is closed for the local drill**; 21 tables; FORCE RLS + 21 policies; `storage.sha256` matched; documents 1, 0/0/0; chain intact 66 + 0). `backup-scheduled.sh` exit 0 (wall 9 s; dump 108K, sha `7771cac1…`; 312 files / 7.7M; retention kept 1 of 1). **Step 7 ALL PASS in both drills** (20 tables granted; no-claims 0; own-tenant 23 incl. fixture; cross-tenant read + INSERT denied). **Step-7 negative re-verified on this tree:** restore without grants → verifier exit 1 naming grants (`FAIL: app role holds SELECT on all public app tables (missing: approvals, audit_events, …)` + `FAIL: grants missing — re-apply scripts/db-apply-app-role-grants.sql after pg_restore`); app-role SELECT on `invoices` confirmed false in that state. Scratch source DB dropped afterwards; shared dev DB never written to. **Still local synthetic data only — no hosted proof.** Logs: `~/workspace/preflight-final-logs/backup/01-backup-drill.log`, `02-restore-drill.log`, `03-backup-scheduled.log`, `04-step7-negative-nogrants.log`; backup dir `~/workspace/preflight-final-logs/backup/backup-drill/` (dump + MANIFEST.txt + storage.sha256). |

Logs (local, in the workstream logs dir):

- `backup-drill-24pct.log` — first post-fix drill passed, restore 7 s.
- `backup-drill-24pct-final.log` — final-tree re-run passed, restore 6 s.
- `backup-scheduled-24pct.log` — backup OK, dump 124K, storage 312 files / 7.7M.
- `restore-drill-24pct.log` — first post-fix restore drill passed, restore 12 s.
- `restore-drill-24pct-final.log` — final-tree re-run passed, restore 6 s.
- `restore-drill-neg-*.log` — negative tests (corrupt dump,
  tampered manifest SHA, tampered manifest counts, deleted storage
  file) — each exit 1 with a named failure.
- `restore-drill-neg2-matching-sha.log` — corrupt dump with the
  manifest SHA updated to match: exit 1 with the `pg_restore`
  diagnostic (re-run after the `set -e` fix).
- `backup-drill-baseline.log` — pre-fix baseline: exit 1 (0-file
  storage copy, 13/13 documents MISSING).

## 9. Recovery options compared (Phase 9, 2026-11-23)

Prices below were re-verified on 2026-11-23 (preflight) against
Supabase's own docs — "Database Backups" and "Manage Point-in-Time
Recovery usage" (updated 2026-10-23), both read 2026-11-23 — plus
independent summaries (fastero.com, checked 12 Nov 2026;
backupdrill.com PITR guide, Nov 2026; coderacle.com; putthrough.com).
All agree; **re-check the pricing page before any purchase —
Supabase sets these prices, not this proposal, and every figure
below is an estimate, not a quote.** **No option has been measured
on hosted infrastructure: no hosted backup exists and no hosted
restore has ever run. RPO 24 h / RTO 48 h are planning targets, NOT
achieved guarantees, under every option.** Local timings (restore
3–13 s, full drill 13–56 s of wall time on dev data, the slower end
measured under sibling load on 2026-11-23) describe the data, not a
hosted recovery, which is dominated by provisioning, dashboard
access, the Auth export, and human decision time. The AT-R1 drill
measures RPO and RTO; until it runs, every RTO below is
"unmeasured".

| Option | Cash cost | What it covers | Realistic RPO | Realistic RTO | Effort |
|---|---|---|---|---|---|
| **A. Free-tier manual dumps** (this proposal's path) | **$0** | DB (`pg_dump -Fc`) + Storage copy + Auth export — but only when all three are done in the same window, by hand, on schedule | Up to 24 h with the daily 02:00 schedule (worst case = a loss just before the next run) | Unmeasured on hosted infra; local script time is seconds, hosted time is provisioning + human time | ~30 min once (install cron) + ~1 h/month drill + incident time |
| **B. Supabase Pro daily backups** | **$25/mo** per org (one Micro project; a scratch-target project adds compute from ~$10/mo) | **Database only**, daily snapshot, kept 7 days. Does **not** cover Storage objects or Auth identities — the manual steps in §2 remain | Up to 24 h — Pro does **not** shrink RPO below a day | Unmeasured; restore is a managed dashboard operation, but verification + re-pointing still take human time | Low ongoing (managed backups); the Storage + Auth steps and §2 verification still apply |
| **C. Pro + PITR add-on** | **~$125–130/mo** for one project ($25 Pro + $100 PITR, 7-day window; $200/14 d, $400/28 d) — $125 on Micro compute ($10, covered by Pro's $10/mo credit), $130 on Small compute ($15) per Supabase's own worked example; older guidance said PITR needs at least Small, a Nov 2026 source reports it is now allowed on all sizes incl. Micro, so the range is the honest figure until re-checked at purchase time | **Database only**, restore to any second in its window; replaces daily backups once enabled. Still no Storage/Auth cover | Minutes (WAL archiving) — the only option that materially shrinks RPO | Unmeasured; PITR restore is managed, human + verification time still dominates | Low ongoing; same manual Storage/Auth steps |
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
bucket copy and Auth export in §2. No option removes the need for
the AT-R1 hosted restore drill, and no option has a measured hosted
RTO. Option B's 7-day retention also means a loss discovered after
7 days has no backup at all; Option C's value only exists once
losing a day of work is worth $100/mo to the business.

**Recommendation (not an authorization):** stay on Option A until
the first paying customer; revisit Option B when real-data pilot
work exists and the founder accepts $25/mo; consider Option C only
when a day of lost work is worth $100/mo. Nothing here authorizes
spending, a paid tier, or a hosted restore — each remains a separate
founder decision (§7).

## 10. What changed in this workstream (tooling, local only)

1. **`scripts/pg-tools.sh` (new)** — robust `pg_dump`/`pg_restore`/
   `psql` resolution (PATH → `/usr/lib/postgresql/16/bin` →
   pgserver pginstall fallback; fails loudly when absent);
   `pg_restore_checked` preserves `pg_restore`'s exit code (the old
   `| grep -v warning || true` pipeline swallowed failures) and fails
   on a `pg_restore: error` line — with the exit code captured as
   `|| rc=$?`, because a bare `cmd; rc=$?` under `set -e` kills the
   shell before the diagnostic prints (found by a negative test,
   fixed, regression-tested, re-verified);
   `insert_drill_fixture` inserts one synthetic invoice + file into
   the **drill** database only.
2. **`scripts/verify_restored_documents.py` (new, tested)** —
   replaces the inline heredocs; classifies invoice rows as in-scope
   (under the backed-up storage root) vs out-of-scope (reported, not
   failed locally; `--strict` fails on any out-of-scope row, the
   production shape); exits 1 when 0 documents were checked, so a
   silent 0-document pass cannot recur; `--check-manifest` verifies
   restored counts + migrations against `MANIFEST.txt`.
3. **`scripts/backup-drill.sh`** — writes `MANIFEST.txt` (dump SHA,
   sizes, `storage_source`, `[tables]` counts, `[migrations]`);
   `cp -aL` so symlinked storage copies real files; row-count
   mismatch now actually fails the drill (the old script set a flag
   it never checked); fixture guarantees ≥ 1 in-scope document
   check; audit chain verified after restore.
4. **`scripts/restore-drill.sh`** — new step 3b (manifest count +
   migration check, works when the source DB is gone); `pg_restore`
   via `pg_restore_checked`; fixture + new verifier in step 5;
   manifest `storage_source` read for path resolution (old manifests
   fall back with a warning).
5. **`scripts/backup-scheduled.sh`** — same binary resolution and
   `cp -aL`; manifest gains `storage_source`, `[tables]`,
   `[migrations]`.
6. **Tests** — `scripts/tests/test_verify_restored_documents.py`
   (10 tests, no DB) + `scripts/tests/test_pg_tools.sh` (5 checks,
   no DB), written test-first (red → green).

None of the above touches a hosted database, spends money, or changes
what the founder must decide. The hosted gate (GAP_REGISTER) stays
**OPEN**.
