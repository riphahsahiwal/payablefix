"""Score the five PRD fields without copying any document values to reports."""

from collections import Counter
from decimal import Decimal

FIELDS = {
    "vendor": "vendor_name",
    "date": "invoice_date",
    "number": "invoice_number",
    "total": "total",
    "tax": "tax_total",
}

RAPID_BUDGET_MIB = 448


def rapid_memory_gaps(rows: list[dict], probes: list[dict]) -> list[str]:
    """Require Linux RSS evidence for every scan, oversized input and warm reuse."""
    def within_budget(row: dict) -> bool:
        peak = row.get("peak_rss_mb")
        return type(peak) in (int, float) and 0 < peak <= RAPID_BUDGET_MIB

    gaps = [] if rows and all(map(within_budget, rows)) else ["cases"]
    for mode in ("probe_large", "probe_reuse"):
        matches = [
            p for p in probes if p.get("engine") == "rapidocr" and p.get("mode") == mode
        ]
        if len(matches) != 1 or matches[0].get("result") != "ok" or not within_budget(matches[0]):
            gaps.append(mode)
    return gaps


def line_score(expected, detected) -> tuple[int, int, int]:
    """Pair exact rows one to one, independent of extraction order."""
    truth = Counter(
        (
            line["line_no"],
            line["sku"],
            Decimal(line["qty"]),
            Decimal(line["unit_price"]),
            Decimal(line["amount"]),
        )
        for line in expected
    )
    read = Counter(
        (line.line_no, line.sku, line.qty, line.unit_price, line.amount)
        for line in detected
    )
    return sum((truth & read).values()), sum(truth.values()), sum(read.values())


def scan_fields(cases: list[dict], rows: list[dict]) -> dict:
    by_id = {row["case_id"]: row for row in rows}
    scores = {}
    for name, key in FIELDS.items():
        tp = fp = fn = 0
        for case in cases:
            row = by_id.get(case["case_id"], {})
            # Vendor, number and date are required by this scan generator.
            expected = name in ("vendor", "date", "number") or case.get(key) is not None
            present = name in row.get("present", [])
            if expected and present and row["field_detail"][name]:
                tp += 1
            else:
                fp += int(present)
                fn += int(expected)
        denominator = 2 * tp + fp + fn
        scores[name] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "f1": round(2 * tp / denominator, 4) if denominator else None,
        }
    return scores


def accuracy_gaps(cases: list[dict], rows: list[dict]) -> list[str]:
    """Check unrounded targets on each set independently, retaining failed reads."""
    ids = {case["case_id"] for case in cases}
    scored = {
        r["case_id"]: r for r in rows if r.get("outcome") in ("clear", "exception")
    }
    if (
        not ids
        or len(cases) != len(ids)
        or len(rows) != len(ids)
        or scored.keys() != ids
    ):
        return ["coverage"]
    gaps = []
    # A missing total on one noisy scan can hide inside passing aggregate F1.
    if any(
        scored[case["case_id"]].get("field_detail", {}).get("total") is not True
        for case in cases
        if case.get("category") == "noise" and case.get("total") is not None
    ):
        gaps.append("noisy total")
    for name, stats in scan_fields(cases, rows).items():
        hits = 2 * stats["tp"]
        if not hits or 100 * hits < 95 * (hits + stats["fp"] + stats["fn"]):
            gaps.append(name)
    total = matched = detected = 0
    for case in cases:
        row = scored[case["case_id"]]
        hits, reads = row.get("lines_matched"), row.get("lines_detected")
        expected = len(case["lines"])
        if (
            type(hits) is not int
            or type(reads) is not int
            or not 0 <= hits <= min(expected, reads)
        ):
            gaps.append("lines")
            break
        matched += hits
        total += expected
        detected += reads
    # Both precision and recall must meet the threshold on the same corpus.
    if "lines" not in gaps and (not total or 100 * matched < 90 * max(total, detected)):
        gaps.append("lines")
    reason = "PRICE_ABOVE_CONTRACT"
    positives = [scored[c["case_id"]] for c in cases if reason in c["expected_reasons"]]
    if not positives or 100 * sum(
        reason in r["predicted"] for r in positives
    ) < 95 * len(positives):
        gaps.append("overbilling")
    if any(
        c["expected_reasons"] and scored[c["case_id"]]["outcome"] == "clear"
        for c in cases
    ):
        gaps.append("unsafe")
    return gaps
