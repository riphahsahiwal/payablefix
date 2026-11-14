"""Pure money helpers (domain layer).

Rules (RULES.md §1, ARCHITECTURE.md §3): money is ``Decimal`` / Postgres
``numeric(18,4)`` only. Never construct from binary floats — ``Decimal(0.1)``
is not 0.1. No I/O, no clock, no LLM in this module.
"""

from decimal import ROUND_HALF_UP, Decimal

CENT4 = Decimal("0.0001")


def to_money(value: str | int | Decimal) -> Decimal:
    """Convert a string/int/Decimal to a 4-decimal-place money amount.

    Raises ``TypeError`` for floats: callers must pass the exact string
    representation (e.g. ``"19.99"``), never a float.
    """
    if isinstance(value, float):
        raise TypeError("money must never be constructed from a float; pass a string")
    return Decimal(value).quantize(CENT4, rounding=ROUND_HALF_UP)


def add_money(*amounts: Decimal) -> Decimal:
    """Sum money amounts, keeping 4-decimal precision."""
    total = sum(amounts, Decimal(0))
    return total.quantize(CENT4, rounding=ROUND_HALF_UP)


def tax_amount(net: Decimal, rate: Decimal) -> Decimal:
    """Tax on a net amount at a decimal rate (e.g. ``Decimal("0.18")``)."""
    return (net * rate).quantize(CENT4, rounding=ROUND_HALF_UP)


def total_with_tax(net: Decimal, rate: Decimal) -> Decimal:
    """Net + tax, both at 4-decimal precision."""
    return add_money(net, tax_amount(net, rate))
