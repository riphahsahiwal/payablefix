#!/usr/bin/env bash
# Create a fresh local Postgres cluster for this repo (S-09).
#
# Usage: scripts/db-init.sh [--pgdata DIR] [--port PORT]
# Defaults: PGDATA=$PWD/.pgdata, PORT=5432.
#
# What it does, in order:
#   1. Refuses if the target PGDATA already exists (never clobbers —
#      the check also catches a dangling symlink, which `-e` alone
#      misses) or if the requested port is already in use.
#   2. initdb's a new cluster as the postgres OS user (initdb refuses
#      to run as root), with local trust + host scram-sha-256 — the same
#      auth layout as the existing .pgdata cluster.
#   3. Starts the cluster on the requested port (socket in the data
#      dir, so /var/run/postgresql ownership can never block it).
#   4. Sets the postgres superuser password from LOCAL_PG_SUPERUSER_PASSWORD
#      in the untracked repo-root .env (S-01) or the caller's PGPASSWORD.
#   5. Creates ap_invoice_dev + ap_invoice_test and runs db-migrate.sh
#      against the new cluster (PGPORT override).
#   6. Leaves the cluster RUNNING (same as db-start.sh semantics).
#      Stop it with: sudo -u postgres pg_ctl -D <pgdata> stop
#
# It does NOT create the app role (scripts/db-create-app-role.sql —
# run by `make db-reset` / the test conftest, password from .env
# DATABASE_URL) and does NOT seed (make seed).
#
# Prerequisites: PostgreSQL 16 binaries. After a VM replacement they
# are wiped while .pgdata survives; reinstall first:
#   apt-get update && apt-get install -y postgresql-16 postgresql-client-16
# The postgres OS user must be able to traverse to, and write in, the
# PGDATA parent (the repo root is normally 711 already; a scratch
# parent may need: sudo chown postgres:postgres <parent>).
# This script never recreates the postgres user (other projects' clusters
# pin the current uid — converge ownership with chown instead).
set -euo pipefail
cd "$(dirname "$0")/.."

PGDATA="$PWD/.pgdata"
PORT=5432
while [ $# -gt 0 ]; do
  case "$1" in
    --pgdata) PGDATA="$2"; shift 2 ;;
    --port) PORT="$2"; shift 2 ;;
    *) echo "usage: scripts/db-init.sh [--pgdata DIR] [--port PORT]" >&2; exit 2 ;;
  esac
done
# Resolve a relative --pgdata against the repo root (we already cd'd).
case "$PGDATA" in /*) ;; *) PGDATA="$PWD/$PGDATA" ;; esac
case "$PORT" in ''|*[!0-9]*)
  echo "error: --port must be a number, got '$PORT'" >&2; exit 2 ;;
esac

if [ -e "$PGDATA" ] || [ -L "$PGDATA" ]; then
  echo "error: $PGDATA already exists; refusing to clobber it." >&2
  echo "Remove it first (only if you mean to start over), or pass --pgdata." >&2
  exit 1
fi

# Locate the Postgres binaries (initdb/pg_ctl are not on PATH here).
PG_BIN=""
for d in "$(command -v initdb 2>/dev/null | xargs dirname 2>/dev/null || true)" \
         /usr/lib/postgresql/16/bin \
         "$HOME/.local/lib/python3.12/site-packages/pgserver/pginstall/bin"; do
  if [ -n "$d" ] && [ -x "$d/initdb" ] && [ -x "$d/pg_ctl" ] \
      && [ -x "$d/psql" ] && [ -x "$d/pg_isready" ]; then PG_BIN="$d"; break; fi
done
if [ -z "$PG_BIN" ]; then
  echo "error: PostgreSQL 16 binaries not found (VM replacement wipes them)." >&2
  echo "Reinstall first: apt-get update && apt-get install -y postgresql-16 postgresql-client-16" >&2
  exit 1
fi

# S-01: the superuser password lives ONLY in the untracked .env
# (LOCAL_PG_SUPERUSER_PASSWORD) or the caller's PGPASSWORD.
if [ -z "${PGPASSWORD:-}" ] && [ -f .env ]; then
  _pw="$(grep -E '^LOCAL_PG_SUPERUSER_PASSWORD=' .env | tail -n 1 | cut -d= -f2-)"
  if [ -n "$_pw" ]; then export PGPASSWORD="$_pw"; fi
fi
if [ -z "${PGPASSWORD:-}" ]; then
  echo "error: no Postgres superuser password: set PGPASSWORD or LOCAL_PG_SUPERUSER_PASSWORD in the untracked .env (S-01)" >&2
  exit 1
fi

# The postgres user must be able to traverse to and create PGDATA.
_parent="$(dirname "$PGDATA")"
if ! sudo -u postgres test -w "$_parent" 2>/dev/null; then
  echo "error: the postgres user cannot write in $_parent." >&2
  echo "Fix with (example): sudo chown postgres:postgres $_parent   (or chmod 711 the path)" >&2
  exit 1
fi

# Refuse an occupied port BEFORE initdb creates anything: without
# this, a clash fails only at pg_ctl start ("could not start server /
# Examine the log output") and the reason ("could not bind …
# Address already in use") lives only in the new cluster's logfile.
# pg_isready exit 0 means something is accepting connections there.
if "$PG_BIN/pg_isready" -h 127.0.0.1 -p "$PORT" >/dev/null 2>&1; then
  echo "error: port $PORT is already in use (something is accepting connections on 127.0.0.1:$PORT)." >&2
  echo "Pick a free port with --port, or stop the cluster that holds it first." >&2
  exit 1
fi

echo "initdb: $PGDATA (port $PORT, binaries $PG_BIN)"
sudo -u postgres "$PG_BIN/initdb" -D "$PGDATA" -U postgres \
  --auth-local=trust --auth-host=scram-sha-256 >/dev/null
sudo -u postgres "$PG_BIN/pg_ctl" -D "$PGDATA" \
  -o "-p $PORT -k $PGDATA" -l "$PGDATA/logfile" start >/dev/null
for _ in $(seq 1 30); do
  "$PG_BIN/pg_isready" -h 127.0.0.1 -p "$PORT" >/dev/null 2>&1 && break
  sleep 1
done
"$PG_BIN/pg_isready" -h 127.0.0.1 -p "$PORT" || { echo "error: cluster did not come up" >&2; exit 1; }

# Set the superuser password over the local (trust) socket, then prove
# TCP/scram auth works with it by creating the databases that way.
# NOTE: psql does NOT interpolate :'var' in a -c argument (verified:
# PG 17 client, SELECT :'pw' via -c fails; via stdin it works), so the
# ALTER goes through stdin, not -c. Use $PG_BIN/psql throughout: the
# /usr/bin psql on this VM is PostgreSQL 17, the cluster is 16.
"$PG_BIN/psql" -h "$PGDATA" -p "$PORT" -U postgres -d postgres -q \
  -v ON_ERROR_STOP=1 -v pw="$PGPASSWORD" <<'SQL'
ALTER USER postgres PASSWORD :'pw';
SQL
for db in ap_invoice_dev ap_invoice_test; do
  "$PG_BIN/psql" -h 127.0.0.1 -p "$PORT" -U postgres -d postgres -q \
    -c "CREATE DATABASE $db;"
done

# Migrate the new cluster (PGPORT steers db-migrate.sh's psql calls;
# it re-reads PGPASSWORD from the environment we export).
PGPORT="$PORT" bash scripts/db-migrate.sh

echo "Fresh cluster ready: $PGDATA on port $PORT (running)."
echo "Databases ap_invoice_dev + ap_invoice_test created and migrated."
echo "Stop it with: sudo -u postgres $PG_BIN/pg_ctl -D $PGDATA stop"
echo "Normal start afterwards: bash scripts/db-start.sh"
