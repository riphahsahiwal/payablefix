# Final Canonical Tree — Integration Record (Wave 2)

**Branch:** `work/preflight-integration`
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/preflight-integration`
**Date:** 2026-11-23 (PKT)
**Author:** Team MAD (integration worker)

## 1. Previous canonical candidate (SUPERSEDED)

- HEAD: `ae0e7578feff51ba3de1221680e831e5313e48db` (branch `work/21pct-final-integrated`)
- Tree: `a61139be42238b3a5ba8f2be5ea40795fb36a775`
- Gate A reproduction (`work/preflight-gate-a` @ `ea2d8bd`) produced the identical tree `a61139be…`.

## 2. New canonical tree

- Integration merge HEAD: `d8822b3b6766fd32318d90fa35530731b20198bb`
- Integration merge tree (pure Gate B + Gate C union): `a094db27e6bc3ca22a2fffe5f93976ebc96f40ea`
- This record file is committed on top of the merge HEAD (one commit, message
  "Integration record: canonical tree is Gate B + Gate C on ae0e757 [skip
  netlify]"; see `git log work/preflight-integration -1` for its SHA). The
  record commit changes the tree ONLY by adding this file — the merge HEAD /
  merge tree above remain the canonical integration point, and the final
  HEAD/tree (merge + this record) are reported in the integration worker's
  report to the coordinator.
- The final tree differs from the merge tree ONLY by this record file. No other file differs.

> **Wave 4 addendum (2026-11-23):** this record describes the integration
> step that produced `4eab8b7` (tree `dbdb344d…`). The canonical release tree
> has since moved to **`work/preflight-gate-g` @ `60e6e4e`, tree
> `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`** — `4eab8b7` + the Gate G
> fixes in `60db429` (G-01 monitoring post-deploy value
> `20261123120000` → `20261123120001`, EXE001, format nit) + the Gate G
> test-verification record in `60e6e4e`. Nothing else changed
> (`git diff 4eab8b7..60e6e4e` = exactly those four items, verified by the
> Gate G2 worker). This record's integration proof (exact B+C union, zero
> conflicts, checksums) still stands for its step; the current canonical
> identity is `60e6e4e` / `d5db9edd…` — see `FINAL_RELEASE_GO_NO_GO.md`.

> **Post-hotfix correction (2026-11-24, combined merge):** the canonical release tree has since moved to **`work/posthotfix-candidate` @ `949a5ba`, tree
> `72223e07…`** — `60e6e4e` + the FR-40 hotfix migration `20261123120002` + post-Path-H doc corrections. The release tree now carries 10 migration files
> (9 + `02`) and the monitoring allowlist accepts `20261123120002_auth_user_by_id_revoke_anon.sql` post-deploy. The Wave 4 addendum above is the
> historical record for `60e6e4e`; this note states the current identity.
## 3. Merge commits and parents

| Merge | SHA | Parent 1 | Parent 2 |
|---|---|---|---|
| Merge Gate B | `2141e0d292900560369e082c47b30994c2b9c804` | `ae0e7578feff51ba3de1221680e831e5313e48db` | `9f45da1dbaede643f9580758de89e8ad6db4bf9a` (Gate B head) |
| Merge Gate C | `d8822b3b6766fd32318d90fa35530731b20198bb` | `2141e0d292900560369e082c47b30994c2b9c804` | `816bf8cddadd4628f65abf52e6d8a1cb5bfbe6ea` (Gate C head) |

Gate B head `9f45da1` is a single commit on top of `ae0e757` (merge-base `ae0e757`,
verified). Gate C head `816bf8c` is two commits (`90d96de` + `816bf8c`) on top of
`ae0e757` (merge-base `ae0e757`, verified). Both merges used `--no-ff` merge
commits; no squash, no rebase. All commits carry `[skip netlify]`.

## 4. Conflicts

**None.** Both merges completed with the `ort` strategy and zero conflicts.
No conflict was resolved, because none occurred. (The two branches touch
disjoint areas: B = migrations/tests/scripts/docs; C = monitoring workflow/tests.)

## 5. Exact intentional differences vs `ae0e757`

`git diff --stat ae0e757..d8822b3` — 11 files, **+1659 / −5**. Verified by set
comparison: the HEAD file set equals exactly the union of the Gate B file set
and the Gate C file set (no extra file, no missing file).

### Gate B (8 files, +1181)

| File | Change |
|---|---|
| `supabase/migrations/20261123120001_membership_lookup_revoke_anon.sql` | NEW, 38 lines. sha256 `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294` (exact match to the Gate B brief). Revokes anon + authenticated EXECUTE on `membership_for_user`. |
| `supabase/migrations/20261123120000_decider_membership_lookup.sql` | UNCHANGED. sha256 `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a` (prefix `3964d3cf…` matches the brief). |
| `apps/api/tests/integration/test_gateb_membership_lookup.py` | NEW, 377 lines, 14 tests. |
| `apps/api/tests/integration/conftest.py` | +2 lines (both new migrations added to the apply list AND the `schema_migrations` record list). |
| `scripts/db-migrate.sh` | +1 line (`20261123120001…`). |
| `scripts/migrate-ci.py` | +2 lines (both `2026112312000x` filenames). |
| `scripts/validate-hosted-supabase.sh` | +2 lines (both `2026112312000x` filenames). |
| `docs/project/FINAL_MIGRATION_SECURITY_REVIEW.md` | NEW, 402 lines. |
| `docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md` | NEW, 357 lines. |

All four registration lists (`db-migrate.sh`, `migrate-ci.py`,
`validate-hosted-supabase.sh`, `tests/integration/conftest.py`) carry BOTH
migrations — verified by grep (conftest carries them in two lists, lines
120–121 and 140–141). Total migration files in the tree: **9** (7 prior +
`20261123120000` + `20261123120001`).

### Gate C (3 files, +478 / −5)

| File | Change |
|---|---|
| `.github/workflows/monitoring.yml` | +19/−5. Allowlist at lines 69–73 accepts EXACTLY `v1+v2-applied` (pre-deploy) and `20261123120000_decider_membership_lookup.sql` (post-deploy) — verified verbatim **on `4eab8b7` (Wave 4 correction: G-01 in `60db429` changed the post-deploy value to `20261123120001_membership_lookup_revoke_anon.sql`; the old value is now REJECTED — see `FINAL_MONITORING_COMPATIBILITY_REPORT.md` header note and Gate G §7 / Gate G2 §D4)**. |
| `apps/api/tests/unit/test_monitoring_workflow.py` | NEW, 143 lines, 7 tests. |
| `docs/project/FINAL_MONITORING_COMPATIBILITY_REPORT.md` | NEW, 321 lines. |

### This record (1 file, integration artifact)

| File | Change |
|---|---|
| `docs/project/FINAL_CANONICAL_TREE_INTEGRATION.md` | NEW — this file. The only difference between the merge tree `a094db27…` and the final tree. |

### Negative checks

- No change to `main` (still `23d622dcf420fc082e3dcc7e449a59366febf4d6`, verified first and last).
- No change to production config, no deploy, no hosted change, no spend.
- No secret in the diff (grep for credential patterns over `git diff ae0e757..HEAD`: no hits).
- No file outside the Gate B / Gate C / this-record sets.

## 6. Verification performed on this tree

Worktree test setup: symlinks from the main checkout (root `.env`,
`apps/api/.venv`, `apps/web/node_modules`); `PYTHONPATH=src`; verified
`ap_invoice.__file__` resolves to the worktree; `TMPDIR` under
`~/workspace/preflight-final-logs/integration/tmp`; all pytest runs under
`flock ~/workspace/preflight-test-lock`. Logs:
`~/workspace/preflight-final-logs/integration/`.

| Check | Result | Log |
|---|---|---|
| (a) Gate B suite (14) + P6 security (3) + ERP posting (11) | **28 passed / 0 failed**, exit 0, 154.63 s | `05a-focused-tests-a.log` |
| (b) Gate C monitoring tests (7) + B-04 (2) | **9 passed / 0 failed**, exit 0, 16.40 s | `05b-focused-tests-b.log` |
| (c1) `ruff check` on the 4 changed Python files | 1 error: EXE001 on `scripts/migrate-ci.py` — see §7 | `06a-ruff-changed.log` (+ `06-ruff.log`) |
| (c2) Repo-wide `ruff check apps/api/src apps/api/tests scripts` | 26 errors, exit 1 — **byte-identical output to the `ae0e757` baseline** (same 26 errors, same file). Zero new ruff errors introduced. | `06b-ruff-repo.log`, `06c-ruff-baseline-ae0e757.log` |
| (c3) `make lint` ruff scope: `ruff check src tests` | **exit 0, clean** | `06d-ruff-make-lint-scope.log` |
| (c4) `ruff format --check src tests` | exit 1: 1 file would be reformatted — `apps/api/tests/unit/test_monitoring_workflow.py:140` — see §7 | `06d-ruff-make-lint-scope.log` |
| (d) `python -m compileall` on the 4 changed Python files | exit 0, all 4 compile | `06e-compileall.log` |
| (d2) YAML parse of `.github/workflows/monitoring.yml` | parses OK | `06e-compileall.log` |
| Diff-set audit | HEAD file set == union of Gate B + Gate C file sets (both `comm` directions empty) | `04-diff.log` |
| Migration checksums | Both exact (see §5) | `04-diff.log` |
| Monitoring allowlist | Exactly the two values (see §5) | `04-diff.log` |
| Registration lists | All four carry both migrations | `04b-registration.log` |

Notes: battery (a) ran clean 28/28 on this tree (the Gate B worker's earlier
27-passed/1-failed combined run was on a test-only issue they fixed; the final
Gate B re-run was 14/14 and this integration re-run confirms 28/28). The only
pytest warnings are pre-existing `InsecureKeyLengthWarning` (test JWT key
25 bytes) notices. No full API suite and no E2E were run here — that is Gate G.

## 7. Lint decisions (explicit, not silent)

### EXE001 on `scripts/migrate-ci.py` — LEFT FOR GATE G (not fixed here)

- Finding: `EXE001 Shebang is present but file is not executable`
  (`#!/usr/bin/env python3`, mode `100644`).
- Proven pre-existing: `git ls-tree ae0e757 scripts/migrate-ci.py` shows mode
  `100644`, and `git show ae0e757:scripts/migrate-ci.py` line 1 is the same
  shebang. The Gate B diff to this file adds only the two migration filenames.
- Also outside the repo's own lint gate: `make lint` runs `ruff check src tests`
  only — `scripts/` is not in that scope (and `ruff check src tests` is clean,
  exit 0, on this tree).
- Decision: **leave it.** Fixing it here (chmod +x or removing the shebang)
  would add an intentional difference beyond the Gate B + Gate C union and
  break the exact-union property this integration certifies. Gate G owns the
  disposition (one-line fix either way).

### `ruff format` nit in `test_monitoring_workflow.py:140` — LEFT FOR GATE G

- Finding: `ruff format --check src tests` exit 1; the single file is Gate C's
  new `apps/api/tests/unit/test_monitoring_workflow.py`, line 140
  (`_run_snippet(_ok_body(...))` should be one line).
- Proven inherited from Gate C: the same check on the Gate C worktree
  (`816bf8c`) fails identically (exit 1, same line). The merge introduced
  nothing here.
- Decision: **leave it**, same rationale as EXE001 — reformatting would be an
  extra intentional diff beyond B+C. Gate G owns the disposition (one
  `ruff format` pass on that file).

## 8. Stale-docs note (flagged for the final-docs worker — NOT fixed here)

Docs still say "7 migrations" in **11 places** (grep `7 migrations` over
`*.md`, excluding `node_modules`); the tree now has **9 migration files**.
Files: `DATABASE.md:69`, `docs/DEPLOYMENT.md:24`,
`docs/compliance/BACKUP_RESPONSIBILITIES.md:19`,
`docs/compliance/TENANT_ISOLATION_MODEL.md:21`,
`docs/operations/KNOWN_GOOD_DEPLOYMENTS.md:15`,
`docs/phase2-report-2026-11-15.md:196`,
`docs/project/COST_AND_FREE_TIER_REVIEW.md:172`,
`docs/project/EXECUTION_LEDGER.md:48`,
`docs/project/GAP_MATRIX_27_PERCENT.md:281`,
`docs/project/MASTER_27_PERCENT_EXECUTION_REPORT.md:646`,
`docs/project/MASTER_COMPLETION_REPORT.md:951`.
Caution: several are historical reports (e.g. `phase2-report-2026-11-15`,
`MASTER_*_REPORT`) where "7 migrations" was true at the time of writing —
the final-docs worker must decide per file whether to update (live docs) or
leave (historical record), not blanket-replace. No fix was attempted here.

## 9. Verification still required (NOT claimed here)

- **Gate G** — full API suite + full E2E + full lint/mypy battery on THIS exact
  final tree (merge HEAD `d8822b3` / tree `a094db27…`, plus this record file;
  final HEAD/tree per §2 and the coordinator report).
- **Gate D** — rollback rehearsal on THIS exact final tree.
- Gate G dispositions for the two lint items in §7 (EXE001, format nit).
- Final-docs worker: the §8 "7 migrations" → 9 update (per-file judgement).

> **Wave 4 resolution (2026-11-23):** done. Live docs corrected to 9
> migration files in the candidate tree / 6 applied hosted; historical
> reports labelled, not edited. Per-file table in
> `FINAL_RELEASE_GO_NO_GO.md` §18.

## 10. Boundaries respected

- No merge into `main`; no deploy/publish; no hosted change; no spend; no
  Netlify preview; no customer/prospect contact; no real customer data; no
  hosted financial action. Financial-action hold still ACTIVE.
- `main` verified at `23d622dcf420fc082e3dcc7e449a59366febf4d6` before the work
  and after the push (see §2 / push log).
- Branch pushed ONLY: `git push origin work/preflight-integration`. No PRs.
