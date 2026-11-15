# Phase 4 report — PayableFix hosted pilot (Supabase integration)

Date: 2026-11-15. Status: **hosted preparation COMPLETE — everything
verifiable before deployment is verified; deployment and pilot users
still need founder action.** Product name: **PayableFix** ("AI-powered
invoice verification and accounts payable exception management"; repo
codename stays "AP Invoice Exception Agent"). Hosted project:
`ap-invoice-pilot` (ref `aizmwpvdherbyuznpzur`, Singapore
ap-southeast-1, free Nano, Healthy).

Update 2026-11-15 ~19:05 PKT: all five founder priorities from the
18:45 order are done and verified — storage wiring (P1), hosted
synthetic data + isolation (P2), audit verification (P3), hosted
operational validation prep (P4), deployment preparation (P5).
Final validation re-run by the parent (not taken on the subagent's
word): `make lint` exit 0, `make test-api` **252 passed / 2 skipped**,
web 45 passed, eval v1 all gates pass. Nothing is deployed and nothing
is public. All commits are local only — no push to GitHub.

This report covers the founder's Phase 4 order (12 steps) as far as it has
got. It separates verified results, outstanding blockers, and decisions
requiring approval, as ordered. Nothing here is deployed and nothing is
public. All commits are local only — no push to GitHub.

## Verified results

1. **Connection to the project.** The Supabase Management API credential
   (Personal Access Token, `sbp_…`, stored in the Secure Vault under
   `custom.supabase`) works. Verified live 2026-11-15 ~18:34 with a project
   read: HTTP 200, `ap-invoice-pilot`, `ACTIVE_HEALTHY`, ap-southeast-1.
   An earlier token lacked database scope (403) and three reconnect attempts
   failed with 401 because project API keys were pasted instead of the
   account PAT; the working token was submitted through the secure
   connector link. Direct `psql` to the hosted database is impossible from
   this VM — the egress proxy intercepts non-HTTP TCP ("invalid response
   to SSL negotiation" for both the direct host and the pooler). All hosted
   DB work therefore goes through `POST /v1/projects/{ref}/database/query`
   (HTTP 201, raw body — always `json.loads` it before testing emptiness).
2. **Project configuration and auth settings.** Project URL
   `https://aizmwpvdherbyuznpzur.supabase.co`; JWKS endpoint returns keys.
   Auth signs ES256 (verified on a real token, below); no JWT secret is
   needed for the API (HS256 legacy only).
3. **Migrations reviewed, then applied in order.** All 7 repo migrations
   reviewed; the local-dev auth stub (`20261114130000`, which creates a
   local `auth.users` table) was correctly SKIPPED on hosted, per
   `docs/pilot-prep.md` and the stub's own header. Applied in order:
   `20261114120000_v1_core_schema`, `20261114130001_tenant_settings`,
   `20261114130002_fix_memberships_rls`, `20261114130003_explanation_source`,
   `20261115130000_force_rls_app_role`, `20261115130001_fix_auth_uid_empty_claims`
   — 6/6 recorded in `public.schema_migrations`. (A first apply run falsely
   reported "already applied" because the raw response body `b'[]'` is
   truthy; fixed with `json.loads` and re-run for real.)
4. **App role + FORCE RLS.** Role `ap_invoice_app` created: non-superuser,
   no BYPASSRLS. FORCE RLS on 20 tables. DELETE grants exactly
   `{exceptions, invoice_lines, match_results}`. 21 public tables.
5. **Tenant isolation (structural).** Probe as the app role with no RLS
   context returns 0 rows on `public.invoices`. Note: the database was
   empty at probe time, so the seeded cross-tenant check (tenant A sees
   only A's rows with data present) is still owed after seeding.
   One hosted-only step was needed: Supabase's `postgres` role is not a
   superuser, so `SET ROLE ap_invoice_app` failed until
   `GRANT ap_invoice_app TO postgres` (admin membership, reversible,
   changes nothing for the app role itself).
6. **Real Supabase Auth — API level VERIFIED.** Temporary probe user
   `probe@ap-invoice.internal` created via the Admin API (legacy
   service_role JWT; the new-format `sb_secret_…` key does NOT work for
   the Admin API) and deleted afterwards. Password grant: HTTP 200,
   `expires_in` 3600. Token: alg ES256, kid matches the single JWKS key,
   iss `https://aizmwpvdherbyuznpzur.supabase.co/auth/v1`, aud
   `authenticated`, role `authenticated`. Local API (pilot env,
   `AUTH_PROVIDER=supabase`) verified the token with
   `verify_supabase_token()`; `/api/v1/auth/me` returned 403 "User has no
   tenant membership" without a membership (proves the token verified),
   then 200 with user, email, and membership after the probe membership
   was added. Cleanup done: probe user deleted from hosted auth, local
   stub rows deleted, service-role key files deleted, test servers stopped.
7. **Storage bucket created and verified private.** Bucket
   `invoice-originals`, `public=false`, created 2026-11-15 18:33 PKT.
   Unauthenticated object list returns 400 ("headers must have required
   property 'authorization'") and the public URL returns 400 — nothing
   leaks.
8. **Storage API wiring — DONE and verified live (commit `cf758d7`).**
   New `apps/api/src/ap_invoice/storage.py` (stdlib urllib, no new
   dependency): `STORAGE_BACKEND` (`local` default | `supabase`) and
   `SUPABASE_SERVICE_ROLE_KEY` (env only), both fail-closed at startup;
   tenant-scoped object keys `{tenant_id}/{invoice_id}/{file_sha256}{ext}`;
   `storage_path` reuses the existing column as a `supabase:<key>` marker
   — no migration needed. Upload writes the local file first, then the
   bucket before the INSERT; a bucket failure raises
   `StorageUploadError` (502 `STORAGE_UPLOAD_FAILED`) and audits
   `invoice_upload_failed` on its own connection — no orphan invoice
   row. Downloads branch on the marker through the existing access
   checks. Live verification against the real bucket: upload → object
   exists → API download byte-identical (md5 match); **cross-tenant
   download: tenant B user got exactly 404, never the bytes**;
   **deletion verified** (bucket get → not-found, API download → 404);
   cleanup confirmed (0 file objects in the bucket, 0 test rows in the
   DB). One quirk found live: Supabase reports a missing object as
   HTTP 400 with JSON `statusCode: "404"` (`NoSuchKey`), not HTTP 404 —
   handled for download and delete. There is still NO API delete
   endpoint — deletion is a direct bucket delete with the service-role
   key; a future endpoint must delete the bucket object too.
   `render.yaml` now sets `STORAGE_BACKEND=supabase` for the pilot.
9. **Environment values prepared.** `docs/pilot-env-values.md` lists the
   exact Render and Vercel variables for the founder to apply (no secret
   values in the file). Secrets live in `~/workspace/ap-invoice-pilot-*.txt`
   (mode 600, outside the repo): database password, app-role password,
   publishable (anon) key. The Management API token is vault-only.
   `SUPABASE_SERVICE_ROLE_KEY` added as a row (value never in the file).
10. **Product name recorded.** PayableFix is in user memory, project
    `MEMORY.md`, and this report; the hosted project keeps its name.
11. **Hosted synthetic data seeded (`scripts/seed-hosted.py`).**
    Copied from a fresh local `make seed` via the Management API SQL
    endpoint (direct psql is proxy-blocked): tenants 2, vendors 21,
    contracts 15, contract_prices 45, purchase_orders 60, po_lines 120,
    goods_receipts 80, grn_lines 160, invoices 22 (1 posted, 11 matched,
    1 rejected, 9 exception), invoice_lines 43, match_results 22,
    exceptions 14, approvals 4, erp_postings 1, audit_events 66 — every
    count matches local. Demo tenant renamed "PayableFix Pilot".
    `invoices.uploaded_by` / `approvals.decided_by` remapped to NULL
    (both nullable FKs to `auth.users`); `memberships` and `auth.users`
    never in the dump (asserted); no demo accounts created; the audit
    chain copied untouched (`actor_id` has no FK). Seeded invoices have
    `storage_path = NULL` — their documents are not in the bucket and
    their downloads 404 by design; download verification applies to new
    uploads (item 8).
12. **Tenant isolation verified with populated data.** Temp-user check
    (membership inserted via SQL, checks as the app role with
    `SET LOCAL request.jwt.claims`, user + membership deleted after):
    pilot member sees invoices 22, vendors 20, exceptions 14, audit 66
    (pilot only), 0 other-tenant rows; other-tenant member sees only its
    1 vendor, 0 pilot rows; no context sees 0 everywhere. Per-tenant
    distribution: pilot 20 vendors, other tenant 1 vendor (total 21).
13. **Audit hash chain verified on hosted (`scripts/verify-audit-chain.py`).**
    Recomputed with the app's own `domain.audit` functions: **PASS, 66
    events, chain intact.** Distribution: invoice_uploaded 22,
    match_completed 22, exception_created 14, exception_decided 4,
    invoice_status_changed 3, invoice_posted 1. Coverage complete
    (22/22 invoices, 14/14 exceptions, decided 4 == decided exceptions
    in the DB, posted 1). Append-only trigger verified: an UPDATE
    attempt inside a rolled-back transaction was blocked with
    `P0001: audit_events is append-only`.
14. **Hosted smoke-test procedure written (`docs/hosted-smoke-test.md`).**
    Split into (A) checks already verified pre-deploy, (B) checks needing
    the deployed API (B1–B14: health, auth, upload → match → decide →
    post, cross-tenant download denial, rate limits, structured logs),
    (C) checks needing the deployed web — including the mandatory 6-item
    login checklist from the Option 2 decision, (D) backup/restore
    verification as a dashboard operation (Supabase daily backups;
    restore drill into a scratch project, founder-side; local backup
    scripts cover local Postgres only and must not be pointed at hosted).
15. **Deployment preparation verified (`render.yaml`).** Blueprint
    creates nothing until applied: service `ap-invoice-api`, runtime
    docker, plan free, region oregon, `healthCheckPath: /health`,
    `autoDeploy: false`, `APP_ENV=pilot`, `AUTH_PROVIDER=supabase`,
    `LLM_PROVIDER=none`, `ERP_ADAPTER=mock`,
    `OCR_ENGINE=text_layer`, `STORAGE_BUCKET=invoice-originals`,
    `STORAGE_BACKEND=supabase`; dashboard-only secrets documented
    (DATABASE_URL, SUPABASE_SERVICE_ROLE_KEY, CORS_ORIGINS,
    SUPABASE_URL; SUPABASE_JWT_SECRET leave UNSET — ES256 via JWKS).
    Vercel needs no config file (`next.config.ts` is minimal;
    Root Directory `apps/web`, env per `docs/pilot-env-values.md`).
16. **Restrictions honored.** No public deploy, no real ERP, no real
    customer invoices, no payments authorized, no scanned-invoice OCR,
    no weakened RLS / financial rules / evaluation gates, no paid
    resources, no GitHub push. No secrets in the repo, logs, or chat —
    with one exception, see blocker 5.

## Outstanding blockers

CLOSED since the interim version: storage wiring (was 2 — done, item 8),
seeding + pilot accounts data (was 3 — seeded, item 11; the accounts
themselves still need the founder's list), audit + upload/download
verification (was 4 — done, items 12–13), smoke-test procedure (was 5 —
written, item 14; execution needs the deploy).

1. **Web UI login — decision taken, verification deferred to post-deploy.**
   The cloud browser runs on a separate VM and cannot reach
   `http://127.0.0.1:3000` (refused "invalid_request"); local Playwright
   Chromium cannot reach any external HTTPS host through the egress
   proxy (`ERR_TUNNEL_CONNECTION_FAILED`, while curl through the same
   proxy works). The login form itself works — it shows "Failed to
   fetch" on submit, which is the network path failing, not the app.
   **Founder decision 2026-11-15 ~18:38: Option 2 — verify the web
   login AFTER the pilot deployment; API-level + automated frontend
   verification accepted for now. No temporary public tunnel. No deploy
   without explicit approval.** The six checks are mandatory on the
   post-deployment smoke-test checklist: (1) Supabase sign-in,
   (2) sign-out, (3) session persistence after refresh, (4) protected
   routes, (5) expired-session handling, (6) tenant and role
   authorization.
2. **Chat-pasted PAT must be revoked.** A token value appeared in chat
   on 2026-11-15. A fresh token is now connected and verified, so the
   exposed one can be revoked in the dashboard (Access Tokens) — a
   founder action.
3. **Deploy approval — NOT granted.** Render and Vercel stay
   preparation-only. The apply order is in `docs/pilot-env-values.md`
   (API first, then web, then set `CORS_ORIGINS` to the real web origin
   and redeploy the API). After the deploy, the agent runs the hosted
   smoke test (including the mandatory 6-item login checklist) and the
   backup drill against the pilot DB; this report is then updated and
   Phase 4 closes.

## Decisions requiring approval (checklist status)

From `docs/founder-approval-checklist.md`, updated:

1. Hosted Supabase project + access — **done** (project created, token
   connected and verified).
2. Pilot users + approval limits — **needed** (founder action 1).
3. RTO/RPO targets — **open** (local restore measured ~5s, restore+verify
   ~8s at dev size; daily 02:00 backups → RPO ≤ 24h; recommendation:
   hosted Supabase daily backups; restore timing to be measured in the
   post-deploy drill).
4. OCR host — **later round only** (pilot stays text-layer).
5. Real documents for the OCR eval set — **later round only**.
6. Uploaded-file storage — **done** (bucket private + API wiring live-verified, commit `cf758d7`).
7. Token lifetime — **leave it** (stub unreachable in pilot).
8. Phase 0 interviews (M0) — **pilot first**.
9. Real screen-reader walkthrough — **founder or pilot user, before
   opening**.
10. Deploy approval (Render + Vercel) — **NOT granted**.

## Exact remaining founder actions, in order

1. **Provide the pilot user list** — emails, roles, approval limits
   (checklist starting point: one clerk, one approver, limit 500,000
   PKR). Pilot accounts are created only from this list. The founder
   creates the auth users in the Supabase dashboard first; the agent
   then adds the memberships from `scripts/pilot-users.template.sql`.
   Demo accounts (`demo1234`) are never created on hosted.
2. **Revoke the chat-exposed PAT** in the Supabase dashboard
   (Access Tokens). A fresh token is already connected and verified, so
   revoking the exposed one breaks nothing.
3. **Approve the deploy** (Render + Vercel) — or say when. Values are
   prepared in `docs/pilot-env-values.md`; apply order: API first, then
   web, then set `CORS_ORIGINS` to the real web origin and redeploy the
   API. `render.yaml` is a blueprint — it creates nothing until applied.
   No paid resources are involved (free tiers only).
4. **Decide RTO/RPO targets** (checklist item 3) — the post-deploy
   restore drill will measure the hosted restore time; until then the
   working numbers are local restore ~5s at dev size and RPO ≤ 24h
   from daily backups.
5. **Real screen-reader walkthrough** (NVDA/VoiceOver) before opening
   the pilot to users — founder or pilot user; the automated checks
   (13/13) are done, the human walkthrough is not.
6. **Later rounds only:** OCR host decision and real documents for the
   OCR eval set. The pilot stays text-layer; scans go to manual entry.

After the deploy, the agent runs the hosted smoke test
(`docs/hosted-smoke-test.md`, including the mandatory 6-item login
checklist) and the backup drill against the pilot DB, then updates this
report and closes Phase 4. Phase 0 interviews (M0) start after the
pilot.
