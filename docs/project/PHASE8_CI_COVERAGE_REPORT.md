# Phase 8 — CI & Coverage Report (Final 21% Program)

**Workstream:** Phase 8, testing and CI engineering.
**Branch:** `work/21pct-p8-ci` (from `work/24pct-final-deliverables` @ `aea7a3f`).
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/21pct-p8`.
**Candidate measured:** Candidate A `work/24pct-c11e-po-normalization` @ `d17a9c7`
(tree `76ff91b1…`). Candidate B `work/24pct-docs-integration` @ `9b80d9f`
(tree `88fb973a…`). Combined tree `c18a1ff6…` (= commit `53c7d3b` on
`work/24pct-final-combined`).
**Main:** `23d622d` (verified unchanged on origin at time of writing).
**Status: DRAFT report — nothing here has been merged, deployed, or run on a
hosted runner. No PR was created for this work. No workflow file was edited.**

## 0. Headline findings (read first)

1. **The verified combined tree `c18a1ff6…` will FAIL post-merge docker-smoke
   as resolved.** Its `docker-smoke.yml` asserts the pre-B-04 health value
   (`'v1+v2-applied'`) while its `/health` code (Candidate A, B-04) returns
   the exact migration filename. The A+B merge conflict on
   `docker-smoke.yml` was resolved in favour of B's assertion. The fix is a
   one-hunk resolution (A's assertion + B's triggers/render-blueprint job),
   verified in §5.3. **The combined tree must be re-resolved and
   re-measured before any merge; the §8 gate requires the corrected file.**
2. **The 24% CI gate's `workflow_dispatch` route cannot gate the first merge
   that introduces it.** GitHub requires the workflow file to exist on the
   default branch before a `workflow_dispatch` can be triggered at all
   (docs: "To trigger the `workflow_dispatch` event, your workflow must be
   in the default branch"). `CI_GATE_24PCT.md` §4/§5 assumed
   `gh workflow run ci.yml --ref <branch>` would work from the candidate
   branch alone; it will 404 until the trigger lands on `main`. The dispatch
   route becomes available only for candidates AFTER the first
   dispatch-enabled merge. Correction recorded in §7.1.
3. **Candidate B's two draft workflow files are safe to merge as-is ON B
   alone** (verdicts §5.1/§5.2), with two conditions that belong to the
   combined tree, not to B: the docker-smoke health assertion must be A's
   (finding 1), and the combined `monitoring.yml` must restore A's B-04
   comment (finding 4). No fix branch was created from `9b80d9f`: a branch
   from B carrying A's assertion would be wrong on B alone (B's `/health`
   still returns `v1+v2-applied`), so the fix lives in the combined-tree
   resolution, specified exactly in §5.3.
4. **The combined `monitoring.yml` lost A's B-04 comment.** It still asserts
   `schema_version == 'v1+v2-applied'` with no note that the assertion must
   flip when B-04 deploys. The first scheduled probe after a B-04 deploy
   will fail until the assertion is updated to the filename pattern. Not a
   merge gate (monitoring probes production, it does not test a commit), but
   a known post-deploy red probe unless the release sequence flips it.
5. **Coverage re-measured on `d17a9c7`** — API 463 passed / 2 skipped /
   0 failed, **91.0%** statements (3,037/3,338); web 145/145 vitest,
   **79.9%** statements all-files / **84.3%** app-only. Five HIGH
   uncovered branches, all in the idempotent-replay and
   approval-validity posting paths (§9.3). No blocking floor is
   introduced; the staged floor proposal and founder decision text are
   in §9.4–§9.5.
6. **No safe pre-merge hosted-CI route exists for the exact candidate**
   (§7). The post-merge gate in §8 is therefore HARD: no deploy of any kind
   until it passes on the merged tree.

## 1. Workflow inventory

Every file in `.github/workflows/` was read in full on `origin/main`
(`23d622d`), on Candidate A (`d17a9c7`), on Candidate B (`9b80d9f`), and on
the combined tree (`53c7d3b`, tree `c18a1ff6…`). Copies of all nine
(main/A/B) files are in `~/workspace/21pct-final-logs/p8/` as
`<ref>-<workflow>.yml`. All files YAML-parse cleanly
(`python3 -c 'import yaml; yaml.safe_load(...)'`; note `on:` parses as
boolean `True` under YAML 1.1 — GitHub parses it correctly, this is not a
defect).

### 1.1 `ci.yml` ("CI")

| Ref | Push | PR | `workflow_dispatch` | Jobs |
|---|---|---|---|---|
| main `23d622d` | `main` only | yes (any branch, no path filter) | **no** | api, web, secrets, pip-audit, e2e-smoke |
| A `d17a9c7` | `main` only | yes | **no** | same 5 + `Ruff format` step added to `api` (C-10) |
| B `9b80d9f` | `main` only | yes | **yes** (draft, comment only) | same 5 as main (no `Ruff format`) |
| combined `53c7d3b` | `main` only | yes | **yes** | same 5 + `Ruff format` (A's step kept) |

Jobs (identical on all refs except the noted `Ruff format` step):
- `api`: `uv sync --frozen --extra dev --extra ocr`, ruff check, mypy `src`,
  full pytest (`uv run pytest -q`). Postgres 16 service, synthetic
  `postgres:postgres` credentials, DB `ap_invoice_test`.
- `web`: pnpm 9 / Node 22, `pnpm install --frozen-lockfile`, `pnpm lint`,
  `pnpm test` (vitest), `pnpm build`.
- `secrets`: grep for private-key / `AKIA` / `sk-live-` / `ghp_` /
  `xox[baprs]-` patterns (high-confidence only; demo passwords and
  lockfiles excluded).
- `pip-audit`: `uv run --with pip-audit pip-audit`; any finding fails.
- `e2e-smoke`: migrate CI DB (`scripts/migrate-ci.py`), Playwright
  `exception-approve` + `reject` specs, then `login` spec under
  `chromium-nosetup` (split to stay under the 5-logins/60s rate limit).
  Full E2E suite is NOT in CI by design (local release gate).

**Gaps:** no coverage reporting of any kind (no `--cov`, no codecov step —
see §9.4); no `workflow_dispatch` on main/A (see §7.1 correction: adding it
does not by itself create a pre-merge route); no SHA-pinning of actions
(repo allows all actions, `sha_pinning_required: false` — see §6);
`pull_request` has no branch filter, so a PR from any branch triggers the
full suite (intended) — and, per §7, also triggers a Netlify deploy preview
(unapproved side effect).

### 1.2 `docker-smoke.yml` ("Docker smoke")

| Ref | Push | PR | `workflow_dispatch` | Path filter | Jobs |
|---|---|---|---|---|---|
| main | `main` only | yes | **no** | BOTH triggers: `apps/api/**`, `.github/workflows/docker-smoke.yml` | docker-smoke |
| A | `main` only | yes | **no** | BOTH triggers widened: + `supabase/migrations/**`, `scripts/db-migrate.sh`, `scripts/db-create-app-role.sql`, `apps/api/pyproject.toml`, `apps/api/uv.lock` | docker-smoke (health assert = B-04 filename regex) |
| B | `main` only | yes | **yes** (draft) | **none** (filter removed) | docker-smoke (health assert = old `v1+v2-applied`) + `render-blueprint` |
| combined | `main` only | yes | **yes** | **none** | docker-smoke (health assert = old `v1+v2-applied` — **WRONG, see §5.3**) + `render-blueprint` |

Job `docker-smoke` (same on all refs except the health assertion):
builds the real production image (`apps/api/Dockerfile`, tagged locally,
never pushed); asserts fail-closed with no `DATABASE_URL` (superuser-guard
message, not just exit code); applies migrations (`db-migrate.sh`,
`AP_INVOICE_DBS=ap_invoice_test`); creates the restricted `ap_invoice_app`
role from `scripts/db-create-app-role.sql` with a synthetic CI-only password
(`docker-smoke-ci-only-password`); starts the container on that role;
asserts `/health` `status: ok`, `db: up`, and the schema_version assertion;
asserts the container's DB user is `ap_invoice_app` with
`rolsuper = false`, `rolbypassrls = false`. Uses the CI Postgres service;
no production secret, no hosted write, no deploy.

Job `render-blueprint` (B and combined only): greps `render.yaml` for
`dockerfilePath: apps/api/Dockerfile`, `dockerContext: .`,
`healthCheckPath: /health`, `plan: free`, `autoDeploy: false`, and checks
`apps/api/Dockerfile` exists. Deliberately does NOT assert the service name
(live service is `payablefix`, blueprint says `ap-invoice-api` — a
dashboard fact, not a repo error). Verified in §5.2: all five greps pass
against B's `render.yaml`; a tampered copy (`healthCheckPath: /nope`) is
correctly rejected.

**Gaps:** on main/A the path filter can silently skip the gate for merges
whose files fall outside the list (A widened it once already; the next file
the image build reads that nobody lists skips it again). B removes the
filter — the correct fix, carried into the combined tree. `render.yaml`
dashboard-applied values (service name, env vars, the actual Render
deploy) are checked by no job and stay manual pre-redeploy checks.
Branch pushes run nothing (push trigger is `main` only).

### 1.3 `monitoring.yml` ("Monitoring (6-hourly probe)")

Identical on main, A, B, and combined except A's B-04 comment (see §0.4):
`schedule` cron `17 */6 * * *` (00:17/06:17/12:17/18:17 UTC) +
`workflow_dispatch`; `permissions: contents: read`; concurrency group
`monitoring-probe`, `cancel-in-progress: false`; NO checkout step. One job
`probe`: curls Netlify `/` + `/login` (tagline present), Render `/health`
(`status ok`, `db up`, `schema_version v1+v2-applied`, `llm_provider none`,
`erp_adapter mock`), and a bogus login that must return 403 `FORBIDDEN`
"Password login is disabled". Read-only, no secret, no DB write.
**Not a merge gate** — it probes the live deployment; it does not test a
commit. See §0.4 for the B-04 post-deploy failure it will produce unless
the assertion is flipped at deploy time.

## 2. Candidate B draft-file review — method

Both files were read line by line on `9b80d9f` and diffed against main
(`git diff 23d622d 9b80d9f -- .github/workflows/`) and against A
(`git diff d17a9c7 9b80d9f -- .github/workflows/`). Every `uses:`, every
secret/permission reference, every network or deploy step was checked
against the main/A versions. The new `render-blueprint` job's exact
commands were executed locally against B's `render.yaml` (pass) and
against a tampered copy (correctly rejected). YAML validity was checked
by parse (§1). Third-party actions, permissions, and token scope are
assessed in §6. Verdict scale: **safe to merge as-is** / **safe with
specified changes** / **must not merge**.

## 3. Candidate A workflow changes (reference)

For completeness — A is the candidate measured in §9, and its workflow
diff vs main matters to the §5 verdicts:

- `ci.yml`: one step added to the `api` job — `Ruff format`
  (`uv run ruff format --check src tests`, C-10). No trigger change; no
  `workflow_dispatch`.
- `docker-smoke.yml`: path filter widened on both triggers
  (+ `supabase/migrations/**`, `scripts/db-migrate.sh`,
  `scripts/db-create-app-role.sql`, `apps/api/pyproject.toml`,
  `apps/api/uv.lock`); health assertion changed to the B-04 filename
  regex (`grep -Eq '"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"'`).
  No trigger change; no `workflow_dispatch`.
- `monitoring.yml`: B-04 comment added above the `schema_version`
  assertion (keep the old value until the B-04 deploy lands, then
  update it to the filename pattern). Assertion itself unchanged.

## 4. Combined-tree workflow state (reference)

The combined tree `53c7d3b` (tree `c18a1ff6…`) carries, in
`.github/workflows/`: `ci.yml` = B's dispatch trigger + A's `Ruff
format` step (both kept); `docker-smoke.yml` = B's triggers (no path
filter, `workflow_dispatch`) + B's `render-blueprint` job + **B's old
`v1+v2-applied` health assertion** (A's assertion dropped in the
conflict resolution — the §5.3 defect); `monitoring.yml` = B/main's
version (old assertion, no B-04 comment — the §5.5 loss). The A+B
merge conflicted on `docker-smoke.yml` (and five non-workflow files);
the combined tree is a hand resolution, not a clean merge.

## 5. Candidate B draft-file verdicts (line-level evidence)

### 5.1 `ci.yml` — SAFE TO MERGE AS-IS (on B)

The entire diff vs main is the addition of a bare `workflow_dispatch:`
trigger (lines 10–16 of the B file) plus a 7-line comment explaining the
no-PR purpose. Evidence:

- All five jobs are byte-identical to main's: `git diff 23d622d 9b80d9f --
  .github/workflows/ci.yml` shows no change outside the `on:` block
  (7 insertions, 0 deletions in job bodies).
- No new step, no new action, no secret reference, no permission change,
  no deploy/publish step, no network destination added. The jobs run the
  same tests/builds with the same synthetic CI values
  (`postgres:postgres`, `ap_invoice_test`).
- `workflow_dispatch` with no `inputs:` adds no parameterised behaviour:
  a dispatch runs exactly the jobs in the file at the dispatched ref.
- The only interaction with the Netlify-preview problem is the intended
  one: dispatch avoids opening a PR. The trigger itself creates nothing.
- One asymmetry to carry into the combined tree (not a defect in B):
  B's `ci.yml` does NOT contain A's `Ruff format` step (A added it, B was
  cut from main). The combined tree `53c7d3b` correctly keeps A's step
  (line 57). If any future re-resolution drops it, formatting enforcement
  silently leaves CI.

**Verdict: safe to merge as-is.** No changes required.

### 5.2 `docker-smoke.yml` — SAFE TO MERGE AS-IS (on B alone)

Diff vs main (50 insertions, 6 deletions): (a) both `paths:` filters
removed; (b) `workflow_dispatch:` added; (c) new `render-blueprint` job
(lines 155–181); (d) header comment rewritten to explain (a) and (b).
Line-level evidence:

- The `docker-smoke` job body is byte-identical to main's except the
  header comment: no credential, password, command, image tag, or
  assertion changed. In particular the synthetic password
  `docker-smoke-ci-only-password`, the `docker build`/`docker run`
  commands, the fail-closed guard, the migration/role steps, and the
  `v1+v2-applied` health assertion are all unchanged — correct ON B,
  because B's `/health` still returns `v1+v2-applied` (B contains no B-04
  code change). The assertion is only wrong in combination with A (§5.3).
- Removing the `paths` filter can only ADD runs (every PR and every push
  to main now runs the gate, ~1.5 min of free runner time per run; last
  two runs took 1m41s and 1m20s). It cannot skip a run that would have
  happened, and it cannot deploy or publish anything: the image is tagged
  locally and never pushed, the DB is the CI service, nothing leaves the
  runner except the test result.
- `workflow_dispatch` (no inputs) adds a manual trigger for exactly these
  jobs at the dispatched ref. Same safety argument as §5.1.
- `render-blueprint` job: two steps, `actions/checkout@v4` (same action
  and version as every other job) and a `run:` block of six `grep -q` /
  `test -f` read-only checks against the checked-out `render.yaml` plus
  one `echo`. No secret, no network call, no write to the repo, no
  deployment, no `GITHUB_TOKEN` use. Verified locally: all five greps pass
  against B's `render.yaml` (`dockerfilePath: apps/api/Dockerfile`,
  `dockerContext: .`, `healthCheckPath: /health`, `plan: free`,
  `autoDeploy: false` — all present at 4-space indentation, matching the
  `^    ` anchors), and a tampered copy (`healthCheckPath: /nope`) is
  correctly rejected. The job deliberately does not assert the service
  name (live `payablefix` vs blueprint `ap-invoice-api`); asserting it
  would fail every run and is documented as a dashboard fact.
- No `permissions:` block is added; the repo default is `read`
  (verified via API, §6), and neither job writes anything.

**Verdict: safe to merge as-is ON B.** The file must NOT be taken as the
combined-tree resolution without §5.3's one-hunk change.

### 5.3 The combined-tree defect — `docker-smoke.yml` resolution is WRONG (P0)

**What happened.** `git merge-tree --write-tree d17a9c7 9b80d9f` reports a
real conflict in `.github/workflows/docker-smoke.yml` (A changed the
health assertion and the path filter; B removed the path filter and added
a job). The combined tree `53c7d3b` resolved the conflict by taking B's
file shape (no path filter, `workflow_dispatch`, `render-blueprint`) with
B's health assertion (`grep -q 'v1+v2-applied'`, line 127 of the combined
file) — and dropping A's assertion.

**Why it fails.** The combined tree contains A's B-04 code:
`apps/api/src/ap_invoice/main.py` (combined) returns
`schema_version = row["latest"]` — the exact filename from
`public.schema_migrations` — whenever the tracker table has rows.
`docker-smoke` runs `db-migrate.sh` BEFORE the health check, and
`db-migrate.sh` creates `public.schema_migrations` and records every
applied file; the last migration is
`20261115130001_fix_auth_uid_empty_claims.sql`. So on the combined tree
`/health` returns
`"schema_version":"20261115130001_fix_auth_uid_empty_claims.sql"`, and
the combined file's `grep -q 'v1+v2-applied'` finds no match → the
`Health endpoint must report db up` step fails → **docker-smoke fails on
a healthy container**. Proven by simulation (§5.4): the B-04 body is
correctly rejected by the old assertion and correctly accepted by A's
assertion.

**Required resolution (exact).** In the combined tree's
`docker-smoke.yml`, replace the single line

```
          echo "$body" | grep -q 'v1+v2-applied'
```

with A's assertion (byte-identical to A's line 140, plus an explanatory
comment):

```
          # B-04 (Candidate A): schema_version is the exact applied
          # migration filename (e.g. 20261115130001_....sql), not the
          # old v1+v2-applied heuristic. The B/main assertion MUST NOT
          # be used on any tree containing B-04: db-migrate.sh records
          # public.schema_migrations, so /health returns a filename
          # and the old grep fails the gate on a healthy container.
          echo "$body" | grep -Eq '"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"'
```

Everything else in the combined file stays as resolved (B's triggers,
B's `render-blueprint` job, A's `Ruff format` in `ci.yml`).

**Why no fix branch was created from `9b80d9f`.** The brief authorises a
fix branch (`work/21pct-p8-workflows` from `9b80d9f`) only if a fix to a
workflow file is justified AND safe. On B alone there is nothing to fix:
B's assertion matches B's code, and replacing it with A's assertion on
the B branch would make B's own docker-smoke fail (B's `/health` returns
`v1+v2-applied`, which A's regex correctly rejects). The defect is in the
combined-tree resolution, not in B's file. A branch from `9b80d9f`
carrying A's assertion would be a wrong file on its own branch and could
only be applied as a conflict resolution anyway. The fix is therefore
specified here, exactly, for the INT/coordinator re-resolution of the
combined tree — with the verified corrected file as evidence (§5.4).
**The combined tree must be re-resolved (new tree hash) and re-measured
in Phase 14; the tree `c18a1ff6…` as it stands is NOT releasable.**

### 5.4 Verification of the corrected file

The corrected file was constructed as B's `docker-smoke.yml` + the §5.3
hunk and saved as `~/workspace/21pct-final-logs/p8/resolved-docker-smoke.yml`:

- YAML parses cleanly; `on` = push main + pull_request +
  `workflow_dispatch`; jobs = `docker-smoke`, `render-blueprint`.
- Its assertion line is byte-identical to A's line 140
  (`diff` of the two `grep -Eq` lines: identical).
- Executed against a simulated B-04 `/health` body
  (`{"status":"ok","db":"up","schema_version":"20261115130001_fix_auth_uid_empty_claims.sql",…}`):
  **passes**. The same body against the old assertion: **fails** (proves
  the combined tree as resolved would fail). A pre-B-04 body
  (`schema_version: v1+v2-applied`) against the new assertion: **correctly
  rejected** (the new assertion is not a vacuous pass).
- `diff` vs B: only the §5.3 hunk (1 line → 7 lines). `diff` vs A: only
  the trigger/comment block, the removed path filters, and the
  `render-blueprint` job — i.e. exactly B's changes plus the shared
  assertion.

### 5.5 `monitoring.yml` — no change in B; one combined-tree loss

B's `monitoring.yml` is byte-identical to main's (no diff). A's version
differs only by the B-04 comment above the `schema_version` assertion,
documenting that the probe keeps the old value UNTIL the B-04 deploy
lands, then must be updated to the filename pattern. The combined tree
took B's version (old assertion, no comment). The assertion itself is
correct until the B-04 deploy lands; after that deploy the first
scheduled probe fails until the assertion is flipped. §8.5 makes the
flip an explicit release-sequence step so the red probe is expected and
bounded rather than a surprise.

## 6. Security assessment of the draft workflow files

Checked on all three refs (main, A, B) and the combined tree by grepping
every workflow file for `pull_request_target`, `secrets.`,
`GITHUB_TOKEN`, `permissions:`, `uses:`, and remote-code execution
(`curl … | bash`):

- **No `pull_request_target`** anywhere. PR runs use the PR's own code
  with the default read-only token; there is no privileged-context
  execution of untrusted PR code.
- **No secret is referenced** in any workflow file (`secrets.*` appears
  zero times). The only credentials in CI are synthetic, in-file,
  CI-only values: Postgres service `postgres:postgres` and the docker
  app-role password `docker-smoke-ci-only-password`. Neither is a real
  credential; neither can reach production (the DB is the CI service,
  the image is never pushed, the container talks only to the CI DB).
- **Permissions:** only `monitoring.yml` declares `permissions:`
  (`contents: read`). `ci.yml` and `docker-smoke.yml` declare none and
  therefore use the repo default, verified read-only via API:
  `default_workflow_permissions: read`,
  `can_approve_pull_request_reviews: false`. Neither workflow writes to
  the repo, creates releases, or calls the API; the only write-adjacent
  step is `actions/upload-artifact@v4` (failure artifacts, `ci.yml`
  e2e-smoke job) which uploads files, not code or secrets.
  Recommendation (non-blocking, §9.4): add an explicit
  `permissions: contents: read` block to `ci.yml` and `docker-smoke.yml`
  so a future repo-default change cannot silently widen them.
- **Third-party actions:** `actions/checkout@v4`,
  `astral-sh/setup-uv@v5`, `pnpm/action-setup@v4`,
  `actions/setup-node@v4`, `actions/upload-artifact@v4` — the same set
  and versions on main, A, and B. B adds no new action and no new
  version. All are major-tag pinned, not SHA-pinned; the repo reports
  `allowed_actions: all`, `sha_pinning_required: false`. SHA-pinning is
  a hardening recommendation (§9.4), not a merge blocker: these are the
  same pins main has shipped with since RC-3.
- **No deploy/publish side effect** in either draft file: no Netlify,
  Render, Docker Hub, npm, PyPI, or release step; no `gh release`, no
  `git push`, no webhook. The `docker build` tags locally and the image
  is removed by the runner afterwards.
- **No exfiltration path:** no step uploads logs, coverage, or artifacts
  except the e2e-smoke failure artifacts (Playwright report +
  test-results, 7-day retention, pre-existing on main).
- **`workflow_dispatch` abuse surface:** anyone with Actions-write
  access can dispatch the test/build jobs on any ref. The jobs are
  read-only tests against synthetic data; the worst case is runner-minute
  consumption, not a write. Dispatch does not and cannot deploy.
- **Netlify preview:** the draft files neither create nor suppress a
  Netlify preview. The preview risk comes from opening a PR, not from
  these files (§7).

## 7. Safe pre-merge CI — the exact-candidate route (8.2)

### 7.1 Correction to `CI_GATE_24PCT.md`: `workflow_dispatch` does NOT work from a candidate branch alone

`CI_GATE_24PCT.md` §4/§5 recommended adding `workflow_dispatch` to
`ci.yml` and `docker-smoke.yml` so "a future candidate can be gated on
its exact branch ref with `gh workflow run <workflow> --ref <branch>`".
That recommendation is **half right and, as a pre-merge route for the
first such candidate, wrong.** GitHub's rule (docs, "Manually running a
workflow"):

> "To trigger the `workflow_dispatch` event, your workflow must be in
> the default branch."

Registration and execution are separate: the **default branch decides
whether the workflow can be dispatched at all**; the `--ref` you pass
decides **which copy of the file runs**. Consequences, verified against
the docs and the repo state:

- Today, `main` (`23d622d`) has NO `workflow_dispatch` in `ci.yml` or
  `docker-smoke.yml`. `gh workflow run ci.yml --ref
  work/24pct-docs-integration` (or any candidate ref) will return
  **404 — workflow not found on the default branch**, even though B's
  file at that ref declares the trigger. The 24% gate doc's route was
  never exercised (no dispatch was ever attempted — correctly, since
  there was nothing to dispatch).
- Once a `workflow_dispatch`-enabled `ci.yml`/`docker-smoke.yml` lands
  on `main`, the same command WILL work for any later candidate ref
  whose copy of the file also declares the trigger (if the ref's copy
  lacks it, the dispatch is refused with 422 "does not have a
  `workflow_dispatch` trigger in this branch").
- So the dispatch route gates the **second** dispatch-enabled release,
  not the first. The first release that introduces the trigger must still
  be gated post-merge (§8). The 24% doc's §6 post-merge gate remains the
  correct procedure for this release; its §5 recommendation should be
  re-worded to state the default-branch precondition (proposed wording
  in §7.4).

### 7.2 Route-by-route verdict for the exact candidate (`d17a9c7`, and the combined tree)

| Route | Works for the exact candidate? | Why |
|---|---|---|
| Push the candidate branch | No | `ci.yml`/`docker-smoke.yml` trigger on push to `main` only. A is pushed to origin (`d17a9c7`); no workflow ran for it, none ever will on push. |
| Open a PR (draft or not) | Technically yes — **not safe** | Would trigger CI (`pull_request`, no path filter on `ci.yml`; A touches `apps/api/**`, so `docker-smoke` would run too). But Netlify is linked to the repo and builds deploy previews from PRs/branches (evidence as in `CI_GATE_24PCT.md` §3: release checklist requires deploy previews Private; `[skip netlify]` convention exists because Netlify builds on pushes; deploy previews rendered during 2026-11-16/17 validation). A PR would create an unapproved Netlify preview build and consume build credits. Draft status does not suppress it (PR #14 is a draft and CI ran on it six times). **No PR was created.** |
| `gh workflow run` / `workflow_dispatch` | No | Neither `ci.yml` nor `docker-smoke.yml` on `main` declares it, and A declares it nowhere. B's files declare it but are not on `main` (§7.1). Nothing to dispatch. |
| Dispatch B's workflows against A's ref | No | The dispatch is refused unless the workflow is registered on `main` (§7.1); and the file at A's ref lacks the trigger (422 even if registered). |
| Re-run an old workflow run | No | Re-runs execute the old run's SHA, not `d17a9c7` / `c18a1ff6…`. |
| PR from a fork | No | Still a PR (same Netlify preview problem), plus unsanctioned fork setup. Not attempted. |
| Rely on `[skip netlify]` in a commit message | No | Unverified whether it suppresses a PR-triggered preview build; any later push to the PR branch without the marker would build a preview anyway. Not relied on. |
| Local battery on the exact tree | **Yes — this is the evidence** | Full local battery on `d17a9c7` (§9) and (to be re-run) on the re-resolved combined tree. Local ≠ hosted CI and must never be described as such. |

**Verdict: NO safe pre-merge hosted-CI route exists for the exact
candidate.** The candidate's CI evidence is local-only. Never claim CI
ran on this candidate.

### 7.3 What the dispatch route WILL give the next release (once merged)

After the §8 gate passes and a `workflow_dispatch`-enabled
`ci.yml`/`docker-smoke.yml` is on `main`, a future candidate branch can
be gated pre-merge with:

```
gh workflow run ci.yml --ref <candidate-branch>
gh workflow run docker-smoke.yml --ref <candidate-branch>
gh run list --workflow ci.yml --branch <candidate-branch> --limit 2
gh run list --workflow docker-smoke.yml --branch <candidate-branch> --limit 2
```

with no PR and no Netlify preview. Conditions: the candidate ref's copy
of each file must itself declare `workflow_dispatch` (else 422); the run
executes the candidate ref's copy of the file, so a candidate that edits
the workflow also edits what the dispatch runs (review the workflow diff
first, as in §5). This is a genuine improvement for the NEXT release,
not this one — and it is the reason B's draft files are worth merging
despite not helping this candidate.

### 7.4 Proposed correction to `CI_GATE_24PCT.md` §5 (for the coordinator)

Replace the §5 recommendation's premise with: "`workflow_dispatch`
can only be triggered once the workflow file containing it exists on
the default branch (`main`). It therefore cannot gate the release that
first introduces it; it gates subsequent candidates. The post-merge gate
(§6/§8 here) remains mandatory for the introducing release." No change
to the recommended file contents is needed — only to the claim about
when the route becomes available.

## 8. Post-merge CI gate procedure (HARD release gate)

**Gate: no deploy of any kind (Render, Netlify, or any other) until every
item below passes on the merged tree. If any item fails, stop, do not
deploy, do not work around it in production. The merge itself stays
revertible (`git revert -m 1 <merge-sha>`).**

This procedure supersedes `CI_GATE_24PCT.md` §6 for the Final 21%
release: the candidate SHAs, the tree hash, and the docker-smoke
expectation are updated (B-04), and the `workflow_dispatch` correction
(§7.1) and the combined-tree re-resolution (§5.3) are incorporated.
`CI_GATE_24PCT.md` §6.2's workflow table is otherwise unchanged.

### 8.1 Preconditions (before the merge)

- [ ] Founder approval names the exact commits being merged — Candidate A
  `d17a9c7`, Candidate B `9b80d9f`, and the re-resolved combined tree
  (new tree hash from the INT worker after applying §5.3; **NOT**
  `c18a1ff6…`, which is known to fail docker-smoke). A generic "ship it"
  does not authorise the release.
- [ ] `origin/main` is still `23d622d`. If main has moved, the
  merge-tree simulation must be re-done and the local battery's claim to
  the tree re-established before merging.
- [ ] The re-resolved combined tree has been re-measured locally in full
  (Phase 14): API suite + coverage, web suite + coverage, E2E, Docker
  gate via buildah, ruff/mypy, secret scan, pip-audit — on the NEW tree
  hash, with logs. The §9 numbers in this report are for `d17a9c7` only
  and do NOT transfer to the combined tree.
- [ ] Merge with a **merge commit, never squash, never fast-forward**:
  `git merge --no-ff <combined-branch>`, with a merge message that does
  **not** contain `[skip netlify]`. (A squash would carry a marked commit
  into the squashed message; a fast-forward would put a marked commit on
  main; either way Netlify skips that push's build and there is nothing
  to publish. See `docs/operations/RELEASE_CHECKLIST.md` §99–101.)
- [ ] Merge-tree simulation already run: `git merge-tree --write-tree
  origin/main <combined-head>` → the new tree hash, no conflicts. (For
  reference: main+A → `76ff91b1…`, main+B → `88fb973a…`, both clean;
  A+B → conflicts, hand-resolved as `53c7d3b`/`c18a1ff6…` — superseded
  by the §5.3 re-resolution.)

### 8.2 Workflows to check (exact runs)

After the merge commit lands on `main`, wait for the push-triggered runs
**on the merge commit SHA** (not on an earlier SHA, not on a PR run):

| Workflow | Run to check | Pass criteria |
|---|---|---|
| CI (`.github/workflows/ci.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow ci.yml --limit 3`, then `gh api repos/riphahsahiwal/payablefix/actions/runs/<id>/jobs` | **All 5 jobs `success`**: API (ruff, ruff format, mypy, pytest), Web (lint, test, build), Secret scan, Dependency audit (pip-audit), E2E smoke (approve/reject + login). Any other conclusion (`failure`, `cancelled`, `skipped`) fails the gate. |
| Docker smoke (`.github/workflows/docker-smoke.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow docker-smoke.yml --limit 3` | **Both jobs `success`**: `docker-smoke` (real production image built, fail-closed guard proven, container started as `ap_invoice_app`, `/health` `status: ok`, `db: up`, `schema_version` matching the filename pattern `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"` — **NOT** `v1+v2-applied`; see §5.3) and `render-blueprint` (all five `render.yaml` references OK). A Docker check that does not actually run the production image is insufficient — this one does, and the gate requires the run, not just the build. |
| Monitoring (`.github/workflows/monitoring.yml`) | — | **Not a gate.** Schedule/`workflow_dispatch` only; it probes the live deployment after release. Do not wait for it before deploying. See §8.5 for its expected post-deploy failure. |

**Who checks:** the coordinator (or the release operator named by the
founder) checks the two runs by run ID and job conclusion and records
the run URLs in the release log. The check is by the GitHub run record,
not by "CI looked green" from memory.

**Docker-smoke path-filter note (recorded limitation, now closed by B
for future merges):** on `main` today, `docker-smoke.yml` has a `paths`
filter (`apps/api/**` + self) on BOTH triggers, so a web-only merge
never runs it. For THIS release the filter does not bite: the merged
tree touches `apps/api/**`, so `docker-smoke` will run on the post-merge
push. After this release the merged file has NO path filter (B's change),
so the limitation disappears for subsequent merges. **What covers Docker
verification when a merge is web-only (before this release lands):**
nothing in hosted CI — the local Docker gate (buildah build + fail-closed
+ healthy start + app-role confirmation, on the exact tree) is the only
Docker evidence, and it must be recorded in the release log for any
web-only merge. After this release, docker-smoke runs on every push to
main regardless of paths, and the local gate becomes a supplement, not
the sole evidence.

### 8.3 Tree-equality check (the merge must not change a byte)

```
git rev-parse <merge-sha>^{tree}
# must equal the re-resolved combined tree hash (NOT c18a1ff6… — superseded, §5.3)
git log --format='%H %P' -1 <merge-sha>
# must show exactly 2 parents: 23d622d… (main) and <combined-head>… (candidate)
```

If the tree differs, the merge introduced something that was never
tested locally or in CI — stop and investigate; do not deploy. (If main
moved before the merge, re-run the `merge-tree` simulation first; the
equality target is then the new simulation's tree, and the local
battery's claim to the tree must be re-established.)

### 8.4 What post-merge CI does NOT re-verify (state it, don't hide it)

- The **full** E2E suite (57 specs locally in the 24% program) is not in
  CI; CI runs only the approve/reject/login smoke specs. Full-E2E
  evidence for the merged tree is the local run on the identical tree.
- The full API suite runs in CI (`uv run pytest -q`), but **without
  coverage** — CI asserts pass/fail only. Coverage is a local measurement
  (§9); a coverage regression is invisible to CI until §9.4's reporting
  is adopted.
- Local Docker evidence uses buildah (the VM cannot start Docker
  containers); hosted CI uses the real Docker daemon. That is a genuine
  difference in the Docker gate's execution environment — post-merge CI
  is the first real-Docker run of this tree, which is precisely why the
  gate must pass before any deploy.
- `render.yaml` dashboard-applied values (service name, env vars, the
  actual Render deploy) are checked by no job, including the new
  `render-blueprint` job — they stay manual pre-redeploy checks in the
  release sequence.

### 8.5 After the gate passes (deploy order and the known monitoring failure)

- **All green + tree equal →** proceed to the release sequence
  (`docs/project/RELEASE_SEQUENCE_24PCT.md` §5 onward: Render first,
  then Netlify).
- **Anything red or tree unequal →** NO-GO. Do not deploy, do not
  "deploy and watch". Report the failing run URL + job log to the
  coordinator.
- **Known post-deploy event (expected, not a surprise):** the first
  scheduled monitoring probe after the B-04 deploy WILL fail on
  `assert h['schema_version'] == 'v1+v2-applied'` because production
  `/health` will now return the migration filename. The release sequence
  must flip that assertion to the filename pattern
  (`re.match(r"[0-9]{14}_[a-z0-9_]+\.sql", h["schema_version"])`) as
  part of the deploy, or the probe must be acknowledged red until the
  flip lands. Do not "fix" this by reverting B-04.
- **After this release lands**, the `workflow_dispatch` route (§7.3)
  becomes available for the next candidate. Verify it once, on a
  no-op dispatch against a test branch if needed, before relying on it
  as a gate.


## 9. Coverage re-measurement on Candidate A `d17a9c7` (8.3)

Measured on the `24pct-c11e` worktree at exactly `d17a9c7` (with the
main checkout's `.env` symlinked in, per the AGENTS.md worktree lesson;
DB up via `scripts/db-start.sh`). API run under
`flock ~/workspace/21pct-test-lock`; vitest needs no lock. Logs in
`~/workspace/21pct-final-logs/p8/`.

### 9.1 API — 463 passed / 2 skipped / 0 failed; 91.0% statements

Command: `.venv/bin/python -m pytest -q --cov=src
--cov-report=term-missing --cov-report=json --cov-report=xml`
(30 min 28 s pytest time; 452 warnings, all pre-existing deprecation
noise — `PytestDeprecationWarning` on fixture loop scope — no failures.)

| Metric | This run (`d17a9c7`) | Brief-carried figure | Delta |
|---|---|---|---|
| Tests | 463 passed, 2 skipped, 0 failed | 463 / 2 / 0 (24% program) | identical counts |
| Statements | 3,338 | ~3,039 | +299 (Candidate A added code) |
| Covered | 3,037 (90.98%, displayed 91%) | ~89% | **+2 points** |
| Missing | 301 lines | — | — |
| Files | 42 | — | — |

100% files (security-relevant in bold): **`domain/audit.py`,
`services/audit_log.py`, `services/repo.py`**, `api/exceptions.py`,
`domain/money.py`, `domain/settings.py`, `extraction/schemas.py`,
`extraction/errors.py`, `extraction/image.py`, plus `__init__` files.
The audit chain, the money domain, and the tenant-scoped repo are fully
covered. Lowest files: `mcp_server/__main__.py` 0% (3 stmts, entry point
only), `integrations/erp.py` 70.0%, `mcp_server/server.py` 75.0%,
`supabase_auth.py` 76.7%, `extraction/ocr.py` 79.6%, `main.py` 82.0%,
`storage.py` 84.3%, `mcp_server/store.py` 86.8%.

### 9.2 Web — 145 passed / 0 failed; 79.9% statements all-files, 84.3% app-only

Command: `./node_modules/.bin/vitest run --coverage` (23 test files,
145 tests, exit 0).

| Metric | This run (`d17a9c7`) | Brief-carried figure | Delta |
|---|---|---|---|
| Tests | 145 passed (23 files) | 145/145 (24% program) | identical |
| Statements, all files | 79.89% (3,163/3,959) | ~80.7% | −0.8 pt (see note) |
| Statements, app-only* | **84.26%** (3,126/3,710) | ~80.7% | +3.6 pt |
| Branches | 74.13% all / 74.27% app-only | — | — |
| Functions | 65.91% all / 66.67% app-only | — | — |

\* App-only excludes `e2e/` helpers (0% by construction — Playwright
setup, not unit-testable code), `playwright.config.ts` (0%),
`app/layout.tsx` + `app/(app)/layout.tsx` (0% — Next.js wrappers never
imported by unit tests), `lib/types.ts` (0% — types only) and
`lib/query.tsx` (0%). The brief's ~80.7% basis is not recorded, so the
comparison is approximate: on the like-for-like app-only basis coverage
rose; the all-files figure is dragged down by files no unit test can
reach. Lowest app files: `master-data/page.tsx` 57.1%,
`invoices/page.tsx` 77.1%, `invoices/[id]/page.tsx` 79.0% (functions
only 28% — its correction/post handlers are exercised by E2E, not unit
tests), `lib/api.ts` 75.4%. Web unit coverage is not the enforcement
layer — the server enforces auth, SoD, and posting rules, and E2E
covers the UI flows — so web gaps are LOW severity except where noted
in §9.3.

### 9.3 Uncovered SECURITY-CRITICAL branches (by file/line, `d17a9c7`)

Severity scale: **HIGH** = a financial or access-control guarantee with
no executing test; **MEDIUM** = a fail-closed guard or defence-in-depth
layer untested while the primary layer is covered; **LOW** = defensive /
observability / fallback code, or covered by another gate (docker-smoke,
E2E). Line numbers are `d17a9c7` source lines.

**HIGH**

1. `services/erp_posting.py:436` — `post_invoice`, concurrent-post
   replay return: a second post with the same idempotency key after the
   first completed returns the posted draft (`"replayed": True`)
   instead of posting again. **Never executed.** The no-double-post
   guarantee at the service layer has no test.
2. `services/erp_posting.py:492` — `post_invoice`, replayed-result
   return (`if result.get("replayed"):` → return posted draft without
   a second audit event). **Never executed.**
3. `integrations/erp.py:160–162, 184–189, 211–215` — `post_draft`
   (mock ERP adapter), all three idempotent-replay branches: existing
   `posted` row replays its response; race-winner `posted` row replays;
   same in the second lookup. **Never executed.** Combined with (1)–(2),
   the entire replay path — the property that a retry or double-click
   cannot create a second posting — is untested at both layers.
4. `services/erp_posting.py:155` — `_verify_approval_still_valid`,
   `APPROVAL_NOT_FOUND`: posting an invoice whose status is `approved`
   but which has no approval row is refused (403). **Never executed.**
   (Primary status check — "only approved invoices can be posted",
   409 — IS covered; this is the inconsistent-state second layer.)
5. `services/erp_posting.py:176` — same function, `EXCEPTION_REJECTED`:
   posting an invoice with a rejected exception is refused (403).
   **Never executed.** Same note as (4).

**MEDIUM**

6. `services/exceptions.py:215` — `decide_exception`, role guard:
   `role not in ("approver", "admin")` → `DecisionError("FORBIDDEN")`.
   **Never executed.** The API layer's role check (`api/exceptions.py`,
   100% covered) is the primary enforcement and IS tested; this
   service-level second layer is not. (The adjacent terminal-invoice
   guard, INVOICE_TERMINAL 409, IS covered.)
7. `auth.py:103` — `decode_token`, Supabase-provider failure branch:
   `verify_supabase_token` raising `Unauthenticated` → 401. **Never
   executed.** All token tests run under the `stub` provider; the hosted
   provider's failure mode is untested through this function.
8. `supabase_auth.py:62–70, 88, 105, 113–117, 135–136` — the whole live
   JWKS path: `_fetch_jwks` (network fetch + unavailable/malformed
   raises), `_get_jwks` stale-cache fallback (88), `_key_for` refetch-on-
   rotation success (105), `_key_from_jwk` EC/RSA success + invalid-key
   raise (113–117), `verify_supabase_token` malformed-token raise
   (135–136). **Never executed.** Every branch fails closed by
   construction (all raise `Unauthenticated`), but no test proves it —
   a future change that failed open here would not be caught. File
   overall 76.7%, the lowest auth file. (Also 57: `_jwks_url` one-liner;
   121: `_unauthenticated` helper — LOW.)
9. `api/auth.py:138` — `login`, no-membership user → 403 FORBIDDEN
   ("User has no tenant membership."). **Never executed.** Valid
   credentials + zero memberships is an untested authz boundary.
   (75–76: login-failure audit exception handler — LOW, defensive.)
10. `api/deps.py:101–102` — `get_current_user`, malformed-claims
    except (`KeyError`/`ValueError` → 401); `127–128` — `get_context`,
    `X-Tenant-ID` not a UUID → 400; `74` — `_load_user` user-not-found
    raise. **Never executed.** Tenant-isolation input validation is
    test-thin at this layer (repo scoping, 100% covered, is the primary
    layer). `159` — `parse_pagination` limit bounds — LOW.
11. `services/invoices.py:705–707, 717–738` — `process_upload` upload-
    failure marking + `_mark_upload_failed` (sets RLS context, writes
    the failure audit row). The failure-path audit write is **never
    executed**. `608` — `FILE_TOO_LARGE` (10 MB limit) raise — **never
    executed** (DoS guard). `190–191, 1087–1088` — correction-amount
    `CorrectionError` paths — LOW-MEDIUM (money validation).
12. `mcp_server/store.py:102–104` — `_get_conn` real-connection path:
    `psycopg.connect` + `_set_rls_context(conn, MCP_SERVICE_USER_ID)`.
    **Never executed** (tests inject a connection). The MCP service
    user's RLS-context setting is untested. `72–74` —
    `_set_rls_context` body itself — same note. (199–216 are only the
    `ImportError` fallbacks of `_canonical_json`/`_chain_hash` — LOW;
    the primary hash path via `domain/audit.py` is 100% covered.)

**LOW**

13. `main.py:180–181` — `unhandled_handler`, the 500 envelope ("never
    leak a stack trace"). **Never executed.** Simple code; the
    no-stack-leak guarantee deserves one test.
14. `main.py:215–222, 235–246` — `health` B-04 fallback branches +
    `_schema_heuristic` entirely. **Never executed.** Health probe
    only; but note the old `v1+v2-applied` value is reachable only
    through this untested fallback — the value docker-smoke and
    monitoring assert in the pre-B-04 world.
15. `config.py:47` — `_find_project_root`, `return here.parent.parent`
    (Docker flat-layout branch). **Never executed in unit tests** —
    covered instead by the docker-smoke gate, which runs the real
    Docker layout. Acceptable; do not "fix" by unit test — the gate is
    the right cover.
16. `services/invoices.py:966–979` — `list_invoices` filter branches
    (status/vendor/date/query). LOW — listing filters, not security;
    tenant scoping lives in `repo.py` (100%).
17. `services/erp_posting.py:291, 327, 344–345, 387` —
    `record_posting_failure` early returns + audit-recording exception
    handler; `461–462` — 55P03 lock-timeout → 503. LOW-MEDIUM; the
    lock-timeout path is the contention behaviour, worth one test.
18. Web: `lib/auth.tsx:78–81` (`getMe()` failure → clearToken) and
    `134–142` (signOut fallback chain); `lib/api.ts` client wrappers
    for `postInvoiceToErp`/`rematchInvoice`/`decideException` paths.
    LOW — the browser is not a trust boundary; the server enforces,
    and E2E covers the flows. `invoices/[id]/page.tsx` functions 28%
    is the same story at page level.

**What is NOT a gap (stated so it is not re-raised):** `domain/audit.py`,
`services/audit_log.py`, `services/repo.py`, `api/exceptions.py`,
`domain/money.py` are 100%; `auth.py` 98.1% (one line); `config.py`
98.6% (one line); `api/auth.py` 94.4%; `services/exceptions.py` 95.3%.
The SoD guards that fired in the 24% program (uploader/last-editor
cannot post; uploader cannot decide) ARE executed — the missing lines
are the adjacent inconsistent-state and replay branches, not the guards
themselves.

### 9.4 Coverage floors — staged enforcement (recommendation, NOT a new gate)

**No blocking percentage is introduced by this workstream.** The floors
below are a recommendation for the founder register; stage 3 requires
the founder decision in §9.5. Nothing in CI enforces any of them today
(CI runs pytest/vitest with no coverage flags at all — verified in §1).

| Stage | Rule | When |
|---|---|---|
| 1 — report-only (now) | Every release report states API + web coverage from a full run on the exact candidate tree (same commands as §9.1/§9.2), with the §9.3-style security-branch list refreshed. No run is blocked by the numbers. | Immediate, no approval needed (reporting only). |
| 2 — warn | CI prints coverage and the release checklist flags a drop: API statements < 90%, web app-only statements < 80%, or any file in the security-critical set (auth, deps, erp_posting, exceptions service, audit, repo, supabase_auth) dropping vs the previous release. Warning only — the gate still passes on test results. | Next release, after the reporting changes below land. |
| 3 — block | API statements < 90% **or** web app-only statements < 80% **or** any HIGH item from §9.3 still open **fails the release gate**. Requires the founder decision in §9.5. | Only if the founder approves §9.5. |

Suggested floors (calibrated to the measured values, with headroom):
API statements **90%** (measured 91.0%); web app-only statements
**80%** (measured 84.3%); web functions — no floor (66.7% is dominated
by E2E-covered UI handlers; a function floor would block on the wrong
thing). Per-file floors are NOT recommended: `supabase_auth.py` at
76.7% and `integrations/erp.py` at 70.0% would fail any uniform
per-file bar today, and the right fix is the targeted tests in §9.3,
not a bar the tree cannot meet.

**Technically safe coverage-reporting improvements (PROPOSED, not
merged — each is a CI config change, and config changes are proposed,
not merged, per the brief):**

1. CI `api` job: `uv run pytest -q --cov=src
   --cov-report=term-missing --cov-report=xml` and upload
   `coverage.xml` as a build artifact (`actions/upload-artifact@v4`,
   7-day retention, same as the existing Playwright artifact). Cost:
   pytest wall time roughly doubles on the runner (30 min locally on
   1.5 shared CPUs; GitHub runners are faster, but budget for it).
   Report-only: no `--cov-fail-under`.
2. CI `web` job: `pnpm test -- --coverage` (vitest `--coverage` with
   the existing `@vitest/coverage-v8`) and upload the coverage JSON as
   an artifact. Report-only.
3. Add explicit `permissions: contents: read` to `ci.yml` and
   `docker-smoke.yml` (top level, as `monitoring.yml` already has), so
   a future repo-default change cannot silently widen them.
4. SHA-pin the five third-party actions (separate hardening item, not
   required for this release).

**Do NOT do:** `--cov-fail-under`, `fail_ci_if_error`, or any coverage
threshold in a workflow file without the §9.5 founder approval; do not
add coverage to `docker-smoke.yml` (it runs the container, not the
suite); do not exclude files from coverage to flatter the number
(`mcp_server/__main__.py` at 0% is honest and should stay visible).

### 9.5 Founder decision text (for the register — proposed, unnumbered)

> **Coverage floors as a release gate (Phase 8 proposal).** Approve
> staged coverage enforcement for PayableFix releases: Stage 1
> report-only immediately (coverage numbers published per release, no
> blocking); Stage 2 warn when API statements fall below 90%, web
> app-only statements below 80%, or any security-critical file drops
> vs the previous release; Stage 3 block the release gate on API
> statements < 90% or web app-only statements < 80%. Measured baseline
> on Candidate A `d17a9c7`: API 91.0% (3,037/3,338 stmts, 463 passed /
> 2 skipped / 0 failed), web 84.3% app-only (145/145 vitest). No
> blocking percentage is in force until this decision is approved;
> until then Stage 1 applies. Separately: approve or defer the
> targeted tests for the HIGH uncovered branches in Phase 8 §9.3
> (idempotent-replay paths, approval-not-found / rejected-exception
> posting guards) — these are the highest-value tests regardless of
> the floor decision.

## 10. Discrepancies, corrections, and open items

1. **Combined tree `c18a1ff6…` fails its own docker-smoke gate as
   resolved (§5.3).** The 24% program's "verified combined tree" is
   verified for content, not for CI-green-ness: its `docker-smoke.yml`
   asserts `v1+v2-applied` while its `/health` returns a migration
   filename. Re-resolution + re-measurement required (Phase 14).
2. **`CI_GATE_24PCT.md` §4/§5 `workflow_dispatch` premise is wrong
   (§7.1).** Dispatch requires the workflow on the default branch; it
   cannot gate the release that first introduces it. Proposed
   correction wording in §7.4.
3. **A+B do not merge cleanly.** `git merge-tree --write-tree d17a9c7
   9b80d9f` → conflicts in `docker-smoke.yml`, `API.md`,
   `DATABASE.md`, `SETUP.md`, `docs/adr/README.md`,
   `docs/operations/RELEASE_CHECKLIST.md`. The combined tree is a hand
   resolution; its workflow resolution is wrong (§5.3) and its
   monitoring resolution lost A's comment (§5.5). Both must be checked
   in the re-resolution, not assumed.
4. **Brief-carried coverage figures were approximate.** API ~89% /
   3,039 stmts vs measured 91.0% / 3,338 stmts; web ~80.7% vs measured
   79.89% all-files / 84.26% app-only. The API figure moved because
   Candidate A added ~299 statements; the web figure's basis is not
   recorded. All figures in §9 are fresh measurements, not carried
   numbers.
5. **Brief-carried CI facts verified (not trusted blindly):**
   branch pushes trigger no workflow — CONFIRMED (push trigger is
   `main` only in `ci.yml`/`docker-smoke.yml`; A is pushed and no run
   exists for it); PR creates a Netlify preview — CONFIRMED by the
   evidence cited in `CI_GATE_24PCT.md` §3 (not re-proven by creating
   one); GitHub Actions NOT billing-blocked — CONFIRMED (run
   `45000173314` success 2026-11-22, plus `44875341913`/`44813285251`
   docker-smoke successes, monitoring `45062408101` success);
   `docker-smoke.yml` path filter on both triggers — CONFIRMED on main
   and A, REMOVED on B/combined; `uv sync --extra dev --extra ocr` —
   CONFIRMED in all `ci.yml` copies; post-merge gate proposed in
   `CI_GATE_24PCT.md` — READ and superseded by §8 for this release.
6. **No `work/21pct-final-combined` branch on origin yet** at time of
   writing (INT worker building in parallel, expected tree `b365b73`
   with OCR). The final candidate needs coverage re-measurement in
   Phase 14; §9 numbers are for `d17a9c7` only and do not transfer.
7. **452 pytest warnings** (deprecation noise, fixture loop scope) —
   pre-existing, not introduced by this workstream, not failures.
8. **No execution-risk / system-security notice was received** during
   this workstream. No tool result carried such a notice; nothing was
   stopped under the execution-risk boundary.
9. **Files changed (this branch only):**
   `docs/project/PHASE8_CI_COVERAGE_REPORT.md` (this report).
   No workflow file was edited; no fix branch was created (reasons in
   §5.3); no code changed; no merge, deploy, PR, or hosted change.
   Evidence files (not committed — logs directory):
   `~/workspace/21pct-final-logs/p8/` — `<ref>-<workflow>.yml` copies
   (9 files), `resolved-docker-smoke.yml` (verified corrected file),
   `api-coverage-d17a9c7.log/.json/.xml`,
   `web-coverage-d17a9c7.log` + `web-coverage-d17a9c7/`.

## 11. Sources

- `.github/workflows/ci.yml`, `docker-smoke.yml`, `monitoring.yml` on
  `23d622d`, `d17a9c7`, `9b80d9f`, `53c7d3b` (full reads; diffs quoted in
  the working notes in `~/workspace/21pct-final-logs/p8/`).
- `git merge-tree --write-tree` simulations: main+A → `76ff91b1…`
  (== A's tree, clean); main+B → `88fb973a…` (== B's tree, clean); A+B →
  `58161d5c…` **with conflicts** in `docker-smoke.yml`, `API.md`,
  `DATABASE.md`, `SETUP.md`, `docs/adr/README.md`,
  `docs/operations/RELEASE_CHECKLIST.md` (the combined tree `53c7d3b` is a
  hand resolution, not a clean merge).
- `gh workflow list`, `gh run list` (CI run `45000173314` success
  2026-11-22T07:52:14Z, 3m13s; docker-smoke runs `44875341913` success
  2026-11-21 and `44813285251` success 2026-11-20; monitoring latest
  `45062408101` success 2026-11-22T19:43:56Z), `gh api
  repos/riphahsahiwal/payablefix/actions/permissions/workflow`
  (`default_workflow_permissions: read`), `git ls-remote origin`
  (main `23d622d`, A `d17a9c7`, B `9b80d9f`, combined `53c7d3b`; no
  `work/21pct-final-combined` on origin yet at time of writing).
- GitHub docs, "Manually running a workflow": "To trigger the
  `workflow_dispatch` event, your workflow must be in the default branch."
  (https://docs.github.com/en/enterprise-server@3.12/actions/managing-workflow-runs-and-deployments/managing-workflow-runs/manually-running-a-workflow)
- `docs/project/CI_GATE_24PCT.md` (§§1–8) and
  `docs/project/RELEASE_SEQUENCE_24PCT.md` (read before writing §8).
- Coverage logs: `~/workspace/21pct-final-logs/p8/api-coverage-d17a9c7.log`
  (+ `.json`/`.xml`), `web-coverage-d17a9c7.log` (+
  `web-coverage-d17a9c7/coverage-final.json`).
