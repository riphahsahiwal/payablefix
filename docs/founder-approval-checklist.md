# Founder approval checklist — controlled pilot launch (Phase 3, 2026-11-15)

This is the exact remaining work to launch the controlled pilot.
Nothing in it deploys, pays for, or connects anything by itself —
each step names who does it and what decision it needs. The pilot
runs on synthetic data only, with the mock ERP adapter and no LLM.

## What Phase 3 already closed (verified, committed locally, no push)

1. **Web login wired to Supabase Auth** — sign-in/out through
   `@supabase/supabase-js`, session mirrored into the existing
   `ap_token` cookie; 15 new Vitest tests. Live-project
   verification still owed (item 5 below).
2. **`render.yaml` APP_ENV fixed** — blueprint now sets `pilot`;
   the startup guard also accepts `prod` as a hosted alias now,
   so the old silent-guard-bypass cannot recur. 3 new config
   tests; the pilot env validator still rejects anything but
   exactly `pilot`.
3. **Structured application logging** — JSON lines with request
   IDs, whitelisted fields, secret redaction; `/health` excluded;
   11 new tests. Security finding H closed; observability
   finding 1 implemented.
4. **Accessibility checks complete** — screen-reader tree audit
   (8 tests), Tab order, 200% zoom and 320px reflow (4 tests),
   axe (4 tests): 16 automated checks pass. Four real reflow
   defects fixed (scrolling tables, `.main` width, grid
   `min-width: 0`, breaking file hashes). (Earlier text said
   13/13 — a counting error; the axe spec holds 4 tests, not 5.)
   One remainder is founder-side: a real NVDA/VoiceOver
   walkthrough (decision 9 below).
5. **Hosted validation script ready** —
   `scripts/validate-hosted-supabase.sh` (check-only + apply
   modes, localhost guard, migration-list drift check). It was
   superseded for hosted work (direct psql is proxy-blocked; all
   hosted DB work goes through the Management API SQL endpoint)
   — see decision 1, DONE in Phase 4.

## Final validation (item 6 — complete 2026-11-15 ~17:20 PKT)

Run on the final tree (logs `_bootstrap-logs/p3-*-final*.log`):

- `make lint` — exit 0 (ruff + mypy + eslint + prettier).
- API suite — **232 passed, 1 skipped** (the skip is the
  real-PaddleOCR test; the engine is broken on this VM).
- Web suite — **45 passed**.
- `make eval` (v1, 200 cases) — **all gates pass**.
- `make eval-rw` under Tesseract 5.3.4 (98 cases) — false
  auto-approval **0.0**, overbilling recall **0.75**, line accuracy
  1.0; `reason_checks_pass` gate **FAILED** (same 3 false positives
  as Phase 2: 1 clean scan falsely flagged TAX_MISMATCH + 2 vendor
  misreads — all false positives, safe direction). The gate was
  NOT loosened. OCR stays not production-ready; the pilot stays
  text-layer-only.
- Browser E2E — **32 passed (1 setup + 31 browser), 0 failed**.
  The road here is worth knowing: the first full run failed 4/32
  (new a11y specs re-uploading fixture files the older specs had
  already uploaded — duplicate 409s, correct app behaviour, fixed
  by extending the fixture generator to 11 files); the second run
  failed 1/32 (a flaky swallowed click in a shared test helper,
  fixed with a retry loop); the third run went 32/32.
- `pnpm build` — exit 0.

Nothing in this validation deploys anything or touches real data.
The one standing failure (the Tesseract reason gate) is a reason
to keep OCR out of the pilot, not a reason to hold the pilot —
the pilot is text-layer-only by design.

Update 2026-11-15 (Phase 5 re-validation, same tree): lint exit 0;
API **252 passed, 2 skipped**; web 45; build 0; eval v1 all gates
pass; eval-rw re-run under Tesseract — gates PASS (false
auto-approval 0.0, reason checks pass), overbilling recall 0.5833
on scans (measured, not gated — the recall differs from the 0.75
above because the dataset is regenerated per run; the gate
semantics are unchanged and no gate was loosened); E2E 32 passed.

## Decisions the founder must make

Every decision lists the options, the cost and a recommendation.
All costs are $0 unless stated; nothing here is paid.

Update 2026-11-15 (Phase 5): decisions 1 and 6 are DONE (see below).
Still open: 2 (pilot users), 3 (RTO/RPO), 9 (screen-reader
walkthrough), 10 (deploy approval). Decisions 4, 5, 7, 8 are later
rounds or "leave it" — no action needed to open the pilot.

Update 2026-11-16 ~01:00 (founder-guided deployment prep): no
external action taken. Hosted readiness re-verified live (ALL
CHECKS PASS); env validator re-run with a complete synthetic file
(PASS); GitHub path prepared (`docs/github-repo-setup.md` — both
candidate names free, exact commands, nothing executed);
`LLM_DAILY_CALL_CAP` removed from the deploy values (dead config
— the app never reads it). Decisions 2, 3, 9, 10, 11 still open;
the founder action list is in the 2026-11-16 delivery message.

### 1. Hosted Supabase project + access — DONE 2026-11-15 (Phase 4)
- Project `ap-invoice-pilot` created (ref `aizmwpvdherbyuznpzur`,
  Singapore ap-southeast-1, free Nano, Healthy); Management API token
  connected and verified (project read 200, re-verified 2026-11-15
  ~19:52). Migrations 6/6 applied, app role + FORCE RLS verified,
  bucket private, seed + isolation + audit chain verified. The
  original plan (run `scripts/validate-hosted-supabase.sh`) was
  superseded — direct psql is proxy-blocked from this VM, so all
  hosted DB work goes through the Management API SQL endpoint.

### 2. Pilot users + approval limits
- **What:** who the pilot users are (founder + up to 2), their
  emails, their roles (clerk / approver), and each approver's
  approval limit. The template (`scripts/pilot-users.template.sql`)
  invents nothing and refuses to run unfilled; the demo accounts
  (`demo1234`) were never created on hosted and must never be
  recreated there.
- **Options:** any list the founder names; limits in the same
  currency as the seed data (PKR). A starting point, not a
  decision: one clerk, one approver, limit 500,000 (the demo
  approver's limit).
- **Cost:** $0.
- **Recommendation:** the founder names the two users and their
  limits; the agent fills the template and verifies the accounts
  sign in.

### 3. RTO / RPO targets for pilot backups
- **What:** how much data loss and downtime the pilot tolerates.
- **CORRECTED 2026-11-15 (Phase 5 + launch plan): the Supabase
  free tier has NO automatic backups** — daily backups with
  7-day retention are Pro ($25/month). The earlier text below
  ("scheduled backup daily at 02:00", "RPO ≤ 24 h", "add the
  hosted Supabase daily backups") was wrong and is superseded.
  The local scheduled script covers local Postgres only. On
  free, RPO is "since the last manual dump" and the restore is a
  manual `pg_dump` + bucket copy (procedure:
  `docs/pilot-backup-restore.md`, launch plan §3). Measured
  local numbers: restore ~5 s, restore + verify ~8 s at dev
  size; the hosted restore time is whatever the drill measures.
- **Options:** (a) manual dumps after every pilot session
  (RPO ≤ one session, RTO 4 h recommended — see launch plan
  §5), $0; (b) Supabase Pro $25/month (daily automated backups,
  RPO ≤ 24 h, no 7-day pausing).
- **Cost:** (a) $0; (b) $25/month.
- **Recommendation:** (a) to start, (b) before the pilot holds
  any decision you cannot afford to re-enter.

### 4. OCR host (later round — NOT needed to open the pilot)
- **What:** where Tesseract runs if a later pilot round enables
  OCR on scans. The first pilot is text-layer-only either way;
  scans go to manual entry.
- **Options:** (a) Cloud Run free tier + Tesseract (measured:
  ~60k pages/month free); (b) no OCR host — stay text-layer.
- **Cost:** $0 on the free tier.
- **Recommendation:** (a) for the later round; (b) for the first
  pilot. No decision is needed before launch.

### 5. Real documents for the OCR eval set (later round — NOT needed to open)
- **What:** whether real supplier documents may be used to build
  the OCR evaluation set. The harness (`eval/run_real_docs.py`)
  is ready; no real documents have been used, and none will be
  without explicit approval.
- **Options:** (a) approve a named set of real documents later;
  (b) keep the eval synthetic-only.
- **Cost:** $0.
- **Recommendation:** (b) until the pilot has run a round on
  synthetic data; revisit after.

### 6. Uploaded-file storage: Supabase Storage vs local disk — DONE 2026-11-15 (Phase 4)
- **Decision:** (a) Supabase Storage bucket. Bucket
  `invoice-originals` is private; the API wiring is implemented
  (`STORAGE_BACKEND=supabase`, commit `cf758d7`) and verified live
  against the real bucket (upload → download byte-identical, md5
  match; cross-tenant download 404; deletion verified). `render.yaml`
  sets `STORAGE_BACKEND=supabase`; `scripts/validate-pilot-env.sh`
  now requires the service-role key. The local-disk option is gone
  for the pilot — Render is ephemeral.
- **Cost:** $0 (free tier).

### 7. Token lifetime for the pilot
- **What:** the stub's 8-hour token lifetime (local dev only)
  vs a shorter pilot lifetime. Under Supabase Auth the session
  is Supabase-managed; this decision only matters if the stub
  is ever used outside local dev, which the guard forbids.
- **Options:** (a) leave it — Supabase Auth governs the pilot;
  (b) shorten `JWT_EXPIRY_HOURS` to 2 for defence in depth.
- **Cost:** $0.
- **Recommendation:** (a) — the guard already refuses the stub
  in the pilot, so the setting is unreachable there.

### 8. Phase 0 interviews (M0)
- **What:** the discovery interviews from the project plan.
  They are founder-side conversations, not a code step.
- **Options:** run them before the pilot opens, or run the
  pilot first and interview after.
- **Cost:** $0.
- **Recommendation:** pilot first — the pilot is synthetic and
  its smoke test is the fastest proof the workflow holds.

### 9. Real screen-reader walkthrough (NVDA / VoiceOver)
- **What:** a human pass with a real screen reader before the
  pilot opens. No screen reader exists on the agent's VM, so
  this cannot be done here; the automated tree/Tab/axe checks
  (16 total: 8 screen-reader tree, 4 zoom/reflow, 4 axe) are
  done. (Earlier text said 13/13 — a counting error; the files
  hold 4 axe tests, not 5, since Phase 2 P4.)
- **Options:** (a) founder (or a pilot user) walks the login,
  invoices and exceptions pages with NVDA/VoiceOver and reports
  anything that does not read well; (b) open the pilot without
  it and treat the walkthrough as the first pilot task.
- **Cost:** $0.
- **Recommendation:** (a) — one short pass, since the pilot's
  users will navigate by keyboard and screen reader.

### 10. Deploy approval for the pilot
- **What:** the go-ahead to apply the Render blueprint and the
  Vercel deployment and open the pilot to the named users.
  **Prerequisite found in the launch-plan recheck: the repo has
  no remote** (36 local-only commits). The blueprint cannot be
  applied and the Vercel project cannot be imported until the
  code has a path to the platforms — either (a) a private GitHub
  repo the local history is pushed to once (recommended; pushing
  needs your explicit approval and the repo must be private), or
  (b) a prebuilt image + CLI deploy (no GitHub). Approving the
  deploy means approving (a) or (b) as well.
- **Options:** approve, approve with conditions (e.g. only
  after decisions 1–3 are settled), or hold.
- **Cost:** $0 (plus the Vercel plan decision, item 11).
- **Recommendation:** approve once decisions 1–3 are settled
  and the item-6 validation numbers above are green — the
  launch itself is then a dashboard action plus the smoke test.

### 11. Vercel plan — Hobby vs Pro (NEW, launch plan 2026-11-15)
- **What:** which Vercel plan hosts the pilot web. Verified
  against Vercel's fair-use guidelines (launch plan §7): Hobby
  is personal, non-commercial use only — "Hobby teams are
  restricted to non-commercial personal use only. All commercial
  usage of the platform requires either a Pro or Enterprise
  plan." PayableFix is a commercial product, so Hobby is not
  appropriate. Staying on Hobby risks Vercel pausing the
  deployment for commercial use.
- **Options:** (a) Pro — $20/month platform fee, 1 deploying
  seat + $20 usage credit, commercial use allowed; expected
  pilot cost is the $20 fee alone (usage sits inside the
  credit); (b) Hobby — $0, accepting the terms risk knowingly.
- **Cost:** (a) $20/month; (b) $0.
- **Recommendation:** (a) Pro. It is the only terms-compliant
  option and the cheapest paid line in the launch.

## Exact remaining actions, in order (updated 2026-11-15, launch plan)

**Founder:**
1. Decide 2 (pilot users + limits) — the one input that unblocks
   account creation. Then decide 3 (RTO/RPO — launch plan §5
   recommends RPO ≤ one session, RTO 4 h).
2. Revoke the chat-exposed PAT (dashboard > Access Tokens). A fresh
   token is already connected and verified (re-verified 2026-11-15
   ~23:55).
3. Decide 11 (Vercel plan — Pro $20/month recommended; Hobby is
   not appropriate for a commercial pilot).
4. Decide 10 (deploy approval) once the validation numbers are green
   — see the Phase 5 founder decision report
   (`docs/phase5-founder-decision-report-2026-11-15.md`) and the
   launch plan (`docs/FOUNDER-LAUNCH-PLAN.md`). The approval
   covers the code path too (§4.1): private GitHub repo
   (recommended) or prebuilt image + CLI — the repo currently has
   no remote.
5. Decide 9 (screen-reader walkthrough — founder or pilot user,
   before opening).

**Agent (after the pilot user list):**
1. Run the corrected `scripts/pilot-users.template.sql` (filled copy)
   against the hosted DB — it targets the existing seeded tenant
   "PayableFix Pilot" and fails loudly on a missing Auth user. Verify
   with the template's SELECT (one row per pilot user, approver limit
   set, no demo accounts).
2. On deploy approval: the founder applies the Render blueprint and
   the Vercel project from `docs/pilot-env-values.md` (API first,
   then web, then `CORS_ORIGINS` + redeploy API). Validate the filled
   env file first with `scripts/validate-pilot-env.sh`.
3. Run the pilot smoke test (`docs/hosted-smoke-test.md`, including
   the mandatory 6-item login checklist) and the backup drill
   (`docs/pilot-backup-restore.md`) against the deployed pilot; report
   the result in one resultant doc; the pilot opens only if the smoke
   test passes end to end.

**Not in this launch, by design:** no real supplier data, no real
ERP connection (mock adapter only), no LLM (`LLM_PROVIDER=none`),
no OCR on scans (text-layer only), no paid resource, no public
URL, no external users.

## Sources

- `docs/pilot-prep.md` (the 9-step sequence and smoke test)
- `docs/phase2-report-2026-11-15.md` §7 (the founder decisions)
- `docs/security-review.md` (findings G/H closed in Phase 3)
- `docs/accessibility-review.md` (Phase 3 checks)
- `scripts/validate-hosted-supabase.sh`, `scripts/validate-pilot-env.sh`,
  `scripts/pilot-users.template.sql`, `scripts/backup-scheduled.sh`
