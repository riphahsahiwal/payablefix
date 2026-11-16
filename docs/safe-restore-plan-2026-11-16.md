# Safe restore plan — PayableFix pilot (2026-11-16, corrected v3)

> **DEFERRED BY FOUNDER — 2026-11-16 ~23:07 PKT.** The
> founder decided not to perform the manual database
> backup or the restore drill at this stage, and explicitly
> accepts the risk of losing the current synthetic pilot
> data. Backup and restore are **deferred, not completed**
> — do not present them as done, and do not claim backup or
> recovery readiness. This plan is retained unchanged for
> when he asks for it. Do not keep requesting dump files,
> PostgreSQL installations, or scratch Supabase projects
> for it.

For the first restore drill, and every one after it. The restore
target is always a **separate scratch project** — never the pilot
project `ap-invoice-pilot`.

This version corrects the previous plan on seven points
(founder review, 2026-11-16 evening). The corrections are
marked **[CORRECTED]** where they change an earlier
instruction.

## Reconciliation with Supabase's official guidance

The plan follows the Supabase CLI reference for
`supabase db dump` (read 2026-11-16) and the official
backup-and-restore guide:

1. **Managed schemas are excluded, not restored.** The CLI
   "runs `pg_dump` in a container with additional flags to
   exclude Supabase managed schemas. The ignored schemas
   include auth, storage, and those created by extensions."
   The backup is `--schema=public`, so the restore never
   sees the managed schemas.
2. **Schema, data and roles are three separate steps.**
   "The default dump does not contain any data or custom
   roles. To dump those contents explicitly, specify either
   the `--data-only` and `--role-only` flag." Our plan
   mirrors that split: the migrations carry schema, roles,
   grants and policies into the scratch project; the backup
   files carry data.
3. **Privileges in the target come from default privileges.**
   The CLI reference warns: "When restoring to a new
   project, tables inherit ALL privileges from default
   privileges in the target database." That explains the
   broad `anon`/`authenticated` grants found on the pilot —
   they are the Supabase default in both projects, not a
   restore defect. The RLS policies are what restrict them,
   and the verification below checks the policies and the
   RLS probe, not the grant list alone.

The official backup-and-restore guide also confirms the
storage split: files are migrated separately from the
database — a database backup never contains file bytes.

## What the backup archives contain [CORRECTED]

There are **two** backup files. Both are custom-format
(`-Fc`) archives. **[CORRECTED]** A custom-format archive
made with `--schema=public` contains **both the schema
definitions and the data** for the public schema — the
table definitions, the policies, the functions, the
triggers, and the rows. The drill restores **data only**
from it, because the schema already exists in the scratch
project from the migrations. The archive is not
"data-only"; the *restore* selects data only.

**File 1 — the main backup** (`payablefix-pilot-2026-11-16.dump`),
taken with `pg_dump --format=custom --schema=public
--no-owner --no-acl`:

- **In it:** the 21 `public` tables with their definitions
  and their data (invoices, vendors, POs, GRNs, contracts,
  exceptions, approvals, ERP postings, audit events,
  memberships); the RLS policies; the `FORCE ROW LEVEL
  SECURITY` settings; the functions and triggers
  (including the audit append-only trigger); the
  `schema_migrations` table with its 6 rows.
- **Not in it:** Auth users (`auth.users` — the managed
  `auth` schema is excluded); any managed schema (`auth`,
  `storage`, `realtime`, `extensions`, `vault`, `graphql`,
  `pgbouncer`, and the rest); the custom role
  `ap_invoice_app` (a `pg_dump` never dumps roles); the
  uploaded invoice **file bytes** (the database stores only
  their paths and SHA-256 hashes).

**File 2 — the Auth backup** (`payablefix-auth-2026-11-16.dump`),
taken with `pg_dump --format=custom --data-only
--no-owner --no-acl -t auth.users -t auth.identities`:

- **In it:** the data rows of exactly two tables —
  `auth.users` (the two pilot users, with their UUIDs,
  emails and password hashes) and `auth.identities` (the
  email-provider identity rows that make password sign-in
  work). Nothing else.
- **Not in it:** any other `auth` table (sessions and
  refresh tokens are transient and are not backed up),
  any managed schema object, any role.

**Treat File 2 as a secret.** It contains password hashes.
Keep it with the backup, never send it anywhere except to
the agent for this drill, never commit it, and delete it
once the drill is verified if you do not want to keep it.

If File 1 was taken with the old full-database command
instead, it **does** contain the managed schemas and the
Auth users. That archive is still usable — see the fallback
in "The restore commands" below — but it must be restored
with the schema filter, never blindly.

## Before the restore — prepare the scratch project

The scratch project is a fresh Supabase project. The agent
prepares it (via the Management API) **before** the restore
runs. Send the agent the scratch project's ref first and
wait for confirmation.

1. **Apply the 6 hosted migrations.** The agent applies the
   same migration files that built the pilot
   (`20261114120000_v1_core_schema`,
   `20261114130001_tenant_settings`,
   `20261114130002_fix_memberships_rls`,
   `20261114130003_explanation_source`,
   `20261115130000_force_rls_app_role`,
   `20261115130001_fix_auth_uid_empty_claims`) — the auth
   stub is skipped, exactly as on the pilot. This creates
   the tables, the RLS policies, FORCE RLS, the grants, the
   functions and triggers, and the `ap_invoice_app` role.
   It is the schema-and-roles step the official guidance
   treats as separate from the data.
2. **Grant the probe role.**
   `GRANT ap_invoice_app TO postgres;` — this lets the
   verification probe (`SET ROLE`) run. The role needs no
   password in the scratch project; nothing signs in as it.

## The restore commands [CORRECTED]

All restores run through the **Session pooler** (port 5432
— never the Transaction pooler on port 6543). Save the
complete output of each restore to its own log file; the
logs are part of the drill. Start a timer at the first
restore and stop it at the last — that is the measured
restore time.

### Step A — restore the Auth users first

The Auth data must land **before** the public data, because
the membership rows in the public schema point at the Auth
users. Restoring the Auth file first means the memberships
restore succeeds — no foreign-key operation is made to
fail on purpose.

```bash
pg_restore -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl payablefix-auth-2026-11-16.dump > restore-auth.log 2>&1
```

This file contains only the two Auth tables, so no list
selection is needed for it.

### Step B — select the entries to restore from the main archive [CORRECTED]

**[CORRECTED]** `pg_restore` in PostgreSQL 17 does **not**
have an `--exclude-table-data` option — that flag belongs
to `pg_dump`, not `pg_restore` (verified against the
PostgreSQL 17 `pg_restore` manual). The previous plan's
`--exclude-table-data=public.schema_migrations` would have
failed. The supported method is the archive's own table of
contents: list it, remove the one line you do not want, and
restore with `-L`.

The one exclusion is the `schema_migrations` **data**: those
6 rows already exist in the scratch project from the
migration apply, and inserting them again would conflict.
Every other line stays — the list is the written record of
exactly what is restored and what is not.

**Windows (PowerShell):**

```powershell
pg_restore --list payablefix-pilot-2026-11-16.dump > full-list.txt
findstr /V /L /C:"TABLE DATA public schema_migrations" full-list.txt > restore-list.txt
```

**macOS / Linux:**

```bash
pg_restore --list payablefix-pilot-2026-11-16.dump > full-list.txt
grep -v "TABLE DATA public schema_migrations" full-list.txt > restore-list.txt
```

Check `restore-list.txt` before using it: it must be the
full list minus exactly one line (the `TABLE DATA public
schema_migrations` entry). If any other line is missing,
stop and re-do the selection — do not restore from a list
you have not read. (`pg_restore` applies the list in its
own dependency order, not the order of the lines, so the
file order does not matter.)

### Step C — restore the public data with the list

```bash
pg_restore -L restore-list.txt -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl payablefix-pilot-2026-11-16.dump > restore.log 2>&1
```

(Windows PowerShell: the full path to `pg_restore.exe`,
e.g. `& "C:\Program Files\PostgreSQL\17\bin\pg_restore.exe"`
with the same arguments.)

Why each flag: `-L restore-list.txt` — restore only the
listed archive entries, which is the full archive minus
the `schema_migrations` data; `--data-only` — the schema
already exists from the migrations; `--no-owner --no-acl`
— no ownership or privilege statements from the archive
are applied.

**Fallback — if File 1 is a full-database dump** (taken
with the old guide's command): add the schema filter
`-n public` to the Step C command, so only the pilot's own
schema is restored and the managed schemas in the archive
are skipped. Do not restore a full-database archive
without that filter.

## Reading the restore logs — no error is "harmless" by default

`pg_restore` does **not** stop on errors. It logs each
failure, keeps going, and ends with a line like
`pg_restore: warning: errors ignored on restore: N`. A
restore that "finished" proves nothing on its own. Every
error line in **both** logs (`restore-auth.log` and
`restore.log`) must be classified, and the restore is not
verified until every line is accounted for.

**Expected — none.** With the Auth data restored first and
the `schema_migrations` data excluded by the list, a clean
restore has **zero** errors and the final line reads
`errors ignored on restore: 0`. Any error at all is
unexpected until investigated.

**Must be investigated — anything in either log, including:**

- Any error mentioning `auth.users` or `auth.identities`
  (the Auth restore failed — the access records are at
  stake; see "Auth and membership recovery" below)
- Any error mentioning a `public.` table (a data row that
  did not restore)
- Any `violates foreign key` line (with the Auth restore
  done first, there should be none)
- Any error mentioning a managed schema (`auth`,
  `storage`, `realtime`, …) in the main restore (means the
  wrong archive or the wrong flags — stop and re-check)
- Any error mentioning `ap_invoice_app`
- Any `permission denied` line
- Any error on `audit_events` or the audit trigger
- Any "errors ignored" count above 0

If any line needs investigation, stop: send the agent the
log lines (or the whole log files) and do not treat the
restore as verified until each one is explained.

## Auth and membership recovery [CORRECTED]

**[CORRECTED]** The previous plan accepted the memberships
as a "known gap" (0 rows, with a reason). That is not
recovery. Recovery is complete only when the access records
are actually there. The procedure is:

1. **Restore the Auth file first** (Step A above). The two
   users come back with their original UUIDs, emails and
   password hashes, and their `auth.identities` rows come
   back with them, so password sign-in works.
2. **Restore the public data** (Step C above). The
   membership rows now find their Auth users, so the
   `COPY` succeeds and the memberships land with their
   original user IDs.
3. **Verify the access records** (agent, in the scratch
   project): `auth.users` holds exactly the 2 pilot users
   with the pilot's emails and UUIDs; `memberships` holds
   exactly 2 rows with the pilot's roles and the PKR
   500,000 approver limit; and a password sign-in as each
   user against the scratch project's Auth succeeds (the
   agent tests this with the password-grant flow, using the
   password the founder set — the value is never written
   in any document).

**If the Auth restore fails** (for example, the scratch
project's Auth schema refuses the rows), the fallback is:
re-create the two users in the scratch project via the
Admin API (they get new UUIDs) and re-apply the membership
SQL with the new user IDs, mapping old UUID → new UUID.
The users can then sign in and hold their roles — but the
membership user IDs differ from the pilot's, and the audit
events still name the old UUIDs. That outcome is reported
as **PARTIAL recovery**, with the remapping written down.
It is **not** called complete, and the pilot stays closed
until the full Auth restore is understood or the founder
accepts the partial result explicitly.

## Verification on the scratch project (agent)

After the restore, the agent verifies without touching the
pilot. **All** of these must pass — recovery is complete
only when every one does:

- **Counts** — every table matches the pilot count taken
  just before the drill (right now: 23 invoices, 72 audit
  events, 14 exceptions, 21 vendors, 2 postings, 6
  migrations, **2 memberships**).
- **Audit chain** —
  `verify-audit-chain.py --project-ref <scratch-ref>` must
  print `AUDIT VERIFICATION: PASS`.
- **RLS probe** — as `ap_invoice_app` with a pilot member's
  JWT claims: the pilot tenant's rows are visible, the
  other tenant's rows are not; with no claims: 0 rows.
- **Policies and grants** — 21 policies present, FORCE RLS
  on 20 tables, the 66 grants to the app role present. The
  broad `anon`/`authenticated` grants are expected in both
  projects (default privileges — see the reconciliation
  note above) and are not a defect; the RLS probe is the
  test that matters.
- **Storage file** — the downloaded file's SHA-256 matches
  the restored database's `file_sha256` for invoice
  E2E-1001.
- **Auth and memberships** — exactly 2 users in scratch
  `auth.users` with the pilot's emails and UUIDs, exactly
  2 memberships with the pilot's roles and limit, and a
  password sign-in succeeds for each user against the
  scratch project's Auth.
- **Logs** — both restore logs reviewed in full, every
  error line classified, final "errors ignored" count 0.

## After the drill

Delete the scratch project in the dashboard once
verification passes. Keep the backup files, the downloaded
invoice files, and both restore logs. Record in
`docs/PROGRESS.md`: the date, the scratch ref, the restore
time, the counts compared, the audit-chain result, the
Auth/membership verification, the file hash, and every
restore-log error and how it was classified.

A restore is verified only when the counts match, the chain
passes, the RLS probe passes, the file hash matches, the
Auth users and memberships are present and can sign in, and
every log error is classified. Anything less is not a
restore — it is an untested backup.
