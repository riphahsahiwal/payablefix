# Logging, monitoring and rollback review (Phase 2 P4, 2026-11-15)

A review of how the API logs, what it monitors, and how a bad deploy
is undone. Read the code, not the claims: every finding below names
the file and line it was checked against.

## What exists

- **Request IDs:** `RequestIdMiddleware` (`main.py:27`) assigns
  `req_<12 hex>` (or honours an incoming `X-Request-ID`), stores it
  on `request.state`, returns it on the response, and includes it in
  every error envelope (API.md §6). A user reporting an error can
  quote its request_id.
- **Health:** `GET /health` returns status, service, llm_provider,
  erp_adapter, db reachability and schema version. The Dockerfile
  HEALTHCHECK hits it every 30 s; `render.yaml` uses it as the
  Render health-check path.
- **Business metrics:** `GET /api/v1/metrics/summary` (auth-required,
  tenant-scoped) returns dashboard numbers — counts, exception rate,
  flagged savings. The web dashboard renders them.
- **Audit trail:** every state change writes an `audit_events` row
  in the same transaction; `POST /api/v1/audit/verify` checks the
  hash chain. This is the evidence log, not an application log.
- **Rollback (pilot):** teardown — delete the Render service, the
  Vercel deployment and the hosted Supabase project
  (`docs/pilot-prep.md` §Rollback). Migrations are additive only;
  `20261115130000_force_rls_app_role.sql` carries its rollback in
  its header. Render keeps the previous working deploy; `autoDeploy`
  is off, so a bad deploy is undone by redeploying the last
  known-good commit and re-running the pilot smoke test
  (`docs/DEPLOYMENT.md` §6).

## Findings

### 1. No application logging (gap — recommendation, not implemented)
`main.py` configures no logging at all, and no route, service or
domain module logs anything: the only `logger.` calls in the API
are the explainer (`agent/explainer.py:38`) and the MCP server
(`mcp_server/server.py:29`, `store.py:48`), which log their own
startup/info. Uvicorn's access log is the only request record.
Consequence: an error envelope's `request_id` cannot be traced to
any log line, and there is no record of uploads, decisions,
postings or failed matches outside the audit table (which records
*what* happened, not *why* a request failed). **Recommendation:**
configure logging once in `main.py` (level from env, single-line
format with timestamp + level + request_id), log `ApiError` and
unhandled exceptions with their request_id in the existing
exception handlers (`main.py:54-68`), and log the upload / decision
/ posting entry points at INFO. This is a half-day follow-up with a
`caplog` test on the error handler; it was not implemented in P4
because P4 is a review and the change needs its own verification
pass.

### 2. No alerting or external uptime monitoring (founder decision)
Nothing watches /health from outside and nothing pages anyone:
Render's health check restarts a failing service, but a silent
degradation (e.g. the DB reachable but matching broken) is only
visible in the dashboard metrics or the audit chain. **Founder
decision:** whether to add an uptime check (e.g. a free-tier
monitor hitting /health) and where alerts go. Not a code gap.

### 3. No log aggregation (accepted, documented)
Logs live wherever the host keeps them (Render's log stream for the
pilot). No forwarding, no retention policy. Acceptable for a
synthetic-data pilot; revisit before real data.

### 4. Rollback gaps (documented, not blocking)
- There is no automated rollback of a *migration* — only the
  documented inverse in the migration header. Acceptable: migrations
  are additive and the pilot holds synthetic data.
- There is no runbook step for "the pilot API is up but returns
  500s on upload" beyond the smoke test + teardown. The P3 smoke
  test (upload → exception → file round-trip) is the check to run
  first on any deploy; it is now part of `docs/pilot-prep.md`'s
  smoke test.

## Not a finding

- The error envelope is consistent (API.md §6) and every error
  carries a request_id — the contract is good; only the logging
  side is missing.
- The metrics endpoint is tenant-scoped and auth-required; it does
  not leak cross-tenant data.
- CORS is a single-origin allowlist in the pilot (`CORS_ORIGINS`),
  not a wildcard.
