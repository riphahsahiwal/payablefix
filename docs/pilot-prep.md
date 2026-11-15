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
   follow-ups in order.
2. **App database role**: run `scripts/db-create-app-role.sql` as the
   database owner with a strong random password. The API connects as
   `ap_invoice_app`, never as the superuser (security review finding
   A). Verify `rolsuper=f, rolbypassrls=f`.
3. **JWT secret**: generate a strong random value (≥ 32 bytes), store
   it in the password manager, enter it as `JWT_SECRET` in the Render
   dashboard. `APP_ENV=pilot` refuses to start on the dev default.
4. **Render API service**: apply `render.yaml` (free tier,
   `autoDeploy: false`). Enter the pilot values from
   `.env.pilot.example` as dashboard secrets. Do not commit them.
5. **Vercel web app**: deploy the web app; set
   `NEXT_PUBLIC_API_BASE_URL` to the pilot API URL and `CORS_ORIGINS`
   to the pilot web URL only.
6. **Seed synthetic data**: run `make seed` against the hosted DB
   (or the seed step in the deploy checklist). Confirm the seed counts
   match local (21 vendors, 60 POs, 80 GRNs, 15 contracts).
7. **Pilot accounts**: create one account per pilot user with an
   individual strong password (clerk + approver roles at minimum).
   **Delete the demo accounts** (`demo1234`) the seed created from
   the hosted database — they must never exist outside local dev.
8. **Smoke test** (below) — all steps must pass before anyone else
   is invited.
9. **Backups**: confirm the hosted DB's backup schedule (Supabase
   daily backups) and note where the storage bucket is copied to
   (`docs/backup-restore.md` — the production plan, not yet in place).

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
the Render service, the Vercel deployment and the hosted Supabase
project (or keep them stopped for the next round). Nothing in the
pilot can affect local dev — the local cluster and `.env` are untouched.

## Open items (founder decisions)

- OCR worker host (Tesseract vs RapidOCR vs none) — see
  `docs/ocr-comparison.md`. Default for the first pilot: none.
- Whether the pilot uses Supabase Auth or keeps the local JWT stub
  for round one (the stub works hosted once `JWT_SECRET` is real,
  but Supabase Auth is the intended replacement).
- Supabase Storage vs local disk for the pilot's uploaded files
  (the API's `storage_dir` is local disk by default; the pilot host
  is ephemeral, so files must live in a bucket or be re-uploaded).
- Pilot user list and their approval limits.
- RTO/RPO targets for the pilot backups.
