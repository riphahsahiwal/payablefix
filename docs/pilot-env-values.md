# PayableFix pilot — environment values to apply (founder applies)

Prepared 2026-11-15 during the hosted pilot milestone (Phase 4). Nothing
here is deployed: the Render service and the Vercel project are not created
by this document, and the deploy itself still needs the founder's explicit
approval. **No secret value is written in this file.** Secrets live in
`~/workspace/ap-invoice-pilot-*.txt` (mode 600, outside the repo); copy
them from there into the dashboards, never into chat, the repo, or logs.

## Project (already created, verified live)

- Product: **PayableFix** — AI-powered invoice verification and accounts
  payable exception management.
- Supabase project: `ap-invoice-pilot`, ref `aizmwpvdherbyuznpzur`,
  region ap-southeast-1 (Singapore), free Nano, status Healthy.
- Project URL: `https://aizmwpvdherbyuznpzur.supabase.co`
- Database host: `db.aizmwpvdherbyuznpzur.supabase.co:5432`, dbname `postgres`.
- Storage bucket: `invoice-originals` (private, `public=false`; verified
  2026-11-15 — unauthenticated list and public URL both return 400).
- Migrations applied on hosted: 6/6 (v1 + 3 follow-ups + force-RLS app
  role + auth-uid fix). The local-dev auth stub is deliberately NOT
  applied — Supabase provides `auth.users`.
- App role: `ap_invoice_app` (non-superuser, no BYPASSRLS), FORCE RLS on
  20 tables, DELETE only on `exceptions, invoice_lines, match_results`.

## Render — API service `ap-invoice-api` (from `render.yaml`)

Set these in the Render dashboard (Environment tab). Values shown are the
literal values; `<from file>` means copy from the named file.

| Variable | Value |
|---|---|
| `APP_ENV` | `pilot` |
| `AUTH_PROVIDER` | `supabase` |
| `SUPABASE_URL` | `https://aizmwpvdherbyuznpzur.supabase.co` |
| `DATABASE_URL` | `postgresql://ap_invoice_app:<app-role password>@db.aizmwpvdherbyuznpzur.supabase.co:5432/postgres` — password from `~/workspace/ap-invoice-pilot-app-role-pw.txt`. Never the superuser (`postgres`) — it bypasses RLS. |
| `LLM_PROVIDER` | `none` |
| `ERP_ADAPTER` | `mock` |
| `LLM_DAILY_CALL_CAP` | `100` |
| `OCR_ENGINE` | `text_layer` |
| `STORAGE_BUCKET` | `invoice-originals` |
| `STORAGE_BACKEND` | `supabase` |
| `SUPABASE_SERVICE_ROLE_KEY` | The project's service role key (dashboard > Settings > API > `service_role`, or the legacy service_role JWT from the Management API `GET /v1/projects/{ref}/api-keys`). **Secret** — server-side Storage calls only, never in the client bundle, never in the repo, never in chat. Without it the API refuses to start with `STORAGE_BACKEND=supabase`. |
| `CORS_ORIGINS` | The deployed Vercel web origin, e.g. `https://<pilot-web>.vercel.app` — set AFTER the web deploys (see order below). Until then the API rejects browser calls from any origin. |
| `SUPABASE_JWT_SECRET` | **Leave unset.** The project signs ES256 tokens verified via JWKS; no JWT secret is needed. (Only legacy HS256 projects need one.) |

## Vercel — web project (PayableFix pilot web)

| Variable | Value |
|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | `https://aizmwpvdherbyuznpzur.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | The project's publishable key, from `~/workspace/ap-invoice-pilot-anon-key.txt`. Public by design (it ships in the client bundle); it grants nothing by itself. |
| `NEXT_PUBLIC_API_BASE_URL` | The deployed Render API URL, e.g. `https://ap-invoice-api.onrender.com` — set after the API deploys. |

## Apply order (chicken-and-egg, both URLs needed)

1. Create the Render API service from `render.yaml` (or the dashboard)
   with all variables above **except** `CORS_ORIGINS` (leave it empty
   for the first deploy; the API will start and answer `/health`).
2. Create the Vercel web project with the three variables above, using
   the Render API URL for `NEXT_PUBLIC_API_BASE_URL`.
3. Set `CORS_ORIGINS` on Render to the Vercel web origin and redeploy
   the API. Until step 3, browser calls from the web app are blocked by
   CORS by design — that is the expected state, not a failure.

## Files holding the secrets (all mode 600, outside the repo)

- `~/workspace/ap-invoice-pilot-db-pw.txt` — hosted Postgres superuser
  (`postgres`) password, set via the Management API 2026-11-15. Needed
  only for admin work (migrations, role changes); never for the app.
- `~/workspace/ap-invoice-pilot-app-role-pw.txt` — `ap_invoice_app`
  password. This is the `DATABASE_URL` password for Render.
- `~/workspace/ap-invoice-pilot-anon-key.txt` — the publishable (anon)
  key. Public by design; the file exists so the value is on hand.

The Management API token (Personal Access Token, `sbp_…`) is stored in
the Secure Vault under `custom.supabase`. A token value appeared in chat
on 2026-11-15 — rotate it in the dashboard (Access Tokens) once the
milestone completes, and re-submit the fresh token through the secure
connector link if further Management API work is needed.

## Still open before the pilot opens (see `docs/founder-approval-checklist.md`)

- Pilot users + approval limits (founder's list: emails, roles, limits).
- Web UI login against hosted Auth (blocked in this environment; see the
  Phase 4 report — options: temporary tunnel, verify after deploy, or
  accept API-level + unit-test verification).
- Seeding synthetic data + creating pilot accounts on the hosted DB.
- Hosted smoke test + backup drill.
- API wiring from local-disk uploads to the `invoice-originals` bucket
  (code change, not configuration).
- Deploy approval for Render + Vercel.
