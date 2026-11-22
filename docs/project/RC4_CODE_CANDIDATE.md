# RC4 Code Candidate — PayableFix "Final 27%" Integration

**Branch:** `rc/27pct-code-candidate` (branch only — never merged to `main`)
**Base:** `origin/main` @ `23d622d` (Merge pull request #18, release/rc-3)
**Integrated by:** INTEGRATION-1 agent, 2026-11-22 ~22:18–23:30 PKT
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-code`
**Logs (outside the repo):** `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-logs/`
**Test slot:** held for the whole battery, released with the handoff
  (`TEST-SLOT-RELEASED: INTEGRATION-1`).

## 1. Source heads verified (before merging)

All three heads were verified with `git rev-parse` / `git fetch origin`
before any merge; all matched the brief exactly:

| Workstream | Branch | Head |
|---|---|---|
| Base | `origin/main` | `23d622d` |
| P0 security | `origin/work/27pct-p0-security` | `b732cb9ec7e781d87e2d6c1b96092de584625884` |
| P1 reliability | `origin/work/27pct-p1-reliability` | `f95a841c61f6631525303542f055343b849c7d04` |
| P2 MVP | `origin/work/27pct-p2-mvp` | `15ad5e0261ee3c8433d94a6b6fbcdede0daee502` |

## 2. Merges (in order: P0, then P1, then P2)

| # | Merge commit | Result |
|---|---|---|
| P0 | `163306c` Merge work/27pct-p0-security into rc/27pct-code-candidate [skip netlify] | Clean, 9 files, +1479/−10 |
| P1 | `4bdedd0` Merge work/27pct-p1-reliability into rc/27pct-code-candidate [skip netlify] | Clean, 15 files, +2701/−68 (auto-merged `services/erp_posting.py`, no manual resolution) |
| P2 | `20cd926` Merge work/27pct-p2-mvp into rc/27pct-code-candidate [skip netlify] | Clean, 14 files, +1759/−8 |

**Textual conflicts: NONE.** No file required manual conflict resolution;
no workstream commit was rewritten (merge commits only).

Merged tree vs `origin/main`: **37 files changed, 5939 insertions,
86 deletions.**

**Merged code tree (three merges, before this record):**
`git rev-parse HEAD^{tree}` = `d1b26b13266cec0eb05a8fa91da1e08450c64219`

The final branch HEAD SHA and its tree hash are in the INTEGRATION-1
handoff (`TEST-SLOT-RELEASED: INTEGRATION-1`); the HEAD SHA pins the
full tree including this record.

## 3. Verification results (full battery, merged tree)

### 3.1 API suite — 1 FAILED, 342 passed, 3 skipped (NOT GREEN)

- Command: `cd apps/api && PYTHONPATH=src .venv/bin/python -m pytest -q`
  (TMPDIR under the worktree; root `.env` symlinked from the main checkout)
- Result: **1 failed, 342 passed, 3 skipped, 281 warnings in 867.74 s**
- Log: `27pct-rc4-logs/api-full.log`
- The single failure is **OPEN-1** (see §5) — a genuine P0-vs-P1 semantic
  conflict, not a merge artifact. No test was weakened, skipped, or
  dropped to pass.

### 3.2 Web — GREEN

- Vitest full run: **22 test files, 137 tests, all passed** (40.79 s).
  Log: `27pct-rc4-logs/web-vitest.log`. (An earlier vitest run was cut off
  mid-flight by a VM/service restart with no summary; it was discarded and
  the full run was repeated from scratch.)
- `tsc --noEmit`: exit 0. Log: `27pct-rc4-logs/web-tsc.log`.
- ESLint on changed files (P2 frontend files, security-headers tests,
  both new E2E specs): exit 0. Log: `27pct-rc4-logs/web-eslint.log`.
- `pnpm build`: exit 0 (no dev server running, per the repo rule).
  Log: `27pct-rc4-logs/web-build.log`.

### 3.3 E2E full suite (app role) — GREEN, 46/46

- Command: `make e2e` (Playwright, 1 worker, all specs incl. the new
  `security-headers`, `login`, and `p2-frontend-fixes` specs).
- Result: **46 passed, 0 failed, 11.8 min.** Log: `27pct-rc4-logs/e2e-full.log`.
- First `make e2e` attempt failed at setup: the API server never came up
  under Playwright's webServer (auth.setup failed in 84 ms; login.spec
  then timed out). The run was stopped, the failure was reproduced, and
  the cause was transient: the VM/service restart at ~22:34 had wiped the
  apt PostgreSQL binaries (see §6) and the first post-recovery E2E launch
  raced that window. The API start path was verified manually in all
  variants (`uv run uvicorn` with and without `--reload`, direct venv
  python, and `scripts/e2e-servers.sh` standalone — all healthy), the
  servers were then started detached and verified healthy, and the full
  suite was re-run from scratch: **46/46 green**. The aborted first
  attempt is preserved in the same log file's earlier content only in
  part — the log was overwritten by the green rerun; the aborted run
  showed 3 failures (setup + 2 login timeouts), all caused by the API
  being down, none by app behaviour.

### 3.4 Docker gate — GREEN (buildah local equivalent)

Containers cannot start on this VM (sandbox blocks setns(2)); the repo's
documented local equivalent is `buildah --isolation=chroot
--storage-driver vfs` (AGENTS.md, `docs/deployment-architecture.md`
§Docker build verification). Image: `localhost/ap-invoice-api:rc4`,
id `2412a11d424b`, 561 MB.

- Build: exit 0. Three uncached attempts failed at STEP 9 (`uv sync`)
  on egress-proxy timeouts downloading wheels from
  `files.pythonhosted.org` (uvicorn, then langgraph-prebuilt, then
  httpx2 — progress each time). The successful build bind-mounted the
  host uv cache (`-v ~/.cache/uv:/root/.cache/uv`, a build-time cache
  only — the Dockerfile is unmodified and the install is still
  lockfile-pinned, so image content is unchanged). Logs:
  `27pct-rc4-logs/docker-build*.log`.
- Fail-closed: `buildah run` with no `DATABASE_URL` → exit 1 with the
  superuser-guard message ("DATABASE_URL is the built-in superuser
  default … The server will not silently connect as the Postgres
  superuser"). Log: `27pct-rc4-logs/docker-fail-closed.log`.
- Healthy start: container started with the app-role `DATABASE_URL`
  (chroot isolation, host network) → `/health`
  `{"status":"ok","service":"ap_invoice-api","llm_provider":"none",
  "erp_adapter":"mock","db":"up","schema_version":"v1+v2-applied"}`.
  Log: `27pct-rc4-logs/docker-healthy.log`.
- App-role check (mirror of `.github/workflows/docker-smoke.yml`):
  inside the container, `SELECT current_user, rolsuper, rolbypassrls`
  → `('ap_invoice_app', False, False)`. Confirmed.
- Working container removed afterwards; image retained locally.
  (Note: while the healthy container ran, its `buildah run` command
  line — including the app-role DATABASE_URL — was visible in `ps`
  output. The container was stopped immediately after the check; the
  password is the local synthetic app-role password, not a production
  credential. Future runs should prefer `--env-file` or a secret mount
  to keep the URL out of the process list.)

### 3.5 Lint / types (API) — GREEN

- `ruff check src tests`: exit 0, "All checks passed!".
  Log: `27pct-rc4-logs/api-ruff.log`.
- `mypy src`: exit 0, "Success: no issues found in 42 source files".
  Log: `27pct-rc4-logs/api-mypy.log`.

### 3.6 Secret scan + dependency scan — GREEN (with a retry note)

- Secret scan (exact CI job from `.github/workflows/ci.yml`: grep for
  private-key / `AKIA` / `sk-live-` / `ghp_` / `xox[baprs]-` patterns,
  excluding `.git`, `node_modules`, `.venv`, `.next`, `pnpm-lock.yaml`,
  `uv.lock`): **no matches — clean.** Log: `27pct-rc4-logs/secret-scan.log`.
- `pip-audit` (exact CI job: `uv run --with pip-audit pip-audit` in
  `apps/api`): the first two runs failed on PyPI read timeouts
  (`ReadTimeout: HTTPSConnectionPool(host='pypi.org', port=443)`,
  15 s default) — egress-proxy flakiness, not a finding. Retry with
  `--timeout 60`: **exit 0, "No known vulnerabilities found"**
  (cache-deserialization warnings only).
  Logs: `27pct-rc4-logs/pip-audit*.log`.

## 4. Financial-invariant confirmation

- **Decision guards:** P0's D-1/D-2 fixes (reject-then-approve, posting
  re-verification) and P1's F1 guard are all present in the merged tree
  and covered by their tests; the full API suite passes all of them
  except the single OPEN-1 conflict below. No guard was dropped,
  weakened, or silently resolved in any merge (zero textual conflicts).
- **Totals / currency fail-closed / SoD / audit:** P1's reliability
  tests and P0's adversarial tests for these areas pass on the merged
  tree (342 passed). The audit hash chain is exercised by the E2E
  audit spec (green) and the API suite.
- **No financial action was executed:** no posting to a real ERP (mock
  adapter only), no payment, no customer contact, no production data.
  All data synthetic.

## 5. OPEN ITEMS

### OPEN-1 (RESOLVED 2026-11-22 — Option A: approved is terminal): P0 vs P1 disagree on whether an approved invoice is correctable

> **Correction 2026-11-22 (Final 24% program):** this item is no longer
> a blocker. It was resolved by **Option A** — approved is terminal
> (keep P1's guard; P0's test updated to assert 409
> `INVOICE_TERMINAL`). The code candidate
> `rc/27pct-code-candidate-a` @ `8dcb9a9` carries P1's guard, and the
> old P0 test (`test_correcting_approved_invoice_clears_approved_status_and_blocks_posting`,
> expecting 200) was replaced by
> `test_correcting_approved_invoice_is_refused_409_and_state_unchanged`
> in `test_p0_adversarial.py`, which asserts the 409 and the unchanged
> state. The 342/3/1 numbers below are the historical RC4 run's
> record, not the current candidate's — the current numbers come from
> the Final 24% battery. What Option A created instead is gap N-01:
> there is still no genuine-correction workflow for an approved
> invoice (a founder decision, not an engineering gap).

- **Failing test:** `apps/api/tests/integration/test_p0_adversarial.py::test_correcting_approved_invoice_clears_approved_status_and_blocks_posting`
- **Observed (merged tree):** `PATCH /api/v1/invoices/{id}/fields` on an
  approved invoice returns **409 `INVOICE_TERMINAL`** ("Invoice in
  status 'approved' cannot be corrected."). The test expects 200, the
  invoice to drop back to `exception`, and posting then refused with
  409 `CONFLICT`.
- **Root cause — a cross-workstream semantic conflict, not a merge
  artifact:** the merge was textually clean because P0 never touched
  `patch_invoice_fields`.
  - `origin/main` (23d622d) `services/invoices.py::patch_invoice_fields`:
    only `posted`/`rejected` are terminal; **approved is correctable
    by design** (correction re-runs the match, drops the invoice to
    `exception`; the correction is written to the audit trail as
    `invoice_fields_updated`). P0's D-4 finding records this as
    by-design and its adversarial test asserts it; P0's branch
    verification was **336 passed, 3 skipped, 0 failed**.
  - P1 `services/invoices.py::patch_invoice_fields`: **`approved`
    joins the terminal set** (same 409), plus a `FOR UPDATE` row lock.
    P1's log (F1) calls the main behaviour a defect — "an approved
    invoice lost its approval with no reversal record" — and notes
    `rematch_invoice` already refused approved invoices, so the two
    paths disagreed. P1's own test
    `test_p1_reliability.py::test_patch_approved_invoice_refused_409`
    asserts the new behaviour, and P1's log explicitly flags "what
    should happen when an approved invoice genuinely needs correction
    is a founder decision (see 'Founder decisions needed')".
  - Both tests cannot pass simultaneously; the merged tree carries
    P1's stricter guard (it is the code that merged) and P0's test
    fails against it.
- **Why INTEGRATION-1 did not resolve it:** either resolution drops
  something a verified workstream asserted — keeping P1's guard means
  weakening/deleting a P0 adversarial test (forbidden: "do not weaken
  tests to pass"), and reverting to main's behaviour means dropping
  P1's F1 guard (forbidden: "never silently drop a guard"). This is a
  design decision about a financial invariant (whether an approved
  invoice's figures may be changed after approval, and if so by what
  workflow), which belongs to the coordinator/founder. P1's framing
  ("silently un-approved … with no reversal record") is also
  contestable: corrections write `invoice_fields_updated` audit events
  and the invoice drops to `exception`, so posting is refused until a
  human re-approves (which P0's D-2 posting re-verification enforces).
- **What unblocks it:** a founder/coordinator ruling on ONE of:
  (a) approved is terminal (keep P1's guard; P0's test is updated to
  assert 409 `INVOICE_TERMINAL` on correction of an approved invoice),
  or (b) approved is correctable with re-approval (revert P1's guard
  change in `patch_invoice_fields` to posted/rejected only, keeping
  the `FOR UPDATE` lock; P1's `test_patch_approved_invoice_refused_409`
  is updated to assert the correction-then-re-approval flow). After
  the ruling, the affected FULL API suite must be re-run before any
  green claim.
- **Evidence:** `27pct-rc4-logs/api-full.log` (failure block at
  `test_correcting_approved_invoice_clears_approved_status_and_blocks_posting`,
  `assert 409 == 200`); `docs/project/27PCT_P0_LOG.md` D-4;
  `docs/project/27PCT_P1_LOG.md` F1 + "Founder decisions needed".

### OPEN-2 (environment, not code): none outstanding

- The VM restart at ~22:34 PKT wiped the apt PostgreSQL binaries
  (recurring — see §6); recovered by reinstall, cluster healthy, both
  DBs READY. The E2E first-attempt failure caused by that window is
  documented in §3.3. No code impact.

## 6. Environment notes (recovery performed during this task)

- **VM/service restart ~22:34 PKT** wiped `/usr/lib/postgresql/16/bin`
  (binaries) and interrupted a vitest run mid-flight; the `postgres`
  OS user (uid 999) and `.pgdata` (owned 999:993) survived.
  Recovery (documented AGENTS.md path): `apt-get update` (~13 min
  through the proxy — do not kill it) + `apt-get install -y
  postgresql-16 postgresql-client-16`; the fresh install did NOT
  auto-start a shadowing system cluster (verified `down`); `bash
  scripts/db-start.sh` from the main checkout recovered the project
  cluster; `check_test_env.py` reports both `ap_invoice_dev` and
  `ap_invoice_test` READY as `ap_invoice_app`.
- `buildah` was also missing after the restart; installed via apt
  (`buildah 1.33.7`) for the Docker gate (§3.4).
- The worktree shares the main checkout's cluster (no `.pgdata` in the
  worktree); `db-start.sh` from the worktree is a no-op while port
  5432 is already up, so E2E global setup worked from the worktree.
- Worktree symlinks (never committed): root `.env`, `apps/api/.venv`,
  `apps/web/node_modules` → main checkout. E2E fixture PDFs and
  `tsconfig.tsbuildinfo` were re-generated by the runs and restored
  with `git checkout --` before this record; the `storage/` runtime
  dir created by the runs was removed. Final `git status` is clean
  except the two symlinks.

## 7. Release package contents (candidate branch)

- `rc/27pct-code-candidate` = `origin/main` (23d622d) + P0 + P1 + P2
  merges + this record. 37 files changed vs main (+5939/−86).
- P0: adversarial security tests, auth/ERP-posting/exceptions guards,
  security-headers E2E spec, `docs/security/AUDIT_27PCT.md`,
  `docs/project/27PCT_P0_LOG.md`.
- P1: reliability fixes (ERP adapter failure recording, `FOR UPDATE`
  locks, approved-terminal guard — see OPEN-1), reliability tests,
  ERP/recovery docs, restore drill, `docker-smoke.yml`.
- P2: frontend fixes + tests, demo docs + walkthrough, OCR eval +
  eval harness (`eval/run_27pct.py`, `eval/generator_27pct.py`),
  `docs/project/FINANCIAL_POLICY_OPTIONS.md` (policy paper — options
  only, no decision taken).
- No production deploy, no PR, no merge to main, no customer contact,
  no spend ($0).

## 8. Rollback plan

- The candidate is a **branch only**; nothing was merged to `main`,
  nothing was deployed, no PR was opened. **Rollback = do not merge.**
- If the branch is merged later and a revert is needed, revert the
  merge commit(s) (`git revert -m 1 <merge-sha>`), in reverse order
  P2 → P1 → P0; each workstream is one merge commit, so each reverts
  independently.
- Database: no migration is added by any of the three workstreams
  (no new files under `supabase/migrations/` in the merged tree), so
  there is no schema rollback. The dev/test databases were only
  re-seeded by the E2E runs (standard seed data).
- Environment: the local image `localhost/ap-invoice-api:rc4` and the
  buildah storage are local-only artifacts; remove with
  `buildah rmi localhost/ap-invoice-api:rc4` if no longer needed.

## 9. Verdict

> **Correction 2026-11-22:** the open blocker named here (OPEN-1) is
> resolved — see §5. This verdict describes the RC4 candidate at the
> time of its run (342/3/1); it does not describe the current code
> candidate, whose verdict comes from the Final 24% battery.

**Candidate branch is built and verified except for one open blocker:**
the full battery is green everywhere (web 137/137, E2E 46/46, ruff,
mypy, tsc, eslint, build, secret scan, pip-audit, Docker gate) **except
the API suite, which is 342 passed / 3 skipped / 1 failed on OPEN-1**,
a P0-vs-P1 design conflict on whether an approved invoice may be
corrected. No completion claim is made for the API suite; the candidate
must not be called green until a founder/coordinator ruling resolves
OPEN-1 and the affected full API suite is re-run.
