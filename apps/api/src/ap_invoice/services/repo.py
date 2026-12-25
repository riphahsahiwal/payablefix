"""Repository helpers: parameterised SQL, tenant filter in every query.

These helpers only read/write rows for one tenant; they never decide
business outcomes. Services compose them inside transactions.
"""

from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.db import jsonb
from ap_invoice.domain.matching import duplicate_number


def get_memberships(conn: psycopg.Connection[Any], user_id: UUID) -> list[dict[str, Any]]:
    """All tenant memberships for a user (role + approval limit + the
    tenant's trial flags, so callers can enforce trial expiry and the
    UI can display it — see api/deps.get_context).

    The trial flags come from migration 001
    (``20261129120001_evaluation_trials.sql``), which is NOT applied
    on every host yet: the hosted pilot sits at ledger 14 until the
    founder applies D-2. Naming the missing columns raises
    ``UndefinedColumn`` (42703) and would 500 every authenticated
    call — that is the 2026-11-30 hosted sign-in failure ("Sign-in
    succeeded but the session could not be read."). The full query
    therefore runs inside a savepoint: a missing-columns failure
    rolls back only the attempt (the caller's SET LOCAL RLS context,
    set before the savepoint, survives — a plain rollback would
    clear it and the retry would see zero rows), and the fallback
    selects the base columns with the trial flags defaulted. Only
    ``UndefinedColumn`` is caught; any other error still propagates.
    The fallback is self-healing: the moment migration 001 lands,
    the full query succeeds and the flags are real again.
    """
    with conn.cursor() as cur:
        cur.execute("SAVEPOINT memberships_trial_flags")
        try:
            cur.execute(
                "SELECT m.tenant_id, m.role, m.approval_limit,"
                " t.is_trial, t.trial_expires_at"
                " FROM public.memberships m"
                " JOIN public.tenants t ON t.id = m.tenant_id"
                " WHERE m.user_id = %s ORDER BY m.created_at",
                (user_id,),
            )
            rows = [dict(r) for r in cur.fetchall()]
        except psycopg.errors.UndefinedColumn:
            cur.execute("ROLLBACK TO SAVEPOINT memberships_trial_flags")
            cur.execute(
                "SELECT tenant_id, role, approval_limit FROM public.memberships"
                " WHERE user_id = %s ORDER BY created_at",
                (user_id,),
            )
            rows = [
                {**dict(r), "is_trial": False, "trial_expires_at": None} for r in cur.fetchall()
            ]
        else:
            cur.execute("RELEASE SAVEPOINT memberships_trial_flags")
        return rows


def get_membership_for_user(
    conn: psycopg.Connection[Any], user_id: UUID, tenant_id: UUID
) -> dict[str, Any] | None:
    """One (user, tenant) membership (role + approval limit), or None.

    Cross-user lookup via the SECURITY DEFINER function
    ``public.membership_for_user`` (migration 20261123120000): a plain
    SELECT on memberships only ever shows the caller their OWN rows
    (policy ``memberships_read_own``), so the posting re-check — which
    validates the *decider's* membership while running under the
    *poster's* RLS context — cannot use ``get_memberships`` for
    another user. The function returns exactly that one pair's role +
    limit, and nothing else.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT role, approval_limit FROM public.membership_for_user(%s, %s)",
            (user_id, tenant_id),
        )
        row = cur.fetchone()
    return dict(row) if row is not None else None


def get_tenant_settings_row(
    conn: psycopg.Connection[Any], tenant_id: UUID
) -> dict[str, Any] | None:
    """Tenant settings row, or None (caller falls back to defaults)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.tenant_settings WHERE tenant_id = %s",
            (tenant_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def upsert_tenant_settings(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    values: dict[str, Any],
) -> dict[str, Any]:
    """Insert or update the tenant settings row; returns the new row."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.tenant_settings"
            " (tenant_id, price_tolerance_pct, qty_tolerance_pct,"
            "  amount_tolerance, confidence_threshold)"
            " VALUES (%s, %s, %s, %s, %s)"
            " ON CONFLICT (tenant_id) DO UPDATE SET"
            "  price_tolerance_pct = EXCLUDED.price_tolerance_pct,"
            "  qty_tolerance_pct = EXCLUDED.qty_tolerance_pct,"
            "  amount_tolerance = EXCLUDED.amount_tolerance,"
            "  confidence_threshold = EXCLUDED.confidence_threshold,"
            "  updated_at = now() RETURNING *",
            (
                tenant_id,
                values["price_tolerance_pct"],
                values["qty_tolerance_pct"],
                values["amount_tolerance"],
                values["confidence_threshold"],
            ),
        )
        row = cur.fetchone()
        assert row is not None
        return dict(row)


def find_vendor_by_name(
    conn: psycopg.Connection[Any], tenant_id: UUID, name: str | None
) -> dict[str, Any] | None:
    """Vendor by exact name or alias (case-insensitive); None if unknown."""
    if not name:
        return None
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.vendors WHERE tenant_id = %s"
            " AND (lower(name) = lower(%s) OR lower(%s) = ANY("
            "  SELECT lower(unnest(aliases)))) LIMIT 1",
            (tenant_id, name, name),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def get_po_by_number(
    conn: psycopg.Connection[Any], tenant_id: UUID, po_number: str | None
) -> dict[str, Any] | None:
    """Purchase order by number within the tenant."""
    if not po_number:
        return None
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.purchase_orders WHERE tenant_id = %s AND po_number = %s",
            (tenant_id, po_number),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def get_po_lines(
    conn: psycopg.Connection[Any], tenant_id: UUID, po_id: UUID
) -> list[dict[str, Any]]:
    """PO lines in line order."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.po_lines WHERE tenant_id = %s AND po_id = %s ORDER BY line_no",
            (tenant_id, po_id),
        )
        return [dict(r) for r in cur.fetchall()]


def get_grns_for_po(
    conn: psycopg.Connection[Any], tenant_id: UUID, po_id: UUID
) -> list[dict[str, Any]]:
    """GRNs for a PO, each with its lines."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT gr.*, gl.po_line_id, pl.line_no AS po_line_no,"
            " gl.qty_received"
            " FROM public.goods_receipts gr"
            " JOIN public.grn_lines gl ON gl.grn_id = gr.id"
            " JOIN public.po_lines pl ON pl.id = gl.po_line_id"
            " WHERE gr.tenant_id = %s AND gr.po_id = %s"
            " ORDER BY gr.received_on, gl.id",
            (tenant_id, po_id),
        )
        rows = [dict(r) for r in cur.fetchall()]
    grns: dict[str, dict[str, Any]] = {}
    for r in rows:
        key = str(r["id"])
        if key not in grns:
            grns[key] = {
                "po_id": po_id,
                "lines": [],
            }
        grns[key]["lines"].append(
            {
                "po_line_id": r["po_line_id"],
                "po_line_no": r["po_line_no"],
                "qty_received": r["qty_received"],
            }
        )
    return list(grns.values())


def get_contract_prices(
    conn: psycopg.Connection[Any], tenant_id: UUID, vendor_id: UUID
) -> list[dict[str, Any]]:
    """All contract prices for a vendor (validity checked by the engine)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT cp.*, c.contract_no FROM public.contract_prices cp"
            " JOIN public.contracts c ON c.id = cp.contract_id"
            " WHERE cp.tenant_id = %s AND c.vendor_id = %s",
            (tenant_id, vendor_id),
        )
        return [dict(r) for r in cur.fetchall()]


def find_invoice_by_sha(
    conn: psycopg.Connection[Any], tenant_id: UUID, sha256: str
) -> dict[str, Any] | None:
    """Invoice already stored under this file hash (dedupe)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.invoices WHERE tenant_id = %s AND file_sha256 = %s",
            (tenant_id, sha256),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def find_duplicate_candidates(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    vendor_id: UUID | None,
    invoice_number: str,
    total: Decimal | None,
    exclude_id: UUID | None = None,
    invoice_date: date | None = None,
    currency: str | None = None,
) -> list[dict[str, Any]]:
    """Preserve exact matches across dates. Require the same date for formatting variations."""
    if vendor_id is None or total is None:
        return []
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, invoice_number, invoice_date, total, currency FROM public.invoices"
            " WHERE tenant_id = %s AND vendor_id = %s"
            " AND total = %s AND id IS DISTINCT FROM %s"
            " AND (invoice_number = %s OR (invoice_date = %s AND currency = %s))"
            " ORDER BY id",
            (
                tenant_id,
                vendor_id,
                total,
                exclude_id,
                invoice_number,
                invoice_date,
                currency,
            ),
        )
        return [
            dict(r)
            for r in cur.fetchall()
            if duplicate_number(
                invoice_number,
                r["invoice_number"],
                invoice_date,
                r["invoice_date"],
                currency,
                r["currency"],
            )
        ]


def get_prior_invoiced_qty(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    po_id: UUID,
    po_number: str,
    exclude_invoice_id: UUID,
) -> dict[str, Decimal]:
    """Quantities already invoiced against each PO line, by PO line id.

    Sums the (signed) line quantities of every other invoice of this
    tenant whose latest extraction names this PO. Only a linked and
    approved credit can release a reservation. Rejected, failed
    and voided invoices do not consume quantity (FR-08: voiding
    releases the reservation); every other status does (an open
    exception may yet be approved, so its quantity stays reserved
    until it is rejected, after which a re-match releases it).
    """
    from decimal import Decimal

    with conn.cursor() as cur:
        cur.execute(
            "SELECT pl.id AS po_line_id, GREATEST(SUM(CASE"
            " WHEN i.document_type = 'credit_note' THEN"
            " CASE WHEN i.original_invoice_id IS NOT NULL AND i.status IN ('approved','posted')"
            " THEN -abs(il.qty) ELSE 0 END ELSE abs(il.qty) END), 0) AS invoiced_qty"
            " FROM public.invoices i"
            " JOIN LATERAL ("
            "  SELECT raw_output FROM public.extraction_runs er"
            "  WHERE er.tenant_id = i.tenant_id AND er.invoice_id = i.id"
            "  ORDER BY er.created_at DESC LIMIT 1"
            " ) er ON true"
            " JOIN public.invoice_lines il"
            "  ON il.tenant_id = i.tenant_id AND il.invoice_id = i.id"
            # Mirror the engine's unique SKU / matching line-number resolution.
            " JOIN LATERAL (SELECT p.id, p.line_no, count(*) OVER () AS candidates"
            "  FROM public.po_lines p WHERE p.tenant_id = i.tenant_id AND p.po_id = %s"
            "  AND (p.sku = il.sku OR (nullif(il.sku, '') IS NULL AND p.line_no=il.line_no))"
            " ) pl ON pl.candidates = 1 OR pl.line_no = il.line_no"
            " WHERE i.tenant_id = %s AND i.id <> %s"
            "  AND i.status NOT IN ('rejected', 'failed', 'voided')"
            "  AND er.raw_output ->> 'po_number' = %s"
            " GROUP BY pl.id",
            (po_id, tenant_id, exclude_invoice_id, po_number),
        )
        return {str(row["po_line_id"]): Decimal(str(row["invoiced_qty"])) for row in cur.fetchall()}


def get_invoice_with_lines(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    invoice_id: UUID,
    for_update: bool = False,
) -> dict[str, Any] | None:
    """Invoice row plus its lines, or None.

    ``for_update`` locks the invoice row for the transaction, so two
    concurrent operations on the same invoice (e.g. two ERP posts)
    serialize instead of both reading the pre-post status.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM public.invoices WHERE tenant_id = %s AND id = %s"
            + (" FOR UPDATE" if for_update else ""),
            (tenant_id, invoice_id),
        )
        inv = cur.fetchone()
        if inv is None:
            return None
        result = dict(inv)
        cur.execute(
            "SELECT * FROM public.invoice_lines"
            " WHERE tenant_id = %s AND invoice_id = %s ORDER BY line_no",
            (tenant_id, invoice_id),
        )
        result["lines"] = [dict(r) for r in cur.fetchall()]
        return result


def insert_invoice_lines(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    invoice_id: UUID,
    lines: list[dict[str, Any]],
) -> None:
    """Insert extracted lines for an invoice (tenant-scoped)."""
    with conn.cursor() as cur:
        for line in lines:
            cur.execute(
                "INSERT INTO public.invoice_lines"
                " (tenant_id, invoice_id, line_no, sku, description, qty,"
                "  unit_price, amount, tax_rate, bbox, field_confidence)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    tenant_id,
                    invoice_id,
                    line["line_no"],
                    line.get("sku"),
                    line.get("description"),
                    line.get("qty"),
                    line.get("unit_price"),
                    line.get("amount"),
                    line.get("tax_rate"),
                    jsonb(line.get("bbox")),
                    jsonb(line.get("field_confidence", {})),
                ),
            )


def delete_open_exceptions_and_matches(
    conn: psycopg.Connection[Any], tenant_id: UUID, invoice_id: UUID
) -> None:
    """Remove open exceptions + match results for re-matching an invoice.

    Decided exceptions are history and are kept — and so are the
    match results they still reference (``exceptions.match_result_id``
    is a foreign key). Deleting every match result used to 500 a
    correction of an approved invoice (or any invoice with a decided
    exception) with a foreign-key violation (P0 verification).
    """
    with conn.cursor() as cur:
        cur.execute(
            "DELETE FROM public.exceptions"
            " WHERE tenant_id = %s AND invoice_id = %s AND status = 'open'",
            (tenant_id, invoice_id),
        )
        cur.execute(
            "DELETE FROM public.match_results m"
            " WHERE m.tenant_id = %s AND m.invoice_id = %s"
            " AND NOT EXISTS (SELECT 1 FROM public.exceptions e"
            " WHERE e.tenant_id = %s AND e.invoice_id = %s"
            " AND e.match_result_id = m.id)",
            (tenant_id, invoice_id, tenant_id, invoice_id),
        )


def last_field_editor(
    conn: psycopg.Connection[Any], tenant_id: UUID, invoice_id: UUID
) -> UUID | None:
    """Actor of the most recent fields-update audit event for an invoice."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT actor_id FROM public.audit_events"
            " WHERE tenant_id = %s AND entity_type = 'invoice'"
            " AND entity_id = %s AND event_type = 'invoice_fields_updated'"
            " ORDER BY id DESC LIMIT 1",
            (tenant_id, invoice_id),
        )
        row = cur.fetchone()
        return row["actor_id"] if row else None


def parse_date(value: Any) -> date | None:
    """Parse an ISO date string (or pass a date through)."""
    if value is None:
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))
