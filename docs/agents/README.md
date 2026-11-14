# Engineering agents — registry

Seven specialist roles from AGENT_BOOTSTRAP.md §11. In this host (Muse),
each role is a subagent brief: spawn it with the role file's contents as
its instruction, plus the concrete task. One owner per shared file/area;
review cross-agent changes before merging them.

| Role | Brief | Owns |
|---|---|---|
| Chief Architect / Orchestrator | [chief-architect-orchestrator.md](chief-architect-orchestrator.md) | Scope, interfaces, dependencies, ADRs, handoffs, integration |
| Frontend Engineer | [frontend-engineer.md](frontend-engineer.md) | `apps/web/`, UI, forms, queues, PDF viewer, accessibility |
| Backend / Database Engineer | [backend-database-engineer.md](backend-database-engineer.md) | `apps/api/`, Supabase, Postgres, auth, RLS, migrations |
| Document AI Engineer | [document-ai-engineer.md](document-ai-engineer.md) | PDF extraction, OCR, extraction schema, provenance |
| Finance Rules Engineer | [finance-rules-engineer.md](finance-rules-engineer.md) | Match engine, tax/total rules, duplicate detection, reason codes |
| AI / MCP Engineer | [ai-mcp-engineer.md](ai-mcp-engineer.md) | LangGraph workflow, evidence-based explanations, read-only MCP |
| QA / Security Engineer | [qa-security-engineer.md](qa-security-engineer.md) | Test strategy, security, adversarial cases, CI, release verification |

## Hard boundaries (all roles)

- **AI never makes financial decisions.** Matching, tax arithmetic,
  tolerances, duplicate rules, approval eligibility and posting
  eligibility are deterministic code owned by the Finance Rules Engineer.
- The AI/MCP Engineer consumes deterministic results but must not
  override them. The explanation agent has no write tools.
- The QA/Security Engineer can block any change that violates project
  security or the false-auto-approval gate (rate must be 0).
- Human approval is required before the mock ERP draft-posting action.
- Every state change writes an `audit_events` row in the same transaction.
- Synthetic data only in development; never send real documents to a
  free-tier LLM endpoint. Never commit secrets.
- The system must work with `LLM_PROVIDER=none`.

## How to run a role

1. Read the role brief below and the project docs it names.
2. Load the skills it names before touching its area.
3. Work only inside its owned area; hand off anything outside it to the
   Orchestrator instead of editing another role's files.
4. Finish with: files changed, commands run with results, and what is
   still blocked.
