# MEMORY: Decisions, Lessons, Gotchas

_Append-only. Newest first within each section. Date every entry._

## Decisions
| Date | Decision | Reason |
|---|---|---|
| 2026-11-14 | First flagship = AP Invoice Exception Agent | Best mix of income potential, agentic-AI portfolio signal, and feasibility on current hardware |
| 2026-11-14 | SAD-MPATI not finalised; keep this project independent but reuse audit/eval patterns later | FYP decision pending |
| 2026-11-14 | Supabase free + Vercel for hosting | User preference; all-free stack |
| 2026-11-14 | LLM: hosted free tier (synthetic only) → Ollama → rules-only | Free, resilient, hardware-aware |
| 2026-11-14 | Mock ERP first; ERPNext in v2 | Avoid integration risk in MVP |
| 2026-11-14 | Not an FBR integrator; no transmission in MVP | Licensing and scope |
| 2026-11-14 | Recommended project-local agent tooling: Superpowers; Supabase, LangChain/LangGraph, PaddleOCR and Vercel skills; Context7, local Supabase and Playwright MCP | Reusable coding workflows and current docs; installation and verification remain pending in the target agent environment |
| 2026-11-14 | Bootstrap outcome: 14/14 skills installed at project scope (`.agents/skills/`); scaffold passes `make ci`; v1 migration written but NOT applied (Docker daemon blocked); Superpowers pending (no `muse` CLI here); Context7 handshake unverified; GitHub/Figma OAuth pending | Verified live 2026-11-14 — see `docs/agent-setup-report.md` for the PASS/FAIL/BLOCKED table |

## Lessons learned
- 2026-11-14: Vercel skill names in the bootstrap draft were wrong — the repo names them `vercel-react-best-practices` / `vercel-composition-patterns`, not `react-best-practices` / `composition-patterns`. `npx skills add --list` shows the real names; SETUP.md and AGENTS.md now carry the corrected names.
- 2026-11-14: PaddleOCR's full repo clone is cancelled by the skills CLI (too large). Sparse-clone only `skills/` (`git clone --depth 1 --filter=blob:none --sparse`, `git sparse-checkout set skills`) and install from the local checkout; the 760K sparse checkout is kept under `_bootstrap-logs/paddleocr-src/` because `skills-lock.json` records it as the source.
- 2026-11-14: `uv sync` with an editable package fails in this VM — the isolated build cannot fetch `hatchling`. Fix used: `[tool.uv] package = false` + `PYTHONPATH=src` for running/testing the API (recorded in `apps/api/pyproject.toml`).
- 2026-11-14: Docker CLI installs fine on Ubuntu 24.04 (`apt install docker.io`), but `dockerd` cannot start in this VM — no `NET_ADMIN`, iptables NAT chain creation is denied. Docker-dependent steps (local Supabase, integration tests, Supabase MCP) must run on a machine with working Docker.
- 2026-11-14: `eslint-config-next` 15.5 exports legacy `{ extends }` objects, not flat-config arrays, and its ESM subpath imports fail under pnpm + Node 24. The working setup is a CommonJS `eslint.config.js` using `FlatCompat` from `@eslint/eslintrc`, with `next-env.d.ts` ignored.

## Known gotchas & quirks (pre-identified, verify)
- Agent skills and MCP configuration are host-specific; a written config is not proof of connectivity. Complete OAuth/restart steps manually where required and verify each server.
- Keep developer MCP servers separate from the product's tenant-scoped, read-only `ap-agent-mcp`; never share service-role or production credentials.
- Vercel serverless may not fit PaddleOCR/model weights → separate worker (ADR-005).
- Supabase free projects can pause when inactive and may lack point-in-time backups: keep nightly dumps and a demo video.
- Free LLM tiers may use submitted data and have rate limits: synthetic data only.
- 2 GB VRAM: local LLMs run mostly on CPU; keep Ollama for narrow tasks.

## Failed approaches
_(format: Tried X → failed because Y → instead we did Z)_

## Third-party bugs & workarounds
_(none yet)_

## Tech debt list
| Item | Impact | Plan |
|---|---|---|
| Urdu-English OCR unbenchmarked | Unknown accuracy on local docs | v2 benchmark |
| No SSE; polling only | Slight UX lag | v2 |
| Single worker | Throughput limit | acceptable for demo |

## User / stakeholder preferences
- Everything free-tier where possible.
- Portfolio goal: agentic AI engineer; show evals, guardrails, HITL, MCP.
- Wants markdown docs kept in sync with code.
