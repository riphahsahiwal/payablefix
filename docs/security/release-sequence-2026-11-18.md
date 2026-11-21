# PayableFix — Release sequence for revised PR #4 (F1 + F3)

**Date:** 2026-11-18. **Status:** PLAN ONLY — no merge, no deploy.
Nothing in this document authorizes a release. A release happens
only on the founder's separate approval naming the exact commit.

## What is being released

Revised PR #4 (branch `security/f1-f3-fixes`): fail-closed approval
guards (F1) + robust sign-out (F3), revised per the founder's
2026-11-18 review:

- APPROVE requires a valid positive PKR total inside the decider's
  limit. Missing total, zero/negative total, missing or unsupported
  currency, unconfigured approver limit, or a total above the limit
  all fail closed for APPROVE — every role, including admin.
- Admin cannot approve a non-PKR invoice (may reject or defer it).
- REJECT stays usable for authorized deciders (it authorizes no
  payment), subject to role + segregation of duties.
- F3: failed remote sign-out falls back to local-scope sign-out,
  then direct session-cookie removal; a reload cannot silently
  restore a locally signed-out session.

No database migration is in this PR. No RLS, Auth, CORS, or
environment change. No new users, no backup execution, no OCR, no
price, no scope change.

## Preconditions (all must be true before the release starts)

- [ ] PR #4 is pushed at its revised HEAD and CI is green on that
      HEAD (API, Web, Secret scan).
- [ ] Full local battery is green on that HEAD: API suite, web
      suite, E2E suite, lint, production build, secret scan — with
      logs preserved and no test weakened or skipped.
- [ ] The founder has approved *this* release, naming the exact
      commit to release (not just the work in general).
- [ ] Netlify credit balance checked (Billing → General). Balance
      was 223.6/300 on 2026-11-18 12:38 PKT (period Nov 15 –
      Dec 14). A production publish costs a flat 15 credits, so
      the balance after this publish should be ~208.6. If the
      balance would not stay above zero, stop and tell the
      founder — do not publish.
- [ ] The hosted pause is still in force (no approvals,
      rejections, or mock ERP postings) and stays in force until
      the post-release smoke test passes.

## Order: API first, then web

The two changes are independent — the new web works against the old
API and the old web works against the new API — so either order is
safe. API first is chosen so the financial control lands first and
can be verified before the UI changes ship.

### Step 1 — Merge (founder-approved step)

- Merge PR #4 with a **merge commit, not squash**. The branch
  commits carry `[skip netlify]`; a squash would carry the marker
  into the merge and skip the release deploy. The merge commit
  itself must NOT carry `[skip netlify]`.
- Record the merge commit SHA. That SHA is the release commit.

### Step 2 — Render API (manual, Auto-Deploy is off)

- In the Render dashboard, redeploy service `payablefix` to the
  release commit (Deploy latest commit). Auto-Deploy is off, so
  the merge alone deploys nothing.
- Wait for the service to show Live on the release commit.
- Verify, read-only: `GET https://payablefix.onrender.com/health`
  returns `ok` / `db: up` / `schema_version: v1+v2-applied` /
  `llm_provider: none` / `erp_adapter: mock`.
- Verify CORS: a preflight from `https://payablefix.netlify.app`
  returns 200; a preflight from an unrelated origin returns
  "Disallowed CORS origin".
- If this step fails: stop. Do not start Step 3. Roll back the API
  (see Rollback) and report.

### Step 3 — Netlify web (automatic on merge)

- The merge triggers the production build and publish
  automatically. Watch the deploy to Published.
- Confirm the build log shows "Using Next.js Runtime" and the
  Functions page lists functions. 0 functions means the runtime
  missed again (the 2026-11-16 incident) — stop and fix it before
  calling the release done.
- Record the new production deploy ID and the publish time.
- Record the Netlify credit balance after the publish (expect
  balance minus 15).

## Post-release hosted smoke tests (before reopening the demo)

Run `docs/hosted-smoke-test.md` §B and §C plus the new F1/F3
checks below. Everything is read-only except the dialog check and
the optional guard probe.

- [ ] `/health` returns ok / db up / schema v1+v2-applied /
      llm none / erp mock.
- [ ] Production login page loads (wordmark + tagline); protected
      routes redirect to `/login` when signed out.
- [ ] Approver signs in (founder signs in; the agent never holds
      pilot passwords): role Approver, limit PKR 500,000. Clerk
      signs in: role AP Clerk, no limit line.
- [ ] Dashboard numbers are sane (24 invoices, 9 open exceptions
      at last check — counts change as pilot users work; a sudden
      large change needs an explanation).
- [ ] The approval dialog shows the invoice total and the approval
      limit; it is closed without submitting. **No real financial
      action is performed merely to test a UI change.**
- [ ] SoD still blocks the approver on his own upload (E2E-1002).
- [ ] CORS re-verified live (see Step 2).
- [ ] F1 read-only check: the open `CURRENCY_MISMATCH` exception
      on INV-2026-207 (USD 342,694.42) is still open and undecided.
- [ ] F1 live guard probe — **founder decision required (dashboard
      item 5.2).** Only if the founder approves it: attempt an
      approval on INV-2026-207 as the approver and observe a 403
      `CURRENCY_NOT_SUPPORTED` with no state change (the exception
      stays open, the audit chain is unchanged). A failed attempt
      records nothing. If the founder declines the probe, verify
      from CI/local evidence plus the read-only checks instead and
      record that the guard was not probed live.
- [ ] F3 live checks: sign out → redirected to `/login`; reload →
      still `/login`; a protected route (`/invoices`) → `/login`.
      Hosted session expiry itself remains unverified live (it
      needs the founder's browser — the VM browser cannot delete
      cookies); record it as a remaining limitation, not as a pass.
- [ ] Netlify credits after the publish recorded.

Only when every check above passes (or is explicitly recorded as
declined/not-verified) does the hosted pause lift. Until then, no
approvals, rejections, or mock ERP postings by anyone.

## Rollback

- **Web rollback target:** Netlify deploy `6afc2e54`
  (commit `658e8b7`, published 2026-11-17 15:37 PKT). In the
  Netlify dashboard, open that deploy and "Publish deploy". No new
  commit. Expected cost: another flat 15-credit production publish
  (confirm the actual figure on the billing page — if republishing
  a prior deploy turns out free, record that instead of assuming).
- **API rollback target:** Render deploy `dep-dbtscvh42hec73ascn9g`
  (@ `5a32504`, live since 2026-11-17 03:14 UTC). In the Render
  dashboard, redeploy that deploy. Never a new commit, never an
  environment-variable change unless the bad deploy itself changed
  one (it did not — this PR changes no env vars).
- Roll back API and web independently: if only one is bad, roll
  back only that one.
- After any rollback, re-run the smoke test against the rolled-back
  deploy. The demo stays closed until the smoke test passes again.
- Record the failure in `PLAN.md` with the deploy ID, the commit,
  and the failing check.
- After a successful release, update the known-good deploy lines
  in `docs/operations/RELEASE_CHECKLIST.md` §5 and in `PLAN.md`.

## Cost summary

- Netlify: one production publish = flat 15 credits. Balance
  223.6/300 → ~208.6 after this release. A rollback publish would
  cost a further 15 (to be confirmed on the billing page).
- Render: no per-deploy charge. Supabase: no per-deploy charge.
- The PR #4 deploy preview (deploy-preview-4) was built but NOT
  published; previews do not cost production-publish credits.
  Total expected cost of this release: 15 Netlify credits, $0.

## Monitoring note

The 6-hourly monitoring workflow is enabled and its manual run
passed, but the scheduled 06:17 UTC run on 2026-11-18 did not fire
(verified 12:05 UTC: workflow `active`, schedule trigger present on
`main`, no scheduled run in history). Watch the 12:17 and 18:17 UTC
runs around this release; if they also miss, the schedule needs
investigation before it can be relied on for release monitoring.
Failure mail still goes to the founder's GitHub notification email.

## After the release

- [ ] Update the known-good deploy lines (§5 of the release
      checklist and `PLAN.md`).
- [ ] Update `PLAN.md` (release, deploy IDs, verification result).
- [ ] Tell the pilot users what changed, in plain language, only
      if the change affects what they see or do (the F3 logout
      behaviour and the F1 rejection path do; the guard errors
      appear only on invoices that could not be approved before
      either — except INV-2026-207, which stays open).
- [ ] The release does not close PR #3 (Phase A assessment) or the
      validation-kit branch; those stay separate, per the founder.
