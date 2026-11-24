# ADR-002: Supabase + Netlify for free-tier MVP

**Status:** Accepted (amended 2026-11-16 — see below)
**Date:** 2026-11-14 (opened), 2026-11-16 (hosting amended)

## Context

The project had to run on $0 until the first paying customer: no paid tiers, no payment method on file anywhere. It needed a database with row-level security, authentication, and private file storage, plus hosting for a Next.js frontend and a FastAPI API — all free, all without lock-in beyond Postgres.

## Decision

**Supabase Free for Postgres + Auth + Storage, and Netlify Free for the web frontend. The API runs as a Docker container on Render Free.**

- Supabase is one free service for three needs (Postgres 17, Auth, Storage). RLS is the tenant-isolation mechanism, and plain Postgres keeps the data portable.
- The API is a single container on Render Free (512 MB RAM, Oregon, auto-deploy off), with `OCR_ENGINE=text_layer` (see ADR-005).
- The web frontend runs on Netlify Free (`apps/web/netlify.toml`, base directory `apps/web`, Next.js Runtime plugin pinned).

## Amendment (2026-11-16)

The original decision said **"Supabase + Vercel"**. That wording is superseded. The frontend moved to Netlify Free by founder decision, recorded in `docs/zero-budget-launch-plan.md` §2: Netlify's free plan allows commercial use and Vercel Hobby forbids it. No payment method goes on file on any of the three services; at a free-tier limit the services pause instead of billing.

## Consequences

- One vendor (Supabase) holds the database, the identities, and the files. A Supabase outage or pause takes down all three at once; the 6-hourly monitoring probe and the weekly manual review are the mitigation, not a second provider.
- Render Free sleeps after ~15 minutes idle, so the first request after a pause can take minutes (bounded retries in the monitoring probe).
- Supabase Free has no automatic backups and the organisation's 2-project free allowance is exhausted (CaseThread + the PayableFix pilot) — there is no free slot for a restore target. Hosted backup/restore is founder-deferred; see DATABASE.md §10.
- The stack is portable in principle (plain Postgres, standard FastAPI/Next.js), but the Auth and Storage integrations are Supabase-shaped; moving providers is a migration project, not a config change.
