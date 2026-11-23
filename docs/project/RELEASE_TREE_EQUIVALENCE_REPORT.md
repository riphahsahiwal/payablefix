# Release Tree Equivalence Report — PayableFix "Final 21%" Phase 4

**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/21pct-recon`
**Branch:** `work/21pct-tree-recon` (from `main` @ `23d622d`, pushed branch-only)
**Date:** 2026-11-23 ~03:30 PKT
**Author:** Phase 4 reconciliation worker (coordinator session `e00598d3`)

## Verdict

**RECONCILIATION PASSES. The reproduced B-then-A integration is byte-identical to the
tested combined tree.**

| Item | Value |
|---|---|
| Final HEAD (full SHA) | `4ffdd185ceb1bde1adde2e8f5410948c5be31508` |
| Final tree hash | `c18a1ff63015a38852dc8c886245d7fe8518ee52` |
| Tested combined tree (`work/24pct-final-combined` @ `53c7d3b`) | `c18a1ff63015a38852dc8c886245d7fe8518ee52` |
| `git diff 53c7d3b HEAD` | **empty — zero files differ** |
| Additional conflicts beyond the six historical ones | **none** |
| Intentional differences vs the tested tree | **none** |

Because the reproduced tree is hash-identical to the tree that already passed the
full 24% verification battery (API 463 passed / 2 skipped / 0 failed; web vitest
145/145; E2E 57/57 single clean run; Docker healthy + fail-closed; local restore
drills passed — coordinator-verified 2026-11-22), **no test re-run was required
and none was run**. Re-running the battery would execute the same bytes. The
fresh verification evidence for this report is the direct tree comparison itself
(commands and outputs in §6), plus the import sanity check in §7.

## 1. Baseline re-verified (not assumed)

Before starting, all coordinator-supplied SHAs were re-checked live against the
local repo and `git ls-remote origin`:

| Ref | Expected | Observed |
|---|---|---|
| `main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` | matches (local + remote) |
| Candidate A `work/24pct-c11e-po-normalization` | `d17a9c71d858b5c41ed6ea3b9387e592e91c289b` | matches (local + remote) |
| Candidate B `work/24pct-docs-integration` | `9b80d9fdce0235dab8aaa7987b44e72a60f56a5c` | matches (local + remote) |
| Tested combined `work/24pct-final-combined` | `53c7d3b8a7ed29ba6eaeca5163500d3378d9c71f` | matches (local + remote) |
| Deliverables `work/24pct-final-deliverables` | `aea7a3f302751eed3564a8069d17dccb3502fe00` | matches (local) |

Skills applied (per the brief): `master-skill-router` (read first, routing record
below), primary `verification-before-completion` (Iron Law — no completion claim
without fresh verification evidence), supporting `test-driven-development` and
`documents` (system copy at `/opt/muse/skills/documents/SKILL.md`; the
`~/workspace/custom-skills/documents/` path in the brief does not exist). Repo
`AGENTS.md` and `~/workspace/24pct-coordinator-state.md` read in full before work.
`~/workspace/SECURITY_NOTICE_REVIEW.md` read; **no execution-risk notice fired
during this task** — no stop/report/wait step was triggered.

Routing record: outcome = reproduce B-then-A integration and prove tree equality
with the tested combined tree; type = verification / merge reproduction;
stack = FastAPI + Next.js + local PostgreSQL, git worktree; constraints = $0, no
merge to main, no deploy, no spend, no customer contact, fresh isolated worktree
only; risk = high (release-gate evidence); deliverable = this report + the
`work/21pct-tree-recon` branch.

## 2. Step-by-step reproduction (B then A)

Worktree created fresh from current main; standard symlinks installed before any
test-adjacent work (root `.env`, `apps/api/.venv`, `apps/web/node_modules` all
symlinked from the main checkout, verified with `ls -la`).

| Step | Command (worktree `21pct-recon`) | Result |
|---|---|---|
| 1. Create worktree | `git worktree add …/21pct-recon -b work/21pct-tree-recon 23d622d` | HEAD `23d622d`, clean |
| 2. Merge B | `git merge --no-ff work/24pct-docs-integration -m "final: merge docs candidate B … @ 9b80d9f (docs-only) [skip netlify]"` | Commit `072f3dc`; parents `23d622d` + `9b80d9f` (same as original `f948fd7`); tree `88fb973a…` = `f948fd7`'s tree = B's tree; **zero conflicts** |
| 3. Merge A | `git merge --no-ff work/24pct-c11e-po-normalization` (message as original `aa2cb84`, incl. conflict list) | Exactly the six historical conflicts (§3); no others; commit `1001c4f`; tree `2cee1781…` = `aa2cb84`'s tree |
| 4. ADR README fix | Same one-line split as original `53c7d3b` | Commit `4ffdd18`; tree `c18a1ff6…` = `53c7d3b`'s tree |

Full commit chain on `work/21pct-tree-recon`:

```text
4ffdd18 final: fix ADR README table row break (ADR-007/008 were joined) [skip netlify]
1001c4f final: merge code candidate A work/24pct-c11e-po-normalization @ d17a9c7 [skip netlify]
072f3dc final: merge docs candidate B work/24pct-docs-integration @ 9b80d9f (docs-only) [skip netlify]
23d622d Merge pull request #18 from riphahsahiwal/release/rc-3   (main)
```

Two reproduction notes:

- **B merge and `--no-ff`.** `main` (`23d622d`) is an ancestor of Candidate B, so
  a plain `git merge` fast-forwards to `9b80d9f` with no merge commit. The
  original 24% FINAL worker used `--no-ff` (their `f948fd7` is a merge commit
  with parents `23d622d` + `9b80d9f`). I reset to `23d622d` and redid the merge
  with `--no-ff` to reproduce the original topology. The tree is identical
  either way; the merge commit exists so the integration history matches.
- **The A merge is a true merge** (A does not contain the B-merged tree), and
  the `--no-ff` flag is a no-op there.

## 3. The six historical conflicts — reviewed and resolved

Source for the "historical" list: the original merge commit `aa2cb84`'s message
(which names all six files and their resolutions) and the 24% coordinator state
(§FINAL row: "6 conflicts all docs/workflow, app-code diff vs A EMPTY"). My
reproduction produced **exactly the same six files** in conflict — no more, no
fewer — and each was resolved by hand from the conflict hunks, then checked
byte-for-byte against `aa2cb84`'s resolved version (`git diff aa2cb84 -- <file>`).
All six matched after the adjustments noted below. Each resolution was also
checked for correctness against the code, not only against `aa2cb84`.

### Conflict 1 — `.github/workflows/docker-smoke.yml` (2 hunks)

- **Sides:** HEAD (B/CI version) drops the `paths` trigger filter, adds
  `workflow_dispatch`, and documents why (the filter silently skipped the gate
  for merges outside the listed paths). A keeps the `paths` filter (backend
  paths + migrations + scripts + lockfiles) and notes render.yaml / branch
  pushes are uncovered.
- **Resolution (as in `aa2cb84`):** took the B/CI version wholesale
  (`git checkout --ours`). Correct: the filter is a recurring coverage risk
  (the CI workstream's finding), the gate costs ~1.5 min of free runner time,
  and `workflow_dispatch` lets a candidate branch be gated without opening a
  PR (which would build an unapproved Netlify preview). Verified: resolved
  file is byte-identical to `aa2cb84`'s version.
- **Note:** this is a *different* conflict from the `docker-smoke.yml` add/add
  conflict inside Candidate B's own construction (DOCSINT's internal merges,
  resolved to the CI version there). It must not be confused with it.

### Conflict 2 — `API.md` (2 hunks)

- **Hunk 1 (endpoint table):** HEAD (B) has the full 23-route table plus the
  "Notes on the table" block. A has a short table plus a C-05 paragraph giving
  the server-validated `PUT /settings` ranges.
- **Resolution:** kept B's full table + notes, added A's C-05 paragraph.
  Placement in `aa2cb84` (reproduced exactly): directly under the
  `### Invoices` heading, before `**POST /invoices**`. My first placement
  (after the health row, before "Notes on the table:") was semantically
  equivalent but byte-different; I moved it to `aa2cb84`'s placement.
  Correctness of the C-05 content verified in code:
  `apps/api/src/ap_invoice/api/readonly.py:168-192` enforces price/qty
  `0–1` fractions, `amount_tolerance` `0–1,000,000`, `confidence_threshold`
  `0–1`, finite check, `400 VALIDATION_ERROR`.
- **Hunk 2 (error table):** HEAD (B) 409 row includes `INVOICE_TERMINAL`;
  A omits it and adds a 422 row listing `EXTRACTION_FAILED`.
- **Resolution:** kept B's 409 row (correct — `INVOICE_TERMINAL` is raised in
  code at `services/exceptions.py:209` and `services/invoices.py:1036,1260`);
  kept a corrected 422 row (Pydantic request-validation errors only) with an
  appended sentence stating `EXTRACTION_FAILED` does not exist as an error
  response (an extraction failure is an invoice `status: "failed"`).
  Correctness verified: no `422`/`EXTRACTION_FAILED` HTTP response exists in
  code (`EXTRACTION_FAILED` appears only in comments/docstrings as the
  internal extraction-error concept); the 422 path is the custom
  `validation_error_handler` in `main.py:146-172`, which returns
  `{"detail": [{loc, msg, type}]}` with values stripped.
- **Trailing paragraph:** the stale sentence ("422s … use FastAPI's default
  validation body, not this envelope — another known gap") was replaced with
  `aa2cb84`'s wording naming `validation_error_handler` (C-08), which matches
  `main.py`.
- **Whitespace artifact reproduced:** in `aa2cb84` the 422 and 429 table rows
  are joined on one line (`…not an error response. || 429 | …`). My clean
  two-line version was corrected to the joined form for byte equality. The
  table still renders with the 422 row followed by the 429 row; this is a
  cosmetic defect in the tested tree, not a behavioural one, and is recorded
  here rather than silently "fixed" (fixing it would break tree equality).

### Conflict 3 — `DATABASE.md` (2 hunks)

- **Hunk 1 (§4 audit chain):** HEAD (B) has the long corrected paragraph
  (append-only enforced by the `BEFORE UPDATE OR DELETE` trigger, *not* by
  grants — the app role does hold an `UPDATE` grant). A has a short version
  plus a separate `Audit payloads (C-16/B-08)` bullet (decision-time figures
  on `exception_decided` / `invoice_posted`).
- **Resolution:** kept B's audit-chain bullet and appended A's payload bullet.
  The payload content matches the C-16/B-08 code change (decision/posting-time
  figures in audit payloads).
- **Hunk 2 (§10 Backup):** HEAD (B) long "no hosted backup" paragraph; A
  shorter version. Resolution: kept B.
- **Whitespace artifacts reproduced (2):** (a) no blank line between the
  payload bullet and the `## 5. Row-Level Security` heading — the original
  resolution consumed the blank line following the conflict hunk; (b) the file
  has **no trailing newline** in `aa2cb84` (my first version had one). Both
  are cosmetic, Markdown renders identically, and both were matched
  byte-for-byte for tree equality.

### Conflict 4 — `SETUP.md` (1 hunk, §9 backups bullet)

- **Sides:** HEAD (B) "local drill only … There is **no hosted backup** —
  hosted backup/restore is deferred by founder decision." A: "no scheduled
  backup exists and no hosted backup has ever been taken (founder deferral
  2026-11-16, still in force). Local backup/restore tooling is verified on
  the dev DB only…"
- **Resolution (as in `aa2cb84`):** kept B (`git checkout --ours`). Both
  wordings state the same facts; B's is the one the docs candidate carried.
- **Whitespace artifact reproduced:** `aa2cb84` has **no blank line** between
  the backups bullet and the `## 10.` heading (the original resolution
  consumed it). Matched byte-for-byte.

### Conflict 5 — `docs/adr/README.md` (1 hunk, table rows)

- **Sides:** HEAD (B) has ADR-005 "Decided 2026-11-15" and the ADR-007 row
  (interim CSP + secure cookies). A has ADR-005 "**Open**", an ADR-006 row
  (Postgres queue instead of Redis/Celery, "Accepted"), and the ADR-008 row
  (approved invoices terminal for direct correction).
- **Resolution (as in `aa2cb84`):** kept B's ADR-005/007 rows, added A's
  ADR-008 row, **no ADR-006 row** — correct, because no `0006` file exists on
  either branch (the text below the table confirms ADR-006 was dropped for
  thin evidence: the `jobs` table exists but no code uses it), and ADR-0008
  arrives with the code merge (the file `docs/adr/0008-*.md` is part of
  Candidate A, so the README row is only valid once A lands).
- **Joined-row defect reproduced, then fixed as in `53c7d3b`:** in `aa2cb84`
  the ADR-007 and ADR-008 rows are joined on one line (missing newline). The
  merge commit `1001c4f` reproduces that defect exactly; the follow-up commit
  `4ffdd18` splits the rows, identical to original `53c7d3b`.

### Conflict 6 — `docs/operations/RELEASE_CHECKLIST.md` (1 hunk, §3 cost review)

- **Sides:** HEAD (B) balance line: "current: 192.8/300, verified 2026-11-22
  00:42 PKT, period ends Dec 14, 2026)." A adds the billing-lag note:
  "billing lags ~15–30 min, so a reading less than 30 minutes old is
  provisional — re-read before deciding".
- **Resolution:** B's balance line + A's billing-lag note (B's line breaks,
  A's parenthetical inserted before the closing ")."). The 192.8/300 figure
  is the last verified Netlify balance (2026-11-22 00:42 PKT); the lag note is
  a genuine caution, not a contradiction.

## 4. Additional conflicts

**None.** The B merge was clean (zero conflicts, verified by merge exit 0 and
empty unmerged-paths list). The A merge produced exactly the six files in §3.
No other file required manual intervention; all non-conflicting changes
auto-merged. In particular:

- No application-code conflict: `git diff d17a9c7 HEAD -- apps supabase
  Makefile` is **empty** — the integrated tree's application code is exactly
  Candidate A's application code (same as the 24% finding: "app-code diff vs
  A EMPTY").
- No CI-workflow difference beyond the resolved `docker-smoke.yml`:
  `git diff 53c7d3b HEAD -- .github` is **empty**.

## 5. Tree comparison against the tested combined tree

Target: `53c7d3b` (branch `work/24pct-final-combined`), tree
`c18a1ff63015a38852dc8c886245d7fe8518ee52`.

```text
$ git rev-parse HEAD^{tree} 53c7d3b^{tree}
c18a1ff63015a38852dc8c886245d7fe8518ee52
c18a1ff63015a38852dc8c886245d7fe8518ee52
$ git diff 53c7d3b HEAD
(empty — exit 0)
$ git diff --stat 53c7d3b HEAD
(empty)
```

**Result: IDENTICAL. Zero files differ, zero intentional differences to itemize.**
Intermediate checks (each empty after the documented adjustments): per-file
`git diff aa2cb84 -- <file>` for all six conflict files; `git diff aa2cb84 HEAD`
after the A merge commit (tree `2cee1781…` on both sides); `git diff 53c7d3b --
docs/adr/README.md` after the row-break fix.

## 6. Test evidence / re-verification scope

- **Full battery NOT re-run — justified:** the reproduced tree is hash-identical
  (`c18a1ff6…`) to the tree on which the 24% FINAL worker ran the full battery
  after the merge commit (API 463/2/0, vitest 145/145, tsc/eslint clean, build
  11/11, E2E 57/57 single clean run, ruff/mypy clean, secret scan 0, pip-audit
  clean, Docker healthy + fail-closed, restore drills passed). Re-running it
  would test the same bytes and add no evidence. No file touching app behaviour
  differs, so the "difference touches app behavior" condition for a full
  re-run does not arise.
- **Fresh verification actually run in this worktree:**
  - Tree-hash comparison above (this task's acceptance evidence).
  - Per-file byte comparisons against `aa2cb84` for all six conflict files
    (each confirmed empty after resolution).
  - `git diff d17a9c7 HEAD -- apps supabase Makefile` — empty (app code =
    Candidate A exactly).
  - Import sanity check: `PYTHONPATH=src python3 -c "import ap_invoice"` in
    `apps/api` resolves to
    `…/21pct-recon/apps/api/src/ap_invoice/__init__.py` (worktree src, not
    the main checkout). No DB connection was made.
  - `git status` clean at the integration commits (before this report file
    was added uncommitted — see §8).

## 7. OCR workstream — NOT included (as instructed)

The parallel OCR workstream (worktree `24pct-ocr`, branch `work/24pct-ocr`)
was checked at the start and again at the end of this task:

- HEAD still `8dcb9a9` (no new commits); no remote branch exists for it.
- At the end of this task it carries **uncommitted** work only: 16 insertions
  in `apps/api/tests/unit/test_extraction_ocr.py` plus an untracked `_tmp/`
  directory (`ap-ocr-84wt8k4w`, `repro-27pct.log`).
- No OCR change was pulled into this reconciliation; nothing from `24pct-ocr`
  appears in the `21pct-recon` tree (the tree comparison in §5 proves this —
  any OCR content would have shown as a diff vs `53c7d3b`).

**Consequence: if/when OCR lands committed code changes and they are integrated,
a NEW combined verification tree will be needed, and the verification battery
must be re-run on it. That new tree is not created here.**

## 8. Corrected tree-equality acceptance criterion (release package)

The following criterion supersedes any earlier wording that compared merged
`main` only to Candidate A's tree or only on application files:

> **The final merged `main` must match the exact final combined source tree
> that passed verification — tree hash `c18a1ff63015a38852dc8c886245d7fe8518ee52`
> for the current B-then-A integration. Equivalence is established only by a
> direct full-tree comparison (`git diff <verified-combined-commit> <merged-main>`
> empty, or equal `git rev-parse <ref>^{tree}` values). Never compare merged
> `main` solely to Candidate A's tree when Candidate B contributes content
> (B contributes 82 files, including docs and CI workflows); never declare
> equivalence on application files alone while ignoring changed CI workflows
> (`.github/workflows/ci.yml`, `docker-smoke.yml`, `monitoring.yml` all change
> in this integration). If the final merge differs from the tested integration
> in any file, the release gate fails until the difference is reconciled and
> the affected verification re-run.**

## 9. Notes for the coordinator

- **This report file is intentionally uncommitted** in the `21pct-recon`
  worktree. Committing it would change the branch tree away from
  `c18a1ff6…` and break the headline equality claim. The branch
  `work/21pct-tree-recon` (pushed, 3 commits) contains only the integration;
  this report is the worktree-local deliverable at
  `docs/project/RELEASE_TREE_EQUIVALENCE_REPORT.md`.
- **Cosmetic defects carried over from the tested tree (deliberately, for
  byte equality):** the joined 422/429 rows in `API.md` §6, the joined
  ADR-007/008 rows in `aa2cb84` (fixed by the follow-up commit, as in the
  original), the missing blank lines in `SETUP.md` / `DATABASE.md` / ADR
  README, and the missing trailing newline in `DATABASE.md`. None affects
  rendering or behaviour. If the founder wants them cleaned up, that is a
  separate docs commit AFTER the release gate — it would produce a new tree
  hash and needs its own (docs-only) re-verification note.
- **No execution-risk notice fired** during this task. No stop/report/wait
  step was triggered. The `~/workspace/SECURITY_NOTICE_REVIEW.md` deviation
  (founder-register worker) was read and not repeated: the only push made here
  is the branch-only push of `work/21pct-tree-recon` (never `main`), as the
  brief authorizes.
- **No merge, deploy, spend, hosted change, or customer contact** occurred.
  `main` was not touched; Candidate A/B branches were not touched.

---

## Addendum — Final 21% program, Phases 15–16 (2026-11-23): the final integrated tree

This report proved the B-then-A tree `c18a1ff6…` (`53c7d3b`). That
tree is superseded. The release candidate is now the FINAL
integrated tree `work/21pct-final-integrated` @ `ae0e757`
(tree `a61139be42238b3a5ba8f2be5ea40795fb36a775`), built from the
re-resolved tree in four further integration steps. This addendum
records each step's tree claim and its verification status. The
tree-equality criterion is unchanged: a tree is releasable only if
its hash is the hash of the tree that passed the full battery.

### Stage gates (all verified by the coordinator, not trusted from reports)

| Stage | Step | Head | Tree | Verification |
|---|---|---|---|---|
| 1 | B then A + ADR fix (this report) | `53c7d3b` | `c18a1ff6…` | Full 24% battery green; reproduced from scratch by P5 (`work/21pct-p5-repro` @ `e216941`, tree identical, `git diff 53c7d3b HEAD` empty) |
| 2 | INT: merge OCR `b365b73` + docker-smoke one-line fix | `df333b8` | `df565822…` | Diff vs `4ffdd18` is EXACTLY 7 files (6 OCR + `docker-smoke.yml`); API 464/2/0, vitest 145/145, E2E upload/extraction/session 20/20, docker-smoke new assertion PASS / old assertion WOULD-FAIL on the same `/health` body |
| 3a | FINAL-INT: merge P6 `bb61f56` | `0e6f54b` | (intermediate) | `--no-ff`, in order P6 → P7 → P10 |
| 3b | FINAL-INT: merge P7 `4b1d819` | `5b32e05` | (intermediate) | Same |
| 3c | FINAL-INT: merge P10-code `ffa7da4` | `aa333d8` | (intermediate) | Same |
| 3d | FINAL-INT: P9 step-7 port (6 scripts-only files from `d4f2826`) | `db595c5` | (intermediate) | Patch applied cleanly; red/green verified by P9's own test (verifier FAILS naming grants on grant-less restore, PASSES after grants, idempotent — 3/3) |
| 3e | FINAL-INT: step-7 wiring follow-up | `ae0e757` | `a61139be…` | 55 lines, no content change vs the drilled tree; fixes the staging miss in `db595c5` (wiring edits left unstaged) |

### The P9 step-7 port — disclosure (not one of the three named merges)

The port is an extra integration step beyond the P6/P7/P10
merges, disclosed as such. Reason: the drill scripts in
`df333b8` had no step 7 at all, so without the port the G-15
grants failure mode (restored DB unusable by the app role while
superuser-only checks pass) was untestable and the Phase 14 drill
could not run its RLS verification. The port brings exactly 6
scripts-only files from `work/21pct-p9-backup` @ `d4f2826`
(same merge-base `d17a9c7`): the port commit `db595c5` adds 3
new files (`scripts/db-apply-app-role-grants.sql`,
`scripts/verify_restored_rls.py`,
`scripts/tests/test_verify_restored_rls.sh`), and the wiring
follow-up `ae0e757` modifies 3 drill scripts
(`scripts/backup-drill.sh`, `scripts/restore-drill.sh`,
`scripts/pg-tools.sh` — the `apply_app_role_grants` wiring).
No application code,
no migration, no config changed in the port. The staging miss
(wiring edits unstaged in `db595c5`, fixed by `ae0e757`) is
recorded, not hidden: the drilled tree and the final tree differ
by those 55 wiring lines only, and the drill was re-run on the
final tree (logs `~/workspace/21pct-final-logs/final/04` +
`05`: backup PASSED 11.7s, restore PASSED 8.6s, step 7 ALL PASS
both drills, audit chain intact 66 + 0).

### What this addendum does NOT claim

A fresh from-main scratch reproduction of the FULL staged
sequence (B → A → OCR → P6 → P7 → P10 → port → wiring) has NOT
been run. P5 proved the B→A stage from scratch; INT and FINAL-INT
proved stages 2–3 on their integration branches, and the Phase 14
battery ran on the resulting tree `ae0e757` — but the whole
sequence has never been replayed from `main` in one scratch
worktree. The re-pointed release procedure
(`docs/project/RELEASE_PROCEDURE_21PCT.md` §1) therefore makes
that scratch reproduction a REQUIRED pre-merge step: replay the
staged sequence from `main` @ `23d622d`, require tree equality at
each stage gate (`c18a1ff6…` → `df565822…` → `a61139be…`), and do
not merge anything to `main` until the replay lands exactly on
`a61139be…`. The tree-equality gate for the release is the final
tree hash, verified the same way this report verified `c18a1ff6…`.

### Supersession note

`53c7d3b` / `c18a1ff6…` remains the verified B-then-A tree, but it
is NOT releasable: it fails its own docker-smoke gate (P8 finding
— the old `'v1+v2-applied'` assertion) and it lacks the OCR,
P6, P7, and P10 content. `df333b8` / `df565822…` is the verified
OCR-inclusive tree, but it is NOT the release tree either: it
lacks P6/P7/P10 and the step-7 port. Only `ae0e757` /
`a61139be…` is the release tree, and only it carries the Phase 14
battery.
