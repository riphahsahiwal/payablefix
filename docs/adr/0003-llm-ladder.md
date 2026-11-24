# ADR-003: Hybrid LLM ladder (hosted free → Ollama → rules)

**Status:** Accepted as design, **not implemented**
**Date:** 2026-11-14 (decided), 2026-11-18 (status corrected)

## Context

The original design wanted LLM help for extraction and explanations without depending on any single provider or paying for one: a free hosted model first, a local Ollama model second, and a rules-only fallback third, so the workflow never blocked on an LLM being unavailable.

## Decision

**The ladder is the intended design: free-tier hosted LLM → local Ollama small model → rules-only fallback.** A router would enforce per-request timeouts, a circuit breaker, a per-tenant daily call cap, and a response cache, and the LLM output would be parsed into Pydantic schemas only.

## What is actually true (2026-11-18)

**None of the ladder is implemented, and this ADR must not be read as a description of the running system:**

- `LLM_PROVIDER` defaults to `none` and is the only working mode.
- The explainer (`agent/explainer.py`) is template-only: with any `LLM_PROVIDER` value other than `none` it still falls back to the template path, and the recorded `explanation_source` stays `"template"`. It never pretends an LLM ran.
- The environment keys for a provider (`LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `LANGFUSE_*`) are **not read by the code** (see `.env.example`). There is no `LLMClient` in use and no `integrations/llm/` directory.
- No invoice text or image is sent to any LLM, because no LLM is called.

The older version of ARCHITECTURE.md §7 described the ladder as if it existed. That was wrong, and ARCHITECTURE.md has been corrected.

## Consequences

- Explanations today are deterministic templates built strictly from the evidence bundle, with a citation validator that rejects any number not present in the evidence. They cannot hallucinate a figure — but they also cannot write a natural-language explanation beyond the templates.
- There is no LLM cost, no LLM latency, and no data sent to a third-party model. The synthetic-data-only guard for a future provider is therefore untested, not proven.
- Wiring in a provider is a new piece of work, not a configuration change. It needs: a provider choice and data-use-terms check, a founder approval, a synthetic-data-only guard that is actually enforced, and an evaluation run showing it does not change decisions (the matcher is pure code and never calls the LLM, so decisions are already independent of it).
- Do not promise LLM extraction or LLM explanations in any public copy until a provider is wired in and evaluated.
