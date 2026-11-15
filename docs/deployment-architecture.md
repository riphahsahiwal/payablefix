# Deployment architecture — AP Invoice Exception Agent

**Status 2026-11-15:** no production deployment exists. This document
describes the decided architecture (ADR-005), the hosting configs that
are ready, and the founder steps that remain. Nothing here deploys
anything; every live resource needs a separate founder approval.

## Topology (decided)

```
Browser ──> Netlify Free (Next.js web, apps/web/netlify.toml)
                 │  NEXT_PUBLIC_API_BASE_URL, CORS_ORIGINS
                 v
Render free tier (FastAPI API, Docker, 512 MB) ──> Supabase Postgres (hosted, free tier)
   OCR_ENGINE=text_layer (ADR-005)                    RLS on every tenant table
   LLM_PROVIDER=none                                 audit hash-chain in-DB
   ERP_ADAPTER=mock
```

- **Web:** Netlify Free. Next.js build via `apps/web/netlify.toml`
  (Base directory `apps/web`, `pnpm build`, publish `.next`);
  no server-side secrets. Only `NEXT_PUBLIC_API_BASE_URL` is
  public by design. **Changed 2026-11-16:** Vercel Hobby is OUT —
  its terms forbid commercial use; Netlify Free allows it (see
  `docs/zero-budget-launch-plan.md` §2). No code change was needed
  to move — the app uses no server actions, route handlers,
  middleware, or `next/image`; pages are client components
  fetching the API + Supabase JS from the browser (the two `[id]`
  routes are dynamic, so a static-only host would not work).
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
  provides `auth.users`. Auth is Supabase Auth (Phase 2 P2 — the API
  verifies Supabase tokens, HS256 via secret or ES256 via JWKS; the
  stub password login is disabled in hosted envs). **Storage is
  Supabase Storage** (private bucket `invoice-originals`,
  `STORAGE_BACKEND=supabase`) — closed in Phase 4, live-verified
  (upload → byte-identical download, cross-tenant 404, deletion);
  the old "local disk, decision open" text is superseded.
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
| `AUTH_PROVIDER` | yes | `supabase` (hosted) — the stub is refused in hosted envs by the startup guard | `render.yaml` / Render dashboard |
| `SUPABASE_URL` | yes | hosted project URL | Render dashboard |
| `SUPABASE_JWT_SECRET` | yes (legacy HS256 only) | empty for current (ES256/JWKS) projects; the project's JWT secret only for legacy HS256 | Render dashboard (secret), only if legacy |
| `JWT_SECRET` | yes (stub only) | **not used in the pilot** — the stub provider is refused in hosted envs. Local dev default only; never set it for the pilot | local `.env` only |
| `CORS_ORIGINS` | yes | deployed Netlify origin only | Render dashboard |
| `APP_ENV` | yes | `pilot` for the pilot (set in `render.yaml`; fixed in Phase 3 item 2 — the old `prod` value is gone). The guard's hosted set is `production` / `prod` (alias) / `staging` / `pilot` | `render.yaml` |
| `LLM_PROVIDER` | yes | `none` | `render.yaml` |
| `ERP_ADAPTER` | yes | `mock` | `render.yaml` |
| `OCR_ENGINE` | yes | `text_layer` (ADR-005; `tesseract` is the candidate after a hosted smoke test) | `render.yaml` |
| `STORAGE_BUCKET` | yes | `invoice-originals` | `render.yaml` |
| `STORAGE_DIR` | yes | `/app/storage/invoice-originals` | set by the Dockerfile (`ENV`), not a dashboard secret |
| `NEXT_PUBLIC_API_BASE_URL` | web | deployed API origin | Netlify dashboard |
| `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_*`, `LANGFUSE_*` | **no** (removed from `.env.example` 2026-11-15) | none | not needed; never send real client data to a free LLM endpoint without written permission |

No real secret exists in this repo (secret scan 2026-11-14; the demo
JWT secret is a dev default, the demo passwords are `demo1234`).
Production secrets are entered in the Render/Netlify dashboards by the
founder, never committed, never pasted in chat.

## Hosting configs ready

- `apps/api/Dockerfile` — slim Python 3.12 image, base deps only
  (no OCR packages), non-root user, `/health` healthcheck.
  **Build-verified 2026-11-15 (Phase 2 P3)** with buildah
  `--isolation=chroot --storage-driver vfs`: this VM's sandbox
  blocks the setns(2) call runc needs, so plain `docker build` /
  `docker run` cannot execute here; the image is the same Dockerfile
  and builds normally on a host with container support (e.g.
  Render). The build also caught and fixed a real bug: the app's
  default storage dir resolves to `/storage` inside the image
  (config `_ROOT` is `/` there), which the non-root user cannot
  create — the Dockerfile now sets
  `ENV STORAGE_DIR=/app/storage/invoice-originals`. Smoke-tested in
  the image: /health, login, list, upload (extraction + matching),
  file download byte-identical, pilot guard (stub refused in pilot,
  Supabase mode starts, login 403). See the Phase 2 report.
- `render.yaml` — Render blueprint for the API service (free tier,
  `autoDeploy: false`). Applying it is a founder dashboard action.
  `APP_ENV` is `pilot` (fixed in Phase 3 item 2).
- `apps/web/netlify.toml` — Netlify configuration for the web
  (Base directory `apps/web`, `pnpm build`, publish `.next`, Node
  22). Added 2026-11-16 for the $0 launch (Vercel Hobby forbids
  commercial use; Netlify Free allows it — see
  `docs/zero-budget-launch-plan.md` §2). No code change, no new
  dependency.
- `docs/adr/0005-worker-hosting.md` — the hosting decision and its
  measured evidence.

## Founder steps before any public demo (in order)

1. Create the hosted Supabase project(s) (free tier) in the
   Supabase dashboard; note the Postgres connection string and
   project URL.
2. Apply migrations to the hosted DB **except** the local auth stub;
   verify `auth.users` exists from Supabase itself. The full list is
   v1 + three follow-ups + `20261115130000_force_rls_app_role` +
   `20261115130001_fix_auth_uid_empty_claims` (see
   `docs/pilot-prep.md` step 1); create the app role with
   `scripts/db-create-app-role.sql` and the MCP service user in the
   dashboard.
3. Validate the pilot env file before entering anything in a
   dashboard: `bash scripts/validate-pilot-env.sh .env.pilot` — it
   fails on any leftover placeholder, on a superuser DATABASE_URL,
   and on a non-pilot APP_ENV. Provision pilot users from
   `scripts/pilot-users.template.sql` (founder fills in the emails,
   roles and approval limits); delete the seed demo accounts.
4. Apply `render.yaml` in the Render dashboard (`APP_ENV` is
   already `pilot`, fixed in Phase 3 item 2); enter `DATABASE_URL`,
   `AUTH_PROVIDER=supabase`, `SUPABASE_URL`, `CORS_ORIGINS` as secrets.
5. Deploy the web to Netlify (config in `apps/web/netlify.toml`);
   set `NEXT_PUBLIC_API_BASE_URL` and the two Supabase public vars.
6. Verify on the deploy commit: `make ci` + `make eval` green,
   smoke workflow passes, `POST /audit/verify` returns intact,
   first manual backup taken and verified (`docs/pilot-backup-restore.md`
   + `docs/zero-budget-launch-plan.md` §5 — Supabase Free has no
   automatic backups, so the scheduled local script does NOT cover
   the hosted pilot).
7. Decide the OCR worker (ADR-005 follow-up) only if scanned
   invoices must work in the demo.

## Known production gaps (carried, not hidden)

- **OCR is synchronous** (seconds per page in the upload request).
  An async OCR worker is the real fix; deferred with ADR-005.
- **Backups are manual, not scheduled, on the hosted pilot.**
  Supabase Free has no automatic backups; the drill passed on dev
  (2026-11-15) and the scheduled script + retention are verified
  locally (restore 5 s, restore+verify 8 s on dev data), but the
  local scheduled script covers the local cluster only. The hosted
  pilot's backup is a manual `pg_dump` after every session with
  data changes (see `docs/pilot-backup-restore.md` and
  `docs/zero-budget-launch-plan.md` §5) — there is no backup until
  the first dump exists.
- **Local disk storage — resolved.** The pilot no longer uses the
  container's disk: Phase 4 wired Supabase Storage (bucket
  `invoice-originals`, private) and live-verified it.
- **Document viewer** shows extracted text + bbox as text; the real
  PDF is served by `GET /invoices/{id}/file` but not embedded in
  the viewer yet.

## Docker build verification (Phase 2 P3, 2026-11-15)

What was verified, and what was not:

- **Verified:** the Dockerfile builds (buildah, docker format,
  930 MB, HEALTHCHECK preserved) and the image runs: /health,
  stub login, /me, invoice list, upload → exception, file download
  byte-identical (md5 `2ae59360becaa5034347415057eadb40`), pilot
  guard behaviour (stub refused in pilot; Supabase mode starts,
  password login 403, unauthenticated 401). One real bug found and
  fixed (storage dir `/storage` → `/app/storage/invoice-originals`).
  The image was loaded into the local Docker daemon via a
  docker-archive round-trip (`localhost/ap-invoice-api:p2`).
- **Not verified on this VM:** `docker build` / `docker run`
  themselves — the sandbox blocks setns(2), so runc cannot start a
  container here at all (verified: `nsenter -m` fails EPERM even as
  root with CAP_SYS_ADMIN; `unshare -m` works, which is why
  buildah's chroot isolation works). Registry pulls are also flaky
  through the egress proxy (Go TLS handshake timeouts / EOF); the
  base images were fetched with curl (resumable, hash-verified) and
  imported. None of this affects Render, which builds and runs
  containers normally — but the first Render build is still the
  deploy-time proof, and its log should be kept.
- **Assumptions recorded:** the image built here is byte-equivalent
  in content to what `docker build` would produce from the same
  Dockerfile (same base layers, same uv sync from the same lockfile,
  same source copy); the layer history differs (buildah/vfs vs
  Docker/overlay2), which does not affect runtime behaviour.
