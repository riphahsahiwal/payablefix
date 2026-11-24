# PayableFix — Final Rollback Rehearsal, DELTA (Gate D2)

**Status:** delta rehearsal complete 2026-11-23 ~17:20 PKT.
**Verdict: ROLLBACK PROVEN (Git) for the new canonical tree.**
**Scope of the verdict:** the Git rollback simulation only. No deployment
rollback was tested — the frontend/backend redeploy procedure is documented
in the prior full rehearsal (§6/§7.1/§8 there), not executed. No hosted
change was made, nothing was merged, deployed, or spent.

**New canonical tree rehearsed:** branch `work/preflight-gate-g` @
`60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`, tree
`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`.
**Prior canonical tree:** `4eab8b7`, tree `dbdb344d7440646ac69aef104cac67968b4412fa`
(prior Gate D verdict PROVEN, now superseded by this delta re-run).
**Pre-release main:** `23d622d`, tree `78316c03435ee1f3596e6d9688a68fbd1fe0e468`.
**Scratch branch:** `work/preflight-gate-d2-scratch`, worktree
`~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-d2`
(kept in place for coordinator inspection; never merged, never pushed).
**Main untouched:** verified `23d622d` before the first revert and after the
last one.

**Logs:** `~/workspace/preflight-final-logs/gate-d2/`
`01-enumeration.md`, `02-revert-sequence.md`, `03-tree-verification.md`,
`04-workflow-restore.md`, `05-db-rollback-note.md`.
**Prior full rehearsal (unchanged detail — read it for the method, the
side-branch inventory, the redeploy runbook, and the DB note):**
`~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-d/docs/project/FINAL_ROLLBACK_REHEARSAL.md`
and logs `~/workspace/preflight-final-logs/gate-d/01–05`.

## 1. What changed since the prior rehearsal (delta scope — verified first)

`git diff 4eab8b7..60e6e4e` shows exactly four items, nothing else:

- Fix commit `60db429` (parent `4eab8b7`):
  - `.github/workflows/monitoring.yml` — post-deploy allowlist value
    `20261123120000_decider_membership_lookup.sql` →
    `20261123120001_membership_lookup_revoke_anon.sql` (+ comment recording
    why the old value must now fail).
  - `apps/api/tests/unit/test_monitoring_workflow.py` — `NEW_SCHEMA_VERSION`
    updated, new `SUPERSEDED_SCHEMA_VERSION` constant +
    `test_superseded_schema_version_rejected`, docstring corrected, one
    `ruff format` reflow.
  - `scripts/migrate-ci.py` — MODE ONLY, 100644 → 100755, same blob
    `9324fb82b3b871090812cdb724f9ea65c7d03012`.
- Record commit `60e6e4e` (parent `60db429`):
  - `docs/project/FINAL_TEST_VERIFICATION.md` — NEW file, 254 lines
    (record-only, no code).

No new migration, no production-code change, no other file. The STOP
condition (anything beyond those items) did not trigger.

## 2. Commit inventory — what the release introduces (23d622d..60e6e4e)

- **Total: 118 commits — 27 merges, 91 normal** (prior run: 116 / 27 / 89;
  delta +2 normal commits).
- **First-parent chain: 15 commits** (8 merges + 7 normal). The release line
  is this chain; the other 103 commits live on merged side branches
  (unchanged from the prior run — see its log `01-enumeration.md` for the
  full topo-order inventory).
- Full per-commit inventory (SHA, parents, subject, merge/normal, tree) is
  in log `01-enumeration.md`.

First-parent chain, chronological (each merge's mainline parent is the
previous chain commit — verified fresh from
`git log --first-parent --merges --format='%h %P'`):

| # | Commit | Kind | Subject |
|---|--------|------|---------|
| 1 | `072f3dc` | merge, `-m 1` mainline `23d622d`, 2nd parent `9b80d9f` | final: merge docs candidate B @ 9b80d9f (docs-only) |
| 2 | `1001c4f` | merge, mainline `072f3dc`, 2nd parent `d17a9c7` | final: merge code candidate A @ d17a9c7 |
| 3 | `4ffdd18` | normal | final: fix ADR README table row break (ADR-007/008 joined) |
| 4 | `f484010` | merge, mainline `4ffdd18`, 2nd parent `b365b73` | Merge work/24pct-ocr (Phase 3 OCR) |
| 5 | `df333b8` | normal | fix(ci): docker-smoke /health assertion must match B-04 schema_version filename |
| 6 | `0e6f54b` | merge, mainline `df333b8`, 2nd parent `bb61f56` | Merge work/21pct-p6-security (P6-01 fix + migration 20261123120000) |
| 7 | `5b32e05` | merge, mainline `0e6f54b`, 2nd parent `4b1d819` | Merge work/21pct-p7-erp |
| 8 | `aa333d8` | merge, mainline `5b32e05`, 2nd parent `ffa7da4` | Merge work/21pct-p10-code |
| 9 | `db595c5` | normal | Port P9 step-7 RLS verification into the final tree |
| 10 | `ae0e757` | normal | Include step-7 drill-script wiring (left unstaged in db595c5) |
| 11 | `2141e0d` | merge, mainline `ae0e757`, 2nd parent `9f45da1` | Merge Gate B: membership_for_user migration security audit (migration 20261123120001) |
| 12 | `d8822b3` | merge, mainline `2141e0d`, 2nd parent `816bf8c` | Merge Gate C: transitional monitoring schema assertion fix |
| 13 | `4eab8b7` | normal | Integration record: canonical tree is Gate B + Gate C on ae0e757 |
| 14 | `60db429` | normal | Gate G fixes: monitoring allowlist now accepts the Gate B migration; ruff EXE001 + format nit fixed |
| 15 | `60e6e4e` | normal | Gate G: final test verification record for 4eab8b7 + G-01 fixes |

## 3. Revert method — why 15 reverts, not 118

Same method as the prior run: revert the **15 first-parent commits in
reverse chronological order**. Each merge revert (`git revert -m 1`) undoes
that merge's whole side branch wholesale. Reverting all 118 commits
individually would be wrong: side-branch ancestry is shared (e.g. `8dcb9a9`
is an ancestor of `d17a9c7`, of the OCR tip `b365b73`, and of the P6/P7/P10
branch tips), so individual reverts would double-revert shared commits and
fail. The 15-revert sequence is the correct and complete inverse of the
release line. The two new commits are plain normal commits at the tip, so
they add two trivial reverts at the front of the sequence and change nothing
about the other 13.

## 4. Revert sequence (reverse chronological order)

All commands run in the scratch worktree as
`Team MAD <riphahsahiwal@users.noreply.github.com>`, with `--no-edit`.
After every revert the HEAD tree was checked against the expected parent
tree — all 15 matched exactly (full output in log `02-revert-sequence.md`).

| Step | Reverted | Revert commit | Resulting tree = expected parent tree |
|------|----------|---------------|----------------------------------------|
| 1 | `60e6e4e` (normal) | `1d74fcdd9c5ba88c42d8a46fcda1cca648b499b8` | `bbbbccbe…` = `60db429` |
| 2 | `60db429` (normal) | `ed02a9ea928e2720a62b3042e0fc647152a000b0` | `dbdb344d…` = `4eab8b7` |
| 3 | `4eab8b7` (normal) | `8de05c0e5b8fec2b35a9636fe1398d8a3d9334ba` | `a094db27…` = `d8822b3` |
| 4 | `d8822b3` (merge Gate C, `-m 1`, mainline `2141e0d`) | `22612a4fe4fe053449a8b8925aa28d901b20861f` | `7c3fdf86…` = `2141e0d` |
| 5 | `2141e0d` (merge Gate B, `-m 1`, mainline `ae0e757`) | `403007a34e03cbcc9ef3abc3f730f5c70042a665` | `a61139be…` = `ae0e757` |
| 6 | `ae0e757` (normal) | `cdc2347fb29f83a89f44f5ab445358f7fbe06a26` | `8720f0d1…` = `db595c5` |
| 7 | `db595c5` (normal) | `ec2745f581e0ec62cd0d73b39e034899dfbf717d` | `606c7447…` = `aa333d8` |
| 8 | `aa333d8` (merge P10, `-m 1`, mainline `5b32e05`) | `0662323154d54a2e19e83a2999628e556c611099` | `8160e873…` = `5b32e05` |
| 9 | `5b32e05` (merge P7, `-m 1`, mainline `0e6f54b`) | `6d6df314e535b984960a57d6974039e1baafa64a` | `5b9b25cc…` = `0e6f54b` |
| 10 | `0e6f54b` (merge P6, `-m 1`, mainline `df333b8`) | `34a26255d27f4dc8ca04fb57a6cdb60a3910ac85` | `df565822…` = `df333b8` |
| 11 | `df333b8` (normal) | `d684bfe6de8aa43cf50351d6a84cfa40f6692f6e` | `eb2336f9…` = `f484010` |
| 12 | `f484010` (merge OCR, `-m 1`, mainline `4ffdd18`) | `b20ae3c775f81f5bb6424beb02a6d6dac135d204` | `c18a1ff6…` = `4ffdd18` |
| 13 | `4ffdd18` (normal) | `3fd1b52f3f661fcf834b04dc554b2ebf6ed8ab2b` | `2cee1781…` = `1001c4f` |
| 14 | `1001c4f` (merge code A, `-m 1`, mainline `072f3dc`) | `4e7b26af71f29aac5095ab5b25d3f9b8d965af8e` | `88fb973a…` = `072f3dc` |
| 15 | `072f3dc` (merge docs B, `-m 1`, mainline `23d622d`) | `3e508b4f43a8c86d25d29e9750bc7ce8b0927056` | `78316c03…` = `23d622d` (TARGET) |

Delta-specific observations:

- Step 1 deleted exactly the record file
  (`docs/project/FINAL_TEST_VERIFICATION.md`, 254 deletions) and landed on
  the fix-commit tree `bbbbccbe…` exactly.
- Step 2 undid the fix commit (3 files, 18 insertions / 36 deletions) and
  restored `scripts/migrate-ci.py` mode 100755 → 100644, landing on the
  prior canonical tree `dbdb344d…` exactly — i.e. after two reverts the
  delta is fully unwound and the remaining 13 steps reproduce the prior
  run's sequence (revert SHAs differ, trees identical at every step).
- Steps 3–15 match the prior run's trees step-for-step
  (`a094db27…` → `78316c03…`).

Exact commands (in order):

```bash
git revert --no-edit 60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da
git revert --no-edit 60db429aa23bacd0a7224b1a732c2b88a74ce99d
git revert --no-edit 4eab8b700bdc5892c758241d1a509b216705992f
git revert --no-edit -m 1 d8822b3b6766fd32318d90fa35530731b20198bb
git revert --no-edit -m 1 2141e0d292900560369e082c47b30994c2b9c804
git revert --no-edit ae0e7578feff51ba3de1221680e831e5313e48db
git revert --no-edit db595c5d2c546cf2f29e9a96da307920edaed9a7
git revert --no-edit -m 1 aa333d8724233985c7d17e0844b649db06fbfddc
git revert --no-edit -m 1 5b32e05eb4683c2460fcdaf762f0c0353b942d5d
git revert --no-edit -m 1 0e6f54b62b1e3ece689d5209bd9c3933f37d383e
git revert --no-edit df333b826075e6598d159912e736d162558dea28
git revert --no-edit -m 1 f484010d32a9df31eecdc99deb1bfe93ee48ce48
git revert --no-edit 4ffdd185ceb1bde1adde2e8f5410948c5be31508
git revert --no-edit -m 1 1001c4fc6e9a5e28dded5f89162a49141bf4c7b5
git revert --no-edit -m 1 072f3dc2f93ea9f0b773277072dba6595bd24560
```

## 5. Conflicts

**None.** All 15 reverts applied cleanly on the first attempt; no manual
resolution, no `--continue`, no conflicted file at any step. No repeat
attempt was needed, so there is no failure/repeat history. (The revert
script aborts on the first non-zero exit or tree mismatch; it ran to
completion — `ALL 15 REVERTS DONE`.)

## 6. Tree-equality proof

At revert HEAD `3e508b4f43a8c86d25d29e9750bc7ce8b0927056`:

- `git rev-parse 'HEAD^{tree}'` = `78316c03435ee1f3596e6d9688a68fbd1fe0e468`
- Target tree (`23d622d^{tree}`) = `78316c03435ee1f3596e6d9688a68fbd1fe0e468`
- **MATCH: YES.** `git diff 23d622d` is empty (0 lines); `git status` clean.
- Every intermediate tree also matched its expected parent tree (§4;
  15/15 `MATCH` lines in log `02-revert-sequence.md`).

Note: this file was committed on top of `3e508b4` afterwards, so the
scratch branch HEAD is now one commit ahead of the proven tree. The proof
above refers to `3e508b4`; verify it with
`git rev-parse '3e508b4^{tree}'` (= `78316c03…`), not with the branch tip.

## 7. Workflow / configuration restoration

`git diff 23d622d` is empty, so every file is byte-identical to pre-release
main. Spot checks (log `04-workflow-restore.md`):

- `.github/workflows/` — file list identical; `monitoring.yml`,
  `docker-smoke.yml` diff 0 lines vs `23d622d`.
- `monitoring.yml` pre-release assertion restored (line 60):
  `assert h['schema_version'] == 'v1+v2-applied', h`. The Gate G
  post-deploy value `20261123120001_membership_lookup_revoke_anon.sql`
  is gone from the file (0 occurrences), as is the superseded Gate C value
  `20261123120000_decider_membership_lookup.sql` (0 occurrences).
- `docker-smoke.yml` pre-release `/health` assertion restored:
  `grep -q 'v1+v2-applied'` (line 117). The release (B-04 + df333b8) had
  changed it to a filename regex, removed the `paths` filter, and added a
  `render-blueprint` job — all gone.
- `render.yaml` — identical to `23d622d`. The release had renamed the
  service `ap-invoice-api` → `payablefix` and fixed Vercel→Netlify
  comments — all reverted.
- Netlify config lives at `apps/web/netlify.toml` (no repo-root
  `netlify.toml` exists in either tree); diff 0 lines vs `23d622d`.
- `/health` schema-version expectation restored to the pre-release
  heuristic in `main.py`: `v1-not-applied` / `v1-applied` /
  `v1+v2-applied` (no B-04 filename behaviour).
- `scripts/migrate-ci.py` mode back to 100644 (the Gate G EXE001 fix is
  reverted, matching pre-release main).
- `docs/project/FINAL_TEST_VERIFICATION.md` (Gate G record) absent;
  `docs/project/FINAL_CANONICAL_TREE_INTEGRATION.md` (integration record)
  absent; `apps/api/tests/unit/test_monitoring_workflow.py` (Gate C) absent.
- Both new migration files are absent at the reverted HEAD:
  `ls supabase/migrations/ | grep -c 2026112312000` = 0.

## 8. What Git rollback does NOT do

Unchanged from the prior run — see the prior full rehearsal §7/§8 for the
redeploy procedure and runbook (rollback targets per coordinator ruling
D-8: Netlify deployment `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render
deployment `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`; pre-RC-3 IDs
`6aff0d15…` / `dep-dbvgqaks728c73e54bb0` @ `e79a952` are RC-3's own
rollback targets, NOT this release's) and §7.2 for the DB note. **This
delta rehearsal did NOT execute either redeploy** and does not claim the
hosted rollback works — only that the Git rollback is proven for the new
canonical tree.

Database (carried forward, log `05-db-rollback-note.md`): the hosted DB
DROP demonstration was NOT re-done (already proven on the prior run). The
two migration files are still the only new ones in this tree
(`git diff 23d622d..60e6e4e --name-only -- supabase/migrations/`), so the
prior DB-persistence analysis applies unchanged: the function
`membership_for_user` persists on a migrated DB after a Git rollback, is
inert under the old backend, and the P6-01 bug remains under the old
backend (known RC-3 behaviour). No hosted DB was touched in this run.

## 9. Operator runbook (founder-approved rollback, in order)

Same as the prior run's §8, with the revert sequence replaced by §4 above
(15 reverts; the proof HEAD is `3e508b4`, tree `78316c03…`). Do NOT merge
the revert branch into `main` without a separate founder approval naming
it.

## 10. Verdict

**ROLLBACK PROVEN (Git) for the new canonical tree `60e6e4e`:** the full
15-step revert sequence reproduces the pre-release main tree byte-for-byte
(`78316c03…`, `git diff 23d622d` empty), with zero conflicts, on the first
attempt. The workflow/config restoration and the migration-file removal
are proven by the same empty diff, with the delta-specific items
(monitoring allowlist values, `migrate-ci.py` mode, Gate G record file)
verified individually in log `04-workflow-restore.md`. The DB DROP was
demonstrated on a local scratch database in the prior run and carried
forward by reference; the hosted redeploy procedure is documented from
the release tree's own checklists and was NOT executed.

What would change the verdict: a different canonical head (any commit
added to `work/preflight-gate-g` after `60e6e4e` invalidates this
rehearsal — re-run it on the new head); a hosted migration applied by a
different path than the two files listed in §8; or a Netlify credit
balance of zero at rollback time (the Git rollback would still hold, but
the web redeploy step would be impossible until Dec 15).
