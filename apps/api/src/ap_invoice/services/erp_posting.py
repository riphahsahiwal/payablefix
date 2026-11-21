"""ERP posting service: human approval must precede any posting.

Only invoices in status ``approved`` can be posted. The mock adapter
is idempotent on ``(tenant_id, idempotency_key)`` — a replay returns
the stored draft, never a second posting.

Approval is a point-in-time decision, so posting re-verifies it
against the *current* invoice state and the decider's *current*
limit before any draft is created: a total corrected upward past the
limit, a currency changed to a non-PKR one, a lowered limit after
approval, or a rejected exception anywhere on the invoice must all
refuse the posting. The checks mirror the F1
guards in ``services.exceptions.decide_exception`` (same codes, same
fail-closed semantics); the poster is also subject to segregation of
duties. A replay of an already-posted draft returns the stored draft
without re-verification — no new financial action is taken.
"""

from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.integrations import erp
from ap_invoice.services import audit_log, repo
from ap_invoice.services.exceptions import SUPPORTED_CURRENCY

# The platform authorizes amounts in PKR only; no currency conversion
# is performed anywhere. The single definition lives in
# services.exceptions; this import keeps the two in sync by
# construction (identity, not convention).


class PostingError(Exception):
    """Posting rejected; carries the API error code."""

    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _verify_approval_still_valid(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice: dict[str, Any],
) -> None:
    """Re-verify the stored approval against the current state.

    Raises PostingError (403) on the first failing check:

    - segregation of duties: the poster must not be the uploader or
      the last field editor (either could have shaped the amount
      after approval);
    - the invoice must have an approval record at all (an 'approved'
      status with no approval row is not trustworthy);
    - no exception on the invoice may have been rejected (a
      rejection is final for the invoice — P0: the posting check
      must not trust the invoice status plus the latest approval
      alone, or a rejected invoice could be posted from an
      inconsistent state);
    - the decider must still hold a membership in this tenant;
    - the F1 guards, applied to the *current* total/currency and the
      decider's *current* limit: missing total, zero/negative/
      non-finite total, missing or unsupported currency, missing
      approver limit, total above the limit. Admin is exempt from
      the *limit* only, never from the total/currency checks.
    """
    if invoice.get("uploaded_by") == user_id:
        raise PostingError(
            "SEGREGATION_OF_DUTIES",
            "The uploader cannot post their own invoice.",
            status=403,
        )
    last_editor = repo.last_field_editor(conn, tenant_id, invoice["id"])
    if last_editor is not None and last_editor == user_id:
        raise PostingError(
            "SEGREGATION_OF_DUTIES",
            "The last field editor cannot post this invoice.",
            status=403,
        )
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.decided_by FROM public.approvals a"
            " JOIN public.exceptions e ON e.id = a.exception_id"
            " WHERE a.tenant_id = %s AND e.invoice_id = %s"
            " AND a.decision = 'approve'"
            " ORDER BY a.decided_at DESC LIMIT 1",
            (tenant_id, invoice["id"]),
        )
        row = cur.fetchone()
    if row is None:
        raise PostingError(
            "APPROVAL_NOT_FOUND",
            "No approval record exists for this invoice; it cannot be posted.",
            status=403,
        )
    with conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.exceptions"
            " WHERE tenant_id = %s AND invoice_id = %s AND status = 'rejected'",
            (tenant_id, invoice["id"]),
        )
        rejected_count = int((cur.fetchone() or {"n": 0})["n"])
    if rejected_count:
        raise PostingError(
            "EXCEPTION_REJECTED",
            "An exception on this invoice was rejected; a rejected invoice cannot be posted.",
            status=403,
        )
    memberships = repo.get_memberships(conn, row["decided_by"])
    membership = next((m for m in memberships if m["tenant_id"] == tenant_id), None)
    if membership is None:
        raise PostingError(
            "FORBIDDEN",
            "The original decider no longer has a membership in this tenant.",
            status=403,
        )
    role = membership["role"]
    raw_limit = membership.get("approval_limit")
    approval_limit = Decimal(str(raw_limit)) if raw_limit is not None else None
    total = invoice.get("total")
    currency = invoice.get("currency")
    if total is None:
        raise PostingError(
            "INVOICE_TOTAL_MISSING",
            "Invoice total is missing; correct the invoice before posting.",
            status=403,
        )
    if not total.is_finite():
        raise PostingError(
            "INVOICE_TOTAL_INVALID",
            "Invoice total is not a finite amount; correct the invoice before posting.",
            status=403,
        )
    if total <= 0:
        raise PostingError(
            "INVOICE_TOTAL_INVALID",
            "Invoice total must be a positive amount to post;"
            " zero or negative totals need a separate credit-note"
            " or adjustment workflow.",
            status=403,
        )
    if role == "approver" and (approval_limit is None or not approval_limit.is_finite()):
        raise PostingError(
            "APPROVAL_LIMIT_NOT_CONFIGURED",
            "Approver has no approval limit configured; ask an admin to set one.",
            status=403,
        )
    if currency is None or currency != SUPPORTED_CURRENCY:
        raise PostingError(
            "CURRENCY_NOT_SUPPORTED",
            f"Invoice currency {currency or 'missing'} is not supported"
            f" for posting; only {SUPPORTED_CURRENCY} invoices can be"
            " posted. No exchange rate is applied.",
            status=403,
        )
    if role != "admin" and approval_limit is not None and total > approval_limit:
        raise PostingError(
            "APPROVAL_LIMIT_EXCEEDED",
            f"Invoice total {total} exceeds the decider's approval limit {approval_limit}.",
            status=403,
        )


def post_invoice(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
    idempotency_key: str,
) -> dict[str, Any]:
    """Post an approved invoice as a draft to the ERP adapter.

    The invoice row is locked for the transaction, so two concurrent
    posts on the same invoice serialize: the second sees the posted
    status (or the first post's idempotency row) instead of posting
    a second draft.
    """
    invoice = repo.get_invoice_with_lines(conn, tenant_id, invoice_id, for_update=True)
    if invoice is None:
        raise PostingError("NOT_FOUND", "Invoice not found.", status=404)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT invoice_id, response FROM public.erp_postings"
            " WHERE tenant_id = %s AND idempotency_key = %s",
            (tenant_id, idempotency_key),
        )
        existing = cur.fetchone()
    if existing is not None:
        if str(existing["invoice_id"]) != str(invoice_id):
            raise PostingError(
                "IDEMPOTENCY_REPLAY_MISMATCH",
                "This idempotency key was already used for a different invoice.",
                status=409,
            )
        return {
            "invoice_id": str(invoice_id),
            "status": "posted",
            "draft_id": (existing["response"] or {}).get("draft_id"),
            "replayed": True,
        }
    if invoice["status"] != "approved":
        # Re-check for a posting first: a concurrent post with this key
        # may have completed since the pre-check above, in which case
        # this is a replay, not a conflict.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT response FROM public.erp_postings"
                " WHERE tenant_id = %s AND idempotency_key = %s",
                (tenant_id, idempotency_key),
            )
            completed = cur.fetchone()
        if completed is not None:
            return {
                "invoice_id": str(invoice_id),
                "status": "posted",
                "draft_id": (completed["response"] or {}).get("draft_id"),
                "replayed": True,
            }
        raise PostingError(
            "CONFLICT",
            f"Only approved invoices can be posted (current: {invoice['status']}).",
            status=409,
        )
    _verify_approval_still_valid(conn, tenant_id, user_id, invoice)
    result = erp.post_draft(
        conn,
        tenant_id,
        invoice_id,
        idempotency_key,
        invoice["invoice_number"],
    )
    if result.get("replayed"):
        # A concurrent post with this key already posted (and audited)
        # the invoice; return its draft without a second audit event.
        return {
            "invoice_id": str(invoice_id),
            "status": "posted",
            "draft_id": result.get("draft_id"),
            "replayed": True,
        }
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = 'posted', updated_at = now()"
            " WHERE tenant_id = %s AND id = %s",
            (tenant_id, invoice_id),
        )
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "invoice_posted",
        "invoice",
        invoice_id,
        {"draft_id": result.get("draft_id"), "adapter": "mock"},
    )
    return {
        "invoice_id": str(invoice_id),
        "status": "posted",
        "draft_id": result.get("draft_id"),
        "replayed": False,
    }
