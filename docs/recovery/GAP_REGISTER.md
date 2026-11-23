# Recovery Gap Register — PayableFix (P1, 2026-11-22)

The recovery gate stays **OPEN**. This register lists every known
gap between "the tooling works locally" and "the pilot can be
recovered". Nothing is removed from this register without a founder
decision and a verified drill against the hosted project.

| # | Gap | Impact if it bites | Owner / decision needed |
|---|---|---|---|
| G-01 | **No hosted backup exists.** No backup of the hosted database or storage has ever been taken. | Total loss of all pilot work (uploads, decisions, postings, audit events since seeding). Only the seed data comes back. | Founder: approve the schedule + location + credential holder (RECOVERY_SPEC §9). |
| G-02 | **No hosted restore has ever been performed.** The drill procedure is proven on local dev data only. | A hosted restore may fail for reasons the local drill cannot see (provider limits, Auth, dashboard state). | Founder: approve a hosted drill with the exact backup + target named. |
| G-03 | **No free Supabase slot for a restore target.** Two projects already use the two-project free allowance. | There is nowhere free to restore *to*; a drill needs a pause, a deletion, or a paid upgrade. | Founder: decide pause / delete / paid. |
| G-04 | **Auth identities are not in `pg_dump`.** No Auth export procedure exists for the pilot. | A DB-only restore leaves memberships and audit rows pointing at nobody; users cannot sign in. | Founder: approve the Auth export procedure + holder. |
| G-05 | **RPO / RTO targets are not set.** Provisional 24 h / 48 h are planning targets, not commitments. | Nobody can say whether a daily backup is good enough, or whether a loss is inside tolerance. | Founder: set the targets. |
| G-06 | **Backup credentials have no holder.** Nobody is named to hold them, and no storage location is approved. | Backups cannot be taken even if the schedule is approved. | Founder: name the holder + location. |
| G-07 | **No backup of the backup.** A single backup location is a single point of failure (host volume loss takes the backups with the data). | A host-level loss takes both. | Founder: decide whether a second copy is needed before the first real-data pilot. |
| G-08 | **`render.yaml` is validated by no gate.** A bad blueprint value breaks the deploy, and no workflow reads it. | A restore that re-points the app could fail on a config the drill never exercised. | Founder: Render access for a validation route (see reliability review R5). |
| G-09 | **Retention pruning deletes old backups irreversibly.** The 7 daily + 4 weekly rule is a proposal, not an approved policy. | A wrong retention rule deletes the only good backup. | Founder: confirm the retention rule. |
| G-10 | **Local drill backups are sometimes mistaken for hosted backups.** `backups/backup-20261115-*` are dev-DB artifacts. | False confidence that the pilot is backed up. | Standing rule: never present a local drill as a hosted restore. This register is the record. |
| G-11 | **No hosted bucket-copy mechanism exists.** The requirement (copy `invoice-originals` on the same schedule as the DB dump) is stated in RECOVERY_SPEC §1–§2, but no second bucket, download script, or object-count record exists for the pilot. A DB-only restore leaves invoices pointing at files that do not exist. (PR #9 G-05.) | A restore that passes every DB check still serves broken downloads. | Founder: authorise the first manual backup (which includes the bucket copy step) or approve building a copy mechanism. |
| G-12 | **No backup-failure alerting mechanism exists.** The rule ("alert the founder the same day; never silently skip") is stated in RECOVERY_SPEC §6 and RECOVERY_ACCEPTANCE_TESTS, but no cron is installed, no mail target is configured, and the monitoring workflow does not check backup freshness. (PR #9 G-14.) | A backup can silently stop running and no one finds out until the data is needed. | Founder: install the schedule (G-01) and confirm the mail target delivers. |
| G-13 | **Identity restore procedure unwritten.** `scripts/seed-hosted.py` never touches `auth.users`; no procedure exists that recreates Auth identities with stable UUIDs (dashboard creation with a chosen UUID, or Management API creation). Folded into G-04 above for tracking, recorded separately here so the procedure is not forgotten when the export exists. (PR #9 G-15.) | Recovery-order step 6 is a requirement without a procedure. | One authorised drill (G-02) that writes the procedure down from what actually worked. |
| G-14 | **Single owner, no credential handover.** The founder holds every dashboard account and approves every production change; there is no second operator and no documented handover (also stated in OPERATIONS.md risk #4). (PR #9 G-08.) | Every recovery step waits on one person; if he is unreachable, nothing recovers. | Founder: name a second trusted person, or a written handover (sealed credentials + procedure) kept somewhere he designates. |
| G-15 | **Restored databases lost their app-role grants — found 2026-11-23 (Phase 9), fixed in the tooling, hosted verification still pending.** `pg_restore --no-owner --no-privileges` does not restore GRANTs: a restored DB had 0 table ACLs and the app role got `permission denied` on every query, while every superuser-only drill check passed. The local drill now re-applies the grants after `pg_restore` (`scripts/db-apply-app-role-grants.sql`) and fails loudly without them (step 7, `scripts/verify_restored_rls.py`); the hosted proposal carries the same step (§2 step 3.2b). What is still unproven is the *hosted* side: no hosted restore has ever run, so the grants step on a hosted target is procedure, not evidence. | A hosted recovery that follows the old procedure re-points the app at a database it cannot read — every query 500s until someone re-applies grants by hand, under incident pressure. | Tooling fix done (Phase 9, local drills green). Hosted proof needs the authorised AT-R1 drill (G-02) — the grants step is part of its acceptance criteria, not a substitute for it. |

## Closed / not gaps

- **Tooling works locally.** `backup-drill.sh` (2026-11-15, passed)
  and `restore-drill.sh` (this branch, local only) prove the
  dump/restore/verify procedure on synthetic data.
- **Retention pruning logic is verified** (12 fake dated dirs + 1
  real run).
- **Audit-chain verification after restore is implemented** in both
  drill scripts and in the API (`POST /api/v1/audit/verify`).
