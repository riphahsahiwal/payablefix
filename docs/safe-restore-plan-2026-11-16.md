# Safe restore plan — PayableFix pilot (2026-11-16, reconciled with Supabase's official CLI guidance)

For the first restore drill, and every one after it. The restore
target is always a **separate scratch project** — never the pilot
project `ap-invoice-pilot`.

## Reconciliation with Supabase's official guidance

The plan below follows the Supabase CLI reference for
`supabase db dump` (read 2026-11-16) and the official
backup-and-restore guide. Three points from the official
guidance changed this plan:

1. **Managed schemas are excluded, not restored.**
   The CLI "runs `pg_dump` in a container with additional
   flags to exclude Supabase managed schemas. The ignored
   schemas include auth, storage, and those created by
   extensions." The previous version of this plan took a
   full-database dump and treated the managed-schema errors
   as "expected". That was wrong in approach even when the
   errors were harmless: the official method never dumps
   those schemas at all. The backup command is now
   `--schema=public` (which implicitly skips every managed
   schema), so the restore never sees them.
2. **Schema, data and roles are three separate steps.**
   "The default dump does not contain any data or custom
   roles. To dump those contents explicitly, specify either
   the `--data-only` and `--role-only` flag." Our plan
   mirrors that split: the schema and the roles come from
   the project's own migration files (applied to the scratch
   project by the agent), and the backup file carries the
   data. A backup is not a clone — it is the data, and the
   schema is the code that already defines it.
3. **Privileges in the target come from default privileges.**
   The CLI reference warns: "When restoring to a new
   project, tables inherit ALL privileges from default
   privileges in the target database." That explains a
   finding from the pilot: the `anon` and `authenticated`
   roles hold broad grants on all 21 public tables, in the
   pilot and in any fresh project alike. Those grants are
   the Supabase default, not a restore defect — the RLS
   policies are what restrict them, and the verification
   below checks the policies and the RLS probe, not the
   grant list alone. (The reference's suggested
   `ALTER DEFAULT PRIVILEGES ... REVOKE` applies when
   restoring a *schema* dump whose privileges you want to
   preserve; our schema comes from the migrations, so no
   revoke step is needed — but if the scratch project's
   grants ever differ from the pilot's, that is a finding,
   not a footnote.)

The official backup-and-restore guide also confirms the
storage split: files are migrated separately from the
database — a database backup never contains file bytes.

## What the backup archive contains

The backup is a custom-format dump taken with
`pg_dump --format=custom --schema=public --no-owner --no-acl`
(see the first-backup guide). Confirm from
`pg_restore --list` that the archive holds **only**
`public`-schema objects:

**In the archive:** the 21 `public` tables with their data
(invoices, vendors, POs, GRNs, contracts, exceptions,
approvals, ERP postings, audit events, memberships); the RLS
policies on those tables; the `FORCE ROW LEVEL SECURITY`
settings; the functions and triggers (including the audit
append-only trigger); the `schema_migrations` table with
its 6 rows.

**NOT in the archive:** Auth users (`auth.users` — the
managed `auth` schema is excluded); any managed schema
(`auth`, `storage`, `realtime`, `extensions`, `vault`,
`graphql`, `pgbouncer`, and the rest); the custom role
`ap_invoice_app` (a `pg_dump` never dumps roles); the
uploaded invoice **file bytes** (the database stores only
their paths and SHA-256 hashes — the bytes are backed up
by downloading them).

If the archive was taken with the old full-database command
instead, it **does** contain the managed schemas and the
Auth users. That archive is still usable — see the fallback
in "The restore command" below — but it must be restored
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

## The restore command

Restore **data only** into the prepared scratch project,
through the **Session pooler** (port 5432 — never the
Transaction pooler on port 6543). Save the complete output
to a log file; the log is part of the drill.

```bash
pg_restore -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl --exclude-table-data=public.schema_migrations payablefix-pilot-2026-11-16.dump > restore.log 2>&1
```

(Windows PowerShell: the full path to `pg_restore.exe`,
e.g. `& "C:\Program Files\PostgreSQL\17\bin\pg_restore.exe"`
with the same arguments.)

Why each flag: `--data-only` — the schema already exists
from the migrations; `--no-owner --no-acl` — no ownership
or privilege statements from the archive are applied;
`--exclude-table-data=public.schema_migrations` — those 6
rows already exist from the migration apply, and copying
them would conflict.

**Fallback — if the archive is a full-database dump**
(taken with the old guide's command): add the schema
filter so only the pilot's own schema is restored:

```bash
pg_restore -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl -n public --exclude-table-data=public.schema_migrations payablefix-pilot-2026-11-16.dump > restore.log 2>&1
```

Start a timer when it runs and stop it when it finishes —
that is the measured restore time.

## Reading the restore log — no error is "harmless" by default

`pg_restore` does **not** stop on errors. It logs each
failure, keeps going, and ends with a line like
`pg_restore: warning: errors ignored on restore: N`. A
restore that "finished" proves nothing on its own. Every
error line in `restore.log` must be classified, and the
restore is not verified until every line is accounted for.

**Expected — exactly one kind, and only in that form:**

- `ERROR: insert or update on table "memberships" violates
  foreign key constraint` (the 2 membership rows — see
  "Known gaps" below). Any other foreign-key error is not
  expected.

**Must be investigated — anything else, including:**

- Any error mentioning a `public.` table other than
  `memberships` (a data row that did not restore)
- Any error mentioning `auth`, `storage`, `realtime` or
  any other managed schema (means the wrong archive or the
  wrong flags were used — stop and re-check)
- Any error mentioning `ap_invoice_app` (a grant or policy
  problem)
- Any `permission denied` line
- Any error on `audit_events` or the audit trigger
- A non-zero "errors ignored" count that is not fully
  explained by the membership lines

If any line falls in the investigate list, stop: send the
agent the log lines (or the whole `restore.log`) and do not
treat the restore as verified until each one is explained.

## Known gaps — expect these, verify them, do not assume them

1. **Memberships (2 rows).** The membership rows point at
   the two pilot users' Auth IDs, and those users do not
   exist in the scratch project — Auth users are
   Supabase-managed identities, not backup data, and they
   cannot be recreated with the same IDs. Expect those 2
   `COPY` failures on the foreign key. The recovery path
   is: re-create the two users in the scratch project
   (dashboard or Admin API) and re-apply the membership
   SQL. The restored copy is still a valid verification of
   the business data without them — but the membership
   count must be reported as 0-with-a-reason, not silently
   ignored.
2. **Storage objects.** The `storage.objects` metadata row
   is not in the archive (the `storage` schema is excluded
   by design) and the file bytes are not in the database at
   all. Verify the file separately: the SHA-256 of the
   downloaded file must match the `file_sha256` stored for
   invoice E2E-1001 in the restored database.
3. **The app role's password.** Not in the archive. The
   scratch role has no password by design; no application
   connects to the scratch project.

## Verification on the scratch project (agent)

After the restore, the agent verifies without touching the
pilot. All of these must pass:

- **Counts** — every table matches the pilot count taken
  just before the drill (right now: 23 invoices, 72 audit
  events, 14 exceptions, 21 vendors, 2 postings, 6
  migrations). Memberships are the known exception above.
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
  the restored database's `file_sha256`.

## After the drill

Delete the scratch project in the dashboard once
verification passes. Keep the backup file, the downloaded
invoice files, and the `restore.log`. Record in
`docs/PROGRESS.md`: the date, the scratch ref, the restore
time, the counts compared, the audit-chain result, and every
restore-log error and how it was classified.

A restore is verified only when the counts match, the chain
passes, the RLS probe passes, the file hash matches, and
every log error is classified. Anything less is not a
restore — it is an untested backup.
