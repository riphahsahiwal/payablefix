"""Deterministic synthetic seed (DATABASE.md §8).

One demo tenant ("Demo Traders"), a second tenant for isolation tests,
4 demo users (password ``demo1234``, local demo only), 20 vendors,
60 POs, 80 GRNs, 15 contracts, and 24 invoices covering clean cases
and every reason code. Invoice matching reuses the real match engine.

DEV ONLY: this script TRUNCATEs the tenant tables and re-seeds from
scratch, so it is safe to re-run but must never point at real data.
Run: ``make seed`` (DATABASE_URL from the environment or root ``.env``).
"""

import hashlib
import os
import random
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID, uuid5

ROOT = Path(__file__).resolve().parents[1]

# DATABASE_URL must be set before the ap_invoice modules are imported
# (settings load at import time). The seed provisions tenants and
# memberships, which have no INSERT policy (only the provisioning path
# creates them), so it must connect as a role that bypasses RLS — the
# admin/superuser DSN, never the app role. ADMIN_DATABASE_URL wins;
# otherwise DATABASE_URL; otherwise root .env (same order).
def _read_dsn_from_env_file(key: str) -> str | None:
    _env_file = ROOT / ".env"
    if _env_file.exists():
        for _line in _env_file.read_text().splitlines():
            if _line.startswith(f"{key}="):
                return _line.split("=", 1)[1].strip()
    return None


if not os.environ.get("DATABASE_URL"):
    for _key in ("ADMIN_DATABASE_URL", "DATABASE_URL"):
        _dsn = os.environ.get(_key) or _read_dsn_from_env_file(_key)
        if _dsn:
            os.environ["DATABASE_URL"] = _dsn
            break

sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

import psycopg  # noqa: E402

from ap_invoice.auth import hash_password  # noqa: E402
from ap_invoice.db import get_conn, set_rls_context  # noqa: E402
from ap_invoice.mcp_server.store import MCP_SERVICE_USER_ID  # noqa: E402
from ap_invoice.services import audit_log  # noqa: E402
from ap_invoice.services import repo  # noqa: E402
from ap_invoice.services import exceptions as exception_service  # noqa: E402
from ap_invoice.services import erp_posting  # noqa: E402
from ap_invoice.services.invoices import _run_match_and_store  # noqa: E402
from ap_invoice.domain.settings import tolerances_from_row  # noqa: E402

NAMESPACE = UUID("00000000-0000-0000-0000-000000000001")

DEMO_TENANT_ID = UUID("11111111-1111-4111-8111-111111111111")
OTHER_TENANT_ID = UUID("22222222-2222-4222-8222-222222222222")
USERS = {
    "clerk@demo.test": (UUID("33333333-3333-4333-8333-333333333331"), "ap_clerk", None),
    "approver@demo.test": (
        UUID("33333333-3333-4333-8333-333333333332"),
        "approver",
        Decimal("500000.00"),
    ),
    "admin@demo.test": (UUID("33333333-3333-4333-8333-333333333333"), "admin", Decimal("10000000.00")),
    "viewer@demo.test": (UUID("33333333-3333-4333-8333-333333333334"), "viewer", None),
    "other@demo.test": (UUID("33333333-3333-4333-8333-333333333335"), "admin", None),
}

VENDOR_NAMES = [
    "Alpha Steel Ltd", "Lahore Textiles (Pvt) Ltd", "Karachi Cement Suppliers",
    "Punjab Packaging Co", "Indus Electronics", "Ravi River Logistics",
    "Chenab Foods Ltd", "Bolton Market Traders", "Saddar Hardware House",
    "Gulberg Office Supplies", "Faisalabad Spinners", "Multan Agro Traders",
    "Quetta Marble Works", "Hyderabad Pharma Distributors",
    "Rawalpindi Auto Parts", "Sialkot Sports Goods", "Peshawar Timber Co",
    "Islamabad IT Solutions", "Sukkur Rice Mills", "Bahawalpur Cotton Ginners",
]
SKU_PREFIX = [
    "RB", "TX", "CEM", "PKG", "ELC", "LOG", "FOD", "TRD", "HDW", "OFF",
    "SPN", "AGR", "MRB", "PHR", "AUT", "SPT", "TMB", "IT", "RCE", "CTN",
]
TAX_RATE = Decimal("0.18")


def _uuid(name: str) -> UUID:
    return uuid5(NAMESPACE, name)


def _truncate(conn: psycopg.Connection) -> None:
    tables = [
        "approvals", "exceptions", "match_results", "extraction_runs",
        "invoice_lines", "invoices", "erp_postings", "audit_events",
        "grn_lines", "goods_receipts", "po_lines", "purchase_orders",
        "contract_prices", "contracts", "vendors", "tenant_settings",
        "memberships", "tenants", "llm_calls", "jobs",
    ]
    with conn.cursor() as cur:
        cur.execute(
            "TRUNCATE " + ", ".join(f"public.{t}" for t in tables)
            + " RESTART IDENTITY CASCADE"
        )
        cur.execute("TRUNCATE auth.users CASCADE")


def _insert_users_and_tenants(conn: psycopg.Connection) -> None:
    pw = hash_password("demo1234")
    with conn.cursor() as cur:
        for tenant_id, name in (
            (DEMO_TENANT_ID, "Demo Traders"),
            (OTHER_TENANT_ID, "Other Traders"),
        ):
            cur.execute(
                "INSERT INTO public.tenants (id, name, is_synthetic)"
                " VALUES (%s, %s, true)",
                (tenant_id, name),
            )
        for email, (user_id, _role, _limit) in USERS.items():
            cur.execute(
                "INSERT INTO auth.users (id, email, password_hash)"
                " VALUES (%s, %s, %s)",
                (user_id, email, pw),
            )
        for email, (user_id, role, limit) in USERS.items():
            tenant = OTHER_TENANT_ID if email == "other@demo.test" else DEMO_TENANT_ID
            cur.execute(
                "INSERT INTO public.memberships"
                " (user_id, tenant_id, role, approval_limit)"
                " VALUES (%s, %s, %s, %s)",
                (user_id, tenant, role, limit),
            )
        # MCP service user (migration 20261115130000): the read-only
        # product server acts as this user, so it needs a membership
        # in the demo tenant for the RLS policies to let it read.
        # Least-privilege role: viewer. Password unusable by design.
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash)"
            " VALUES (%s, %s, 'UNUSABLE-SERVICE-ACCOUNT')"
            " ON CONFLICT (id) DO NOTHING",
            (MCP_SERVICE_USER_ID, "mcp-service@ap-invoice.internal"),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role)"
            " VALUES (%s, %s, 'viewer')",
            (MCP_SERVICE_USER_ID, DEMO_TENANT_ID),
        )


def _seed_master(conn: psycopg.Connection) -> dict[str, Any]:
    """Vendors, contracts, POs, GRNs. Returns lookup tables."""
    rng = random.Random(42)
    vendors: dict[str, dict[str, Any]] = {}
    with conn.cursor() as cur:
        for i, name in enumerate(VENDOR_NAMES):
            vendor_id = _uuid(f"vendor-{i}")
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name, tax_id, aliases)"
                " VALUES (%s, %s, %s, %s, %s)",
                (
                    vendor_id,
                    DEMO_TENANT_ID,
                    name,
                    f"NTN-{1000000 + i}",
                    [name.split(" ")[0]],
                ),
            )
            skus = [f"{SKU_PREFIX[i]}-{100 + j}" for j in range(3)]
            vendors[name] = {"id": vendor_id, "skus": skus}
        # Contracts for the first 15 vendors.
        for i, name in enumerate(VENDOR_NAMES[:15]):
            contract_id = _uuid(f"contract-{i}")
            cur.execute(
                "INSERT INTO public.contracts"
                " (id, tenant_id, vendor_id, contract_no, valid_from, valid_to)"
                " VALUES (%s, %s, %s, %s, %s, %s)",
                (
                    contract_id,
                    DEMO_TENANT_ID,
                    vendors[name]["id"],
                    f"C-2026-{i + 1:02d}",
                    date(2026, 1, 1),
                    date(2026, 12, 31),
                ),
            )
            for j, sku in enumerate(vendors[name]["skus"]):
                price = Decimal(str(1000 + i * 137 + j * 251))
                cur.execute(
                    "INSERT INTO public.contract_prices"
                    " (id, tenant_id, contract_id, sku, agreed_unit_price,"
                    "  valid_from, valid_to, clause_ref)"
                    " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (
                        _uuid(f"price-{i}-{j}"),
                        DEMO_TENANT_ID,
                        contract_id,
                        sku,
                        price,
                        date(2026, 1, 1),
                        date(2026, 12, 31),
                        f"cl.5.{j + 1}",
                    ),
                )
    # POs: 60, spread across vendors; GRNs: 80 (most full, some partial).
    pos: list[dict[str, Any]] = []
    with conn.cursor() as cur:
        for n in range(60):
            vendor = VENDOR_NAMES[n % 20]
            v = vendors[vendor]
            po_id = _uuid(f"po-{n}")
            po_number = f"PO-2026-{n + 1:04d}"
            cur.execute(
                "INSERT INTO public.purchase_orders"
                " (id, tenant_id, vendor_id, po_number, currency, status, issued_on)"
                " VALUES (%s, %s, %s, %s, 'PKR', %s, %s)",
                (
                    po_id,
                    DEMO_TENANT_ID,
                    v["id"],
                    po_number,
                    "closed" if n == 16 else "open",
                    date(2026, 10, 1) + timedelta(days=n),
                ),
            )
            po_lines = []
            for j, sku in enumerate(v["skus"][:2]):
                line_id = _uuid(f"po-line-{n}-{j}")
                qty = Decimal(str(10 + rng.randint(0, 90)))
                price = Decimal(str(1000 + (n % 20) * 137 + j * 251))
                cur.execute(
                    "INSERT INTO public.po_lines"
                    " (id, tenant_id, po_id, line_no, sku, description, qty,"
                    "  unit_price, tax_rate)"
                    " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (
                        line_id,
                        DEMO_TENANT_ID,
                        po_id,
                        j + 1,
                        sku,
                        f"{sku} supply",
                        qty,
                        price,
                        TAX_RATE,
                    ),
                )
                po_lines.append(
                    {"id": line_id, "line_no": j + 1, "sku": sku,
                     "qty": qty, "unit_price": price}
                )
            pos.append(
                {"id": po_id, "po_number": po_number, "vendor": vendor,
                 "lines": po_lines}
            )
        for n in range(81):
            # PO 12 gets exactly one GRN, at 50% — its invoice (full PO
            # qty) must trip QTY_EXCEEDS_GRN. Skip its second GRN (n=72).
            # n=80 is a second GRN for PO 59, keeping the total at 80.
            if n == 72:
                continue
            po = pos[59] if n == 80 else pos[n % 60]
            grn_id = _uuid(f"grn-{n}")
            cur.execute(
                "INSERT INTO public.goods_receipts"
                " (id, tenant_id, po_id, grn_number, received_on)"
                " VALUES (%s, %s, %s, %s, %s)",
                (
                    grn_id,
                    DEMO_TENANT_ID,
                    po["id"],
                    f"GRN-2026-{n + 1:04d}",
                    date(2026, 10, 5) + timedelta(days=n % 40),
                ),
            )
            for line in po["lines"]:
                # GRN 12 and 22 are partial (50% received).
                received = line["qty"] if n not in (12, 22) else line["qty"] / 2
                cur.execute(
                    "INSERT INTO public.grn_lines"
                    " (id, tenant_id, grn_id, po_line_id, qty_received)"
                    " VALUES (%s, %s, %s, %s, %s)",
                    (
                        _uuid(f"grn-line-{n}-{line['line_no']}"),
                        DEMO_TENANT_ID,
                        grn_id,
                        line["id"],
                        received,
                    ),
                )
    return {"vendors": vendors, "pos": pos}


def _line(qty: Decimal, price: Decimal, sku: str, line_no: int = 1) -> dict[str, Any]:
    amount = (qty * price).quantize(Decimal("0.0001"))
    return {
        "line_no": line_no, "sku": sku, "description": f"{sku} supply",
        "qty": qty, "unit_price": price, "amount": amount,
        "tax_rate": TAX_RATE, "bbox": None, "field_confidence": {},
    }


def _totals(lines: list[dict[str, Any]]) -> tuple[Decimal, Decimal, Decimal]:
    subtotal = sum((line["amount"] for line in lines), Decimal("0"))
    tax = sum(
        (line["amount"] * TAX_RATE for line in lines), Decimal("0")
    ).quantize(Decimal("0.0001"))
    return subtotal, tax, (subtotal + tax).quantize(Decimal("0.0001"))


def _insert_invoice(
    conn: psycopg.Connection,
    actor: UUID,
    spec: dict[str, Any],
) -> UUID:
    """Insert one seeded invoice and run the real match engine on it."""
    invoice_id = _uuid(f"invoice-{spec.get('key', spec['number'])}")
    vendor_id = spec.get("vendor_id")
    lines = spec["lines"]
    subtotal, tax, total = spec.get("totals") or _totals(lines)
    file_sha = hashlib.sha256(
        f"seed-{spec.get('key', spec['number'])}".encode()
    ).hexdigest()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, vendor_id, invoice_number, invoice_date,"
            "  currency, subtotal, tax_total, total, status, file_sha256,"
            "  storage_path, uploaded_by, confidence_min, document_type)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'uploaded',"
            "  %s, NULL, %s, %s, %s)",
            (
                invoice_id,
                DEMO_TENANT_ID,
                vendor_id,
                spec["number"],
                spec.get("invoice_date", date(2026, 11, 2)),
                spec.get("currency", "PKR"),
                subtotal,
                tax,
                total,
                file_sha,
                actor,
                spec.get("confidence_min", 0.99),
                # FR-07: a negative-total seed row is a credit note.
                "credit_note" if total < 0 else "invoice",
            ),
        )
    repo.insert_invoice_lines(conn, DEMO_TENANT_ID, invoice_id, lines)
    audit_log.write_audit(
        conn, DEMO_TENANT_ID, actor, "invoice_uploaded", "invoice",
        invoice_id, {"file_sha256": file_sha, "seed": True},
    )
    stored = repo.get_invoice_with_lines(conn, DEMO_TENANT_ID, invoice_id)
    assert stored is not None
    stored["po_number"] = spec.get("po_number")
    stored["field_confidence"] = spec.get("field_confidence", {})
    tolerances = tolerances_from_row(
        repo.get_tenant_settings_row(conn, DEMO_TENANT_ID)
    )
    _result, status = _run_match_and_store(
        conn, DEMO_TENANT_ID, actor, stored, lines, tolerances
    )
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = %s WHERE id = %s",
            (status, invoice_id),
        )
    return invoice_id


def _seed_invoices(conn: psycopg.Connection, master: dict[str, Any]) -> dict[str, UUID]:
    """24 invoices: 8 clean + one per fault/edge case. Returns id map."""
    clerk = USERS["clerk@demo.test"][0]
    vendors = master["vendors"]
    pos = master["pos"]
    ids: dict[str, UUID] = {}

    def po_lines_for(n: int) -> list[dict[str, Any]]:
        po = pos[n]
        return [
            _line(line["qty"], line["unit_price"], line["sku"], line["line_no"])
            for line in po["lines"]
        ]

    # 8 clean invoices (POs 0-7, full GRN, contract prices).
    for n in range(8):
        po = pos[n]
        ids[f"clean-{n}"] = _insert_invoice(
            conn, clerk,
            {
                "number": f"INV-2026-{100 + n}",
                "vendor_id": vendors[po["vendor"]]["id"],
                "po_number": po["po_number"],
                "lines": po_lines_for(n),
            },
        )
    # Fuzzy duplicate of clean-0 (same vendor/number/total, new file).
    po = pos[0]
    ids["duplicate"] = _insert_invoice(
        conn, clerk,
        {
            "key": "duplicate",
            "number": "INV-2026-100",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": po_lines_for(0),
        },
    )
    # Price above contract (+15% on line 1 of PO 8).
    po = pos[8]
    lines = po_lines_for(8)
    lines[0]["unit_price"] = (
        lines[0]["unit_price"] * Decimal("1.15")
    ).quantize(Decimal("0.0001"))
    lines[0]["amount"] = (
        lines[0]["qty"] * lines[0]["unit_price"]
    ).quantize(Decimal("0.0001"))
    ids["price-contract"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-200",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
        },
    )
    # Qty above GRN (PO 12 has a 50% GRN; invoice the full PO qty).
    po = pos[12]
    ids["qty-grn"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-201",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": po_lines_for(12),
        },
    )
    # Tax mismatch (tax_total understated by 1000).
    po = pos[9]
    lines = po_lines_for(9)
    subtotal, tax, total = _totals(lines)
    ids["tax"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-202",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
            "totals": (subtotal, tax - Decimal("1000"), total - Decimal("1000")),
        },
    )
    # Total mismatch (total overstated by 100).
    po = pos[10]
    lines = po_lines_for(10)
    subtotal, tax, total = _totals(lines)
    ids["total"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-203",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
            "totals": (subtotal, tax, total + Decimal("100")),
        },
    )
    # Unknown vendor, no PO.
    lines = [_line(Decimal("5"), Decimal("2000"), "UNK-001")]
    ids["unknown-vendor"] = _insert_invoice(
        conn, clerk,
        {"number": "INV-2026-204", "vendor_id": None, "lines": lines},
    )
    # Missing PO (po_number not in master data).
    po = pos[11]
    ids["missing-po"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-205",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": "PO-2026-9999",
            "lines": po_lines_for(11),
        },
    )
    # Closed PO (PO 16 is closed).
    po = pos[16]
    ids["closed-po"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-206",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": po_lines_for(16),
        },
    )
    # Currency mismatch (USD invoice against a PKR PO).
    po = pos[13]
    ids["currency"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-207",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": po_lines_for(13),
            "currency": "USD",
        },
    )
    # Low confidence on the total field.
    po = pos[14]
    ids["low-confidence"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-208",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": po_lines_for(14),
            "field_confidence": {"total": 0.5},
            "confidence_min": Decimal("0.5"),
        },
    )
    # Credit note: negative lines that reconcile.
    po = pos[15]
    lines = [
        _line(-line["qty"], line["unit_price"], line["sku"], line["line_no"])
        for line in po_lines_for(15)
    ]
    ids["credit-note"] = _insert_invoice(
        conn, clerk,
        {
            "number": "CN-2026-001",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
        },
    )
    # Price above PO only: vendor 16 has no contract, so only the PO
    # price binds. PO 36 belongs to vendor 16.
    po = pos[36]
    lines = po_lines_for(36)
    lines[0]["unit_price"] = (
        lines[0]["unit_price"] * Decimal("1.05")
    ).quantize(Decimal("0.0001"))
    lines[0]["amount"] = (
        lines[0]["qty"] * lines[0]["unit_price"]
    ).quantize(Decimal("0.0001"))
    ids["price-po"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-209",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
        },
    )
    # Qty within tolerance (101 vs 100 received on PO 20's first line;
    # PO 20 has exactly one full GRN).
    po = pos[20]
    lines = po_lines_for(20)
    lines[0]["qty"] = (lines[0]["qty"] * Decimal("1.01")).quantize(
        Decimal("0.0001")
    )
    lines[0]["amount"] = (
        lines[0]["qty"] * lines[0]["unit_price"]
    ).quantize(Decimal("0.0001"))
    ids["qty-within-tolerance"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-210",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
        },
    )
    # Zero-qty line.
    po = pos[19]
    lines = po_lines_for(19)
    lines[0]["qty"] = Decimal("0")
    lines[0]["amount"] = Decimal("0.0000")
    ids["zero-qty"] = _insert_invoice(
        conn, clerk,
        {
            "number": "INV-2026-211",
            "vendor_id": vendors[po["vendor"]]["id"],
            "po_number": po["po_number"],
            "lines": lines,
        },
    )

    # Decide two exceptions so the demo data shows the full lifecycle.
    # The admin decides inside their seeded limit (PKR 10,000,000 —
    # Phase 4a FR-38 binds admin deciders to a configured limit, so
    # the seed must carry one; totals here are far below it).
    admin = USERS["admin@demo.test"][0]
    admin_limit = USERS["admin@demo.test"][2]
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id FROM public.exceptions WHERE invoice_id = %s"
            " AND status = 'open'",
            (ids["price-contract"],),
        )
        for row in cur.fetchall():
            exception_service.decide_exception(
                conn, DEMO_TENANT_ID, admin, "admin",
                admin_limit, row["id"], "approve",
                "Credit note agreed with vendor.",
            )
        cur.execute(
            "SELECT id FROM public.exceptions WHERE invoice_id = %s"
            " AND status = 'open'",
            (ids["qty-grn"],),
        )
        for row in cur.fetchall():
            exception_service.decide_exception(
                conn, DEMO_TENANT_ID, admin, "admin",
                admin_limit, row["id"], "reject",
                "Quantity not received; vendor to re-issue.",
            )
    erp_posting.post_invoice(
        conn, DEMO_TENANT_ID, admin, ids["price-contract"], "seed-post-1"
    )
    return ids


def _seed_other_tenant(conn: psycopg.Connection) -> None:
    """Minimal second-tenant data for RLS isolation tests."""
    vendor_id = _uuid("other-vendor")
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.vendors (id, tenant_id, name, tax_id)"
            " VALUES (%s, %s, %s, %s)",
            (vendor_id, OTHER_TENANT_ID, "Other Traders Supplies", "NTN-9999999"),
        )


def main() -> None:
    with get_conn() as conn:
        # The seed provisions tenants/memberships (no INSERT policy)
        # and truncates tables, so it must run as a role that bypasses
        # RLS. Refuse loudly instead of failing halfway through.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user"
            )
            row = cur.fetchone()
        if not row or not row["rolbypassrls"]:
            raise SystemExit(
                "seed must run as a role with BYPASSRLS (the admin / "
                "superuser DSN). Set ADMIN_DATABASE_URL; the app role "
                "cannot provision tenants/memberships or truncate tables."
            )
        set_rls_context(conn, USERS["admin@demo.test"][0])
        _truncate(conn)
        _insert_users_and_tenants(conn)
        master = _seed_master(conn)
        ids = _seed_invoices(conn, master)
        _seed_other_tenant(conn)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) AS n FROM public.vendors")
            vendors = cur.fetchone()["n"]
            cur.execute("SELECT count(*) AS n FROM public.purchase_orders")
            pos = cur.fetchone()["n"]
            cur.execute("SELECT count(*) AS n FROM public.goods_receipts")
            grns = cur.fetchone()["n"]
            cur.execute("SELECT count(*) AS n FROM public.contracts")
            contracts = cur.fetchone()["n"]
            cur.execute("SELECT count(*) AS n FROM public.invoices")
            invoices = cur.fetchone()["n"]
            cur.execute(
                "SELECT status, count(*) AS n FROM public.invoices GROUP BY status"
            )
            by_status = {r["status"]: r["n"] for r in cur.fetchall()}
            cur.execute("SELECT count(*) AS n FROM public.exceptions")
            exceptions = cur.fetchone()["n"]
    print(
        f"Seeded: {vendors} vendors, {pos} POs, {grns} GRNs,"
        f" {contracts} contracts, {invoices} invoices {by_status},"
        f" {exceptions} exceptions."
    )
    print(f"Invoice ids: {len(ids)} scenarios seeded.")


if __name__ == "__main__":
    main()
