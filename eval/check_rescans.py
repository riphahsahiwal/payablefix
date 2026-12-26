"""Paired synthetic captures. Keep the original 34-case scores unchanged."""

import json
import random
import tempfile
from pathlib import Path

from _ocr_worker_27pct import ExtractionError, ocr_mod, run_case
from generator_27pct import _rasterise_to_scan
from scan_metrics import RAPID_BUDGET_MIB

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "datasets" / "27pct_ocr"


def check(dataset: Path) -> dict:
    labels = json.loads((dataset / "labels.json").read_text(encoding="utf8"))
    cases = [case for case in labels["cases"] if case["category"] == "poor_scan"]
    if sorted(c["case_id"] for c in cases) != ["poor_scan-1", "poor_scan-2"]:
        raise ValueError("Missing or duplicate degraded scan")
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        (target / "labels.json").write_text(
            json.dumps({"cases": cases}), encoding="utf8"
        )
        for case in cases:
            name = case["case_id"] + ".pdf"
            if case["file"] != name:
                raise ValueError("Unexpected scan filename")
            try:
                ocr_mod.extract_invoice_ocr(dataset / name)
            except ExtractionError as exc:
                refused = "rescan the original" in str(exc)
            else:
                refused = False

            # A new capture of a synthetic source, never an enlargement of
            # the existing image. No text layer is passed to the recognizer.
            _rasterise_to_scan(
                dataset / "_text" / name, target / name, 200, "poor", random.Random(0)
            )
            row = run_case(target, case["case_id"], "rapidocr")
            exact = (
                row.get("fields_matched") == row.get("fields_total") == 8
                and row.get("lines_matched")
                == row.get("lines_detected")
                == len(case["lines"])
                and row.get("outcome") in ("exception", "clear")
                and (not case["expected_reasons"] or row.get("outcome") == "exception")
                and 0 < row["peak_rss_mb"] <= RAPID_BUDGET_MIB
            )
            results.append(
                {
                    "case_id": case["case_id"],
                    "original_rescan_requested": refused,
                    "new_capture_exact": exact,
                    "fields": row.get("fields_matched"),
                    "matched_lines": row.get("lines_matched"),
                    "expected_lines": len(case["lines"]),
                    "peak_rss_mib": row.get("peak_rss_mb"),
                }
            )
    return {"seed": labels["seed"], "capture_dpi": 200, "results": results}


if __name__ == "__main__":
    report = check(DATA)
    path = ROOT / "reports" / "27pct" / "recaptures.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report))
    if not all(
        r["original_rescan_requested"] and r["new_capture_exact"]
        for r in report["results"]
    ):
        raise SystemExit(
            "Check degraded originals and the separate synthetic recaptures."
        )
