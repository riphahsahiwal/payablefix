# CI Gate — 24% Program (§14)

**Workstream:** CI (CI/CD and release engineering). **Branch:**
`work/24pct-ci-gate` (from `docs/master-completion-report` @ `9f695c8`).
**Candidate under review:** `rc/27pct-code-candidate-a` @
`8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`, tree
`7936da8cc9a2e85a4aebe25d99fd0459cea87c46`. **Main:** `23d622d`
(verified unchanged on origin at time of writing). **Status: DRAFT
proposal — nothing here has been merged, deployed, or run on a
hosted runner. No PR was created for this work.**

## 1. Workflow trigger table (read from the files, main AND candidate)

Every file in `.github/workflows/` was read on `origin/main`
(`23d622d`) and on the candidate (`8dcb9a9`). `ci.yml` and
`monitoring.yml` are byte-identical between main and candidate.
`docker-smoke.yml` differs only by the candidate's path-filter
extension (see §4).

| Workflow | Triggers | Path filters | What it covers (jobs) |
|---|---|---|---|
| `ci.yml` ("CI") | `push` to `main` only; `pull_request` (any branch, no branch filter); **no** `workflow_dispatch` | none | `api`: ruff, mypy, full pytest (`uv sync --frozen --extra dev --extra ocr`, Postgres service). `web`: pnpm lint, vitest, `pnpm build`. `secrets`: grep for private keys / cloud key patterns. `pip-audit`: `uv run --with pip-audit pip-audit`. `e2e-smoke`: migrate CI DB, Playwright `exception-approve` + `reject` specs, then `login` spec under `chromium-nosetup` (split to stay under the 5-logins/60s rate limit). The full 39–46-spec E2E suite is NOT in CI — it stays a local release gate by design (ci.yml comment). |
| `docker-smoke.yml` ("Docker smoke") | `push` to `main` only; `pull_request`; **no** `workflow_dispatch` | BOTH triggers: `apps/api/**`, `supabase/migrations/**`, `scripts/db-migrate.sh`, `scripts/db-create-app-role.sql`, `apps/api/pyproject.toml`, `apps/api/uv.lock`, `.github/workflows/docker-smoke.yml` (the last five paths were added by the candidate itself, `8dcb9a9`) | `docker-smoke`: builds the real production image (`apps/api/Dockerfile`), asserts fail-closed with no `DATABASE_URL` (superuser-guard message, not just non-zero exit), applies migrations, creates the restricted `ap_invoice_app` role, starts the container on that role, asserts `/health` returns `status: ok`, `db: up`, `schema_version` matching the filename pattern (expected `20261123120001_membership_lookup_revoke_anon.sql` on the canonical tree — Wave 4 correction; the old `v1+v2-applied` expectation was stale since B-04), and asserts the container's DB user is `ap_invoice_app` with `rolsuper = false`, `rolbypassrls = false`. Image is tagged locally, never pushed. |
| `monitoring.yml` ("Monitoring (6-hourly probe)") | `schedule` cron `17 */6 * * *` (00:17/06:17/12:17/18:17 UTC); `workflow_dispatch` | none (no checkout at all) | Probes production only: Netlify site + `/login` contain the tagline; Render `/health` is `ok`/`up`/allowlisted `schema_version` (`v1+v2-applied` pre-deploy, `20261123120001_membership_lookup_revoke_anon.sql` post-deploy — Wave 4 correction, G-01)/`llm_provider: none`/`erp_adapter: mock`; a bogus login must return 403 `FORBIDDEN` "Password login is disabled". Read-only, no secret, no DB write. **Not a merge gate** — it probes the live deployment, it does not test a commit. |

## 2. Correction: GitHub Actions is NOT billing-blocked for this repo

The coordinator brief carried the note "GitHub Actions is
billing-blocked per repo notes". That note belongs to a different
repo (the elarigent repo's migration-grants lint lesson in
`~/AGENTS.md`). For `riphahsahiwal/payablefix` it is **false**,
verified live by read-only `gh` calls on 2026-11-22:

- CI run `45000173314` (pull request, `docs/master-completion-report`)
  completed **success** 2026-11-22T07:52:14Z, 3m13s, all five CI jobs
  green (API, Web, Secret scan, E2E smoke, Dependency audit).
- Four further successful CI runs on the same PR on 2026-11-21/22
  (`44964692533`, `44943326801`, `44941375839`, `44941331476`).
- Docker smoke run `44875341913` (push to main after PR #17 merge)
  completed **success** 2026-11-21T06:23:48Z, 1m41s; run
  `44813285251` (PR #17) success 2026-11-20.
- Monitoring probe runs succeed on schedule (latest
  `44995714142`, 2026-11-22T06:53:02Z, 32s).
- All three workflows report `active` (`gh workflow list`).

Hosted CI is available and healthy. The pre-merge gap for this
candidate is **not** billing — it is the trigger shape plus the
Netlify side effect of the only available trigger (§3).

## 3. Safe pre-merge CI verdict: NO — no safe route exists for the exact candidate

**Verdict: NO.** There is no existing path that runs hosted GitHub
CI on the exact candidate commit `8dcb9a9` without (a) merging into
main, (b) publishing production, (c) creating an unapproved Netlify
preview, (d) spending, or (e) altering hosted settings. Each
conceivable route was checked:

| Route | Why it does not work |
|---|---|
| Push the candidate branch | `ci.yml` and `docker-smoke.yml` trigger on `push` to `main` **only**. The branch `rc/27pct-code-candidate-a` is already pushed to origin (`git ls-remote` confirms `8dcb9a9`); no workflow ran for it, and none ever will on push. |
| Open a PR (draft or not) | This **would** trigger CI (`pull_request`, no path filter on `ci.yml`; candidate touches `apps/api/**`, so `docker-smoke.yml` would run too). It is **not safe**: Netlify is linked to this repo and builds deploy previews from PRs/branches. Evidence: `docs/operations/RELEASE_CHECKLIST.md` §2 requires "deploy previews Private"; the `[skip netlify]` commit-message convention exists precisely because Netlify builds on pushes; `docs/PROGRESS.md` records deploy previews actually rendered during the 2026-11-16/17 validation ("every page (/, /login, deploy preview)"). A PR would therefore create an unapproved Netlify preview build, consuming build credits. **Draft status does not suppress it** — PR #14 is a draft and CI ran on it six times. Per the task boundary, no PR was created merely to trigger CI. (`gh api repos/.../hooks` returned `[]`; that alone proves nothing about the Netlify GitHub-App link — the positive evidence above is what the verdict rests on.) |
| `gh workflow run` / `workflow_dispatch` | Neither `ci.yml` nor `docker-smoke.yml` declares `workflow_dispatch`. There is nothing to dispatch. (Only `monitoring.yml` has it, and it probes production, not a commit.) |
| Re-run an old workflow run | Re-runs execute the old run's SHA, not `8dcb9a9`. It would not test the candidate. |
| PR from a fork | Still a PR (same Netlify preview problem), plus unsanctioned fork setup. Not attempted. |
| Rely on `[skip netlify]` in the candidate's head commit message to suppress the preview | Not verified and not relied on. The marker is documented for push builds; whether it suppresses a PR-triggered preview build is not established by any repo doc or by a read-only check available here, and any later push to the PR branch without the marker would build a preview anyway. An unverified marker is not a safe path. |

**Consequence, stated honestly:** the candidate's CI evidence is
**local-only**. The full battery was run locally on the exact tree
`7936da8c` and verified by the coordinator (API 346 passed / 3
skipped / 0 failed; adversarial file 25/25; restricted-role RLS
21/21; vitest 137/137; tsc, ESLint, `pnpm build` exit 0; full E2E
46/46 in a single clean run; Docker gate via buildah green —
fail-closed, healthy start, app-role confirmed; ruff/mypy clean;
secret scan and pip-audit clean; logs in
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-open1a-logs/`).
No GitHub Actions run exists for `8dcb9a9`, and none can be
obtained pre-merge without violating the boundaries above. Never
claim CI ran on this candidate.

## 4. `docker-smoke.yml` path-filter finding

**Finding.** The filter is a coverage risk, not just a gap for
web-only merges:

- A web-only merge (no `apps/api/**` file) never runs
  `docker-smoke`. For the container-start gate in isolation that is
  mostly harmless — the image build and startup steps read nothing
  under `apps/web/` — but the filter's premise ("every file the
  image build or startup reads is listed") is maintained by hand
  and has already failed once: the candidate itself had to widen
  the list with migrations, the two DB scripts, and
  `pyproject.toml`/`uv.lock`. The next file the build reads that
  nobody lists will silently skip the gate again.
- `render.yaml` is read by **no** job. It is applied in the Render
  dashboard, so a wrong `dockerfilePath`, `healthCheckPath`,
  `plan`, or `autoDeploy` fails only at deploy time — the exact
  failure class this gate exists to prevent (RC-2).
- Branch pushes run nothing at all (push trigger is main-only).

**For this candidate the filter does not bite:** the diff vs main
touches `apps/api/**` (9 files), so `docker-smoke` **will** run on
both a PR and the post-merge push. The recommendation below is
about the next release, not this one.

**Recommendation (drafted on this branch, §5).** (1) Drop the
`paths` filter from both triggers, so `docker-smoke` runs on every
PR and every push to main, exactly like `ci.yml` (~1.5 min of free
runner time per run; the last two runs took 1m41s and 1m20s).
(2) Add `workflow_dispatch` to `ci.yml` and `docker-smoke.yml`,
so a future candidate can be gated on its exact branch ref with
`gh workflow run <workflow> --ref <branch>` and **no PR, no
Netlify preview**. (3) Add a `render-blueprint` job to
`docker-smoke.yml` that asserts `render.yaml`'s
`dockerfilePath`, `dockerContext`, `healthCheckPath`, `plan`, and
`autoDeploy` against the repo. It deliberately does **not**
assert the service name: the live service is `payablefix`, the
blueprint says `ap-invoice-api` — a dashboard fact, not a repo
error. Dashboard-applied values (service name, env vars, the
actual Render deploy) stay manual pre-redeploy checks in the
release sequence.

## 5. Drafted workflow changes (on this branch, NOT live)

Base for both drafts is the **candidate's** workflow files
(`8dcb9a9`), not this branch's copies: this branch is cut from the
docs branch, whose `.github/workflows/` is an old base (see §7) —
its `ci.yml` lacks the `pip-audit`/`e2e-smoke` jobs and it has no
`docker-smoke.yml` at all. The drafts are therefore written as
"candidate file + change", so they review cleanly against the tree
that will actually be merged.

| File | Change vs candidate `8dcb9a9` | Verification run |
|---|---|---|
| `.github/workflows/ci.yml` | Added `workflow_dispatch:` only (comment explains the no-PR purpose). All five jobs byte-identical. | `python3 -c 'import yaml; yaml.safe_load(...)'` — parses; `on` = push main + pull_request + workflow_dispatch; jobs = api, web, secrets, pip-audit, e2e-smoke. (`actionlint` is not installed on this VM — stated, not assumed.) |
| `.github/workflows/docker-smoke.yml` | Dropped both `paths` filters; added `workflow_dispatch:`; added `render-blueprint` job (§4). The `docker-smoke` job itself is byte-identical to the candidate's (no credential, password, or command changed — the first draft accidentally altered the CI-only passwords and was reverted to a surgical edit; see the diff below). | Same YAML parse check — parses; `on` = push main + pull_request + workflow_dispatch; jobs = docker-smoke, render-blueprint. The new job's exact commands were executed locally against this repo's `render.yaml`: **pass**. Negative control: a tampered copy (`healthCheckPath: /nope`) is **correctly rejected**. One real bug was caught this way: the first draft used 2-space grep anchors; `render.yaml` nests the keys at 4 spaces — fixed and re-verified. |

These files take effect only if merged (or PR'd) — they are
proposals on `work/24pct-ci-gate` for founder/coordinator review.
They do **not** change anything about the current candidate's
gating: the candidate's own workflow files are what post-merge CI
will run (see §6).

## 6. Post-merge CI gate proposal (for founder approval)

**Gate: no deploy of any kind until every item below passes on the
merged tree. If any item fails, stop, do not deploy, do not work
around it in production.**

### 6.1 Preconditions (before the merge)

- [ ] Founder approval names the exact commit `8dcb9a9`
  (Candidate 1A) — not "the candidate", not `031c68d`.
- [ ] `origin/main` is still `23d622d`. If main has moved, the
  tree-equality check in §6.3 must be re-done with a fresh
  `git merge-tree` simulation before merging.
- [ ] Merge with a **merge commit, never squash, never
  fast-forward**: `git merge --no-ff rc/27pct-code-candidate-a`,
  with a merge message that does **not** contain `[skip netlify]`.
  The candidate's single commit carries `[skip netlify]`; a squash
  merge would carry the marker into the squashed commit, and a
  fast-forward would put the marked commit itself on main — either
  way Netlify skips that push's build and there is nothing to
  publish. (`docs/operations/RELEASE_CHECKLIST.md` §99–101 states
  the squash half of this rule.)
- [ ] Merge-tree simulation already run by this workstream:
  `git merge-tree --write-tree origin/main 8dcb9a9` →
  `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`, **exactly the
  candidate's tree, no conflicts**. This is the expected result;
  §6.3 re-checks it on the real merge.

### 6.2 Workflows to check (exact runs)

After the merge commit lands on `main`, wait for the push-triggered
runs **on the merge commit SHA** (not on an earlier SHA, not on a
PR run):

| Workflow | Run to check | Pass criteria |
|---|---|---|
| CI (`.github/workflows/ci.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow ci.yml --limit 3` then `gh api repos/riphahsahiwal/payablefix/actions/runs/<id>/jobs` | **All 5 jobs `success`**: API (ruff, mypy, pytest), Web (lint, test, build), Secret scan, Dependency audit (pip-audit), E2E smoke (approve/reject + login). Any other conclusion (`failure`, `cancelled`, `skipped`) fails the gate. |
| Docker smoke (`.github/workflows/docker-smoke.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow docker-smoke.yml --limit 3` | **Job `docker-smoke` `success`**: real production image built, fail-closed guard proven, container started as `ap_invoice_app`, `/health` `status: ok`, `db: up`, `schema_version` matching the filename pattern (expected `20261123120001_membership_lookup_revoke_anon.sql` on the canonical tree — Wave 4 correction). A Docker check that does not actually run the production image is insufficient — this one does, and the gate requires the run, not just the build. |
| Monitoring (`.github/workflows/monitoring.yml`) | — | **Not a gate.** Schedule/workflow_dispatch only; it probes the live deployment after release. Do not wait for it before deploying. |

### 6.3 Tree-equality check (the merge must not change a byte)

```
git rev-parse <merge-sha>^{tree}
# must equal 7936da8cc9a2e85a4aebe25d99fd0459cea87c46 (the candidate tree)
git log --format='%H %P' -1 <merge-sha>
# must show exactly 2 parents: 23d622d... (main) and 8dcb9a9... (candidate)
```

If the tree differs, the merge introduced something that was never
tested locally or in CI — stop and investigate; do not deploy. (If
main moved before the merge, re-run the `merge-tree` simulation
first; the equality target is then the new simulation's tree, and
the local battery's claim to the tree must be re-established.)

### 6.4 What post-merge CI does NOT re-verify (state it, don't hide it)

- The **full** E2E suite (46 specs locally) is not in CI; CI runs
  only the approve/reject/login smoke specs. Full-E2E evidence for
  the merged tree is the local run on the identical tree (§3).
- The `render-blueprint` job and `workflow_dispatch` triggers in
  §5 are **not** in the candidate and therefore not in post-merge
  CI. `render.yaml` stays a manual pre-redeploy check (release
  sequence §4).
- Local Docker evidence used buildah (the VM cannot start Docker
  containers); hosted CI uses the real Docker daemon. That is a
  genuine difference in the Docker gate's execution environment —
  post-merge CI is the first real-Docker run of this tree, which is
  precisely why the gate must pass before any deploy.

### 6.5 Gate result handling

- **All green + tree equal →** proceed to the release sequence
  (`docs/project/RELEASE_SEQUENCE_24PCT.md` §5 onward: Render
  first, then Netlify).
- **Anything red or tree unequal →** NO-GO. Do not deploy, do not
  "deploy and watch". Report the failing run URL + job log to the
  coordinator. The merge itself is still revertible
  (`git revert -m 1 <merge-sha>` restores main @ `23d622d`'s tree —
  see release sequence §7 for the correction to the package doc's
  revert wording).

## 7. Incidental findings (for the coordinator, not blockers)

- **Docs branch workflow staleness is harmless.** This branch's
  base (`docs/master-completion-report` @ `9f695c8`, merge-base
  with main `f2ced52`) carries a 98-line `ci.yml` (no
  `pip-audit`/`e2e-smoke`) and no `docker-smoke.yml`. Verified:
  `git diff f2ced52 9f695c8 -- .github/workflows/` is **empty** —
  the docs branch never touched the workflows, so merging it takes
  main's versions silently. No regression, no conflict on
  workflows. (This is why the §5 drafts were based on the
  candidate's files, not this branch's copies.)
- **RELEASE_CHECKLIST rollback targets are stale.** The checklist
  on main still lists Netlify deploy `6afc2e548dc8d7f505a6e0b1`
  (@ `658e8b7`, 2026-11-17) and Render deploy
  `dep-dbtscvh42hec73ascn9g` (@ `5a32504`). The current targets
  per the brief are Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`
  and Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Update the
  checklist after this release (release sequence §6).
- **No Netlify CLI on this VM** (`netlify: command not found`) and
  no Netlify dashboard access from this workstream. Credit balance
  was **not** re-checked here; the DOCS workstream owns the
  re-verification (release sequence §5).

## 8. Sources (all read or run 2026-11-22, PKT afternoon)

- `.github/workflows/ci.yml`, `docker-smoke.yml`,
  `monitoring.yml` on `origin/main` @ `23d622d` and on `8dcb9a9`
  (full reads; diffs quoted above).
- `gh run list`, `gh workflow list`, `gh pr list`,
  `gh api .../actions/runs/45000173314/jobs`,
  `gh api repos/riphahsahiwal/payablefix/hooks` (returned `[]`),
  `git ls-remote origin main` (= `23d622d`), `git ls-remote`
  origin `rc/27pct-code-candidate-a` (= `8dcb9a9`).
- `git merge-tree --write-tree origin/main 8dcb9a9` →
  `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`, no conflicts.
- `docs/operations/RELEASE_CHECKLIST.md` §§2–3, 99–101, 149;
  `docs/PROGRESS.md` deploy-preview passages;
  `docs/project/FINAL_RELEASE_CANDIDATE_PACKAGE.md` Candidate 1A
  (§§"Full verification table", "Deployment implications",
  "Rollback plan").
- Local evidence numbers are the coordinator-verified figures from
  the Candidate 1A package, cited — not re-run by this workstream.
