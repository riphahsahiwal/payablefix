"""Trial-tenant dataset (Task 7 — evaluation experience).

Seeds a newly redeemed trial tenant with a minimal deterministic
synthetic dataset so the evaluation is usable immediately: 2 vendors,
1 contract + agreed price, 1 PO, 1 GRN, and five synthetic examples.
The match results
and exceptions are produced by the REAL match engine
(``_run_match_and_store``), exactly as ``scripts/seed.py`` does for
the demo tenant — never hand-written.

IDs are deterministic per tenant (uuid5 over the tenant id + key), so
a re-run for the same tenant would collide rather than duplicate.
Approved PDF snapshots share the extraction row's tenant and retention
policy. No filesystem or bucket upload is needed. ``uploaded_by`` is the trial user
(the honest actor) — which also means SoD bars that same user from
deciding on these invoices; a second trial seat is the follow-up
(see the Task 7 design doc §2.4).
"""

from __future__ import annotations

import base64
import hashlib
from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid5

import psycopg

from ap_invoice.db import jsonb
from ap_invoice.domain.settings import tolerances_from_row
from ap_invoice.extraction.sample_document import build_sample
from ap_invoice.services import audit_log, repo
from ap_invoice.services.invoices import _run_match_and_store

_NAMESPACE = UUID("11111111-1111-4111-8111-111111111111")

SAMPLES = {
    "TRIAL-INV-001": "Correct invoice",
    "TRIAL-INV-002": "Contract overcharge",
    "duplicate": "Duplicate invoice",
    "TRIAL-INV-005": "Split quantity",
    "TRIAL-INV-003": "Unknown vendor",
}


def sample_original(
    conn: psycopg.Connection[Any], tenant_id: UUID, invoice_id: UUID, digest: str
) -> bytes | None:
    """Use only the recorded trial snapshot and verify its original digest."""
    row = conn.execute(
        "SELECT raw_output->>'sample_pdf' AS pdf FROM public.extraction_runs "
        "WHERE tenant_id=%s AND invoice_id=%s ORDER BY created_at LIMIT 1",
        (tenant_id, invoice_id),
    ).fetchone()
    if not row or not isinstance(row["pdf"], str):
        return None
    try:
        pdf = base64.b64decode(row["pdf"], validate=True)
    except ValueError:
        return None
    return pdf if hashlib.sha256(pdf).hexdigest() == digest else None


def list_samples(conn: psycopg.Connection[Any], tenant_id: UUID) -> list[dict[str, str]]:
    rows = conn.execute(
        "SELECT id FROM public.invoices WHERE tenant_id=%s AND storage_path='sample:v1'",
        (tenant_id,),
    ).fetchall()
    available = {row["id"] for row in rows}
    return [
        {"id": str(invoice_id), "label": label}
        for key, label in SAMPLES.items()
        if (invoice_id := _uuid(tenant_id, f"invoice-{key}")) in available
    ]


def _uuid(tenant_id: UUID, key: str) -> UUID:
    return uuid5(_NAMESPACE, f"trial-{tenant_id}-{key}")


def _line(qty: str, price: str, sku: str, line_no: int = 1) -> dict[str, Any]:
    amount = (Decimal(qty) * Decimal(price)).quantize(Decimal("0.0001"))
    return {
        "line_no": line_no,
        "sku": sku,
        "description": f"{sku} supply",
        "qty": Decimal(qty),
        "unit_price": Decimal(price),
        "amount": amount,
        "tax_rate": Decimal(0),
        "bbox": None,
        "field_confidence": {},
    }


def seed_trial_tenant(
    conn: psycopg.Connection[Any], tenant_id: UUID, user_id: UUID
) -> dict[str, UUID]:
    """Insert the trial dataset for a tenant. Runs inside the caller's
    transaction (the redeem endpoint commits). Returns the invoice ids.
    """
    vendor_a = _uuid(tenant_id, "vendor-a")
    vendor_b = _uuid(tenant_id, "vendor-b")
    with conn.cursor() as cur:
        for vendor_id, name, tax_id in (
            (vendor_a, "Acme Supplies (Trial)", "TRIAL-TAX-001"),
            (vendor_b, "Beta Traders (Trial)", "TRIAL-TAX-002"),
        ):
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name, tax_id, aliases)"
                " VALUES (%s, %s, %s, %s, '{}')",
                (vendor_id, tenant_id, name, tax_id),
            )
        contract_id = _uuid(tenant_id, "contract-a")
        cur.execute(
            "INSERT INTO public.contracts (id, tenant_id, vendor_id, contract_no, valid_from, valid_to)"
            " VALUES (%s, %s, %s, 'TRIAL-C-001', '2026-01-01', '2027-12-31')",
            (contract_id, tenant_id, vendor_a),
        )
        cur.execute(
            "INSERT INTO public.contract_prices"
            " (id, tenant_id, contract_id, sku, agreed_unit_price, valid_from, valid_to)"
            " VALUES (%s, %s, %s, 'SKU-TRIAL-1', 1000, '2026-01-01', '2027-12-31')",
            (_uuid(tenant_id, "price-1"), tenant_id, contract_id),
        )
        po_id = _uuid(tenant_id, "po-1")
        cur.execute(
            "INSERT INTO public.purchase_orders"
            " (id, tenant_id, vendor_id, po_number, currency, status, issued_on)"
            " VALUES (%s, %s, %s, 'TRIAL-PO-001', 'PKR', 'open', '2026-11-01')",
            (po_id, tenant_id, vendor_a),
        )
        po_lines = [
            # Reserve enough units for all three related examples. The
            # split scenario gets its own 100-unit receipt line.
            _line("30", "1000", "SKU-TRIAL-1", 1),
            _line("15", "500", "SKU-TRIAL-2", 2),
            _line("100", "250", "SKU-TRIAL-3", 3),
        ]
        for line in po_lines:
            cur.execute(
                "INSERT INTO public.po_lines"
                " (id, tenant_id, po_id, line_no, sku, description, qty, unit_price)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    _uuid(tenant_id, f"po-line-{line['line_no']}"),
                    tenant_id,
                    po_id,
                    line["line_no"],
                    line["sku"],
                    line["description"],
                    line["qty"],
                    line["unit_price"],
                ),
            )
        grn_id = _uuid(tenant_id, "grn-1")
        cur.execute(
            "INSERT INTO public.goods_receipts (id, tenant_id, po_id, grn_number, received_on)"
            " VALUES (%s, %s, %s, 'TRIAL-GRN-001', '2026-11-02')",
            (grn_id, tenant_id, po_id),
        )
        for line in po_lines:
            cur.execute(
                "INSERT INTO public.grn_lines (id, tenant_id, grn_id, po_line_id, qty_received)"
                " VALUES (%s, %s, %s, %s, %s)",
                (
                    _uuid(tenant_id, f"grn-line-{line['line_no']}"),
                    tenant_id,
                    grn_id,
                    _uuid(tenant_id, f"po-line-{line['line_no']}"),
                    line["qty"],
                ),
            )

    invoice_ids: dict[str, UUID] = {}
    # 1 — clean partial invoice within the receipt.
    invoice_ids["clean"] = _insert_trial_invoice(
        conn,
        tenant_id,
        user_id,
        number="TRIAL-INV-001",
        vendor_id=vendor_a,
        po_number="TRIAL-PO-001",
        lines=[_line("10", "1000", "SKU-TRIAL-1", 1), _line("5", "500", "SKU-TRIAL-2", 2)],
    )
    # 2 — price above contract: SKU-TRIAL-1 at 1200 vs agreed 1000.
    invoice_ids["price_above_contract"] = _insert_trial_invoice(
        conn,
        tenant_id,
        user_id,
        number="TRIAL-INV-002",
        vendor_id=vendor_a,
        po_number="TRIAL-PO-001",
        lines=[_line("10", "1200", "SKU-TRIAL-1", 1), _line("5", "500", "SKU-TRIAL-2", 2)],
    )
    # 3 — unknown vendor: no vendor, no PO.
    invoice_ids["unknown_vendor"] = _insert_trial_invoice(
        conn,
        tenant_id,
        user_id,
        number="TRIAL-INV-003",
        vendor_id=None,
        po_number=None,
        lines=[_line("2", "1000", "SKU-TRIAL-1", 1)],
    )
    invoice_ids["duplicate"] = _insert_trial_invoice(
        conn,
        tenant_id,
        user_id,
        number="TRIAL-INV-001",
        vendor_id=vendor_a,
        po_number="TRIAL-PO-001",
        duplicate=True,
        lines=[_line("10", "1000", "SKU-TRIAL-1", 1), _line("5", "500", "SKU-TRIAL-2", 2)],
    )
    invoice_ids["split"] = _insert_trial_invoice(
        conn,
        tenant_id,
        user_id,
        number="TRIAL-INV-005",
        vendor_id=vendor_a,
        po_number="TRIAL-PO-001",
        lines=[_line("60", "250", "SKU-TRIAL-3", i) for i in (1, 2)],
    )
    return invoice_ids


def _insert_trial_invoice(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    actor: UUID,
    *,
    number: str,
    vendor_id: UUID | None,
    po_number: str | None,
    lines: list[dict[str, Any]],
    duplicate: bool = False,
) -> UUID:
    """Insert one trial invoice and run the real match engine on it
    (mirrors scripts/seed.py::_insert_invoice)."""
    key = "duplicate" if duplicate else number
    invoice_id = _uuid(tenant_id, f"invoice-{key}")
    subtotal = sum((line["amount"] for line in lines), Decimal(0))
    pdf, extraction = build_sample(number, po_number, lines, duplicate=duplicate)
    file_sha = hashlib.sha256(pdf).hexdigest()
    for line in lines:
        line["field_confidence"] = {k: 1 for k in ("sku", "qty", "unit_price", "amount")}
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, vendor_id, invoice_number, invoice_date,"
            "  currency, subtotal, tax_total, total, status, file_sha256,"
            "  storage_path, uploaded_by, confidence_min, document_type)"
            " VALUES (%s, %s, %s, %s, %s, 'PKR', %s, 0, %s, 'uploaded',"
            "  %s, 'sample:v1', %s, 1, 'invoice')",
            (
                invoice_id,
                tenant_id,
                vendor_id,
                number,
                date(2026, 11, 2),
                subtotal,
                subtotal,
                file_sha,
                actor,
            ),
        )
        cur.execute(
            "INSERT INTO public.extraction_runs "
            "(tenant_id, invoice_id, method, raw_output, schema_valid, latency_ms) "
            "VALUES (%s,%s,'text_layer',%s,true,0)",
            (tenant_id, invoice_id, jsonb(extraction)),
        )
    repo.insert_invoice_lines(conn, tenant_id, invoice_id, lines)
    audit_log.write_audit(
        conn,
        tenant_id,
        actor,
        "invoice_uploaded",
        "invoice",
        invoice_id,
        {"file_sha256": file_sha, "trial_seed": True},
    )
    stored = repo.get_invoice_with_lines(conn, tenant_id, invoice_id)
    assert stored is not None
    stored["po_number"] = po_number
    stored["field_confidence"] = extraction["field_confidence"]
    tolerances = tolerances_from_row(repo.get_tenant_settings_row(conn, tenant_id))
    _result, status = _run_match_and_store(conn, tenant_id, actor, stored, lines, tolerances)
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = %s WHERE id = %s",
            (status, invoice_id),
        )
    return invoice_id
