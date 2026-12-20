"""One-case OCR worker for the 27% eval (spawned per case by run_27pct.py).

Isolating each (case, engine) in its own process gives an honest
per-case peak RSS (RapidOCR runs in-process and Tesseract runs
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
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
API_SRC = REPO_ROOT / "apps" / "api" / "src"
for _p in (str(API_SRC), str(REPO_ROOT / "eval"), str(REPO_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import runner as eval_runner
from ap_invoice.extraction import ocr as ocr_mod
from ap_invoice.extraction._parse import parse_invoice_text
from ap_invoice.extraction.errors import ExtractionError
from scan_metrics import FIELDS, line_score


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


def _peak_rss_mb() -> float:
    """Linux ru_maxrss is in KiB. Round upward so the gate never rounds down."""
    import math
    self_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    child_mb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
    return math.ceil(max(self_mb, child_mb) * 10) / 10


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
    lines_matched, lines_total, lines_detected = line_score(case["lines"], extraction.lines)
    outcome, predicted = None, []
    try:
        from ap_invoice.domain import matching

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
        "lines_detected": lines_detected,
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


def _probe(mode: str, dataset: Path, engine: str = "tesseract",
           large_file: Path | None = None) -> dict:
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
    if mode == "probe_reuse":
        # Exercise repeated page renders and model reuse in a single process.
        multi, _ = _probe_large_doc(dataset)
        start = time.monotonic()
        for path in (multi, probe_pdf, multi):
            extraction, _ = _run_engine(engine, path)
            if not extraction.lines:
                return {"mode": mode, "engine": engine, "result": "no-lines"}
        return {"mode": mode, "engine": engine, "result": "ok",
                "secs": round(time.monotonic() - start, 2), "peak_rss_mb": _peak_rss_mb()}
    if mode == "prepare_large" or (mode == "probe_large" and large_file is None):
        # The runner generates the 600 DPI fixture in its own process. Its
        # RGB buffers must not be attributed to either OCR engine.
        import generator_27pct as gen27

        _probe_scan, probe_text = _probe_large_doc(dataset)
        if large_file is None:
            large_file = dataset / "_probe_large" / "large.pdf"
            large_file.parent.mkdir(exist_ok=True)
        import random as _random

        gen27._rasterise_to_scan(probe_text, large_file, 600, "none",
                                  _random.Random(1))
        if mode == "prepare_large":
            return {"mode": mode, "result": "ready", "peak_rss_mb": _peak_rss_mb()}
    if mode == "probe_large":
        extraction, secs = _run_engine(engine, large_file)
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
    ap.add_argument("--large-file", type=Path)
    args = ap.parse_args()
    dataset = Path(args.dataset)
    if args.mode == "case":
        result = run_case(dataset, args.case, args.engine)
    else:
        result = _probe(args.mode, dataset, args.engine, args.large_file)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
