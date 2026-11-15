# Pre-Push Audit Report — PayableFix private GitHub repo `payablefix`

**Date:** 2026-11-16 ~01:45 PKT
**Task:** prepare the project for a free-tier deployment — audit
the repository before pushing, verify the three free hosts can
legally and technically run the commercial pilot at $0, and
prepare the deployment process, environment variables, domain
strategy, and rollback instructions.
**Status:** PREPARATION COMPLETE. Audit **PASS** — the repo is
safe to push when the founder approves. **Nothing was created,
pushed, deployed, or paid for.** The repo still has no remote;
the GitHub repo `payablefix` does not exist yet.

## Short version

The repository is clean: 40 commits, 540 files, no API keys, no
passwords, no tokens, no database credentials, and no sensitive
files anywhere in the history or the current tree. The one
password in the repo (`demo1234`) is the local-dev demo password
only — it was never created on the hosted database, and the
hosted login page does not show it.

All three free hosts check out against their own official pages:
Netlify Free allows commercial use at $0 and "cannot be exceeded
or incur any costs"; Render Free needs no credit card and
suspends instead of billing; Supabase Free is $0 with no backups
and a pause after a week idle. Together they run the pilot for
**$0 a month**, and no service can bill you because no payment
method goes on file anywhere.

What still needs you, in order: approve the repo creation +
push, the two pilot emails and the token revocation, then the
Render and Netlify approvals. The exact steps are in §6.

## 1. Repository audit — PASS

**Method.** Every check ran against the local repo at HEAD
`94c2e71` (clean tree, 40 commits, 540 tracked files, 5.38 MiB
of git objects — a small push):

| Check | Result |
|---|---|
| Tracked filenames containing `.env`, `password`, `secret`, `credential`, `.pem`, `.key`, `token` | Only `.env.example` and `.env.pilot.example` (placeholders by design) |
| Supabase PAT (`sbp_…`) or secret key (`sb_secret_…`) values in full history (all 40 commits, all diffs) | **0** |
| Publishable key (`sb_publishable_…`) values in history | **0** |
| Long JWT strings (`eyJ…`, 100+ chars) in history | **0** |
| Private keys, AWS keys, GitHub tokens in history | **0** |
| Same scans on the current tree | **0 across all four** |
| `.env.example` / `.env.pilot.example` contents | Placeholders only — no real values |
| Tracked files over 1 MB | **None** |
| Untracked files in the working tree | **None** (everything is committed) |
| `.gitignore` coverage | `.env` + `.env.*` (except the two `.example` templates), `*.pem`, `*.key`, `node_modules/`, `apps/web/.next/`, `apps/api/.venv/`, `_bootstrap-logs/`, `eval/datasets/` + `eval/reports/`, `apps/storage/`, `apps/web/e2e/.auth/` (saved login sessions), `.pgdata/`, `backups/` — all confirmed ignored with `git check-ignore` |

**Two noted findings (not blocking, recorded for the record):**

1. **`demo1234` — local-dev demo password, in 25 files**
   (seed scripts, integration tests, docs, login page). It is the
   password for the local demo accounts only (`clerk@demo.test`
   etc.), stored as a hash in the local database. It was **never
   created on the hosted database** and must never be recreated
   there (already a standing rule). The hosted login page does
   not show it: the hint is gated to stub mode, and in Supabase
   mode the page says "Pilot sign-in — use the account created
   for you in Supabase." The hosted API refuses the stub
   provider entirely, so the demo login cannot work on the
   pilot even if someone tried it. Acceptable in a **private**
   repo. If the repo ever went public, this password would need
   removing first.
2. **Hosted project identifiers in docs and tests** — the
   project ref (`aizmwpvdherbyuznpzur`) and project URL appear
   in 10 tracked files. These are public identifiers, not
   secrets: the project URL is a public endpoint by design, and
   the publishable/anon key is public-safe and is **not** in the
   repo. No real personal email address appears anywhere in the
   tree (only `demo.test`, `example.com`, and
   `ap-invoice.internal` addresses).

**What gets pushed.** Exactly the 40 local commits, HEAD
`94c2e71`, branch `main`. The push payload is ~5.4 MiB. The
1.6 GB working directory (node_modules, .venv, .next, .pgdata)
is all ignored and is not pushed. Local-only files that stay
behind: `.env` (real local values), the three credential files
in `~/workspace/` (database + app-role passwords, anon key),
`_bootstrap-logs/` (one-off hosted scripts and logs, some
containing credential-adjacent material — never to be committed),
`backups/`, and `eval/datasets/` + `eval/reports/` (regenerated).

## 2. Vendor verification — the three free hosts at $0

Verified 2026-11-16 against the vendors' **own** pages
(pricing pages and docs, not third-party comparisons).

### 2.1 Netlify Free (web)

- **Cost:** "$0 forever" (netlify.com/pricing). "The free plan
  is always free, with hard monthly limits that cannot be
  exceeded or incur any costs." (Netlify's own pricing page.)
- **Commercial use:** "Commercial use allowed on the free
  plan, where Vercel's Hobby tier is personal, non-commercial
  use only." (Netlify's own knowledge base, "Migrate to
  Netlify from Vercel".)
- **Limits:** 300 credits/month (hard limit). Production
  deploy 15 credits; deploy previews and branch deploys 0;
  web requests 2 credits per 10,000; bandwidth 20 credits per
  GB. "Once your credit balance is completely used up, all of
  your web projects are paused" until the next cycle
  (docs.netlify.com, "How credits work").
- **Card:** no card is requested at signup, per multiple
  independent reviews; the pricing page shows no card
  requirement for Free. **Confirm at signup — if a card is
  requested, stop and report it; do not enter one.**
- **Technical fit (verified locally):** the app builds with
  the standard `pnpm build` (`apps/web/netlify.toml`), exit 0,
  11 pages (9 static, 2 dynamic `[id]` routes served by
  Netlify's Next.js runtime). No server actions, route
  handlers, middleware, or `next/image`. No code change, no new
  dependency.
- **Team:** Free is a single-person plan. One deployer only;
  a second deployer needs Pro ($20/month) — not now.

### 2.2 Render Free (API)

- **Cost:** $0 (Hobby workspace). "No credit card is
  required. You can deploy with Docker, Node.js / Bun, Python,
  Ruby, Go, Rust, and Elixir using automatic build detection."
  (Render's own site.)
- **Limits:** 750 free instance hours per workspace per month;
  "If you exhaust them, free web services are suspended until
  the next month." 512 MB RAM, 0.1 CPU. Spins down after 15
  minutes idle; spin-up about one minute. 5 GB bandwidth,
  500 build minutes.
- **No billing possible:** "Outbound traffic above your
  workspace's included amount is billed at $0.15 per GB.
  Without a payment method, Free services may suspend for the
  rest of the month." (Render's own site.)
- **Commercial use:** not prohibited in Render's Terms of
  Service or Acceptable Use Policy. Caveat, recorded honestly:
  Render's free-tier docs say "Do not use them for production
  applications." That is a docs recommendation, not a
  contractual ban, and a controlled pilot with 2 users is not
  production. The judgement call is the founder's at deploy
  time, with the warning in front of him.
- **Technical fit (verified):** the Dockerfile was
  build-verified in Phase 2 (buildah, 930 MB) and smoke-tested
  in-image (`/health`, login, upload → exception, byte-identical
  download, pilot guard). `render.yaml` is a verified blueprint
  (free plan, `autoDeploy: false`, `/health`). Free Postgres
  expires after 30 days — irrelevant, we use Supabase.

### 2.3 Supabase Free (database, Auth, storage)

- **Cost:** $0/month (supabase.com/pricing). 500 MB database,
  2 active projects, Nano compute (shared CPU, up to 0.5 GB
  RAM).
- **Pausing:** "Free projects are paused after 1 week of
  inactivity." Resume from the dashboard works for 1 year;
  Supabase emails a warning about a week before and a
  confirmation after. "A few requests a day is usually enough
  to keep a project running."
- **Backups:** "Daily backups exist only on Pro, Team and
  Enterprise" — on Free the backups endpoint returns an empty
  list. Free projects should export their own data (a logical
  `pg_dump`) — which is exactly the manual backup procedure
  already written (`docs/pilot-backup-restore.md`).
- **Already live and verified:** project `ap-invoice-pilot`
  (Singapore), 6 migrations, FORCE RLS on 20 tables, seeded
  counts 22/66/0/21, audit chain PASS, private bucket
  `invoice-originals`, JWKS ES256 — re-verified live 2026-11-16
  ~01:00 (ALL CHECKS PASS).

### 2.4 The three together — no unexpected charges

| Line | Cost/month | Card on file? | Can it bill? |
|---|---|---|---|
| Supabase Free | $0 | No | No |
| Render Free (API) | $0 | No | No — suspends instead |
| Netlify Free (web) | $0 | No | No — pauses instead |
| GitHub (private repo) | $0 | No | No |
| **Total** | **$0** | **None** | **Nothing can bill** |

Pilot usage sits far below every cap: under 100 of Netlify's
300 monthly credits; one Render service at ~720–744 of 750
hours; Supabase data in kilobytes against 500 MB / 1 GB / 5 GB.
The only way any of these three charges money is if a payment
method is added and a paid plan is chosen — both are forbidden
by the $0 rule and neither happens automatically.

## 3. Deployment process (prepared, not executed)

Full steps: `docs/zero-budget-launch-plan.md` §4. Summary:

1. **GitHub** — create private repo `payablefix`, push `main`
   once (exact commands in `docs/github-repo-setup.md`).
2. **Render API** — apply the `render.yaml` blueprint (Free,
   Oregon, `autoDeploy: false`); set dashboard secrets from
   `docs/pilot-env-values.md` (app-role `DATABASE_URL`, legacy
   service-role JWT, `SUPABASE_URL`; leave
   `SUPABASE_JWT_SECRET` unset, `CORS_ORIGINS` empty); validate
   the filled env file first; check `GET /health` → 200.
3. **Netlify web** — import the repo (Base `apps/web`, build
   `pnpm build`, publish `.next` — already in
   `apps/web/netlify.toml`); set the three `NEXT_PUBLIC_*`
   variables; note the site URL; check credits remaining.
4. **CORS + redeploy** — set `CORS_ORIGINS` to exactly the
   Netlify origin, redeploy the API, verify browser sign-in.
5. **Pilot users + smoke test** — memberships (clerk +
   approver @ PKR 500,000), hosted smoke test incl. the
   mandatory six-point login checklist, first manual backup,
   restore drill into a scratch project.
6. **Open the pilot** — founder decision, only when every
   check in step 5 passes.

**Environment variables.** Authoritative list:
`docs/pilot-env-values.md` (Render + Netlify values, with the
exact source of every secret) and `.env.pilot.example`
(placeholders only). Validation:
`bash scripts/validate-pilot-env.sh <filled-file>` must PASS
before anything is entered in a dashboard. No secret is ever
committed, pasted in chat, or stored in the repo.

**Domain strategy.** No domain is purchased — a domain costs
roughly $10–15 a year and the $0 rule forbids it. The pilot
runs on provider subdomains (full strategy:
`docs/zero-budget-launch-plan.md` §9): web
`https://<site>.netlify.app` (try `payablefix`, fall back to
`payablefix-pilot`), API
`https://ap-invoice-api.onrender.com`, Supabase
`https://aizmwpvdherbyuznpzur.supabase.co`. Netlify allows
custom domains with free SSL on Free, so attaching a real
domain later needs no plan change — it is a post-first-customer
founder decision.

**Rollback.** Full procedure:
`docs/pilot-rollback-incident-response.md` (Netlify). Short
version: before deploy, the rollback is "do not apply the
blueprints". After deploy: Render — redeploy the last
known-good deployment; Netlify — redeploy the last known-good
deploy; fast offline — pause the API and unpublish the site,
never touch the database. Teardown (delete Render service +
Netlify site + Supabase project) is a founder decision. No
rollback weakens RLS, financial rules, or evaluation gates.

**Preserved, not weakened:** OCR stays text-layer only
(`OCR_ENGINE=text_layer`; scans go to manual entry); synthetic
data only; ERP stays mock (`ERP_ADAPTER=mock`); no LLM
(`LLM_PROVIDER=none`); deterministic matching, Decimal money,
human approval on every money decision, tenant isolation, and
the audit hash chain all intact — verified by the unchanged
test battery (lint 0, API 252/2, web 45, build 0, eval v1 PASS,
eval-rw gates PASS, E2E 32).

## 4. What can be completed at $0

- Create the private GitHub repo `payablefix` and push the
  40 commits (audit PASS — §1).
- Apply the Render blueprint and deploy the API (Free).
- Create the Netlify site and deploy the web (Free).
- Create the 2 pilot Auth users and run the memberships
  (Supabase Free — no cost).
- Run the hosted smoke test, the six-point login checklist,
  the backup + restore drill (manual, $0).
- Open the controlled pilot to the 2 named users.
- Everything above costs $0 and needs no payment method.

## 5. What requires your action

1. **Approve the repo creation + push** (this report's
   audit is the basis — say "create it and push", and I
   execute `gh repo create payablefix --private` + the push
   and verify with `git ls-remote`).
2. **Pilot users:** the two emails (clerk + approver). You
   create the Auth users in the Supabase dashboard; I run
   the memberships (approver limit PKR 500,000).
3. **Revoke the chat-exposed PAT** (Account > Access Tokens).
4. **Approve Render** (blueprint + secrets) and **approve
   Netlify** (site + variables) — one approval each, or one
   approval for both; I execute and verify each step.
5. **Confirm RTO/RPO** (recommended: RPO ≤ one pilot session,
   RTO 4 hours) and the **backup decision** (manual dumps on
   free).
6. **Screen-reader walkthrough** (you or a pilot user) before
   the pilot opens.

## 6. Free-tier limitations (stated plainly)

- **No uptime promise.** Render sleeps after 15 idle minutes
  (first request waits ~1 minute). Supabase pauses after 7
  days without database activity (manual resume, minutes).
  Netlify pauses every site if the 300 credits run out.
- **No automatic backups anywhere.** There is no backup until
  the first manual dump exists (taken the day the pilot
  opens).
- **No paid support, no SLA, no monitoring service.**
  Monitoring is the free checks in the zero-budget plan §5.4
  (dashboards + health endpoints, weekly).
- **Netlify Free is single-person.** One deployer only.
- **Render Free is one service in the workspace** (750-hour
  budget fits one 24/7 service, barely — no second service).
- **Render's "do not use for production" warning** (§2.2) —
  a judgement call at deploy time.
- **The Netlify build on Node 22 is unproven** until the
  first deploy (app builds on Node 24 locally; Next 15
  supports Node 22, but the first build is the proof).
- **No OCR on scans, no real ERP, no LLM, no payments** in
  the pilot (by design, per your order).

## 7. Potential hidden costs — none found, with the conditions

- **There are no hidden costs in this architecture as long as
  no payment method is added and no paid plan is chosen.**
  Every cap in §2 ends in a pause or suspension, not a bill.
- **What could cost money later (NOT approved, NOT set up):**
  a custom domain (~$10–15/year); Supabase Pro $25/month
  (backups + no pausing); Render Individual $7/month (no
  sleep); Netlify Personal $9/month (1,000 credits) or Pro
  $20/month (unlimited members). None of these is needed for
  the pilot, and none will be bought without your explicit
  approval.
- **What to watch:** if any signup asks for a credit card,
  stop and report it. If any vendor's pricing page shows
  different numbers at account creation, the figures in §2
  are re-checked before proceeding — free tiers change, and
  the confirmation happens at the moment of creation, not
  from memory.

## 8. Exact next steps to get PayableFix running

1. You approve the repo creation + push (reply with the
   go-ahead; the repo name is fixed: `payablefix`, private).
2. I create the repo, push `main`, verify with
   `git ls-remote`, and report the result.
3. You create the 2 Auth users + revoke the exposed PAT.
4. I run the filled membership SQL and verify it.
5. You approve Render; I guide the blueprint + secrets and
   verify `/health`.
6. You approve Netlify; I guide the site + variables and
   verify the site loads with credits remaining.
7. I set `CORS_ORIGINS`, redeploy the API, and verify
   browser sign-in.
8. We run the smoke test + six-point login checklist, the
   first manual backup, and the restore drill.
9. You decide the pilot opens. Only then do the 2 users get
   in.

## Appendix — evidence

- **Audit:** §1 (methods + counts). Repo at HEAD `94c2e71`,
  40 commits, 540 tracked files, 5.38 MiB of objects, clean
  tree, no remote.
- **Vendor verification:** §2 — Netlify pricing page + docs
  ("$0 forever", "cannot be exceeded or incur any costs",
  "Commercial use allowed on the free plan"); Render's own
  site ("No credit card is required", suspend-instead-of-bill);
  Supabase pricing + docs ($0, 500 MB, pause after 1 week,
  "Daily backups exist only on Pro, Team and Enterprise").
- **Deployment docs:** `docs/zero-budget-launch-plan.md`
  (§4 steps, §5 operations, §9 domain strategy),
  `docs/FOUNDER-LAUNCH-PLAN.md`, `docs/pilot-env-values.md`,
  `docs/github-repo-setup.md`, `docs/hosted-smoke-test.md`,
  `docs/pilot-rollback-incident-response.md`.
- **No external action taken in this task:** no repo created,
  nothing pushed, nothing deployed, no account created, no
  payment method added.
