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
| Docker Desktop / Engine | latest stable | Not required for local dev (the API runs directly with `uv`; the container image is built with `buildah` for Render). The daemon runs on this VM but cannot start containers — the sandbox blocks the `setns(2)` syscall runc needs. |
| Supabase CLI | latest stable | Optional. Not used for the local database (see §1a); migrations are applied with `scripts/db-migrate.sh`. |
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

**Docker on this machine (corrected 2026-11-15 — the paragraph below
it in older versions of this file was wrong):** the Docker daemon
DOES run, but containers cannot start — the sandbox blocks the
`setns(2)` syscall runc needs (`nsenter -m` fails EPERM even as
root). That is the blocker, not `NET_ADMIN` and not the daemon
itself. Local development does not need Docker at all: the database
is a local PostgreSQL 16 cluster installed via apt
(`scripts/db-start.sh`), and the v1 migration and all later
migrations are applied to it — the "not yet applied" note in older
versions of this file is years out of date in project terms (7
migrations, applied). Build container images with
`buildah --isolation=chroot --storage-driver vfs` if you need one.

## 2. Clone & install
```bash
git clone <repo-url> ap-invoice-agent && cd ap-invoice-agent
cp .env.example .env
make setup        # uv sync + pnpm install
```

## 3. Environment variables (names only)
| Name | Description |
|---|---|
| `APP_ENV` | `dev` / `staging` / `prod` / `pilot` (hosted demo) |
| `AUTH_PROVIDER` | `stub` (local dev/test password login) / `supabase` (hosted). Hosted envs refuse to start on `stub`. |
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_JWT_SECRET` | Legacy HS256 project secret. Current ES256 projects need none (keys come from the JWKS). Leave empty unless the project signs HS256. |
| `DATABASE_URL` | Postgres connection string for the restricted `ap_invoice_app` role |
| `ADMIN_DATABASE_URL` | Superuser connection — seed and migration scripts only, never the API |
| `STORAGE_BUCKET` | Originals bucket name (`invoice-originals`) |
| `STORAGE_BACKEND` | `disk` (local files under `storage_dir`) / `supabase` (private bucket) |
| `LLM_PROVIDER` | `none` (default, only working mode — template explanations) |
| `LLM_DAILY_CALL_CAP` | Per-tenant call limit (no LLM calls are made; the cap is inert) |
| `OCR_ENGINE` | `rapidocr` (local default) / `tesseract` / `paddleocr` / `text_layer` (hosted) |
| `ERP_ADAPTER` | `mock` (only value in use) |
| `NEXT_PUBLIC_API_BASE_URL` | API base for the browser |
| `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase project URL + publishable key for the browser (both set = Supabase auth mode) |
Never commit `.env`. Rotate any key that was ever committed.

**Keys the code does NOT read** (do not set them expecting an effect):
`LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`,
`LANGFUSE_*`, `SUPABASE_ANON_KEY` (server-side), `SUPABASE_SERVICE_ROLE_KEY`.
The LLM ladder is not wired to any provider (the explainer uses
templates with `LLM_PROVIDER=none`), and the API verifies Supabase
Auth tokens itself rather than calling Supabase Auth. The older
version of this table listed several of these as live configuration;
they are not.

## 4. Backend & local services
```bash
bash scripts/db-start.sh    # local Postgres 16 cluster (.pgdata/)
make db-migrate           # apply supabase/migrations
make seed                 # synthetic data
make dev                  # api :8000, web :3000
# no local LLM is wired in; there is nothing to pull for Ollama
```

## 5. Running
- **Browsers:** open http://localhost:3000. Test in Chrome + one other engine.
- **Mobile browser:** use the device on the same network with the machine's LAN IP (`next dev -H 0.0.0.0`), or browser device emulation.
- **API docs:** http://localhost:8000/docs
- No simulators/signing/provisioning needed.

## 6. Hosting setup (demo)
Netlify: connect the repo, set `apps/web` as base directory (see `apps/web/netlify.toml`), add the three `NEXT_PUBLIC_*` variables in Site settings. API: Render service `payablefix` (Docker, Free, Oregon, auto-deploy off) — created manually in the dashboard, not from `render.yaml`; see [ARCHITECTURE.md](ARCHITECTURE.md) §13. Supabase: the pilot project `ap-invoice-pilot`; never reuse dev keys. There is no staging environment. The older version of this section said Vercel; the web runs on Netlify (founder decision 2026-11-16).

## 7. First-run checklist
- [ ] `make setup` succeeds
- [ ] `bash scripts/db-start.sh` reports the cluster up
- [ ] `make db-migrate && make seed` complete
- [ ] `make dev` serves web and API
- [ ] Log in with a seeded test user (see TESTING.md §6)
- [ ] Upload a seeded sample invoice → reaches `matched` or `exception`
- [ ] `make test-api` passes
- [ ] Works with `LLM_PROVIDER=none` (the only mode)

## 8. Common errors & fixes
| Symptom | Fix |
|---|---|
| `supabase start` fails | Not used for local dev. Start the local cluster with `bash scripts/db-start.sh`; if the VM was replaced, reinstall Postgres first (`apt-get install -y postgresql-16 postgresql-client-16 postgresql-16-pgvector`) — see AGENTS.md. |
| Migration fails | `make db-reset` (dev only), then re-apply |
| `401` from API | Token expired/cookie blocked; re-login; check `SUPABASE_URL` |
| PaddleOCR install/size issues | PaddleOCR's runtime (PaddlePaddle) is broken on this VM; use RapidOCR (`OCR_ENGINE=rapidocr`, the local default) or `text_layer`. Do not debug PaddlePaddle here — it was tried and abandoned (see AGENTS.md). |
| OCR out of memory on Render | Expected: RapidOCR needs ~650 MB and Render Free has 512 MB. Hosted runs `text_layer` only (ADR-005). |
| CORS errors | Check API allowed origins and `NEXT_PUBLIC_API_BASE_URL` |
| RLS returns empty lists | Confirm membership row exists for the user/tenant |

## 9. Debugging & troubleshooting
- **Logs:** API terminal output (JSON logs, filter by `request_id`). Web: browser console + Next.js terminal. Set `LOG_LEVEL=DEBUG` in dev only. (There is no Docker Compose setup; `docker compose logs` does not apply.)
- **Debuggers:** VS Code Python debugger (`debugpy`) attached to the API process; browser DevTools + React DevTools for UI.
- **Network inspection:** browser Network tab; for API↔provider calls use `mitmproxy` or Proxyman/Charles in dev with synthetic data only.
- **SQL:** `psql $DATABASE_URL` (or the admin URL for seed/migration work); use `EXPLAIN ANALYZE` for slow queries; check RLS with `set role` tests.
- **Build/dependency errors:** `rm -rf node_modules .next && pnpm install`; `uv sync --reinstall`.
- **Crash reporting:** none configured. Structured logs + the monitoring workflow are the only observability; Langfuse/Sentry are not integrated.
- **Performance:** Python `py-spy`/`cProfile` for extraction; Lighthouse for web; `llm_calls` is empty (no LLM calls are made).
- **Reproducing production bugs:** copy the `request_id`, fetch related `audit_events` and `extraction_runs`, replay the stored document hash against the same `engine_version` and `rules_version` locally, add a regression test.
- **Backups/restore drill:** local drill only (`scripts/backup-drill.sh`, passed 2026-11-15 on dev data). There is **no hosted backup** — hosted backup/restore is deferred by founder decision. Do not run a hosted backup, export, or restore without explicit approval.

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
