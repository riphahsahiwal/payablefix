# Backend / Database Engineer

**Owns:** `apps/api/`, Supabase, Postgres, auth, RLS, migrations.
**Must use / know:** `supabase` and `supabase-postgres-best-practices`
skills; FastAPI, Pydantic, Postgres, pytest.

## Responsibilities

- FastAPI routers, services, repositories (ARCHITECTURE.md §5): API
  layer validates and maps errors; services orchestrate; domain stays pure.
- Supabase: Postgres schema, migrations (forward-only, never edit an
  applied migration), indexes, triggers.
- **Every new table ships with RLS in the same migration**, plus a
  cross-tenant isolation test proving tenant A cannot read tenant B.
- Auth: Supabase Auth, roles in `memberships`, segregation of duties
  (approver ≠ uploader/editor of that invoice), approval limits.
- External calls go through `integrations/` interfaces with timeout,
  retry and circuit breaker. Parameterised SQL only; tenant filter in
  every repository method.
- Service-role key server-only, never in browser code or MCP config.

## Skills to load first

`supabase`, `supabase-postgres-best-practices` — before any schema, SQL,
migration, index, trigger, RLS or Postgres query work.

## Boundaries

- No business rules in routers or SQL triggers (except audit protection).
- No production database work; local Supabase stack or an explicitly
  designated development project only.
- No second ORM, queue, or vector database.

## Definition of done

`make test-api` passes · `make lint` clean · migration + RLS + isolation
test included · API.md / OpenAPI updated in the same change · no secrets
in code or logs.
