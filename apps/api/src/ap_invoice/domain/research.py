"""Pure, exact-unit evidence review for a single synthetic PKR company.

A case is a single invoice against one order. Only a verified source export
can consume receipt capacity. These results never feed a financial decision.
"""

import csv
import hashlib
import io
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

RULE = "pk-goods/1"
HEADERS = {
    "orders": "line,vendor,unit,currency,qty,rate,used",
    "invoices": "case,document,vendor,number,line,unit,currency,qty,rate,credit",
    "receipts": "event,line,unit,qty",
    "history": "document,vendor,number",
    "allocations": "allocation,event,qty",
}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,63}")
NUMBER = re.compile(r"-?[0-9]{1,9}(?:\.[0-9]{1,4})?")
type Row = dict[str, str]
type Source = dict[str, Any]


class Invalid(ValueError):
    """Safe messages identify columns or records, never input text."""


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def canonical(n: Decimal) -> str:
    return format(n.normalize(), "f") if n else "0"


def money(n: Decimal) -> str:
    return format(n.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def _key(kind: str, r: Row) -> tuple[str, ...]:
    if kind == "invoices":
        return (r["case"], r["line"])
    return (r[HEADERS[kind].split(",")[0]],)


def _rows(kind: str, text: str) -> list[Row]:
    fields = HEADERS[kind].split(",")
    if len(text) > 200_000 or "\x00" in text:
        raise Invalid(f"{kind}: invalid text or file too large.")
    reader = csv.reader(io.StringIO(text.removeprefix("\ufeff"), newline=""), strict=True)
    seen: dict[tuple[str, ...], Row] = {}
    try:
        header = next(reader, [])
        if kind == "receipts" and "cancels" in header:
            fields.append("cancels")
        if sorted(header) != sorted(fields):
            raise Invalid(f"{kind}: expected columns {HEADERS[kind]}.")
        for pos, cells in enumerate(reader, 2):
            where = f"{kind}, row {pos}"
            if pos > 1001 or len(cells) != len(header):
                raise Invalid(f"{where}: check column count and the 1,000-row limit.")
            row = dict(zip(header, cells, strict=True))
            for col, value in row.items():
                if col in ("qty", "used", "rate"):
                    if not NUMBER.fullmatch(value):
                        raise Invalid(f"{where}: invalid decimal in {col}.")
                    n = Decimal(value)
                    if (n < 0 and kind != "receipts") or (n == 0 and col != "used"):
                        raise Invalid(f"{where}: invalid sign or zero in {col}.")
                    row[col] = canonical(n)
                elif col == "currency" and value != "PKR":
                    raise Invalid(f"{where}: only PKR is supported.")
                elif value == "" and col in ("credit", "unit", "cancels"):
                    continue
                elif not ID.fullmatch(value):
                    raise Invalid(f"{where}: check identifier in {col}.")
            if row.get("cancels") == "":
                del row["cancels"]
            if seen.setdefault(_key(kind, row), row) != row:
                raise Invalid(f"{where}: a source identifier has conflicting values.")
    except csv.Error as exc:
        raise Invalid(f"{kind}: malformed CSV near line {reader.line_num}.") from exc
    return [seen[key] for key in sorted(seen)]


def _check_cancellations(events: dict[str, Row]) -> None:
    # Resolve only after indexing all rows, so a reversal may precede its source.
    reversed_ids: set[str] = set()
    for entry in events.values():
        original = entry.get("cancels")
        if not original:
            continue
        target = events.get(original)
        if (
            not target
            or original in reversed_ids
            or target["line"] != entry["line"]
            or not entry["unit"]
            or target["unit"] != entry["unit"]
            or Decimal(target["qty"]) <= 0
            or Decimal(entry["qty"]) != -Decimal(target["qty"])
        ):
            raise Invalid(
                "receipts: cancellation must reverse one matching positive receipt exactly once."
            )
        reversed_ids.add(original)


def parse_export(files: dict[str, str], complete: bool) -> dict[str, Source]:
    """Return canonical per-case sources only after validating the full batch."""
    if set(files) - HEADERS.keys() or HEADERS.keys() - set(files) - {"allocations"}:
        raise Invalid("Supply orders, invoices, receipts, history and optionally allocations.")
    rows = {name: _rows(name, data) for name, data in files.items()}
    orders = {r["line"]: r for r in rows["orders"]}
    if not rows["invoices"]:
        raise Invalid("invoices: at least one invoice is required.")
    cases: dict[str, Source] = {}
    lines: dict[str, str] = {}
    documents: dict[str, str] = {}
    for inv in rows["invoices"]:
        case, line = inv["case"], inv["line"]
        po = orders.get(line)
        if not po or po["vendor"] != inv["vendor"]:
            raise Invalid("invoices: order line or supplier does not match.")
        if lines.setdefault(line, case) != case:
            raise Invalid("invoices: shared order lines require a confirmed prior allocation.")
        if documents.setdefault(inv["document"], case) != case:
            raise Invalid("invoices: a document must belong to one case.")
        source = cases.setdefault(
            case,
            {
                "complete": complete,
                "invoices": [],
                "orders": [],
                "receipts": [],
                "allocations": [],
                "history": [],
            },
        )
        if source["invoices"]:
            first = source["invoices"][0]
            if (
                any(first[k] != inv[k] for k in ("document", "vendor", "number"))
                or line.rpartition("-")[0] != first["line"].rpartition("-")[0]
                or not line.rpartition("-")[0]
            ):
                raise Invalid("invoices: each case requires a single document, supplier and order.")
        source["invoices"].append(inv)
        source["orders"].append(po)
    if orders.keys() != lines.keys() or len(cases) > 100:
        raise Invalid("orders: unused line or more than 100 cases.")
    events = {}
    for r in rows["receipts"]:
        if r["line"] not in lines:
            raise Invalid("receipts: unknown order line.")
        events[r["event"]] = r
        cases[lines[r["line"]]]["receipts"].append(r)
    _check_cancellations(events)
    for a in rows.get("allocations", []):
        event = events.get(a["event"])
        if not event or Decimal(event["qty"]) <= 0 or Decimal(orders[event["line"]]["used"]):
            raise Invalid(
                "allocations: reference an accepted receipt and do not also declare prior usage."
            )
        cases[lines[event["line"]]]["allocations"].append(a)
    # Treat another invoice in this batch as separate evidence, never its own duplicate.
    history = {r["document"]: r for r in rows["history"]}
    for src in cases.values():
        row = src["invoices"][0]
        identity = {k: row[k] for k in ("document", "vendor", "number")}
        if history.setdefault(row["document"], identity) != identity:
            raise Invalid("history: document conflicts with the supplied invoice.")
    for src in cases.values():
        row = src["invoices"][0]
        src["history"] = [
            h
            for _, h in sorted(history.items())
            if h["document"] != row["document"]
            and h["vendor"] == row["vendor"]
            and h["number"].casefold() == row["number"].casefold()
        ]
    return cases


def append_receipts(source: Source, text: str) -> Source:
    rows = _rows("receipts", text)
    if not rows:
        raise Invalid("receipts: supply at least one new or repeated event.")
    lines = {r["line"] for r in source["orders"]}
    events = {r["event"]: r for r in source["receipts"]}
    for r in rows:
        if r["line"] not in lines or events.setdefault(r["event"], r) != r:
            raise Invalid("receipts: unknown line or conflicting event replay.")
    if len(events) > 1000:
        raise Invalid("receipts: case exceeds 1,000 events.")
    _check_cancellations(events)
    return {**source, "receipts": [events[k] for k in sorted(events)]}


def _line(inv: Row, po: Row, source: Source) -> dict[str, Any]:
    receipts = [r for r in source["receipts"] if r["line"] == inv["line"]]
    allocated: dict[str, Decimal] = {}
    for a in source["allocations"]:
        key = a["event"]
        allocated[key] = allocated.get(key, Decimal(0)) + Decimal(a["qty"])
    received = sum((Decimal(r["qty"]) for r in receipts), Decimal(0))
    used = Decimal(po["used"]) + sum(
        (allocated.get(r["event"], Decimal(0)) for r in receipts), Decimal(0)
    )
    ordered, qty, rate, agreed = map(Decimal, (po["qty"], inv["qty"], inv["rate"], po["rate"]))
    flags = set()
    if not source["complete"]:
        flags.add("INCOMPLETE")
    if (
        not inv["unit"]
        or inv["unit"] != po["unit"]
        or any(r["unit"] != po["unit"] for r in receipts)
    ):
        flags.add("UNIT")
    if (
        any(r.get("cancels") in allocated for r in receipts)
        or received > ordered
        or received < used
        or any(
            r["event"] in allocated and allocated[r["event"]] > Decimal(r["qty"]) for r in receipts
        )
    ):
        flags.add("RECEIPT_REVIEW")
    output: dict[str, Any] = {
        "line": inv["line"],
        "received": canonical(received),
        "prior": canonical(used),
        "covered": None,
        "short": None,
        "quantity_gap": None,
        "price_delta": None,
    }
    if not flags:
        covered = min(qty, min(received, ordered) - used)
        short = qty - covered
        output.update(
            covered=canonical(covered),
            short=canonical(short),
            quantity_gap=money(short * rate),
            price_delta=money(covered * (rate - agreed)),
        )
        if short:
            flags.add("QUANTITY")
        if rate != agreed:
            flags.add("PRICE")
    if inv["credit"]:
        flags.add("OPEN_CREDIT")
    return {**output, "flags": sorted(flags)}


def evaluate(source: Source) -> dict[str, Any]:
    lines = [
        _line(inv, po, source) for inv, po in zip(source["invoices"], source["orders"], strict=True)
    ]
    flags = {k for line in lines for k in line["flags"]}
    if source["history"]:
        flags.add("DUPLICATE")

    def total(key: str) -> str | None:
        if any(row[key] is None for row in lines):
            return None
        return money(sum((Decimal(row[key]) for row in lines), Decimal(0)))

    return {
        "lines": lines,
        "currency": "PKR",
        "flags": sorted(flags),
        "quantity_gap": total("quantity_gap"),
        "price_delta": total("price_delta"),
        "state": "hold" if flags else "no_line_flag",
        "payment_authorized": False,
        "rule": RULE,
    }


def hypothetical(source: Source) -> dict[str, Any] | None:
    """Recalculate against a disposable copy with only the missing units added."""
    before = evaluate(source)
    if "QUANTITY" not in before["flags"] or before["quantity_gap"] is None:
        return None
    units = []
    receipts = list(source["receipts"])
    for index, (line, order) in enumerate(zip(before["lines"], source["orders"], strict=True)):
        if "QUANTITY" not in line["flags"]:
            continue
        if Decimal(line["received"]) + Decimal(line["short"]) > Decimal(order["qty"]):
            return None
        row = {"line": line["line"], "qty": line["short"], "unit": order["unit"]}
        units.append(row)
        # Colon is outside the export identifier alphabet. No real allocation can
        # refer to this temporary event. Never serialize the augmented source.
        receipts.append({**row, "event": f"preview:{index}"})
    if len(receipts) > 1000:
        return None
    after = evaluate({**source, "receipts": receipts})
    return {
        "units": units,
        "removed": sorted(set(before["flags"]) - set(after["flags"])),
        "remaining": after["flags"],
        "quantity_gap": after["quantity_gap"],
        "price_delta": after["price_delta"],
    }
