"""C-09: coverage-gate mechanism (prepared, NOT enforced yet).

The gate reads coverage JSON reports and fails when a total falls
below its floor. It measures nothing itself — the reports come from
the normal coverage runs (API: ``pytest --cov=ap_invoice
--cov-report=json``; web: ``vitest run --coverage
--coverage.reporter=json``). The proposed floors are the measured baselines (API 90%, web 79% —
see docs/testing/COVERAGE-2026-11-25.md): a gate at the baseline
passes on the current tree and fails on any regression. The API
baseline moved since the 2026-11-18 / 2026-11-22 measurements (89% →
90.9% hosted 2026-11-25, confirmed 91.2% local the same day); the
web baseline moved since 2026-11-18 (81% → 79.9% measured
2026-11-22); the floors follow the current measurements, not the
old ones — see docs/testing/COVERAGE_GATE.md for the breakdown.

STAGE 3 (block) is NOT wired into CI or the Makefile: the founder
sets the floor policy first. Until then the blocking form is a manual
check:
``python3 scripts/coverage_gate.py --api coverage.json --web coverage-final.json``

STAGE 2 (warn) — wired 2026-11-25 (Phase 4b, FR-24): CI runs this
script with ``--warn`` after each coverage upload. A below-floor
report prints ``GATE WARN`` and the job still passes — the warning is
the signal, not a gate. STAGE 3 (block) is NOT wired: blocking on a
floor needs the founder decision (FR-24) and a floor verified realistic
and stable on the current tree; ``--warn`` must never be swapped for
the blocking form without that decision.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Proposed floors (percent of statements). Equal to the measured
# baselines, so the current tree passes and regressions fail.
# API 90.0% (not 89.0%): 90.9% hosted (run 45543189637) + 91.2%
# local on this tree, 2026-11-25 — two measurements, 0.9pt margin
# above the lower one. Web 79.0%: 79.9% on three measurements.
PROPOSED_API_FLOOR = 90.0
PROPOSED_WEB_FLOOR = 79.0


def _total_percent(report: dict, source: str) -> float:
    """Total statement coverage percent from a coverage JSON report.

    pytest-cov writes ``totals.percent_covered``; Vitest v8 writes
    per-file entries under ``<path>`` with ``s`` (statement map) and
    ``statementMap`` — the summary percent is computed from the
    file entries when no top-level total exists.
    """
    if not isinstance(report, dict):
        raise TypeError("Unexpected coverage report")
    totals = report.get("totals")
    if isinstance(totals, dict) and "percent_covered" in totals:
        value = totals["percent_covered"]
        if type(value) not in (float, int) or not 0 <= value <= 100:
            raise ValueError("Invalid coverage percentage")
        return float(value)
    # Vitest v8 coverage-final.json: {path: {s: {id: count}, ...}}.
    # A statement counts as covered when its hit count is > 0.
    covered = total = 0
    for entry in report.values():
        if not isinstance(entry, dict):
            continue
        statements = entry.get("s")
        if not isinstance(statements, dict):
            continue
        for hits in statements.values():
            if type(hits) is not int or hits < 0:
                raise ValueError("Invalid statement count")
            total += 1
            if hits:
                covered += 1
    if total == 0:
        raise ValueError(f"{source}: no statement data found in report")
    return 100.0 * covered / total


def check_reports(
    api_report: Path | None,
    web_report: Path | None,
    api_floor: float = PROPOSED_API_FLOOR,
    web_floor: float = PROPOSED_WEB_FLOOR,
) -> list[str]:
    """Check reports against floors; returns a list of failure lines
    (empty means the gate passes)."""
    failures: list[str] = []
    for label, path, floor in (
        ("API", api_report, api_floor),
        ("web", web_report, web_floor),
    ):
        if path is None:
            continue
        if not 0 <= floor <= 100:
            failures.append(f"{label}: invalid coverage floor")
            continue
        if not path.exists():
            failures.append(f"{label}: report not found: {path}")
            continue
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            pct = _total_percent(report, str(path))
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            failures.append(f"{label}: cannot read {path}: {exc}")
            continue
        status = "PASS" if pct >= floor else "FAIL"
        print(f"{label}: {pct:.1f}% (floor {floor:.1f}%) — {status}")
        if pct < floor:
            failures.append(f"{label}: {pct:.1f}% is below the {floor:.1f}% floor")
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--api", type=Path, default=None, help="pytest-cov coverage.json"
    )
    parser.add_argument(
        "--web", type=Path, default=None, help="vitest coverage-final.json"
    )
    parser.add_argument("--api-floor", type=float, default=PROPOSED_API_FLOOR)
    parser.add_argument("--web-floor", type=float, default=PROPOSED_WEB_FLOOR)
    parser.add_argument(
        "--warn",
        action="store_true",
        help="Stage 2 (warn-only): print below-floor reports as GATE WARN "
        "and always exit 0. Without it, any failure exits 1 (Stage 3 "
        "blocking form — do not wire into CI without the FR-24 decision).",
    )
    args = parser.parse_args(argv)
    if args.api is None and args.web is None:
        parser.error("give at least one of --api / --web")
    failures = check_reports(args.api, args.web, args.api_floor, args.web_floor)
    if args.warn:
        for line in failures:
            print(f"GATE WARN: {line}")
        return 0
    for line in failures:
        print(f"GATE FAIL: {line}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
