# Zero-Budget Launch Plan — PayableFix at $0/month

Prepared 2026-11-16. This is the authoritative launch document
under the founder's firm decision (2026-11-16): **PayableFix costs
$0/month until the first paying customer. Non-negotiable.** It
supersedes the Vercel parts of the Founder Launch Execution Plan
(`docs/FOUNDER-LAUNCH-PLAN.md` §4.3, §7) and the Vercel Pro
recommendation in the Phase 5 decision report. Everything else in
those documents stands.

**In one paragraph:** the app does not change. Supabase Free keeps
the database, Auth, and private storage. Render Free keeps the
FastAPI backend. The only move is the frontend: Netlify Free
replaces Vercel Hobby, because Netlify's free plan allows
commercial use and Vercel's forbids it. No payment method goes on
file anywhere, so no service can bill anything — every free tier
in this plan pauses or suspends instead of charging. Total cost:
**$0/month.**

## 1. Final architecture

```
Browser ──> Netlify Free (Next.js web, apps/web/netlify.toml)
                 │  NEXT_PUBLIC_API_BASE_URL, CORS_ORIGINS
                 v
Render Free (FastAPI API, Docker, 512 MB, render.yaml)
   APP_ENV=pilot, AUTH_PROVIDER=supabase
   LLM_PROVIDER=none, ERP_ADAPTER=mock
   OCR_ENGINE=text_layer, STORAGE_BACKEND=supabase
                 │
                 v
Supabase Free (ap-invoice-pilot, Singapore)
   Postgres + FORCE RLS (20 tables, app role, DELETE on 3)
   Supabase Auth (ES256 via JWKS) + private bucket invoice-originals
   Audit hash chain in-DB
```

Nothing in the application changes: same code, same migrations,
same seed data, same matching engine (0.4.0), same LangGraph
explainer, same MCP server, same tests and eval gates. The only
new file is `apps/web/netlify.toml` (build settings). The only
config change is which dashboard hosts the web.

## 2. Hosting comparison (researched 2026-11-16)

All figures below come from the vendors' own pricing/docs pages
as reported by multiple independent pricing reviews checked in
October–November 2026. Confirm each number on the vendor's
pricing page at deploy time — free tiers change, and the founder
must confirm cost $0, commercial eligibility, no card, and no
auto-billing before any account is created (§6 of the founder's
order).

### 2.1 Frontend — the decision

| | Vercel Hobby | **Netlify Free (chosen)** | Cloudflare Pages Free (fallback) | GitHub Pages |
|---|---|---|---|---|
| Cost | $0 | **$0** | $0 | $0 |
| Commercial use | **NO — personal, non-commercial only** (fair-use guidelines) | **Yes — allowed; limits are usage volume, not site type** | Yes — no non-commercial clause | No — not for businesses/SaaS |
| Card required | No | **No** | No | No |
| What happens at the limit | Feature blocked until 30 days pass | **All sites pause until next cycle** | 500 builds/month cap; unlimited bandwidth | Rate limiting possible |
| Monthly allowance | 100 GB transfer, 1M requests, 6,000 build min | **300 credits: deploy 15, 1 GB bandwidth 20, 10k requests 2, 1 GB-hour compute 10** | Unlimited bandwidth, 500 builds, 100k Functions req/day | 100 GB (soft), 10 builds/hr |
| Next.js support | Native (best) | **Native (OpenNext runtime, auto-detected)** | Via `@cloudflare/next-on-pages` adapter (extra dependency + build change) | Static export only — needs code changes |
| Code change needed | None | **None** (`netlify.toml` only) | Adapter install + build change + edge-runtime verification | Restructure dynamic `[id]` routes |
| Custom domain + HTTPS | Yes | **Yes, free SSL** | Yes | Yes |

**Why Netlify, not Cloudflare Pages:** both allow commercial
use at $0, and Cloudflare has more bandwidth headroom. But
Cloudflare needs the `@cloudflare/next-on-pages` adapter — a new
dependency, a changed build, and edge-runtime verification for a
Next 15 App Router app. Netlify runs the standard `pnpm build`
with zero code change and zero new dependency. The pilot's usage
sits far below Netlify's cap (see §2.3), so the extra headroom
buys nothing today. Cloudflare Pages stays the documented
fallback: if Netlify's credit cap ever bites, the move is the
adapter path, already evaluated here.

**Why not GitHub Pages:** it serves static files only. The build
output proves the app needs a server runtime: 9 of 11 routes
prerender as static content, but `/invoices/[id]` and
`/exceptions/[id]` are dynamic (server-rendered on demand).
Static export would need the `[id]` routes restructured — a code
change the founder ruled out ("do not rebuild").

### 2.2 Backend — Render Free (unchanged)

| | Render Free |
|---|---|
| Cost | $0 (Hobby workspace) |
| Commercial use | **Not prohibited in the Terms of Service or Acceptable Use Policy** (read October 2026: no personal/non-commercial limit on free instances). BUT Render's own free-tier docs say "Do not use them for production applications" — that is a docs recommendation, not a contractual ban. A controlled pilot with 2 users is not production; the pilot is honestly a pilot, and the docs' warning is recorded here rather than hidden. |
| Card required | **No** |
| What happens at the limit | **No card on file → no charge possible.** Over 5 GB bandwidth: services suspend for the rest of the month instead of billing. Over 750 instance-hours: services suspend until next month. |
| Allowance | 750 instance-hours/month per workspace (one 24/7 service ≈ 720–744h — fits, barely; two services do not); 512 MB RAM, 0.1 CPU; 5 GB bandwidth; 500 build minutes |
| Behaviour | Spins down after 15 min idle; cold start ~30–60s |
| Not available on free | Background workers, cron jobs, persistent disk, shell access, one-off jobs |
| Irrelevant limits | Free Postgres expires after 30 days (we use Supabase, not Render Postgres); no outbound SMTP ports 25/465/587 (the app sends no email) |

**Alternatives considered and rejected:** Fly.io (credit card
required; overages bill automatically — fails the no-card,
no-auto-billing rules); Railway (no permanent free tier — trial
credit only); Oracle Always Free (genuinely free and commercial,
but needs a card for signup and a self-managed VM + Docker +
reverse proxy + TLS — heavy operations for a 2-user pilot);
Supabase Edge Functions (would mean rewriting the FastAPI backend
as Deno functions — a rebuild, ruled out); Google Cloud Run
(requires a billing account with a card).

### 2.3 Will the pilot fit inside the free allowances?

Yes, with room to spare. Pilot scale is 2 users, synthetic data,
a handful of deploys a month.

- **Netlify (300 credits/month):** a production deploy costs 15
  credits. Even 10 deploys in a month is 150 credits. Bandwidth:
  the pilot moves kilobytes per session; 1 GB would cost 20
  credits, and the pilot will not move 1 GB in a month.
  Requests: 2 credits per 10,000 — the pilot does hundreds, not
  thousands, a day. Realistic pilot usage: **under 100 credits a
  month.** The hard stop (all sites pause) only triggers on a
  traffic spike or a deploy frenzy — both are in our control.
- **Render (750 hours/month):** one service running 24/7 uses
  ~720–744 hours. It fits, but only just — a second free service
  in the same workspace would not. Keep the workspace to this one
  service.
- **Supabase Free:** 500 MB database (pilot data is kilobytes),
  1 GB file storage, 5 GB egress, 50,000 monthly users. All far
  above pilot needs. The binding limits are the 7-day inactivity
  pause and the lack of automatic backups (§5).

### 2.4 What $0 does NOT buy (limitations, stated plainly)

- **No uptime promise.** Any of the three hosts can pause,
  suspend, or sleep the pilot. The Render API sleeps after 15
  idle minutes (first request after a pause waits ~1 minute).
  Supabase pauses the project after 7 days without a database
  request (manual resume from the dashboard).
- **No automatic backups anywhere.** Supabase Free has none;
  Render Free has no database at all; Netlify hosts only the
  frontend. Backups are manual dumps (§5.1) — there is no backup
  until the first dump exists.
- **No paid support, no SLA, no monitoring service.** Monitoring
  is the free checks in §5.4 — a human looking at the dashboards
  and the health endpoints.
- **No second seat on Netlify Free.** Free is a single-person
  plan. The founder's account deploys; a second deployer needs
  Pro ($20/month) — not now.
- **No OCR on scans.** Text-layer only (ADR-005). Scanned
  invoices go to manual entry. Tesseract on the 512 MB Render
  instance is plausible (148 MB peak, measured) but unverified
  on the host — it stays off until a hosted smoke test passes.
- **No real ERP, no LLM, no payments.** Mock ERP only,
  `LLM_PROVIDER=none`, no payment processing in the pilot.

## 3. Costs

| Line | Cost/month | Card on file? | Can it bill? |
|---|---|---|---|
| Supabase Free | $0 | No | No |
| Render Free (API) | $0 | No | No — suspends instead |
| Netlify Free (web) | $0 | No | No — pauses instead |
| GitHub (private repo) | $0 | No | No |
| **Total** | **$0** | **None** | **Nothing can bill** |

First paid steps, for after the first paying customer (NOT
approved, NOT set up — recorded here so the decision is priced,
not guessed): Supabase Pro $25/month (daily backups, no pausing,
8 GB database); Render Individual $7/month (no sleep); Netlify
Personal $9/month (1,000 credits) or Pro $20/month (unlimited
members). The cheapest single upgrade that removes the biggest
pilot risk is Supabase Pro ($25) for backups.

## 4. Deployment steps (prepare only — each step needs its own approval)

Order matters. Nothing below runs until the founder approves that
step.

### Step 0 — GitHub (already prepared, not executed)

Private repo + push, per `docs/github-repo-setup.md`. Both
candidate names (`payablefix`, `ap-invoice-exception-agent`) are
free under `riphahsahiwal`. This step unlocks both Render and
Netlify, which deploy from a connected Git repo. Approval covers
the repo creation and the one push only.

### Step 1 — Supabase (already done, verify before deploy)

Project `ap-invoice-pilot` exists and is verified (6 migrations,
FORCE RLS 20, counts 22/66/0/21, audit chain PASS, bucket
private). Before deploy, re-run the readiness check
(`_bootstrap-logs/tmp/launch-readiness-check.py` — one-off script,
Management API, read-only). Founder steps still open here:
create the 2 Auth users (§7) and revoke the chat-exposed PAT.

### Step 2 — Render API

1. Dashboard > New > Blueprint, connect the repo from Step 0.
   Service `ap-invoice-api`, Docker, plan **Free**, region Oregon,
   health check `/health`, `autoDeploy: false`.
2. Set the environment variables from `docs/pilot-env-values.md`
   (dashboard secrets: app-role `DATABASE_URL`, legacy
   service-role JWT, `SUPABASE_URL`; leave `SUPABASE_JWT_SECRET`
   unset; leave `CORS_ORIGINS` empty for now).
3. Validate the filled env file first:
   `bash scripts/validate-pilot-env.sh <file>` — must PASS.
4. Deploy. Check `GET <render-url>/health` → 200.
5. **Confirm at this step (§6 checks):** the service shows plan
   Free; no payment method is on the workspace; the workspace
   holds only this one free service (750-hour budget).

### Step 3 — Netlify web

1. Dashboard > Add new site > Import an existing project,
   connect the same repo. Base directory `apps/web` (already in
   `apps/web/netlify.toml`), build command `pnpm build`,
   publish directory `.next` (both already in the file;
   Netlify auto-detects Next.js).
2. Set the three environment variables (Site settings >
   Environment variables):
   `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`,
   `NEXT_PUBLIC_API_BASE_URL` (the Render URL from Step 2).
3. Deploy. Note the site URL (`https://<site>.netlify.app`).
4. **Confirm at this step (§6 checks):** the team shows plan
   Free; no payment method is on the account; the site's usage
   page shows credits remaining (should be ~285 of 300 after
   the first deploy).

### Step 4 — CORS + API redeploy

1. Set `CORS_ORIGINS` on Render to exactly the Netlify site
   origin (no trailing slash, no extra origins).
2. Redeploy the API (the variable only takes effect on a fresh
   deploy).
3. Verify in the browser: sign-in works, the dashboard loads
   data. A CORS error here means the origin is wrong — check it
   character by character, fix, redeploy.

### Step 5 — Pilot users + smoke test

1. Founder creates the 2 Auth users (if not done in Step 1);
   agent runs the filled `scripts/pilot-users.template.sql`
   (clerk + approver @ PKR 500,000) and verifies with the
   template's SELECT.
2. Run the hosted smoke test (`docs/hosted-smoke-test.md` B + C),
   including the mandatory six-point login checklist.
3. Run the first manual backup (§5.1) and record it — the pilot
   has no backup until this dump exists.
4. Run the restore drill into a scratch project (§5.2) and time
   it — that measurement is the real RTO.

### Step 6 — Open the pilot (founder decision)

Only when Step 5 passes end to end: the six-point login check,
tenant isolation, upload, exception workflow, approval controls,
audit verification, and the backup procedure. Any failure is
recorded in `docs/PROGRESS.md` with what was seen — the pilot is
never declared open on an assumption.

## 5. Free-tier operational strategy

### 5.1 Manual database backups (the only backup on free)

Supabase Free has **no automatic backups** (daily backups are
Pro). There is no backup until the first manual dump exists.

- **What:** `pg_dump` custom-format of the whole `postgres`
  database, from a machine that can reach it (the founder's
  machine, or the Render service shell after deploy — NOT this
  VM, proxy-blocked). Password: the project database password
  (reset in the dashboard if forgotten; never sent through chat).
  ```bash
  pg_dump -h db.aizmwpvdherbyuznpzur.supabase.co -p 5432 \
    -U postgres -d postgres -Fc \
    -f payablefix-pilot-YYYY-MM-DD.dump
  ```
- **Cadence:** after every pilot session with data changes; at
  minimum weekly. **First dump: the day the pilot opens**, before
  any pilot user uploads or decides anything.
- **Record:** date, filename, size, and row counts (invoices,
  audit_events, vendors, memberships) with the dump. A backup
  with no written record did not happen.
- **Verify every dump:** row counts match; audit chain
  `scripts/verify-audit-chain.py` → PASS; `pg_restore --list`
  lists the tables without error.

### 5.2 Manual restore procedure (drill + real recovery)

**Never restore over the pilot project.** Every restore goes to
a scratch project first.

1. Create a scratch Supabase project (free tier).
2. `pg_restore -h db.<scratch-ref>.supabase.co -p 5432 -U postgres
   -d postgres --clean --if-exists payablefix-pilot-YYYY-MM-DD.dump`
3. Verify the scratch project: row counts match the recorded
   counts; audit-chain verifier with
   `--project-ref <scratch-ref>` → PASS.
4. Only if the scratch restore verifies AND the founder decides
   to roll the pilot back to that dump, repeat the restore
   against the pilot project. Never automatic, never agent-only.
5. Time the drill end to end and record it — that is the real
   RTO (recommended target: 4 hours; recommended RPO: one pilot
   session — see the launch plan §5).
6. If there is no dump at all, the only recovery is re-running
   `scripts/seed-hosted.py` (refuses to run while invoices
   exist; needs a schema reset or scratch project) — and every
   pilot decision since seeding is lost.

### 5.3 Storage backup procedure

The database dump does not cover files. Same day as every
database dump:

- Dashboard: **Storage > invoice-originals**, download each
  object, keep the files with the dump. Record the object count.
- Scripted (when the file count grows): list + download via the
  Storage API with the legacy service-role key (from Render env
  or the password manager, never from chat).
- Spot check: SHA-256 of one downloaded file matches the bucket
  object; object count matches the recorded count.

### 5.4 Free monitoring and logging (no paid service)

- **Health checks (manual, weekly + after every deploy):**
  `GET <render-url>/health` → 200 (expect ~60s on first hit
  after idle — the free instance sleeps); load the Netlify site
  home page; sign in as the clerk and list invoices.
- **Logs (free, built-in):** Render dashboard logs (free
  retention — short; copy anything that matters into the incident
  record the same day); Netlify deploy + function logs in the
  dashboard; Supabase dashboard logs; the app's own structured
  JSON logs (request IDs, whitelisted fields, secret redaction).
  No external log service, no uptime monitor subscription.
- **What to watch for:** Render sleeping (normal) vs suspended
  (hours exhausted — check the workspace usage page); Netlify
  credits (Site > Usage — check weekly; a deploy costs 15);
  Supabase pausing (project shows Paused — resume in the
  dashboard; pilot activity is the prevention).

### 5.5 Free deployment workflow

- Code changes go through the private GitHub repo (Step 0).
  `autoDeploy: false` on Render — no deploy happens without a
  founder action. Netlify: deploys from the connected repo; keep
  auto-publish on only for the pilot branch, and deploy by
  explicit action during the pilot (no surprise deploys).
- Every deploy: validate the env file, deploy, run the smoke
  test (§6 of the smoke-test doc), record the result in
  `docs/PROGRESS.md`. A deploy with no recorded verification did
  not happen.
- Rollback: Render — redeploy the last known-good deployment;
  Netlify — redeploy the last known-good deploy (Deploys >
  Publish deploy). Full procedure:
  `docs/pilot-rollback-incident-response.md` (now Netlify).
  Teardown (delete Render service + Netlify site + Supabase
  project) is a founder decision, not an incident reflex.

### 5.6 Usage and quota monitoring (weekly, 5 minutes)

| Check | Where | Red line | Action if crossed |
|---|---|---|---|
| Netlify credits | Site > Usage | < 50 credits left | Stop deploying; batch changes; next cycle resets |
| Render hours | Workspace > Usage | > 700h used | Nothing to do mid-month except wait — one service only, already minimal |
| Render bandwidth | Service > Metrics | > 4 GB | Investigate what is moving data; pilot traffic is KBs |
| Supabase DB size | Project > Database | > 400 MB | Pilot data is KBs — if it grows, find out why before it hits 500 MB read-only |
| Supabase storage | Storage | > 800 MB | Same — pilot files are KBs |
| Supabase activity | Project | No DB request for 6 days | Do a pilot action (or a dashboard visit) to prevent the 7-day pause |

### 5.7 Recovery procedures if free services pause or hit limits

- **Render asleep (normal):** wait ~60s on first request. Not
  an incident.
- **Render suspended (hours exhausted):** the service stays down
  until the next month. Mitigation: none mid-month on free —
  this is the cost of $0. Prevention: one service only in the
  workspace; no second free service.
- **Netlify credits exhausted:** all sites on the account show
  "Site not available" until the next cycle. Mitigation: none
  mid-month on free. Prevention: deploy discipline (batch
  changes; ~10 deploys/month max during the pilot) and the weekly
  usage check.
- **Supabase paused (7 days idle):** dashboard > project >
  Resume. Takes minutes. Prevention: at least one pilot action
  per week.
- **Supabase read-only (500 MB exceeded):** delete data or
  upgrade to Pro ($25 — founder decision, not automatic). Pilot
  data is KBs; this should not happen.
- **Any host's terms change:** re-verify §2 against the vendor's
  current pricing page before the next deploy. If a host stops
  being $0 or stops allowing commercial use, the fallback is
  Cloudflare Pages (frontend, §2.1) and the backend stays Render
  unless Render changes too — in which case the comparison is
  re-run, not improvised.

## 6. Financial safeguards (founder's §6, applied)

Before any cloud service is created or changed, confirm and
record:

1. **Actual cost $0** — checked against the vendor's pricing
   page (see §2 for the evidence per host).
2. **Commercial-use eligibility** — Netlify Free: allowed
   (multiple Nov 2026 reviews of Netlify's docs); Render Free:
   not prohibited in the ToS/AUP, docs advise against production
   use (recorded honestly in §2.2); Supabase Free: no
   commercial restriction on the free tier.
3. **No payment method required** — Netlify Free, Render Free,
   Supabase Free: none required at signup (verified in the same
   research). If any signup asks for a card, STOP and report it
   — do not enter one.
4. **No automatic billing or paid overages** — with no card on
   file, none of the three can bill. All three pause/suspend
   instead of charging.
5. **Uncertainty reported before proceeding** — the open items:
   (a) Render's "do not use for production" is a docs
   recommendation whose boundary with a commercial pilot is a
   judgement call, recorded in §2.2; (b) free-tier numbers change
   — re-confirm on the pricing page at account creation; (c) the
   Netlify build on Node 22 is unproven until the first deploy
   (the app builds on Node 24 locally; Next 15 supports Node
   22, but the first Netlify build is the proof).

**Never** upgrade, subscribe, add a billing method, or authorize
a charge without the founder's explicit approval. The $0 rule is
non-negotiable until the first paying customer.

## 7. First-customer launch checklist

In order. The pilot opens only when every box is checked with
evidence, not assumption.

- [ ] Private GitHub repo created + push verified (`git ls-remote`
      shows `c5cbcd9` or later)
- [ ] Supabase: 2 Auth users created; memberships run + verified
      (clerk, approver @ PKR 500,000); exposed PAT revoked
- [ ] Render API deployed (Free, `autoDeploy: false`); `/health`
      200; env validator passed on the filled file
- [ ] Netlify site deployed (Free, no card); site loads; usage
      shows credits remaining
- [ ] CORS set + API redeployed; browser sign-in works
- [ ] Six-point login checklist passes (smoke test §C)
- [ ] Tenant isolation verified on the hosted pilot
- [ ] Invoice upload works (synthetic file); match + exception
      appear
- [ ] Exception workflow works; LangGraph explanation renders
- [ ] Approval controls hold (clerk cannot decide; approver
      cannot exceed PKR 500,000)
- [ ] Audit verification passes (`POST /api/v1/audit/verify` →
      intact; chain re-verified with the script)
- [ ] First manual backup exists + verified (§5.1); restore drill
      run into a scratch project + timed (§5.2)
- [ ] Screen-reader walkthrough done + recorded
      (NVDA/VoiceOver, `docs/screen-reader-checklist.md`)
- [ ] Demo script ready: the convincing demonstration (§8)
- [ ] Customer onboarding doc ready
      (`docs/pilot-onboarding-guide.md` + this plan §8)

## 8. Commercial readiness — the demonstration

The pilot's job is to convince one design partner. The demo, in
order, using only the seeded synthetic data:

1. **Sign in as the clerk** — secure login, tenant-scoped data.
2. **Upload an invoice** — text-layer extraction, structured
   fields shown with confidence.
3. **Show the match** — PO, GRN, contract price, tax/total,
   four legs, deterministic, with the amounts in PKR.
4. **Show an exception** — price above contract, with the
   LangGraph explanation in plain language and the evidence
   attached.
5. **Decide as the approver** — approve within the PKR 500,000
   limit; show the limit enforced (an over-limit decision is
   refused).
6. **Show the audit trail** — every step as a hash-chained event;
   run the verify endpoint live and show "intact".
7. **Show what the AI does NOT do** — it reads and explains; it
   never approves, pays, or posts. A human approves every
   money decision.

Onboarding documentation for the first customer:
`docs/pilot-onboarding-guide.md` (accounts, roles, limits, daily
flow, what to do when something looks wrong) + this plan (§5 for
backups, §7 for the checklist). No new features for the pilot —
the list in the founder's order (§5) is the priority, in that
order.

## 9. Domain strategy (pilot: provider subdomains, $0)

No domain is purchased for the pilot — a domain costs roughly
$10–15 a year, and the $0 rule forbids it. The pilot runs on
the providers' free subdomains:

- **Web:** `https://<site>.netlify.app` — site name chosen at
  creation; try `payablefix` first, fall back to
  `payablefix-pilot` if taken. Free SSL is included.
- **API:** `https://payablefix.onrender.com` (the Render
  service was recreated with the name `payablefix` so the URL
  is the clean name — no suffix. Earlier services got random
  suffixes (`-ngrg`, `-lwvy`) because their names were taken;
  renaming a service does NOT move its URL, so a new name
  needs a delete-and-recreate. Use this URL for
  `NEXT_PUBLIC_API_BASE_URL`).
- **Database/Auth/Storage:**
  `https://aizmwpvdherbyuznpzur.supabase.co` (already live).

`CORS_ORIGINS` on Render is set to exactly the Netlify origin
(no trailing slash, no extra origins). Netlify allows custom
domains with free SSL on the Free plan, so attaching a real
domain later needs no plan change — it is a post-first-customer
founder decision (buy the domain, add it in the Netlify
dashboard, update `CORS_ORIGINS`, redeploy the API). Until
then, the pilot's URLs are the provider subdomains above, and
they are what goes in the demo links and the onboarding guide.

## Appendix A — what changed for $0

- Frontend host: Vercel Hobby → **Netlify Free** (Vercel forbids
  commercial use on Hobby; Netlify allows it). New file
  `apps/web/netlify.toml`; no code change; no new dependency.
- Vercel Pro ($20/month) recommendation: **withdrawn** — the $0
  decision supersedes it (checklist decision 11).
- Render, Supabase: unchanged.
- Docs updated: `PLAN.md`, `docs/PROGRESS.md`,
  `docs/DEPLOYMENT.md`, `docs/deployment-architecture.md`,
  `docs/founder-approval-checklist.md`, `docs/pilot-env-values.md`,
  `.env.pilot.example`, `docs/FOUNDER-LAUNCH-PLAN.md` (Vercel
  sections), live ops docs (pilot-prep, smoke test, onboarding,
  rollback, observability) and `scripts/validate-pilot-env.sh`
  (header comment). Dated reports (Phase 2–5, hardening) keep
  their historical Vercel text — they are records, not plans.
- Costs: $0/month total (was $20/month with Vercel Pro).

## Appendix B — file map

- This plan: `docs/zero-budget-launch-plan.md`
- Execution plan: `docs/FOUNDER-LAUNCH-PLAN.md` (Vercel sections
  superseded by this plan)
- Decisions: `docs/founder-approval-checklist.md` (decision 11
  superseded; decision 12 = Netlify Free)
- Deploy values: `docs/pilot-env-values.md` (Netlify section)
- Netlify config: `apps/web/netlify.toml`
- Render blueprint: `render.yaml` (unchanged)
- GitHub path: `docs/github-repo-setup.md`
- Pre-push audit (2026-11-16): `docs/pre-push-audit-report-2026-11-16.md`
- Backups: `docs/pilot-backup-restore.md` (§5.1–5.2 here)
- Rollback: `docs/pilot-rollback-incident-response.md` (Netlify)
- Smoke test: `docs/hosted-smoke-test.md`
- Onboarding: `docs/pilot-onboarding-guide.md`

