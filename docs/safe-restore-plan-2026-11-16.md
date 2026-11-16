# Safe restore plan — PayableFix pilot (2026-11-16)

For the first restore drill, and every one after it. The restore
target is always a **separate scratch project** — never the pilot
project `ap-invoice-pilot`.

## What a `pg_dump -Fc` backup actually contains

The backup is a custom-format dump of the whole `postgres`
database, taken with `pg_dump`. Know exactly what is and is
not in it before you restore it:

**In the dump:** every table in the `public` schema with its
data (invoices, vendors, POs, GRNs, contracts, exceptions,
approvals, ERP postings, audit events, memberships); the RLS
policies on those tables; the `FORCE ROW LEVEL SECURITY`
settings; the grants (including the 66 grants to
`ap_invoice_app`); the functions and triggers (including the
audit append-only trigger); the `schema_migrations` table;
the Supabase-managed schemas (`auth`, `storage`, `realtime`,
`vault`, `extensions`) with their objects and data.

**NOT in the dump:** database roles. `pg_dump` dumps one
database, not roles — the custom role `ap_invoice_app` is
not in the file. (Roles need `pg_dumpall --roles-only`,
which Supabase does not support for this project.) The
uploaded invoice **file bytes** are also not in it — the
database only stores their paths and SHA-256 hashes; the
bytes live in the Storage bucket and are backed up by
downloading them (first-backup guide, step 3).

Those two gaps shape the whole plan below. A restore that
ignores them looks successful and is not.

## Before the restore — prepare the scratch project

The scratch project is a fresh Supabase project. It already
has its own `auth`, `storage` and other managed schemas, and
it does **not** have the `ap_invoice_app` role. Two steps
from the agent (via the Management API) before you run
`pg_restore`:

1. **Pre-create the app role.** Run in the scratch project's
   SQL editor (or ask the agent to run it through the
   Management API):

   ```sql
   CREATE ROLE ap_invoice_app WITH NOLOGIN;
   GRANT ap_invoice_app TO postgres;
   ```

   Why: the dump contains 66 grants to `ap_invoice_app` and
   RLS policies that name it. If the role does not exist when
   the restore runs, every one of those grants fails with
   `role "ap_invoice_app" does not exist`, and the policies
   that name it fail too. `NOLOGIN` is deliberate — nothing
   signs in as this role in the scratch project; it exists
   only so the grants and policies restore. The `GRANT ...
   TO postgres` lets the verification probe (`SET ROLE`) run.
   The role's real password is not in the dump and is not
   needed here.

2. **Note the scratch project's ref** (from its dashboard
   URL). The agent needs it for verification.

## The restore command

From the same folder as the dump file, using the **Session
pooler** (port 5432 — never the Transaction pooler on port
6543, which cannot run `pg_dump`/`pg_restore`). Save the
complete output to a log file; the log is part of the drill.

```bash
pg_restore -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W payablefix-pilot-2026-11-16.dump > restore.log 2>&1
```

(Windows PowerShell: use the full path to
`pg_restore.exe`, e.g.
`& "C:\Program Files\PostgreSQL\17\bin\pg_restore.exe" ...`
with the same arguments.)

Start a timer when it runs and stop it when it finishes —
that is the measured restore time.

## Reading the restore log — no error is "harmless" by default

Every error line in `restore.log` must be classified. Do
not skip this step, and do not call the restore good until
every line is accounted for.

**Expected — Supabase-managed objects that already exist
in the fresh project.** These are the only errors that may
be set aside, and only when they match these patterns
exactly:

- `ERROR: schema "auth" already exists` (and the same for
  `storage`, `realtime`, `vault`, `extensions`, `pgbouncer`,
  `graphql`, `supabase_functions`)
- `ERROR: type/relation/function ... already exists` where
  the object is inside one of those managed schemas
- `ERROR: extension "..." already exists`

**Must be investigated — anything else, including:**

- Any error mentioning `public.` (a table, policy, function,
  trigger or grant in the pilot's own schema)
- Any error mentioning `ap_invoice_app` (a grant or policy
  that failed — usually means the role was not pre-created)
- Any `COPY failed` / `violates foreign key` line (a data
  row that did not restore — see the known gaps below)
- Any `permission denied` line
- Any error on `schema_migrations`, `audit_events`, or the
  audit trigger

If any line falls in the investigate list, stop: send the
agent the log lines (or the whole `restore.log`) and do not
treat the restore as verified until each one is explained.

## Known gaps — expect these, verify them, do not assume them

1. **Memberships (2 rows).** The membership rows point at
   the two pilot users' Auth IDs, and those users do not
   exist in the scratch project — Auth users are
   Supabase-managed identities, not backup data, and they
   cannot be recreated with the same IDs. Expect the
   membership `COPY` to fail on the foreign key. The
   recovery path is: re-create the two users in the scratch
   project (dashboard or Admin API) and re-apply the
   membership SQL. The restored copy is still a valid
   verification of the business data without them — but the
   membership count must be reported as 0-with-a-reason,
   not silently ignored.
2. **Storage objects (1 row).** The dump carries the
   `storage.objects` metadata row, not the file. Verify the
   file itself separately: the SHA-256 of the downloaded
   file must match the `file_sha256` stored for invoice
   E2E-1001 in the restored database.
3. **The app role's password.** Not in the dump. The
   scratch role is `NOLOGIN` by design; no application
   connects to the scratch project.

## Verification on the scratch project (agent)

After the restore, the agent verifies without touching the
pilot. All of these must pass:

- **Counts** — every table matches the pilot count taken
  just before the drill (right now: 23 invoices, 72 audit
  events, 14 exceptions, 21 vendors, 2 postings, 66 grants
  to the app role, 21 policies, FORCE RLS on 20 tables,
  6 migrations). Memberships are the known exception above.
- **Audit chain** —
  `verify-audit-chain.py --project-ref <scratch-ref>` must
  print `AUDIT VERIFICATION: PASS`.
- **RLS probe** — as `ap_invoice_app` with a pilot member's
  JWT claims: the pilot tenant's rows are visible, the
  other tenant's rows are not; with no claims: 0 rows.
- **Policies and grants** — 21 policies present, 66 grants
  to the app role present, FORCE RLS on 20 tables.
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
