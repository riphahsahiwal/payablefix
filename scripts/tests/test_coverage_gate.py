"""Unit tests for scripts/coverage_gate.py (C-09). Synthetic reports
only — no suite run needed."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coverage_gate import (
    PROPOSED_API_FLOOR,
    PROPOSED_WEB_FLOOR,
    check_reports,
    main,
)


def _write(path: Path, payload: dict) -> Path:
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_api_report_at_floor_passes(tmp_path):
    report = _write(tmp_path / "coverage.json", {"totals": {"percent_covered": 90.0}})
    assert check_reports(report, None) == []


def test_api_report_below_floor_fails(tmp_path):
    report = _write(tmp_path / "coverage.json", {"totals": {"percent_covered": 88.9}})
    failures = check_reports(report, None)
    assert len(failures) == 1
    assert "88.9%" in failures[0] and "90.0%" in failures[0]


def test_web_vitest_report_is_summed_from_file_entries(tmp_path):
    # Vitest v8 coverage-final.json has no top-level totals: per-file
    # "s" maps statement id -> hit count.
    report = _write(
        tmp_path / "coverage-final.json",
        {
            "/app/a.ts": {"s": {"0": 1, "1": 1, "2": 0, "3": 5}},
            "/app/b.ts": {"s": {"0": 0}},
        },
    )
    # 3 of 5 statements covered = 60% < 81% floor.
    failures = check_reports(None, report)
    assert len(failures) == 1
    assert "60.0%" in failures[0]
    # And a report at/above the floor passes.
    good = _write(
        tmp_path / "good.json",
        {"/app/a.ts": {"s": {str(i): 1 for i in range(9)} | {"9": 0}}},
    )
    assert check_reports(None, good) == []  # 9/10 = 90% >= 79%


def test_missing_report_fails(tmp_path):
    failures = check_reports(tmp_path / "nope.json", None)
    assert len(failures) == 1
    assert "not found" in failures[0]


def test_empty_report_fails(tmp_path):
    report = _write(tmp_path / "empty.json", {})
    failures = check_reports(report, None)
    assert len(failures) == 1
    assert "no statement data" in failures[0]


def test_proposed_floors_are_the_measured_baselines():
    # API 90%: the 2026-11-18 and 2026-11-22 baselines were 89%, but
    # the 2026-11-25 measurements on this tree are 90.9% (hosted CI
    # run 45543189637) and 91.2% local (3,056/3,352, 514 passed /
    # 2 skipped) — two measurements, so the floor follows the
    # current tree. Web 79%: the 2026-11-18 baseline was 81%, but
    # the 2026-11-22 measurement is 79.9% (3,163/3,959 statements,
    # vitest 145/145), so the floor follows the current measurement
    # — an 81% floor would fail on the current tree.
    # See COVERAGE-2026-11-25.md and COVERAGE_GATE.md.
    assert PROPOSED_API_FLOOR == 90.0
    assert PROPOSED_WEB_FLOOR == 79.0


def test_warn_mode_exits_zero_below_floor(capsys, tmp_path):
    # Stage 2 (warn-only, wired in CI): a below-floor report prints
    # GATE WARN and the command still exits 0 — the warning is the
    # signal, never a job failure.
    report = _write(tmp_path / "coverage.json", {"totals": {"percent_covered": 10.0}})
    assert main(["--api", str(report), "--warn"]) == 0
    assert "GATE WARN" in capsys.readouterr().out


def test_blocking_mode_still_exits_one_below_floor(tmp_path):
    # Without --warn the same report fails: the Stage 3 blocking form
    # is unchanged, just not wired into CI (FR-24 decision owed).
    report = _write(tmp_path / "coverage.json", {"totals": {"percent_covered": 10.0}})
    assert main(["--api", str(report)]) == 1


def test_warn_mode_exits_zero_when_reports_missing(capsys, tmp_path):
    # A missing report warns rather than failing the job — the gate
    # step must never turn a coverage-generation problem into a red
    # build on its own (the pytest/vitest step already fails those).
    assert main(["--api", str(tmp_path / "nope.json"), "--warn"]) == 0
    assert "GATE WARN" in capsys.readouterr().out


def test_invalid_percentages_and_non_numeric_web_hits_are_never_a_pass(tmp_path):
    for value in [float("nan"), float("inf"), 101, True, -1]:
        report = _write(tmp_path / "api.json", {"totals": {"percent_covered": value}})
        assert check_reports(report, None)
    for hits in ["0", True, -1, None]:
        report = _write(tmp_path / "web.json", {"f": {"s": {"0": hits}}})
        assert check_reports(None, report)
