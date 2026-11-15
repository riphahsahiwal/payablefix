# Phase 4 report — PayableFix hosted pilot (Supabase integration)

Date: 2026-11-15. Status: **partial — hosted platform verified, pilot data and
deployment still open.** Product name: **PayableFix** ("AI-powered invoice
verification and accounts payable exception management"; repo codename stays
"AP Invoice Exception Agent"). Hosted project: `ap-invoice-pilot`
(ref `aizmwpvdherbyuznpzur`, Singapore ap-southeast-1, free Nano, Healthy).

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
   leaks. The API wiring (uploads through the bucket instead of local
   disk) is in progress; see blockers.
8. **Environment values prepared.** `docs/pilot-env-values.md` lists the
   exact Render and Vercel variables for the founder to apply (no secret
   values in the file). Secrets live in `~/workspace/ap-invoice-pilot-*.txt`
   (mode 600, outside the repo): database password, app-role password,
   publishable (anon) key. The Management API token is vault-only.
9. **Product name recorded.** PayableFix is in user memory, project
   `MEMORY.md`, and this report; the hosted project keeps its name.
10. **Restrictions honored.** No public deploy, no real ERP, no real
    customer invoices, no payments authorized, no scanned-invoice OCR,
    no weakened RLS / financial rules / evaluation gates, no paid
    resources, no GitHub push. No secrets in the repo, logs, or chat —
    with one exception, see blocker 6.

## Outstanding blockers

1. **Web UI login — environment-blocked, decision taken.** The cloud
   browser runs on a separate VM and cannot reach `http://127.0.0.1:3000`
   (refused "invalid_request"); local Playwright Chromium cannot reach
   any external HTTPS host through the egress proxy
   (`ERR_TUNNEL_CONNECTION_FAILED`, while curl through the same proxy
   works). The login form itself works — it shows "Failed to fetch" on
   submit, which is the network path failing, not the app. **Founder
   decision 2026-11-15 ~18:38: Option 2 — verify the web login AFTER the
   pilot deployment; API-level + automated frontend verification accepted
   for now. No temporary public tunnel. No deploy without explicit
   approval.** The six checks are mandatory on the post-deployment
   smoke-test checklist: (1) Supabase sign-in, (2) sign-out,
   (3) session persistence after refresh, (4) protected routes,
   (5) expired-session handling, (6) tenant and role authorization.
2. **Storage API wiring — in progress.** The bucket exists and is
   private; the API still writes uploads to local disk. The wiring
   (supabase storage backend, tenant-scoped object keys
   `{tenant_id}/{invoice_id}/{file_sha}{ext}`, downloads through the
   API's existing access checks) is being implemented with tests first
   and will be verified against the real bucket (upload → object exists
   → download byte-identical → cleanup). This report will be updated
   when it lands.
3. **Seeding + pilot accounts — needs the pilot user list.** The hosted
   DB is empty except for schema. Seeding synthetic data and creating
   pilot accounts needs the founder's list: emails, roles, approval
   limits (checklist starting point: one clerk, one approver, limit
   500,000 PKR). Demo accounts (`demo1234`) must NOT be created on
   hosted.
4. **Audit hash-chain + upload/download verification on hosted.** Needs
   seeded data and the storage wiring (blockers 2–3).
5. **Hosted smoke test + backup drill.** Needs seeding and a deployed
   API. The local API cannot reach the hosted DB (egress proxy), so the
   DB-dependent smoke-test parts are constrained until the API is
   deployed.
6. **Chat-pasted PAT must be revoked.** A token value appeared in chat
   on 2026-11-15. A fresh token is now connected and verified, so the
   exposed one can be revoked in the dashboard (Access Tokens) — a
   founder action.
7. **Deploy approval — NOT granted.** Render and Vercel stay
   preparation-only. The apply order is in `docs/pilot-env-values.md`
   (API first, then web, then set `CORS_ORIGINS` to the real web origin
   and redeploy the API).

## Decisions requiring approval (checklist status)

From `docs/founder-approval-checklist.md`, updated:

1. Hosted Supabase project + access — **done** (project created, token
   connected and verified).
2. Pilot users + approval limits — **needed** (blocker 3).
3. RTO/RPO targets — **open** (local restore measured ~5s, restore+verify
   ~8s at dev size; daily 02:00 backups → RPO ≤ 24h; recommendation:
   hosted Supabase daily backups).
4. OCR host — **later round only** (pilot stays text-layer).
5. Real documents for the OCR eval set — **later round only**.
6. Uploaded-file storage — **bucket done, wiring in progress** (blocker 2).
7. Token lifetime — **leave it** (stub unreachable in pilot).
8. Phase 0 interviews (M0) — **pilot first**.
9. Real screen-reader walkthrough — **founder or pilot user, before
   opening**.
10. Deploy approval (Render + Vercel) — **NOT granted**.

## Exact remaining actions, in order

1. Founder: provide the pilot user list (blocker 3) and, when ready,
   approve the deploy (blocker 7); revoke the chat-exposed token
   (blocker 6).
2. Agent: finish the storage wiring and verify it against the real
   bucket; update this report.
3. Agent: seed synthetic data on the hosted DB and create the pilot
   accounts from `scripts/pilot-users.template.sql` (founder creates the
   auth users in the dashboard first); run the seeded cross-tenant
   isolation check and the audit hash-chain verification.
4. Founder: apply the Render + Vercel values from
   `docs/pilot-env-values.md` (or approve the agent to prepare the
   services — creating them is still a founder decision).
5. Agent: run the hosted smoke test (including the mandatory 6-item
   login checklist from blocker 1) and the backup drill against the
   pilot DB; update this report and close Phase 4.
