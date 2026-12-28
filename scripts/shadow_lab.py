"""Run the shadow rehearsal with generated examples or pinned synthetic CSVs."""

import argparse
import csv
import hashlib
import io
import json
import sys
import tracemalloc
from pathlib import Path
from time import perf_counter_ns

from ap_invoice.domain.research import evaluate, parse_export
from shadow import (
    Replay,
    checked_case,
    compare,
    demo_pages,
    erp_events,
    ranking,
    require,
    sample,
    study,
)


def rehearse():
    rows = [
        {
            "batch": b,
            "case": f"B{b}C{i}",
            "reviewer": f"R{b}",
            "arm": arm,
            "seconds": t,
            "delay": 7,
            "outcome": "correct",
            "unsafe": False,
        }
        for b in (1, 2)
        for i, (arm, t) in enumerate([("manual", 100), ("assisted", 70)])
    ]
    return study(rows, [True] * 4 + [False], "interested")


def benchmark():
    tracemalloc.start()
    start = perf_counter_ns()
    loaded = {}
    for batch in range(10):
        reader = Replay("DEMO")
        pages = demo_pages(100)
        for i, page in enumerate(pages):
            reader.page(erp_events(page, "DEMO"), final=i == len(pages) - 1)
            if i == 4:
                reader = Replay.restore("DEMO", reader.checkpoint())
        results = reader.results()
        require(
            len(results) == 100
            and all(not x["payment_authorized"] for x in results.values())
        )
        loaded.update({(batch, k): v for k, v in results.items()})
        if batch == 0:
            cold = perf_counter_ns() - start
    elapsed = perf_counter_ns() - start
    source = parse_export(sample(100)[1], True)
    combined = {
        k: [row for v in source.values() for row in v[k]]
        for k in ("orders", "invoices", "receipts", "history", "allocations")
    }
    combined["complete"] = True
    for i, (order, inv, receipt) in enumerate(
        zip(combined["orders"], combined["invoices"], combined["receipts"], strict=True)
    ):
        order["line"] = inv["line"] = receipt["line"] = f"PO-{i}"
        inv.update(case="C1", document="D1", number="N1")
    queue = []
    rematch = []
    for _ in range(20):
        start = perf_counter_ns()
        page = json.dumps([loaded[k] for k in sorted(loaded)[:50]])
        queue.append(perf_counter_ns() - start)
        start = perf_counter_ns()
        result = evaluate(combined)
        rematch.append(perf_counter_ns() - start)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    def p95(values):
        return sorted(values)[18] // 1000

    return {
        "cases": len(loaded),
        "lines": len(result["lines"]),
        "queue_rows": len(json.loads(page)),
        "cold_100_ms": cold // 1000000,
        "warm_average_ms": (elapsed - cold) // 9000000,
        "queue_p95_us": p95(queue),
        "rematch_p95_us": p95(rematch),
        "peak_traced_bytes": peak,
    }


def archive(root):
    hashes = json.loads(Path(__file__).with_name("shadow_fixtures.json").read_text())
    data = {}
    for name, expected in hashes.items():
        raw = (root / (name + ".csv")).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected)
        data[name] = raw.decode("utf-8-sig")

    def rows(key):
        return list(csv.DictReader(io.StringIO(data[key])))

    cases = parse_export(
        {k: data[k] for k in ("orders", "invoices", "receipts", "history")}, True
    )
    labels = {r["query"]: r["correct"] for r in rows("links")}
    return {
        "reconciliation": compare(
            rows("expected"), {k: evaluate(v) for k, v in cases.items()}
        ),
        "ranking": ranking(rows("candidates"), labels, {"SUP-09", "SUP-10"}),
    }


def frappe(payload, lifecycle=False):
    """Run the disconnected resource connector against an exported synthetic packet."""
    import httpx
    from ap_invoice.integrations.erpnext import Reader

    require(set(payload) == {"documents", "inventory"})
    require(all(isinstance(v, list) and 0 < len(v) <= 300 for v in payload.values()))
    docs = {(d["doctype"], d["name"]): d for d in payload["documents"]}
    manifest = {(d["doctype"], d["name"]): d["modified"] for d in payload["inventory"]}
    require(
        len(docs) == len(payload["documents"])
        and len(manifest) == len(payload["inventory"])
        and docs.keys() == manifest.keys()
    )

    def respond(request):
        require(request.method == "GET" and request.url.host == "sandbox.invalid")
        parts = request.url.path.split("/")[3:]
        if len(parts) == 2:
            return httpx.Response(200, json={"data": docs[tuple(parts)]})
        require(len(parts) == 1)
        start = int(request.url.params["limit_start"])
        size = int(request.url.params["limit_page_length"])
        records = [
            {"name": name, "modified": doc["modified"]}
            for (dt, name), doc in sorted(docs.items())
            if dt == parts[0]
        ]
        return httpx.Response(200, json={"data": records[start : start + size]})

    reader = Reader(httpx.MockTransport(respond))
    if lifecycle:
        from ap_invoice.domain.purchase_review import review_purchases

        return review_purchases(reader.snapshot(manifest))
    events = reader.read(manifest)
    return ingest({"pages": [events], "count": len(events), "complete": True})


def ingest(payload):
    require(
        set(payload) == {"pages", "count", "complete"} and payload["complete"] is True
    )
    pages = payload["pages"]
    require(
        isinstance(pages, list)
        and pages
        and type(payload["count"]) is int
        and 0 < payload["count"] <= 5000
    )
    engine = Replay("DEMO")
    for i, page in enumerate(pages):
        require(isinstance(page, list) and page)
        engine.page(erp_events(page, "DEMO"), final=i == len(pages) - 1)
    require(len(engine.checkpoint()["events"]) == payload["count"])
    results = engine.results()
    return {
        "cases": len(results),
        "held": sum(bool(v["flags"]) for v in results.values()),
    }


def scan_report(payload):
    require(set(payload) == {"files", "fields", "edits"})
    cases = parse_export(payload["files"], True)
    require(len(cases) == 1)
    result = checked_case(
        next(iter(cases.values())), payload["fields"], payload["edits"]
    )
    return {
        "snapshot": result["snapshot"],
        "reviewed": len(payload["edits"]),
        "flags": result["result"]["flags"],
    }


def load_packet(path):
    """One bounded synthetic object. Duplicate keys must never replace earlier data."""
    from ap_invoice.integrations.erpnext import unique

    def invalid(_):
        raise ValueError

    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_000_000:
        raise ValueError
    data = json.loads(
        path.read_text(encoding="utf-8-sig"),
        object_pairs_hook=unique,
        parse_constant=invalid,
    )
    require(type(data) is dict)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--fixtures", type=Path)
    options.add_argument("--study", type=Path)
    options.add_argument("--frappe", type=Path)
    options.add_argument("--lifecycle", type=Path)
    options.add_argument("--erp", type=Path)
    options.add_argument("--scan", type=Path)
    args = parser.parse_args()
    try:
        if args.fixtures:
            report = archive(args.fixtures)
        elif args.study:
            report = study(**load_packet(args.study))
        elif args.lifecycle:
            report = frappe(
                load_packet(args.lifecycle),
                lifecycle=True,
            )
        elif args.frappe:
            report = frappe(load_packet(args.frappe))
        elif args.erp:
            report = ingest(load_packet(args.erp))
        elif args.scan:
            report = scan_report(load_packet(args.scan))
        else:
            report = {"generated_example": rehearse(), "offline": benchmark()}
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        sys.exit("Invalid synthetic input. Check the pinned files and record format.")
