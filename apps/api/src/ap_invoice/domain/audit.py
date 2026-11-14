"""Append-only audit hash chain (pure domain).

Rule (DATABASE.md §4): ``hash = SHA256(prev_hash || canonical_json(event))``.
``canonical_json`` serialises with sorted keys and renders ``Decimal`` as
its exact string so the chain is reproducible across languages. No I/O,
no clock, no randomness in this module.
"""

import hashlib
import json
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID


def to_jsonable(value: Any) -> Any:
    """Convert a value to something ``json.dumps`` accepts, losslessly.

    Decimals become their exact string (never a float), dates become
    ISO strings, UUIDs become strings. Dicts/lists are converted
    recursively. Anything else is passed through unchanged.
    """
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    return value


def canonical_json(payload: dict[str, Any]) -> str:
    """Canonical JSON: sorted keys, compact separators, Decimal as string."""
    return json.dumps(
        to_jsonable(payload), sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


def chain_hash(prev_hash: str | None, canonical: str) -> str:
    """SHA-256 of ``(prev_hash or "") + canonical`` as a hex digest."""
    material = (prev_hash or "") + canonical
    return hashlib.sha256(material.encode("utf-8")).hexdigest()
