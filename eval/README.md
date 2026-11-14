# Eval harness (M1 — implemented 2026-11-14)

Per TESTING.md §7 and PLAN.md Phase 1.

- `generator.py` — deterministic synthetic invoice generator (reportlab,
  seed 42): 200 frozen cases (8 faults × 25: clean, duplicate,
  price-above-contract, qty-above-grn, tax-mismatch, total-mismatch,
  unknown-vendor, missing-po) + `labels.json` with ground truth, fault
  type, expected reason codes, and match context (PO / GRNs / contract
  prices / duplicate links). Also `--samples` for 5 clean sample PDFs.
- `datasets/` — generated, gitignored: `frozen_test/` (200 PDFs +
  `labels.json`), `samples/` (5 clean PDFs for upload smoke tests).
- `runner.py` — runs extraction + the deterministic match engine over
  the frozen set and computes field F1, line-item accuracy, per-reason
  precision/recall, duplicate recall, overbilling recall, and the
  **false auto-approval rate (hard gate: must be 0)**.
- `reports/` — generated, gitignored: `<YYYY-MM-DD>.md` + `.json`.

Run with `make eval` (regenerate the dataset first with
`uv run python eval/generator.py` if `datasets/frozen_test` is missing).
If `ap_invoice.domain.matching` is not present yet, the runner runs in
extraction-only mode and reports match metrics as BLOCKED — never as
passing. Exit code 1 when any measured gate fails.
