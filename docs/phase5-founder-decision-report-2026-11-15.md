# Phase 5 founder decision report — PayableFix controlled pilot launch

Prepared 2026-11-15 (Phase 5). Read this first: **the pilot is ready
to deploy the moment you complete the six actions in §5.** Everything
technical that can be done without you is done and verified. Nothing
is deployed, nothing is paid for, no real data has been touched.

## The short version

- **Hosted project is live and verified:** Supabase project
  `ap-invoice-pilot` (Singapore, free Nano) holds the seeded pilot
  data — 22 synthetic invoices, 14 exceptions, 66 audit events —
  with tenant isolation and the audit chain re-verified this evening.
- **The code is verified:** lint clean, 251 API tests passed, 45 web
  tests passed, production build clean, 32 browser journeys passed,
  both evaluations green, false auto-approval 0.0.
- **The documents are written:** onboarding guide, backup/restore
  procedure, screen-reader checklist, rollback and incident
  response, hosted smoke test, deployment values.
- **One important correction:** the Supabase free tier has **no
  automatic backups**. The pilot's backup is manual dumps (see §4).
  This changes the earlier assumption in the Phase 4 report and the
  founder checklist — the correction is carried through every
  document it touched.
- **What you must do:** six actions (§5) — name the pilot users,
  revoke one exposed credential, decide the backup approach, approve
  the deploy, set the recovery targets, and do the screen-reader
  walkthrough. The first two unlock everything else.
- **Cost: $0/month** on the free tiers, with three paid options on
  the table (§6) — none approved, none needed to start.

## 1. What is complete

### 1.1 State audit

The working tree was clean at the Phase 4 commit (`84e4c98`). The
audit found five things that were wrong or stale, and all five are
fixed in this phase:

1. The pilot-users template created a **new tenant** instead of
   using the seeded one. It now targets the existing "PayableFix
   Pilot" tenant by name and fails loudly if the tenant or any
   listed user is missing. Tested both ways: a bad email raises a
   clear error with zero memberships created; the filled template
   runs clean and is idempotent (no duplicates on re-run).
2. The environment validator did not check the storage variables.
   It now requires `STORAGE_BACKEND=supabase` and a service-role
   key, and rejects the wrong key format.
3. The founder checklist showed decisions 1 and 6 still open.
   Both are done (project created; storage bucket and wiring
   live-verified in Phase 4).
4. The deploy-values document's "still open" list was stale. It
   now lists only what is actually still open.
5. The backup documentation assumed daily Supabase backups. That
   assumption is wrong on the free tier — corrected everywhere
   (see §4).

### 1.2 Founder onboarding preparation

- `docs/pilot-onboarding-guide.md`: six steps from creating the
  auth users to the admin verifying the audit trail, each with a
  "done looks like" and a failure table. No user identities,
  emails, or credentials are invented — every value is a
  `<...>` placeholder for you to fill.
- `scripts/pilot-users.template.sql`: corrected (see §1.1.1),
  roles `ap_clerk` / `approver` / `admin` / `viewer`, approver
  limit as a placeholder. The MCP service-user row stays commented
  out and optional.

### 1.3 Security

- **Revoke the exposed credential (your action, §5.2).** On
  2026-11-15 ~18:23 a Supabase access token was pasted in chat. It
  was never used or stored, and a fresh token was submitted through
  the secure connector link the same evening. The fresh token is
  verified in use (project read 200, project healthy). **The
  chat-exposed token must still be revoked in the dashboard.**
- **Secret scan, clean.** Full Git history, all tracked files, and
  all logs checked: no project access tokens, no secret keys, no
  long JWTs. The local `.env` is gitignored. The pilot env example
  holds placeholders only. The only password-looking line in
  tracked source is a placeholder variable name in a validation
  script.

### 1.4 Deployment readiness

Re-verified this evening against the live hosted project:

- 6 migrations applied; FORCE RLS on 20 tables; app role is not a
  superuser and cannot bypass RLS; DELETE grants are exactly
  {exceptions, invoice_lines, match_results}.
- Seeded counts unchanged: 22 invoices, 66 audit events,
  0 memberships, 21 vendors.
- Audit chain re-verified: **PASS**, including the append-only
  trigger check.
- `render.yaml` confirmed as a deploy-ready blueprint (creates
  nothing until applied): free plan, `autoDeploy: false`, pilot
  values, health check on `/health`. Vercel needs no config file
  (Root Directory `apps/web` is set in the dashboard).
- Storage bucket `invoice-originals` is private and was
  live-verified in Phase 4 (upload, byte-identical download,
  cross-tenant 404, deletion).

Remaining deployment blockers: the pilot user list, the credential
revocation, your deploy approval, the CORS sequencing (set after
the web deploys), the post-deploy login verification, the backup
decision, the recovery targets, and the screen-reader walkthrough.
All of them are yours (§5).

### 1.5 Operational readiness documents

Four new documents, all reviewed and corrected against the code
and the live project:

- `docs/pilot-onboarding-guide.md` — the six onboarding steps.
- `docs/pilot-backup-restore.md` — the backup procedure (see §4).
- `docs/screen-reader-checklist.md` — the human NVDA/VoiceOver
  pass (16 automated accessibility checks already pass: 8
  screen-reader tree, 4 zoom/reflow, 4 axe).
- `docs/pilot-rollback-incident-response.md` — rollback before
  and after deployment, five incident types, the rule that no fix
  may weaken RLS, financial rules, or evaluation gates.
- `docs/hosted-smoke-test.md` — updated: its backup section now
  matches the free-tier truth, and its login section carries the
  mandatory six-point check (sign-in, sign-out, session
  persistence after refresh, protected routes, expired-session
  handling, tenant and role authorization).

### 1.6 Final verification (run this evening, after a VM replacement)

The verification run was delayed: the machine was replaced twice
during the evening, wiping the installed database packages each
time. The environment was rebuilt from the local package cache,
the database restarted, and the full battery run clean afterwards.
The first attempt failed only because the database server had been
stopped by the machine replacement — not by any code change.

| Check | Result |
|---|---|
| Lint (`make lint`) | Exit 0 — ruff clean, mypy clean (42 files), eslint 0 errors, 1 pre-existing warning (unused variable in a zoom test) |
| API tests (`make test-api`) | **252 passed, 2 skipped, 0 failed** (re-run to confirm — see note below) |
| Web tests (`make test-web`) | **45 passed** |
| Production build (`pnpm build`) | Exit 0 |
| Eval v1 (`make eval`, 200 cases) | All gates PASS — fields F1 1.0, line accuracy 1.0, duplicate recall 1.0, overbilling recall 1.0, **false auto-approval 0.0** |
| Eval real-world (`make eval-rw`, 98 cases) | Gates PASS — **false auto-approval 0.0**, reason checks pass, no unexpected extraction failures. Overbilling recall on scans 0.5833 (measured, not gated — see §2.3) |
| Browser journeys (`make e2e`, 32 specs) | **32 passed** |

The 2 API skips are both by design: the live hosted-bucket test
(runs only via its own script) and the PaddleOCR test (PaddleOCR
is not installed on this machine — its runtime is broken here; the
working local engine is RapidOCR, whose test passes). Nothing is
skipped to hide a failure. One honest footnote: the first run of
the suite this evening showed 251 passed / 3 skipped. The extra
skip was a single MCP test whose database fixture found the
database briefly unavailable — the database had been restarted
minutes earlier after the machine replacement, and that fixture
skips one test instead of failing when it cannot connect. The
suite was re-run in full to check: 252 passed / 2 skipped, exactly
the Phase 4 baseline. The re-run number is the one reported above.

## 2. What remains

### 2.1 Founder actions (§5) — the only blockers

Six actions, in priority order. Nothing else blocks the pilot.

### 2.2 After you act — agent work, no further approval needed

Once the founder actions are complete, the agent continues
autonomously: run the filled membership SQL, support the deploy,
run the hosted smoke test end to end (including the six login
checks), run the backup drill, and close Phase 5.

### 2.3 OCR stays text-layer only

The real-world evaluation passes its gates, but that does **not**
mean scanned-invoice OCR is production-ready. The gates in that
evaluation deliberately do not cover overbilling recall on scans:
a scan that forces human review counts as a pass, not a failure.
The measured recall on scans is 0.5833 for price-above-contract
(7 of 12 caught) and 0.25 for price-above-PO (3 of 12) — most
overbilling on scans is missed, and 6 of 98 cases (all rotated
scans) fail extraction entirely. Nothing is wrongly auto-approved
(false auto-approval is 0.0 in every run), so the safety property
holds; the product value on scans does not. The pilot stays
text-layer, scan OCR stays disabled, and no evaluation gate was
loosened to get these numbers. The OCR host and real-document
evaluation set are later decisions (checklist items 4 and 5).

### 2.4 Known small follow-ups (not blockers)

- The invoice-detail and exception-detail pages have
  screen-reader tree tests but no axe tests (the other four pages
  do). Worth adding in the next round.
- The Phase 4 report and checklist still carry the old
  daily-backup assumption in their historical text. The live
  documents are corrected; the old reports are left as records of
  what was believed then. The correction is stated here and in
  the checklist so nobody acts on the old assumption.

## 3. What requires your approval

1. **Pilot users** — the list of people, their roles, and the
   approver's limit (§5.1).
2. **Credential revocation** — revoke the chat-exposed token (§5.2).
3. **Backup approach** — accept manual dumps, or pay for Pro (§5.3).
4. **Deploy approval** — apply the Render blueprint and create the
   Vercel project (§5.4). This is the one approval that puts the
   pilot on the public internet.
5. **Recovery targets** — RTO/RPO numbers (§5.5).
6. **Screen-reader walkthrough** — a real NVDA/VoiceOver pass
   before the pilot opens (§5.6).
7. **Vercel plan** — Hobby forbids commercial use; confirm the
   pilot's footing or budget Pro (§6).

Nothing is deployed, nothing is paid for, and no commit is pushed
without your explicit approval.

## 4. Correction: Supabase free tier has no automatic backups

Verified against current Supabase pricing (November 2026): **the
free tier has no automatic backups.** Daily backups with 7-day
retention are a Pro feature ($25/month). The Phase 4 report, the
founder checklist, and the smoke test assumed daily hosted backups
— that assumption was wrong, and this report corrects it.

What this means for the pilot:

- **There is no backup at all until the first manual dump
  exists.** The honest recovery position on free is: re-seed the
  synthetic data (loses every pilot decision since seeding), or
  restore a manual dump.
- **Manual dumps are the free-tier backup.** A `pg_dump` from a
  machine that can reach the database (your machine, or the Render
  service shell — not this VM, which the network proxy blocks),
  plus a copy of the storage bucket the same day. Recommended
  cadence: after every pilot session with data changes, at minimum
  weekly. The full procedure is in `docs/pilot-backup-restore.md`.
- **Recovery target (RPO) is "since the last manual dump"** — one
  session's work with per-session dumps, one week's with weekly
  dumps. There is no RPO until the first dump exists.
- **Free projects pause after 7 days without activity** (manual
  resume from the dashboard). Regular pilot activity prevents it;
  an automated keepalive is an open option, not decided.
- **Paid alternative:** Pro at $25/month gives daily automated
  backups (7-day retention), no pausing, and 8 GB database. That
  is your decision (§5.3), not a requirement to start.

The backup procedure and the smoke test now describe the manual
process. The restore drill restores the manual dump into a
scratch project (never over the pilot project) and verifies the
audit chain there.

## 5. Exact actions for you

### 5.1 Pilot users (unlocks everything else)

Starting point (not a decision): **one clerk, one approver,
approver limit 500,000 PKR.**

1. In the Supabase dashboard for project `ap-invoice-pilot`
   (https://supabase.com/dashboard/project/aizmwpvdherbyuznpzur),
   go to **Authentication > Users > Add user**.
2. For each pilot user: enter their email and a strong password,
   enable **auto-confirm** (so no confirmation email is needed).
   Repeat for the clerk, the approver, and an admin if the pilot
   has one.
3. Send me the list: each user's email, their role (clerk /
   approver / admin / viewer), and the approver's limit in PKR.
   I will run the corrected membership SQL and verify the rows.

Do not create demo accounts on hosted — the local demo accounts
(password `demo1234`) must never exist there.

### 5.2 Revoke the exposed credential

In the Supabase dashboard, go to your account **Access Tokens**
(https://supabase.com/dashboard/account/tokens) and revoke the
token that was pasted in chat on 2026-11-15 ~18:23. The replacement
token (submitted securely the same evening) stays in place and is
already verified in use. Tell me once it is revoked.

### 5.3 Backup decision

Choose one:

- **(a) Manual dumps (free).** Accept the gap: recovery is the
  last manual dump, and someone must take one after every pilot
  session (at minimum weekly). No cost.
- **(b) Pro ($25/month).** Daily automated backups, 7-day
  retention, no 7-day pausing. Recommended if the pilot will hold
  decisions you cannot afford to re-enter.
- **(c) Re-seed only.** No backups at all; a lost project is
  rebuilt from the seed script and all pilot decisions are lost.
  Not recommended.

My recommendation: **(a) to start, (b) before the pilot holds any
decision that matters.** The manual procedure is written and the
first dump can be taken the same day the pilot opens.

### 5.4 Deploy approval

Only after §5.1–§5.3 are settled. Say "deploy the pilot" and I
will guide the two dashboard steps (or do the parts that do not
need your login):

**Render (API):**

1. Apply `render.yaml` as a new Blueprint (service
   `ap-invoice-api`, Docker, free plan, region Oregon).
2. Set the dashboard secrets exactly as listed in
   `docs/pilot-env-values.md`: `DATABASE_URL` (app-role
   connection, password from your file — never sent through
   chat), `SUPABASE_SERVICE_ROLE_KEY` (the legacy service-role
   JWT), `SUPABASE_URL`. Leave `SUPABASE_JWT_SECRET` unset
   (ES256 via JWKS).
3. Validate the filled environment file first with
   `scripts/validate-pilot-env.sh`.

**Vercel (web):**

1. Create the project from the repo with Root Directory
   `apps/web`.
2. Set the three variables from `docs/pilot-env-values.md`:
   `NEXT_PUBLIC_SUPABASE_URL`,
   `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `NEXT_PUBLIC_API_BASE_URL`
   (the Render URL, after the API deploys).
3. Then set `CORS_ORIGINS` on Render to the deployed web origin
   and redeploy the API.

After deployment I run the hosted smoke test end to end,
including the six login checks, and the backup drill.

### 5.5 Recovery targets (RTO/RPO)

Decide two numbers (checklist item 3): how long a restore may
take (RTO), and how much work may be lost (RPO). On free with
manual dumps, RPO is "since the last manual dump" — the numbers
you pick decide the dump cadence. A local restore measured ~5s at
dev size; the hosted restore time is whatever the drill measures.

### 5.6 Screen-reader walkthrough

Before the pilot opens, a real NVDA (Windows) or VoiceOver (macOS)
pass over the deployed pilot, using `docs/screen-reader-checklist.md`.
Walk the login, dashboard, invoice list, invoice detail, exception
decide, and upload flows as the clerk and as the approver, keyboard
only. All blockers must be fixed before opening. Record the result
(date, tool, roles walked, findings) — a walkthrough with no written
record did not happen.

## 6. Estimated monthly cost

**Total: $0/month** on the free tiers, inside these limits. There
are no overage charges on any free tier — exceeding a limit returns
errors or pauses serving; nothing bills you.

| Service | Free tier | Limits that matter for the pilot | Over the limit |
|---|---|---|---|
| Supabase (free) | $0 | 500 MB database (read-only above), 1 GB file storage, 5 GB egress, 50,000 monthly users, 2 projects. **No automatic backups. Pauses after 7 days without activity.** | Errors / read-only / paused — no charge |
| Render (free) | $0 | 750 instance-hours/month per workspace (one service running 24/7 is ~720–744h — fits, barely; two services do not). Spins down after 15 min idle; cold start 30–60s. 512 MB RAM, no persistent disk, 5 GB bandwidth, 500 build minutes/month. | Service suspended for the rest of the month |
| Vercel (Hobby) | $0 | 100 GB bandwidth/month, 6,000 build minutes/month, 100 deployments/day. No payment method on file, so no overage billing. | Serving pauses until the next cycle |

**Paid options on the table (all need your approval, none needed
to start):**

- Supabase Pro — **$25/month**: daily automated backups
  (7-day retention), no pausing, 8 GB database.
- Render Individual — **$7/month**: the API never sleeps
  (no 15-minute spin-down, no cold starts).
- Vercel Pro — **$20/user/month**: removes the Hobby plan's
  non-commercial-use restriction (see below).

**Vercel terms flag.** The Hobby plan is for personal,
non-commercial use only. PayableFix is a commercial product. If
the pilot counts as commercial use, Vercel's terms require Pro
($20/user/month). This is a decision for you — confirm the
pilot's footing, or budget the Pro plan — not a settled fact
either way. The pilot can start on Hobby while you decide, but
do not assume Hobby is compliant for a commercial pilot.

**What the pilot will actually use:** one Render service
(~720h/month, inside the 750h allowance), a few megabytes of
database and storage (synthetic data only), and a handful of
Vercel deployments. All well inside the free limits.

## 7. Recommended next steps, in priority order

1. **Pilot user list** (§5.1) — one clerk, one approver, limit
   500,000 PKR as the starting point. Unlocks the memberships.
2. **Revoke the exposed token** (§5.2) — two minutes in the
   dashboard. Closes the one open security item.
3. **Backup decision** (§5.3) — manual dumps to start, Pro before
   the pilot holds decisions that matter.
4. **Deploy approval** (§5.4) — Render, then Vercel, then CORS
   and API redeploy. The pilot goes live.
5. **Recovery targets** (§5.5) — RTO/RPO numbers; they set the
   dump cadence.
6. **Screen-reader walkthrough** (§5.6) — before the pilot opens
   to its users.

Once 1–4 are done, I continue on my own: memberships, deploy
support, hosted smoke test with the six login checks, backup
drill, and the Phase 5 close-out. After the pilot is running, the
next decisions in line are the OCR host and the real-document
evaluation set (checklist items 4 and 5) — both later rounds, not
pilot blockers.

## Appendix — evidence

- Hosted project: `ap-invoice-pilot`, ref
  `aizmwpvdherbyuznpzur`, ap-southeast-1 (Singapore), free Nano,
  healthy. Dashboard:
  https://supabase.com/dashboard/project/aizmwpvdherbyuznpzur
- Seeded data (verified 2026-11-15): 21 vendors, 60 POs, 80 GRNs,
  15 contracts, 22 invoices, 14 exceptions, 66 audit events.
- Audit chain: PASS (66 events, re-verified this evening).
- Tenant isolation: PASS with populated data (Phase 4).
- Storage: private bucket `invoice-originals`, live-verified
  (upload, byte-identical download, cross-tenant 404, deletion).
- Verification logs: `_bootstrap-logs/tmp/phase5-test-api.log`,
  `phase5-test-web.log`, `phase5-build.log`, `phase5-eval.log`,
  `phase5-eval-rw.log`, `phase5-e2e.log`.
- Evaluation reports: `eval/reports/2026-11-15.md`,
  `eval/reports/rw/2026-11-15.md`.
- Phase 5 changes (uncommitted at report time, to be committed
  locally, never pushed): membership template fix, env validator
  fix, `.env.pilot.example`, checklist and deploy-values updates,
  four new operations documents, smoke-test backup correction,
  this report.
