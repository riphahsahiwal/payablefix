-- Migration 20261125120000: Phase 5 financial policy (FR-06/FR-07/FR-08).
-- Forward-only; do not edit after applying — add a new migration instead.
--
-- FR-07 credit notes: a credit note is an invoice row with
-- document_type='credit_note' and a negative total, linked to the
-- original invoice it credits (original_invoice_id). The link is
-- what makes the separate approver + admin approval chain possible
-- (see services/exceptions.py): without it a credit note cannot be
-- approved at all. Debit notes are NOT added here (FR-07 defers them
-- until a customer asks) — do not extend the check to 'debit_note'
-- without that decision.
-- FR-08 disputed/voided: 'disputed' blocks posting and decisions
-- while the dispute stands; 'voided' is terminal and releases the
-- reserved quantities (repo.get_prior_invoiced_qty excludes it).
-- No new table: credit notes live in invoices, idempotency keys stay
-- in erp_postings (FR-30 Option 1), so no new RLS is needed here.

-- ------------------------------------------------------- credit notes
alter table public.invoices
  add column if not exists document_type text not null default 'invoice'
    check (document_type in ('invoice', 'credit_note')),
  add column if not exists original_invoice_id uuid
    references public.invoices (id) on delete restrict;

-- A link only ever points from a credit note at its original.
alter table public.invoices
  add constraint invoices_credit_note_link_check
  check (original_invoice_id is null or document_type = 'credit_note');

-- Backfill: every already-stored negative-total invoice is a credit
-- note (the seed's CN-2026-001 included). Links stay NULL until a
-- clerk links them through POST /invoices/{id}/link-original —
-- no original is guessed here.
update public.invoices
  set document_type = 'credit_note'
  where total < 0;

-- Duplicate prevention (FR-07): one credit-note number may credit a
-- given original only once per tenant. The partial index is the DB
-- enforcement behind the service check; the API still checks first
-- so the caller gets a 409 CREDIT_NOTE_DUPLICATE, not a 500.
create unique index if not exists invoices_credit_note_unique
  on public.invoices (tenant_id, original_invoice_id, invoice_number)
  where document_type = 'credit_note' and original_invoice_id is not null;

-- ------------------------------------------- disputed / voided states
-- The status check is an unnamed inline constraint, so Postgres named
-- it invoices_status_check; drop by catalog name if present.
do $$
begin
  if exists (
    select 1 from pg_constraint
    where conrelid = 'public.invoices'::regclass
      and conname = 'invoices_status_check'
  ) then
    alter table public.invoices drop constraint invoices_status_check;
  end if;
end $$;

alter table public.invoices
  add constraint invoices_status_check
  check (status in (
    'uploaded', 'extracting', 'extracted', 'matched', 'cleared',
    'exception', 'approved', 'rejected', 'posted', 'failed',
    'disputed', 'voided'
  ));
