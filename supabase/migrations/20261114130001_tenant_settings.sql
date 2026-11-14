-- Migration: per-tenant matching tolerances and confidence threshold.
-- Read by the match engine (apps/api/src/ap_invoice/domain/matching.py)
-- via domain/settings.py. Defaults follow PRD §6 US-2: price tolerance 0,
-- quantity tolerance 2%, amount tolerance 0.01, confidence threshold 0.70.

create table public.tenant_settings (
  tenant_id uuid primary key references public.tenants (id) on delete restrict,
  price_tolerance_pct numeric(5,4) not null default 0,
  qty_tolerance_pct numeric(5,4) not null default 0.02,
  amount_tolerance numeric(18,4) not null default 0.01,
  confidence_threshold numeric(4,3) not null default 0.70,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.tenant_settings enable row level security;

create policy "tenant_settings_tenant" on public.tenant_settings for all using (
  tenant_id in (select tenant_id from public.memberships where user_id = auth.uid())
);
