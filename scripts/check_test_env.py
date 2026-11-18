"""Readiness check for the local test/dev database.

Verifies, before any integration or E2E run, that port 5432 is owned
by THIS project's PostgreSQL cluster and that the restricted app
role can connect to the target database.

Why this exists: after a VM replacement the runtime's package replay
can start the *system* cluster (/var/lib/postgresql/16/main) on
port 5432 while this project's .pgdata postmaster is dead. Everything
then fails confusingly — app-role and superuser passwords "stop
working", /health reports db:down, servers hang on DB calls — because
the connections land in a fresh empty cluster that has no project
databases and no app role. This check fails loudly with the cause
instead of letting a suite die on a misleading auth error.

Usage:
    python3 scripts/check_test_env.py [--db ap_invoice_test]
    python3 scripts/check_test_env.py --db ap_invoice_dev

The superuser DSN comes from DATABASE_URL in the environment (the
local default is the test DSN). The app-role password is read from
the repository-root .env (the same source conftest uses); the
password is never printed. Exit 0 = ready, exit 1 = not ready.

In CI (``CI`` set in the environment) the check is reduced: the
service container has no project `.pgdata` and no `.env`, by
design, so only the superuser connection and the target
database's existence are verified. The `--db` default comes
from the DATABASE_URL env var when set (CI sets it to the
service test DB), else `ap_invoice_dev`.
"""

import argparse
import os
import re
import sys
from pathlib import Path

import psycopg

REPO_ROOT = Path(__file__).resolve().parents[1]


def _canonical_repo_root() -> Path:
    """The checkout that owns the PostgreSQL cluster.

    There is one project cluster, and it lives in the MAIN checkout's
    .pgdata — worktrees share it (they have no cluster of their own).
    A worktree's .git is a file pointing at
    <main>/.git/worktrees/<name>, so resolve the main checkout from
    it; a plain checkout is its own canonical root.
    """
    git = REPO_ROOT / ".git"
    if git.is_file():
        gitdir = git.read_text().strip().removeprefix("gitdir: ").strip()
        main_git = Path(gitdir).resolve().parents[1]  # <main>/.git
        return main_git.parent
    return REPO_ROOT


EXPECTED_DATA_DIR = _canonical_repo_root() / ".pgdata"
DEFAULT_SUPERUSER_DSN = (
    "postgresql://postgres:postgres@127.0.0.1:5432/postgres"
)


def _read_env_value(name: str) -> str | None:
    # The worktree's .env (usually a symlink to the main checkout's)
    # wins; fall back to the canonical checkout's .env.
    for env_file in (REPO_ROOT / ".env", _canonical_repo_root() / ".env"):
        if not env_file.is_file():
            continue
        match = re.search(rf"^{name}=([^\n\r]*)", env_file.read_text(), re.M)
        if match:
            return match.group(1).strip()
    return None


def check(db: str, superuser_dsn: str) -> list[str]:
    """Return a list of problems (empty = ready). Never raises.

    In CI (``CI`` set in the environment) only the service
    container is checked: it has no project `.pgdata` and no
    `.env`, by design — the data_directory and app-role checks are
    local-only. Locally, all five checks run.
    """
    problems: list[str] = []
    try:
        conn = psycopg.connect(superuser_dsn, connect_timeout=5, autocommit=True)
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        return [f"cannot connect as superuser: {exc}"]
    try:
        with conn.cursor() as cur:
            if os.environ.get("CI"):
                cur.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s", (db,)
                )
                if cur.fetchone() is None:
                    problems.append(f"database {db} does not exist in this cluster")
                return problems
            cur.execute("SHOW data_directory")
            data_dir = cur.fetchone()[0]
            if Path(data_dir) != EXPECTED_DATA_DIR:
                problems.append(
                    f"wrong cluster on 5432: data_directory is {data_dir}, "
                    f"expected {EXPECTED_DATA_DIR} — the system cluster may "
                    "be shadowing this project's cluster; stop it, then run "
                    "bash scripts/db-start.sh"
                )
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s", (db,)
            )
            if cur.fetchone() is None:
                problems.append(f"database {db} does not exist in this cluster")
            cur.execute(
                "SELECT 1 FROM pg_roles WHERE rolname = 'ap_invoice_app'"
            )
            if cur.fetchone() is None:
                problems.append("role ap_invoice_app does not exist in this cluster")
    finally:
        conn.close()
    if problems:
        return problems
    # The app role must be able to connect with the .env password.
    app_dsn = _read_env_value("DATABASE_URL")
    if app_dsn is None:
        problems.append(
            "no DATABASE_URL in the repository-root .env — cannot verify "
            "the app-role connection (symlink or copy .env into the repo root)"
        )
        return problems
    app_dsn = re.sub(r"/[^/]+$", f"/{db}", app_dsn)
    try:
        with psycopg.connect(app_dsn, connect_timeout=5, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_user")
                user = cur.fetchone()[0]
                if user != "ap_invoice_app":
                    problems.append(f"app DSN connected as {user}, not ap_invoice_app")
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        problems.append(f"app-role connection to {db} failed: {exc}")
    return problems


def _default_db() -> str:
    """The database the environment actually uses: the DATABASE_URL
    env var's path when set (CI sets it to the service test DB;
    the E2E server uses it too), else the local dev DB."""
    url = os.environ.get("DATABASE_URL", "")
    match = re.search(r"/([^/?#]+)\s*$", url)
    return match.group(1) if match else "ap_invoice_dev"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=None)
    parser.add_argument("--superuser-dsn", default=DEFAULT_SUPERUSER_DSN)
    args = parser.parse_args(argv)
    db = args.db or _default_db()
    problems = check(db, args.superuser_dsn)
    if problems:
        for problem in problems:
            print(f"check_test_env: NOT READY — {problem}", file=sys.stderr)
        return 1
    if os.environ.get("CI"):
        print(f"check_test_env: ready (CI) — database {db} exists")
    else:
        print(
            f"check_test_env: ready — {db} on {EXPECTED_DATA_DIR} "
            "as ap_invoice_app"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
