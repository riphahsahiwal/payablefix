"""Read-only routers: master data, audit log, metrics, settings."""

from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from ap_invoice.api.deps import (
    ApiError,
    RequestContext,
    get_context,
    page_response,
    parse_pagination,
    require_roles,
)
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import readonly

master_router = APIRouter(tags=["master-data"])
audit_router = APIRouter(prefix="/audit", tags=["audit"])
metrics_router = APIRouter(prefix="/metrics", tags=["metrics"])
settings_router = APIRouter(prefix="/settings", tags=["settings"])


@master_router.get("/vendors")
def list_vendors(
    ctx: Annotated[RequestContext, Depends(get_context)],
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """Vendors (read-only in MVP)."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = readonly.list_vendors(conn, ctx.tenant_id, page_limit, offset)
    return page_response(items, total, page_limit, offset)


@master_router.get("/purchase-orders")
def list_purchase_orders(
    ctx: Annotated[RequestContext, Depends(get_context)],
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """Purchase orders with lines."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = readonly.list_purchase_orders(conn, ctx.tenant_id, page_limit, offset)
    return page_response(items, total, page_limit, offset)


@master_router.get("/goods-receipts")
def list_goods_receipts(
    ctx: Annotated[RequestContext, Depends(get_context)],
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """Goods receipts with lines."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = readonly.list_goods_receipts(conn, ctx.tenant_id, page_limit, offset)
    return page_response(items, total, page_limit, offset)


@master_router.get("/contracts")
def list_contracts(
    ctx: Annotated[RequestContext, Depends(get_context)],
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """Contracts with agreed prices."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = readonly.list_contracts(conn, ctx.tenant_id, page_limit, offset)
    return page_response(items, total, page_limit, offset)


@audit_router.get("")
def list_audit(
    ctx: Annotated[RequestContext, Depends(get_context)],
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """Audit events, newest first."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = readonly.list_audit_events(conn, ctx.tenant_id, page_limit, offset)
    return page_response(items, total, page_limit, offset)


@audit_router.post("/verify")
def verify_audit(
    ctx: Annotated[RequestContext, Depends(get_context)],
) -> dict[str, object]:
    """Verify the audit hash chain for the tenant."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        return readonly.verify_audit_chain(conn, ctx.tenant_id)


@metrics_router.get("/summary")
def metrics_summary(
    ctx: Annotated[RequestContext, Depends(get_context)],
) -> dict[str, object]:
    """Dashboard numbers: counts, exception rate, flagged savings."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        return readonly.metrics_summary(conn, ctx.tenant_id)


class SettingsRequest(BaseModel):
    """Partial tolerance update (admin only)."""

    price_tolerance_pct: Decimal | None = None
    qty_tolerance_pct: Decimal | None = None
    amount_tolerance: Decimal | None = None
    confidence_threshold: float | None = None


@settings_router.get("")
def get_settings(
    ctx: Annotated[RequestContext, Depends(get_context)],
) -> dict[str, object]:
    """Current matching tolerances."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        return readonly.get_settings(conn, ctx.tenant_id)


@settings_router.put("")
def put_settings(
    ctx: Annotated[RequestContext, Depends(require_roles("admin"))],
    body: SettingsRequest,
) -> dict[str, object]:
    """Update matching tolerances (admin only)."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        current = readonly.get_settings(conn, ctx.tenant_id)
        values = {
            "price_tolerance_pct": Decimal(
                str(body.price_tolerance_pct)
                if body.price_tolerance_pct is not None
                else current["price_tolerance_pct"]
            ),
            "qty_tolerance_pct": Decimal(
                str(body.qty_tolerance_pct)
                if body.qty_tolerance_pct is not None
                else current["qty_tolerance_pct"]
            ),
            "amount_tolerance": Decimal(
                str(body.amount_tolerance)
                if body.amount_tolerance is not None
                else current["amount_tolerance"]
            ),
            "confidence_threshold": (
                body.confidence_threshold
                if body.confidence_threshold is not None
                else current["confidence_threshold"]
            ),
        }
        if not 0 <= values["confidence_threshold"] <= 1:
            raise ApiError("VALIDATION_ERROR", "confidence_threshold must be 0–1.")
        # C-05: the three matching tolerances were accepted as any
        # Decimal and stored, so a negative or absurd tolerance
        # silently changed what counts as "matched" for the tenant
        # (and a pct above 9.9999 overflowed the numeric(5,4) column
        # into a 500). Fractions, per domain/matching.py: 0–1 for the
        # pcts (1 = 100%), 0–1,000,000 absolute for amount_tolerance.
        # Finite check first: comparing NaN raises InvalidOperation.
        # Normalize through Decimal(str(...)): the payload type is
        # Decimal | float, and float has no is_finite() (mypy). The
        # conversion is exact for every value Pydantic can produce
        # here (Decimal('NaN')/Decimal('Infinity') survive it), so
        # the runtime behaviour is unchanged.
        for _name in ("price_tolerance_pct", "qty_tolerance_pct"):
            _value = Decimal(str(values[_name]))
            if not _value.is_finite() or not 0 <= _value <= 1:
                raise ApiError("VALIDATION_ERROR", f"{_name} must be 0–1.")
        _amount = Decimal(str(values["amount_tolerance"]))
        if not _amount.is_finite() or not 0 <= _amount <= 1_000_000:
            raise ApiError(
                "VALIDATION_ERROR",
                "amount_tolerance must be 0–1000000.",
            )
        return readonly.update_settings(conn, ctx.tenant_id, ctx.user.id, values)
