# PayableFix — Backup Responsibilities

**Scope:** hosted data (Supabase project `ap-invoice-pilot`). **Status:**
2026-11-22.
**The headline:** there is **no backup of the hosted data** and **no restore
has ever been performed against the hosted project**. Recovery capability is
**NOT VERIFIED** (`docs/operations/RECOVERY.md`). Do not tell anyone the demo
is backed up. It is not.

## Who is responsible for what

| Responsibility | Owner | State |
|---|---|---|
| Authorising the first hosted backup and any restore drill | Founder only | **Deferred** (founder decision 2026-11-16, still in force). Do not create backups, collect database credentials, install backup infrastructure, create scratch projects, or initiate a restore without explicit permission. |
| Deciding RPO / RTO | Founder | Provisional targets set 2026-11-19: **RPO 24h / RTO 48h**. These are **planning targets, not guarantees** — they describe what a future backup system should aim for, not what exists. |
| Running a backup (once authorised) | Founder (or agent on founder instruction, using the approved procedure) | No procedure has been executed against the hosted project. The local drill (2026-11-15) proved the tooling on the *dev* database only (`scripts/backup-drill.sh`: pg_dump -Fc, storage copy, restore into a fresh DB, verify counts, file SHA-256s, audit chain — passed locally). |
| Verifying a restore | Founder | Restore-verification criteria are defined in `docs/operations/RECOVERY.md` — they have never been exercised against hosted data. |
| Platform-provided backups | Supabase Free: **none** (no automatic backups on the free tier) | No platform backup to rely on. Netlify/Render do not back up the database. GitHub backs up code, not data. |
| Code and configuration recovery | Repo (GitHub, private) | Recoverable from the repo alone: all code, all 9 migrations, RLS policies, audit trigger, app-role definition, seed scripts. Dashboard settings (env var *values*, service wiring) are not in the repo and must come from the founder's secure store. (Wave 4 correction — was 7 + a pending 8th. The 8th migration `20261123120000_decider_membership_lookup.sql` (P6-01) and the 9th `20261123120001_membership_lookup_revoke_anon.sql` (Gate B) are both in the canonical release tree `60e6e4e`, unmerged; hosted has 7 applied (`20261123120002` applied hosted 2026-11-24, Path H; `00`/`01` still unapplied).) |

## What would be lost if the hosted project were lost today

- Every pilot decision and upload since seeding (the seed data itself can be
  re-created by running the seed scripts — re-seeding restores seed data, not
  the pilot's work).
- The full audit history (81 events) — there is no copy anywhere.
- The 2 invoices hosted beyond the 22 seeded (hosted count was 24 at the 2026-11-22 read; the +2 over seed is NOT evidenced from local data alone — do not cite a cause, e.g. "2 live uploads", without a fresh hosted read establishing it).
- The mock posting records.

What would **not** be lost: the code, the migrations, the docs, and the
ability to rebuild the services from the repo + the founder's secure store.

## What a real backup system must cover (from `RECOVERY.md`)

When the founder authorises backups, the system must cover: the full
database (all 20 tenant tables + `audit_events`), the Storage bucket
(`invoice-originals`), verification that a restore reproduces row counts,
file SHA-256s, and an intact audit chain, and a restore drill on a scratch
target (never by restoring over the live project as the first attempt). The
backup schedule, retention window, and storage location are founder decisions
to be made at authorisation time — they are not decided here.

## Honest statements

- To a pilot user: "The demo is not backed up. If the database is lost, the
  work done in the demo since seeding is lost. That is accepted for a
  synthetic demo."
- To a prospect: "Hosted backup and restore is a gate that has not been met
  yet (gate G-3). No real customer data will be processed until a backup is
  authorised, executed, and a restore is drilled and verified on a scratch
  target. RPO 24h / RTO 48h are provisional planning targets, not
  guarantees."
- Never: "we back up daily", "your data is safe", or any other backup claim.

## Related documents

- `docs/operations/RECOVERY.md` — the full audit of recovery documentation
  and what can/can't be recreated.
- `docs/backup-restore.md` — local backup + restore runbook (dev DB only).
- `RETENTION_POLICY_PROPOSAL.md` — **DRAFT** (backup copies and retention).
- `docs/project/REMAINING_GATES.md` — gate G-3.
