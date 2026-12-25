# PayableFix — Release Rollback Checklist

> **Historical reference only.** The [recovery build checklist](RECOVERY_BUILD.md) supersedes these November targets and counts. Never reopen a pilot using an old build without the server financial hold. Check current provider settings, budget and artifacts before any separately approved action.

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @
`db3fd9a`). **Status:** 2026-11-28 (deploy refs updated from RC-3; the pre-F1
rollback warning below is unchanged).
**Companion to:** `docs/operations/RELEASE_CHECKLIST.md` (the release
procedure) and `KNOWN_GOOD_DEPLOYMENTS.md` (the deploy register). Rollback
here means **redeploy a known-good deploy** — it does not recover lost data
(there is no hosted backup; see `RECOVERY.md`).

## When to roll back

- A published deploy fails the post-release smoke test (`docs/hosted-smoke-test.md`
  §B and §C).
- The live deploy is not the approved release (something published that was
  not approved).
- The API serves errors, `/health` fails three bounded retries, or the auth
  configuration drifted (bogus login returns 200/401 instead of 403).
- **Severity:** a bad deploy that never went live is SEV-3 (leave the live
  deploy alone, diagnose the build). A bad deploy that is live is SEV-2.
  Roll back first, diagnose second.

## Before rolling back — confirm the target

| Service | Roll back TO (known-good) | Do NOT roll back to |
|---|---|---|
| Netlify web | `f6487d4` @ `f6487d4` (current) — or, if that deploy itself is the bad one, `6b01eda00da4112d6b93b5c8` @ `23d622d` (RC-3) | Any Deploy Preview or docs deploy. |
| Render API | `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2` (current) — or, if that deploy itself is the bad one, `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (RC-2 recovery) | The old failed service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) — it is not a rollback target. |

**Do NOT roll back to the older Render deploy:** `dep-dbtscvh42hec73ascn9g` @ `5a32504`
is the pre-F1-fix code. Rolling back to it reintroduces the approval-bypass
holes fixed by PR #4. It is not a rollback target in the table above; use it
only on explicit founder instruction, with the hosted financial-action hold
in force and the demo closed until re-verified.

**Cost check before you roll back the web:** each Netlify production publish
costs a flat 15 credits. A rollback is a publish. Current balance (last
known): **177.4/300 remaining**, period ends Dec 15, 2026 — recheck the
billing/usage page before deciding; the balance is NOT shown on the
deploys page.

## Rollback — web (Netlify)

- [ ] Founder approval for the rollback (or founder instruction that the bad
      deploy is live — the approval may be given in the incident message).
- [ ] Netlify dashboard → site `payablefix` → Deployments → find the
      known-good deploy (`f6487d4`, or `6b01eda00da4112d6b93b5c8` if the
      current deploy is the bad one) → redeploy / publish it.
- [ ] Confirm the Deploys page shows the known-good deploy as published.
- [ ] `curl https://payablefix.netlify.app/login` → 200, wordmark/tagline present.
- [ ] Browser smoke test §C (signed-out redirect, approver sign-in, dashboard
      counts, B1 total, sign-out). **No Approve/Reject clicked, nothing typed,
      no upload, no posting** — the hold is in force.
- [ ] Record the rollback in `PLAN.md` and update `KNOWN_GOOD_DEPLOYMENTS.md`
      if the live deploy changed.

## Rollback — API (Render)

- [ ] Founder approval for the rollback.
- [ ] Render dashboard → service `payablefix` → Deploys → find the known-good
      deploy (`dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`, or
      `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` if the current deploy is the
      bad one) → redeploy it.
- [ ] Wait for healthy. The free service sleeps after ~15 min idle — allow
      for a cold start; use the bounded retries (3 attempts, 90 s apart).
- [ ] `GET /health` → `ok` / `up` / `schema_version` at or past the
      floor (`20261125120002_set_approval_limit_revoke_anon.sql`;
      the superseded `v1+v2-applied` / `20261123120002…` values mean
      the backend is missing migrations) /
      `llm_provider: none` / `erp_adapter: mock`.
- [ ] Browser smoke test §B and §C before reopening the demo.
- [ ] Record the rollback in `PLAN.md` and update `KNOWN_GOOD_DEPLOYMENTS.md`
      if the live deploy changed.

## What rollback does NOT do

- It does not change environment variables. Do not change environment
  variables as part of a rollback unless the bad deploy itself changed them.
- It does not roll back database migrations. Migrations are additive only;
  there is no migration rollback automation. If the bad deploy included a
  migration, that is a founder decision, not a dashboard redeploy.
- It does not recover data. A rollback redeploys code; lost data stays lost
  (no hosted backup exists).
- It does not fix the cause. Fix the cause in code, pass CI, and release
  through `RELEASE_CHECKLIST.md`. Do not redeploy repeatedly to "see if it
  works" — each production publish costs 15 Netlify credits.

## After a rollback

1. Re-run the hosted smoke test §B and §C in full before reopening.
2. Verify counts by SELECT-only queries (24 invoices, 15 exceptions / 9 open,
   6 approvals, 2 memberships, 82 audit events; INV-2026-207 open) — identical
   before and after.
3. Record the incident and the rollback in `PLAN.md`; if the runbook or this
   checklist was wrong, fix it in the same change.
4. Update `KNOWN_GOOD_DEPLOYMENTS.md` with the new live deploy and the credit
   figure once the deduction has posted (it can lag a few minutes).

## Related documents

- `docs/operations/RELEASE_CHECKLIST.md` — the release procedure.
- `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` — the deploy register.
- `docs/operations/INCIDENT_RUNBOOK.md` §8 — failed deployment.
- `docs/hosted-smoke-test.md` — the smoke test.
