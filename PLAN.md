# PLAN: AP Invoice Exception Agent

**Current phase:** Phase 0 · Discovery & shared core
**Phase goal:** validated problem + working skeleton (ingest → audit → eval harness) before any agent work.
**Timeline:** 2026-11-16 → 2027-02-07 (12 weeks, solo). Dates are targets, adjust honestly.

## Milestones
| ID | Target | Milestone | Exit criteria |
|---|---|---|---|
| M0 | 2026-11-29 | Discovery & scaffold | ≥10 interviews booked/done; repo, CI, Supabase, Makefile, docs committed; coding-agent skills installed and local MCP setup verified where supported |
| M1 | 2026-12-13 | Deterministic core | Schemas, ingestion + dedupe, audit chain, match engine v1, synthetic generator v1, eval harness runs |
| M2 | 2026-12-27 | Working product | Upload → extract → match → queue → approve UI; roles + RLS; mock ERP; Figma link |
| M3 | 2027-01-10 | AI added carefully | LLM extraction + explanations, fallback ladder, MCP server, agent checkpoint |
| M4 | 2027-01-24 | Evaluate & harden | Frozen test report, security tests, accessibility pass, backup drill |
| M5 | 2027-02-07 | Pilot & publish | Deployed demo, video, README metrics, 1-3 design-partner trials, go/no-go |

## Task checklist
**Phase 0**
- [ ] (todo) Interview script + 10 target contacts
- [ ] (todo) Repo scaffold, Makefile, CI, pre-commit
- [x] (done 2026-11-14) Run [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md): install project-local skills and verify agent discovery — 14/14 skills installed and listed; see [docs/agent-setup-report.md](docs/agent-setup-report.md). Superpowers pending user action (no `muse` CLI in this environment).
- [x] (done 2026-11-14, partial) Configure Context7, local Supabase and Playwright MCP in the detected coding-agent host; mark GitHub/Figma OAuth pending until authorized — `.mcp.json` template written (credential-free); Playwright MCP handshake verified; Context7 only partially verified (endpoint reachable, handshake timed out); Supabase MCP blocked on Docker daemon.
- [x] (done 2026-11-14) Verify Node 22, pnpm 9, Python 3.12, uv, Docker, Supabase CLI and Make; record actual versions in the setup report — actuals: Node v24.22.1, pnpm 9.15.9, Python 3.12.3, uv 0.13.0, Supabase CLI 3.1.0, Make 4.3, Docker CLI 29.1.3 with daemon BLOCKED (no NET_ADMIN in this VM).
- [ ] (todo) Supabase projects (dev/staging/prod), RLS baseline
- [ ] (todo) Decide ADR-005 (worker hosting)
- [ ] (todo) Accountant/tax reviewer identified

**Phase 1: deterministic core**
- [ ] (todo) Migrations v1 + seed
- [ ] (todo) Upload, SHA-256 dedupe, immutable storage
- [ ] (todo) Audit hash chain + verify
- [ ] (todo) Match engine (PO, GRN, contract, tax/total) + reason codes
- [ ] (todo) Synthetic data generator + frozen test split
- [ ] (todo) Eval harness + baseline (regex/rules) report

**Phase 2: product**
- [ ] (todo) Auth + roles + approval limits + segregation of duties
- [ ] (todo) Invoice list/detail, document viewer with field highlights
- [ ] (todo) Exception queue + evidence panel + decision flow
- [ ] (todo) Mock ERP adapter with idempotency
- [ ] (todo) Dashboard basics

**Phase 3: AI**
- [ ] (todo) LLM client interface + router (free-tier → Ollama → none)
- [ ] (todo) Structured extraction with schema validation and confidence
- [ ] (todo) Agent explanation flow (LangGraph checkpoint) + prompt versioning
- [ ] (todo) MCP server (read-only tools)
- [ ] (todo) Langfuse/log tracing + cost tracking

**Phase 4-5: harden & publish**
- [ ] (todo) Frozen-set eval report + failure gallery
- [ ] (todo) Security test suite, axe + manual a11y pass
- [ ] (todo) Backup/restore drill
- [ ] (todo) Deploy demo, record 2-minute video, write case study
- [ ] (todo) Pilot with design partners; decide continue / pivot

## Feature implementation status
| Feature | Status | Owner | Linked tasks |
|---|---|---|---|
| F1 Upload/dedupe | not started | you | Phase 1 |
| F2 Extraction | not started | you | Phase 3 |
| F3 Match engine | not started | you | Phase 1 |
| F4 Exception queue | not started | you | Phase 2 |
| F5 Approvals/RBAC | not started | you | Phase 2 |
| F6 Audit chain | not started | you | Phase 1 |
| F7 Agent explanations | not started | you | Phase 3 |
| F8 MCP server | not started | you | Phase 3 |
| F9 Mock ERP | not started | you | Phase 2 |
| F10 Eval harness | not started | you | Phase 1 |

## Currently active task
Interview script + target contact list (Phase 0).

## Blockers & dependencies
- Access to 1-3 real design partners/accountant (not yet confirmed).
- ADR-005 hosting decision before M2 deployment.
- Free-tier LLM choice and current quota check before M3.

## Next steps (3-5)
1. Write the interview script; contact 10 AP/finance people.
2. Run the agent/toolchain bootstrap and scaffold repo + Makefile + CI.
3. Start local Supabase; create the first migration with RLS (remote dev project only after explicit setup approval).
4. Build the synthetic invoice generator and evaluation-harness skeleton.
5. Implement the audit chain and SHA-256 dedupe.

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| No design partner | Medium | Medium | Synthetic benchmark + interviews; offer free pilot |
| Free-tier limits/pausing | Medium | Medium | Rules-only mode, dumps, demo video |
| Scope creep (ERP, email, FBR) | High | High | Non-goals in PRD; PR checklist |
| Solo time overrun | Medium | High | Cut F11/F12; keep P0 only |
| Over-claiming accuracy | Low | High | Publish dataset, splits, failure cases |

## Recently completed
- 2026-11-14: Agent bootstrap run (AGENT_BOOTSTRAP.md): 14/14 project skills installed and verified; repo scaffolded (FastAPI health endpoint + Decimal money helpers, 5 pytest tests passing; Next.js scaffold, 1 Vitest test passing, build passes, `make ci` green); v1 core-schema migration written (19 tables, RLS in-migration, syntax-validated, not yet applied — local Supabase blocked on Docker daemon); seven engineering-agent role briefs written to `docs/agents/`; full report in `docs/agent-setup-report.md`.
- 2026-11-14: Project selected; documentation set drafted.
