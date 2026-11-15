# Deployment architecture — AP Invoice Exception Agent

**Status 2026-11-15:** no production deployment exists. This document
describes the decided architecture (ADR-005), the hosting configs that
are ready, and the founder steps that remain. Nothing here deploys
anything; every live resource needs a separate founder approval.

## Topology (decided)

```
Browser ──> Vercel (Next.js web, free tier)
                 │  NEXT_PUBLIC_API_BASE_URL, CORS_ORIGINS
                 v
Render free tier (FastAPI API, Docker, 512 MB) ──> Supabase Postgres (hosted, free tier)
   OCR_ENGINE=text_layer (ADR-005)                    RLS on every tenant table
   LLM_PROVIDER=none                                 audit hash-chain in-DB
   ERP_ADAPTER=mock
```

- **Web:** Vercel free tier. Static Next.js build; no server-side
  secrets. Only `NEXT_PUBLIC_API_BASE_URL` is public by design.
- **API:** one Render free-tier web service from `apps/api/Dockerfile`
  (see `render.yaml`). Text-layer extraction only — RapidOCR needs
  ~652 MB peak RSS bare / 693 MB in-app (measured 2026-11-15), which
  exceeds Render free tier's 512 MB, so the demo cannot read scans
  until a ≥1 GB OCR worker exists (ADR-005, founder decision).
  Update 2026-11-15 (`docs/ocr-comparison.md`): Tesseract measured
  148 MB peak RSS and matched or beat RapidOCR on the same 9 scans,
  so an OCR-enabled image on the 512 MB free tier is now plausible
  (install `tesseract-ocr`, set `OCR_ENGINE=tesseract`) — plausible,
  not verified: it needs a hosted smoke test first, and the demo
  stays text-layer-only until then.
- **Database:** a hosted Supabase project (free tier), separate
  projects for staging and prod. Migrations apply unchanged, except
  the local `auth` stub migration
  (`20261114130000_auth_stub.sql`) is dropped — hosted Supabase
  provides `auth.users`. Auth switches from the local JWT stub to
  Supabase Auth JWTs; storage switches from local disk to Supabase
  Storage (`invoice-originals` bucket).
- **No other services.** No queue, no second vector store, no ORM,
  no LLM endpoint. The LangGraph explainer drafts text from evidence
  only and never calls a network service in the default config.

## Environment variables and secrets

Authoritative source: `apps/api/src/ap_invoice/config.py` (what the
code actually reads). `.env.example` lists only keys the code reads;
placeholder keys for future providers were removed from it on
2026-11-15 (nothing reads them — see `docs/security-review.md`).

| Variable | Read by the code | Production value | How it is set |
|---|---|---|---|
| `DATABASE_URL` | yes | hosted Supabase Postgres, app role (not superuser — see `scripts/db-create-app-role.sql`) | Render dashboard (secret) |
| `JWT_SECRET` | yes | generated, 32+ bytes | Render dashboard (secret); the dev default `dev-only-secret-change-me` must never ship — non-dev envs refuse to start on it (config guard, tested) |
| `SUPABASE_URL` | yes | hosted project URL | Render dashboard |
| `CORS_ORIGINS` | yes | deployed Vercel origin(s) only | Render dashboard |
| `APP_ENV` | yes | `prod` (or `pilot` for the pilot — see `docs/pilot-prep.md`) | `render.yaml` |
| `LLM_PROVIDER` | yes | `none` | `render.yaml` |
| `ERP_ADAPTER` | yes | `mock` | `render.yaml` |
| `OCR_ENGINE` | yes | `text_layer` (ADR-005; `tesseract` is the candidate after a hosted smoke test) | `render.yaml` |
| `STORAGE_BUCKET` | yes | `invoice-originals` | `render.yaml` |
| `NEXT_PUBLIC_API_BASE_URL` | web | deployed API origin | Vercel dashboard |
| `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_*`, `LANGFUSE_*` | **no** (removed from `.env.example` 2026-11-15) | none | not needed; never send real client data to a free LLM endpoint without written permission |

No real secret exists in this repo (secret scan 2026-11-14; the demo
JWT secret is a dev default, the demo passwords are `demo1234`).
Production secrets are entered in the Render/Vercel dashboards by the
founder, never committed, never pasted in chat.

## Hosting configs ready

- `apps/api/Dockerfile` — slim Python 3.12 image, base deps only
  (no OCR packages), non-root user, `/health` healthcheck.
  **Not build-verified on this VM: the Docker daemon cannot start
  here (no NET_ADMIN), so the first `docker build` is a deploy-time
  step, not a claim made here.**
- `render.yaml` — Render blueprint for the API service (free tier,
  `autoDeploy: false`). Applying it is a founder dashboard action.
- `docs/adr/0005-worker-hosting.md` — the hosting decision and its
  measured evidence.

## Founder steps before any public demo (in order)

1. Create the hosted Supabase project(s) (free tier) in the
   Supabase dashboard; note the Postgres connection string and
   project URL.
2. Apply migrations to the hosted DB **except** the local auth stub;
   verify `auth.users` exists from Supabase itself.
3. Generate a real `JWT_SECRET` (32+ bytes) and rotate the demo
   passwords; remove or isolate the seed data to the demo tenant.
4. Apply `render.yaml` in the Render dashboard; enter `DATABASE_URL`,
   `JWT_SECRET`, `CORS_ORIGINS`, `SUPABASE_URL` as secrets.
5. Deploy the web to Vercel; set `NEXT_PUBLIC_API_BASE_URL`.
6. Verify on the deploy commit: `make ci` + `make eval` green,
   smoke workflow passes, `POST /audit/verify` returns intact,
   backups enabled on the database.
7. Decide the OCR worker (ADR-005 follow-up) only if scanned
   invoices must work in the demo.

## Known production gaps (carried, not hidden)

- **PO-number correction is missing from the UI.** The correction
  form cannot edit the PO number (or line prices), so a
  `PO_NOT_FOUND` exception — now known to be a frequent OCR path
  (OCR reads `PO-` as `P0-`; 8 of 20 clean scans in the RW eval) —
  has no UI remedy. A clerk must correct it out-of-band until the
  form supports it.
- **OCR is synchronous** (seconds per page in the upload request).
  An async OCR worker is the real fix; deferred with ADR-005.
- **No backup/restore drill yet** (M4). Backups must be enabled and
  a restore drilled before real data enters the system.
- **Local JWT stub + disk storage** are dev-only deviations; the
  hosted deploy must use Supabase Auth + Storage as above.
- **Document viewer** shows extracted text + bbox as text; the real
  PDF is served by `GET /invoices/{id}/file` but not embedded in
  the viewer yet.
