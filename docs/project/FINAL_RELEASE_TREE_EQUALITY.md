# Final Release Tree Equality (PayableFix pre-release)

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION (Founder Master
Directive 2026-11-23 ~14:33 PKT).
**Date:** 2026-11-23 (Wave 4). **Status: EQUALITY PROVEN for the
canonical tree's construction; see the limits in §5.**

## 1. The trees

| Tree | Branch @ HEAD | Tree hash | Role |
|---|---|---|---|
| Pre-release `main` | `main` @ `23d622d` | `78316c03435ee1f3596e6d9688a68fbd1fe0e468` | Production base (RC-3) — unchanged throughout |
| Final 21% integrated tree (SUPERSEDED) | `work/21pct-final-integrated` @ `ae0e757` | `a61139be42238b3a5ba8f2be5ea40795fb36a775` | Gate A reproduction target; superseded as the release candidate |
| Gate A reproduction | `work/preflight-gate-a` @ `ea2d8bd` | `a61139be42238b3a5ba8f2be5ea40795fb36a775` | Scratch replay of the staged sequence — identical to `ae0e757` |
| Integration merge | `work/preflight-integration` @ `d8822b3` | `a094db27e6bc3ca22a2fffe5f93976ebc96f40ea` | Pure Gate B + Gate C union on `ae0e757` |
| Integration record | `work/preflight-integration` @ `4eab8b7` | `dbdb344d7440646ac69aef104cac67968b4412fa` | Merge tree + the integration record file only |
| Gate G fix commit | `work/preflight-gate-g` @ `60db429` | `bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab` | G-01 + EXE001 + format nit on `4eab8b7` |
| **Canonical release tree** | **`work/preflight-gate-g` @ `60e6e4e`** | **`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`** | **The release tree — Gate G record on `60db429`** |
| Gate G2 confirmation | `work/preflight-gate-g2` @ `31f1381` | `04d3d4546e552e9b8fa75e3b63d31a92d5b975b9` | Confirmation record on `60e6e4e` — referenced, NOT merged into the release tree |

## 2. Gate A: scratch reproduction == `ae0e757` (PROVEN)

Full record: `FINAL_STAGED_MERGE_REPRODUCTION.md` (Gate A). In one
line: all 10 stages tree-identical to their recorded references, all
10 full-tree diffs empty, final tree `a61139be…` — the exact tree of
`ae0e757` (826 files vs 826). The staged sequence as written
reproduces the Final 21% tree exactly.

## 3. Integration: `4eab8b7` == `ae0e757` + Gate B + Gate C, exactly (PROVEN)

Full record: `FINAL_CANONICAL_TREE_INTEGRATION.md`
(`work/preflight-integration` @ `4eab8b7`).

- Merges: Gate B `2141e0d` (parents `ae0e757` + `9f45da1`) and Gate C
  `d8822b3` (parents `2141e0d` + `816bf8c`), both `--no-ff`, **zero
  conflicts** (disjoint areas: B = migrations/tests/scripts/docs;
  C = monitoring workflow/tests).
- `git diff --stat ae0e757..d8822b3` — 11 files, **+1659 / −5**.
  Set comparison: the HEAD file set equals exactly the union of the
  Gate B file set and the Gate C file set (both `comm` directions
  empty). No extra file, no missing file.
- `git diff --stat ae0e757..4eab8b7` — **12 files, +1845 / −5**
  (re-verified by Wave 4, 2026-11-23). The 12th file is the
  integration record itself.
- Migration checksums verified exact: `20261123120000` sha256
  `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a`
  (UNCHANGED — byte-identical, not edited); `20261123120001` sha256
  `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`
  (NEW, 38 lines).
- All four registration lists (`db-migrate.sh`, `migrate-ci.py`,
  `validate-hosted-supabase.sh`, `tests/integration/conftest.py`)
  carry BOTH migrations. Total migration files in the tree: **9**.
- Focused tests on this tree: 28/28 (Gate B 14 + P6 3 + ERP 11) and
  9/9 (Gate C 7 + B-04 2). Ruff lint-scope 0; the two lint items
  found here (EXE001 on `migrate-ci.py`, format nit in
  `test_monitoring_workflow.py:140`) were proven pre-existing /
  inherited and left for Gate G — not silently fixed, not hidden.
- No change to `main`, no production config change, no deploy, no
  hosted change, no secret in the diff.

## 4. Gate G fixes + record: `4eab8b7` → `60e6e4e` (PROVEN, exact delta)

Verified by the Gate G2 worker before its battery
(`FINAL_TEST_VERIFICATION_CONFIRMATION.md` §Trees) and re-verified
by Wave 4 (`git diff --stat 4eab8b7..60e6e4e` — **4 files,
+290 / −18**):

| Item | Change |
|---|---|
| `.github/workflows/monitoring.yml` | Post-deploy allowlist value `20261123120000…` → `20261123120001…` (G-01) + comment recording why the old value must now fail |
| `apps/api/tests/unit/test_monitoring_workflow.py` | `NEW_SCHEMA_VERSION` updated; new `SUPERSEDED_SCHEMA_VERSION` constant + `test_superseded_schema_version_rejected`; docstring corrected; one `ruff format` reflow (7 → 8 tests) |
| `scripts/migrate-ci.py` | MODE ONLY, 100644 → 100755, same blob `9324fb82b3b871090812cdb724f9ea65c7d03012` (EXE001 fix) |
| `docs/project/FINAL_TEST_VERIFICATION.md` | NEW file, 254 lines (record-only, no code) |

**No new migration, no production-code change, no other file.**
`git diff --stat ae0e757..60e6e4e` — **13 files, +2117 / −5**
(re-verified by Wave 4): the 12 integration files + the Gate G
record. The 13 files, by name:

`.github/workflows/monitoring.yml`,
`apps/api/tests/integration/conftest.py`,
`apps/api/tests/integration/test_gateb_membership_lookup.py`,
`apps/api/tests/unit/test_monitoring_workflow.py`,
`docs/project/FINAL_CANONICAL_TREE_INTEGRATION.md`,
`docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md`,
`docs/project/FINAL_MIGRATION_SECURITY_REVIEW.md`,
`docs/project/FINAL_MONITORING_COMPATIBILITY_REPORT.md`,
`docs/project/FINAL_TEST_VERIFICATION.md`,
`scripts/db-migrate.sh`, `scripts/migrate-ci.py`,
`scripts/validate-hosted-supabase.sh`,
`supabase/migrations/20261123120001_membership_lookup_revoke_anon.sql`.

## 5. What equality does and does not prove (limits)

- **Proven:** the canonical tree `60e6e4e` is exactly `ae0e757` +
  the Gate B diff + the Gate C diff + the four Gate G items above —
  no other content, no silent change. Every step's diff is
  enumerated here and in the cited records.
- **Proven:** the staged sequence ending at `ae0e757` reproduces
  from `main` with zero drift (Gate A).
- **NOT proven by equality:** that the tree is correct, secure, or
  deployable. That is the Gate G / Gate G2 battery
  (`FINAL_TEST_VERIFICATION.md` +
  `FINAL_TEST_VERIFICATION_CONFIRMATION.md`), the Gate B security
  audit (`FINAL_MIGRATION_SECURITY_REVIEW.md`), and the Gate D
  rollback rehearsal (`FINAL_ROLLBACK_REHEARSAL.md` +
  `FINAL_ROLLBACK_REHEARSAL_DELTA.md`) — cited here, not repeated.
- **NOT claimed:** hosted CI has not run on any of these trees; the
  Gate G2 branch (`31f1381`) is a confirmation record, not part of
  the release tree — its tree (`04d3d454…`) differs from `60e6e4e`
  by that one record file only.
- **The one deliberate non-equality:** `60e6e4e`'s tree
  (`d5db9edd…`) is NOT the tree of `4eab8b7` (`dbdb344d…`) — it
  differs by exactly the four Gate G items in §4. Any future change
  to `60e6e4e` — however small — invalidates the Gate D rollback
  proof and the Gate G confirmation battery, and needs
  re-verification on the new head before any green claim.

## 6. Verification commands (re-run by Wave 4, 2026-11-23)

```text
git rev-parse work/preflight-gate-g^{tree}        # d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40
git rev-parse work/preflight-gate-a^{tree}         # a61139be42238b3a5ba8f2be5ea40795fb36a775 (= ae0e757)
git diff --shortstat ae0e757..4eab8b7              # 12 files changed, 1845 insertions(+), 5 deletions(-)
git diff --shortstat ae0e757..60e6e4e              # 13 files changed, 2117 insertions(+), 5 deletions(-)
git diff --shortstat 4eab8b7..60e6e4e              # 4 files changed, 290 insertions(+), 18 deletions(-)
git rev-parse main                                # 23d622dcf420fc082e3dcc7e449a59366febf4d6
```

## Provenance

Gate A branch `work/preflight-gate-a` @ `ea2d8bd`; integration branch
`work/preflight-integration` @ `4eab8b7`; canonical branch
`work/preflight-gate-g` @ `60e6e4e`; confirmation branch
`work/preflight-gate-g2` @ `31f1381`. Logs:
`~/workspace/preflight-final-logs/gate-a/`,
`integration/`, `gate-g/`, `gate-g2/`. Where this summary and a log
disagree, the log governs.
