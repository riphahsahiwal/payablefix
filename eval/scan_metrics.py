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
