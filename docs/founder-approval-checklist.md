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
   (8 tests), Tab order, 200% zoom and 320px reflow (4 tests):
   13/13 pass. Four real reflow defects fixed (scrolling tables,
   `.main` width, grid `min-width: 0`, breaking file hashes).
   One remainder is founder-side: a real NVDA/VoiceOver
   walkthrough (decision 9 below).
5. **Hosted validation script ready** —
   `scripts/validate-hosted-supabase.sh` (check-only + apply
   modes, localhost guard, migration-list drift check). It has
   not run against a real project yet — see decision 1.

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

## Decisions the founder must make

Every decision lists the options, the cost and a recommendation.
All costs are $0 unless stated; nothing here is paid.

### 1. Hosted Supabase project + access (BLOCKS item 5 and the launch)
- **What:** create the pilot Supabase project (free tier) in the
  founder's account and give the agent the connection details
  (database URL + project URL). Creating a project needs the
  founder's account — the agent cannot do it.
- **Options:** (a) founder creates it and shares the connection
  details; (b) founder creates it and runs
  `scripts/validate-hosted-supabase.sh` himself with the script's
  printed instructions.
- **Cost:** $0 (free tier).
- **Recommendation:** (a) — the agent runs the validation and
  reports every check, and the founder keeps the project in his
  account.

### 2. Pilot users + approval limits
- **What:** who the pilot users are (founder + up to 2), their
  emails, their roles (clerk / approver), and each approver's
  approval limit. The template (`scripts/pilot-users.template.sql`)
  invents nothing and refuses to run unfilled; the demo accounts
  (`demo1234`) are deleted from the hosted DB.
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
  Measured local numbers: restore ~5 s, restore + verify ~8 s
  at dev size; the scheduled backup runs daily at 02:00, so the
  worst-case loss is one day's pilot activity (RPO ≤ 24 h).
- **Options:** (a) accept daily backups (RPO ≤ 24 h, RTO minutes);
  (b) add the hosted Supabase daily backups on top (same RPO,
  second copy).
- **Cost:** $0.
- **Recommendation:** (b) — the Supabase backup is a dashboard
  toggle, and the local script is already written and verified.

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

### 6. Uploaded-file storage: Supabase Storage vs local disk
- **What:** the API stores uploaded files on local disk by
  default; the pilot host (Render) is ephemeral, so files must
  live in a bucket or be re-uploaded after a restart.
- **Options:** (a) Supabase Storage bucket (free tier);
  (b) local disk and accept re-upload after restarts.
- **Cost:** $0.
- **Recommendation:** (a) — the bucket is the durable answer and
  the storage code already abstracts the location.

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
  (13/13) are done.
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
- **Options:** approve, approve with conditions (e.g. only
  after decisions 1–3 are settled), or hold.
- **Cost:** $0.
- **Recommendation:** approve once decisions 1–3 are settled
  and the item-6 validation numbers above are green — the
  launch itself is then a dashboard action plus the smoke test.

## Exact remaining actions, in order

**Founder:**
1. Decide 1 (create the Supabase project + share access) — unblocks everything.
2. Decide 2 (pilot users + limits) and 3 (RTO/RPO).
3. Decide 6 (storage) and 9 (screen-reader walkthrough).
4. Decide 10 (deploy approval) once the validation numbers above are green.

**Agent (after decision 1):**
1. Run `scripts/validate-hosted-supabase.sh --check-only`, report
   every check; then apply mode (migrations in order without the
   auth stub, app role + FORCE RLS, JWKS check, RLS probe as the
   app role).
2. Verify the web Supabase login flow live against the real
   project (the item-1 code, unproven until now).
3. Prepare the Render + Vercel values; the founder applies the
   blueprints (dashboard action).
4. Seed synthetic data on the hosted DB; confirm the seed counts.
5. Create the pilot accounts from the filled template; delete the
   demo accounts from the hosted DB.
6. Run the pilot smoke test (`docs/pilot-prep.md` §smoke test)
   and the backup drill against a copy of the pilot DB.
7. Report the result in one resultant doc; the pilot opens only
   if the smoke test passes end to end.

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
