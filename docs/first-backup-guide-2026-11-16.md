# First manual backup — PayableFix pilot (2026-11-16)

> **DEFERRED BY FOUNDER — 2026-11-16 ~23:07 PKT.** The
> founder decided not to perform the manual database
> backup or the restore drill at this stage, and explicitly
> accepts the risk of losing the current synthetic pilot
> data. Backup and restore are **deferred, not completed**
> — do not present them as done, and do not claim backup or
> recovery readiness. This guide is retained unchanged for
> when he asks for it. Do not keep requesting dump files,
> PostgreSQL installations, or scratch Supabase projects
> for it.

Your first backup of the live pilot. About 15 minutes.
Do the database and the files in the same sitting, and keep
them together — a database copy without its files is not a
restore.

There is no automatic backup on the free plan. Until this
first manual backup exists, the pilot has no recovery at all.

**Corrected 2026-11-16 evening:** the pilot database runs
PostgreSQL **17**, so the tools must be version **17 or
newer** (version 16 cannot back up a version-17 server).
The backup and restore commands now use the Supabase
**Session pooler** as the primary connection — it is the
connection already proven working for this project.

## Before you start

You need: the Supabase dashboard open on project
`ap-invoice-pilot`, and a terminal on your computer.

**One password step first.** The database password was
rotated this morning and only the agent holds the new one,
so the password you used before will not work. Reset it
in the dashboard — it takes 30 seconds:

1. In the Supabase dashboard, open project `ap-invoice-pilot`.
2. Go to **Database** (left menu) and find **Reset database
   password**.
3. Choose a new password and save it. **Do not send it in
   chat.** You will type it when the backup command asks
   for it, and nothing else needs it.

## Step 1 — Install the backup tools (version 17 or newer)

Pick your computer's section. You only need the small
command-line tools, not a database server. After installing,
check the version — it must print **17 or newer**. If it
prints 16, the backup will fail, so stop and fix the
install first.

### Windows

Download the **PostgreSQL 17** installer from
postgresql.org/download/windows/ and run it. On the
components screen, tick **Command Line Tools** (you can
untick the server and the other extras). Note the install
folder — it is normally
`C:\Program Files\PostgreSQL\17`.

Then open **PowerShell** and check it works:

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_dump.exe" --version
```

It should print `pg_dump (PostgreSQL) 17.x`. If the path is
different on your machine, use your install folder instead.

### macOS

In **Terminal**:

```bash
brew install libpq
```

Then check it:

```bash
/opt/homebrew/opt/libpq/bin/pg_dump --version
```

(If you use an Intel Mac, the path is
`/usr/local/opt/libpq/bin/pg_dump` instead.) Homebrew's
`libpq` tracks the current PostgreSQL release, so it will
be 17 or newer — but check the printed number anyway.

### Linux (Ubuntu / Debian)

Ubuntu 24.04's built-in packages only offer version 16,
which is too old for this server. Add the official
PostgreSQL repository first, then install version 17:

```bash
sudo apt install -y postgresql-common
sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh
sudo apt update
sudo apt install -y postgresql-client-17
pg_dump --version
```

It should print `pg_dump (PostgreSQL) 17.x`.

## Step 2 — Take the database backup (two files)

There are two backup files. Run both commands. Each backs
up through the Supabase **Session pooler** (port 5432 —
never the Transaction pooler on port 6543, which cannot run
backups) and will ask for the password you just set in the
dashboard — type it when prompted. The password never
appears in the command or in your history.

**File 1 — the main backup.** It backs up **only the
pilot's own schema** (`--schema=public`), with no ownership
or privilege statements (`--no-owner --no-acl`) — this is
the form Supabase's official CLI guidance uses, and it is
why the restore does not trip over Supabase-managed
schemas. The archive contains both the schema definitions
and the data for the public schema; the drill restores
data only from it.

**Windows (PowerShell):**

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_dump.exe" -d "postgresql://postgres.aizmwpvdherbyuznpzur@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -Fc --schema=public --no-owner --no-acl -W -f payablefix-pilot-2026-11-16.dump
```

**macOS:**

```bash
/opt/homebrew/opt/libpq/bin/pg_dump -d "postgresql://postgres.aizmwpvdherbyuznpzur@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -Fc --schema=public --no-owner --no-acl -W -f payablefix-pilot-2026-11-16.dump
```

**Linux:**

```bash
pg_dump -d "postgresql://postgres.aizmwpvdherbyuznpzur@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -Fc --schema=public --no-owner --no-acl -W -f payablefix-pilot-2026-11-16.dump
```

When it finishes, check the file exists and is not empty:

```bash
ls -lh payablefix-pilot-2026-11-16.dump
```

It should be a few hundred kilobytes. Keep this file — it
is the backup. Do not delete it until the restore drill
below is verified.

**File 2 — the Auth backup.** This one holds the two pilot
users and their sign-in identities, so the restore can
bring back the access records instead of leaving the
memberships behind. It is data only, for exactly two
tables.

**Windows (PowerShell):**

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_dump.exe" -d "postgresql://postgres.aizmwpvdherbyuznpzur@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -Fc --data-only --no-owner --no-acl -t auth.users -t auth.identities -W -f payablefix-auth-2026-11-16.dump
```

**macOS / Linux:**

```bash
pg_dump -d "postgresql://postgres.aizmwpvdherbyuznpzur@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -Fc --data-only --no-owner --no-acl -t auth.users -t auth.identities -W -f payablefix-auth-2026-11-16.dump
```

**Treat File 2 as a secret.** It contains password hashes.
Keep it with the backup, never send it anywhere except to
the agent for this drill, never commit it, and delete it
once the drill is verified if you do not want to keep it.

Then list what is inside the main archive, and send the
agent that list (or the files themselves) so the archive
contents can be inspected before anything is restored:

```bash
pg_restore --list payablefix-pilot-2026-11-16.dump > dump-contents.txt
```

The list should show **only** `public`-schema objects
(table definitions, policies, data). If it shows `auth`,
`storage`, `realtime` or any other managed schema, the
backup was taken with the old full-database command — tell
the agent; that archive is still usable, but the restore
needs the schema filter (see the restore plan).

If the pooler command fails with a connection error, try
the direct host instead (same command, only the connection
string changes — host `db.aizmwpvdherbyuznpzur.supabase.co`
and username `postgres`):

```bash
pg_dump -d "postgresql://postgres@db.aizmwpvdherbyuznpzur.supabase.co:5432/postgres?sslmode=require" -Fc --schema=public --no-owner --no-acl -W -f payablefix-pilot-2026-11-16.dump
```

## Step 3 — Back up the invoice files

The database only stores where the files are, not the files
themselves. The bucket currently holds **1 file** (the
invoice uploaded in today's smoke test).

1. In the Supabase dashboard, go to **Storage** and open
   the bucket **`invoice-originals`**.
2. Download every file in it to the same folder as your
   database backup.
3. Note how many files you downloaded (expect 1).

## Step 4 — Create a scratch project for the restore test

**Never restore over the pilot project.** The restore is
always tested in a separate scratch project first.

1. In the Supabase dashboard, create a new project:
   name it `payablefix-restore-test`, region
   **Singapore (ap-southeast-1)**, free plan.
2. When it asks for a database password, choose one and
   remember it — you will type it for the restore command.
3. Once it is created, copy its project ref from the
   dashboard URL (the part after `/project/`, a 20-character
   code like `aizmwpvdherbyuznpzur`).

## Step 5 — Send the agent the scratch project ref FIRST

Before you run the restore, send the agent the scratch
project's ref. The agent must prepare the scratch project
first — it applies the project's own migration files there,
which create the tables, the row-security rules, the
permissions and the application's database role. The backup
file carries only the data. If the restore runs before
that step, there is nothing for the data to land in. Wait
for the agent to confirm the scratch project is prepared.

## Step 6 — Restore the backups into the scratch project

The restore runs in two parts, in this order, through the
Session pooler, using your scratch project's ref and
password. **Save the complete output of each part to its
own log file** — the logs are part of the drill and every
error line in them gets checked. Start a timer at the
first part and stop it at the last — that time is the
measured restore time.

**Part 1 — the Auth users first.** The users must land
before the public data, because the membership rows point
at them.

**Windows (PowerShell):**

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_restore.exe" -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl payablefix-auth-2026-11-16.dump > restore-auth.log 2>&1
```

**macOS / Linux:**

```bash
pg_restore -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl payablefix-auth-2026-11-16.dump > restore-auth.log 2>&1
```

**Part 2 — pick the entries to restore from the main
archive.** `pg_restore` in PostgreSQL 17 has no
`--exclude-table-data` flag (that flag belongs to
`pg_dump`), so the selection is done with the archive's
own table of contents. List it, remove exactly one line —
the `schema_migrations` data, which already exists in the
scratch project from the migrations — and restore with
that list.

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
full list minus exactly that one line. If any other line is
missing, stop and re-do the selection.

Then run the restore with the list:

**Windows (PowerShell):**

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_restore.exe" -L restore-list.txt -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl payablefix-pilot-2026-11-16.dump > restore.log 2>&1
```

**macOS / Linux:**

```bash
pg_restore -L restore-list.txt -d "postgresql://postgres.<scratch-project-ref>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require" -W --data-only --no-owner --no-acl payablefix-pilot-2026-11-16.dump > restore.log 2>&1
```

If the main archive was taken with the old full-database
command instead, add the schema filter `-n public` to the
command above. Do not treat any error in either log as
harmless on your own. The full restore rules — what the
backups do and do not contain, which errors are expected
(a clean restore has none), which must be investigated,
and the Auth and membership recovery — are in
`docs/safe-restore-plan-2026-11-16.md`. Send the agent
both log files (or paste their error lines) along with the
restore time.

## Step 7 — Tell the agent the restore is done

Send the agent the scratch project's ref, the restore time,
and **both** log files (`restore-auth.log` and
`restore.log`). The agent will verify, without touching
the pilot:

- the table counts match the pilot (right now: 23 invoices,
  72 audit events, 14 exceptions, 21 vendors, 2 postings,
  2 memberships);
- the audit chain passes on the restored copy;
- the row-security rules and permissions restored
  correctly;
- the two pilot users and their memberships are present in
  the scratch project and can sign in;
- the downloaded invoice file's fingerprint matches the
  restored database;
- every error line in both restore logs, classified.

If anything does not match, the agent will say so plainly
and the pilot stays closed until it is understood.

## After the drill

Delete the scratch project in the dashboard once the
verification passes — do not leave scratch projects lying
around. Keep the backup file, the downloaded invoice files,
and the `restore.log` somewhere safe, and repeat this
backup after every pilot session in which data changes (at
minimum weekly).

## What not to do

- Never run the restore against the pilot project
  (`ap-invoice-pilot`). Only the scratch project.
- Never put any password in a chat message, a command, or
  a file you share. The backup command asks for it with
  `-W` so it is never written down.
- Never delete the backup file before the drill is verified.
- Never use the Transaction pooler (port 6543) for a backup
  or a restore — it cannot run them. Session pooler, port
  5432, only.
