# Eval harness — NOT IMPLEMENTED yet (Phase 1, M1)

Per TESTING.md §7 and PLAN.md Phase 1, this directory will hold:

- `generator/` — synthetic invoice generator (PDF + clean/noisy/rotated
  variants) from POs/GRNs/contracts with injected faults (duplicates, price
  above contract, qty above GRN, tax/total mismatch, unknown vendor,
  missing PO).
- `datasets/` — `dev` split (tuning) and `frozen_test` split (never tuned
  on, versioned by hash).
- `runners/` — metric runners: field precision/recall/F1, line-item
  accuracy, per-reason-code precision/recall, **false auto-approval rate
  (must be 0)**, duplicate recall, overbilling recall, latency, LLM cost.
- `reports/` — `eval/reports/<date>.md` + JSON, with dataset version,
  confidence intervals, failure gallery and known limitations.

Until the generator and frozen set exist, `make eval` fails with a clear
NOT IMPLEMENTED message instead of reporting fake results.
