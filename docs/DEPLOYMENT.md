# Deployment & Run Instructions — AP Invoice Exception Agent

**Status 2026-11-14:** local development run is verified end to end.
No production deployment exists yet. Production steps below are a
plan, not a completed deploy — each needs a founder decision or account.

## 1. Run it locally (verified)

Prerequisites: Ubuntu 24.04 (or similar), Node 24, pnpm 9, Python 3.12,
uv, PostgreSQL 16, Make. Paths: add `~/.local/bin` and
`~/.local/share/pnpm/bin` to `PATH`.

```bash
# 1. Database (local PostgreSQL 16; Docker is NOT required)
#    Databases: ap_invoice_dev / ap_invoice_test, user postgres / postgres
pg_isready -h 127.0.0.1 -p 5432

# 2. Apply migrations to the dev DB (v1 + auth stub + settings + RLS fix)
psql "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_dev" \
  -f supabase/migrations/20261114120000_v1_core_schema.sql \
  -f supabase/migrations/20261114130000_auth_stub.sql \
  -f supabase/migrations/20261114130001_tenant_settings.sql \
  -f supabase/migrations/20261114130002_fix_memberships_rls.sql

# 3. Seed demo data (21 vendors, 60 POs, 80 GRNs, 15 contracts,
#    22 invoices, 14 exceptions)
make seed

# 4. Start the API (port 8000) and the web app (port 3000) together
make dev   # or run them separately:
#   cd apps/api && PYTHONPATH=src uv run uvicorn ap_invoice.main:app --port 8000
#   cd apps/web && pnpm dev   # http://localhost:3000
```

Demo logins (local only, password `demo1234`):
`clerk@demo.test` (upload/correct), `approver@demo.test` (approve,
limit 500,000), `admin@demo.test` (settings), `viewer@demo.test`
(read-only).

Try it: log in as clerk → upload `eval/datasets/samples/sample-03.pdf`
→ invoice matches clean; correct a price above the contract rate →
exception with a LangGraph explanation → approver approves → post to
the mock ERP. Or run the scripted version: start the API on port 8901
and run `bash smoke-workflow.sh` (see `smoke-workflow.log` for a
passing run).

## 2. Verify it

```bash
make ci        # lint + 122 API tests + 30 web tests (all green, 2026-11-14)
make eval      # frozen 200-case set: field F1 1.0, false auto-approval 0.0
make test-api  # backend suite only
make test-web  # frontend suite only
```

## 3. Production deploy (plan — NOT done)

Decisions needed from the founder before any deploy:

| Decision | Options | Notes |
|---|---|---|
| Hosted Supabase project | Create dev/staging/prod projects in the Supabase dashboard (free tier) | Migrations apply unchanged; drop the local `auth` stub migration (Supabase provides `auth`); switch auth to Supabase Auth (JWTs) and storage to Supabase Storage |
| API hosting | Render free tier (matches the Elarigent setup) or a small VPS | Needs `DATABASE_URL`, `JWT_SECRET` (generate a real secret), `LLM_PROVIDER=none` |
| Web hosting | Vercel free tier | Needs `NEXT_PUBLIC_API_BASE_URL` |
| LLM provider | Keep `none` (template explanations) or a free-tier LLM | No LLM keys exist today; never send real client data to a free LLM endpoint without written permission |
| OCR for scans/images | PaddleOCR cloud (needs access token) or a self-hosted OCR service | PNG/JPG and scanned PDFs currently fail extraction → manual entry; adding OCR needs a founder decision |
| Domain / demo URL | None chosen | ADR-005 (worker hosting) is still open |

Production checklist (do before any public demo): real `JWT_SECRET`
and demo passwords rotated, `LLM_PROVIDER` confirmed, seed data
removed or kept only for the demo tenant, backups enabled on the
database, `make ci` + `make eval` green on the deploy commit, audit
`POST /audit/verify` intact after deploy.

## 4. Environment variables

See `.env.example`. Required: `DATABASE_URL`, `JWT_SECRET`,
`LLM_PROVIDER=none`, `ERP_ADAPTER=mock`, `STORAGE_DIR`.
Never commit `.env`. No real secrets exist in this repo (verified by
secret scan, 2026-11-14).
