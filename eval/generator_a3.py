"""A3 synthetic coverage generator (closure work, branch-only).

Additive extension to the frozen eval sets — it NEVER touches
``eval/datasets/frozen_test`` (seed 42) or ``eval/datasets/frozen_test_rw``
(seed 43). Two new datasets, both deterministic and regenerable:

* ``a3_coverage`` (seed 44): cases the current engine is expected to
  handle — additional tax formats and repeated line items. Its gates
  are the runner's standard (non-RW) gates; every case is designed to
  pass them once the repeated-line GRN aggregation in
  ``ap_invoice.domain.matching`` is in place (see below).
* ``a3_known_gaps`` (seed 45): cases that document a real, measured
  engine limit — tax labels the parser does not recognise ("GST …",
  "Sales Tax …", "Tax @ …") and tax-inclusive pricing, which the
  exclusive-tax model cannot represent. Their expected reasons are
  the engine's actual fail-safe behaviour (review, never a clear),
  recorded so the gap is measured, not hidden. Partial payments have
  NO cases here: there is no payment concept in the invoice/match
  model, so a partial-payment case cannot be expressed honestly —
  see ``A3_REPORT`` notes / the closure report (gap, model work owed).
  Handwriting is OUT OF SCOPE (cannot be synthesized honestly).

Tax formats covered (a):
    single correct rates 5% / 10% / 17% / 0% (zero-rated) and an 18%
    control; a 3-line 5% invoice; a header tax at the wrong rate for
    the line rate (5% lines, 10% header tax); mixed per-line rates
    (18% + 5%, 18% + 0%) whose header tax reconciles as the sum —
    the matcher flags TAX_MISMATCH via its multi-rate rule; a header
    Tax line with no rate ("Tax:"); a second header Tax line
    (18% GST + 5% withholding shown, not in the total) — the matcher
    flags TAX_MISMATCH via the multi_tax flag.

Repeated line items (b):
    the same SKU on two (or three) invoice lines against one PO line.
    Benign shapes (summed qty within receipts, exact repeat, split,
    triple, exact-receipt boundary) must clear. Overbill shapes
    (summed qty above receipts + the 2% qty tolerance) must flag
    QTY_EXCEEDS_GRN — which needs the matcher to aggregate an
    invoice's own lines per PO line before the GRN check. Before that
    fix each repeated line was checked alone against receipts, so a
    60+60 split against 100 received cleared (false auto-approval).
    The fix uses the EXISTING reason code; no new reason code was
    invented. A repeated line priced above contract must still flag
    PRICE_ABOVE_CONTRACT + PRICE_ABOVE_PO.

Usage (from the repo root, API venv on PATH as in ``make eval``):
    uv run python eval/generator_a3.py [--set coverage|gaps]
                                       [--out DIR] [--seed N]
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from generator import (
    _build_case,
    _money,
    _money2,
    _render_pdf,
)

COVERAGE_DATASET_VERSION = "a3-coverage-v1"
COVERAGE_SEED = 44
GAPS_DATASET_VERSION = "a3-known-gaps-v1"
GAPS_SEED = 45
FOUR_DP = Decimal("0.0001")


# --- helpers ---------------------------------------------------------------


def _tax_from_lines(case: dict[str, Any]) -> Decimal:
    """Recompute header tax exactly the way the matcher does.

    Per line: (qty * unit_price) quantised to 4dp, times the line rate,
    quantised to 4dp; summed, then rounded to 2dp for the printed label.
    """
    total = Decimal(0)
    for ln in case["lines"]:
        expected = (Decimal(ln["qty"]) * Decimal(ln["unit_price"])).quantize(FOUR_DP)
        rate = Decimal(ln["tax_rate"])
        total += (expected * rate).quantize(FOUR_DP)
    return _money2(total)


def _recompute(case: dict[str, Any], tax_total: Decimal | None = None) -> None:
    """Recompute subtotal/tax/total from the case's lines.

    ``tax_total`` overrides the recomputed tax (tax-mismatch and
    tax-inclusive cases print a tax that is NOT the line-rate tax).
    """
    subtotal = _money(sum((Decimal(ln["amount"]) for ln in case["lines"]), Decimal(0)))
    tax = _tax_from_lines(case) if tax_total is None else tax_total
    case["subtotal"] = str(subtotal)
    case["tax_total"] = str(tax)
    case["total"] = str(_money2(subtotal + tax))


def _set_single_rate(case: dict[str, Any], rate: Decimal) -> None:
    """One tax rate for every line and PO line; recompute header tax."""
    for ln in case["lines"]:
        ln["tax_rate"] = str(rate)
    if case["po"] is not None:
        for pl in case["po"]["lines"]:
            pl["tax_rate"] = str(rate)
    case["tax_rate"] = str(rate)
    _recompute(case)


def _set_line_rates(case: dict[str, Any], rates: list[Decimal]) -> None:
    """Per-line tax rates (mixed-rate invoices); recompute header tax."""
    for ln, rate in zip(case["lines"], rates):
        ln["tax_rate"] = str(rate)
    case["tax_rate"] = str(rates[0])
    _recompute(case)


def _set_line_qty(case: dict[str, Any], idx: int, qty: Decimal) -> None:
    """Set one invoice line's qty (and its amount) by line index."""
    ln = case["lines"][idx]
    ln["qty"] = str(qty)
    ln["amount"] = str(_money(qty * Decimal(ln["unit_price"])))


def _set_received(case: dict[str, Any], po_line_idx: int, qty: Decimal) -> None:
    """Set the GRN received qty for one PO line (by PO-line index)."""
    case["grns"][0]["lines"][po_line_idx]["qty_received"] = str(qty)


def _repeat_line(
    case: dict[str, Any], src_idx: int, qty: Decimal, unit_price: Decimal | None = None
) -> None:
    """Append a repeat of lines[src_idx] as a new invoice line.

    Same SKU/description against the same single PO line; a new
    line_no. The PO and GRN lines are untouched (one PO line per SKU).
    """
    src = dict(case["lines"][src_idx])
    src["line_no"] = len(case["lines"]) + 1
    src["qty"] = str(qty)
    if unit_price is not None:
        src["unit_price"] = str(_money(unit_price))
    src["amount"] = str(_money(qty * Decimal(src["unit_price"])))
    case["lines"].append(src)


def _base(rng: random.Random, case_id: str, min_lines: int = 1) -> dict[str, Any]:
    """A clean base case with at least ``min_lines`` lines (deterministic)."""
    while True:
        case = _build_case(rng, case_id, "clean")
        if len(case["lines"]) >= min_lines:
            return case


def _finish(
    case: dict[str, Any],
    layout: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Common tail: file name + layout carried for the render step."""
    case["file"] = f"{case['case_id']}.pdf"
    return case, layout or {}


# --- coverage set (seed 44) ------------------------------------------------


def generate_coverage_dataset(out_dir: Path, seed: int = COVERAGE_SEED) -> list[dict[str, Any]]:
    """Generate the A3 coverage set: tax formats + repeated lines."""
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    built: list[tuple[dict[str, Any], dict[str, Any]]] = []

    # --- (a) additional tax formats --------------------------------------
    # Single correct rates that must clear (frozen set only has 18%).
    for case_id, rate in (
        ("tax-5pct-001", Decimal("0.05")),
        ("tax-10pct-002", Decimal("0.10")),
        ("tax-17pct-003", Decimal("0.17")),
        ("tax-zero-004", Decimal(0)),
    ):
        case = _base(rng, case_id)
        _set_single_rate(case, rate)
        case["expected_reasons"] = []
        built.append(_finish(case, {"tax_label": f"Tax ({int(rate * 100)}%):"}))
    # 5% on a 3-line invoice.
    case = _base(rng, "tax-5pct-3line-005", min_lines=3)
    _set_single_rate(case, Decimal("0.05"))
    case["expected_reasons"] = []
    built.append(_finish(case, {"tax_label": "Tax (5%):"}))
    # Header tax at the wrong rate for the line rate (5% lines, 10% tax).
    case = _base(rng, "tax-mismatch-5vs10-006")
    _set_single_rate(case, Decimal("0.05"))
    wrong_tax = _money2(Decimal(case["subtotal"]) * Decimal("0.10"))
    _recompute(case, tax_total=wrong_tax)
    case["fault"] = "tax-mismatch"
    case["expected_reasons"] = ["TAX_MISMATCH"]
    built.append(_finish(case, {"tax_label": "Tax (5%):"}))
    # Mixed per-line rates, header tax = sum: matcher flags TAX_MISMATCH
    # via its multi-rate rule (no new reason code).
    case = _base(rng, "tax-mixed-lines-007", min_lines=2)
    _set_line_rates(
        case, [Decimal("0.18"), Decimal("0.05")] + [Decimal("0.18")] * (len(case["lines"]) - 2)
    )
    case["fault"] = "tax-mismatch"
    case["expected_reasons"] = ["TAX_MISMATCH"]
    built.append(_finish(case, {"tax_label": "Tax:"}))
    # Header Tax line with no rate; lines carry 18%.
    case = _base(rng, "tax-no-header-rate-008")
    case["expected_reasons"] = []
    built.append(_finish(case, {"tax_label": "Tax:"}))
    # Second header Tax line: 18% GST + 5% withholding shown, not in
    # the total. Matcher flags TAX_MISMATCH via the multi_tax flag.
    case = _base(rng, "tax-second-line-009")
    wht = _money2(Decimal(case["subtotal"]) * Decimal("0.05"))
    case["fault"] = "tax-mismatch"
    case["expected_reasons"] = ["TAX_MISMATCH"]
    built.append(
        _finish(
            case,
            {
                "tax_label": "Tax (18%):",
                "extra_tax_lines": [("Tax (5%):", str(wht))],
            },
        )
    )
    # Mixed rates with a zero-rated line.
    case = _base(rng, "tax-mixed-zero-010", min_lines=2)
    _set_line_rates(
        case, [Decimal("0.18"), Decimal(0)] + [Decimal("0.18")] * (len(case["lines"]) - 2)
    )
    case["fault"] = "tax-mismatch"
    case["expected_reasons"] = ["TAX_MISMATCH"]
    built.append(_finish(case, {"tax_label": "Tax:"}))
    # 18% control: the A3 harness itself must clear a plain case.
    case = _base(rng, "tax-18pct-control-011")
    case["expected_reasons"] = []
    built.append(_finish(case))
    # Zero-rated lines wrongly charged at 18% in the header.
    case = _base(rng, "tax-mismatch-0vs18-012")
    _set_single_rate(case, Decimal(0))
    wrong_tax = _money2(Decimal(case["subtotal"]) * Decimal("0.18"))
    _recompute(case, tax_total=wrong_tax)
    case["fault"] = "tax-mismatch"
    case["expected_reasons"] = ["TAX_MISMATCH"]
    built.append(_finish(case, {"tax_label": "Tax (0%):"}))

    # --- (b) repeated line items -----------------------------------------
    # Qty tolerance is 2%: received 100 tolerates up to 102.
    # Benign split: 60 + 40 = 100 against 100 received.
    case = _base(rng, "rep-benign-split-013")
    _set_line_qty(case, 0, Decimal(60))
    _repeat_line(case, 0, Decimal(40))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["expected_reasons"] = []
    built.append(_finish(case))
    # Benign exact repeat: 10 + 10 against 25 received.
    case = _base(rng, "rep-benign-exact-014")
    _set_line_qty(case, 0, Decimal(10))
    _repeat_line(case, 0, Decimal(10))
    _set_received(case, 0, Decimal(25))
    _recompute(case)
    case["expected_reasons"] = []
    built.append(_finish(case))
    # Overbill split: 60 + 60 = 120 against 100 received (tolerates 102).
    case = _base(rng, "rep-overbill-split-015")
    _set_line_qty(case, 0, Decimal(60))
    _repeat_line(case, 0, Decimal(60))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["fault"] = "qty-above-grn"
    case["expected_reasons"] = ["QTY_EXCEEDS_GRN"]
    built.append(_finish(case))
    # Overbill exact repeat: two identical 60-qty rows, 100 received.
    case = _base(rng, "rep-overbill-exact-016")
    _set_line_qty(case, 0, Decimal(60))
    _repeat_line(case, 0, Decimal(60))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["fault"] = "qty-above-grn"
    case["expected_reasons"] = ["QTY_EXCEEDS_GRN"]
    built.append(_finish(case))
    # Benign triple: 30 + 30 + 30 against 100 received.
    case = _base(rng, "rep-benign-triple-017")
    _set_line_qty(case, 0, Decimal(30))
    _repeat_line(case, 0, Decimal(30))
    _repeat_line(case, 0, Decimal(30))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["expected_reasons"] = []
    built.append(_finish(case))
    # Overbill triple: 40 + 40 + 40 = 120 against 100 received.
    case = _base(rng, "rep-overbill-triple-018")
    _set_line_qty(case, 0, Decimal(40))
    _repeat_line(case, 0, Decimal(40))
    _repeat_line(case, 0, Decimal(40))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["fault"] = "qty-above-grn"
    case["expected_reasons"] = ["QTY_EXCEEDS_GRN"]
    built.append(_finish(case))
    # Repeated line priced above contract on the repeat only.
    case = _base(rng, "rep-price-above-019")
    contract_price = Decimal(case["lines"][0]["unit_price"])
    _set_line_qty(case, 0, Decimal(10))
    _repeat_line(case, 0, Decimal(10), unit_price=_money(contract_price * Decimal("1.136")))
    _set_received(case, 0, Decimal(25))
    _recompute(case)
    case["fault"] = "price-above-contract"
    case["expected_reasons"] = ["PRICE_ABOVE_CONTRACT", "PRICE_ABOVE_PO"]
    built.append(_finish(case))
    # Repeat inside a 3-line invoice (A, B, A again), summed A within receipts.
    case = _base(rng, "rep-benign-3line-020", min_lines=2)
    _set_line_qty(case, 0, Decimal(20))
    _repeat_line(case, 0, Decimal(20))
    _set_received(case, 0, Decimal(50))
    _recompute(case)
    case["expected_reasons"] = []
    built.append(_finish(case))
    # Boundary: 50 + 50 exactly equals 100 received — must clear.
    case = _base(rng, "rep-boundary-021")
    _set_line_qty(case, 0, Decimal(50))
    _repeat_line(case, 0, Decimal(50))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["expected_reasons"] = []
    built.append(_finish(case))
    # Just over tolerance: 53 + 53 = 106 against 100 received (> 102).
    case = _base(rng, "rep-overbill-just-over-022")
    _set_line_qty(case, 0, Decimal(53))
    _repeat_line(case, 0, Decimal(53))
    _set_received(case, 0, Decimal(100))
    _recompute(case)
    case["fault"] = "qty-above-grn"
    case["expected_reasons"] = ["QTY_EXCEEDS_GRN"]
    built.append(_finish(case))

    cases = [case for case, _ in built]
    for case, layout in built:
        _render_pdf(out_dir / case["file"], case, layout)
    labels = {
        "dataset_version": COVERAGE_DATASET_VERSION,
        "seed": seed,
        "total_cases": len(cases),
        "categories": {
            "tax-formats": sum(1 for c in cases if c["case_id"].startswith("tax-")),
            "repeated-lines": sum(1 for c in cases if c["case_id"].startswith("rep-")),
        },
        "faults": {
            fault: sum(1 for c in cases if c["fault"] == fault)
            for fault in sorted({c["fault"] for c in cases})
        },
        "cases": cases,
    }
    (out_dir / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")
    return cases


# --- known-gaps set (seed 45) ----------------------------------------------


def generate_gaps_dataset(out_dir: Path, seed: int = GAPS_SEED) -> list[dict[str, Any]]:
    """Generate the A3 known-gaps set: measured engine limits.

    Every case carries a ``variant`` key, so the runner applies its
    RW-style gates (false auto-approval 0, reason checks, no unexpected
    extraction failures) instead of the v1 field-F1 gates — these cases
    are ABOUT the limits, and their field misses are the finding.
    """
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    built: list[tuple[dict[str, Any], dict[str, Any]]] = []

    # Tax labels the parser does not recognise: the header tax is never
    # read, so the engine routes the (otherwise clean) invoice to
    # manual review with LOW_CONFIDENCE_FIELD — safe direction, but a
    # clean invoice that can never clear. Parser change owed (product
    # decision: which labels count as tax); NOT silently widened here.
    for case_id, label, rate in (
        ("gap-gst-label-001", "GST (18%):", Decimal("0.18")),
        ("gap-gst-label-002", "GST (5%):", Decimal("0.05")),
        ("gap-sales-tax-label-003", "Sales Tax (18%):", Decimal("0.18")),
        ("gap-tax-at-label-004", "Tax @ 18%:", Decimal("0.18")),
    ):
        case = _base(rng, case_id)
        _set_single_rate(case, rate)
        case["variant"] = "tax-label-gap"
        case["reason_policy"] = "exact"
        case["expected_reasons"] = ["LOW_CONFIDENCE_FIELD"]
        built.append(_finish(case, {"tax_label": label}))

    # Tax-inclusive pricing: line prices include tax, so the printed
    # tax (subtotal - subtotal/1.18) is below the exclusive-tax tax the
    # matcher recomputes. The engine flags TAX_MISMATCH and routes to
    # review. The model has no inclusive/exclusive flag, so it cannot
    # tell a genuinely wrong tax from an inclusive presentation.
    for case_id, rate in (
        ("gap-tax-inclusive-005", Decimal("0.18")),
        ("gap-tax-inclusive-006", Decimal("0.05")),
    ):
        case = _base(rng, case_id)
        _set_single_rate(case, rate)
        divisor = Decimal(1) + rate
        inclusive_tax = _money2(Decimal(case["subtotal"]) - Decimal(case["subtotal"]) / divisor)
        _recompute(case, tax_total=inclusive_tax)
        case["variant"] = "tax-inclusive-gap"
        case["reason_policy"] = "exact"
        case["expected_reasons"] = ["TAX_MISMATCH"]
        built.append(_finish(case, {"tax_label": f"Tax ({int(rate * 100)}%):"}))

    cases = [case for case, _ in built]
    for case, layout in built:
        _render_pdf(out_dir / case["file"], case, layout)
    labels = {
        "dataset_version": GAPS_DATASET_VERSION,
        "seed": seed,
        "total_cases": len(cases),
        "variants": {
            variant: sum(1 for c in cases if c.get("variant") == variant)
            for variant in sorted({c.get("variant", "") for c in cases})
        },
        "cases": cases,
    }
    (out_dir / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate A3 synthetic coverage datasets.")
    parser.add_argument("--set", choices=("coverage", "gaps"), default="coverage")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parent.parent
    if args.set == "coverage":
        out = args.out or repo_root / "eval" / "datasets" / "a3_coverage"
        cases = generate_coverage_dataset(out, seed=args.seed or COVERAGE_SEED)
        print(f"generated {len(cases)} A3 coverage cases in {out}")
    else:
        out = args.out or repo_root / "eval" / "datasets" / "a3_known_gaps"
        cases = generate_gaps_dataset(out, seed=args.seed or GAPS_SEED)
        print(f"generated {len(cases)} A3 known-gap cases in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
