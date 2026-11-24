# PayableFix — Health-Check Runbook

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @ `23d622d`, RC-3).
**Status:** 2026-11-22. **Supersedes figures in:** `docs/operations/OPERATIONS.md`,
`MONITORING.md`, `INCIDENT_RUNBOOK.md` (all dated 2026-11-18) where the live deploy
IDs, credit balances, or counts below differ — those documents remain the
detailed references; this runbook is the single current checklist to run.
**Rules:** read-only checks only. No financial action (no approval, rejection,
upload, or ERP posting) is ever performed as a health check. $0 budget.

## Live system (verified 2026-11-22, RC-3 release)

| Part | Where | Current known-good state |
|---|---|---|
| Web | https://payablefix.netlify.app | Netlify deploy `6b01eda00da4112d6b93b5c8` @ `23d622d`, published 2026-11-22 ~00:19 PKT |
| API | https://payablefix.onrender.com | Render deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (backend unchanged by RC-3) |
| API health | https://payablefix.onrender.com/health | `{"status":"ok","db":"up","schema_version":"v1+v2-applied","llm_provider":"none","erp_adapter":"mock"}` — production value today (pre-B-04 code); after the release deploy expect `20261123120002_auth_user_by_id_revoke_anon.sql` (post-hotfix correction — FR-40 added `02`; G-01 moved the value `00`→`01`) |
| Database/Auth/Storage | Supabase project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), ap-southeast-1, PostgreSQL 17.11 | `ACTIVE_HEALTHY`; Free, spend cap on |
| Repo | https://github.com/riphahsahiwal/payablefix (private) | `main` @ `23d622d`; post-merge CI run 44939877740, all 5 jobs success |
| Hosted data (read-only, 2026-11-22) | — | 24 invoices, 15 exceptions (9 open), 6 approvals, 2 memberships, 81 audit events; INV-2026-207 open/undecided |

Previous known-good deploys (kept as fallback targets — see
`KNOWN_GOOD_DEPLOYMENTS.md`): Netlify `6aff0d15` @ `e79a952`; Render
`dep-dbtscvh42hec73ascn9g` @ `5a32504`.

## Check 1 — Web serves (2 minutes)

1. `curl -s -o /dev/null -w "%{http_code}\n" https://payablefix.netlify.app/login`
   — expect `200`.
2. `curl -s https://payablefix.netlify.app/login | grep -i payablefix` — expect the
   wordmark/tagline present.
3. **Limitation (honest):** an HTTP 200 proves the site serves. It does **not**
   prove the protected-route redirect (`/invoices` → `/login` when signed out),
   which is client-side JavaScript. That needs a browser check — see Check 5.
4. **Failure:** anything other than 200 → SEV-2, `INCIDENT_RUNBOOK.md` §1.
   First confirm in the Netlify dashboard that the published deploy is still
   `6b01eda00da4112d6b93b5c8`; a different published deploy means something
   published that was not the approved release.

## Check 2 — API health, with cold-start retries (up to ~5 minutes)

The Render Free service sleeps after ~15 minutes idle; the first request can
take minutes to wake it. **One slow first response is a cold start, not an
outage.**

1. `curl -s --max-time 60 https://payablefix.onrender.com/health`
2. Expect HTTP 200 and `status: ok`, `db: up`, `schema_version` in the
   allowlist (`v1+v2-applied` while production runs pre-B-04 code;
   `20261123120002_auth_user_by_id_revoke_anon.sql` after the release
   deploy (post-hotfix correction — FR-40 added `02`; G-01 moved the value `00`→`01`)), `llm_provider: none`,
   `erp_adapter: mock`. (See `MONITORING.md` §2.)
3. If it times out or fails: wait 90 seconds and retry. **Bounded retries: at
   most 3 attempts, 90 seconds apart, 60-second timeout each.** Three
   consecutive failures = incident (SEV-2), not a cold start.
4. `schema_version` outside the allowlist in step 2 (including the
   superseded `20261123120000_decider_membership_lookup.sql`, which means
   the Gate B migration is missing) = migrations did not all apply —
   treat as an incident, not a warning. (Wave 4 correction, G-01.)
5. `llm_provider` anything other than `none`, or `erp_adapter` anything other
   than `mock`, means the service is running with the wrong environment —
   SEV-2, contain (pause the API) and tell the founder.
6. `db: down` / `status: degraded` = database problem — see Check 3 before
   acting; do not assume the API is at fault.

## Check 3 — Supabase project status (founder dashboard, 2 minutes)

1. Supabase dashboard → project `ap-invoice-pilot` → status must be
   `ACTIVE_HEALTHY`.
2. `/health` `db: up` **and** project `ACTIVE_HEALTHY` together confirm the
   database path. Either one alone is not enough.
3. Status not `ACTIVE_HEALTHY` (e.g. paused after 7 days without activity):
   SEV-2, `INCIDENT_RUNBOOK.md` §10. Recovery is a founder dashboard action
   (Resume). The 6-hourly monitoring probes generate database activity as a
   by-product, which normally keeps the 7-day clock reset — a pause therefore
   also means the probes have not been running; check the monitoring workflow
   too (see `MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`).
4. Never run a database modification as a health check. The monthly deeper
   check (`scripts/validate-hosted-supabase.sh --check-only`, founder-run,
   read-only) is separate from this runbook.

## Check 4 — Auth path answers correctly (1 minute)

The hosted API has password login disabled; sign-in goes through Supabase Auth.
The probe uses a **nonexistent email and a wrong password** and expects
**403 FORBIDDEN** with "Password login is disabled: sign in through Supabase
Auth."

1. `POST /api/v1/auth/login` with a nonexistent email / wrong password.
2. Expect 403 with that message. 403 = the auth path is answering **and** the
   disabled-password-login configuration is still intact.
3. 500, timeout, 401, or 200 for the bogus login = incident. 200 or 401 means
   the configuration drifted (password login re-enabled or auth path changed)
   — **SEV-1, pause the API immediately** (`INCIDENT_RUNBOOK.md` §3).
4. Never probe with a pilot user's real email or password, and never automate
   a successful login. The login rate limit is 5 attempts per 60 s per IP and
   per email; one bogus login per check is far below it.
5. **This probe writes no hosted audit event** (nonexistent email; P5,
   `docs/project/RELEASE_PROCEDURE_21PCT.md` §3.1). Its only hosted side
   effects are two ephemeral Render log lines. Do not look for it in
   `audit_events`.
6. Whether the two pilot users can sign in is **not** covered by this probe —
   only they (or the founder, with their cooperation) can test that, as part
   of the post-release smoke test.

## Check 5 — Browser smoke (after any web release, ~10 minutes)

Run the hosted smoke test (`docs/hosted-smoke-test.md` §B and §C):

1. Signed-out `/invoices` redirects to `/login` (the check HTTP cannot do).
2. Approver sign-in works; dashboard shows 24 invoices / 9 open exceptions.
3. Exception detail Decision section shows the invoice total and the
   PKR 500,000.00 approval limit (B1 fix, verified live in RC-3).
4. INV-2026-207 still listed Open, Currency mismatch.
5. Sign-out works.
6. **Do not click Approve/Reject, do not type in a decision dialog, do not
   upload, do not post.** The hosted financial-action hold is in force.
   Verify counts with SELECT-only queries before and after; they must be
   identical (24 / 15 / 9 open / 6 / 2 / 81).

## Check 6 — Audit chain (weekly, founder-run, ~5 minutes)

`scripts/verify-audit-chain.py` (read-only; needs the connected Supabase PAT
from the secure connector, never from the repo). Exit 0 = chain intact.
Last verified: 2026-11-18, PASS, 81 events. **Any failure is SEV-1**
(`INCIDENT_RUNBOOK.md` §5): pause the API, do not "repair" the chain by
editing audit rows — that destroys the evidence.

## Check 7 — Live deploys are still the known-good ones (weekly, 2 minutes)

- Netlify Deploys page: published deploy must be `6b01eda00da4112d6b93b5c8`.
- Render Deploys page: live deploy must be `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`.
- `gh run list --branch main --limit 5`: recent runs green (post-merge CI run
  44939877740, all 5 jobs success).
- Any other live deploy = something published that was not the approved
  release — SEV-2, runbook §8.

## What this runbook does not check

- RLS / tenant isolation live (CI integration tests + periodic founder-run
  `--check-only` validation only; a suspected isolation failure is SEV-1 —
  pause first, investigate second, never live-probe with pilot credentials).
- Private Storage exposure live (smoke-test file round-trip + negative check
  after any storage/API change only).
- Mock ERP posting live (never probed live — a posting is a financial action;
  idempotency is enforced in code and covered by tests; `/health` confirms
  `erp_adapter: mock` on every run).
- Log aggregation, error-rate alerting, or performance trending (none exists).
- Anything between the 6-hourly automated probes (see
  `MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`).

## Related documents

- `docs/operations/MONITORING.md` — the 11 monitored areas in detail.
- `docs/operations/INCIDENT_RUNBOOK.md` — severity levels and per-incident steps.
- `docs/operations/RECOVERY.md` — recovery capability: **NOT VERIFIED**; no
  hosted backup exists (founder-deferred).
- `docs/hosted-smoke-test.md` — the post-release smoke test.
- `KNOWN_GOOD_DEPLOYMENTS.md` (this folder) — the deploy register.
