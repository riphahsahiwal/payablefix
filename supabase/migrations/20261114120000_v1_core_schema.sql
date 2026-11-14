-- Migration v1: core schema for the AP Invoice Exception Agent (Phase 0/1 scaffold).
-- Source: DATABASE.md §3–§5. Money is numeric(18,4); every tenant table carries
-- tenant_id and RLS in this same migration. Audit history is append-only.
-- Forward-only; do not edit after applying — add a new migration instead.

-- ---------------------------------------------------------------- tenants
create table public.tenants (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  is_synthetic boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ------------------------------------------------------------ memberships
create table public.memberships (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete restrict,
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  role text not null check (role in ('admin', 'ap_clerk', 'approver', 'viewer')),
  approval_limit numeric(18,4),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (user_id, tenant_id)
);

-- --------------------------------------------------------------- vendors
create table public.vendors (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  name text not null,
  tax_id text,
  aliases text[] not null default '{}',
  status text not null default 'active',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (tenant_id, tax_id)
);

-- -------------------------------------------------------- purchase orders
create table public.purchase_orders (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  vendor_id uuid not null references public.vendors (id) on delete restrict,
  po_number text not null,
  currency char(3) not null,
  status text not null default 'open' check (status in ('open', 'closed')),
  issued_on date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (tenant_id, po_number)
);

create table public.po_lines (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  po_id uuid not null references public.purchase_orders (id) on delete restrict,
  line_no int not null,
  sku text,
  description text,
  qty numeric not null,
  unit_price numeric(18,4) not null,
  tax_rate numeric(5,4),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (po_id, line_no)
);

-- -------------------------------------------------------- goods receipts
create table public.goods_receipts (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  po_id uuid not null references public.purchase_orders (id) on delete restrict,
  grn_number text not null,
  received_on date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (tenant_id, grn_number)
);

create table public.grn_lines (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  grn_id uuid not null references public.goods_receipts (id) on delete restrict,
  po_line_id uuid not null references public.po_lines (id) on delete restrict,
  qty_received numeric not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ------------------------------------------------------- contracts/prices
create table public.contracts (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  vendor_id uuid not null references public.vendors (id) on delete restrict,
  contract_no text not null,
  valid_from date,
  valid_to date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.contract_prices (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  contract_id uuid not null references public.contracts (id) on delete restrict,
  sku text not null,
  agreed_unit_price numeric(18,4) not null,
  valid_from date,
  valid_to date,
  clause_ref text,
  clause_text text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- --------------------------------------------------------------- invoices
create table public.invoices (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  vendor_id uuid references public.vendors (id) on delete restrict,
  invoice_number text not null,
  invoice_date date,
  currency char(3),
  subtotal numeric(18,4),
  tax_total numeric(18,4),
  total numeric(18,4),
  status text not null default 'uploaded' check (status in (
    'uploaded', 'extracting', 'extracted', 'matched', 'cleared',
    'exception', 'approved', 'rejected', 'posted', 'failed')),
  file_sha256 char(64) not null,
  storage_path text,
  uploaded_by uuid references auth.users (id) on delete restrict,
  confidence_min numeric(4,3),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (tenant_id, file_sha256)
);

create table public.invoice_lines (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  invoice_id uuid not null references public.invoices (id) on delete restrict,
  line_no int not null,
  sku text,
  description text,
  qty numeric,
  unit_price numeric(18,4),
  amount numeric(18,4),
  tax_rate numeric(5,4),
  bbox jsonb,
  field_confidence jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- --------------------------------------------------------- extraction/runs
create table public.extraction_runs (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  invoice_id uuid not null references public.invoices (id) on delete restrict,
  method text not null check (method in ('text_layer', 'ocr', 'llm')),
  model text,
  raw_output jsonb,
  schema_valid boolean,
  latency_ms int,
  error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ------------------------------------------------- match results/exceptions
create table public.match_results (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  invoice_id uuid not null references public.invoices (id) on delete restrict,
  engine_version text not null,
  rules_version text not null,
  outcome text not null check (outcome in ('clear', 'exception')),
  details jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.exceptions (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  invoice_id uuid not null references public.invoices (id) on delete restrict,
  match_result_id uuid references public.match_results (id) on delete restrict,
  reason_code text not null,
  severity text,
  variance_amount numeric(18,4),
  evidence jsonb,
  agent_explanation text,
  proposed_action text,
  status text not null default 'open' check (status in ('open', 'approved', 'rejected')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.approvals (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  exception_id uuid not null references public.exceptions (id) on delete restrict,
  decided_by uuid references auth.users (id) on delete restrict,
  decision text not null check (decision in ('approve', 'reject')),
  reason text not null,
  decided_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ------------------------------------------------------------ ERP postings
create table public.erp_postings (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  invoice_id uuid not null references public.invoices (id) on delete restrict,
  adapter text not null,
  idempotency_key text not null,
  status text,
  response jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (tenant_id, idempotency_key)
);

-- ------------------------------------------------------------ audit events
-- Append-only hash chain: hash = SHA256(prev_hash || canonical_json(event)),
-- computed by the application in the same transaction as the state change.
create table public.audit_events (
  id bigint generated always as identity primary key,
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  actor_id uuid,
  event_type text not null,
  entity_type text,
  entity_id uuid,
  payload jsonb,
  prev_hash char(64),
  hash char(64) not null,
  occurred_at timestamptz not null default now()
);

create or replace function public.prevent_audit_mutation()
returns trigger language plpgsql as $$
begin
  raise exception 'audit_events is append-only';
end;
$$;

create trigger audit_events_no_update
  before update or delete on public.audit_events
  for each row execute function public.prevent_audit_mutation();

-- --------------------------------------------------------------- llm calls
create table public.llm_calls (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants (id) on delete restrict,
  provider text,
  model text,
  purpose text,
  input_tokens int,
  output_tokens int,
  latency_ms int,
  cost_estimate numeric(18,4),
  prompt_hash char(64),
  cache_hit boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- -------------------------------------------------------------------- jobs
create table public.jobs (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid references public.tenants (id) on delete restrict,
  type text not null,
  payload jsonb,
  status text not null default 'pending',
  attempts int not null default 0,
  run_after timestamptz,
  locked_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ----------------------------------------------------------------- indexes
create index invoices_tenant_status_idx on public.invoices (tenant_id, status);
create index invoices_tenant_vendor_number_idx
  on public.invoices (tenant_id, vendor_id, invoice_number);
-- Fuzzy-duplicate support: flagged, not blocked (DATABASE.md §4).
create index invoices_fuzzy_duplicate_idx
  on public.invoices (tenant_id, vendor_id, invoice_number, total);
create index invoice_lines_invoice_idx on public.invoice_lines (invoice_id);
create index exceptions_tenant_status_idx on public.exceptions (tenant_id, status);
create index po_lines_po_sku_idx on public.po_lines (po_id, sku);
create index contract_prices_lookup_idx
  on public.contract_prices (contract_id, sku, valid_from);
create index audit_events_tenant_idx on public.audit_events (tenant_id, id);
create index jobs_ready_idx on public.jobs (status, run_after);

-- ---------------------------------------------------------------------- RLS
-- Pattern (DATABASE.md §5): tenant_id in (select tenant_id from memberships
-- where user_id = auth.uid()). Role checks beyond membership are enforced
-- in the API layer (ARCHITECTURE.md §11); RLS guarantees isolation.
alter table public.tenants enable row level security;
alter table public.memberships enable row level security;
alter table public.vendors enable row level security;
alter table public.purchase_orders enable row level security;
alter table public.po_lines enable row level security;
alter table public.goods_receipts enable row level security;
alter table public.grn_lines enable row level security;
alter table public.contracts enable row level security;
alter table public.contract_prices enable row level security;
alter table public.invoices enable row level security;
alter table public.invoice_lines enable row level security;
alter table public.extraction_runs enable row level security;
alter table public.match_results enable row level security;
alter table public.exceptions enable row level security;
alter table public.approvals enable row level security;
alter table public.erp_postings enable row level security;
alter table public.audit_events enable row level security;
alter table public.llm_calls enable row level security;
alter table public.jobs enable row level security;

-- Tenants: a member sees only their own tenants.
create policy "tenants_read_own" on public.tenants for select using (
  id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "memberships_read_own" on public.memberships for select using (
  user_id = auth.uid()
  or tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);

-- Generic tenant-scoped policies for the remaining tables.
-- (One policy per table per operation keeps the rule auditable; generated
--  from the same pattern, not a shortcut around RLS.)
create policy "vendors_tenant" on public.vendors for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "purchase_orders_tenant" on public.purchase_orders for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "po_lines_tenant" on public.po_lines for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "goods_receipts_tenant" on public.goods_receipts for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "grn_lines_tenant" on public.grn_lines for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "contracts_tenant" on public.contracts for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "contract_prices_tenant" on public.contract_prices for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "invoices_tenant" on public.invoices for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "invoice_lines_tenant" on public.invoice_lines for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "extraction_runs_tenant" on public.extraction_runs for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "match_results_tenant" on public.match_results for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "exceptions_tenant" on public.exceptions for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "approvals_tenant" on public.approvals for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "erp_postings_tenant" on public.erp_postings for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
-- Audit events: readable by tenant members, insertable by the server path;
-- UPDATE/DELETE are blocked by the trigger above regardless of policy.
create policy "audit_events_tenant_read" on public.audit_events for select using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "audit_events_tenant_insert" on public.audit_events for insert with check (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "llm_calls_tenant" on public.llm_calls for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
create policy "jobs_tenant" on public.jobs for all using (
  tenant_id is null
  or tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
