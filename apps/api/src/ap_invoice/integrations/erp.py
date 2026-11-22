"""Mock ERP adapter (idempotent draft posting).

A real adapter (ERPNext, etc.) replaces this module. The mock records a
draft posting in ``erp_postings``; replaying the same idempotency key
returns the stored result and never creates a second posting.

Failure model (provider-independent; see ``docs/erp/ADAPTER_CONTRACT.md``):

- Adapters signal failure by raising :class:`ERPAdapterError`, never by
  returning a half-built result. ``transient=True`` means the attempt
  may be retried with the same key (timeout, connection error, provider
  5xx / 429); ``transient=False`` means retrying the same request would
  fail the same way (provider 4xx, auth, validation) and a human must
  fix the cause first.
- ``post_draft`` distinguishes a ``posted`` row (replay it) from a
  ``failed`` row (re-post by UPDATEing it to ``posted`` — exactly one
  row per ``(tenant_id, idempotency_key)``, ever). Attempts on one key
  serialize on a transaction advisory lock, so two concurrent posts
  with the same key cannot both insert.
- The mock makes no network call and cannot time out. A timeout from a
  real adapter surfaces as a transient ``ERPAdapterError``; the
  "unknown outcome" case (provider committed, response lost) is
  handled by ``get_draft_status`` (C-07): the mock answers it from
  its own ``erp_postings`` store, so a retry first reconciles
  against the stored draft instead of re-posting blindly. A real
  adapter must ask the provider, not the local store.
- Adapter timeouts (``erp_connect_timeout_seconds`` /
  ``erp_read_timeout_seconds``, contract §5 defaults 5 s / 30 s) are
  config only for the mock — there is no network call to bound. A
  real adapter must honor them per attempt.
"""

import hashlib
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.db import jsonb


class ERPAdapterError(Exception):
    """The ERP adapter could not post the draft.

    ``transient`` decides retryability: transient failures may be
    retried with the same idempotency key; permanent ones must not
    be — a human fixes the cause first. ``code`` is the
    provider-independent failure class (e.g. ``ERP_TIMEOUT``,
    ``ERP_UNAVAILABLE``, ``ERP_VALIDATION``); it is stored in the
    failed posting row and the audit event, never document text or
    amounts.
    """

    def __init__(self, code: str, message: str, transient: bool = True) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.transient = transient


def _draft_id(idempotency_key: str) -> str:
    return "MOCK-" + hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()[:12].upper()


def _posted_response(invoice_id: UUID, invoice_number: str, idempotency_key: str) -> dict[str, Any]:
    return {
        "posted": True,
        "draft_id": _draft_id(idempotency_key),
        "adapter": "mock",
        "invoice_id": str(invoice_id),
        "invoice_number": invoice_number,
        "replayed": False,
    }


def get_draft_status(
    conn: psycopg.Connection[Any], tenant_id: UUID, draft_id: str
) -> dict[str, Any] | None:
    """Reconcile: does this draft exist, and in what state? (C-07)

    Contract §5: a real adapter MUST call the provider before it
    retries an unknown outcome (provider committed, response lost).
    The mock has no provider to ask — its own ``erp_postings`` store
    IS the draft record, so the reconcile reads it: a ``posted`` row
    means the draft exists and must be replayed, never re-posted;
    ``None`` means no draft exists for this id (a failed attempt
    never creates one). Returns ``{"draft_id", "status",
    "invoice_id", "adapter"}`` or ``None``.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT status, invoice_id FROM public.erp_postings"
            " WHERE tenant_id = %s AND response->>'draft_id' = %s",
            (tenant_id, draft_id),
        )
        row = cur.fetchone()
    if row is None:
        return None
    return {
        "draft_id": draft_id,
        "status": row["status"],
        "invoice_id": str(row["invoice_id"]),
        "adapter": "mock",
    }


def health_check(conn: psycopg.Connection[Any]) -> dict[str, Any]:
    """Read-only liveness probe for the adapter (C-07).

    The mock is in-process, so the probe verifies its store is
    reachable (one ``SELECT`` on ``erp_postings``). A real adapter
    must probe the provider instead — without touching customer
    financial data. Raises transient :class:`ERPAdapterError` when
    the store cannot be reached.
    """
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM public.erp_postings LIMIT 1")
            cur.fetchone()
    except Exception as exc:
        raise ERPAdapterError(
            "ERP_UNAVAILABLE",
            "ERP adapter store is unreachable.",
            transient=True,
        ) from exc
    return {"adapter": "mock", "ok": True}


def post_draft(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    invoice_id: UUID,
    idempotency_key: str,
    invoice_number: str,
) -> dict[str, Any]:
    """Post a draft to the mock ERP, idempotently.

    Returns ``{"posted": bool, "draft_id": str, "replayed": bool}``.

    Concurrency: two simultaneous posts with the same key must not
    create two postings. A transaction advisory lock on the key
    serializes attempts, so the second attempt always reads the
    first attempt's committed-or-rolled-back state: a ``posted`` row
    replays, a ``failed`` row is re-posted by UPDATE (never a second
    INSERT), and a missing row is inserted with ON CONFLICT DO
    NOTHING as a belt-and-braces guard.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT pg_advisory_xact_lock(hashtext(%s))",
            (f"erp_posting:{tenant_id}:{idempotency_key}",),
        )
        cur.execute(
            "SELECT id, status, response FROM public.erp_postings"
            " WHERE tenant_id = %s AND idempotency_key = %s",
            (tenant_id, idempotency_key),
        )
        existing = cur.fetchone()
        if existing is not None and existing["status"] == "posted":
            response = dict(existing["response"] or {})
            response["replayed"] = True
            return response
        response = _posted_response(invoice_id, invoice_number, idempotency_key)
        if existing is not None:
            # A previous attempt failed and was recorded (status
            # 'failed'): re-post by updating that row to 'posted'.
            # The WHERE clause is the guard — if a concurrent attempt
            # already posted it, this updates zero rows and the
            # re-read below returns the winner as a replay.
            cur.execute(
                "UPDATE public.erp_postings SET status = 'posted',"
                " response = %s, updated_at = now()"
                " WHERE tenant_id = %s AND idempotency_key = %s"
                " AND status = 'failed' RETURNING id",
                (jsonb(response), tenant_id, idempotency_key),
            )
            if cur.fetchone() is not None:
                return response
            cur.execute(
                "SELECT response FROM public.erp_postings"
                " WHERE tenant_id = %s AND idempotency_key = %s",
                (tenant_id, idempotency_key),
            )
            winner = cur.fetchone()
            if winner is not None and (winner["response"] or {}).get("posted"):
                replayed = dict(winner["response"] or {})
                replayed["replayed"] = True
                return replayed
            raise ERPAdapterError(
                "ERP_POSTING_CONFLICT",
                "Another posting attempt is in progress; retry with the same key.",
                transient=True,
            )
        cur.execute(
            "INSERT INTO public.erp_postings"
            " (tenant_id, invoice_id, adapter, idempotency_key, status, response)"
            " VALUES (%s, %s, 'mock', %s, 'posted', %s)"
            " ON CONFLICT (tenant_id, idempotency_key) DO NOTHING"
            " RETURNING id",
            (tenant_id, invoice_id, idempotency_key, jsonb(response)),
        )
        if cur.fetchone() is not None:
            return response
        # A concurrent post with the same key won the race; its row
        # is committed by now (the conflicting insert waited on it).
        cur.execute(
            "SELECT response FROM public.erp_postings"
            " WHERE tenant_id = %s AND idempotency_key = %s",
            (tenant_id, idempotency_key),
        )
        winner = cur.fetchone()
        assert winner is not None
        replayed = dict(winner["response"] or {})
        replayed["replayed"] = True
        return replayed
