# PayableFix — Tenant-Isolation Model

**Scope:** the product as built (production `main` @ `23d622d`, RC-3;
candidate `work/21pct-final-combined` @ `df333b8` where noted).
**Status:** 2026-11-23 (reconciled Phase 13). This document describes the model as implemented and
tested locally and verified live in Phase 4/5 — it does not claim isolation
has been re-verified on every release.

## The model in one paragraph

One database, one schema, every tenant table carrying a `tenant_id`, enforced
by Postgres row-level security (RLS) with `FORCE RLS` on all 20 tenant tables,
and an API that connects only as the restricted role `ap_invoice_app` (never
as a superuser). Every repository query is tenant-scoped. The API — not the
UI — is the enforcement point: a UI bug can display a control it should not,
but the API must still reject the request.

## Layers

| Layer | Control | Evidence |
|---|---|---|
| Database — RLS policies | Per-table policies restricting rows to the caller's tenant | `supabase/migrations/` (9 migration files — Wave 4 correction, was 7); `FORCE RLS` on all 20 tenant tables |
| Database — role | API connects as `ap_invoice_app`, a restricted role with only the grants it needs | `scripts/db-create-app-role.sql`; `/health` `db: up` proves the app role can connect and query |
| Application — tenant scoping | Every repo query is tenant-scoped; every new table ships with RLS and a test (repo rule) | Integration tests `test_rls.py`, `test_rls_app_role.py` — pass in the full suite |
| Application — API enforcement | Decision, posting, and file endpoints check tenant + role + SoD + limit server-side | SoD/limit tests; E2E SoD case (approver blocked on his own upload) |
| Storage | Bucket `invoice-originals` private by design; files served only through authenticated, tenant-scoped signed URLs | Hosted smoke test file round-trip (upload → download → SHA-256 match) + negative check (object URL without a token must fail) |
| Mock ERP | Postings idempotent on `(tenant_id, idempotency_key)`; keys are per-tenant; cross-tenant post returns 404 | ERP contract tests (11/11 on the reliability branch) |

## What is known to be unverified

- The bucket's `public=false` setting was listed in the Phase A assessment
  as REQUIRES_EXTERNAL_VALIDATION and **remains externally unverified**. The
  bucket is private by design and the smoke test's negative check is the
  evidence that unauthenticated access fails — do not describe the bucket
  setting itself as verified.
- `/health`'s `schema_version` on **production** (`804e36f`, old code) is a
  table-existence heuristic (`v1+v2-applied`), not a migration-version read.
  In the **candidate** (B-04) it is the latest filename recorded in
  `public.schema_migrations` — the exact applied schema — with the heuristic
  only as a fallback when the tracker table is absent. Do not read the
  production value as proof of which migrations applied.
- Hosted isolation was verified live in Phase 4/5 (before the demo opened).
  It is not re-probed live on every release — a live cross-tenant probe with
  pilot credentials is forbidden; isolation is re-verified by CI tests and
  the periodic founder-run `--check-only` validation
  (`scripts/validate-hosted-supabase.sh --check-only`, monthly or after any
  auth/RLS change, read-only).

## Failure mode

A tenant-isolation failure is **SEV-1, always**: pause the API immediately
(Render suspend), tell the founder, do not repeat the probe to "be sure" —
one sighting is enough to act. Investigation is founder-led (which table,
which policy, what changed — `git log` on migrations, API code, RLS tests).
Reopening requires the RLS integration tests to pass, the hosted isolation
verification (Phase 4 procedure) re-run, and the smoke test. A failure is
never "fixed" by deleting the data that proved it. See
`docs/operations/INCIDENT_RUNBOOK.md` §4 and
`docs/operations/INCIDENT_COMMUNICATION_AND_ESCALATION.md` (security
checklist).

## Tenants today

Exactly one tenant is in use: the restricted internal demo with two pilot
users (clerk and approver). No customer tenants exist. Multi-tenant behaviour
beyond the two memberships is exercised by tests (including the cross-tenant
ERP key test), not by live customer tenants — do not claim live multi-tenant
operation.

## Related documents

- `DATA_INVENTORY.md`, `DATA_FLOW_DIAGRAM.md`, `ACCESS_CONTROL_MATRIX.md`.
- `docs/operations/INCIDENT_RUNBOOK.md` §4 (tenant-isolation failure).
- `DATABASE.md` (repo root) — RLS and audit rules.
