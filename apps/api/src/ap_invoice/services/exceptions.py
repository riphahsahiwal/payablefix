"""Exception service: queue reads + the human decision workflow.

Safety (PRD §6 US-5, RULES.md §7): the decider must hold approver/admin,
must not be the invoice uploader or the last field editor (segregation
of duties), and the invoice total must be within their approval limit
— the limit binds admin exactly as it binds approvers (Phase 4a,
FR-38 least privilege; an admin approves only inside a configured
limit). A decision writes the ``approvals`` row and its audit
row in the same transaction. There is no auto-approval path anywhere.

Fail-closed financial authorization (F1): approval requires a valid
positive PKR total inside the decider's limit. A missing total, a
zero or negative total, a non-finite total (NaN or Infinity — the
numeric column accepts them, and Decimal comparisons on them raise
instead of returning False), a missing or unsupported currency, a NULL
decider limit, or a total above the limit all fail closed for
APPROVE — for every role, including admin. Admin is exempt from no
financial guard, and cannot approve a foreign-currency invoice
(admin may reject or defer it).
Rejection stays usable: it authorizes no payment, so an authorized
decider may still reject an invoice whose approval is blocked. The
platform authorizes amounts in PKR only and performs no currency
conversion; a non-PKR amount is never compared numerically to a PKR
limit. Zero/negative totals (credit notes, adjustments) need a
separately specified workflow and cannot be approved here — except
through the credit-note chain (FR-07, Phase 5): a credit note typed
``credit_note`` and linked to its original invoice is approved in
two steps, approver first (recorded, exception stays open) then
admin (closes the exception), with amount validation against the
original total at both steps. Debit notes are deferred and have no
chain. Decisions on an open exception of an already-approved or posted invoice are
refused (409 INVOICE_TERMINAL, ADR-0008 Option A): such an exception
is inconsistent state, and deciding it would silently un-approve
the invoice. Rejected invoices are not covered — deciding their
remaining open exceptions is the normal flow.
"""

from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.config import FINANCIAL_HOLD_MESSAGE, settings
from ap_invoice.services import audit_log, repo

# The only currency an approver may decide in. The platform performs
# no currency conversion; foreign-currency invoices escalate to admin.
# FR-14: INV-2026-207 (USD 342,694.42, seeded synthetic) is retained
# as an open guard-test artifact under this rule — open/undecided,
# never to be approved, rejected, posted or deleted by this code path.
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
    q: str | None = None,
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
    if q and (term := q.strip().lower()):
        # Literal substring search includes spaces in user-facing reason labels.
        words = term.replace("-", " ").replace("_", " ").replace("quantity", "qty")
        where.append(
            "(strpos(lower(i.invoice_number), %s) > 0 OR strpos(e.invoice_id::text, %s) > 0"
            " OR strpos(replace(lower(e.reason_code::text), '_', ' '), %s) > 0)"
        )
        params.extend([term, term, words])
    source = (
        " FROM public.exceptions e JOIN public.invoices i"
        " ON i.id = e.invoice_id AND i.tenant_id = e.tenant_id WHERE " + " AND ".join(where)
    )
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) AS n" + source, tuple(params))
        total = int((cur.fetchone() or {"n": 0})["n"])
        cur.execute(
            "SELECT e.*, i.invoice_number, i.total AS invoice_total,"
            " i.currency AS invoice_currency"
            f"{source} ORDER BY e.created_at DESC, e.id DESC"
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


def _validate_credit_note_approval(
    conn: psycopg.Connection[Any], tenant_id: UUID, exc: dict[str, Any]
) -> None:
    """Fail-closed amount/link validation for a credit-note approval.

    Re-run at BOTH chain steps (approver and admin): the link or the
    original could have changed between them. The credit must be
    linked, PKR, negative, no larger than the original total, and the
    original must still be approved or posted (a disputed/voided
    original credits nothing).
    """
    total = exc["invoice_total"]
    currency = exc["invoice_currency"]
    if exc.get("original_invoice_id") is None:
        raise DecisionError(
            "CREDIT_NOTE_NOT_LINKED",
            "This credit note is not linked to an original invoice; link it before approving.",
            status=409,
        )
    if total is None or not total.is_finite() or total >= 0:
        raise DecisionError(
            "INVOICE_TOTAL_INVALID",
            "A credit note total must be a negative amount.",
        )
    if currency is None or currency != SUPPORTED_CURRENCY:
        raise DecisionError(
            "CURRENCY_NOT_SUPPORTED",
            f"Credit notes are {SUPPORTED_CURRENCY}-only; this one is {currency or 'missing'}.",
        )
    with conn.cursor() as cur:
        cur.execute(
            "SELECT total, currency, status, vendor_id FROM public.invoices"
            " WHERE tenant_id = %s AND id = %s",
            (tenant_id, exc["original_invoice_id"]),
        )
        original = cur.fetchone()
    if original is None:
        raise DecisionError(
            "CREDIT_NOTE_NOT_LINKED",
            "The linked original invoice no longer exists in this tenant.",
            status=409,
        )
    original_total = original["total"]
    if (
        original_total is None
        or not original_total.is_finite()
        or original_total <= 0
        or abs(total) > original_total
    ):
        raise DecisionError(
            "CREDIT_NOTE_AMOUNT_EXCEEDS_ORIGINAL",
            "The credit amount exceeds the original invoice total.",
        )
    if original["status"] not in ("approved", "posted"):
        raise DecisionError(
            "CREDIT_NOTE_ORIGINAL_NOT_APPROVED",
            f"The original invoice is '{original['status']}', not approved or posted.",
            status=409,
        )
    if original["currency"] != SUPPORTED_CURRENCY:
        raise DecisionError(
            "CURRENCY_NOT_SUPPORTED",
            "The original invoice is not PKR; its credit note cannot be approved.",
        )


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
    duties, before the limit comparison — they gate APPROVE only. A
    missing invoice total, a zero, negative or non-finite total, a
    non-PKR (or missing) currency, a decider without an explicitly
    configured limit (NULL or non-finite), or a total above the
    decider's limit all block approval for every role, including
    admin (Phase 4a, FR-38 least privilege: admin status no longer
    bypasses financial limits — an admin approves only inside a
    configured limit, set by another admin; see
    api/memberships.py::set_approval_limit). Admin still cannot
    approve a foreign-currency invoice; admin may reject or defer
    it. REJECT is unaffected by these guards: it authorizes no
    payment. Zero and negative totals are credit notes or
    adjustments and need a separately specified workflow.

    Idempotency: replaying the exact same decision by the same decider
    returns the stored approval instead of erroring; a different body
    on an already-decided exception is a 409 CONFLICT. For credit
    notes, an approver's approve is recorded but leaves the exception
    open pending the admin (see the chain in the module docstring);
    replaying that same approver decision returns it as replayed.
    """
    if settings.financial_actions_held:
        raise DecisionError("FINANCIAL_ACTION_HOLD", FINANCIAL_HOLD_MESSAGE, status=403)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT e.*, i.invoice_number, i.total AS invoice_total,"
            " i.currency AS invoice_currency, i.status AS invoice_status,"
            " i.document_type AS invoice_document_type,"
            " i.original_invoice_id AS original_invoice_id,"
            " i.uploaded_by"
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
    # Terminal-invoice guard (SEC, 24% program; ADR-0008 Option A).
    # An open exception on an approved or posted invoice is
    # inconsistent state — no API path can create one, because
    # correction and rematch refuse terminal invoices — and deciding
    # it would silently un-approve the invoice: a reject flips the
    # invoice to 'rejected' (and a posted invoice back out of the
    # ERP flow) with no invalidation of the prior approval. The
    # decision is refused with 409 INVOICE_TERMINAL for every role.
    # 'Rejected' invoices are NOT covered: deciding their remaining
    # open exceptions is the normal flow (the decisions are
    # recorded, the invoice stays rejected).
    if exc.get("invoice_status") in ("approved", "posted", "voided"):
        raise DecisionError(
            "INVOICE_TERMINAL",
            f"Invoice in status '{exc.get('invoice_status')}' is terminal"
            " and its exceptions cannot be decided.",
            status=409,
        )
    # FR-08: a disputed invoice is on hold — no decision while the
    # dispute stands. (Voided is terminal above.)
    if exc.get("invoice_status") == "disputed":
        raise DecisionError(
            "INVOICE_DISPUTED",
            "Invoice is disputed; resolve the dispute before deciding its exceptions.",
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
    # FR-07: a credit note is approved through its own two-step chain,
    # never through the normal positive-total guards below (which
    # would block every negative total). The chain is approver first
    # (recorded, exception stays open) then admin (closes it); both
    # steps re-validate the amount against the original invoice.
    # Classification is by document_type ONLY: a negative-total row
    # that is not typed 'credit_note' stays under the old
    # INVOICE_TOTAL_INVALID guard (test_decision_guards pins this) —
    # the total-sign fallback is used at match time only, where it
    # can only force an exception, never an approval. (A Decimal
    # comparison here would also 500 on a NaN total; the finiteness
    # guard below must run first.)
    is_credit_note = exc.get("invoice_document_type") == "credit_note"
    if decision == "approve" and is_credit_note:
        _validate_credit_note_approval(conn, tenant_id, exc)
        if role == "approver":
            if (
                prior is not None
                and str(prior["decided_by"]) == str(user_id)
                and prior["decision"] == "approve"
                and prior["reason"] == reason
            ):
                return {
                    "exception_id": str(exception_id),
                    "status": "open",
                    "decision": "approve",
                    "pending_admin": True,
                    "replayed": True,
                }
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO public.approvals"
                    " (tenant_id, exception_id, decided_by, decision, reason)"
                    " VALUES (%s, %s, %s, %s, %s) RETURNING id",
                    (tenant_id, exception_id, user_id, "approve", reason),
                )
                approval = cur.fetchone()
                assert approval is not None
            audit_event_id = audit_log.write_audit(
                conn,
                tenant_id,
                user_id,
                "credit_note_approver_approved",
                "exception",
                exception_id,
                {
                    "decision": "approve",
                    "reason": reason,
                    "invoice_id": str(exc["invoice_id"]),
                    "approval_id": str(approval["id"]),
                    "invoice_total": str(total) if total is not None else None,
                    "invoice_currency": currency,
                    "original_invoice_id": (
                        str(exc["original_invoice_id"]) if exc.get("original_invoice_id") else None
                    ),
                    "pending_admin": True,
                },
            )
            return {
                "exception_id": str(exception_id),
                "status": "open",
                "decision": "approve",
                "pending_admin": True,
                "replayed": False,
                "audit_event_id": audit_event_id,
            }
        # Admin closes the chain — but only after an approver has
        # approved first, and never by the same person who approved
        # as approver (two-person rule, not just two roles).
        with conn.cursor() as cur:
            cur.execute(
                "SELECT decided_by FROM public.approvals WHERE tenant_id = %s"
                " AND exception_id = %s AND decision = 'approve'"
                " ORDER BY decided_at DESC LIMIT 1",
                (tenant_id, exception_id),
            )
            approver_row = cur.fetchone()
        if approver_row is None:
            raise DecisionError(
                "CREDIT_NOTE_REQUIRES_APPROVER",
                "A credit note needs an approver's approval before the admin can approve it.",
                status=403,
            )
        if str(approver_row["decided_by"]) == str(user_id):
            raise DecisionError(
                "SEGREGATION_OF_DUTIES",
                "The admin closing a credit note cannot be the approver who approved it first.",
            )
        # Fall through to the normal insert + close below: the F1
        # guards are skipped for this branch by construction (the
        # else below only runs for non-credit-note approvals).
    # Fail-closed financial authorization (F1). The guards gate
    # APPROVE only: approval authorizes payment, so it requires a
    # valid positive PKR total inside the decider's limit. REJECT
    # authorizes no payment, so an authorized decider may still
    # reject an invoice whose approval is blocked (role and
    # segregation-of-duties checks above still apply). Admin may
    # reject or defer a foreign-currency invoice, never approve it;
    # no currency conversion is performed anywhere. Phase 4a (FR-38):
    # the limit binds admin exactly as it binds approvers — a NULL
    # or non-finite limit blocks approval for every decider role,
    # and a total above the decider's limit blocks it too.
    elif decision == "approve":
        if total is None:
            raise DecisionError(
                "INVOICE_TOTAL_MISSING",
                "Invoice total is missing; correct the invoice before approving.",
            )
        if not total.is_finite():
            # NaN/Infinity are storable in a numeric column, and a
            # Decimal comparison on them raises InvalidOperation
            # (a 500) instead of failing closed — so check finiteness
            # explicitly, before any comparison. Without this, an
            # infinite total would even approve for admin (no limit
            # check applies to that role).
            raise DecisionError(
                "INVOICE_TOTAL_INVALID",
                "Invoice total is not a finite amount; correct the invoice before approving.",
            )
        if total <= 0:
            raise DecisionError(
                "INVOICE_TOTAL_INVALID",
                "Invoice total must be a positive amount to approve;"
                " zero or negative totals need a separate credit-note"
                " or adjustment workflow.",
            )
        if approval_limit is None or not approval_limit.is_finite():
            raise DecisionError(
                "APPROVAL_LIMIT_NOT_CONFIGURED",
                "Decider has no approval limit configured; ask an admin to set one.",
            )
        if currency is None or currency != SUPPORTED_CURRENCY:
            raise DecisionError(
                "CURRENCY_NOT_SUPPORTED",
                f"Invoice currency {currency or 'missing'} is not supported"
                f" for approval; only {SUPPORTED_CURRENCY} invoices can be"
                " approved. Reject or defer foreign-currency invoices"
                " instead; no exchange rate is applied.",
            )
        if total > approval_limit:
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
            # C-16/B-08: decision-time figures, so the trail can
            # answer "what amount was approved, in what currency,
            # under whose limit, at that moment". Total is None
            # only when the invoice has no total (reject path);
            # approval_limit is None only on the reject path (an
            # approval always carries a configured, finite limit —
            # Phase 4a FR-38 binds admin to the limit too).
            "invoice_total": str(total) if total is not None else None,
            "invoice_currency": currency,
            "approval_limit": (str(approval_limit) if approval_limit is not None else None),
        },
    )
    # Approving every open exception flips the invoice to 'approved';
    # rejecting any exception flips it to 'rejected'. A rejection is
    # FINAL for the invoice (P0): once any exception on it is
    # rejected, approving the remaining open exceptions records those
    # decisions but must not resurrect the invoice to 'approved' —
    # otherwise one approval silently overrides a human's refusal.
    # A posted invoice likewise never flips back to 'approved'.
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
            cur.execute(
                "SELECT count(*) AS n FROM public.exceptions"
                " WHERE tenant_id = %s AND invoice_id = %s AND status = 'rejected'",
                (tenant_id, exc["invoice_id"]),
            )
            rejected_count = int((cur.fetchone() or {"n": 0})["n"])
            if rejected_count == 0 and exc.get("invoice_status") != "posted":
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
