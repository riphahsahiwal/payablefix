"""Tenant matching settings (domain model + DB mapping).

The row lives in ``public.tenant_settings`` (migration
20261114130001). This module only converts between the row and the
match engine's :class:`Tolerances`; it performs no I/O itself.
"""

from decimal import Decimal
from typing import Any

from ap_invoice.domain.matching import Tolerances


def tolerances_from_row(row: dict[str, Any] | None) -> Tolerances:
    """Build tolerances from a ``tenant_settings`` row (defaults if None)."""
    if row is None:
        return Tolerances()
    return Tolerances(
        price_tolerance_pct=Decimal(str(row["price_tolerance_pct"])),
        qty_tolerance_pct=Decimal(str(row["qty_tolerance_pct"])),
        amount_tolerance=Decimal(str(row["amount_tolerance"])),
        confidence_threshold=float(row["confidence_threshold"]),
    )
