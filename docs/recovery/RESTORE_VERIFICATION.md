# PayableFix — Restore verification checklist

**Scope:** the restricted, synthetic-data-only demo. **Status:** 2026-11-18.
This checklist proves a restore. It runs nothing against the live
pilot project — every check targets the **scratch project** created
for the drill.

## Rules

1. **Scratch only.** Every command below takes the scratch
   project's ref or connection string. Never point one at the
   live pilot. A check run against the wrong project is a
   finding, not a pass.
2. **Read-only, with one exception.** All database checks are
   `SELECT`s. The single exception is the append-only trigger
   probe (check D-4): it attempts an `UPDATE` inside a
   transaction that is always rolled back, exactly as
   `scripts/verify-audit-chain.py` does. No write ever lands.
3. **Two baselines.** Compare counts against **both** the backup
   manifest (what the backup claimed) **and** a fresh count taken
   from the pilot just before the drill. Seeded counts alone are
   not enough once the pilot has been used: seeded is 22 invoices,
   14 exceptions, 66 audit events; live at last check (2026-11-18)
   is 24 invoices, 15 exceptions, 81 audit events.
4. **Any failure stops the restore.** A restore that skips a
   failed check proves nothing. Record the failure, tell the
   founder, do not promote the scratch copy.
5. **Record everything** in `docs/PROGRESS.md`: date, scratch
   project ref, backup timestamp restored from, measured restore
   time, counts compared, audit-chain result, bucket-copy status.
   A drill with no written record did not happen.

Placeholders used below: `<scratch-ref>` is the scratch project's
Supabase ref; `<scratch-db-url>` is its session-pooler connection
string as the `postgres` superuser (founder-supplied at run time,
never stored in the repo); `<tenant-id>` is
`11111111-1111-4111-8111-111111111111` ("PayableFix Pilot").

## A. Identity and row counts

### A-1. Auth identities exist with the original IDs

```bash
# Dashboard: Authentication > Users on the scratch project,
# or Management API: GET /v1/projects/<scratch-ref>/auth/admin/users
```

- **Expected:** exactly the two pilot users, with the **same UUIDs**
  as the backup's Auth export: clerk
  `abdullahshafique9d16363@gmail.com` and approver
  `abdullahshafique2019@gmail.com`.
- **Pass:** both users present, IDs match the export exactly,
  emails match.
- **Fail means:** identities were recreated with new IDs (or not
  at all). Every membership and audit `actor_id` now points at
  nobody. Stop — the restore is incomplete.

### A-2. Per-table row counts match the manifest

```sql
-- Run against the scratch database (<scratch-db-url>).
SELECT 'tenants', count(*) FROM public.tenants
UNION ALL SELECT 'memberships', count(*) FROM public.memberships
UNION ALL SELECT 'vendors', count(*) FROM public.vendors
UNION ALL SELECT 'purchase_orders', count(*) FROM public.purchase_orders
UNION ALL SELECT 'po_lines', count(*) FROM public.po_lines
UNION ALL SELECT 'goods_receipts', count(*) FROM public.goods_receipts
UNION ALL SELECT 'grn_lines', count(*) FROM public.grn_lines
UNION ALL SELECT 'contracts', count(*) FROM public.contracts
UNION ALL SELECT 'contract_prices', count(*) FROM public.contract_prices
UNION ALL SELECT 'invoices', count(*) FROM public.invoices
UNION ALL SELECT 'invoice_lines', count(*) FROM public.invoice_lines
UNION ALL SELECT 'extraction_runs', count(*) FROM public.extraction_runs
UNION ALL SELECT 'match_results', count(*) FROM public.match_results
UNION ALL SELECT 'exceptions', count(*) FROM public.exceptions
UNION ALL SELECT 'approvals', count(*) FROM public.approvals
UNION ALL SELECT 'erp_postings', count(*) FROM public.erp_postings
UNION ALL SELECT 'audit_events', count(*) FROM public.audit_events
UNION ALL SELECT 'llm_calls', count(*) FROM public.llm_calls
UNION ALL SELECT 'jobs', count(*) FROM public.jobs
UNION ALL SELECT 'tenant_settings', count(*) FROM public.tenant_settings
ORDER BY 1;
```

- **Expected:** every count equals the backup manifest, and the
  manifest equals the fresh pre-drill count from the pilot.
- **Pass:** all 20 tables match exactly. (The drill's "21 tables"
  count includes `schema_migrations`; check it separately in A-3.)
- **Fail means:** data was lost or duplicated in the restore.
  Stop — do not promote.

### A-3. Migration state is recorded

```sql
SELECT version FROM public.schema_migrations ORDER BY version;
```

- **Expected:** all 7 migration versions present:
  `20261114120000`, `20261114130000`, `20261114130001`,
  `20261114130002`, `20261114130003`, `20261115130000`,
  `20261115130001`.
- **Pass:** all 7 present. If the dump restored the table, they
  are there; if the schema was applied from the repo instead,
  `scripts/db-migrate.sh` records them.
- **Fail means:** the schema and the data disagree about what
  version the database is. Stop.

### A-4. Memberships, roles, and the approval limit

```sql
SELECT u.email, m.role, m.approval_limit
FROM public.memberships m
JOIN auth.users u ON u.id = m.user_id
WHERE m.tenant_id = '<tenant-id>';
```

- **Expected:** exactly 2 rows. Approver, limit `500000.0000`.
  Clerk, role `ap_clerk`, limit NULL (clerks cannot decide).
- **Pass:** 2 rows, roles and limit exactly as above.
- **Fail means:** the financial controls did not survive the
  restore. Stop — the copy must never be promoted with a wrong
  or missing limit.

## B. Storage and file integrity

### B-1. Every invoice file is present and hashes match

```bash
# For each invoice in the scratch database with a storage_path:
# download the object from the scratch bucket and compare SHA-256.
# The local drill script does this automatically; for the hosted
# drill, list the bucket and check each object:
# Dashboard: Storage > invoice-originals on the scratch project.
```

```sql
-- Invoices that must have a file (count them first):
SELECT count(*) FROM public.invoices
WHERE tenant_id = '<tenant-id>' AND storage_path IS NOT NULL;
```

- **Expected:** the bucket object count equals the count above,
  and every downloaded file's SHA-256 equals the invoice's
  recorded `file_sha256`.
- **Pass:** 0 missing, 0 hash mismatches. (Invoices with a SHA
  but no path are seed rows with no file — that count must be
  zero on a hosted restore; on the local drill they are counted
  and reported, not treated as missing.)
- **Fail means:** the database and the bucket are from different
  windows. The restore is a mismatch. Stop.

### B-2. The bucket is private

```bash
# Request an object URL without a token; it must fail.
curl -s -o /dev/null -w "%{http_code}\n" \
  https://<scratch-ref>.supabase.co/storage/v1/object/public/invoice-originals/<any-object-path>
```

- **Expected:** 400 or 404 (not a file). A 200 means the bucket
  is public.
- **Pass:** no object is downloadable without a token.
- **Fail means:** a privacy regression on the restored copy.
  Stop — SEV-1 if this were ever the live project.

## C. Audit chain

### C-1. The hash chain verifies end to end

```bash
cd apps/api && PYTHONPATH=src uv run python \
  ../../scripts/verify-audit-chain.py \
  --project-ref <scratch-ref> --tenant <tenant-id>
```

- **Expected:** `AUDIT VERIFICATION: PASS`, with the event count
  equal to the manifest's `audit_events` count (81 at last check).
  The script also checks event coverage (every exception has an
  `exception_created` event; decided/posted counts match) and
  probes the append-only trigger.
- **Pass:** exit 0, chain intact, coverage checks pass.
- **Fail means:** the evidence log cannot be trusted on the
  restored copy. The restore is not a restore. Stop.

### C-2. The restored data is not just the seed data

```sql
-- Decisions made by the pilot users after seeding must be present:
SELECT count(*) FROM public.approvals
WHERE tenant_id = '<tenant-id>';
SELECT count(*) FROM public.erp_postings
WHERE tenant_id = '<tenant-id>';
SELECT invoice_number FROM public.invoices
WHERE tenant_id = '<tenant-id>' AND invoice_number LIKE 'E2E-%';
```

- **Expected:** approvals and postings exist (3 postings at last
  check), and pilot-uploaded invoices (e.g. `E2E-1002`) are
  present. These are pilot work, not seed data.
- **Pass:** pilot uploads, decisions, and postings are all
  present.
- **Fail means:** the restore recreated the seed, not the pilot's
  work. Say so plainly — do not present it as a successful
  restore.

## D. RLS and the restricted role

### D-1. FORCE RLS is on for every tenant table

```bash
bash scripts/validate-hosted-supabase.sh --check-only
# (Founder-run: needs the scratch connection string at run time.)
```

- **Expected:** the script reports FORCE RLS on and the app-role
  grants correct for all 20 tenant tables.
- **Pass:** all tables forced, grants as expected.
- **Fail means:** tenant isolation is not enforced on the
  restored copy. Stop.

### D-2. The app role exists and connects

```bash
# The API connects as ap_invoice_app; a scratch API pointed at the
# restored database must report db: up on /health (see E-1).
# Direct check (founder-run, scratch only):
PGPASSWORD=<app-role-password> psql "<scratch-db-url-as-app-role>" \
  -c "SELECT current_user;"
```

- **Expected:** `current_user` is `ap_invoice_app`, and the
  connection succeeds.
- **Pass:** role exists, connects, is not a superuser.
- **Fail means:** `scripts/db-create-app-role.sql` was not
  re-run against the restored database. Run it, then re-verify.

### D-3. Cross-tenant isolation holds

```bash
# From the repo, against the scratch database as the app role:
cd apps/api && .venv/bin/python -m pytest \
  tests/integration/test_rls_app_role.py -q -p no:cacheprovider
# (The test file's DSN must point at the scratch database for this
# run only — never edit the committed DSN.)
```

- **Expected:** all tests pass against the restored database.
- **Pass:** no cross-tenant read or write succeeds.
- **Fail means:** isolation is broken on the restored copy.
  Stop — SEV-1 if this were ever the live project.

### D-4. The append-only trigger blocks writes to the audit log

This is covered by `verify-audit-chain.py` (check C-1), which
attempts an `UPDATE` on `audit_events` inside a transaction and
rolls it back. If that script was run with `--no-trigger-check`,
run it again without the flag. A trigger that lets an `UPDATE`
through means the evidence log is mutable on the restored copy.
Stop.

## E. Application health and login

### E-1. The API reports healthy against the restored database

```bash
# Point a scratch API deployment at the restored database, then:
curl -s https://<scratch-api>/health
```

- **Expected:**
  `{"status":"ok","db":"up","schema_version":"v1+v2-applied",
  "llm_provider":"none","erp_adapter":"mock"}`.
- **Pass:** `ok` / `up` / `v1+v2-applied` / `mock`.
- **Fail means:** the API cannot reach the restored database, or
  the migrations did not all apply. Stop.

### E-2. The two pilot users can sign in and see only their tenant

```bash
# Browser check, founder-run with the pilot users' cooperation:
# sign in as the clerk, then as the approver, on the scratch web
# deployment. Each sees the dashboard, the invoice list, and the
# exception queue for "PayableFix Pilot" only.
```

- **Expected:** both sign in; each sees 24 invoices and the same
  exception queue as the live pilot had at backup time; no data
  from any other tenant is visible (there is none — but the
  check is that nothing errors and nothing leaks).
- **Pass:** both logins work, data matches the manifest counts.
- **Fail means:** Auth recreation (step 6 of the spec) is wrong.
  Stop.

## F. Exception visibility and historical decisions

### F-1. The open exceptions are the same ones

```sql
SELECT e.id, i.invoice_number, e.reason_code, e.status
FROM public.exceptions e
JOIN public.invoices i ON i.id = e.invoice_id
WHERE e.tenant_id = '<tenant-id>' AND e.status = 'open'
ORDER BY i.invoice_number;
```

- **Expected:** the same open exceptions as the pilot had at
  backup time — including the open `CURRENCY_MISMATCH` exception
  on USD invoice INV-2026-207, which must still be open and
  undecided. (That exception is under a hosted financial-action
  hold; a restore must not decide it.)
- **Pass:** open set matches the manifest exactly.
- **Fail means:** exception state was lost or changed by the
  restore. Stop.

### F-2. Historical decisions are intact

```sql
SELECT a.decision, a.reason, a.decided_at, i.invoice_number
FROM public.approvals a
JOIN public.exceptions e ON e.id = a.exception_id
JOIN public.invoices i ON i.id = e.invoice_id
WHERE a.tenant_id = '<tenant-id>'
ORDER BY a.decided_at;
```

- **Expected:** every approval/rejection the pilot recorded,
  with the same decision, reason, and timestamp — including the
  two pilot-approver approvals of 2026-11-16 (INV-2026-202,
  INV-2026-203).
- **Pass:** all decisions present and unchanged.
- **Fail means:** decision history was lost. The audit trail is
  incomplete. Stop.

## G. Configuration and deployment

### G-1. Environment variables are correct on the scratch deployment

```bash
# Dashboard check (founder-run): the scratch Render service has
# DATABASE_URL (app role), AUTH_PROVIDER=supabase, SUPABASE_URL,
# SUPABASE_ANON_KEY, SUPABASE_JWT_SECRET, LLM_PROVIDER=none,
# ERP_ADAPTER=mock, OCR_ENGINE=text_layer, CORS_ORIGINS,
# STORAGE_BUCKET=invoice-originals, APP_ENV=pilot.
# No secret value is ever printed or pasted into a record.
```

- **Expected:** every name present, no secret in the repo or in
  any backup file.
- **Pass:** names match `docs/DEPLOYMENT.md`; values came from
  the founder's secure store.
- **Fail means:** the deployment is misconfigured. Fix it before
  the smoke test.

### G-2. The hosted smoke test passes in full

```bash
# Run docs/hosted-smoke-test.md sections A–C against the scratch
# deployment (the deployed API and web), in order.
```

- **Expected:** every section passes, including the login
  checklist (§C) and the file round-trip (upload → download →
  SHA-256 match).
- **Pass:** the full smoke test is green.
- **Fail means:** the restored copy is not usable as the pilot.
  Stop.

## Sign-off

A restore is complete only when **every** check above passes.
Record the outcome in `docs/PROGRESS.md`:

- Date, scratch project ref, backup timestamp restored from.
- Measured restore time (start the timer when the restore begins,
  stop it when the scratch project reports healthy).
- Counts compared (manifest vs restored vs fresh pre-drill pilot
  count).
- Audit-chain result.
- Bucket-copy status (object count, SHA-256 result).
- Any check that failed, and what was done about it.

Only the founder decides whether a verified restored copy replaces
the pilot. A drill with no written record did not happen.
