# Deployment & Run Instructions — AP Invoice Exception Agent

**Status 2026-11-14:** local development run is verified end to end.
No production deployment exists yet. Production steps below are a
plan, not a completed deploy — each needs a founder decision or account.

## 1. Run it locally (verified 2026-11-15)

Prerequisites: Ubuntu 24.04 (or similar), Node 24, pnpm 9, Python 3.12,
uv, PostgreSQL 16, Make. Paths: add `~/.local/bin` and
`~/.local/share/pnpm/bin` to `PATH`.

```bash
# 1. Database (project Postgres cluster at .pgdata/; the Docker daemon
#    runs on this VM but cannot execute containers — the sandbox blocks
#    setns(2), which runc needs. The API image is build-verified with
#    buildah --isolation=chroot instead (Phase 2 P3,
#    docs/deployment-architecture.md §Docker build verification).
#    Databases: ap_invoice_dev / ap_invoice_test, user postgres / postgres
bash scripts/db-start.sh   # starts the cluster, creates DBs, applies migrations

# 2. Migrations are applied by scripts/db-migrate.sh (explicit order:
#    auth stub BEFORE v1 — v1 references auth.users; alphabetical
#    order is wrong). All 10 migration files apply locally (9 hosted-applicable + local-only auth stub; Final Release Unblocking correction — was 9):
#    20261114130000_auth_stub, 20261114120000_v1_core_schema,
#    20261114130001_tenant_settings, 20261114130002_fix_memberships_rls,
#    20261114130003_explanation_source,
#    20261115130000_force_rls_app_role, 20261115130001_fix_auth_uid_empty_claims,
#    20261123120000_decider_membership_lookup, 20261123120001_membership_lookup_revoke_anon,
#    20261123120002_auth_user_by_id_revoke_anon.
#    Never edit an applied migration; add a new one and add it to BOTH
#    db-migrate.sh AND the integration conftest's hardcoded list
#    (tests/integration/conftest.py). The API connects as the
#    non-superuser role ap_invoice_app (DATABASE_URL in .env);
#    ADMIN_DATABASE_URL (superuser) is for seed/migrations only.
make db-migrate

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
make ci        # lint + API tests + web tests (all green, 2026-11-15)
make eval      # frozen 200-case set: field F1 1.0, false auto-approval 0.0
make eval-rw   # real-world 98-case set: false auto-approval 0.0 (see eval/reports/rw/)
make e2e       # Playwright 32/32 journeys green (2026-11-15)
make test-api  # backend suite only
make test-web  # frontend suite only
```

## 3. Production deploy (plan — NOT done)

Decisions needed from the founder before any deploy:

| Decision | Options | Notes |
|---|---|---|
| Hosted Supabase project | Create dev/staging/prod projects in the Supabase dashboard (free tier) | Migrations apply unchanged; drop the local `auth` stub migration (Supabase provides `auth`); auth is Supabase Auth (Phase 2 P2 — verified with locally signed tokens) and storage is Supabase Storage (private bucket `invoice-originals`, `STORAGE_BACKEND=supabase` — wired and live-verified in Phase 4) |
| API hosting | Render free tier, Docker image `apps/api/Dockerfile` (see `render.yaml` blueprint; ADR-005 decided 2026-11-15: text-layer only, OCR worker deferred) | Needs `DATABASE_URL` (app role `ap_invoice_app`, never superuser), `AUTH_PROVIDER=supabase`, `SUPABASE_URL`, `LLM_PROVIDER=none`, `OCR_ENGINE=text_layer`, `CORS_ORIGINS` = deployed web origin only. `render.yaml` sets `APP_ENV: pilot` (fixed in Phase 3 item 2). `JWT_SECRET` is NOT used in the pilot (Supabase Auth signs tokens); do not set it there. Validate the pilot env first: `bash scripts/validate-pilot-env.sh .env.pilot` |
| Web hosting | **Netlify free tier** (changed 2026-11-16 — Vercel Hobby is out: its terms forbid commercial use; Netlify Free allows it; see `docs/zero-budget-launch-plan.md` §2) | Config in `apps/web/netlify.toml`; needs `NEXT_PUBLIC_API_BASE_URL` + the two public Supabase vars |
| LLM provider | Keep `none` (template explanations) or a free-tier LLM | No LLM keys exist today; never send real client data to a free LLM endpoint without written permission |
| OCR for scans/images | RapidOCR local engine works (`OCR_ENGINE=rapidocr`, verified 2026-11-15) but needs ~652 MB peak RSS — exceeds Render free tier's 512 MB, so the public demo runs text-layer only; OCR worker deferred to a ≥1 GB free host (ADR-005) | **Update 2026-11-15** (`docs/ocr-comparison.md`): Tesseract measured 148 MB peak RSS and matched or beat RapidOCR on the same 9 scans, so an OCR-enabled demo on the 512 MB free tier is now plausible — it needs a hosted smoke test first; the demo stays text-layer-only until then. Hosting options compared in the same doc (Render / HF Spaces / Oracle / Cloud Run / Fly.io). |
| Domain / demo URL | None chosen | ADR-005 (worker hosting) decided 2026-11-15; deploy itself still needs founder approval |

Production checklist (do before any public demo): pilot env validated
(`scripts/validate-pilot-env.sh`), demo accounts never created on the
hosted DB (local-only `demo1234`), `LLM_PROVIDER` confirmed `none`,
seed data kept only for the demo tenant, first manual backup taken
and verified (`docs/pilot-backup-restore.md` + `docs/zero-budget-launch-plan.md`
§5 — Supabase Free has no automatic backups; the local scheduled
script does not cover the hosted pilot), `make ci` +
`make eval` green on the deploy commit, audit `POST /audit/verify`
intact after deploy, `render.yaml` `APP_ENV` is `pilot` (fixed in
Phase 3 item 2; the guard also accepts `prod` as a hosted alias now).

## 4. Environment variables

See `.env.example` (local dev) and `.env.pilot.example` (pilot
template). Required in the pilot: `DATABASE_URL` (app role),
`AUTH_PROVIDER=supabase`, `SUPABASE_URL`, `LLM_PROVIDER=none`,
`ERP_ADAPTER=mock`, `OCR_ENGINE=text_layer`, `CORS_ORIGINS`,
`NEXT_PUBLIC_API_BASE_URL`. `STORAGE_DIR` is set by the Dockerfile
(`/app/storage/invoice-originals`) and is not a dashboard secret.
`JWT_SECRET` is a local-dev/stub value only — the pilot does not use
it (Supabase Auth signs tokens; legacy HS256 projects use
`SUPABASE_JWT_SECRET`). Never commit `.env`. No real secrets exist in
this repo (verified by secret scan, 2026-11-14). Note: `.env.example`
used to list placeholder keys (`SUPABASE_ANON_KEY`,
`SUPABASE_SERVICE_ROLE_KEY`, `LLM_API_KEY`, `OLLAMA_*`, `LANGFUSE_*`)
that the code does **not** read — they were removed from it on
2026-11-15 (see `docs/security-review.md` for the inventory).
The full inventory (what the code reads, and how each production
value is set) is in `docs/deployment-architecture.md`.

## 5. Hardening references (2026-11-15)

- Controlled pilot preparation (founder steps, smoke test,
  acceptance criteria): `docs/pilot-prep.md` + `.env.pilot.example`
  + `scripts/validate-pilot-env.sh` + `scripts/pilot-users.template.sql`.
- Security review (fixes + open findings): `docs/security-review.md`.
- Backup and restore (drill verified + scheduled backups):
  `docs/backup-restore.md` + `scripts/backup-drill.sh` +
  `scripts/backup-scheduled.sh` + `scripts/backup-cron.txt`.
- Accessibility review (manual keyboard/axe pass, 2026-11-15):
  `docs/accessibility-review.md`.
- OCR comparison + hosting options + diverse-document test plan:
  `docs/ocr-comparison.md` + `eval/compare_ocr.py`.

## 6. Rollback

- **Pilot (no real data):** teardown — delete the Render service,
  the Netlify site and the hosted Supabase project (or keep
  them stopped for the next round). See `docs/pilot-prep.md`
  §Rollback. Nothing in the pilot can affect local dev.
- **Migrations:** additive only; never edit an applied migration.
  The FORCE RLS migration (`20261115130000`) carries its rollback
  (NO FORCE + DROP FUNCTIONs + DELETE service user) in its header.
  A migration is rolled back by applying its documented inverse,
  never by editing the file.
- **Bad deploy:** Render keeps the previous working deploy — roll
  back by redeploying the last known-good commit (the image is
  built from the commit; `autoDeploy` is off, so no deploy happens
  without a founder action). Verify with the pilot smoke test
  (`docs/pilot-prep.md`) before reopening.
