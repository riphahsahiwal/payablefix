# DATABASE: AP Invoice Exception Agent

## 1. Database choices
- **Remote (only DB):** Supabase-hosted PostgreSQL (free tier), with Row-Level Security.
- **Local:** Supabase CLI local stack (Docker) for dev/tests. No SQLite/Realm/Room (web app).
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
| `invoices` | `id`, `vendor_id fk null`, `invoice_number text`, `invoice_date date`, `currency`, `subtotal`, `tax_total`, `total`, `status in (uploaded, extracting, extracted, matched, cleared, exception, approved, rejected, posted, failed)`, `file_sha256 char(64)`, `storage_path`, `uploaded_by uuid`, `confidence_min numeric(4,3)`; **unique** `(tenant_id, file_sha256)` |
| `invoice_lines` | `id`, `invoice_id fk`, `line_no`, `sku`, `description`, `qty`, `unit_price`, `amount`, `tax_rate`, `bbox jsonb`, `field_confidence jsonb` |
| `extraction_runs` | `id`, `invoice_id`, `method (text_layer, ocr, llm)`, `model text`, `raw_output jsonb`, `schema_valid boolean`, `latency_ms`, `error` |
| `match_results` | `id`, `invoice_id`, `engine_version text`, `rules_version text`, `outcome in (clear, exception)`, `details jsonb` |
| `exceptions` | `id`, `invoice_id`, `match_result_id`, `reason_code text`, `severity`, `variance_amount numeric`, `evidence jsonb`, `agent_explanation text`, `proposed_action text`, `status in (open, approved, rejected)` |
| `approvals` | `id`, `exception_id`, `decided_by uuid`, `decision in (approve, reject)`, `reason text not null`, `decided_at` |
| `erp_postings` | `id`, `invoice_id`, `adapter text`, `idempotency_key text`, `status`, `response jsonb`; **unique** `(tenant_id, idempotency_key)` |
| `audit_events` | `id bigserial pk`, `tenant_id`, `actor_id uuid`, `event_type text`, `entity_type`, `entity_id`, `payload jsonb`, `prev_hash char(64)`, `hash char(64)`, `occurred_at` |
| `llm_calls` | `id`, `tenant_id`, `provider`, `model`, `purpose`, `input_tokens`, `output_tokens`, `latency_ms`, `cost_estimate`, `prompt_hash`, `cache_hit boolean` |
| `jobs` | `id`, `type`, `payload jsonb`, `status`, `attempts`, `run_after`, `locked_at` |

## 4. Relations, indexes, unique keys
- FK everywhere with `on delete restrict` (no cascading deletes of financial records).
- Indexes: `invoices(tenant_id, status)`, `invoices(tenant_id, vendor_id, invoice_number)`, `invoice_lines(invoice_id)`, `exceptions(tenant_id, status)`, `po_lines(po_id, sku)`, `contract_prices(contract_id, sku, valid_from)`, `audit_events(tenant_id, id)`, `jobs(status, run_after)`.
- Fuzzy duplicate rule supported by `unique`-adjacent index on `(tenant_id, vendor_id, invoice_number, total)` (non-unique; flagged not blocked).
- **Audit chain:** `hash = SHA256(prev_hash || canonical_json(event))`; `audit_events` is insert-only (no UPDATE/DELETE grants; trigger raises on attempts).
- **Audit payloads (C-16/B-08):** `exception_decided` carries the decision-time figures — `invoice_total`, `invoice_currency`, `approval_limit` (null for admin: no limit applies) — alongside `decision`/`reason`/`invoice_id`/`approval_id`; `invoice_posted` carries `invoice_total` + `invoice_currency` alongside `draft_id`/`adapter`. Events recorded before this change cannot be backfilled to decision-time figures.

## 5. Row-Level Security
Policy pattern: `tenant_id in (select tenant_id from memberships where user_id = auth.uid())`. Write policies additionally check role. Service-role key is server-only. Tests must prove that tenant A cannot read tenant B.

## 6. Migrations & versioning
- SQL files in `supabase/migrations/YYYYMMDDHHMM_description.sql`, forward-only; rollbacks via new migration.
- Applied automatically in CI to staging; manual approval for prod.
- Every migration reviewed for: locks, defaults on big tables, RLS added with the table.
- Schema version surfaced at `/health`.

## 7. Sync rules (local ↔ remote)
No offline client sync in MVP. Local dev DB is rebuilt from migrations + seed. Concurrent edits: optimistic concurrency using `updated_at`/`version` column; conflicting write returns `409 CONFLICT` and UI asks the user to reload.

## 8. Seed data
`make seed` loads synthetic: 1 tenant (`is_synthetic=true`), 20 vendors, 60 POs, 80 GRNs, 15 contracts, and a 200-invoice labelled set (see [TESTING.md](TESTING.md)) covering clean cases and each reason code. Seed is deterministic (fixed random seed). No real names or data.

## 9. Data retention & deletion
- Financial records: retain per customer policy (default 7 years, confirm with accountant); soft-delete only (`deleted_at`).
- Originals: immutable; deletion only by admin workflow with audit event.
- Account deletion: anonymise user profile fields; audit rows keep pseudonymous `actor_id`.
- LLM call logs: store hashes and metrics, not document text; purge after 90 days.
- Privacy: no personal data processing in the demo beyond synthetic names; revisit before any real customer (check current Pakistani and customer-jurisdiction requirements with counsel).

## 10. Backup
Free tier may not include point-in-time recovery: **do not rely on it.** There is **no nightly `pg_dump` and no monthly restore drill** — no scheduled backup exists and no hosted backup has ever been taken (founder deferral 2026-11-16, still in force). Local backup/restore tooling is verified on the dev DB only (`docs/recovery/`). Originals are mirrored by script locally. Recheck current Supabase plan backup features.
