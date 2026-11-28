# PayableFix — Release checklist

**Scope:** any release to the restricted, synthetic-data-only demo.
**Status:** 2026-11-23 (reconciled Phase 13; Wave 4 update 2026-11-23). A release is a founder-approved event, not a
routine push. Do not merge or deploy automatically.

**Latest tested tree (post-hotfix, frozen):** `work/posthotfix-candidate` @ `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`, tree
`72223e07d72a051e9c72adc928c40c4653e1e22b` — final battery on the frozen tree (API 512/2/0, web 145/145, E2E 57/57 clean
rerun, Docker + drills PASS, zero failures). This checklist names that tree; do not release any other tree without re-running the battery on
it. **Current `main` is `db3fd9a` (merged 2026-11-27) — Gate 5 is a release of `db3fd9a`, not of `949a5ba`, so the battery must be re-run on `db3fd9a` first; the frozen-tree figures above are the post-hotfix record, not a Gate 5 pass.** **Deployment requirements:** separate founder approvals FR-34 (Netlify lock re-verification) → FR-02 (merge + deploy `949a5ba`) →
FR-03 (merge of the docs branch `work/finalunblock-finaldocs` @ `65c6a5037526f76b0bb78820e4764eebaac0dcaf`) → FR-39 (hosted migration authorization —
BOTH migrations, D-9 channel) → post-merge CI green on the merge SHA → Render redeploy, then Netlify publish (15 credits; balance NOT freshly
verified — re-read the dashboard first), then the §7 smoke. FR-03 approves the docs branch separately. Nothing here authorizes
the FR-05 hold lift, real data, or any spend beyond the 15 credits.

## Before you start

- [ ] The change is on a branch with a pull request. No direct pushes
      to `main`.
- [ ] The founder has approved *this* release (not just the work in
      general). The approval names the exact commit to release.
- [ ] The change is in scope: UI, tests, or docs for the demo. It does
      not change authentication, database schema, RLS, financial
      rules, secrets, or the production API unless the founder
      explicitly approved that change too.

## 1. CI and scans (must all pass)

- [ ] GitHub Actions run on the PR/head commit is green: **API**
      (ruff, mypy, pytest), **Web** (lint, test, build), **Secret
      scan**, **Dependency audit** (pip-audit), **E2E smoke**
      (approve/reject + login) — 5 jobs. A red run blocks the release —
      fix it, do not merge around it. (P8: no safe pre-merge hosted-CI
      route exists for the exact candidate — a PR also triggers an
      unapproved Netlify deploy preview — so the post-merge gate is hard:
      no deploy of any kind until CI passes on the merged tree.)
- [ ] **MANDATORY E2E GATE (B-06): the full E2E suite passes locally
      before every production publish — no exceptions, not only when
      the change touches the UI.** CI runs only the smoke specs; a green
      CI badge does not prove the journeys work.
      Last full run: **62/62 clean** on the Stream H integration candidate `work/master-integration` @ `241b296` (13.9m, 2026-11-28; log `release2-exec-logs/master-mission/stream-h/e2e-full.log`). 62 test calls in 17 files (58 baseline + 4 Stream C no-bypass tests). Prior: 57/57 clean rerun on the frozen post-hotfix candidate `work/posthotfix-candidate` @ `949a5ba` (final battery, 2026-11-24); 57/57 FIRST run on `60e6e4e` (Gate G2 confirmation, 2026-11-23); 57/57 run 2 on `4eab8b7` (Gate G; run 1 interrupted by a runtime restart). History: 57/57 clean rerun on `ae0e757` (Phase 14; first run 55/57 on two navigation timeouts).
      The suite is 62 tests. A red full run blocks the release — fix it,
      do not merge around it. (Wave 4 update; count updated 2026-11-28 — Stream H integration, 62/62 on `241b296`.)
      (History: pre-RC-3, a CSP defect broke 33/39 journeys while
      smoke was the only CI E2E — exactly what this gate prevents.)
- [ ] If the change renames any UI control, grep `apps/web/e2e/`
      case-insensitively for the old label first (helpers included) —
      a stale selector fails the suite with timeouts, not with a
      useful error.
- [ ] If the change touches matching, extraction, or prompts, run
      `make eval`.
- [ ] Secret scan passes. Demo passwords in tests/seed are synthetic
      by design and are not scanned; a real secret anywhere else
      blocks the release.

## 2. Settings that must remain correct

- [ ] **Netlify:** production visibility Public, deploy previews
      Private. Base directory `apps/web`, build command
      `pnpm build`, publish directory `.next`, Next.js Runtime plugin
      pinned (devDependency **and** `apps/web/netlify.toml` —
      removing either half caused the 2026-11-16 404 incident).
      Environment variables `NEXT_PUBLIC_SUPABASE_URL`,
      `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `NEXT_PUBLIC_API_BASE_URL`
      are set in the dashboard (never in the repo).
- [ ] **Render:** service `payablefix`, Free, Oregon, autoDeploy
      off. Environment unchanged unless the release notes say
      otherwise (founder dashboard action).
- [ ] **Supabase:** project `ap-invoice-pilot`, `ACTIVE_HEALTHY`,
      spend cap on. No new project, no plan change.

## 3. Cost review (before publishing)

- [ ] Check the Netlify credit balance (Billing → General). Each
      production publish costs a **flat 15 credits**.
- [ ] Balance after this publish must stay above zero for the rest
      of the period (current: last known 177.4/300, expires
      2026-12-15 — re-read the billing/usage page before deciding;
      the balance is NOT shown on the deploys page. Billing lags
      –15–30 min, so a reading less than 30 minutes old is
      provisional — re-read before deciding).
      If it would not, stop and tell the founder — do not publish.
- [ ] Confirm this release is worth a publish. Docs-only changes do
      **not** get a publish: put `[skip netlify]` in the commit
      message (Netlify-documented; skips that push's build, changes
      ride on the next unmarked deploy). Note: the marker does **not**
      suppress deploy previews when the push contains application
      code — PR #4 built previews despite it. It only skips the build
      for that push. Never publish solely to ship documentation or tests.
- [ ] Render and Supabase have no per-deploy charge; the check is
      Netlify credits only.

## 4. Production API CORS remains restricted

- [ ] `CORS_ORIGINS` on the Render service allows the production
      origin `https://payablefix.netlify.app` only (plus a private
      preview origin during review, removed afterwards — never a
      wildcard, never `*`).
- [ ] Verify live after the release: a preflight from the production
      origin returns 200; a preflight from an unrelated origin
      returns "Disallowed CORS origin". Record the result.
- [ ] If the release needs a preview origin for testing, that is a
      separate, time-boxed founder approval, and the origin is
      removed after review.

## 5. Known-good release identified (rollback target)

Before publishing, write down the rollback target. If the release
goes wrong, this is what gets redeployed — no searching during an
incident.

- [ ] **Web rollback target:** Netlify deploy `f6487d4`
      (commit `f6487d4`, published 2026-11-24). Previous: `6b01eda00da4112d6b93b5c8`
      (commit `23d622d`, RC-3). Update this line after every successful release.
- [ ] **API rollback target:** Render deploy `dep-dc4r94lg1s2s73fheccg`
      (@ `b95c7c2`, live since 2026-11-27). Previous: `dep-dc0jj5m1egvs7385fp1g`
      (@ `804e36f`, RC-2 recovery). Update this line after every successful API release.
- [ ] The rollback is a dashboard redeploy of that deploy — never a
      new commit, never an environment-variable change unless the bad
      deploy itself changed one.

## 6. Merge and publish (founder-approved step)

**API first:** the backend is published and verified healthy
BEFORE the frontend — never publish the frontend against a stale
backend. Order: (1) Render API live on the expected commit +
`/health` ok (see §7); (2) only then the Netlify production deploy.

**Gate 5 — manual build of `db3fd9a` (the auto-build CANCELED):**
the `db3fd9a` Netlify auto-build CANCELED — build completed, deploy
phase skipped, no completed deploy and no preview URL. The publish
is a manual dashboard build/retry of `db3fd9a` (recheck the credit
balance on the billing page first; one manual build/retry, ≤ 15
credits). **Stop rule: if the retry also cancels, STOP and report —
do not burn credits retrying blindly.** Fallback is publishing the
Completed `b95c7c2` deploy (one merge behind `main`, identical
frontend) — a founder decision, not an operator improvisation.

- [ ] Confirm the Render service is Live on the expected commit (if
      the release touched the API) and `GET /health` is ok / db up
      (see §7) — before the frontend publishes.
- [ ] Merge with a **merge commit** (not squash) when the branch
      contains a `[skip netlify]` docs commit — a squash would carry
      the marker into the merge and skip the release deploy.
- [ ] Watch the Netlify production deploy to Published. Record the
      new deploy ID and the publish time.
- [ ] Confirm the build log shows "Using Next.js Runtime" and the
      Functions page lists functions. 0 functions means the runtime
      missed again (the 2026-11-16 incident) — stop and fix it
      before calling the release done.

## 7. Post-release verification (before reopening the demo)

Run the release smoke in `docs/project/RELEASE_PROCEDURE_21PCT.md`
§3.2 (steps 1–9, in order). It is the corrected,
scoped release smoke — read-only plus the founder's own sign-in and the
disclosed bogus-login probe. Do NOT run `docs/hosted-smoke-test.md` §B and
§C wholesale as release smoke: §B contains uploads (B4/B5/B6) and a live
decision (B8), which are state-changing and prohibited by the
financial-action hold. Those items belong to pilot validation, a separate
founder-authorized activity — see `RELEASE_PROCEDURE_21PCT.md` §3.0
(S10–S18 excluded).
Minimum, all read-only except the dialog check and the two disclosed
log lines from the bogus-login probe (the probe writes no hosted audit
event — P5 §3.1):

- [ ] `GET /health` returns `ok` / `db: up` /
      `schema_version` at or past the floor
      (`20261125120002_set_approval_limit_revoke_anon.sql` — the
      `v1+v2-applied` / `20261123120002…` values in older versions of
      this checklist are superseded) /
      `llm_provider: none` / `erp_adapter: mock`. (See `MONITORING.md` §2.)
- [ ] Production login page loads (wordmark + tagline), and
      protected routes redirect to `/login` when signed out.
- [ ] Approver signs in: role Approver, limit PKR 500,000. Clerk
      signs in: role AP Clerk, no limit line. (Founder signs in;
      the agent never holds pilot passwords.)
- [ ] Dashboard numbers are sane (24 invoices, 9 open exceptions
      at last check — counts change as pilot users work; a sudden
      large change needs an explanation, not a shrug).
- [ ] The approval dialog shows the invoice total and the approval
      limit; it is closed without submitting. **No real financial
      action is performed merely to test a UI change** — no decision
      is approved or rejected, nothing is posted, nothing is
      uploaded for the sake of a check.
- [ ] SoD still blocks the approver on his own upload (E2E-1002 — not seeded, so confirm it still exists on the hosted demo first; if it is gone, record the SoD check as not verifiable rather than passing it).
- [ ] CORS re-verified live (§4 above).
- [ ] Netlify credits after the publish recorded (balance minus 15).

## 8. If verification fails

- [ ] Do not try to fix it in production. Roll back to the
      known-good deploy (§5) using `INCIDENT_RUNBOOK.md` §8.
- [ ] Re-run the smoke test against the rolled-back deploy.
- [ ] Record the failure in `PLAN.md` with the deploy ID, the
      commit, and the failing check.
- [ ] The demo stays closed until the smoke test passes again.

## 9. After the release

- [ ] Update the known-good deploy lines in §5 of this checklist.
- [ ] Update `PLAN.md` (release, deploy IDs, verification result).
- [ ] If the release was docs-only and used `[skip netlify]`, confirm
      no Netlify deploy was triggered for it (deploys page shows
      nothing new, or a skipped/canceled entry only).
- [ ] Tell the pilot users what changed, in plain language, only if
      the change affects what they see or do.
