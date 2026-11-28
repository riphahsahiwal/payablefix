# PayableFix — Backup + Restore Runbook ($0)

**Status:** procedure document, 2026-11-28 (Stream F, master completion
mission, branch `work/master-f-backup`). **No hosted backup, restore, or
drill has been executed under this runbook.** The only hosted backup in
existence is `backup-20261125` (see §2), and the only restores run
against it are local rehearsals (see §9). The hosted restore drill
itself is a separate procedure:
`docs/operations/FR01_DRILL_PROCEDURE.md` — **do not execute any hosted
step in this runbook without the founder approvals listed there.**

**Standing rules (non-negotiable):** $0 additional spend. Synthetic
data only. No hosted SQL / migration / ACL / DB / Auth / Storage
change, no deploy / publish / redeploy / push / merge, without the
founder's explicit authorization for that exact step. Never restore a
backup over the live pilot. Never pause or delete a hosted project,
create a new one, or re-point production except as the approved drill
procedure directs. Never commit a backup, dump, or credential to Git.
Never paste a credential value into chat, a log, or a ticket.

**Companions (read before running anything):**
`docs/recovery/RECOVERY_SPEC.md` (what must be backed up, ordering,
failure procedures), `docs/recovery/RESTORE_VERIFICATION.md` (the
verification criteria, made executable), `docs/recovery/RECOVERY_ACCEPTANCE_TESTS.md`
(AT-B1–B3, AT-R1–R5, AT-S1, AT-T1/T2, AT-L1–L4),
`docs/recovery/HOSTED_RECOVERY_PROPOSAL.md` (hosted recovery phases,
costs), `docs/operations/RECOVERY.md`, and the FR-01 research
`~/workspace/release2-exec-logs/fr01/FR01_RESTORE_OPTIONS_2026-11-28.md`
(Option A is the only viable $0 hosted drill; Options B/C are not).

## 0. Inventory — what must survive, and where it lives

| # | Component | Lives in | Backed up by | Restored by |
|---|---|---|---|---|
| 1 | Database — all tenant tables incl. `audit_events` (hash chain) and `schema_migrations` | Supabase Postgres, project `ap-invoice-pilot` (ref `aizmwpvdherbyuznpzur`, org `risrzfmbdfrrwqtxpjsw`, region `ap-southeast-1`); locally `ap_invoice_dev` on the PG 16 cluster | `pg_dump -Fc` (target state, §1.2) — see §6: the Nov 25 backup has **no** `-Fc` data section | `pg_restore` (target) / JSON load (deviation path, §6) |
| 2 | Storage objects — uploaded invoice files | Private bucket `invoice-originals` (hosted); `apps/storage/` (local) | Bucket copy in the same window (§3) | Bucket re-upload + SHA-256 verify (§5.4) |
| 3 | Auth identities — user IDs, emails, roles | Supabase Auth (outside the app schema) — **not** in `pg_dump` | Dashboard / Management API export in the same window (§4) | Management API user creation + password reset (§7) |
| 4 | Memberships, roles, approval limits | `memberships`, `tenant_settings` tables | Inside the DB dump (component 1) | Inside the DB restore |
| 5 | RLS policies + grants | Migrations in the repo (`supabase/migrations/`) | Come back from the repo; the restore **verifies** them (§5.5) | Re-apply grants after `pg_restore` (§5.3) |
| 6 | Configuration (non-secret values) | Render / Netlify dashboards | Names in the repo (`render.yaml`, `netlify.toml`); secret values from the founder's secure store, **never** from a backup file | Re-point from repo + secure store (AT-S1) |
| 7 | Audit hash function | Code (`ap_invoice.domain.audit`: `hash = SHA256((prev_hash or "") + canonical_json(envelope))`) | No backup needed — but the verification code must be the same version that wrote the chain, or the chain will not verify | Verify with the repo's own `verify_chain` (§5.6) |

**What is permanently lost without a backup:** every pilot upload +
its file, every field correction, every exception decision, every ERP
posting, every audit event since seeding, the pilot users' Auth
sessions / password history, any membership or role change since
seeding. Re-seeding recreates the *seed* data only — never confuse it
with restoring the pilot's work.

**Provisional targets (founder-unconfirmed — not guarantees):**
RPO 24 h, RTO 48 h, retention 7 daily + 4 weekly. The founder sets
the targets; a drill replaces the provisional RTO with a measured
time. The daily 02:00 schedule is **not installed** and the RPO is
already breached in practice (one backup exists, 2026-11-25, now
stale — see §2).

## 1. Version rule — read this before touching pg_dump

**Rule: the `pg_dump` / `pg_restore` tools must be the same major
version as the server they talk to. Older tools cannot back up a
newer server. Check the server version first, every time.**

| Server | Version | Tools to use |
|---|---|---|
| Hosted `ap-invoice-pilot` | PostgreSQL **17.11** | `pg_dump` / `pg_restore` **17.x** (the Nov 25 schema dump used pg_dump 17.12) |
| Local dev cluster (`.pgdata`, port 5432) | PostgreSQL **16** (16.15) | `pg_dump` / `pg_restore` **16.x** |

**Traps on this VM (verified):**

- `/usr/bin/psql` is PostgreSQL **17** while the local cluster is
  **16**. Never call bare `psql` / `pg_dump` / `pg_restore` and assume
  the version. Resolve tools through `scripts/pg-tools.sh`
  (`resolve_pg_bin`), which searches PATH, then
  `/usr/lib/postgresql/16/bin`, then the pgserver pginstall fallback,
  and fails loudly when the tool is nowhere.
- The hosted schema dump contains `SET transaction_timeout = 0;`
  (a PG 17 parameter). Applied to local PG 16 it errors
  (`unrecognized configuration parameter "transaction_timeout"`) —
  tolerated in the local rehearsal, and it vanishes on PG 17. Do not
  "fix" the dump by hand-editing it; record the error as expected on
  PG 16.
- **Pooler:** use the session pooler on port **5432** for direct
  Postgres work. Never use the transaction pooler on port **6543**
  for a backup or a restore.
- **App role, never superuser, for verification:** connect as the
  application role (`ap_invoice_app`) for every RLS / tenant check.
  A check run as the `postgres` superuser is **no evidence** about
  RLS or tenant isolation, because a superuser bypasses every RLS
  policy. The local rehearsal creates its own scratch role
  (`pf_restore_f_app`) for exactly this reason.

Check the version before any backup or restore:

```sh
# Local cluster (after bash scripts/db-start.sh exits 0):
"$(. scripts/pg-tools.sh && resolve_pg_bin psql)" \
  "postgresql://postgres:postgres@127.0.0.1:5432/postgres" -t -A -c "SELECT version();"
# Hosted: read the version from the dashboard or the backup manifest
# (MANIFEST.txt records "Postgres 17.11"). Do NOT guess it.
```

## 2. The backup that exists today (2026-11-25) — and why it is stale

Location: `~/workspace/payablefix-backup-recovery/backup-20261125/`
(41 files; `MANIFEST.txt` lists every file with its SHA-256).
Created 2026-11-25 03:45:18 UTC from `ap-invoice-pilot` (Postgres
17.11), read-only, no writes to live production.

| Item | Backup 2026-11-25 | Live / repo now (2026-11-28) |
|---|---|---|
| `schema_migrations` | 9 rows | **13 hosted** (14 files in `supabase/migrations/`, incl. the local-only auth stub `20261114130000_auth_stub.sql`) |
| `audit_events` | 81 | **82** |
| `revoked_tokens` | 0 rows | **1 row** (Gate 4 logout evidence, 2026-11-27) |
| Approvals | 6 | 6 |
| Invoices / exceptions / open | 24 / 15 / 9 | 24 / 15 / 9 (unchanged) |
| Storage objects | 3 files, 3,926 bytes | — (not re-checked since) |
| Auth users | 2 (approver + ap_clerk, see §7) | 2 |

**Consequence:** a drill on the Nov 25 backup restores 9 migrations
against a repo with 13 hosted migrations — AT-R1 criterion 3 / AT-R4
(the three-way version check: restored DB vs repo vs manifest) fails
and the restore must **stop, not proceed**. The Nov 25 artifact can
only ever drill the Nov 25 state. **Any hosted drill must start from
a fresh backup taken in the same window as the drill** (see
`FR01_DRILL_PROCEDURE.md` §2). The Nov 25 backup remains valid
evidence that the *artifact format* restores locally (see §9) — and
nothing more.

What the Nov 25 backup actually contains (read from the manifest +
files, not assumed):

- **Schema:** `db-public-schema.sql` (39,805 bytes) — `pg_dump 17.12
  --schema-only --schema=public --no-owner --no-privileges` as the
  app role via a localhost CONNECT tunnel (VM egress blocks direct
  TCP 5432). 21 tables / 21 policies / 3 functions / 20 FORCE RLS.
- **Data:** per-table JSON under `data/` (21 tables, 714 rows total;
  `table_counts.json` is the authority). **No `pg_dump -Fc` data
  section exists** — see §6.
- **Storage:** `storage/invoice-originals/<tenant>/<invoice>/<file>`
  — 3 objects (2 linked PDFs + 1 unlinked 17-byte txt), with
  `storage.sha256` and `storage_objects.json` (bucket metadata).
  Linked invoices with `storage_path`: 2 (E2E-1001, E2E-1002); both
  files present, SHA-256 match.
- **Auth:** `auth_users.json` (id / email / timestamps, **no password
  hashes**) + `data/auth_identities.json` (2 identities, provider
  `email`, `email_verified: true`). No MFA factors, no sessions, no
  refresh tokens.
- **Grants / policies / RLS:** `data/grants.json` (59 objects),
  `data/policies_full.json`, `policies.json`, `rls_status.json`
  (21 tables, 20 forced — `schema_migrations` is not forced, by
  design). **No Storage bucket definition** (bucket + policies are
  not in the backup — only objects + metadata).
- **Audit:** `data/audit_events.json` (81 events, tenant
  `11111111-1111-4111-8111-111111111111`, 2026-11-15 → 2026-11-16);
  chain verified over the exported copy: INTACT 81/81.
- **What it does NOT contain:** no `-Fc` data section, no Auth
  password hashes, no Storage bucket definition, no MFA / sessions,
  no `auth` / `storage` system-schema DDL (public schema only).

Artifact-level verifications that DID run on it (manifest V1–V7):
`storage.sha256` 3/3 OK; per-invoice `file_sha256` 2/2 match; audit
chain recomputed from exported JSON INTACT 81/81; schema object
counts match live; exported row counts equal live counts at export
time (21/21 tables); no credential values in any artifact (grep for
key/DSN names: only role *names* inside `grants.json` ACL strings);
live production re-checked after backup, counts unchanged.

## 3. Taking a backup

### 3.1 Hosted backup — the target procedure (founder steps marked)

**Prerequisite — the backup-role DSN does not exist yet.** The
dedicated read-only backup role named in `RECOVERY_SPEC.md` §4
("founder-named holder + password manager") has not been created.
Until it exists, a true `pg_dump -Fc` backup cannot be taken (see
§6). Creating it is a **founder action**: the founder names the
holder, creates the role with `SELECT` on all public tables (never
the app role — `ap_invoice_app` has no backup privilege — never the
superuser, never the service-role key), and stores the DSN in the
password manager. No agent creates or handles the credential.

Once the DSN exists, the fresh backup for a drill is taken in one
window — DB + Storage + Auth together, paired by timestamp:

```sh
# 1. Database: pg_dump 17.x -Fc against the hosted project.
#    PGURL is the backup-role DSN from the password manager.
#    NEVER type the DSN in chat or a log; pass it via the environment
#    only. The VM egress proxy blocks direct TCP 5432: use the same
#    localhost CONNECT tunnel the Nov 25 backup used, or run the dump
#    from a host with direct access. Record the tunnel in the log.
pg_dump -Fc -d "$PGURL" -f "backup-<STAMP>/ap_invoice_pilot.dump"
sha256sum "backup-<STAMP>/ap_invoice_pilot.dump"   # record in MANIFEST.txt

# 2. Storage: download every object in bucket 'invoice-originals'
#    via the Storage API with the service-role key (founder-supplied,
#    per-step, never stored in the repo). Preserve the
#    <tenant>/<invoice>/<filename> path layout.
#    Then: (cd backup-<STAMP>/storage && find . -type f -exec sha256sum {} + | sort -k2) > backup-<STAMP>/storage.sha256

# 3. Auth: export auth.users (id, email, created_at,
#    email_confirmed_at, last_sign_in_at) + auth.identities via the
#    Management API SQL endpoint (read-only) or the dashboard export.
#    Record: NO password hashes are exported — that is expected (§7).

# 4. Manifest: write MANIFEST.txt in the backup dir — created_utc,
#    source project/ref/org/region, Postgres version, pg_dump version,
#    per-table counts ([tables]), schema_migrations ([migrations]),
#    storage object count + bytes, auth user count, dump SHA-256,
#    storage SHA-256 list, and the L1–L4-style limitations actually
#    observed. Verify immediately: dump exists, size plausible
#    (not empty, not orders of magnitude off), opens as a valid dump.
```

**Verify the backup immediately after taking it** (a zero-byte or
truncated dump is a failed backup — say so and retake it):

```sh
sha256sum -c <(grep -E '^[0-9a-f]{64}  ' MANIFEST.txt)  # every listed file
(cd storage && sha256sum -c ../storage.sha256)          # 0 missing, 0 mismatched
# Row counts: re-query the live inventory and assert equality with [tables].
# No credential values in any artifact: grep the manifest + dump
# listing for key/DSN names before the backup leaves the host.
```

**Retention:** keep the latest backup plus at least one earlier
generation; keep at least one copy off-site / outside the primary
project (a backup stored only inside the thing it backs up is not a
backup). The script enforces 7 daily + 4 weekly (see §3.3); the
founder confirms the retention policy — pruning deletes
irreversibly, so it is a founder decision, not an operator
preference.

### 3.2 What the Nov 25 backup actually did (for the record)

Because the backup-role DSN did not exist, the Nov 25 backup used
the fallback method, read-only: schema via `pg_dump 17.12
--schema-only` as the app role through the CONNECT tunnel; data via
per-table `SELECT *` through the privileged Supabase Management API
SQL endpoint (row counts asserted equal to the live inventory at
export time); Storage via the Storage API with the service-role key;
Auth via SQL API (no hashes). The data-only `pg_dump` attempt failed
and is preserved in `pg_dump.log` (`exit=1`: `pg_dump: error: query
failed: ERROR: query would be affected by row-level security policy
for table "approvals"` — `COPY public.approvals ... TO stdout`).
That failure is the reason the backup is JSON, not `-Fc` — see §6.

### 3.3 Local / scheduled backup (tooling that exists today)

`scripts/backup-scheduled.sh` + `scripts/backup-cron.txt` implement
the daily schedule; **the cron is not installed** (installing it is
a founder step, ~30 min once — see `FR01_DRILL_PROCEDURE.md` §2).
Locally (dev DB) it runs as:

```sh
PGURL=postgresql://postgres:postgres@127.0.0.1:5432 SRC_DB=ap_invoice_dev \
  STORAGE_SOURCE=apps/storage BACKUP_ROOT=backups \
  bash scripts/backup-scheduled.sh
# Produces backups/backup-YYYYMMDD-HHMMSS/ with <db>.dump (-Fc),
# storage copy, MANIFEST.txt (dump SHA-256, sizes, [tables],
# [migrations]), storage.sha256, and the LATEST symlink; then prunes
# to 7 daily + 4 weekly.
```

The hosted cron line (from `scripts/backup-cron.txt` — founder
installs it on the pilot host; the agent never installs a cron on a
host it does not own):

```
0 2 * * * PGURL='postgresql://BACKUP_ROLE:PASSWORD@HOST:5432' SRC_DB=ap_invoice_pilot \
  STORAGE_SOURCE=/path/to/storage BACKUP_ROOT=/path/to/backups \
  /bin/bash /path/to/ap-invoice-exception-agent/scripts/backup-scheduled.sh \
  >> /var/log/ap-invoice-backup.log 2>&1
```

After the first cron run, restore the produced backup into a scratch
database with `scripts/backup-drill.sh` and record the restore time
— that time is the measured RTO. A failed run alerts the founder
the same day; a missed day doubles the RPO window — never silently
skipped. **Do not treat this file as proof a backup runs: no cron
is installed until the founder authorises it.**

## 4. Matching backup time window

DB dump + Storage copy + Auth export must come from **the same
window, paired by one timestamp** in a single backup directory. A
database from Tuesday with storage from Friday is a mismatch, not a
restore. The manifest records one `created_utc` for the whole
directory; the drill refuses a backup whose three halves do not
share it. The Auth export ages faster than the DB backup (users can
be added / roles changed between backups), so it is refreshed on the
same schedule as the drill — a week-old Auth export is usable only
if the pilot user IDs are unchanged since seeding, and the drill
record must say so.

## 5. Restoring — order, commands, verification

Restore in this order; **each step gates the next. Stop at the first
failure; do not skip verification to save time.**

### 5.0 Guards (read before any restore command)

- **Never restore into the live pilot project.** The target is a
  scratch project / scratch database named in the founder's approval
  before the restore starts. A restore into production as a
  rehearsal is prohibited.
- **Never restore into `ap_invoice_dev` or `ap_invoice_test`.**
  Local rehearsals use a fresh scratch database
  (`pf_restore_f` in §9; `ap_invoice_restore_drill` in
  `scripts/restore-drill.sh`) on the local cluster, and drop it
  afterwards.
- The helper script `scripts/rehearse-json-backup.py` refuses to
  run against any DSN whose host is not `127.0.0.1` / `localhost` /
  the local socket, and refuses target names `ap_invoice_dev`,
  `ap_invoice_test`, `postgres`, and any string containing
  `supabase.co` / `pooler`. If a guard fires, stop — do not work
  around it.
- If a restore fails part-way: stop. Do not retry blindly against
  the same target — a half-restored database is worse than no
  database. Drop the scratch target, re-create it, and restore again
  from the same backup. **Two failures → escalate to the founder
  with the log.**
- If verification fails (counts / hashes / chain / RLS): the restore
  is **not** complete. Do not re-point the app at it. Record which
  criterion failed and stop.

### 5.1 Step 1 — Refuse a corrupt backup before pg_restore

```sh
# In the backup dir: every file's SHA-256 must match MANIFEST.txt.
# The [files] section lists "<sha>  <rel>  <size> <unit>" per line;
# extract the first two fields and check them (filenames are relative
# to the backup dir, so run this from inside it).
cd backup-<STAMP>
sed -n '/^\[files\]/,/^$/p' MANIFEST.txt \
  | awk 'NF==4 && $1 ~ /^[0-9a-f]{64}$/ {print $1"  "$2}' | sha256sum -c -
# Expect: every listed file "OK". For backup-20261125: 41/41 files.
# A mismatch means: do NOT restore from it; fall back to the previous
# day's backup (within retention) and record the corrupt one (AT-R2).
```

### 5.2 Step 2 — Restore the database

**Target path (once a true `-Fc` backup exists):**

```sh
# pg_restore 17.x against the scratch target (session pooler, 5432).
# Use --no-owner --no-privileges for a hosted target (the dump was
# taken --no-owner --no-privileges); grants are re-applied in §5.3.
# pg_restore_checked (scripts/pg-tools.sh) preserves the exit code
# and also fails on a "pg_restore: error" line even if the exit
# code is 0 — never pipe pg_restore through grep -v warning.
pg_restore -d "$TARGET_DSN" --no-owner --no-privileges backup-<STAMP>/ap_invoice_pilot.dump
# Record wall-clock time per phase; this is the RTO measurement (§8).
```

**Deviation path (the Nov 25 backup — JSON, no `-Fc`):** see §6.
Locally the JSON load is:
schema (`db-public-schema.sql`, tolerating the two known PG 16
errors: `transaction_timeout` unrecognized, `public already exists`)
→ Auth stub first (`supabase/migrations/20261114130000_auth_stub.sql`
+ `20261115130001_fix_auth_uid_empty_claims.sql`, because the public
schema has FKs into `auth.users` and the backup has no auth-schema
DDL) → per-table JSON inserts with `session_replication_role =
replica` (FK order handled by disabling triggers for the load, then
re-enabling) → `setval('public.audit_events_id_seq', max(id))`.
`scripts/rehearse-json-backup.py` implements this for local
rehearsal only. **This path is not a `pg_restore` and must never be
recorded as one.**

### 5.3 Step 2b — Re-apply the app-role grants AFTER pg_restore

Provisioning the target before the restore does **not** survive it:
`pg_restore --no-owner --no-privileges` does not restore the dump's
GRANTs, so a restored database has zero table ACLs and the app role
gets `permission denied` on every query — while every superuser-only
check (counts, chain, FORCE RLS, policy count) still passes. The
local drill proved this (source dev DB app-role SELECT = true,
restored DB = false, 0 tables with ACLs).

```sh
# Hosted / scratch target: re-apply from the repo after pg_restore.
psql "$TARGET_DSN" -f scripts/db-apply-app-role-grants.sql
# Local JSON rehearsal: grants are re-applied from the backup's
# data/grants.json onto the scratch app role (see §9).
```

The hosted grant baseline (from `data/grants.json`, Nov 25) for the
app role `ap_invoice_app`: `arw` (SELECT, INSERT, UPDATE) on 18
tables, `arwd` (+ DELETE) on `exceptions`, `invoice_lines`,
`match_results`, `rU` (SELECT, USAGE) on `audit_events_id_seq`.
Verify the restored ACL matches it object by object (§5.5). Note
also that hosted `anon` / `authenticated` / `service_role` hold
`arwdDxtm` on the tables in `grants.json` (Supabase defaults) — a
local restore does **not** recreate those roles, and the hosted
grant check must cover the SECURITY DEFINER function EXECUTE revokes
separately (see §5.5).

### 5.4 Step 3 — Restore Storage, verify every file

```sh
# Re-upload the backup's storage copy into the target bucket
# 'invoice-originals', preserving <tenant>/<invoice>/<filename>.
# Then, in the restored storage copy:
(cd <restored-storage> && sha256sum -c <backup>/storage.sha256)   # 0 missing, 0 mismatched
# And per invoice: every row with a recorded storage_path must have
# its file present and its SHA-256 equal to the recorded file_sha256.
# Nov 25 expectation: 3/3 storage SHA, 2/2 linked invoices (E2E-1001, E2E-1002).
# A missing file or hash mismatch FAILS the restore.
```

### 5.5 Step 4 — RLS + grants verification (as the app role)

Run every check below in a session authenticated as the app role
(`ap_invoice_app` hosted; `pf_restore_f_app` locally). A superuser
session proves nothing here.

```sql
-- FORCE RLS on every public app table (21 tables; 20 forced —
-- schema_migrations is bookkeeping and is NOT forced, by design).
SELECT relname, relforcerowsecurity FROM pg_class
  JOIN pg_namespace ON pg_namespace.oid = pg_class.relnamespace
  WHERE nspname = 'public' AND relkind = 'r' ORDER BY 1;
-- Expect: 20 true, schema_migrations false.

-- Policy count matches the source (Nov 25: 21 policies).
SELECT count(*) FROM pg_policies WHERE schemaname = 'public';

-- Schema version matches the repo exactly (three-way check).
SELECT filename FROM public.schema_migrations ORDER BY 1;
-- Must equal BOTH the manifest's [migrations] list AND
-- supabase/migrations/ (minus the local-only auth stub
-- 20261114130000_auth_stub.sql, which hosted never has).
-- A mismatch is a reason to STOP, not to proceed.

-- Per-table row counts match the manifest's [tables] section.
SELECT 'invoices', count(*) FROM public.invoices;  -- ... all 21 tables
-- Nov 25 expectation: 714 rows total (see §2 table).

-- App-role grants: the restored relacl for the app role matches the
-- hosted baseline object by object (18× arw, 3× arwd, 1× rU sequence).
SELECT relname, relacl FROM pg_class WHERE relnamespace = 'public'::regnamespace
  AND relkind IN ('r','S') ORDER BY 1;

-- SECURITY DEFINER functions: check EXECUTE per role BY NAME.
-- REVOKE FROM PUBLIC does not remove the per-role grants Supabase
-- sets by default; revoke EXECUTE from anon and authenticated by
-- name, grant only to service_role and the app role. Check pg_proc
-- proacl / the routine grant view and record which roles hold
-- EXECUTE before calling any function closed. Call the RPC with
-- only the anon key after the revoke and require a DENIAL.
-- Repeat after every migration that touches a function or a table:
-- a later migration can restore a default grant.
```

### 5.6 Step 5 — Audit-chain integrity

```sh
# Local / rehearsal: the repo's own verify_chain over the restored rows.
python3 scripts/verify-audit-chain.py --tenant 11111111-1111-4111-8111-111111111111
# (Hosted variant of that script reads through the Management API SQL
# endpoint; the local rehearsal calls ap_invoice.services.audit_log.verify_chain
# directly on the scratch DB. Formula: hash = SHA256((prev_hash or "")
# + canonical_json(envelope)); envelope = tenant_id, actor_id,
# event_type, entity_type, entity_id, payload.)
# Expect: intact=True, checked=81/81 for the Nov 25 backup
# (82/82 for a fresh backup — the count must match the manifest).
# Append-only trigger: an UPDATE/DELETE on audit_events must raise
# ("audit_events is append-only"); as the app role the UPDATE touches
# 0 rows (no UPDATE policy — RLS fails closed before the trigger).
# Check inside a rolled-back transaction; never mutate the restored
# audit table for real.
```

### 5.7 Step 6 — Tenant-isolation smoke tests (as the app role)

With the app role and a JWT claim for each pilot user (hosted: a
real sign-in, §7; locally: the repo auth stub reads
`request.jwt.claims`, set per transaction with `set_config`):

| Probe | Expected |
|---|---|
| Approver (`6df25251-…`, tenant A) lists invoices | 24/24, audit_events 81/81 (Nov 25 counts) |
| Clerk (`fec72fec-…`, same tenant A) lists invoices | 24/24 |
| Unknown user (no membership) lists invoices | 0 |
| No JWT claim set | 0 |
| Approver inserts an invoice in tenant B (other tenant) | Rejected `42501` (RLS violation) |
| Approver inserts an invoice in own tenant (rolled-back txn) | Succeeds (proves the policy permits own-tenant writes) |
| Approver lists tenant-B vendors | 0 (the backup's only tenant-B row is 1 vendor — it must stay invisible) |

**Note on the Nov 25 data:** all 713 of 714 rows belong to tenant A
except one tenant-B vendor, so the cross-tenant invoice probe needs
a superuser-inserted probe invoice in tenant B (deleted afterwards,
invoices back to 24). Record the probe and its cleanup in the log;
a tenant-isolation check that only ever looks at one tenant proves
nothing about the other.

### 5.8 Step 7 — Pilot-work presence (not the seed)

Spot-check **named** pilot records against the pre-loss record — if
they are not present, the restore recreated the seed, not the pilot's
work: **fail, say so plainly, do not re-point the app.**

Nov 25 named records: `INV-2026-207` present, USD 342694.4200,
status `exception`, same `file_sha256`; exceptions by status
open 9 / approved 4 / rejected 2; approvals approve 4 / reject 2;
invoices by status matched 12 / exception 8 / rejected 1 / posted 3.
For a fresh backup the drill record must name the equivalent
post-seed records (uploads, decisions, postings made after seeding)
and their expected values — "the data looks right" is not evidence.

### 5.9 Step 8 — Hosted smoke test + re-point (hosted drill only)

Only after criteria 1–10 (AT-R1) all pass: temporarily re-point
Render + Netlify at the scratch project and run the hosted smoke
test in full (`docs/hosted-smoke-test.md`). This is a hosted config
change and must be named in the founder's authorization; the live
services are re-pointed back immediately afterwards. **Never
re-point before all ten pass.**

## 6. JSON-table-export vs `pg_dump -Fc` — the precise difference

**What the Nov 25 backup actually contains:** a schema-only
`pg_dump` (`db-public-schema.sql`, 39,805 bytes, 21 tables / 21
policies / 3 functions) **plus** per-table JSON exports (`data/*.json`,
714 rows over 21 tables) **plus** Storage objects + metadata **plus**
Auth identities as JSON (no password hashes) **plus** grants /
policies / RLS status as JSON. It contains **no `pg_dump -Fc` data
section at all**: there is no `.dump` file, no `COPY` data, nothing
`pg_restore` can read. The reason is recorded in the manifest (L1)
and in `pg_dump.log` (`exit=1`): `pg_dump --data-only` as the app
role fails on hosted because FORCE RLS makes `COPY` fail
(`query would be affected by row-level security policy`), and a
direct app-role session sees 0 rows without a tenant claim.

**What AT-R1 criterion 2 literally requires:** "`pg_restore`
succeeds into the scratch target." That criterion presupposes a
`pg_dump -Fc` dump. A JSON load is a different operation: it runs
`INSERT`s through a loader script (with `session_replication_role =
replica`, a sentinel password hash, and a hand-built `auth.identities`
table), it never exercises `pg_restore`, the custom-format reader,
or the dump's own integrity, and it cannot prove that a `-Fc` dump
taken from the hosted server restores. The local 9/9 rehearsal
(§9) proves the **JSON artifact** loads into plain PostgreSQL with
counts, hashes, grants, RLS behaviour, and the audit chain intact —
it does not, and cannot, satisfy criterion 2 as written.

**The exact decision needed (founder, before any drill):**

- **Option (i) — create the backup-role DSN, then take a true
  `-Fc` backup.** The founder names the holder, creates a
  dedicated read-only role with `SELECT` on all public tables,
  stores the DSN in the password manager, and the fresh backup is
  taken with `pg_dump -Fc` as that role. Criterion 2 is then
  executable literally. This is the recommended path: it removes
  the deviation instead of recording it.
- **Option (ii) — record a formal JSON-load deviation.** The drill
  record states, in writing, that the JSON-load path (proven locally
  9/9) replaces `pg_restore` for this drill, with the reason (no
  backup-role DSN; app-role `pg_dump --data-only` fails under FORCE
  RLS), the scope (criteria 1, 3–10 are still checked literally;
  criterion 2 is checked as "JSON load succeeds + all data checks
  pass"), and the founder's explicit acceptance of that substitution.
  The drill is then recorded as **"AT-R1 passed with deviation
  D-JSON-1"**, never as a clean pass.

**Do not propose weakening the criterion silently.** Counting the
JSON load as `pg_restore`, renaming the check, or passing criterion
2 on the strength of the local rehearsal would be a silent
weakening, not a pass. Either the DSN is created (option i) or the
deviation is recorded and accepted by name (option ii) — there is
no third option, and the decision is the founder's, before the
drill starts, not the operator's during it.

## 7. Auth restoration without password hashes

The backup carries **no password hashes** (manifest L2 — by design:
Auth password hashes are never exported). Identities are restored
with the **same user IDs and emails**; password sign-in is then
re-established by the procedure below. A restore that restores data
rows alone is **not** a complete recovery — memberships and audit
rows would point at nobody, and nobody could sign in.

**Pilot identities (Nov 25 backup — the same two users a fresh
backup will carry unless the pilot changes):**

| User ID | Email | Role (membership) | Approval limit |
|---|---|---|---|
| `6df25251-636e-4c9e-8671-d836b3e3d454` | abdullahshafique2019@gmail.com | approver | 500000.0000 |
| `fec72fec-b393-4bfe-b06f-9f33e3de0825` | abdullahshafique9d16363@gmail.com | ap_clerk | — (null) |

Both in tenant `11111111-1111-4111-8111-111111111111`; both identities
provider `email`, `email_verified: true`.

**Procedure (hosted drill / real recovery):**

1. **[FOUNDER]** In the Supabase dashboard of the **scratch**
   target (never the live project), create the two users with the
   Management API (`POST /auth/v1/admin/users`) or the dashboard,
   specifying the **same UUIDs** from the Auth export. The API
   accepts an explicit user ID on admin creation; verify the
   returned IDs equal the backup's IDs before proceeding — if they
   do not match, stop: memberships (`user_id`) and audit rows
   (`actor_id`) will point at nobody.
2. **[FOUNDER]** Set a **drill-time password** for each user (chosen
   by the founder, held by the founder, never written in a log or
   chat). Alternatively use the Management API password-reset /
   invite flow: generate a reset link per user and have the founder
   set the password from it. Record only that the reset was done,
   never the password or the link.
3. Re-create the `auth.identities` rows (provider `email`,
   `identity_data` with `sub` = user ID, `email`, `email_verified:
   true`) from `data/auth_identities.json`. Verify: 2 identities,
   both resolving to the restored users.
4. **[FOUNDER]** Verify the memberships resolve: each restored
   `memberships.user_id` must equal a restored `auth.users.id`
   (clerk + approver, same tenant, same roles, same approval limit).
5. **Sign-in check (criterion 8):** each pilot user signs in to the
   scratch target with the drill-time password and lists invoices /
   exceptions — they must see **only their own tenant's data**
   (§5.7). **[FOUNDER]** The approver sign-in is the MFA check (see
   below) — the clerk sign-in has no MFA step.
6. **MFA / approver check — decide in advance, not at drill time.**
   The app enforces MFA (TOTP, AAL2) at sign-in for the approver
   role. MFA factors, sessions, and refresh tokens are **not** in
   the backup and cannot be restored. The drill must state in
   advance which of these applies, and the founder must approve it:
   - **(a) Drill-time MFA enrollment [FOUNDER]:** the founder
     enrolls a TOTP factor for the drill approver identity on the
     scratch target (authenticator app, founder-held), signs in
     with password + TOTP, and the AAL2 check is verified for real.
     The factor is destroyed with the scratch target.
   - **(b) Auth-level sign-in verification with the MFA limitation
     recorded honestly:** password sign-in is verified at the Auth
     level, and the drill record states plainly that the app-level
     AAL2 step was **not** verified on the restored target and why.
     This is a recorded limitation, not a pass of the MFA check.
   Do not silently treat (b) as (a).
7. After the drill, the drill-time passwords and any enrolled MFA
   factor are destroyed with the scratch target. No drill-time
   credential is ever reused on the live project, and no live
   password is ever changed by the drill.

**Local rehearsal note:** locally there is no GoTrue. The rehearsal
applies the repo auth stub (`auth.users` + `auth.uid()` reading
`request.jwt.claims`), creates a minimal `auth.identities` table
with exactly the exported columns, and inserts the two users with
the sentinel password hash `UNRESTORABLE-NO-HASH-IN-BACKUP` — never
a real hash. Password sign-in is **N/A locally** and is recorded as
such; the rehearsal checks identity restoration (same UUIDs +
emails, identities resolve) only.

## 8. RTO measurement (and RPO)

- **RTO** is measured, not targeted: start the clock at loss
  confirmation (Phase 1.1 of the drill procedure) and stop it when
  the hosted smoke test passes on the re-pointed scratch target
  (Phase 4.2). Record wall-clock time **per phase** (provision,
  DB restore, storage, Auth, verification, smoke test,
  destroy/unpause) — the per-phase times are the evidence, not a
  single total. The provisional RTO (48 h) is replaced by the
  measured time; if the measured time exceeds the founder-set RTO,
  the plan fails — say so and propose options (more frequent
  backups, a faster restore path) for the founder to decide.
- **RPO** is measured as the loss window: time between the newest
  verified backup and the loss, with the lost work named (invoice
  numbers / decisions / postings). Daily dumps mean up to a day of
  loss. With no schedule installed the RPO is already breached in
  practice — record that honestly.
- **Local figures are not hosted figures.** The local rehearsal
  restores 714 rows in ~20 s on this VM (PG 16.15) — that describes
  the data, not the hosted operation. A hosted restore is dominated
  by provisioning, Auth procedure, sign-ins, and human decision
  time (2–4 h window for the drill, see `FR01_DRILL_PROCEDURE.md`),
  not by dump size. Never quote the local 20 s as the RTO.

## 9. Local rehearsal — what it proves and what it does not

The rehearsal is run with `scripts/rehearse-json-backup.py`
(usage below). It restores the Nov 25 JSON backup into a fresh
scratch database `pf_restore_f` on the local cluster, runs the
runbook's verification steps (§5.1, §5.4–§5.7), records a JSON +
log evidence file under
`~/workspace/release2-exec-logs/master-mission/stream-f-backup/`,
and drops the scratch database + scratch role + scratch storage
copy at the end.

```sh
# Prerequisites: local cluster up (bash scripts/db-start.sh exits 0);
# .env symlinked into the worktree (AGENTS.md lesson: without it the
# API suite re-points the cluster-wide app role password).
# Run from the worktree root:
~/workspace/ap-invoice-exception-agent/apps/api/.venv/bin/python \
  scripts/rehearse-json-backup.py \
  --backup ~/workspace/payablefix-backup-recovery/backup-20261125 \
  --out ~/workspace/release2-exec-logs/master-mission/stream-f-backup/rehearsal-20261128
# Exit 0 only when every check passes. The script refuses any
# non-local DSN / hosted-looking target (see §5.0 guards).
```

**Honest label (print it in the log and the report):** the rehearsal
validates procedure mechanics against a **STALE artifact** (9
migrations, audit 81, revoked_tokens 0 — live is 13 / 82 / 1). It
is **NOT** a hosted drill and proves nothing about the hosted
restore path: no GoTrue, no Storage service, no `pg_restore` (the
backup has no `-Fc` section), no re-point, no hosted smoke test.
Prior local evidence on the same artifact (2026-11-27/28,
`~/workspace/release2-exec-logs/recovery-alternatives/`):
restore 20.09 s, checks 0.59 s, **9/9 checks PASS** (schema,
file integrity, Auth identity, RLS, app-role permissions, tenant
isolation, audit chain 81/81, pilot-work preservation, measured
local duration) — with the same honest limits (password sign-in
N/A, MFA/sessions untestable, `auth.uid()` is the repo stub not
hosted GoTrue, `anon`/`authenticated`/`service_role` not recreated
locally). The rehearsal in §9 re-runs that evidence against the
same artifact with the runbook's own script; it does not re-audit
already-verified work as if it were new.

**Scratch destruction + evidence recording:** the rehearsal drops
`pf_restore_f`, drops role `pf_restore_f_app`, removes the scratch
storage copy, and leaves only the evidence files (JSON + log) in
the stream-F evidence dir. The evidence records: date, backup used
(exact dir + manifest SHA-256), target, restore time per phase,
per-check pass/fail with output, PostgreSQL version, and the
stale-artifact caveat. Nothing else is kept.

## 10. Failure procedures

| Failure | Procedure |
|---|---|
| Backup job fails / does not run | Alert the founder the same day; do NOT silently skip a day. Investigate from the cron log; never "fix" it by taking a backup from the live project by hand without recording it. |
| Dump is corrupt / SHA mismatch | Do not attempt a restore from it. Fall back to the previous day's backup (within retention) and record the corrupt one; investigate before the next scheduled run. |
| Restore fails part-way | Stop. Drop the scratch target, re-create it, restore again from the same backup. Two failures → escalate to the founder with the log. |
| Verification fails (counts / hashes / chain / RLS) | The restore is NOT complete. Do not re-point the app. Record which criterion failed and stop. |
| Data is lost and no backup exists | Tell the founder immediately. Do not attempt a restore, a re-seed, or a "fix" on your own. Preserve what remains: pause the API, keep the logs, do not delete the project. The founder decides: re-seed (pilot work lost — say so plainly) or wait. Record the loss and the decision. |
| Backup credentials are exposed / lost | Treat as a security incident: tell the founder immediately, rotate the credentials, assume any backup taken with them is compromised until proven otherwise. |
| Storage bucket definition missing (Nov 25 L4 gap) | Re-create the `invoice-originals` bucket (private, immutable, no overwrite/delete policy for app roles) from the repo / dashboard definition before restoring objects; verify the bucket policy matches the source. The bucket definition is not in the backup — do not assume it. |

## 11. What this runbook does NOT do

It does not close FR-01, does not weaken any AT-R1 criterion, does
not authorize a pause, a backup, a project creation, a re-point, or
any spend. It does not recommend deleting anything. Execution of
the hosted drill needs the founder decisions in
`FR01_DRILL_PROCEDURE.md` §1, each named in advance, and a fresh
backup first. Until the hosted drill passes all ten AT-R1 criteria
on a founder-approved scratch target, the correct status is
**"backup exists, restore untested (hosted)"** — never "DR ready".

## Appendix — file map

| File | Purpose |
|---|---|
| `scripts/backup-scheduled.sh` | Daily backup (pg_dump -Fc + storage + manifest + 7+4 pruning) |
| `scripts/backup-cron.txt` | Cron line + env for the pilot host (founder installs) |
| `scripts/backup-drill.sh` | Local backup + restore drill from the dev DB |
| `scripts/restore-drill.sh` | Restore a backup dir into a local scratch DB + verify |
| `scripts/rehearse-json-backup.py` | **New (Stream F):** restore the Nov 25 JSON backup into `pf_restore_f` + runbook verification, local only, guarded |
| `scripts/verify-audit-chain.py` | Audit-chain verification (hosted via Management API SQL endpoint; local via `verify_chain`) |
| `scripts/verify_restored_rls.py`, `scripts/verify_restored_documents.py` | RLS-as-app-role + document SHA checks used by `restore-drill.sh` |
| `scripts/db-apply-app-role-grants.sql` | Grants-only re-apply after `pg_restore` (no password, no role creation) |
| `scripts/pg-tools.sh` | Version-safe `pg_dump` / `pg_restore` / `psql` resolution + `pg_restore_checked` |
| `docs/recovery/RECOVERY_SPEC.md`, `RESTORE_VERIFICATION.md`, `RECOVERY_ACCEPTANCE_TESTS.md`, `HOSTED_RECOVERY_PROPOSAL.md` | Spec, criteria, acceptance tests, hosted proposal |
| `docs/operations/FR01_DRILL_PROCEDURE.md` | **New (Stream F):** the hosted drill procedure (Option A) — DO NOT EXECUTE without founder authorization |
