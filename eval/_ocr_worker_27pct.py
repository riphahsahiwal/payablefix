"""One-case OCR worker for the 27% eval (spawned per case by run_27pct.py).

Isolating each (case, engine) in its own process gives an honest
per-case peak RSS (RapidOCR loads ~650 MB in-process; Tesseract runs
as a child — ``RUSAGE_CHILDREN`` captures it) and bounds a hung
engine with the runner's subprocess timeout instead of wedging the
whole run. It also touches no database: extraction + the pure
deterministic matcher only.

Usage:
    PYTHONPATH=apps/api/src python eval/_ocr_worker_27pct.py \
        --dataset eval/datasets/27pct_ocr --case layout_standard-1 \
        --engine tesseract
    ... --mode probe_text_layer | probe_corrupt | probe_paddleocr \
        | probe_unknown_engine | probe_large (probe modes ignore --case;
        probe_large and probe_corrupt respect --engine)
Prints one JSON object to stdout.
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from decimal import Decimal
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
API_SRC = REPO_ROOT / "apps" / "api" / "src"
for _p in (str(API_SRC), str(REPO_ROOT / "eval"), str(REPO_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import runner as eval_runner  # noqa: E402
from scan_metrics import FIELDS  # noqa: E402
from ap_invoice.extraction import ocr as ocr_mod  # noqa: E402
from ap_invoice.extraction._parse import parse_invoice_text  # noqa: E402
from ap_invoice.extraction.errors import ExtractionError  # noqa: E402


def _run_engine(engine: str, pdf_path: Path):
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


def _score_lines(case: dict, extraction) -> tuple[int, int]:
    matched = 0
    for truth in case["lines"]:
        got = next(
            (ln for ln in extraction.lines if ln.line_no == truth["line_no"]),
            None,
        )
        if (
            got is not None
            and got.sku == truth["sku"]
            and got.qty == Decimal(truth["qty"])
            and got.unit_price == Decimal(truth["unit_price"])
            and got.amount == Decimal(truth["amount"])
        ):
            matched += 1
    return matched, len(case["lines"])


def _peak_rss_mb() -> float:
    self_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    child_mb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
    return round(max(self_mb, child_mb), 1)


def run_case(dataset: Path, case_id: str, engine: str) -> dict:
    labels = json.loads((dataset / "labels.json").read_text())
    case = next(c for c in labels["cases"] if c["case_id"] == case_id)
    pdf = dataset / case["file"]
    try:
        extraction, secs = _run_engine(engine, pdf)
    except Exception as exc:  # noqa: BLE001 - report, don't crash the run
        return {
            "case_id": case_id, "category": case["category"], "engine": engine,
            "error": f"{type(exc).__name__}: {exc}", "secs": None,
            "peak_rss_mb": _peak_rss_mb(),
        }
    fields = {
        f: eval_runner._field_matches(f, case, extraction)
        for f in eval_runner.FIELD_NAMES
    }
    lines_matched, lines_total = _score_lines(case, extraction)
    outcome, predicted = None, []
    try:
        import ap_invoice.domain.matching as matching

        inputs = eval_runner._build_match_inputs(matching, case, extraction, [])
        result = matching.match_invoice(**inputs)
        outcome = result.outcome
        predicted = sorted({f.reason_code for f in result.findings})
    except Exception as exc:  # noqa: BLE001
        outcome, predicted = "match-error", [f"ERROR:{exc}"]
    return {
        "case_id": case_id, "category": case["category"], "engine": engine,
        "faulty": bool(case["expected_reasons"]),
        "expected": sorted(case["expected_reasons"]),
        "fields_matched": sum(fields.values()), "fields_total": len(fields),
        "field_detail": fields,
        "present": [key for key, attr in FIELDS.items() if getattr(extraction, attr) is not None],
        "lines_matched": lines_matched, "lines_total": lines_total,
        "outcome": outcome, "predicted": predicted,
        "secs": round(secs, 2), "peak_rss_mb": _peak_rss_mb(),
    }


def _probe_doc(dataset: Path) -> Path:
    """Probe document for the refusal probes (never hardcoded to one set).

    The first case's scan — any image-only PDF works: the probes only
    need a document with no text layer.
    """
    labels = json.loads((dataset / "labels.json").read_text())
    return dataset / labels["cases"][0]["file"]


def _probe_large_doc(dataset: Path) -> tuple[Path, Path]:
    """Probe document for the oversized-scan ceiling probe.

    The case with the most lines (the heaviest render), skipping
    rotated cases — a 600-DPI rotated page is a timeout risk, not a
    ceiling measurement. On the 27pct set this is multipage-1 (12
    lines, as before); on the 24pct set it is a 3-line case.
    Returns (scan_pdf, text_pdf).
    """
    labels = json.loads((dataset / "labels.json").read_text())
    candidates = [
        c for c in labels["cases"]
        if "rotate" not in c["case_id"] and (dataset / "_text" / c["file"]).exists()
    ] or labels["cases"]
    case = max(candidates, key=lambda c: len(c["lines"]))
    return dataset / case["file"], dataset / "_text" / case["file"]


def _probe(mode: str, dataset: Path, engine: str = "tesseract") -> dict:
    """Failure-path probes: the safe behaviour is a clean refusal."""
    from ap_invoice.extraction.pdf import extract_invoice_pdf

    probe_pdf = _probe_doc(dataset)

    if mode == "probe_text_layer":
        # OCR disabled: a scan must fail cleanly into manual entry.
        try:
            extract_invoice_pdf(probe_pdf)
            return {"mode": mode, "result": "UNEXPECTED_SUCCESS"}
        except ExtractionError as exc:
            return {"mode": mode, "result": "fail-safe", "message": str(exc)}
        except Exception as exc:  # noqa: BLE001
            return {"mode": mode, "result": "WRONG_ERROR",
                    "message": f"{type(exc).__name__}: {exc}"}
    if mode == "probe_corrupt":
        import tempfile

        raw = probe_pdf.read_bytes()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
            tf.write(raw[: len(raw) // 2])
            tmp = Path(tf.name)
        start = time.monotonic()
        try:
            extract_invoice_pdf(tmp)
            return {"mode": mode, "engine": engine, "result": "UNEXPECTED_SUCCESS",
                    "secs": round(time.monotonic() - start, 2)}
        except ExtractionError as exc:
            return {"mode": mode, "engine": engine, "result": "fail-safe",
                    "message": f"{type(exc).__name__}: {exc}",
                    "secs": round(time.monotonic() - start, 2)}
        except Exception as exc:  # noqa: BLE001
            return {"mode": mode, "engine": engine, "result": "WRONG_ERROR",
                    "message": type(exc).__name__}
        finally:
            tmp.unlink(missing_ok=True)
    if mode == "probe_paddleocr":
        try:
            extract_invoice_pdf(probe_pdf)
            return {"mode": mode, "result": "UNEXPECTED_SUCCESS"}
        except ExtractionError as exc:
            return {"mode": mode, "result": "fail-safe", "message": str(exc)}
        except Exception as exc:  # noqa: BLE001
            return {"mode": mode, "result": "WRONG_ERROR",
                    "message": f"{type(exc).__name__}: {exc}"}
    if mode == "probe_unknown_engine":
        # An unrecognised OCR_ENGINE value must fail cleanly with
        # ExtractionError, never crash the upload path or fall through
        # to a guessed engine.
        try:
            extract_invoice_pdf(probe_pdf)
            return {"mode": mode, "result": "UNEXPECTED_SUCCESS"}
        except ExtractionError as exc:
            return {"mode": mode, "result": "fail-safe", "message": str(exc)}
        except Exception as exc:  # noqa: BLE001
            return {"mode": mode, "result": "WRONG_ERROR",
                    "message": f"{type(exc).__name__}: {exc}"}
    if mode == "probe_large":
        # One case rasterised at 600 DPI: latency + memory ceiling
        # for an oversized scan (engine from --engine, not hardcoded:
        # the Tesseract-only probe never measured RapidOCR).
        import generator_27pct as gen27

        _probe_scan, probe_text = _probe_large_doc(dataset)
        tmpdir = dataset / "_probe_large"
        tmpdir.mkdir(exist_ok=True)
        out_pdf = tmpdir / "large.pdf"
        import random as _random

        gen27._rasterise_to_scan(probe_text, out_pdf, 600, "none",
                                  _random.Random(1))
        extraction, secs = _run_engine(engine, out_pdf)
        return {"mode": mode, "engine": engine, "result": "ok",
                "secs": round(secs, 2),
                "peak_rss_mb": _peak_rss_mb(),
                "pages": len(extraction.raw_text.split("\f")) if extraction.raw_text else 0}
    raise ValueError(mode)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--case", default="")
    ap.add_argument("--engine", default="tesseract")
    ap.add_argument("--mode", default="case")
    args = ap.parse_args()
    dataset = Path(args.dataset)
    if args.mode == "case":
        result = run_case(dataset, args.case, args.engine)
    else:
        result = _probe(args.mode, dataset, args.engine)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
