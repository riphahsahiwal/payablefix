"""DB-backed tests for the product MCP server (six read-only tools).

Setup (module-scoped, idempotent — safe to re-run):

- Connects to ``ap_invoice_test`` (``TEST_DATABASE_URL`` env or the
  local-dev default). If the database is unreachable, or the v1
  migration cannot be applied, every test in this module is SKIPPED
  with the reason — never reported as passing.
- Creates the ``auth`` schema stub (``auth.users`` + ``auth.uid()``)
  that the v1 migration's foreign keys and RLS policies need. This is
  test-database setup only; the backend-owned auth-stub *migration file*
  is a separate deliverable.
- Applies ``supabase/migrations/20261114120000_v1_core_schema.sql`` if
  the tables do not exist yet, then seeds one demo tenant ("Demo
  Traders") with a vendor, PO, GRN, contract price, invoice, match
  result and exception, plus a second tenant for isolation checks.
  Seeding uses fixed UUIDs + ``ON CONFLICT DO NOTHING``.

The store under test reads ``settings.database_url`` at call time, so
the fixture patches it to the test database for the whole module.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from pathlib import Path
from typing import Any

import pytest

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test",
)

ROOT = Path(__file__).resolve().parents[4]
MIGRATION = ROOT / "supabase" / "migrations" / "20261114120000_v1_core_schema.sql"

AUTH_STUB_SQL = """
CREATE SCHEMA IF NOT EXISTS auth;
CREATE TABLE IF NOT EXISTS auth.users (
  id uuid primary key,
  email text unique not null,
  password_hash text not null,
  created_at timestamptz not null default now()
);
CREATE OR REPLACE FUNCTION auth.uid() RETURNS uuid LANGUAGE sql STABLE AS $$
  SELECT (nullif(current_setting('request.jwt.claims', true), '')::jsonb
          ->> 'sub')::uuid;
$$;
"""

TENANT_DEMO = uuid.UUID("11111111-1111-4111-8111-111111111111")
TENANT_OTHER = uuid.UUID("22222222-2222-4222-8222-222222222222")
VENDOR_DEMO = uuid.UUID("33333333-3333-4333-8333-333333333333")
VENDOR_OTHER = uuid.UUID("44444444-4444-4444-8444-444444444444")
PO_DEMO = uuid.UUID("55555555-5555-4555-8555-555555555555")
PO_LINE_1 = uuid.UUID("66666666-6666-4666-8666-666666666666")
PO_LINE_2 = uuid.UUID("77777777-7777-4777-8777-777777777777")
GRN_DEMO = uuid.UUID("88888888-8888-4888-8888-888888888888")
GRN_LINE_1 = uuid.UUID("99999999-9999-4999-8999-999999999999")
CONTRACT_DEMO = uuid.UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
CONTRACT_PRICE = uuid.UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")
INVOICE_DEMO = uuid.UUID("cccccccc-cccc-4ccc-8ccc-cccccccccccc")
INVOICE_LINE_1 = uuid.UUID("dddddddd-dddd-4ddd-8ddd-dddddddddddd")
INVOICE_OTHER = uuid.UUID("eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee")
MATCH_DEMO = uuid.UUID("ffffffff-1111-4111-8111-111111111111")
EXCEPTION_DEMO = uuid.UUID("12345678-1234-4123-8123-123456789012")


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


@pytest.fixture()
def mcp_db() -> Any:
    """Prepare ap_invoice_test and patch the store onto it. Skips if down.

    Function-scoped (re-seeds before every test): the integration suite
    shares this database and truncates it per test, so a module-scoped
    seed can be wiped by tests running before/after this module. All
    seed statements are idempotent (fixed UUIDs + ON CONFLICT DO NOTHING
    / existence checks).
    """
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ImportError as exc:  # pragma: no cover - environment problem
        pytest.skip(f"psycopg unavailable: {exc}")
    try:
        conn = psycopg.connect(TEST_DATABASE_URL, row_factory=dict_row)
    except psycopg.Error as exc:
        pytest.skip(f"ap_invoice_test database unavailable: {exc}")
    try:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(AUTH_STUB_SQL)
            cur.execute("SELECT to_regclass('public.tenants') AS t")
            if cur.fetchone()["t"] is None:
                try:
                    cur.execute(MIGRATION.read_text())
                except psycopg.Error as exc:
                    pytest.skip(f"v1 migration could not be applied: {exc}")
            # Tenants (look up by name first: the backend seed may own them).
            cur.execute("SELECT id FROM public.tenants WHERE name = 'Demo Traders' LIMIT 1")
            row = cur.fetchone()
            tenant_demo = uuid.UUID(str(row["id"])) if row else TENANT_DEMO
            if row is None:
                cur.execute(
                    "INSERT INTO public.tenants (id, name, is_synthetic) "
                    "VALUES (%s, 'Demo Traders', true) ON CONFLICT (id) DO NOTHING",
                    (str(TENANT_DEMO),),
                )
            cur.execute("SELECT id FROM public.tenants WHERE name = 'Other Traders' LIMIT 1")
            row = cur.fetchone()
            tenant_other = uuid.UUID(str(row["id"])) if row else TENANT_OTHER
            if row is None:
                cur.execute(
                    "INSERT INTO public.tenants (id, name, is_synthetic) "
                    "VALUES (%s, 'Other Traders', true) ON CONFLICT (id) DO NOTHING",
                    (str(TENANT_OTHER),),
                )
            # MCP service user (migration 20261115130000): the store
            # sets its RLS context to this user and resolve_tenant_id
            # requires a membership in the demo tenant. Without it
            # every tool call fails loudly instead of reading.
            from ap_invoice.mcp_server.store import MCP_SERVICE_USER_ID

            cur.execute(
                "INSERT INTO auth.users (id, email, password_hash) "
                "VALUES (%s, 'mcp-service@ap-invoice.internal', "
                "'UNUSABLE-SERVICE-ACCOUNT') ON CONFLICT (id) DO NOTHING",
                (str(MCP_SERVICE_USER_ID),),
            )
            cur.execute(
                "INSERT INTO public.memberships (user_id, tenant_id, role) "
                "VALUES (%s, %s, 'viewer') ON CONFLICT DO NOTHING",
                (str(MCP_SERVICE_USER_ID), str(tenant_demo)),
            )
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name, tax_id) "
                "VALUES (%s, %s, 'Alpha Steel Ltd', 'TAX-ALPHA-001') "
                "ON CONFLICT (id) DO NOTHING",
                (str(VENDOR_DEMO), str(tenant_demo)),
            )
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name, tax_id) "
                "VALUES (%s, %s, 'Beta Traders', 'TAX-BETA-001') "
                "ON CONFLICT (id) DO NOTHING",
                (str(VENDOR_OTHER), str(tenant_other)),
            )
            cur.execute(
                "INSERT INTO public.purchase_orders "
                "(id, tenant_id, vendor_id, po_number, currency, status, issued_on) "
                "VALUES (%s, %s, %s, 'PO-2026-001', 'PKR', 'open', '2026-10-20') "
                "ON CONFLICT (id) DO NOTHING",
                (str(PO_DEMO), str(tenant_demo), str(VENDOR_DEMO)),
            )
            cur.execute(
                "INSERT INTO public.po_lines "
                "(id, tenant_id, po_id, line_no, sku, description, qty, "
                " unit_price, tax_rate) VALUES "
                "(%s, %s, %s, 1, 'RB-12MM', 'Rebar 12mm', 100, 11000.0000, 0.1800), "
                "(%s, %s, %s, 2, 'RB-16MM', 'Rebar 16mm', 50, 15000.0000, 0.1800) "
                "ON CONFLICT (id) DO NOTHING",
                (
                    str(PO_LINE_1),
                    str(tenant_demo),
                    str(PO_DEMO),
                    str(PO_LINE_2),
                    str(tenant_demo),
                    str(PO_DEMO),
                ),
            )
            cur.execute(
                "INSERT INTO public.goods_receipts "
                "(id, tenant_id, po_id, grn_number, received_on) "
                "VALUES (%s, %s, %s, 'GRN-2026-001', '2026-11-02') "
                "ON CONFLICT (id) DO NOTHING",
                (str(GRN_DEMO), str(tenant_demo), str(PO_DEMO)),
            )
            cur.execute(
                "INSERT INTO public.grn_lines (id, tenant_id, grn_id, po_line_id, "
                "qty_received) VALUES (%s, %s, %s, %s, 100) "
                "ON CONFLICT (id) DO NOTHING",
                (str(GRN_LINE_1), str(tenant_demo), str(GRN_DEMO), str(PO_LINE_1)),
            )
            cur.execute(
                "INSERT INTO public.contracts "
                "(id, tenant_id, vendor_id, contract_no, valid_from, valid_to) "
                "VALUES (%s, %s, %s, 'C-2026-04', '2026-01-01', '2026-12-31') "
                "ON CONFLICT (id) DO NOTHING",
                (str(CONTRACT_DEMO), str(tenant_demo), str(VENDOR_DEMO)),
            )
            cur.execute(
                "INSERT INTO public.contract_prices "
                "(id, tenant_id, contract_id, sku, agreed_unit_price, "
                " valid_from, valid_to, clause_ref) "
                "VALUES (%s, %s, %s, 'RB-12MM', 11000.0000, "
                " '2026-01-01', '2026-12-31', 'C-2026-04 cl.5.2') "
                "ON CONFLICT (id) DO NOTHING",
                (str(CONTRACT_PRICE), str(tenant_demo), str(CONTRACT_DEMO)),
            )
            cur.execute(
                "INSERT INTO public.invoices "
                "(id, tenant_id, vendor_id, invoice_number, invoice_date, "
                " currency, subtotal, tax_total, total, status, file_sha256, "
                " storage_path) VALUES (%s, %s, %s, 'AS-2291', '2026-11-02', "
                " 'PKR', 1250000.0000, 225000.0000, 1475000.0000, 'exception', "
                " %s, 'test/AS-2291.pdf') ON CONFLICT (id) DO NOTHING",
                (
                    str(INVOICE_DEMO),
                    str(tenant_demo),
                    str(VENDOR_DEMO),
                    _sha("test-invoice-as-2291"),
                ),
            )
            cur.execute(
                "INSERT INTO public.invoice_lines "
                "(id, tenant_id, invoice_id, line_no, sku, description, qty, "
                " unit_price, amount, tax_rate) VALUES "
                "(%s, %s, %s, 1, 'RB-12MM', 'Rebar 12mm', "
                " 100, 12500.0000, 1250000.0000, 0.1800) "
                "ON CONFLICT (id) DO NOTHING",
                (str(INVOICE_LINE_1), str(tenant_demo), str(INVOICE_DEMO)),
            )
            cur.execute(
                "INSERT INTO public.invoices "
                "(id, tenant_id, vendor_id, invoice_number, invoice_date, "
                " currency, subtotal, tax_total, total, status, file_sha256, "
                " storage_path) VALUES (%s, %s, %s, 'BT-100', '2026-11-03', "
                " 'PKR', 5000.0000, 900.0000, 5900.0000, 'matched', "
                " %s, 'test/BT-100.pdf') ON CONFLICT (id) DO NOTHING",
                (
                    str(INVOICE_OTHER),
                    str(tenant_other),
                    str(VENDOR_OTHER),
                    _sha("test-invoice-bt-100"),
                ),
            )
            cur.execute(
                "SELECT id FROM public.match_results WHERE invoice_id = %s LIMIT 1",
                (str(INVOICE_DEMO),),
            )
            if cur.fetchone() is None:
                cur.execute(
                    "INSERT INTO public.match_results "
                    "(id, tenant_id, invoice_id, engine_version, rules_version, "
                    " outcome, details) VALUES (%s, %s, %s, '0.3.0', '2026.11.1', "
                    " 'exception', '{}'::jsonb)",
                    (str(MATCH_DEMO), str(tenant_demo), str(INVOICE_DEMO)),
                )
            cur.execute(
                "SELECT id FROM public.exceptions "
                "WHERE invoice_id = %s AND reason_code = 'PRICE_ABOVE_CONTRACT' "
                "LIMIT 1",
                (str(INVOICE_DEMO),),
            )
            if cur.fetchone() is None:
                cur.execute(
                    "INSERT INTO public.exceptions "
                    "(id, tenant_id, invoice_id, match_result_id, reason_code, "
                    " severity, variance_amount, evidence, status) VALUES "
                    "(%s, %s, %s, %s, 'PRICE_ABOVE_CONTRACT', 'high', 150000.0000, "
                    " %s::jsonb, 'open')",
                    (
                        str(EXCEPTION_DEMO),
                        str(tenant_demo),
                        str(INVOICE_DEMO),
                        str(MATCH_DEMO),
                        json.dumps(
                            {
                                "invoice_unit_price": "12500.0000",
                                "contract_price": "11000.0000",
                                "sku": "RB-12MM",
                                "clause_ref": "C-2026-04 cl.5.2",
                            }
                        ),
                    ),
                )
    finally:
        conn.close()

    # Point the store at the test database for this test. The fixture is
    # function-scoped, so it cannot use the function-scoped ``monkeypatch``
    # fixture — save and restore the values manually instead.
    import ap_invoice.config as config_module

    original_url = config_module.settings.database_url
    original_tenant_env = os.environ.pop("AP_TENANT_ID", None)
    config_module.settings.database_url = TEST_DATABASE_URL
    try:
        yield {
            "tenant_demo": tenant_demo,
            "tenant_other": tenant_other,
        }
    finally:
        config_module.settings.database_url = original_url
        if original_tenant_env is not None:
            os.environ["AP_TENANT_ID"] = original_tenant_env
        else:
            os.environ.pop("AP_TENANT_ID", None)


pytestmark = pytest.mark.usefixtures("mcp_db")


def _audit_max_id(tenant_id: uuid.UUID) -> int:
    import psycopg

    with psycopg.connect(TEST_DATABASE_URL) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT coalesce(max(id), 0) FROM public.audit_events WHERE tenant_id = %s",
            (str(tenant_id),),
        )
        row = cur.fetchone()
        assert row is not None
        return int(row[0])


def test_get_invoice_returns_invoice_lines_match_and_exceptions() -> None:
    from ap_invoice.mcp_server import store

    result = store.get_invoice_data(str(INVOICE_DEMO))
    assert result["found"] is True
    assert result["invoice"]["invoice_number"] == "AS-2291"
    assert result["invoice"]["vendor_name"] == "Alpha Steel Ltd"
    assert result["invoice"]["total"] == "1475000.0000"
    assert len(result["lines"]) == 1
    assert result["lines"][0]["sku"] == "RB-12MM"
    assert result["match_result"]["outcome"] == "exception"
    assert len(result["exceptions"]) == 1
    assert result["exceptions"][0]["reason_code"] == "PRICE_ABOVE_CONTRACT"


def test_get_invoice_unknown_id_returns_not_found() -> None:
    from ap_invoice.mcp_server import store

    result = store.get_invoice_data("12345678-0000-4000-8000-000000000000")
    assert result["found"] is False


def test_get_invoice_invalid_uuid_raises() -> None:
    from ap_invoice.mcp_server import store

    with pytest.raises(ValueError, match="not a valid UUID"):
        store.get_invoice_data("not-a-uuid")


def test_get_purchase_order_returns_po_and_lines() -> None:
    from ap_invoice.mcp_server import store

    result = store.get_purchase_order_data("PO-2026-001")
    assert result["found"] is True
    assert result["purchase_order"]["currency"] == "PKR"
    assert result["purchase_order"]["vendor_name"] == "Alpha Steel Ltd"
    assert [line["sku"] for line in result["lines"]] == ["RB-12MM", "RB-16MM"]
    assert store.get_purchase_order_data("PO-NOPE")["found"] is False


def test_get_goods_receipts_returns_grn_lines_with_sku() -> None:
    from ap_invoice.mcp_server import store

    result = store.get_goods_receipts_data("PO-2026-001")
    assert result["found"] is True
    assert len(result["goods_receipts"]) == 1
    grn = result["goods_receipts"][0]
    assert grn["grn"]["grn_number"] == "GRN-2026-001"
    assert grn["lines"][0]["sku"] == "RB-12MM"
    assert grn["lines"][0]["qty_received"] == "100"
    assert store.get_goods_receipts_data("PO-NOPE")["found"] is False


def test_get_contract_price_valid_on_date() -> None:
    from ap_invoice.mcp_server import store

    result = store.get_contract_price_data(str(VENDOR_DEMO), "RB-12MM", "2026-11-02")
    assert result["found"] is True
    price = result["contract_price"]
    assert price["agreed_unit_price"] == "11000.0000"
    assert price["clause_ref"] == "C-2026-04 cl.5.2"
    assert price["contract_no"] == "C-2026-04"
    # Outside the validity window: no price.
    assert (
        store.get_contract_price_data(str(VENDOR_DEMO), "RB-12MM", "2027-06-01")["found"] is False
    )
    assert store.get_contract_price_data(str(VENDOR_DEMO), "NO-SKU", "2026-11-02")["found"] is False


def test_check_duplicate_finds_candidate_with_total_match() -> None:
    from ap_invoice.mcp_server import store

    result = store.check_duplicate_data(str(VENDOR_DEMO), "AS-2291", "1475000.0000")
    assert len(result["candidates"]) == 1
    assert result["candidates"][0]["total_matches"] is True
    # Same number, different total: candidate listed, total does not match.
    mismatch = store.check_duplicate_data(str(VENDOR_DEMO), "AS-2291", "1.0000")
    assert mismatch["candidates"][0]["total_matches"] is False
    # Unknown invoice number: no candidates.
    assert store.check_duplicate_data(str(VENDOR_DEMO), "NOPE-1", "1.0000")["candidates"] == []


def test_get_exception_evidence_returns_bundle(mcp_db: dict[str, Any]) -> None:
    from ap_invoice.mcp_server import store

    result = store.get_exception_evidence_data(str(EXCEPTION_DEMO))
    assert result["found"] is True
    exc = result["exception"]
    assert exc["reason_code"] == "PRICE_ABOVE_CONTRACT"
    assert exc["invoice_number"] == "AS-2291"
    assert exc["vendor_name"] == "Alpha Steel Ltd"
    assert exc["evidence"]["contract_price"] == "11000.0000"
    assert exc["status"] == "open"
    assert (
        store.get_exception_evidence_data("12345678-0000-4000-8000-000000000000")["found"] is False
    )


def test_tool_call_writes_audit_row_and_chain_verifies(
    mcp_db: dict[str, Any],
) -> None:
    """Every tool call appends an audited row; the hash chain stays intact.

    Id-based (not count-based): other suites share this database and may
    append audit rows concurrently; the chain must verify regardless.
    """
    from ap_invoice.domain.audit import canonical_json, chain_hash
    from ap_invoice.mcp_server import store

    tenant_id = mcp_db["tenant_demo"]
    before_max_id = _audit_max_id(tenant_id)
    store.get_invoice_data(str(INVOICE_DEMO))

    import psycopg

    with psycopg.connect(TEST_DATABASE_URL) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, tenant_id, actor_id, event_type, entity_type,"
            " entity_id, payload, prev_hash, hash FROM public.audit_events "
            "WHERE tenant_id = %s ORDER BY id ASC",
            (str(tenant_id),),
        )
        rows = cur.fetchall()
    assert rows, "no audit rows found for the demo tenant"
    new_rows = [row for row in rows if row[0] > before_max_id]
    assert any(
        row[6].get("tool") == "get_invoice"
        and row[6].get("actor") == "mcp"
        and row[6].get("input") == {"invoice_id": str(INVOICE_DEMO)}
        for row in new_rows
    ), "no mcp_tool_call audit row for this get_invoice call"
    # The chain is verified with the contract's envelope formula
    # (DATABASE.md §4) — the same one write_audit and verify_chain use.
    # Rows from other suites (API-written) are in this table too, and
    # they hash the envelope, not the bare payload.
    prev: str | None = None
    for (
        _row_id,
        row_tenant,
        row_actor,
        row_event,
        row_entity_type,
        row_entity_id,
        payload,
        row_prev,
        row_hash,
    ) in rows:
        assert row_prev == prev
        envelope = {
            "tenant_id": str(row_tenant),
            "actor_id": str(row_actor) if row_actor else None,
            "event_type": row_event,
            "entity_type": row_entity_type,
            "entity_id": str(row_entity_id) if row_entity_id else None,
            "payload": payload,
        }
        assert row_hash == chain_hash(prev, canonical_json(envelope))
        prev = row_hash


def test_tenant_isolation_other_tenant_invoice_not_found() -> None:
    """Tools never leak another tenant's rows (tenant filter in SQL)."""
    from ap_invoice.mcp_server import store

    assert store.get_invoice_data(str(INVOICE_OTHER))["found"] is False
    assert store.check_duplicate_data(str(VENDOR_OTHER), "BT-100", "5900.0000")["candidates"] == []


async def test_server_lists_exactly_six_read_only_tools() -> None:
    """The server exposes exactly the six API.md §10 tools — no writes."""
    from ap_invoice.mcp_server.server import server

    tools = await server.list_tools()
    names = sorted(t.name for t in tools)
    assert names == [
        "check_duplicate",
        "get_contract_price",
        "get_exception_evidence",
        "get_goods_receipts",
        "get_invoice",
        "get_purchase_order",
    ]
    for name in names:
        assert not any(word in name for word in ("write", "update", "delete", "post", "approve"))


async def test_call_tool_through_server() -> None:
    """Calling a tool through the MCPServer API returns real data."""
    from ap_invoice.mcp_server.server import server

    result = await server.call_tool("get_invoice", {"invoice_id": str(INVOICE_DEMO)})
    text = "".join(block.text for block in result.content if hasattr(block, "text"))
    assert "AS-2291" in text
    assert "1475000.0000" in text


def test_ap_tenant_id_env_overrides_name_lookup(
    mcp_db: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """AP_TENANT_ID selects the tenant directly instead of the name lookup."""
    from ap_invoice.mcp_server import store

    monkeypatch.setenv("AP_TENANT_ID", str(mcp_db["tenant_demo"]))
    result = store.get_invoice_data(str(INVOICE_DEMO))
    assert result["found"] is True
    with pytest.raises(ValueError, match="not a valid UUID"):
        monkeypatch.setenv("AP_TENANT_ID", "not-a-uuid")
        store.get_invoice_data(str(INVOICE_DEMO))
