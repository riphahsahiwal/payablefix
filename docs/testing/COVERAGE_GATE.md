# Coverage gate — mechanism (C-09, prepared, NOT enforced)

## Status

The gate mechanism exists and is verified (`scripts/coverage_gate.py`
+ `scripts/tests/test_coverage_gate.py`, 6 tests). It is **not wired
into CI or the Makefile**: the founder sets the floor policy first.
Until then it is a manual check. Nothing in this change enforces a
floor on any run.

## Proposed floors

| Suite | Proposed floor | Basis |
|---|---|---|
| API | **90%** | Measured 2026-11-25 on this tree: **90.9%** hosted CI run 45543189637 (3,047/3,352) and **91.2%** local (3,056/3,352, 514 passed / 2 skipped). Prior baselines were 89% (2026-11-18, 2,965 stmts; 2026-11-22, 3,039 stmts). The floor follows the current tree; margin 0.9pt above the lower of the two measurements. |
| Web | **79%** | Measured 2026-11-22: **79.9%** (3,163/3,959 statements, vitest 145/145). The 2026-11-18 baseline was 81%; the floor follows the *current* measurement so the gate can be switched on without new coverage work. |

An 81% web floor would fail on the current tree (the gate was run
against the real report: `web: 79.9% (floor 81.0%) — FAIL`). If the
founder prefers the old 81% line, the tree needs +1.1 points of web
coverage first — that is coverage work, not a gate change.

## Why web dropped 81% → 79.9%

Part of the total is files unit tests can never cover: the E2E
helpers and config (`e2e/helpers.ts` 0/100, `e2e/auth.setup.ts`
0/33, `e2e/global.setup.ts` 0/23, `playwright.config.ts` 0/39),
the app layouts (`app/layout.tsx` 0/27, `app/(app)/layout.tsx`
0/4) and `lib/query.tsx` (0/17) — 244 statements at 0% between
them. The rest is new page code (FRONT stream + later work) with
partial coverage — lowest real files: `master-data/page.tsx`
57.1%, `lib/api.ts` 75.4%, `invoices/page.tsx` 77.1%,
`invoices/[id]/page.tsx` 79.0%.

A measurement refinement the founder may choose: exclude
`e2e/**`, `playwright.config.ts` and the layouts from the Vitest
coverage set, so the total measures code unit tests can reach.
That is a measurement decision, not taken here.

## How to run it

```sh
# API (needs pytest-cov; local .venv only, not a project dependency)
cd apps/api && .venv/bin/pytest -q --cov=ap_invoice --cov-branch --cov-report=json:coverage.json
python3 scripts/coverage_gate.py --api apps/api/coverage.json

# Web
cd apps/web && npx vitest run --coverage --coverage.reporter=json --coverage.reportOnFailure
python3 scripts/coverage_gate.py --web apps/web/coverage/coverage-final.json

# Both at once (exit 1 if either is below its floor)
python3 scripts/coverage_gate.py --api apps/api/coverage.json --web apps/web/coverage/coverage-final.json

# Override a floor without editing the script
python3 scripts/coverage_gate.py --api apps/api/coverage.json --api-floor 90
```

The script reads the JSON reports and compares the total statement
percent against the floor. pytest-cov reports carry
`totals.percent_covered`; Vitest v8 reports carry per-file
statement hit counts, which the script sums. It prints one line per
suite (`API: 91.2% (floor 90.0%) — PASS`) and exits 1 with a
`GATE FAIL:` line per failing suite.

## What enforcing it would take (founder decision)

1. Founder approves the floors above (or sets different ones).
2. Add `pytest-cov` to the API `dev` extra (it is currently a
   local-only install, not in `pyproject.toml` / `uv.lock`) and
   `--cov` to the CI pytest step, plus `--coverage` to the CI
   Vitest step; add a gate step running this script.
3. Decide the e2e/layout exclusion question above first, or the
   web floor stays at the all-files total.

## What a gate does NOT do

Coverage measures how much code the tests *execute*, not how
correct it is — a covered line can still be wrong. The
financially critical code (approval guards, matching, audit
chain) is covered at 83–100% (2026-11-18 measurement); the gate
guards the totals, not those per-file numbers.
