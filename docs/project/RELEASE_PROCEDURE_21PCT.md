# Release Procedure — PayableFix "Final 21%" (corrected, Phase 5; RE-POINTED at the final tree, Phases 15–16)

**Branch:** `work/24pct-final-deliverables` (this file; procedure
originated on `work/21pct-p5-release` from `work/24pct-final-deliverables` @ `aea7a3f`).
**Date:** 2026-11-23. **Status: PROCEDURE — nothing here merges, deploys,
publishes, or spends anything.** Every step below requires the
founder/coordinator go-ahead named in the step. If any step fails, stop at
that step; do not skip ahead.

**RE-POINTING NOTE (Phases 15–16):** P5 wrote this procedure against the
B-then-A tree `c18a1ff6…`. The release tree is now the FINAL integrated
tree `ae0e757` (tree `a61139be…`). Every tree hash, merge step, and
verification claim below has been re-pointed at the final tree; the
B-then-A steps survive as Stage 1 of a three-stage sequence (§1), and
the OCR caveat that was open in P5 is now resolved (the OCR tree exists:
`df333b8`). Do not substitute SHAs into the steps below — the stage
gates are the hashes in §0.

**Companions:** `FINAL_RELEASE_APPROVAL_PACKAGE.md` (the approval document;
§§1–2 and Q8 of the 24% package are superseded by §§1–3 below),
`RELEASE_SEQUENCE_24PCT.md`, `CI_GATE_24PCT.md`,
`docs/project/RELEASE_TREE_EQUIVALENCE_REPORT.md` (Phase 4 recon,
`work/21pct-tree-recon` @ `4ffdd18`, plus the Final 21% addendum),
`docs/project/PHASE8_CI_COVERAGE_REPORT.md` §8 (post-merge CI gate).

## 0. Identity — exact references (re-verified 2026-11-23, local + remote)

| Ref | Value |
|---|---|
| Pre-release `main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` (`23d622d`), tree `78316c03435ee1f3596e6d9688a68fbd1fe0e468` |
| Candidate A (code) | `work/24pct-c11e-po-normalization` @ `d17a9c71d858b5c41ed6ea3b9387e592e91c289b`, tree `76ff91b12fa5b316319d9da94f428d12d0c44254` |
| Candidate B (docs) | `work/24pct-docs-integration` @ `9b80d9fdce0235dab8aaa7987b44e72a60f56a5c`, tree `88fb973a76a130b81b0ca90d54297c318c0fd962` |
| OCR work | `work/24pct-ocr` @ `b365b73` (F-1 one-line fix on `8dcb9a9`) |
| P6 security | `work/21pct-p6-security` @ `bb61f56` (incl. migration `20261123120000`) |
| P7 ERP | `work/21pct-p7-erp` @ `4b1d819` |
| P10 code | `work/21pct-p10-code` @ `ffa7da4` |
| P9 backup (port source) | `work/21pct-p9-backup` @ `d4f2826` (6 scripts-only files) |
| Merge base (all pairs) | `23d622d` — both candidates branch from current `main`; `git merge-base main A` = `git merge-base main B` = `git merge-base B A` = `23d622d` |
| Stage-1 tree (B then A + ADR fix) | `work/24pct-final-combined` @ `53c7d3b`, tree `c18a1ff63015a38852dc8c886245d7fe8518ee52` |
| Stage-2 tree (OCR + docker-smoke fix) | `work/21pct-final-combined` @ `df333b8`, tree `df565822eb94beb9d3a71e38a15b04737e5f2f10` |
| **Final tree (the release tree)** | **`work/21pct-final-integrated` @ `ae0e7578feff51ba3de1221680e831e5313e48db` (`ae0e757`), tree `a61139be42238b3a5ba8f2be5ea40795fb36a775`** |
| Production (unchanged) | Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` |
| Rollback targets (for THIS release) | Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (the RC-3 production deploys — see §2.4; D-8 RESOLVED by coordinator ruling, do not re-open) |
| Netlify credits | **192.8/300 as of 2026-11-22 00:42 PKT — NOT freshly verified** (no CLI/connector in this environment). One publish = flat 15 credits → ~177.8 projected. Re-read the dashboard before publishing. |

### OCR-tree caveat (RESOLVED in the Final 21% program)

P5 wrote this procedure before the INT worker finished the new
combined tree with OCR. That tree now exists
(`work/21pct-final-combined` @ `df333b8`, tree `df565822…`),
and the final tree `ae0e757` includes it. The procedure below is
written against the final tree; the B-then-A steps are Stage 1,
not the whole release. **Do not substitute SHAs into the steps
below** — the stage gates are the hashes in the table above.

## 1. Merge procedure — staged: B, then A, then OCR, then P6 → P7 → P10, then the P9 port (re-pointed at `ae0e757`)

The release is a STAGED sequence, not a single merge. Stage 1 is
P5's B-then-A procedure (reproducibility-PROVEN from scratch).
Stages 2–3 were verified on the integration branches (INT /
FINAL-INT), NOT by a fresh from-main scratch reproduction —
**a scratch reproduction of the whole staged sequence is a
REQUIRED pre-merge step (see §1.0.5).** Each stage has its own
tree gate (§1.4/§1.8/§1.9). Full detail + the approval
wordings: `FINAL_RELEASE_APPROVAL_PACKAGE.md` §15/§24.

### 1.0 Preconditions (all must hold before any merge)

1. Founder approval names the exact commits: FR-02 names the
   FINAL tree `ae0e757` (merge + deploy); FR-03 names `9b80d9f`
   (B, merge). The staged sequence also merges `d17a9c7` (A),
   `b365b73` (OCR), `bb61f56` (P6), `4b1d819` (P7), `ffa7da4`
   (P10-code) and ports 6 files from `d4f2826` (P9) — those
   heads are named by the FR-02 approval of `ae0e757`, whose
   history contains them; do not approve `d17a9c7`, `53c7d3b`,
   or `df333b8` as the release. A generic "ship it" does not
   authorise this release.
2. `origin/main` is still `23d622d`. If main has moved, STOP: re-run the
   `git merge-tree` simulation (§1.4) and re-establish tree equality before
   merging. Do not substitute a different SHA.
3. **Netlify auto-publishing lock re-verified** (founder dashboard action —
   see §1.1). No merge until the lock check passes.
4. No PR is created for this release (a PR would build an unapproved
   Netlify deploy preview; see `CI_GATE_24PCT.md` §3).
5. **Scratch reproduction of the full staged sequence (REQUIRED,
   new in the re-pointing):** replay stages 1–3 (§§1.2–1.9) from
   `main` @ `23d622d` in a scratch worktree and require tree
   equality at each stage gate (`c18a1ff6…` → `df565822…` →
   `a61139be…`). Do not merge anything to `main` until the replay
   lands exactly on `a61139be…`. P5 proved Stage 1 from scratch;
   stages 2–3 have never been replayed from `main`.

### 1.1 Step 0 — Netlify lock check (founder-side, before any merge)

**The lock — not `[skip netlify]` — is what prevents an unapproved publish.
The procedure does not depend on the marker alone.**

- **Exact check (Netlify dashboard → site `payablefix` → Deploys):** the
  published deploy `6b01eda00da4112d6b93b5c8` must show the **"Auto
  Publishing Locked"** badge and the text **"Publishing is locked to this
  deploy"**. Record the badge state and the time of the check in the
  execution ledger. If the badge is absent, or publishing is locked to a
  different deploy, **STOP — do not merge**.
- **Evidence status (stated honestly):**
  - Last **verified** read-only observation: **2026-11-21 ~01:41–01:43 PKT**,
    `RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md` §7 — badge present,
    "Publishing is locked to this deploy", published deploy `6aff0d15` @
    `e79a952`. The PR #4 release ledger (`EXECUTION_LEDGER.md`) records the
    same badge confirmed 2026-11-19, and the RC-3 package records
    auto-publishing LOCKED for its publish (2026-11-22 ~00:19 PKT).
  - **NOT freshly re-verified since 2026-11-21.** It **cannot** be
    re-verified read-only from this environment: there is no Netlify CLI,
    no Netlify connector, and no dashboard access here. That is why this
    check is a **founder-side pre-merge step**, not an agent assertion.
  - Do not treat the RC-3 package's "auto-publishing stays LOCKED" wording
    as a fresh verification — it is carried forward from the 2026-11-21
    observation.
- **What `[skip netlify]` does and does not do (evidence):**
  - It is a Netlify-documented commit-message marker that **skips that
    push's build** (`RELEASE_CHECKLIST.md` §3). It controls whether a build
    runs; it does not lock publishing.
  - Whether it suppresses a **PR-triggered preview build is NOT
    established** by any repo doc or read-only check (`CI_GATE_24PCT.md`
    §3) — an unverified marker is not a safe path, and any later push to a
    PR branch without the marker would build a preview anyway.
  - With the lock ON, no push auto-publishes regardless of the marker. With
    the lock OFF, an unmarked push (the A merge) would auto-publish
    immediately. That is why the lock check precedes the merge and why the
    marker is never treated as the publish protection.
- **Per-step Netlify behaviour (with the lock verified ON):**
  - B merge (message carries `[skip netlify]`): Netlify skips that push's
    build; nothing publishes.
  - A merge (message does **not** carry the marker — see §1.3): Netlify
    builds the push; the built deploy waits in the dashboard and **nothing
    publishes** until the founder manually publishes it (§3 of the approval
    package). If no build appears for the A push, STOP — there is nothing
    to publish (cf. `CI_GATE_24PCT.md` §6.1).

### 1.2 Step 1 — Merge Candidate B (docs)

```bash
git checkout main
git pull --ff-only origin main          # must still be 23d622d; if it moved, STOP (§1.0.2)
git merge --no-ff work/24pct-docs-integration \
  -m "final: merge docs candidate B work/24pct-docs-integration @ 9b80d9f (docs-only) [skip netlify]"
```

- `--no-ff` is **required**, not cosmetic: `main` (`23d622d`) is an ancestor
  of Candidate B, so a plain `git merge` would fast-forward to `9b80d9f`
  with no merge commit. The release history must show the B merge as its
  own commit (needed for the two-revert recovery in §2).
- Expected result: clean merge, **zero conflicts** (82 files, +19,871/−260).
- Verify immediately, before pushing or proceeding:
  ```bash
  git log --format='%H %P' -1 HEAD        # exactly 2 parents: 23d622d... + 9b80d9f...
  git rev-parse HEAD^{tree}               # must equal 88fb973a76a130b81b0ca90d54297c318c0fd962 (B's tree)
  ```
  If the tree differs, STOP — do not proceed to the A merge.

### 1.3 Step 2 — Merge Candidate A (code)

```bash
git merge --no-ff work/24pct-c11e-po-normalization \
  -m "final: merge code candidate A work/24pct-c11e-po-normalization @ d17a9c7"
```

- **Message rule (read carefully — message and tree are different things):**
  the A merge message must **not** contain `[skip netlify]`, or Netlify
  skips that push's build and there is nothing to publish
  (`CI_GATE_24PCT.md` §6.1, `RELEASE_CHECKLIST.md` §6). The tree hash is
  unaffected by the message, so omitting the marker does **not** change the
  tree-equality target in §1.4. (The tested combined tree `53c7d3b`'s own
  merge commits *do* carry the marker — those are verification-only
  commits, not the release merges. Do not copy their messages verbatim.)
- Expected result: exactly the **six** conflicts below, all docs/workflow,
  **no application-code conflict** (`git diff d17a9c7 HEAD -- apps supabase
  Makefile` must be empty after the merge — the integrated tree's
  application code is exactly Candidate A's). Any seventh conflict, or any
  conflict under `apps/` or `supabase/`, means the tree has moved: STOP and
  report.
- Resolve each conflict exactly as follows (verified byte-for-byte against
  the original merge `aa2cb84` — see §1.5). Whitespace artifacts are part
  of the resolution: reproduce them, do not "fix" them (fixing one changes
  the tree hash and breaks §1.4).

| # | File | Resolution |
|---|---|---|
| 1 | `.github/workflows/docker-smoke.yml` (2 hunks) | Take the B/CI version wholesale: `git checkout --ours -- .github/workflows/docker-smoke.yml`. The `paths` filter is dropped, `workflow_dispatch` is added, and the `render-blueprint` job is present. Correct: the filter is a recurring coverage risk (it silently skipped the gate for merges outside the listed paths, and the list had already needed widening once). |
| 2 | `API.md` (2 hunks) | Hunk 1: keep B's full 23-route table + "Notes on the table" block; insert A's C-05 paragraph (`PUT /settings` accepted ranges) directly under the `### Invoices` heading, before `**POST /invoices**`, with **no blank line** between the heading and the paragraph. Hunk 2: keep B's 409 row (including `INVOICE_TERMINAL` — raised in code at `services/exceptions.py:209` and `services/invoices.py:1036,1260`); keep a corrected 422 row (Pydantic request-validation errors only) with an appended sentence stating `EXTRACTION_FAILED` does not exist as an error response — and reproduce the joined-line artifact: the 422 row and the 429 row are on **one line** (`…not an error response. \|\| 429 \| …`). Replace the trailing paragraph's last sentence with the C-08 wording naming `validation_error_handler` (`main.py:146-172`). |
| 3 | `DATABASE.md` (2 hunks) | Hunk 1 (§4 audit chain): keep B's long audit-chain bullet (append-only enforced by the `BEFORE UPDATE OR DELETE` trigger, **not** by grants — the app role does hold an `UPDATE` grant) and append A's `Audit payloads (C-16/B-08)` bullet. Reproduce the artifact: **no blank line** between the payload bullet and the `## 5. Row-Level Security` heading. Hunk 2 (§10 Backup): keep B's long "no hosted backup" paragraph. Reproduce the artifact: the file has **no trailing newline** in the merged tree. |
| 4 | `SETUP.md` (1 hunk, §9 backups bullet) | Take B wholesale: `git checkout --ours -- SETUP.md`, then reproduce the artifact: **no blank line** between the backups bullet and the `## 10.` heading (delete the blank line the checkout leaves there). |
| 5 | `docs/adr/README.md` (1 hunk, table rows) | Keep B's ADR-005 ("Decided 2026-11-15") and ADR-007 rows; add A's ADR-008 row; **no ADR-006 row** (no `0006` file exists on either branch; the text below the table confirms ADR-006 was dropped for thin evidence). Reproduce the defect: in the A-merge commit the ADR-007 and ADR-008 rows are **joined on one line** (missing newline). The follow-up commit in §1.4 splits them. |
| 6 | `docs/operations/RELEASE_CHECKLIST.md` (1 hunk, §3 cost review) | B's balance line (B's line breaks) + A's billing-lag note: insert `; billing lags ~15–30 min, so a` after `period ends Dec 14, 2026` and continue on two further lines (`reading less than 30 minutes old is provisional — re-read` / `before deciding).`), keeping B's `If it would not, stop and tell the founder — do not publish.` on its own line. Reproduce the artifact: **no blank line** between that line and the `- [ ] Confirm this release is worth a publish.` item. |

- After resolving all six, verify each file byte-for-byte against the
  reference resolution before committing:
  ```bash
  git diff aa2cb84 -- .github/workflows/docker-smoke.yml API.md DATABASE.md SETUP.md docs/adr/README.md docs/operations/RELEASE_CHECKLIST.md
  # must be EMPTY — every file identical to aa2cb84's resolved version
  ```
  Then commit with the conflict list in the message (copy the message of
  `aa2cb84`, except the `[skip netlify]` marker is omitted per §1.3):
  ```bash
  git add -A && git commit -m "final: merge code candidate A work/24pct-c11e-po-normalization @ d17a9c7" -m "Conflicts (all docs/workflow, no application code): docker-smoke.yml (resolved to B/CI version: paths filter dropped, workflow_dispatch + render-blueprint job); API.md (kept B full endpoint table + A C-05 settings-ranges note; kept B INVOICE_TERMINAL 409 row + corrected A 422 row — A wrongly listed EXTRACTION_FAILED, which does not exist in code — and fixed the trailing 422 paragraph for C-08); DATABASE.md (kept B audit-chain + backup sections, added A C-16/B-08 payload bullet); SETUP.md (kept B); docs/adr/README.md (kept B ADR-005/007 rows, added ADR-008 row; no ADR-006 row — no 0006 file exists on either branch); RELEASE_CHECKLIST.md (B balance line + A billing-lag note)."
  ```
- Verify immediately:
  ```bash
  git log --format='%H %P' -1 HEAD        # exactly 2 parents: <B-merge> + d17a9c7...
  git rev-parse HEAD^{tree}               # must equal 2cee17810aa762b6e2cefa7d28114694b8e773f7 (aa2cb84's tree)
  git diff d17a9c7 HEAD -- apps supabase Makefile   # must be EMPTY (app code = A exactly)
  ```

### 1.4 Step 3 — ADR README row-break fix (follow-up commit)

```bash
# In docs/adr/README.md, split the joined ADR-007/008 line into two rows:
#   | ADR-007 | ... follow-ups) |
#   | ADR-008 | Approved invoices are terminal for direct correction | Accepted |
git add docs/adr/README.md
git commit -m "final: fix ADR README table row break (ADR-007/008 were joined) [skip netlify]"
```

- This commit is docs-only and carries `[skip netlify]` (no new build is
  needed for it — it rides on the A merge's build). It is the last commit
  of Stage 1, not of the release — Stages 2–3 follow (§§1.8–1.9).
- **Stage-1 tree-equality gate (hard gate, before proceeding to Stage 2):**
  ```bash
  git rev-parse HEAD^{tree}               # must equal c18a1ff63015a38852dc8c886245d7fe8518ee52
  git diff 53c7d3b HEAD                    # must be EMPTY — zero files differ
  ```
  This is the acceptance criterion for Stage 1. Never compare merged
  `main` solely to Candidate A's tree (B contributes 82 files, including
  docs and CI workflows), and never declare equivalence on application
  files alone while ignoring changed CI workflows (`.github/workflows/
  ci.yml`, `docker-smoke.yml`, `monitoring.yml` all change in this
  integration). If the tree differs, the merge introduced something never
  tested — STOP, do not deploy, do not proceed to Stage 2.
- Do NOT push `main` after Stage 1. (Commit SHAs on the real
  run will differ from the verification run in §1.5 — timestamps and the
  A-merge message differ. Tree hashes must match exactly; SHAs must not be
  expected to match.) Push only after the FINAL gate (§1.9) passes.

### 1.5 Reproducibility verification (fresh scratch run, 2026-11-23)

Performed in a fresh scratch worktree `21pct-p5-repro` (branch
`work/21pct-p5-repro`, from `main` @ `23d622d`), running exactly the
commands in §§1.2–1.4:

| Step | Result |
|---|---|
| B merge | Clean, zero conflicts. Commit `c917d08`; parents `23d622d` + `9b80d9f`; tree `88fb973a…` = B's tree. |
| A merge | Exactly the six conflicts in §1.3, no others, no application-code conflict. Resolved per §1.3; per-file `git diff aa2cb84 -- <file>` empty for all six (after correcting three hand-resolution deviations found by the diff itself: the SETUP.md blank line, the RELEASE_CHECKLIST.md blank line, and the ADR joined-row separator — each corrected to the reference resolution, not silently "fixed"). Commit `50efb91`; tree `2cee1781…` = `aa2cb84`'s tree; `git diff d17a9c7 HEAD -- apps supabase Makefile` empty. |
| ADR fix | Commit `e216941`; tree `c18a1ff6…`. |
| Gate | `git rev-parse HEAD^{tree}` = `c18a1ff63015a38852dc8c886245d7fe8518ee52`; `git diff 53c7d3b HEAD` **empty**; `git status` clean. |

**Conclusion: the documented procedure reproduces the tested tree
exactly.** No step in the procedure failed to reproduce; no procedure fix
was needed (three resolution details were pinned down to byte level during
verification — the whitespace artifacts in §1.3 — and are now written into
the procedure so the real run does not have to rediscover them).

One process note: the first attempt at the A merge was queued behind the
shared `~/workspace/21pct-test-lock` (sibling workers were running pytest
under it). The merge is git-only — it touches no database and no test
suite — so it was re-run **without** the lock rather than waiting or
disturbing a sibling's run. Git-only merge/revert work does not need the
test lock; only test runs do.

### 1.8 Stage 2 — OCR integration + docker-smoke fix (INT, verified on its branch)

```bash
# Step 4 — Merge OCR (one conflict expected, nothing else):
git merge --no-ff work/24pct-ocr \
  -m "final: merge OCR work work/24pct-ocr @ b365b73 (F-1 fix) [skip netlify]"
#    Expected conflict: exactly one, eval/run_27pct.py (both sides fixed
#    the "n=2 per cell" header). Resolve by preserving BOTH: OCR's
#    probes-only conditional + HEAD's _cell_n_label(agg). Any other
#    conflict: STOP and report — the tree has moved.
# Step 5 — Docker-smoke one-line fix (the P8 P0):
#    In .github/workflows/docker-smoke.yml, replace the 'v1+v2-applied'
#    grep with Candidate A's filename-regex assertion (byte-identical to
#    d17a9c7:.github/workflows/docker-smoke.yml:140).
git add .github/workflows/docker-smoke.yml
git commit -m "final: docker-smoke asserts the /health migration filename (P8 P0) [skip netlify]"
```

- **Stage-2 tree-equality gate (hard gate, before Stage 3):**
  ```bash
  git rev-parse HEAD^{tree}               # must equal df565822eb94beb9d3a71e38a15b04737e5f2f10
  git diff df333b8 HEAD                    # must be EMPTY — zero files differ
  ```
  INT verified: the diff vs the recon tree is EXACTLY 7 files (6 OCR
  + `docker-smoke.yml`); API 464/2/0, vitest 145/145, E2E
  upload/extraction/session 20/20, docker-smoke new assertion PASS /
  old assertion WOULD-FAIL on the same `/health` body. If the tree
  differs, STOP.

### 1.9 Stage 3 — P6, P7, P10 merges + P9 port + wiring (FINAL-INT, verified on its branch)

```bash
# Step 6 — Merge P6 (security, incl. migration 20261123120000):
git merge --no-ff work/21pct-p6-security \
  -m "final: merge security work work/21pct-p6-security @ bb61f56 [skip netlify]"
# Step 7 — Merge P7 (ERP):
git merge --no-ff work/21pct-p7-erp \
  -m "final: merge ERP work work/21pct-p7-erp @ 4b1d819 [skip netlify]"
# Step 8 — Merge P10-code (N-11 blank-key fix + C-09 stage-1 CI coverage):
git merge --no-ff work/21pct-p10-code \
  -m "final: merge gaps work work/21pct-p10-code @ ffa7da4 [skip netlify]"
#    Order P6 → P7 → P10 is the FINAL-INT order; do not reorder. If any
#    of these three merges conflicts: STOP and report — FINAL-INT's
#    merges were clean on the same base, so a conflict means the tree
#    has moved.
# Step 9 — P9 step-7 port (NOT a merge — a patch application):
#    Apply the 3 scripts-only files from work/21pct-p9-backup @ d4f2826
#    (same merge-base d17a9c7; the patch applies cleanly):
#      scripts/db-apply-app-role-grants.sql (new)
#      scripts/verify_restored_rls.py (new)
#      scripts/tests/test_verify_restored_rls.sh (new)
#    (Verify the exact file list against the FINAL-INT port commit
#    db595c5 before applying — if the list differs, STOP.)
git add scripts/
git commit -m "final: port P9 step-7 RLS verification into the release tree [skip netlify]"
# Step 10 — Wiring follow-up (the db595c5 staging miss: the wiring edits
#    to the three drill scripts were left unstaged in the port commit).
#    Apply the same 55 wiring lines to:
#      scripts/backup-drill.sh (step-7 call)
#      scripts/restore-drill.sh (step-7 call)
#      scripts/pg-tools.sh (apply_app_role_grants wiring)
git add scripts/
git commit -m "final: include step-7 drill-script wiring (left unstaged in port)"
#    NOTE: this final commit's message must NOT carry [skip netlify] —
#    it is the last commit pushed, and Netlify must build the final tree.
```

- **FINAL tree-equality gate (hard gate, before any CI wait or deploy):**
  ```bash
  git rev-parse HEAD^{tree}               # must equal a61139be42238b3a5ba8f2be5ea40795fb36a775
  git diff ae0e757 HEAD                    # must be EMPTY — zero files differ
  git log --format='%H %P' -1 HEAD        # exactly 2 parents for each merge commit above
  ```
  This is the only acceptance criterion for the release merges. If
  the tree differs, the merge introduced something never tested —
  STOP, do not deploy. Push `main` only after this gate passes.
  (Commit SHAs on the real run will differ from the integration
  runs — timestamps and merge messages differ. Tree hashes must
  match exactly; SHAs must not be expected to match.)
- **Message rule for the whole sequence:** every stage commit
  carries `[skip netlify]` EXCEPT the Stage-1 A merge (step 3,
  no marker — it needs a build if the release stopped there)
  and the final wiring commit (step 10, no marker — Netlify must
  build the final tree). The tree hash is unaffected by the
  message, so the marker choice never changes a gate target.

### 1.6 CI trigger + Netlify behaviour per step (read from the files)

Workflow files were read on `main` (`23d622d`), Candidate A (`d17a9c7`),
Candidate B (`9b80d9f`), and the combined tree (`53c7d3b`).

| Workflow | `main` triggers | Candidate A triggers | Candidate B / combined-tree triggers |
|---|---|---|---|
| `ci.yml` ("CI", 5 jobs: API, Web, Secret scan, Dependency audit, E2E smoke) | `push` to `main` only; `pull_request` (any branch); no `workflow_dispatch` | same as `main` | `push` to `main`; `pull_request`; **plus `workflow_dispatch`** (added by the CI workstream so a future candidate can be gated with `gh workflow run ci.yml --ref <branch>` without opening a PR). Jobs otherwise identical except the C-10 `ruff format --check` step. |
| `docker-smoke.yml` ("Docker smoke": real production image build + start, `/health`, restricted-role check) | `push` to `main` + `pull_request`, **both with a `paths` filter**: `apps/api/**`, `.github/workflows/docker-smoke.yml` only | `push` to `main` + `pull_request`, `paths` filter **widened**: `apps/api/**`, `supabase/migrations/**`, `scripts/db-migrate.sh`, `scripts/db-create-app-role.sql`, `apps/api/pyproject.toml`, `apps/api/uv.lock`, `.github/workflows/docker-smoke.yml` | **No `paths` filter on either trigger** (dropped — the filter silently skipped the gate for merges outside the listed paths, and the list had already needed widening once); **plus `workflow_dispatch`**; **plus a `render-blueprint` job** (validates `render.yaml` references). This is the version the A-merge conflict resolution keeps (§1.3 #1). |
| `monitoring.yml` ("Monitoring (6-hourly probe)") | `schedule` cron `17 */6 * * *`; `workflow_dispatch`; no checkout | identical | identical (plus a comment-only change in the combined tree). **Not a merge gate** — it probes the live deployment, not a commit. |

**What runs on each release step:**

- **B merge push to `main`:** `ci.yml` runs (push trigger; the workflow
  file in the new commit is B's version, which also carries
  `workflow_dispatch` — irrelevant for a push). `docker-smoke.yml` runs
  (push trigger; the new commit's workflow file is B's version with **no**
  `paths` filter — it runs even though the B merge touches no `apps/api/**`
  file; under `main`'s old filter it would also have run, because B's diff
  touches `.github/workflows/docker-smoke.yml` itself, which is in the old
  list). `monitoring.yml` does not run (schedule only). Netlify: build
  skipped (`[skip netlify]`), nothing publishes (lock).
- **A merge push to `main`:** `ci.yml` runs (all 5 jobs). `docker-smoke`
  runs (no `paths` filter in the merged tree; and A touches `apps/api/**`
  anyway, so it would run under every version of the filter). Netlify:
  builds the push (no marker), nothing publishes (lock) — the built deploy
  waits in the dashboard for the manual publish.
- **Stages 2–3 pushes (steps 4–10):** every push to `main` triggers
  `ci.yml` + `docker-smoke.yml` (no `paths` filter in the merged tree),
  so intermediate runs fire on each step. **Do not gate on them** —
  the only post-merge CI gate is §1.7 on the FINAL push. Netlify
  builds are skipped for steps 4–9 (`[skip netlify]`); step 10 (the
  final wiring commit, no marker) builds the final tree, and nothing
  publishes until the founder manually publishes after §1.7 passes.
  (The A-merge build from Stage 1 is superseded by the step-10 build;
  publish only the step-10 build.)
- **Branch pushes run nothing:** `push` triggers are `main`-only on all
  three workflows in every version. Pushing a candidate branch triggers no
  workflow. The only pre-merge CI route would be a PR — rejected, because a
  PR builds an unapproved Netlify deploy preview (`CI_GATE_24PCT.md` §3).
  Post-merge CI on the merge SHA is therefore the first hosted-CI run of
  this tree and is a **hard gate before any deploy** (see §1.7).
- **`render.yaml` is read by no job on `main` or Candidate A.** Only the
  merged tree's `render-blueprint` job (from B) checks it — and only the
  repo side (`dockerfilePath`, `healthCheckPath`, `plan`, `autoDeploy`);
  the dashboard side (service name `payablefix` vs blueprint
  `ap-invoice-api`, env vars, the actual deploy) stays a manual
  pre-redeploy check in the release sequence.

### 1.7 Post-merge CI gate (hard gate — no deploy before it passes)

After the FINAL tree check (§1.9) passes and `main` is pushed, wait for the
push-triggered runs **on the merge SHA** (the final merge commit — the
wiring follow-up commit if the founder prefers the final HEAD instead,
but record which SHA was gated):

| Workflow | Run to check | Pass criteria |
|---|---|---|
| CI (`.github/workflows/ci.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow ci.yml --limit 3`, then `gh api repos/riphahsahiwal/payablefix/actions/runs/<id>/jobs` | **All 5 jobs `success`**: API (ruff, mypy, pytest), Web (lint, test, build), Secret scan, Dependency audit (pip-audit), E2E smoke (approve/reject + login). Any other conclusion (`failure`, `cancelled`, `skipped`) fails the gate. |
| Docker smoke (`.github/workflows/docker-smoke.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow docker-smoke.yml --limit 3` | **Job `docker-smoke` `success`** (real production image built, fail-closed guard proven, container started as `ap_invoice_app`, `/health` `status: ok`, `db: up`, `schema_version` matching the filename pattern `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"` — **NOT** `v1+v2-applied`; on this tree the expected value is `20261123120000_decider_membership_lookup.sql` — CORRECTED Phases 15–16; P5's `v1+v2-applied` expectation was stale for the B-04 `/health`) **and job `render-blueprint` `success`**. |
| Monitoring (`.github/workflows/monitoring.yml`) | — | **Not a gate.** Schedule/`workflow_dispatch` only; it probes the live deployment after release. Do not wait for it before deploying. |

**Any failure or any tree mismatch = NO-GO: stop, report, do not deploy.**
Post-merge CI does **not** re-verify the full 57-spec E2E suite (CI runs
only the approve/reject/login smoke specs) — full-E2E evidence for the
merged tree is the local run on the identical tree (`ae0e757`, §11 of the
approval package). It also
does not re-verify `render.yaml` dashboard values.

## 2. Rollback — correct Git recovery for a staged multi-merge release (re-pointed)

### 2.0 The error being corrected

The approval package (and the release sequence §7, for the single-merge
case) said: revert the merge commit and the pre-release tree is restored.
**That is wrong for a multi-merge release.** `git revert -m 1 <merge-sha>`
applies the inverse of (merge tree − first-parent tree) for that merge only.
Reverting only one of several merge commits leaves the other merges'
content in place. The corrected procedure below was **proven by experiment**
for B+A (§2.1); the full staged revert for this release (§2.2) follows the
same rule (most recent first) but has NOT been proven by experiment —
see the honest limit in the approval package §22.

### 2.1 Experiment evidence (scratch worktrees, 2026-11-23)

Starting state for all three runs: the reproduced B-then-A history from
§1.5 (`e216941`: B merge `c917d08`, A merge `50efb91`, ADR fix on top).
Pre-release `main` tree: `78316c03…`.

| Experiment | Commands | Result |
|---|---|---|
| **A. Revert ONLY the A merge** (the single-revert the old docs suggested) | `git revert -m 1 50efb91 --no-edit` | **FAILED to restore the pre-release tree.** The revert itself **conflicted** on `docs/adr/README.md` (the ADR-fix follow-up commit touches the same lines the revert removes — resolved by deleting the ADR-008 row, i.e. taking the pre-A table). After resolution, HEAD `3ada365`, tree `88fb973a…` — **exactly the B-merge tree**. `git diff 23d622d HEAD`: **82 files differ** (+19,871/−260) — all of Candidate B's content (docs, CI workflows, `monitoring.yml`, `RELEASE_CHECKLIST.md`, …) is still on `main`. The release is not undone; only its code half is. |
| **B. Revert BOTH merges, in order (A first, then B)** | `git revert -m 1 50efb91 --no-edit` (as in A, same README conflict + resolution), then `git revert -m 1 c917d08 --no-edit` | **SUCCESS.** The B revert was clean (no conflicts). HEAD `5553e02`, tree `78316c03…` — **`git diff 23d622d HEAD` empty: the tree is exactly pre-release `main`'s tree.** |
| **C. Wrong order (B first, then A)** | `git revert -m 1 c917d08 --no-edit` on a fresh copy of `e216941` | **Conflicts on 5 files** (`API.md`, `DATABASE.md`, `SETUP.md`, `docs/adr/README.md`, `docs/operations/RELEASE_CHECKLIST.md`) — the files A modified on top of B. Aborted with `git revert --abort`; HEAD back to `e216941`, no harm done. Order matters: the most recent merge must be reverted first. |

### 2.2 Correct Git recovery procedure (merged, not yet deployed)

Use this when the merges are on `main` but nothing has been deployed yet.
Do it on `main`, as new revert commits (never rewrite `main`'s history, never
force-push). Revert in strict reverse chronological order — most recent
first — verifying the tree after each step against the known stage trees
(§1.4/§1.8/§1.9). Full step list + the honest limit (the 10-step revert
is unproven beyond B+A): approval package §22.

```bash
git checkout main
git pull --ff-only origin main
# 1. Revert the wiring follow-up commit (non-merge revert):
git revert <wiring-sha> --no-edit
#    Expected: clean. Verify the tree.
# 2. Revert the P9 port commit (non-merge revert):
git revert <port-sha> --no-edit
#    Expected: clean (scripts-only files). Verify the tree.
# 3. Revert the P10 merge:
git revert -m 1 <P10-merge-sha> --no-edit
# 4. Revert the P7 merge:
git revert -m 1 <P7-merge-sha> --no-edit
# 5. Revert the P6 merge:
git revert -m 1 <P6-merge-sha> --no-edit
# 6. Revert the docker-smoke fix commit (non-merge revert):
git revert <smoke-fix-sha> --no-edit
# 7. Revert the OCR merge:
git revert -m 1 <OCR-merge-sha> --no-edit
# 8. Revert the ADR fix commit (non-merge revert):
git revert <ADR-fix-sha> --no-edit
# 9. Revert the A merge:
git revert -m 1 <A-merge-sha> --no-edit
#    Expected: one conflict, docs/adr/README.md (only if the ADR-fix
#    follow-up commit is on main — it is, per §1.4). Resolve it by
#    deleting the ADR-008 row and the conflict markers, keeping the
#    pre-A table (ADR-005 "Decided 2026-11-15", ADR-007, no ADR-008),
#    then: git add docs/adr/README.md && GIT_EDITOR=true git revert --continue --no-edit
#    If the revert conflicts on any OTHER file, STOP and report — the
#    tree has moved since the release merge.
#    Verify: git rev-parse HEAD^{tree} must equal 88fb973a76a130b81b0ca90d54297c318c0fd962 (the B-merge tree).
# 10. Revert the B merge SECOND-TO-LAST (last step):
git revert -m 1 <B-merge-sha> --no-edit
#    Expected: clean, no conflicts.
# 11. Verify the recovery (hard check):
git rev-parse HEAD^{tree}               # must equal 78316c03435ee1f3596e6d9688a68fbd1fe0e468 (pre-release main's tree)
git diff 23d622d HEAD                    # must be EMPTY
git push origin main
```

- If a revert conflicts on a file other than `docs/adr/README.md` (step 9
  of §2.2), do **not**
  improvise a resolution: `git revert --abort`, report the conflicted files,
  and let the coordinator decide. A wrong manual resolution silently ships
  a tree nobody tested.
- If any revert is aborted part-way, `git revert --abort` returns the
  worktree to the pre-revert state — nothing is half-applied.
- The revert commits are ordinary commits on `main`; they do not delete
  history and they do not un-publish anything. If the release was already
  deployed, Git recovery alone is **not** a rollback — see §2.3.

### 2.3 Application rollback (separate from Git recovery)

Git-history correction and application rollback are **different operations**
with different targets. Do not confuse them; record each separately in the
execution ledger.

| Layer | Rollback target (exact — do not overwrite until the release is recorded complete) | How |
|---|---|---|
| Web (Netlify) | Deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` (the RC-3 production deploy) | Re-publish that deploy from the Netlify dashboard (no code change, no new build). |
| API (Render) | Deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (the RC-3 production deploy) | Re-redeploy that prior Render deploy from the dashboard. |
| Git (merged, not yet deployed) | §2.2 (staged revert, reverse order) | Restores `main` @ `23d622d`'s tree. |
| Database | One migration exists in this release — `20261123120000_decider_membership_lookup.sql` (additive function + grants, no down-migration). Rolling the deploys back does NOT require removing it (inert without the new code). If removal is ever wanted, it needs a separate founder-authorized DROP — not part of this procedure. | Nothing to roll back for the data. |

### 2.4 Discrepancy flag — which deploys are the rollback targets? (RESOLVED by coordinator ruling — do not re-open)

The Phase 5 brief names the **pre-RC-3** deploys as the rollback targets:
Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952` and Render
`dep-dbvgqaks728c73e54bb0` @ `e79a952`. Those IDs are preserved here
verbatim (they are not deleted or altered), but they **conflict** with the
release package, the release sequence, and the live checklist, which all
name the **RC-3 production** deploys as this release's rollback targets:

- `FINAL_RELEASE_APPROVAL_PACKAGE.md` "Rollback targets" table: Netlify
  `6b01eda00da4112d6b93b5c8` @ `23d622d`, Render `dep-dc0jj5m1egvs7385fp1g`
  @ `804e36f`.
- `RELEASE_SEQUENCE_24PCT.md` §6: same two deploys.
- `RELEASE_CHECKLIST.md` §5 ("Known-good release identified (rollback
  target)"): same two deploys, with "Update this line after every
  successful release."

The e79a952 IDs are RC-3's *own* rollback targets
(`RELEASE_APPROVAL_PACKAGE_RC3.md` §6: "Netlify republish `6aff0d15` @
`e79a952` (current published deploy); Render stays on
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f`") — i.e. they were the rollback
targets *before RC-3 shipped*. Rolling this release back to them would
also undo RC-3 (its security headers, cookie flag, and B1 fixes), not just
this release. The operationally correct rollback for the Final 21% release
is therefore the RC-3 production deploys in §2.3 above. **Coordinator
ruling (D-8, RESOLVED — do not re-open):** use the RC-3 production deploys
as the rollback targets. The e79a952 IDs are recorded here only as the
previous generation's targets.

Order of operations when the release is already deployed: **roll the
deploys back first** (stop serving the bad code — Netlify re-publish, then
Render re-redeploy, verifying `/health` and the smoke in §3 after each),
**then** correct the Git history per §2.2. When the merges are on `main`
but nothing was deployed, §2.2 alone suffices.

**Irreversible operations:** none in the release itself, except the 15
Netlify credits once published (not refunded if the publish is later rolled
back). No data deletion, no migration, no schema change, no secret rotation,
no hosted financial action, no customer contact.

## 3. Hosted smoke — safety audit and corrected procedure

### 3.0 Classification of every proposed hosted smoke operation

Every operation proposed in the release package, in
`RELEASE_CHECKLIST.md` §7, in `docs/hosted-smoke-test.md` §B/§C, and in the
6-hourly monitoring probe was classified. "Read-only" is used strictly: an
operation is read-only only if it writes **nothing** — no database row, no
audit event, no session, no rate-limit counter, no file, no setting.

| # | Operation (source) | Class | Evidence / note |
|---|---|---|---|
| S1 | `GET /health` (approval package §Deployment-3; checklist §7; monitoring) | **(a) truly read-only HTTP check** | No auth, no DB write. The request is not even logged (`main.py` RequestIdMiddleware skips `/health`; `test_health_is_not_logged`). |
| S2 | `GET https://payablefix.netlify.app/` and `/login`, tagline present (approval package; checklist §7; monitoring) | **(a) truly read-only HTTP check** | Static page fetches. The `/login` fetch also serves the CSP-header check (S6). |
| S3 | CORS preflight from the production origin → 200; from an unrelated origin → refused (approval package; checklist §4/§7) | **(a) truly read-only HTTP check** | `OPTIONS` preflight; no auth, no DB. |
| S4 | CSP / security headers on `/login` (approval package Q10/B-11; RC-3 package §5) | **(a) truly read-only HTTP check** | Response headers on the S2 fetch; `localhost:8000` removed from the production CSP, but the hosted CSP itself was not re-read (B-11, still open). |
| S5 | Deliberately invalid login: `POST /api/v1/auth/login` with a nonexistent email (approval package; monitoring probe, every 6 h) | **(c) authentication operation** — see §3.1 | Does **not** create a hosted audit record. Side effects are two ephemeral Render log lines only (§3.1). |
| S6 | SELECT-only count verification before/after (approval package; release sequence §5.5) | **(b) read-only DB query** | `SELECT` counts via the Management API SQL endpoint (the only hosted-DB read path from this environment). No rows created, modified, or deleted. |
| S7 | Valid pilot login + `GET /api/v1/auth/me`, list/detail reads, dashboard counts (checklist §7; hosted-smoke §B3/B7, §C1/C6) | **(c) authentication operation that may generate audit events** | A successful Supabase Auth sign-in creates a Supabase-managed session (server-side `auth.sessions` row) — not our `audit_events`, but real server-side state. The subsequent `GET`s are (a). Performed by the founder in the browser (the agent never holds pilot passwords); the approver/clerk role + limit lines are the assertions. |
| S8 | Approval dialog opened and closed with Back, no submit; SoD block observed on E2E-1002 (checklist §7; RC-2/RC-3 verification) | **(a) truly read-only HTTP check** (dialog render) + **(c)** for the SoD observation only insofar as it reuses the S7 session | Opening the dialog issues only `GET`s; closing it submits nothing. **No `exception_decided` event is written** (verified in RC-2/RC-3: audit log has no new `exception_decided` for the checked exception). |
| S9 | Protected routes redirect to `/login` when signed out (checklist §7; hosted-smoke §C4) | **(a) truly read-only HTTP check** | Client-side redirect; `GET`s only. |
| S10 | Upload a clean synthetic PDF as the clerk (hosted-smoke §B4) | **(d) financial state-changing operation** | Creates an invoice row, an `invoice_uploaded` audit event, and a bucket object. **EXCLUDED from release smoke** (§3.2). |
| S11 | Upload the same file again → 409 (hosted-smoke §B5) | **(d)** | Duplicate path still writes an `extraction_runs`/audit trail for the attempt. **EXCLUDED from release smoke.** |
| S12 | Upload a scanned/image-only PDF (hosted-smoke §B6) | **(d)** | Creates an invoice with `status: failed` + `extraction_failed` audit event. **EXCLUDED from release smoke.** |
| S13 | Decide an open exception as the approver (hosted-smoke §B8) | **(d) financial state-changing operation** | Writes `exception_decided` + invoice status change. **EXCLUDED from release smoke — and prohibited by the financial-action hold.** |
| S14 | Decide as the clerk / approve above the limit → 403 (hosted-smoke §B9) | **(c)** | Refused requests write no decision, but they are auth operations against a live invoice; they also prove nothing the release needs. **EXCLUDED from release smoke.** (A refused decision is not a state change, but running it against a live exception during a release adds risk for zero release signal.) |
| S15 | Cross-tenant download attempt → 403/404 (hosted-smoke §B10) | **(c)** | Auth operation; refused, no file served. **EXCLUDED from release smoke** (isolation is proven locally; a hosted probe needs a second tenant's credentials). |
| S16 | Rate-limit probe: 6th login in 60 s → 429 (hosted-smoke §B13) | **(c)** — consumes rate-limit budget | Deliberately exhausts the 5/60 s per-IP and per-email login budget. **EXCLUDED from release smoke** — it would lock the pilot logins out for a minute during the release window. |
| S17 | Sign-out / session persistence / expired-session handling (hosted-smoke §C2/C3/C5) | **(c)** | Sign-out deletes a server-side session; C5 requires waiting out the 3600 s token lifetime or revoking a session in the dashboard — a Supabase Auth state change. **EXCLUDED from release smoke** (C2/C3 are part of pilot validation, not release smoke; C5 is founder-side only). |
| S18 | Full E2E suite against the pilot URL, incl. decide/upload specs (hosted-smoke §C, closing note) | **(d)** | Contains S10/S13 flows. **EXCLUDED from release smoke.** |
| S19 | Audit-chain re-verification after smoke (hosted-smoke §B12) | **(b) read-only DB query** | `scripts/verify-audit-chain.py` reads `audit_events` only. Required after smoke (§3.2 step 8). |
| S20 | Netlify credit balance read; Render/Netlify dashboard reads (checklist §3/§6) | **(e) administrative configuration change — NO**; read-only dashboard reads | Classified here only to be explicit: these are reads, not changes. No settings are changed by any release step. Any dashboard write (env var, setting, service deletion) is out of scope and prohibited. |

**Nothing in the release smoke is class (d) or (e).** The only
authentication operations in release smoke are S5 (bogus login — log lines
only, §3.1) and S7 (founder's own sign-in in the browser, which the founder
already performs as part of verification).

### 3.1 The deliberately invalid login check — does it create a hosted audit record?

**Answer: NO. It does not create a hosted `audit_events` row, and it does
not touch Supabase Auth, the database, or the rate limiter. Its only hosted
side effects are two ephemeral structured log lines on Render.**

**Code evidence** (`apps/api/src/ap_invoice/api/auth.py`, `login()`):

```python
if settings.auth_provider == "supabase":
    raise ApiError(
        "FORBIDDEN",
        "Password login is disabled: sign in through Supabase Auth.",
        403,
    )
rate_limiter.check(f"login:{client_ip(request)}", 5, 60)
# ... DB credential lookup, audit-free ...
```

- The `supabase` branch raises **before** the rate-limiter check, **before**
  `get_conn()` / any SQL, and **before** any call into Supabase Auth. The
  hosted API (`render.yaml`: `AUTH_PROVIDER: supabase`; `config.py:190`
  refuses `stub` when hosted) therefore never consults a credential store
  for this request.
- **No `write_audit` call exists anywhere in the auth path:**
  `grep write_audit` over `api/auth.py`, `auth.py`, `supabase_auth.py`
  returns nothing. The only audit writers are `services/audit_log.py`,
  `services/invoices.py`, `services/exceptions.py`,
  `services/erp_posting.py`, `services/readonly.py`, and the MCP store —
  none of which the login path reaches. A successful local login only logs
  (`logger.info("login succeeded", user_id only)`); a failed one only logs
  an error code. Login, successful or failed, **never writes an
  `audit_events` row in any mode**.
- **Local test evidence** (`apps/api/tests/integration/test_logging.py`):
  `test_failed_login_logs_code_without_password_or_email` posts a wrong
  password locally (401 `UNAUTHENTICATED`) and asserts exactly one
  `api_error` **log** line (code + status only) and that neither the
  password nor the email appears anywhere in the log blob. A log line is
  not an audit record: it is not in `audit_events`, it is not hash-chained,
  and it does not affect the counts in §3.2 step 8.

**The two log lines the hosted probe does produce** (`main.py`):
1. `http_request` INFO — method, path, status, duration only (path only,
   never query string, headers, or body; `/health` is the only skipped
   path, so this request *is* logged).
2. `api_error` WARNING — `code: FORBIDDEN`, `status: 403` only
   (`api_error_handler` logs code + status; the message is recoverable
   from the code and is not logged).

Both are ephemeral Render stdout lines. They contain no email, no password,
no token, and no invoice data. The probe email
(`monitoring-probe@invalid.test`) never appears in any log or record.

**Two corrections to existing safety reasoning:**
- `MONITORING.md` §5 ("Why this is safe") justifies the probe by the rate
  limit ("one bogus login every 6 hours is far below it"). That is true in
  outcome but wrong in mechanism: in hosted mode the 403 fires **before**
  the rate limiter, so the probe consumes **no** rate-limit budget at all.
  The stronger true statement is: the probe never reaches the limiter, the
  database, or Supabase Auth.
- `docs/hosted-smoke-test.md` §B2 expects a wrong-password login to return
  **401**. That expectation is stale for hosted mode (it was written when
  the stub provider was live): on hosted the correct expectation is **403
  FORBIDDEN "Password login is disabled"**, exactly as the monitoring probe
  asserts. B2 must be read with that correction (see §3.3).

**Recommendation: KEEP the invalid-login check in hosted smoke, with an
explicit disclosed side-effect note and a founder acknowledgment step**
(§3.2 steps 3 and 9).

Reasoning: the check is the *only* probe that proves the hosted
auth configuration (password login disabled) has not drifted. A 200, 401,
500, or timeout for a bogus login means password login was re-enabled or
the auth path is down — a configuration-drift incident
(`MONITORING.md` §5). Removing it from release smoke would leave that drift
undetected until a real user tried it, and the check is already
founder-approved as a 6-hourly monitoring probe (enabled 2026-11-18) with
identical side effects. The side effect being disclosed is two ephemeral
log lines containing no PII and no credential — not a database write, not
an audit event, not a session, not a rate-limit charge.

Tradeoff, stated plainly: a purist "zero side effects" smoke would drop the
check and accept the drift-detection gap. I recommend against that: the
drift signal is worth two log lines, and the monitoring probe already
produces the same two lines every 6 hours whether or not release smoke
runs. Keeping the check does not add a *new* class of side effect to the
hosted system.

### 3.2 Corrected hosted smoke procedure (release smoke — read-only)

Run after the Render redeploy is Live and the Netlify publish is done, in
this order. **Financial-action hold stays in force throughout. INV-2026-207
is untouched. No approvals, rejections, rematching, postings, corrections,
uploads, or settings changes — by anyone, for any reason, during smoke.**

Pre-step — counts before (founder or coordinator, read-only):
```sql
-- Via the Management API SQL endpoint (SELECT-only; the only hosted-DB
-- read path from this environment). Record the numbers.
SELECT count(*) FROM invoices;            -- expect 24
SELECT count(*) FROM exceptions;          -- expect 15
SELECT count(*) FROM exceptions WHERE status = 'open';  -- expect 9
SELECT count(*) FROM approvals;           -- expect 6
SELECT count(*) FROM memberships;         -- expect 2
SELECT count(*) FROM audit_events;        -- expect 81
-- INV-2026-207 must be present and status 'open' (undecided).
SELECT id, status FROM invoices WHERE id = 'INV-2026-207';
```
(Counts are the RC-3 values; they change as pilot users work — a sudden
large change needs an explanation, not a shrug. The requirement is
*before == after*, not the absolute numbers.)

1. **Site + login page (S2):** `GET https://payablefix.netlify.app/` and
   `/login` → 200, both contain "AI reads and explains. Deterministic code
   decides. Humans approve."
2. **API health (S1):** `GET https://payablefix.onrender.com/health` →
   `{"status":"ok","db":"up","schema_version":"20261123120000_decider_membership_lookup.sql",
   "llm_provider":"none","erp_adapter":"mock"}` (bounded retries for Render
   free-tier cold starts). Re-check after the frontend publish — the backend
   must be unaffected. (CORRECTED Phases 15–16: P5 wrote
   `v1+v2-applied` here — that is the OLD `/health` value, not the
   B-04 filename value this tree returns.)
3. **Auth path — bogus login (S5), with disclosed side effect:** `POST
   /api/v1/auth/login` with `{"email":"monitoring-probe@invalid.test",
   "password":"not-a-real-password"}` → **403** `FORBIDDEN` "Password login
   is disabled". **Disclosed side effect:** this request writes exactly two
   ephemeral Render log lines (`http_request` + `api_error`, code + status
   only, no email/password/token) and **no** `audit_events` row, no Supabase
   Auth record, no rate-limit charge (§3.1). Never probe with a pilot
   user's real email or password. A 200, 401, 500, or timeout is an
   incident (auth path down or password login re-enabled) — STOP.
4. **CORS (S3):** preflight from `https://payablefix.netlify.app` → 200;
   preflight from an unrelated origin → refused (never a wildcard).
5. **Security headers (S4):** on `/login`, confirm the interim CSP + secure
   cookie headers are present (per RC-3 §5). Record the CSP header value;
   do not claim the hosted CSP was re-read if it was not (B-11 open).
6. **Protected routes (S9):** `/invoices`, `/exceptions`, `/dashboard`
   without a session redirect to `/login`.
7. **Signed-in reads (S7/S8, founder in the browser):** approver signs in —
   role Approver, limit PKR 500,000.00; clerk signs in — role AP Clerk, no
   limit line. Dashboard numbers sane (24 invoices / 9 open exceptions at
   last check). Open the approval dialog on an invoice, confirm it shows
   the invoice total and the approval limit, **close it with Back without
   submitting**. Confirm SoD still blocks the approver on his own upload
   (E2E-1002). No decision is approved or rejected, nothing is posted,
   nothing is uploaded.
8. **Counts after + audit chain (S6/S19):** re-run the pre-step SELECTs —
   all counts must be identical to before (24/15/9/6/2/81 at RC-3 values).
   Re-run `scripts/verify-audit-chain.py` → `PASS`, event count grown by
   **zero** (release smoke writes no audit events; the bogus login in step
   3 writes none — if the count grew, investigate before calling the
   release done). INV-2026-207 still open/undecided.
9. **Record and acknowledge:** record merge SHA, tree hash, CI run IDs,
   Docker smoke run ID, Render deploy ID, Netlify deploy ID + publish time,
   credit balance before/after, and the smoke results in the execution
   ledger. **Founder acknowledgment:** the founder (or the operator
   running smoke) records that step 3 ran with its disclosed log-line side
   effect — one line in the ledger ("bogus-login probe run, 403 as
   expected, log lines only, no audit event"). This is the acknowledgment
   step for the only non-purely-read operation in release smoke.
10. **If any step fails:** do not try to fix it in production. Roll back
    per §2.3, re-run this smoke against the rolled-back deploy, record the
    failure in `PLAN.md` with the deploy ID, commit, and failing check. The
    demo stays closed until smoke passes again.

**Explicitly NOT in release smoke:** uploads (S10–S12), decisions (S13–S14),
cross-tenant probes (S15), rate-limit exhaustion (S16), sign-out/session
revocation (S17), the full E2E suite against the pilot URL (S18). Those
belong to pilot validation (a separate, founder-authorized activity with its
own data rules), not to release verification.

### 3.3 Discrepancies found and corrected

| # | Discrepancy | Correction in this procedure |
|---|---|---|
| D-1 | The approval package's rollback table says a single `git revert -m 1 <merge-sha>` "restores `main` @ `23d622d`'s tree". True for a one-merge release; **false** for this two-merge release (proven in §2.1-A: 82 files remain). | §2.2: revert A first, then B, with the tree-hash verification after each step. The approval package §"Rollback targets" and Q8 are corrected to match. |
| D-2 | `RELEASE_CHECKLIST.md` §7 says "Run the hosted smoke test (`docs/hosted-smoke-test.md` §B and §C). Minimum, all read-only except the dialog check" — but §B contains uploads (B4/B5/B6) and a live decision (B8), which are state-changing and prohibited by the hold. | §3.2 scopes release smoke explicitly (steps 1–9) and lists the excluded §B/§C items (S10–S18). The checklist §7 wording is corrected alongside this procedure (see companion edits). |
| D-3 | `docs/hosted-smoke-test.md` §B2 expects a wrong-password login to return **401**. On hosted (`AUTH_PROVIDER=supabase`) the correct answer is **403 FORBIDDEN "Password login is disabled"**. | §3.1 + a correction note added to B2: 401 applies only in stub/local mode; hosted expects 403. |
| D-4 | `MONITORING.md` §5 justifies the bogus-login probe by the rate limit ("far below it"). In hosted mode the 403 fires **before** the limiter, so the probe consumes no budget at all. | §3.1 states the true mechanism (no limiter, no DB, no Supabase Auth) and notes the doc's reasoning is outcome-true but mechanism-wrong. |
| D-5 | The approval package says the A merge goes in "without the marker" while the tested tree `53c7d3b`'s merge commits all carry `[skip netlify]`. A reader copying the tested messages verbatim would skip the release build. | §1.3: message and tree are different things — omit the marker from the *release* A-merge message; the tree hash is unaffected. |
| D-6 | The RC-3 package's "auto-publishing is LOCKED" is quoted as if freshly verified. The last verified observation is 2026-11-21 (§1.1). | §1.1: evidence status stated with dates; lock re-verification is a founder-side pre-merge step with the exact check. |
| D-7 | The release sequence §7's revert correction (single-merge case, "restores `23d622d`'s tree, not `031c68d`'s") is correct for its one-merge candidate but does not cover two merges. | §2.0–§2.2 supersede it for this release. |
| D-8 | **Rollback-target generation conflict.** The Phase 5 brief names the pre-RC-3 deploys (Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952`, Render `dep-dbvgqaks728c73e54bb0` @ `e79a952`) as the rollback targets. The approval package, release sequence, and live checklist (§5) all name the RC-3 production deploys (`6b01eda00da4112d6b93b5c8` @ `23d622d`, `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`). The e79a952 IDs are RC-3's own rollback targets; rolling this release back to them would also undo RC-3. | §2.3 uses the RC-3 production deploys; §2.4 records the brief's IDs verbatim as the previous generation's targets. **RESOLVED by coordinator ruling (D-8) — do not re-open.** |
| D-9 | **Hosted migration application channel unspecified.** `scripts/db-migrate.sh` is local-only (127.0.0.1, local superuser); no repo doc names the channel for applying `20261123120000_decider_membership_lookup.sql` to hosted Supabase. | Open operator step (approval package §16 step 1 / §23 R-4): the operator must name the channel (Supabase dashboard SQL editor with the file contents, or psql against the hosted connection string) before the deploy; verify via `/health` + the migration record. Do NOT invent a channel here. |
| D-10 | **Staged revert unproven beyond B+A.** §2.2's 10-step reverse-order revert is proven only for the two-merge case (§2.1); the full staged revert has never been executed. | Recorded as an honest limit in §2.0 and the approval package §22; the reverse-order rule + per-step tree verification are required, and deploy rollback comes first. |
| D-11 | **P5 §1.7 docker-smoke criterion stale.** It expected `schema_version: v1+v2-applied`, which Candidate A's `/health` never returns (it returns the latest migration filename). On the un-fixed tree the post-merge gate would fail. | §1.7 corrected to the filename pattern / `20261123120000_decider_membership_lookup.sql`; the tree itself carries the docker-smoke fix (`.github/workflows/docker-smoke.yml:133`). |
| D-12 | **P5 §3.2 step 2 health expectation stale** (same `v1+v2-applied` value). | §3.2 step 2 corrected to the filename value. |
| D-13 | **P5 §2.3 "no migration in this release" is wrong for this tree** — the final tree carries one migration (`20261123120000_decider_membership_lookup.sql`, P6, additive, no down-migration). | §2.3 corrected: the migration row records it as inert-without-the-code on rollback, with removal requiring a separate founder-authorized DROP. |

## 4. What this procedure deliberately does NOT include

- No PR creation, no merge into `main` by this procedure itself (the merges
  in §1 are executed only under the founder approvals in §1.0).
- No change to Netlify settings, Render settings, or hosted secrets.
- No hosted Supabase action except the ONE migration in §2.3
  (`20261123120000_decider_membership_lookup.sql` — application
  channel still open, §2.4/D-9); no backup or restore — FR-01/FR-04
  still owed.
- No hosted financial action, no hold lift (FR-05 owed), no real customer
  data, no real ERP, no hosted OCR enablement (FR-26 owed).
- No adoption of the drafted workflow changes beyond what the merged tree
  already contains — the `workflow_dispatch` triggers and the
  `render-blueprint` job arrive *with* Candidate B's merge, not as a
  separate change.
- No spending beyond the single 15-credit Netlify publish.
