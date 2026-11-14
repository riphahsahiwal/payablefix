"""Money-helper tests — Decimal policy (RULES.md §1).

The classic float trap: 0.1 + 0.2 != 0.3 in binary floating point.
The same values as Decimals must add exactly.
"""

from decimal import Decimal

import pytest

from ap_invoice.domain.money import add_money, tax_amount, to_money, total_with_tax


def test_decimal_addition_is_exact() -> None:
    assert add_money(to_money("0.1"), to_money("0.2")) == to_money("0.3")


def test_float_construction_is_rejected() -> None:
    with pytest.raises(TypeError):
        to_money(0.1)


def test_tax_and_total() -> None:
    net = to_money("100.00")
    assert tax_amount(net, Decimal("0.18")) == to_money("18.00")
    assert total_with_tax(net, Decimal("0.18")) == to_money("118.00")


def test_quantizes_to_four_places() -> None:
    assert to_money("10.123456") == Decimal("10.1235")
