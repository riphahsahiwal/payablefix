# Phase 3 report — AP Invoice Exception Agent (2026-11-15)

## In plain English

Phase 3 closed every pilot blocker that could be closed without
you. The web login now signs in through Supabase Auth. The deploy
blueprint no longer carries the setting that silently switched off
all the hosted safety checks. The app now writes proper logs with
request IDs and no secrets in them. The accessibility checks are
done — screen-reader structure, keyboard order, 200% zoom and the
narrowest phone width — and they caught four real layout defects,
all fixed. The full check suite is green: 232 API tests, 45 web
tests, 32 browser tests, the production build, and the evaluation
gates on clean data.

Two things are still yours, and only yours. First, the hosted
Supabase project does not exist yet — creating it needs your
account, and the validation script that checks it is written and
waiting. Second, ten small decisions are listed in the approval
checklist, each with options, cost (all $0) and a recommendation.
Nothing is deployed, nothing is paid for, no real data or real ERP
connection exists anywhere.

One honest failure stands: the OCR check on scanned documents
fails its reason gate again (same three false alarms as Phase 2),
so OCR stays switched off in the pilot. Scanned invoices will go
to manual entry. That gate was not loosened.

## What was done (items 1–4, 6–8)

**1. Web login on Supabase Auth.** Sign-in and sign-out go through
`@supabase/supabase-js`. The session lives in a cookie, not in
localStorage, and is mirrored into the existing API token cookie.
15 new tests. Live verification against a real project is still
owed — it is item 5, and it needs your Supabase project.

**2. Deploy blueprint fixed.** `render.yaml` now sets `APP_ENV:
pilot`. The old value (`prod`) silently disabled every hosted
guard — a hosted run could have started on the stub login with the
public dev secret. The guard itself now also treats `prod` as a
hosted value, so the mistake cannot recur. 3 new tests. Security
finding G closed.

**3. Structured logging.** One JSON line per request on stdout,
with a request ID, and nothing sensitive in it: fields are
whitelisted, passwords and tokens are scrubbed, the free-text
decision reason and the uploaded filename are never logged. The
health check is not logged. 11 new tests. Security finding H
closed.

**4. Accessibility checks complete.** A screen-reader structure
audit (8 tests), Tab-order checks, 200% zoom and 320-pixel reflow
(4 tests): 13 out of 13 pass. Four real defects were found and
fixed — tables that pushed the page sideways, a main column that
refused to shrink, grid cells that could not narrow, and a file
hash that could not break. One remainder is yours: a real
NVDA/VoiceOver walkthrough, because no screen reader exists on
this machine.

**5. Hosted validation — blocked, script ready.** The script that
validates the deploy config, migrations and app-role setup against
a hosted Supabase project is written and tested as far as it can
be without a real project (`scripts/validate-hosted-supabase.sh`).
It will not run until you provide access.

**6. Final validation.** Lint clean. API 232 passed, 1 skipped.
Web 45 passed. Evaluation on clean data: all gates pass.
Evaluation on scans under Tesseract: no false auto-approvals,
overbilling recall 0.75, reason gate failed (see below).
Browser tests 32 passed. Production build clean. The road to
green is recorded honestly: the first full browser run failed 4
of 32 because the new tests re-uploaded files the older tests had
already uploaded (the app correctly refused them as duplicates);
the second run failed 1 of 32 on a flaky click that the browser
swallowed without error; the third run went 32 of 32.

**7. Documents updated.** Progress report, plan, security review
(findings G and H closed, plus a note on the session-cookie
trade-off), accessibility and observability reviews, pilot
preparation, deployment docs, project memory and house rules.

**8. Approval checklist.** `docs/founder-approval-checklist.md`
— ten decisions with options, cost and recommendations, and the
exact remaining actions in order.

## The exact remaining actions to launch the controlled pilot

**Yours, in order:**
1. Create the hosted Supabase project (free tier) in your account
   and share the connection details. This unblocks everything.
2. Name the pilot users (you + up to 2), their roles and approval
   limits.
3. Set the backup targets (daily backups already give at most a
   day's loss; adding the Supabase daily backup is a dashboard
   toggle).
4. Choose file storage (Supabase Storage bucket is recommended;
   the pilot host forgets local disk on restart).
5. Do the screen-reader walkthrough, or say to do it as the first
   pilot task.
6. Approve the deploy once the numbers above are accepted.

**Then the agent's, in order:**
1. Run the hosted validation script (checks, then applies the
   migrations without the auth stub, creates the app role, checks
   FORCE RLS and the login keys).
2. Verify the web Supabase login live against the real project.
3. Prepare the Render and Vercel values; you apply the blueprints
   in the dashboards.
4. Seed synthetic data on the hosted database; confirm the counts.
5. Create the pilot accounts; delete the demo accounts from the
   hosted database.
6. Run the pilot smoke test and the backup drill; report the
   result. The pilot opens only if the smoke test passes end to
   end.

**Not in this launch, by design:** no real supplier data, no real
ERP connection (mock adapter only), no LLM, no OCR on scans
(text-layer only), no paid resource, no public URL, no external
users.

## Numbers (all verified, logs in `_bootstrap-logs/`)

| Check | Result | Log |
|---|---|---|
| Lint (ruff + mypy + eslint + prettier) | exit 0 | `p3-lint-final.log` |
| API tests | 232 passed, 1 skipped | `p3-test-api-final.log` |
| Web tests | 45 passed | `p3-test-web-final.log` |
| Eval v1 (200 cases) | all gates pass | `p3-eval-final.log` |
| Eval RW, Tesseract (98 cases) | false auto-approval 0.0; overbilling recall 0.75; **reason gate FAILED** | `p3-eval-rw-final.log` |
| Browser E2E | 32 passed (1 setup + 31 browser) | `p3-e2e-final3.log` |
| Production build | exit 0 | `p3-build-final.log` |

## Known limits (not hidden)

- The Tesseract scan evaluation fails its reason gate (3 false
  positives, all in the safe direction). OCR is not
  production-ready; the pilot is text-layer-only.
- The Supabase session cookie is readable by page JavaScript
  (same exposure as the existing API token cookie). HttpOnly
  server-side cookies are the planned hardening, not done.
- The real screen-reader walkthrough and the live Supabase login
  check both wait on you.
- The hosted validation script's apply path is untested until a
  real project exists.

## Commits (local only, no push)

`4616a53` (item 1), `dc57a0b` (item 2), `815cede` (item 3),
`9ed35cc` (item 4), `5d9f577` (items 6–8). Working tree clean.
