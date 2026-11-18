"""Exception service: queue reads + the human decision workflow.

Safety (PRD §6 US-5, RULES.md §7): the decider must hold approver/admin,
must not be the invoice uploader or the last field editor (segregation
of duties), and the invoice total must be within their approval limit
(admin exempt). A decision writes the ``approvals`` row and its audit
row in the same transaction. There is no auto-approval path anywhere.

Fail-closed financial authorization (F1): a missing invoice total can
never be approved by anyone; an ordinary approver must hold an
explicitly configured limit (a NULL limit is not unlimited); a
non-PKR amount must never be compared numerically to a PKR limit.
The platform authorizes amounts in PKR only and performs no currency
conversion, so an approver deciding a foreign-currency invoice fails
closed. Admin is exempt from the *limit* only — never from the
missing-total check — and is the escalation path for foreign-currency
invoices.
"""

from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.services import audit_log, repo

# The only currency an approver may decide in. The platform performs
# no currency conversion; foreign-currency invoices escalate to admin.
SUPPORTED_CURRENCY = "PKR"


class DecisionError(Exception):
    """Decision rejected; carries the API error code."""

    def __init__(self, code: str, message: str, status: int = 403) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def list_exceptions(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    limit: int,
    offset: int,
    status: str | None = None,
    reason_code: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Open/closed exception queue with invoice context."""
    where = ["e.tenant_id = %s"]
    params: list[Any] = [tenant_id]
    if status:
        where.append("e.status = %s")
        params.append(status)
    if reason_code:
        where.append("e.reason_code = %s")
        params.append(reason_code)
    clause = " AND ".join(where)
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT count(*) AS n FROM public.exceptions e WHERE {clause}",
            tuple(params),
        )
        total = int((cur.fetchone() or {"n": 0})["n"])
        cur.execute(
            "SELECT e.*, i.invoice_number, i.total AS invoice_total,"
            " i.currency AS invoice_currency"
            " FROM public.exceptions e"
            " JOIN public.invoices i ON i.id = e.invoice_id"
            f" WHERE {clause} ORDER BY e.created_at DESC"
            " LIMIT %s OFFSET %s",
            tuple(params) + (limit, offset),
        )
        rows = [dict(r) for r in cur.fetchall()]
    return [_serialise_exception(r) for r in rows], total


def _serialise_exception(row: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in row.items():
        if isinstance(value, (Decimal, UUID)):
            out[key] = str(value)
        elif hasattr(value, "isoformat"):
            out[key] = value.isoformat()
        else:
            out[key] = value
    return out


def get_exception(
    conn: psycopg.Connection[Any], tenant_id: UUID, exception_id: UUID
) -> dict[str, Any] | None:
    """One exception with its invoice, evidence and prior decisions."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT e.*, i.invoice_number, i.total AS invoice_total,"
            " i.currency AS invoice_currency, i.vendor_id, i.uploaded_by"
            " FROM public.exceptions e"
            " JOIN public.invoices i ON i.id = e.invoice_id"
            " WHERE e.tenant_id = %s AND e.id = %s",
            (tenant_id, exception_id),
        )
        row = cur.fetchone()
        if row is None:
            return None
        result = _serialise_exception(dict(row))
        cur.execute(
            "SELECT * FROM public.approvals WHERE tenant_id = %s"
            " AND exception_id = %s ORDER BY decided_at",
            (tenant_id, exception_id),
        )
        result["decisions"] = [_serialise_exception(dict(r)) for r in cur.fetchall()]
        return result


def decide_exception(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    role: str,
    approval_limit: Decimal | None,
    exception_id: UUID,
    decision: str,
    reason: str,
) -> dict[str, Any]:
    """Record a human decision on an open exception.

    Fail-closed guards (F1), checked after role and segregation of
    duties, before the limit comparison: a missing invoice total
    blocks every role; an approver without an explicitly configured
    limit is blocked; a non-PKR (or missing) currency blocks every
    approver, while admin remains the escalation path for such
    invoices. Zero and negative totals are valid amounts (a negative
    total is a credit note) and pass through to the limit comparison.

    Idempotency: replaying the exact same decision by the same decider
    returns the stored approval instead of erroring; a different body
    on an already-decided exception is a 409 CONFLICT.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT e.*, i.invoice_number, i.total AS invoice_total,"
            " i.currency AS invoice_currency, i.uploaded_by"
            " FROM public.exceptions e"
            " JOIN public.invoices i ON i.id = e.invoice_id"
            " WHERE e.tenant_id = %s AND e.id = %s FOR UPDATE",
            (tenant_id, exception_id),
        )
        row = cur.fetchone()
        if row is None:
            raise DecisionError("NOT_FOUND", "Exception not found.", status=404)
        exc = dict(row)
        cur.execute(
            "SELECT * FROM public.approvals WHERE tenant_id = %s"
            " AND exception_id = %s ORDER BY decided_at DESC LIMIT 1",
            (tenant_id, exception_id),
        )
        prior = cur.fetchone()

    if exc["status"] != "open":
        if (
            prior is not None
            and str(prior["decided_by"]) == str(user_id)
            and prior["decision"] == decision
            and prior["reason"] == reason
        ):
            return {
                "exception_id": str(exception_id),
                "status": exc["status"],
                "decision": decision,
                "replayed": True,
            }
        raise DecisionError(
            "CONFLICT",
            f"Exception is already {exc['status']}.",
            status=409,
        )
    if role not in ("approver", "admin"):
        raise DecisionError("FORBIDDEN", "Only approvers and admins can decide exceptions.")
    if user_id == exc["uploaded_by"]:
        raise DecisionError(
            "SEGREGATION_OF_DUTIES",
            "The uploader cannot decide their own invoice's exceptions.",
        )
    last_editor = repo.last_field_editor(conn, tenant_id, exc["invoice_id"])
    if last_editor is not None and user_id == last_editor:
        raise DecisionError(
            "SEGREGATION_OF_DUTIES",
            "The last field editor cannot decide this exception.",
        )
    total = exc["invoice_total"]
    currency = exc["invoice_currency"]
    # Fail-closed financial authorization (F1). Each guard raises
    # before any approval can be recorded.
    if total is None:
        raise DecisionError(
            "INVOICE_TOTAL_MISSING",
            "Invoice total is missing; correct the invoice before deciding.",
        )
    if role == "approver" and approval_limit is None:
        raise DecisionError(
            "APPROVAL_LIMIT_NOT_CONFIGURED",
            "Approver has no approval limit configured; ask an admin to set one.",
        )
    if role != "admin" and (currency is None or currency != SUPPORTED_CURRENCY):
        raise DecisionError(
            "CURRENCY_NOT_SUPPORTED",
            f"Invoice currency {currency or 'missing'} is not supported"
            f" for approval; only {SUPPORTED_CURRENCY} invoices can be"
            " decided by an approver.",
        )
    if (
        role != "admin"
        and approval_limit is not None
        and total is not None
        and total > approval_limit
    ):
        raise DecisionError(
            "APPROVAL_LIMIT_EXCEEDED",
            f"Invoice total {total} exceeds your approval limit {approval_limit}.",
        )

    new_status = "approved" if decision == "approve" else "rejected"
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.approvals"
            " (tenant_id, exception_id, decided_by, decision, reason)"
            " VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (tenant_id, exception_id, user_id, decision, reason),
        )
        approval = cur.fetchone()
        assert approval is not None
        cur.execute(
            "UPDATE public.exceptions SET status = %s, updated_at = now() WHERE id = %s",
            (new_status, exception_id),
        )
    audit_event_id = audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "exception_decided",
        "exception",
        exception_id,
        {
            "decision": decision,
            "reason": reason,
            "invoice_id": str(exc["invoice_id"]),
            "approval_id": str(approval["id"]),
        },
    )
    # Approving every open exception flips the invoice to 'approved';
    # rejecting any exception flips it to 'rejected'.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.exceptions"
            " WHERE tenant_id = %s AND invoice_id = %s AND status = 'open'",
            (tenant_id, exc["invoice_id"]),
        )
        open_count = int((cur.fetchone() or {"n": 0})["n"])
        new_invoice_status = None
        if decision == "reject":
            new_invoice_status = "rejected"
        elif open_count == 0:
            new_invoice_status = "approved"
        if new_invoice_status is not None:
            cur.execute(
                "UPDATE public.invoices SET status = %s, updated_at = now()"
                " WHERE tenant_id = %s AND id = %s",
                (new_invoice_status, tenant_id, exc["invoice_id"]),
            )
            audit_log.write_audit(
                conn,
                tenant_id,
                user_id,
                "invoice_status_changed",
                "invoice",
                exc["invoice_id"],
                {"status": new_invoice_status},
            )
    return {
        "exception_id": str(exception_id),
        "status": new_status,
        "decision": decision,
        "replayed": False,
        "audit_event_id": audit_event_id,
    }
