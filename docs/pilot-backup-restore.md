# Backup and restore verification — PayableFix hosted pilot

> **DEFERRED BY FOUNDER — 2026-11-16 ~23:07 PKT.** The
> founder decided not to perform the manual database
> backup or the restore drill at this stage, and explicitly
> accepts the risk of losing the current synthetic pilot
> data. Backup and restore are **deferred, not completed**
> — do not present them as done, and do not claim backup or
> recovery readiness. This procedure is retained unchanged
> for when he asks for it. Do not keep requesting dump
> files, PostgreSQL installations, or scratch Supabase
> projects for it.

Prepared 2026-11-15 (Phase 5). This is the procedure for the HOSTED
pilot project `ap-invoice-pilot` (ref `aizmwpvdherbyuznpzur`). It
replaces nothing in `docs/backup-restore.md` — that runbook covers
the local development database, and its drill is verified locally.
This document is the hosted equivalent.

Related documents: `docs/backup-restore.md` (local drill, measured
restore times, what must be backed up together),
`docs/hosted-smoke-test.md` section D (the same checks in checklist
form), `docs/phase4-report-2026-11-15.md` (seeded counts and the
audit-chain result this procedure re-verifies).

## What must be backed up together

A restore is only complete when both halves come back
(`docs/backup-restore.md`):

1. **The database** — all tenant tables, including `audit_events`
   (the tamper-evident chain) and `schema_migrations`. Without the
   audit table a restore loses the evidence that decisions were made.
2. **The storage bucket** (`invoice-originals`) — the uploaded
   invoice files. The database only stores their SHA-256 and path;
   the bytes live in the bucket. A database-only restore leaves
   invoices pointing at files that do not exist.

Back up both in the same window and keep them paired. A database
backup from Tuesday with storage from Friday is not a restore — it
is a mismatch.

## Step 1 — Establish what backup exists (founder dashboard check)

**Corrected 2026-11-15 (Phase 5): the free tier has NO automatic
backups.** Daily backups with 7-day retention are a Pro feature
($25/month). The pilot project `ap-invoice-pilot` is on the free
Nano plan, so there is no Supabase daily backup to confirm and no
dashboard restore to run. Do not look for one — the Backups page
will show no schedule, and that is the expected state, not a failure.

1. Open the Supabase dashboard for project `ap-invoice-pilot`.
2. Go to **Database > Backups** and record what it actually shows
   (expected on free: no scheduled backups, no restore points).
3. The finding goes to the founder as a decision, in this order:
   (a) accept the gap and run the manual-dump procedure below on a
   named cadence; (b) upgrade the project to Pro ($25/month) for
   automated daily backups with 7-day retention; (c) neither — the
   pilot's only recovery is re-seeding synthetic data (possible
   because the data is synthetic, but it loses every pilot decision
   made since seeding).

Until one of (a) or (b) is in place, the pilot has no database
backup. Do not work around it by pointing the local backup scripts
at the hosted database — they cannot reach it (see the warning
below) — and do not enable a paid add-on without the founder's
approval.

## Step 1b — The manual backup (until Pro, if ever)

A database copy is taken with `pg_dump` from a machine that can
reach the hosted database — the founder's own machine, or the
Render service shell. Direct `pg_dump` from this VM is blocked by
the egress proxy, so this step cannot run here.

1. From a machine with network access to
   `db.aizmwpvdherbyuznpzur.supabase.co:5432`, run:
   `pg_dump "postgresql://postgres:<db password>@db.aizmwpvdherbyuznpzur.supabase.co:5432/postgres" -F c -f payablefix-pilot-<date>.dump`
   (the `postgres` superuser password is in
   `~/workspace/ap-invoice-pilot-db-pw.txt`; never print it, never
   commit the dump if it ever holds non-synthetic data — the pilot
   is synthetic-only, so the dump is safe to keep beside the repo's
   logs).
2. Copy the bucket the same day: list the objects in
   `invoice-originals` and download them (or copy them to a second
   bucket), and record the object count and one SHA-256 spot check.
   The database only stores paths and hashes; a database-only copy
   leaves invoices pointing at files that do not exist.
3. Record the date, the dump filename, and the bucket object count
   in `docs/PROGRESS.md`. Recommended cadence: after every pilot
   session in which data changed, at minimum weekly.

## Step 2 — The restore drill (into a scratch project)

Run the drill when the founder authorises it, and repeat it monthly
(`docs/backup-restore.md`). The drill needs a database copy to
restore from — on the free tier that is the manual dump from step
1b (on Pro it would be the dashboard restore; do not run a
dashboard restore on free, there is nothing to restore from).

**Never restore over the pilot project.** A restore overwrites the
database it targets. The drill target is always a separate scratch
project, created for the drill and deleted afterwards.

1. In the Supabase dashboard, create a new free-tier project for
   the drill (any name that marks it as scratch, e.g.
   `<scratch-project-name>`). Note its project ref:
   `<scratch-project-ref>`.
2. Restore the manual dump into the scratch project (from the same
   machine that took it):
   `pg_restore -d "postgresql://postgres:<scratch db password>@db.<scratch-project-ref>.supabase.co:5432/postgres" payablefix-pilot-<date>.dump`
   (If the project is ever upgraded to Pro, use the dashboard
   instead: **Database > Backups > Restore** into the scratch
   project, and note whether point-in-time recovery is available;
   if it is a paid add-on, record it as not available — do not
   enable it without approval.)
3. Start a timer when the restore begins and stop it when the
   scratch project reports healthy. Record the wall-clock time —
   this is the measured restore time, and it is what the pilot's
   RTO is judged against. (Local restore measured ~5 s at dev size;
   the hosted restore time is whatever this drill measures. Do not
   quote the local number as the hosted number.)
4. Delete the scratch project after the verification in step 3 is
   done. Do not leave scratch projects lying around in the account.

## Step 3 — Verify the restored copy

Run these from the repo, against the scratch project ref. The
Management API token in the Secure Vault works for projects in the
founder's organisation; the verifier takes the ref as an argument.

1. **Table counts.** Query the scratch database (Management API SQL
   endpoint) and compare against the seeded pilot counts. Every
   count must match:

   | Table | Expected |
   |---|---|
   | vendors | 21 |
   | purchase_orders | 60 |
   | goods_receipts | 80 |
   | contracts | 15 |
   | invoices | 22 |
   | exceptions | 14 |
   | audit_events | 66 |

   These are the seeded counts from the Phase 4 report. If the pilot
   has been used since seeding, the counts will be higher — compare
   against a fresh count taken from the pilot project just before
   the drill instead, and record both numbers.
2. **Audit chain.** Run the verifier against the scratch project:

   ```bash
   cd apps/api && PYTHONPATH=src uv run python ../../scripts/verify-audit-chain.py --project-ref <scratch-project-ref>
   ```

   Expected: `AUDIT VERIFICATION: PASS`. The chain must verify on
   the restored copy exactly as it does on the pilot. If it fails,
   the restore is not a restore — record it as a finding and do not
   open (or keep open) the pilot on that backup.
3. **Storage files.** The dashboard restore covers the database
   only. It does not restore the `invoice-originals` bucket.
   Supabase Storage has no built-in scheduled backup; the runbook's
   standing answer is a scheduled copy of the bucket to a second
   bucket (or a download on the same schedule as the database dump),
   verified with the same SHA-256 check. That copy is **not yet set
   up** for the pilot. List the bucket objects before the drill and
   record the count; the bucket copy is an open gap until it exists.
   A restored database whose invoices point at missing files is
   incomplete, and the drill must say so.

Done looks like: counts match, the audit chain passes on the
restored copy, the restore time is recorded, and the storage gap is
either closed (a bucket copy exists and its file count matches) or
recorded as an open founder decision.

## RPO and RTO — what the numbers mean

- **RPO (how much work can be lost):** with a manual dump after
  every pilot session, the worst case is one session's activity;
  with a weekly dump it is one week's. There is no RPO at all until
  the first manual dump exists (or the project is upgraded to Pro
  for daily automated backups, RPO ≤ 24 h). The RPO target is the
  founder's decision (checklist item 3); the numbers above are
  measurements, not commitments.
- **RTO (how long until the pilot is back):** the time measured in
  step 2 of the drill. The local restore measured ~5 s and
  restore+verify ~8 s at dev size (`docs/backup-restore.md`), but
  the hosted restore is dominated by host provisioning, not by the
  data — minutes, not hours, at pilot data sizes. The pilot's RTO
  and RPO **targets** are still the founder's decision (checklist
  item 3); the numbers above are measurements, not commitments.

## Warning — the local backup scripts do not cover hosted

`scripts/backup-scheduled.sh`, `scripts/backup-drill.sh` and
`scripts/backup-cron.txt` cover the self-managed local Postgres
only. They must not be pointed at the hosted project:

- Direct `psql` from this VM to the hosted database is blocked by
  the egress proxy ("invalid response to SSL negotiation", for both
  the direct host and the pooler). The scripts would fail.
- The local drill's restore target is a local scratch database
  (`ap_invoice_drill`); it cannot restore a hosted backup.

The hosted path is the dashboard procedure above. The local scripts
stay local.

## Record-keeping

After each drill, record in `docs/PROGRESS.md`: the date, the
scratch project ref, the backup timestamp restored from, the
measured restore time, the counts compared, the audit-chain result,
and the bucket-copy status. A drill with no written record did not
happen.
