# RC-4 DOCS Candidate — Integration Record (INTEGRATION-2)

Branch: `rc/27pct-docs-candidate`
Date: 2026-11-22 (PKT, overnight run 23:24–~00:05)
Agent: INTEGRATION-2 (Final 27% program)
Scope: DOCS-ONLY release candidate. No code, no merge into main, no deploy,
no PR, no customer contact, no spend. Financial-action hold respected
throughout (no financial actions taken).

## 1. Source heads verified (before any merge)

Verified with `git rev-parse` and `git ls-remote origin` — all three matched
the brief exactly; nothing differed, so no stop was needed.

| Line | Branch | SHA (full) |
|---|---|---|
| Base (docs line) | `origin/docs/master-completion-report` | `f3761772c63c336214fdee5fa24384abf203fa5c` |
| P3 commercial | `origin/work/27pct-p3-commercial` | `231968036c0a86c7485e91f19cd7c6bd8ca7552d` |
| DOCS metrics | `origin/work/27pct-docs-metrics` | `6390453d939b98e1aa83c7c8d757a308a4de209d` |
| Production main (guard reference) | `origin/main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` |

Worktree: `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs`,
created fresh from `origin/docs/master-completion-report` on branch
`rc/27pct-docs-candidate`. The existing `master-report` worktree was not
touched. Root `.env` symlinked from the main checkout
(`~/workspace/ap-invoice-exception-agent/.env`), plus `apps/api/.venv` and
`apps/web/node_modules` symlinks (same pattern as the other worktrees).
Shared test DB + E2E ports held under the granted test slot for the whole
battery. Local Postgres cluster verified READY before testing
(`check_test_env.py`: `ap_invoice_dev` as `ap_invoice_app`).

Pre-merge check: both workstream branches share merge-base `f2ced52` with
the docs base, and their non-docs content is byte-identical to main
`23d622d` (`git diff 23d622d...<branch> -- ':!docs' ':!*.md'` empty for
both), so the merges could only move code forward to main's level, never
away from it. The two branches differ from each other in docs only
(54 files, all under `docs/`).

## 2. Merges (in order) — conflicts: NONE

No workstream commits were rewritten; merge commits only, each with
`[skip netlify]`.

1. **P3 first** — `git merge --no-ff origin/work/27pct-p3-commercial`
   - Merge commit: `f19c2d4` — "Merge P3 commercial docs
     (work/27pct-p3-commercial @ 2319680) into rc/27pct-docs-candidate
     [skip netlify]"
   - Result: clean, zero conflicts. Brought in `docs/commercial/*` (9 new),
     `docs/compliance/*` (18 new), `docs/operations/*` (10 new),
     `docs/demo/SALES_PACKAGE.md`, `docs/project/27PCT_P3_LOG.md`, plus the
     shared security-evidence / testing / CI files already at main's level.
2. **DOCS second** — `git merge --no-ff origin/work/27pct-docs-metrics`
   - Merge commit: `6207063` — "Merge DOCS metrics overhaul
     (work/27pct-docs-metrics @ 6390453) into rc/27pct-docs-candidate
     [skip netlify]"
   - Result: clean, zero conflicts. Brought in the reconciled core docs
     (`README.md`, `API.md`, `ARCHITECTURE.md`, `DATABASE.md`, `SETUP.md`,
     `TESTING.md`), `docs/adr/0001–0004,0007` + ADR README,
     `docs/project/27PCT_DOCS_LOG.md`, `docs/testing/COVERAGE-2026-11-22.md`,
     `docs/testing/PERFORMANCE-2026-11-22.md`.

Conflict/resolution table: empty — there were no conflicting files, no
manual resolutions, and no content decisions to record. The workstreams
were disjoint by design (P3 owns `docs/operations/*`, `docs/compliance/*`,
`docs/commercial/*`, `docs/demo/SALES_PACKAGE.md`; DOCS owns the core
root docs, `docs/adr/*`, `docs/testing/*`; the docs line owns
`docs/project/*`), and the files both touched identically
(`docs/security/*`, `docs/testing/COVERAGE-2026-11-18.md`,
`docs/testing/TEST_ENVIRONMENT.md`, CI workflows, `AGENTS.md`) carried
identical content on both sides.

## 3. Docs-only guard — PASS

`git diff --stat 23d622d...HEAD` (main `23d622d` → merge head `6207063`):

- **64 files changed, 12,159 insertions(+), 249 deletions(−).**
- **Non-docs paths in the diff: NONE.** Filtered with
  `git diff --name-only 23d622d...HEAD | grep -v -E '^(docs/|README\.md$|
  API\.md$|ARCHITECTURE\.md$|DATABASE\.md$|SETUP\.md$|TESTING\.md$|
  AGENTS\.md$)'` → empty (grep exit 1).
- Every changed file is under `docs/` or is one of the six root
  documentation files (`README.md`, `API.md`, `ARCHITECTURE.md`,
  `DATABASE.md`, `SETUP.md`, `TESTING.md`). No `apps/*`, `scripts/*`,
  `.github/*`, `Dockerfile`, or migration differs from main.
- Full file list: recorded in the verification log directory (see §5);
  the 64 paths are the union of the P3 set, the DOCS set, and the docs
  line's own `docs/project/*` (master report, scorecard, gates, ledger,
  GAP matrix — 78 gaps, already on the base).

Tree hash at merge completion (head `6207063`, before this record file):
`78005e6ffea6cda84b7ff81a4bc321f15b6c1766`
(`git rev-parse HEAD^{tree}` on `62070634f158558a67d48e0e34aad9f481486b1d`).
This record file is the sole addition after that tree; the final branch
HEAD SHA and final tree hash are reported in the coordinator handoff
(they necessarily include this file itself).

## 4. Verification battery — full regression confirmation

The tree differs from main only in docs, so results were expected to match
main's known numbers. Every count below is from a fresh full run on the
merged tree in this worktree, not assumed. `TMPDIR` was kept under the
project (`_rc4-tmp/`), per repo rules. No test was weakened or skipped to
pass; no merge-artifact fix was needed (nothing failed).

| # | Check | Result |
|---|---|---|
| 1 | Full API suite (`apps/api`, `PYTHONPATH=src .venv/bin/python -m pytest -q`) | **314 passed, 3 skipped, 0 failed** in 463.28s, exit 0 — exactly the main baseline (314/3) |
| 2a | Web vitest full run (`pnpm test`) | **129 passed, 0 failed; 21 test files passed** in 38.84s, exit 0 |
| 2b | `tsc --noEmit` | exit 0, no errors |
| 2c | ESLint (`pnpm lint`, whole web tree) | exit 0, no errors |
| 2d | `pnpm build` (no dev server running; ports 3000/8000 verified free first) | exit 0 |
| 3 | Full E2E suite, app role (`pnpm exec playwright test`, 10 specs) | **39 passed, 0 failed** in 12.1m, exit 0 |
| 4 | Docker gate (local mirror of `.github/workflows/docker-smoke.yml`, buildah) | **PASS** — see §4.1 |
| 5a | `ruff check src tests` | exit 0 — "All checks passed!" |
| 5b | `mypy src` | exit 0 — "Success: no issues found in 42 source files" |
| 6a | Secret scan (CI `secrets` job grep: private keys, `AKIA`, `sk-live-`, `ghp_`, `xox[baprs]-`) | **no matches**, exit 0 |
| 6b | Dependency audit (`pip-audit` in the API venv, as CI runs `uv run --with pip-audit pip-audit`) | **"No known vulnerabilities found"**, exit 0 |

### 4.1 Docker gate detail

Local procedure differs from CI only where the VM forces it (AGENTS.md):
containers cannot start via `docker` (sandbox blocks `setns(2)`), so the
image was built and run with `buildah --isolation=chroot
--storage-driver vfs`. Image: `localhost/ap-invoice-api:rc4-docs`
(`5ebe587892bf`).

- **Build:** first 3 attempts failed at `RUN uv sync --frozen --no-dev`
  with transient egress timeouts downloading wheels
  (`pydantic-core`, then `ormsgpack`, then `pypdfium2`, then
  `langgraph-sdk` — a different package each time; no code or lockfile
  fault). Fixed by mounting the host uv cache into the build
  (`--volume $HOME/.cache/uv:/root/.cache/uv`, 7.6 GB, already present):
  4th attempt built cleanly. Retries logged as `docker-build*.log`.
- **Fail-closed:** container started with no `DATABASE_URL` and no `.env`
  exits 1 with the superuser-guard message
  ("DATABASE_URL is the built-in superuser default…") — PASS.
- **Healthy start:** container started as the app role against the local
  `ap_invoice_test` DB; `/health` returned
  `{"status":"ok","service":"ap-invoice-api","llm_provider":"none",
  "erp_adapter":"mock","db":"up","schema_version":"v1+v2-applied"}` — PASS.
- **Role check:** inside the container,
  `SELECT current_user, rolsuper, rolbypassrls` →
  `('ap_invoice_app', False, False)` — PASS.
- Container removed afterwards; no stray processes or ports left behind
  (ports 3000/8000 verified free after the E2E run ended).

Buildah quirks found while mirroring the CI steps (recorded so the next
gate run does not rediscover them): `buildah run` takes no `--rm` flag;
it needs an explicit command (it ignores the image `CMD`); it defaults
to the `overlay` driver and must be told `--storage-driver vfs` on every
call; it needs `--isolation=chroot` to execute at all here; its first
argument is a *container*, not an image (`buildah from` first); and it
does **not** inherit host environment — `DATABASE_URL`/`APP_ENV` must be
passed with `--env`. The gate script used is kept with the logs
(`docker-gate.sh`).

### 4.2 Test-run side effects (restored, not committed)

The E2E run regenerated `apps/web/e2e/fixtures/clean-*.pdf` (13 files)
and `apps/web/tsconfig.tsbuildinfo` in the worktree. Both were restored
with `git checkout --` before this record was committed, so the pushed
branch contains exactly the merged tree plus this file. Untracked
`_rc4-tmp/`, `storage/`, and the `.venv`/`node_modules` symlinks were
never staged.

## 5. Logs

All logs live outside the repo (never committed) at
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs-logs/`:

- `api-full.log` — pytest, 314 passed / 3 skipped
- `api-ruff.log`, `api-mypy.log`
- `web-vitest.log` — 129 passed / 21 files
- `web-tsc.log`, `web-eslint.log`, `web-build.log`
- `e2e-full.log` — 39 passed
- `docker-build.log`, `docker-build-retry1/2/3.log`,
  `docker-build-cachemount.log` (successful build),
  `docker-fail-closed.log`, `docker-healthy.log`,
  `docker-role-check.log`, `docker-ctr.txt`, `docker-gate.sh`
- `secret-scan.log`, `pip-audit.log`
- `docs-only-file-list.txt` — the 64 changed paths vs main `23d622d`

## 6. Release package contents

The candidate branch `rc/27pct-docs-candidate` is the package: the docs
line at `f376177` (RC-3 record + GAP matrix, 78 gaps) plus, via the two
merge commits above,

- P3: `docs/commercial/*` (9), `docs/compliance/*` (19),
  `docs/operations/*` (10), `docs/demo/SALES_PACKAGE.md`,
  `docs/project/27PCT_P3_LOG.md`, shared security-evidence/testing files;
- DOCS: reconciled `README.md`, `API.md`, `ARCHITECTURE.md`,
  `DATABASE.md`, `SETUP.md`, `TESTING.md`; `docs/adr/*` (5 ADRs + README);
  `docs/project/27PCT_DOCS_LOG.md`;
  `docs/testing/COVERAGE-2026-11-22.md`,
  `docs/testing/PERFORMANCE-2026-11-22.md`;
- This record: `docs/project/RC4_DOCS_CANDIDATE.md`.

Nothing else. In particular: no application code, no migration, no
workflow, no config, and no dependency change versus main `23d622d`.

## 7. Rollback plan

- **Before any merge into a shared branch:** the candidate exists only
  as branch `rc/27pct-docs-candidate`. Rollback = do not merge it; the
  docs line is untouched at `f376177` and remains the line of record.
  Delete the branch locally and remotely if it is abandoned
  (`git branch -D rc/27pct-docs-candidate`,
  `git push origin --delete rc/27pct-docs-candidate`).
- **If merged later and a revert is needed:** revert the merge commits
  in reverse order with `git revert -m 1 <DOCS-merge>` then
  `git revert -m 1 <P3-merge>` (both are `--no-ff` merges with the docs
  line as first parent, so `-m 1` keeps the docs line). The pre-merge
  state is exactly `f376177` on `docs/master-completion-report`.
- **Verification artifacts:** the logs in §5 are outside the repo and
  are unaffected by any branch rollback; keep them for the release
  record.

## 8. Open items / failures left

**None.** Every battery item passed on the first full run except the
Docker image build, which failed 3 times on transient egress timeouts
and succeeded on the 4th attempt with the host uv cache mounted (§4.1)
— an environment flake, not a defect in the candidate. No pre-existing
defect was encountered, no test was weakened, and no fix to the merged
tree was needed.
