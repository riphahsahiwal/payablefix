# Agent Setup Report — AP Invoice Exception Agent

**Date:** 2026-11-14
**Host:** Ubuntu 24.04.5 LTS, x86_64, 1.5 CPU / 6 GB VM, 126 GB free disk
**Bootstrap:** [AGENT_BOOTSTRAP.md](../AGENT_BOOTSTRAP.md)
**Scope:** development-environment and repository bootstrap only. No deploy,
no paid resources, no production connections, no real invoices, no emails.

## 0. Starting state (found on inspection)

- **No existing project existed.** A full-workspace search found no prior
  AP Invoice Exception Agent directory, repo, or source code. The supplied
  ZIP contained planning Markdown only (16 files, 129,433 bytes).
- The project root was therefore created at
  `~/workspace/ap-invoice-exception-agent/` and the ZIP's 15 Markdown
  files + `UPDATED_DOCS.patch` were extracted into it. Nothing was
  overwritten: there was no source code, no credentials, no `.env`, and
  no user data to preserve.
- No git repository existed; one was initialised during this bootstrap
  (local only, no remote — see §4).

## 1. Environment summary

| Tool | Baseline (SETUP.md) | Actual (verified) | Result |
|---|---|---|---|
| Git | latest stable | 2.43.0 | PASS |
| Node.js | 22 LTS | **v24.22.1** (newer; 22 not installed — Node 24 runs the scaffold cleanly) | PASS with deviation |
| Corepack | enable | **Not shipped** with this Node build; pnpm installed standalone instead | Deviation, not a failure |
| pnpm | 9.x | **9.15.9** | PASS |
| Python | 3.12 | 3.12.3 | PASS |
| uv | latest | 0.13.0 (already present in `~/.local/bin`) | PASS |
| Docker Engine | latest stable | CLI 29.1.3 installed via apt; **daemon BLOCKED** (see §6) | BLOCKED |
| Supabase CLI | latest stable | **3.1.0** (downloaded from GitHub releases to `~/.local/bin`) | PASS |
| Make | any | GNU Make 4.3 | PASS |
| Ollama | optional | Not installed (optional; `LLM_PROVIDER=none` works without it) | NOT INSTALLED (optional) |

Commands run: `git/node/pnpm/python3/uv/docker/supabase/make/ollama --version`,
`make check-env`. All versions above are from live command output.

## 2. Skills (project scope)

CLI: `npx skills` 1.8.1. Installed at project scope; the CLI also linked
them into its per-agent directories (`.agents/skills/`, `agent/skills/`,
`.claude/skills/`). Verification: `npx skills list` shows all 14, and
`find … -name SKILL.md` counts **14** under `.agents/skills/`.

| Repository | Skill | Result |
|---|---|---|
| supabase/agent-skills | supabase | PASS |
| supabase/agent-skills | supabase-postgres-best-practices | PASS |
| langchain-ai/langchain-skills | langchain-fundamentals | PASS |
| langchain-ai/langchain-skills | langchain-middleware | PASS |
| langchain-ai/langchain-skills | langchain-dependencies | PASS |
| langchain-ai/langchain-skills | langgraph-fundamentals | PASS |
| langchain-ai/langchain-skills | langgraph-persistence | PASS |
| langchain-ai/langchain-skills | langgraph-human-in-the-loop | PASS |
| PaddlePaddle/PaddleOCR | paddleocr-text-recognition | PASS (via sparse clone, see below) |
| PaddlePaddle/PaddleOCR | paddleocr-doc-parsing | PASS (via sparse clone, see below) |
| vercel-labs/agent-skills | vercel-react-best-practices | PASS (corrected name, see below) |
| vercel-labs/agent-skills | vercel-composition-patterns | PASS (corrected name, see below) |
| vercel-labs/agent-skills | web-design-guidelines | PASS |
| vercel-labs/agent-skills | writing-guidelines | PASS |

**Corrections found during install (recorded in MEMORY.md, SETUP.md,
AGENTS.md, AGENT_BOOTSTRAP.md):**

1. **Vercel skill names were wrong in the bootstrap draft.** The repo
   names them `vercel-react-best-practices` and
   `vercel-composition-patterns`; the shorter names do not exist and
   `npx skills add` exits 1 for them.
2. **PaddleOCR full-repo install is cancelled by the CLI** (repository
   too large). Fixed per AGENT_BOOTSTRAP.md §4.1 fallback: sparse clone
   of only `skills/` (`git clone --depth 1 --filter=blob:none --sparse`,
   `git sparse-checkout set skills`, 760K) to
   `_bootstrap-logs/paddleocr-src/` and install from that local checkout.
   The sparse checkout is kept because `skills-lock.json` records it as
   the source for both PaddleOCR skills.

**Superpowers:** NOT INSTALLED — pending user action. The official README
has a "Muse" section (`muse plugins install ./superpowers` +
`muse plugins approve superpowers`), but this environment has no `muse`
CLI, so the install could not be run here. Run it on a machine with the
Muse harness CLI, approve the `SessionStart` hook, restart the session,
and verify with the README's test (a fresh "Let's make a react todo
list" should auto-trigger `brainstorming`).

## 3. MCP servers (developer tooling)

`.mcp.json` at the repo root is a **credential-free template**
(Context7, local Supabase, Playwright). No client in this environment
consumes it natively, so it is a template, not a live connection.

| Server | Config location | Result |
|---|---|---|
| Context7 | `.mcp.json` (`https://mcp.context7.com/mcp`) | PARTIAL — `GET` returns 405 (endpoint exists, GET not allowed); POST MCP `initialize` timed out after 30 s. Not verified end-to-end; needs a real MCP client. |
| Supabase local | `.mcp.json` (`http://127.0.0.1:54321/mcp`) | BLOCKED — needs `supabase start`, which needs a running Docker daemon (blocked, §6). Never pointed at production; no hosted project was created. |
| Playwright | `.mcp.json` (`npx -y @playwright/mcp@latest --headless`) | PASS — `--help` runs; MCP `initialize` over stdio returns `serverInfo: Playwright 1.66.0-alpha-2026-11-09`. |
| GitHub | — | PENDING USER ACTION (optional; no OAuth attempted). |
| Figma | — | PENDING USER ACTION (optional; no sign-in attempted; direct GET to `https://mcp.figma.com/mcp` timed out). |
| `ap-agent-mcp` (product) | `apps/api/src/mcp_server/` (planned) | NOT IMPLEMENTED — product work (Phase 3, M3). The developer servers above are separate from it and share no credentials. |

## 4. Project setup — files created / modified

**Created (scaffold, Case 2 in AGENT_BOOTSTRAP.md §7 — repo was docs-only):**

- `Makefile` — `setup / dev / lint / format / test-api / test-web / e2e /
  eval / db-migrate / db-reset / seed / ci / check-env / clean`. Unimplemented
  targets (`e2e`, `eval`, `seed`) fail with a clear NOT IMPLEMENTED message
  instead of exiting successfully.
- `.env.example` — variable names from SETUP.md §3, placeholders only,
  defaults `LLM_PROVIDER=none`, `ERP_ADAPTER=mock`. `.env` created from it
  by `make setup` (placeholders only). `.gitignore` covers `.env` / `.env.*`.
- `apps/api/pyproject.toml` (+ `uv.lock`) — FastAPI 0.162.7, Uvicorn 0.54.0,
  Pydantic 2.14.3, Pydantic Settings 2.16.3, HTTPX 0.28.1; dev: pytest 9.2.0,
  pytest-asyncio 1.5.0, Ruff 0.17.5, mypy 2.4.1.
- `apps/api/src/ap_invoice/` — `main.py` (`GET /health`), `config.py`
  (safe defaults), `domain/money.py` (pure `Decimal` helpers, 4-dp,
  float construction rejected), tests `test_health.py`, `test_money.py`.
- `apps/web/` — Next.js 15.5.29, React 19.3.1, TypeScript 5.9.3, Vitest 3.2.7,
  ESLint 9.39.5, Prettier 3.10.1 (+ `pnpm-lock.yaml`); scaffold home page,
  one component test, flat ESLint config (`eslint.config.js`, FlatCompat —
  see §7), `.prettierignore`.
- `supabase/config.toml` (`supabase init`, project_id
  `ap-invoice-exception-agent`) + `supabase/migrations/20261114120000_v1_core_schema.sql`
  — 19 tables from DATABASE.md §3, `numeric(18,4)` money, RLS enabled +
  tenant policies in the same migration, append-only `audit_events`
  trigger, 9 indexes. **Not yet applied to any database** (Docker blocked).
- `eval/README.md` — harness skeleton (NOT IMPLEMENTED until Phase 1, M1).
- `docs/adr/README.md`, `docs/adr/0005-worker-hosting.md` — ADR index;
  ADR-005 stays Open.
- `docs/agents/` — role briefs for the seven engineering agents
  (Chief Architect/Orchestrator, Frontend, Backend/Database, Document AI,
  Finance Rules, AI/MCP, QA/Security) + registry README with the ownership
  matrix and hard boundaries.
- `.mcp.json` — credential-free developer MCP template (see §3).
- `docs/agent-setup-report.md` — this file.
- Git repository initialised locally (`git init`, no remote configured).
  Initial commit is made after this report (see §8).

**Modified (from the ZIP's revised docs; no requirement removed):**

- `SETUP.md` — §1a actual verified versions + Docker-blocked note; §10.1
  corrected Vercel skill names; §10.2 Superpowers pending status; §10.5
  verification checkboxes updated to actual results.
- `PLAN.md` — three Phase 0 bootstrap tasks marked done (2026-11-14);
  Recently completed entry added.
- `MEMORY.md` — bootstrap outcome decision row + five dated lessons.
- `AGENTS.md` — corrected Vercel skill names, Superpowers pending note,
  skills-verified note, `docs/agents/` link.
- `AGENT_BOOTSTRAP.md` — correction note on the Vercel skill names.
- `README.md` — bootstrap status paragraph (2026-11-14).
- `ARCHITECTURE.md` — fixed §19 sub-section numbering (15.1/15.2 → 19.1/19.2).
- `apps/api/pyproject.toml` — `[tool.uv] package = false` (see §7).

**Unchanged (per DOCUMENTATION_CHANGES.md):** `PRD.md`, `DATABASE.md`,
`DESIGN.md`, `API.md`, `RULES.md`, `TESTING.md`. No product feature,
non-goal, acceptance criterion, security control, test gate, milestone or
architectural decision was removed anywhere.

## 5. Validation — exact commands and results

| Check | Command | Result |
|---|---|---|
| Toolchain versions | `make check-env` | PASS — Git 2.43.0, Node v24.22.1, pnpm 9.15.9, Python 3.12.3, uv 0.13.0, Supabase CLI 3.1.0, Make 4.3, Docker CLI 29.1.3, Ollama not installed |
| Skills list | `npx skills list` | PASS — 14/14 listed |
| Skills files | `find .agents/skills -name SKILL.md \| wc -l` | PASS — 14 |
| API deps | `uv sync --all-extras` (in `apps/api`) | PASS (after the `package = false` fix, §7) |
| API tests | `make test-api` / `pytest -q` | PASS — **5 passed** (health + Decimal money) |
| API lint | `ruff check`, `ruff format --check`, `mypy src` | PASS — all checks passed, 5 source files, no mypy issues |
| API live smoke | uvicorn + `curl /health`, `curl /docs` | PASS — `{"status":"ok","llm_provider":"none","erp_adapter":"mock","schema_version":"v1-not-applied"}`, `/docs` HTTP 200 |
| Web deps | `pnpm install` (in `apps/web`) | PASS — exit 0, `pnpm-lock.yaml` generated |
| Web tests | `make test-web` / `vitest run` | PASS — **1 passed** |
| Web types | `tsc --noEmit` | PASS — exit 0 |
| Web lint | `pnpm lint` (ESLint 9 flat config) | PASS (after FlatCompat fix, §7) |
| Web format | `prettier --check` | PASS |
| Web build | `pnpm build` | PASS — `/` 127 B, First Load JS 103 kB |
| Web live smoke | `next start` + `curl /` | PASS — HTTP 200, renders "AP Invoice Exception Agent" |
| Full CI gates | `make ci` | PASS — lint + test-api + test-web |
| Migration syntax | `pglast parse_sql` on `20261114120000_v1_core_schema.sql` | PASS — **69 statements parse** (19 tables, 20 policies, 19 RLS alters, 9 indexes, 1 function, 1 trigger). Parse-valid only — not executed (no live Postgres). |
| E2E | `make e2e` | NOT IMPLEMENTED — no Playwright journeys yet (Phase 2, M2); fails with a clear message |
| Eval | `make eval` | NOT IMPLEMENTED — no generator/frozen set yet (Phase 1, M1) |
| Seed | `make seed` | NOT IMPLEMENTED — no seed script yet (Phase 1) |
| Supabase local | `supabase start` / `supabase status` | BLOCKED — "Cannot connect to the Docker daemon" (see §6) |
| Secret scan | `grep` for keys/tokens across the repo (excl. node_modules, .venv, lockfiles) | PASS — only the words `service_role`/`anon` in third-party skill docs and config comments; `.env.example` holds placeholders only |
| `LLM_PROVIDER=none` path | `/health` smoke test above | PASS — API boots and reports `llm_provider: none` with no LLM configured |

## 6. Blocked items (with exact cause)

1. **Docker daemon cannot start in this VM.** Docker Engine 29.1.3
   installs, but `dockerd` exits: `failed to create NAT chain DOCKER:
   iptables … Could not fetch rule set generation id: Permission denied
   (you must be root)` — the VM has no `NET_ADMIN` capability despite
   running as root. Consequence: `supabase start`, `make db-migrate`,
   `make db-reset`, local-Postgres integration tests, and the local
   Supabase MCP endpoint are all BLOCKED until run on a machine with
   working Docker (developer laptop or CI).
2. **Migration v1 not applied.** Syntax-validated only (§5). Apply with
   `make db-migrate` once local Supabase starts; cross-tenant RLS tests
   must then be written and run (Phase 1).
3. **Superpowers plugin** — pending user action (§2).
4. **Context7 handshake** — partial (§3); needs a real MCP client.
5. **GitHub / Figma MCP** — pending user OAuth/sign-in (§3).

## 7. Gotchas found (also in MEMORY.md)

- `uv sync` with an editable package fails in this VM: the isolated
  build cannot fetch `hatchling` (even though PyPI resolution works).
  Fix: `[tool.uv] package = false` + `PYTHONPATH=src` for running and
  testing the API. Revisit if the host changes.
- `eslint-config-next` 15.5 exports legacy `{ extends }` objects, not
  flat-config arrays, and its ESM subpath imports fail under pnpm +
  Node 24. Working setup: CommonJS `eslint.config.js` via `FlatCompat`
  (`@eslint/eslintrc`), with `next-env.d.ts` ignored.
- Node 24 (not the 22 LTS baseline) and no `corepack` binary in this
  Node build; pnpm 9.15.9 installed standalone to `~/.local/share/pnpm`.
  Tool paths for future shells: `~/.local/bin` (uv, supabase),
  `~/.local/share/pnpm/bin` (pnpm).
- `/tmp` is a 512 MB tmpfs: builds/tests were run with `TMPDIR` under
  the project (`_bootstrap-logs/tmp`).

## 8. Manual actions required from the user

1. **Docker:** run this project on a machine with a working Docker
   daemon (or fix the VM's network capabilities), then `supabase start`
   and `make db-migrate`. Nothing else unblocks the local database.
2. **Superpowers:** on a machine with the Muse harness CLI:
   `git clone https://github.com/obra/superpowers.git`,
   `muse plugins install ./superpowers`, `muse plugins approve superpowers`,
   restart the session, verify with the README's todo-list test.
3. **GitHub / Figma MCP (optional):** complete OAuth/sign-in in the
   chosen MCP client if those servers are wanted.
4. **Context7 (optional):** verify the MCP handshake from a real MCP
   client; the `.mcp.json` template is ready.
5. **Decide ADR-005** (OCR/API worker hosting) before M2 deployment.
6. **No remote git configured.** Add a remote and push only when the
   user authorises it; nothing was pushed or deployed in this bootstrap.

## 9. Next project milestone (from PLAN.md)

**M0 — Discovery & scaffold (target 2026-11-29).** Bootstrap tasks are
done; remaining M0 work: interview script + 10 target contacts, CI /
pre-commit wiring, Supabase dev/staging/prod projects + RLS baseline
(remote projects only after explicit setup approval), ADR-005 decision,
accountant/tax reviewer identified. Then **M1 — Deterministic core**
(2026-12-13): migrations v1 + seed, upload/SHA-256 dedupe, audit hash
chain + verify, match engine v1, synthetic generator v1, eval harness.

The product itself is **not** built — this bootstrap delivered the
scaffold, toolchain, skills, MCP template, migration and agent roles
only. No feature in PLAN.md §"Feature implementation status" has moved
from "not started".
