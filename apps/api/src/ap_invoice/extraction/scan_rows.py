"""Recover one lost printed separator on a complete OCR table row."""

import re
from decimal import Decimal

_QTY = re.compile(r"-?[0-9]{1,9}(?:\.[0-9]{1,4})?")
_CASH = re.compile(r"-?[0-9]{1,12}\.[0-9]{2}")
_RATE = re.compile(r"[0-9]{1,3}(?:\.[0-9]{1,4})?%")


def recover_separators(row: str) -> str:
    """Keep the printed tokens intact and reject ambiguous column boundaries."""
    if row.count("|") != 4 or not row.rstrip().endswith("%"):
        return row
    sku, description, *tail = (part.strip() for part in row.split("|"))
    if not sku or not description or len(sku.split()) != 1 or ":" in row:
        return row
    cells = [part.split() for part in tail]
    if sorted(map(len, cells)) != [1, 1, 2]:
        return row
    qty, unit, amount, rate = [token for cell in cells for token in cell]
    if (
        not _QTY.fullmatch(qty)
        or not _CASH.fullmatch(unit)
        or not _CASH.fullmatch(amount)
        or not _RATE.fullmatch(rate)
        or Decimal(rate[:-1]) > 100
        or Decimal(qty) * Decimal(unit) != Decimal(amount)
    ):
        return row
    return f"{sku} | {description} | {qty} | {unit} | {amount} | {rate}"
