# Phase 10 — Remaining-gaps closure (Final 21% program)

**Branch (docs):** `work/21pct-p10-gaps` (from `work/24pct-final-deliverables` @ `aea7a3f`)
**Branch (code):** `work/21pct-p10-code` (from Candidate A `d17a9c7`)
**Date:** 2026-11-23
**Scope:** reopen all 38 remaining actionable gaps from
`docs/project/FINAL_REMAINING_GAPS.md`; implement every justified,
independently executable improvement; reconcile the PR inventory;
evaluate the P6 follow-ups (F-1/F-2) and the blank-key pattern on
the decision endpoint. No merge, no deploy, no hosted change, no
PR closed or merged by this worker.

## 0. Headline

- **0 of the original 38 gaps fully closed.** The remaining work
  on each is a merge approval, a CI run, a founder decision, or a
  time window that has not elapsed. Nothing in this phase
  pretends otherwise.
- **2 reclassifications:** C-09 (still-missing →
  implemented-not-tested; stage-1 report-only coverage reporting
  implemented) and N-06 (still-missing → founder-blocked; only
  the policy decision FR-30 remains).
- **"Still missing, locally implementable" is now EMPTY (0).**
  Everything left is implemented-pending-verification or blocked
  on founder / customer / infra.
- **3 new gaps:** N-09 (vendor-consistency leg, FR-31), N-10
  (repaired-PO signal, FR-32), N-11 (blank Idempotency-Key on the
  decision endpoint — found by P7, fixed by P10, completed +
  verified).
- **Counts: 89 total** — Completed + verified 37, Implemented-not-
  tested 7, Still missing 0, Founder-blocked 24, Customer-blocked
  5, Infra/budget-blocked 4, No longer necessary 12. (Was 86:
  36/6/2/21/5/4/12.)
- **Overall completion stays 79%, remainder stays 21%.** No area
  score moves: no gap of the original 38 fully closed, and no
  combined-tree verification battery was re-run in this phase
  (that belongs to the final worker, on the merged tree). The
  remainder split over the now-40 actionable gaps, by the
  scorecard's gap-count method: engineering 7/40 × 21 = 3.7 ≈ 4;
  founder 24/40 × 21 = 12.6 ≈ 13; customer 5/40 × 21 = 2.6 ≈ 3;
  infra 4/40 × 21 = 2.1 ≈ 2. Rounded parts sum to 22 — a
  rounding artifact; the unrounded parts sum to 21.0.
- **No execution-risk / system-security notice was received**
  during this workstream. No tool result carried such a notice;
  nothing was stopped under the execution-risk boundary.

## 1. Classification changes (per-gap table)

| Gap | Old → New | Evidence |
|---|---|---|
| C-09 | Still missing → Implemented, not sufficiently tested | Stage 1 (report-only) implemented on `work/21pct-p10-code` (see §3). Stages 2–3 still need FR-24 (floors re-calibrated by P8: API 90%, web app-only 80%, no per-file floors). No CI run yet (branch pushes trigger nothing). |
| N-06 | Still missing → Blocked by founder permission | O-2/O-3 re-verified FIXED by P6 (dummy-hash login verify + production CSP drops `localhost:8000`, tests green); O-1 storage verified PRESENT by P7 (keys already persist in `erp_postings`). Only the policy decision FR-30 (FR-P7-01) remains. |
| N-09 | NEW — Blocked by founder permission | Phase 6 follow-up F-1: matcher has no vendor-vs-PO check (`domain/matching.py` vendor_id only at :70/:97/:223 — re-verified by P10). Decision FR-31. |
| N-10 | NEW — Blocked by founder permission | Phase 6 follow-up F-2: repaired-PO signal unconsumed in match evidence (0.85 FALLBACK, `po_number` not in the confidence gate, `confidence_min` write-only — re-verified by P10). Decision FR-32. |
| N-11 | NEW — Completed + verified | Blank Idempotency-Key on the decision endpoint (flagged by P7 §5). Fixed by P10 with a TDD test (see §3). |

All other 36 actionable gaps: re-checked against the Wave 1
evidence and the combined tree; status unchanged. Per-gap
"Update (Final 21% — P10)" lines are in the register.

## 2. Wave 1 evidence re-verified (not trusted blindly)

| Item | P10 check | Verdict |
|---|---|---|
| P5 release procedure (`8bd163a`) | Read the diff; RELEASE_CHECKLIST.md §7 no longer points at hosted-smoke §B/C wholesale; B2 corrected to 403 on hosted | Procedure doc only; the B-06 checklist line it did not touch is still stale on the deliverables branch (see §6, discrepancy 1) |
| P6 security (`bb61f56`) | Read `21PCT_P6_SECURITY.md` in full; spot-checked the P6-01 migration path and the six-check PO-repair verdict against `d17a9c7` code (`_repair_ocr_po_number`, `_PO_OCR_MISREAD`, FALLBACK 0.85, `bbox_text=raw_po`) | Claims check out on the cited code. O-2/O-3 already-fixed findings confirmed. S-01 literal confirmed present (P6's citation; value not reproduced) |
| P6 stub JWT 8 h → 1 h | `config.py:jwt_expiry_hours` on `bb61f56` + the RED (28800 s) → GREEN (3600 s) test in the report | Implemented on the P6 branch only; narrows the D-10 window, does not change the architecture decision (FR-16) |
| P7 ERP (`4b1d819`) | Read `PHASE7_ERP_VERIFICATION.md` in full; verified the blank-key fix pattern (`if not idempotency_key or not idempotency_key.strip()`) in the P7 diff | Divergent-replay fix + blank-key fix verified as described; the 470/2 suite number is P7's, not re-run by P10 (different branch) |
| P7 N-06/O-1 | Verified in code on `d17a9c7`: `erp_postings` unique `(tenant_id, idempotency_key)` + stored result payload | Keys already persist — P7's Option A (status quo) is correct; no new storage implemented |
| P8 CI/coverage (`f789ef2`) | Read `PHASE8_CI_COVERAGE_REPORT.md` §§0, 5.3, 9.1–9.5, 10; verified the corrected `docker-smoke.yml` is the file on `df333b8` (health assert = filename regex) and the B-04 monitoring comment is present | Trigger facts confirmed; the CI-run proof is still missing by construction (dispatch needs main) |
| Combined tree `df333b8` | `git merge-base --is-ancestor`: P5/P6/P7/P8 commits are NOT in `df333b8` — they live on their branches for the final worker to merge. `df333b8` itself is the §5.3 docker-smoke fix on top of the OCR merge | The tree is the 24% combined tree + the P8 fix, not the Wave 1 integration |
| OCR workstream | `ocr/eval-improvements` `cfa51e2` IS an ancestor of `df333b8`; `rotate_180`/`_ORPHAN_TAX` present; `OCR_FINAL_VERIFICATION_REPORT.md` §4.1/§4.2: V1 200/200, RapidOCR variant-2 34/34 (0 FAA), Tesseract `layout_standard-2` TIMEOUT reproduced, header fixed to n=1 | Nothing remains: C-01, C-11, N-07 closures stand |
| C-02 numbers ("could not verify" #1) | `SETUP.md` on `9b80d9f` carries Netlify 192.8/300 (line 113); README/API.md/ARCHITECTURE.md carry `main` @ `23d622d` | CLOSED — the refreshes ARE in the overhaul's pages |
| PR #9 coverage check | Read `docs/recovery/PR9_COVERAGE_CHECK.md` on `d17a9c7` (21bdfc3) | Verdict stands: close #9 as superseded, do NOT merge (all 16 G-gaps covered/tracked after fixes) |

## 3. Code fixes implemented (`work/21pct-p10-code`, from `d17a9c7`)

### 3.1 N-11 — blank Idempotency-Key on the decision endpoint (TDD)

- **Defect (confirmed by reproduction):** `api/exceptions.py:82`
  checked `if not idempotency_key`, so a whitespace-only header
  (`"   "`, a truthy string) was accepted and the decision was
  recorded under it. Same pattern P7 fixed on the post route.
- **Test first:** `test_decision_with_whitespace_only_idempotency_key_is_400`
  in `test_p0_adversarial.py` (mirrors the adjacent
  `test_decision_without_idempotency_key_is_400`). RED before the
  fix (decision went through under `"   "`), GREEN after.
- **Fix (one line, mirroring P7):**
  `if not idempotency_key or not idempotency_key.strip():`
- **Scope check:** `grep 'if not idempotency_key'` over
  `apps/api/src/` finds only the two routes — the post route
  (fixed by P7 on its branch) and the decision route (fixed
  here). No other occurrence.
- **Verification:** focused run 2 passed (new test + adjacent
  missing-key test); full API suite run — see §5.

### 3.2 C-09 stage 1 — report-only coverage reporting in CI

- **What:** CI `api` job runs `uv run pytest -q --cov=src
  --cov-report=term-missing --cov-report=xml` and uploads
  `coverage.xml` (7-day retention); CI `web` job runs `pnpm test
  -- --coverage` and uploads `coverage-final.json`; top-level
  `permissions: contents: read` added to `ci.yml` (P8 §9.4 item
  3); `pytest-cov>=7.0` added to dev dependencies (`uv lock`
  resolved pytest-cov 7.1.0 + coverage 7.17.4 — the same versions
  P8 used locally).
- **Why the dependency was needed:** `pytest-cov` was installed
  only in the C11E worktree venv, not in `uv.lock` — the CI
  `--cov` step would have failed to spawn without it. Verified:
  fresh `uv sync --frozen --extra dev --extra ocr` in the P10
  worktree installs it.
- **Report-only, enforced by construction:** NO `--cov-fail-under`
  anywhere (grep-verified, comments excepted), no gate script
  wired into CI, no `fail_ci_if_error`, no coverage exclusions
  added. The numbers can never fail a run. Stages 2 (warn) and 3
  (block) still need FR-24.
- **Verification:** vitest `--coverage` run locally: 23 files,
  145 passed, all-files 79.89% statements — identical to P8's
  `d17a9c7` measurement; `coverage-final.json` produced (530 KB).
  Full API `--cov` run — see §5. YAML validated
  (`yaml.safe_load`, 5 jobs, `permissions: contents: read`).
  `ruff check` clean, `ruff format --check` clean (93 files),
  `mypy` clean (42 source files).
- **Merge note:** P6/P7 touch none of `ci.yml`, `pyproject.toml`,
  `uv.lock` — no conflict expected with their branches. B's
  `ci.yml` (dispatch trigger + Ruff format step) still needs the
  hand merge the final worker owns.

## 4. Deliberately NOT implemented (with reasons)

| Item | Decision | Reason |
|---|---|---|
| F-1 / N-09 vendor-consistency leg | NOT implemented; recorded as FR-31 | A matching-behaviour change: new reason code, full eval re-run required (all measured numbers were measured WITHOUT the leg), unmeasured false-exception rate (legitimate vendor/PO differences exist). The guarded scenario needs a genuine external `P0-` PO, impossible from system-issued data in the pilot; the money risk is bounded (no auto-approval; posting needs human approval). Revisit on real-invoice evidence (E-08). |
| F-2 / N-10 repaired-PO signal | NOT implemented; recorded as FR-32 | Display-only change (extraction → services → matching evidence → web + tests) for reviewer visibility the extraction record already provides (`field_confidence["po_number"] == 0.85`, `bbox_text` = printed token, on the invoice detail). No safety gap; no decision changes. |
| Blocking coverage % (C-09 stages 2–3) | NOT implemented | Founder policy owed (FR-24). The stage-1 implementation is strictly report-only by construction (§3.2). |
| Retry-policy ratification (C-07) | NOT ratified; no new decision drafted | Ratification already exists as FR-08's retry leg ("manual retry only", recommended). P7 verified the code already implements it. The register's FR-08 entry is annotated with the verification. |
| O-1 new idempotency storage | NOT implemented | P7 proved keys already persist in `erp_postings`. The open item is the policy decision FR-30 (Option 1 recommended), not a build. |
| HttpOnly SSR sessions / JWT revocation list (D-10) | NOT implemented | Architectural migration (P6 §2 documents the steps + risks); founder decision FR-16 owed. The 1 h stub-token window + per-request membership re-check is the accepted mitigation. |
| PR closes / merges (C-03) | NONE closed or merged | Out of scope by the brief. The inventory is reconciled (§7) with a per-PR recommendation for the founder. |

## 5. Verification (this branch, `work/21pct-p10-code`)

- **TDD red-green:** new blank-key test FAILED before the fix
  (decision accepted under `"   "`), PASSED after; adjacent
  missing-key test green throughout. Focused run: 2 passed.
- **Web coverage:** `./node_modules/.bin/vitest run --coverage` —
  23 files, **145 passed**, all-files **79.89%** statements
  (log `~/workspace/21pct-final-logs/p10/p10-vitest-cov.log`).
- **Lint/typecheck:** `ruff check` clean; `ruff format --check`
  clean (93 files); `mypy` clean (42 source files).
- **Full API suite with coverage:** `flock
  ~/workspace/21pct-test-lock` + `.venv/bin/python -m pytest -q
  --cov=src --cov-report=term-missing --cov-report=xml
  --cov-report=json` — **464 passed, 2 skipped, 0 failed** in
  21:22 (log `~/workspace/21pct-final-logs/p10/p10-api-cov.log`;
  454 warnings, all pre-existing deprecation noise). Coverage:
  **91.0% statements (3,037/3,338)** — identical to P8's
  `d17a9c7` measurement. The +1 test vs the 463 baseline is
  exactly the new blank-key test. Caveat: a concurrent full-suite
  run from another workstream (PID 2556, `python3 -m pytest
  tests -q`, started 01:11 UTC, still running at 02:53 UTC) shared
  the test DB during this run; the result is green with no
  contention signatures (no DB errors, no flaky failures), so no
  re-run was needed — but the final worker's combined-tree battery
  is the authoritative number, not this one.
- **DB:** `scripts/db-start.sh` (migrations up to date on the
  dev + test DBs); worktree `.env` symlinked from the main
  checkout per the AGENTS.md worktree lesson. No migration was
  added by this branch (P6's migration lives on the P6 branch).

## 6. Discrepancies found (for the coordinator)

1. **B-06 branch divergence.** The register's Final 24% update
   says the mandatory full-E2E gate was written (7472e29, 46/46).
   That commit is in the combined tree `df333b8` but NOT on the
   deliverables branch `aea7a3f`, whose `RELEASE_CHECKLIST.md`
   still says "last full run: 40/40" (conditional on UI touch).
   The B-06 closure stands (the rule lives on the combined
   tree), but any reader of the deliverables branch sees the
   stale text. The 46/46 → 57/57 refresh is still owed at the
   next checklist edit (final worker, on the combined tree).
2. **PR9_COVERAGE_CHECK.md carries a stale claim.** Its
   "Discrepancies" section says "GitHub Actions is
   billing-blocked per the repo's own notes, so that claim is
   unverified". P8 proved the opposite for this repo (run
   45000173314 success 2026-11-22, plus docker-smoke successes).
   The #9 verdict (close as superseded) is unaffected; the
   billing-blocked line in that doc is wrong and should be
   corrected when the doc is next touched.
3. **FR-24 floors vs P8's calibrated floors.** FR-24 as written
   proposes Stage 2 warn at API ≥ 85% with per-module floors on
   `exceptions.py` / `invoices.py` / `audit_log.py`. P8's fresh
   measurement (API 91.0%, web app-only 84.3%) re-calibrates
   this to API 90% / web app-only 80% and recommends AGAINST
   per-file floors (`supabase_auth.py` 76.7%,
   `integrations/erp.py` 70.0% would fail any uniform bar).
   Resolved by annotating FR-24 with the P8 proposal (the
   founder has not answered FR-24 yet, so this corrects the
   proposal, not a decision).
4. **MONITORING_SCHEDULE_LOG.md lives on the code line, not the
   deliverables branch.** The file exists on `d17a9c7`/`df333b8`
   but not on `aea7a3f`. P10 extended it (2 window rows) by
   copying the combined-tree version into the docs branch. Merge
   note for the final worker: the file is "added in both" —
   take the docs-branch version, which is a strict superset
   (baseline + 2 rows).
5. **P8 §5.3's combined-tree defect is fixed on `df333b8`
   itself** (commit `df333b8`, the docker-smoke health
   assertion). The 24% combined tree `53c7d3b` would have
   failed its own docker-smoke gate; `df333b8` does not. The
   monitoring.yml B-04 comment P8 flagged as lost is present
   on `df333b8` (lines 62–64).
6. **Coverage baseline moved again.** P8 measured API 91.0%
   (3,338 stmts) on `d17a9c7`; the register's B-09 still cites
   the 89% / 3,039-stmt figure. The B-09 entry is not
   re-opened here (it is completed + verified as a
   measurement), but the next coverage report should cite 91.0%
   as the baseline — the FR-24 annotation already does.

## 7. PR inventory reconciliation (live `gh pr list`, 2026-11-23)

8 open drafts — unchanged since 2026-11-22. No PR closed or
merged by P10.

| PR | Branch | Contents | Where the contents are now | Recommendation (founder decides) |
|---|---|---|---|---|
| #3 | `docs/project-assessment` | Phase A project assessment | Merged into the combined tree (3d305ae, in `df333b8`) | Close as merged (the PR was never closed via the PR itself) |
| #6 | `docs/overhaul` | Documentation overhaul (README/ARCHITECTURE/API/DATABASE/ADRs) | Docs candidate `9b80d9f`; vehicle decision FR-03 names `9b80d9f` | Merge per FR-03 when approved |
| #7 | `docs/commercial-readiness` | Commercial kit (9 files) | Docs candidate `9b80d9f` | Merge with the docs candidate (FR-03) |
| #8 | `ocr/eval-improvements` | OCR recall 0.5833 → 1.0 + eval docs | Merged into the combined tree (`cfa51e2` is an ancestor of `df333b8`) | Close as merged |
| #9 | `docs/backup-readiness` | Backup/restore spec + gap register (G-01..G-16) | SUPERSEDED by P1's rewritten `docs/recovery/` on the code candidate (coverage check 21bdfc3: all 16 covered/tracked after fixes) | Close as superseded; do NOT merge (merging would overwrite 897 lines of newer material) |
| #10 | `docs/ops-review` | Ops review, 9 doc fixes | PARTIAL on the docs candidate (REVIEW-2026-11-18.md absent; small diffs only) | Founder decides: merge the delta or close as superseded once the 9 fixes are individually verified |
| #11 | `docs/erp-design` | ERP integration design + contract test plan | Code candidate `d17a9c7` (+ ADAPTER_CONTRACT.md / CONTRACT_TEST_PLAN.md) | Merge with the code candidate (FR-02) |
| #14 | `docs/master-completion-report` | Master completion report + scorecard + gates | Docs branch `9f695c8` (final version) + combined tree | Merge with the final combined tree |

Also un-PR'd and awaiting the merge order: `chore/session-expiry-test`
(C-04 tests — merged on the combined tree), the Wave 1 branches
(P5 `8bd163a`, P6 `bb61f56`, P7 `4b1d819`, P8 `f789ef2`), and the
P10 branches (code + docs). D-07 still owns the merge approvals.

## 8. Files changed (this phase)

**Docs branch `work/21pct-p10-gaps` (from `aea7a3f`):**

- `docs/project/FINAL_REMAINING_GAPS.md` — 45 P10 update lines,
  2 status-line reclassifications (C-09, N-06), 3 new gaps
  (N-09–N-11), summary tables recomputed (89 total), P10
  "What changed" table, remainder arithmetic.
- `docs/project/FOUNDER_DECISION_REGISTER.md` — FR-24 annotated
  (P8 re-calibrated floors + stage-1 implementation), FR-08
  annotated (P7 retry verification), FR-30 (FR-P7-01), FR-31
  (N-09), FR-32 (N-10) added + priority-table rows 30–32.
- `docs/operations/MONITORING_SCHEDULE_LOG.md` — NEW on this
  branch (copied from `df333b8` + 2 window rows filled with live
  `gh` data; see §6 discrepancy 4 for the merge note).
- `docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md` — NEW: D-15
  prep script (steps verified against code; execution
  founder-blocked).
- `docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md` — NEW: E-08
  prep (first 20 invoices, approver-labelled, counts + reason
  codes only, stop rules; execution waits for the pilot +
  FR-27).
- `docs/project/21PCT_P10_GAPS_REPORT.md` — this report.

**Code branch `work/21pct-p10-code` (from `d17a9c7`):**

- `apps/api/src/ap_invoice/api/exceptions.py` — blank-key
  rejection (N-11, 1 line).
- `apps/api/tests/integration/test_p0_adversarial.py` — new
  whitespace-key test (TDD red → green).
- `.github/workflows/ci.yml` — C-09 stage-1 report-only
  coverage (api + web artifact uploads, `permissions:
  contents: read`).
- `apps/api/pyproject.toml` + `apps/api/uv.lock` — `pytest-cov`
  added to dev dependencies (7.1.0).

**Not committed (local artifacts, deleted before commit):**
`apps/api/coverage.xml`, `apps/api/coverage.json`,
`apps/web/coverage/`, worktree `.venv`, `node_modules`,
`_p10-tmp/`, `.env` symlink (worktree-local, per AGENTS.md).

## 9. What the final worker still needs

1. The full API `--cov` result on the P10 code branch is in §5
   (464 passed / 2 skipped / 0 failed, 91.0%). The final worker
   re-runs the battery on the merged tree — this branch number
   does not transfer.
2. Merge order: P6 + P7 + P10-code (code) and P5 + P8 + P10-docs
   (docs) into the combined tree; re-run the FULL verification
   battery on the merged tree (API suite, vitest + tsc/eslint/
   build, full E2E, Docker build + fail-closed + role check,
   ruff/mypy, secret scan, pip-audit, eval re-run) — no per-branch
   number transfers.
3. The B-05 1-week window completes 2026-11-29; the verdict
   (coverage rate, miss count, delay median/max) is owed then.
4. The B-07/C-17 CI-run proof needs the merge + post-merge CI
   (P8 §8 gate).
5. The founder decisions now open: FR-30 (FR-P7-01), FR-31,
   FR-32 (new in P10); FR-24 (re-calibrated floors), FR-08
   (retry leg) still await answers.
