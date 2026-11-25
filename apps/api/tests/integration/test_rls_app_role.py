"""Cross-tenant isolation through the actual application role.

Phase 2, Priority 1: the API connects as ``ap_invoice_app`` (no
superuser, no BYPASSRLS) and the tenant tables have FORCE ROW LEVEL
SECURITY. These tests prove the enforcement at three levels:
  1. the role itself (attributes, grants),
  2. direct SQL as the role (no context / own context / other context),
  3. the MCP service user (context + membership gate, unusable login).
The API-level cross-tenant checks live in test_rls.py and now run
against the app role too, because the ``client`` fixture connects the
app as ap_invoice_app (see conftest).
"""

from uuid import UUID

import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice.auth import verify_password

from .conftest import (
    ADMIN,
    APP_TEST_DSN,
    DEMO_TENANT,
    OTHER_TENANT,
    OTHER_USER,
    TEST_DSN,
    auth_headers,
    make_master_data,
    upload_invoice,
)

MCP_SERVICE_USER = UUID("90000000-0000-4000-8000-000000000001")


def _app_conn(user_id: UUID | None = None):
    """Direct connection as the app role, optionally with an RLS context."""
    conn = psycopg.connect(APP_TEST_DSN, autocommit=True, row_factory=dict_row)
    if user_id is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('request.jwt.claims', %s, false)",
                (f'{{"sub": "{user_id}"}}',),
            )
    return conn


def test_app_role_is_not_superuser_and_cannot_bypass_rls():
    """The role the API runs as has no superuser and no BYPASSRLS."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT rolsuper, rolbypassrls, rolcanlogin FROM pg_roles "
            "WHERE rolname = 'ap_invoice_app'"
        )
        row = cur.fetchone()
    assert row is not None
    assert row[0] is False  # rolsuper
    assert row[1] is False  # rolbypassrls
    assert row[2] is True  # rolcanlogin


def test_app_role_delete_is_scoped_to_derived_tables():
    """DELETE exists only where the app's own code deletes: the
    correction / re-match flow replaces an invoice's lines and drops
    its OPEN exceptions + match result, and the logout path prunes
    expired revocations from revoked_tokens. Nothing else is
    deletable — in particular not the append-only audit trail,
    tenants, memberships, vendors, POs or postings. (Phase 4a: the
    revoked_tokens DELETE grant is scoped by the delete POLICY —
    expired rows only — so the app can never delete a live
    revocation; see test_p4a_session_auth.py.)
    """
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT table_name FROM information_schema.table_privileges "
            "WHERE grantee = 'ap_invoice_app' AND privilege_type = 'DELETE'"
        )
        tables = {row[0] for row in cur.fetchall()}
    assert tables == {"invoice_lines", "exceptions", "match_results", "revoked_tokens"}
    with (
        _app_conn(ADMIN) as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute("DELETE FROM public.audit_events WHERE tenant_id = %s", (DEMO_TENANT,))


def test_app_role_cannot_select_auth_users_directly():
    """No SELECT on auth.users: the role can never dump the user table."""
    with (
        _app_conn() as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute("SELECT count(*) FROM auth.users")


def test_app_role_lookup_functions_work():
    """The SECURITY DEFINER lookups are the only user-resolution path."""
    with _app_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, email FROM public.auth_user_by_id(%s)", (ADMIN,))
        row = cur.fetchone()
        assert row is not None
        assert str(row["id"]) == str(ADMIN)
        assert row["email"] == "admin@demo.test"
        cur.execute(
            "SELECT id, email, password_hash FROM public.auth_user_credential(%s)",
            ("clerk@demo.test",),
        )
        row = cur.fetchone()
        assert row is not None
        assert row["email"] == "clerk@demo.test"
        assert verify_password("demo1234", row["password_hash"])


def test_app_role_without_context_sees_nothing():
    """No RLS context means no rows at all — never a silent leak."""
    make_master_data()
    with _app_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) AS n FROM public.vendors")
        assert cur.fetchone()["n"] == 0
        cur.execute("SELECT count(*) AS n FROM public.invoices")
        assert cur.fetchone()["n"] == 0


def test_app_role_without_context_cannot_insert():
    """An INSERT with no RLS context fails closed (RLS violation)."""
    with (
        _app_conn() as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute(
            "INSERT INTO public.vendors (tenant_id, name) VALUES (%s, 'No Context')",
            (DEMO_TENANT,),
        )


def _seed_two_tenant_invoices():
    """One invoice per tenant, inserted as superuser (bypasses RLS)."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (tenant_id, invoice_number, status, file_sha256, uploaded_by)"
            " VALUES (%s, 'INV-A-1', 'uploaded', 'a' || repeat('0', 63), %s)"
            " RETURNING id",
            (DEMO_TENANT, ADMIN),
        )
        demo_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO public.invoices"
            " (tenant_id, invoice_number, status, file_sha256, uploaded_by)"
            " VALUES (%s, 'INV-B-1', 'uploaded', 'b' || repeat('0', 63), %s)"
            " RETURNING id",
            (OTHER_TENANT, OTHER_USER),
        )
        other_id = cur.fetchone()[0]
    return demo_id, other_id


def test_app_role_own_context_reads_own_tenant_only():
    """With a member's context, the role sees exactly that tenant."""
    make_master_data()
    _seed_two_tenant_invoices()
    with _app_conn(ADMIN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.vendors WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert cur.fetchone()["n"] == 1
        cur.execute(
            "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
            (OTHER_TENANT,),
        )
        assert cur.fetchone()["n"] == 0
    with _app_conn(OTHER_USER) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.vendors WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert cur.fetchone()["n"] == 0
        cur.execute(
            "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
            (OTHER_TENANT,),
        )
        assert cur.fetchone()["n"] == 1


def test_app_role_cannot_update_other_tenants_row():
    """An UPDATE against another tenant's row affects zero rows."""
    demo_id, other_id = _seed_two_tenant_invoices()
    with _app_conn(OTHER_USER) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = 'matched' WHERE id = %s",
            (demo_id,),
        )
        assert cur.rowcount == 0
        cur.execute(
            "UPDATE public.invoices SET status = 'matched' WHERE id = %s",
            (other_id,),
        )
        assert cur.rowcount == 1


def test_app_role_cannot_delete_even_own_rows():
    """DELETE is denied by grant, not just by policy."""
    make_master_data()
    with (
        _app_conn(ADMIN) as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute("DELETE FROM public.vendors WHERE tenant_id = %s", (DEMO_TENANT,))


def test_force_rls_enabled_on_all_tenant_tables():
    """FORCE ROW LEVEL SECURITY is on for every tenant table.

    Plain RLS already applies to the app role, but FORCE is the
    guarantee that the policies apply even if a table is ever owned
    by the role running the app (migration 20261115130000, 20 tables).
    """
    expected = {
        "tenants",
        "memberships",
        "vendors",
        "purchase_orders",
        "po_lines",
        "goods_receipts",
        "grn_lines",
        "contracts",
        "contract_prices",
        "invoices",
        "invoice_lines",
        "extraction_runs",
        "match_results",
        "exceptions",
        "approvals",
        "erp_postings",
        "audit_events",
        "llm_calls",
        "jobs",
        "tenant_settings",
    }
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT relname FROM pg_class"
            " WHERE relnamespace = 'public'::regnamespace"
            " AND relkind = 'r' AND relforcerowsecurity"
        )
        forced = {row[0] for row in cur.fetchall()}
    missing = expected - forced
    assert not missing, f"tables without FORCE RLS: {sorted(missing)}"
    assert expected <= forced


def test_app_role_cannot_create_table_in_public_schema():
    """Restricted schema permissions: USAGE only, no CREATE.

    The app role can read/write the tenant tables it is granted on,
    but it cannot create new tables (or other objects) in the public
    schema — schema changes stay a migration/owner action.
    """
    with (
        _app_conn() as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute("CREATE TABLE public.rogue_table (id int)")


def test_app_role_cannot_create_role():
    """The negative check to match the rolcreaterole=False attribute:
    the restricted role cannot create another role even if it tries."""
    with (
        _app_conn() as conn,
        conn.cursor() as cur,
        pytest.raises(psycopg.errors.InsufficientPrivilege),
    ):
        cur.execute("CREATE ROLE rogue_role LOGIN PASSWORD 'x'")


def test_mcp_service_user_cannot_log_in(client):
    """The MCP identity's password is unusable — login always fails.

    Uses ``client`` only (no ``tokens`` fixture): the login rate limit
    is 5 attempts per 60s per IP, and the tokens fixture already spends
    all five.
    """
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "mcp-service@ap-invoice.internal", "password": "anything"},
    )
    assert resp.status_code == 401


def test_mcp_store_reads_demo_only_and_rejects_unmembered_tenant(client, tokens, monkeypatch):
    """The MCP store sees the demo tenant and nothing else.

    Runs through the app role (the ``client`` fixture patches the
    store's connection onto APP_TEST_DSN): the store sets the MCP
    service user's RLS context, so an other-tenant invoice is simply
    not there, and a tenant the service user has no membership in
    fails loudly in resolve_tenant_id.
    """
    from ap_invoice.mcp_server import store

    resp = upload_invoice(
        client, tokens["clerk@demo.test"], content=b"demo invoice", filename="demo.txt"
    )
    assert resp.status_code == 202, resp.text
    demo_id = resp.json()["id"]
    _demo_id, other_id = _seed_two_tenant_invoices()

    assert store.get_invoice_data(str(demo_id))["found"] is True
    assert store.get_invoice_data(str(other_id))["found"] is False

    monkeypatch.setenv("AP_TENANT_ID", str(OTHER_TENANT))
    with pytest.raises(LookupError, match="no membership"):
        store.get_invoice_data(str(demo_id))


def test_api_file_download_cross_tenant_is_404_as_app_role(client, tokens):
    """File download is tenant-scoped too, through the app role."""
    resp = upload_invoice(
        client, tokens["clerk@demo.test"], content=b"secret invoice", filename="s.txt"
    )
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]

    own = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert own.status_code == 200
    assert own.content == b"secret invoice"

    other = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["other@demo.test"]),
    )
    assert other.status_code == 404
