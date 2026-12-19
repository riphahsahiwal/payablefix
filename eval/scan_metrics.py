"""Score the five PRD fields without copying any document values to reports."""

FIELDS = {
    "vendor": "vendor_name",
    "date": "invoice_date",
    "number": "invoice_number",
    "total": "total",
    "tax": "tax_total",
}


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
            "tp": tp, "fp": fp, "fn": fn,
            "f1": round(2 * tp / denominator, 4) if denominator else None,
        }
    return scores


def accuracy_gaps(cases: list[dict], rows: list[dict]) -> list[str]:
    """Check unrounded targets on each set independently, retaining failed reads."""
    ids = {case["case_id"] for case in cases}
    scored = {r["case_id"]: r for r in rows if r.get("outcome") in ("clear", "exception")}
    if not ids or len(cases) != len(ids) or len(rows) != len(ids) or scored.keys() != ids:
        return ["coverage"]
    gaps = []
    for name, stats in scan_fields(cases, rows).items():
        hits = 2 * stats["tp"]
        if not hits or 100 * hits < 95 * (hits + stats["fp"] + stats["fn"]):
            gaps.append(name)
    total = sum(len(case["lines"]) for case in cases)
    if not total or 100 * sum(r["lines_matched"] for r in rows) < 90 * total:
        gaps.append("lines")
    reason = "PRICE_ABOVE_CONTRACT"
    positives = [scored[c["case_id"]] for c in cases if reason in c["expected_reasons"]]
    if not positives or 100 * sum(reason in r["predicted"] for r in positives) < 95 * len(positives):
        gaps.append("overbilling")
    if any(c["expected_reasons"] and scored[c["case_id"]]["outcome"] == "clear" for c in cases):
        gaps.append("unsafe")
    return gaps
