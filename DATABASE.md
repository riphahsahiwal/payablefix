# DATABASE: AP Invoice Exception Agent

## Synthetic evidence fixture · 2026-12-25

`apps/api/tests/fixtures/research.sql` creates an isolated `pf_review` schema
only in the disposable `ap_invoice_test` database. It has no production
migration or ledger entry. The API integration module removes the four
fixture tables and their policies before the rollback tests. Browser CI
uses a separate disposable service.

Within each tenant, `batches` identifies canonical publications, `sources`
reserves external IDs, `revisions` stores immutable source snapshots and
their explanations, and `commands` records actor-scoped retries. Forced RLS
requires synthetic non-trial membership. Admins publish, reviewers append
notes and each actor reads only their own retry records. The app role
receives SELECT and INSERT only. A transaction lock serializes commands
per tenant. The command, revisions and audit events commit or roll back
together. Financial tables receive no commands from the review service.

Trial examples created from 19 December use the reserved `sample:v1` storage marker. The original synthetic PDF is stored as base64 in the tenant-scoped extraction record. Download verifies the SHA-256 recorded on the invoice. The extraction API exposes only the evidence fields. Cleanup removes the snapshot and invoice together. Legacy bucket or local originals still need separate inventory and retention checks. This change adds no schema migration.

## 1. Database choices
- **Remote (only DB):** Supabase-hosted PostgreSQL (free tier), with Row-Level Security. The hosted pilot project is `ap-invoice-pilot` (ap-southeast-1, Free).
- **Local:** a local PostgreSQL 16 cluster in the repo (`.pgdata/`, started with `scripts/db-start.sh`). The Supabase CLI / Docker local stack described in older versions is not used: the Docker daemon cannot start containers on this VM (the sandbox blocks `setns`), and local development moved to apt-installed Postgres in 2026-11-14. No SQLite/Realm/Room (web app).
- **Files:** Supabase Storage, private bucket `invoice-originals` (immutable; no overwrite/delete policy for app roles).
- **Vectors:** `pgvector` deferred to v2 (contract clause retrieval); MVP uses structured `contract_prices` + Postgres full-text search.
- **Money:** `numeric(18,4)`; never `float`.

## 2. Entity relationship diagram
```mermaid
erDiagram
  tenants ||--o{ memberships : has
  users ||--o{ memberships : has
  tenants ||--o{ vendors : owns
  vendors ||--o{ purchase_orders : receives
  purchase_orders ||--o{ po_lines : contains
  purchase_orders ||--o{ goods_receipts : fulfilled_by
  goods_receipts ||--o{ grn_lines : contains
  vendors ||--o{ contracts : has
  contracts ||--o{ contract_prices : defines
  vendors ||--o{ invoices : issues
  invoices ||--o{ invoice_lines : contains
  invoices ||--o{ extraction_runs : processed_by
  invoices ||--o{ match_results : evaluated_by
  match_results ||--o{ exceptions : produces
  exceptions ||--o{ approvals : decided_by
  invoices ||--o{ erp_postings : posted_as
  tenants ||--o{ audit_events : logs
  tenants ||--o{ llm_calls : meters
```

## 3. Tables (key fields)
All tenant tables include `tenant_id uuid not null`, `created_at timestamptz default now()`, `updated_at`.

| Table | Fields (type, constraints) |
|---|---|
| `tenants` | `id uuid pk`, `name text not null`, `is_synthetic boolean not null default true` |
| `memberships` | `user_id uuid fk auth.users`, `tenant_id`, `role text check in (admin, ap_clerk, approver, viewer)`, `approval_limit numeric(18,4)`; **unique** `(user_id, tenant_id)` |
| `vendors` | `id`, `name`, `tax_id text`, `aliases text[]`, `status`; **unique** `(tenant_id, tax_id)` |
| `purchase_orders` | `id`, `po_number text`, `vendor_id fk`, `currency char(3)`, `status in (open, closed)`, `issued_on date`; **unique** `(tenant_id, po_number)` |
| `po_lines` | `id`, `po_id fk`, `line_no int`, `sku text`, `description`, `qty numeric`, `unit_price numeric(18,4)`, `tax_rate numeric(5,4)`; **unique** `(po_id, line_no)` |
| `goods_receipts` | `id`, `grn_number`, `po_id fk`, `received_on date`; **unique** `(tenant_id, grn_number)` |
| `grn_lines` | `id`, `grn_id fk`, `po_line_id fk`, `qty_received numeric` |
| `contracts` | `id`, `vendor_id fk`, `contract_no`, `valid_from date`, `valid_to date` |
| `contract_prices` | `id`, `contract_id fk`, `sku`, `agreed_unit_price numeric(18,4)`, `valid_from`, `valid_to`, `clause_ref text`, `clause_text text` |
| `invoices` | `id`, `vendor_id fk null`, `invoice_number text`, `invoice_date date`, `currency`, `subtotal`, `tax_total`, `total`, `status in (uploaded, extracting, extracted, matched, cleared, exception, approved, rejected, posted, failed, disputed, voided)`, `document_type in (invoice, credit_note)` (Phase 5, default `invoice`), `original_invoice_id fk null` (Phase 5: credit note → original invoice; partial unique `(tenant_id, original_invoice_id, invoice_number)` for credit notes), `file_sha256 char(64)`, `storage_path`, `uploaded_by uuid`, `confidence_min numeric(4,3)`; **unique** `(tenant_id, file_sha256)` |
| `invoice_lines` | `id`, `invoice_id fk`, `line_no`, `sku`, `description`, `qty`, `unit_price`, `amount`, `tax_rate`, `bbox jsonb`, `field_confidence jsonb` |
| `extraction_runs` | `id`, `invoice_id`, `method (text_layer, ocr, llm)`, `model text`, `raw_output jsonb`, `schema_valid boolean`, `latency_ms`, `error` |
| `match_results` | `id`, `invoice_id`, `engine_version text`, `rules_version text`, `outcome in (clear, exception)`, `details jsonb` |
| `exceptions` | `id`, `invoice_id`, `match_result_id`, `reason_code text`, `severity`, `variance_amount numeric`, `evidence jsonb`, `agent_explanation text`, `proposed_action text`, `status in (open, approved, rejected)` |
| `approvals` | `id`, `exception_id`, `decided_by uuid`, `decision in (approve, reject)`, `reason text not null`, `decided_at` |
| `erp_postings` | `id`, `invoice_id`, `adapter text`, `idempotency_key text`, `status`, `response jsonb`; **unique** `(tenant_id, idempotency_key)` |
| `audit_events` | `id bigserial pk`, `tenant_id`, `actor_id uuid`, `event_type text`, `entity_type`, `entity_id`, `payload jsonb`, `prev_hash char(64)`, `hash char(64)`, `occurred_at` |
| `llm_calls` | `id`, `tenant_id`, `provider`, `model`, `purpose`, `input_tokens`, `output_tokens`, `latency_ms`, `cost_estimate`, `prompt_hash`, `cache_hit boolean` |
| `tenant_settings` | `tenant_id uuid pk fk tenants`, `price_tolerance_pct numeric(5,4) default 0`, `qty_tolerance_pct numeric(5,4) default 0.02`, `amount_tolerance numeric(18,4) default 0.01`, `confidence_threshold numeric(4,3) default 0.70` |
| `jobs` | `id`, `type`, `payload jsonb`, `status`, `attempts`, `run_after`, `locked_at` — **table exists but no code uses it**; there is no queue worker (see ARCHITECTURE.md §17, ADR-006 note) |
| `revoked_tokens` | `jti text pk` (JWT ID of a logged-out token), `user_id uuid not null`, `expires_at timestamptz not null` (the token's own expiry — a revocation never outlives the token), `revoked_at timestamptz default now()`; index on `expires_at`. **Phase 4a** (migration `20261125120000_session_revocation.sql`): FORCE RLS; the app role has `SELECT, INSERT, DELETE` only, no UPDATE — the delete policy permits deleting *expired* rows only, so a live revocation cannot be removed by the app. Not tenant-scoped (a `jti` is globally unique); the API checks it before loading the membership. |

## 4. Relations, indexes, unique keys
- FK everywhere with `on delete restrict` (no cascading deletes of financial records).
- Indexes: `invoices(tenant_id, status)`, `invoices(tenant_id, vendor_id, invoice_number)`, `invoice_lines(invoice_id)`, `exceptions(tenant_id, status)`, `po_lines(po_id, sku)`, `contract_prices(contract_id, sku, valid_from)`, `audit_events(tenant_id, id)`, `jobs(status, run_after)`, `revoked_tokens(expires_at)` (Phase 4a — expiry pruning).
- **Approval-limit setter (Phase 4a):** `set_approval_limit(uuid, uuid, numeric)` is a SECURITY DEFINER function (migration `20261125120001_membership_limit_admin.sql`) that performs the privileged membership UPDATE; validation (self-set, own-limit, ceiling) lives in the API layer. The app role has EXECUTE on it; PUBLIC has none.
- Fuzzy duplicate rule supported by `unique`-adjacent index on `(tenant_id, vendor_id, invoice_number, total)` (non-unique; flagged not blocked).
- **Audit chain** uses `hash = SHA256(prev_hash || canonical_json(event))`. A `BEFORE UPDATE OR DELETE` trigger rejects mutations even though the restricted role holds `UPDATE` on `audit_events`. The role can only delete from `invoice_lines`, `exceptions`, `match_results` and `revoked_tokens`. The last table permits deletion of expired entries under its RLS policy.
- **Audit payloads (C-16/B-08):** `exception_decided` carries the decision-time figures — `invoice_total`, `invoice_currency`, `approval_limit` — alongside `decision`/`reason`/`invoice_id`/`approval_id`. `approval_limit` is `null` only on the reject path (`services/exceptions.py:496`); on the approve path every decider including admin holds a finite limit (Phase 4a binds admin exactly like approvers — the seeded admin limit is PKR 10,000,000.00). `invoice_posted` carries `invoice_total` + `invoice_currency` alongside `draft_id`/`adapter`. Events recorded before this change cannot be backfilled to decision-time figures.
## 5. Row-Level Security
The tenant policy uses `tenant_id in (select tenant_id from memberships where user_id = auth.uid())`. Write policies also check role. The API connects as `ap_invoice_app`, which has neither superuser nor `BYPASSRLS` privileges. FORCE RLS covers table owners. Superusers and roles with `BYPASSRLS` can still bypass policies. The app role has no direct access to `auth.users`. Local credential lookup goes through `public.auth_user_credential(email)`. Hosted users sign in through Supabase Auth.

## 6. Migrations & versioning
The review branch has 22 forward-only migration files under `supabase/migrations`. The local auth stub runs before the core schema on disposable databases and must always be excluded from hosted execution. Compare whole filenames because the financial policy and session revocation files both start with `20261125120000`.

The five November trial files are followed by `20261218120000_serialize_trial_seats.sql`. Two invitations for the same role can have different codes. The redemption functions lock the code first. The shared provisioning function now locks the trial tenant row before checking its membership and rechecks expiry after waiting. This preserves existing roles, tables and first-seat behavior.

- Update both tuples in `apps/api/tests/integration/conftest.py`, the local order in `scripts/db-migrate.sh`, the CI order in `scripts/migrate-ci.py`, the hosted inventory in `scripts/validate-hosted-supabase.sh` and the drift guard in `apps/api/tests/unit/test_migration_lists.py` together.
- The [PostgreSQL 17 permission repair](docs/operations/RECOVERY_BUILD.md) validates the complete 14-file or 21-file inventory and leaves it unchanged. It excludes the local Auth stub. The older hosted validator uses a historical 13-file list. Never infer current ledger state from it or use it to apply a release. Check the actual ledger and permissions under separate authorization.
- `20261218130000_trial_permissions.sql` applies a shared policy for role setup, upgrade and restore. The psql scripts include it by relative path. Keep the repository layout when using them. The file changes permissions only. It removes direct platform access to the named application tables and functions, including all eight trial routines. Unexpected inherited access to sensitive objects stops the change.
- The restricted role cannot read invite hashes or execute `provision_trial_seat`. It uses `provision_trial_membership` for hosted accounts. Only the local stub schema permits password-based redemption and credential lookup. Feedback allows read and insert, the migration ledger allows read only, and expired revocations can be pruned under RLS. Existing tenant and audit protections remain in place.
- Every migration reviewed for: locks, defaults on big tables, RLS added with the table.
- Schema version surfaced at `/health` — the exact latest filename recorded in `public.schema_migrations` (B-04). The legacy table-existence heuristic (`invoices` present → `v1-applied`; `tenant_settings` present → `v1+v2-applied`) is only the fallback when the migration tracker itself is absent, never the reported value on a migrated database.

## 7. Sync rules (local ↔ remote)
No offline client sync in MVP. Local dev DB is rebuilt from migrations + seed. There is **no optimistic-concurrency mechanism** in the code: no `version` column exists on any table, and no write checks `updated_at` before updating. The 409s the API returns come from already-decided exceptions and idempotency-key reuse, not from concurrent-edit detection. Concurrent edits to the same invoice can therefore overwrite each other silently (last write wins) — a known gap, not a guarded flow. Do not describe it as protected until a version column or row lock is added.

## 8. Seed data
`make seed` loads synthetic data for the demo tenant (`is_synthetic=true`): 20 vendors, 60 POs, 80 GRNs, 15 contracts, and **24 invoices** covering clean cases and each reason code (8 clean, duplicate, price-above-contract, qty-exceeds-GRN, tax mismatch, total mismatch, unknown vendor, missing PO, closed PO, currency mismatch, low confidence, credit note, price-vs-PO, qty-within-tolerance, zero-qty). A second, minimal tenant ("Other Traders Supplies", 1 vendor) is seeded for RLS isolation tests — that is the 21st vendor in the database, not a demo-tenant vendor. Seed is deterministic (fixed random seed 42). No real names or data.

**Do not confuse the seed with the eval dataset.** The previous version of this section claimed `make seed` loads "a 200-invoice labelled set". It does not: the 200-case frozen eval set is generated separately by the eval harness (`eval/`, see [TESTING.md](TESTING.md) §7) and is never inserted by the seed.

## 9. Data retention & deletion — policy, not implemented behaviour

The items below are the intended policy. **None of them is enforced or implemented in code today**: there is no `deleted_at` column on any table, no soft-delete path, no account-deletion flow (see ARCHITECTURE.md §11 — the old account-deletion paragraph was invented), and no purge job. Do not describe them as working features until the code exists.

- Financial records: retain per customer policy (default 7 years, confirm with accountant); soft-delete only (`deleted_at`) — *to be built*.
- Originals: immutable; deletion only by admin workflow with audit event — *to be built*.
- Account deletion: anonymise user profile fields; audit rows keep pseudonymous `actor_id` — *to be built*.
- LLM call logs: store hashes and metrics, not document text; purge after 90 days — *to be built* (the `llm_calls` table exists but no LLM calls are made, so it is empty).
- Privacy: no personal data processing in the demo beyond synthetic names; revisit before any real customer (check current Pakistani and customer-jurisdiction requirements with counsel).

## 10. Backup
**There is one hosted backup, and it is stale.** A backup of the hosted project was created 2026-11-25 (66 tables, 8 auth users, 23 storage files, 3.6 MB) — the first good one since Nov 14. It captured only 9 migrations vs 13 live, the daily schedule was never installed, and **no restore of hosted data has ever been performed**. Hosted recovery stays **NOT VERIFIED** until an authorized restore succeeds. Supabase Free has no automatic backups. The previous version's "no backup has ever been created" was true until 2026-11-25 and is superseded by that backup; what has not changed is that no restore has been demonstrated. Hosted backup/restore beyond that single backup remains founder-authorized work (see `docs/project/FOUNDER_ACTION_CHECKLIST.md` — FR-01 decisions). Do not tell anyone the demo is backed up as a standing capability. It is not.

What does exist: a local backup drill (`scripts/backup-drill.sh`) that passed on the dev database in 2026-11-15 (21 tables, counts matched, document hashes matched, audit chain intact) — that proves the tooling works on dev data, not that hosted data is recoverable. A local `pg_dump` script (`scripts/backup-scheduled.sh`, retention 7 daily + 4 weekly) exists but has never been installed for the hosted project. Provisional targets set 2026-11-19 (founder): **RPO 24 h, RTO 48 h** — provisional, not yet demonstrated by any drill. Before any real customer data is accepted, backup and restore readiness becomes a mandatory launch gate. See `docs/operations/RECOVERY.md`. Backup-readiness work (local restore rehearsal, hosted backup options) lives on branch `docs/backup-readiness` (unmerged); it does not change the NOT VERIFIED status of hosted recovery.
