# ADR-001: AI reads, deterministic code decides

**Status:** Accepted (founding decision, 2026-11-14)
**Date:** 2026-11-14

## Context

PayableFix handles money: supplier invoices, approval limits, and ERP postings. A wrong automated decision can pay the wrong amount to the wrong vendor. At the same time, reading invoices and explaining discrepancies is exactly what language models are good at. The project needed a rule that lets AI help without ever letting it move money.

## Decision

**AI reads and explains. Deterministic code decides. Humans approve.**

- Extraction and explanation may use AI assistance.
- Matching, tolerances, reason codes, approval limits, segregation of duties, and posting eligibility are deterministic code only — pure functions with no I/O, no LLM, and no randomness (`domain/`).
- The explainer drafts text only. It never changes a verdict, an amount, a permission, or any database row, and it performs no network or database I/O (`agent/explainer.py`).
- The LLM (when one is ever wired in) has no write tools and never decides approval, amounts, or permissions.
- A financial action happens only when a human approves it through the decision endpoint, and every such action writes an audit event in the same transaction.

## Consequences

- The system works with `LLM_PROVIDER=none` — in fact that is the only working mode today, and explanations are templates (see ADR-003). The safety rule does not depend on any model behaving well.
- A misbehaving or compromised model cannot approve an invoice, change a total, or post to the ERP, because none of those paths go through the model.
- The cost is that genuinely ambiguous cases must wait for a human instead of being auto-resolved. That is intentional: false auto-approval must be 0 (see TESTING.md §7).
- Any future AI capability must be reviewed against this rule first. A proposal that lets a model decide, approve, or post is a proposal to change this ADR, not an implementation detail.
