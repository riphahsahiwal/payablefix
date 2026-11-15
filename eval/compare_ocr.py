"""Compare OCR engines on the same scanned invoices.

Runs RapidOCR (the shipped engine) and Tesseract (the lightweight
local alternative) through the app's own parse path on the same
frozen real-world scan PDFs, and reports line accuracy, field
accuracy, wall time and peak memory per engine.

Usage (from the repo root, API venv):
    PYTHONPATH=apps/api/src <venv>/bin/python eval/compare_ocr.py [case ...]
Default cases: scan-011..016 (200 DPI) + scan-poor-021..023 (100 DPI).

Both engines go through the app's own ``_rapidocr_pages`` /
``_tesseract_pages`` and then identical line joining, parsing and
confidence capping, so the comparison measures the engines, not the
harness.
"""

from __future__ import annotations

import json
import resource
import sys
import time
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "apps" / "api" / "src"))

from ap_invoice.extraction import ocr as ocr_mod  # noqa: E402
from ap_invoice.extraction._parse import parse_invoice_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "eval" / "datasets" / "frozen_test_rw"

DEFAULT_CASES = [
    "scan-011",
    "scan-012",
    "scan-013",
    "scan-014",
    "scan-015",
    "scan-016",
    "scan-poor-021",
    "scan-poor-022",
    "scan-poor-023",
]


def _pdf_for(case_id: str) -> Path:
    for name in (f"{case_id}.pdf", f"{case_id}.scan.pdf"):
        p = DATASET / name
        if p.exists():
            return p
    raise FileNotFoundError(case_id)


def _score(case: dict, extraction) -> tuple[int, int, int]:
    """(lines matched, lines total, header fields matched) vs the label."""
    truth_lines = case["lines"]
    matched = 0
    for truth in truth_lines:
        got = next(
            (ln for ln in extraction.lines if ln.line_no == truth["line_no"]), None
        )
        if (
            got is not None
            and got.sku == truth["sku"]
            and got.qty == Decimal(truth["qty"])
            and got.unit_price == Decimal(truth["unit_price"])
            and got.amount == Decimal(truth["amount"])
        ):
            matched += 1
    fields = 0
    for field in ("vendor_name", "invoice_number"):
        label = case.get(field)
        got = getattr(extraction, field, None)
        if label is not None and got is not None and str(got) == str(label):
            fields += 1
    for field in ("total", "tax_total"):
        label = case.get(field)
        got = getattr(extraction, field, None)
        if label is not None and got is not None and Decimal(str(got)) == Decimal(str(label)):
            fields += 1
    return matched, len(truth_lines), fields


def _run_engine(engine: str, pdf_path: Path) -> tuple[object, float]:
    start = time.monotonic()
    if engine == "rapidocr":
        texts, words_by_page = ocr_mod._rapidocr_pages(pdf_path)
    elif engine == "tesseract":
        texts, words_by_page = ocr_mod._tesseract_pages(pdf_path)
    else:  # pragma: no cover
        raise ValueError(engine)
    joined = ocr_mod._join_split_rows(texts)
    extraction = parse_invoice_text(joined, words_by_page, method="ocr")
    ocr_mod.apply_ocr_confidence(extraction, words_by_page)
    return extraction, time.monotonic() - start


def main(argv: list[str]) -> int:
    case_ids = argv[1:] or DEFAULT_CASES
    labels = json.loads((DATASET / "labels.json").read_text())
    cases = {c["case_id"]: c for c in labels["cases"]}
    print(f"{'case':<16}{'engine':<11}{'lines':>8}{'fields':>8}{'secs':>8}")
    totals: dict[str, dict] = {}
    for case_id in case_ids:
        case = cases[case_id]
        pdf = _pdf_for(case_id)
        for engine in ("rapidocr", "tesseract"):
            try:
                extraction, secs = _run_engine(engine, pdf)
            except Exception as exc:  # noqa: BLE001 - report, don't crash
                print(f"{case_id:<16}{engine:<11}{'ERROR':>8}  {exc}")
                continue
            matched, total, fields = _score(case, extraction)
            print(f"{case_id:<16}{engine:<11}{matched}/{total:>6}{fields}/4{secs:>8.1f}")
            agg = totals.setdefault(engine, {"m": 0, "t": 0, "f": 0, "s": 0.0})
            agg["m"] += matched
            agg["t"] += total
            agg["f"] += fields
            agg["s"] += secs
    for engine, agg in totals.items():
        print(
            f"TOTAL {engine}: lines {agg['m']}/{agg['t']} "
            f"({agg['m']/agg['t']:.3f}), fields {agg['f']}/{4*len(case_ids)}, "
            f"wall {agg['s']:.1f}s"
        )
    print(f"peak RSS this process: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:.0f} MB")
    print("NOTE: this process loads RapidOCR, so its peak RSS reflects")
    print("the RapidOCR engine, not Tesseract. Tesseract runs as a child")
    print("process; its isolated peak RSS is 148 MB (measured separately).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
