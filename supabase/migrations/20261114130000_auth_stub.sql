-- Migration: local-dev auth schema stub (LOCAL-DEV ONLY).
--
-- Supabase provides the `auth` schema itself (auth.users, auth.uid()).
-- This stub exists only because the local PostgreSQL used for development
-- has no Supabase stack (Docker is blocked in this VM). When the project
-- moves to real Supabase, DROP this migration and use Supabase Auth;
-- the tables and RLS policies in v1 are unchanged.
--
-- APPLICATION ORDER MATTERS: apply this file BEFORE
-- 20261114120000_v1_core_schema.sql — v1 has foreign keys referencing
-- auth.users, so it fails if this stub is not present. (The timestamp
-- 130000 sorts after v1's 120000, so `supabase migration up` ordering
-- alone is not sufficient; apply manually in order until the stub is
-- retired. See docs/agent-setup-report.md and docs/PROGRESS.md.)

create schema if not exists auth;

create table auth.users (
  id uuid primary key,
  email text unique not null,
  password_hash text not null,
  created_at timestamptz not null default now()
);

-- Mirrors Supabase's auth.uid(): reads the subject from the JWT claims
-- the API sets per request (see apps/api/src/ap_invoice/db.py).
create or replace function auth.uid()
returns uuid
language sql stable
as $$
  select (current_setting('request.jwt.claims', true)::jsonb ->> 'sub')::uuid;
$$;
