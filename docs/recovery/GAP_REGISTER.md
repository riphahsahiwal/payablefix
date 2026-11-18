# PayableFix — Recovery gap register

**Scope:** the restricted, synthetic-data-only demo. **Status:** 2026-11-18.
Everything the recovery specification needs but that does not exist
yet. Nothing here is a surprise — each gap is the reason the
recovery capability is labelled **NOT VERIFIED**.

**Labels.** **BLOCKED** — needs a founder decision or explicit
authorisation before anyone may act. **NOT IMPLEMENTED** — does not
exist, and building it is ordinary work once authorised (no founder
decision on whether, only on when). **NOT VERIFIED** — claimed
somewhere, never checked.

## The gaps

### G-01 — No hosted backup exists — BLOCKED

**What exists:** nothing. No dump, no bucket copy, no Auth export
of the hosted pilot has ever been taken. The local drill backups
(`backups/backup-20261115-*`) are dev data on one machine's disk.
**What unblocks it:** the founder authorises the first manual
backup (`docs/first-backup-guide-2026-11-16.md`) or a Pro upgrade
($25/month, daily automated backups, 7-day retention).
**If it stays open:** any loss of the hosted project loses every
pilot decision and upload since seeding. Re-seeding restores seed
data only.

### G-02 — No hosted restore has ever been executed — BLOCKED

**What exists:** the procedure, written three times over
(`docs/pilot-backup-restore.md`, `docs/safe-restore-plan-2026-11-16.md`,
`docs/operations/RECOVERY.md` §7) and the specification in
`docs/recovery/RECOVERY_SPEC.md`. No drill has run against any
hosted target.
**What unblocks it:** a backup to restore from (G-01) plus the
founder authorising a drill into a scratch project.
**If it stays open:** the RTO proposal in the spec (§6) is an
unmeasured guess, and no one knows whether the hosted restore
actually works.

### G-03 — No free Supabase slot for a scratch restore target — BLOCKED

**What exists:** the founder's sole org holds two projects
(CaseThread and the PayableFix pilot) against the two-project free
allowance. There is nowhere free to restore *to*.
**What unblocks it:** a founder decision — pause a project,
delete a project, or pay for an upgrade. A local database is the
only no-cost drill target, and it proves the tooling, not the
hosted path.
**If it stays open:** every drill plan stalls at step 2 of the
recovery order.

### G-04 — No Auth export procedure has been tested — NOT IMPLEMENTED

**What exists:** the requirement, stated in the spec (§3 step 6):
recreate the two pilot users with their original UUIDs. No one
has exported the Auth user list, and no procedure has been run
that recreates a user with a chosen UUID on a Supabase project.
**What unblocks it:** one authorised drill (G-02) that performs
the export and the recreation, then verifies check A-1.
**If it stays open:** memberships and audit `actor_id`s will
point at nobody after any restore.

### G-05 — No bucket-copy mechanism exists — NOT IMPLEMENTED

**What exists:** the requirement, stated in every recovery doc:
copy `invoice-originals` on the same schedule as the database
dump. Supabase Storage has no built-in scheduled backup. No
second bucket, no download script, and no object-count record
exists for the pilot.
**What unblocks it:** the founder authorises the first manual
backup, which includes the bucket copy step, or a copy mechanism
is built and tested in a drill.
**If it stays open:** a database-only restore leaves invoices
pointing at files that do not exist.

### G-06 — Backup credentials: holder and location undecided — BLOCKED

**What exists:** the principle — backup credentials live in the
password manager, never in the repo. No record of who holds the
backup-role credentials, where the backups will live, or who can
read them.
**What unblocks it:** a founder decision naming the holder, the
storage location, and the access list — before the first backup,
not after.
**If it stays open:** the first backup cannot be taken, or it is
taken with credentials nobody can find later.

### G-07 — RPO and RTO targets undecided — BLOCKED

**What exists:** proposals in `RECOVERY_SPEC.md` §6 (RPO ≤ 24 h,
RTO ≤ 4 h wall-clock), grounded in measured local numbers
(restore ~5 s, restore + verify ~8 s at dev size).
**What unblocks it:** the founder sets the targets. The first
real drill then replaces the RTO proposal with a measured time.
**If it stays open:** no one can say whether a future backup
schedule is good enough, because "good enough" was never defined.

### G-08 — Single owner, no credential handover — BLOCKED

**What exists:** one owner. The founder holds every dashboard
account, resets passwords, resumes a paused project, and approves
every production change. There is no second operator and no
documented handover.
**What unblocks it:** a founder decision — a second trusted
person, or a written handover (sealed credentials + procedure)
kept somewhere the founder designates.
**If it stays open:** every recovery step waits on one person.
If he is unreachable, nothing recovers.

### G-09 — Backup artifacts live on one machine's disk — NOT IMPLEMENTED

**What exists:** the local drill artifacts (`backups/backup-20261115-*`,
`_bootstrap-logs/backup-drill/`) are gitignored and exist only on
the main checkout's disk. They are not in the repo and not
replicated anywhere. The two locations (`backups/` vs
`_bootstrap-logs/backup-drill/`) hold different runs with no
single index.
**What unblocks it:** a decision on where backup artifacts live
(a second location, a manifest index) — part of G-06.
**If it stays open:** a VM replacement that wipes the disk takes
the only copies with it. (The `.pgdata` survives because home
persists; the `backups/` directory has the same property — but
"same machine" is still a single point of failure.)

### G-10 — Stale backup claims in DATABASE.md §10 and SETUP.md — NOT VERIFIED

**What exists:** `DATABASE.md` §10 and `SETUP.md` line 118 both
describe a nightly `pg_dump` via GitHub Action and a monthly
restore drill as if they run. No such workflow exists and no
nightly dump runs. The correction is already written on branch
`docs/overhaul` (DATABASE.md §10 rewritten, SETUP.md rewritten)
and must reach `main` through that branch.
**What unblocks it:** merging the `docs/overhaul` branch (founder
review; separate stream).
**If it stays open:** anyone reading the database docs believes a
backup system exists. It does not.

### G-11 — Stale lines in OPERATIONS.md — NOT VERIFIED

**What exists:** `docs/operations/OPERATIONS.md` still lists
"Enabling the scheduled monitoring workflow" under founder
approval (it was enabled 2026-11-18, PR #2), cites repo `main` @
`145bfd0` (actual `f2ced52`), says "E2E (40/40)" (corrected count
is 39), and says 223.7/300 Netlify credits (verified 223.6).
**What unblocks it:** the `docs/overhaul` branch, which already
fixes the monitoring line and the main SHA; the remaining lines
need the same pass.
**If it stays open:** the operations set misleads the next person
who follows it during an incident.

### G-12 — backup-cron.txt gate superseded — NOT IMPLEMENTED

**What exists:** `scripts/backup-cron.txt` says "the pilot does
not open until a backup AND a verified restore exist." The pilot
opened 2026-11-17 with backups deferred by founder decision.
**What unblocks it:** annotating the gate line when the cron file
is next touched — not installing the cron now.
**If it stays open:** a future reader treats the pilot as
unopened or the gate as live, and re-litigates a settled decision.

### G-13 — pilot-backup-restore.md "drill before opening" stale — NOT IMPLEMENTED

**What exists:** step 2 says "Run the drill before the pilot
opens, and repeat it monthly." The pilot is open; no drill has run.
**What unblocks it:** rewording the step to "when the founder
authorises it" at the next edit of that document.
**If it stays open:** same as G-12 — a stale instruction that
contradicts reality.

### G-14 — No backup-failure alerting — NOT IMPLEMENTED

**What exists:** `backup-cron.txt` says a failed cron run mails
the host's mail target. No cron is installed, no mail target is
configured, and the monitoring workflow does not check backup
freshness.
**What unblocks it:** installing the backup schedule (G-01) and
confirming the mail target delivers.
**If it stays open:** a backup can silently stop running and no
one finds out until the data is needed.

### G-15 — Identity restore procedure unwritten — NOT IMPLEMENTED

**What exists:** `scripts/seed-hosted.py` deliberately never
touches `auth.users` or `memberships`, and
`scripts/pilot-users.template.sql` creates memberships from
existing Auth users by email. Neither recreates Auth identities
with stable UUIDs.
**What unblocks it:** one authorised drill (G-02) that writes the
procedure down from what actually worked — dashboard user
creation with a chosen UUID, or Management API creation — and
records it in the spec.
**If it stays open:** step 6 of the recovery order is a
requirement without a procedure.

### G-16 — No retention enforcement for hosted backups — NOT IMPLEMENTED

**What exists:** retention (7 daily + 4 weekly) is implemented in
`scripts/backup-scheduled.sh` for local use only. No hosted
equivalent exists, and no one has decided how long hosted backup
copies are kept or when they are destroyed (a drill copy holds
pilot data and must be deleted afterwards — `RECOVERY_SPEC.md`
§3 step 12).
**What unblocks it:** the first hosted backup (G-01) plus a
retention decision from the founder.
**If it stays open:** backups accumulate without a destruction
rule, or drill copies are left lying around holding pilot data.

## What is NOT a gap

- **The local tooling works.** `backup-drill.sh` and
  `backup-scheduled.sh` passed on the dev database 2026-11-15
  (restore ~5 s, restore + verify ~8 s). The gap is not tooling.
- **The audit chain is verifiable.** `verify-audit-chain.py`
  passed against hosted 2026-11-18 (81 events). The gap is that
  there is nothing to verify it *against* after a loss.
- **The procedures are written.** Three hosted procedures plus
  this specification. The gap is that none has been executed.
