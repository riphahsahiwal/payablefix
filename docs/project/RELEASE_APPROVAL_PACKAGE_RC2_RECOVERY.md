# RC-2 Recovery Approval Package

**Status: READY FOR FOUNDER REVIEW — no merge, no deployment authorized yet.**
**Prepared:** 2026-11-21 ~01:45 PKT, on branch `docs/master-completion-report`.
**Corrective PR:** [#17](https://github.com/riphahsahiwal/payablefix/pull/17) — draft, head
`deadc918bd6e1a43fc7afbf3787d3a205c3c1171`, base `main` @ `ad3a7d0`.
**Governing authorization:** founder decision 2026-11-20 14:07 PKT (fix round,
Phases A–F); founder decision 2026-11-21 01:34 PKT (complete the recovery
autonomously; stop for separate merge/deployment authorization).

## 1. Root cause and exact correction

**Failure.** The RC-2 Render deploy `dep-dc00l7mi0phs73bc7ed0` @ `ad3a7d0`
failed at application startup. The Docker build completed; uvicorn crashed
twice while importing the app:

```
File "ap_invoice/config.py", line 23, in <module>
    _ROOT = Path(__file__).resolve().parents[4]
IndexError: 4
```

**Why.** `config.py` sits at `apps/api/src/ap_invoice/config.py` in the
repository, where `parents[4]` is the repo root. The production Dockerfile
copies the source to `/app/src`, so in the image the file is at
`/app/src/ap_invoice/config.py`, which has only four ancestors
(`parents[0]`…`parents[3]`). The `parents[4]` lookup does not exist there.
The old `parents[3]` code imported fine in the image (resolving to `/`),
which is why the previous deploy `e79a952` is live. No local test or CI
job ever ran the app in the Docker layout, so the bug shipped uncaught.

**Correction** — `apps/api/src/ap_invoice/config.py`, function
`_find_project_root(config_file)` (new, lines 19–58), called once at module
level: `_ROOT = _find_project_root(Path(__file__))`. It returns, in order:

1. the nearest ancestor containing `apps/api/pyproject.toml` — the
   repository root (repo layout);
2. the ancestor whose `src/ap_invoice` is the config file's own parent
   directory — the app home (`/app` in the production image, any
   installed layout);
3. last resort, the parent of the package directory — never raises, never
   returns a bare filesystem root.

Only marker-identified directories are ever returned, so no unrelated
parent `.env` can be loaded. The fail-closed superuser guard
(`_refuse_silent_superuser_default`) is **unchanged**: it still refuses to
start when the built-in superuser `DATABASE_URL` is in effect with neither
an env var nor a `(_ROOT / ".env")` file. An explicitly configured
`DATABASE_URL` keeps working exactly as before. The Dockerfile's stale
`parents[3]` comment is replaced with the finder explanation and a note
of the 2026-11-20 failure.

**Files changed** (5 files, +260/−16, `main...deadc91`):

| File | Change |
|---|---|
| `apps/api/src/ap_invoice/config.py` | `_find_project_root()` + `_ROOT` call; comment update |
| `apps/api/tests/unit/test_config.py` | 4 new regression tests (repo, Docker, arbitrary installed layout, stray-parent-`.env`); old root assertion made non-circular |
| `apps/api/Dockerfile` | Stale comment replaced (no build change) |
| `scripts/db-migrate.sh` | `AP_INVOICE_DBS` override so CI migrates only the test DB it has |
| `.github/workflows/docker-smoke.yml` | **New** mandatory Docker build-and-start gate (see §5) |

No migrations, no env/secret/config changes, no shipped web code, no
production changes.

## 2. Corrective PR and exact HEAD

- **PR #17** — "fix: deterministic project-root resolution for repo and
  Docker layouts (RC-2 recovery)", draft, OPEN, base `main`.
- **HEAD:** `deadc918bd6e1a43fc7afbf3787d3a205c3c1171`
  (`fix/docker-root-path`, ls-remote verified 2026-11-21 01:41 PKT).
- **Mergeability:** MERGEABLE, merge state CLEAN (checked 2026-11-21
  01:41 PKT). Diff against `main` is exactly the 5 files above — no
  unexpected changes.
- **Production `main` is still `ad3a7d0`** (the failed RC-2 merge result),
  per the founder's 2026-11-20 instruction not to revert or reset it.

## 3. Old Docker failure reproduction

Two independent proofs, both recorded 2026-11-20:

1. **Dashboard deploy log** (read-only browser task, 13:55–13:56 PKT):
   Docker build completed; uvicorn crashed twice at startup with the
   `IndexError: 4` traceback above; "Application startup failed. Exiting."
   / "Exited with status 1 while running your code." No health-check
   timeout — a startup crash, not a build failure.
2. **Local layout reproduction:** `apps/api/src/*` copied to `/app/src`
   and imported with the project venv → the identical `IndexError: 4` at
   `config.py:23`. Pure-pathlib check: `/app/src/ap_invoice/config.py`
   has parents only at indices 0–3.

**Regression-test proof the gate detects it.** The new gate's
fail-closed step runs the image with NO `DATABASE_URL` and requires exit
non-zero **and** the superuser-guard message in the log. The old image
also exits non-zero (with `IndexError`), so the message check is what
makes this a real regression test: the old image fails the step, the
fixed image passes it. Demonstrated in CI (run 44813285251, §6) and
locally (§4).

## 4. New Docker startup proof

**Local, on the rebuilt production image** `localhost/ap-invoice-api:fix`
(image ID `3a4a63e95bf27649aa3763bb0c4987c607abfbb362902ba0e280f60a8445ae42`,
built 2026-11-21 ~01:27 PKT from the production Dockerfile with the
proxy build-args and host uv-cache mount; an earlier image
`68f7543817c2` was proven the same way, then wiped by a VM replacement):

- Import inside the image: OK, `_ROOT = /app`,
  `storage_dir = /app/storage/invoice-originals`.
- No `DATABASE_URL`: fails closed with the guard's ValidationError
  ("DATABASE_URL is the built-in superuser default…"), not `IndexError`.
- Live uvicorn inside the image (chroot execution; the VM cannot run
  real containers): **application startup complete**, `/health` returns
  `{"status":"ok","service":"ap-invoice-api","llm_provider":"none",
  "erp_adapter":"mock","db":"up","schema_version":"v1+v2-applied"}`.
- Role check inside the image: `('ap_invoice_app', False, False)` —
  current user is the restricted role, not superuser, no RLS bypass.
- Container removed afterwards; port 8001 confirmed stopped.

**In CI** (run 44813285251, §6): the same image built from the PR's
Dockerfile, the fail-closed step, the container start as the app role,
`/health` with `db up`, and the role check `('ap_invoice_app', False,
False)` all ran and passed on GitHub-hosted runners with a real Docker
daemon — the first time the production image has ever been started in
CI.

## 5. Full regression results (local, fix branch `deadc91`)

| Check | Result | Evidence |
|---|---|---|
| Full API suite | **315 passed / 2 skipped / 0 failed** (9m36s) | `api-fix-run2.log` |
| Config tests (incl. 4 new) | **19/19** | run after the test correction (see note) |
| Web vitest | **120/120** | 18 files, 72s |
| E2E Playwright as `ap_invoice_app` | **39/39** (9.7m) | `e2e-fix-run1.log`; readiness line: `ready — ap_invoice_dev … as ap_invoice_app`; fixtures reverted afterwards |
| Ruff check | pass | all checks passed |
| Mypy (`mypy src`, the CI scope) | pass | no issues, 42 files |
| ESLint | pass | |
| TypeScript (`tsc --noEmit`) | pass | |
| Production web build | pass | exit 0 |
| Secret scan (exact CI grep) | no matches | |
| Docker image build + live startup | pass | §4 |

**Test-correction note (honest record).** The first full API run on the
fix branch was 313 passed / 1 failed / 3 skipped: the new test
`test_find_root_never_returns_an_unrelated_parent` failed because the
suite runs with `TMPDIR` pointed inside the repository, so its throwaway
tree sat under the real repo root and the marker search correctly
returned that root. The defect was in the test's premise, not the fix:
the test now creates its tree under the system `/tmp` (via
`tempfile.mkdtemp(dir="/tmp")`) and passes. Re-run: 315 passed / 2
skipped / 0 failed. (The skip count moved 3 → 2 because one
conditionally-skipped test passed in the second run.)

**Out-of-scope mypy note.** `mypy .` (whole `apps/api`, including test
files) reports 577 errors — pre-existing, outside the scope CI checks.
CI runs `uv run mypy src`; that scope is clean (42 files), as above.

**Environment incidents during this round (not application defects).**
Three VM replacements wiped the Postgres binaries / buildah / built
image / `/app` copy (incidents #7, #8, #9, 2026-11-20–21). Each was
recovered the same way: reinstall `postgresql-16`, `postgresql-16-pgvector`,
`buildah`; `chmod 711 /home/hatch`; `bash scripts/db-start.sh`;
migrations verified current. The first API run was killed mid-run by
incident #8 and re-run from scratch; its outcome is unknown and was not
counted. The founder ruled 2026-11-20 that repeated VM replacements are
environmental instability, not application defects, when evidence
clearly distinguishes them — the evidence here is that every failure
was a missing binary / wiped image / killed process, and every
application check re-run green after recovery. Two further lessons are
recorded in the workspace notes: a test that assumes its temp dir sits
outside the repo is wrong when `TMPDIR` points inside it, and `pkill -f`
with a pattern in your own command line kills your own shell (kill by
PID only).

## 6. GitHub CI results (PR #17, head `deadc91`)

| Workflow | Run | Conclusion | Jobs |
|---|---|---|---|
| CI (`.github/workflows/ci.yml`) | **44813285399** | **success** | Secret scan ✓, Web (lint, test, build) ✓, API (ruff, mypy, pytest) ✓ |
| Docker smoke (`.github/workflows/docker-smoke.yml`) | **44813285251** | **success** | Docker build and start ✓ |

Both runs completed on the exact PR head `deadc91` (2026-11-20
20:39–20:41 UTC). The Docker-smoke log (saved locally as
`docker-smoke-ci-run44813285251.log`, 658 lines) shows the gate
genuinely exercised: Postgres service healthy; the fail-closed step
emitted the guard's ValidationError; the container started as the app
role; `/health` returned `db up` with `v1+v2-applied`; the role check
printed `app role confirmed: ('ap_invoice_app', False, False)`.

**Is the gate required or merely optional?** The workflow triggers on
`push` to `main` and on `pull_request`, both path-filtered to
`apps/api/**` and the workflow file itself — so every backend change
and every push to `main` runs it automatically, and it cannot be
skipped by omitting a label or a manual step. Making it a *blocking*
required status check, however, needs GitHub branch protection, which
is unavailable on a free private repository (the protection API returns
403 "Upgrade to GitHub Pro or make this repository public" — verified
2026-11-20). That is a founder-side decision (Pro upgrade or public
repo), outside the $0 scope of this fix. Until then the gate is
mandatory by release procedure: it is recorded as a required gate in
`docs/project/REMAINING_GATES.md` and in the release checklist, and
this package (and any future release package) must cite its run ID
and conclusion. No backend release may be approved while the gate is
red or unrun.

## 7. Main and production remain at their reported versions

Verified fresh 2026-11-21 ~01:41–01:43 PKT:

- **Remote `main`:** `ad3a7d0da5c6b477cae655136d592fdc7b62cc80` (unchanged
  since the RC-2 merges). No revert, no reset, no new merges.
- **PR #17 head:** `deadc918bd6e1a43fc7afbf3787d3a205c3c1171` (unchanged).
- **Render service `payablefix`:** auto-deploy OFF, branch `main`.
  Deploys: `dep-dc00l7mi0phs73bc7ed0` @ `ad3a7d0` `update_failed`
  (the RC-2 attempt); **`dep-dbvgqaks728c73e54bb0` @ `e79a952` still
  `live`** — production still runs PR #4 code. `/health` verified:
  `{"status":"ok","service":"ap-invoice-api","llm_provider":"none",
  "erp_adapter":"mock","db":"up","schema_version":"v1+v2-applied"}`.
- **Netlify:** auto-publishing **LOCKED** ("Auto Publishing Locked"
  badge; "Publishing is locked to this deploy"). Published deploy
  **`6aff0d15` @ `e79a952`** (Nov 19, 19:52 PKT), unchanged.
- **No hosted database writes, no migrations, no config or auth
  changes** were made during the fix round. **INV-2026-207 remains open
  and undecided; the hosted financial-action hold remains active.**

## 8. Proposed merge and Render-only deployment plan

Requires the founder's separate approval (not granted by this package).

1. Mark PR #17 ready for review (status flip only, no content change).
2. Merge into `main` with a **merge commit** (not squash), message
   without `[skip netlify]`. No other PR merges.
3. Verify the merged `main` tree hash equals the tested PR tree
   (`deadc91`'s tree); if it differs or needs conflict resolution,
   **STOP** before deployment.
4. Allow GitHub Actions to run on the merged `main` commit. Both
   workflows must pass on that commit — CI **and** Docker smoke
   (the gate runs on `push` to `main`). Do not deploy until both are
   green.
5. Deploy **only the backend** to Render: manual deploy of the merged
   `main` commit to service `srv-dbt2h6mi0phs73egp68g` (auto-deploy
   stays OFF). Verify the deploy commit and `/health`.
6. **Do NOT publish Netlify.** The diff contains no shipped frontend
   code; keep `6aff0d15` @ `e79a952` live and publishing locked.
7. Read-only production smoke checks only (per the release checklist
   §7): API health and DB status, web login page, founder-authorized
   pilot session access, protected-route behavior, invoice and
   exception visibility, roles and approval-limit display, confirm
   INV-2026-207 remains open and undecided, read-only DB counts and
   audit integrity. Denominators expected: 24 invoices, 15 exceptions
   (9 open), 6 approvals, 2 memberships, 81 audit events.
8. **No** approval, rejection, invoice upload, mock ERP posting, or
   live financial-guard probe. The financial-action hold stays active
   unless the founder lifts it separately.

## 9. Rollback procedure

If the deployment fails or the smoke checks fail:

1. **Render:** the previous known-good deploy is already the serving
   one and needs no action if the new deploy fails before going live
   (Render keeps the old deploy live on `update_failed`, as it did
   for RC-2). If the new deploy goes live and then misbehaves, roll
   back by redeploying the known-good commit `e79a952` to the same
   service (manual deploy, `commitId: e79a952…`) — or, if the merged
   main itself is the problem, redeploy the rollback target below.
   Target deploy: **`dep-dbvgqaks728c73e54bb0` @ `e79a952`**
   (currently live).
2. **Netlify:** no publish is planned, so no rollback is needed.
   If a publish were ever made in error, republish deploy
   **`6aff0d15` @ `e79a952`** from the dashboard (publishing stays
   locked to it).
3. **Database:** no migration ships in this release, so no database
   rollback is needed. No backup/restore is authorized or required.
4. **Code:** do not force-push or reset `main`. If the merged main
   must be abandoned, the founder decides the revert path; the fix
   branch `fix/docker-root-path` @ `deadc91` and PR #17 remain
   available.
5. Report the failure and stop; do not improvise unrelated production
   changes.

## 10. Observed costs and Netlify credits

- **Total additional spending: $0.00.** No paid plans, APIs, or
  services were used. GitHub Actions runs on the free tier; Render
  and Netlify are on free plans.
- **Netlify** (verified fresh 2026-11-21 01:42 PKT, browser task,
  read-only): Free plan, $0.00, no payment method on file, no charges
  or invoices. Billing period Nov 15 – Dec 14: **208.1 / 300 credits
  remaining, 91.9 used** (production deploys 6 = 90 credits; compute
  1.2; web requests 2,182 = 0.4; bandwidth 0.3; AI inference 0).
  Unchanged since the 2026-11-20 13:57 check — the PR and its CI
  runs cost no credits (no Netlify publish was made; the PR's
  deploy-preview, if any, is not a production publish).
- **This release, if approved, costs $0 and 0 Netlify credits:**
  backend-only Render deploy (free tier) and no Netlify publish.

## 11. Remaining risks

1. **Branch protection is unavailable** (free private repo) — the
   Docker gate is mandatory by procedure, not enforced by GitHub.
   A future merge could technically bypass it. Mitigation: the gate
   runs on every push to `main` too, so a bypass would be visible in
   the run history; every release package must cite its run ID.
   Founder decision (Pro upgrade or public repo) still open.
2. **Local Docker proof is chroot execution, not a real container.**
   The VM cannot run containers (setns blocked). The local proof
   executes the image's rootfs directly; the CI gate runs the real
   Docker daemon on GitHub runners and passed — that is the stronger
   evidence, and it is what the release depends on.
3. **VM replacements continue** (3 in this round). They cost time
   (reinstalls, rebuilds, re-runs) but no data: the repo, worktrees,
   and logs live under `~/workspace`, which survives; only binaries,
   built images, and running processes are lost. The package evidence
   was re-verified after the last replacement.
4. **Slow PyPI downloads** through the egress proxy made local image
   builds slow (up to ~5 min). The CI gate's build uses GitHub's
   network and completed in ~2 min; the local slowness is an
   environment issue and does not weaken the gate.
5. **Main and production remain diverged** (`main` @ `ad3a7d0` contains
   the RC-2 merges; production runs `e79a952`). Merging PR #17 will
   put the fix on top of the RC-2 content. If the founder later
   decides main should instead be reset to production, that is a
   separate decision — this package does not assume it.
6. **Hosted session expiry is still not independently verified** and
   the first hosted backup is still unauthorized (provisional targets
   RPO 24h / RTO 48h). Neither blocks this backend-only fix release,
   but both still gate real-data use.
7. **The old failed Render service `ap-invoice-api`** still exists;
   its fate is still the founder's decision. It was not touched.

---

**Recommendation.** Approve the merge of PR #17 at head `deadc91`
(merge commit, no other PRs) followed by the Render-only deployment in
§8, subject to post-merge CI (both workflows) passing on the merged
`main` commit and the tree-hash check in §8 step 3. No Netlify publish.

---

## §12 — RELEASE OUTCOME (executed 2026-11-21, founder approval 11:21 PKT)

**Result: RELEASED. All gates passed; no rollback needed.**

- **Phase 1 (pre-merge, all passed):** PR #17 head exactly
  `deadc91`, main exactly `ad3a7d0`; both CI workflows green on the PR
  head (CI 44813285399, Docker smoke 44813285251); diff exactly the 5
  documented files (+260/−16); Render auto-deploy off; Netlify
  auto-publishing LOCKED (published deploy `6aff0d15` @ `e79a952`,
  208.1/300 credits, Free $0.00, no payment method — verified by
  dashboard read 2026-11-21 11:23 PKT); rollback deploy
  `dep-dbvgqaks728c73e54bb0` @ `e79a952` live.
- **Phase 2 (merge):** PR #17 marked ready-for-review (status flip
  only) and merged with merge commit
  **`804e36f96316fa5feac7b17df2f681983f78b730`** (parents `ad3a7d0` +
  `deadc91`), 2026-11-21 11:23:45 PKT. Merged main tree
  `077bf13a23446675c82a3bd90562a99692550d38` **== `deadc91` tree —
  EXACT MATCH.** No other PR merged.
- **Phase 3 (post-merge CI, both green on final main `804e36f`):**
  CI run **44875341925** success (Secret scan, API, Web); Docker
  smoke run **44875341913** success (job "Docker build and start";
  log inspected: fail-closed step ran, `/health`
  `{"status":"ok",…,"db":"up","schema_version":"v1+v2-applied"}`,
  `app role confirmed: ('ap_invoice_app', False, False)`).
- **Phase 4 (Render-only deploy):** deploy
  **`dep-dc0jj5m1egvs7385fp1g`** @ `804e36f`, triggered by API
  11:26:30 PKT, **live 11:27:36 PKT** (47.3s). Deploy log (dashboard
  read 11:28–11:30 PKT): "Application startup complete",
  "Uvicorn running on http://0.0.0.0:8000", "Your service is live";
  **no IndexError, no traceback, no startup failure**; only two
  benign 404s for requests to `/` (pre-existing, no root route).
  `/health` (curl): `{"status":"ok","service":"ap-invoice-api",
  "llm_provider":"none","erp_adapter":"mock","db":"up",
  "schema_version":"v1+v2-applied"}`. **No Netlify publish; no
  Supabase/secret/env/schema change.**
- **Read-only smoke (approver session, 11:28–11:30 PKT):** signed in
  as approver `abdullahshafique2019@gmail.com`, Role Approver, limit
  PKR 500,000.00. Dashboard: 24 invoices, 9 open exceptions.
  INV-2026-207 confirmed Open, USD 342,694.42, CURRENCY_MISMATCH.
  Approval dialog opened on INV-2026-204 (PKR 11,800.00) for viewing
  only — nothing typed, nothing submitted — and closed; counts
  unchanged afterwards (24 invoices, 9 open exceptions).
- **DB-level confirmation (SELECT-only, Supabase API):** 24 invoices,
  15 exceptions (9 open), 6 approvals, 2 memberships, 81 audit
  events — identical to the pre-release denominators. INV-2026-207
  invoice status `exception`, its exception `open`. **Zero state
  change.**
- **Costs:** $0. Netlify 208.1/300 credits (verified 11:23 PKT, before
  the merge; no publish performed in this release, so no credit
  spend). No payment method on file.
- **Rollback availability (unused):** Render redeploy of `e79a952`
  (target deploy `dep-dbvgqaks728c73e54bb0`); Netlify republish of
  `6aff0d15` only if ever published in error. No DB rollback needed —
  no migration shipped.
- **Production now runs `804e36f`** (PR #4 + RC-2 content + the
  Docker `_ROOT` fix + the `docker-smoke` gate). The failed
  `dep-dc00l7mi0phs73bc7ed0` deploy is superseded. **Financial-action
  hold remains ACTIVE. No further release is authorized without a
  separate founder approval.**
- **Remaining risks / open items (unchanged):** branch protection
  still unavailable (free private repo — founder declined a GitHub
  upgrade; the Docker gate stays mandatory by release procedure);
  hosted session expiry still unverified; first hosted backup still
  unauthorized (targets RPO 24h / RTO 48h); old Render service
  `ap-invoice-api` fate still open; clerk-side login + SoD
  verification still founder-performed; monitoring schedule still
  best-effort.
