# PayableFix — Known-Good Deployment Register

**Scope:** production only. **Status:** 2026-11-22 (RC-3 released).
**Purpose:** one page that names, for each live service, the deploy that is
known good, the deploy that came before it, and how to tell whether something
else published without approval. If the live deploy is not on this page, that
is an incident until explained.

## Current production (RC-3, released 2026-11-22)

| Service | Live deploy | Commit | Released | Verified |
|---|---|---|---|---|
| Netlify web (`payablefix`) | `6b01eda00da4112d6b93b5c8` | `main` @ `23d622d` (merge of PR #18; parents `804e36f` + `90ea8ac`) | 2026-11-22 ~00:19 PKT, via dashboard publish; "Published main @23d622d" | Post-merge CI run 44939877740, all 5 jobs success; live `/login` headers: all five security headers, CSP `script-src 'self' 'unsafe-inline'` (no `unsafe-eval`); approver sign-in; dashboard 24 invoices / 9 open exceptions; B1 total renders (PKR 11,800.00); SELECT-only DB counts unchanged (24 / 15 / 9 open / 6 / 2 / 81); INV-2026-207 open. $0 charged. |
| Render API (`payablefix`, `srv-dbt2h6mi0phs73egp68g`) | `dep-dc0jj5m1egvs7385fp1g` | `804e36f` | 2026-11-21 ~11:27 PKT (RC-2 recovery) | Clean startup log; `/health` ok / db up / `v1+v2-applied`; read-only smoke passed. Backend unchanged by RC-3 (`apps/api` tree identical on `804e36f` and `90ea8ac`), so no Render redeploy was needed or performed for RC-3. |
| Supabase (`ap-invoice-pilot`, `aizmwpvdherbyuznpzur`) | — (no deploy ID; project state) | 7 migrations applied hosted (incl. `20261123120002`, applied 2026-11-24 ~06:32–06:36 PKT, Path H; verified read-only 2026-11-24); 10 migration files in the repo, the newest two (`20261123120000` / `20261123120001`) not yet applied hosted; schema `v1+v2-applied` (pre-B-04 code still serving) | — | `ACTIVE_HEALTHY`, Free, ap-southeast-1, spend cap on. |

**Netlify credits at RC-3 (verified 2026-11-22 00:42 PKT):** 7 production
deploys / 105 credits, 107.2 consumed, **192.8/300 remaining**, Free plan
$0.00, no payment method, period Nov 15 – Dec 14, 2026. (The 15-credit
deduction posted after the release; the 0.1 difference from the expected
192.9 is compute-usage drift.)

## Previous known-good (fallback rollback targets)

| Service | Deploy | Commit | Notes |
|---|---|---|---|
| Netlify web | `6aff0d15` | `e79a952` | Published 2026-11-21; the RC-2 recovery deploy. Rollback target if `6b01eda0` fails verification. |
| Render API | `dep-dbtscvh42hec73ascn9g` | `5a32504` | Live 2026-11-17 03:14 UTC until the RC-2 recovery redeploy. Rollback target if `dep-dc0jj5m1egvs7385fp1g` fails. Note: this is the pre-F1-fix code — rolling back to it reintroduces the approval-bypass holes fixed by PR #4. Roll back to it only on founder instruction, with the hosted financial-action hold in force and the demo closed until re-verified. |

## How to verify the live deploys (weekly, or after any incident)

1. Netlify dashboard → Deploys: published deploy must be
   `6b01eda00da4112d6b93b5c8` ("Published main @23d622d").
2. Render dashboard → Deploys: live deploy must be
   `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`.
3. `curl https://payablefix.onrender.com/health` → `ok` / `up` /
   `v1+v2-applied` / `llm_provider: none` / `erp_adapter: mock`.
   (Production value today; the candidate returns the latest migration
   filename instead — B-04, see `MONITORING.md` §2 item 2.)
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
