"""Exception router: queue, detail, human decision."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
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
from ap_invoice.logging import get_logger
from ap_invoice.services import exceptions as exception_service
from ap_invoice.services.exceptions import DecisionError

logger = get_logger(__name__)

router = APIRouter(prefix="/exceptions", tags=["exceptions"])

APPROVER_ROLES = require_roles("approver", "admin")


class DecisionRequest(BaseModel):
    """Decision body: approve or reject with a mandatory reason."""

    decision: Literal["approve", "reject"]
    reason: str


@router.get("")
def list_exceptions(
    ctx: Annotated[RequestContext, Depends(get_context)],
    status: Annotated[str | None, Query()] = None,
    reason_code: Annotated[str | None, Query()] = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query()] = 25,
    cursor: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    """Search invoice numbers, invoice IDs and reasons before paginating the queue."""
    page_limit, offset = parse_pagination(limit, cursor)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        items, total = exception_service.list_exceptions(
            conn,
            ctx.tenant_id,
            page_limit,
            offset,
            status=status,
            reason_code=reason_code,
            q=q,
        )
    return page_response(items, total, page_limit, offset)


@router.get("/{exception_id}")
def get_exception(
    exception_id: UUID, ctx: Annotated[RequestContext, Depends(get_context)]
) -> dict[str, object]:
    """Exception detail: evidence, explanation, prior decisions."""
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        detail = exception_service.get_exception(conn, ctx.tenant_id, exception_id)
    if detail is None:
        raise ApiError("NOT_FOUND", "Exception not found.", 404)
    return detail


@router.post("/{exception_id}/decision")
def decide_exception(
    exception_id: UUID,
    body: DecisionRequest,
    ctx: Annotated[RequestContext, Depends(APPROVER_ROLES)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> dict[str, object]:
    """Approve or reject an open exception (human decision only)."""
    if not body.reason.strip():
        raise ApiError("VALIDATION_ERROR", "A decision reason is required.")
    if not idempotency_key or not idempotency_key.strip():
        raise ApiError("VALIDATION_ERROR", "Idempotency-Key header is required.", 400)
    try:
        with get_conn() as conn:
            set_rls_context(conn, ctx.user.id)
            decided = exception_service.decide_exception(
                conn,
                ctx.tenant_id,
                ctx.user.id,
                ctx.role,
                ctx.approval_limit,
                exception_id,
                body.decision,
                body.reason,
            )
    except DecisionError as exc:
        raise ApiError(exc.code, exc.message, exc.status) from exc
    # Decision is an enum (approve/reject); the reason text is NOT
    # logged — it is free text and can name people or amounts. The
    # audit table already records the full decision.
    logger.info(
        "exception decided",
        extra={
            "event": "exception_decided",
            "exception_id": str(exception_id),
            "decision": body.decision,
            "user_id": str(ctx.user.id),
        },
    )
    return decided
