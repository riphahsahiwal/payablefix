"""ERP posting service: human approval must precede any posting.

Only invoices in status ``approved`` can be posted. The mock adapter
is idempotent on ``(tenant_id, idempotency_key)`` — a replay returns
the stored draft, never a second posting.
"""

from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.integrations import erp
from ap_invoice.services import audit_log, repo


class PostingError(Exception):
    """Posting rejected; carries the API error code."""

    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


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
