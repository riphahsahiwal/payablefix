"""Membership router: admin-managed approval limits (Phase 4a, FR-38).

Least privilege for the admin role: an admin approves only inside a
configured, finite approval limit (services/exceptions.py, F1), so a
limit has to be settable through the product. This endpoint is the
only write path for another member's limit:

- Caller must be an admin of the same tenant (``require_roles``).
- An admin cannot set their OWN limit (self-grant is a bypass: the
  setter's limit would be whatever they choose). The first limit for
  a new admin is set by another admin, or — for the very first admin
  — by direct database action (seed / founder SQL); see
  docs/security/ADMIN_LEAST_PRIVILEGE.md.
- The setter must hold a finite limit themselves, and the new limit
  may not exceed the setter's own limit (an admin cannot grant more
  financial authority than they hold).
- Setting ``null`` removes the limit (fail-closed: that member can
  no longer approve anything until a limit is set again).
- The change writes an ``approval_limit_changed`` audit event in the
  same transaction as the update.

The UPDATE itself goes through the SECURITY DEFINER function
``public.set_approval_limit`` (migration 20261125120001): the
memberships table carries only the own-rows SELECT policy, so a
plain UPDATE by the app role touches zero rows for another user.
"""

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ap_invoice.api.deps import ApiError, RequestContext, require_roles
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.logging import get_logger
from ap_invoice.services import audit_log, repo

logger = get_logger(__name__)

router = APIRouter(prefix="/memberships", tags=["memberships"])


class ApprovalLimitRequest(BaseModel):
    """New approval limit in PKR; null removes the limit."""

    approval_limit: Decimal | None


@router.put("/{user_id}")
def set_approval_limit(
    user_id: UUID,
    body: ApprovalLimitRequest,
    ctx: Annotated[RequestContext, Depends(require_roles("admin"))],
) -> dict[str, object]:
    """Set a member's approval limit (admin only, never your own)."""
    if user_id == ctx.user.id:
        raise ApiError(
            "FORBIDDEN",
            "An admin cannot set their own approval limit; ask another admin.",
            403,
        )
    new_limit = body.approval_limit
    if new_limit is not None:
        if not new_limit.is_finite() or new_limit <= 0:
            raise ApiError(
                "VALIDATION_ERROR",
                "approval_limit must be a positive finite amount or null.",
            )
        # The setter's own limit bounds what they may grant; a setter
        # with no (or non-finite) limit may grant nothing at all.
        if ctx.approval_limit is None or not ctx.approval_limit.is_finite():
            raise ApiError(
                "APPROVAL_LIMIT_NOT_CONFIGURED",
                "You have no approval limit configured, so you cannot grant one.",
                403,
            )
        if new_limit > ctx.approval_limit:
            raise ApiError(
                "FORBIDDEN",
                "A limit cannot exceed your own approval limit.",
                403,
            )
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        target = repo.get_membership_for_user(conn, user_id, ctx.tenant_id)
        if target is None:
            raise ApiError(
                "NOT_FOUND",
                "No membership for this user in your tenant.",
                404,
            )
        old_limit = target.get("approval_limit")
        with conn.cursor() as cur:
            cur.execute(
                "SELECT role, approval_limit FROM public.set_approval_limit(%s, %s, %s)",
                (user_id, ctx.tenant_id, new_limit),
            )
            row = cur.fetchone()
        if row is None:
            raise ApiError(
                "NOT_FOUND",
                "No membership for this user in your tenant.",
                404,
            )
        audit_log.write_audit(
            conn,
            ctx.tenant_id,
            ctx.user.id,
            "approval_limit_changed",
            "membership",
            user_id,
            {
                "role": row["role"],
                "old_approval_limit": str(old_limit) if old_limit is not None else None,
                "new_approval_limit": str(new_limit) if new_limit is not None else None,
            },
        )
    logger.info(
        "approval limit changed",
        extra={
            "event": "approval_limit_changed",
            "user_id": str(user_id),
            "tenant_id": str(ctx.tenant_id),
        },
    )
    return {
        "user_id": str(user_id),
        "tenant_id": str(ctx.tenant_id),
        "role": row["role"],
        "approval_limit": (
            str(row["approval_limit"]) if row["approval_limit"] is not None else None
        ),
    }
