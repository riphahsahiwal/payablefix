# Architecture Decision Records

Decisions from ARCHITECTURE.md §17. Each ADR is a file
`docs/adr/NNNN-title.md` with context, decision and consequences.

| ID | Decision | Status |
|---|---|---|
| ADR-001 | AI reads, deterministic code decides | Accepted |
| ADR-002 | Supabase + Vercel for free-tier MVP | Accepted |
| ADR-003 | Hybrid LLM ladder (hosted free → Ollama → rules) | Accepted |
| ADR-004 | Mock ERP first, ERPNext v2 | Accepted |
| ADR-005 | OCR/API worker hosting | **Open** — see `0005-worker-hosting.md` |
| ADR-006 | Postgres queue instead of Redis/Celery | Accepted |
| ADR-008 | Approved invoices are terminal for direct correction | Accepted |

ADR files for the accepted decisions are written when the corresponding
area is implemented (Phase 1+). Do not backfill ADRs from memory — write
them from the code and the decision as made.
