"""Measure a local, synthetic file-to-report rehearsal without a database."""

import json
import statistics
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns


def process_peak():
    """Process high-water mark including native image libraries, in bytes."""
    if sys.platform != "win32":
        import resource

        raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return raw if sys.platform == "darwin" else raw * 1024
    import ctypes as c
    from ctypes import wintypes as w

    class Counters(c.Structure):
        _fields_ = [
            ("cb", w.DWORD),
            ("faults", w.DWORD),
            ("peak", c.c_size_t),
            ("remaining", c.c_size_t * 7),
        ]

    current = c.WinDLL("kernel32").GetCurrentProcess
    current.restype = w.HANDLE
    get = c.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
    get.argtypes = (w.HANDLE, c.POINTER(Counters), w.DWORD)
    get.restype = w.BOOL
    stats = Counters()
    stats.cb = c.sizeof(stats)
    if not get(current(), c.byref(stats), stats.cb):
        raise c.WinError(c.get_last_error())
    return stats.peak


def rehearse(folder):
    from io import BytesIO
    from xml.etree import ElementTree
    from zipfile import ZipFile

    import pymupdf
    from ap_invoice.domain import accounting
    from ap_invoice.domain.research import evaluate, parse_export
    from ap_invoice.services.report_files import export
    from field_review import fixture, trace_png
    from PIL import ImageOps
    from shadow import require, sample

    image = folder / "example.png"
    ImageOps.invert(
        fixture("3,210.50", 2, True, english=True, heading="Grand Total: ")
    ).save(image)
    scan = trace_png(image)
    require(scan["status"] == "hold" and scan["candidate"] == "3210.50")
    evidence = {key: scan[key] for key in ("parser", "pixels", "source_sha256")}
    confirmed = trace_png(
        image,
        {**evidence, "amount": "3210.50", "reviewer": "R1", "reason": "confirmed"},
    )
    require(confirmed["status"] == "review" and confirmed["manual_review"])
    cases = parse_export(sample(100)[1], True)
    require(
        len(cases) == 100
        and all(
            evaluate(case)["payment_authorized"] is False for case in cases.values()
        )
    )
    files = accounting.sample()
    lines = [
        f"L{i},C1,PKR,K{i},2026-12-31,250,yes,gross,D{i}:10,-,-" for i in range(200)
    ]
    files["sales"] = "\n".join([files["sales"].splitlines()[0], *lines])
    day = "2026-12-29"
    results = accounting.review(day, files)
    require(len(results["billing"]) == 200)
    report = "reconciliation"
    rows = results[report]
    with ZipFile(BytesIO(export("xlsx", report, day, results))) as book:
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
        cells = [
            [v.text for v in row.findall(".//{*}t")]
            for row in sheet.findall(".//{*}row")
        ]
        require(
            not sheet.findall(".//{*}f")
            and cells[2:] == [list(row.values()) for row in rows]
        )
    with pymupdf.open(
        stream=export("pdf", report, day, results), filetype="pdf"
    ) as pdf:
        text = " ".join(p.get_text() for p in pdf)
        require("Outstanding" in text and rows[0]["Outstanding"] in text)
    return {
        "cases": len(cases),
        "sales": len(results["billing"]),
        "scans": 1,
        "verified_exports": 2,
    }


def profile(count=10):
    if type(count) is not int or not 1 <= count <= 100:
        raise ValueError("Choose 1 to 100 warm runs.")
    with TemporaryDirectory() as temp:
        path = Path(temp)
        start = perf_counter_ns()
        review = rehearse(path)
        cold = perf_counter_ns() - start
        cold_peak = process_peak()
        times = []
        for _ in range(count):
            start = perf_counter_ns()
            if rehearse(path) != review:
                raise ValueError("Inconsistent synthetic review.")
            times.append(perf_counter_ns() - start)
        warm_peak = process_peak()
    return {
        "synthetic": True,
        "review": review,
        "financial_actions": False,
        "cold_ms": cold // 1000000,
        "cold_peak_bytes": cold_peak,
        "warm_runs": count,
        "warm_median_ms": int(statistics.median(times)) // 1000000,
        "warm_p95_ms": sorted(times)[(count * 95 - 1) // 100] // 1000000,
        "warm_peak_bytes": warm_peak,
        "peak_process_bytes": max(cold_peak, warm_peak),
    }


if __name__ == "__main__":
    print(json.dumps(profile(), indent=2))
