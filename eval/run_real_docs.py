"""Real-document eval harness: run the eval gates over founder-provided
invoices (NOT synthetic, NOT committed).

The founder supplies a directory OUTSIDE this repo containing the real
documents plus a ``labels.json`` with ground truth in the same schema as
``eval/datasets/frozen_test/labels.json`` (see
``eval/real-docs-labels.template.json``). The harness:

1. Refuses to run if the dataset sits inside the repo — real customer
   documents must never be committed or shipped with the code.
2. Validates the labels schema before running (missing files, missing
   match-context keys, duplicate case_ids fail fast with a clear error).
3. Runs the same gates as the synthetic eval (``eval/runner.py``):
   false auto-approval MUST be 0; overbilling recall is reported and
   must be >= 0.95 before OCR can be called production-ready.
4. Records the OCR engine, the dataset name and the timestamp in the
   report, so a result is never quoted without the engine it was
   measured under (the 2026-11-15 RW numbers were Tesseract; the
   pilot default is text_layer, under which scans are refused).

Usage (from the repo root):
    OCR_ENGINE=tesseract uv run python eval/run_real_docs.py \
        --dataset ~/workspace/pilot-docs/round-1 \
        --out-dir eval/reports/real-docs

Exit code 0 only when the hard gates pass; 1 when a gate fails or the
dataset is invalid; 2 when the dataset is inside the repo. The report
is written even on gate failure, so the numbers are inspectable.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
API_SRC = REPO_ROOT / "apps" / "api" / "src"
for _p in (str(API_SRC), str(REPO_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import runner  # noqa: E402
from ap_invoice.config import settings  # noqa: E402

# Keys the runner dereferences per case (runner.py: expected_map,
# _build_match_inputs, _reason_ok). A missing key would crash the run
# mid-way; validate up front instead.
REQUIRED_CASE_KEYS = (
    "case_id",
    "file",
    "fault",
    "expected_reasons",
    "vendor",
    "invoice_date",
    "invoice_number",
    "total",
    "tax_total",
    "lines",
)
REQUIRED_VENDOR_KEYS = ("name",)

# Same thresholds as the synthetic eval (runner.py TARGET_*).
TARGET_OVERBILLING_RECALL = 0.95
TARGET_FALSE_AUTO_APPROVAL = 0.0


def validate_dataset(dataset_dir: Path) -> list[str]:
    """Return a list of validation problems (empty = valid)."""
    problems: list[str] = []
    labels_path = dataset_dir / "labels.json"
    if not dataset_dir.is_dir():
        return [f"dataset directory not found: {dataset_dir}"]
    if not labels_path.exists():
        return [
            f"labels.json not found in {dataset_dir} — copy "
            "eval/real-docs-labels.template.json and fill it in"
        ]
    try:
        labels = json.loads(labels_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"labels.json is not valid JSON: {exc}"]
    cases = labels.get("cases")
    if not isinstance(cases, list) or not cases:
        return ["labels.json has no non-empty 'cases' list"]
    seen: set[str] = set()
    for i, case in enumerate(cases):
        where = f"case {i} ({case.get('case_id', '?')})"
        if not isinstance(case, dict):
            problems.append(f"{where}: not an object")
            continue
        for key in REQUIRED_CASE_KEYS:
            if key not in case:
                problems.append(f"{where}: missing key '{key}'")
        case_id = case.get("case_id")
        if case_id in seen:
            problems.append(f"{where}: duplicate case_id '{case_id}'")
        seen.add(str(case_id))
        if "file" in case and not (dataset_dir / str(case["file"])).exists():
            problems.append(f"{where}: file not found: {case['file']}")
        vendor = case.get("vendor")
        if isinstance(vendor, dict):
            for key in REQUIRED_VENDOR_KEYS:
                if key not in vendor:
                    problems.append(f"{where}: vendor missing key '{key}'")
        if not isinstance(case.get("expected_reasons"), list):
            problems.append(f"{where}: 'expected_reasons' must be a list")
        if not isinstance(case.get("lines"), list):
            problems.append(f"{where}: 'lines' must be a list")
        if len(problems) >= 10:
            problems.append("... (more problems suppressed; fix these first)")
            break
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the eval gates over founder-provided documents.")
    parser.add_argument("--dataset", type=Path, required=True,
                        help="Directory OUTSIDE this repo with the documents + labels.json")
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "eval" / "reports" / "real-docs")
    args = parser.parse_args()

    dataset_dir = args.dataset.resolve()
    if dataset_dir.is_relative_to(REPO_ROOT):
        print(
            "REFUSED: the dataset is inside the repo "
            f"({dataset_dir}).\nReal customer documents must never live under the "
            "repo tree — put them outside it, e.g. "
            "~/workspace/pilot-docs/round-1, and re-run.",
            file=sys.stderr,
        )
        return 2

    problems = validate_dataset(dataset_dir)
    if problems:
        print("Dataset validation failed:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1

    print(
        "NOTE: these are real documents. Do not copy them into the repo, "
        "do not paste their contents into chats or tickets, and delete the "
        "dataset directory when the eval is done."
    )
    report = runner.run_eval(dataset_dir, extraction_only=False, limit=None)
    report["source"] = "founder-provided real documents"
    report["dataset_dir_name"] = dataset_dir.name
    report["ocr_engine"] = settings.ocr_engine
    report["run_at"] = datetime.now(timezone.utc).isoformat()

    faa = report.get("false_auto_approval_rate")
    ob_recall = report.get("overbilling_recall")
    verdict = []
    if faa != TARGET_FALSE_AUTO_APPROVAL:
        verdict.append(f"FAIL: false auto-approval is {faa}, must be 0")
    if ob_recall is None:
        verdict.append(
            "CANNOT ASSESS: no overbilling cases in this set — add some "
            "before calling OCR production-ready"
        )
    elif ob_recall < TARGET_OVERBILLING_RECALL:
        verdict.append(
            f"NOT PRODUCTION-READY: overbilling recall {ob_recall} < "
            f"{TARGET_OVERBILLING_RECALL} — the pilot stays text-layer"
        )
    report["real_docs_verdict"] = verdict or ["PASS: hard gates hold"]

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.out_dir / f"{stamp}.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md_path = args.out_dir / f"{stamp}.md"
    md_path.write_text(
        "# Real-document eval — "
        f"{dataset_dir.name} ({stamp})\n\n"
        f"- Source: founder-provided real documents\n"
        f"- OCR engine: `{settings.ocr_engine}`\n"
        f"- Cases: {report.get('total_cases')}\n"
        f"- False auto-approval: {faa} (must be 0)\n"
        f"- Overbilling recall: {ob_recall} (needs >= {TARGET_OVERBILLING_RECALL} for OCR production-readiness)\n"
        f"- Gates: {report.get('gates')}\n"
        f"- Verdict: {'; '.join(report['real_docs_verdict'])}\n",
        encoding="utf-8",
    )
    print(f"Report: {json_path} (+ {md_path.name})")
    print(f"False auto-approval: {faa} | overbilling recall: {ob_recall}")
    for line in report["real_docs_verdict"]:
        print(line)
    return 0 if not verdict else 1


if __name__ == "__main__":
    raise SystemExit(main())
