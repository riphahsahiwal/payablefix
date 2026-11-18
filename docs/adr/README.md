# Architecture Decision Records

Decisions from ARCHITECTURE.md §17. Each ADR is a file
`docs/adr/NNNN-title.md` with context, decision and consequences.

| ID | Decision | Status |
|---|---|---|
| ADR-001 | AI reads, deterministic code decides | Accepted |
| ADR-002 | Supabase + Netlify for free-tier hosting (amended 2026-11-16; was Vercel) | Accepted |
| ADR-003 | Hybrid LLM ladder (hosted free → Ollama → rules) | Accepted as design, **not implemented** |
| ADR-004 | Mock ERP first, ERPNext v2 | Accepted |
| ADR-005 | OCR/API worker hosting | **Open** — see `0005-worker-hosting.md` |

ADRs 001–004 are written from the code and the decision as made.
ADR-006 (Postgres queue instead of Redis/Celery) was dropped: the
evidence is too thin — the `jobs` table exists but no code uses it.
Do not backfill ADRs from memory.
