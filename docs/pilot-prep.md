# Controlled pilot — preparation (2026-11-15)

A pilot is a hosted copy of the app, run by the founder's team, with
**synthetic data only**. Nothing here deploys anything, connects a real
ERP, or touches real financial data. Deploying the pilot is a founder
dashboard action; this document is the preparation for it.

## Pilot scope

- **Who**: the founder's team only (founder + up to 2 pilot users).
  No external users, no public URL shared anywhere.
- **What**: the full workflow on synthetic data — upload a synthetic
  invoice → extraction → matching → exception → explanation → human
  approval → mock ERP posting → audit verification.
- **Data**: the existing synthetic seed only (21 vendors, 60 POs,
  80 GRNs, 15 contracts, 22 invoices, 14 exceptions — `make seed`).
  No real supplier invoices, no real PO/GRN data, no real money.
- **ERP**: the mock adapter only (`ERP_ADAPTER=mock`). Posting
  creates a `MOCK-…` draft id, never a real ERP document.
- **LLM**: none (`LLM_PROVIDER=none`). Explanations are the
  template-based LangGraph flow; no document text leaves the host.
- **OCR**: text-layer only for the first pilot (`OCR_ENGINE=text_layer`,
  ADR-005). Scanned documents go to manual entry. Tesseract is the
  candidate for a later pilot round, after the hosted smoke test in
  `docs/ocr-comparison.md` passes.

## Founder steps (in order — nothing here is done by the agent)

1. **Hosted Supabase project** (free tier) in the dashboard. Note the
   Postgres connection string and project URL. Apply the migrations
   **without** the local `auth` stub (`20261114130000_auth_stub.sql` —
   hosted Supabase provides `auth.users`); apply v1 + the three
   follow-ups + `20261115130000_force_rls_app_role.sql` (FORCE RLS +
   the `auth_user_by_id` lookup; its service-user insert and
   credential function skip themselves on hosted Supabase, where
   `auth.users` has `encrypted_password`) + `20261115130001` (skips
   itself on hosted) in order. Create the MCP service user in the
   Supabase dashboard (email `mcp-service@ap-invoice.internal`, any
   unusable password — it never logs in) and give it a `viewer`
   membership in the pilot tenant; the MCP server acts as that user.
2. **App database role**: run `scripts/db-create-app-role.sql` as the
   database owner with a strong random password. The API connects as
   `ap_invoice_app`, never as the superuser (security review finding
   A). Verify `rolsuper=f, rolbypassrls=f`.
3. **Supabase Auth**: set `AUTH_PROVIDER=supabase` and `SUPABASE_URL`
   to the project URL (the startup guard refuses any other
   combination in the pilot). Current projects sign ES256 — no secret
   needed, keys come from the project's JWKS. Legacy HS256 projects
   only: set `SUPABASE_JWT_SECRET` to the project's JWT secret
   (dashboard > Settings > API). The stub password login
   (`POST /auth/login`) is disabled in the pilot — pilot users sign
   in through Supabase Auth (dashboard invites or the hosted login),
   and their memberships are inserted by the founder/admin (SQL),
   never by the API.
4. **Render API service**: `render.yaml` now sets `APP_ENV: pilot`
   (fixed in Phase 3 item 2 — the old `prod` value is gone) and
   declares `AUTH_PROVIDER: supabase`. Apply the blueprint (free
   tier, `autoDeploy: false`). Enter the pilot values from
   `.env.pilot.example` as dashboard secrets, after validating the
   filled-in file:
   `bash scripts/validate-pilot-env.sh .env.pilot` — it fails on any
   leftover placeholder, on a superuser DATABASE_URL, and on a
   non-pilot APP_ENV. Do not commit the filled-in file. **Invoice
   storage**: set `STORAGE_BACKEND=supabase` and
   `SUPABASE_SERVICE_ROLE_KEY` to the project's service role key
   (dashboard > Settings > API > `service_role` — server-side only,
   never in the client bundle). The private bucket
   `invoice-originals` already exists on the pilot project; the API
   uploads each original under
   `{tenant_id}/{invoice_id}/{file_sha256}{ext}` and serves downloads
   only through the API endpoint (tenant-scoped, never a public URL).
   If a bucket upload fails, the whole upload fails with 502 and an
   `invoice_upload_failed` audit event — no invoice row is left
   behind. Leave `STORAGE_BACKEND=local` only for throwaway runs:
   files on the Render host's disk are lost when the host restarts.
5. **Netlify web site**: deploy the web site (config in
   `apps/web/netlify.toml`); set
   `NEXT_PUBLIC_API_BASE_URL` to the pilot API URL and `CORS_ORIGINS`
   to the pilot web URL only.
6. **Seed synthetic data**: run `make seed` against the hosted DB
   (or the seed step in the deploy checklist). Confirm the seed counts
   match local (21 vendors, 60 POs, 80 GRNs, 15 contracts).
7. **Pilot accounts**: create one account per pilot user with an
   individual strong password (clerk + approver roles at minimum),
   using `scripts/pilot-users.template.sql` — the founder replaces
   the `<...>` placeholders (emails, roles, approval limits) with
   the real pilot users; the file invents nothing and refuses to
   run unfilled. **Delete the demo accounts** (`demo1234`) the seed
   created from the hosted database — they must never exist outside
   local dev.
8. **Smoke test** (below) — all steps must pass before anyone else
   is invited.
9. **Backups**: install the scheduled backup on the pilot host
   (`scripts/backup-cron.txt`: daily 02:00,
   `scripts/backup-scheduled.sh` — 7 daily + 4 weekly retention,
   verified locally 2026-11-15: restore 5 s, restore+verify 8 s on
   dev data) and confirm the hosted DB's backup schedule (Supabase
   daily backups) and note where the storage bucket is copied to
   (`docs/backup-restore.md` — the schedule is ready; the host
   install is a founder step).

## Pilot smoke test (run on the pilot host, synthetic data)

1. `GET /health` → up, DB reachable, `llm_provider: none`.
2. Log in as the pilot clerk → upload `eval/datasets/samples/sample-03.pdf`
   → invoice matches clean.
3. Upload a price-fault invoice (correct a price above the contract
   rate) → exception appears with an explanation.
4. Log in as the pilot approver → approve → post to the mock ERP →
   draft id `MOCK-…`; repost with the same idempotency key → `replayed:
   true`, exactly one posting.
5. `POST /audit/verify` → chain intact.
6. Cross-tenant check: the pilot clerk's `X-Tenant-ID` for another
   tenant → 403; the demo tenant's invoices are not visible to the
   pilot tenant.
7. Upload the same file twice → second upload is 409 `DUPLICATE_FILE`.
8. Storage: `GET /invoices/{id}/file` returns the uploaded bytes
   byte-identical (md5); a tenant-B user gets 404 on tenant A's file;
   after deleting the object from the bucket, the download is 404.
9. Login verification (mandatory, founder decision 2026-11-15 Option
   2 — web login is verified AFTER the pilot deployment): (1)
   Supabase sign-in, (2) sign-out, (3) session persistence after
   refresh, (4) protected routes, (5) expired-session handling,
   (6) tenant and role authorization.

If any step fails, the pilot does not open. The failure goes in
`docs/PROGRESS.md` with what was seen, not a claim that it passed.

## Acceptance criteria (pilot succeeds when…)

- The smoke test passes end to end on the hosted pilot.
- Two pilot users complete the full workflow independently without
  agent help, on synthetic data.
- The audit chain verifies intact after a day of pilot use.
- The backup drill (`scripts/backup-drill.sh`, pointed at a copy of
  the pilot DB) restores counts, documents and chain intact.
- No real data entered the pilot, no real ERP call was made, no
  secret was pasted in chat or committed.

## Rollback

There is no production data to protect: rollback is teardown. Delete
the Render service, the Netlify site and the hosted Supabase
project (or keep them stopped for the next round). Nothing in the
pilot can affect local dev — the local cluster and `.env` are untouched.

## Open items (founder decisions)

- OCR worker host (Tesseract vs RapidOCR vs none) — see
  `docs/ocr-comparison.md`. Default for the first pilot: none.
- Web sign-in through Supabase Auth: DONE in Phase 3 (item 1) —
  the login page now signs in via `@supabase/supabase-js`
  (`signInWithPassword`) when `NEXT_PUBLIC_SUPABASE_URL` and
  `NEXT_PUBLIC_SUPABASE_ANON_KEY` are set, mirrors the session
  access token into the existing `ap_token` cookie, refreshes it on
  token refresh, and signs out of Supabase on logout
  (`apps/web/lib/supabase.ts`, `apps/web/lib/auth.tsx`; 15 new
  Vitest tests; stub mode unchanged for local dev/E2E). Still to
  verify against the live project (Phase 3 item 5 — needs founder
  access). Until then, pilot API access is via tokens obtained from
  Supabase Auth directly.
- Supabase Storage for the pilot's uploaded files: DONE 2026-11-15 —
  private bucket `invoice-originals` on the pilot project
  (`STORAGE_BACKEND=supabase`, `SUPABASE_SERVICE_ROLE_KEY` in the
  Render env; see `apps/api/src/ap_invoice/storage.py`). Verified
  live against the real bucket: upload → object exists → API
  download byte-identical (md5), public URL refused, tenant-B user
  gets 404 on tenant A's file, bucket delete → object gone and API
  download 404. Local disk (`STORAGE_BACKEND=local`) stays the
  dev/E2E default. The API has no delete endpoint — deletion is a
  direct bucket delete with the service role key.
- Pilot user list and their approval limits.
- RTO/RPO targets for the pilot backups.
