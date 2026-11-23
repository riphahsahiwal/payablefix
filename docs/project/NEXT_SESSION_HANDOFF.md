# PayableFix — Next Session Handoff ("Final 21%" program)

**Date:** 2026-11-23. **Program:** "Final 21%" — complete. This file
is the exact state for whoever picks the work up next. Nothing here
is approved, merged, deployed, or spent. Read
`FINAL_MASTER_COMPLETION_REPORT.md` (16 sections) and
`FINAL_COMPLETION_SCORECARD.md` for the evidence behind the
numbers; read `FINAL_EXECUTION_LEDGER.md` for the full
implementation + test history of both programs.

## Where everything is

- **Main checkout:** `~/workspace/ap-invoice-exception-agent`
  (repo `riphahsahiwal/payablefix`; `main` @ `23d622d`, RC-3,
  released 2026-11-22 ~00:19 PKT — production is UNCHANGED).
- **Final integrated tree (the release candidate):**
  `~/workspace/ap-invoice-exception-agent-worktrees/21pct-final-integrated`
  (worktree), branch `work/21pct-final-integrated` @ **`ae0e757`**,
  tree `a61139be42238b3a5ba8f2be5ea40795fb36a775`, pushed to origin.
- **Stage-2 combined tree:** branch `work/21pct-final-combined` @
  `df333b8`, tree `df565822eb94beb9d3a71e38a15b04737e5f2f10`
  (OCR + docker-smoke fix; supersedes `53c7d3b`, which is NOT
  releasable — the P8 P0 docker-smoke defect).
- **Deliverables (this program):**
  `~/workspace/ap-invoice-exception-agent-worktrees/24pct-finaldocs`,
  branch `work/24pct-final-deliverables` (from `aea7a3f`), pushed
  to origin. The 14 Final 21% docs live under `docs/project/` (12),
  `docs/ocr/` (1), and `docs/founder-approval-checklist.md` (1).
- **Logs (this program):** `~/workspace/21pct-final-logs/final/`
  (logs 01–25: Phase 14 battery, Docker, drills, E2E rerun).
  Per-stream logs: `~/workspace/21pct-{p5,p6,p7,p8,p9,p10,p11,p12,p13,int,finalint}-logs/`
  (check the coordinator state for exact paths).
- **Coordinator state:** `~/workspace/21pct-coordinator-state.md`
  (Phases 1–14 + E2E rerun); prior program:
  `~/workspace/24pct-coordinator-state.md`.
- **Production:** Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`;
  Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Rollback
  targets are those two (coordinator ruling D-8 — do not re-open).
  Netlify credits last verified 192.8/300 (2026-11-22 00:42 PKT —
  NOT re-verified since; no Netlify CLI in env; projected ~177.8
  after one 15-credit publish).

## The release candidate (the only thing awaiting approval)

- **App release:** `work/21pct-final-integrated` @ `ae0e757`
  (tree `a61139be…`). FR-02: `approve merge + deploy of ae0e757
  (Phase 14 re-confirmed)`.
- **Docs release:** `work/24pct-docs-integration` @ `9b80d9f`
  (tree `88fb973a…`). FR-03: `approve merge of 9b80d9f; vehicle =
  candidate (PR #6 superseded)`.
- Do NOT approve `d17a9c7`, `53c7d3b`, or `df333b8` as the release
  — the final tree supersedes them. A generic "ship it" does not
  authorise the release.

## Scorecard (final)

Overall **79%** (UNCHANGED from the 24% close), remaining **21%**
(eng 3 / founder 14 / customer 3 / infra 2 — rounded parts sum to
22, a rounding artifact; unrounded sum 21.0), core **86%**
(UNCHANGED), readiness **69%** (software-only; effective real-data
readiness stays **0** until the hosted recovery gate passes),
first-customer path **61%** (UNCHANGED). 89 gaps: Completed 37,
Implemented-not-tested 5, Still missing 0, Founder-blocked 26,
Customer-blocked 5, Infra/budget-blocked 4, No-longer-necessary 12.
**0 gaps fully closed since P10.**

## Blockers (founder decisions, in order)

1. **FR-34** — Netlify lock re-verification (founder dashboard
   action, pre-merge): `FR-34: Netlify lock verified [date + time]
   — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8`.
2. **FR-02** — app release (`ae0e757`).
3. **FR-03** — docs release (`9b80d9f`).
4. **FR-35** — smoke acknowledgment at smoke time: `bogus-login
   probe run, 403 as expected, log lines only, no audit event`.
5. **FR-01** — hosted backup/restore (the single biggest step to
   a first paying customer).
6. **FR-04** — Pro $25/mo (or manual backup + local scratch only)
   — with the PITR correction: Pro does NOT include PITR
   ($100/mo add-on for 7-day).
7. **FR-38** — admin-role scope: intended as-is, narrow, or defer
   (new, from P13).
8. **FR-05** — the hold stays until FR-01 passes, FR-02/FR-03
   are approved, post-merge CI is green, and the founder lifts it.

37 open decisions total (FR-01–FR-38, FR-25 closed). Full register:
`docs/project/FOUNDER_DECISION_REGISTER.md`.

## Open operator steps (not founder decisions)

- **D-9 — hosted migration application channel unspecified:**
  `scripts/db-migrate.sh` is local-only; the operator must name
  the channel (Supabase dashboard SQL editor with the file
  contents, or psql against the hosted connection string) before
  the deploy. Do NOT invent a channel.
- **Scratch reproduction of the full staged merge sequence**
  (procedure §1.0.5, REQUIRED pre-merge): replay stages 1–3 from
  `main` @ `23d622d` and require tree equality at each stage gate
  (`c18a1ff6…` → `df565822…` → `a61139be…`).
- **B-05 monitoring window verdict owed 2026-11-29.**
- **GitHub 2FA by 2026-12-08** (founder-side); re-confirm the
  GitHub notification email (2026-11-18 record
  `abdullahmughal1749@gmail.com` vs the Google primary change
  2026-11-04).

## Environment notes

- $0 spent throughout; nothing merged/deployed; production
  unchanged; hold still ACTIVE.
- Hosted CI NOT run (no PR — would create an unapproved Netlify
  preview). Post-merge CI is a hard release gate (P8 §8).
- `workflow_dispatch` cannot gate the first merge that introduces
  it (workflow must be in the default branch; main's `ci.yml` has
  no dispatch trigger). CI triggers are push-to-main + PRs only.
- GitHub Actions is NOT billing-blocked for this repo (CI run
  45000173314 success 2026-11-22). The billing-block line in
  `PR9_COVERAGE_CHECK.md` (line 65, code line only) is wrong —
  correct when next touched; do not re-open the tree for it.
- Keep scratch under `~/workspace`, never `/tmp`. TMPDIR under
  the project for any test runs. Commits with
  `-c user.name="Team MAD" -c user.email="riphahsahiwal@users.noreply.github.com"`
  and `[skip netlify]` in the message; push branch-only, no PRs.
- Execution-risk boundary: if any tool result carries an
  execution-risk / system security notice, STOP the affected
  operation, record the exact notice text + call id, and report
  it. No such notice fired during the Final 21% program.
