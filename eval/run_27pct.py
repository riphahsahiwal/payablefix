"""27% program: OCR evaluation-extension runner (P2).

Runs the 27pct synthetic set (``eval/generator_27pct.py``) through
RapidOCR and Tesseract via the app's own parse + deterministic match
path, one subprocess per (case, engine) for honest per-case latency
and peak RSS, then aggregates PER CATEGORY — never a single blended
accuracy number, so a strong layout cannot hide a weak one.

Also runs the failure probes (text-layer refusal, corrupt PDF,
PaddleOCR engine, oversized 600-DPI scan).

No database is touched: extraction + the pure matcher only, so this
does not need a test slot. The RapidOCR leg is slow (~10 s/page);
expect ~10 minutes for the full 34-case x 2-engine run.

Usage:
    uv run python eval/run_27pct.py [--dataset DIR] [--engines tesseract,rapidocr]
                                    [--limit N] [--out DIR]
Writes ``<out>/27pct-ocr-<YYYY-MM-DD>.md`` + ``.json``.
Exit code 1 when any hard gate fails (false auto-approval > 0).
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import tempfile
from datetime import date
from pathlib import Path

if __package__:
    from .scan_metrics import RAPID_BUDGET_MIB, accuracy_gaps, rapid_memory_gaps, scan_fields
else:
    from scan_metrics import RAPID_BUDGET_MIB, accuracy_gaps, rapid_memory_gaps, scan_fields

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET = REPO_ROOT / "eval" / "datasets" / "27pct_ocr"
DEFAULT_OUT = REPO_ROOT / "eval" / "reports" / "27pct"
WORKER = REPO_ROOT / "eval" / "_ocr_worker_27pct.py"
VENV_PY = REPO_ROOT / "apps" / "api" / ".venv" / "bin" / "python"
TIMEOUT_S = 300


def _cell_n_label(agg: dict[tuple[str, str], dict]) -> str:
    """Per-cell n for the report header, from the data that ran.

    N-07(3): the header used to hardcode '(n=2 per cell)' (copied
    template text) even when a run covered only variant-1 (n=1 per
    cell, as the RapidOCR run did). A run that mixes cell sizes says
    so instead of picking one number.
    """
    ns = {a["n"] for a in agg.values()}
    if len(ns) == 1:
        return f"(n={ns.pop()} per cell)"
    return f"(n varies per cell: {min(ns)}–{max(ns)})"


def _run_worker(env_extra: dict[str, str], args: list[str]) -> dict:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO_ROOT / "apps" / "api" / "src")
    env["TMPDIR"] = str(REPO_ROOT / "_tmp")
    env.update(env_extra)
    try:
        proc = subprocess.run(
            [str(VENV_PY), str(WORKER), *args],
            capture_output=True, text=True, timeout=TIMEOUT_S, env=env, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"error": f"TIMEOUT after {TIMEOUT_S}s", "secs": TIMEOUT_S}
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        return {"error": f"worker failed: {proc.stderr[-500:]}"}


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default=str(DEFAULT_DATASET))
    ap.add_argument("--engines", default="tesseract,rapidocr")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--cases", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--require-accuracy", action="store_true",
                    help="Require coverage, field, line, safety, overbilling and RapidOCR RSS targets")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--probes-only", action="store_true",
                    help="run only the failure probes (no cases); the "
                    "report carries cases: [] and is tagged -probes")
    args = ap.parse_args()
    if args.require_accuracy and (args.probes_only or args.cases or args.limit):
        ap.error("Accuracy checks require the complete scan set")
    dataset = Path(args.dataset)
    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    if not engines or len(set(engines)) != len(engines) or set(engines) - {"rapidocr", "tesseract"}:
        ap.error("Select one or both supported engines exactly once")
    labels = json.loads((dataset / "labels.json").read_text())
    cases = labels["cases"]
    if args.probes_only:
        cases = []
    if args.cases:
        wanted = set(args.cases.split(","))
        cases = [c for c in cases if c["case_id"] in wanted]
    if args.limit:
        cases = cases[: args.limit]
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    for case in cases:
        for engine in engines:
            r = _run_worker(
                {}, ["--dataset", str(dataset), "--case", case["case_id"],
                     "--engine", engine])
            r.setdefault("case_id", case["case_id"])
            r.setdefault("category", case["category"])
            r.setdefault("engine", engine)
            results.append(r)
            status = r.get("error") or (
                f"fields {r.get('fields_matched')}/{r.get('fields_total')} "
                f"lines {r.get('lines_matched')}/{r.get('lines_total')} "
                f"{r.get('outcome')} {r.get('secs')}s")
            print(f"{case['case_id']:<22}{engine:<11}{status}", flush=True)

    probes: list[dict] = []
    probes.append(_run_worker(
        {"OCR_ENGINE": "text_layer"},
        ["--dataset", str(dataset), "--mode", "probe_text_layer"]))
    probes.append(_run_worker(
        {"OCR_ENGINE": "paddleocr"},
        ["--dataset", str(dataset), "--mode", "probe_paddleocr"]))
    probes.append(_run_worker(
        {"OCR_ENGINE": "bogus-engine"},
        ["--dataset", str(dataset), "--mode", "probe_unknown_engine"]))
    for eng in engines:
        probes.append(_run_worker(
            {"OCR_ENGINE": eng},
            ["--dataset", str(dataset), "--mode", "probe_corrupt",
             "--engine", eng]))
        if eng == "rapidocr":
            probes.append(_run_worker(
                {"OCR_ENGINE": eng},
                ["--dataset", str(dataset), "--mode", "probe_reuse", "--engine", eng]))
    with tempfile.TemporaryDirectory(prefix="ocr-eval-") as tmp:
        fixture = ["--dataset", str(dataset), "--large-file", str(Path(tmp) / "large.pdf")]
        preparation = _run_worker({}, [*fixture, "--mode", "prepare_large"])
        if preparation.get("result") != "ready":
            probes.append({"mode": "prepare_large", "result": "error"})
        else:
            for eng in engines:
                probes.append(_run_worker(
                    {"OCR_ENGINE": eng},
                    [*fixture, "--mode", "probe_large", "--engine", eng]))
    for p in probes:
        eng_note = f" [{p['engine']}]" if p.get("engine") else ""
        outcome = p.get("result") or f"WORKER-ERROR: {p.get('error', '')[:120]}"
        print(f"PROBE {p.get('mode')}{eng_note}: {outcome} "
              f"{p.get('message', '')[:120]} {p.get('secs', '')}s", flush=True)

    # ---- aggregation, per category per engine -------------------------
    agg: dict[tuple[str, str], dict] = {}
    for r in results:
        key = (r["category"], r["engine"])
        a = agg.setdefault(key, {
            "n": 0, "fields_m": 0, "fields_t": 0, "lines_m": 0, "lines_t": 0, "lines_d": 0,
            "errors": 0, "false_approvals": 0, "false_exceptions": 0,
            "faulty_n": 0, "clean_n": 0, "secs": [], "rss": [],
            "missed_reasons": {}, "spurious_reasons": {},
        })
        a["n"] += 1
        if r.get("error"):
            a["errors"] += 1
            continue
        a["fields_m"] += r["fields_matched"]
        a["fields_t"] += r["fields_total"]
        a["lines_m"] += r["lines_matched"]
        a["lines_t"] += r["lines_total"]
        a["lines_d"] += r["lines_detected"]
        if r.get("secs") is not None:
            a["secs"].append(r["secs"])
        if r.get("peak_rss_mb") is not None:
            a["rss"].append(r["peak_rss_mb"])
        if r["faulty"]:
            a["faulty_n"] += 1
            if r["outcome"] == "clear":
                a["false_approvals"] += 1
            for reason in set(r["expected"]) - set(r["predicted"]):
                a["missed_reasons"][reason] = a["missed_reasons"].get(reason, 0) + 1
        else:
            a["clean_n"] += 1
            if r["outcome"] == "exception":
                a["false_exceptions"] += 1
        for reason in set(r["predicted"]) - set(r["expected"]):
            if reason.startswith("ERROR"):
                continue
            a["spurious_reasons"][reason] = a["spurious_reasons"].get(reason, 0) + 1

    total_false_approvals = sum(a["false_approvals"] for a in agg.values())
    stamp = date.today().isoformat()
    suffix = f"-{args.tag}" if args.tag else ""
    if args.probes_only:
        suffix += "-probes"
    memory_gaps = rapid_memory_gaps(
        [r for r in results if r["engine"] == "rapidocr"], probes
    ) if "rapidocr" in engines and cases else []
    payload = {
        "rapidocr_budget_mib": RAPID_BUDGET_MIB,
        "rapidocr_memory_gaps": memory_gaps,
        "fixture_preparation": preparation,
        "dataset": labels["dataset_version"], "seed": labels["seed"],
        "case_count": len(cases), "engines": engines,
        "total_false_auto_approvals": total_false_approvals,
        "accuracy_gaps": {
            eng: accuracy_gaps(cases, [row for row in results if row["engine"] == eng])
            for eng in engines
        },
        "prd_fields": {
            eng: scan_fields(cases, [row for row in results if row["engine"] == eng])
            for eng in engines
        },
        "per_category": {
            f"{cat}|{eng}": {
                **{k: v for k, v in a.items() if k not in ("secs", "rss")},
                "field_recall": round(a["fields_m"] / a["fields_t"], 4) if a["fields_t"] else 0.0,
                "line_recall": round(a["lines_m"] / a["lines_t"], 4) if a["lines_t"] else 0.0,
                "line_precision": round(a["lines_m"] / a["lines_d"], 4) if a["lines_d"] else 0.0,
                "secs_mean": round(statistics.mean(a["secs"]), 2) if a["secs"] else None,
                "secs_p95": round(_p95(a["secs"]), 2) if a["secs"] else None,
                "secs_max": round(max(a["secs"]), 2) if a["secs"] else None,
                "rss_max_mb": max(a["rss"]) if a["rss"] else None,
            }
            for (cat, eng), a in sorted(agg.items())
        },
        "probes": probes,
        "cases": results,
    }
    (out_dir / f"27pct-ocr-{stamp}{suffix}.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")

    lines = [f"# OCR eval extension — 27% program ({stamp}{suffix})", "",
             (f"Dataset `{labels['dataset_version']}`, seed {labels['seed']}, "
             f"{len(cases)} scanned synthetic cases, engines: {', '.join(engines)}."),
             "Probes-only re-run: no cases were run here; the full case "
             "results live in the companion report with the same tag."
             if args.probes_only else
             f"Per-category results {_cell_n_label(agg)}. A blended accuracy is "
             "deliberately NOT reported: one strong layout must not hide "
             "a weak one.", "",
             ("| Category | Engine | n | Field recall | Line recall | Line precision | False approvals "
             "| False exceptions | Errors | Mean s | p95 s | Max RSS MB |"),
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (cat, eng), a in sorted(agg.items()):
        fr = a["fields_m"] / a["fields_t"] if a["fields_t"] else 0
        lr = a["lines_m"] / a["lines_t"] if a["lines_t"] else 0
        lp = a["lines_m"] / a["lines_d"] if a["lines_d"] else 0
        mean_s = f"{statistics.mean(a['secs']):.1f}" if a["secs"] else "—"
        p95_s = f"{_p95(a['secs']):.1f}" if a["secs"] else "—"
        rss = str(max(a["rss"])) if a["rss"] else "—"
        lines.append(
            f"| {cat} | {eng} | {a['n']} | {fr:.3f} | {lr:.3f} | {lp:.3f} | "
            f"{a['false_approvals']}/{a['faulty_n']} | "
            f"{a['false_exceptions']}/{a['clean_n']} | {a['errors']} | "
            f"{mean_s} | {p95_s} | {rss} |")
    if cases:
        lines.extend(["", "## Field F1 by engine", ""])
        for eng, metrics in payload["prd_fields"].items():
            detail = ", ".join(f"{k}={v['f1']}" for k, v in metrics.items())
            print(f"Scan field F1 {eng} {detail}")
            lines.append(f"* {eng} {detail}")
            gaps = payload["accuracy_gaps"][eng]
            lines.append(f"* {eng} targets " + ("unmet — " + ", ".join(gaps) if gaps else "passed"))
    if "rapidocr" in engines and cases:
        memory = f"RapidOCR peak RSS limit {RAPID_BUDGET_MIB} MiB " + (
            "unmet " + ", ".join(memory_gaps) if memory_gaps else "PASS")
        print(memory)
        lines.extend(["", memory])
    lines += ["",
              (f"**Hard gate — false auto-approvals: {total_false_approvals} "
              "(must be 0).**"),
              "", "## Failure probes", ""]
    for p in probes:
        engine_note = f" [{p['engine']}]" if p.get("engine") else ""
        outcome = p.get("result") or f"WORKER-ERROR: {p.get('error', '')[:200]}"
        lines.append(f"- `{p.get('mode')}`{engine_note}: **{outcome}**"
                     f"{' — ' + str(p.get('message', ''))[:200] if p.get('message') else ''}"
                     f"{' — ' + str(p.get('secs')) + 's' if p.get('secs') is not None else ''}"
                     f"{' — ' + str(p['peak_rss_mb']) + ' MiB' if 'peak_rss_mb' in p else ''}")
    (out_dir / f"27pct-ocr-{stamp}{suffix}.md").write_text("\n".join(lines) + "\n",
                                                   encoding="utf-8")
    print(f"wrote {out_dir}/27pct-ocr-{stamp}{suffix}.md + .json")
    print(f"HARD GATE false auto-approvals: {total_false_approvals}")
    broken = [r["case_id"] for r in results
              if r.get("outcome") == "match-error" or (r.get("error") and
                  not str(r["error"]).startswith("ExtractionError:"))]
    for engine in engines:
        rows = [r for r in results if r["engine"] == engine]
        if not args.probes_only:
            gaps = payload["accuracy_gaps"][engine]
            print(f"Scan targets {engine} " + ("unmet " + ", ".join(gaps) if gaps else "PASS"))
            if args.require_accuracy and gaps:
                broken.append(f"{engine} missed targets {', '.join(gaps)}")
        scored = [r for r in rows if r.get("outcome") in ("clear","exception")]
        fields = sum(r["fields_matched"] for r in scored)
        lines_read = sum(r["lines_matched"] for r in scored)
        lines_detected = sum(r["lines_detected"] for r in scored)
        expected_lines = sum(len(c["lines"]) for c in cases)
        by_id = {r["case_id"]:r for r in scored}
        over = [c["case_id"] for c in cases if "PRICE_ABOVE_CONTRACT" in c["expected_reasons"]]
        detected = sum("PRICE_ABOVE_CONTRACT" in by_id.get(k,{}).get("predicted",[]) for k in over)
        clean = [c for c in cases if not c["expected_reasons"]]
        extra = sum(by_id.get(c["case_id"],{}).get("outcome") != "clear" for c in clean)
        peak = max((r.get("peak_rss_mb") or 0 for r in rows), default=0)
        print(f"Scan summary {engine} scored={len(scored)}/{len(rows)} "
              f"fields={fields}/{len(cases)*len(scored[0]['field_detail']) if scored else 0} "
              f"lines={lines_read}/{expected_lines} detected_lines={lines_detected} "
              f"contract={detected}/{len(over)} "
              f"clean reviews={extra}/{len(clean)} peak={peak}MB "
              f"p95={_p95([r['secs'] for r in scored]):.2f}s")
        if not scored and not args.probes_only:
            broken.append(f"{engine} returned no scored scans")
    if args.require_accuracy and memory_gaps:
        broken.append("RapidOCR peak RSS missing or over limit")
    broken.extend(p.get("mode","worker failure") for p in probes
                  if p.get("result") not in ({"ok"} if p.get("mode") in ("probe_large", "probe_reuse")
                                            else {"fail-safe"}))
    if broken:
        print("Incomplete evaluation:", broken)
    return 1 if total_false_approvals or broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
