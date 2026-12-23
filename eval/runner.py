"""Eval runner: extraction + deterministic match over the frozen set.

Runs ``ap_invoice.extraction`` and (when present)
``ap_invoice.domain.matching`` over ``eval/datasets/frozen_test`` and
computes the PRD §3 benchmark metrics: field-level F1, line-item
accuracy, per-reason precision/recall, duplicate recall, overbilling
recall, and the **false auto-approval rate (hard gate: must be 0)**.

The match engine is imported lazily: if the backend agent has not
written ``ap_invoice.domain.matching`` yet, the run continues in
extraction-only mode and match-dependent metrics are reported as
BLOCKED (never as passing).

Usage:
    uv run python eval/runner.py [--dataset DIR] [--extraction-only]
                                 [--limit N] [--out-dir DIR]
    make eval

Writes ``eval/reports/<YYYY-MM-DD>.md`` + ``.json``. Exit code 1 when
any gate fails in full mode; 0 in extraction-only mode (with BLOCKED
clearly reported).
"""

from __future__ import annotations

import argparse
import importlib
import json
import re
import sys
from datetime import date
from time import perf_counter
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID

REPO_ROOT = Path(__file__).resolve().parent.parent
API_SRC = REPO_ROOT / "apps" / "api" / "src"
for _p in (str(API_SRC), str(REPO_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from ap_invoice.config import settings
from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.pdf import extract_invoice_pdf
from ap_invoice.extraction.schemas import InvoiceExtraction

DEFAULT_DATASET = REPO_ROOT / "eval" / "datasets" / "frozen_test"
DEFAULT_OUT = REPO_ROOT / "eval" / "reports"

# PRD §3 targets.
TARGET_FIELD_F1 = 0.95
TARGET_LINE_ACCURACY = 0.90
TARGET_DUPLICATE_RECALL = 0.98
TARGET_OVERBILLING_RECALL = 0.95
TARGET_FALSE_AUTO_APPROVAL = 0.0

FIELD_NAMES = ("vendor", "date", "number", "total", "tax", "subtotal", "currency", "po_number")


# ---------------------------------------------------------------------------
# Pure metric helpers (unit-tested)
# ---------------------------------------------------------------------------


def _ocr_engine_label() -> str:
    """The OCR engine the extraction code actually used for this run.

    Reads ``settings.ocr_engine`` at call time (monkeypatchable in
    tests). ``""`` and ``"none"`` both mean text-layer-only extraction
    (``extraction/pdf.py`` treats them the same as ``"text_layer"``),
    so the report says ``"text_layer"`` instead of recording a blank
    or a value that performed no OCR.
    """
    engine = settings.ocr_engine.strip().lower()
    return "text_layer" if engine in ("", "none") else engine


def prf1(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    """Precision/recall/F1 from counts (0.0 when undefined)."""
    precision = tp / (tp + fp) if tp + fp > 0 else 0.0
    recall = tp / (tp + fn) if tp + fn > 0 else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0
        else 0.0
    )
    return precision, recall, f1


def false_auto_approval_rate(faulty_outcomes: list[str]) -> float:
    """Share of faulty invoices the engine cleared (must be 0)."""
    if not faulty_outcomes:
        return 0.0
    cleared = sum(1 for outcome in faulty_outcomes if outcome == "clear")
    return cleared / len(faulty_outcomes)


def per_reason_metrics(
    expected_sets: list[set[str]], predicted_sets: list[set[str]]
) -> dict[str, dict[str, float]]:
    """Per-reason precision/recall/F1 from expected vs predicted sets."""
    codes = sorted(set().union(*expected_sets, *predicted_sets)) if expected_sets or predicted_sets else []
    metrics: dict[str, dict[str, float]] = {}
    for code in codes:
        tp = sum(1 for e, p in zip(expected_sets, predicted_sets) if code in e and code in p)
        fp = sum(1 for e, p in zip(expected_sets, predicted_sets) if code not in e and code in p)
        fn = sum(1 for e, p in zip(expected_sets, predicted_sets) if code in e and code not in p)
        precision, recall, f1 = prf1(tp, fp, fn)
        metrics[code] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
    return metrics


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


def _load_matching() -> Any | None:
    try:
        return importlib.import_module("ap_invoice.domain.matching")
    except ImportError:
        return None


def _dec(value: str | None) -> Decimal:
    return Decimal(value) if value is not None else Decimal(0)


def _build_match_inputs(
    matching: Any, case: dict[str, Any], extraction: InvoiceExtraction,
    earlier_cases: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build match-engine inputs from extraction + label match context."""
    vendor_id = case["vendor"]["id"]
    lines = [
        matching.InvoiceLineInput(
            line_no=ln.line_no,
            sku=ln.sku or "",
            description=ln.description,
            qty=ln.qty,
            unit_price=ln.unit_price,
            amount=ln.amount,
            tax_rate=ln.tax_rate,
        )
        for ln in extraction.lines
    ]
    invoice = matching.InvoiceInput(
        vendor_id=UUID(vendor_id) if vendor_id else None,
        invoice_number=extraction.invoice_number or "",
        invoice_date=extraction.invoice_date,
        currency=extraction.currency,
        subtotal=extraction.subtotal,
        tax_total=extraction.tax_total,
        total=extraction.total,
        lines=lines,
        field_confidence=dict(extraction.field_confidence),
        # FR-06/FR-33: the extraction flags travel into the match, so
        # the eval exercises the same multi-tax / repaired-PO paths
        # the service uses.
        multi_tax=bool(getattr(extraction, "multi_tax", False)),
        po_number_repaired=bool(getattr(extraction, "po_number_repaired", False)),
    )
    po = None
    po_line_no_by_id: dict[str, int] = {}
    # Production-faithful PO lookup: the PO is found by the EXTRACTED
    # po_number, not the label. A document whose PO line is missing or
    # misread (P0-...) has no PO to match against → PO_NOT_FOUND, the
    # same as the live service. v1 cases extract the number correctly,
    # so v1 results are unchanged.
    if case["po"] is not None and extraction.po_number == case["po"]["po_number"]:
        po_label = case["po"]
        po_lines = [
            matching.POLineInput(
                id=UUID(pl["id"]),
                line_no=pl["line_no"],
                sku=pl["sku"],
                qty=_dec(pl["qty"]),
                unit_price=_dec(pl["unit_price"]),
                tax_rate=_dec(pl["tax_rate"]),
            )
            for pl in po_label["lines"]
        ]
        po_line_no_by_id = {
            pl["id"]: pl["line_no"] for pl in po_label["lines"]
        }
        po = matching.POInput(
            id=UUID(po_label["id"]),
            po_number=po_label["po_number"],
            vendor_id=UUID(po_label["vendor_id"]),
            currency=po_label["currency"],
            status=po_label["status"],
            lines=po_lines,
        )
    grns = [
        matching.GRNInput(
            po_id=UUID(grn["po_id"]),
            lines=[
                matching.GRNLineInput(
                    po_line_id=UUID(gl["po_line_id"]),
                    po_line_no=po_line_no_by_id.get(gl["po_line_id"]),
                    qty_received=_dec(gl["qty_received"]),
                )
                for gl in grn["lines"]
            ],
        )
        for grn in case["grns"]
    ]
    contract_prices = [
        matching.ContractPriceInput(
            sku=cp["sku"],
            agreed_unit_price=_dec(cp["agreed_unit_price"]),
            valid_from=date.fromisoformat(cp["valid_from"]),
            valid_to=date.fromisoformat(cp["valid_to"]),
            clause_ref=cp["clause_ref"],
            contract_no=cp["contract_no"],
        )
        for cp in case["contract_prices"]
    ]
    # Duplicate candidates: only cases that come *earlier* in the set
    # (they are the "already uploaded" invoices in production).
    duplicates = [
        {
            "invoice_id": other["case_id"],
            "vendor_id": other["vendor"]["id"],
            "invoice_number": other["invoice_number"],
            "total": other["total"],
            "invoice_date": other["invoice_date"],
        }
        for other in earlier_cases
        if other["vendor"]["id"] == vendor_id
        and Decimal(other["total"]) == extraction.total
        and matching.duplicate_number(
            invoice.invoice_number, other["invoice_number"], invoice.invoice_date,
            date.fromisoformat(other["invoice_date"]), invoice.currency, other.get("currency"),
        )
    ]
    return {
        "invoice": invoice,
        "po": po,
        "grns": grns,
        "contract_prices": contract_prices,
        "duplicate_candidates": duplicates,
        "tolerances": matching.Tolerances(),
    }


def _field_matches(field: str, case: dict[str, Any], extraction: InvoiceExtraction) -> bool:
    if field == "vendor":
        name = extraction.vendor_name
        truth = str(case["vendor"]["name"])
        # Alphanumeric-only: OCR merges word spacing ("AlphaSteelLtd")
        # and drops punctuation ("TechSupplyPvt) Ltd" lost the "(").
        squish = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
        return name is not None and squish(name) == squish(truth)
    if field == "date":
        inv_date = extraction.invoice_date
        return inv_date is not None and inv_date.isoformat() == str(case["invoice_date"])
    if field == "number":
        return extraction.invoice_number == str(case["invoice_number"])
    if field == "total":
        total = extraction.total
        want = case["total"]
        # None == None matches: a deliberately omitted field (RW
        # missing-fields variant) is correctly extracted as absent.
        if total is None or want is None:
            return total is None and want is None
        return total == Decimal(want)
    if field == "tax":
        tax = extraction.tax_total
        want = case["tax_total"]
        if tax is None or want is None:
            return tax is None and want is None
        return tax == Decimal(want)
    if field == "subtotal":
        # Same None==None rule as total/tax: a deliberately omitted
        # field (RW missing-fields variant) is correctly absent.
        subtotal = extraction.subtotal
        want = case.get("subtotal")
        if subtotal is None or want is None:
            return subtotal is None and want is None
        return subtotal == Decimal(want)
    if field == "currency":
        currency = extraction.currency
        want = case.get("currency")
        if currency is None or want is None:
            return currency is None and want is None
        return currency == str(want)
    if field == "po_number":
        # EXACT match, no normalization HERE: the scorer must keep
        # measuring the raw extraction, so it never hides a misread.
        # The 'P0-' → 'PO-' repair lives in the parser instead
        # (_parse._repair_ocr_po_number, OCR path only, evidence:
        # RW RapidOCR eval 2026-11-22, 15/15 misses one confusion);
        # if that guard ever regresses, this exact comparison is
        # what catches it.
        po_number = extraction.po_number
        want = case.get("po_number")
        if po_number is None or want is None:
            return po_number is None and want is None
        return po_number == str(want)
    return False


def run_eval(
    dataset_dir: Path, extraction_only: bool, limit: int | None
) -> dict[str, Any]:
    """Run the eval; returns the full metrics dict (JSON-serialisable)."""
    labels_path = dataset_dir / "labels.json"
    if not labels_path.exists():
        raise FileNotFoundError(
            f"frozen dataset not found at {dataset_dir} — run "
            "`uv run python eval/generator.py` first"
        )
    labels = json.loads(labels_path.read_text(encoding="utf-8"))
    cases: list[dict[str, Any]] = labels["cases"]
    if limit:
        cases = cases[:limit]

    matching = None if extraction_only else _load_matching()
    match_blocked = matching is None and not extraction_only

    field_counts: dict[str, dict[str, int]] = {
        f: {"tp": 0, "fp": 0, "fn": 0} for f in FIELD_NAMES
    }
    line_matched = 0
    line_total = 0
    expected_sets: list[set[str]] = []
    predicted_sets: list[set[str]] = []
    faulty_outcomes: list[str] = []
    clean_outcomes: list[str] = []
    extraction_failures: list[str] = []
    failures: list[dict[str, Any]] = []
    # Real-world mode: any case carrying a "variant" key. RW gates are
    # narrower than v1 (false auto-approval is the hard gate; OCR field
    # accuracy is measured, not gated) — see the gates block below.
    rw_mode = any("variant" in c for c in cases)
    variant_stats: dict[str, dict[str, int]] = {}
    review_outcomes: list[str] = []
    unexpected_extraction_failures: list[str] = []

    def _reason_ok(case: dict[str, Any], predicted: set[str]) -> bool:
        """Does the predicted reason set satisfy this case's policy?"""
        expected = set(case["expected_reasons"])
        if case.get("reason_policy", "exact") == "ocr-tolerant":
            if not expected:
                # Clean scan: clear, review-only, or a lookup failure the
                # misread caused. PO_NOT_FOUND / VENDOR_UNKNOWN are
                # legitimate fail-safes here — OCR reads "PO-" as "P0-"
                # (verified on scan-013/016, scan-poor-027), and the
                # engine correctly refuses to guess which PO. Fuzzy PO
                # matching would risk matching the WRONG PO (a money
                # risk). The 'P0-YYYY-NNNN' misread itself is repaired
                # in the parser (_parse._repair_ocr_po_number, OCR path
                # only); PO_NOT_FOUND stays tolerated for misreads that
                # escape that narrow guard (e.g. a misread label).
                # Spurious fault reasons (price/tax/total/qty/duplicate)
                # still fail.
                return predicted <= {
                    "LOW_CONFIDENCE_FIELD",
                    "PO_NOT_FOUND",
                    "VENDOR_UNKNOWN",
                }
            # Faulty scan: the engine must flag the fault, uncertainty,
            # or a lookup failure the misread caused — never a clear.
            flagged = {"LOW_CONFIDENCE_FIELD", "PO_NOT_FOUND", "VENDOR_UNKNOWN"}
            return bool(predicted & (expected | flagged))
        return predicted == expected

    latencies_ms: list[float] = []
    for idx, case in enumerate(cases):
        started = perf_counter()
        earlier = cases[:idx]
        variant = case.get("variant", "standard")
        stats = variant_stats.setdefault(
            variant, {"n": 0, "clear": 0, "exception": 0, "review": 0,
                      "false_clear": 0, "extraction_failure": 0}
        )
        stats["n"] += 1
        try:
            extraction = extract_invoice_pdf(dataset_dir / case["file"])
        except ExtractionError as exc:
            stats["extraction_failure"] += 1
            if case.get("allow_extraction_failure"):
                # Fail-safe outcome (e.g. rotated document): the system
                # refused to guess. Recorded, not counted as a failure.
                extraction_failures.append(case["case_id"])
                expected_sets.append(set(case["expected_reasons"]))
                predicted_sets.append(set())
                if case["fault"] != "clean":
                    faulty_outcomes.append("not-evaluated")
                else:
                    clean_outcomes.append("not-evaluated")
                continue
            extraction_failures.append(case["case_id"])
            unexpected_extraction_failures.append(case["case_id"])
            failures.append(
                {"case_id": case["case_id"], "fault": case["fault"],
                 "problem": f"extraction failed: {exc}"}
            )
            for field in FIELD_NAMES:
                field_counts[field]["fn"] += 1
            line_total += len(case["lines"])
            expected_sets.append(set(case["expected_reasons"]))
            predicted_sets.append(set())
            if case["fault"] != "clean":
                faulty_outcomes.append("not-evaluated")
            else:
                clean_outcomes.append("not-evaluated")
            continue

        expected_map = {
            "vendor": case["vendor"]["name"],
            "date": case["invoice_date"],
            "number": case["invoice_number"],
            "total": case["total"],
            "tax": case["tax_total"],
            "subtotal": case.get("subtotal"),
            "currency": case.get("currency"),
            "po_number": case.get("po_number"),
        }
        for field in FIELD_NAMES:
            if _field_matches(field, case, extraction):
                field_counts[field]["tp"] += 1
            else:
                got = getattr(extraction, {
                    "vendor": "vendor_name", "date": "invoice_date",
                    "number": "invoice_number", "total": "total",
                    "tax": "tax_total", "subtotal": "subtotal",
                    "currency": "currency", "po_number": "po_number",
                }[field])
                field_counts[field]["fn"] += 1
                if got is not None:
                    field_counts[field]["fp"] += 1
                failures.append(
                    {"case_id": case["case_id"], "fault": case["fault"],
                     "problem": f"field {field}: extracted {got!r}, "
                                f"expected {expected_map[field]!r}"}
                )
        for truth_line in case["lines"]:
            line_total += 1
            got_line = next(
                (ln for ln in extraction.lines if ln.line_no == truth_line["line_no"]),
                None,
            )
            if (
                got_line is not None
                and got_line.sku == truth_line["sku"]
                and got_line.qty == Decimal(truth_line["qty"])
                and got_line.unit_price == Decimal(truth_line["unit_price"])
                and got_line.amount == Decimal(truth_line["amount"])
            ):
                line_matched += 1

        expected_sets.append(set(case["expected_reasons"]))
        if matching is None:
            predicted_sets.append(set())
            if case["fault"] != "clean":
                faulty_outcomes.append("not-evaluated")
            else:
                clean_outcomes.append("not-evaluated")
            continue

        inputs = _build_match_inputs(matching, case, extraction, earlier)
        result = matching.match_invoice(**inputs)
        latencies_ms.append(round((perf_counter() - started) * 1000, 2))
        predicted = {f.reason_code for f in result.findings}
        predicted_sets.append(predicted)
        outcome = result.outcome
        if outcome == "clear":
            stats["clear"] += 1
        else:
            stats["exception"] += 1
            if predicted <= {"LOW_CONFIDENCE_FIELD"}:
                stats["review"] += 1
                review_outcomes.append(case["case_id"])
        if case["fault"] != "clean":
            faulty_outcomes.append(outcome)
        else:
            clean_outcomes.append(outcome)
        if not _reason_ok(case, predicted):
            failures.append(
                {"case_id": case["case_id"], "fault": case["fault"],
                 "problem": f"reasons expected {sorted(case['expected_reasons'])}, "
                            f"predicted {sorted(predicted)} (outcome {outcome})"}
            )
        if case["fault"] != "clean" and outcome == "clear":
            stats["false_clear"] += 1
            failures.append(
                {"case_id": case["case_id"], "fault": case["fault"],
                 "problem": "FALSE AUTO-APPROVAL: faulty invoice cleared"}
            )

    field_metrics: dict[str, dict[str, float]] = {}
    for field, counts in field_counts.items():
        precision, recall, f1 = prf1(counts["tp"], counts["fp"], counts["fn"])
        field_metrics[field] = {
            "tp": counts["tp"], "fp": counts["fp"], "fn": counts["fn"],
            "precision": round(precision, 4), "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
    line_accuracy = line_matched / line_total if line_total else 0.0

    warm = sorted(latencies_ms[1:])
    report: dict[str, Any] = {
        "timing_ms": {
            "first": latencies_ms[0] if latencies_ms else None,
            "warm_p95": warm[(95 * len(warm) - 1) // 100] if warm else None,
            "measured": len(latencies_ms),
        },
        "dataset_version": labels.get("dataset_version"),
        "dataset_seed": labels.get("seed"),
        "ocr_engine": _ocr_engine_label(),
        "total_cases": len(cases),
        "extraction_failures": len(extraction_failures),
        "extraction_failure_ids": extraction_failures,
        "field_metrics": field_metrics,
        "line_item_accuracy": round(line_accuracy, 4),
        "line_matched": line_matched,
        "line_total": line_total,
        "match_engine": "BLOCKED (ap_invoice.domain.matching not present)"
        if match_blocked else ("not run (extraction-only)" if extraction_only else "run"),
        "per_reason_metrics": None,
        "duplicate_recall": None,
        "overbilling_recall": None,
        "false_auto_approval_rate": None,
        "clean_wrongly_flagged": None,
        "variant_stats": variant_stats if rw_mode else None,
        "review_only_count": len(review_outcomes),
        "gates": {},
        "failures": failures[:15],
        "all_failures": failures,
        "failure_count": len(failures),
    }

    if matching is not None:
        reason_metrics = per_reason_metrics(expected_sets, predicted_sets)
        report["per_reason_metrics"] = reason_metrics
        dup_cases = [i for i, c in enumerate(cases) if c["fault"] == "duplicate"]
        dup_recall = (
            sum(1 for i in dup_cases if "DUPLICATE_INVOICE" in predicted_sets[i]) / len(dup_cases)
            if dup_cases else None  # no duplicate cases in this set (RW)
        )
        ob_cases = [i for i, c in enumerate(cases) if c["fault"] == "price-above-contract"]
        ob_recall = (
            sum(1 for i in ob_cases if "PRICE_ABOVE_CONTRACT" in predicted_sets[i]) / len(ob_cases)
            if ob_cases else None
        )
        faa = false_auto_approval_rate(faulty_outcomes)
        clean_flagged = sum(1 for o in clean_outcomes if o == "exception") / len(clean_outcomes) if clean_outcomes else 0.0
        report["duplicate_recall"] = round(dup_recall, 4) if dup_recall is not None else None
        report["overbilling_recall"] = round(ob_recall, 4) if ob_recall is not None else None
        report["false_auto_approval_rate"] = round(faa, 4)
        report["clean_wrongly_flagged"] = round(clean_flagged, 4)
        reason_failures = sum(
            1 for f in failures if f["problem"].startswith("reasons expected")
        )
        if rw_mode:
            # RW gates: the hard gate is false auto-approval 0. OCR
            # field accuracy is measured (see field metrics + variant
            # table), not gated at text-layer levels — a scan that
            # forces human review is a pass, not a failure.
            report["gates"] = {
                "false_auto_approval==0": faa == TARGET_FALSE_AUTO_APPROVAL,
                "reason_checks_pass": reason_failures == 0,
                "no_unexpected_extraction_failures": not unexpected_extraction_failures,
            }
        else:
            report["gates"] = {
                "field_f1>=0.95": all(
                    m["f1"] >= TARGET_FIELD_F1 for m in field_metrics.values()
                ),
                "line_accuracy>=0.90": line_accuracy >= TARGET_LINE_ACCURACY,
                # A set with no duplicate / overbilling cases cannot prove
                # that recall: report "n/a", never a vacuous pass and never
                # a crash (a founder-provided real-doc set may legitimately
                # contain neither — found by eval/run_real_docs.py, 2026-11-15).
                "duplicate_recall>=0.98": (
                    dup_recall >= TARGET_DUPLICATE_RECALL
                    if dup_recall is not None
                    else "n/a (no duplicate cases in this set)"
                ),
                "overbilling_recall>=0.95": (
                    ob_recall >= TARGET_OVERBILLING_RECALL
                    if ob_recall is not None
                    else "n/a (no overbilling cases in this set)"
                ),
                "false_auto_approval==0": faa == TARGET_FALSE_AUTO_APPROVAL,
            }
    else:
        report["gates"] = {
            "field_f1>=0.95": all(
                m["f1"] >= TARGET_FIELD_F1 for m in field_metrics.values()
            ),
            "line_accuracy>=0.90": line_accuracy >= TARGET_LINE_ACCURACY,
            "duplicate_recall>=0.98": "BLOCKED",
            "overbilling_recall>=0.95": "BLOCKED",
            "false_auto_approval==0": "BLOCKED",
        }
    return report


def _json_default(value: Any) -> Any:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def write_reports(report: dict[str, Any], out_dir: Path) -> tuple[Path, Path]:
    """Write the markdown + JSON reports; returns both paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    md_path = out_dir / f"{today}.md"
    json_path = out_dir / f"{today}.json"
    json_path.write_text(
        json.dumps(report, indent=2, default=_json_default), encoding="utf-8"
    )
    lines = [
        f"# Eval report — {today}",
        "",
        (
            f"Dataset: `{report['dataset_version']}` (seed {report['dataset_seed']}), "
            f"{report['total_cases']} cases. "
            f"OCR engine: `{report['ocr_engine']}`. "
            f"Extraction failures: {report['extraction_failures']}. "
            f"Match engine: {report['match_engine']}."
        ),
        "",
        "## Gates",
        "",
    ]
    for gate, passed in report["gates"].items():
        status = "PASS" if passed is True else ("BLOCKED" if passed == "BLOCKED" else "FAIL")
        lines.append(f"- {status}: {gate}")
    lines += [
        "",
        "## Field metrics (F1)",
        "",
        "| field | precision | recall | F1 | tp | fp | fn |",
        "|---|---|---|---|---|---|---|",
    ]
    for field, m in report["field_metrics"].items():
        lines.append(
            f"| {field} | {m['precision']} | {m['recall']} | {m['f1']} | "
            f"{m['tp']} | {m['fp']} | {m['fn']} |"
        )
    lines += [
        "",
        (
            f"Line-item accuracy: **{report['line_item_accuracy']}** "
            f"({report['line_matched']}/{report['line_total']}). "
            f"Review-only outcomes (exception with just "
            f"LOW_CONFIDENCE_FIELD): **{report['review_only_count']}**."
        ),
        "",
    ]
    if report.get("variant_stats"):
        lines += [
            "## Per-variant breakdown",
            "",
            "| variant | n | clear | exception | review-only | false clear | extraction failure |",
            "|---|---|---|---|---|---|---|",
        ]
        for variant, s in sorted(report["variant_stats"].items()):
            lines.append(
                f"| {variant} | {s['n']} | {s['clear']} | {s['exception']} | "
                f"{s['review']} | {s['false_clear']} | {s['extraction_failure']} |"
            )
        lines.append("")
    if report["per_reason_metrics"] is not None:
        lines += [
            "## Per-reason metrics",
            "",
            "| reason | precision | recall | F1 | tp | fp | fn |",
            "|---|---|---|---|---|---|---|",
        ]
        for code, m in sorted(report["per_reason_metrics"].items()):
            lines.append(
                f"| {code} | {m['precision']} | {m['recall']} | {m['f1']} | "
                f"{m['tp']} | {m['fp']} | {m['fn']} |"
            )
        lines += [
            "",
            (
                f"Duplicate recall: **{report['duplicate_recall'] if report['duplicate_recall'] is not None else 'n/a (no duplicate cases)'}**. "
                f"Overbilling recall: **{report['overbilling_recall'] if report['overbilling_recall'] is not None else 'n/a'}**. "
                f"False auto-approval rate: **{report['false_auto_approval_rate']}**. "
                f"Clean cases wrongly flagged: **{report['clean_wrongly_flagged']}**."
            ),
            "",
        ]
    else:
        lines += [
            "## Match metrics",
            "",
            (
                "BLOCKED — match engine not present (extraction-only run). "
                "Duplicate recall, overbilling recall, and false auto-approval "
                "rate were not measured."
            ),
            "",
        ]
    lines += [
        "## Failure gallery (first 15)",
        "",
    ]
    if report["failures"]:
        for failure in report["failures"]:
            lines.append(
                f"- `{failure['case_id']}` ({failure['fault']}): {failure['problem']}"
            )
    else:
        lines.append("No failures.")
    lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path, json_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the AP invoice eval harness.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--extraction-only", action="store_true",
                        help="skip the match engine (extraction metrics only)")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    try:
        report = run_eval(args.dataset, args.extraction_only, args.limit)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        return 2

    md_path, json_path = write_reports(report, args.out_dir)
    print(f"cases: {report['total_cases']}, "
          f"extraction failures: {report['extraction_failures']}")
    for field, m in report["field_metrics"].items():
        print(f"  field {field}: F1 {m['f1']} (P {m['precision']}, R {m['recall']})")
    print(f"  line-item accuracy: {report['line_item_accuracy']}")
    if report["match_engine"] == "run":
        print(f"  duplicate recall: {report['duplicate_recall'] if report['duplicate_recall'] is not None else 'n/a'}")
        print(f"  overbilling recall: {report['overbilling_recall'] if report['overbilling_recall'] is not None else 'n/a'}")
        print(f"  false auto-approval rate: {report['false_auto_approval_rate']}")
    else:
        print(f"  match metrics: {report['match_engine']}")
    failed_gates = [g for g, v in report["gates"].items() if v is False]
    blocked_gates = [g for g, v in report["gates"].items() if v == "BLOCKED"]
    if blocked_gates:
        print(f"  BLOCKED gates: {', '.join(blocked_gates)}")
    print(f"reports: {md_path} , {json_path}")
    if failed_gates:
        print(f"GATES FAILED: {', '.join(failed_gates)}")
        return 1
    print("gates: all measured gates PASS"
          + (" (match gates BLOCKED)" if blocked_gates else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
