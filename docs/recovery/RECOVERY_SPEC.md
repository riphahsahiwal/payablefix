# Backup & Recovery Specification — PayableFix (P1, 2026-11-22)

**Scope:** the restricted, synthetic-data-only demo. **Status:** preparation
only. **No hosted backup exists and no hosted restore has ever run**
(see `docs/operations/RECOVERY.md` §1 and `GAP_REGISTER.md` in this
directory). Nothing in this document performs a backup, collects a
credential, or touches a hosted project. The founder's 2026-11-16
deferral of manual backups and restore drills is still in force.

Provisional planning targets: **RPO 24 h / RTO 48 h**. These are
planning targets, not guarantees, and not commitments — the founder
sets the targets (see "Founder approvals needed").

## 1. What must be backed up together

A restore is only complete when **all** of these come back from the
same window, paired by timestamp. A backup of one half without the
other is a mismatch, not a restore.

| # | Component | Where it lives | How it is backed up |
|---|---|---|---|
| 1 | Database — all tenant tables, incl. `audit_events` (hash chain) and `schema_migrations` | Supabase Postgres (hosted) / local PG (dev) | `pg_dump -Fc` (`scripts/backup-scheduled.sh`) |
| 2 | Storage objects — uploaded invoice files | `invoice-originals` bucket (hosted) / `apps/storage/` (local) | Bucket copy on the same schedule; local: directory copy |
| 3 | Auth identities — user IDs, emails, roles | Supabase Auth (outside the app schema) | Dashboard export (deliberate, per drill); **not** in `pg_dump` |
| 4 | Memberships, roles, approval limits | `memberships`, `tenant_settings` tables | Inside the DB dump (component 1) |
| 5 | RLS policies + grants | Migrations in the repo | Come back from the repo; the restore **verifies** they are applied (FORCE RLS, app-role grants) — see `RESTORE_VERIFICATION.md` |
| 6 | Configuration (non-secret values) | Render / Netlify dashboards | Names in the repo (`render.yaml`, `netlify.toml`); secret values from the founder's secure store, never from a backup file |
| 7 | Encryption / signing dependencies | Supabase Auth JWKS endpoint (ES256); audit hash function (SHA-256, no key) | No backup needed; the verification code must be the same version that wrote the chain, or the chain will not verify |

**What would be permanently lost without a backup** (from
`docs/operations/RECOVERY.md` §3): every pilot upload + its file,
every field correction, every exception decision, every ERP posting,
every audit event since seeding (81 events at last count), the pilot
users' Auth sessions/password history, any membership or role change
since seeding. Re-seeding recreates the *seed* data only — never
confuse it with restoring the pilot's work.

## 2. Backup architecture

- **Schedule (proposed, not installed):** daily 02:00 host time,
  `scripts/backup-scheduled.sh` (driven by `scripts/backup-cron.txt`).
  Each run creates `backups/backup-YYYYMMDD-HHMMSS/` with the `pg_dump
  -Fc` dump, a copy of the storage directory, a `MANIFEST.txt` (dump
  SHA-256, sizes, file counts) and a `storage.sha256` list, then
  prunes to **7 daily + 4 weekly** copies and refreshes the `LATEST`
  symlink. Retention proposal: 7 daily + 4 weekly (founder confirms).
- **Pairing:** DB dump + storage copy share one timestamped directory.
  A database backup from Tuesday with storage from Friday is not a
  restore.
- **Secrets:** the backup must never contain `.env` or credential
  values — the dump holds data, not secrets. Backup credentials live
  in the password manager, not in the repo.
- **Local proof:** the tooling is verified on the dev DB only
  (2026-11-15: backup 1.3 s, restore 5 s, restore+verify 8 s on dev
  data; drill passed 21 tables, 7–8 stored documents, 0 missing,
  0 hash mismatches, audit chain intact). Hosted restore time will
  be dominated by host provisioning, not data size, at pilot scale.

## 3. Retention policy proposal

| Tier | Keep | Rationale |
|---|---|---|
| Daily | 7 copies | Covers a week of "oops" restores; worst-case loss with a daily schedule is up to 24 h (RPO) |
| Weekly | 4 copies (newest backup of each of the last 4 ISO weeks) | Covers a bad week discovered late |
| Monthly / long-term | None proposed | Pilot data is synthetic; long-term retention is a founder decision tied to the first real-data pilot |

Pruning is enforced by `scripts/backup-scheduled.sh` (verified with
12 fake dated dirs + 1 real run: kept 9, pruned 5). Backups older
than the retention window are deleted by the script — that deletion
is itself irreversible, so the retention rule is a founder decision,
not an operator preference.

## 4. Encryption / access-control requirements

- Backups at rest: stored on the pilot host's volume (or the backup
  location the founder approves) with host-level access control;
  no public URL, no shared link, no copy in the repo.
- Backups in transit: `pg_dump` over TLS to the host (Supabase
  requires TLS); storage copies over the provider's authenticated
  API. No backup artifact is ever emailed, messaged, or uploaded
  to a file host.
- Access: only the founder and the operator holding the backup
  credentials (founder decides who). The app role (`ap_invoice_app`)
  has no backup privilege; backups run as a dedicated read-only
  role or the founder's dashboard export — never as the app role,
  never with the service-role key.
- Auth identities: the Auth export contains emails + IDs. It is
  handled like a backup (same access control, same retention) and
  destroyed with the scratch target after a drill.

## 5. Recovery ordering

Restore in this order; each step gates the next:

1. **Decide the target first.** A scratch Supabase project (needs a
   free slot — none exists today, see §7) or a local database. Never
   drill against the live pilot project.
2. **Provision the target** (project + database + storage bucket +
   Auth) from the repo: migrations, RLS, app role, seed scripts.
3. **Restore the database** (`pg_restore` from the `pg_dump -Fc`
   dump). Verify the schema version matches the repo
   (`schema_migrations` — see `RESTORE_VERIFICATION.md`).
4. **Restore storage** (bucket copy) and verify every file's
   SHA-256 against its recorded `file_sha256`.
5. **Restore Auth identities** (same user IDs, or memberships and
   audit rows point at nobody).
6. **Verify RLS + grants** (FORCE RLS on, app-role grants correct),
   then the **audit hash chain** end to end.
7. **Smoke-test as the pilot users** (sign in, see only their own
   tenant's data; pilot uploads, decisions, and postings made after
   seeding are present — if they are not, the restore recreated the
   seed, not the pilot's work; say so plainly).
8. **Re-point the app** (Render env vars, Netlify) at the restored
   project and run the hosted smoke test in full.
9. **Destroy the scratch target afterwards** (it holds a copy of
   pilot data) and record the result: date, backup size, restore
   time, verification outcome.

## 6. Failure procedures

| Failure | Procedure |
|---|---|
| Backup job fails / does not run | Alert the founder the same day; do NOT silently skip a day (a missed day doubles the RPO window). Investigate from the cron log; never "fix" it by taking a backup from the live project by hand without recording it. |
| Dump is corrupt / SHA mismatch | Do not attempt a restore from it. Fall back to the previous day's backup (within retention) and record the corrupt one; investigate the cause before the next scheduled run. |
| Restore fails part-way | Stop. Do not retry blindly against the same target — a half-restored database is worse than no database. Drop the scratch target, re-create it, and restore again from the same backup. If it fails twice, escalate to the founder with the log. |
| Verification fails (counts / hashes / chain / RLS) | The restore is NOT complete. Do not re-point the app at it. Record which criterion failed and stop — a restore that skips verification proves nothing. |
| Data is lost and no backup exists | Tell the founder immediately. Do not attempt a restore, a re-seed, or a "fix" on your own. Preserve what remains: pause the API, keep the logs, do not delete the project. The founder decides: re-seed (seed data back, pilot work lost — say so plainly) or wait for a recovery option. Record the loss and the decision in `PLAN.md`. |
| Backup credentials are exposed / lost | Treat as a security incident: tell the founder immediately, rotate the credentials, and assume any backup taken with them is compromised until proven otherwise. |

## 7. Infrastructure limitations ($0)

- **No free Supabase project slot.** The founder's org already holds
  two active projects (CaseThread + PayableFix pilot) against the
  two-project free allowance. There is nowhere free to restore *to* —
  a restore target needs a pause, a deletion, or a paid upgrade,
  each a founder decision.
- **Supabase Free has no automatic backups and no point-in-time
  recovery.** The only backup is one somebody makes by hand.
- **No backup of Auth identities is provided by the free tier.**
- **Render Free / Netlify Free have no backups.** Both services are
  stateless and redeployable from Git; every deploy is kept and can
  be redeployed. Their state lives in Supabase, not on the host.
- **The local drill backups are not hosted backups.** Do not present
  `backups/backup-20261115-*` as evidence the pilot is backed up.

## 8. Operational effort + cost-free options

| Item | Effort | Cost |
|---|---|---|
| Install the daily cron on the pilot host (founder) | ~30 min once | $0 |
| Daily backup run (automated) | ~0 (1.3 s on dev data) | $0 |
| Monthly restore drill (local scratch DB) | ~1 h, incl. verification + record | $0 |
| Auth user export per drill | ~15 min (dashboard) | $0 |
| Scratch Supabase project for a hosted drill | Blocked — no free slot | $0 only if a slot frees up; otherwise a founder decision (pause / delete / paid) |
| Managed backups / PITR (Supabase Pro) | — | Paid — NOT authorized; founder decision only |

## 9. Rollback / recovery decision tree

```
Data loss or corruption suspected?
├── YES → Tell the founder immediately. Pause the API. Preserve logs. Do NOT delete anything.
│   ├── A backup exists (verified, within retention)?
│   │   ├── YES → Founder approves a restore → follow §5 ordering → verify ALL criteria
│   │   │   ├── Verification passes → re-point the app, run hosted smoke test, record result
│   │   │   └── Verification FAILS → stop, do not re-point; escalate with the log
│   │   └── NO → Founder decides: re-seed (pilot work lost — say so) or wait
│   └── NO → (not a data loss — see incident runbook docs/operations/INCIDENT_RUNBOOK.md)
└── Bad deploy (code, not data)?
    └── Redeploy the last known-good commit (rollback is redeploy, not restore —
        it does not recover lost data). See docs/pilot-rollback-incident-response.md.
```

## Appendix — Tabletop recovery exercise (2026-11-22, paper exercise)

**Scenario:** on a Monday morning the founder reports the hosted
Supabase pilot project is gone (deleted by accident / provider
incident). The last backup is Sunday 02:00. Two pilot users did
real work on Sunday afternoon.

**Walkthrough (what the team does, in order):**

1. (0–15 min) Confirm the loss: check the Supabase dashboard, the
   API `/health` (db:down), the Render logs. Tell the founder the
   loss is confirmed; pause the API (do not delete anything).
2. (15–30 min) Inventory: the Sunday 02:00 backup exists (DB dump +
   storage + manifest). The Auth export from the last drill is a
   week old — the two pilot users' IDs are unchanged since seeding,
   so it is usable. No free Supabase slot: the restore target needs
   a founder decision (pause CaseThread? delete the scratch? paid
   upgrade?). **This is where the exercise stops being a drill and
   becomes a founder decision — the team cannot proceed alone.**
3. (Founder decision, same day) Target agreed. Provision it from
   the repo (migrations, RLS, app role).
4. (~1 h) Restore DB + storage + Auth per §5; verify all seven
   criteria. Expected: Sunday morning's data returns; Sunday
   afternoon's pilot work (after 02:00) is LOST — that is the RPO
   window, and the team says so plainly instead of pretending the
   restore is complete.
5. (~30 min) Re-point Render/Netlify, run the hosted smoke test,
   tell the pilot users what was lost and what was recovered.
6. (After) Record the incident + the loss + the decision in
   `PLAN.md`; schedule the next drill; revisit the backup schedule
   (is daily enough, or does the RPO need to shrink?).

**Lessons the exercise surfaces (before any real loss):** the
missing free slot is the binding constraint, not the tooling; the
Auth export ages faster than the DB backup; and the RPO window is
only honest if the team reports the lost afternoon's work instead
of calling the restore "complete".

## Founder approvals / resources / costs / access needed before the first real-data pilot

1. **Backup schedule + retention:** daily 02:00 + 7 daily / 4 weekly
   (proposed, implemented in `scripts/backup-scheduled.sh`) — founder
   confirms and installs the cron.
2. **RPO / RTO targets:** provisional 24 h / 48 h — founder sets the
   targets.
3. **Backup location + who holds the credentials** — founder decides.
4. **Restore target:** a free Supabase slot (pause / delete / paid
   upgrade) — founder decides; none exists today.
5. **Auth export procedure + who holds it** — founder decides.
6. **First hosted restore drill** (scratch target, §5 ordering, all
   seven verification criteria) — explicit founder approval, with
   the exact backup and target named. Not authorized by this document.
