# PayableFix — Fresh-Cluster Initialization (S-09)

**Status:** validated 2026-11-25 (Phase 4b, `work/final-p4b-ops`) on a
scratch cluster — see "Validation record" below. The script is
`scripts/db-init.sh`.

## The problem this closes

Until this change, `scripts/db-start.sh` failed with "No `.pgdata`
cluster found; run `scripts/db-init.sh` first" — but that script did
not exist, and no document recorded the original `initdb` invocation.
A new developer on a fresh machine could not complete setup from the
docs alone (SETUP.md §"Known gap", 2026-11-22).

## Procedure (fresh machine)

```sh
# 1. Install PostgreSQL 16 (skip if the binaries already exist).
apt-get update && apt-get install -y postgresql-16 postgresql-client-16

# 2. Create the cluster (defaults: .pgdata in the repo root, port 5432).
#    The superuser password comes from LOCAL_PG_SUPERUSER_PASSWORD in the
#    untracked repo-root .env (S-01) or the caller's PGPASSWORD.
bash scripts/db-init.sh

# 3. Create the app role + seed (unchanged from SETUP.md).
make db-reset   # drops + recreates dev/test DBs, migrates, creates the app role
make seed
```

What `db-init.sh` does, in order: refuses if the target PGDATA already
exists (never clobbers); initdb's a new cluster as the `postgres` OS
user (initdb refuses to run as root) with local trust + host
scram-sha-256 — the same auth layout as the existing cluster; starts
it on the requested port with the socket inside the data dir (so
`/var/run/postgresql` ownership can never block it); sets the
superuser password from `.env`; creates `ap_invoice_dev` +
`ap_invoice_test`; runs `db-migrate.sh` against the new cluster; leaves
it running (same as `db-start.sh` semantics).

Options: `--pgdata DIR` (default `$PWD/.pgdata`), `--port PORT`
(default 5432). Stop a cluster with:
`sudo -u postgres /usr/lib/postgresql/16/bin/pg_ctl -D <pgdata> stop`.

## What it does NOT do

- It does **not** create the app role (`scripts/db-create-app-role.sql`
  — run by `make db-reset` / the test conftest; password from `.env`
  `DATABASE_URL`) and does **not** seed (`make seed`).
- It never recreates the `postgres` OS user. After a VM replacement the
  binaries and the user are wiped while `.pgdata` survives: reinstall
  the packages, then converge `.pgdata` ownership to the CURRENT
  `postgres` uid (`sudo chown -R postgres:postgres .pgdata`) — other
  projects' clusters pin the current uid, so recreating the user breaks
  them. Also `chown postgres:postgres /var/run/postgresql; chmod 2775`
  if the cluster fails on its lock file. Then `bash scripts/db-start.sh`.
- If the binaries are missing, `db-init.sh` fails with the reinstall
  command instead of guessing.

## Lessons recorded in the script (verified while validating)

- `psql` does **not** interpolate `:'var'` in a `-c` argument (verified:
  PG 17 client, `SELECT :'pw'` via `-c` fails with a syntax error; the
  same statement via stdin works). The `ALTER USER ... PASSWORD :'pw'`
  therefore goes through stdin, not `-c`.
- Use the version-matched binaries from the detected `PG_BIN` dir
  (`/usr/lib/postgresql/16/bin` here): the `/usr/bin/psql` on this VM
  is PostgreSQL **17** while the cluster is 16.
- The `postgres` user must be able to traverse to and write in the
  PGDATA parent; if it cannot, the script fails with the exact fix
  instead of a cryptic initdb error.

## Validation record — 2026-11-25 ~03:45 UTC (scratch cluster, port 5433)

Command: `bash scripts/db-init.sh --pgdata ~/workspace/tmp-p4b/scratch-parent/pgdata-fresh --port 5433`
(two defects found and fixed during validation: the socket `psql` call
missed `-p $PORT`, and the `ALTER USER` went through `-c` — see lessons
above; the third run from scratch passed clean).

- initdb + start: OK (`127.0.0.1:5433 - accepting connections`).
- Password auth over TCP/scram with the `.env` password: OK (databases
  created through it).
- `public.schema_migrations`: **10 rows in each of `ap_invoice_dev`
  and `ap_invoice_test`**, max filename
  `20261123120002_auth_user_by_id_revoke_anon.sql` — matches live.
  (Historical record: the repo has 14 migrations as of `db3fd9a`,
  max `20261125120002_set_approval_limit_revoke_anon.sql`, and the
  hosted ledger holds 13. A fresh init today records 14 rows in
  each database; the 10-row figure above is the 2026-11-25
  validation, not a current expectation.)
- Refuse-to-clobber: second run with the same `--pgdata` exits 1 with
  "already exists; refusing to clobber it"; the running cluster was
  untouched.
- Cleanup: cluster stopped, scratch data dir removed; the live cluster
  on 5432 was verified still up afterwards. No live data touched at
  any point (separate PGDATA, separate port, separate databases).

## Related documents

- `SETUP.md` — setup flow (points here for the missing-cluster case).
- `scripts/db-start.sh`, `scripts/db-migrate.sh` — start / migrate an
  existing cluster (superuser password from `.env`, S-01).
- `AGENTS.md` — VM-replacement recovery lessons.
