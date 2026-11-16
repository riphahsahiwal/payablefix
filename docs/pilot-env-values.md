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
| `DATABASE_URL` | `postgresql://ap_invoice_app.aizmwpvdherbyuznpzur:<app-role password>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres` — Session pooler, `<user>.<project-ref>` form, port 5432. Password from `~/workspace/ap-invoice-pilot-app-role-pw.txt`. **Corrected 2026-11-16:** the direct-host form (`db.<ref>.supabase.co:5432`) does NOT work from Render — the value and password were both proven correct and the connection still failed with zero sessions; the pooler form is the working one (verified live 12:00 PKT). Never the superuser (`postgres`) — it bypasses RLS. |
| `LLM_PROVIDER` | `none` |
| `ERP_ADAPTER` | `mock` |
| `OCR_ENGINE` | `text_layer` |

> Note 2026-11-16: `LLM_DAILY_CALL_CAP` was listed here and has
> been removed — the app never reads that variable (no match in
> `apps/api/src`, tests, Makefile, or scripts), and with
> `LLM_PROVIDER=none` no LLM call can happen at all. Setting it
> on Render would do nothing.
| `STORAGE_BUCKET` | `invoice-originals` |
| `STORAGE_BACKEND` | `supabase` |
| `SUPABASE_SERVICE_ROLE_KEY` | The LEGACY service_role JWT (dashboard > Settings > API > Legacy API keys — the long `eyJ…` value, not the new-format `sb_secret_…` key). **Secret** — server-side Storage calls only, never in the client bundle, never in the repo, never in chat. This exact credential was verified live against the bucket in Phase 4 (commit `cf758d7`). Without it the API refuses to start with `STORAGE_BACKEND=supabase`. |
| `CORS_ORIGINS` | The deployed Vercel web origin, e.g. `https://<pilot-web>.vercel.app` — set AFTER the web deploys (see order below). Until then the API rejects browser calls from any origin. |
| `SUPABASE_JWT_SECRET` | **Leave unset.** The project signs ES256 tokens verified via JWKS; no JWT secret is needed. (Only legacy HS256 projects need one.) |

## Netlify — web project (PayableFix pilot web)

$0 Free plan — commercial use allowed (unlike Vercel Hobby, whose
terms forbid it). No card required. Config in
`apps/web/netlify.toml` (Base directory `apps/web`, build
`pnpm build`, publish `.next`). See
`docs/zero-budget-launch-plan.md` §2 for the comparison and the
evidence.

| Variable | Value |
|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | `https://aizmwpvdherbyuznpzur.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | The project's publishable key, from `~/workspace/ap-invoice-pilot-anon-key.txt`. Public by design (it ships in the client bundle); it grants nothing by itself. |
| `NEXT_PUBLIC_API_BASE_URL` | The deployed Render API URL, e.g. `https://payablefix.onrender.com` — set after the API deploys. |

## Apply order (chicken-and-egg, both URLs needed)

1. Create the Render API service from `render.yaml` (or the dashboard)
   with all variables above **except** `CORS_ORIGINS` (leave it empty
   for the first deploy; the API will start and answer `/health`).
2. Create the Netlify web site with the three variables above, using
   the Render API URL for `NEXT_PUBLIC_API_BASE_URL`.
3. Set `CORS_ORIGINS` on Render to the Netlify web origin and redeploy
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

## Still open before the pilot opens (see `docs/founder-approval-checklist.md` and `docs/zero-budget-launch-plan.md`)

- Pilot users + approval limits (founder's list: emails, roles, limits).
  The founder creates the auth users in the dashboard first; the agent
  then runs the corrected `scripts/pilot-users.template.sql` (targets
  the existing seeded tenant "PayableFix Pilot" — it no longer creates
  a tenant).
- Revoke the chat-exposed PAT (dashboard > Access Tokens). A fresh
  token is already connected and verified (project read 200,
  ACTIVE_HEALTHY, re-verified 2026-11-16 ~01:00).
- Deploy approval for Render + Netlify (Vercel is OUT — Hobby forbids
  commercial use; the $0 decision forbids Pro. See
  `docs/zero-budget-launch-plan.md` §2).
- RTO/RPO targets (founder decision; the post-deploy restore drill
  measures the hosted restore time).
- Real screen-reader walkthrough before opening (founder or pilot user).

Closed in Phase 4 (not open any more): seeding synthetic data, storage
API wiring (live-verified), hosted audit-chain + isolation checks,
smoke-test procedure, `render.yaml` blueprint. Web UI login is verified
after deployment per founder decision Option 2 (mandatory 6-item login
checklist on the post-deploy smoke test).
