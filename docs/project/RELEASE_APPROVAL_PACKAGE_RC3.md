# RC-3 Release Approval Package

**Status: READY FOR FOUNDER REVIEW — no merge, no deployment authorized yet.**
**Prepared:** 2026-11-21 ~23:15 PKT, on branch `docs/master-completion-report`.
**Candidate:** branch `release/rc-3`, head **`90ea8acf0e97a5730525596b313fbd4e5379708c`**,
tree **`78316c03435ee1f3596e6d9688a68fbd1fe0e468`**, base production `main` @ `804e36f`.
**Draft PR:** [#18](https://github.com/riphahsahiwal/payablefix/pull/18) — draft, head `90ea8ac`.
**Governing authorization:** founder decision 2026-11-21 20:45 PKT (RC-2 release
accepted; RC-3 preparation authorized — review PR #5/#12/#13, build an isolated
combined candidate, run complete verification, prepare this package, STOP for a
separate merge/deployment approval).

## 1. What RC-3 contains

Onto production `main` `804e36f` (the verified RC-2 recovery baseline), in the
approved security-first order:

| PR | Head | Content |
|----|------|---------|
| #5 `security/f2-headers` | `ea0015b` | F2: HTTP security headers + interim CSP + Secure cookie flag |
| #12 `fix/exception-total-flash` | `33cb7c6` | B1: exception detail shows the invoice total from the exception payload |
| #13 `fix/ci-coverage` | `8b9af84` | Coverage baseline + CI pip-audit job + CI E2E smoke job |

**Diff `804e36f...90ea8ac`: 18 files, +1,008/−44.** No migrations, no `.env` /
`render.yaml` / `netlify.toml` changes, no `apps/api` source changes at all
(`apps/api` tree identical to production: `df6ae44d...` on both sides).

**Shipped web code changes (a frontend deploy is necessary):**
`apps/web/next.config.ts` (headers), `apps/web/lib/api.ts` + `lib/supabase.ts`
(Secure cookie flag), `apps/web/app/(app)/exceptions/[id]/page.tsx` (B1 total).

## 2. Candidate construction

Merges, all from `804e36f`: PR #5 → `2a0f935` (clean); PR #12 → `d2bbfb8`
(clean); PR #13 → `ddeca1c` (**one conflict**, resolved — see §3). Then three
**candidate-only fix commits** (test/config only, no PR head modified):
`9002340`, `c8f0544`, `90ea8ac` (see §4). Candidate pushed to
`origin/release/rc-3`; draft PR #18 opened for CI evidence on the exact head.

## 3. The one merge conflict (resolved, both sides preserved)

`apps/web/e2e/global.setup.ts`. HEAD side (from PR #16, on main) runs
`bash scripts/db-start.sh` unconditionally plus a `check_test_env.py`
readiness check for `ap_invoice_dev`. PR #13 side guards `db-start.sh` behind
`CI_E2E !== '1'` but has no readiness check (its branch predates PR #16).
PR #13's `scripts/migrate-ci.py` + `ci.yml` show the CI E2E-smoke service DB
is `ap_invoice_test` only — no `ap_invoice_dev` database and no app role
exist in CI, so the readiness check would fail there. **Resolution:** both
local-only steps now sit inside the `CI_E2E !== '1'` guard (db-start first,
then the readiness check, with an explanatory comment). CI behavior is
identical to PR #13's green CI run 44390399428; local behavior is identical
to main. No conflict markers anywhere in the tree.

## 4. Two genuine defects found during verification — fixed on the candidate

**Defect 1 — F2 CSP breaks `next dev` and all E2E (HIGH, found by CI + local E2E).**
PR #5's interim CSP has `script-src 'self' 'unsafe-inline'` with no
`'unsafe-eval'`. Next.js dev serves webpack bundles with eval-based
sourcemaps, so in development the client JS throws a CSP error and never
executes: no hydration, sign-in does nothing. CI run 44921514500 on the
pre-fix head failed its E2E smoke job (all 4 specs: Dashboard heading never
appears); the local full E2E run failed **33/39** (only login-page-only SSR
tests passed). Reproduced with a Playwright probe against a live dev
server — exact page error: `Evaluating a string as JavaScript violates the
following Content Security Policy directive because 'unsafe-eval' is not an
allowed source of script`, URL stays on `/login`, Dashboard never appears.
The API itself was healthy and direct login worked throughout.
**Fix (`c8f0544`, `next.config.ts` only):** `'unsafe-eval'` is added to
`script-src` in development only (`NODE_ENV === 'development'`); production
keeps the strict policy (production builds do not use eval). The
security-headers unit test runs under `NODE_ENV=test`, so it still asserts
the production policy. Verified: CI run 44928032110 on `c8f0544` — all 5
jobs success, E2E smoke 9/9; local E2E run 2 — **38/39** (see Defect 2).

**Defect 2 — E2E login helper never retries on a real rate limit (found by local E2E run 2).**
The login page carries two `alert` nodes (the form error + an empty
aria-live region), so PR #13's helper (`e2e/helpers.ts`) with a bare
`getByRole('alert')` is ambiguous and `textContent()` throws a strict-mode
violation, swallowed as `''` — the 65s rate-limit retry never fired even
though the `Rate limit exceeded (5 per 60s)` alert was visible. Run 2
failed `login.spec.ts:19` (approver login = 6th attempt in the window: 3
setup + clerk + wrong-password + approver). **Fix (`90ea8ac`, test infra
only):** filter to the alert carrying the rate-limit text
(`getByRole('alert').filter({ hasText: 'Rate limit' })`).
**Verified:** `login.spec.ts` re-run 5/5; a forced-rate-limit proof run
(2 burned attempts + full spec) passed 5/5 with test 3 taking **1.5m** —
the 65s wait + retry fired and succeeded. Combined with run 2, the E2E
suite is effectively **39/39** on the candidate (38 in run 2 + the fixed
test verified in the re-runs).

**Candidate fix 0 (`9002340`, test only):** PR #5 added `cookieSecureSuffix`
to `lib/api.ts`; `auth.test.tsx` mocks `../lib/api` without that export, so
the import threw (unhandled rejection) and the Supabase sign-out fallback
test saw `signOut` called 3× instead of 2×. Mock now returns `""` like the
real function under jsdom (http:). Vitest went 128/129 → **129/129**.

## 5. Security review (PR #5 diff)

No HIGH-confidence findings. Headers: nosniff, DENY, Referrer-Policy,
Permissions-Policy, interim CSP (pins `object-src 'none'`, `base-uri`,
`frame-ancestors 'none'`; `connect-src` allows exactly self + the Render
API + `localhost:8000` + `*.supabase.co`). The interim CSP's
`'unsafe-inline'` limitation is honestly documented in-code with a
nonce-CSP follow-up (known, accepted in Phase 2). Cookie flag:
`cookieSecureSuffix()` returns `"; Secure"` only on `https:` (and `""`
server-side); set and delete paths carry the same attributes, so a Secure
cookie is actually cleared on sign-out. B1 is display-only (total sourced
from the exception payload with fallback to the invoice total); no
decision logic changed. The dev-only `'unsafe-eval'` exception (§4) does
not reach production.

## 6. Full verification evidence (candidate `90ea8ac`)

| Check | Result | Evidence |
|-------|--------|----------|
| API pytest | **315 passed / 2 skipped / 0 failed** (726s) | local run 1, log `api-rc3-run1.log` (apps/api unchanged since, so it stands for `90ea8ac`) |
| Web vitest | **129 passed / 129** (21 files) | local run 2 on `c8f0544` + CI Web job on `90ea8ac` |
| E2E (Playwright, as `ap_invoice_app`) | **38/39** full run 2 + **5/5** login re-run + **5/5** retry-proof run | logs `e2e-rc3-run2.log`, `e2e-rc3-login-rerun.log`, `e2e-rc3-retry-proof2.log`. **Closes gate M-4** (B1 at E2E level: the approve flow renders the exception detail with the total) |
| Ruff check | pass | local, `src` + `tests` |
| mypy (`src`) | pass, no issues in 42 files | local (CI scope) |
| ESLint / `tsc --noEmit` | pass | local + CI Web job on `90ea8ac` |
| Production web build | pass | local run 2 + CI Web job on `90ea8ac` |
| Secret scan (exact CI grep) | clean | local + CI Secret scan on `90ea8ac` |
| **CI on exact head `90ea8ac`** | **ALL 5 jobs success** | run **44930425865**: API, Web, Secret scan, pip-audit, E2E smoke (4 approve/reject + 5 login = 9/9) |
| Docker startup | **image unchanged** — `apps/api` tree identical to production `804e36f`; local proof on the candidate tree: `_ROOT = /app` in the Docker layout, fail-closed without `DATABASE_URL` (guard `ValidationError`, not `IndexError`) | See §7 limitation on the `docker-smoke` CI job |

## 7. Deployment sequence (proposed — needs founder approval)

1. **Merge** PR #5 → PR #12 → PR #13, each with a **merge commit** (not
   squash), in that order; then cherry-pick the three candidate fixes
   (`9002340`, `c8f0544`, `90ea8ac`) onto main. **Verify the final main
   tree equals the candidate tree `78316c03...` before any deployment.**
   (The PR #13 merge will hit the same `global.setup.ts` conflict — apply
   the §3 resolution.) Alternative: merge draft PR #18 itself; the
   tree-equality check is the same either way.
2. **Mandatory post-merge CI** on both workflows on the exact final main
   commit (PR-branch runs are not a substitute). STOP and do not deploy if
   either fails. (Note: `docker-smoke` does not trigger for this release —
   its path filter is `apps/api/**`, and RC-3 has no `apps/api` changes.
   The production image is byte-identical to the one proven by
   `docker-smoke` run 44875341913 at `804e36f`, and the local Docker-layout
   proof in §6 covers `_ROOT` on the candidate tree. This is a limitation
   of the path filter for web-only releases, not a skipped check.)
3. **Render: NO backend redeploy required.** There are no `apps/api`
   changes, so a redeploy would serve the identical image. The merged main
   commit still advances; the live deploy stays
   `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. If the founder prefers a
   redeploy anyway for commit hygiene, say so — it is a no-op deploy of
   the same image.
4. **Netlify publish REQUIRED** (shipped web code: headers, cookie flag,
   B1). Publish the built main deploy via the dashboard **after** the
   backend verification (step 2). Auto-publishing is LOCKED — nothing
   publishes by itself. Cost: **15 credits** (balance 208/300 → 193
   remaining; verified 2026-11-21 20:53 PKT; Free plan $0.00, no payment
   method).
5. **Read-only hosted smoke** after the publish (RELEASE_CHECKLIST §7:
   health fields, login/protected routes, approver PKR 500,000 + clerk,
   approval dialog closed WITHOUT submitting, SoD on E2E-1002, CORS, and
   the new security headers live on `/login`). NO live approval/rejection/
   upload/ERP posting/guard probe. **Financial-action hold stays in force.**
6. **Rollback targets:** Netlify republish `6aff0d15` @ `e79a952`
   (current published deploy); Render stays on
   `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (unchanged by this release).

**Costs:** $0 + 15 Netlify credits. No Supabase/secret/env/schema changes.
No migrations. No hosted financial actions.

## 8. Remaining risks and open items

- **M-4 CLOSED by this candidate** (B1 verified at E2E level, §6) — pending
  founder acceptance of this package.
- **Docker gate procedure:** `docker-smoke` cannot run on a web-only
  release (path filter); the gate stays mandatory by release procedure and
  this package cites the image-identity evidence instead of a run ID.
  Making it a blocking required check still needs branch protection
  (unavailable on a free private repo; founder declined a GitHub upgrade
  in the 2026-11-21 release approval).
- **CI e2e-smoke flakiness note:** the smoke job's login specs share the
  5/60s login rate limit with the setup logins; the helper retry (§4) is
  the mitigation, now proven to fire. A slow CI runner can still stretch
  the smoke run (65s wait) — that is expected, not a failure.
- **Environment incident #10 (2026-11-21 ~21:32 PKT, during verification):**
  another VM replacement wiped PostgreSQL binaries + the `postgres` user
  and `/tmp`. Recovered per the documented path, with two new gotchas
  recorded in `~/AGENTS.md`: the apt install creates its own `postgres`
  user (uid 999 — recreate as uid 103/gid 105 first) and
  `/var/run/postgresql` is left owned by 999:993 (re-chown it, else the
  cluster fails on its lock file). Per the founder's 2026-11-20 ruling,
  this is environmental instability, not an application defect. No
  verification result was lost: the API suite had already finished
  (315/2/0) and the E2E run 1 failure it interrupted was re-run cleanly
  after recovery.
- **Unchanged from RC-2:** financial-action hold in force (INV-2026-207
  stays open and undecided — the live guard probe was declined by the
  founder 2026-11-19 and is not re-asked); synthetic data only; two pilot
  users only; hosted backup/restore still deferred; hosted OCR still
  disabled; monitoring schedule unchanged (manual dispatch is the fallback;
  no guaranteed six-hour interval).

## 9. Founder decision requested

Approve (or amend) for the **exact candidate `90ea8ac`** (tree
`78316c03...`):

1. Merge PR #5, then PR #12, then PR #13 (merge commits), plus the three
   candidate fixes, with the final main tree verified equal to the
   candidate tree.
2. Mandatory post-merge CI on the exact final main commit (STOP if it fails).
3. No Render backend redeploy (image unchanged) — or say if you want one anyway.
4. Netlify publish of the built main deploy via the dashboard (15 credits),
   then read-only hosted smoke. Hold stays in force.

**Nothing is merged, deployed, or published until you approve it naming
this candidate.**

## 10. Release outcome — RELEASED 2026-11-22 (founder approval 00:09 PKT)

**Founder approval (2026-11-22 00:09 PKT):** conditional approval of RC-3 at
`90ea8ac`, with the merge method changed from the package §7 option 1
(merge #5/#12/#13 + cherry-picks) to **merging the verified combined
PR #18 once**. All 19 numbered requirements executed; no requirement
failed, no STOP triggered.

**Pre-merge (all passed):**
1. PR #18 head exactly `90ea8ac`, main exactly `804e36f` (verified live).
2. CI run 44930425865 on the exact candidate: all 5 jobs success.
3. E2E reconciled: run 1 (pre-fix) 6/39 — CSP defect; run 2 (post-CSP-fix)
   38/39 — the 1 failure was the login-helper defect; login re-run 5/5;
   forced-rate-limit proof 5/5 with the retry demonstrably firing
   (test 3 took 1.5m); CI E2E smoke 9/9 on the exact head. Every failure
   traced to a defect fixed on the candidate and re-verified. No
   unresolved substantive failure.
4. Production CSP excludes `unsafe-eval`: code gates it to development
   only (`next.config.ts`), and a production-mode server built from the
   candidate served `script-src 'self' 'unsafe-inline'` with no
   `unsafe-eval`. `connect-src` covers the Render API
   (`https://payablefix.onrender.com`) and Supabase Auth
   (`https://*.supabase.co`) — production auth and API requests
   compatible. Live production check after publish confirms the same
   header (see below).
5. Secure cookies: `cookieSecureSuffix()` returns `"; Secure"` only on
   `https:`; set and delete paths carry identical attributes (sign-out
   clears the Secure cookie); Supabase session cookies use the same
   suffix. Live Secure-flag inspection was NOT possible in the
   controlled browser (DevTools unavailable) — see Limitations.
6. Backend unchanged: `apps/api` tree `df6ae44d…` identical on `804e36f`
   and `90ea8ac`. No Render redeploy (live deploy unchanged:
   `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`).
7. Netlify locked (verified 00:12 PKT: "Auto Publishing Locked",
   published `6aff0d15` @ `e79a952`, 207.9/300 credits, Free $0.00,
   no payment method).

**Merge:** PR #18 marked ready-for-review, merged with a merge commit
**`23d622dcf420fc082e3dcc7e449a59366febf4d6`** (parents `804e36f` +
`90ea8ac`, merged 2026-11-21T19:14:37Z / 00:14:37 PKT). **Merged main
tree `78316c03435ee1f3596e6d9688a68fbd1fe0e468` == candidate tree —
EXACT MATCH.**

**Post-merge CI on `23d622d`: CI run 44939877740 completed SUCCESS,
all 5 jobs success** (Secret scan, API, Web, E2E smoke, pip-audit).
`docker-smoke` did not run: its push trigger is `branches: [main]`
with `paths: apps/api/**` — this merge touches no `apps/api/**`
files, so no run was created. The image is unchanged (same
`apps/api` tree as production, proven by docker-smoke run
44875341913 at `804e36f`). No Render redeploy performed.

**Netlify publish:** production deploy **`6b01eda00da4112d6b93b5c8`**
(main @ `23d622d`, built 00:14 PKT, 58s) published via the dashboard
~00:19 PKT; Deploys list shows "Published main @23d622d",
"Published & locked deploy". Deploy Preview #18 and docs deploys
untouched. **Credits: the 15-credit deduction had NOT posted on the
billing page by 00:27 PKT** (207.9/300 still shown; dashboard notes
consumption may take a few minutes to reflect). Expected once it
posts: 7 production deploys / 105 credits, 107.1 consumed,
192.9/300 remaining. **$0 charged** (Free plan, no payment method).

**Production verification (read-only, approver session, 00:27–00:29 PKT):**
- Live `/login` headers: all five security headers present; CSP
  `script-src 'self' 'unsafe-inline'` — **no `unsafe-eval`**;
  `connect-src` includes the Render API and Supabase.
- Sign-in works (approver, PKR 500,000.00, "Restricted demo");
  dashboard: 24 invoices, 9 open exceptions (Exception 8, Matched 12,
  Posted 3, Rejected 1).
- INV-2026-207 still listed Open, Currency mismatch.
- B1: exception detail Decision section shows "Invoice total
  PKR 11,800.00 · Your approval limit is PKR 500,000.00" — matches
  the invoice total (INV-2026-204). No Approve/Reject clicked,
  nothing typed.
- Sign-out works; signed-out `/invoices` redirects to `/login`.
- Render `/health` ok / db up / v1+v2-applied.
- **DB SELECT-only (before and after): 24 invoices, 15 exceptions
  (9 open), 6 approvals, 2 memberships, 81 audit events;
  INV-2026-207 `exception`/`open` — identical. Zero state change.**
- No approval, rejection, upload, or ERP posting submitted.

**Limitations (honest):** (a) The 15-credit deduction had not yet
appeared on the billing page at 00:27 PKT — expected 192.9/300
once it posts; re-check on the next billing view. (b) Browser
console errors and the Secure cookie flag could not be directly
inspected — the controlled browser cannot open DevTools; no visible
page errors on any page visited, sign-out demonstrably cleared the
session (protected redirect after sign-out), and the Secure-suffix
code path is verified on both set and delete. (c) `docker-smoke`
did not run on this merge by trigger design (web-only change);
image identity is the evidence instead.

**Rollback:** Netlify republish `6aff0d15` @ `e79a952`; Render
unchanged (`dep-dc0jj5m1egvs7385fp1g` @ `804e36f`). Hold still
ACTIVE; INV-2026-207 untouched. **Production now runs main
`23d622d` (frontend) + backend `804e36f`.**
