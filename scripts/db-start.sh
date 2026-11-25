#!/usr/bin/env bash
# Start the project Postgres (data lives in .pgdata/ under the repo, so it
# survives VM restarts that wipe /var/lib/postgresql) and make sure the
# dev/test databases exist with migrations applied. Idempotent: safe to
# run before `make seed`, `make e2e`, or any DB work.
set -euo pipefail
cd "$(dirname "$0")/.."
# S-01: the local superuser password lives ONLY in the untracked
# repo-root .env (LOCAL_PG_SUPERUSER_PASSWORD) or the caller's
# PGPASSWORD environment variable. No literal lives in this file.
if [ -z "${PGPASSWORD:-}" ] && [ -f .env ]; then
  _pw="$(grep -E '^LOCAL_PG_SUPERUSER_PASSWORD=' .env | tail -n 1 | cut -d= -f2-)"
  if [ -n "$_pw" ]; then export PGPASSWORD="$_pw"; fi
fi
if [ -z "${PGPASSWORD:-}" ]; then
  echo "error: no Postgres superuser password: set PGPASSWORD or LOCAL_PG_SUPERUSER_PASSWORD in the untracked .env (S-01)" >&2
  exit 1
fi
PGDATA="$PWD/.pgdata"
if ! pg_isready -h 127.0.0.1 -p 5432 >/dev/null 2>&1; then
  if [ -d "$PGDATA" ]; then
    sudo -u postgres /usr/lib/postgresql/16/bin/pg_ctl -D "$PGDATA" \
      -l "$PGDATA/logfile" start >/dev/null
  else
    echo "No .pgdata cluster found; run scripts/db-init.sh first." >&2
    exit 1
  fi
  for _ in $(seq 1 30); do
    pg_isready -h 127.0.0.1 -p 5432 >/dev/null 2>&1 && break
    sleep 1
  done
fi
for db in ap_invoice_dev ap_invoice_test; do
  if ! psql -h 127.0.0.1 -U postgres -d postgres -t -A \
      -c "SELECT 1 FROM pg_database WHERE datname = '$db';" | grep -q 1; then
    echo "Creating database $db"
    psql -h 127.0.0.1 -U postgres -d postgres -q -c "CREATE DATABASE $db;"
  fi
done
bash scripts/db-migrate.sh
