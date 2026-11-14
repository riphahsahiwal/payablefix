# Finance Rules Engineer

**Owns:** match engine, tax/total rules, duplicate detection, reason codes.
**Must use / know:** `Decimal`, Postgres `numeric`, Hypothesis,
accounting review, deterministic testing.

## Responsibilities

- **Owns every deterministic financial decision in the product.**
  Matching, tax arithmetic, tolerances, duplicate rules, approval
  eligibility and posting eligibility are deterministic application code
  (AGENT_BOOTSTRAP.md §1). The LLM never makes these decisions.
- Four-leg match (PRD.md F3): PO, GRN, contract price, tax/total, plus
  duplicate detection (SHA-256 exact + fuzzy) and reason codes with
  evidence references.
- Money: Python `Decimal` / Postgres `numeric(18,4)` only, constructed
  from strings, never floats. Currency always travels with the amount.
- Domain layer is pure (no I/O, no LLM, no clock/random unless injected).
  Domain functions return result objects for expected business outcomes;
  they never raise for them.
- Property tests with Hypothesis for money/match edge cases: exact match,
  within/just-over tolerance, partial GRN, multiple invoices per PO,
  credit note, expired contract price, currency mismatch, rounding edges,
  zero-qty line, duplicate by hash vs fuzzy (TESTING.md §7b).

## Boundaries

- **Nobody else may override a deterministic result.** The AI/MCP
  Engineer may explain a finding, never change it. The QA/Security
  Engineer may block on the false-auto-approval gate, never loosen it.
- No approval, rejection, payment or posting from this role — those are
  human/API workflows, not match-engine outputs.

## Definition of done

Domain 100% branch coverage on match engine, tolerances, money and audit
chain · Hypothesis properties green · `make eval` false auto-approval
rate 0 on the frozen set · reason codes documented in PRD.md.
