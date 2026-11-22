# SETUP: AP Invoice Exception Agent

> Versions below are the planned baseline. **Verify at install time, then pin in lockfiles and update this table.**

## 1. Prerequisites
| Tool | Version (baseline) | Notes |
|---|---|---|
| Git | latest stable | |
| Node.js | 22 LTS | via `nvm`/`fnm` |
| pnpm | 9.x | `corepack enable` |
| Python | 3.12 | via `pyenv`/`uv` |
| uv (or pip-tools) | latest | lockfile management |
| Docker Desktop / Engine | latest stable | Supabase local + API container |
| Supabase CLI | latest stable | local stack + migrations |
| Ollama (optional) | latest stable | local fallback LLM |
| Make | any | task runner |
No Xcode, Android Studio, JDK or Flutter needed (web only).

### 1a. Actual installed versions (verified 2026-11-14, Ubuntu 24.04 x86_64)

See [docs/agent-setup-report.md](docs/agent-setup-report.md) for the full
verification log. Summary: Git 2.43.0, **Node.js v24.22.1** (newer than the
22 LTS baseline; the 22 baseline was not downgraded to — Node 24 runs the
scaffold cleanly), **pnpm 9.15.9** (installed standalone; this Node build
ships no `corepack` binary, so Corepack is not used), Python 3.12.3,
uv 0.13.0, Supabase CLI 3.1.0, Make 4.3, Docker CLI 29.1.3 with the
**daemon BLOCKED** (see below), Ollama not installed (optional).

Pinned application dependencies: FastAPI 0.162.7, Uvicorn 0.54.0,
Pydantic 2.x (see `apps/api/uv.lock`); Next.js 15.5.x, React 19.1.x,
TypeScript 5.9.3 (see `apps/web/pnpm-lock.yaml`).

**Docker daemon BLOCKED on this machine:** Docker Engine 29.1.3 installs,
but `dockerd` cannot start — it fails creating the bridge/NAT iptables
chain with "Permission denied (you must be root)" because this VM has no
`NET_ADMIN` capability. Until Docker runs (developer laptop or CI),
`supabase start`, local-DB migrations, integration tests against local
Postgres, and the local Supabase MCP endpoint are all BLOCKED. The v1
migration was syntax-validated with `pglast` instead (69 statements) and
is NOT yet applied to any database.

## 2. Clone & install
```bash
git clone <repo-url> ap-invoice-agent && cd ap-invoice-agent
cp .env.example .env
make setup        # uv sync + pnpm install
```

## 3. Environment variables (names only)
| Name | Description |
|---|---|
| `APP_ENV` | `dev` / `staging` / `prod` |
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_ANON_KEY` | Public anon key (browser-safe) |
| `SUPABASE_SERVICE_ROLE_KEY` | **Server only**, bypasses RLS |
| `DATABASE_URL` | Postgres connection string |
| `STORAGE_BUCKET` | Originals bucket name |
| `LLM_PROVIDER` | `gemini_free` / `ollama` / `none` |
| `LLM_API_KEY` | Hosted provider key (synthetic-data use only) |
| `LLM_MODEL` | Hosted model id |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL` | Local fallback |
| `LLM_DAILY_CALL_CAP` | Per-tenant call limit |
| `OCR_ENGINE` | `text_layer` / `paddleocr` |
| `ERP_ADAPTER` | `mock` (v2: `erpnext`) |
| `LANGFUSE_*` | Optional tracing keys |
| `NEXT_PUBLIC_API_BASE_URL` | API base for browser |
Never commit `.env`. Rotate any key that was ever committed.

## 4. Backend & local services
```bash
supabase start            # local Postgres/Auth/Storage (Docker)
make db-migrate           # apply supabase/migrations
make seed                 # synthetic data
make dev                  # api :8000, web :3000
# optional local LLM
ollama pull <small-model> # pick a small quantised model; confirm licence
```

## 5. Running
- **Browsers:** open http://localhost:3000. Test in Chrome + one other engine.
- **Mobile browser:** use the device on the same network with the machine's LAN IP (`next dev -H 0.0.0.0`), or browser device emulation.
- **API docs:** http://localhost:8000/docs
- No simulators/signing/provisioning needed.

## 6. Hosting setup (demo)
Vercel: connect repo, set `apps/web` as root, add env vars. API/worker container host: **TBD (ADR-005)**. Supabase: separate staging and prod projects; never reuse dev keys.

## 7. First-run checklist
- [ ] `make setup` succeeds
- [ ] `supabase start` healthy
- [ ] `make db-migrate && make seed` complete
- [ ] `make dev` serves web and API
- [ ] Log in with seeded demo user
- [ ] Upload a seeded sample invoice → reaches `matched` or `exception`
- [ ] `make test-api` passes
- [ ] Works with `LLM_PROVIDER=none`

## 8. Common errors & fixes
| Symptom | Fix |
|---|---|
| `supabase start` fails | Ensure Docker running; free ports 54321-54324 |
| Migration fails | `make db-reset` (dev only), then re-apply |
| `401` from API | Token expired/cookie blocked; re-login; check `SUPABASE_URL` |
| PaddleOCR install/size issues | Use `OCR_ENGINE=text_layer` for dev; run OCR in the Docker worker |
| Ollama very slow | Use smaller model; limit to explanations; or `LLM_PROVIDER=none` |
| CORS errors | Check API allowed origins and `NEXT_PUBLIC_API_BASE_URL` |
| RLS returns empty lists | Confirm membership row exists for the user/tenant |

## 9. Debugging & troubleshooting
- **Logs:** API `docker compose logs -f api` or terminal; JSON logs, filter by `request_id`. Web: browser console + Next.js terminal. Set `LOG_LEVEL=DEBUG` in dev only.
- **Debuggers:** VS Code Python debugger (`debugpy`) attached to the API container; browser DevTools + React DevTools for UI.
- **Network inspection:** browser Network tab; for API↔provider calls use `mitmproxy` or Proxyman/Charles in dev with synthetic data only.
- **SQL:** `supabase db` / `psql $DATABASE_URL`; use `EXPLAIN ANALYZE` for slow queries; check RLS with `set role` tests.
- **Build/dependency errors:** `rm -rf node_modules .next && pnpm install`; `uv sync --reinstall`; Docker `docker compose build --no-cache`.
- **Crash reporting:** Sentry free tier is optional (scrub PII); otherwise rely on structured logs + Langfuse traces for agent runs.
- **Performance:** Python `py-spy`/`cProfile` for extraction; Lighthouse for web; check LLM latency in `llm_calls`.
- **Reproducing production bugs:** copy the `request_id`, fetch related `audit_events` and `extraction_runs`, replay the stored document hash against the same `engine_version` and `rules_version` locally, add a regression test.
- **Backups/restore drill:** no scheduled backup exists and no hosted backup has ever been taken (founder deferral 2026-11-16, still in force). Local backup/restore tooling is verified on the dev DB only; a restore drill runs only when the founder authorises it — see `docs/recovery/`.

## 10. Coding-agent skills and MCP setup

This section configures the **development agent**, not the MCP server exposed by the finished AP product. For the complete host-aware install, safety checks and verification flow, follow [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md).

### 10.1 Project-local Agent Skills

Use `npx skills add` from the repository root. Skills should be installed at project scope by default; do not use global installation unless the user explicitly requests it.

```bash
# Supabase and PostgreSQL
npx skills add supabase/agent-skills --skill supabase --yes
npx skills add supabase/agent-skills --skill supabase-postgres-best-practices --yes

# LangChain / LangGraph
npx skills add langchain-ai/langchain-skills --skill langchain-fundamentals --yes
npx skills add langchain-ai/langchain-skills --skill langchain-middleware --yes
npx skills add langchain-ai/langchain-skills --skill langchain-dependencies --yes
npx skills add langchain-ai/langchain-skills --skill langgraph-fundamentals --yes
npx skills add langchain-ai/langchain-skills --skill langgraph-persistence --yes
npx skills add langchain-ai/langchain-skills --skill langgraph-human-in-the-loop --yes

# PaddleOCR document skills
npx skills add PaddlePaddle/PaddleOCR --skill paddleocr-text-recognition --yes
npx skills add PaddlePaddle/PaddleOCR --skill paddleocr-doc-parsing --yes

# Vercel frontend and documentation skills
# NOTE (verified 2026-11-14): the skill names in the vercel-labs repo are
# `vercel-react-best-practices` and `vercel-composition-patterns` — the
# shorter names in earlier drafts of this file do not exist in the repo
# and `npx skills add` exits 1 for them. Use the names below.
npx skills add vercel-labs/agent-skills --skill vercel-react-best-practices --yes
npx skills add vercel-labs/agent-skills --skill vercel-composition-patterns --yes
npx skills add vercel-labs/agent-skills --skill web-design-guidelines --yes
npx skills add vercel-labs/agent-skills --skill writing-guidelines --yes
```

Official sources: [Supabase Agent Skills](https://github.com/supabase/agent-skills), [LangChain Skills](https://github.com/langchain-ai/langchain-skills), [PaddleOCR Skills](https://github.com/PaddlePaddle/PaddleOCR/tree/main/skills), [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills), [Skills CLI](https://github.com/vercel-labs/skills).

The LangChain Skills repository currently identifies itself as early development. Check examples against the pinned installed libraries. PaddleOCR skill installation does not install or configure the PaddleOCR runtime; the OCR worker's Python dependencies and CPU compatibility must be handled separately.

### 10.2 Superpowers plugin

Install [obra/superpowers](https://github.com/obra/superpowers) using the official installation instructions for the detected coding-agent host. The supported workflow includes brainstorming, writing plans, TDD, systematic debugging, subagent development, code review and verification. It is a host plugin, not a Python or Node runtime dependency. Some hosts require a UI action, account authorization or restart; mark those as pending until confirmed.

**Status 2026-11-14 — PENDING USER ACTION.** The official README has a
"Muse" section (`muse plugins install ./superpowers` + `muse plugins approve superpowers`),
but this environment has no `muse` CLI, so the install could not be run
here. Run it on a machine with the Muse harness CLI (clone
https://github.com/obra/superpowers.git first), approve the
`SessionStart` hook, restart the session, and verify with the README's
test ("Let's make a react todo list" should auto-trigger `brainstorming`).

### 10.3 Development MCP servers

| Server | Purpose | Setup |
|---|---|---|
| Context7 | Current framework/library documentation | [Official setup](https://context7.com/docs/installation); remote endpoint `https://mcp.context7.com/mcp` |
| Supabase local MCP | Development schema/data assistance | Start local Supabase first; use the MCP endpoint printed by `supabase status` (commonly `http://localhost:54321/mcp`) |
| Playwright MCP | Browser interaction and inspection | [Official guide](https://playwright.dev/docs/getting-started-mcp); command `npx @playwright/mcp@latest` |
| GitHub MCP (optional) | Issues, pull requests and CI | [Official server](https://github.com/github/github-mcp-server); complete OAuth/least-privilege authorization in the selected client |
| Figma MCP (optional) | Design context and design-system inspection | [Official guide](https://developers.figma.com/docs/figma-mcp-server/); remote endpoint `https://mcp.figma.com/mcp`, sign-in required |

Configure these using the coding agent's **native** MCP settings. The following is a template only; client formats vary. Do not put tokens or keys in it.

```json
{
  "mcpServers": {
    "context7": { "url": "https://mcp.context7.com/mcp" },
    "supabase-local": { "url": "http://127.0.0.1:54321/mcp" },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest", "--headless"]
    }
  }
}
```

The local Supabase URL must match the actual `supabase status` output. Use Supabase MCP only against local development or an explicitly read-only development project. Never connect it to production.

### 10.4 Product MCP is separate

The application's `ap-agent-mcp` server is implemented inside `apps/api/src/mcp_server/` and exposes only the six read-only tools defined in [API.md](API.md). It is tenant-scoped and audited. Do not confuse this product-facing server with developer MCP tools such as Supabase, Context7, GitHub or Playwright. The product agent must not receive database administration, approval, rejection, posting or payment tools.

### 10.5 Verification

- [x] Skills appear in the Skills CLI list and their `SKILL.md` files are discoverable by the coding agent. — **Verified 2026-11-14:** 14/14 skills listed by `npx skills list`, 14 `SKILL.md` files under `.agents/skills/` (plus CLI-managed copies under `agent/skills/` and `.claude/skills/`).
- [x] MCP configuration parses in the selected coding-agent client. — `.mcp.json` is a credential-free template (Context7, local Supabase, Playwright); no client here consumes it natively, so it is a template, not a live connection.
- [ ] Context7 works if configured. — **Partial:** `GET https://mcp.context7.com/mcp` returns 405 (endpoint exists, GET not allowed); a POST MCP `initialize` timed out after 30s. Not verified end-to-end; needs a real MCP client.
- [ ] Supabase MCP resolves to local/development only. — **Blocked:** needs `supabase start`, which needs a running Docker daemon (blocked on this machine).
- [x] Playwright MCP can open a local/test page. — **Verified:** `npx -y @playwright/mcp@latest --help` runs and an MCP `initialize` handshake over stdio returns `serverInfo: Playwright 1.66.0-alpha-2026-11-09`.
- [ ] GitHub/Figma sign-ins are marked pending until user authorization succeeds. — **Pending user action** (both optional; no OAuth attempted).
- [x] No secret appears in a tracked config or Git diff. — **Verified 2026-11-14:** secret scan found only the words `service_role`/`anon` in third-party skill docs and config comments; `.env.example` holds placeholders only.

Do not claim a skill or MCP server is installed merely because a configuration file was written. Test discovery and connectivity and record results in `docs/agent-setup-report.md`.
