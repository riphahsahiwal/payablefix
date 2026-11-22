# PayableFix — Next Session Handoff ("Final 24%" program)

**Date:** 2026-11-22. **Program:** "Final 24%" — complete. This file
is the exact state for whoever picks the work up next. Nothing here
is approved, merged, deployed, or spent. Read
`FINAL_MASTER_COMPLETION_REPORT.md` (21 sections) and
`FINAL_COMPLETION_SCORECARD.md` for the evidence behind the
numbers; read `FINAL_EXECUTION_LEDGER.md` for the full
implementation + test history of this program.

## Where everything is

- **Main checkout:** `~/workspace/ap-invoice-exception-agent`
  (repo `riphahsahiwal/payablefix`; `main` @ `23d622d`, RC-3,
  released 2026-11-22 ~00:19 PKT — production is UNCHANGED).
- **Combined verification tree (this program, Task 1):**
  `~/workspace/ap-invoice-exception-agent-worktrees/24pct-final`,
  branch `work/24pct-final-combined` @ **`53c7d3b`**,
  tree `c18a1ff63015a38852dc8c886245d7fe8518ee52`, pushed to origin.
  Verification-only; NOT a release candidate by itself.
- **Deliverables (this program, Task 4):**
  `~/workspace/ap-invoice-exception-agent-worktrees/24pct-finaldocs`,
  branch `work/24pct-final-deliverables` (from `9b80d9f`),
  pushed to origin. The 10 §25 files live under `docs/project/`
  on that branch.
- **Logs (this program):** `~/workspace/24pct-final-logs/`
  (battery, Docker, drills, merge-tree pre-checks).
  Per-stream logs: `~/workspace/24pct-{sec,auth,erp,backup,front,
  c11e,eng,ocr}-logs/` (`24pct-ocr-logs/` is EMPTY — blocked).
- **Coordinator state:** `~/workspace/24pct-coordinator-state.md`
  (all 16 workstreams); prior program:
  `~/workspace/27pct-coordinator-state.md`.
- **Production:** Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`;
  Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Rollback
  targets are those two. Netlify credits last verified 192.8/300
  (2026-11-22 00:42 PKT — NOT re-verified since; no Netlify CLI
  in env; projected ~177.8 after one 15-credit publish).

## The two release candidates (the only things awaiting approval)

| Candidate | Branch | Commit | Tree | What it is |
|---|---|---|---|---|
| A (code) | `work/24pct-c11e-po-normalization` | **`d17a9c7`** | `76ff91b1…` | All code: SEC/AUTH/ERP/BACKUP/FRONT merges + §16 fixes + C-11(e) guard. Supersedes `8dcb9a9` — do NOT approve `8dcb9a9`. |
| B (docs) | `work/24pct-docs-integration` | **`9b80d9f`** | `88fb973a…` | 82 files +19,871/−260, docs-only except 2 draft workflow files. Supersedes `0b51182` — do NOT approve `0b51182`. |

Merge order if approved: B first, then A (the combined tree
`53c7d3b` was built exactly that way and verified green). Post-merge
CI gate: `docs/project/CI_GATE_24PCT.md` on `work/24pct-ci-gate`
@ `4ade6f5` (5 CI jobs + Docker smoke; first hosted-CI run of the
tree; no deploy before it passes). Deploy sequence: Render first,
verify, then Netlify. Full package:
`FINAL_RELEASE_APPROVAL_PACKAGE.md`.

## Current state, in one paragraph

**79% complete** (was 76%; core 86%, readiness 68% software-only,
path 61%; remainder 21% = engineering 4 / founder 12 / customer
3 / infra 2). Combined-tree battery ALL GREEN: API 463/2/0,
web 145/145, E2E 57/57 single clean run, Docker gate green,
restore drill exit 0. **28 founder decisions open** (FR-25
closed); top-3: FR-01 backup/restore, FR-02 approve `d17a9c7`,
FR-04 Supabase Pro. **0 verified customer interviews.**
Hosted backup gate unmet — real-data readiness effectively 0.
**$0 spent.** Nothing merged, deployed, published, or charged.

## Blockers (do not work around these — they need the founder)

1. **FR-02** — approve code candidate `d17a9c7` (merge + deploy).
2. **FR-03** — approve docs candidate `9b80d9f` (merge).
3. **FR-01 / FR-04** — hosted backup/restore: authorize + fund the
   $25/mo Pro tier (or an alternative scratch target) and set the
   recovery targets (draft: RPO 24 h, RTO 48 h).
4. **FR-05** — lift the hosted financial-action hold (only after
   1–3 + verification).
5. **FR-06–FR-29** — money rules, price, pilot terms, OCR option,
   onboarding criteria, and the rest (see
   `FOUNDER_DECISION_REGISTER.md`; each entry carries its exact
   one-line reply format).
6. **OCR stream** — BLOCKED on an execution-risk notice (fired
   2026-11-22 14:53 PKT on worktree setup). Worktree
   `~/workspace/ap-invoice-exception-agent-worktrees/24pct-ocr`
   untouched since; do NOT touch it until the founder gives the
   plain-words go-ahead. Its evidence items were closed by
   ENG-RESUME/C11E instead.
7. **Customer evidence** — 0 interviews; the founder leads all
   prospect conversations personally (CP-36 packet ready, drafts
   NOT sent). No interviews, revenue, OCR accuracy, ERP
   integration, hosted recovery, or CI runs may be invented.

## Unblocked follow-ups (no founder approval needed)

- **R-01–R-10** in `FINAL_MASTER_COMPLETION_REPORT.md` §21:
  refresh the stale checklist run count (46/46 → 57/57), re-run
  gitleaks on the final tree, unblock pip-audit/npm-audit,
  pin gateway requirements, MR-13(a) detection, A3 root cause,
  tracker wording, D7 97/97 claim confirm/withdraw, attestation
  literals, D9 re-run.
- PRs #3/#6/#7/#8/#9/#10/#11/#14 still open drafts (PR #3 and #8
  branches were merged directly into candidates; the PRs
  themselves were not closed). PR #9 must not merge over P1's
  recovery rewrite blindly (coverage check:
  `docs/recovery/PR9_COVERAGE_CHECK.md`).
- Mobile responsiveness is PASS BY INSPECTION ONLY — a real
  device/layout measurement is still owed.
- Two master reports diverged (docs candidate vs docs branch);
  the FINAL report supersedes both for this program.

## Environment notes (read before running anything)

- **Test protocol:** ALL pytest/E2E runs wrapped in
  `flock ~/workspace/24pct-test-lock <command>` (shared test DB).
  Vitest/ruff/mypy/eslint/tsc are free. API tests with
  `PYTHONPATH=src` from `apps/api/`; verify `ap_invoice.__file__`
  resolves to the worktree.
- **Worktree setup:** symlink root `.env`, `apps/api/.venv`,
  `apps/web/node_modules`, AND `apps/storage` from the main
  checkout (the backup drill needs `apps/storage`; the brief's
  setup list omitted it).
- **DB:** `bash scripts/db-start.sh`; cluster in the main
  checkout's `.pgdata`. If a VM replacement wiped PG binaries/
  users: recover per `~/AGENTS.md` — converge `.pgdata`
  ownership to the CURRENT postgres uid, NEVER recreate the user
  as uid 103; check for a shadowing system cluster on 5432
  first. (Current state: postgres uid 103 matching .pgdata;
  verify, don't assume. PactScope (5433) + p0-test-db (55432)
  clusters pin uid 999 — their coordinators will hit the same
  mismatch on next recovery.)
- **VM replacements #13–14** wiped pnpm + buildah (+ PG
  binaries/users in #13) during this program. Current state:
  pnpm 9.12.3 at `~/.local/bin/pnpm` (installed via
  `npm install -g pnpm@9.12.3 --prefix ~/.local`); buildah
  1.33.7 via apt. If they vanish again, reinstall the same way
  (logs: `24pct-final-logs/pnpm-install.log`,
  `24pct-final-logs/apt-buildah.log`).
- **Docker:** daemon runs but setns is blocked — build with
  `buildah --isolation=chroot --storage-driver vfs`; mount the
  host uv cache (`-v ~/.cache/uv:/root/.cache/uv`) or PyPI
  downloads flake; `buildah run` needs `--storage-driver vfs`
  explicitly and has no `--env-file` flag (pass `-e DATABASE_URL`
  from host env set by sourcing `.env` with `set -a`; never echo
  it). Never `pkill -f` a pattern that appears in the invoking
  command line — it SIGTERMs the exec itself.
- **Ports:** 3000/8000 were free for the canonical `make e2e`
  (57/57, 15.3 min). If re-occupied, record it and fall back to
  the :3100 temp-config approach for affected specs only.
- **E2E fixtures:** `global.setup.ts` regenerates the 13 tracked
  fixture PDFs every run (2-line diffs each) — restore with
  `git checkout -- apps/web/e2e/fixtures/` after the run, and
  remove the runtime `storage/` artifact.
- **Scratch:** under `~/workspace`, never /tmp (512 M tmpfs,
  wiped on VM replacement).
- **Commits:** `-c user.name="Team MAD" -c user.email=
  "riphahsahiwal@users.noreply.github.com"`, message includes
  `[skip netlify]`. Push branches only. NO PRs. NO merges into
  `main` or `docs/master-completion-report`. NO deploy/publish.
  NO production Supabase changes. NO hosted financial actions.
  NO real customer data. NO prospect/customer contact. NO
  spending. Never expose credentials. Never weaken a security
  assertion. Never add an Admin bypass.

## First steps for the next session

1. Read this file + `FINAL_MASTER_COMPLETION_REPORT.md` §21
   (discrepancies/limits) + `FINAL_RELEASE_APPROVAL_PACKAGE.md`.
2. Check the founder's replies: if FR-02/FR-03 are answered, run
   the post-merge CI gate + deployment sequence exactly as
   written in the approval package; if not, pick up the
   unblocked R-01–R-10 follow-ups.
3. Verify the environment first (DB up, ports free, pnpm/buildah
   present) — VM replacements have wiped them twice in one day.
