# PayableFix — Known-Good Deployment Register

**Scope:** production only. **Status:** 2026-11-28 (current production
updated from RC-3; the RC-3 rows moved to "Previous known-good").
**Purpose:** one page that names, for each live service, the deploy that is
known good, the deploy that came before it, and how to tell whether something
else published without approval. If the live deploy is not on this page, that
is an incident until explained.

## Current production (2026-11-28)

| Service | Live deploy | Commit | Released | Verified |
|---|---|---|---|---:|
| Netlify web (`payablefix`) | `f6487d4` | `main` @ `f6487d4` (2026-11-24; predates the Phase 4a auth change, so the live site still runs the pre-4a auth model) | 2026-11-24, via dashboard publish | Published deploy on the deploys page; Auto Publishing Locked. |
| Render API (`payablefix`, `srv-dbt2h6mi0phs73egp68g`) | `dep-dc4r94lg1s2s73fheccg` | `b95c7c2` (merge of the Gate 4 logout fix) | 2026-11-27 | `/health` ok / db up / `schema_version` at the `20261125120002` floor; logout revocation evidenced hosted 2026-11-27 (Gate 4 probe, `revoked_tokens` 1). |
| Supabase (`ap-invoice-pilot`, `aizmwpvdherbyuznpzur`) | — (no deploy ID; project state) | 13 migrations applied hosted (ledger 13, latest `20261125120002_set_approval_limit_revoke_anon.sql`); 14 migration files in the repo (the local-dev auth stub is correctly not applied hosted) | — | `ACTIVE_HEALTHY`, Free, ap-southeast-1, spend cap on. |

**Netlify `db3fd9a` auto-build CANCELED (2026-11-27/28):** the auto-build for
current `main` @ `db3fd9a` CANCELED — build completed, deploy phase skipped,
no completed deploy, no preview URL. Gate 5 needs a manual build/retry of
`db3fd9a`; if the retry also cancels, stop and report — do not burn credits
retrying blindly. Fallback is the Completed `b95c7c2` deploy (one merge behind
`main`, identical frontend).

**Netlify credits (last known): 177.4/300 remaining**, expires 2026-12-15.
The balance is NOT shown on the deploys page — re-read it on the
billing/usage page before any publish.

## Previous known-good (fallback rollback targets)

| Service | Deploy | Commit | Notes |
|---|---|---|---|
| Netlify web | `6b01eda00da4112d6b93b5c8` | `23d622d` | Published 2026-11-22; the RC-3 deploy. Rollback target if `f6487d4` fails verification. |
| Netlify web | `6aff0d15` | `e79a952` | Published 2026-11-21; the RC-2 recovery deploy. |
| Render API | `dep-dc0jj5m1egvs7385fp1g` | `804e36f` | Live 2026-11-21 → 2026-11-27 (RC-2 recovery). Rollback target if `dep-dc4r94lg1s2s73fheccg` fails. |
| Render API | `dep-dbtscvh42hec73ascn9g` | `5a32504` | Live 2026-11-17 03:14 UTC until the RC-2 recovery redeploy. Note: this is the pre-F1-fix code — rolling back to it reintroduces the approval-bypass holes fixed by PR #4. Roll back to it only on founder instruction, with the hosted financial-action hold in force and the demo closed until re-verified. |

## How to verify the live deploys (weekly, or after any incident)

1. Netlify dashboard → Deploys: published deploy must be
   `f6487d4`.
2. Render dashboard → Deploys: live deploy must be
   `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`.
3. `curl https://payablefix.onrender.com/health` → `ok` / `up` /
   `schema_version` at or past the floor
   (`20261125120002_set_approval_limit_revoke_anon.sql`) /
   `llm_provider: none` / `erp_adapter: mock`.
   (The `v1+v2-applied` value in older versions of this register
   meant pre-B-04 code; a backend reporting it today is missing
   migrations.)
4. `gh run list --branch main --limit 5` → recent runs green.
5. Any other live deploy = something published that was not the approved
   release — SEV-2 (`INCIDENT_RUNBOOK.md` §8).

## How to update this register

After every approved release (founder approval naming the exact commit, merge,
publish, post-release verification passed): add a row to "Current production",
move the outgoing row to "Previous known-good", update the credit figure from
the Netlify billing page once the deduction has posted (it can lag a few
minutes), and record the CI run ID and the verification evidence. A release
whose verification failed does not enter this register — the live deploy stays
the previous known-good one.

## Services that are NOT production

- Render service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) — old, failed,
  not running. **Not a rollback target.** Its fate is a founder decision; see
  `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`. Do not delete it without
  that decision.
- Deploy Previews (e.g. Deploy Preview #18) and docs deploys — untouched by
  the RC-3 publish; never a rollback target.

## Related documents

- `docs/operations/RELEASE_CHECKLIST.md` — the release procedure.
- `docs/operations/ROLLBACK_CHECKLIST.md` (this folder) — the rollback steps.
- `docs/project/RELEASE_APPROVAL_PACKAGE_RC3.md` §10 — the RC-3 release outcome
  (source of the figures above; the package lives on the `docs/master-completion-report` branch, `739e7cd`).
- `docs/operations/INCIDENT_RUNBOOK.md` §8 — failed deployment.
