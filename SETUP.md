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
| Docker Desktop / Engine | latest stable | Not required for local dev (the API runs directly with `uv`; the container image is built with `buildah` for Render). The daemon runs on this VM but cannot start containers — the sandbox blocks the `setns(2)` syscall runc needs (see §1a). |
| Supabase CLI | latest stable | Optional. Not used for the local database (see §1a); migrations are applied with `scripts/db-migrate.sh`. |
| Explanation templates | Built in | Local development and CI require no model download or provider account. |
| Make | any | task runner |
No Xcode, Android Studio, JDK or Flutter needed (web only).

### 1a. Actual installed versions (verified 2026-11-14, Ubuntu 24.04 x86_64)

See [docs/agent-setup-report.md](docs/agent-setup-report.md) for the full
verification log. Summary: Git 2.43.0, **Node.js v24.22.1** (newer than the
22 LTS baseline; the 22 baseline was not downgraded to — Node 24 runs the
scaffold cleanly), **pnpm 9.15.9** (installed standalone; this Node build
ships no `corepack` binary, so Corepack is not used), Python 3.12.3,
uv 0.13.0, Supabase CLI 3.1.0, Make 4.3, Docker CLI 29.1.3 (the daemon
runs but cannot start containers — see below), Ollama not installed
(not used; see §1).

Pinned application dependencies: FastAPI 0.162.7, Uvicorn 0.54.0,
Pydantic 2.14.3 (see `apps/api/uv.lock`); Next.js 15.5.29, React 19.3.1,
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
versions of this file is years out of date in project terms (14
migrations, applied). Build container images with
`buildah --isolation=chroot --storage-driver vfs` if you need one.

## 2. Clone & install
```bash
git clone https://github.com/riphahsahiwal/payablefix.git ap-invoice-agent && cd ap-invoice-agent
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
| `LLM_PROVIDER` | Keep `none` for rules only. Optional `groq` selects a heading for a server-verified active synthetic evaluation. |
| `GROQ_API_KEY` | Leave blank. A live synthetic evaluation would require explicit permission and a server-side key. |
| `LLM_DAILY_CALL_CAP` | Maximum attempts per tenant per worker per UTC day. Zero disables calls. Restarting the worker resets this count. |
| `OCR_ENGINE` | `rapidocr` (local default) / `tesseract` / `paddleocr` / `text_layer` (hosted) |
| `ERP_ADAPTER` | `mock` (only value in use) |
| `NEXT_PUBLIC_API_BASE_URL` | API base for the browser |
| `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase project URL + publishable key for the browser (both set = Supabase auth mode) |
Never commit `.env`. Rotate any key that was ever committed.

**Keys the code does NOT read** (do not set them expecting an effect):
`LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`,
`LANGFUSE_*`, `SUPABASE_ANON_KEY` (server-side), `SUPABASE_SERVICE_ROLE_KEY`.
Use the [review checklist](docs/testing/REVIEW_PHASES_1_5.md) to verify the offline provider fallback, invitation flow and recovery drill. The API verifies Supabase Auth tokens locally using the configured signing material.

## 4. Backend & local services
```bash
bash scripts/db-start.sh    # local Postgres 16 cluster (.pgdata/)
make db-migrate           # apply supabase/migrations
make seed                 # synthetic data
make dev                  # api :8000, web :3000
# no local LLM is wired in; there is nothing to pull for Ollama
```

### 4a. Who connects as the superuser — and who must not

The local PostgreSQL cluster has two roles, and the boundary between them is the point of the whole setup:

- **Superuser (`postgres`) — provisioning scripts only.** `scripts/db-start.sh` (creates the dev/test databases), `scripts/db-migrate.sh` (applies migrations, including objects in the `auth` schema), `make db-reset` (drops/recreates databases, re-creates the app role), and `make seed` (via `ADMIN_DATABASE_URL`) all connect as the superuser. They have to: creating databases, writing to `auth.users`, and truncating tables are things the app role cannot do. These scripts run on the **local cluster only** — never against the hosted project.
- **App role (`ap_invoice_app`) — everything else.** The API server (`DATABASE_URL`) and the API test suite connect only as this restricted role (no superuser, no `BYPASSRLS`), so the RLS policies actually apply to the application's own queries. The server refuses to start on the superuser default when no `.env` exists and no `DATABASE_URL` is set (startup guard in `config.py`; see `docs/testing/TEST_ENVIRONMENT.md` and AGENTS.md for the `_ROOT` incident that motivated it).
- **Before running any API test**, run `python3 scripts/check_test_env.py --db ap_invoice_test` (exit 0 = the project cluster owns port 5432 and the app role can connect). The integration-test conftest runs this check at session start and fails the whole run before any test executes if the environment is wrong. In a worktree, symlink the main checkout's `.env` first (`ln -sfn ~/workspace/ap-invoice-exception-agent/.env .env`) — the conftest falls back to a test-only constant password when `.env` is absent, and the app role is cluster-level, so a run without `.env` silently re-points the role's password and breaks the dev API in every other checkout.
- **S-01 (closed 2026-11-25, Phase 4b): the local superuser password is no longer a literal in any operational script.** `scripts/db-start.sh`, `scripts/db-migrate.sh` and the `Makefile` `db-reset` target now read it from `LOCAL_PG_SUPERUSER_PASSWORD` in the untracked repo-root `.env` (or the caller's `PGPASSWORD`); `.env.example` carries a `CHANGEME` placeholder. The value is local-dev-only and the cluster is not reachable outside this machine. Remaining tracked instances of the same default (test conftests, backup/restore/verify drill scripts, CI service definitions, `config.py`'s startup-guard default) are inventoried with rationale in `docs/testing/COVERAGE-2026-11-25.md` §"S-01 inventory" — they are test/drill-only and each needs its own verification before moving. Never use the local password against the hosted project.

### 4b. First-time cluster creation — GAP, read before a fresh setup

`scripts/db-start.sh` starts an existing cluster at `.pgdata/`; if none exists it fails with "No `.pgdata` cluster found; run `scripts/db-init.sh` first." **That script now exists** (`scripts/db-init.sh`, validated 2026-11-25 on a scratch cluster — see `docs/operations/FRESH_CLUSTER_INIT.md`): it initdb's the cluster, sets the superuser password from `.env`, creates the dev/test databases and migrates them. After it, create the app role (`scripts/db-create-app-role.sql`, app password from `.env` `DATABASE_URL`), then run `make db-migrate && make seed`. If the VM was replaced and the Postgres binaries are gone but `.pgdata` survived, follow the recovery in AGENTS.md (`apt-get install postgresql-16`, then prefer converging `.pgdata` ownership to the current `postgres` uid with `sudo chown -R postgres:postgres .pgdata` over recreating the user — other projects' clusters now pin uid 999, so recreating the user breaks them; `chown` `/var/run/postgresql`, `bash scripts/db-start.sh`) — that path is verified.

## 5. Running
- **Browsers:** open http://localhost:3000. Test in Chrome + one other engine.
- **Mobile browser:** use the device on the same network with the machine's LAN IP (`next dev -H 0.0.0.0`), or browser device emulation.
- **API docs:** http://localhost:8000/docs
- No simulators/signing/provisioning needed.

## 6. Hosting setup (demo)
Netlify: connect the repo, set `apps/web` as base directory (see `apps/web/netlify.toml`), add the three `NEXT_PUBLIC_*` variables in Site settings. API: Render service `payablefix` (Docker, Free, Oregon, auto-deploy off) — created manually in the dashboard, not from `render.yaml`; see [ARCHITECTURE.md](ARCHITECTURE.md) §13. Supabase: the pilot project `ap-invoice-pilot`; never reuse dev keys. There is no staging environment. The older version of this section said Vercel; the web runs on Netlify (founder decision 2026-11-16).

**Live deployments (2026-11-28):** `main` @ `db3fd9a` (merged 2026-11-27). Published frontend: Netlify deploy `f6487d4` (commit `f6487d4`, 2026-11-24 — predates Phase 4a). Live API: Render deploy `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`. **The `db3fd9a` Netlify auto-build CANCELED** (build completed, deploy phase skipped — no completed deploy, no preview URL); Gate 5 needs a manual build/retry of `db3fd9a`, and if the retry also cancels, stop and report — do not burn credits retrying blindly. Fallback is the Completed `b95c7c2` deploy (one merge behind `main`, identical frontend). A Netlify production publish costs a flat 15 credits; last known balance 177.4/300, expires 2026-12-15 — recheck the billing page before any publish. **Do not deploy, merge, or publish without a separate founder approval naming the exact commit** — see `docs/operations/RELEASE_CHECKLIST.md`.

## 7. First-run checklist
- [ ] `make setup` succeeds
- [ ] `bash scripts/db-start.sh` reports the cluster up
- [ ] `make db-migrate && make seed` complete
- [ ] `make dev` serves web and API
- [ ] Log in with a seeded test user (see TESTING.md §6)
- [ ] Upload a seeded sample invoice → reaches `matched` or `exception`
- [ ] `make test-api` passes
- [ ] Works with `LLM_PROVIDER=none` and no provider key

## 8. Common errors & fixes
| Symptom | Fix |
|---|---|
| `supabase start` fails | Not used for local dev. Start the local cluster with `bash scripts/db-start.sh`; if the VM was replaced, reinstall Postgres first (`apt-get install -y postgresql-16 postgresql-client-16 postgresql-16-pgvector`) — see AGENTS.md. |
| Migration fails | `make db-reset` (dev only), then re-apply |
| `401` from API | Token expired or the cookie was cleared; re-login. Locally the API runs in stub mode (`AUTH_PROVIDER=stub`), so `SUPABASE_URL` is irrelevant to a local 401 — check the token, not the Supabase URL. |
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
- **Performance** · Use Python `py-spy` or `cProfile` for extraction and Lighthouse for web. Review the explanation source in audit events. The `llm_calls` table does not meter provider use.
- **Reproducing production bugs:** copy the `request_id`, fetch related `audit_events` and `extraction_runs`, replay the stored document hash against the same `engine_version` and `rules_version` locally, add a regression test.
- **Backups/restore drill:** local drill only (`scripts/backup-drill.sh`, passed 2026-11-15 on dev data). One hosted backup exists (created 2026-11-25) and is already **stale** (9 migrations captured vs 13 live); the daily schedule was never installed and no hosted restore has ever been performed — hosted recovery is **NOT VERIFIED**. Do not run a hosted backup, export, or restore without explicit approval.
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
| Supabase local MCP | Development schema/data assistance | **Does not apply to this project.** There is no local Supabase stack (the local database is apt Postgres, which exposes no MCP endpoint), and `supabase start` needs a Docker daemon that cannot run containers here. Use `psql $DATABASE_URL`, `scripts/check_test_env.py`, and the migration files directly instead. Never point a Supabase MCP server at the hosted pilot project. |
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

The local Supabase URL must match the actual `supabase status` output. Use Supabase MCP only against local development or an explicitly read-only development project. Never connect it to production. **For this project the `supabase-local` entry below is inert** — there is no local Supabase stack (see §10.3 above); leave it out or leave it unconfigured rather than pointing it at the hosted pilot.

### 10.4 Product MCP is separate

The application's `ap-agent-mcp` server is implemented inside `apps/api/src/mcp_server/` and exposes only the six read-only tools defined in [API.md](API.md). It is tenant-scoped and audited. Do not confuse this product-facing server with developer MCP tools such as Supabase, Context7, GitHub or Playwright. The product agent must not receive database administration, approval, rejection, posting or payment tools.

### 10.5 Verification

- [x] Skills appear in the Skills CLI list and their `SKILL.md` files are discoverable by the coding agent. — **Verified 2026-11-14:** 14/14 skills listed by `npx skills list`, 14 `SKILL.md` files under `.agents/skills/` (plus CLI-managed copies under `agent/skills/` and `.claude/skills/`).
- [x] MCP configuration parses in the selected coding-agent client. — `.mcp.json` is a credential-free template (Context7, local Supabase, Playwright); no client here consumes it natively, so it is a template, not a live connection.
- [ ] Context7 works if configured. — **Partial:** `GET https://mcp.context7.com/mcp` returns 405 (endpoint exists, GET not allowed); a POST MCP `initialize` timed out after 30s. Not verified end-to-end; needs a real MCP client.
- [ ] Supabase MCP resolves to local/development only. — **Not applicable:** there is no local Supabase stack in this project (see §10.3 above); the local database is apt Postgres with no MCP endpoint. The check is whether anyone points a Supabase MCP server at the hosted pilot project — never do that.
- [x] Playwright MCP can open a local/test page. — **Verified:** `npx -y @playwright/mcp@latest --help` runs and an MCP `initialize` handshake over stdio returns `serverInfo: Playwright 1.66.0-alpha-2026-11-09`.
- [ ] GitHub/Figma sign-ins are marked pending until user authorization succeeds. — **Pending user action** (both optional; no OAuth attempted).
- [x] No secret appears in a tracked config or Git diff. — **Verified 2026-11-14:** secret scan found only the words `service_role`/`anon` in third-party skill docs and config comments; `.env.example` holds placeholders only.

Do not claim a skill or MCP server is installed merely because a configuration file was written. Test discovery and connectivity and record results in `docs/agent-setup-report.md`.
