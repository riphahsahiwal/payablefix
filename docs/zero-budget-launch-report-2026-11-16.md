# Resultant Report — Strict $0 Launch Revision for PayableFix

**Date:** 2026-11-16 ~01:30 PKT
**Task:** revise the deployment and launch strategy to a strict
$0/month budget until the first paying customer (founder order,
non-negotiable).
**Status:** COMPLETE. Committed locally as `d667019`; tree clean.
Nothing was deployed, pushed, published, or paid for. No account
was created. No payment method was added anywhere.

## Short version

You ruled that PayableFix must cost $0 a month until the first
paying customer. The old plan needed Vercel Pro at $20 a month,
because Vercel's free plan forbids commercial use. I replaced
Vercel with Netlify Free, which allows commercial use at $0.
Nothing else changed: the same Supabase project, the same Render
backend, the same code, the same tests. The total is now
**$0 a month**, and no service in the plan can bill you, because
no payment method goes on file anywhere — every free tier pauses
or suspends instead of charging.

What still needs you: the two pilot users' emails and the token
revocation, the GitHub repo name and push approval, then the
Render and Netlify approvals. Each step runs only on its own
explicit approval from you.

## 1. The final architecture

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

The application is unchanged: same migrations, same seed data,
same deterministic matching engine (0.4.0), same LangGraph
explainer, same MCP server, same human-approval rules, same
tests and evaluation gates. OCR stays text-layer only. ERP stays
mock. No financial safety rule or security control was weakened.

## 2. How the host was chosen

Researched 2026-11-16 against the vendors' own pricing and docs
pages, as reported by multiple independent pricing reviews
checked in October–November 2026. Every figure below should be
re-confirmed on the vendor's pricing page at account creation —
free tiers change.

| Host | Cost | Commercial use | Card required | What happens at the limit |
|---|---|---|---|---|
| **Netlify Free (chosen)** | $0 | **Yes — allowed; limits are usage volume, not site type** | No | All sites pause until next cycle |
| Vercel Hobby | $0 | **No — personal, non-commercial only** | No | Feature blocked 30 days |
| Cloudflare Pages Free (fallback) | $0 | Yes | No | 500 builds/month cap; unlimited bandwidth |
| GitHub Pages | $0 | No — not for businesses/SaaS | No | Rate limiting possible |
| **Render Free (backend, unchanged)** | $0 | **Not prohibited in the Terms of Service or Acceptable Use Policy** | No | Suspends instead of billing |

Why Netlify, not Cloudflare Pages: both allow commercial use at
$0, and Cloudflare has more bandwidth headroom. But Cloudflare
needs the `@cloudflare/next-on-pages` adapter — a new dependency,
a changed build, and edge-runtime verification for a Next 15 App
Router app. Netlify runs the standard `pnpm build` with zero
code change and zero new dependency. The pilot's usage sits far
below Netlify's cap (under 100 of 300 monthly credits), so the
extra headroom buys nothing today. Cloudflare Pages stays the
documented fallback.

Why not GitHub Pages: it serves static files only. The build
output proves the app needs a server runtime — 9 of 11 routes
prerender as static content, but `/invoices/[id]` and
`/exceptions/[id]` are dynamic (server-rendered on demand).
Serving them statically would mean restructuring the routes — a
code change you ruled out.

Why Render stays for the backend: no card, and its Terms do not
prohibit commercial use. One honest caveat, recorded in the plan
rather than hidden: Render's own free-tier docs say "Do not use
them for production applications." That is a docs recommendation,
not a contractual ban, and a controlled pilot with 2 users is not
production. The judgement call is yours at deploy time, with the
warning in front of you.

Rejected, with reasons: Fly.io (credit card required; overages
bill automatically); Railway (no permanent free tier — trial
credit only); Oracle Always Free (genuinely free and commercial,
but needs a card for signup and a self-managed VM + Docker +
reverse proxy + TLS); Google Cloud Run (needs a billing account
with a card); Supabase Edge Functions (would mean rewriting the
FastAPI backend as Deno functions — a rebuild).

Will the pilot fit? Yes. Netlify: a deploy costs 15 credits, so
even 10 deploys in a month is 150 of 300; pilot traffic is
kilobytes. Render: one service running 24/7 uses about 720–744
of 750 monthly hours — it fits, but only just; no second free
service in the same workspace. Supabase: pilot data is kilobytes
against 500 MB database, 1 GB storage, 5 GB egress.

## 3. What was implemented locally

- **New: `apps/web/netlify.toml`** — Base directory `apps/web`,
  build `pnpm build`, publish `.next`, Node 22. The only new
  file. No code change, no new dependency. The app needs no
  server-side change: pages are client components fetching the
  API and Supabase JS from the browser, with no server actions,
  route handlers, middleware, or `next/image`.
- **Fixed: `.env.pilot.example`** — removed a dead variable
  (`LLM_DAILY_CALL_CAP`, which the app never reads) and updated
  the dashboard references from Vercel to Netlify.
- **Fixed: live operations docs** — pilot-prep, hosted smoke
  test, onboarding guide, rollback/incident-response,
  observability review, and the env validator header: every
  actionable Vercel reference now says Netlify. Dated reports
  (Phase 2–5, hardening) keep their historical Vercel text —
  they are records, not plans.
- **New: `docs/zero-budget-launch-plan.md`** — the authoritative
  $0 document: final architecture, hosting comparison, costs,
  limitations, deployment steps, rollback plan, first-customer
  launch checklist, and the free-tier operational strategy
  (manual backups and restore, storage backup, free monitoring
  and logging, health checks, deployment workflow, quota
  monitoring, recovery procedures).
- **Updated:** `PLAN.md`, `docs/PROGRESS.md`,
  `docs/DEPLOYMENT.md`, `docs/deployment-architecture.md`,
  `docs/founder-approval-checklist.md` (decision 11, Vercel
  Pro, is superseded; decision 12 is Netlify Free),
  `docs/pilot-env-values.md`, `docs/FOUNDER-LAUNCH-PLAN.md`
  (§4.3, §7, readiness table, cost summary, file map).

## 4. Verification (all green, run after the change)

| Check | Result |
|---|---|
| `make lint` (ruff + mypy + eslint) | Exit 0 — ruff clean, mypy clean (42 files), eslint 0 errors + 1 pre-existing warning |
| `make test-api` | **252 passed / 2 skipped**, exit 0 — exactly the Phase 5 baseline |
| `make test-web` | **45 passed** |
| `pnpm build` | Exit 0 — 11 pages (9 static, 2 dynamic) |
| Secret scan of the full diff | Clean — no tokens, no long JWTs |
| `apps/web/netlify.toml` | Valid TOML; build settings confirmed |

The evaluation harnesses were not re-run: no matching,
extraction, or decision code changed (config and docs only),
so the Phase 5 numbers stand — eval v1 all gates pass (false
auto-approval 0.0), eval real-world gates pass (false
auto-approval 0.0, overbilling recall 0.5833 on scans, measured
not gated). The hosted project was re-verified live earlier
tonight (ALL CHECKS PASS: credential works, 6 migrations,
FORCE RLS 20, counts 22/66/0/21, JWKS ES256).

## 5. Costs

| Line | Cost/month | Card on file? | Can it bill? |
|---|---|---|---|
| Supabase Free | $0 | No | No |
| Render Free (API) | $0 | No | No — suspends instead |
| Netlify Free (web) | $0 | No | No — pauses instead |
| GitHub (private repo) | $0 | No | No |
| **Total** | **$0** | **None** | **Nothing can bill** |

First paid steps, priced but NOT approved — for after the first
paying customer: Supabase Pro $25/month (daily backups, no
7-day pausing), Render Individual $7/month (no sleep), Netlify
Personal $9/month (1,000 credits) or Pro $20/month (unlimited
members). The cheapest single upgrade that removes the biggest
pilot risk is Supabase Pro ($25) for backups.

## 6. What remains — your actions, in order

1. **Supabase:** create the 2 Auth users (clerk + approver),
   then send me both emails so I can run the memberships
   (approver limit PKR 500,000). Revoke the token pasted in
   chat on 2026-11-15 ~18:23 (Account > Access Tokens — the
   replacement submitted later through the secure link stays).
2. **GitHub:** pick the repo name — `payablefix` (recommended)
   or `ap-invoice-exception-agent` (both free under
   `riphahsahiwal`, checked read-only) — and approve the
   private repo + the one push. Exact commands are in
   `docs/github-repo-setup.md`.
3. **Render:** approve applying the `render.yaml` blueprint
   (Free, `autoDeploy: false`) and setting the dashboard
   secrets. I validate the filled env file first.
4. **Netlify:** approve creating the site (Free, no card) and
   setting the three public variables. After that I set
   `CORS_ORIGINS` on Render and redeploy the API.
5. **Confirm:** RTO/RPO targets (recommended: RPO ≤ one pilot
   session, RTO 4 hours) and the backup decision (manual dumps
   on free, or Pro later).
6. **Screen-reader walkthrough** (you or a pilot user, with
   NVDA/VoiceOver) before the pilot opens.

The pilot opens only when the hosted login, the six-point auth
checklist, tenant isolation, upload, exception workflow,
approval controls, audit verification, and the backup procedure
have all passed. Any failure is recorded with what was seen —
never declared open on an assumption.

## 7. Honest caveats

- **No uptime promise.** Any of the three hosts can pause,
  suspend, or sleep the pilot. Render sleeps after 15 idle
  minutes (first request waits about a minute). Supabase
  pauses after 7 days without a database request (manual
  resume). Netlify pauses every site if the 300 credits run
  out.
- **No automatic backups anywhere.** There is no backup until
  the first manual dump exists — it is taken the day the pilot
  opens, after every session with data changes, at minimum
  weekly.
- **Render's "do not use for production" warning** (§2) is a
  judgement call at deploy time, recorded in the plan.
- **The Netlify build on Node 22 is unproven** until the first
  deploy. The app builds on Node 24 locally; Next 15 supports
  Node 22, but the first Netlify build is the proof.
- **Free-tier numbers change.** Each host's $0 status is
  re-confirmed on its pricing page at account creation. If any
  signup asks for a card, I stop and report it — no card is
  entered.

## Appendix — evidence

- **Commit:** `d667019` — "Strict $0 launch: Netlify Free
  replaces Vercel; total cost $0/month" (local only, never
  pushed; tree clean; still no remote).
- **Files changed:** 17 (2 new: `apps/web/netlify.toml`,
  `docs/zero-budget-launch-plan.md`; 15 updated).
- **Authoritative $0 document:** `docs/zero-budget-launch-plan.md`
- **Execution plan:** `docs/FOUNDER-LAUNCH-PLAN.md` (Vercel
  sections superseded by the $0 decision)
- **Decisions:** `docs/founder-approval-checklist.md`
  (decision 11 superseded, decision 12 = Netlify Free)
- **Verification:** lint 0, API 252/2, web 45, build 0,
  secret scan clean (this report, §4).
- **No external action taken:** no account created, nothing
  deployed, nothing pushed, no payment method added.
