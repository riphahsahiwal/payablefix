"""Render deterministic E2E fixture PDFs from live seed data.

Reads PO-2026-0001 line 1 (vendor, SKU, PO price, tax rate) and its
GRN coverage from ap_invoice_dev, then renders N clean-matching
invoices (RB-100 x10 at PO price) that differ only in invoice number,
so each has a distinct file hash. Run after `make seed` (globalSetup
does this). Uses eval/generator._render_pdf so fixtures share the
extractor's known layout.
"""
from __future__ import annotations

import os
import sys
from decimal import Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "eval"))
sys.path.insert(0, str(REPO / "apps" / "api" / "src"))

from generator import _render_pdf  # noqa: E402

OUT = Path(__file__).resolve().parent
COUNT = 16


def _database_url() -> str:
    """Superuser DSN for the fixture read (ADMIN_DATABASE_URL), falling
    back to DATABASE_URL. The read spans five tenant tables with no
    RLS context, so the app role (DATABASE_URL since Phase 2) would
    see zero rows; this is a local setup script, like seed.py.
    """
    env = REPO / ".env"
    admin = database = None
    # Environment first (CI sets DATABASE_URL on the job; there is no
    # .env file on the runner), then the root .env file (local dev).
    admin = os.environ.get("ADMIN_DATABASE_URL")
    database = os.environ.get("DATABASE_URL")
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ADMIN_DATABASE_URL="):
                admin = admin or line.split("=", 1)[1].strip()
            elif line.startswith("DATABASE_URL="):
                database = database or line.split("=", 1)[1].strip()
    if admin:
        return admin
    if database:
        return database
    raise RuntimeError("DATABASE_URL not found in the environment or root .env")


def main() -> int:
    import psycopg

    with psycopg.connect(_database_url()) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT v.name, pl.sku, pl.description, pl.qty, pl.unit_price,"
                " pl.tax_rate, COALESCE(sum(gl.qty_received), 0)"
                " FROM purchase_orders po"
                " JOIN vendors v ON v.id = po.vendor_id"
                " JOIN po_lines pl ON pl.po_id = po.id"
                " LEFT JOIN goods_receipts g ON g.po_id = po.id"
                " LEFT JOIN grn_lines gl ON gl.grn_id = g.id"
                "  AND gl.po_line_id = pl.id"
                " WHERE po.po_number = 'PO-2026-0001' AND pl.line_no = 1"
                " GROUP BY v.name, pl.sku, pl.description, pl.qty,"
                " pl.unit_price, pl.tax_rate"
            )
            vendor, sku, desc, po_qty, price, tax_rate, grn_qty = cur.fetchone()
            # A separate, unused order keeps this overbill from reserving
            # quantity on the order used by the other browser scenarios.
            cur.execute(
                "SELECT v.name, pl.sku, pl.unit_price, pl.tax_rate, SUM(gl.qty_received)"
                " FROM purchase_orders po JOIN vendors v ON v.id = po.vendor_id"
                " JOIN po_lines pl ON pl.po_id = po.id"
                " JOIN grn_lines gl ON gl.po_line_id = pl.id"
                " WHERE po.po_number = 'PO-2026-0041' AND pl.line_no = 1"
                " GROUP BY v.name, pl.sku, pl.unit_price, pl.tax_rate"
            )
            name, item, cost, rate, received = cur.fetchone()
    # Each line would individually pass. Together they exceed receipts.
    per_line = (received * Decimal("0.6")).quantize(Decimal("0.01"))
    line_amount = per_line * cost
    subtotal = line_amount * 2
    line = {"sku": item, "description": "Supply", "qty": str(per_line),
            "unit_price": str(cost), "amount": str(line_amount), "tax_rate": str(rate)}
    _render_pdf(OUT / "split-overbill.pdf", {
        "vendor": {"name": name}, "invoice_number": "E2E-SPLIT-01",
        "invoice_date": "2026-11-14", "currency": "PKR", "po_number": "PO-2026-0041",
        "lines": [line, line], "subtotal": str(subtotal), "tax_total": str(subtotal * rate),
        "total": str(subtotal + subtotal * rate),
    })
    qty = min(Decimal("10"), Decimal(str(po_qty)), Decimal(str(grn_qty)))
    assert qty > 0, "PO-2026-0001 line 1 has no GRN coverage"
    amount = (qty * Decimal(str(price))).quantize(Decimal("0.01"))
    tax = (amount * Decimal(str(tax_rate))).quantize(Decimal("0.01"))
    total = amount + tax
    for i in range(1, COUNT + 1):
        case = {
            "vendor": {"name": vendor},
            "invoice_number": f"E2E-{1000 + i}",
            "invoice_date": "2026-11-14",
            "po_number": "PO-2026-0001",
            "currency": "PKR",
            "lines": [
                {
                    "sku": sku,
                    "description": desc,
                    "qty": str(qty),
                    "unit_price": str(price),
                    "amount": str(amount),
                    "tax_rate": str(tax_rate),
                }
            ],
            "subtotal": str(amount),
            "tax_total": str(tax),
            "total": str(total),
        }
        _render_pdf(OUT / f"clean-{i}.pdf", case)
        print(f"clean-{i}.pdf: {case['invoice_number']} {sku} x{qty} @ {price}")
    # Wrong-type fixture for the error-handling journey.
    (OUT / "not-an-invoice.exe").write_bytes(b"MZ fake executable, not an invoice\n")
    print("not-an-invoice.exe written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
