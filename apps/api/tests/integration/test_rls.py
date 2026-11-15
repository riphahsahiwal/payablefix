"""RLS / tenant-isolation tests (TESTING.md §8).

Two layers are proven: (1) Postgres RLS itself, exercised through a
low-privilege role (``rls_test_role`` — an independent role with no
relation to the app, so the policies are verified directly, not
through the app's own connection); (2) the API, which runs as the
non-superuser app role (Phase 2) and must never surface another
tenant's rows. ``test_rls_app_role.py`` covers the app role itself:
its attributes, its direct-DB behaviour, and the MCP service user.
"""

import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice.db import get_conn

from .conftest import (
    ADMIN,
    DEMO_TENANT,
    OTHER_TENANT,
    OTHER_USER,
    TEST_DSN,
    auth_headers,
    make_master_data,
)

RLS_DSN = "postgresql://rls_test_role:testpass@127.0.0.1:5432/ap_invoice_test"


@pytest.fixture(scope="module", autouse=True)
def _rls_role():
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "DO $$ BEGIN"
            " IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='rls_test_role')"
            " THEN CREATE ROLE rls_test_role LOGIN PASSWORD 'testpass';"
            " END IF; END $$"
        )
        cur.execute("GRANT USAGE ON SCHEMA public TO rls_test_role")
        cur.execute(
            "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO rls_test_role"
        )
        cur.execute("GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO rls_test_role")
    yield


def _rls_conn(user_id):
    conn = psycopg.connect(RLS_DSN, autocommit=True, row_factory=dict_row)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('request.jwt.claims', %s, false)",
            (f'{{"sub": "{user_id}"}}',),
        )
    return conn


def test_rls_cross_tenant_read_denied():
    """A member of tenant A cannot SELECT tenant B's invoices."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (tenant_id, invoice_number, status, file_sha256, uploaded_by)"
            " VALUES (%s, 'INV-B-1', 'uploaded', 'b' || repeat('0', 63), %s)",
            (OTHER_TENANT, OTHER_USER),
        )
    with (
        _rls_conn(ADMIN) as conn,  # ADMIN is a member of DEMO_TENANT only
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
            (OTHER_TENANT,),
        )
        assert cur.fetchone()["n"] == 0
        cur.execute("SELECT count(*) AS n FROM public.invoices")
        assert cur.fetchone()["n"] == 0  # nothing seeded in this test


def test_rls_cross_tenant_write_denied():
    """A member of tenant A cannot INSERT into tenant B."""
    with (
        _rls_conn(ADMIN) as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute(
            "INSERT INTO public.vendors (tenant_id, name) VALUES (%s, 'Sneaky Vendor')",
            (OTHER_TENANT,),
        )


def test_rls_own_tenant_read_allowed():
    """The same role CAN read its own tenant's rows."""
    make_master_data()
    with _rls_conn(ADMIN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.vendors WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert cur.fetchone()["n"] == 1


def test_api_cross_tenant_invoice_not_found(client, tokens):
    """Via the API, another tenant's invoice is a 404 (not a leak)."""
    # Setup uses a superuser connection: the row belongs to the OTHER
    # tenant, so no app-role context may insert it (and the test must
    # not depend on the pooled connection's leftover state).
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (tenant_id, invoice_number, status, file_sha256, uploaded_by)"
            " VALUES (%s, 'INV-B-2', 'uploaded', 'c' || repeat('0', 63), %s)"
            " RETURNING id",
            (OTHER_TENANT, OTHER_USER),
        )
        invoice_id = cur.fetchone()[0]
        conn.commit()
    resp = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 404
    other_resp = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["other@demo.test"]),
    )
    assert other_resp.status_code == 200


def test_api_cross_tenant_list_isolated(client, tokens):
    """List endpoints only ever return the caller's tenant."""
    make_master_data()
    resp = client.get("/api/v1/vendors", headers=auth_headers(tokens["other@demo.test"]))
    assert resp.status_code == 200
    assert resp.json()["items"] == []
