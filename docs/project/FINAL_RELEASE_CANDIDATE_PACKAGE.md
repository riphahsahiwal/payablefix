# PayableFix — Final Release Candidate Package ("Final 27%" program)

**Date:** 2026-11-22. **Base:** `main` @ `23d622d` (RC-3, released
2026-11-22). **Spend:** $0. **Status:** three candidates — docs
GREEN (`0b51182`), code `031c68d` NOT GREEN (superseded, was blocked
on OPEN-1), code-a `8dcb9a9` GREEN (OPEN-1 resolved, Option A).
Nothing here is merged, deployed, or PR'd. Each candidate needs a
separate founder approval naming its exact commit before any merge
or deploy.

**Limitation that applies to both candidates:** `ci.yml` triggers on
`main` pushes and PRs only, so branch pushes trigger no CI. All
verification below is LOCAL-only. There are NO CI run IDs for either
candidate. A PR (or a merge) is what would produce CI evidence; until
then, the local batteries below are the evidence.

---

## Candidate 1 — Code candidate (NOT GREEN — blocked on OPEN-1)

| Field | Value |
|---|---|
| Branch | `rc/27pct-code-candidate` |
| Head SHA | `031c68d` (full `031c68d6b26b9a9c913abcb8db5964557823ecde`) |
| Tree hash | `d12fa3d3` (full `d12fa3d3340b55e6130e407e88d20e09f34f5a59`) |
| Base | `origin/main` @ `23d622d` |
| Merges | P0 `163306c`, P1 `4bdedd0`, P2 `20cd926` (merge commits only; no workstream commit rewritten) |
| Diff vs `main` | **38 files, +6,231/−86** (merged tree before the record file: 37 files, +5,939/−86; the record file adds 292 lines) |
| Textual conflicts | **NONE** — no file required manual conflict resolution |
| Migrations | NONE added (no new files under `supabase/migrations/`) — no schema rollback needed |
| Record | `docs/project/RC4_CODE_CANDIDATE.md` (292 lines) |
| Logs | `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-logs/` |
| Integrated | 2026-11-22 ~22:18–23:30 PKT (test slot held for the whole battery, released with the handoff) |

### Source heads (verified before merging)

| Workstream | Branch | Head |
|---|---|---|
| P0 security | `origin/work/27pct-p0-security` | `b732cb9ec7e781d87e2d6c1b96092de584625884` |
| P1 reliability | `origin/work/27pct-p1-reliability` | `f95a841c61f6631525303542f055343b849c7d04` |
| P2 MVP | `origin/work/27pct-p2-mvp` | `15ad5e0261ee3c8433d94a6b6fbcdede0daee502` |

All three matched the brief exactly (`git rev-parse` / `git fetch
origin` before any merge). Re-verified by the final-docs agent with
`git ls-remote origin`.

### What it contains

- **P0** (9 files, +1,479/−10): adversarial security tests (22),
  auth/ERP-posting/exceptions guards (D-1/D-2/D-3 fixes), the D-4
  correction-FK fix, security-headers E2E spec, `docs/security/
  AUDIT_27PCT.md`, `docs/project/27PCT_P0_LOG.md`.
- **P1** (15 files, +2,701/−68): reliability fixes (ERP adapter failure
  recording, `FOR UPDATE` locks, approved-terminal guard — see
  OPEN-1), 7 reliability tests, ERP/recovery docs, restore drill,
  `docker-smoke.yml` trigger paths.
- **P2** (14 files, +1,759/−8): 5 frontend fixes + tests, demo docs +
  walkthrough, OCR eval + eval harness (`eval/run_27pct.py`,
  `eval/generator_27pct.py`, `eval/_ocr_worker_27pct.py`),
  `docs/project/FINANCIAL_POLICY_OPTIONS.md` (options only — no
  decision taken).

### Full verification table (merged tree, fresh runs)

| # | Check | Result |
|---|---|---|
| 1 | Full API suite (`pytest -q`, 867.74 s) | **342 passed / 1 FAILED / 3 skipped** — NOT GREEN. The failure is OPEN-1 (below). Log `api-full.log` (tail verified by the final-docs agent). No test was weakened, skipped, or dropped to pass. |
| 2a | Web vitest (full run) | **137/137** (22 files, 40.79 s) — GREEN. (An earlier run was cut off by VM restart #13 with no summary; discarded, full run repeated from scratch.) |
| 2b | `tsc --noEmit` | exit 0 — GREEN. |
| 2c | ESLint (changed files + both new E2E specs) | exit 0 — GREEN. |
| 2d | `pnpm build` (no dev server running) | exit 0 — GREEN. |
| 3 | Full E2E, app role (`make e2e`, 1 worker) | **46 passed / 0 failed** (11.8 min) — GREEN. First attempt failed at setup (API never came up — VM restart #13 at ~22:34 had wiped the PG binaries; the run raced that window). Cause reproduced, servers verified healthy manually, full suite re-run from scratch: 46/46. The aborted run's log was overwritten by the green rerun (it showed 3 failures: setup + 2 login timeouts, all caused by the API being down). |
| 4 | Docker gate (buildah local equivalent) | GREEN. Image `localhost/ap-invoice-api:rc4` (id `2412a11d424b`, 561 MB). Build exit 0 (3 uncached attempts failed at STEP 9 on egress-proxy timeouts; the successful build bind-mounted the host uv cache — Dockerfile unmodified, install still lockfile-pinned). Fail-closed: no `DATABASE_URL` → exit 1 with the superuser-guard message. Healthy start: `/health` ok (`db: up`, `schema_version: v1+v2-applied`, `llm_provider: none`, `erp_adapter: mock`). App-role check: `('ap_invoice_app', False, False)`. Working container removed afterwards; image retained locally. (While the healthy container ran, its `buildah run` command line — including the app-role DATABASE_URL — was visible in `ps`; the container was stopped immediately after. Future runs should prefer `--env-file` or a secret mount.) |
| 5a | `ruff check src tests` | exit 0 — GREEN. |
| 5b | `mypy src` | exit 0, 42 source files — GREEN. |
| 6a | Secret scan (exact CI `secrets`-job patterns) | No matches — GREEN. |
| 6b | `pip-audit` | First two runs failed on PyPI read timeouts (egress-proxy flakiness, not a finding); retry with `--timeout 60`: **"No known vulnerabilities found"** — GREEN. |

### OPEN-1 — the blocker (full detail in the execution report §23)

Failing test: `test_p0_adversarial.py::test_correcting_approved_
invoice_clears_approved_status_and_blocks_posting`. On the merged tree,
`PATCH /api/v1/invoices/{id}/fields` on an approved invoice returns
409 `INVOICE_TERMINAL`; the test expects 200 + drop to `exception` +
posting refused. Root cause: P0 says approved is CORRECTABLE by design
(main behaviour; correction re-runs the match, audited as
`invoice_fields_updated`); P1 made approved TERMINAL (same 409) +
`FOR UPDATE` lock, calling the main behaviour a defect. Not a merge
artifact (clean merge; P0 never touched `patch_invoice_fields`). P2's
policy paper does NOT decide this.

**Ruling needed — ONE of:** (a) approved terminal (keep P1's guard,
update P0's test to assert 409) or (b) approved correctable with
re-approval (revert P1's guard change only, keep the lock, update P1's
test). **After the ruling, re-run the affected FULL API suite before
any green claim.** Do not reuse this battery for a changed tree — the
ruling changes code or tests, so the candidate gets a new head, a new
tree hash, and a fresh full battery.

### Rollback plan (code candidate)

- **Before any merge:** the candidate exists only as a branch.
  Rollback = do not merge. Delete the branch locally and remotely if
  abandoned (`git branch -D rc/27pct-code-candidate`,
  `git push origin --delete rc/27pct-code-candidate`).
- **If merged later and a revert is needed:** revert the merge
  commits in reverse order with `git revert -m 1 <merge-sha>`,
  P2 → P1 → P0 (`20cd926`, then `4bdedd0`, then `163306c`). Each
  workstream is one merge commit, so each reverts independently.
- **Database:** no migration is added, so there is no schema rollback.
  The dev/test databases were only re-seeded by the E2E runs
  (standard seed data).
- **Environment:** the local image `localhost/ap-invoice-api:rc4` and
  the buildah storage are local-only artifacts; remove with
  `buildah rmi localhost/ap-invoice-api:rc4` if no longer needed.

### Verdict

**NOT GREEN. Must not be called green, merged, or released** until
OPEN-1 is ruled on and the affected full API suite is re-run green on
the new head. **Superseded by Candidate 1A below** — do not merge
`031c68d`.

---

## Candidate 1A — Code candidate (GREEN — OPEN-1 resolved, Option A)

| Field | Value |
|---|---|
| Branch | `rc/27pct-code-candidate-a` |
| Head SHA | `8dcb9a9` (full `8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`) |
| Tree hash | `7936da8c` (full `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`) |
| Base | `rc/27pct-code-candidate` @ `031c68d` (itself from `origin/main` @ `23d622d`) |
| Parent | `031c68d` — one commit on top, no rebase, no history rewrite |
| Diff vs `main` @ `23d622d` | **40 files, +6,521/−86** |
| Diff vs `031c68d` | **5 files, +298/−8** (Option A only: guard comments, test rewrite + 3 new tests, ADR-0008, ADR index, policy-paper §21) |
| Textual conflicts | **NONE** — single commit on top of `031c68d`, no merge |
| Migrations | NONE added (no new files under `supabase/migrations/`) — no schema rollback needed |
| Record | This package (Candidate 1A); ADR-0008 on the branch; `docs/project/FINANCIAL_POLICY_OPTIONS.md` §21 |
| Logs | `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-open1a-logs/` |
| Integrated | 2026-11-22 ~10:30–12:30 PKT (test slot held for the whole battery; one VM replacement mid-verification — the affected API run was re-run from scratch, see below) |

### OPEN-1 resolution (founder ruling 2026-11-22: Option A — approved terminal)

- **Ruling:** approved invoices are TERMINAL for direct corrections.
- **Implementation:** P1's terminal guard + `FOR UPDATE` lock kept as
  the code (no behaviour change — the guard was already on the
  branch); Option A policy comment at the `patch_invoice_fields`
  guard + pointer at the `rematch_invoice` guard, both pointing to
  ADR-0008.
- **Tests:** the failing P0 test was rewritten (renamed
  `test_correcting_approved_invoice_is_refused_409_and_state_unchanged`)
  to assert PATCH approved → 409 `INVOICE_TERMINAL`, status stays
  `approved` on API + direct DB read-back (row byte-identical),
  approvals intact (2), no `invoice_fields_updated` event, and the
  invoice then still posts 200 (approval record still valid). 3 new
  tests: rematch approved → 409; non-approved correction still
  succeeds + rematches; Admin correction of approved → 409 (no
  bypass). The other 21 adversarial tests still pass (file 25/25).
  No security assertion was weakened — the old test's assertion
  (correction of an approved invoice must not corrupt state) is now
  asserted more strongly (the correction is refused outright and the
  state is proven unchanged).
- **Mutation-path audit (9 paths):** `patch_invoice_fields` BLOCKS
  409 (terminal set `posted`/`rejected`/`approved`, guard before any
  mutation, `FOR UPDATE` lock, no role parameter → no Admin bypass);
  `rematch_invoice` BLOCKS 409 (same terminal set + lock);
  re-extraction provably cannot alter (no re-extraction endpoint
  exists; extraction runs only at upload); no other field/status/
  correction endpoints exist (route grep); upload-duplicate BLOCKS
  409 before any insert; ERP posting is the NORMAL flow and intact
  (only `approved` invoices post; posting-time re-verification
  enforced); exception decisions on an approved invoice are terminal
  (409 `CONFLICT` or idempotent replay, no mutation); admin-only
  settings PUT touches no invoice rows; MCP store is read-only +
  audit insert. Security re-review: no high-confidence
  vulnerabilities identified in the guard change.
- **Docs on the branch:** ADR-0008 (`docs/adr/0008-approved-invoices-
  terminal.md`, decision + rejected alternatives (b) correctable-with-
  re-approval and (c) silent reopen + future-workflow requirements +
  posted corrections as a separate workflow); policy paper §21
  "Approved-invoice correction (OPEN-1 — DECIDED 2026-11-22)".
- **Runtime notice:** an execution-risk notice fired on the original
  `git worktree add` result; the founder explicitly authorized
  proceeding in this worktree in plain words (2026-11-22 10:07 PKT)
  after the notice was inspected and recorded
  (`~/workspace/27pct-open1a-security-notice-record.md`); no genuine
  threat was identified. If a new threat appears, work stops.

### What it contains (vs `main` @ `23d622d`)

Everything in Candidate 1 (P0 + P1 + P2, 38 files) plus the Option A
delta (5 files): the guard comments, the rewritten + 3 new adversarial
tests, ADR-0008 + ADR index, policy-paper §21. No other behaviour
change vs `031c68d`.

### Full verification table (new head `8dcb9a9`, fresh runs)

| # | Check | Result |
|---|---|---|
| 1 | Full API suite (`pytest -q`, 942.30 s) | **346 passed / 3 skipped / 0 failed**, exit 0 — GREEN. (The first attempt was killed at ~41% by a VM replacement that wiped the PG binaries + user; environment recovered per repo procedure and the suite was re-run from scratch — the 346/3/0 above is the clean re-run, not the partial run.) Log `api-full.log` (tail verified by the coordinator). |
| 1a | Adversarial file (`test_p0_adversarial.py`) | **25 passed / 0 failed** (356 s) — GREEN. Log `adversarial-full.log`. |
| 1b | Restricted-role RLS tests (targeted re-run) | **21 passed** (`test_rls.py` 5, `test_rls_app_role.py` 12, `test_db_role.py` 4), exit 0 — GREEN. Also inside the full suite (0 failed overall). Log `rls-restricted-role.log`. |
| 2a | Web vitest (full run) | **137 passed / 0 failed** (22 files, 71.25 s) — GREEN. Log `web-vitest.log`. |
| 2b | `tsc --noEmit` | exit 0, no errors — GREEN. Log `web-tsc.log` (empty). |
| 2c | ESLint | exit 0 — GREEN. Log `web-eslint.log`. |
| 2d | `pnpm build` (no dev server running; ports verified free) | exit 0 — GREEN. Log `web-build.log`. |
| 3 | Full E2E, app role (`pnpm exec playwright test`, 46 specs) | **46 passed / 0 failed** (19.9 min), exit 0 — GREEN, **single clean run, no reruns** (0 "flaky"/"retry" markers in the log; 46 ✓). Log `e2e-full.log`. |
| 4 | Docker gate (buildah local equivalent) | GREEN. Image `localhost/ap-invoice-api:rc4-open1a`, ID `e98d6e98fe44f97712461804152a8ea07c42a0476659f690a7b6af4b37423359`, 561 MB. Build exit 0 (proxy build-args + host uv cache mount; `buildah run` takes a container ID — `from` → `run` flow; env file copied with `chmod 644` via `--user 0`; app-role DATABASE_URL passed via env file, never on a command line; file + working container deleted afterwards). Fail-closed: no `DATABASE_URL` → exit 1 with the superuser-guard message. Healthy start: `/health` ok (`db: up`, `schema_version: v1+v2-applied`, `llm_provider: none`, `erp_adapter: mock`). App-role check: `('ap_invoice_app', False, False)`. Logs `docker-build.log`, `docker-fail-closed.log`, `docker-healthy.log`. |
| 5a | `ruff check src tests` | exit 0, "All checks passed!" — GREEN. Log `api-ruff.log`. |
| 5b | `mypy src` | exit 0, "no issues found in 42 source files" — GREEN. Log `api-mypy.log`. |
| 6a | Secret scan (exact CI `secrets`-job patterns) | No matches (empty log) — GREEN. Log `secret-scan.log`. |
| 6b | `pip-audit` (exact CI form) | **"No known vulnerabilities found"**, exit 0 — GREEN. Log `pip-audit.log`. |
| 7 | State invariance (Option A) | The 4 Step-2 tests (renamed + 3 new), all passing; DB read-back + audit-count evidence in-test. Logs `adversarial-new4.log`, `adversarial-full.log`. |

### Deployment implications (from the diff vs `main` @ `23d622d`)

- **`apps/api` changed** (`services/invoices.py`, `services/erp_posting.py`,
  `services/exceptions.py`, `api/invoices.py`, `auth.py`, `integrations/
  erp.py`, `services/repo.py` + tests) → **a Render redeploy IS required**
  (production backend is `804e36f`; the candidate's backend differs).
- **Shipped web code changed** (`app/(app)/exceptions/[id]/page.tsx`,
  `app/(app)/invoices/page.tsx`, `app/(app)/page.tsx`, `lib/api.ts`) →
  **a Netlify publish IS required: 15 credits.** Balance last verified
  192.8/300 (2026-11-22 00:42 PKT) → 177.8 remaining after one publish.
  Re-read the balance before publishing; treat a <30-min-old reading as
  provisional. Auto-publishing stays LOCKED; publish the built deploy
  via the dashboard after backend verification, per the RC-2/RC-3
  pattern.
- **No migrations** → no schema change, no migration rollback.
- **Deployment order:** Render redeploy FIRST (verify `/health` +
  read-only smoke), then Netlify publish, then hosted smoke checks
  (read-only, SELECT-only count verification before and after).
  Hold stays in force until separately lifted.

### Rollback plan (Candidate 1A)

- **Before any merge:** the candidate exists only as a branch.
  Rollback = do not merge. Delete the branch locally and remotely if
  abandoned (`git branch -D rc/27pct-code-candidate-a`,
  `git push origin --delete rc/27pct-code-candidate-a`). The parent
  `031c68d` remains as the pre-Option-A record.
- **If merged later and a revert is needed:** revert the merge commit
  with `git revert -m 1 <merge-sha>`. (Candidate 1A is a single commit
  on top of `031c68d`, so a merge of it is one merge commit; reverting
  it restores `031c68d`'s tree exactly.)
- **Database:** no migration is added, so there is no schema rollback.
  The dev/test databases were only re-seeded by the E2E runs
  (standard seed data).
- **Environment:** the local image `localhost/ap-invoice-api:rc4-open1a`
  and the buildah storage are local-only artifacts; remove with
  `buildah rmi localhost/ap-invoice-api:rc4-open1a` if no longer needed.

### Verdict

**GREEN — mergeable, subject to founder approval naming `8dcb9a9`.**
OPEN-1 is resolved (Option A) and the full battery is green on the new
head. Do not merge `031c68d` — merge `8dcb9a9` instead.

---

## Candidate 2 — Docs candidate (GREEN — mergeable, subject to founder approval)

| Field | Value |
|---|---|
| Branch | `rc/27pct-docs-candidate` |
| Head SHA | `0b51182` (full `0b5118291ebf779f14893921503268ae52e0d211`) |
| Tree hash | `4461c942` (full `4461c9429d3d2b417441d3592bd188866346865b`) |
| Base | `origin/docs/master-completion-report` @ `f376177` (GAP matrix + RC-3 record) |
| Production-main reference | `origin/main` @ `23d622d` (guard reference — the diff below is measured against it) |
| Merges | P3 `f19c2d4`, DOCS `6207063` (`--no-ff`, merge commits only) |
| Diff vs `main` @ `23d622d` | **65 files, +12,385/−249** (at merge head `6207063`, before the record file: 64 files, +12,159/−249; the record file adds 226 lines) |
| Textual conflicts | **NONE** — no conflicting files, no manual resolutions, no content decisions |
| Migrations / code / config | NONE — docs only (see guard below) |
| Record | `docs/project/RC4_DOCS_CANDIDATE.md` (226 lines) |
| Logs | `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs-logs/` |
| Integrated | 2026-11-22 23:24–~00:05 PKT (test slot held for the whole battery, released with the handoff) |

### Source heads (verified before merging)

| Line | Branch | SHA (full) |
|---|---|---|
| Docs base | `origin/docs/master-completion-report` | `f3761772c63c336214fdee5fa24384abf203fa5c` |
| P3 commercial | `origin/work/27pct-p3-commercial` | `231968036c0a86c7485e91f19cd7c6bd8ca7552d` |
| DOCS metrics | `origin/work/27pct-docs-metrics` | `6390453d939b98e1aa83c7c8d757a308a4de209d` |
| Production main (guard reference) | `origin/main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` |

All matched the brief exactly (`git rev-parse` + `git ls-remote
origin`). Pre-merge check: both workstream branches share merge-base
`f2ced52` with the docs base, and their non-docs content is
byte-identical to main `23d622d`, so the merges could only move code
forward to main's level, never away from it. The two branches differ
from each other in docs only (54 files, all under `docs/`). Tree hash
at merge completion (head `6207063`, before the record file):
`78005e6ffea6cda84b7ff81a4bc321f15b6c1766`.

### What it contains

- **P3** (39 files, +4,184 lines): `docs/commercial/*` (9),
  `docs/compliance/*` (18), `docs/operations/*` (10),
  `docs/demo/SALES_PACKAGE.md`, `docs/project/27PCT_P3_LOG.md`, plus
  shared security-evidence / testing files already at main's level.
  (Note: the INT-2 record says compliance (19 new); the verified count
  is 18 — see the execution report §28.)
- **DOCS** (15 files, +1,558/−249): reconciled `README.md`, `API.md`,
  `ARCHITECTURE.md`, `DATABASE.md`, `SETUP.md`, `TESTING.md`;
  `docs/adr/` 0001–0004 + 0007 + ADR README;
  `docs/project/27PCT_DOCS_LOG.md`;
  `docs/testing/COVERAGE-2026-11-22.md`,
  `docs/testing/PERFORMANCE-2026-11-22.md`.
- **Docs line** (base `f376177`): `docs/project/` master report,
  scorecard, gates, ledger, GAP matrix (78 gaps).
- This record: `docs/project/RC4_DOCS_CANDIDATE.md`.

### Docs-only guard — PASS

`git diff --stat 23d622d...HEAD` (merge head `6207063`): 64 files,
+12,159/−249, **non-docs paths: NONE** (filter for non-`docs/` /
non-root-doc paths returned empty). Every changed file is under
`docs/` or one of the six root documentation files (`README.md`,
`API.md`, `ARCHITECTURE.md`, `DATABASE.md`, `SETUP.md`, `TESTING.md`).
No `apps/*`, `scripts/*`, `.github/*`, `Dockerfile`, or migration
differs from main. Full file list: `docs-only-file-list.txt` in the
log directory. At branch HEAD `0b51182` (verified by the final-docs
agent): 65 files, +12,385/−249.

### Full verification table (merged tree, fresh full runs)

The tree differs from main only in docs, so results were expected to
match main's known numbers. Every count is from a fresh full run on
the merged tree, not assumed. No test was weakened or skipped to pass;
no merge-artifact fix was needed (nothing failed).

| # | Check | Result |
|---|---|---|
| 1 | Full API suite (`pytest -q`) | **314 passed / 3 skipped / 0 failed** (463.28 s, exit 0) — exactly the main baseline (314/3). Log tail verified by the final-docs agent. |
| 2a | Web vitest full run (`pnpm test`) | **129 passed / 0 failed** (21 files, 38.84 s). |
| 2b | `tsc --noEmit` | exit 0, no errors. |
| 2c | ESLint (`pnpm lint`, whole web tree) | exit 0, no errors. |
| 2d | `pnpm build` (no dev server running; ports verified free first) | exit 0. |
| 3 | Full E2E, app role (`pnpm exec playwright test`, 10 specs) | **39 passed / 0 failed** (12.1 min). |
| 4 | Docker gate (local mirror of `docker-smoke.yml`, buildah) | PASS. Image `localhost/ap-invoice-api:rc4-docs` (`5ebe587892bf`). Build: first 3 attempts failed at `RUN uv sync --frozen --no-dev` on transient egress timeouts (a different package each time — no code or lockfile fault); 4th attempt built cleanly with the host uv cache mounted (7.6 GB). Fail-closed: no `DATABASE_URL` → exit 1 with the superuser-guard message. Healthy start as the app role: `/health` ok. Role check: `('ap_invoice_app', False, False)`. Container removed; ports verified free afterwards. |
| 5a | `ruff check src tests` | exit 0 — "All checks passed!" |
| 5b | `mypy src` | exit 0 — "Success: no issues found in 42 source files" |
| 6a | Secret scan (CI `secrets`-job grep) | No matches, exit 0. |
| 6b | Dependency audit (`pip-audit`, as CI runs it) | "No known vulnerabilities found", exit 0. |

Buildah quirks found while mirroring the CI steps (recorded so the
next gate run does not rediscover them): `buildah run` takes no `--rm`
flag; it needs an explicit command (it ignores the image `CMD`); it
defaults to the `overlay` driver and must be told `--storage-driver
vfs` on every call; it needs `--isolation=chroot` to execute at all
here; its first argument is a *container*, not an image (`buildah
from` first); it does not inherit host environment — `DATABASE_URL` /
`APP_ENV` must be passed with `--env`. The gate script used is kept
with the logs (`docker-gate.sh`).

Test-run side effects (restored, not committed): the E2E run
regenerated `apps/web/e2e/fixtures/clean-*.pdf` (13 files) and
`apps/web/tsconfig.tsbuildinfo`; both were restored with
`git checkout --` before the record commit, so the pushed branch
contains exactly the merged tree plus the record file.

### Open items / failures left

**None.** Every battery item passed on the first full run except the
Docker image build (3 transient egress timeouts, 4th attempt clean —
an environment flake, not a defect in the candidate). No pre-existing
defect was encountered, no test was weakened, and no fix to the merged
tree was needed.

### Rollback plan (docs candidate)

- **Before any merge:** the candidate exists only as a branch.
  Rollback = do not merge. The docs line is untouched at `f376177`
  and remains the line of record. Delete the branch locally and
  remotely if abandoned (`git branch -D rc/27pct-docs-candidate`,
  `git push origin --delete rc/27pct-docs-candidate`).
- **If merged later and a revert is needed:** revert the merge commits
  in reverse order with `git revert -m 1 <DOCS-merge>` then
  `git revert -m 1 <P3-merge>` (`6207063`, then `f19c2d4`). Both are
  `--no-ff` merges with the docs line as first parent, so `-m 1`
  keeps the docs line. The pre-merge state is exactly `f376177` on
  `docs/master-completion-report`.
- **Verification artifacts:** the logs are outside the repo and are
  unaffected by any branch rollback; keep them for the release record.

### What is mergeable now vs what is NOT

| Candidate | Mergeable now? | Condition |
|---|---|---|
| Docs candidate @ `0b51182` | **YES — mergeable now** | Founder approval naming the exact commit `0b51182`. Merge message must carry `[skip netlify]` (docs-only). Post-merge CI on the exact `main` head + tree-equality check, per the RC-2/RC-3 pattern. Decide the docs vehicle at the same time (this candidate vs PR #6 `docs/overhaul` — they rewrite the same six core docs and will conflict). |
| Code candidate-a @ `8dcb9a9` | **YES — mergeable now** | Founder approval naming the exact commit `8dcb9a9` (merge + deploy, Candidate 1A above). Merge commit, NO `[skip netlify]` (a code release). Post-merge CI on the exact `main` head + tree-equality check. Then Render redeploy + Netlify publish per the deployment order in Candidate 1A. |
| Code candidate @ `031c68d` | **NO — superseded** | Do not merge. OPEN-1 was resolved on the child branch `8dcb9a9`; merge that instead. |

### Exact steps + approvals to turn each into a release

**Docs candidate → release:**

1. Founder approves the merge naming `0b51182` (one decision; do not
   bundle it with the code candidate).
2. Merge `rc/27pct-docs-candidate` into `main` (merge commit, message
   with `[skip netlify]`; docs-only, no publish, no Render redeploy —
   no code changed).
3. Post-merge CI on the exact new `main` head (all 5 jobs + docker-
   smoke where triggered); record the run ID in the release record.
   Tree-equality check: merged tree == candidate tree.
4. No deploy follows (docs only). Close or supersede the affected
   draft PRs (#3, #6, #7, #9, #10, #11, #14) per the vehicle
   decision — do not leave both PR #6 and this merge live.
5. If any step changes the tree (conflict resolution, rebase), stop:
   the battery above does not transfer; re-verify on the new head.

**Code candidate-a → release (OPEN-1 resolved — Option A):**

1. Founder ruled on OPEN-1 (a) on 2026-11-22 — DONE.
2. Implemented on a branch from `031c68d` (only the Option A delta;
   the losing test updated to assert the ruled behaviour) — DONE
   (`8dcb9a9`).
3. Full battery re-run on the new head (API, vitest, E2E, lint/types,
   build, scans, Docker gate) — DONE, all green (Candidate 1A above).
4. Packaged as Candidate 1A (new SHA, new tree hash, new verification
   table) — DONE (this package).
5. Founder approves the merge + deploy naming the exact new head
   `8dcb9a9`.
6. Merge (merge commit, NO `[skip netlify]` — a code release).
   Post-merge CI on the exact `main` head; tree-equality check.
7. Deploy: Render redeploy (`apps/api` changed vs production
   `804e36f`); Netlify publish (web changed, 15 credits —
   re-read the balance first, B-10; treat a <30-min-old reading as
   provisional). Hosted smoke checks, read-only, with SELECT-only
   count verification before and after. Hold stays in force until
   separately lifted.
