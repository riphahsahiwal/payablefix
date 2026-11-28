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

## Validation record — 2026-11-28 ~13:36 PKT (Stream B, master mission)

Command (documented procedure, reproduced exactly):
`bash scripts/db-init.sh --pgdata ~/workspace/release2-exec-logs/master-mission/scratch-b/pgdata-fresh --port 5433`
(worktree `work/master-b-db`, from `db3fd9a`; the scratch parent needed
`chmod 711` on the two log dirs above it first, so the `postgres` user
could traverse to it — the script's own parent-writable check reports
this, see below).

- initdb + start: OK (`127.0.0.1:5433 - accepting connections`).
- All **14** migrations applied in order to BOTH `ap_invoice_dev` and
  `ap_invoice_test` (exit 0); `public.schema_migrations`: **14 rows**
  in each, max filename
  `20261125120002_set_approval_limit_revoke_anon.sql` — the monitoring
  floor. No duplicate table/function identifiers (0 rows).
- App role (`scripts/db-create-app-role.sql`, run afterwards on both
  scratch DBs): `ap_invoice_app` is non-superuser, no BYPASSRLS.
  Verified FROM an app-role session: `revoked_tokens` grants are
  exactly SELECT/INSERT/DELETE (no UPDATE — an UPDATE attempt fails
  with `permission denied`); `set_approval_limit` EXECUTE only for
  the app role (`proacl {postgres=X, ap_invoice_app=X}` — the
  anon/authenticated/service_role roles do not exist on local plain
  Postgres); the RLS delete policy holds (DELETE of a live revocation
  affects 0 rows; DELETE of an expired row succeeds). All 21 tables
  (20 app tables + `revoked_tokens`) have RLS enabled AND forced.
- Hardening drills (same scratch dir, full logs in
  `~/workspace/release2-exec-logs/master-mission/scratch-b/`):
  re-run with the same `--pgdata` exits 1, "already exists; refusing
  to clobber it", cluster untouched; `--port 5432` while the dev
  cluster holds it now exits 1 BEFORE initdb with "port 5432 is
  already in use" (pre-flight added 2026-11-28 — previously it failed
  only at `pg_ctl start` and the reason lived in the logfile); a
  dangling-symlink `--pgdata` now exits 1 with the clobber message
  (guard added 2026-11-28 — previously initdb failed with "could not
  create directory … File exists"). No drill touched the dev cluster
  (verified still accepting on 5432 afterwards); partial drill dirs
  removed.
- Cleanup: scratch cluster stopped with the printed `pg_ctl stop`
  command; scratch data kept under `scratch-b/` for the mission
  record (not in the repo). The live cluster on 5432 was verified
  still up afterwards. No live data touched at any point.

## Validation record — 2026-11-28 ~16:2x PKT (Stream H, master mission)

- Command: `bash scripts/db-init.sh --pgdata ~/workspace/release2-exec-logs/master-mission/scratch-h/pgdata-h --port 5544`
  (port 5544: 5432 is the dev cluster, 5433 is PactScope's).
  Full logs in `~/workspace/release2-exec-logs/master-mission/scratch-h/`
  (`db-init-h.log`, `clean-init-verify-h.log`).
- initdb + start: OK (`127.0.0.1:5544 - accepting connections`).
- All **15** migrations applied in order to BOTH `ap_invoice_dev` and
  `ap_invoice_test` (exit 0); `public.schema_migrations`: **15 rows**
  in each, max filename
  `20261125120003_auth_user_credential_revoke_anon.sql`. No duplicate
  table/function identifiers (0 rows).
- App role (`scripts/db-create-app-role.sql`, run afterwards on both
  scratch DBs): `ap_invoice_app` is non-superuser, no BYPASSRLS.
  Verified FROM an app-role session: `revoked_tokens` grants are
  exactly SELECT/INSERT/DELETE (no UPDATE); `set_approval_limit`
  EXECUTE only for the app role; the RLS delete policy holds (DELETE
  of a live revocation affects 0 rows; DELETE of an expired row
  succeeds). All 21 tables have RLS enabled AND forced.
- The 15th migration (`20261125120003`, A-01) applies cleanly from
  scratch and its grants hold. This verifies the FILE, not the hosted
  state: the hosted ledger is still 13 — `...003` is not applied
  hosted and awaits founder approval.
- Cleanup: scratch cluster stopped with the printed `pg_ctl stop`
  command; scratch data kept under `scratch-h/` for the mission
  record (not in the repo). The live cluster on 5432 was verified
  still up afterwards. No live data touched at any point.

## Related documents

- `SETUP.md` — setup flow (points here for the missing-cluster case).
- `scripts/db-start.sh`, `scripts/db-migrate.sh` — start / migrate an
  existing cluster (superuser password from `.env`, S-01).
- `AGENTS.md` — VM-replacement recovery lessons.
