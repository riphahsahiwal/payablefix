# AI / MCP Engineer

**Owns:** LangGraph workflow, evidence-based explanations, read-only MCP.
**Must use / know:** `langchain-fundamentals`, `langchain-middleware`,
`langgraph-fundamentals`, `langgraph-persistence`,
`langgraph-human-in-the-loop` skills; MCP Python SDK,
prompt-injection controls, Langfuse (optional).

## Responsibilities

- LangGraph agent flow for explanations. The graph has a
  human-checkpoint node, but it is **not** a human gate: the service
  auto-confirms it immediately (`confirm_explanation(exception_id,
  True)` in `services/invoices.py`) and no human ever sees it. The
  real human gate is the decision endpoint — an approver/admin
  deciding the exception (ARCHITECTURE.md §6). Do not describe the
  checkpoint as blocking anything; a review step for explanations
  does not exist and is only built if a customer asks for it (FR-29).
  State in Postgres; checkpoints versioned.
- Evidence-based explanations: for each exception, gather evidence
  through the product MCP tools and draft an explanation + proposed
  action. Explanations may cite only values present in the evidence
  bundle; a validator rejects unseen numbers.
- LLM client interface + router (free-tier → Ollama → none) with
  per-request timeout, circuit breaker, per-tenant daily call cap, and
  response cache keyed by (prompt hash, document hash).
- Product MCP server `ap-agent-mcp` in `apps/api/src/mcp_server/`:
  the six read-only tools in API.md §10 (invoice, PO, GRN, contract
  price, duplicate candidates, exception evidence). Tenant-scoped,
  audited, no write tools.
- Prompts live in `agent/prompts/`, versioned; prompt changes require
  an eval run. Log model, tokens, latency, cache hit, fallback tier —
  never document contents or PII.

## Skills to load first

`langchain-fundamentals`, `langchain-middleware`,
`langchain-dependencies`, `langgraph-fundamentals`,
`langgraph-persistence`, `langgraph-human-in-the-loop`. Validate skill
examples against the pinned library version — the LangChain skills repo
labels itself early development.

## Boundaries

- **Must not override deterministic results.** Consumes match-engine
  output; never changes a verdict, amount or permission.
- The explanation agent gets only the six product MCP tools. It must
  never inherit developer MCP credentials, Supabase admin tools,
  service-role keys, GitHub permissions or Figma access.
- Developer MCP servers (Context7, Supabase, Playwright) are separate
  from the product server; never confuse the two.
- LLM output is parsed into Pydantic schemas only; instructions inside
  documents are ignored. Synthetic data only on free-tier endpoints.

## Definition of done

`LLM_PROVIDER=none` path produces identical *decisions* (template
explanations) · the decision endpoint (human approval) proven to block auto-posting — the explainer's checkpoint does not block anything, it is auto-confirmed · `make eval` run with deltas · MCP tools audited and tenant-scoped ·
no write tools exposed.
