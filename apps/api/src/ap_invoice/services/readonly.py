"""Read-only services: master data, metrics, settings, audit log."""

from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.domain.settings import tolerances_from_row
from ap_invoice.services import audit_log, repo


def _serialise(row: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in row.items():
        if isinstance(value, (Decimal, UUID)):
            out[key] = str(value)
        elif hasattr(value, "isoformat"):
            out[key] = value.isoformat()
        else:
            out[key] = value
    return out


def _list(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    table: str,
    limit: int,
    offset: int,
    order: str = "created_at DESC",
) -> tuple[list[dict[str, Any]], int]:
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT count(*) AS n FROM public.{table} WHERE tenant_id = %s",
            (tenant_id,),
        )
        total = int((cur.fetchone() or {"n": 0})["n"])
        cur.execute(
            f"SELECT * FROM public.{table} WHERE tenant_id = %s"
            f" ORDER BY {order} LIMIT %s OFFSET %s",
            (tenant_id, limit, offset),
        )
        return [_serialise(dict(r)) for r in cur.fetchall()], total


def list_vendors(
    conn: psycopg.Connection[Any], tenant_id: UUID, limit: int, offset: int
) -> tuple[list[dict[str, Any]], int]:
    """Vendors (read-only in MVP)."""
    return _list(conn, tenant_id, "vendors", limit, offset, "name")


def list_purchase_orders(
    conn: psycopg.Connection[Any], tenant_id: UUID, limit: int, offset: int
) -> tuple[list[dict[str, Any]], int]:
    """Purchase orders with their lines attached."""
    items, total = _list(conn, tenant_id, "purchase_orders", limit, offset)
    for item in items:
        item["lines"] = [
            _serialise(line) for line in repo.get_po_lines(conn, tenant_id, UUID(item["id"]))
        ]
    return items, total


def list_goods_receipts(
    conn: psycopg.Connection[Any], tenant_id: UUID, limit: int, offset: int
) -> tuple[list[dict[str, Any]], int]:
    """Goods receipts with their lines attached."""
    items, total = _list(conn, tenant_id, "goods_receipts", limit, offset)
    for item in items:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM public.grn_lines WHERE tenant_id = %s AND grn_id = %s ORDER BY id",
                (tenant_id, item["id"]),
            )
            item["lines"] = [_serialise(dict(r)) for r in cur.fetchall()]
    return items, total


def list_contracts(
    conn: psycopg.Connection[Any], tenant_id: UUID, limit: int, offset: int
) -> tuple[list[dict[str, Any]], int]:
    """Contracts with their agreed prices attached."""
    items, total = _list(conn, tenant_id, "contracts", limit, offset)
    for item in items:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM public.contract_prices WHERE tenant_id = %s"
                " AND contract_id = %s ORDER BY sku",
                (tenant_id, item["id"]),
            )
            item["prices"] = [_serialise(dict(r)) for r in cur.fetchall()]
    return items, total


def metrics_summary(conn: psycopg.Connection[Any], tenant_id: UUID) -> dict[str, Any]:
    """Dashboard numbers (API.md §4): counts, exception rate, savings."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT status, count(*) AS n FROM public.invoices"
            " WHERE tenant_id = %s GROUP BY status",
            (tenant_id,),
        )
        by_status = {r["status"]: int(r["n"]) for r in cur.fetchall()}
        total = sum(by_status.values())
        exceptions = by_status.get("exception", 0)
        cur.execute(
            "SELECT reason_code, count(*) AS n FROM public.exceptions"
            " WHERE tenant_id = %s AND status = 'open' GROUP BY reason_code",
            (tenant_id,),
        )
        open_by_reason = {r["reason_code"]: int(r["n"]) for r in cur.fetchall()}
        cur.execute(
            "SELECT coalesce(sum(variance_amount), 0) AS s"
            " FROM public.exceptions WHERE tenant_id = %s"
            " AND status = 'open' AND reason_code = 'PRICE_ABOVE_CONTRACT'",
            (tenant_id,),
        )
        savings_row = cur.fetchone()
        savings = savings_row["s"] if savings_row else Decimal(0)
    return {
        "invoices_total": total,
        "counts_by_status": by_status,
        "exception_rate": (exceptions / total) if total else 0.0,
        "open_exceptions": sum(open_by_reason.values()),
        "open_by_reason": open_by_reason,
        "flagged_savings": str(Decimal(str(savings))),
    }


def get_settings(conn: psycopg.Connection[Any], tenant_id: UUID) -> dict[str, Any]:
    """Current tolerances (defaults when no row exists yet)."""
    row = repo.get_tenant_settings_row(conn, tenant_id)
    tol = tolerances_from_row(row)
    return {
        "price_tolerance_pct": str(tol.price_tolerance_pct),
        "qty_tolerance_pct": str(tol.qty_tolerance_pct),
        "amount_tolerance": str(tol.amount_tolerance),
        "confidence_threshold": tol.confidence_threshold,
    }


def update_settings(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    values: dict[str, Any],
) -> dict[str, Any]:
    """Upsert tolerances (admin only; enforced in the API layer)."""
    row = repo.upsert_tenant_settings(conn, tenant_id, values)
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "settings_updated",
        "tenant_settings",
        tenant_id,
        {k: str(v) for k, v in values.items()},
    )
    return _serialise(row)


def list_audit_events(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    limit: int,
    offset: int,
) -> tuple[list[dict[str, Any]], int]:
    """Audit events, newest first."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events WHERE tenant_id = %s",
            (tenant_id,),
        )
        total = int((cur.fetchone() or {"n": 0})["n"])
        cur.execute(
            "SELECT * FROM public.audit_events WHERE tenant_id = %s"
            " ORDER BY id DESC LIMIT %s OFFSET %s",
            (tenant_id, limit, offset),
        )
        rows = [dict(r) for r in cur.fetchall()]
    return [_serialise(r) for r in rows], total


def verify_audit_chain(conn: psycopg.Connection[Any], tenant_id: UUID) -> dict[str, Any]:
    """Verify the hash chain; returns intact/first_broken_id/checked."""
    return audit_log.verify_chain(conn, tenant_id)
