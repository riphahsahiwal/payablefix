"""Advisory reconciliation of a single synthetic ERP snapshot."""

import re
from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

type Document = dict[str, Any]


def check(condition: object) -> None:
    if not condition:
        raise ValueError("Invalid synthetic purchase snapshot")


def code(value: Any) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value):
        raise ValueError("Invalid synthetic reference")
    return value


def decimal(value: Any) -> Decimal:
    check(isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,9}(?:\.[0-9]{1,4})?", value))
    return Decimal(value)


def review_purchases(docs: list[Document]) -> dict[str, int]:
    orders: dict[str, tuple[str, Decimal, Decimal, Decimal]] = {}
    receipts: dict[str, Decimal] = defaultdict(Decimal)
    invoices: dict[str, Document] = {}
    seen = set()
    for d in docs:
        kind = d["doctype"]
        check((d["company"], d["supplier"], d["currency"]) == ("DEMO", "S1", "PKR"))
        check(type(d["docstatus"]) is int and d["docstatus"] in (1, 2))
        check(isinstance(d["items"], list) and 0 < len(d["items"]) <= 100)
        if kind == "Purchase Invoice":
            check(type(d["update_stock"]) is int and d["update_stock"] == 0)
            check(type(d.get("is_return", 0)) is int and d.get("is_return", 0) in (0, 1))
            name = code(d["name"])
            check(name not in invoices)
            invoices[name] = d
            continue
        check(
            kind in ("Purchase Order", "Purchase Receipt")
            and d["docstatus"] == 1
            and not d.get("is_return")
            and not d.get("amended_from")
        )
        for row in d["items"]:
            line = code(row["name"])
            check((kind, line) not in seen)
            seen.add((kind, line))
            qty = decimal(row["qty"])
            check(qty > 0)
            unit = code(row["uom"])
            if kind == "Purchase Order":
                rate, prior = decimal(row["rate"]), decimal(row["custom_prior_qty"])
                check(rate >= 0 and prior >= 0)
                orders[line] = (unit, qty, rate, prior)
            else:
                key = code(row["purchase_order_item"])
                check(key in orders and orders[key][0] == unit)
                receipts[key] += qty
    check(bool(invoices))
    active = {k: v for k, v in invoices.items() if v["docstatus"] == 1}
    check(bool(active))
    bills = Counter(code(d["bill_no"]) for d in active.values())
    amendments = set()
    held = set()
    claims: dict[str, Decimal] = defaultdict(Decimal)
    owners: dict[str, set[str]] = defaultdict(set)
    billed: dict[tuple[str, str, Decimal], Decimal] = defaultdict(Decimal)
    returned: dict[tuple[str, str, Decimal], Decimal] = defaultdict(Decimal)
    lines = credits = 0
    for name, d in active.items():
        if bills[d["bill_no"]] > 1:
            held.add(name)
        credit = d.get("is_return", 0)
        if credit:
            source = code(d["return_against"])
            check(source in active and not active[source].get("is_return"))
            held.update((name, source))
            credits += 1
        else:
            check(not d.get("return_against"))
            source = name
        if d.get("amended_from"):
            old = code(d["amended_from"])
            check(old in invoices and invoices[old]["docstatus"] == 2 and old not in amendments)
            check(
                not invoices[old].get("amended_from")
                and not credit
                and not invoices[old].get("is_return")
            )
            amendments.add(old)
            held.add(name)
        for row in d["items"]:
            lines += 1
            line_id = ("invoice", code(row["name"]))
            check(line_id not in seen and lines <= 1000)
            seen.add(line_id)
            key = code(row["po_detail"])
            check(key in orders)
            unit, _, price, _ = orders[key]
            qty, rate = decimal(row["qty"]), decimal(row["rate"])
            check((qty < 0 if credit else qty > 0) and rate >= 0 and row["uom"] == unit)
            if credit:
                returned[source, key, rate] -= qty
            else:
                billed[source, key, rate] += qty
                owners[key].add(name)
                claims[key] += qty
                if rate != price:
                    held.add(name)
    check(set(invoices) - set(active) == amendments)
    check(all(q <= billed[k] for k, q in returned.items()))
    for key, total in claims.items():
        _, ordered, _, prior = orders[key]
        if total + prior > min(receipts[key], ordered):
            held.update(owners[key])
    return {
        "invoices": len(active),
        "lines": lines,
        "held": len(held) - credits,
        "returns": credits,
        "amendments": len(amendments),
    }
