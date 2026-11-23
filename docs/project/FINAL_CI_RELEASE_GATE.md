# FINAL CI RELEASE GATE — Post-Merge GitHub Actions Gate

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION (§10 CI gate).
**Status:** PROCEDURE ONLY. No hosted CI run has been executed under this
gate yet, and none can be until a merge lands the workflows on `main`
(see §7, limitation L-01).
**Prepared:** 2026-11-23 ~15:00 PKT, §10 CI-gate worker (`preflight-ci`).
**Supersedes:** `docs/project/CI_GATE_24PCT.md` §6 and P8
(`docs/project/PHASE8_CI_COVERAGE_REPORT.md`) §8 for this release, where
they differ. Where this document and P8 §8 agree, this document is the
operative copy; the differences are listed in §9.

## 0. Baseline this gate is written against

| Ref | SHA / tree | Role |
|---|---|---|
| `main` | `23d622d` (tree `78316c03…`) | Current production base (RC-3 merge) |
| Final application candidate | `work/21pct-final-integrated` @ `ae0e757` (tree `a61139be…`) | Tree whose workflow files were inspected |
| Deliverables branch | `work/24pct-final-deliverables` @ `0e3322a` (tree `e7062b3f…`) | Branch this document lives on; its workflow files DIVERGE from `ae0e757` (see §1.3) |

All workflow facts below were read with `git show <ref>:.github/workflows/<file>`
from the three refs above — never assumed from the branch this document sits on.
No workflow file was edited in this workstream.

**Gate rule, in one sentence:** after the separately authorised merge lands,
every required job in §2 must conclude `success` on a run whose head SHA is
exactly the merge commit SHA, before any deployment of any kind; a failed,
cancelled, skipped, or missing required job stops the release, and the
application must never be deployed from an unverified tree.

## 1. What the final tree's workflows actually contain (verified)

### 1.1 `ci.yml` — workflow name `CI` (`ae0e757`, 5 jobs)

Triggers (`ae0e757:.github/workflows/ci.yml:12-24`):

- `push: branches: [main]` — no `paths` filter.
- `pull_request:` (all branches, no `paths` filter).
- `workflow_dispatch:` — present on the candidate, NOT on `main`
  (`main` has 0 `workflow_dispatch` matches in `ci.yml`).

`permissions: contents: read` (lines 9–10; added on the candidate).

| Job id | Job name (exact) | What it runs | Pass = |
|---|---|---|---|
| `api` | `API (ruff, mypy, pytest)` | `uv sync --frozen --extra dev --extra ocr`; `ruff check src tests`; `ruff format --check src tests`; `mypy src`; `pytest -q --cov=src --cov-report=term-missing --cov-report=xml` (Postgres 16 service); uploads `api-coverage` artifact (`apps/api/coverage.xml`, 7-day retention) | All steps exit 0; pytest 0 failures |
| `web` | `Web (lint, test, build)` | `pnpm install --frozen-lockfile`; `pnpm lint`; `pnpm test -- --coverage`; uploads `web-coverage` artifact (`apps/web/coverage/coverage-final.json`, 7-day retention); `pnpm build` | All steps exit 0; vitest 0 failures; production build succeeds |
| `secrets` | `Secret scan` | `grep -RInE` for high-confidence patterns only: private-key headers, `AKIA…`, `sk-live-…`, `ghp_…`, `xox[baprs]-…` (excludes `.git`, `node_modules`, `.venv`, `.next`, lockfiles) | No match (job exits 0) |
| `pip-audit` | `Dependency audit (pip-audit)` | `uv sync --frozen --extra dev --extra ocr`; `uv run --with pip-audit pip-audit` | No findings (any finding fails the job) |
| `e2e-smoke` | `E2E smoke (login, approve, reject)` | Postgres 16 service; `scripts/migrate-ci.py`; Playwright chromium: `e2e/exception-approve.spec.ts` + `e2e/reject.spec.ts`, then `e2e/login.spec.ts --project=chromium-nosetup` (split to stay inside the 5-logins/60s rate limit) | All three specs pass |

Coverage is **report-only** in CI (stage 1, P8 §9.5): no `--cov-fail-under`,
no gate script. The numbers never fail a job. Local reference values on the
final tree (Final 21% battery, logs `~/workspace/21pct-final-logs/final/`):
API coverage TOTAL `3352 / 307 / 90%` (log `22-api-coverage.log`, verified
directly); API suite `479 passed / 2 skipped / 0 failed` (log `06-api-full.log`);
web `145 passed / 145` (log `07-web-vitest.log`); web coverage app-only
`83.87%` / all-files `79.89%` (coordinator state, from the same battery).
No coverage floor is enforced by this gate — a floor needs the founder
decision drafted in P8 §9.5 (staged report-only → warn → block;
API <90% / web app-only <80%).

### 1.2 `docker-smoke.yml` — workflow name `Docker smoke` (`ae0e757`, 2 jobs)

Triggers (`ae0e757:.github/workflows/docker-smoke.yml:34-38`):

- `push: branches: [main]` — **no `paths` filter** (removed on the candidate).
- `pull_request:` — no `paths` filter.
- `workflow_dispatch:` — present on the candidate, NOT on `main`.

No `permissions:` block (contrast `ci.yml` lines 9–10 and `monitoring.yml`
lines 22–23; see discrepancy D-CI-07 — non-blocking, no permission is
needed by these jobs beyond the repo default).

| Job id | Job name (exact) | What it runs | Pass = |
|---|---|---|---|
| `docker-smoke` | `Docker build and start` | Builds the ACTUAL production image (`docker build -f apps/api/Dockerfile -t ap-invoice-api:ci .`; image tagged locally, never pushed); fail-closed check (no `DATABASE_URL` → container must exit non-zero WITH the `superuser` guard message, not just any non-zero exit); applies migrations to the CI Postgres service (`scripts/db-migrate.sh`); creates the restricted role (`scripts/db-create-app-role.sql`); starts the container as the app role; `/health` must return `"status":"ok"`, `"db":"up"`, and `schema_version` matching the filename pattern (see §1.4); container must connect as `ap_invoice_app` with `rolsuper = false` and `rolbypassrls = false` | All steps exit 0; container stays `running`; health assertions hold; role assertions hold |
| `render-blueprint` | `Render blueprint references check` | Greps `render.yaml` for `dockerfilePath: apps/api/Dockerfile`, `dockerContext: .`, `healthCheckPath: /health`, `plan: free`, `autoDeploy: false`; asserts `apps/api/Dockerfile` exists | All six checks pass |

What `render-blueprint` does NOT check (by design, stated in the file):
dashboard-applied values — live service name, env vars, the actual Render
deploy. Those stay manual pre-redeploy checks in the release sequence.
Service name is deliberately NOT asserted by the job.

### 1.3 Divergence: deliverables branch (`0e3322a`) vs final tree (`ae0e757`)

Do NOT use the deliverables branch's workflow files as the gate reference.
`git diff 0e3322a ae0e757 -- .github/workflows/`:

- `ci.yml` (+39/−3): `0e3322a` LACKS the `permissions: contents: read`
  block, the `Ruff format` (`ruff format --check`) step, and the coverage
  measurement + `api-coverage` / `web-coverage` artifact uploads. Its
  pytest is bare (`uv run pytest -q`) and its web test is bare
  (`pnpm test`). It DOES already have `workflow_dispatch`.
- `docker-smoke.yml` (+8/−1): `0e3322a` still has the OLD schema assertion
  (`grep -q 'v1+v2-applied'`, line 127) — it would FAIL on the final
  tree's healthy container. The ONLY workflow difference between the
  deliverables branch and the final tree here is the §1.4 fix.
- `monitoring.yml` (+4/−0): only the B-04 comment above the unchanged
  `v1+v2-applied` assertion (see §1.5).

`main` (`23d622d`) vs final tree (`ae0e757`) — `git diff 23d622d ae0e757`:

- `ci.yml` (+46/−3): `workflow_dispatch` + comment, `permissions`,
  `Ruff format`, coverage measurement + uploads (same items as above).
- `docker-smoke.yml` (+58/−9): `workflow_dispatch`, `paths` filters
  REMOVED from both triggers, the §1.4 schema-assertion fix, and the
  entire new `render-blueprint` job.
- `monitoring.yml` (+4/−0): B-04 comment only.

### 1.4 The schema-version assertion — VERIFIED CORRECT on the final tree

`ae0e757:.github/workflows/docker-smoke.yml:127-133`:

```yaml
          # B-04 (Candidate A): schema_version is the exact applied
          # migration filename (e.g. 20261115130001_....sql), not the
          # old v1+v2-applied heuristic. The B/main assertion MUST NOT
          # be used on any tree containing B-04: db-migrate.sh records
          # public.schema_migrations, so /health returns a filename
          # and the old grep fails the gate on a healthy container.
          echo "$body" | grep -Eq '"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"'
```

Verification, per ref (`docker-smoke.yml`):

| Ref | Assertion present |
|---|---|
| `main` `23d622d` | Old: line 117 `grep -q 'v1+v2-applied'` (bare value, no key name) |
| Candidate B `9b80d9f` | Old: line 127 `grep -q 'v1+v2-applied'` |
| Candidate A `d17a9c7` | Correct filename regex: line 140 (byte-identical to `ae0e757` line 133) |
| Combined `53c7d3b` | Old: line 127 `grep -q 'v1+v2-applied'` — the P0 defect (would fail on a healthy container) |
| Deliverables `0e3322a` | Old: line 127 `grep -q 'v1+v2-applied'` |
| **Final `ae0e757`** | **Correct filename regex: line 133** |

The regex is filename-agnostic: any `14-digit_*.sql` name matches. The
final tree's `/health` (B-04, `apps/api/src/ap_invoice/main.py:194-230`)
returns the latest filename from `public.schema_migrations`, falling back
to the heuristic only when the tracker table is absent. A later migration
(e.g. the P6 migration `20261123120000_decider_membership_lookup.sql`,
not in `ae0e757`) changes the VALUE the regex must match, not the regex —
it still passes. The local Docker evidence agrees: the Final 21% battery's
`docker-health.json` returns a filename, and the old assertion fails on
that same body while the new one passes (INT verification).

### 1.5 `monitoring.yml` — workflow name `Monitoring (6-hourly probe)` (NOT a gate)

Triggers (`ae0e757:.github/workflows/monitoring.yml:13-20`): `schedule`
cron `17 */6 * * *` (00:17/06:17/12:17/18:17 UTC) and `workflow_dispatch`.
No `push`, no `pull_request`. One job: `probe` / `Probe site and API`.

It probes PRODUCTION (`https://payablefix.netlify.app/`,
`https://payablefix.onrender.com/health`, bogus-login → 403 `FORBIDDEN`
"Password login is disabled"). It tests no commit and must never be waited
on before a deploy. **Known post-deploy event (expected, not a surprise):**
`monitoring.yml:64` still asserts `h['schema_version'] == 'v1+v2-applied'`.
The first scheduled probe after the B-04 deploy WILL fail on that line
because production `/health` will then return the migration filename.
The release must flip that assertion to the filename pattern as a
post-deploy commit (change item CI-CHANGE-03, §8) — do NOT flip it before
the deploy (it would fail probes against current production), and do NOT
"fix" it by reverting B-04.

### 1.6 Netlify preview triggers (repo config vs dashboard)

- There is no preview control in the repo: `apps/web/netlify.toml`
  (`ae0e757`) sets only build base/command/publish, the Next.js plugin,
  and `NODE_VERSION`. Preview behaviour is a Netlify dashboard / GitHub
  integration setting.
- Opening a PR against this repo builds a Netlify deploy preview — an
  unapproved side effect when the only goal is CI (stated in the
  `workflow_dispatch` comments in both `ci.yml` and `docker-smoke.yml`).
  That is why the candidate workflows carry `workflow_dispatch`: so a
  candidate can be CI-gated on its exact ref without opening a PR.
- A push to `main` triggers a Netlify production build unless the deploy
  lock is on. The merge commit message must NOT contain `[skip netlify]`
  (P8 §8.1): a squash would carry a marked commit into the squashed
  message, a fast-forward would put a marked commit on `main`, and
  either way Netlify skips that push's build and there is nothing to
  publish. Merge with a merge commit (`--no-ff`), never squash, never
  fast-forward.
- Netlify deploy-lock status is a founder-side pre-merge verification
  (P5): last VERIFIED observation 2026-11-21 ~01:41–01:43 PKT; it cannot
  be re-verified read-only here. The gate in §2 assumes the lock is
  verified locked before the merge; CI green is required before the
  lock is released or any deploy action is taken.

## 2. Required-jobs table (the gate)

Seven jobs, two workflows. Every one must conclude `success` with status
`completed`, on a run whose head SHA is exactly the merge commit SHA
(see §3 step 2). There are no optional jobs and no "green enough" state.

| # | Workflow (file) | Job id | Job name (exact, as GitHub shows it) | Pass criterion |
|---|---|---|---|---|
| 1 | CI (`ci.yml`) | `api` | `API (ruff, mypy, pytest)` | Ruff check + ruff format check + mypy + pytest all exit 0; pytest 0 failures. Coverage artifacts uploaded (report-only; record the numbers, do not gate on them). |
| 2 | CI (`ci.yml`) | `web` | `Web (lint, test, build)` | ESLint + vitest + `pnpm build` all exit 0; 0 test failures; production build succeeds. |
| 3 | CI (`ci.yml`) | `secrets` | `Secret scan` | No high-confidence secret pattern found (exit 0). |
| 4 | CI (`ci.yml`) | `pip-audit` | `Dependency audit (pip-audit)` | No known-vulnerable dependency found (exit 0). A finding fails the job — triage (upgrade, or record an accepted exception in docs), never ignore. |
| 5 | CI (`ci.yml`) | `e2e-smoke` | `E2E smoke (login, approve, reject)` | `exception-approve.spec.ts` + `reject.spec.ts` + `login.spec.ts` (chromium-nosetup) all pass against the CI Postgres service. |
| 6 | Docker smoke (`docker-smoke.yml`) | `docker-smoke` | `Docker build and start` | Real production image builds from `apps/api/Dockerfile`; fail-closed guard proven (no `DATABASE_URL` → non-zero exit WITH the `superuser` guard message); migrations apply; restricted `ap_invoice_app` role created; container starts on that role and stays `running`; `/health` returns `status: ok`, `db: up`, `schema_version` matching `"[0-9]{14}_[a-z0-9_]+\.sql"`; container's DB user is `ap_invoice_app` with `rolsuper = false`, `rolbypassrls = false`. |
| 7 | Docker smoke (`docker-smoke.yml`) | `render-blueprint` | `Render blueprint references check` | `render.yaml` references OK: `dockerfilePath: apps/api/Dockerfile`, `dockerContext: .`, `healthCheckPath: /health`, `plan: free`, `autoDeploy: false`; `apps/api/Dockerfile` exists. |

Explicitly NOT required by this gate (do not wait for them, do not count
them as a substitute for any row above):

- `Monitoring (6-hourly probe)` / job `Probe site and API` — schedule /
  dispatch only; probes production (§1.5).
- The full E2E suite (57 specs locally) — not in CI; CI runs only the
  three smoke specs. Full-E2E evidence for the merged tree is the local
  run on the identical tree (Gate G).
- Coverage thresholds — report-only in CI (§1.1).

## 3. Operator procedure (exact commands)

Run from a checkout of the repo with `gh` authenticated (verified working
2026-11-23: `gh auth status` → logged in as `riphahsahiwal`; the commands
below were proven against the known RC-3 CI run `44939877740`, whose jobs
API returns exactly the five CI job names in §2).

### Step 0 — Before the merge (preconditions)

- [ ] Founder approval names the exact commits being merged. A generic
  "ship it" does not authorise the release.
- [ ] `origin/main` is still `23d622d`. If main has moved, the
  merge-tree simulation must be re-done and the local battery's claim to
  the tree re-established before merging (P8 §8.1).
- [ ] Netlify deploy lock verified locked (founder-side; P5, last verified
  2026-11-21). `[skip netlify]` is NOT a substitute for the lock.
- [ ] Merge with a merge commit, never squash, never fast-forward, and a
  merge message that does NOT contain `[skip netlify]` (P8 §8.1, §1.6).

### Step 1 — Record the merge commit SHA

```bash
git fetch origin main
git rev-parse origin/main          # <MERGE_SHA> — record it in the release log
git rev-parse origin/main^{tree}   # must equal the approved candidate tree
                                   # (ae0e757 tree a61139be… for THIS release,
                                   # or the Wave-2 canonical tree if integration
                                   # changed it — see limitation L-06)
git log --format='%H %P' -1 origin/main
# must show exactly 2 parents: 23d622d… (main) and <candidate-head>…
```

If the tree differs from the approved candidate tree, STOP — the merge
introduced something never tested locally or in CI. Do not deploy.

### Step 2 — Find the two push-triggered runs on the merge SHA

The merge commit itself triggers both workflows (push to `main`, no path
filter on the final tree). Wait for the runs to appear, then confirm each
run's head SHA is the merge SHA — never accept a run on an earlier SHA, a
PR run, or a dispatch run as gate evidence.

```bash
gh run list --workflow ci.yml --branch main --limit 3
gh run list --workflow docker-smoke.yml --branch main --limit 3
gh run view <CI_RUN_ID> --json databaseId,headSha,headBranch,conclusion,status,workflowName,event,createdAt
gh run view <DOCKER_RUN_ID> --json databaseId,headSha,headBranch,conclusion,status,workflowName,event,createdAt
# require for BOTH runs: headSha == <MERGE_SHA>, headBranch == main,
# event == push, workflowName == "CI" / "Docker smoke"
```

If no run appears for the merge SHA, STOP. Do not assume it will appear,
do not deploy while waiting, and do not substitute a run from another SHA.
Investigate (workflow file on `main`, Actions tab, `gh run list --branch
main --limit 10`).

### Step 3 — Watch both runs to completion

```bash
gh run watch <CI_RUN_ID> --exit-status
gh run watch <DOCKER_RUN_ID> --exit-status
```

`--exit-status` exits non-zero if the run concludes anything other than
success. Do NOT deploy while a run is still in progress, and do NOT deploy
while waiting for a red or incomplete CI result.

### Step 4 — Verify every required job, by run record

```bash
gh api repos/riphahsahiwal/payablefix/actions/runs/<CI_RUN_ID>/jobs \
  --jq '.jobs[] | {name: .name, status: .status, conclusion: .conclusion}'
gh api repos/riphahsahiwal/payablefix/actions/runs/<DOCKER_RUN_ID>/jobs \
  --jq '.jobs[] | {name: .name, status: .status, conclusion: .conclusion}'
```

Require, for each of the seven jobs in §2: `status == "completed"` AND
`conclusion == "success"`. Any other conclusion — `failure`, `cancelled`,
`skipped` — fails the gate. A job that did not run at all (absent from the
list) fails the gate exactly as a red job does: a missing required job
stops the release. The check is by the GitHub run record, not by "CI
looked green" from memory.

### Step 5 — Record the evidence, then decide

Record in the release log (run URLs, run IDs, head SHA, per-job
conclusions, coverage artifact numbers if downloaded — artifacts expire
after 7 days, so download them promptly):

- All 7 jobs `success` on the merge SHA, tree equal → **GATE PASSES.**
  Proceed to the release sequence (Render first, then Netlify) per
  `docs/project/RELEASE_SEQUENCE_24PCT.md` — AFTER applying the
  corrections in §9 to that document's stale `v1+v2-applied` expectations
  (D-CI-01/D-CI-02). Then execute change item CI-CHANGE-03 (§8): the
  first scheduled monitoring probe after the B-04 deploy WILL fail until
  `monitoring.yml:64` is flipped to the filename pattern.
- Anything else → **NO-GO.** Do not deploy, do not "deploy and watch".
  Report the failing run URL + job log to the coordinator
  (`gh run view <RUN_ID> --log-failed`). The merge itself stays
  revertible (`git revert -m 1 <MERGE_SHA>`).

## 4. Stop conditions (any one stops the release)

1. Any required job concludes `failure`, `cancelled`, or `skipped`.
2. Any required job is missing from the run's job list (never ran).
3. No run exists for the merge SHA in either workflow.
4. A run's `headSha` is not the merge SHA, or its `event` is not `push`.
5. Either run is still in progress (`status != completed`).
6. The merge tree differs from the approved candidate tree (§3 step 1).
7. The Netlify deploy lock was not verified locked before the merge.
8. The merge commit message contains `[skip netlify]` or the merge was
   squash / fast-forward (the Netlify production build is then skipped
   and there is nothing to publish — the release sequence cannot proceed
   as written).

In every case: no deployment of any kind (Render, Netlify, or any other),
no workaround in production, no "deploy and watch".

## 5. What post-merge CI does NOT re-verify (state it, don't hide it)

- The **full** E2E suite (57 specs) is not in CI; only the three smoke
  specs run. Full-E2E evidence is the local run on the identical tree.
- CI runs the full API suite but **without a coverage floor** — a coverage
  regression is invisible to CI until the P8 §9.5 staged floors are
  adopted by founder decision.
- Local Docker evidence uses buildah (the VM cannot start Docker
  containers); hosted CI uses the real Docker daemon. That is a genuine
  difference in execution environment — post-merge CI is the first
  real-Docker run of this tree, which is precisely why the gate must pass
  before any deploy.
- `render.yaml` dashboard-applied values (service name, env vars, the
  actual Render deploy) are checked by no job, including
  `render-blueprint` — they stay manual pre-redeploy checks.
- Hosted migration application (D-9, unresolved): no CI job applies the
  candidate migrations to the hosted Supabase database. The hosted
  migration channel is still unspecified; the release sequence's hosted
  migration step is a separate, founder-gated procedure, not covered by
  this gate.
- The financial-action hold, pilot-user scope, and synthetic-data-only
  scope are policy, not CI — nothing in these workflows enforces them.

## 6. What cannot be expressed as a CI job today

- **Pre-merge candidate gating by dispatch:** the `workflow_dispatch`
  triggers on `ae0e757` are real workflow config, but they are NOT usable
  until a dispatch-enabled merge lands on `main` (limitation L-01). Until
  then, no hosted CI job exists for any candidate branch.
- **Enforced required status checks:** GitHub branch protection cannot be
  enabled for this private repo on the free plan (limitation L-02). No job
  can be made a merge-blocking required check; the gate is procedural.
- **Monitoring as a gate:** `monitoring.yml` has no `push`/`pull_request`
  trigger and probes production; it cannot be a merge gate by construction
  (limitation L-03). Its post-deploy assertion flip is a manual step.
- **Full E2E in CI:** the full 57-spec suite is deliberately not a CI job
  (runtime ~27 min locally); it stays a local/manual release gate.

## 7. Limitations (read before relying on this gate)

- **L-01 — No pre-merge hosted CI has run on the final candidate, and
  none can be obtained without a merge or a PR.** `workflow_dispatch`
  cannot gate the first merge that introduces it: GitHub requires the
  workflow to be in the DEFAULT branch, and `--ref` only picks which copy
  runs. Verified: `main`'s `ci.yml` and `docker-smoke.yml` have 0
  `workflow_dispatch` matches; `gh workflow run ci.yml --ref <candidate>`
  404s today. The route becomes available only AFTER a dispatch-enabled
  merge lands on `main`. All other pre-merge routes were re-checked and
  ruled out (P8 §7): opening a PR builds an unapproved Netlify deploy
  preview. Candidate CI evidence stays local-only. Do NOT create an
  unauthorised Netlify preview to obtain a CI run, and do NOT consume
  Netlify credits merely to obtain CI evidence.
- **L-02 — The gate is procedural, not GitHub-enforced.** Branch
  protection / required status checks cannot be configured for this
  private repo: `gh api .../branches/main/protection` returns HTTP 403,
  "Upgrade to GitHub Pro or make this repository public to enable this
  feature" (verified 2026-11-23). Nothing in GitHub blocks a merge or a
  deploy on red CI. A human must run §3 and stop the release on red.
- **L-03 — Monitoring is not a gate and will go red after the deploy.**
  See §1.5. The first scheduled probe after the B-04 deploy WILL fail on
  `schema_version` until CI-CHANGE-03 lands. Treat that red probe as the
  expected, scheduled follow-up — not as a release regression, and not as
  a reason to revert B-04.
- **L-04 — The old `paths` filter already skipped the gate once.**
  The latest `docker-smoke` run on `main` is `44875341913` (PR #17 merge,
  2026-11-21, success); the RC-3 merge push (`44939877740`, CI success,
  2026-11-21) has NO docker-smoke run — the old `paths` filter
  (`apps/api/**` + self) skipped it. For THIS release the filter does not
  bite (the merged tree touches `apps/api/**`), and after this release the
  merged file has NO path filter, so the limitation disappears for
  subsequent merges.
- **L-05 — Last-known CI state is RC-3-era.** Last CI run on `main`:
  `44939877740` (success, 2026-11-21, head `23d622d`). No CI run exists for
  any later tree. The gate's first real execution is the post-merge run
  itself.
- **L-06 — This gate is bound to tree `a61139be…` (`ae0e757`).** The
  preflight program's Wave-2 integration will produce a NEW canonical
  tree (merging P6 `bb61f56` + P7 `4b1d819` and any Gate A/B/C
  corrections). If that tree's workflow files differ from `ae0e757`'s in
  any way — triggers, jobs, assertions — this gate must be re-inspected
  and re-pointed at the new tree before the merge. Do not apply this
  document's SHAs to a different tree. (One reassurance: the filename
  regex in §1.4 is migration-agnostic, so the P6 migration changing the
  latest filename does not break the docker-smoke assertion.)

## 8. Proposed change items for the integration phase (DO NOT apply here)

No workflow file change is required to run this gate — all seven required
jobs exist on `ae0e757` as written. The items below are documentation /
follow-up corrections, recorded with exact file/line references for the
integration phase. None was applied in this workstream.

- **CI-CHANGE-01 (docs, blocking if followed literally):** correct the
  stale `v1+v2-applied` schema expectation in
  `docs/project/CI_GATE_24PCT.md:180` (docker-smoke pass criteria) and
  `docs/project/CI_GATE_24PCT.md:23` (workflow table: docker-smoke
  triggers + schema expectation; monitoring row), and in
  `docs/project/RELEASE_SEQUENCE_24PCT.md:193,197` (hosted `/health`
  check). Replace with the filename pattern
  `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"` (docker-smoke) and
  `re.match(r"[0-9]{14}_[a-z0-9_]+\.sql", h["schema_version"])`
  (release-sequence health check). Also add the missing
  `render-blueprint` job to the `CI_GATE_24PCT.md` §6.2 table. These
  files carry the stale text on BOTH `0e3322a` and `ae0e757`.
- **CI-CHANGE-02 (workflow comment, non-blocking):** update the stale
  comment in `ae0e757:.github/workflows/docker-smoke.yml`
  (render-blueprint step, lines 175–178): it claims "the blueprint says
  `ap-invoice-api`" and the live service is `payablefix`, but
  `render.yaml` on `ae0e757` already says `name: payablefix` (it said
  `ap-invoice-api` on `main`, `0e3322a`, and `9b80d9f`). The job itself
  does not assert the name and passes either way; only the comment
  misleads.
- **CI-CHANGE-03 (post-deploy commit, required):** after the B-04 deploy
  lands, flip `monitoring.yml:64`
  (`assert h['schema_version'] == 'v1+v2-applied'`) to the filename
  pattern. Must land AFTER the deploy, not before (pre-deploy it fails
  probes against current production). Until it lands, expect the
  scheduled probe to fail on that line (L-03).
- **CI-CHANGE-04 (workflow, non-blocking, optional):** add the missing
  `permissions: contents: read` block to `docker-smoke.yml` for parity
  with `ci.yml:9-10` and `monitoring.yml:22-23`. The `ci.yml` header
  comment claims both files lacked it and implies both were fixed; only
  `ci.yml` was. No permission is needed by the docker-smoke jobs beyond
  the repo default, so this is hygiene, not a gate fix.

## 9. Discrepancies found during inspection

- **D-CI-01:** `CI_GATE_24PCT.md:180` (on both `0e3322a` and `ae0e757`)
  requires docker-smoke to assert `schema_version: v1+v2-applied`. On the
  final tree that assertion FAILS on a healthy container. Following this
  document would falsely halt the release. See CI-CHANGE-01.
- **D-CI-02:** `RELEASE_SEQUENCE_24PCT.md:193,197` (both branches)
  requires hosted `/health` to return `schema_version: v1+v2-applied`
  and says any other value = stop. After a B-04 deploy the correct value
  IS a filename. Following it would falsely halt the release sequence.
  See CI-CHANGE-01.
- **D-CI-03:** `CI_GATE_24PCT.md:23` workflow table (both branches)
  describes docker-smoke as "`push` to `main` only; `pull_request`;
  **no** `workflow_dispatch`" with a `paths` filter list, and describes
  monitoring's `/health` expectation as `v1+v2-applied`. Both are stale
  against `ae0e757` (no paths filter, dispatch present; monitoring
  expectation changes at deploy). The table also omits the
  `render-blueprint` job entirely.
- **D-CI-04:** `docker-smoke.yml` render-blueprint comment (lines 175–178)
  is stale on
  `ae0e757` (claims the blueprint says `ap-invoice-api`; it says
  `payablefix`). See CI-CHANGE-02.
- **D-CI-05:** `monitoring.yml:64` on `ae0e757` keeps the old assertion
  deliberately (correct until deploy), but no release document other than
  P8 §8.5 records the flip as a required post-deploy step. This document
  records it as CI-CHANGE-03.
- **D-CI-06:** No docker-smoke run exists for the RC-3 merge push on
  `main` (L-04) — live evidence the old paths filter skipped the gate.
- **D-CI-07:** `docker-smoke.yml` on `ae0e757` has no `permissions:`
  block although the `ci.yml` header comment implies the gap was closed
  in both files. Non-blocking (CI-CHANGE-04).
- **D-CI-08:** The deliverables branch (`0e3322a`) workflow files are
  NOT the final tree's (§1.3). Any gate procedure written from the
  deliverables branch alone would use the wrong pytest/web-test commands
  (no format check, no coverage upload) and the wrong schema assertion
  (old value, guaranteed fail). This document is written from `ae0e757`.

## 10. Sources (all read, not assumed)

- `.github/workflows/ci.yml`, `docker-smoke.yml`, `monitoring.yml` on
  `ae0e757`, `23d622d`, `0e3322a`, `9b80d9f`, `d17a9c7`, `53c7d3b`
  (via `git show <ref>:<path>`); `render.yaml` and
  `apps/web/netlify.toml` on `ae0e757`; `apps/api/src/ap_invoice/main.py`
  (B-04 health, `ae0e757`); `docs/project/CI_GATE_24PCT.md` and
  `docs/project/RELEASE_SEQUENCE_24PCT.md` on `ae0e757` and `0e3322a`.
- `docs/project/PHASE8_CI_COVERAGE_REPORT.md` §7–§9 (P8 worktree
  `work/21pct-p8-ci` @ `f789ef2`) — dispatch correction, P0 docker-smoke
  finding, post-merge procedure §8 (this document builds on it).
- Live GitHub state (read-only, 2026-11-23): `gh run list` on `main`
  (last CI run `44939877740` success 2026-11-21; last docker-smoke run
  `44875341913` success 2026-11-21; last monitoring runs success);
  `gh api .../actions/runs/44939877740/jobs` (five CI job names match
  §2); `gh api .../branches/main/protection` → HTTP 403 (L-02).
- Final 21% local battery logs `~/workspace/21pct-final-logs/final/`:
  `06-api-full.log` (479/2/0), `07-web-vitest.log` (145/145),
  `22-api-coverage.log` (TOTAL 3352/307/90%), `21-docker-health.json`
  (filename `schema_version`).
- Preflight coordinator state `~/workspace/preflight-coordinator-state.md`
  and 21% coordinator state `~/workspace/21pct-coordinator-state.md`
  (P8 findings, dispatch limitation, coverage figures).

## 11. Open items for the coordinator

1. **Re-pointing trigger (L-06):** Wave-2 integration will produce a new
   canonical tree. The gate must be re-inspected against that tree's
   workflow files before the merge; this document's SHAs must not be
   carried over blindly.
2. **CI-CHANGE-01/02/03/04** (§8) are proposed, not applied. CI-CHANGE-01
   is release-blocking if the stale docs are followed literally.
3. **Netlify deploy-lock re-verification** is a founder-side pre-merge
   step (P5); this gate assumes it, it does not perform it.
4. **No execution-risk notice fired** during this workstream. No workflow
   file was edited, no merge, no deploy, no hosted change, no spend.
   One file added: this document, on branch `work/preflight-ci`.

---

## 12. Wave 4 addendum (FINALDOCS, 2026-11-24) — still procedure only

**Branch:** `work/fr40-finaldocs`. This section is the only Wave 4
change to this gate. §§0–11 are the `work/preflight-ci` record,
unchanged.

- **Hosted CI has still NEVER run on any candidate tree** — not on
  `60e6e4e`, not on `4d21cad`, not on any other tree in this program.
  No CI run is claimed here, and none was run in Wave 4 (no
  authorization exists for a merge or a PR, and a PR would create an
  unapproved Netlify preview). **Do not report CI as green.**
- **Branch protection is still a procedural substitute, not a gate:**
  GitHub returns 403 when setting required checks on this free
  private repo, so required checks are unenforceable — the
  post-merge CI gate in §2 is an operator procedure (watch the two
  push-triggered runs on the merge SHA; all 7 jobs
  success+completed), not an enforced block. The operator must check
  it by hand; nothing stops a merge on a red run except the operator.
- **The gate procedure itself is unchanged and still applies:** after
  the separately authorized merge lands, all 7 required jobs (CI 5 +
  docker-smoke 2) must conclude success+completed on the merge SHA
  before ANY deploy. Any failure or tree mismatch = NO-GO: stop,
  report, do not deploy. The gate does NOT re-verify the full 57-spec
  E2E suite (CI runs only the approve/reject/login smoke specs) or
  `render.yaml` dashboard values; local Docker evidence uses buildah
  while hosted CI uses the real Docker daemon — post-merge CI is the
  first real-Docker run of the tree, which is precisely why it must
  pass before any deploy.
- **Re-pointing trigger (§11 item 1) fires again:** this gate was
  written against `ae0e757`'s workflow files. Before the merge, the
  operator must re-inspect the gate against the MERGED tree's
  workflow files (`60e6e4e` for Path R) — do not carry the SHAs in
  §§0–1 over blindly. The 7-job shape is the same on `60e6e4e`
  (verified in the Gate G record: CI 5 + docker-smoke 2), but the
  file-level assertions (§1.4 schema-version regex) must be checked
  against the merged tree, where the post-deploy value is
  `20261123120001…` (G-01), not `v1+v2-applied`.
- **CI-CHANGE-01/02/03/04 (§8) remain proposed, not applied.**
  CI-CHANGE-01 is release-blocking if the stale docs are followed
  literally.
- **No execution-risk notice fired in this Wave 4 docs workstream
  on the CI gate file.** (One notice fired in this workstream on
  the baseline-verification exec — see `FINAL_EXECUTION_LEDGER.md`
  Wave 4 incident and
  `~/workspace/fr40-final-logs/finaldocs/01-baseline-verification.log`
  §5; it did not touch this file.)
