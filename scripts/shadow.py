"""Offline, synthetic-only evidence lab. No credentials, database or network."""

import csv
import io
import math
import re
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
from difflib import SequenceMatcher
from statistics import median

from ap_invoice.domain.research import HEADERS, ID, digest, evaluate, parse_export


def require(ok):
    if not ok:
        raise ValueError("Invalid or incomplete synthetic evidence")


def project(rows):
    files = {}
    for kind, header in HEADERS.items():
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=header.split(","))
        writer.writeheader()
        writer.writerows(rows[kind])
        files[kind] = out.getvalue()
    return files


def sample(size):
    """Known PKR baseline for replay tests."""
    rows = defaultdict(list)
    events = []
    for i in range(1, size + 1):
        line = f"PO{i}-1"
        order = {
            "line": line,
            "vendor": "S1",
            "unit": "EA",
            "currency": "PKR",
            "qty": "10",
            "rate": "15",
            "used": "0",
        }
        invoice = dict(order, case=f"C{i}", document=f"D{i}", number=f"N{i}", credit="")
        del invoice["used"]
        for kind, row in [
            ("orders", order),
            ("invoices", invoice),
            ("receipts", {"line": line, "event": f"G{i}", "qty": "10", "unit": "EA"}),
        ]:
            rows[kind].append(row)
            events.append(
                {
                    "company": "DEMO",
                    "name": f"{kind}{i}",
                    "seq": len(events) + 1,
                    "kind": kind,
                    "status": 1,
                    "row": row,
                }
            )
    return events, project(rows)


class Replay:
    """Single-company projection of normalized child rows. Commit a page only after validation."""

    def __init__(self, company):
        require(ID.fullmatch(company))
        self.company = company
        self._events = []
        self._rows = {}
        self._cancelled = set()
        self._cases = None

    def page(self, events, *, final=False):
        require(
            type(final) is bool and isinstance(events, list) and len(events) <= 5000
        )
        history = list(self._events)
        active = self._rows.copy()
        cancelled = self._cancelled.copy()
        for e in deepcopy(events):
            require(
                set(e) - {"amends"}
                == {"company", "name", "kind", "seq", "status", "row"}
            )
            n, k, name, row = e["seq"], e["kind"], e["name"], e["row"]
            require(
                e["company"] == self.company
                and type(n) is int
                and 0 < n <= len(history) + 1
            )
            require(
                k in HEADERS
                and ID.fullmatch(name)
                and type(e["status"]) is int
                and e["status"] in (1, 2)
            )
            require(
                isinstance(row, dict)
                and set(row) == set(HEADERS[k].split(","))
                and all(type(v) is str and len(v) <= 64 for v in row.values())
            )
            if n <= len(history):
                require(e == history[n - 1])
                continue
            key = k, name
            if e["status"] == 2:
                require("amends" not in e and active.get(key) == row)
                del active[key]
                cancelled.add(key)
            else:
                require(key not in active and key not in cancelled)
                if "amends" in e:
                    require(
                        (k, e["amends"]) in cancelled
                        and not any(
                            x.get("amends") == e["amends"] and x["kind"] == k
                            for x in history
                        )
                    )
                require(
                    not any(
                        t == k
                        and all(
                            v[f] == row[f]
                            for f in (
                                ["case", "line"]
                                if k == "invoices"
                                else [HEADERS[k].split(",")[0]]
                            )
                        )
                        for (t, _), v in active.items()
                    )
                )
                active[key] = row
            require(len(history) < 5000)
            history.append(e)
        cases = None
        if final:
            groups = defaultdict(list)
            for (kind, _), data in active.items():
                groups[kind].append(data)
            cases = parse_export(project(groups), True)
        self._events, self._rows, self._cancelled, self._cases = (
            history,
            active,
            cancelled,
            cases,
        )

    def results(self):
        require(self._cases is not None)
        return {k: evaluate(v) for k, v in self._cases.items()}

    def checkpoint(self):
        payload = {
            "company": self.company,
            "events": deepcopy(self._events),
            "final": self._cases is not None,
        }
        return dict(payload, checksum=digest(payload))

    @classmethod
    def restore(cls, company, checkpoint):
        data = checkpoint.copy()
        checksum = data.pop("checksum")
        require(data["company"] == company and digest(data) == checksum)
        result = cls(company)
        result.page(data["events"], final=data["final"])
        return result


def scan(fields, keys, edits):
    """Manual review boundary for synthetic OCR snapshots. Coordinates are normalized to 1000."""
    require(keys and set(keys) == set(fields) and set(edits) <= set(fields))
    checked = {}
    for k, f in fields.items():
        require(set(f) == {"page", "box", "parser", "value", "confidence"})
        require(
            type(f["page"]) is int
            and f["page"] > 0
            and re.fullmatch(r"[\w.-]+/[\w.-]+", f["parser"])
        )
        require(type(f["confidence"]) is int and 0 <= f["confidence"] <= 100)
        a, b, c, d = f["box"]
        require(
            all(type(x) is int for x in f["box"])
            and 0 <= a < c <= 1000
            and 0 <= b < d <= 1000
        )
        edit = edits.get(k)
        if edit is not None:
            require(
                set(edit) == {"value", "reviewer", "reason"}
                and all(type(v) is str and v.strip() for v in edit.values())
            )
        else:
            require(f["confidence"] >= 90 and f["value"].strip())
        checked[k] = {
            "original": deepcopy(f),
            "review": deepcopy(edit),
            "value": (edit or f)["value"],
        }
    return checked


def study(rows, attempts, buyer):
    """A rehearsal never authorizes a release, even if every target is met."""
    require(len(attempts) <= 5 and all(type(x) is bool for x in attempts))
    require(buyer in (None, "interested", "pause", "declined"))
    seen = set()
    reviewers = {}
    for row in rows:
        require(
            set(row)
            == {
                "batch",
                "case",
                "reviewer",
                "arm",
                "seconds",
                "delay",
                "outcome",
                "unsafe",
            }
        )
        require(
            type(row["batch"]) is int
            and row["batch"] in (1, 2)
            and row["arm"] in ("manual", "assisted")
        )
        require(
            type(row["unsafe"]) is bool
            and row["outcome"]
            in ("correct", "incorrect", "incorrect_clearance", "unresolved", "timeout")
        )
        require(
            type(row["seconds"]) is int
            and row["seconds"] > 0
            and type(row["delay"]) is int
            and row["delay"] >= 0
        )
        require(
            ID.fullmatch(row["case"])
            and ID.fullmatch(row["reviewer"])
            and row["case"] not in seen
        )
        seen.add(row["case"])
        require(reviewers.setdefault(row["reviewer"], row["batch"]) == row["batch"])
    passed = len(attempts) == 5 and sum(attempts) >= 4 and buyer == "interested"
    batches = []
    for b in (1, 2):
        metrics = {}
        for arm in ("manual", "assisted"):
            group = [r for r in rows if r["arm"] == arm and r["batch"] == b]
            times = [Decimal(r["seconds"]) for r in group if r["outcome"] == "correct"]
            metrics[arm] = dict(
                total=len(group),
                correct=len(times),
                median=str(median(times)) if times else None,
                delay=sum(r["delay"] for r in group),
                unsafe=sum(r["unsafe"] for r in group),
                **{
                    outcome: sum(r["outcome"] == outcome for r in group)
                    for outcome in (
                        "incorrect_clearance",
                        "incorrect",
                        "unresolved",
                        "timeout",
                    )
                },
            )
        m, a = metrics["manual"], metrics["assisted"]
        ok = bool(
            m["median"]
            and a["median"]
            and m["total"] == a["total"]
            and Decimal(a["median"]) * 10 <= Decimal(m["median"]) * 7
            and a["unresolved"] + a["timeout"] <= m["unresolved"] + m["timeout"]
            and a["incorrect"] <= m["incorrect"]
            and not any(g["unsafe"] or g["incorrect_clearance"] for g in (a, m))
        )
        passed = passed and ok
        batches.append(dict(metrics, passed=ok))
    return {
        "batches": batches,
        "unaided": sum(attempts),
        "attempts": len(attempts),
        "buyer": buyer,
        "rehearsal_pass": passed,
        "decision": "synthetic_only",
    }


def ranking(rows, labels, held, families=None):
    """Fit only on training suppliers. No identifiers are features."""
    groups = defaultdict(list)
    vendors = {}
    queries = {}
    splits = {}
    vendor_spellings = {}
    require(
        families is None or isinstance(families, dict) and set(families) == set(labels)
    )
    for r in rows:
        require(
            set(r)
            == {
                "query",
                "vendor",
                "description",
                "qty",
                "rate",
                "line",
                "po_desc",
                "po_qty",
                "po_rate",
            }
        )
        q, v = r["query"], r["vendor"]
        require(all(isinstance(k, str) and ID.fullmatch(k) for k in (q, v, r["line"])))
        for field in ("qty", "po_qty", "rate", "po_rate"):
            raw = r[field]
            require(
                isinstance(raw, str)
                and re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,6})?", raw)
            )
            require(Decimal(raw) > 0 or field.endswith("rate"))
        require(vendors.setdefault(q, v) == v)
        require(
            queries.setdefault(q, (r["description"], r["qty"], r["rate"]))
            == (r["description"], r["qty"], r["rate"])
        )
        require(vendor_spellings.setdefault(v.casefold(), v) == v)
        family = families[q] if families is not None else q
        require(isinstance(family, str) and family.strip())
        family = " ".join(family.casefold().split())
        require(splits.setdefault(family, v in held) == (v in held))
        a, b = r["description"].casefold(), r["po_desc"].casefold()
        x, y = set(a.split()), set(b.split())
        require(x and y and not any(k == r["line"] for k, _ in groups[q]))
        same = [int(Decimal(r[f]) == Decimal(r["po_" + f])) for f in ("qty", "rate")]
        groups[q].append(
            (
                r["line"],
                (
                    1,
                    SequenceMatcher(None, a, b).ratio(),
                    len(x & y) / len(x | y),
                    *same,
                ),
            )
        )
    require(set(groups) == set(labels) and set(held) < set(vendors.values()) and held)
    train = []
    for q, pairs in groups.items():
        require(len(pairs) > 1 and labels[q] in dict(pairs))
        if vendors[q] not in held:
            train.extend((f, int(k == labels[q])) for k, f in pairs)
    w = [0.0] * 5

    def dot(f):
        return sum(a * b for a, b in zip(w, f, strict=True))

    for _ in range(400):
        grad = [0.0] * 5
        for f, target in train:
            error = 1 / (1 + math.exp(-dot(f))) - target
            for i, value in enumerate(f):
                grad[i] += error * value
        for i in range(5):
            w[i] -= 1.5 * (grad[i] / len(train) + (0.002 * w[i] if i else 0))
    report = {}
    for name, fn in [
        ("description", lambda f: f[1]),
        ("fixed", lambda f: 0.6 * f[1] + 0.2 * f[3] + 0.2 * f[4]),
        ("learned", dot),
    ]:
        results = {}
        for q, pairs in groups.items():
            if vendors[q] not in held:
                continue
            scores = sorted((-fn(f), line) for line, f in pairs)
            # A tie is an abstention. Never credit the lexical order of IDs.
            best = scores[0][0]
            leaders = [
                line
                for score, line in scores
                if math.isclose(score, best, abs_tol=1e-12)
            ]
            choice = leaders[0] if len(leaders) == 1 else None
            results[q] = {
                "correct": choice == labels[q],
                "choice": choice,
                "leaders": leaders,
                "margin": scores[1][0] - best if choice is not None else 0,
            }
        report[name] = {
            "total": len(results),
            "ties": sum(v["choice"] is None for v in results.values()),
            "correct": sum(v["correct"] for v in results.values()),
            "unique_correct": sum(
                v["correct"] and v["choice"] is not None for v in results.values()
            ),
            "wrong_unique": sum(
                not v["correct"] and v["choice"] is not None for v in results.values()
            ),
            "cases": results,
        }
    # Separate advisory baseline. Require identical text, quantity and rate
    # together. Assess against the answer key only after choosing or abstaining.
    evidence = {}
    for q, pairs in groups.items():
        if vendors[q] not in held:
            continue
        matches = [
            line for line, features in pairs if features[1] == 1 and all(features[3:])
        ]
        choice = matches[0] if len(matches) == 1 else None
        evidence[q] = {
            "suggestion": choice,
            "reason": "exact" if choice else "ambiguous" if matches else "insufficient",
        }
    suggested = sum(row["suggestion"] is not None for row in evidence.values())
    report["evidence"] = {
        "total": len(evidence),
        "suggested": suggested,
        "correct": sum(row["suggestion"] == labels[q] for q, row in evidence.items()),
        "held": len(evidence) - suggested,
        "cases": evidence,
    }
    report["regressions"] = [
        q
        for q, v in report["fixed"]["cases"].items()
        if v["correct"] and not report["learned"]["cases"][q]["correct"]
    ]
    return report


def compare(truth, actual):
    missing = []
    recall = defaultdict(lambda: [0, 0])
    errors = {}
    expected = {r["case"] for r in truth}
    require(len(expected) == len(truth) and set(actual) <= expected)
    for r in truth:
        q = r["case"]
        flags = set(filter(None, r["flags"].split("+")))
        result = actual.get(q)
        observed = set(result["flags"]) if result else set()
        for flag in flags:
            recall[flag][0] += int(flag in observed)
            recall[flag][1] += 1
        if result is None:
            missing.append(q)
            continue
        delta = {}
        if flags != observed:
            delta["flags"] = sorted(flags ^ observed)
        for k in ("price_delta", "quantity_gap"):
            if r[k] and result[k] is not None:
                d = abs(Decimal(r[k]) - Decimal(result[k]))
                if d:
                    delta[k] = str(d)
            elif bool(r[k]) != (result[k] is not None):
                delta[k] = "availability"
        if delta:
            errors[q] = delta
    return {
        "eligible": len(truth),
        "missing": missing,
        "recall": dict(recall),
        "predictions": {
            q: {k: r[k] for k in ("flags", "quantity_gap", "price_delta")}
            for q, r in actual.items()
        },
        "errors": errors,
    }


def demo_pages(count):
    """Read-only normalized ERPNext child envelopes for a synthetic supplier."""
    rows = []
    for i in range(1, count + 1):
        line = f"PO{i}-1"
        for doctype, name, fields in [
            ("Purchase Order", line, {"rate": "15", "used": "0"}),
            (
                "Purchase Invoice",
                f"D{i}",
                {
                    "po_detail": line,
                    "rate": "15",
                    "bill_no": f"N{i}",
                    "case": f"C{i}",
                    "update_stock": 0,
                },
            ),
            ("Purchase Receipt", f"G{i}", {"purchase_order_item": line}),
        ]:
            rows.append(
                dict(
                    seq=len(rows) + 1,
                    company="DEMO",
                    supplier="S1",
                    currency="PKR",
                    permissions=["read"],
                    docstatus=1,
                    doctype=doctype,
                    name=name,
                    uom="EA",
                    qty="10",
                    **fields,
                )
            )
    return [rows[i : i + 20] for i in range(0, len(rows), 20)]


def erp_events(page, company, supplier="S1"):
    """Adapter for exported rows only. Permission metadata is a fixture assertion."""
    events = []
    for d in page:
        common = {
            "seq",
            "company",
            "supplier",
            "currency",
            "permissions",
            "docstatus",
            "doctype",
            "name",
            "uom",
            "qty",
        }
        require(
            common <= d.keys()
            and d["company"] == company
            and d["supplier"] == supplier
            and d["currency"] == "PKR"
            and d["permissions"] == ["read"]
        )
        require(type(d["docstatus"]) is int and d["docstatus"] in (1, 2))
        extra = d.keys() - common - {"amended_from"}
        row = {"qty": d["qty"], "unit": d["uom"]}
        if d["doctype"] == "Purchase Order":
            require(extra == {"rate", "used"})
            kind = "orders"
            row.update(
                line=d["name"],
                vendor=supplier,
                currency="PKR",
                rate=d["rate"],
                used=d["used"],
            )
        elif d["doctype"] == "Purchase Invoice":
            require(
                extra == {"po_detail", "rate", "bill_no", "case", "update_stock"}
                and type(d["update_stock"]) is int
                and d["update_stock"] == 0
            )
            kind = "invoices"
            row.update(
                line=d["po_detail"],
                case=d["case"],
                document=d["name"],
                number=d["bill_no"],
                vendor=supplier,
                currency="PKR",
                rate=d["rate"],
                credit="",
            )
        else:
            require(
                d["doctype"] == "Purchase Receipt" and extra == {"purchase_order_item"}
            )
            kind = "receipts"
            row.update(line=d["purchase_order_item"], event=d["name"])
        event = {
            "seq": d["seq"],
            "name": d["name"],
            "company": company,
            "status": d["docstatus"],
            "kind": kind,
            "row": row,
        }
        if "amended_from" in d:
            event["amends"] = d["amended_from"]
        events.append(event)
    return events


def checked_case(source, fields, edits):
    """Verify all nonempty invoice fields of a single parsed line before evaluation."""
    require(len(source["invoices"]) == 1)
    invoice = source["invoices"][0]
    keys = [k for k, v in invoice.items() if v]
    evidence = scan(fields, keys, edits)
    require(all(invoice[k] == evidence[k]["value"] for k in keys))
    return {
        "snapshot": digest([source, evidence]),
        "fields": evidence,
        "result": evaluate(source),
    }
