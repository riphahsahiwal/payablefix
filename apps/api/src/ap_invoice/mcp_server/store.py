"""Read-only data access for the product MCP server (``ap-agent-mcp``).

Safety contract (API.md §10, RULES.md):

- Every function here is a **read** plus one audit row. There are no
  write tools and no way to change a verdict, amount, or permission.
- Every query is parameterised and tenant-filtered. Audit payloads carry
  tool name + input ids only — never document text or personal data.
- Database access goes through ``ap_invoice.db.get_conn`` (backend-owned
  pool). A direct-``psycopg`` fallback is kept only in case that import
  ever fails; it reads the same ``settings.database_url``.
- RLS context (Phase 2, Priority 1): every connection sets
  ``request.jwt.claims`` to the MCP service user (``MCP_SERVICE_USER_ID``)
  before any query. The tenant tables have FORCE ROW LEVEL SECURITY, so
  without that context the store would see nothing at all — and with it,
  the store can only see tenants the service user is a member of (the
  membership is created by the seed / pilot provisioning). A configured
  tenant without a membership fails loudly in ``resolve_tenant_id``.
- Audit chain: the hash formula is the contract formula (SHA-256 of
  ``(prev_hash or "") + canonical_json``) from ``ap_invoice.domain.audit``
  (used when importable, with an identical local fallback).

Audit chain: the hash formula is the contract formula (SHA-256 of
``(prev_hash or "") + canonical_json``). ``ap_invoice.domain.audit`` is
used when importable; otherwise the identical formula is computed here
so the chain stays verifiable either way.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import UUID

import psycopg
from psycopg.rows import dict_row

from ap_invoice.config import settings

logger = logging.getLogger(__name__)

DEMO_TENANT_NAME = "Demo Traders"

# Identity the MCP server acts as. Same UUID as the auth.users row
# created by migration 20261115130000. The row's password_hash is
# deliberately unusable, so this user can never log in — it only exists
# so the RLS policies (which check memberships for auth.uid()) have a
# subject to check. The seed / pilot provisioning gives it a membership
# in the tenant the MCP is configured for.
MCP_SERVICE_USER_ID = UUID("90000000-0000-4000-8000-000000000001")


# ---------------------------------------------------------------------------
# Connection (lazy ``db.py`` import with a clearly-marked fallback)
# ---------------------------------------------------------------------------


def _set_rls_context(conn: Any, user_id: UUID) -> None:
    """Local copy of ``ap_invoice.db.set_rls_context`` (same SQL).

    Used only when ``ap_invoice.db`` is unimportable (the fallback
    connection path below); otherwise the real function is used.
    """
    claims = json.dumps({"sub": str(user_id)})
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('request.jwt.claims', %s, true)", (claims,))


@contextmanager
def _connection() -> Iterator[Any]:
    """Yield a psycopg connection with dict rows.

    Prefers ``ap_invoice.db.get_conn`` (backend-owned pool). Falls back
    to a direct ``psycopg`` connection only if that import ever fails.
    Either way, the RLS context is set to the MCP service user first:
    the tenant tables have FORCE ROW LEVEL SECURITY, so without it the
    store sees nothing, and with it the store sees only tenants the
    service user belongs to.
    """
    try:
        from ap_invoice.db import get_conn, set_rls_context

        with get_conn() as conn:
            try:
                conn.row_factory = dict_row
            except AttributeError:
                pass
            set_rls_context(conn, MCP_SERVICE_USER_ID)
            yield conn
        return
    except ImportError:
        pass
    # Fallback: direct connection (only if ap_invoice.db is unimportable).
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        _set_rls_context(conn, MCP_SERVICE_USER_ID)
        yield conn


def _to_decimal(value: Any) -> Decimal | None:
    """Parse a numeric value to Decimal (str/int/Decimal; floats via str)."""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        try:
            return Decimal(str(value))
        except InvalidOperation:
            return None
    if isinstance(value, str):
        text = value.strip().replace(",", "")
        if re.fullmatch(r"-?\d+(\.\d+)?", text):
            try:
                return Decimal(text)
            except InvalidOperation:
                return None
    return None


# ---------------------------------------------------------------------------
# Tenant resolution
# ---------------------------------------------------------------------------


def resolve_tenant_id(conn: Any) -> UUID:
    """Resolve the MCP tenant: ``AP_TENANT_ID`` env, else "Demo Traders".

    The connection already carries the MCP service user's RLS context,
    so the name lookup only finds tenants that user belongs to. The
    membership is then verified explicitly: a configured tenant the
    service user has no membership in fails here, loudly, instead of
    silently returning ``found: False`` for every tool call.
    """
    env_tenant = os.environ.get("AP_TENANT_ID")
    if env_tenant:
        try:
            tenant_id = UUID(env_tenant)
        except ValueError as exc:
            raise ValueError(f"AP_TENANT_ID is not a valid UUID: {env_tenant}") from exc
    else:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM public.tenants WHERE name = %s ORDER BY created_at ASC LIMIT 1",
                (DEMO_TENANT_NAME,),
            )
            row = cur.fetchone()
        if row is None:
            raise LookupError(f'no tenant named "{DEMO_TENANT_NAME}" found; set AP_TENANT_ID')
        tenant_id = UUID(str(row["id"]))
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM public.memberships WHERE user_id = %s AND tenant_id = %s",
            (str(MCP_SERVICE_USER_ID), str(tenant_id)),
        )
        if cur.fetchone() is None:
            raise LookupError(
                "MCP service user has no membership in tenant "
                f"{tenant_id}; add one via the seed or pilot provisioning"
            )
    return tenant_id


# ---------------------------------------------------------------------------
# JSON + audit-chain helpers
# ---------------------------------------------------------------------------


def _jsonable(value: Any) -> Any:
    """Convert DB values to JSON-safe values (Decimal -> str, etc.)."""
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def _canonical_json(payload: dict[str, Any]) -> str:
    """Canonical JSON for the audit chain (sorted keys, Decimal as str)."""
    try:
        from ap_invoice.domain.audit import canonical_json

        return canonical_json(payload)
    except ImportError:
        pass
    # Fallback: identical formula to contract §3 (used only if the
    # domain module is unimportable).
    return json.dumps(_jsonable(payload), sort_keys=True, separators=(",", ":"))


def _chain_hash(prev_hash: str | None, canonical: str) -> str:
    """SHA-256 of ``(prev_hash or "") + canonical``."""
    try:
        from ap_invoice.domain.audit import chain_hash

        return chain_hash(prev_hash, canonical)
    except ImportError:
        pass
    # Fallback: identical formula to contract §3 (used only if the
    # domain module is unimportable).
    return hashlib.sha256(((prev_hash or "") + canonical).encode("utf-8")).hexdigest()


def _audit_tool_call(
    conn: Any,
    tenant_id: UUID,
    tool: str,
    entity_type: str | None,
    entity_id: UUID | None,
    input_ids: dict[str, Any],
) -> None:
    """Append one ``mcp_tool_call`` audit row (same txn as the read).

    The hash covers the full envelope — tenant, actor, event type,
    entity, payload — exactly as ``services.audit_log.write_audit``
    does, so the product's ``verify_chain`` verifies MCP rows too.
    (Before this fix the MCP store hashed only the inner payload, so
    any MCP read silently broke the chain the verify endpoint checks:
    the endpoint recomputes the envelope, the row carried a
    payload-only hash. Found by the full-suite run 2026-11-15, when
    the new security tests' API-written rows exposed the mismatch.)
    """
    payload = {"actor": "mcp", "tool": tool, "input": _jsonable(input_ids)}
    with conn.cursor() as cur:
        # Serialise chain appends per tenant, exactly like
        # services.audit_log.write_audit: without this lock, two
        # concurrent tool calls read the same prev_hash and both
        # insert under it, forking the chain verify_chain checks.
        cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (str(tenant_id),))
        cur.execute(
            "SELECT hash FROM public.audit_events WHERE tenant_id = %s ORDER BY id DESC LIMIT 1",
            (str(tenant_id),),
        )
        row = cur.fetchone()
        prev_hash = str(row["hash"]) if row else None
        envelope = {
            "tenant_id": str(tenant_id),
            "actor_id": None,
            "event_type": "mcp_tool_call",
            "entity_type": entity_type,
            "entity_id": str(entity_id) if entity_id else None,
            "payload": payload,
        }
        digest = _chain_hash(prev_hash, _canonical_json(envelope))
        cur.execute(
            "INSERT INTO public.audit_events "
            "(tenant_id, actor_id, event_type, entity_type, entity_id, "
            " payload, prev_hash, hash) "
            "VALUES (%s, NULL, 'mcp_tool_call', %s, %s, %s::jsonb, %s, %s)",
            (
                str(tenant_id),
                entity_type,
                str(entity_id) if entity_id else None,
                json.dumps(payload),
                prev_hash,
                digest,
            ),
        )


def _parse_uuid(value: str, field: str) -> UUID:
    try:
        return UUID(value)
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"{field} is not a valid UUID: {value!r}") from exc


# ---------------------------------------------------------------------------
# Read-only tools (each: query -> audit -> JSON-safe dict)
# ---------------------------------------------------------------------------


def get_invoice_data(invoice_id: str) -> dict[str, Any]:
    """Invoice + lines + latest match result + its exceptions (read-only)."""
    invoice_uuid = _parse_uuid(invoice_id, "invoice_id")
    with _connection() as conn:
        tenant_id = resolve_tenant_id(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT i.*, v.name AS vendor_name FROM public.invoices i "
                "LEFT JOIN public.vendors v ON v.id = i.vendor_id "
                "WHERE i.tenant_id = %s AND i.id = %s",
                (str(tenant_id), str(invoice_uuid)),
            )
            invoice = cur.fetchone()
            if invoice is None:
                _audit_tool_call(
                    conn,
                    tenant_id,
                    "get_invoice",
                    "invoice",
                    invoice_uuid,
                    {"invoice_id": invoice_id},
                )
                conn.commit()
                return {"found": False, "invoice_id": invoice_id}
            cur.execute(
                "SELECT * FROM public.invoice_lines WHERE invoice_id = %s ORDER BY line_no ASC",
                (str(invoice_uuid),),
            )
            lines = cur.fetchall()
            cur.execute(
                "SELECT * FROM public.match_results WHERE invoice_id = %s "
                "ORDER BY created_at DESC LIMIT 1",
                (str(invoice_uuid),),
            )
            match_result = cur.fetchone()
            cur.execute(
                "SELECT id, reason_code, severity, variance_amount, status, "
                "agent_explanation, proposed_action FROM public.exceptions "
                "WHERE invoice_id = %s ORDER BY created_at ASC",
                (str(invoice_uuid),),
            )
            exceptions = cur.fetchall()
        _audit_tool_call(
            conn, tenant_id, "get_invoice", "invoice", invoice_uuid, {"invoice_id": invoice_id}
        )
        conn.commit()
    return {
        "found": True,
        "invoice": _jsonable(dict(invoice)),
        "lines": [_jsonable(dict(line)) for line in lines],
        "match_result": _jsonable(dict(match_result)) if match_result else None,
        "exceptions": [_jsonable(dict(exc)) for exc in exceptions],
    }


def get_purchase_order_data(po_number: str) -> dict[str, Any]:
    """Purchase order + lines by PO number (read-only)."""
    with _connection() as conn:
        tenant_id = resolve_tenant_id(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT po.*, v.name AS vendor_name FROM public.purchase_orders po "
                "LEFT JOIN public.vendors v ON v.id = po.vendor_id "
                "WHERE po.tenant_id = %s AND po.po_number = %s",
                (str(tenant_id), po_number),
            )
            po = cur.fetchone()
            if po is None:
                _audit_tool_call(
                    conn,
                    tenant_id,
                    "get_purchase_order",
                    "purchase_order",
                    None,
                    {"po_number": po_number},
                )
                conn.commit()
                return {"found": False, "po_number": po_number}
            cur.execute(
                "SELECT * FROM public.po_lines WHERE po_id = %s ORDER BY line_no ASC",
                (str(po["id"]),),
            )
            lines = cur.fetchall()
        _audit_tool_call(
            conn,
            tenant_id,
            "get_purchase_order",
            "purchase_order",
            UUID(str(po["id"])),
            {"po_number": po_number},
        )
        conn.commit()
    return {
        "found": True,
        "purchase_order": _jsonable(dict(po)),
        "lines": [_jsonable(dict(line)) for line in lines],
    }


def get_goods_receipts_data(po_number: str) -> dict[str, Any]:
    """GRNs + received lines for a purchase order (read-only)."""
    with _connection() as conn:
        tenant_id = resolve_tenant_id(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM public.purchase_orders WHERE tenant_id = %s AND po_number = %s",
                (str(tenant_id), po_number),
            )
            po = cur.fetchone()
            if po is None:
                _audit_tool_call(
                    conn,
                    tenant_id,
                    "get_goods_receipts",
                    "purchase_order",
                    None,
                    {"po_number": po_number},
                )
                conn.commit()
                return {"found": False, "po_number": po_number}
            cur.execute(
                "SELECT * FROM public.goods_receipts WHERE po_id = %s "
                "ORDER BY received_on ASC NULLS LAST, created_at ASC",
                (str(po["id"]),),
            )
            grns = cur.fetchall()
            out_grns = []
            for grn in grns:
                cur.execute(
                    "SELECT gl.*, pl.sku, pl.line_no FROM public.grn_lines gl "
                    "JOIN public.po_lines pl ON pl.id = gl.po_line_id "
                    "WHERE gl.grn_id = %s ORDER BY pl.line_no ASC",
                    (str(grn["id"]),),
                )
                out_grns.append(
                    {
                        "grn": _jsonable(dict(grn)),
                        "lines": [_jsonable(dict(r)) for r in cur.fetchall()],
                    }
                )
        _audit_tool_call(
            conn,
            tenant_id,
            "get_goods_receipts",
            "purchase_order",
            UUID(str(po["id"])),
            {"po_number": po_number},
        )
        conn.commit()
    return {"found": True, "po_number": po_number, "goods_receipts": out_grns}


def get_contract_price_data(vendor_id: str, sku: str, on_date: str) -> dict[str, Any]:
    """Agreed contract price for vendor + SKU valid on a date (read-only)."""
    vendor_uuid = _parse_uuid(vendor_id, "vendor_id")
    try:
        parsed_date = date.fromisoformat(on_date)
    except ValueError as exc:
        raise ValueError(f"on_date must be ISO format YYYY-MM-DD: {on_date!r}") from exc
    with _connection() as conn:
        tenant_id = resolve_tenant_id(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT cp.*, c.contract_no FROM public.contract_prices cp "
                "JOIN public.contracts c ON c.id = cp.contract_id "
                "WHERE cp.tenant_id = %s AND c.vendor_id = %s AND cp.sku = %s "
                "AND (cp.valid_from IS NULL OR cp.valid_from <= %s) "
                "AND (cp.valid_to IS NULL OR cp.valid_to >= %s) "
                "ORDER BY cp.valid_from DESC NULLS LAST, cp.created_at DESC "
                "LIMIT 1",
                (str(tenant_id), str(vendor_uuid), sku, parsed_date, parsed_date),
            )
            row = cur.fetchone()
        _audit_tool_call(
            conn,
            tenant_id,
            "get_contract_price",
            "contract_price",
            UUID(str(row["id"])) if row else None,
            {"vendor_id": vendor_id, "sku": sku, "on_date": on_date},
        )
        conn.commit()
    if row is None:
        return {"found": False, "vendor_id": vendor_id, "sku": sku, "on_date": on_date}
    return {"found": True, "contract_price": _jsonable(dict(row))}


def check_duplicate_data(vendor_id: str, invoice_number: str, total: str) -> dict[str, Any]:
    """Candidate duplicates: same vendor + invoice number, total compared.

    Returns each candidate with ``total_matches`` (exact Decimal equality
    with the supplied total). File-hash duplicates are a separate upload
    concern (409 DUPLICATE_FILE) and are not covered here.
    """
    vendor_uuid = _parse_uuid(vendor_id, "vendor_id")
    total_value = _to_decimal(total)
    if total_value is None:
        raise ValueError(f"total is not a valid decimal: {total!r}")
    with _connection() as conn:
        tenant_id = resolve_tenant_id(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, invoice_number, invoice_date, currency, subtotal, "
                "tax_total, total, status, file_sha256, created_at "
                "FROM public.invoices "
                "WHERE tenant_id = %s AND vendor_id = %s AND invoice_number = %s "
                "ORDER BY created_at ASC",
                (str(tenant_id), str(vendor_uuid), invoice_number),
            )
            rows = cur.fetchall()
        _audit_tool_call(
            conn,
            tenant_id,
            "check_duplicate",
            "invoice",
            None,
            {"vendor_id": vendor_id, "invoice_number": invoice_number, "total": total},
        )
        conn.commit()
    candidates = []
    for row in rows:
        data = _jsonable(dict(row))
        stored_total = _to_decimal(row["total"])
        data["total_matches"] = stored_total is not None and stored_total == total_value
        candidates.append(data)
    return {
        "vendor_id": vendor_id,
        "invoice_number": invoice_number,
        "total": str(total_value),
        "candidates": candidates,
    }


def get_exception_evidence_data(exception_id: str) -> dict[str, Any]:
    """Evidence bundle for one exception: row + invoice summary (read-only)."""
    exception_uuid = _parse_uuid(exception_id, "exception_id")
    with _connection() as conn:
        tenant_id = resolve_tenant_id(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT e.*, i.invoice_number, i.invoice_date, i.currency, "
                "i.total AS invoice_total, v.name AS vendor_name "
                "FROM public.exceptions e "
                "JOIN public.invoices i ON i.id = e.invoice_id "
                "LEFT JOIN public.vendors v ON v.id = i.vendor_id "
                "WHERE e.tenant_id = %s AND e.id = %s",
                (str(tenant_id), str(exception_uuid)),
            )
            row = cur.fetchone()
        _audit_tool_call(
            conn,
            tenant_id,
            "get_exception_evidence",
            "exception",
            exception_uuid,
            {"exception_id": exception_id},
        )
        conn.commit()
    if row is None:
        return {"found": False, "exception_id": exception_id}
    return {"found": True, "exception": _jsonable(dict(row))}
