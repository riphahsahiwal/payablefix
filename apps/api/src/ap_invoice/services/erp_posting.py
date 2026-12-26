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

Failure recording (P1): if the adapter raises, the attempt is
recorded — not lost. ``record_posting_failure`` writes a
``erp_postings`` row with ``status='failed'`` (error, transient /
permanent, attempt count) plus an ``invoice_posting_failed`` audit
event, on its own committed connection: the posting transaction
rolls back, so the record cannot live in it (same pattern as
``record_storage_upload_failure``). The invoice stays ``approved``.
The recording MUST happen in the route layer, after the posting
transaction has rolled back — never inside ``post_invoice``: this
transaction holds the invoice row ``FOR UPDATE`` and the failed
row's ``invoice_id`` foreign key needs a ``FOR KEY SHARE`` lock on
that same row, so recording on a second connection while the
transaction is still open deadlocks the request forever (verified
2026-11-22: the adapter-failure test hung with the record INSERT
waiting on the request transaction's row lock). The adapter error
therefore travels out on the ``PostingError`` (``adapter_error``)
and the route records it once the lock is released.
A retry with the same key re-verifies the approval and re-attempts
(transient failures only); a permanent failure is never
re-attempted — the adapter is not called again. There is no
automatic in-request retry: holding the invoice row lock and a
pooled DB connection through backoff sleeps would starve the
5-connection pool, so retries are deliberate human actions reusing
the stored key. See ``docs/erp/ADAPTER_CONTRACT.md``.
"""

from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.config import FINANCIAL_HOLD_MESSAGE, settings
from ap_invoice.db import get_conn, jsonb, set_rls_context
from ap_invoice.integrations import erp
from ap_invoice.integrations.erp import ERPAdapterError
from ap_invoice.logging import get_logger
from ap_invoice.services import audit_log, repo
from ap_invoice.services.exceptions import SUPPORTED_CURRENCY

logger = get_logger(__name__)

# Bound on waiting for a row/advisory lock inside a posting
# transaction (Postgres ``lock_timeout``). Without it a post blocked
# behind a long-held invoice lock waits forever while holding one of
# the 5 pooled connections (R3-adjacent starvation: the request
# never returns, the connection never comes back). 10 s is generous
# for the mock adapter (milliseconds) and for a real adapter's
# lock waits, and far below the 30 s pool-borrow timeout. A timeout
# is a transient contention failure (503, retryable), never an
# adapter failure: no adapter attempt was made, so no failed
# posting row is recorded for it. The recording path uses a
# shorter bound (5 s) because it must never out-wait the request
# it is recording.
_LOCK_TIMEOUT = "10s"
_RECORD_LOCK_TIMEOUT = "5s"

# The platform authorizes amounts in PKR only; no currency conversion
# is performed anywhere. The single definition lives in
# services.exceptions; this import keeps the two in sync by
# construction (identity, not convention).


class PostingError(Exception):
    """Posting rejected; carries the API error code.

    ``adapter_error`` is set only when the ERP adapter itself
    raised: the route records the failed attempt (see
    ``record_posting_failure``) after the posting transaction has
    rolled back. It is never set for guard rejections (wrong
    status, permanent prior failure, approval no longer valid).
    """

    def __init__(
        self,
        code: str,
        message: str,
        status: int = 400,
        adapter_error: BaseException | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        self.adapter_error = adapter_error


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
    - the decider must still hold a membership in this tenant
      (looked up through the SECURITY DEFINER
      ``public.membership_for_user`` — a plain memberships SELECT
      under the poster's RLS context only ever shows the poster's
      own rows, so it cannot see the decider's; Phase 6);
    - the F1 guards, applied to the *current* total/currency and the
      decider's *current* limit: missing total, zero/negative/
      non-finite total, missing or unsupported currency, missing
      decider limit, total above the limit. Phase 4a (FR-38): the
      limit binds an admin decider exactly as it binds an approver
      decider — admin status exempts no financial guard.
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
    membership = repo.get_membership_for_user(conn, row["decided_by"], tenant_id)
    if membership is None:
        raise PostingError(
            "FORBIDDEN",
            "The original decider no longer has a membership in this tenant.",
            status=403,
        )
    role = membership["role"]
    raw_limit = membership.get("approval_limit")
    approval_limit = Decimal(str(raw_limit)) if raw_limit is not None else None
    # Phase 4a (FR-38): the decider must still hold an approval role
    # at posting time — a decider demoted to clerk/viewer after
    # approving cannot have their approval posted, and their limit
    # is re-checked below (it binds admin deciders too).
    if role not in ("approver", "admin"):
        raise PostingError(
            "FORBIDDEN",
            "The original decider no longer holds an approval role in this tenant.",
            status=403,
        )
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
    if approval_limit is None or not approval_limit.is_finite():
        raise PostingError(
            "APPROVAL_LIMIT_NOT_CONFIGURED",
            "Decider has no approval limit configured; ask an admin to set one.",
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
    if total > approval_limit:
        raise PostingError(
            "APPROVAL_LIMIT_EXCEEDED",
            f"Invoice total {total} exceeds the decider's approval limit {approval_limit}.",
            status=403,
        )


def _classify_adapter_error(error: BaseException) -> tuple[str, bool]:
    """Provider-independent failure class for an adapter exception.

    ``ERPAdapterError`` carries its own code + transient flag; any
    other exception (a bug, a transport error the adapter did not
    wrap) is transient — retrying a human-approved post with the
    same key is safe because the adapter is idempotent on the key,
    and the failure is recorded either way.
    """
    if isinstance(error, ERPAdapterError):
        return error.code, error.transient
    return "ERP_ADAPTER_ERROR", True


def record_posting_failure(
    tenant_id: UUID,
    user_id: UUID,
    invoice_id: UUID,
    idempotency_key: str,
    error: BaseException,
) -> None:
    """Record a failed posting attempt on its own committed connection.

    Call ONLY after the posting transaction has ended (rolled back):
    the failed row's ``invoice_id`` foreign key needs a ``FOR KEY
    SHARE`` lock on the invoice row, which the posting transaction
    holds ``FOR UPDATE`` until it ends — recording from inside that
    transaction deadlocks the request forever (see the module
    docstring). The posting's transaction rolls back, so the record
    cannot live in it. Writes (or updates) the ``erp_postings`` row for the key
    with ``status='failed'`` and an ``invoice_posting_failed`` audit
    event — the operator-visible evidence that the attempt happened
    and why. A row that is already ``posted`` is never overwritten:
    that is the timeout-after-commit case, where the draft exists
    and the retry replays it instead. The attempt count in the
    stored response is incremented atomically, so two concurrent
    failures cannot lose each other's count. Never raises: a failure
    to record must not mask the posting failure itself.
    """
    code, transient = _classify_adapter_error(error)
    message = (str(error) or code)[:500]
    try:
        with get_conn() as conn:
            set_rls_context(conn, user_id)
            with conn.cursor() as cur:
                # Bound the wait on the erp_postings row lock: a
                # concurrent recording for the same key holds it only
                # briefly, so a timeout here means real contention,
                # not a lost attempt — and recording must never hang
                # the 502 response it follows.
                cur.execute(
                    "SELECT set_config('lock_timeout', %s, true)",
                    (_RECORD_LOCK_TIMEOUT,),
                )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT status, response FROM public.erp_postings"
                    " WHERE tenant_id = %s AND idempotency_key = %s"
                    " FOR UPDATE",
                    (tenant_id, idempotency_key),
                )
                existing = cur.fetchone()
            if existing is not None and existing["status"] == "posted":
                return
            response = {
                "posted": False,
                "adapter": "mock",
                "invoice_id": str(invoice_id),
                "error": message,
                "adapter_error_code": code,
                "transient": transient,
                "permanent": not transient,
                "attempts": 1,
            }
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO public.erp_postings"
                    " (tenant_id, invoice_id, adapter, idempotency_key,"
                    "  status, response)"
                    " VALUES (%s, %s, 'mock', %s, 'failed', %s)"
                    " ON CONFLICT (tenant_id, idempotency_key) DO UPDATE"
                    " SET status = 'failed',"
                    "     response = jsonb_set(EXCLUDED.response, '{attempts}',"
                    "       to_jsonb(COALESCE((erp_postings.response->>'attempts')::int, 0) + 1)),"
                    "     updated_at = now()"
                    " WHERE erp_postings.status = 'failed'"
                    " RETURNING (response->>'attempts')::int AS attempts",
                    (
                        tenant_id,
                        invoice_id,
                        idempotency_key,
                        jsonb(response),
                    ),
                )
                stored = cur.fetchone()
            if stored is None:
                # A 'posted' row appeared between the check and the
                # upsert: the draft exists, so there is no failure
                # to record — the retry replays it instead.
                return
            attempts = int(stored["attempts"])
            audit_log.write_audit(
                conn,
                tenant_id,
                user_id,
                "invoice_posting_failed",
                "invoice",
                invoice_id,
                {
                    "adapter": "mock",
                    "adapter_error_code": code,
                    "transient": transient,
                    "attempts": attempts,
                    "error": message,
                },
            )
    except Exception:  # noqa: BLE001 -- recording must never mask the posting failure
        logger.warning(
            "posting failure could not be recorded",
            extra={"event": "posting_failure_record_failed"},
        )


def _reconcile_posted_invoice(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    user_id: UUID,
    invoice: dict[str, Any],
    draft_id: str | None,
) -> None:
    """Reconcile a divergent replay state (Phase 7).

    A stored ``posted`` row exists while the invoice is still
    ``approved`` — impossible through the mock flow (one
    transaction), producible out-of-band, and the exact shape of a
    real adapter's crash between provider commit and local commit.
    Returning the replay without flipping the invoice would answer
    "posted" while the invoice row still said "approved" and leave
    no ``invoice_posted`` event. So, in this same transaction, flip
    the invoice to ``posted`` and write the audit event (marked
    ``"reconciled": true`` plus the same posting-time figures as a
    fresh post). No adapter call is made and no approval
    re-verification runs: the financial action already happened;
    this only completes its local record. Restricted to status
    ``approved`` — a ``posted`` invoice replays unchanged, and any
    other status is left for an operator (flipping it would invent
    a posting outcome for an invoice never approved for posting).
    """
    if invoice["status"] != "approved":
        return
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = 'posted', updated_at = now()"
            " WHERE tenant_id = %s AND id = %s",
            (tenant_id, invoice["id"]),
        )
    audit_log.write_audit(
        conn,
        tenant_id,
        user_id,
        "invoice_posted",
        "invoice",
        invoice["id"],
        {
            "draft_id": draft_id,
            "adapter": "mock",
            "reconciled": True,
            # C-16/B-08: posting-time figures, matching the
            # decision-time figures on exception_decided.
            "invoice_total": (str(invoice["total"]) if invoice.get("total") is not None else None),
            "invoice_currency": invoice.get("currency"),
        },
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
    a second draft. The wait on that lock is bounded by
    ``lock_timeout`` (10 s): a post blocked behind a long-held lock
    fails fast with 503 ``ERP_POSTING_LOCK_TIMEOUT`` instead of
    hanging forever on a pooled connection, and no failed posting
    row is recorded — no adapter attempt was made. A failed attempt
    is recorded by the route after
    this transaction rolls back (see ``record_posting_failure`` —
    recording here would deadlock on the row lock) and the invoice
    stays ``approved``; retrying with the same key re-verifies the
    approval and re-attempts, unless the failure was permanent.
    A replay of a stored ``posted`` row reconciles a divergent
    invoice (still ``approved``) via ``_reconcile_posted_invoice``:
    the flip + audit happen in this transaction, so a replay never
    returns "posted" while the invoice row says "approved".
    """
    if settings.financial_actions_held:
        raise PostingError("FINANCIAL_ACTION_HOLD", FINANCIAL_HOLD_MESSAGE, status=403)
    with conn.cursor() as cur:
        # set_config(..., is_local=true) is SET LOCAL; it also
        # bounds the advisory-lock wait inside the adapter call below.
        cur.execute("SELECT set_config('lock_timeout', %s, true)", (_LOCK_TIMEOUT,))
    try:
        invoice = repo.get_invoice_with_lines(conn, tenant_id, invoice_id, for_update=True)
    except psycopg.Error as exc:
        if getattr(exc, "sqlstate", None) == "55P03":
            raise PostingError(
                "ERP_POSTING_LOCK_TIMEOUT",
                "The invoice is locked by another operation; retry the posting.",
                status=503,
            ) from exc
        raise
    if invoice is None:
        raise PostingError("NOT_FOUND", "Invoice not found.", status=404)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT invoice_id, status, response FROM public.erp_postings"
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
        if existing["status"] == "posted":
            # The draft exists; if the invoice is still 'approved'
            # the local record diverged from it (crash between
            # commit and response) — reconcile it, don't just report.
            _reconcile_posted_invoice(
                conn,
                tenant_id,
                user_id,
                invoice,
                (existing["response"] or {}).get("draft_id"),
            )
            return {
                "invoice_id": str(invoice_id),
                "status": "posted",
                "draft_id": (existing["response"] or {}).get("draft_id"),
                "replayed": True,
            }
        if (existing["response"] or {}).get("permanent") is True:
            # A permanent failure: retrying the same request would
            # fail the same way. Do not call the adapter again; the
            # operator fixes the cause and posts with a fresh key.
            raise PostingError(
                "ERP_POSTING_FAILED",
                "A previous posting attempt failed permanently;"
                " fix the cause, then post with a fresh idempotency key.",
                status=502,
            )
        # A transient failed row: fall through to re-verify the
        # approval and re-attempt with the same key.
    if invoice["status"] != "approved":
        # Re-check for a posting first: a concurrent post with this key
        # may have completed since the pre-check above, in which case
        # this is a replay, not a conflict. Only a 'posted' row
        # replays — a 'failed' row is a retryable attempt, not a post.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT status, response FROM public.erp_postings"
                " WHERE tenant_id = %s AND idempotency_key = %s",
                (tenant_id, idempotency_key),
            )
            completed = cur.fetchone()
        if completed is not None and completed["status"] == "posted":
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
    try:
        result = erp.post_draft(
            conn,
            tenant_id,
            invoice_id,
            idempotency_key,
            invoice["invoice_number"],
        )
    except psycopg.Error as exc:
        # A lock wait inside the adapter (advisory lock, bounded by
        # the SET LOCAL lock_timeout above) is contention, not an
        # adapter failure: no provider attempt was made, so record
        # nothing and fail fast with 503.
        if getattr(exc, "sqlstate", None) == "55P03":
            raise PostingError(
                "ERP_POSTING_LOCK_TIMEOUT",
                "The posting is locked by another operation; retry the posting.",
                status=503,
            ) from exc
        raise PostingError(
            "ERP_POSTING_FAILED",
            "Posting to the ERP failed; the invoice stays approved and"
            " the attempt is recorded — retry with the same"
            " idempotency key.",
            status=502,
            adapter_error=exc,
        ) from exc
    except Exception as exc:
        # Do NOT record here: this transaction still holds the
        # invoice row FOR UPDATE, and the failed row's invoice_id
        # foreign key would block on it forever (see module
        # docstring). Carry the adapter error out on the exception;
        # the route records it after the rollback.
        raise PostingError(
            "ERP_POSTING_FAILED",
            "Posting to the ERP failed; the invoice stays approved and"
            " the attempt is recorded — retry with the same"
            " idempotency key.",
            status=502,
            adapter_error=exc,
        ) from exc
    if result.get("replayed"):
        # A concurrent post with this key already posted (and audited)
        # the invoice; return its draft without a second audit event
        # — unless the invoice row itself still says 'approved',
        # in which case reconcile it (see _reconcile_posted_invoice).
        _reconcile_posted_invoice(conn, tenant_id, user_id, invoice, result.get("draft_id"))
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
        {
            "draft_id": result.get("draft_id"),
            "adapter": "mock",
            # C-16/B-08: posting-time figures, matching the
            # decision-time figures on exception_decided.
            "invoice_total": (str(invoice["total"]) if invoice.get("total") is not None else None),
            "invoice_currency": invoice.get("currency"),
        },
    )
    return {
        "invoice_id": str(invoice_id),
        "status": "posted",
        "draft_id": result.get("draft_id"),
        "replayed": False,
    }
