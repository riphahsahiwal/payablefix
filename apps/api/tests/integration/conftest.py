"""Integration fixtures: real local Postgres (ap_invoice_test).

The schema is rebuilt from the migration files once per session; each
test starts from a truncated DB with the demo tenant + users + a small
master-data set. No mocks of the database (TESTING.md §5).
"""

from pathlib import Path
from secrets import token_hex
from uuid import UUID, uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient

from ap_invoice.api.deps import rate_limiter
from ap_invoice.auth import hash_password
from ap_invoice.config import settings
from ap_invoice.db import close_pool, get_conn, set_rls_context
from ap_invoice.main import app
from ap_invoice.mcp_server.store import MCP_SERVICE_USER_ID

ROOT = Path(__file__).resolve().parents[4]
MIGRATIONS = ROOT / "supabase" / "migrations"
TEST_DSN = "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test"
# The app role's password for the TEST database. Single source of truth
# is the repo-root .env DATABASE_URL (the app-role DSN); if .env is
# absent, this test-only constant is used and the role password is set
# to it. The value is local-test-only and must never be a real secret.
_TEST_APP_ROLE_PASSWORD_FALLBACK = "test-app-role-password-do-not-use-in-production"


def _resolve_app_role_password() -> str:
    """App-role password: repo .env DATABASE_URL when present, else the
    test-only constant. Dev and test share one cluster role, so the
    .env value keeps both working after the test run sets the password.
    """
    import re

    env_file = ROOT / ".env"
    if env_file.exists():
        m = re.search(
            r"DATABASE_URL=postgresql://ap_invoice_app:([^@]+)@",
            env_file.read_text(),
        )
        if m:
            return m.group(1)
    return _TEST_APP_ROLE_PASSWORD_FALLBACK


APP_ROLE_PASSWORD = _resolve_app_role_password()
APP_TEST_DSN = f"postgresql://ap_invoice_app:{APP_ROLE_PASSWORD}@127.0.0.1:5432/ap_invoice_test"

DEMO_TENANT = UUID("11111111-1111-4111-8111-111111111111")
OTHER_TENANT = UUID("22222222-2222-4222-8222-222222222222")
CLERK = UUID("33333333-3333-4333-8333-333333333331")
APPROVER = UUID("33333333-3333-4333-8333-333333333332")
ADMIN = UUID("33333333-3333-4333-8333-333333333333")
VIEWER = UUID("33333333-3333-4333-8333-333333333334")
OTHER_USER = UUID("33333333-3333-4333-8333-333333333335")

TABLES = [
    "approvals",
    "exceptions",
    "match_results",
    "extraction_runs",
    "invoice_lines",
    "invoices",
    "erp_postings",
    "audit_events",
    "grn_lines",
    "goods_receipts",
    "po_lines",
    "purchase_orders",
    "contract_prices",
    "contracts",
    "vendors",
    "tenant_settings",
    "memberships",
    "tenants",
    "llm_calls",
    "jobs",
    "revoked_tokens",
    "evaluation_invites",
    "evaluation_feedback",
]


def _assert_test_env_ready() -> None:
    """Fail the whole session before touching anything if port 5432
    is not this project's cluster or the app role cannot connect.
    This runs BEFORE _apply_migrations drops any schema: without it
    a wrong-cluster run would fail with a misleading auth error (or
    worse, drop a schema in a cluster it should never have touched).
    See scripts/check_test_env.py and docs/testing/TEST_ENVIRONMENT.md.
    """
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from check_test_env import check

    problems = check("ap_invoice_test", TEST_DSN)
    if problems:
        raise RuntimeError("test environment not ready:\n" + "\n".join(problems))


def _apply_migrations() -> None:
    _assert_test_env_ready()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("DROP SCHEMA IF EXISTS public CASCADE")
        # The auth stub lives in its own schema; public-only drops
        # leave auth.users behind and the stub then fails to create.
        cur.execute("DROP SCHEMA IF EXISTS auth CASCADE")
        cur.execute("CREATE SCHEMA public")
        cur.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')
        for name in (
            "20261114130000_auth_stub.sql",
            "20261114120000_v1_core_schema.sql",
            "20261114130001_tenant_settings.sql",
            "20261114130002_fix_memberships_rls.sql",
            "20261114130003_explanation_source.sql",
            "20261115130000_force_rls_app_role.sql",
            "20261115130001_fix_auth_uid_empty_claims.sql",
            "20261123120000_decider_membership_lookup.sql",
            "20261123120001_membership_lookup_revoke_anon.sql",
            "20261123120002_auth_user_by_id_revoke_anon.sql",
            "20261125120000_p5_financial_policy.sql",
            "20261125120000_session_revocation.sql",
            "20261125120001_membership_limit_admin.sql",
            "20261125120002_set_approval_limit_revoke_anon.sql",
            "20261125120003_auth_user_credential_revoke_anon.sql",
            "20261129120001_evaluation_trials.sql",
            "20261129120002_evaluation_two_seats_supabase.sql",
            "20261129120003_evaluation_trial_seat_ambiguity_fix.sql",
            "20261129120004_evaluation_trial_seat_ambiguity_fix2.sql",
            "20261130120000_evaluation_operator_role.sql",
            "20261218120000_serialize_trial_seats.sql",
            "20261218130000_trial_permissions.sql",
        ):
            cur.execute((MIGRATIONS / name).read_text())
        # Record the same tracking db-migrate.sh uses, so a later
        # `bash scripts/db-migrate.sh` sees this rebuilt schema as
        # up to date instead of trying to re-apply the auth stub and
        # failing on "relation users already exists".
        cur.execute(
            "CREATE TABLE IF NOT EXISTS public.schema_migrations"
            " (filename TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
        for name in (
            "20261114130000_auth_stub.sql",
            "20261114120000_v1_core_schema.sql",
            "20261114130001_tenant_settings.sql",
            "20261114130002_fix_memberships_rls.sql",
            "20261114130003_explanation_source.sql",
            "20261115130000_force_rls_app_role.sql",
            "20261115130001_fix_auth_uid_empty_claims.sql",
            "20261123120000_decider_membership_lookup.sql",
            "20261123120001_membership_lookup_revoke_anon.sql",
            "20261123120002_auth_user_by_id_revoke_anon.sql",
            "20261125120000_p5_financial_policy.sql",
            "20261125120000_session_revocation.sql",
            "20261125120001_membership_limit_admin.sql",
            "20261125120002_set_approval_limit_revoke_anon.sql",
            "20261125120003_auth_user_credential_revoke_anon.sql",
            "20261129120001_evaluation_trials.sql",
            "20261129120002_evaluation_two_seats_supabase.sql",
            "20261129120003_evaluation_trial_seat_ambiguity_fix.sql",
            "20261129120004_evaluation_trial_seat_ambiguity_fix2.sql",
            "20261130120000_evaluation_operator_role.sql",
            "20261218120000_serialize_trial_seats.sql",
            "20261218130000_trial_permissions.sql",
        ):
            cur.execute(
                "INSERT INTO public.schema_migrations (filename) VALUES (%s)"
                " ON CONFLICT DO NOTHING",
                (name,),
            )
    _setup_app_role()


def _setup_app_role() -> None:
    """Create the non-superuser app role (if missing) and grant it the
    test database's tables/functions (scripts/db-create-app-role.sql).

    The role is cluster-level, so a previous run may have created it
    with a different password: set the password to the resolved value
    first, then run the script (which keeps an existing password and
    re-applies the grants). Without this, the app-under-test could not
    connect after a db-reset or a manual role creation.
    """
    import os
    import shutil
    import subprocess

    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_roles WHERE rolname = 'ap_invoice_app'")
        if cur.fetchone():
            # ALTER ROLE takes the password as a literal, not a
            # parameter (Postgres rejects $1 there) — compose it with
            # sql.Literal so quoting is always safe.
            from psycopg import sql

            cur.execute(
                sql.SQL("ALTER ROLE ap_invoice_app WITH PASSWORD {}").format(
                    sql.Literal(APP_ROLE_PASSWORD)
                )
            )
    psql = shutil.which("psql")
    if psql is None:
        raise RuntimeError(
            "psql not found on PATH; the app-role setup needs it "
            "(see scripts/db-create-app-role.sql)"
        )
    env = {**os.environ, "PGPASSWORD": "postgres"}
    result = subprocess.run(
        [
            psql,
            "-h",
            "127.0.0.1",
            "-U",
            "postgres",
            "-d",
            "ap_invoice_test",
            "-v",
            f"app_password={APP_ROLE_PASSWORD}",
            "-q",
            "-v",
            "ON_ERROR_STOP=1",
            "-f",
            str(ROOT / "scripts" / "db-create-app-role.sql"),
        ],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("db-create-app-role.sql failed for ap_invoice_test:\n" + result.stderr)


def _seed_base(conn: psycopg.Connection) -> None:
    pw = hash_password("demo1234")
    with conn.cursor() as cur:
        for tenant_id, name in (
            (DEMO_TENANT, "Demo Traders"),
            (OTHER_TENANT, "Other Traders"),
        ):
            cur.execute(
                "INSERT INTO public.tenants (id, name, is_synthetic) VALUES (%s, %s, true)",
                (tenant_id, name),
            )
        for user_id, email in (
            (CLERK, "clerk@demo.test"),
            (APPROVER, "approver@demo.test"),
            (ADMIN, "admin@demo.test"),
            (VIEWER, "viewer@demo.test"),
            (OTHER_USER, "other@demo.test"),
        ):
            cur.execute(
                "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
                (user_id, email, pw),
            )
        for user_id, role, limit in (
            (CLERK, "ap_clerk", None),
            (APPROVER, "approver", "500000.00"),
            # Phase 4a (FR-38): the seeded demo admin holds a finite
            # limit (PKR 10,000,000, same as scripts/seed.py). The
            # approval limit now binds admin exactly as approvers, so
            # a NULL limit here would make the seeded admin unable to
            # approve anything — and would break the guard tests that
            # probe currency/total checks through the admin token
            # (the limit check runs before the currency check).
            (ADMIN, "admin", "10000000.00"),
            (VIEWER, "viewer", None),
        ):
            cur.execute(
                "INSERT INTO public.memberships"
                " (user_id, tenant_id, role, approval_limit)"
                " VALUES (%s, %s, %s, %s)",
                (user_id, DEMO_TENANT, role, limit),
            )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role) VALUES (%s, %s, 'admin')",
            (OTHER_USER, OTHER_TENANT),
        )
        # MCP service user (migration 20261115130000): the read-only
        # product server acts as this user; it needs a membership in
        # the demo tenant for the RLS policies to let it read. The
        # password hash is deliberately unusable, as in the migration
        # — this user can never log in through /auth/login.
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
            (
                MCP_SERVICE_USER_ID,
                "mcp-service@ap-invoice.internal",
                "UNUSABLE-SERVICE-ACCOUNT",
            ),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role) VALUES (%s, %s, 'viewer')",
            (MCP_SERVICE_USER_ID, DEMO_TENANT),
        )


@pytest.fixture(scope="session", autouse=True)
def _db_schema():
    _apply_migrations()
    yield
    close_pool()


@pytest.fixture(autouse=True)
def _reset_db(monkeypatch):
    # Exercise the stub with a fresh HS256 signing key in every isolated test.
    monkeypatch.setattr(settings, "jwt_secret", token_hex(32))
    # The previous test's app may have left app-role connections in the
    # pool; drop them so this reset runs as the superuser DSN.
    close_pool()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "TRUNCATE " + ", ".join(f"public.{t}" for t in TABLES) + " RESTART IDENTITY CASCADE"
            )
            cur.execute("TRUNCATE auth.users CASCADE")
        _seed_base(conn)
    rate_limiter._hits.clear()
    yield


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Test client with uploads isolated to a temp storage dir.

    The app under test connects as the non-superuser app role
    (APP_TEST_DSN), never as the superuser — that is the point of the
    Phase 2 cross-tenant tests. The pool is dropped before and after
    so no superuser connection survives into the test (and no app-role
    connection survives into the next test's superuser reset).
    """
    monkeypatch.setattr(settings, "storage_dir", str(tmp_path / "storage"))
    monkeypatch.setattr(settings, "database_url", APP_TEST_DSN)
    close_pool()
    yield TestClient(app, raise_server_exceptions=False)
    close_pool()


@pytest.fixture()
def tokens(client):
    """Bearer tokens for the four demo users."""
    out = {}
    for email in (
        "clerk@demo.test",
        "approver@demo.test",
        "admin@demo.test",
        "viewer@demo.test",
        "other@demo.test",
    ):
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "demo1234"},
        )
        assert resp.status_code == 200, resp.text
        out[email] = resp.json()["access_token"]
    return out


def auth_headers(token: str) -> dict[str, str]:
    """Authorization header for a token."""
    return {"Authorization": f"Bearer {token}"}


def make_master_data(price: str = "1000", qty: str = "100") -> dict[str, UUID]:
    """One vendor + PO + GRN + contract price (all consistent).

    Returns ids: vendor_id, po_id, po_line_id, contract_id.
    """
    vendor_id = uuid4()
    po_id = uuid4()
    po_line_id = uuid4()
    contract_id = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name, tax_id)"
                " VALUES (%s, %s, 'Alpha Steel Ltd', 'NTN-1000000')",
                (vendor_id, DEMO_TENANT),
            )
            cur.execute(
                "INSERT INTO public.purchase_orders"
                " (id, tenant_id, vendor_id, po_number, currency, status)"
                " VALUES (%s, %s, %s, 'PO-1', 'PKR', 'open')",
                (po_id, DEMO_TENANT, vendor_id),
            )
            cur.execute(
                "INSERT INTO public.po_lines"
                " (id, tenant_id, po_id, line_no, sku, description, qty,"
                "  unit_price, tax_rate)"
                " VALUES (%s, %s, %s, 1, 'RB-100', 'RB-100 supply', %s, %s, 0.18)",
                (po_line_id, DEMO_TENANT, po_id, qty, price),
            )
            grn_id = uuid4()
            cur.execute(
                "INSERT INTO public.goods_receipts"
                " (id, tenant_id, po_id, grn_number) VALUES (%s, %s, %s, 'GRN-1')",
                (grn_id, DEMO_TENANT, po_id),
            )
            cur.execute(
                "INSERT INTO public.grn_lines"
                " (id, tenant_id, grn_id, po_line_id, qty_received)"
                " VALUES (%s, %s, %s, %s, %s)",
                (uuid4(), DEMO_TENANT, grn_id, po_line_id, qty),
            )
            cur.execute(
                "INSERT INTO public.contracts"
                " (id, tenant_id, vendor_id, contract_no, valid_from, valid_to)"
                " VALUES (%s, %s, %s, 'C-1', '2026-01-01', '2026-12-31')",
                (contract_id, DEMO_TENANT, vendor_id),
            )
            cur.execute(
                "INSERT INTO public.contract_prices"
                " (id, tenant_id, contract_id, sku, agreed_unit_price,"
                "  valid_from, valid_to, clause_ref)"
                " VALUES (%s, %s, %s, 'RB-100', %s, '2026-01-01',"
                "  '2026-12-31', 'cl.5.1')",
                (uuid4(), DEMO_TENANT, contract_id, price),
            )
    return {
        "vendor_id": vendor_id,
        "po_id": po_id,
        "po_line_id": po_line_id,
        "contract_id": contract_id,
    }


def extraction_dict(
    unit_price: str = "1000",
    qty: str = "100",
    vendor_name: str = "Alpha Steel Ltd",
    po_number: str = "PO-1",
    invoice_number: str = "INV-1",
) -> dict:
    """Canned extraction result for one line at the given price/qty."""
    from decimal import Decimal

    amount = (Decimal(qty) * Decimal(unit_price)).quantize(Decimal("0.0001"))
    subtotal = amount
    tax = (subtotal * Decimal("0.18")).quantize(Decimal("0.0001"))
    total = (subtotal + tax).quantize(Decimal("0.0001"))
    return {
        "vendor_name": vendor_name,
        "invoice_number": invoice_number,
        "invoice_date": "2026-11-02",
        "po_number": po_number,
        "currency": "PKR",
        "subtotal": str(subtotal),
        "tax_total": str(tax),
        "total": str(total),
        "lines": [
            {
                "line_no": 1,
                "sku": "RB-100",
                "description": "RB-100 supply",
                "qty": qty,
                "unit_price": unit_price,
                "amount": str(amount),
                "tax_rate": "0.18",
                "bbox": None,
            }
        ],
        "field_confidence": {},
        "field_bbox": {"invoice_number": [10, 10, 200, 30]},
        "method": "text_layer",
        "raw_text": f"{invoice_number}\n{vendor_name}\n{po_number}\nRB-100 {qty} x {unit_price}",
    }


def upload_invoice(
    client, token: str, content: bytes = b"fake invoice text", filename: str = "inv-1.txt"
):
    """POST /invoices with a file upload."""
    return client.post(
        "/api/v1/invoices",
        files={"file": (filename, content, "text/plain")},
        headers=auth_headers(token),
    )
