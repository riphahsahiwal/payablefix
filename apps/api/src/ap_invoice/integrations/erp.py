"""Mock ERP adapter (idempotent draft posting).

A real adapter (ERPNext, etc.) replaces this module. The mock records a
draft posting in ``erp_postings``; replaying the same idempotency key
returns the stored result and never creates a second posting.
"""

import hashlib
from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.db import jsonb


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
    create two postings. The INSERT uses ON CONFLICT DO NOTHING, so
    the loser waits for the winner's commit, inserts nothing, and
    re-reads the winner's row as a replay instead of raising a
    unique-violation 500.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, status, response FROM public.erp_postings"
            " WHERE tenant_id = %s AND idempotency_key = %s",
            (tenant_id, idempotency_key),
        )
        existing = cur.fetchone()
        if existing is not None:
            response = dict(existing["response"] or {})
            response["replayed"] = True
            return response
        draft_id = (
            "MOCK-" + hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()[:12].upper()
        )
        response = {
            "posted": True,
            "draft_id": draft_id,
            "adapter": "mock",
            "invoice_id": str(invoice_id),
            "invoice_number": invoice_number,
            "replayed": False,
        }
        cur.execute(
            "INSERT INTO public.erp_postings"
            " (tenant_id, invoice_id, adapter, idempotency_key, status, response)"
            " VALUES (%s, %s, 'mock', %s, 'posted', %s)"
            " ON CONFLICT (tenant_id, idempotency_key) DO NOTHING"
            " RETURNING id",
            (tenant_id, invoice_id, idempotency_key, jsonb(response)),
        )
        if cur.fetchone() is None:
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
        return response
