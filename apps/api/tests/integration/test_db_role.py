"""The database role the application actually connects as.

test_rls_app_role.py proves tenant isolation through the role. This
file proves the connection itself: the DSN the app and the tests use
really authenticates as ``ap_invoice_app``, that role has no admin
privileges, and the cluster on port 5432 is this project's cluster
(not a system cluster left behind by a VM replacement).
"""

import os

import psycopg
import pytest
from psycopg import errors as pg_errors

from .conftest import APP_TEST_DSN, TEST_DSN


def test_connected_role_is_ap_invoice_app():
    """The DSN the application runs on connects as the restricted
    role — this is the setup-time proof the server is not running as
    the superuser (which would bypass RLS silently)."""
    with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("SELECT current_user, session_user")
        current_user, session_user = cur.fetchone()
    assert current_user == "ap_invoice_app"
    assert session_user == "ap_invoice_app"


def test_app_role_has_no_admin_privileges():
    """No CREATEDB, no CREATEROLE — the role cannot create databases
    or other roles. (Superuser / BYPASSRLS are covered in
    test_rls_app_role.py.)"""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = 'ap_invoice_app'"
        )
        row = cur.fetchone()
    assert row is not None
    assert row[0] is False  # rolcreatedb
    assert row[1] is False  # rolcreaterole


def test_app_role_cannot_create_database():
    """The negative check: the restricted role cannot create a
    database even if it tries."""
    # pytest.raises must wrap ONLY the execute, not the connect:
    # combining the two `with` lines would let a connect-time
    # InsufficientPrivilege pass the test spuriously.
    with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:  # noqa: SIM117
        with pytest.raises(pg_errors.InsufficientPrivilege):
            cur.execute('CREATE DATABASE "ap_invoice_must_not_exist"')


@pytest.mark.skipif(
    bool(os.environ.get("CI")),
    reason="CI runs against a Postgres service container, not the project cluster",
)
def test_test_cluster_is_the_project_cluster():
    """Port 5432 must be owned by this project's cluster. After a VM
    replacement the system cluster can take the port instead, and
    every suite result after that would be meaningless (a fresh
    empty cluster has no project data at all)."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("SHOW data_directory")
        data_dir = cur.fetchone()[0]
    assert data_dir.endswith("ap-invoice-exception-agent/.pgdata"), data_dir
