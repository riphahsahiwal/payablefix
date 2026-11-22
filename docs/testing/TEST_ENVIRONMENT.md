# Test environment: clusters, roles, and the readiness check

Plain-English summary first. This project runs its tests against a
local PostgreSQL cluster that lives in the main checkout at
`.pgdata/`. There are two databases in it: `ap_invoice_dev` (the one
the dev server and E2E use) and `ap_invoice_test` (the one the API
test suite uses). Both are reached through the restricted database
role `ap_invoice_app` — never through the Postgres superuser. A
readiness script, `scripts/check_test_env.py`, proves that before a
suite runs.

## The two failure modes this guards against

### 1. The wrong cluster on port 5432

After a VM replacement the runtime's package replay can start the
*system* cluster (`/var/lib/postgresql/16/main`) on port 5432 while
this project's `.pgdata` postmaster is dead. That happened on
2026-11-19 ~23:18 PKT. Everything then fails confusingly: the
app-role and superuser passwords "stop working", `/health` reports
`db:down`, servers hang on database calls. The cause is not a
password change — the connections land in a fresh empty cluster
that has no project databases and no app role.

Diagnose with `ps` (look at which directory the postmaster was
started with) or with the readiness check below. Fix: stop the
system cluster, then start the project one:

```bash
sudo -u postgres pg_ctl -D /var/lib/postgresql/16/main stop -m fast
chmod 711 /home/hatch
bash scripts/db-start.sh
```

The system cluster is empty and fresh; stopping it is safe. Do not
delete its data directory — a later VM replacement may start it
again, and the same check will catch it.

### 2. The app-role password silently re-pointed

The app role is cluster-level, shared by every checkout and
worktree. The test conftest sets its password from the running
worktree's root `.env`, falling back to a test-only constant when
that file is absent. So an API test run in a worktree WITHOUT a
`.env` silently re-points the role at the fallback password, and
the dev API in every other checkout breaks (its `.env` password no
longer matches). Always symlink the main checkout's `.env` into a
worktree before running the API suite:

```bash
ln -sfn ~/workspace/ap-invoice-exception-agent/.env .env
```

## The readiness check

```bash
python3 scripts/check_test_env.py --db ap_invoice_test   # integration suite
python3 scripts/check_test_env.py --db ap_invoice_dev     # E2E / dev server
```

It verifies, and fails loudly otherwise:

1. A superuser connection to port 5432 works.
2. `SHOW data_directory` is the main checkout's `.pgdata` — i.e.
   the project cluster owns the port, not the system cluster.
3. The target database exists in that cluster.
4. The `ap_invoice_app` role exists.
5. The role can connect to the target database with the `.env`
   password, and connects as `ap_invoice_app`.

The script never prints a password. Exit 0 means ready; exit 1
means not ready, with the cause on stderr.

In CI (`CI` set in the environment) the check is reduced: the
service container has no project `.pgdata` and no `.env`, by
design, so only the superuser connection and the target
database's existence are verified. The `--db` default comes
from the `DATABASE_URL` env var when set (CI sets it to the
service test DB), else `ap_invoice_dev`. This matters because
the CI E2E job runs against the service test DB, and its server
also connects as the superuser via the job's `DATABASE_URL` —
the app role does not exist in the service container. CI E2E
is therefore a functional check, not an RLS check, exactly like
local E2E was before the `_ROOT` fix.

## Where the check runs automatically

- **API integration suite:** `apps/api/tests/conftest.py` calls
  the check at session start (via the shared `check()` function)
  and fails the whole run before any test executes if the
  environment is wrong.
- **E2E:** `apps/web/e2e/global.setup.ts` runs the script after
  `db-start.sh` and before seeding.

## The superuser-default trap (config `_ROOT`)

`apps/api/src/ap_invoice/config.py` used to resolve the repository
root one directory too few (`parents[3]` = `apps/`), so the server
never read the repo-root `.env` and silently ran on the built-in
defaults — including the superuser database URL. Every local/E2E
run therefore connected as the Postgres superuser, bypassing RLS,
while the API tests (which build their DSNs from `.env` directly)
correctly used the app role. The fix is `parents[4]`, guarded by
`test_config_root_is_the_repository_root`, plus a startup guard:
when no `.env` exists and no `DATABASE_URL` is set in the
environment, `Settings` refuses to start on the superuser default
instead of silently using it. CI is unaffected — the workflow sets
`DATABASE_URL` explicitly.

## Serialisation

API pytest runs share the single test database
(`ap_invoice_test`); E2E needs ports 3000/8000. Run at most one
API suite and one E2E run at a time. Vitest (web unit tests) needs
no database and can run alongside either.
