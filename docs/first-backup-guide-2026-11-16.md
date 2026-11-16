# First manual backup — PayableFix pilot (2026-11-16)

Your first backup of the live pilot. About 15 minutes.
Do the database and the files in the same sitting, and keep
them together — a database copy without its files is not a
restore.

There is no automatic backup on the free plan. Until this
first manual backup exists, the pilot has no recovery at all.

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

## Step 1 — Install the backup tools

Pick your computer's section. You only need the small
command-line tools, not a database server.

### Windows

Download the PostgreSQL 16 installer from
postgresql.org/download/windows/ and run it. On the
components screen, tick **Command Line Tools** (you can
untick the server and the other extras). Note the install
folder — it is normally
`C:\Program Files\PostgreSQL\16`.

Then open **PowerShell** and check it works:

```powershell
& "C:\Program Files\PostgreSQL\16\bin\pg_dump.exe" --version
```

It should print a version number (16.x). If the path is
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
`/usr/local/opt/libpq/bin/pg_dump` instead.)

### Linux (Ubuntu / Debian)

In a terminal:

```bash
sudo apt update && sudo apt install -y postgresql-client-16
pg_dump --version
```

## Step 2 — Take the database backup

Run this one command. It will ask for the password you
just set in the dashboard — type it when prompted. The
password never appears in the command or in your history.

**Windows (PowerShell):**

```powershell
& "C:\Program Files\PostgreSQL\16\bin\pg_dump.exe" -h db.aizmwpvdherbyuznpzur.supabase.co -p 5432 -U postgres -d postgres -Fc -W -f payablefix-pilot-2026-11-16.dump
```

**macOS:**

```bash
/opt/homebrew/opt/libpq/bin/pg_dump -h db.aizmwpvdherbyuznpzur.supabase.co -p 5432 -U postgres -d postgres -Fc -W -f payablefix-pilot-2026-11-16.dump
```

**Linux:**

```bash
pg_dump -h db.aizmwpvdherbyuznpzur.supabase.co -p 5432 -U postgres -d postgres -Fc -W -f payablefix-pilot-2026-11-16.dump
```

When it finishes, check the file exists and is not empty:

```bash
ls -lh payablefix-pilot-2026-11-16.dump
```

It should be a few hundred kilobytes. Keep this file — it
is the backup. Do not delete it until the restore drill
below is verified.

If the command fails with a connection error, try the
pooler host instead (same command, only the `-h` value
changes, and the username becomes `postgres.aizmwpvdherbyuznpzur`):

```bash
pg_dump -h aws-0-ap-southeast-1.pooler.supabase.com -p 5432 -U postgres.aizmwpvdherbyuznpzur -d postgres -Fc -W -f payablefix-pilot-2026-11-16.dump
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

## Step 5 — Restore the backup into the scratch project

From the same folder as the dump, run the restore. Use
your scratch project's ref and password. Start a timer
when you run it and stop it when it finishes — that time
is the measured restore time.

**Windows (PowerShell):**

```powershell
& "C:\Program Files\PostgreSQL\16\bin\pg_restore.exe" -h db.<scratch-project-ref>.supabase.co -p 5432 -U postgres -d postgres -W payablefix-pilot-2026-11-16.dump
```

**macOS / Linux:**

```bash
pg_restore -h db.<scratch-project-ref>.supabase.co -p 5432 -U postgres -d postgres -W payablefix-pilot-2026-11-16.dump
```

Some errors about objects that already exist (the scratch
project's own auth tables) are expected and harmless — the
restore continues past them. What matters is the result in
the next step, not a clean log.

## Step 6 — Tell the agent the scratch project ref

Send the agent the scratch project's ref and the restore
time. The agent will verify, without touching the pilot:

- the table counts match the pilot (right now: 23 invoices,
  72 audit events, 14 exceptions, 21 vendors, 2 postings);
- the audit chain passes on the restored copy;
- how long the restore took.

If anything does not match, the agent will say so plainly
and the pilot stays closed until it is understood.

## After the drill

Delete the scratch project in the dashboard once the
verification passes — do not leave scratch projects lying
around. Keep the backup file and the downloaded invoice
files somewhere safe, and repeat this backup after every
pilot session in which data changes (at minimum weekly).

## What not to do

- Never run the restore against the pilot project
  (`ap-invoice-pilot`). Only the scratch project.
- Never put any password in a chat message, a command, or
  a file you share. The backup command asks for it with
  `-W` so it is never written down.
- Never delete the backup file before the drill is verified.
