# C-03 verification — PR #9 coverage check, PR #7 questionnaire, PR #10 fixes

**Workstream:** GAPS, FR-40 security-first final completion (initial pass).
**Date:** 2026-11-23 ~20:35 PKT. **Branch:** `work/fr40-gaps` (from
`work/preflight-final-docs` @ `134c619`).
**Method:** read-only `git show` / `git ls-tree` / `git grep` against the
PR branches on `origin` and the files on this branch; live `gh pr list`
(8 open drafts re-verified: #3, #6, #7, #8, #9, #10, #11, #14). No code
was run, no hosted state was probed, no PR was closed or merged — PR
closure is a founder/coordinator action.

This closes the three "Could not verify" items in
`docs/project/FINAL_REMAINING_GAPS.md` (C-03/#7, C-03/#9, C-03/#10).
It does NOT change C-03's status: the PRs are still unmerged, so the
gap stays **Implemented, not sufficiently tested**.

## 1. PR #9 — re-verification of the existing coverage check (21bdfc3)

**Correction to the first draft of this section:** the PR #9 coverage
check already exists — commit `21bdfc3` (2026-11-22, P10 prep items),
file `docs/recovery/PR9_COVERAGE_CHECK.md` on the canonical code tree
`60e6e4e` (verified: `21bdfc3` is an ancestor of `60e6e4e`). It was
missing from the DOCS line (this branch is based on `134c619`, which
does not carry it) — that branch divergence is why the register's
"Could not verify" item still listed it as open. The file is carried
onto this branch VERBATIM from `60e6e4e` (71 lines, byte-identical)
so the docs line carries the same record.

This section is therefore a RE-VERIFICATION of that check, not a new
verdict. Method: independent line-by-line comparison of PR #9's
G-01..G-16 (`docs/backup-readiness` @ `7ca4e15`, 218 lines) against
the P1 GAP_REGISTER on this branch, plus verification of each
21bdfc3 in-place fix on `60e6e4e`.

**Independent re-compare of the register rows alone: 12 of 16** in
the P1 GAP_REGISTER's substance (G-01–G-09, G-14, G-15, G-16 — same
mapping as the table below). The remaining 4 (G-10–G-13) are NOT
register rows — 21bdfc3 fixed them IN PLACE on the code line, and each
fix was re-verified on `60e6e4e` in this pass:

- G-10 (stale backup claims in DATABASE.md §10 / SETUP.md) — fixed:
  `DATABASE.md:94` on `60e6e4e` states "There is no hosted backup…
  the previous version's 'Nightly pg_dump…' describes something that
  does not exist"; `SETUP.md:145` states "There is **no hosted
  backup** — hosted backup/restore is deferred by founder decision."
- G-11 (stale lines in OPERATIONS.md) — fixed: `OPERATIONS.md` on
  `60e6e4e` cites E2E 46/46 (last full run 2026-11-22) and Netlify
  192.8/300 (verified 2026-11-22 00:42 PKT); the monitoring-workflow
  approval bullet removed.
- G-12 (`backup-cron.txt` gate superseded) — fixed:
  `scripts/backup-cron.txt:34-37` on `60e6e4e` carries the
  "(GATE SUPERSEDED 2026-11-22…)" annotation.
- G-13 (`pilot-backup-restore.md` "drill before opening" stale) —
  fixed: `docs/pilot-backup-restore.md:95` on `60e6e4e` reads "Run the
  drill when the founder authorises it, and repeat it monthly".

**Result after the 21bdfc3 fixes: 16 of 16 covered or tracked** —
7 covered as-is, 5 partial (fixed by 4 new register rows G-11–G-14
in the P1 register), 4 missing (fixed in place, above). This pass
agrees with the 21bdfc3 tally and verdict.

| PR #9 gap | Verdict (re-verified) | Where / note |
|---|---|---|
| G-01 — No hosted backup exists | **Covered** | P1 G-01, same substance |
| G-02 — No hosted restore ever executed | **Covered** | P1 G-02, same substance |
| G-03 — No free Supabase slot for a scratch target | **Covered** | P1 G-03, same substance |
| G-04 — No Auth export procedure tested | **Covered** | P1 G-04, same substance |
| G-05 — No bucket-copy mechanism | **Covered** | P1 G-11, explicitly cites "PR #9 G-05" |
| G-06 — Backup credentials holder/location undecided | **Covered** | P1 G-06, same substance |
| G-07 — RPO/RTO targets undecided | **Covered** | P1 G-05 (provisional 24 h / 48 h, founder sets targets) |
| G-08 — Single owner, no credential handover | **Covered** | P1 G-14, explicitly cites "PR #9 G-08" |
| G-09 — Backup artifacts live on one machine's disk | **Covered** | P1 G-07 ("No backup of the backup", single point of failure; the artifact-index part is addressed by the manifest/`LATEST` scheme in RECOVERY_SPEC §2 per 21bdfc3) |
| G-10 — Stale backup claims in DATABASE.md §10 and SETUP.md | **Covered — fixed in place by 21bdfc3** | DATABASE.md:94 + SETUP.md:145 on `60e6e4e` (verified above). Not a register row. |
| G-11 — Stale lines in OPERATIONS.md | **Covered — fixed in place by 21bdfc3** | OPERATIONS.md on `60e6e4e` (verified above). Not a register row. Note: the figures in PR #9's G-11 are themselves stale now (E2E 39 → 57, credits 223.6 → 192.8/300) — a merge of PR #9's text would regress them. |
| G-12 — `backup-cron.txt` gate superseded | **Covered — fixed in place by 21bdfc3** | `scripts/backup-cron.txt:34-37` annotation on `60e6e4e` (verified above). |
| G-13 — `pilot-backup-restore.md` "drill before opening" stale | **Covered — fixed in place by 21bdfc3** | `docs/pilot-backup-restore.md:95` on `60e6e4e` (verified above). |
| G-14 — No backup-failure alerting | **Covered** | P1 G-12, explicitly cites "PR #9 G-14" |
| G-15 — Identity restore procedure unwritten | **Covered** | P1 G-13, explicitly cites "PR #9 G-15"; folded into P1 G-04 for tracking |
| G-16 — No retention enforcement for hosted backups | **Covered** | P1 G-09 (retention pruning is a proposal, founder confirms the rule) |

New in the P1 rewrite, not in PR #9: P1 G-08 (`render.yaml` validated
by no gate — gap N-05) and P1 G-15 (restored databases lost their
app-role grants — found 2026-11-23 Phase 9, fixed in the local tooling,
hosted verification still pending).

**Recommendation (unchanged from 21bdfc3):** PR #9 may be closed as
superseded — its 12 covered gaps live in the P1 register, its 4
stale-line gaps were fixed in place by 21bdfc3. Closing the PR is the
founder/coordinator's call; this workstream does not close PRs.
Merging PR #9 over the P1 rewrite would REGRESS the register
(218-line version overwrites the 34-line P1 version and loses G-08/G-15
and the 21bdfc3 fixes) — do not merge it.

## 2. PR #7 — the questionnaire does NOT carry the corrected answer

PR #7 branch `docs/commercial-readiness`:
`docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` Q32
("Is dependency vulnerability scanning run?") answers:

> **No.** No dependency scanning runs in CI (`pip-audit` is installed
> but never invoked; no `npm audit`; no Dependabot step). This is a
> recorded gap (risk R9).

That answer is STALE and wrong: CI runs `pip-audit` (see
`.github/workflows/ci.yml`; post-merge CI run 44939877740 SUCCESS, all
5 jobs, and Gate G/G2 both record `pip-audit PASS`). The corrected
answer lives in P3's compliance responses
(`docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md`), not in PR #7's
own file.

**Consequence:** merging PR #7 as-is would reintroduce the stale "No"
answer into the questionnaire a prospect may read. Before or at the
PR #7 merge, Q32 must be corrected to "Yes — `pip-audit` runs in CI"
(or the P3 compliance response must be named as governing). One-line
fix; filed here so the merge does not silently regress it.

## 3. PR #10 — the 9 in-place fixes, dispositioned

PR #10 branch `docs/ops-review` @ `ef5502e` (commit message lists the
9 fixes; the branch also adds `docs/operations/REVIEW-2026-11-18.md`,
327 lines). Checked against the files on this branch:

| # | Fix (PR #10 commit message) | Disposition on this branch |
|---|---|---|
| 1 | E2E 40/40 → 39/39 in OPERATIONS.md | **Applied** — `OPERATIONS.md:111` carries 39/39 |
| 2 | E2E 40/40 → 39/39 in RELEASE_CHECKLIST.md | **Superseded** — checklist now cites 57/57 (Wave 4) |
| 3–5 | Netlify 223.7 → 223.6/300 (3 places: OPERATIONS.md ×2, RELEASE_CHECKLIST ×1) | **Superseded** — all three now cite 192.8/300 (verified 2026-11-22 00:42 PKT) |
| 6 | GitHub Actions usage row rewritten ("CI only ~3 runs/week" → "CI ~80–190 min/mo (41 runs in Nov) + monitoring ~240 min/mo; Nov actual 705 min used, $0 billed") | **Completed in this pass** — applied to `OPERATIONS.md`, labelled as the 2026-11-18 reading (re-read before relying on it) |
| 7 | "(once enabled)" removed in INCIDENT_RUNBOOK.md | **Completed in this pass** — removed; the monitoring schedule is running (live `gh` runs, latest 2026-11-23T07:42Z) |
| 8 | `[skip netlify]` preview nuance added in RELEASE_CHECKLIST.md | **Completed in this pass** — nuance added (marker does not suppress deploy previews for app-code pushes; PR #4 built previews despite it) |
| 9 | /login wordmark vs tagline clarified in MONITORING.md | **Completed in this pass** — clarification added (automated check greps the tagline only; wordmark by manual browser check) |

**Result: 1 applied, 4 superseded by newer values, 4 completed in this
pass.** Merging PR #10 as-is would REGRESS fixes 2–5 (39/39 and 223.6
are older than the current 57/57 and 192.8) — at merge time, take only
the review file (below) and fixes 6–9 as already applied here.

The review file itself, `docs/operations/REVIEW-2026-11-18.md`, is
carried onto this branch VERBATIM from `origin/docs/ops-review` as a
historical record (it is not on the docs line otherwise). Its §5 fixes
are dispositioned in the table above; do not re-apply the superseded
ones from it.

## 4. What this does not do

- Does not close PR #9, #7, or #10 (founder/coordinator action).
- Does not merge any PR (FR-02/FR-03 approvals outstanding).
- Does not change C-03's status (still Implemented, not sufficiently
  tested — the PRs are unmerged).
- Does not touch code, migrations, hosted state, or financial rules.
