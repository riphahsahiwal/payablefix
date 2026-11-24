# PayableFix — Release Rollback Checklist

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @
`23d622d`, RC-3). **Status:** 2026-11-22.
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
| Netlify web | `6b01eda00da4112d6b93b5c8` @ `23d622d` (current) — or, if that deploy itself is the bad one, `6aff0d15` @ `e79a952` | Any Deploy Preview or docs deploy. |
| Render API | `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (current) — or, if that deploy itself is the bad one, `dep-dbtscvh42hec73ascn9g` @ `5a32504` | The old failed service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) — it is not a rollback target. |

**Warning on the older Render target:** `dep-dbtscvh42hec73ascn9g` @ `5a32504`
is the pre-F1-fix code. Rolling back to it reintroduces the approval-bypass
holes fixed by PR #4. Roll back to it only on founder instruction, with the
hosted financial-action hold in force and the demo closed until re-verified.

**Cost check before you roll back the web:** each Netlify production publish
costs a flat 15 credits. A rollback is a publish. Current balance (verified
2026-11-22 00:42 PKT): **192.8/300 remaining**, period Nov 15 – Dec 14, 2026.
Confirm the balance covers it; if credits are at zero, the sites pause until
Dec 15 and a rollback publish is impossible — tell the founder instead of
assuming it will work. Never add a payment method to "fix" a pause.

## Rollback — web (Netlify)

- [ ] Founder approval for the rollback (or founder instruction that the bad
      deploy is live — the approval may be given in the incident message).
- [ ] Netlify dashboard → site `payablefix` → Deployments → find the
      known-good deploy (`6b01eda00da4112d6b93b5c8`, or `6aff0d15` if the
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
      deploy (`dep-dc0jj5m1egvs7385fp1g` @ `804e36f`, or
      `dep-dbtscvh42hec73ascn9g` @ `5a32504` with the warning above) → redeploy it.
- [ ] Wait for healthy. The free service sleeps after ~15 min idle — allow
      for a cold start; use the bounded retries (3 attempts, 90 s apart).
- [ ] `GET /health` → `ok` / `up` / allowlisted `schema_version` /
      `llm_provider: none` / `erp_adapter: mock`. (Allowlist:
      `v1+v2-applied` while production runs pre-B-04 code;
      `20261123120002_auth_user_by_id_revoke_anon.sql` after the release
      deploy — post-Path H correction (the `02` file is the max applied
      migration; the superseded `20261123120001…` value is rejected by
      the new monitoring allowlist). The superseded `20261123120000…`
      value means the Gate B migration is missing.)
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
   6 approvals, 2 memberships, 81 audit events; INV-2026-207 open) — identical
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
