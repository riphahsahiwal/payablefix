# DATABASE: AP Invoice Exception Agent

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
- **Audit chain:** `hash = SHA256(prev_hash || canonical_json(event))`; `audit_events` is append-only because a `BEFORE UPDATE OR DELETE` trigger raises on any mutation attempt — **not** because of grants. The restricted app role *does* hold an `UPDATE` grant on `audit_events` (it is granted `SELECT, INSERT, UPDATE` on all public tables; see below), so the trigger, not the grant, is what enforces append-only. `DELETE` is granted only on `invoice_lines`, `exceptions`, and `match_results` (correction / re-match flow) plus `revoked_tokens` (Phase 4a: the logout path prunes *expired* revocation rows only — the delete policy, not the grant, is what stops the app deleting a live revocation); the app never deletes audit rows, tenants, memberships, vendors, POs, GRNs, contracts, approvals, or postings. The previous version's "no UPDATE/DELETE grants" claim was wrong.
- **Audit payloads (C-16/B-08):** `exception_decided` carries the decision-time figures — `invoice_total`, `invoice_currency`, `approval_limit` — alongside `decision`/`reason`/`invoice_id`/`approval_id`. `approval_limit` is `null` only on the reject path (`services/exceptions.py:496`); on the approve path every decider including admin holds a finite limit (Phase 4a binds admin exactly like approvers — the seeded admin limit is PKR 10,000,000.00). `invoice_posted` carries `invoice_total` + `invoice_currency` alongside `draft_id`/`adapter`. Events recorded before this change cannot be backfilled to decision-time figures.
## 5. Row-Level Security
Policy pattern: `tenant_id in (select tenant_id from memberships where user_id = auth.uid())`. Write policies additionally check role. Service-role key is server-only. Tests must prove that tenant A cannot read tenant B. All 20 application tables have RLS enabled; `FORCE RLS` is applied so the table owner (and any superuser path) cannot bypass the policies either (migration `20261115130000_force_rls_app_role.sql`). The API connects as the restricted `ap_invoice_app` role (no superuser, no `BYPASSRLS`), so the policies actually apply to the application's own queries. The app role has no `SELECT` on `auth.users` — credential lookup goes through the `SECURITY DEFINER` function `public.auth_user_credential(email)`, which returns only the single row for the email being verified.

## 6. Migrations & versioning
SQL files in `supabase/migrations/YYYYMMDDHHMM_description.sql`, forward-only; rollbacks via new migration. There are 15 migrations on `main` (`20261114120000` → `20261125120003`): v1 core schema, auth stub, tenant settings, memberships RLS fix, explanation source, force-RLS app role, auth-uid empty-claims fix, `20261123120000` decider membership lookup, `20261123120001` membership-lookup revoke, `20261123120002` auth_user_by_id revoke, Phase 5 `20261125120000_p5_financial_policy.sql` (`invoices.document_type` + `original_invoice_id` with credit-note partial unique index, and `disputed`/`voided` invoice statuses), Phase 4a `20261125120000_session_revocation.sql`, `20261125120001_membership_limit_admin.sql`, `20261125120002_set_approval_limit_revoke_anon.sql`, and `20261125120003_auth_user_credential_revoke_anon.sql` (A-01 corrective migration; prepared locally, NOT yet applied hosted — awaits founder approval). The hosted ledger holds 13 (the local-dev auth stub is correctly not applied hosted, and `...003` is pending). Note the two `20261125120000` files share a timestamp prefix; they are distinct files, applied in filename order.
- **Every new migration must also be added to all four hardcoded lists** (`apps/api/tests/integration/conftest.py::_apply_migrations` drops the schema and re-applies a hardcoded tuple — it does NOT scan `supabase/migrations/`; `scripts/db-migrate.sh`; `scripts/migrate-ci.py`; `scripts/validate-hosted-supabase.sh`). A migration missing from any list leaves the test database without the new column and every test touching it 500s (this happened in 2026-11-15 with `explanation_source`: 15 integration failures), or leaves the CI smoke / hosted validator blind to it (G-B3: `20261123120000` was missing from `migrate-ci.py` and `validate-hosted-supabase.sh`). Keep the four lists in sync, with ONE documented exception: `validate-hosted-supabase.sh` lists only the migrations the hosted DB is expected to have — the full list minus its explicit `NOT_HOSTED` set (the local-only auth stub, which must never be applied hosted, and `20261125120003` until its founder approval lands). Its drift guard asserts exactly that (validator list == db-migrate.sh list minus `NOT_HOSTED`); a new migration without a hosted decision fails the guard by design. Reconciled 2026-11-28 (Stream H): the earlier 10-entry list + PREFIX guard are superseded — the hosted DB holds the `20261125*` migrations (ledger 13), and the old note that they were "deliberately NOT in `validate-hosted-supabase.sh` because the hosted DB does not have them yet" is withdrawn.
- Migrations are applied by scripts (`scripts/db-migrate.sh` locally). They are **not** applied automatically in CI, and there is no staging environment — the previous version's "applied automatically in CI to staging" was wrong.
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