"""Audit-event writer.

Every state change writes its audit row in the same transaction as the
change itself. The hash chain is append-only (a DB trigger blocks
UPDATE/DELETE). A per-tenant advisory lock serialises chain appends so
``prev_hash`` is always the true predecessor.
"""

from typing import Any
from uuid import UUID

import psycopg

from ap_invoice.db import jsonb
from ap_invoice.domain.audit import canonical_json, chain_hash


def write_audit(
    conn: psycopg.Connection[Any],
    tenant_id: UUID,
    actor_id: UUID | None,
    event_type: str,
    entity_type: str | None,
    entity_id: UUID | None,
    payload: dict[str, Any],
) -> int:
    """Append one audit event; returns the new event id."""
    with conn.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (str(tenant_id),))
        cur.execute(
            "SELECT hash FROM public.audit_events WHERE tenant_id = %s ORDER BY id DESC LIMIT 1",
            (tenant_id,),
        )
        row = cur.fetchone()
        prev_hash = row["hash"] if row else None
        canonical = canonical_json(
            {
                "tenant_id": str(tenant_id),
                "actor_id": str(actor_id) if actor_id else None,
                "event_type": event_type,
                "entity_type": entity_type,
                "entity_id": str(entity_id) if entity_id else None,
                "payload": payload,
            }
        )
        event_hash = chain_hash(prev_hash, canonical)
        cur.execute(
            "INSERT INTO public.audit_events"
            " (tenant_id, actor_id, event_type, entity_type, entity_id,"
            "  payload, prev_hash, hash)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (
                tenant_id,
                actor_id,
                event_type,
                entity_type,
                entity_id,
                jsonb(payload),
                prev_hash,
                event_hash,
            ),
        )
        inserted = cur.fetchone()
        assert inserted is not None
        return int(inserted["id"])


def verify_chain(conn: psycopg.Connection[Any], tenant_id: UUID) -> dict[str, Any]:
    """Recompute the chain for a tenant.

    Returns ``{intact, first_broken_id, checked}``.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, tenant_id, actor_id, event_type, entity_type,"
            " entity_id, payload, prev_hash, hash"
            " FROM public.audit_events WHERE tenant_id = %s ORDER BY id",
            (tenant_id,),
        )
        rows = cur.fetchall()
    prev: str | None = None
    for row in rows:
        canonical = canonical_json(
            {
                "tenant_id": str(row["tenant_id"]),
                "actor_id": str(row["actor_id"]) if row["actor_id"] else None,
                "event_type": row["event_type"],
                "entity_type": row["entity_type"],
                "entity_id": str(row["entity_id"]) if row["entity_id"] else None,
                "payload": row["payload"],
            }
        )
        if row["prev_hash"] != prev or row["hash"] != chain_hash(prev, canonical):
            return {"intact": False, "first_broken_id": int(row["id"]), "checked": len(rows)}
        prev = row["hash"]
    return {"intact": True, "first_broken_id": None, "checked": len(rows)}
