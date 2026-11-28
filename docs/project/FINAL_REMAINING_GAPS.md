# PayableFix — Final Remaining Gaps (reconciled register)

**Workstream:** GAP (gap reconciliation, directive §4 of the "Final 24%" program)
**Date:** 2026-11-22
**Branch:** `work/24pct-gap-reconciliation` (from `docs/master-completion-report` @ `9f695c8`)
**Bases re-checked independently (not copied from the old matrix):**
- `main` @ `23d622d` (RC-3, production head)
- Code candidate `rc/27pct-code-candidate-a` @ `8dcb9a9` (OPEN-1 Option A; P0+P1+P2 merged)
- Docs candidate `rc/27pct-docs-candidate` @ `0b51182` (P3+D0CS merged)
- Docs branch `docs/master-completion-report` @ `9f695c8` (final deliverables + scorecard 76%)
- Live `gh pr list` 2026-11-22 (8 open draft PRs: #3, #6, #7, #8, #9, #10, #11, #14)
- Fresh check run by this workstream: `ruff format --check` on `8dcb9a9` (ruff 0.17.5)

**Status note (2026-11-28, Stream E — framing only, no scores or gap
statuses changed):** this register's baseline is 2026-11-22 (`main` @
`23d622d`, RC-3). Current `main` is `db3fd9a` (merged 2026-11-27);
published frontend is Netlify deploy `f6487d4`; live API is Render
deploy `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`; hosted ledger is 13
migrations; one hosted backup exists (2026-11-25, stale). The dated
entries below retain their original commit/deploy/credit figures as
the historical record of what was verified when — do not read them as
current production state.

**Method:** every one of the 78 gaps in `docs/project/GAP_MATRIX_27_PERCENT.md` was
re-opened and re-checked against the actual code/docs/evidence on the refs above
(`git show` / `git grep` / `git diff` per gap). Old classifications were NOT copied:
each gap was re-determined from what exists now. New gaps found during the re-check
are N-01–N-08. No test suite was run by this workstream (docs-only; no test DB used),
except the read-only `ruff format --check` above. Suite numbers on `8dcb9a9`
(API 346/3, web 137/137, E2E 46/46) are taken from the OPEN-1 commit message and the
coordinator's verification record, not re-run here — see "Could not verify".

**Standing constraints restated:** $0; no merge, no deploy, no production Supabase
changes, no hosted financial actions, no real customer data, no prospect/customer
contact, no spending, no secrets. The financial-action hold is still in force
(D-01). Hosted state was not re-probed by this workstream.

**Update — Final 24% program (2026-11-22, this reconciliation):** this
register is re-issued with the program's outcomes applied. Combined
verification tree `work/24pct-final-combined` @ `53c7d3b` (tree
`c18a1ff6`): full API suite 463/2/0, vitest 145/145, E2E 57/57 single
clean run, Docker gate green, local backup + restore drills PASSED.
18 gaps closed in this program (17 implemented + N-03 closed as
not-reproduced per coordinator decision); 1 more closed from
implemented-not-tested (N-07). Counts are now: Completed + verified
36, Implemented-not-tested 6, Still missing locally 2, Founder-blocked
21, Customer-blocked 5, Infra/budget-blocked 4, No longer necessary
12. Total still 86. Per-gap updates are appended to the affected
entries as "Update (Final 24%)" lines; the original evidence text is
preserved. The §16 prioritised list below is the pre-program input —
superseded as a work list by this reconciliation (every rank-1–21 item
is now closed, partial, or carried in the new summary).

**Update — Final 21% program, Phase 10 (2026-11-23):** this register
is re-issued with Phase 10's outcomes applied. All 38 remaining
actionable gaps were re-opened against the Wave 1 evidence
(P5 release procedure `8bd163a`; P6 security `bb61f56`; P7 ERP
`4b1d819`; P8 CI/coverage `f789ef2`; combined tree
`work/21pct-final-combined` @ `df333b8`) and re-determined, not
copied. **No gap of the original 38 fully closed in this phase**
— the remaining work on each is a merge approval, a CI run, a
founder decision, or a time window that has not elapsed — so the
overall completion stays **79%** and the remainder stays
**21%** (see the scorecard note below for the arithmetic). Two
gaps changed status: C-09 (still-missing → implemented-not-tested;
stage-1 report-only coverage reporting implemented on
`work/21pct-p10-code`) and N-06 (still-missing → founder-blocked;
O-2/O-3 verified fixed, O-1 storage verified present, only the
policy decision FR-30 remains). The "still missing, locally
implementable" bucket is now **empty (0)**. Three new gaps were
found: N-09 (vendor-consistency leg, founder decision FR-32),
N-10 (repaired-PO signal, founder decision FR-33), N-11
(blank Idempotency-Key on the decision endpoint — found by P7,
fixed by P10, completed + verified). **Correction (Wave 4,
2026-11-23):** this paragraph originally cited N-09 as FR-31 and
N-10 as FR-32 — off by one. FR-31 is the ERP retry ratification;
N-09 is FR-32 and N-10 is FR-33 in the Founder Decision Register
(which was already right). Corrected in place. Counts are now: Completed +
verified 37, Implemented-not-tested 7, Still missing locally 0,
Founder-blocked 24, Customer-blocked 5, Infra/budget-blocked 4,
No longer necessary 12. **Total 89.** Per-gap updates are
appended as "Update (Final 21% — P10)" lines; the new gaps are
N-09–N-11 at the end of the Class N register. Prep items
completed in P10: D-15 hosted check script
(`docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md`), E-08
real-data validation protocol
(`docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md`), B-05 log
extended with live data (2 window rows), FR-30/FR-31/FR-32 added
to the Founder Decision Register (FR-24 floors re-calibrated,
FR-08 retry leg annotated — no new decision needed for retry).

**Update — Final 21% program, Phases 15–16 (2026-11-23):** this
register is re-issued with the final integrated tree's evidence
applied. The final tree `work/21pct-final-integrated` @ `ae0e757`
(tree `a61139be…`) passed the full Phase 14 battery green
(API 479/2/0, web 145/145, E2E 57/57 in a single clean rerun,
Docker gate green, backup + restore drills PASSED on the
8-migration tree with step 7 ALL PASS). **Still no gap fully
closed since P10** — the Completed count stays 37, for the same
reason P10 gave: every remaining gap's closure needs a merge
approval, a hosted CI run, a founder decision, or an unelapsed
time window. **Two gaps advanced one step:** C-07 and C-09 move
from implemented-not-tested to founder-blocked, because their
entire local content is now verified on the integrated final
tree and nothing remains except the founder's answer (FR-31
ratification for C-07; FR-24 floor policy for C-09) — the same
rule P10 applied to N-06. The engineering share of the remainder
therefore shrinks by one point and the founder share grows by
one. Counts are now: Completed + verified 37,
Implemented-not-tested 5, Still missing locally 0,
Founder-blocked 26, Customer-blocked 5, Infra/budget-blocked 4,
No longer necessary 12. **Total 89 (unchanged).** The actionable
set stays 40 gaps. Per-gap updates are appended as "Update
(Final 21% — Phases 15–16)" lines on C-07 and C-09.

**Update — Preflight §15 (2026-11-23, this re-verification):** every
one of the 89 gaps was re-opened against the final integrated tree
`work/21pct-final-integrated` @ `ae0e757` (tree `a61139be…`, verified
by SHA) plus the Wave 1 preflight evidence: Gate B
`work/preflight-gate-b` @ `9f45da1` (migration security audit, 14
tests 14/14), Gate C `work/preflight-gate-c` @ `816bf8c`
(monitoring compatibility, 7 + 2 tests), §11 security/financial
review `work/preflight-sec` @ `550c480` (217 focused tests, docs
only), §12 ERP policy `work/preflight-erp` @ `995f9f9` (46 focused
ERP tests, docs only), §14 backup `work/preflight-backup` @
`49d27d2` (local drills exit 0, docs only), §17 customer
`work/preflight-customer` @ `adeaaf0` (0 interviews re-confirmed),
§10 CI gate `work/preflight-ci` @ `ba8e4a0` (procedure only, no CI
run). Branch SHAs and trees were re-verified by this workstream;
`main` is still RC-3 `23d622d` (verified first and last). **No gap
of the original 89 changed status** — every remaining gap's closure
still needs a merge approval, a hosted run, a founder decision, or
an unelapsed window — but **five new gaps were found (N-12–N-16)**,
all from the preflight evidence, so the total grows 89 → **94**
and the actionable set grows 40 → **45**. Counts are now:
Completed + verified 37, Implemented-not-tested 7, Still missing
locally 1, Founder-blocked 28, Customer-blocked 5,
Infra/budget-blocked 4, No longer necessary 12. **Total 94.**
The "still missing, locally implementable" bucket is non-empty
again (N-13, the `auth_user_by_id` oracle — fix shape specified,
not implemented here: Gate B designated it a separate
founder-authorized step, so this workstream documents it rather
than pre-empting that authorization). **No code or test fix was
made by this workstream** (no small safe local fix existed that
was not already assigned: the Gate B/C fixes live on their
branches, the "3 attempts" scoping and the 57/57 checklist refresh
are assigned to the final-docs worker, the G-B2 fix awaits
authorization — see N-13). Scores, recomputed with the prior
scorecard's EXECUTED weights (see the arithmetic note below — the
scorecard's printed weight column differs from the weights its
sums were computed with): overall **79%** (79.38 → 79.13,
unchanged rounded), core **86%** (86.375 → 86.125, unchanged),
readiness **69% → 68%** (68.67 → 68.22), first-customer path
**61%** (61.0 → 60.67, unchanged rounded). Three area scores move
−1 each on verified adverse evidence: area 1 Financial security
93 → 92 (G-B1 HIGH in the credited P6-01 fix + G-B2 HIGH live
hosted), area 8 CI & DevOps 82 → 81 (G-B3: `migrate-ci.py`
missing `20261123120000`, CI smoke would fail 42883), area 10 Ops
72 → 71 (N-15: `monitoring.yml` rejects the post-deploy
`schema_version`). Per-gap updates are appended as "Update
(Preflight §15)" lines; the new gaps are N-12–N-16 at the end of
the Class N register. The register on `ae0e757` itself is STALE
(it predates the P10/Phases 15–16 re-issue — no "Counts are now"
line, no `FINAL_COMPLETION_SCORECARD.md`, old `FOUNDER_DECISION_REGISTER.md`
with max FR-29); this file's provenance is the deliverables
branch `work/24pct-final-deliverables` @ `0e3322a`, copied in as
the starting point for this branch, and it must be carried by the
Wave 4 rebase onto the canonical tree — it does not exist in this
form on `ae0e757`.

**Update — FR-40 GAPS initial pass (2026-11-23, this workstream):** every
one of the 45 actionable gaps was re-opened against the canonical tree
`work/preflight-gate-g` @ `60e6e4e` (tree `d5db9edd…`, verified by SHA)
plus the Gate G2 confirmation battery on that tree
(`work/preflight-gate-g2` @ `31f1381`: API 501 passed / 2 skipped / 0
failed, web 145/145, E2E 57/57 FIRST run). **Two gaps change status:**
N-12 and N-15 move from implemented-not-tested to founder-blocked, by
the rule Phases 15–16 applied to C-07/C-09 — their entire local content
is now verified on the integrated final tree and nothing remains except
a founder answer / a merge / a hosted step. Evidence: on `60e6e4e` the
N-12 fix is present (migration `20261123120001` + Gate B test file) and
the Gate B tests ran 14/14 with 0 failures inside the 501-passed Gate G2
suite (JUnit counts re-parsed from `02a-api-full-junit.xml`); the N-15
fix is present (`monitoring.yml` two-value allowlist, post-deploy value
`20261123120001…`) and the monitoring tests ran 8/8 with 0 failures,
plus the Gate G2 live check ACCEPT/ACCEPT/ACCEPT/REJECT
(`07e-monitoring-live-check.log`). What remains for N-12 is merge
approval + the FR-39 channel + hosted application + post-application
proacl re-check; for N-15, merge approval + narrowing the allowlist to
the filename only once the deploy is confirmed live. **N-13 does NOT
change status** — no revoke migration for `auth_user_by_id` exists on
`60e6e4e` (verified by `git ls-tree`); it is owned by the FR-40 hotfix
workstream (`work/fr40-hotfix`) and is recorded here as such, not
duplicated. **B-05 advanced in evidence only:** three window rows added
from live `gh` data (11-23 00:17 MISSED, 11-23 06:17 started 07:42
+85 min success run 45133053915, 11-23 12:17 still pending at the 15:32
UTC check); the window completes 2026-11-29 and the verdict is still
owed. **B-06's stale-number refresh is DONE** (Wave 4: the checklist
now cites 57/57 FIRST run, 25.5m — the §15 "still owed" note is closed
by this pass, not by a status change, since B-06 was already Completed).
**C-03's three "Could not verify" items are CLOSED** (see
`docs/project/C03_PR9_COVERAGE_CHECK.md`): the PR #9 coverage check
already existed (commit `21bdfc3`, on the code line — it was missing
from the docs line and is carried onto this branch verbatim as
`docs/recovery/PR9_COVERAGE_CHECK.md`); this pass independently
re-verified it — 12/16 in the P1 register rows plus the 4 remaining
gaps (G-10–G-13) fixed in place by `21bdfc3`, each fix re-verified on
`60e6e4e`, for 16/16 covered/tracked; PR #7's own
questionnaire still answers Q32 "No" on dependency scanning — STALE,
must be corrected at the PR #7 merge; PR #10's 9 fixes dispositioned
(1 applied, 4 superseded by newer values, 4 completed in this pass in
`docs/operations/`). **No code or test fix was made by this workstream**
(this branch is the docs line; code fixes belong to the owning
workstream — N-13 to `work/fr40-hotfix`). **No gap fully closed** —
Completed stays 37. Counts are now: Completed + verified 37,
Implemented-not-tested 5, Still missing locally 1, Founder-blocked 30,
Customer-blocked 5, Infra/budget-blocked 4, No longer necessary 12.
**Total 94 (unchanged).** The actionable set stays 45. The remainder
split moves with the two reclassifications (see the arithmetic below):
engineering 4 → **3**, founder 13 → **14**, customer 2, infra 2.
**Scores UNCHANGED** (recomputed with the executed weights — see the
arithmetic note): overall 79.13 → 79%, core 86.125 → 86%, readiness
68.22 → 68%, path 60.67 → 61%. No area score moves: area 1 stays 92
(G-B2/N-13 is still live hosted), area 8 stays 81 (hosted CI still
never run), area 10 stays 71 (the N-15 fix is still unmerged). The
acceptance criteria for all 45 actionable gaps are in the new
"Acceptance criteria (FR-40 GAPS initial pass)" section below.

**Update — FR-40 GAPS2, Milestone 2 (close engineering gaps), 2026-11-23 ~19:xx UTC
(2026-11-24 ~00:xx PKT), this workstream (`work/fr40-gaps2`, base `533d318`):** every one of
the 45 actionable gaps was re-opened against the FR-40 hotfix tree `533d318` (tree
`77d565a6…`, parent `60e6e4e`) plus fresh live `gh` data (PR list + monitoring runs,
2026-11-23 ~19:06 UTC) and focused test evidence on this tree — NO full-suite rerun
(Rule B; the green suites on `533d318` — API 510/3/0 — and on `60e6e4e` — 501/2/0,
E2E 57/57 — stand). **Source of this file:** the register as updated by the FR-40
GAPS initial pass on `work/fr40-gaps` @ `8f4ca03` (copied in verbatim as the starting
point; the register on `533d318` itself is the stale code-line version). The founder
directive for this milestone quotes the older 7/28 split — the GAPS-verified counts
are 5 implemented-not-tested / 30 founder-blocked, used here; the discrepancy is
recorded as D-GAPS2-4 below, not re-counted from scratch.
**One gap changes status: N-13 (still missing → founder-blocked).** Its fix is built
and tested on `533d318` (migration `20261123120002`, sha256 `f92eceea45c5…`, 10/10
tests in `tests/integration/test_fr40_auth_user_by_id.py`; this workstream re-ran
the file focused on this tree — 10/10 pass inside the 28-passed focused run, log
`~/workspace/fr40-final-logs/gaps2/03-focused-integration.log`). It is reclassified
honestly as founder-blocked, NOT Completed: hosted remediation has not happened and
there is no merge; what remains is FR-41 (hosted application) + the FR-39 channel +
the hosted proacl re-check. **No gap fully closes** — Completed stays 37. Counts are
now: Completed + verified 37, Implemented-not-tested 5, Still missing locally **0**,
Founder-blocked **31**, Customer-blocked 5, Infra/budget-blocked 4, No longer
necessary 12. **Total 94 (unchanged).** The actionable set stays 45. The remainder
split moves with the one reclassification: engineering (5 implemented-not-tested)
5/45 × 21 = 2.33 ≈ **2**; founder (31 gaps) 31/45 × 21 = 14.47 ≈ **14**; customer
(5 gaps) 5/45 × 21 = 2.33 ≈ **2**; infra (4 gaps) 4/45 × 21 = 1.87 ≈ **2**.
Rounded parts sum to **20**, not 21 — a rounding artifact (the unrounded parts sum
to 21.00); stated honestly, same treatment as the Final 21% 22-artifact. **Scores
UNCHANGED** (recomputed in Python with the executed weights — see the arithmetic
note): overall 79.13 → 79%, core 86.125 → 86%, readiness 68.22 → 68%, path 60.67 →
61%. No area score moves: area 1 stays 92 (G-B2 still live hosted; the N-13 fix is
still unmerged), area 8 stays 81 (hosted CI still never run), area 10 stays 71 (the
N-15 fix is still unmerged; the new GAPS2-1 allowlist fix below is on this unmerged
branch only).
**One new defect found and fixed on this branch (D-GAPS2-1, N-15 class):** the FR-40
hotfix added migration `20261123120002` without updating the monitoring allowlist, so
`.github/workflows/monitoring.yml` would FAIL the probe on a healthy post-deploy
backend (it accepts only `{v1+v2-applied, 20261123120001…}` while a live `/health`
on this tree reports `20261123120002…`) — the same defect class Gate G caught as
G-01, one migration later. The hotfix docs contain zero mentions of "monitoring".
Fixed TDD on this branch: `test_monitoring_workflow.py` 8 → 9 tests (RED 3 failed /
6 passed, log `01-monitoring-test-RED.log`; GREEN 9/9, log
`02-monitoring-test-GREEN.log`); `monitoring.yml` post-deploy value is now
`20261123120002…` and `20261123120001…` is now REJECTED. **This changes the
canonical tree** — the new tree SHA is recorded in the GAPS2 report to the
coordinator (delivered with this branch); Wave 3 must re-verify the tree.
**Doc inconsistencies fixed on this branch (objectively wrong, no policy choice):**
D-ERP-1 — `docs/erp/INTEGRATION_DESIGN.md:272` "At most 3 attempts" now scoped to
the future background worker's automatic retries (human manual retries uncapped and
audited, per `ERP_INTEGRATION_REQUIREMENTS.md` §4); `ADAPTER_CONTRACT.md` carries
no unscoped "3 attempts" (checked). D-ERP-2 NOT fixed here — the FR-31 entry lives
only on the docs line (`work/fr40-gaps`; the decision register on this tree stops
at FR-29); the exact replacement text is specified in the GAPS2 report for the
docs-line carrier (RUNBOOK merged `work/fr40-gaps` @ `b7d2332`). B-04 staleness in
live product docs — `API.md:64` and `DATABASE.md:73` now describe the exact-filename
`/health` read (heuristic only as fallback); `DATABASE.md:70` "7 migrations" →
10, and "two lists" → the four registration lists (G-B3). The two stale Final 24%
artifacts (MEMORY) — `docs/operations/HEALTH_CHECK_RUNBOOK.md` Check 2 and
`docs/operations/MONITORING.md` §4 manual check — now carry a post-deploy note
(expect the filename once the release deploys; `v1+v2-applied` thereafter means the
OLD code is still serving). `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md:15` "7
migrations applied" → 6 applied hosted (Gate B read-only check 2026-11-23). Dated
historical records (`PLAN.md`, `docs/PROGRESS.md`, `CI_GATE_24PCT.md`,
`FINAL_TEST_VERIFICATION.md`, `FINAL_MONITORING_COMPATIBILITY_REPORT.md`,
`FINAL_CANONICAL_TREE_INTEGRATION.md`, `OPERATIONS.md` 2026-11-18 snapshot,
`ROLLBACK_CHECKLIST.md:64` — correct for its rollback target, which runs pre-B-04
code) were NOT edited. **B-05 window advanced:** the window table on this tree was
EMPTY (§15 discrepancy #13 pattern — the rows lived only on the docs line); 6 rows
re-derived from live `gh` data on this workstream and cross-checked against the
GAPS rows (first five agree): 11-22 12:17 MISSED, 11-22 18:17 +86 min success (run
45062408101), 11-23 00:17 MISSED, 11-23 06:17 +85 min success (run 45133053915),
11-23 12:17 MISSED (409 min elapsed at the 19:06 UTC check, exceeding the maximum
observed lateness of 343 min), 11-23 18:17 pending (49 min elapsed — do not call
missed). Decided 2 of 5 covered. Window completes 2026-11-29; verdict still owed.
**Focused test evidence on this tree (all logs under
`~/workspace/fr40-final-logs/gaps2/`):** `03-focused-integration.log` — 28 passed,
0 failed in 217.21s (FR-40 10/10 + Gate B 14/14 + login-timing N-06 2/2 + B-04
health 2/2); `05-vitest-security-headers.log` — 5/5 (O-3 production CSP);
`02-monitoring-test-GREEN.log` — 9/9 (D-GAPS2-1 fix). `monitoring.yml` + `docker-smoke.yml`
re-parsed as valid YAML (schedule `17 */6 * * *` intact). `ruff check` + `ruff
format --check` clean on the changed test file. **Milestone-scorecard inputs:**
engineering gaps completed + verified in this milestone: **0** (N-13 moved to
founder-blocked, not Completed; the D-GAPS2-1 fix closes no register gap — it
corrects a new defect in N-15's area on this unmerged branch).

**Update — FR-40 post-hotfix milestone (2026-11-24, this workstream
`work/posthotfix-milestone`, base `work/fr40-pathh-corrections` @ `d6170fa`):**
FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT (exact wordings
in the runbook §H2); migration `20261123120002` applied hosted via the SQL
Editor ~06:32–06:36 PKT ("Success. No rows returned", ledger INSERT done);
parent independently re-verified read-only ~06:36–06:38 PKT — runbook §H4
steps 1–6 all pass (proacl `{postgres, service_role, ap_invoice_app}`, ledger
7 rows incl. `02`, `/health` still `v1+v2-applied`, counts unchanged 24 / 15 /
9 open / 6 / 2 / 81, approver smoke passed). **One gap closes: N-13
(Founder-blocked → Completed + verified)** — the first gap closed since the
Final 21% program; G-B2 is closed with it. Counts are now: Completed +
verified **38**, Implemented-not-tested 5, Still missing locally 0,
Founder-blocked **30**, Customer-blocked 5, Infra/budget-blocked 4,
No-longer-necessary 12. **Total 94 (unchanged).** The actionable set is now
**44**. The remainder split is eng 2 / founder 14 / customer 2 / infra 2
rounded (unrounded 2.39 / 14.32 / 2.39 / 1.91 = 21.00; parts sum to 20 —
rounding artifact). **Scores:** area 1 recovers 92 → 93 on the live
remediation (see `FINAL_COMPLETION_SCORECARD.md` post-hotfix re-verification
section for the rule and its counter-reading); overall stays **79%** rounded
(79.13 → 79.28), core stays **86%**, readiness moves 68% → **69%**, path stays
**61%**. Full evidence, criteria match, and limits:
`FR40_POSTHOTFIX_MILESTONE_RECORD.md`. No other gap changes status in this
pass. No test suite was run (docs only); no hosted check was run by this
workstream (parent owns hosted state).

**Per-gap dispositions (45 actionable):**

| Gap | Start → Final | Change / evidence (this tree `533d318`, unless noted) | Remaining dependency |
|---|---|---|---|
| N-13 | Still missing → **Founder-blocked** | Fix built + tested on `533d318` (migration `20261123120002`, sha256 `f92eceea45c5…`); focused re-run 10/10 pass on this tree (log 03) | FR-41 hosted application + FR-39 channel + hosted proacl re-check |
| B-05 | Impl-not-tested → Impl-not-tested | 6 window rows filled (was empty on this tree); 11-23 12:17 now MISSED, 11-23 18:17 pending; decided 2/5 covered | Window completes 2026-11-29 + verdict; remedy FR-22 |
| B-07 | Impl-not-tested → Impl-not-tested | Trigger re-verified: `docker-smoke.yml` paths filter gone, push-to-main + PR + `workflow_dispatch` present; no local run can prove a GitHub trigger fires | Merge + post-merge CI run on a web-only push |
| C-02 | Impl-not-tested → Impl-not-tested | Overhaul re-verified present (README states Netlify, `main` @ `23d622d`) | FR-03 approval + merge + post-merge check + secret scan |
| C-03 | Impl-not-tested → Impl-not-tested | PR inventory re-verified live 2026-11-23 ~19:06 UTC (`gh pr list`): same 8 open drafts (#3, #6, #7, #8, #9, #10, #11, #14). NOTE: `C03_PR9_COVERAGE_CHECK.md` exists on `work/fr40-gaps` but NOT on this tree (docs-line carriage gap) | FR-03 / D-07 approvals; per-PR merge/close; #7 Q32 corrected at merge |
| C-17 | Impl-not-tested → Impl-not-tested | Same trigger verification as B-07 (same file) | Same as B-07 |
| N-12 | Founder-blocked → Founder-blocked | Fix re-verified: migration `20261123120001` present + in all 4 lists (conftest :121/:142, db-migrate.sh :22, migrate-ci.py :35, validate-hosted-supabase.sh :72); focused Gate B tests 14/14 pass (log 03) | FR-02 + FR-39 + hosted application + post-application proacl re-check |
| N-15 | Founder-blocked → Founder-blocked | Fix re-verified present (two-value allowlist); NEW defect D-GAPS2-1 found + fixed TDD on this branch (allowlist 001 → 002; test 9/9, logs 01/02). **Tree changed** — Wave 3 re-verification required | FR-02, deploy, narrow allowlist to filename only once live |
| B-01 | Founder-blocked → Founder-blocked | Prep verified: `HOSTED_SESSION_EXPIRY_CHECK.md` exists; no hosted execution attempted (founder-side) | FR-19 execution (one hosted session with B-02 + B-11) |
| B-02 | Founder-blocked → Founder-blocked | Prep verified: check script steps record the Secure flag (D-15 script :50–55) | FR-19 (rides the B-01 session) |
| B-03 | Founder-blocked → Founder-blocked | No new evidence; no hosted read attempted | Founder authorizes the hosted bucket read + probe |
| B-11 | Founder-blocked → Founder-blocked | Prep verified: CORS step in the D-15 script (:9) | Founder authorizes the hosted read (rides B-01) |
| C-07 | Founder-blocked → Founder-blocked | D-ERP-1 FIXED: `INTEGRATION_DESIGN.md:272` scoped to the future background worker; `get_draft_status` + `health_check` verified implemented (`integrations/erp.py` :76, :107). D-ERP-2 specified, not applied (FR-31 entry is docs-line-only) | FR-31 ratification, scope named |
| C-09 | Founder-blocked → Founder-blocked | Stage-1 reporting re-verified (`ci.yml` `--cov` + uploads + explicit NO `--cov-fail-under`); no fail-under anywhere | FR-24 floors + stages 2–3 + first hosted CI run |
| C-14 | Founder-blocked → Founder-blocked | Auto-confirm re-verified still present (`services/invoices.py:325`); no local step exists without the choice | FR-29 choice (a) vs (b) |
| D-01 | Founder-blocked → Founder-blocked | No change; no lift statement exists | FR-05 explicit lift (prohibited until gates pass) |
| D-02 | Founder-blocked → Founder-blocked | Local drill scripts present (`backup-drill.sh`, `restore-drill.sh`); hosted half still blocked, no hosted action | FR-01 + FR-04 (slot/cost) |
| D-03 | Founder-blocked → Founder-blocked | Options paper present (`FINANCIAL_POLICY_OPTIONS.md`) | FR-06 / FR-07 / FR-08 replies |
| D-04 | Founder-blocked → Founder-blocked | No change; no price exists | FR-11 |
| D-05 | Founder-blocked → Founder-blocked | Drafts present on this tree (`docs/compliance/`: DPA starter, privacy draft, retention proposal, deletion procedure) | Founder approval (+ counsel if wanted) |
| D-06 | Founder-blocked → Founder-blocked | No change; INV-2026-207 still open/undecided | FR-14 |
| D-07 | Founder-blocked → Founder-blocked | PR inventory re-verified live (same 8 drafts) | FR-02 / FR-03 per-SHA approvals |
| D-09 | Founder-blocked → Founder-blocked | Re-verified still absent: no `reset_password` / TOTP / MFA code in `apps/api/src`, `apps/web/lib`, `apps/web/app` | FR-18 scope decision |
| D-10 | Founder-blocked → Founder-blocked | Stub JWT 1h re-verified (`config.py:118` `jwt_expiry_hours: int = 1`; `auth.py:76`); architecture decision still open | FR-16 |
| D-11 | Founder-blocked → Founder-blocked | B-05 log now has 6 window rows, so the remedy's effect can be judged; neither remedy applied | FR-22 remedy choice + apply |
| D-12 | Founder-blocked → Founder-blocked | Checklist present (`GITHUB_2FA_CHECKLIST.md`); deadline 2026-12-08 still future; not probed (founder-side) | Founder enables 2FA by 2026-12-08 |
| D-13 | Founder-blocked → Founder-blocked | Recommendation doc present; `render.yaml` names `payablefix` (C-12 fix present); fate undecided | FR-23 |
| D-14 | Founder-blocked → Founder-blocked | Checklist present (`NOTIFICATION_SETTINGS.md`); settings unconfirmed | FR-21 |
| D-15 | Founder-blocked → Founder-blocked | Check script verified present and covering B-02 + B-11 (see B-02/B-11); execution still founder-side | FR-19 execution |
| N-01 | Founder-blocked → Founder-blocked | ADR-0008 present; no workflow specified | FR-09 |
| N-06 | Founder-blocked → Founder-blocked | O-2/O-3 re-verified fixed: dummy hash (`api/auth.py:24–26`, used :118–121) + login-timing tests 2/2 pass (log 03); production CSP excludes localhost (`next.config.ts:25–30`) + vitest security-headers 5/5 pass (log 05). O-1 policy still open | FR-30 |
| N-08 | Founder-blocked → Founder-blocked | S-01 literal re-verified present (`scripts/db-start.sh:8`, `scripts/db-migrate.sh:8` — value NOT reproduced); S-09: `scripts/db-init.sh` still does not exist | FR-24 legs (b)/(c) |
| N-09 | Founder-blocked → Founder-blocked | Code facts re-verified: `vendor_id` only at `domain/matching.py:70/:97/:223`; no vendor-consistency leg | FR-32 |
| N-10 | Founder-blocked → Founder-blocked | Code facts re-verified: repaired PO at FALLBACK 0.85 (`extraction/_parse.py:23/:62`); `confidence_min` sites match the register's evidence (`services/invoices.py:813/:822/:832`) | FR-33 |
| N-14 | Founder-blocked → Founder-blocked | No change; no channel picked. Option B stub fix NOT attempted (belongs to the channel decision; RUNBOOK sibling owns strategy + runbook — no duplication) | FR-39 channel choice |
| N-16 | Founder-blocked → Founder-blocked | No change; no admin membership exists hosted (per register; not re-probed) | FR-38 |
| E-01 | Customer-blocked → Customer-blocked | Tracker re-verified EMPTY on this tree (`EVIDENCE_TRACKER.md:5`, `:22`, `:28` — no rows) | Founder-led interviews |
| E-02 | Customer-blocked → Customer-blocked | No customer, no pilot (blocked by D-01/D-02/D-04/D-05/E-01 — all still blocked) | Founder signs the first pilot |
| E-03 | Customer-blocked → Customer-blocked | No ERP chosen; selection criteria exist | Interviews first (E-01) |
| E-04 | Customer-blocked → Customer-blocked | Mock only; no real provider | ERP chosen (E-03) + founder approval |
| E-08 | Customer-blocked → Customer-blocked | DISCREPANCY (D-GAPS2-3): the real-data validation protocol (`docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md`) does NOT exist on this tree; it exists on `work/fr40-gaps` (docs-line carriage gap). Execution still waits for pilot + FR-27 | Pilot customer + consent (FR-01 + FR-05) + protocol carriage onto the canonical tree |
| D-16 | Infra-blocked → Infra-blocked | Pricing re-verified recorded (Pro $25/mo, `COST_AND_FREE_TIER_REVIEW.md:190`); no spend authorized | FR-04 |
| E-05 | Infra-blocked → Infra-blocked | Corrected Tesseract figure re-verified recorded (`OCR_DEPLOYMENT_PLAN.md:50–63`, ~139–150 MB); hosted OCR still disabled | FR-26 |
| E-06 | Infra-blocked → Infra-blocked | No change; no free slot (per register; hosted org state not re-probed) | FR-04 (with D-16) |
| E-07 | Infra-blocked → Infra-blocked | B-05 window rows (2/5 covered, 3 missed) re-confirm GitHub best-effort; no code fix possible | Platform behaviour; D-11 remedy (FR-22) |

**Scores:** this register does NOT raise any score and does NOT claim completion for
documentation alone. The 76% scorecard on `9f695c8` credits work on unmerged branches;
`main` is still RC-3 `23d622d`. The gap count GREW from 78 to 86 (8 new gaps found),
so the remaining work did not shrink by count — see §"What changed".

## Statuses used

| Status | Meaning |
|---|---|
| **Completed + verified** | Implemented and verified with evidence; no work needed |
| **Implemented, not sufficiently tested** | Exists (on a candidate/branch) but unmerged, unverified after merge, or evidence incomplete |
| **Still missing, locally implementable** | Not present; buildable locally without a founder/customer/platform decision |
| **Blocked by founder permission** | Needs a founder decision, approval, or hands-on action |
| **Blocked by external customer evidence** | Needs a real customer/prospect (interviews, pilot, real invoices, provider) |
| **Blocked by infrastructure or budget** | Needs a platform slot, paid tier, or third-party platform behaviour |
| **No longer necessary for first paying customer** | Deferred / decided / out of scope, with justification |

**Severity:** P0 blocks any real-data use; P1 blocks a reliable paid pilot;
P2 blocks a smooth first-customer experience; P3 hygiene.
**Effort:** XS < 0.5 day · S 0.5–2 days · M 3–5 days · L 1–2 weeks · XL > 2 weeks
(local engineering time only).

## Summary — counts by status (94 gaps; updated post-release completion phase, 2026-11-24)

| Status | Count | IDs |
|---|---|---|
| Completed + verified | 43 | A-01–A-15 (15), B-04, B-06, B-07, B-08, B-09, B-10, C-01, C-02, C-03, C-04, C-05, C-06, C-08, C-10, C-11, C-12, C-13, C-15, C-16, C-17, D-07, N-02, N-03, N-04, N-05, N-07, N-11, N-13 |
| Implemented, not sufficiently tested | 1 | B-05 |
| Still missing, locally implementable | 0 | — |
| Blocked by founder permission | 29 | B-01, B-02, B-03, B-11, C-07, C-09, C-14, D-01, D-02, D-03, D-04, D-05, D-06, D-09, D-10, D-11, D-12, D-13, D-14, D-15, N-01, N-06, N-08, N-09, N-10, N-12, N-14, N-15, N-16 |
| Blocked by external customer evidence | 5 | E-01, E-02, E-03, E-04, E-08 |
| Blocked by infrastructure or budget | 4 | D-16, E-05, E-06, E-07 |
| No longer necessary for first paying customer | 12 | D-08, F-01–F-11 |
| **Total** | **94** | 89 + 5 new in §15 (N-12–N-16) |

## Summary — counts by category

| Category | Total | Completed | Impl., not tested | Missing, local | Founder | Customer | Infra/budget | Not necessary |
|---|---|---|---|---|---|---|---|---|
| A — done + verified | 15 | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| B — implemented, under-verified | 11 | 6 | 1 | 0 | 4 | 0 | 0 | 0 |
| C — missing, executable locally | 17 | 14 | 0 | 0 | 3 | 0 | 0 | 0 |
| D — founder approval | 16 | 1 | 0 | 0 | 13 | 0 | 1 | 1 |
| E — customer / third party | 8 | 0 | 0 | 0 | 0 | 5 | 3 | 0 |
| F — not needed for first customer | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| N — new in this reconciliation + P10 + §15 | 16 | 7 | 0 | 0 | 9 | 0 | 0 | 0 |
| **Total** | **94** | **43** | **1** | **0** | **29** | **5** | **4** | **12** |

**Remainder arithmetic (FR-40 GAPS initial pass):** the overall completion
stays **79%** (rounded). No gap fully closed; two gaps moved from
implemented-not-tested to founder-blocked (N-12, N-15 — verified on the
integrated tree, nothing left except founder/hosted steps). The remainder
stays **21%** (100 − 79.13 unrounded = 20.87, rounded 21), split over the
45 actionable gaps by the scorecard's gap-count method:
implementable engineering (5 implemented-not-tested + 1 still
missing) 6/45 × 21 = **2.8 ≈ 3 points**; founder authorization
(30 gaps) 30/45 × 21 = **14.0 ≈ 14 points**; real customer
evidence (5 gaps) 5/45 × 21 = **2.3 ≈ 2 points**;
infrastructure/budget (4 gaps) 4/45 × 21 = **1.9 ≈ 2 points**.
The rounded parts sum to 21; the unrounded parts sum to 20.87.
Same approximation as the scorecard, stated as such: it counts
gaps, not points. (Was 4 / 13 / 2 / 2 in §15; the shift is the two
reclassifications.)

**Remainder arithmetic (FR-40 GAPS2, Milestone 2):** the overall completion
stays **79%** (rounded). No gap fully closed; one gap moved from still
missing to founder-blocked (N-13 — fix built + tested on `533d318`, nothing
left except FR-41 + the FR-39 channel + the hosted proacl re-check). The
remainder stays **21%** (100 − 79.13 unrounded = 20.87, rounded 21), split
over the 45 actionable gaps by the scorecard's gap-count method:
implementable engineering (5 implemented-not-tested + 0 still missing) 5/45 ×
21 = **2.33 ≈ 2 points**; founder authorization (31 gaps) 31/45 × 21 =
**14.47 ≈ 14 points**; real customer evidence (5 gaps) 5/45 × 21 = **2.33 ≈
2 points**; infrastructure/budget (4 gaps) 4/45 × 21 = **1.87 ≈ 2 points**.
The rounded parts sum to **20**, not 21 — a rounding artifact (the unrounded
parts sum to 21.00); stated honestly, same treatment as the Final 21%
22-artifact. Same approximation as the scorecard: it counts gaps, not points.
(Was 3 / 14 / 2 / 2 in the FR-40 GAPS initial pass; the shift is the one
reclassification.)

**Score arithmetic note (§15 — read before reusing the
scorecard's weights):** the `FINAL_COMPLETION_SCORECARD.md`
weights were recomputed in Python by this workstream and the
headline figures reproduce ONLY under the 24% program's weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` — before 7,876 /
100 = 78.76 → 79%, now 7,938 / 100 = 79.38 → 79%. The
scorecard's printed table and its Python `weights` list show
DIFFERENT weights `[15, 10, 10, 10, 8, 12, 8, 7, 5, 5, 5, 5]`,
which compute to 8,111 / 8,176 (81% → 82%) — the table's weight
column was re-weighted without a note and the sums were never
re-run under it. The readiness formula DOES reproduce as printed
(readiness weights areas 1, 2, 9, 10, 12 as 15, 10, 10, 5, 5
over 45 — area 9 carries weight 10 in readiness, not 5). §15
uses the EXECUTED weights (the ones that produce the published
79%), area scores `[92, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94,
35]`: overall (92×15 + 76×10 + 90×10 + 87×8 + 82×8 + 92×10 +
89×10 + 81×5 + 40×10 + 71×5 + 94×4 + 35×5) / 100 = 7,913 / 100
= **79.13 → 79%**; core (92+76+90+87+82+92+89+81)/8 = 689/8 =
**86.125 → 86%**; readiness (92×15 + 76×10 + 40×10 + 71×5 +
35×5) / 45 = 3,070 / 45 = **68.22 → 68%**; path (79 + 35 + 68)
/ 3 = 182/3 = **60.67 → 61%**. Area moves in §15: area 1
93 → 92, area 8 82 → 81, area 10 72 → 71 (see the §15 preamble
for the evidence); all other area scores unchanged from the
Final 21% close. The final-docs worker must correct the
scorecard's printed weight column to the executed weights (or
re-run the sums under the new weights and re-issue the headline)
— the two must not go on disagreeing.

**Re-verification (FR-40 GAPS initial pass, 2026-11-23):** the sums were
re-run in Python with the executed weights `[15,10,10,8,8,10,10,5,10,5,4,5]`
and the unchanged area scores `[92, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]`:
overall (92×15 + 76×10 + 90×10 + 87×8 + 82×8 + 92×10 + 89×10 + 81×5 + 40×10 +
71×5 + 94×4 + 35×5) / 100 = 7,913 / 100 = **79.13 → 79%**; core (92+76+90+87+82+92+89+81)/8
= 689/8 = **86.125 → 86%**; readiness (92×15 + 76×10 + 40×10 + 71×5 + 35×5) / 45
= 3,070 / 45 = **68.22 → 68%**; path (79 + 35 + 68) / 3 = 182/3 = **60.67 → 61%**.
No area score moves in this pass (see the preamble: N-12/N-15 are verified
on the integrated tree but still unmerged, and G-B2 is still live hosted),
so every headline figure is unchanged. The printed-weight column in
`FINAL_COMPLETION_SCORECARD.md` was corrected by Wave 4; the executed
weights above are the authoritative ones.

**Re-verification (FR-40 GAPS2, Milestone 2, 2026-11-23 ~19:xx UTC / 2026-11-24
~00:xx PKT):** the sums were re-run in Python with the executed weights
`[15,10,10,8,8,10,10,5,10,5,4,5]` and the unchanged area scores
`[92, 76, 90, 87, 82, 92, 89, 81, 40, 71, 94, 35]` (log
`~/workspace/fr40-final-logs/gaps2/04-scorecard-recompute.log`): overall
7,913 / 100 = **79.13 → 79%**; core 689/8 = **86.125 → 86%**; readiness 3,070 /
45 = **68.22 → 68%**; path (79 + 35 + 68) / 3 = 182/3 = **60.67 → 61%**. No
area score moves in this pass: area 1 stays 92 (G-B2 still live hosted; the
N-13 fix is still unmerged), area 8 stays 81 (hosted CI still never run), area
10 stays 71 (the N-15 fix is still unmerged; the new D-GAPS2-1 allowlist fix
is on this unmerged branch only). **No gap fully closes** — Completed stays
37. The remainder split moves only because N-13 changed buckets (still
missing → founder-blocked): engineering 5/45 × 21 = 2.33 ≈ **2**, founder
31/45 × 21 = 14.47 ≈ **14**, customer 5/45 × 21 = 2.33 ≈ **2**, infra 4/45 ×
21 = 1.87 ≈ **2**. Rounded parts sum to **20**, not 21 — a rounding artifact
(the unrounded parts sum to 21.00); stated honestly, same treatment as the
Final 21% 22-artifact. The full GAPS2 per-gap dispositions are in the preamble
update above; the scorecard carries the same re-verification note.

## What changed vs the old matrix (10 reclassifications)

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| B-06 | B → Still missing, locally implementable | The mandatory-rule text was never written. The checklist on the docs candidate (`0b51182:docs/operations/RELEASE_CHECKLIST.md:24`) is the stale 2026-11-18 PR #10 version: full E2E is conditional ("If the change touches the UI"), cites "last full run: 40/40" (code candidate now has 46 specs) and "223.7/300" credits (balance is 192.8/300). The manual gate itself continues; the written rule does not exist. |
| B-08 | B → Still missing, locally implementable | Re-read on `8dcb9a9`: `exception_decided` payload (`services/exceptions.py:271-283`) still carries only decision/reason/invoice_id/approval_id — no total, currency, or limit. The evidence half is now settled (definitively absent); what remains is the build (C-16). |
| B-09 | B → Completed + verified | Re-measurement DONE on the docs candidate: `docs/testing/COVERAGE-2026-11-22.md` — API 89% (314 passed / 3 skipped, 3,039 stmts), web numbers from `coverage-final.json`. The gate itself is still C-09. |
| B-10 | B → Completed + verified | Balance 192.8/300 (verified 2026-11-22 00:42 PKT) is now recorded in the docs candidate in three places (`docs/compliance/INFRASTRUCTURE_AND_SUBPROCESSORS.md:14`, `SECURITY_QUESTIONNAIRE_RESPONSES.md:141`, `docs/demo/SALES_PACKAGE.md:175`). The optional checklist lag note is still absent — trivial follow-up, folded into C-12 hygiene. |
| C-02 | C → Implemented, not sufficiently tested | The overhaul IS merged into the verified docs candidate `0b51182` (README/ARCHITECTURE/API.md/DATABASE.md/SETUP.md/TESTING.md rewritten, ADRs 0001–0004 + 0007 restored; docs-only guard PASS). What remains is founder merge approval (D-07) + post-merge verification, not the build. The two number refreshes were not verified line-by-line — see "Could not verify". |
| C-03 | C → Implemented, not sufficiently tested (partial) | #7 commercial (9 files), #11 ERP design (+ new ADAPTER_CONTRACT/CONTRACT_TEST_PLAN), #14 master report, and #10 ops (small edits) are on a verified candidate; #9's recovery paperwork exists only as P1's rewrite on the code candidate (see C-03 entry). Only #3 (assessment record) is on neither candidate. The PRs themselves are still unmerged — D-07. |
| C-07 | C → Implemented, not sufficiently tested | Mock-side failure recording is IMPLEMENTED on `8dcb9a9`: `record_posting_failure` + `invoice_posting_failed` audit event + failed `erp_postings` row, transient/permanent distinction, human retry with the same key, timeout-after-commit replay test (`test_p1_reliability.py:162-284`); API 346 green on `8dcb9a9`. Remaining: `get_draft_status`/`health_check` NOT implemented (ADAPTER_CONTRACT.md says required of any real adapter), no adapter timeout config, and P1's human-only retry choice still needs the founder's retry-policy ratification. |
| C-14 | C → Blocked by founder permission | The code fact is unchanged (auto-confirm present on `8dcb9a9`, `services/invoices.py` `_explain`), but the only honest fixes are the founder's choice between (a) correct-the-doc (XS) and (b) build a real explanation-review step (M). There is no locally implementable step that does not presuppose the choice. |
| C-17 | C → Implemented, not sufficiently tested (partial) | Trigger extended on `8dcb9a9` (`.github/workflows/docker-smoke.yml`): +5 paths (migrations, `db-migrate.sh`, `db-create-app-role.sql`, `pyproject.toml`, `uv.lock`). But it is NOT the every-push-to-`main` option the matrix proposed; web-only releases still trigger no Docker evidence, and the change is parse-validated only (no CI run — branch pushes run no workflow). Scorecard area 8 on `9f695c8` agrees (+1, capped). |
| D-08 | D → No longer necessary | Already decided: founder declined the GitHub upgrade 2026-11-21. There is no open decision; the procedural substitute (cite run ID / image-identity evidence in every release package) worked for RC-2/RC-3. Do not re-raise unasked. |

## What changed in Final 21% — P10 (2 reclassifications, 3 new gaps)

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| C-09 | Still missing → Implemented, not sufficiently tested | Stage 1 (report-only) implemented on `work/21pct-p10-code`: CI coverage reporting + artifacts, `pytest-cov` dev dep; verified locally (vitest --coverage 145/145, 79.89%; full API --cov run — see P10 report). No `--cov-fail-under` anywhere. Stages 2–3 still need FR-24. |
| N-06 | Still missing → Blocked by founder permission | O-2/O-3 verified fixed (P6); O-1 storage verified present (P7 — keys already persist in `erp_postings`). Nothing locally implementable remains; only the policy decision FR-30. |
| N-09 | NEW — Blocked by founder permission | Phase 6 follow-up F-1: matcher has no vendor-vs-PO check. Decision FR-31. |
| N-10 | NEW — Blocked by founder permission | Phase 6 follow-up F-2: repaired-PO signal unconsumed in match evidence. Decision FR-32. |
| N-11 | NEW — Completed + verified | Blank Idempotency-Key on the decision endpoint (flagged by P7); fixed by P10 with a TDD test. |

## What changed in FR-40 GAPS initial pass (2 reclassifications, 0 closures, 3 verifications closed)

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| N-12 | Implemented, not sufficiently tested → Blocked by founder permission | Fix verified on the integrated final tree `60e6e4e`: migration `20261123120001` + Gate B test file present (`git ls-tree`); Gate B tests 14/14, 0 failures, inside the Gate G2 full suite 501/2/0 (JUnit re-parsed). Nothing local remains: merge approval (FR-02) + FR-39 channel + hosted application + post-application proacl re-check are all founder/hosted steps. Same rule as C-07/C-09 in Phases 15–16. |
| N-15 | Implemented, not sufficiently tested → Blocked by founder permission | Fix verified on the integrated final tree `60e6e4e`: `monitoring.yml` two-value allowlist with post-deploy value `20261123120001…`; monitoring tests 8/8, 0 failures, inside the Gate G2 full suite; live check ACCEPT/ACCEPT/ACCEPT/REJECT (`07e-monitoring-live-check.log`). Nothing local remains except merge approval + narrowing the allowlist once the deploy is confirmed live. Same rule as C-07/C-09. |
| B-05 | Evidence extended, no status change | 3 window rows added from live `gh` data (11-23 00:17 MISSED, 11-23 06:17 +85 min success run 45133053915, 11-23 12:17 pending at 15:32 UTC). Window completes 2026-11-29; verdict still owed. |
| B-06 | Note closed, no status change | The §15 "57/57 refresh still owed" note is closed: Wave 4 refreshed the checklist (`RELEASE_CHECKLIST.md:47` cites 57/57 FIRST run, 25.5m). B-06 was already Completed. |
| C-03 | "Could not verify" items closed, no status change | #9 coverage check done (12/16 covered; see `docs/project/C03_PR9_COVERAGE_CHECK.md`); #7 questionnaire finding (PR #7 Q32 still answers "No" — stale, correct at merge); #10 fixes dispositioned (1 applied, 4 superseded, 4 completed in this pass). PRs still unmerged, so C-03 stays Implemented, not sufficiently tested. |
| N-13 | No status change — ownership recorded | Verified still missing on `60e6e4e` (no revoke migration for `auth_user_by_id` in `git ls-tree`). Owned by the FR-40 hotfix workstream (`work/fr40-hotfix`); this workstream does not duplicate it. Founder's 2026-11-23 20:28 ruling: prepare locally APPROVED, apply hosted NOT yet authorized (FR-40 / new FR-41). |

## What changed in FR-40 GAPS2, Milestone 2 (1 reclassification, 1 defect fix, 0 closures)

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| N-13 | Still missing, locally implementable → Blocked by founder permission | Fix built + tested on `533d318` (migration `20261123120002`, sha256 `f92eceea45c5…`, 10/10 tests); this workstream re-ran the file focused on this tree (10/10 pass, log 03). NOT Completed — hosted remediation has not happened, no merge. Remaining: FR-41 + FR-39 channel + hosted proacl re-check. |
| N-15 | Evidence changed, no status change | NEW defect D-GAPS2-1 found + fixed TDD on this branch: the FR-40 hotfix added migration `20261123120002` without updating the monitoring allowlist, so the probe would fail on a healthy post-deploy backend (same class as G-01). `monitoring.yml` post-deploy value now `20261123120002…`, `20261123120001…` now REJECTED; test 8 → 9 (RED 3 failed / 6 passed, log 01; GREEN 9/9, log 02). **Tree changed** — Wave 3 re-verification required. N-15 stays founder-blocked (merge + deploy + narrowing still owed). |
| B-05 | Evidence extended, no status change | 6 window rows filled on this tree (was EMPTY — §15 discrepancy #13 pattern); 11-23 12:17 now MISSED (409 min elapsed at the 19:06 UTC check), 11-23 18:17 pending. Decided 2 of 5 covered. Window completes 2026-11-29; verdict still owed. |
| C-07 | Doc fix applied, no status change | D-ERP-1 FIXED: `INTEGRATION_DESIGN.md:272` "At most 3 attempts" now scoped to the future background worker's automatic retries (human manual retries uncapped and audited). D-ERP-2 specified, not applied (FR-31 entry is docs-line-only). Still founder-blocked — FR-31 ratification owed. |
| N-12 | Evidence extended, no status change | Fix re-verified on `533d318` + focused Gate B tests 14/14 pass on this tree (log 03). Still founder-blocked. |
| B-07 / C-17 | Evidence extended, no status change | Trigger re-verified on `533d318` (paths filter gone, push-to-main + PR + `workflow_dispatch`). CI-run proof still missing — still implemented-not-tested. |
| C-02 | Evidence extended, no status change | Overhaul re-verified present on `533d318` (README states Netlify, `main` @ `23d622d`). Still implemented-not-tested — FR-03 + post-merge check owed. |
| C-03 | Evidence extended, no status change | PR inventory re-verified live 2026-11-23 ~19:06 UTC (same 8 open drafts). NOTE: `C03_PR9_COVERAGE_CHECK.md` exists on `work/fr40-gaps` but NOT on this tree (docs-line carriage gap). Still implemented-not-tested. |
| N-06 | Evidence extended, no status change | O-2/O-3 re-verified fixed on this tree: login-timing tests 2/2 pass (log 03), vitest security-headers 5/5 pass (log 05). Still founder-blocked — FR-30 policy owed. |
| E-08 | Discrepancy found, no status change | The real-data validation protocol does NOT exist on this tree (exists on `work/fr40-gaps` — docs-line carriage gap, D-GAPS2-3). Still customer-blocked. |

## What changed in the FR-40 post-hotfix milestone (1 closure, 0 reclassifications)

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| N-13 | Blocked by founder permission → **Completed + verified** | FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT; migration `20261123120002` applied hosted via SQL Editor ~06:32–06:36 PKT; parent re-verified read-only ~06:36–06:38 PKT — proacl `{postgres, service_role, ap_invoice_app}`, ledger 7 rows incl. `02`, `/health` still `v1+v2-applied`, counts unchanged, approver smoke passed. Meets the acceptance criterion and runbook §H4 step 7. **First gap closed since the Final 21% program.** Full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. |

## What changed in the post-release completion phase (5 closures, 2026-11-24)

Production release COMPLETE and accepted (main `f6487d4`, Netlify `6b05992bc7823e62efdb66db`, Render `dep-dc2pc0jrjlhs73ddj880`, Supabase ledger 9, counts 24/15/9/6/2/81, credits 177.5/300). Founder authorization 2026-11-24 ~21:38 PKT: close the four redundant draft PRs after content verification; record the verified closures; keep B-05 open; do not create artificial commits to test delivery.

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| B-07 | Implemented, not sufficiently tested → **Completed + verified** | `workflow_dispatch` dry run 45421289228 on `f6487d4` (headSha verified) concluded **success**, both jobs green; corroborated by push run 45405214365 on `f6487d4`, also success, both jobs green. `.github/workflows/docker-smoke.yml` on `f6487d4` has no `paths` filter (push to `main` + PR + `workflow_dispatch`). Meets the acceptance criterion (CI run ID + conclusion on the merged tree). $0 (free runner, ~2 min). |
| C-02 | Implemented, not sufficiently tested → **Completed + verified** | Overhaul merged via the release: app merge `b421d0d` + docs merge `c0ef157` (`[skip netlify]`); post-merge check re-run — `git diff b421d0d c0ef157` = 85 files, all docs (`docs/` + root `API.md`), zero app-code files; secret scan green on CI run 45405214285. PR #6 itself closed as superseded (see C-03). Note: `main` @ `23d622d` refs in README/ARCHITECTURE are now stale (main is `f6487d4`); API.md carries no `23d622d` ref. |
| C-03 | Implemented, not sufficiently tested → **Completed + verified** | All eight draft PRs resolved: #3, #8, #14 MERGED during the release (2026-11-24 13:01:44Z); #9 CLOSED unmerged during the release (13:01:46Z) with the superseded reason now recorded on the PR (per 21bdfc3; `docs/project/C03_PR9_COVERAGE_CHECK.md` on main @ `f6487d4`); #6, #10, #11 CLOSED as superseded 2026-11-24 ~16:46 UTC with per-file verification comments (content already in main @ `f6487d4`, newer); #7 CLOSED as superseded ~16:46 UTC — its 12-file kit was ABSENT from main (0 of 1,328 distinctive lines verbatim), so it was preserved with post-release corrections (Q32, Q33, Q14/Q15/Q17/Q18, VALUE_PROPOSITION.md:99, ONBOARDING_CHECKLIST.md A1 now Ready, PAID_PILOT_SCOPE.md gate 1) in `docs/commercial/` on branch `work/final-decision-package` @ `062c03f` (pending founder merge decision — the close merged nothing). Open PRs: none. **Deviation from the written acceptance criterion, by founder authorization:** the criterion said "PR #6 merged"; the founder authorized closing the PRs as superseded after verification instead of merging duplicate content. |
| C-17 | Implemented, not sufficiently tested → **Completed + verified** | Same evidence as B-07 (option (a) every-push trigger): dispatch run 45421289228 success + push run 45405214365 success, both headSha `f6487d4`, both jobs green in each. Meets the criterion exactly. |
| D-07 | Blocked by founder permission → **Completed + verified** | Same PR-disposition evidence as C-03: all eight draft PRs resolved — #3, #8, #14 MERGED during the release (2026-11-24 13:01:44Z); #9 CLOSED unmerged during the release (13:01:46Z) with the superseded reason recorded on the PR (per 21bdfc3); #6, #7, #10, #11 CLOSED as superseded 2026-11-24 ~16:46 UTC with per-file verification comments. Open PRs: none. Per-SHA approvals were given and executed in the release (FR-02 merge `949a5ba`, FR-03 docs `65c6a50`, FR-39 atomic migrations `00`+`01`) — the criterion's named SHA (`60e6e4e`) predates the release; the substance (approvals naming exact SHAs, merges executed on those SHAs only) is met. |
| B-05 | Implemented, not sufficiently tested → Implemented, not sufficiently tested (evidence extended, no status change) | Window advanced from live `gh` data: decided slots now 8, 3 covered (37.5%), 5 missed, as of the triage verification 2026-11-24 ~15:05 UTC (11-23 18:17 success +338 min, run 45292929188; 11-24 00:17 MISSED; 11-24 06:17 success +220 min, run 45370041104; 11-24 12:17 pending at the check). Fresh `gh` re-check 2026-11-24 ~16:47 UTC confirms runs through 11-24 09:57Z, all success. Window completes 2026-11-29; verdict still owed. The monitoring workflow (`.github/workflows/monitoring.yml`, cron `17 */6 * * *`, `workflow_dispatch`, read-only probe) is confirmed in place on main @ `f6487d4`; no change made to it. |

**GitHub App repository permissions — VERIFIED (2026-11-24 19:59 PKT):** Netlify GitHub App installation `182352530` is Installed (2026-11-16), NOT suspended; repository access "Only select repositories" — exactly 1 selected: `riphahsahiwal/payablefix` (least privilege already in place). No restore was needed; no other repository access granted; nothing changed.

**Automatic build delivery — UNRESOLVED:** the verified installation above rules out missing repository access as the cause of the Nov 24 missing builds (no push-triggered deploy for the `b421d0d`/`c0ef157`/`f6487d4` pushes; Netlify settings all correct). The trigger failure lies elsewhere (e.g. webhook delivery), which neither settings page shows. It stays classified UNRESOLVED until an actual push demonstrates successful delivery. The manual locked-build fallback remains available (proven 2026-11-24: trigger → 59 s build → publish, 0 credits for the build, 15 for the publish). No artificial commits will be created to test delivery.

## Acceptance criteria (FR-40 GAPS initial pass, 2026-11-23)

Objective, testable close-out criteria for every one of the 45 actionable
gaps. A gap closes only when the stated evidence exists — not when a
document says it should. "Evidence required" names the artifact that must
be producible on demand. Founder-blocked rows close when the founder's
answer is recorded AND the named follow-up is executed and evidenced.

### Engineering — 6 gaps (5 implemented-not-tested + 1 still missing)

| Gap | Acceptance criterion | Evidence required to close | Blocker / owner |
|---|---|---|---|
| B-05 | 1-week observation window (28 slots, 2026-11-22 12:17 → 2026-11-29 12:17 UTC) complete with a verdict: coverage rate, miss count, delay median/max | `MONITORING_SCHEDULE_LOG.md` window table fully filled from `gh` data + verdict line | Window completes 2026-11-29; remedy is FR-22. GAPS2: 6 rows filled on this branch (decided 2/5 covered; 11-23 12:17 MISSED, 11-23 18:17 pending at the 19:06 UTC check) |
| B-07 | `docker-smoke` demonstrably runs on a web-only push/merge (or a `workflow_dispatch` dry run) and concludes success | CI run ID + conclusion on the merged tree | Merge (FR-02/FR-03) + post-merge CI |
| C-02 | PR #6 merged (merge commit, `[skip netlify]`); post-merge check confirms no app code moved; secret scan clean | Merge SHA + post-merge check record | Founder approval FR-03 |
| C-03 | Every open draft PR (#3, #6, #7, #8, #9, #10, #11, #14) merged or closed as superseded with the reason recorded; #9 closed as superseded per 21bdfc3; #7 Q32 corrected at merge; #10 fixes 6–9 applied (done in this pass) | PR states + merge SHAs + closure reasons | Founder approvals FR-03 / D-07 |
| C-17 | Same as B-07 (option (a) every-push trigger or (b) image-identity job, implemented + proven by a CI run) | CI run ID + conclusion | Merge + post-merge CI |
| N-13 | Corrective migration built + tested locally on `work/fr40-hotfix` @ `533d318` (migration `20261123120002`, registered in all 4 lists, regression test 10/10 with red/green demonstrated, focused re-run 10/10 on the GAPS2 tree — log 03); hosted proacl re-checked as `{postgres, ap_invoice_app, service_role}` | Branch SHA + test log + hosted proacl read-back | **CLOSED 2026-11-24.** Build: DONE (`533d318`). Hosted application: FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT; applied hosted ~06:32–06:36 PKT; proacl re-checked `{postgres, service_role, ap_invoice_app}`. Owner: `work/fr40-hotfix` (build); Founder (hosted application — done). |

### Founder — 30 gaps

| Gap | Acceptance criterion | Evidence required to close | Founder decision |
|---|---|---|---|
| B-01 | Hosted session-expiry check executed in a real browser and recorded (sign in → force/past expiry → protected routes redirect, API rejects stale token) | Dated check record with timestamps | FR-19 (execution is founder-side) |
| B-02 | Secure cookie flag inspected live in DevTools on the production site and recorded | Dated DevTools read-back | FR-19 (rides the B-01 session) |
| B-03 | Hosted bucket `public` flag read back + one unauthenticated access probe recorded | Read-back + probe result | Founder authorizes the hosted read |
| B-11 | Render CORS setting read back + one cross-origin probe from a non-allowed origin expecting rejection | Read-back + probe result | Founder authorizes the hosted read |
| C-07 | ERP retry policy ratified, with the "3 attempts" wording scoped (manual retries uncapped vs adapter attempts capped) | Founder's FR-31 reply recorded in the register | FR-31 |
| C-09 | Coverage floors decided (staged report-only → warn → block; API / web thresholds) and stages 2–3 enforced or explicitly declined | Founder's FR-24 reply recorded | FR-24 |
| C-14 | Founder chooses (a) correct the explainer doc or (b) build a real explanation-review step; the chosen half is executed | Founder's FR-29 reply + executed fix | FR-29 |
| D-01 | Hold lifted by the founder's explicit statement, after verification — not by any percentage, battery, or merge | Dated lift statement in the register | FR-05 (final rung; prohibited until gates pass) |
| D-02 | First hosted backup taken AND restored on a hosted scratch target, audit chain verified | Drill record: backup ID, restore target, verification output | FR-01 (needs FR-04's slot/cost first) |
| D-03 | Currency/FX policy, credit-note workflow, and the pilot financial-policy bundle all specified | Founder's replies recorded; policies written into the product docs | FR-06, FR-07, FR-08 |
| D-04 | Price + paid-pilot commercial terms decided | Founder's FR-11 reply; price recorded (no price exists today) | FR-11 |
| D-05 | Pilot terms (DPA / privacy / retention / deletion) agreed; counsel review decided | Signed/agreed terms or a recorded decision to proceed without counsel | FR-10 |
| D-06 | INV-2026-207 disposition decided (decide under a D-03 policy, close as won't-fix, or leave as a permanent guard-test artifact) | Founder's FR-14 reply recorded | FR-14 |
| D-07 | Merge + deployment approvals naming the exact SHAs (FR-02 `60e6e4e`, FR-03 docs branch) | One-line approvals recorded; merges executed on those SHAs only | FR-02, FR-03 |
| D-09 | Password-reset flow + MFA scope decided | Founder's FR-18 reply recorded | FR-18 |
| D-10 | Session architecture decided: SSR HttpOnly cookies vs revocation list vs accept the 1-hour window | Founder's FR-16 reply recorded; build only after the decision | FR-16 |
| D-11 | Monitoring-schedule remedy chosen (PR re-save or Actions toggle) and applied; post-remedy observation window (next 6–12 slots) recorded | Remedy applied + window data | FR-22 |
| D-12 | GitHub 2FA enabled on the founder's account before 2026-12-08 | 2FA confirmation (date recorded) | FR-20 |
| D-13 | Fate of the old failed Render service decided (delete / keep / rename) and executed | Service state after the decision | FR-23 |
| D-14 | Netlify / Render / Supabase notification settings confirmed | Dated confirmation record | FR-21 |
| D-15 | Hosted session-expiry verification executed (same as B-01) | Dated check record | FR-19 |
| N-01 | Genuine-correction workflow for approved invoices designed + reauthorized (or explicitly deferred) | Founder's FR-09 reply + design | FR-09 |
| N-06 | Idempotency-key policy decided (retention, expiry, UI retry reusing the stored key) | Founder's FR-30 reply recorded | FR-30 |
| N-08 | S-01 (superuser password literal in tracked scripts) and S-09 (fresh-cluster `initdb` procedure) decided | Founder's replies recorded in FR-24 | FR-24 |
| N-09 | Vendor-consistency leg decided (add the PO-vendor vs invoice-vendor check, or explicitly decline it) | Founder's FR-32 reply recorded | FR-32 |
| N-10 | Repaired-PO signal decided (consume it in match evidence, or explicitly decline) | Founder's FR-33 reply recorded | FR-33 |
| N-12 | Both release migrations applied hosted via the FR-39 channel, in order, with the hosted proacl re-checked as `{postgres, ap_invoice_app, service_role}` | Application record (date, channel, proacl, `/health` read) | FR-02 + FR-39 |
| N-14 | Hosted migration channel picked (Option A SQL Editor or Option B fixed apply mode) and authorized | Founder's FR-39 reply naming the channel | FR-39 |
| N-15 | Release deployed; monitoring allowlist narrowed to the filename only; first post-deploy scheduled run passes | Post-deploy monitoring run success + narrowed workflow file | FR-02, then the narrowing follow-up. GAPS2: allowlist on this branch now accepts `20261123120002…` (D-GAPS2-1 fix, test 9/9, logs 01/02) — the 001 value in the old criterion is superseded |
| N-16 | Admin-role scope decided: (a) intended as-is, (b) narrow naming the powers, or (c) defer until the first admin; no new Admin membership until decided | Founder's FR-38 reply recorded | FR-38 |

### Customer — 5 gaps

| Gap | Acceptance criterion | Evidence required to close | Blocker / owner |
|---|---|---|---|
| E-01 | 10 discovery + 5 follow-up interviews conducted founder-led, noted within 24 h, scored | Tracker rows (§1/§2) + notes templates + scorecards; counts > 0 | Founder leads; 0 interviews today |
| E-02 | At least one qualified prospect (24–30, no disqualifier) with a named buyer, a named budget signal, and a signed paid-pilot agreement | Signed agreement + tracker §5 counts | Interviews first (E-01) |
| E-03 | First target ERP chosen from interview evidence (ERP-vendor tally, not assumed) | Tracker §6 tally with ≥1 vendor named by prospects | Interviews first (E-01) |
| E-04 | Real adapter for the chosen ERP built, contract-tested against the vendor, and verified on synthetic data first | Contract test results + integration record | ERP chosen (E-03) + founder approval |
| E-08 | Real-invoice validation run per the protocol (consent, anonymization, labelled spot-check set; matching/OCR recall + FAA measured on real invoices) | Validation report with measured recall/FAA | Real-data permission (FR-01 + FR-05) + a pilot customer |

### Infrastructure / budget — 4 gaps

| Gap | Acceptance criterion | Evidence required to close | Blocker / owner |
|---|---|---|---|
| D-16 | Supabase Pro $25/mo approved, or an alternative scratch restore target secured at $0 | Founder's FR-04 reply + the slot/target existing | Spending decision (not authorized today) |
| E-05 | Hosted OCR deployment decided with corrected memory figures, and a hosted smoke test run on real-size scans | Founder's FR-26 reply + smoke-test result | Founder decision + Render free-tier memory ceiling |
| E-06 | A free Supabase slot exists for a scratch restore target (pause / delete / pay decided) | Slot exists or FR-04 decided | Same as D-16 (FR-04) |
| E-07 | GitHub Actions schedule reliability addressed (remedy applied or accepted as best-effort with the manual-dispatch fallback formalized) | Remedy record + observation window (see B-05) | Third-party platform behaviour; founder remedy choice (FR-22) |

Progress WITHOUT a status change in §15 (recorded so the next workstream does not redo it):
B-05 (window still open — completes 2026-11-29; the 2 window rows live only on the deliverables branch `0e3322a`, not on `ae0e757` — the integration must carry `docs/operations/MONITORING_SCHEDULE_LOG.md`); B-06 (checklist still cites 46/46 — the 57/57 refresh is still owed at the next checklist edit, final-docs worker); B-07/C-17 (§10 CI gate is procedure-only, no CI run — the Gate C monitoring fix does not touch the docker-smoke trigger); C-02/C-03/D-07 (same 8 open draft PRs verified live 2026-11-23 — #3, #6, #7, #8, #9, #10, #11, #14; the unmerged set grew by the Wave 1 preflight branches); C-09 (stage-1 report-only coverage re-verified present on `ae0e757` — `ci.yml` runs `--cov` with an explicit "NO `--cov-fail-under`" comment; floors still FR-24); D-02/D-16/E-06 (§14 re-verified the pricing — Pro $25/mo, PITR $100/mo add-on, Pro+PITR $125–130/mo — and the local drills exit 0; the hosted gate is still open); D-12 (deadline 2026-12-08 still future); D-13 (`render.yaml` on `ae0e757` already names `payablefix`, C-12 fix present); E-01–E-08 (§17 re-confirmed 0 interviews, 0 contacts, 0 commitments; interview calendar added, all slots EMPTY).

## What changed in Preflight §15 (0 reclassifications of the original 89, 5 new gaps)

| Gap | Old → New | Reason (evidence) |
|---|---|---|
| N-12 | NEW — Implemented, not sufficiently tested | Gate B HIGH G-B1: `membership_for_user` (migration `20261123120000`, `REVOKE … FROM PUBLIC` only) would be invocable by hosted `anon`/`authenticated` via PostgREST RPC — a cross-tenant role/limit oracle — plus G-B3: the migration was registered in only 2 of the 4 lists (`migrate-ci.py`, `validate-hosted-supabase.sh` missing). Fix exists on `work/preflight-gate-b` @ `9f45da1`: corrective migration `20261123120001` + registration in all four lists + 14 tests 14/14. Unmerged; hosted post-application proacl re-check still owed. |
| N-13 | NEW — Still missing, locally implementable | Gate B HIGH G-B2 (pre-existing, NOT fixed): sibling `auth_user_by_id` (migration `20261115130000`, same revoke-from-PUBLIC-only pattern) ALREADY carries `anon` + `authenticated` EXECUTE on the hosted pilot today (proacl verified read-only 2026-11-23) — an unauthenticated id/email oracle over `auth.users`. Fix shape specified (guarded revoke migration + registration + regression test, same pattern as `20261123120001`); not implemented here — Gate B designated it a separate founder-authorized step. |
| N-14 | NEW — Blocked by founder permission | Gate B D-9 (UNRESOLVED): the hosted migration application channel is not decided. Option A (Supabase SQL Editor) works as written today; Option B (`validate-hosted-supabase.sh` apply mode) is blocked by a local-dev-only stub. Until the founder picks a channel, neither `20261123120000` nor `20261123120001` can be applied hosted. |
| N-15 | NEW — Implemented, not sufficiently tested | Gate C: `monitoring.yml:64` on `ae0e757` asserts `schema_version == 'v1+v2-applied'`, but B-04 changed `/health` to report the exact migration filename — shipping `ae0e757` as-is ships a monitoring probe that fails every scheduled run (4×/day) from the deploy onward. Fix exists on `work/preflight-gate-c` @ `816bf8c`: exact two-value allowlist (`v1+v2-applied` pre-deploy, `20261123120000_decider_membership_lookup.sql` post-deploy) + 7 unit tests + B-04 2 tests. Unmerged; narrowing to the filename only is owed once the deploy is confirmed live. |
| N-16 | NEW — Blocked by founder permission | §11 Admin proposal + FR-38: the admin role's scope (approve any PKR total, reject, upload/correct/rematch, post, change matching tolerances) was never decided as policy, and earlier docs wrongly called admin "review-only". No admin membership exists hosted yet; §11 recommends (C) defer new Admin memberships until FR-38 is decided. The decision had no gap row — now tracked here. |

Progress WITHOUT a status change in P10 (recorded so the next workstream does not redo it):
B-05 (window rows filled with live data — 12:17 MISSED, 18:17 +86 min); B-07/C-17 (trigger facts verified by P8 — the CI-run proof is still missing); C-02 (the two number refreshes verified in the overhaul's pages); C-03 (PR inventory reconciled live; #9 verdict: close as superseded); C-07 (retry semantics verified by P7 — ratification is FR-08's retry leg); D-10 (stub JWT 8 h → 1 h by P6 — architecture decision unchanged); D-15 (hosted check script written); E-05 (corrected Tesseract figure recorded on the combined tree); E-08 (real-data validation protocol drafted).

Progress WITHOUT a status change (recorded so the next workstream does not redo it):
B-07 (trigger extended, see C-17); C-01 (OCR branch head advanced `ef86cbf` → `cfa51e2`, adding C-11(a)); C-11(a) done on the OCR branch; D-02 (local restore drill PASSED on the code candidate, scorecard area 9: 25 → 35); D-03 (16-section policy options paper on the code candidate); D-05 (DPA starter + privacy/retention/deletion drafts on the docs candidate, all marked DRAFT, no legal review); D-12/D-13/D-14 (checklists on the docs candidate: `GITHUB_2FA_CHECKLIST.md`, `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`, `NOTIFICATION_SETTINGS.md`); E-05 (Tesseract memory re-measured ~139–150 MB — contradicts the matrix's 686 MB; see Discrepancies).

## New gaps found in this reconciliation (N-01–N-08)

- **N-01** — No genuine-correction workflow for approved invoices (created by OPEN-1 Option A). **N-02** — Code candidate + docs candidate + docs branch are unintegrated (no combined tree verified). **N-03** — R1 decision race (concurrent approve + reject can end `approved` despite a rejection). **N-04** — R3 pool starvation (5 concurrent uploads block every other request). **N-05** — `render.yaml` validated by no gate. **N-06** — P0 audit observations O-1/O-2/O-3 (advisory Idempotency-Key; login timing oracle; `localhost:8000` in production CSP). **N-07** — P2 OCR eval evidence incomplete (RapidOCR variant-2 never run; Tesseract `layout_standard-2` timeout; report header n=2 vs n=1). **N-08** — DOCS sweep S-01/S-09 founder decisions owed (superuser password literal in tracked scripts; fresh-cluster `initdb` procedure missing/unverified). Full entries in the register below.

---

# Register — Class A (already implemented + verified)

## A-01 — F1 approval guards (fail-closed decision guards)
- **Status:** Completed + verified. **Priority:** P0. **Old class:** A (unchanged).
- **Evidence:** Guards intact on `8dcb9a9`: `services/exceptions.py:36` (`SUPPORTED_CURRENCY = "PKR"`), `:228-243` (total-invalid / currency-not-supported / limit-exceeded 403s). 20 guard tests in `tests/integration/test_decision_guards.py`; P0 adversarial suite on the candidate (API 346 passed / 3 skipped per OPEN-1 commit message). OPEN-1 Option A strengthens this (approved now terminal).
- **Files:** `apps/api/src/ap_invoice/services/exceptions.py`. **Risk if left:** none — present. **Required:** none. **Tests:** none new. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-02 — F3 failed-sign-out fallback chain
- **Status:** Completed + verified. **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** `apps/web/lib/auth.tsx` `logout()` unchanged by P0/P1/P2 (no diff on `8dcb9a9`); 8 unit tests in `__tests__/auth.test.tsx`; E2E logout test. Hosted expiry is the separate gap B-01.
- **Files:** `apps/web/lib/auth.tsx`. **Risk:** none — present. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-03 — F2 security headers + Secure cookies
- **Status:** Completed + verified. **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** Headers verified live at RC-3 (`/login`, 2026-11-22 00:27 PKT); P0 added E2E `security-headers.spec.ts` (6 passed, coordinator-verified on `b732cb9`) and `__tests__/security-headers.test.tsx` changes on `8dcb9a9`. Live DevTools inspection of the Secure flag itself remains B-02.
- **Files:** `apps/web/next.config.ts`, `lib/api.ts`, `lib/supabase.ts`. **Risk:** none — present. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-04 — Config `_ROOT` fix + silent-superuser startup guard + app-role operation
- **Status:** Completed + verified. **Priority:** P0. **Old class:** A (unchanged).
- **Evidence:** `config.py` root resolution + `_refuse_silent_superuser_default()` untouched by the 27% streams (no diff on `8dcb9a9`); `test_config.py` + `test_db_role.py` + `test_rls_app_role.py` in the green candidate suite.
- **Files:** `apps/api/src/ap_invoice/config.py`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-05 — Reliability fixes: rematch guard, CSV cap, posting re-check, MCP lock, extraction timeout
- **Status:** Completed + verified. **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** All five present on `8dcb9a9` and extended by P1: `INVOICE_TERMINAL` now includes `approved` (`services/invoices.py:914,1099`, OPEN-1); `CSV_EXPORT_MAX_ROWS = 10000`, `EXTRACTION_TIMEOUT_SECONDS = 120`; MCP advisory lock in `mcp_server/store.py`; posting re-check in `services/erp_posting.py` (now also refuses when any exception on the invoice was rejected — P1). P0's D-4 fix in `services/repo.py:305-318` (decided exceptions' match results are kept; the old delete 500d approved-invoice corrections with an FK violation).
- **Files:** `services/invoices.py`, `services/erp_posting.py`, `services/repo.py`, `mcp_server/store.py`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-06 — Mock ERP posting contract (idempotent, tenant-scoped, audited)
- **Status:** Completed + verified. **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** 11 contract tests in `tests/integration/test_erp_posting.py` green on the candidate; P1 extended `services/erp_posting.py` (+253 lines) and `integrations/erp.py` (+141) without breaking the contract (replay returns stored draft; mismatch → 409). Failed-post recording is the separate gap C-07.
- **Files:** `services/erp_posting.py`, `integrations/erp.py`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-07 — B1 exception-detail total flash fix
- **Status:** Completed + verified. **Priority:** P2. **Old class:** A (unchanged).
- **Evidence:** `apps/web/app/(app)/exceptions/[id]/page.tsx` 2-line change on `8dcb9a9` is P2's further fix, not a regression of B1; unit regression test 6/6; E2E approve flow renders the total (RC-3 + P2's `p2-frontend-fixes.spec.ts` 2/2).
- **Files:** `apps/web/app/(app)/exceptions/[id]/page.tsx`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-08 — CI: pip-audit + E2E smoke + docker-smoke jobs, green on `main`
- **Status:** Completed + verified. **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** `ci.yml` unchanged on both candidates (no diff vs `23d622d`); post-merge CI on `23d622d` run 44939877740 SUCCESS, all 5 jobs. The web-only trigger gap is B-07/C-17, not this item.
- **Files:** `.github/workflows/ci.yml`, `docker-smoke.yml`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-09 — Database: RLS + FORCE RLS + hash-chained append-only audit
- **Status:** Completed + verified. **Priority:** P0. **Old class:** A (unchanged).
- **Update (Preflight §15):** RLS itself re-verified intact — but Gate B found TWO HIGH function-ACL findings in this area's new surface, now tracked as N-12 (`membership_for_user`, G-B1) and N-13 (`auth_user_by_id`, G-B2). The `REVOKE … FROM PUBLIC` in both migrations does not remove Supabase's per-role EXECUTE grants. This gap stays Completed (the RLS policies, FORCE RLS, and hash chain it covers are intact); the function grants are the new gaps' scope, not this row's.
- **Evidence:** No migration changes on either candidate (no new migration since `20261115130001`); RLS/chain tests green on the candidate suite. Bucket `public` setting is B-03; payload completeness is B-08/C-16.
- **Files:** `supabase/migrations/`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-10 — Segregation of duties + role authorization + approval limits
- **Status:** Completed + verified. **Priority:** P0. **Old class:** A (unchanged).
- **Evidence:** Decision guards (A-01) + posting re-check (A-05) intact on `8dcb9a9`; SoD E2E journey passes; P0 adversarial tests pin SoD paths. OPEN-1 adds: no admin bypass on the approved-terminal guard (ADR-0008).
- **Files:** `services/exceptions.py`, `services/erp_posting.py`, `api/*`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-11 — Deterministic four-leg matching engine + exception lifecycle
- **Status:** Completed + verified. **Priority:** P0. **Old class:** A (unchanged).
- **Update (Final 21% — P10):** matching code unchanged by P10; the vendor-consistency question is now tracked separately as N-09 (no code change).
- **Evidence:** Matching code untouched by P0/P1/P2 (no diff on `8dcb9a9` outside invoices-service terminal guards); eval V1 text-layer set still perfect per the candidate record. OCR extraction quality feeding the matcher is C-01.
- **Files:** `domain/matching/`, `services/invoices.py`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-12 — Decimal money handling + idempotent posting + LLM-disabled operation
- **Status:** Completed + verified. **Priority:** P0. **Old class:** A (unchanged).
- **Evidence:** No float/money handling touched on `8dcb9a9`; live `/health` on Render still reports `llm_provider: none`, `erp_adapter: mock` (RC-3). Real-LLM explanations remain F-05 (deferred).
- **Files:** —. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-13 — Rate limiting (login + upload)
- **Status:** Completed + verified. **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** `api/auth.py` diff on `8dcb9a9` is P0's (login hardening, 11 lines) — the 5/min login limit is intact; upload 10/min intact (`api/invoices.py` still calls `rate_limiter.check(f"upload:{ctx.user.id}", 10, 60)` before reading the file).
- **Files:** `api/auth.py`, `api/invoices.py`. **Risk:** none. **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none. **Owner:** —.

## A-14 — Test suite breadth (API + web + E2E, all green at the release head)
- **Status:** Completed + verified (on the code candidate; `main` numbers unchanged). **Priority:** P1. **Old class:** A (unchanged).
- **Evidence:** Code candidate `8dcb9a9` (OPEN-1 commit message + coordinator verification): API **346 passed / 3 skipped / 0 failed**, web vitest **137/137** + tsc/eslint/build clean, E2E **46/46**, Docker build + fail-closed + healthy-role check green. Docs candidate `0b51182`: API 314/3/0 (exactly the `main` baseline — docs-only, no new tests), vitest 129/129, E2E 39/39. No combined-tree suite run exists yet — that is N-02.
- **Files:** —. **Risk:** none on the candidates. **Required:** none (except N-02). **Tests:** none new. **Depends on:** none. **Blocker:** none. **Next action:** none (N-02 covers the combined run). **Owner:** —.

## A-15 — INV-2026-207 guard evidence (local reproduction + read-only hosted inspection)
- **Status:** Completed + verified (as decided). **Priority:** P0. **Old class:** A (unchanged).
- **Evidence:** Local reproduction still returns 403 for approver and admin (guards A-01 intact); hosted inspection in RC-3 confirmed the exception still open/undecided; live guard probe DECLINED by founder decision 2026-11-19 (G-2 resolved — do not re-ask). OPEN-1 narrows the future: an approved invoice can no longer be corrected at all, so INV-2026-207's disposition (D-06) can only be decided under a D-03 policy, closed as won't-fix, or left as a permanent guard-test artifact.
- **Files:** —. **Risk:** none (hold D-01 is the compensating control). **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none (D-06 owns the disposition). **Owner:** —.

# Register — Class B (implemented but inadequately verified)

## B-01 — Hosted session expiry unverified (G-4)
- **Status:** Blocked by founder permission. **Priority:** P0. **Old class:** B (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no hosted check in Wave 1. Prep advanced: the step-by-step hosted check script is now written (docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md, D-15); execution still founder-blocked (FR-19).
- **Evidence:** None new. No hosted check was performed in the 27% program (no hosted actions authorized); `monitoring.yml` and auth code unchanged on both candidates. The 5 regression tests still live only on `chore/session-expiry-test` @ `7d046d2` (C-04).
- **Files:** none (verification only). **Risk:** a stolen/abandoned hosted session may stay usable past expiry. **Required:** real-browser hosted check (sign in → force/past expiry → protected routes redirect, API rejects stale token), recorded with timestamps. **Tests:** merge C-04 first so the check has a repeatable form. **Depends on:** C-04, D-15. **Blocker:** founder performs or authorizes the hosted check (G-4). **Next action:** founder decision; engineering prep is the D-15 check script (still unwritten — see D-15). **Owner:** Founder (execution); Engineering (script).

## B-02 — Secure cookie flag: live inspection never performed
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** B (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no DevTools inspection in Wave 1. The check rides with the D-15 script now written (step 1 records the Secure flag).
- **Evidence:** None new. Code-verified on both set and delete paths (`cookieSecureSuffix()`); P0's E2E header specs do not inspect the flag in a real browser. No DevTools-capable hosted inspection exists.
- **Files:** none (verification only). **Risk:** if the flag were silently dropped, session cookies could travel over plain HTTP. **Required:** one DevTools cookie inspection on the live site. **Tests:** none. **Depends on:** D-15 (ride with the B-01 session). **Blocker:** founder's browser / DevTools-capable session. **Next action:** bundle into the D-15 hosted check. **Owner:** Founder.

## B-03 — Storage bucket `public=false` unverified on hosted
- **Status:** Blocked by founder permission. **Priority:** P1. **Old class:** B (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no hosted bucket read in Wave 1.
- **Evidence:** None new. No hosted bucket read-back in the 27% program; `test_storage_supabase.py` covers only the local backend path.
- **Files:** none unless the flag is wrong (then a hosted config fix, founder-only). **Risk:** a public bucket would expose every uploaded invoice to anyone with the URL. **Required:** read-only read of the hosted bucket's public flag + one authenticated/unauthenticated access probe. **Tests:** recorded read-back + probe result. **Depends on:** founder authorization for the hosted read (dashboard or Management API). **Blocker:** founder authorization. **Next action:** founder authorizes the read; can ride with B-01/B-11 in one hosted session. **Owner:** Founder.

## B-04 — `/health` `schema_version` is a table-existence heuristic, not a migration read
- **Status:** Completed + verified. **Priority:** P3. **Old class:** B (unchanged).
- **Update (Final 24%):** b435d9a: `/health` reads the exact schema version from `schema_migrations`; live-confirmed in the Docker healthy check on the combined tree (`20261115130001_fix_auth_uid_empty_claims.sql`).
- **Update (Preflight §15):** `/health` itself re-verified correct on `ae0e757` (Gate C §2.2; `test_health_b04.py` 2/2) — but its CONSUMER lagged: `monitoring.yml:64` still asserted the old `v1+v2-applied` value, so the standing probe would fail 4×/day from the deploy onward. That defect is the new gap N-15 (fix on `work/preflight-gate-c`); this gap stays Completed (its defined requirement — the exact read + test — is met and verified).
- **Evidence:** Verified still heuristic on `8dcb9a9`: `main.py` `/health` still does `SELECT to_regclass('public.invoices'), to_regclass('public.tenant_settings')` and reports `v1+v2-applied` for "both tables exist". No diff to `main.py` on either candidate.
- **Files:** `apps/api/src/ap_invoice/main.py`, `apps/api/tests/unit/test_health.py`, `docs/operations/`. **Risk:** a partially-migrated DB reports healthy while a later migration is missing — silent drift. **Required:** read the latest applied migration id from `schema_migrations` and report it; test asserting the value matches the migration list. **Tests:** unit test (heuristic replaced by exact read); `/health` probe in CI smoke or release checklist. **Depends on:** none. **Blocker:** none. **Next action:** implement in the §16 engineering workstream (rank 11). **Owner:** Engineering.

## B-05 — Monitoring schedule fires late or not at all (GitHub best-effort)
- **Status:** Implemented, not sufficiently tested. **Priority:** P1. **Old class:** B (unchanged).
- **Update (Final 24%):** Log half started (3e52cbe: `MONITORING_SCHEDULE_LOG.md`); no 1-week adherence log yet; the remedy itself is still D-11 (founder).
- **Update (Final 21% — P10):** evidence EXTENDED 2026-11-23 (live gh data): 1-week window (2026-11-22 12:17 → 2026-11-29 12:17 UTC, 28 slots) now has 2 rows filled — 11-22 12:17 MISSED, 11-22 18:17 started 19:43 (+86 min, success); 11-23 00:17 no run yet at the ~02:30 UTC check. Baseline stands (16 slots, 9/16 covered, 56%). Window completes 2026-11-29; the remedy itself is still D-11 (founder).
- **Update (Preflight §15):** window still open (completes 2026-11-29; no verdict possible on 2026-11-23). BRANCH DIVERGENCE NOTED: the 2 window rows above live only on the deliverables branch `0e3322a` — the `MONITORING_SCHEDULE_LOG.md` on `ae0e757` still has an EMPTY window table ("to be filled as runs arrive"). The Wave 4 integration must carry the deliverables-branch log file, or the window evidence is lost from the canonical tree. The monitoring-assertion defect found in §15 is the separate new gap N-15 (Gate C fix on its branch); this gap's status is unchanged.
- **Update (FR-40 GAPS — initial pass):** 3 window rows added from live `gh` data (see `docs/operations/MONITORING_SCHEDULE_LOG.md`): 11-23 00:17 MISSED, 11-23 06:17 started 07:42 (+85 min, success, run 45133053915), 11-23 12:17 pending at the 15:32 UTC check. Decided slots now 2 of 4 covered. Window completes 2026-11-29; verdict still owed. No status change.
- **Update (FR-40 GAPS2 — Milestone 2):** 6 window rows filled on this tree from live `gh` data (2026-11-23 ~19:06 UTC check; cross-checked against the GAPS rows — first five agree): 11-22 12:17 MISSED, 11-22 18:17 +86 min success (run 45062408101), 11-23 00:17 MISSED, 11-23 06:17 +85 min success (run 45133053915), 11-23 12:17 MISSED (409 min elapsed, exceeding the maximum observed lateness of 343 min), 11-23 18:17 pending (49 min elapsed). Decided slots now 2 of 5 covered. The window table on this tree was EMPTY before this pass (§15 discrepancy #13 pattern). Window completes 2026-11-29; verdict still owed. No status change.
- **Update (Post-release completion, 2026-11-24):** evidence EXTENDED, no status change. Triage verification ~15:05 UTC: decided slots now 8, 3 covered (37.5%), 5 missed (11-23 18:17 success +338 min, run 45292929188; 11-24 00:17 MISSED; 11-24 06:17 success +220 min, run 45370041104; 11-24 12:17 pending at the check). Fresh `gh` re-check ~16:47 UTC confirms runs through 11-24 09:57Z, all success. Window completes 2026-11-29; verdict still owed. Monitoring workflow confirmed in place on main @ `f6487d4` (`.github/workflows/monitoring.yml`, cron `17 */6 * * *`, `workflow_dispatch`, read-only probe); no change made to it.
- **Evidence:** `monitoring.yml` unchanged on both candidates (no diff). `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` on the docs candidate documents the lateness honestly (misses + multi-hour delays, manual-dispatch fallback, GitHub failure-mail only). **No 1-week schedule-adherence log was produced** by any 27% stream — the evidence half is still missing.
- **Files:** `.github/workflows/monitoring.yml` (re-save only), `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`. **Risk:** the pilot can be down for hours with no alert; "monitored" is overstated. **Required:** (1) a 1-week run log (scheduled vs actual start times); (2) apply the D-11 remedy. **Tests:** post-remedy observation window (next 6–12 slots). **Depends on:** D-11 (remedy choice). **Blocker:** founder chooses the remedy (PR re-save or Actions toggle); the platform limit itself cannot be fixed by code. **Next action:** start the 1-week log now (locally implementable); founder picks the remedy. **Owner:** Engineering (log); Founder (remedy).

## B-06 — Full 39-test E2E is a manual release gate; CI covers only 9 smoke specs
- **Status:** Completed + verified. **Priority:** P2. **Old class:** B → CHANGED (see change table).
- **Update (Final 24%):** 7472e29: mandatory full-E2E release-gate rule written into `RELEASE_CHECKLIST.md` (46/46, 192.8/300). NOTE: the full suite is now 57/57 on the combined tree, so the cited run count needs a refresh at the next checklist edit; the rule itself is in force.
- **Update (Final 21% — P10):** confirmed on the combined tree df333b8 (7472e29: mandatory gate, 46/46 cited). BRANCH DIVERGENCE NOTED: the deliverables branch aea7a3f still carries the stale checklist (40/40, conditional) — the rule lives on the combined tree, so the closure stands; the 46/46 → 57/57 refresh is still owed at the next checklist edit (final worker). P5's release procedure (8bd163a) did not touch this line.
- **Update (Preflight §15):** re-checked on `ae0e757`: the checklist still cites "Last full run: **46/46**" (`RELEASE_CHECKLIST.md:29`) — the 57/57 refresh is still owed, final-docs worker. Closure stands; no status change.
- **Update (FR-40 GAPS — initial pass):** the 57/57 refresh is DONE (Wave 4): `RELEASE_CHECKLIST.md:47` cites "Last full run: **57/57 FIRST run, 25.5m, exit 0**" on the canonical tree `60e6e4e`. The §15 note above is closed. No status change.
- **Evidence:** The written rule does not exist. The checklist on the docs candidate is the stale PR #10 version: full E2E is conditional ("If the change touches the UI", `RELEASE_CHECKLIST.md:24`), cites "last full run: 40/40" (the code candidate now runs 46 specs) and Netlify "223.7/300" (balance is 192.8/300). CI smoke (9/9) still green; full suite still manual. `ci.yml` unchanged on both candidates.
- **Files:** `docs/operations/RELEASE_CHECKLIST.md` (rule text only). **Risk:** a release can pass CI while a non-smoke journey (corrections, audit view, a11y) is broken — as happened pre-RC-3 when the CSP defect broke 33/39 while smoke was the only CI E2E. **Required:** write the rule (full E2E mandatory before every production publish, with the log filed) and refresh the checklist's stale numbers. **Tests:** none new; enforce the existing manual gate by procedure. **Depends on:** none. **Blocker:** none. **Next action:** implement in §16 (rank 6, XS docs). **Owner:** Engineering.

## B-07 — `docker-smoke` does not run on web-only releases (path filter)
- **Status:** Completed + verified. **Priority:** P2. **Old class:** B (unchanged, partial progress — see C-17).
- **Update (Final 24%):** Trigger fixed in draft on Candidate B: `paths` filter dropped, `workflow_dispatch` added, `render-blueprint` job added. No CI run exists for it yet (branch pushes trigger nothing).
- **Update (Final 21% — P10):** trigger facts VERIFIED by Phase 8 (docs/project/PHASE8_CI_COVERAGE_REPORT.md §1.2/§5.2): Candidate B's docker-smoke has the path filter removed, workflow_dispatch added, and a render-blueprint job; the combined tree df333b8 carries the corrected file (incl. the §5.3 health-assertion fix). Still NO CI RUN proving it — branch pushes trigger nothing and dispatch needs the workflow on main. Evidence half closed, verification half open.
- **Update (Preflight §15):** §10 CI gate (`work/preflight-ci` @ `ba8e4a0`) is procedure-only — no CI run, no workflow file edited. Status unchanged; the CI-run proof still needs the merge + post-merge CI.
- **Update (FR-40 GAPS — initial pass):** re-verified on `60e6e4e`: the `paths` filter is gone — the workflow runs on every PR + every push to `main` + `workflow_dispatch`. Still no CI run proving it (hosted CI never run; `gh workflow run --ref` 404s until the workflow is on the default branch). No status change.
- **Update (FR-40 GAPS2 — Milestone 2):** trigger re-verified on `533d318` (`.github/workflows/docker-smoke.yml`: `paths` filter gone; push-to-`main` + PR + `workflow_dispatch` present). Still no CI run proving it — a local run cannot prove a GitHub trigger fires. No status change.
- **Update (Post-release completion, 2026-11-24):** **CLOSED.** CI-run proof obtained on the merged tree: `workflow_dispatch` dry run 45421289228 on `f6487d4` (headSha verified) concluded **success**, both jobs green ("Docker build and start", "Render blueprint references check"); corroborated by push run 45405214365 on `f6487d4`, event push, conclusion success, both jobs green. Meets the acceptance criterion (CI run ID + conclusion on the merged tree). $0 (free runner, ~2 min), no deploy, no production writes.
- **Evidence:** Trigger extended on `8dcb9a9` (see C-17): migrations/scripts/deps paths added, with a comment recording the remaining gap. Still `paths:`-filtered; web-only releases still produce no Docker evidence; the change is parse-validated only (no CI run exists). Scorecard area 8 on `9f695c8` agrees (+1, capped).
- **Files:** `.github/workflows/docker-smoke.yml`. **Risk:** a release ships with startup evidence by image-identity argument only; if that argument is ever wrong, the regression ships. **Required:** C-17 (option (a) every-push trigger or (b) image-identity check job) + a CI run proving it. **Tests:** a web-only test push/merge proving the job runs (or a `workflow_dispatch` dry run). **Depends on:** C-17; D-08 for the blocking-check variant (declined — do not re-raise). **Blocker:** none for the trigger variant. **Next action:** implement in §16 (with C-17). **Owner:** Engineering.

## B-08 — Audit payloads omit decision-time total and currency
- **Status:** Completed + verified. **Priority:** P2. **Old class:** B → CHANGED (see change table).
- **Update (Final 24%):** c798ce2 (with C-16): `exception_decided` carries `invoice_total`, `invoice_currency`, `approval_limit`; `invoice_posted` carries total + currency. Pre-change events cannot be backfilled — recorded honestly.
- **Evidence:** Re-read on `8dcb9a9`: `services/exceptions.py:271-283` — `exception_decided` payload is still `{decision, reason, invoice_id, approval_id}` only. The 6 completed hosted approvals (events 59, 60, 62, 64, 70, 79) still cannot be reconstructed to decision-time totals/currencies; backfill is impossible — record that honestly.
- **Files:** `services/exceptions.py`, `services/erp_posting.py`, `tests/integration/test_decision_guards.py`, `DATABASE.md` §4. **Risk:** in a dispute, the audit trail cannot answer "what amount was approved, in what currency, at that moment". **Required:** add `total` + `currency` (+ limit applied) to the `exception_decided` payload in `decide_exception` and the posting re-check path; no migration needed (JSONB). **Tests:** integration test asserting payload fields for approve and reject; `verify_chain` still passes. **Depends on:** none. **Blocker:** none (merge approval only, D-07). **Next action:** implement as C-16 in §16 (rank 4). **Owner:** Engineering.

## B-09 — Coverage measured but no gate set; web include dilutes the number
- **Status:** Completed + verified. **Priority:** P3. **Old class:** B → CHANGED (see change table).
- **Evidence:** Re-measured on the docs candidate: `docs/testing/COVERAGE-2026-11-22.md` — API **89%** (3,039 stmts, 275 missed, 922 branches, 131 partial; suite grew 274 → 317 tests, total flat at 89%), full API run 314 passed / 3 skipped / 0 failed; web 129/129 from the draft report (79.88/73.38/65.61); lowest real module `integrations/erp` 61%. The report states "No coverage gate is enforced yet; §6 proposes a staged adoption plan" — the gate is C-09.
- **Files:** `docs/testing/COVERAGE-2026-11-22.md`. **Risk:** none for the measurement itself. **Required:** none (gate is C-09). **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none (C-09 owns the gate). **Owner:** —.

## B-10 — Netlify credit balance needs a post-RC-3 re-check
- **Status:** Completed + verified. **Priority:** P3. **Old class:** B → CHANGED (see change table).
- **Update (Final 24%):** Balance NOT re-verified in this program (no Netlify CLI in env): last verified 192.8/300 on 2026-11-22 00:42 PKT. Projected 192.8 → ~177.8 after one 15-credit publish; re-read the balance before any publish.
- **Evidence:** Balance verified 2026-11-22 00:42 PKT: 7 production deploys / 105 credits, 107.2 consumed, **192.8/300 remaining** (period Nov 15 – Dec 14, 2026); now recorded in the docs candidate (`INFRASTRUCTURE_AND_SUBPROCESSORS.md:14`, `SECURITY_QUESTIONNAIRE_RESPONSES.md:141`, `SALES_PACKAGE.md:175`). The billing lag (~15–30 min) is documented in RC-3 package §10 limitations (a). The optional one-line checklist note was NOT added — fold into C-12.
- **Files:** —. **Risk:** none (balance healthy). **Required:** none. **Tests:** none. **Depends on:** none. **Blocker:** none. **Next action:** none (re-read the balance before any publish decision; treat a <30-min-old reading as provisional). **Owner:** —.

## B-11 — CORS live value not re-read after RC-3
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** B (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no hosted CORS read in Wave 1. The probe rides with the D-15 script now written (step 5).
- **Evidence:** None new. No hosted CORS read-back in the 27% program; `render.yaml:42` on the docs candidate still says "CORS_ORIGINS — the deployed Vercel web origin(s) only" (stale host name, see C-12). No evidence of a problem; no evidence of correctness either.
- **Files:** none unless the value is wrong. **Risk:** an over-permissive CORS setting would let any site call the API with the user's credentials. **Required:** read-only read of the Render CORS setting + one cross-origin probe from a non-allowed origin expecting rejection. **Tests:** recorded read-back + probe result. **Depends on:** founder authorization for the hosted read (Render dashboard). **Blocker:** founder authorization (can ride with B-01/B-03 in one hosted session). **Next action:** founder authorizes the read. **Owner:** Founder.

# Register — Class C (missing and executable locally)

## C-01 — Merge the OCR improvement branch (PR #8) + re-verify after merge — HIGHEST PRIORITY
- **Status:** Completed + verified. **Priority:** P1. **Old class:** C (unchanged).
- **Update (Final 24%):** 97a1983: PR #8 merged (OCR branch `cfa51e2`); eval re-runs green on the merged tree — V1 200/200 perfect, RW RapidOCR recall 1.0, 0 false auto-approvals. PR #8 itself still open draft (merged directly, not closed via PR).
- **Update (Final 21% — P10):** confirmed merged in the combined tree df333b8 (ocr/eval-improvements cfa51e2 is an ancestor; rotate_180 / _ORPHAN_TAX present). PR #8 itself still open (draft) — close it when the combined tree merges (see C-03).
- **Evidence:** Branch `ocr/eval-improvements` head is now `cfa51e2` (was `ef86cbf` in the matrix). Extraction fixes verified present on the branch: `_ORPHAN_TAX` + `rotate_180` in `extraction/ocr.py:65-102`; 4-part row parsing + text-layer fallback chain in `_parse.py`/`pdf.py` (merge-base diff `f2ced52..cfa51e2`: 7 files, +854/−33). NOT on `main`, NOT on either candidate (`git grep rotate_180` on `8dcb9a9`: zero hits). Merge-base is `f2ced52` (pre-RC-3), so the merge is larger than the matrix's 2-hunk probe from `release/rc-1` suggested — re-probe conflicts at merge time. PR #8 still open (draft, `gh pr list` 2026-11-22).
- **Files:** `extraction/{ocr,_parse,pdf}.py`, `tests/unit/test_extraction_{ocr,pdf}.py`, `test_eval_runner.py`, `eval/runner.py`, `docs/evaluation/{METHODOLOGY,BASELINE,FINAL}.md`. **Risk:** `main` still ships the 0.5833-recall extractor — 5 of 12 overbilled synthetic invoices slip past the matcher into "clean" (false auto-approval still 0.0; they go to review, but the review burden and miss rate are the product's core quality claim). **Required:** merge PR #8 (merge commit, founder approval D-07 naming the exact head); then re-run the full eval on the merged tree + full API suite + E2E smoke (branch numbers do not transfer automatically). **Tests:** RW set re-run on merged tree (recall ≥ 0.95, FAA 0.0); V1 text-layer set still perfect. **Depends on:** D-07. **Blocker:** founder merge approval (build/verify work is local). **Next action:** §16 rank 1. **Owner:** Engineering (merge + verify); Founder (approval).

## C-02 — Merge the documentation overhaul (PR #6) — HIGHEST PRIORITY
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C → CHANGED.
- **Update (Final 24%):** The overhaul is on Candidate B @ `9b80d9f`; the vehicle decision is now FR-03 naming `9b80d9f` (supersedes `0b51182`). PR #6 fate still undecided.
- **Update (Final 21% — P10):** open verification item CLOSED: SETUP.md on 9b80d9f carries Netlify 192.8/300 (line 113) and README/API.md/ARCHITECTURE.md carry main @ 23d622d — the two number refreshes ARE in the overhaul's pages. Still needs founder merge approval (FR-03).
- **Update (FR-40 GAPS — initial pass):** re-verified — nothing local remains; only founder merge approval (FR-03). No status change.
- **Update (FR-40 GAPS2 — Milestone 2):** overhaul re-verified present on `533d318` (README states Netlify, not Vercel; `main` @ `23d622d`). Still needs founder merge approval (FR-03) + post-merge check + secret scan. No status change.
- **Update (Post-release completion, 2026-11-24):** **CLOSED.** Overhaul merged via the production release: app merge `b421d0d` + docs merge `c0ef157` (`[skip netlify]`); post-merge check re-run — `git diff b421d0d c0ef157` = 85 files, all docs (`docs/` + root `API.md`), zero app-code files; secret scan green on CI run 45405214285. PR #6 itself was closed as superseded (see C-03) rather than merged, per founder authorization 2026-11-24 ~21:38 PKT — the content is in main, so no duplicate merge was needed. Note: `main` @ `23d622d` refs in README/ARCHITECTURE are now stale (main is `f6487d4`); API.md carries no `23d622d` ref.
- **Evidence:** Overhaul merged into the verified docs candidate `0b51182`: README/ARCHITECTURE/API.md/DATABASE.md/SETUP.md/TESTING.md rewritten (README now states Netlify, not Vercel); ADRs 0001–0004 restored + 0007 new; docs-only guard PASS; battery green (API 314/3/0 = `main` baseline, vitest 129/129, E2E 39/39). PR #6 still open (draft). The two number refreshes (Netlify 192.8/300; `main` head refs) were NOT verified line-by-line in the overhaul's own pages — see "Could not verify".
- **Files:** the 14 files in the PR #6 diff. **Risk:** until merged, `main`'s docs still say Vercel/PaddleOCR and mislead operators (risk R15). **Required:** merge PR #6 (merge commit, `[skip netlify]`); verify the two refreshed numbers; post-merge check that no app code moved. **Tests:** none (docs); secret scan over the merged tree. **Depends on:** D-07. **Blocker:** founder merge approval. **Next action:** founder approves; coordinator merges + verifies. **Owner:** Founder (approval); Coordinator (merge).

## C-03 — Merge the remaining docs-only branches (PRs #3, #7, #9, #10, #11, #14)
- **Status:** Completed + verified. **Priority:** P2 (P1 for #9's paperwork). **Old class:** C → CHANGED.
- **Update (Final 24%):** #3 merged (3d305ae, `docs/completion/project-assessment.md`); #9 coverage check done (21bdfc3, `docs/recovery/PR9_COVERAGE_CHECK.md`); #7/#11/#14 on Candidate B; #10 still partial. The PRs themselves are still open drafts.
- **Update (Final 21% — P10):** PR inventory reconciled live 2026-11-23 (gh pr list): the same 8 open drafts (#3, #6, #7, #8, #9, #10, #11, #14). #3's merge (3d305ae) IS in the combined tree df333b8; #9 coverage check (21bdfc3, docs/recovery/PR9_COVERAGE_CHECK.md) verdict: close #9 as SUPERSEDED, do NOT merge (all 16 G-gaps covered/tracked after fixes; merging would overwrite 897 lines of newer material). #7/#11/#14 on Candidate B; #10 partial. No PR closed or merged by P10.
- **Update (FR-40 GAPS — initial pass):** PR inventory re-verified live 2026-11-23 ~20:35 PKT (`gh pr list`): the same 8 open drafts, unchanged. The three "Could not verify" items are closed — see `docs/project/C03_PR9_COVERAGE_CHECK.md`: (a) the #9 coverage check (21bdfc3) was independently re-verified — 16/16 covered/tracked on `60e6e4e`, and the check file (missing from the docs line) is carried onto this branch verbatim; (b) PR #7's own questionnaire still answers Q32 "No" on dependency scanning — STALE, correct at the PR #7 merge; (c) PR #10's 9 fixes dispositioned (1 applied, 4 superseded by newer values, 4 completed in this pass). No PR closed or merged by this workstream. No status change.
- **Update (FR-40 GAPS2 — Milestone 2):** PR inventory re-verified live 2026-11-23 ~19:06 UTC (`gh pr list`): the same 8 open drafts (#3, #6, #7, #8, #9, #10, #11, #14), unchanged. NOTE: `docs/project/C03_PR9_COVERAGE_CHECK.md` exists on `work/fr40-gaps` but NOT on this tree (docs-line carriage gap — same pattern as the scorecard and the decision register). No PR closed or merged by this workstream. No status change.
- **Update (Post-release completion, 2026-11-24):** **CLOSED.** All eight draft PRs resolved. #3, #8, #14 MERGED during the production release (2026-11-24 13:01:44Z). #9 CLOSED unmerged during the release (13:01:46Z); the superseded reason is now recorded on the PR (per 21bdfc3; `docs/project/C03_PR9_COVERAGE_CHECK.md` is on main @ `f6487d4`). #6, #10, #11 CLOSED as superseded 2026-11-24 ~16:46 UTC with per-file verification comments — every file's content already in main @ `f6487d4`, newer; PR-only lines were stale/superseded (see the per-PR comments). #7 CLOSED as superseded ~16:46 UTC — its 12-file kit was ABSENT from main (0 of 1,328 distinctive lines verbatim), so it was preserved with post-release corrections (Q32, Q33, Q14/Q15/Q17/Q18, VALUE_PROPOSITION.md:99, ONBOARDING_CHECKLIST.md A1 now Ready, PAID_PILOT_SCOPE.md gate 1) in `docs/commercial/` on branch `work/final-decision-package` @ `062c03f`, pending founder merge decision. Open PRs: none. **Deviation from the written acceptance criterion, by founder authorization 2026-11-24 ~21:38 PKT:** the criterion said "PR #6 merged"; the founder authorized closing the PRs as superseded after verification instead of merging duplicate content.
- **Evidence per PR (all still open drafts, `gh pr list` 2026-11-22):**
  - **#3 assessment record** — STILL MISSING: `docs/completion/project-assessment.md` exists on NEITHER candidate. Locally implementable merge.
  - **#7 commercial kit** — ON the docs candidate: `docs/commercial/` 9 files (questionnaire, interview guide, pricing models compared, pilot preparation, evidence tracker, etc.). The "no dependency scanning in CI" answer is corrected in `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md:170` ("CI runs pip-audit and a secret scan"); whether PR #7's own questionnaire file carries the correction was not separately verified.
  - **#9 backup spec** — NOT merged as such. P1 wrote REPLACEMENT `docs/recovery/` files on the code candidate (`RECOVERY_SPEC.md`, `RESTORE_VERIFICATION.md`, `GAP_REGISTER.md` — 29 lines vs PR #9's 218-line register; diff `7ca4e15..8dcb9a9`: 309 insertions / 907 deletions). Whether P1's rewrite covers all of PR #9's 16 gaps (G-01..G-16) was not line-compared — see "Could not verify". Founder should close #9 as superseded (or merge the delta) once the coverage check is done, not merge it blindly over P1's rewrite.
  - **#10 ops review** — PARTIAL on the docs candidate: P3's new ops docs are present, but PR #10's `REVIEW-2026-11-18.md` (327 lines) is ABSENT and only small diffs to `OPERATIONS.md`/`MONITORING.md`/`RELEASE_CHECKLIST.md` (+11 lines) are visible. Which of the 9 doc fixes are applied was not individually verified.
  - **#11 ERP design** — ON the code candidate: `docs/erp/INTEGRATION_DESIGN.md` (P1, +47 lines over the branch) + NEW `ADAPTER_CONTRACT.md` (218 lines, pins the implemented contract incl. `get_draft_status` NOT implemented) + `CONTRACT_TEST_PLAN.md`. The 11 contract tests live on `main` via the reliability branch.
  - **#14 master report** — ON the docs branch `9f695c8` (final 33-section report + OPEN-1 updates) and in earlier form on the docs candidate; the two copies DIVERGE (diff `0b51182..9f695c8` on `docs/project/`: 10 files, +2,862/−951). The final version is the docs-branch one.
- **Files:** `docs/{commercial,recovery,operations,erp,project,completion}/`. **Risk:** the recovery spec, ERP design, and commercial kit exist only on branches/candidates an operator will not find; the next release re-derives decisions already made. **Required:** merge each PR (merge commits, `[skip netlify]`); for #9, decide superseded-vs-delta first; verify no branch touches app code (docs-only) + secret scan. **Tests:** none (docs). **Depends on:** D-07 (per PR or batch, founder's choice). **Blocker:** founder merge approvals. **Next action:** #3 merge in §16 (rank 19); #9 coverage check, then close-or-merge decision. **Owner:** Founder (approvals); Coordinator (merge).

## C-04 — Merge the session-expiry regression tests (`chore/session-expiry-test`)
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C (unchanged).
- **Update (Final 24%):** 4f14287: session-expiry regression tests merged; E2E session-expiry 5/5 on the combined tree.
- **Update (Final 21% — P10):** session-expiry.spec.ts present on the combined tree df333b8; closure stands.
- **Evidence:** `apps/web/e2e/session-expiry.spec.ts` exists on NEITHER candidate nor the docs branch (ls-tree grep on `8dcb9a9`, `0b51182`, `9f695c8`: zero hits). Branch still at `7d046d2` (6 files, +265/−3), no PR.
- **Files:** `apps/web/e2e/session-expiry.spec.ts`, `docs/ui-redesign/*`. **Risk:** without the tests, the B-01 hosted expiry check is a one-off manual probe that cannot be re-run at the next release. **Required:** open a draft PR, run CI, merge with a merge commit into the next justified release (do not squash). **Tests:** the 5 specs pass locally (stub mode) + CI smoke unaffected. **Depends on:** D-07 (batched with the next release). **Blocker:** founder merge approval (build work is local). **Next action:** §16 rank 12. **Owner:** Engineering.

## C-05 — Settings tolerance range validation (R13)
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C (unchanged).
- **Update (Final 24%):** db003a5 + f30a24e: server-side tolerance range validation; 9 tests green on the combined tree; non-finite values → 400/422, never 500, nothing stored.
- **Evidence:** Verified still missing on `8dcb9a9`: `api/readonly.py` `put_settings` still range-checks ONLY `confidence_threshold` (`0 <= x <= 1`); `price_tolerance_pct`, `qty_tolerance_pct`, `amount_tolerance` are accepted as any Decimal and stored. No diff to `readonly.py` on either candidate.
- **Files:** `api/readonly.py`, `tests/integration/test_security.py` (or a settings test file), `API.md`. **Risk:** an admin (or bad request) can set a negative or absurd tolerance (e.g. price tolerance −50% or 10,000%), silently changing what counts as "matched" for every invoice in the tenant. **Required:** validate ranges server-side (tolerances ≥ 0 with documented maxima; reject negatives with `VALIDATION_ERROR`); document accepted ranges in API.md/DATABASE.md. **Tests:** TDD red → green (negative, zero, huge, valid); full API suite re-run. **Depends on:** none (maxima are an engineering choice; specific founder bounds would be a D-03-adjacent policy call). **Blocker:** none. **Next action:** §16 rank 3. **Owner:** Engineering.

## C-06 — Audit logging for downloads, exports, and failed logins (R14)
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C (unchanged).
- **Update (Final 24%):** 23f4ea6: audit events `invoice_downloaded`, `invoices_exported`, `login_failed`; 7 tests green on the combined tree.
- **Evidence:** Verified still missing on `8dcb9a9`: `git grep` for `invoice_downloaded|invoices_exported|login_failed` across `apps/api/src` and tests returns zero hits. Adjacent but NOT this item: P1 added `invoice_posting_failed` (`services/erp_posting.py:442`) and storage-upload-failure audit.
- **Files:** `api/invoices.py`, `api/auth.py`, `services/audit_log.py` (if a new event type is needed), tests. **Risk:** invoice data can leave the system (CSV export, file download) with no trace of who took it; failed-login patterns (possible credential stuffing) are invisible in the audit trail — the trail is incomplete exactly where an investigation would start. **Required:** audit events `invoice_downloaded` (invoice id, actor, no file content), `invoices_exported` (row count, actor, filters), `login_failed` (email hash or actor id if known, IP — never the password or full email beyond existing practice); use `write_audit` (advisory lock) consistently. **Tests:** integration tests asserting one event per action + chain integrity after concurrent downloads; no PII in payloads. **Depends on:** none. **Blocker:** none (merge approval only, D-07). **Next action:** §16 rank 5. **Owner:** Engineering.

## C-07 — Failed-post recording + adapter timeout/retry design
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** C → CHANGED.
- **Update (Final 24%):** Interface + timeouts done (8e7a137: `get_draft_status`, `health_check`, 5 s/30 s timeout config; 4 tests). Founder retry-policy ratification still owed (human-only retry chosen without a ruling).
- **Update (Final 21% — P10):** retry semantics VERIFIED by Phase 7 (docs/erp/PHASE7_ERP_VERIFICATION.md §1 rows 5–6; full API suite 470 passed / 2 skipped on work/21pct-p7-erp): transient same-key retry, permanent never re-calls the adapter, no automatic in-request retry (deliberate — pool starvation). Ratification is FR-08's retry leg (manual retry only, recommended) — NO new decision needed; see the FR-08 update in the register. get_draft_status deliberately unwired for the mock (P7 §2.3).
- **Update (Final 21% — Phases 15–16):** RECLASSIFIED implemented-not-tested → founder-blocked. The P7 fixes are now verified ON THE INTEGRATED FINAL TREE `ae0e757` (Phase 14 battery: full API 479 passed / 2 skipped / 0 failed, incl. all 7 P7 tests; the `_reconcile_posted_invoice` divergent-replay fix and the blank-key 400 are in the tree). Nothing locally implementable remains: `get_draft_status` stays deliberately unwired for the mock (needs a real adapter — E-04), no automatic retry by design (pool starvation), no circuit breaker until a real provider exists. The ONLY remaining work is the founder's ratification (FR-31; FR-08's retry leg). Same rule as N-06 in P10: when nothing remains except the founder's answer, the gap is founder-blocked, not implemented-not-tested.
- **Update (Preflight §15):** §12 re-verified all 14 P7 safeguards on `ae0e757` (46 focused ERP tests, 46/46) and the FR-31 wording is confirmed accurate — BUT two discrepancies are now recorded against this gap (see Discrepancies §15): D-ERP-1 — `INTEGRATION_DESIGN.md:272` says "At most **3 attempts** per posting action, including the first" WITHOUT scoping it, while the code imposes NO cap on human retries, so ratifying FR-31 (a) ratifies UNCAPPED manual retries (the 3-attempt bound belongs to the future background worker per `ERP_INTEGRATION_REQUIREMENTS.md:94`); D-ERP-2 — the decision register's FR-31 entry cites stale evidence ("full API 470/2/0 on the P7 branch"; the final tree is 479/2/0). Both are final-docs-worker fixes (one sentence + one evidence-pointer update); neither changes this gap's status.
- **Update (FR-40 GAPS2 — Milestone 2):** D-ERP-1 FIXED on this branch: `INTEGRATION_DESIGN.md:272` now scopes the "3 attempts" bound to the future background worker's automatic retries (human manual retries uncapped and audited, per `ERP_INTEGRATION_REQUIREMENTS.md` §4); `ADAPTER_CONTRACT.md` carries no unscoped "3 attempts" (checked). D-ERP-2 NOT fixed here: the FR-31 entry lives only on the docs line (`work/fr40-gaps`; the decision register on this tree stops at FR-29) — the exact replacement text is specified in the GAPS2 report for the docs-line carrier. `get_draft_status` + `health_check` verified implemented (`integrations/erp.py` :76, :107). No status change — FR-31 ratification still owed.
- **Evidence:** Mock-side DONE on `8dcb9a9` (see change table): `record_posting_failure`, `invoice_posting_failed` event, failed `erp_postings` row, transient/permanent, human retry with same key, timeout-after-commit replay test; `docs/erp/ADAPTER_CONTRACT.md` pins the contract. NOT done: `get_draft_status` (NOT implemented — "required of any real adapter before it may retry an unknown outcome"), `health_check`, `void_draft` (optional per provider); no adapter timeout config (mock makes no network call); no automatic in-request retry — DELIBERATE (P1: holding the row lock + a pooled connection through backoff sleeps would starve the 5-connection pool; see N-04). The founder's retry-policy decision (bounded auto-retry vs human-only retry, master report P2-2) is still owed — P1 chose human-only without a founder ruling.
- **Files:** `integrations/erp.py`, `services/erp_posting.py`, `tests/integration/test_erp_posting.py`, `docs/erp/`. **Risk:** a failed post against a REAL provider would still have no reconciliation call (`get_draft_status`) and no timeout — but no real provider exists yet (E-04), so the residual risk is confined to the mock path, which is now recorded and retryable. **Required:** (1) founder ratifies human-only retry or directs bounded auto-retry; (2) add `get_draft_status` to the adapter interface + timeout config (design against the mock first); (3) contract tests for the design's §3–§5. **Tests:** failed-post event test (exists), timeout test (mock adapter with injected latency), retry-bound test, reconcile-first test. **Depends on:** founder retry-policy ratification; E-04 for real-provider behaviour. **Blocker:** founder ratification for the policy half; none for the interface half. **Next action:** §16 rank 7 (interface + timeouts). **Owner:** Engineering (interface); Founder (policy).

## C-08 — 422 validation responses echo submitted values
- **Status:** Completed + verified. **Priority:** P3. **Old class:** C (unchanged).
- **Update (Final 24%):** 1da3cf7: `validation_error_handler` in `main.py` — 422s name the field, never echo the value; tests green on the combined tree.
- **Evidence:** Verified still present on `8dcb9a9`: `main.py` HTTPException handler still notes a 422 "keeps FastAPI's default `{\"detail\": ...}` shape untouched" (list echoing submitted values). No diff to `main.py` on either candidate. P1 lists it as R4 (NOT fixed).
- **Files:** `apps/api/src/ap_invoice/main.py`, tests, `API.md` (error format). **Risk:** low — submitted values are the caller's own input in most paths — but echoing can leak data across tenant/context boundaries in edge cases. **Required:** custom validation-error handler returning field names + generic messages without echoing values (or redacting values). **Tests:** sentinel-value tests asserting the sentinel is absent from 422 bodies. **Depends on:** none. **Blocker:** none. **Next action:** §16 rank 9. **Owner:** Engineering.

## C-09 — Coverage gate + per-module floors + narrowed web include
- **Status:** Blocked by founder permission. **Priority:** P3. **Old class:** C → CHANGED (Final 21% — P10; reclassified again Phases 15–16).
- **Update (Final 24%):** PARTIAL BY DESIGN: mechanism prepared (0a39040: `scripts/coverage_gate.py` + `docs/testing/COVERAGE_GATE.md` + script tests) but NOT enforced — no `fail_under`/`fail-under` anywhere in `pyproject.toml`, `vitest.config.ts`, or `ci.yml` (verified on the combined tree). Founder floor policy owed before enforcement.
- **Update (Final 21% — P10):** RECLASSIFIED still-missing → implemented-not-tested. Stage 1 (report-only) IMPLEMENTED on work/21pct-p10-code: CI api job runs pytest --cov and uploads coverage.xml, CI web job runs vitest --coverage and uploads coverage-final.json (7-day retention), permissions: contents: read added, pytest-cov added to dev deps (7.1.0). Verified locally on the branch: full API suite with coverage 464 passed / 2 skipped / 0 failed, 91.0% statements (3,037/3,338 — identical to P8's d17a9c7 measurement); vitest --coverage 145/145, 79.89%. No --cov-fail-under anywhere. Stages 2–3 still need FR-24 (floors re-calibrated by P8: API 90%, web app-only 80%, no per-file floors). No CI run yet (branch pushes trigger nothing).
- **Update (Preflight §15):** stage-1 reporting re-verified present on `ae0e757` (`ci.yml` runs `pytest -q --cov=src` + uploads `coverage.xml`, with an explicit "NO `--cov-fail-under`" comment). Floors still FR-24. Status unchanged.
- **Update (Final 21% — Phases 15–16):** RECLASSIFIED implemented-not-tested → founder-blocked. Stage 1 (report-only) is now verified ON THE INTEGRATED FINAL TREE `ae0e757` (Phase 14 battery: coverage re-measured — API 90% on 3,352 statements, web 83.87% stmts app-only / 79.89% all-files; the CI coverage-reporting jobs are in the tree and were exercised locally). Nothing locally implementable remains: stages 2–3 (warn, then block below the floors) need the founder's floor policy FR-24, and the first hosted CI run that would exercise the reporting needs the FR-02 merge. Same rule as N-06 in P10: when nothing remains except the founder's answer, the gap is founder-blocked. B-09's figure is refreshed by this re-measurement: API coverage is 90% on the final tree (was 91.0% on `d17a9c7` — statements grew 3,039 → 3,352, covered lines grew, the percentage dipped 1 point).
- **Evidence:** `fail_under`/`fail-under` grep on BOTH candidates (`pyproject.toml`, `vitest.config.ts`, `ci.yml`): zero hits. Prerequisite B-09 is now done (fresh 89% measurement); `COVERAGE-2026-11-22.md` §6 proposes a staged adoption plan and notes the web include should narrow to `lib/**` + `components/**` when a gate is set. `make lint` still runs `ruff check` + `mypy` only.
- **Files:** `apps/api/pyproject.toml` (or `.coveragerc`), `apps/web/vitest.config.ts`, `.github/workflows/ci.yml`, `docs/testing/`. **Risk:** without a gate the measured 89% decays silently; without the narrowed include the web number understates real app coverage and the gate misfires. **Required:** (1) founder sets the floor policy (P1-6); (2) implement `fail_under` + CI step failing below the floor; narrow the web include; record the baseline. **Tests:** CI run proving the gate fails below the floor (temporary threshold test) and passes at it. **Depends on:** founder floor policy (which numbers, per-module or global). **Blocker:** founder policy for the numbers; the mechanism can be prepared without it. **Next action:** §16 rank 17 (prepare mechanism + propose floor). **Owner:** Engineering (mechanism); Founder (floor).

## C-10 — Ruff format drift cleanup (26 files)
- **Status:** Completed + verified. **Priority:** P3. **Old class:** C (unchanged).
- **Update (Final 24%):** ceeb928 format-only (35 files) + 0d74703 enforce `ruff format --check` in Makefile + CI; ruff check + format clean on the combined tree (93 files already formatted).
- **Evidence:** FRESH CHECK by this workstream (read-only): `ruff format --check apps/api/src apps/api/tests` on `8dcb9a9` (ruff 0.17.5) → **24 files would be reformatted, 55 already formatted** (exit 1). Same scope on `main` @ `23d622d` → also 24 files. The matrix's "26" is corrected to 24 on this scope. `make lint` still never runs the formatter; `Makefile`/`ci.yml` unchanged on both candidates. Drift files include `api/auth.py`, `api/deps.py`, `api/invoices.py`, `extraction/ocr.py`, `logging.py`, `main.py`, `services/repo.py`, `storage.py`, `supabase_auth.py`, `test_auth_supabase.py`, `test_concurrency.py`, `test_corrections.py`, `test_erp_posting.py`, `test_p0_adversarial.py`, `test_rls_app_role.py`, `test_security.py`, `test_config.py`, `test_matching.py`, and others.
- **Files:** the 24 drift files + `Makefile` + `.github/workflows/ci.yml`. **Risk:** none functional — but every future diff carries formatting noise. **Required:** one formatting-only commit (`ruff format`, no logic changes), then add `ruff format --check` to `make lint` and the CI API job; verify the full API suite still passes. **Tests:** full API suite green after the format commit. **Depends on:** none. **Blocker:** none. **Next action:** §16 rank 15 (own commit, to keep later diffs clean). **Owner:** Engineering.

## C-11 — OCR eval residuals (engine in reports, more fields, duplicate recall, PO recall)
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C (unchanged, partial progress).
- **Update (Final 24%):** c9fcd33 code parts (field scoring, PSM knob, P0 pin, cell-n header) + d17a9c7 C-11(e) guard: po_number F1 0.8469 → 1.0, PO_NOT_FOUND precision 0.25 → 1.0, PRICE_ABOVE_PO recall 0.5 → 1.0.
- **Update (Final 21% — P10):** C-11(e) guard in d17a9c7; eval re-runs green on the merged tree (docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md §4.1/4.2: V1 200/200, RW recall 1.0). Closure stands.
- **Evidence:** (a) DONE on the OCR branch: `cfa51e2` "feat(eval): record the OCR engine in eval reports" — every eval JSON carries `ocr_engine`, markdown header names it; 2 new unit tests (red → green); live runner check on frozen V1 set. NOT on any candidate. (b)–(e) NOT done anywhere: no subtotal/currency/PO field scoring, no duplicate recall on the RW set, no Tesseract PSM tuning, PRICE_ABOVE_PO recall still 0.5 (PO misread as `P0-…` fails safe to review, not approval). P2's eval doc (`docs/ocr/OCR_EVAL_27PCT.md` on `8dcb9a9`) records the residuals honestly. 6/206 lines still wrong (SKU truncation `LAP-14` → `LAP-1`); clean-wrongly-flagged 0.3462 (review burden, not safety).
- **Files:** `eval/runner.py`, `eval/reports/*`, `docs/evaluation/FINAL.md`, possibly `extraction/_parse.py` for (e). **Risk:** the 1.0 overbilling-recall headline hides a 0.5 PRICE_ABOVE_PO recall and unmeasured duplicate recall. **Required:** implement (a)–(d) in `eval/runner.py` + report schema; investigate (e) — likely a PO-reference normalization guard (explicitly NOT normalizing `P0-` → `PO-` without evidence). Re-run RW + V1 and record deltas. **Tests:** eval re-runs with new fields scored; no fixture changes (empty diff under `eval/datasets/`). **Depends on:** C-01 (merge the OCR branch first). **Blocker:** none (after C-01). **Next action:** §16 rank 16. **Owner:** Engineering.

## C-12 — Stale deploy/ops docs on `main` (`render.yaml`, release checklist, ops review gaps)
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C (unchanged).
- **Update (Final 24%):** bddb947: `render.yaml` corrected (service `payablefix`, Dockerfile path, health-check path) + RELEASE_CHECKLIST API-first order + B-10 lag note.
- **Evidence:** `render.yaml` STILL stale on the docs candidate `0b51182`: header says "The web frontend runs on Vercel, not here" (line 11), service name `ap-invoice-api` (line 14), CORS note "the deployed Vercel web origin(s) only" (line 42). `RELEASE_CHECKLIST.md` on the docs candidate is the stale PR #10 version (2026-11-18): no API-first order statement anywhere (grep for "api-first / API first / backend first / Render then Netlify": zero hits), "40/40" E2E, "223.7/300" credits, no B-10 lag note. The overhaul (C-02) fixed README/ARCHITECTURE but NOT `render.yaml`.
- **Files:** `render.yaml`, `docs/operations/RELEASE_CHECKLIST.md`, `docs/security/release-sequence-2026-11-18.md` (or successor). **Risk:** an operator following `render.yaml` would create a service named `ap-invoice-api` (the failed old service's name — D-13) and believe the frontend runs on Vercel; a future release can publish the frontend against a stale backend (no API-first order stated). **Required:** fix `render.yaml` (service name, hosting note, region/plan accuracy) + RELEASE_CHECKLIST §6 (API-first order) + release-sequence monitoring note + B-10 lag note; keep the "this file creates NOTHING on its own" warning. **Tests:** none (docs); YAML re-parse after editing `render.yaml`. **Depends on:** coordinate with C-02/C-03 merges to avoid edit conflicts (do it IN those merges if possible). **Blocker:** none. **Next action:** §16 rank 18. **Owner:** Engineering.

## C-13 — Remaining stale product docs (PRD, DESIGN, RULES, PROGRESS, PLAN.md)
- **Status:** Completed + verified. **Priority:** P3. **Old class:** C (unchanged).
- **Update (Final 24%):** 23a2c92: stale product docs corrections pass (PRD/DESIGN/RULES/PLAN/PROGRESS).
- **Evidence:** PRD/DESIGN/RULES/PLAN.md untouched on the docs candidate (no diff vs `23d622d`). `PRD.md:111-118` still asks "Where to host the FastAPI/OCR service (Vercel Python functions may not fit PaddleOCR)?" (due 2026-11-29) and lists "Supabase, Vercel, free-tier LLM API, PaddleOCR, Ollama (local)" as dependencies. `PLAN.md` Next steps still reference the settled backup decision ("backup decision", "RTO/RPO + backup decision").
- **Files:** `PRD.md`, `DESIGN.md`, `RULES.md`, `MEMORY.md`, `docs/PROGRESS.md`, `PLAN.md`. **Risk:** the product's own requirements doc still asks settled questions and names dead hosting/OCR — operators and future engineers work from false premises. **Required:** focused corrections pass (not a rewrite): hosting/OCR answers in PRD/DESIGN, correct RULES §10 if it references removed behaviour, close PLAN.md item 1, refresh PROGRESS.md status. Do not invent new requirements. **Tests:** none (docs). **Depends on:** coordinate with C-02 to avoid edit conflicts. **Blocker:** none. **Next action:** §16 rank 19. **Owner:** Engineering.

## C-14 — Explainer "human checkpoint" is auto-confirmed immediately
- **Status:** Blocked by founder permission. **Priority:** P3. **Old class:** C → CHANGED.
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — auto-confirm still present (services/invoices.py:325 on work/21pct-p10-code). FR-29 still open.
- **Evidence:** Auto-confirm verified still present on `8dcb9a9`: `services/invoices.py` `_explain` calls `confirm_explanation(exception_id, True)` immediately after `explain_exception`; the code comment is honest ("Confirming the *explanation draft* is not an invoice approval"). The architecture-level claim is the gap. Low risk — explanations don't decide money; the approver is the gate.
- **Files:** `ARCHITECTURE.md` (§11/§7) for option (a); `services/invoices.py`, `agent/explainer.py`, exception UI for option (b). **Risk:** the "human-in-the-loop" claim overstates the control; a wrong/misleading explanation reaches the approver with no human gate. **Required:** founder chooses (a) keep auto-confirm + correct the architecture doc to say explanations are drafts reviewed implicitly by the approver at decision time (XS), or (b) build a real explanation-review step (M, changes the exception workflow). **Tests:** (a) none beyond doc accuracy; (b) integration tests for the pending-explanation state + timeout. **Depends on:** founder design choice. **Blocker:** founder choice (a) vs (b). **Next action:** founder decides. **Owner:** Founder.

## C-15 — Upload size check happens after the full file is buffered
- **Status:** Completed + verified. **Priority:** P3. **Old class:** C (unchanged).
- **Update (Final 24%):** 8eb55c7: Content-Length pre-check + capped reader before buffering; tests green on the combined tree.
- **Evidence:** Verified still buffered on `8dcb9a9`: `api/invoices.py` upload route still does `content = file.file.read()` before any size check; the service-side check is still `len(content) > MAX_UPLOAD_BYTES` (10 MB, `services/invoices.py:565`). The 10 MB cap itself works (E2E oversize test passes); the ORDERING is the gap. P1 lists it as R2 (NOT fixed). Rate limiting (10/min/user) bounds the abuse window.
- **Files:** `api/invoices.py`, `services/invoices.py`, tests. **Risk:** bounded but real — a flood of 10 MB uploads can consume worker memory; the check is correct but late. **Required:** pre-check `Content-Length` (when present) in the route before reading, and/or stream with a capped reader that aborts past 10 MB + small tolerance; keep the service-side check as defence in depth. **Tests:** unit/integration test for the pre-check path; existing oversize test still passes. **Depends on:** none. **Blocker:** none. **Next action:** §16 rank 8. **Owner:** Engineering.

## C-16 — Audit-payload completeness (decision-time total/currency) — implementation half
- **Status:** Completed + verified. **Priority:** P2. **Old class:** C (unchanged).
- **Update (Final 24%):** c798ce2 (with B-08): decision/posting-time figures in audit payloads; 3 tests green on the combined tree.
- **Evidence:** Same as B-08: payload on `8dcb9a9` is `{decision, reason, invoice_id, approval_id}` only (`services/exceptions.py:271-283`).
- **Files:** `services/exceptions.py`, `services/erp_posting.py`, `tests/integration/test_decision_guards.py`, `DATABASE.md` §4. **Risk:** as B-08. **Required:** as B-08. **Tests:** as B-08. **Depends on:** none. **Blocker:** none (merge approval only, D-07). **Next action:** §16 rank 4 (with B-08). **Owner:** Engineering.

## C-17 — `docker-smoke` trigger extension (web-only releases)
- **Status:** Completed + verified (partial). **Priority:** P2. **Old class:** C → CHANGED.
- **Update (Final 24%):** Same as B-07: draft trigger on Candidate B (paths dropped, `workflow_dispatch`, `render-blueprint` job). No CI run yet.
- **Update (Final 21% — P10):** same as B-07: trigger facts verified by Phase 8; the CI-run proof is still missing (needs merge + post-merge CI).
- **Update (Preflight §15):** §10 CI gate is procedure-only (see B-07). Status unchanged.
- **Update (FR-40 GAPS — initial pass):** re-verified on `60e6e4e` — same as B-07: trigger fixed, CI-run proof still missing. No status change.
- **Update (FR-40 GAPS2 — Milestone 2):** trigger re-verified on `533d318` (same file as B-07). Still no CI run proving it. No status change.
- **Update (Post-release completion, 2026-11-24):** **CLOSED.** Same evidence as B-07 (option (a) every-push trigger): dispatch run 45421289228 success + push run 45405214365 success, both headSha `f6487d4`, both jobs green in each. Meets the criterion exactly ("option (a) ... implemented + proven by a CI run").
- **Evidence:** On `8dcb9a9`, `.github/workflows/docker-smoke.yml` gained 5 trigger paths (migrations, `db-migrate.sh`, `db-create-app-role.sql`, `pyproject.toml`, `uv.lock`) with a comment recording what is still NOT covered (`render.yaml`; branch pushes — "push trigger is main only; a branch push runs no workflow at all"). It is NOT option (a) (run on every push to `main` regardless of paths) and NOT option (b) (image-identity check job). The edit is parse-validated only — no CI run exists for it.
- **Files:** `.github/workflows/docker-smoke.yml`, release-package template. **Risk:** as B-07. **Required:** implement option (a) (simpler, stronger; ~2 min/run) or (b) (lightweight tree-hash job); record the choice in the release-package template. **Tests:** a web-only test push/merge proving the job runs (or a `workflow_dispatch` dry run) + CI green. **Depends on:** none. **Blocker:** none. **Next action:** §16 with B-07. **Owner:** Engineering.

# Register — Class D (blocked by founder approval)

## D-01 — Lift the hosted financial-action hold (G-5)
- **Status:** Blocked by founder permission. **Priority:** P0. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no lift statement exists on any branch.
- **Evidence:** Execution report on `9f695c8` (§"Gates", line 264): "UNCHANGED — Nothing new; G-1 already passed (RC-3). Explicit founder lift statement. Hold stays in force." No lift statement exists on any branch.
- **Files:** none. **Risk:** until lifted, the two pilot users cannot use the hosted demo for real decisions even on synthetic data — the product is demonstrably safe but not usable. **Required:** none by agents. Preparation done (RC-3 verification, read-only smoke procedure, rollback targets). **Tests:** none. **Depends on:** none outstanding (G-1 passed). **Blocker:** founder's explicit "lift the hold" statement after reviewing the RC-3 release outcome. **Next action:** founder decides. **Owner:** Founder.

## D-02 — First hosted backup + restore drill (G-3) — THE BIGGEST SINGLE LEVER
- **Status:** Blocked by founder permission. **Priority:** P0. **Old class:** D (unchanged, major preparation progress).
- **Update (Final 24%):** Local drill re-verified on the final tree (backup-drill exit 0 + restore-drill exit 0, 2026-11-22 ~20:51 PKT, restore 4 s, 21 tables match, storage 312 files/7.7 M, audit chain intact 137 + 0). The hosted half is still blocked — no hosted backup exists.
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no hosted backup executed or authorized in Wave 1; the local drill remains the only evidence.
- **Update (Preflight §15):** §14 re-verified 2026-11-23: local backup + restore drills PASSED again (exit 0, restore 13 s, audit chain intact); pricing re-verified against Supabase's own docs — Pro $25/mo, PITR $100/mo add-on (7-day window), Pro + 7-day PITR $125–130/mo. The hosted gate is still OPEN (no hosted backup, no scratch target, FR-01/FR-04 undecided). Status unchanged.
- **Evidence:** Local restore drill PASSED on the code candidate: `scripts/restore-drill.sh`, scratch DB `ap_invoice_restore_drill`, 2026-11-22 01:52–01:54 PKT, audit chain intact for both tenants (P1 log lines 304–325); P1's rewritten `docs/recovery/` on `8dcb9a9`. Scorecard area 9 on `9f695c8`: 25 → 35, capped hard: "hosted backup still NOT implemented; the binary gate is still unmet, so effective real-data readiness stays 0". RPO/RTO still PROVISIONAL (24 h / 48 h, set 2026-11-19). No backup, export, restore, drill, or scratch project has been executed on hosted (founder deferral 2026-11-16, still in force).
- **Files:** none until authorized (execution is a hosted action, not a code change). **Risk:** with no backup at all, RPO today is everything since seeding (unbounded) and RTO is undefined. One Supabase incident, one bad migration, one deletion destroys the pilot's financial record with no recovery path. No real customer can be onboarded. **Required:** founder authorizes the first backup + restore drill; sets RPO/RTO targets (or confirms provisional 24 h / 48 h); authorizes the scratch target (D-16). Do NOT execute without authorization; do NOT follow the stale "reset the database password first" line in `docs/first-backup-guide-2026-11-16.md` (would break the live API's DATABASE_URL). **Tests:** the 20 restore-verification checks (scratch target only); first real drill replaces provisional RTO with a measured time. **Depends on:** D-16 (scratch slot), D-05-adjacent (retention rule), C-03/#9 (spec on `main` before execution — now P1's rewrite on the code candidate instead). **Blocker:** founder authorization + RPO/RTO decision + scratch target. **Next action:** founder decides. **Owner:** Founder.

## D-03 — Currency policy + credit-note / zero-negative workflow (C-1, C-2)
- **Status:** Blocked by founder permission. **Priority:** P0. **Old class:** D (unchanged, preparation complete).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no policy decided; the options paper stands.
- **Evidence:** The options paper now EXISTS on the code candidate: `docs/project/FINANCIAL_POLICY_OPTIONS.md` (249 lines, 16 sections) — §1 unsupported currencies, §2 conversion options, §3 credit notes (PROPOSAL: option (a), credit note as its own type linked to the original, exemption scoped to the credit-note type only, SoD still applies), §4 debit notes deferred, §15 disputed/voided invoices, §16 exception reopenings, §21 OPEN-1 DECIDED. No policy is decided; no exchange rate is invented anywhere (correct); interim founder decisions 2026-11-18 16:48 PKT still govern (admin is escalation/review for foreign currency but cannot finalize; zero/negative fail closed for all roles).
- **Files:** `docs/project/FINANCIAL_POLICY_OPTIONS.md` (draft only). **Risk:** every non-PKR invoice and every zero/negative invoice fails closed for approval including admin: INV-2026-207 (USD 342,694.42) can never be decided, and the legitimate hosted credit note CN-2026-001 (PKR −201,231.30) has no approval path. A paying customer with USD suppliers or credit notes cannot use the product. **Required:** founder specifies the currency policy and the credit-note workflow (from the options paper). **Tests:** none until a policy is chosen; then decision-guard tests mirroring the 20 F1 tests for the new paths. **Depends on:** E-01 (which currencies customers actually use). **Blocker:** founder policy decision. **Next action:** founder decides (the paper is ready to choose from). **Owner:** Founder.

## D-04 — Price (C-3)
- **Status:** Blocked by founder permission. **Priority:** P1. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no price set.
- **Evidence:** No price exists anywhere. `docs/commercial/PRICING_MODELS_COMPARED.md` on the docs candidate compares models; it does not set a price. Pricing discovery framework ready on PR #7 ("never name a price first"). Economics work shows the product loses money at every interview test point including PKR 10,000 — no price approved.
- **Files:** none until decided. **Risk:** no price → no paid pilot, no revenue, no "first paying customer". **Required:** none further — do not invent a price. **Tests:** none. **Depends on:** E-01 (willingness-to-pay evidence). **Blocker:** founder sets the price. **Next action:** founder decides. **Owner:** Founder.

## D-05 — Pilot terms: DPA / privacy / retention / deletion (C-4)
- **Status:** Blocked by founder permission. **Priority:** P0. **Old class:** D (unchanged, preparation complete).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — drafts still unreviewed, no approval.
- **Evidence:** Drafts now EXIST on the docs candidate (`docs/compliance/`, 18 files): `DATA_PROCESSING_AGREEMENT_STARTER.md` ("DRAFT STARTER — NOT an agreement. NOT signed with anyone. NOT in force… must be rewritten by an appropriately qualified professional"), `PRIVACY_POLICY_DRAFT.md`, `RETENTION_POLICY_PROPOSAL.md` ("DRAFT PROPOSAL — NOT an approved policy. NOT in force… founder decision required"), `DATA_DELETION_PROCEDURE_PROPOSAL.md`, `TERMS_OF_SERVICE_ISSUES.md`, `CUSTOMER_DATA_HANDLING_POLICY.md`. All flagged: no legal review. The procurement/security questionnaire (33 Qs) still answers honestly NO / NOT VERIFIED for DPA, SLA, hosted backup, restore verification, pen test.
- **Files:** `docs/compliance/` (drafts only). **Risk:** without a DPA and a retention/deletion rule, no company can legally hand over real invoices — the pilot cannot start regardless of software readiness. **Required:** founder approves pilot terms (and whether counsel is engaged); drafts must be professionally reviewed before customer use. Do not present a draft as agreed terms. **Tests:** none. **Depends on:** possibly external legal counsel; D-02 (retention interacts with backup retention). **Blocker:** founder approval (+ counsel if wanted). **Next action:** founder decides. **Owner:** Founder.

## D-06 — Final disposition of INV-2026-207
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — INV-2026-207 still open and undecided.
- **Evidence:** Execution report on `9f695c8` (line 269): "UNCHANGED — Nothing (P2's demo doc uses it as the fail-closed showcase; that is not a disposition)." Still open and undecided since 2026-11-15 (USD 342,694.42, `CURRENCY_MISMATCH`). The live probe question is closed (G-2 resolved — do not re-ask the probe); the DISPOSITION was never decided. OPEN-1 narrows the options: correction is now impossible, so the choice is decide-under-D-03-policy / close-as-won't-fix with a recorded reason / leave-open-as-permanent-guard-test-artifact.
- **Files:** none. **Risk:** an undecided exception sits open on the hosted pilot forever; every future audit of "open exceptions" must explain it. **Required:** none by agents (a one-paragraph disposition options note already exists in the execution report). **Tests:** none. **Depends on:** D-03 (a currency policy would likely decide it). **Blocker:** founder disposition decision (or explicit deferral to D-03). **Next action:** founder decides. **Owner:** Founder.

## D-07 — Merge + deployment approvals for every unmerged branch (M-5)
- **Status:** Completed + verified. **Priority:** P1. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — the same 8 PRs are open (live gh check). The unmerged set GREW: Wave 1 branches (P5/P6/P7/P8) and the P10 code + docs branches now also await the merge order; nothing merged by P10.
- **Update (Preflight §15):** re-checked live 2026-11-23 (`gh pr list`): the same 8 open drafts (#3, #6, #7, #8, #9, #10, #11, #14) — unchanged. The unmerged set grew AGAIN: Gate A/B/C + §10/§11/§12/§14/§17 preflight branches now also await integration (the canonical tree is being built by a separate integration worker; this register will be re-based onto it in Wave 4). Status unchanged.
- **Update (Post-release completion, 2026-11-24):** **CLOSED.** All eight draft PRs resolved (same evidence as C-03): #3, #8, #14 MERGED during the release (2026-11-24 13:01:44Z); #9 CLOSED unmerged during the release (13:01:46Z) with the superseded reason recorded on the PR (per 21bdfc3; `docs/project/C03_PR9_COVERAGE_CHECK.md` on main @ `f6487d4`); #6, #7, #10, #11 CLOSED as superseded 2026-11-24 ~16:46 UTC with per-file verification comments (content already in main @ `f6487d4`, newer, except #7's 12-file kit, preserved with corrections in `docs/commercial/` on branch `work/final-decision-package` @ `062c03f`). Open PRs: none (`gh pr list` empty). Per-SHA approvals given and executed in the release (FR-02 merge `949a5ba`, FR-03 docs `65c6a50`); the criterion's named SHA (`60e6e4e`) predates the release — the substance is met. Founder authorization for the close-as-superseded route: 2026-11-24 ~21:38 PKT.
- **Evidence:** Live `gh pr list` 2026-11-22: 8 open draft PRs (#3, #6, #7, #8, #9, #10, #11, #14) — unchanged. Plus the two 27% candidates (`rc/27pct-code-candidate-a` @ `8dcb9a9`, `rc/27pct-docs-candidate` @ `0b51182`) and the docs branch itself, all unmerged; plus un-PR'd `chore/session-expiry-test`. The merge order that worked (RC-2, RC-3): security first, then reliability, then web/CI, then docs — with mandatory post-merge CI on the exact final `main` commit and a tree-equality check before any deploy.
- **Files:** none until approved. **Risk:** finished work (OCR recall 1.0, docs overhaul, backup spec, commercial kit, ERP design, ops review, this report, P0/P1/P2 fixes) sits on branches while `main` and production run older code/docs. **Required:** per-PR release packages in the RC-3 pattern (candidate head + tree hash + CI run IDs + verification evidence + rollback targets), one PR at a time. **Tests:** post-merge CI per package. **Depends on:** class C items merge-ready. **Blocker:** founder approves each merge/deploy naming the exact commit (never a bundled approval). **Next action:** founder approves, one at a time. **Owner:** Founder (approvals); Coordinator (packages).

## D-08 — Branch protection / blocking required checks (docker-smoke as a required check)
- **Status:** No longer necessary for the first paying customer. **Priority:** P2. **Old class:** D → CHANGED (see change table).
- **Evidence:** Unavailable on a free private repo (GitHub returns 403 for branch protection settings). Founder DECLINED a GitHub upgrade in the 2026-11-21 release approval. The procedural substitute (every release package must cite its run ID or image-identity evidence) is in force and worked for RC-2/RC-3.
- **Files:** none. **Risk:** none accepted beyond the procedural control. **Required:** none — the decision is made (declined). Revisit only if the founder re-opens it (public repo vs Pro upgrade). **Tests:** none. **Depends on:** a paid GitHub tier or a public repo — both founder decisions with cost/visibility consequences. **Blocker:** none owed. **Next action:** none; do not re-raise unasked. **Owner:** —.

## D-09 — Password-reset flow + MFA verification (scope decision)
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no reset/MFA code.
- **Evidence:** Still absent in code (no `reset_password`/MFA/TOTP code in `apps/api/src` or `apps/web/{lib,app}` on `8dcb9a9` — no diff touching it). Scope context now DOCUMENTED on the docs candidate: `docs/compliance/AUTHENTICATION_MODEL.md` — "MFA / SSO: None… Known gap. Do not claim otherwise to a customer"; "No JWT revocation, no MFA, no SSO"; "A forgotten password is reset by the founder in the Supabase dashboard". Supabase Auth supports both natively; the work is wiring + UI + email templates.
- **Files (when approved):** `apps/web/app/(app)/` (reset + MFA pages), `lib/auth.tsx`, `lib/supabase.ts`, Supabase Auth config (dashboard, founder-only). **Risk:** a pilot user who forgets a password has no self-service recovery (founder must intervene); accounts approving payments have only password + session-token protection. **Required:** scope note (Supabase-native reset via email link vs custom flow; MFA options via TOTP; email-sender implications; MFA required for approvers/admins or optional). Build only after the scope decision. **Tests:** E2E reset journey; MFA enroll + verify + reject-wrong-code tests. **Depends on:** D-05 (minor email/privacy implications). **Blocker:** founder scope decision. **Next action:** founder decides scope. **Owner:** Founder.

## D-10 — JWT revocation list or SSR HttpOnly cookies (architecture decision)
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** unchanged as an architecture decision — BUT the window narrowed: Phase 6 cut the stub JWT lifetime 8 h → 1 h (work/21pct-p6-security, test RED 28800 s → GREEN 3600 s) and documented the SSR-migration vs revocation-list options (21PCT_P6_SECURITY.md §2). HttpOnly sessions and the revocation list are still NOT implemented; FR-16 still open. The residual auth findings (ap_token not HttpOnly, no revocation, client-side route protection) were re-evaluated by P6: route protection is server-side (no fix needed), token handling is bounded by the 1 h window + per-request membership re-check.
- **Evidence:** Still documented, not implemented. P0's audit (`docs/security/AUDIT_27PCT.md` on `8dcb9a9`) carries it as FD-P0-2 (HttpOnly SSR migration) and FD-P0-3 (nonce-based CSP — feasibility assessed, NOT implemented; spike steps recorded). The interim F2 hardening (A-03) is the accepted mitigation; an issued access JWT stays valid until expiry (Supabase default 1 h; stub 8 h) after sign-out, and session cookies are JS-readable.
- **Files (when approved):** `api/deps.py` (+ revocation table + migration) for the list; `apps/web/` (middleware, `lib/supabase.ts`, `lib/auth.tsx`) for SSR. **Risk:** a stolen token is usable for up to an hour with no kill switch. **Required:** architecture options note (revocation list vs SSR migration vs accept-the-risk with the 1 h window documented). Build only after the decision. **Tests:** revocation test (sign out → old token 401s); SSR test (no token in `document.cookie`; sign-out clears HttpOnly cookie). **Depends on:** none technical. **Blocker:** founder architecture decision. **Next action:** founder decides. **Owner:** Founder.

## D-11 — Monitoring-schedule remedy
- **Status:** Blocked by founder permission. **Priority:** P1. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — neither remedy applied; the B-05 log now has window rows (see B-05) so the remedy's effect can be judged when it is applied.
- **Evidence:** Neither remedy applied. `monitoring.yml` unchanged on both candidates (no diff); no re-save PR exists; the Actions toggle is the founder's own step. `MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` on the docs candidate documents the limitations and the manual-dispatch fallback. No 1-week adherence log exists (B-05).
- **Files:** `.github/workflows/monitoring.yml` (re-save only). **Risk:** as B-05 — "monitored" is overstated until the schedule is reliable or the fallback is formalized. **Required:** choose the remedy (PR re-save or Actions toggle) and apply/approve it. A re-save PR can be prepared (no content change — re-saving re-registers the schedule). **Tests:** post-remedy observation window (next 6–12 scheduled slots). **Depends on:** B-05 (1-week log to judge whether the remedy worked). **Blocker:** founder chooses + applies/approves the remedy. **Next action:** founder decides. **Owner:** Founder.

## D-12 — GitHub 2FA before 2026-12-08 (C-8)
- **Status:** Blocked by founder permission. **Priority:** P1. **Old class:** D (unchanged, preparation done).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — founder-side, deadline 2026-12-08 (15 days from 2026-11-23).
- **Evidence:** Not done (founder-side item, deadline 2026-12-08). Preparation now exists: `docs/operations/GITHUB_2FA_CHECKLIST.md` on the docs candidate (76 lines). Agents cannot do it (founder's account, founder's device). Status not re-checked (founder-side, not probed).
- **Files:** none. **Risk:** a compromised GitHub account is a compromised repo, CI, and deployment pipeline. **Required:** none by agents. **Tests:** none. **Depends on:** founder's device/time. **Blocker:** founder enables 2FA before 2026-12-08. **Next action:** founder acts. **Owner:** Founder.

## D-13 — Fate of the old failed Render service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`)
- **Status:** Blocked by founder permission. **Priority:** P3. **Old class:** D (unchanged, preparation done).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no founder decision; render.yaml still names the old service on the deliverables branch (fixed on the combined tree, C-12).
- **Evidence:** Service still exists (failed, not running) — not re-checked live by this workstream. Preparation now exists: `docs/operations/OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md` on the docs candidate (83 lines). `render.yaml` still carries its name (C-12).
- **Files:** none (hosted only). **Risk:** a stale failed service invites misdirected redeploys and confuses every future operator. **Required:** none by agents (Render dashboard, founder-only). **Tests:** verify the production deploy is unchanged afterwards. **Depends on:** none. **Blocker:** founder decides delete or keep. **Next action:** founder decides. **Owner:** Founder.

## D-14 — Confirm Netlify / Render / Supabase notification settings (C-7)
- **Status:** Blocked by founder permission. **Priority:** P2. **Old class:** D (unchanged, preparation done).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — notification settings still unconfirmed.
- **Evidence:** Unconfirmed (founder's accounts; agents cannot change notification settings on his accounts). Preparation now exists: `docs/operations/NOTIFICATION_SETTINGS.md` on the docs candidate (88 lines — a checklist of exactly which settings to confirm on each dashboard). Only GitHub's failure mail is verified.
- **Files:** none (hosted settings). **Risk:** a failed deploy, a down database, or a free-tier limit breach can go unnoticed until a user reports it — the monitoring workflow only probes `/health` + login, not platform events. **Required:** founder confirms the three platforms' settings using the checklist (deploy notifications, error alerts, usage alerts, recipient address). **Tests:** a test deploy-failure or usage-threshold alert observed end-to-end (optional; at minimum the settings read-back). **Depends on:** founder's accounts. **Blocker:** founder confirms the settings. **Next action:** founder acts (minutes, with the checklist). **Owner:** Founder.

## D-15 — Hosted session-expiry verification needs the founder's hands (G-4 execution)
- **Status:** Blocked by founder permission. **Priority:** P0. **Old class:** D (unchanged).
- **Update (Final 21% — P10):** prep DONE in P10: the step-by-step hosted check script is written (docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md) — steps verified against the code (ap_token mirrors the JWT access token; GET /api/v1/invoices exists; /invoices and / routes exist). Execution still founder-blocked (FR-19); B-02 and B-11 ride in the same session.
- **Evidence:** Blocked on the founder's hands. Local regression tests exist (C-04); the hosted check has no authorized method yet. **The step-by-step hosted check script was NOT written** by any 27% stream: no session-expiry check script exists on either candidate (`docs/operations/` on `0b51182` has `HEALTH_CHECK_RUNBOOK.md`, `RELEASE_CHECKLIST.md`, `ROLLBACK_CHECKLIST.md`, `GITHUB_2FA_CHECKLIST.md` — a different check). B-02 and B-11 can ride in the same session.
- **Files:** new doc under `docs/operations/` (check script only — XS, locally implementable as prep). **Risk:** as B-01. **Required:** (1) write the script (sign in → record token expiry → wait/force expiry → probe protected route + API → record results); (2) founder performs or authorizes the check. **Tests:** the recorded check itself. **Depends on:** C-04 (merge the regression tests first). **Blocker:** founder performs/authorizes the check. **Next action:** §16 writes the script as prep (see "Locally implementable prep items"); founder performs/authorizes. **Owner:** Engineering (script); Founder (execution).

## D-16 — Supabase Pro upgrade ($25/mo) for scratch slot + automatic backups
- **Status:** Blocked by infrastructure or budget. **Priority:** P1. **Old class:** D (unchanged).
- **Evidence:** Not approved; $0 rule forbids any paid tier until the first paying customer unless the founder explicitly approves. The org holds 2 projects (CaseThread + pilot) against the 2-project free allowance — no free slot exists (E-06). Manual `pg_dump`-based backup does not need Pro — but the scratch *target* does need a project slot.
- **Files:** none. **Risk:** without Pro (or another slot), the restore drill has nowhere to run and automatic backups don't exist — D-02 stays blocked. **Required:** cost/options note (Pro $25/mo vs manual backup + local-Postgres scratch restore — a local restore proves the dump, not the hosted restore path, say so honestly — vs pausing another project, not recommended). The local-drill half of that alternative is now DONE (D-02), which strengthens the manual-backup option's evidence without changing the hosted gap. **Tests:** none. **Depends on:** D-02 (the drill it unblocks). **Blocker:** founder cost decision ($25/mo Pro, or direct the manual-backup + local-scratch alternative with its honest limitation recorded). **Next action:** founder decides. **Owner:** Founder.

# Register — Class E (blocked by real customer input or a third-party service)

## E-01 — Customer discovery interviews (10 + 5) — founder leads
- **Status:** Blocked by external customer evidence. **Priority:** P1. **Old class:** E (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — tracker still EMPTY (verified on df333b8: docs/commercial/EVIDENCE_TRACKER.md:5).
- **Update (Preflight §15):** re-confirmed 2026-11-23 by §17 (`work/preflight-customer` @ `adeaaf0`): every real-response table in the tracker read — still no rows; counts all zero; interview calendar added with all 15 slots EMPTY; 6–8-week pilot recommended (founder decides). Status unchanged.
- **Evidence:** Still ZERO: `docs/commercial/EVIDENCE_TRACKER.md` on the docs candidate states "This tracker is EMPTY — and it must stay empty until real evidence exists. No interviews have been conducted, no customers have been contacted, no commitments, prices, or willingness-to-pay findings exist. Do not invent any." The kit is complete (interview guides, FEEDBACK_TEMPLATE, qualification checklist, ROI template with clearly-labelled invented numbers — never to be quoted).
- **Files:** `docs/validation/` tracker (only when real findings exist). **Risk:** every commercial claim remains a labelled hypothesis (H-1–H-13). Without interviews there is no evidence for who buys, at what price, for which ERP, or whether the 0.5 PRICE_ABOVE_PO recall even matters to buyers. **Required:** none further by agents — no agent-sent outreach, no invented interviews/feedback/demand. **Tests:** none. **Depends on:** founder's time and network (he leads personally). **Blocker:** founder conducts the interviews; prospects must agree to talk. **Next action:** founder acts. **Owner:** Founder + prospects.

## E-02 — First paying customer / first qualified paid pilot
- **Status:** Blocked by external customer evidence. **Priority:** P1 (the program's goal). **Old class:** E (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no customer, no pilot.
- **Evidence:** Not started. Blocked by D-02 (backup gate), D-04 (price), D-05 (terms), E-01 (evidence), D-01 (hold lift for the demo path) — ALL still blocked. Pilot scope doc exists (PR #7: Required vs Deferrable).
- **Files:** none until a customer exists. **Risk:** this is the outcome the 24% is measured against; until it exists, the path-to-first-customer figure is arithmetic, not progress. **Required:** none by agents — no customer contact, no real invoices, no real ERP, no charges without separate authorization. **Tests:** pilot acceptance criteria (from the scope doc) verified at pilot end. **Depends on:** D-01, D-02, D-04, D-05, E-01 — all of them. **Blocker:** founder signs the first pilot; the customer must exist and agree. **Next action:** founder acts (after the blockers clear). **Owner:** Founder + first customer.

## E-03 — First target ERP chosen from interview evidence (C-6)
- **Status:** Blocked by external customer evidence. **Priority:** P1. **Old class:** E (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no ERP chosen.
- **Evidence:** No vendor assumed, none chosen. The design + first-provider selection criteria exist on the code candidate (`docs/erp/INTEGRATION_DESIGN.md`, P1 version); the mock adapter is the only implementation. Provider idempotency support is a *disqualifier* per the design.
- **Files:** none until chosen. **Risk:** building any real ERP adapter before this choice risks building the wrong one (SAP vs Oracle vs Odoo vs QuickBooks vs Xero vs Dynamics differ in idempotency, auth, and draft APIs). **Required:** none further — the selection criteria are written. **Tests:** none. **Depends on:** E-01 (which ERP prospects run). **Blocker:** founder chooses from interview evidence. **Next action:** founder decides (after E-01). **Owner:** Founder.

## E-04 — Real ERP provider integration (any vendor)
- **Status:** Blocked by external customer evidence. **Priority:** P1. **Old class:** E (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — mock only; no real provider.
- **Evidence:** Not started, correctly. The mock adapter is contract-tested (A-06); the vendor-neutral design is written (C-03/#11); the retry/timeout/failure design is C-07 (mock-side done). NEW precision from the code candidate: `docs/erp/ADAPTER_CONTRACT.md` states `get_draft_status`, `health_check` NOT implemented and `void_draft` NOT implemented (optional per provider) — all three are required of any real adapter before it may retry an unknown outcome / be operated.
- **Files (when approved):** `integrations/<provider>.py`, `services/erp_posting.py` (provider selection), `config.py` (`erp_adapter` becomes live), tests, `docs/erp/`. **Risk:** until this exists, posting is mock-only — approvals produce a mock draft_id, not a real ERP draft. No customer gets end-to-end value. **Required:** none until E-03. Then: provider sandbox access, adapter behind the existing interface, contract tests against the sandbox, reconciliation procedure. **Tests:** sandbox contract tests (replay, mismatch, timeout, reconcile); no real-customer data in tests. **Depends on:** E-03; the provider's sandbox/API availability and its idempotency support; C-07; D-07. **Blocker:** founder chooses the provider (E-03); the provider must offer sandbox access + idempotency support. **Next action:** founder decides (after E-01/E-03). **Owner:** Founder + provider.

## E-05 — Hosted OCR enablement (deployment decision + Render memory ceiling)
- **Status:** Blocked by infrastructure or budget. **Priority:** P2. **Old class:** E (unchanged — but see the evidence correction below).
- **Update (Final 24%):** EVIDENCE CORRECTED (C11E): Tesseract ~139–150 MB max RSS — FITS the 512 MB Render free tier (the old 686 MB figure was RapidOCR's memory misattributed); RapidOCR ~652 MB floor does NOT fit. Hosted OCR still disabled; the founder deployment decision is still owed (FR-26 updated with the corrected figures).
- **Update (Final 21% — P10):** unchanged as a decision — BUT the corrected figure is now recorded on the combined tree: Tesseract ~139–150 MB max RSS (docs/ocr/OCR_DEPLOYMENT_PLAN.md, OCR_EVAL_24PCT.md on df333b8), so the FR-26 options are decided with correct numbers.
- **Evidence:** Disabled on hosted by design. P2 measured both engines (`docs/ocr/OCR_EVAL_27PCT.md` on `8dcb9a9`): RapidOCR max RSS **~766 MB** (ONNX Runtime model load dominates; mean latency 18.7 s); Tesseract max RSS **~150 MB** (~139 MB in the cross-engine read: "RapidOCR ~5× the memory of Tesseract (~680 MB vs ~139 MB)"), mean latency 31.3 s (300 s timeout included; 2–6 s on clean renders when the VM is quiet, collapsing under CPU contention). **EVIDENCE CORRECTION vs the old matrix:** the matrix said "Tesseract is lighter (686 MB measured) but still over 512 MB". P2's measurement puts Tesseract at ~139–150 MB — which would FIT the 512 MB Render free tier. The 686 MB figure appears to have been RapidOCR's memory misattributed to Tesseract. This workstream could NOT re-verify the measurement (per-case report files are gitignored, local-only) — see "Could not verify" and Discrepancies. Both engines fail closed on `poor_scan` and `skew`; neither is usable as-is on 100-DPI blurred scans or skewed pages without a deskew/upscale pre-pass.
- **Files (when approved):** `render.yaml`/deploy config, `config.py` (`OCR_ENGINE`), `docs/operations/`. **Risk:** hosted extraction is text-layer only today; a scanned invoice uploaded to the pilot extracts nothing (or fails) — the demo cannot show its OCR quality to a prospect with paper scans. **Required:** founder picks a deployment option, now with corrected numbers: (a) accept text-layer-only hosted + local OCR for scans; (b) a separate OCR worker/container on a free host; (c) a paid Render tier ($0 rule — founder cost decision); (d) an OCR API (paid, not needed — local engines suffice). A Tesseract-on-free-tier option should be re-examined with the ~150 MB figure before any paid option is chosen. No implementation until the founder picks. **Tests:** hosted OCR smoke (one scanned synthetic invoice, recall spot-check) after enablement. **Depends on:** founder deployment decision; the chosen host's memory/CPU; C-01 (the OCR code itself is still unmerged). **Blocker:** founder picks the option (and approves any spend). **Next action:** founder decides, with the corrected Tesseract figure in front of him. **Owner:** Founder.

## E-06 — Supabase free-tier project slot for a scratch restore target
- **Status:** Blocked by infrastructure or budget. **Priority:** P1. **Old class:** E (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no free slot, no Pro decision.
- **Evidence:** The org holds 2 projects (CaseThread + pilot) against the 2-project free allowance — no free slot exists (Phase 8 gap G-03). Third-party platform limit, not a code gap. The local drill (D-02) proves the dump/restore procedure locally; it does not create a hosted slot.
- **Files:** none. **Risk:** as D-16 — the hosted drill has nowhere to run. **Required:** the options note under D-16. No action available to agents (no scratch project may be created without authorization). **Tests:** none. **Depends on:** D-16 (Pro decision) or a slot freed by another decision (not recommended, not the agent's to make). **Blocker:** founder approves Pro ($25/mo) or directs an alternative. **Next action:** founder decides (with D-16). **Owner:** Founder / Supabase.

## E-07 — GitHub Actions schedule reliability (third-party best-effort)
- **Status:** Blocked by infrastructure or budget. **Priority:** P2. **Old class:** E (unchanged).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — GitHub best-effort confirmed again by the B-05 window rows (a slot missed, one 86 min late).
- **Evidence:** Best-effort confirmed by observation (misses + multi-hour lateness; see B-05). Mitigations that exist: manual dispatch fallback; failure mail; the D-11 remedy (re-save/toggle) which sometimes re-registers the schedule. No code change can fix GitHub's scheduler.
- **Files:** none. **Risk:** as B-05. **Required:** none — this is a platform property. If schedule reliability ever becomes a hard requirement, the alternative is an external cron (another service) triggering `workflow_dispatch` — itself a third-party dependency and a founder decision. **Tests:** B-05 adherence log. **Depends on:** GitHub (platform); D-11 (remedy attempt). **Blocker:** none actionable — accept best-effort + manual fallback, or founder directs an external-cron alternative. **Next action:** none (B-05/D-11 own the follow-ups). **Owner:** —.

## E-08 — Validation on real invoices (matching/OCR quality beyond synthetic fixtures)
- **Status:** Blocked by external customer evidence. **Priority:** P2. **Old class:** E (unchanged).
- **Update (Final 21% — P10):** prep DONE in P10: the real-data validation protocol is drafted (docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md — first 20 real invoices, approver-labelled, counts + reason codes only, stop rules incl. FAA > 0 halts processing). Execution waits for the pilot + FR-27.
- **Update (FR-40 GAPS2 — Milestone 2):** DISCREPANCY (D-GAPS2-3): the protocol file does NOT exist on this tree (`docs/evaluation/` holds only OCR eval reports); it exists on `work/fr40-gaps` — a docs-line carriage gap (same pattern as the scorecard, the C03 check, and the decision register). Execution still waits for the pilot + FR-27. No status change.
- **Evidence:** Unmeasured and unmeasurable without real data — correctly so (synthetic-only rule; no real customer data until D-02 + D-05 + E-02). Every quality number (recall 1.0, field F1 1.0, line accuracy 0.9709) is measured on synthetic fixtures. Clean-wrongly-flagged 0.3462 already hints at the review burden on messier input. **No real-data eval protocol was drafted** by any 27% stream (the only mention is this matrix's own predecessor).
- **Files:** new doc under `docs/evaluation/` (protocol draft only — locally implementable prep, S). **Risk:** real invoices will be messier; the first real customer is the first real test. **Required:** draft the protocol now (consent, anonymization, labelled spot-check set, recall/FAA measurement on the pilot's first N invoices); execute only at pilot time. **Tests:** the protocol itself, executed at pilot time. **Depends on:** E-02 (a pilot customer with real invoices + consent). **Blocker:** a pilot customer must supply real invoices with consent. **Next action:** §16 drafts the protocol as prep (see "Locally implementable prep items"); execution waits for the pilot. **Owner:** Engineering (protocol); First pilot customer (data + consent).

# Register — Class F (not necessary for the first paying customer)

## F-01 — `/health` unauthenticated + discloses internals
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** Unauthenticated by design (`main.py` `/health`, unchanged on `8dcb9a9`); returns only `llm_provider: none`, `erp_adapter: mock`, `db: up/down`, schema heuristic — no secrets, PII, or tenant data. Must stay unauthenticated for Render's health check and the monitoring probe.
- **Justification:** the disclosed values are already public knowledge (the demo's own docs say LLM none + mock ERP); restricting it would break the platform health check and the monitor. Revisit only if `/health` ever carries anything sensitive (it must not — B-04 changes the *accuracy* of the schema field, not its sensitivity). **Next action:** none. **Owner:** —.

## F-02 — `netlify.toml` ignore rule (deferred future improvement)
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** No `ignore` key in `apps/web/netlify.toml` on `8dcb9a9` (grep: zero hits). `[skip netlify]` already prevents *publishing*; previews are not published and cost fractions of a credit.
- **Justification:** the cost is negligible and the risk of a wrong rule silently skipping a real app change outweighs it. The correct fix (if ever) needs a path-based rule tested against a real app change — not worth it before the first customer. **Next action:** none. **Owner:** —.

## F-03 — PaddleOCR support on this VM
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** P2's eval re-confirms two validated engines (RapidOCR default, recall 1.0 on the RW set; Tesseract alternative, recall 1.0, lines 206/206 on the earlier set). PaddleOCR's runtime is still broken on this VM (`NotImplementedError … onednn … PIR`); the failure probe `probe_paddleocr` fails safe ("OCR engine 'paddleocr' is configured but the paddleocr package is not installed"). The `paddleocr` engine value is retained in `extraction/ocr.py` for environments where PaddlePaddle works.
- **Justification:** the requirement is "OCR that works", not "PaddleOCR specifically"; it is satisfied twice over. Revisit only if a deployment target supports PaddlePaddle and neither validated engine works there. **Next action:** none. **Owner:** —.

## F-04 — Multi-engine OCR fallback
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** No fallback implemented on `8dcb9a9` (no diff). The zero-lines trigger fires on **zero** RW cases (98-case set); P2's eval (34 cases × 2 engines) also shows 0 false auto-approvals with failures surfacing as exceptions, not silent approvals.
- **Justification:** a fallback adds code paths, config, and failure modes for a case that never occurs in the measured data. Revisit if E-08 (real invoices) shows zero-line extractions in practice. **Next action:** none. **Owner:** —.

## F-05 — Real-LLM explanation ladder (beyond template-only)
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** ADR-0003 status is "Accepted as design, **not implemented**" (on PR #6 / docs candidate). `LLM_PROVIDER=none` is the live setting; template explanations are deterministic, auditable, and free.
- **Justification:** the product's value is deterministic matching + human approval, not eloquent explanations. Real LLM explanations would add cost, PII exposure (client documents to a free-tier LLM — forbidden by AGENTS.md without approval), latency, and non-determinism. Revisit after the first paying customer, with a paid LLM, explicit PII handling, and a founder decision. **Next action:** none. **Owner:** —.

## F-06 — Full 39-test E2E in CI
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** `ci.yml` unchanged on both candidates; CI still runs the 9-spec smoke only. The full suite (now 46 specs on the code candidate) still runs manually per release (B-06).
- **Justification:** none if the manual release gate (B-06) is enforced — the full suite runs before every production publish, just not on every PR. CI cost would rise ~10× per PR run (~27 min locally); November usage (705/2,000 min) has headroom, but the spend is unjustified before the first customer. Revisit when PR volume or regression history justifies it. **Next action:** none (B-06 owns the manual gate). **Owner:** —.

## F-07 — Higher coverage thresholds / 100% coverage
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** No gate exists at any level (B-09/C-09). The measured baseline is API 89% / web ~80% (B-09).
- **Justification:** coverage is not a security claim; the decision guards, posting re-check, and audit chain are pinned by assertion, not by percentage. The right gate is the baseline floor (C-09), not a higher number; chasing 100% would force tests of entry points (`mcp __main__` 0%, 3 stmts), configs, and layouts with no safety value. **Next action:** none (C-09 owns the baseline floor). **Owner:** —.

## F-08 — FBR transmission, payment execution, auto-posting
- **Status:** No longer necessary for the first paying customer (out of scope — boundary, not a gap). **Old class:** F (unchanged).
- **Evidence:** Explicitly forbidden in repo AGENTS.md. No code exists for any of them on `8dcb9a9`.
- **Justification:** building any of these would change the product from "AI reads, deterministic code decides, humans approve" into a money-movement system with regulatory, liability, and security consequences far beyond the first customer. The product posts *drafts* to a mock ERP for human-controlled onward processing; it never moves money. **Next action:** none — would need a new product decision, not a gap closure. **Owner:** —.

## F-09 — Second vector store, queue, or ORM
- **Status:** No longer necessary for the first paying customer (out of scope — boundary, not a gap). **Old class:** F (unchanged).
- **Evidence:** Explicitly forbidden in repo AGENTS.md. No code uses the `jobs` table (ADR-006 dropped for lack of evidence); matching is deterministic SQL; the system works with `LLM_PROVIDER=none`.
- **Justification:** new dependencies, new failure modes, new cost — for no requirement. Revisit only if a concrete requirement (e.g. semantic search over contracts) is validated with a customer. **Next action:** none. **Owner:** —.

## F-10 — Public repo / GitHub Pro for branch protection
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** Founder already declined the upgrade (2026-11-21) — see D-08. The gates are procedural, not technical, but the procedure worked for RC-2 and RC-3.
- **Justification:** making the repo public has visibility/IP consequences disproportionate to the benefit. Do not re-raise unasked. **Next action:** none. **Owner:** —.

## F-11 — Staging environment
- **Status:** No longer necessary for the first paying customer. **Priority:** P3. **Old class:** F (unchanged).
- **Evidence:** No staging exists on any branch. A staging project would need a third Supabase project (no free slot — E-06) or Pro, plus staging env management.
- **Justification:** the local verification already runs against the real schema with the real restricted role; the hosted smoke is read-only by design. Marginal verification gain over the current local-as-app-role + CI evidence. Revisit when a second customer or a riskier change class justifies it. **Next action:** none. **Owner:** —.

# Register — Class N (new gaps found in this reconciliation)

## N-01 — No genuine-correction workflow for approved invoices (created by OPEN-1 Option A)
- **Status:** Blocked by founder permission. **Priority:** P1.
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — no workflow specified.
- **Evidence:** ADR-0008 (`docs/adr/0008-approved-invoices-terminal.md` on `8dcb9a9`, "Consequences"): "A genuinely wrong approved invoice has **no correction path today**. Correcting one requires a separate un-approve / re-approval workflow, which does not exist yet and must be specified before it is built." The P0/P1 tests pin the refusal (`test_correcting_approved_invoice_is_refused_409_and_state_unchanged`, `test_patch_approved_invoice_refused_409`, `test_rematch_approved_invoice_refused_409`). Posted-invoice corrections are a separate accounting workflow (touches the customer's books; needs customer requirements + founder policy). The disputed/voided states in `FINANCIAL_POLICY_OPTIONS.md` §15 are the natural home for "this approved invoice is wrong" handling — a separate decision, not taken.
- **Files:** new workflow spec + `services/invoices.py`, `services/exceptions.py`, exception UI (when built). **Risk:** a genuinely wrong approved invoice (wrong total, wrong vendor, wrong PO) cannot be fixed inside the product at all — the only paths are posting a wrong draft to the ERP or handling it entirely outside the system with no audit trail. This is the direct cost of Option A, accepted by the founder's ruling; the workflow is the remedy. **Required:** founder specifies the un-approve / re-approval workflow (must: explicitly invalidate the prior approval, not merely flip status; preserve full audit history — original approval, invalidation, fresh approval all readable; require fresh authorization by a human who did not shape the corrected figures, within their limit, under the same F1 fail-closed guards). Then implement + test. **Tests:** un-approve invalidates the approval row explicitly; corrected figures need fresh approval; SoD enforced; audit chain intact; the Option A pins must be updated explicitly and deliberately — never silently weakened. **Depends on:** D-03 (currency/credit-note policy is adjacent); founder workflow specification. **Blocker:** founder specifies the workflow. **Next action:** founder decides (spec first, build after). **Owner:** Founder (spec); Engineering (build).

## N-02 — Code candidate + docs candidate + docs branch are unintegrated (no combined tree verified)
- **Status:** Completed + verified. **Priority:** P0 (blocks any release claim).
- **Update (Final 24%):** Combined tree `work/24pct-final-combined` @ `53c7d3b` (tree `c18a1ff6`): Candidate B `9b80d9f` merged first, then Candidate A `d17a9c7` (6 doc/workflow conflicts, no application code, resolved by hand); full §22 battery green on the combined tree (API 463/2/0, vitest 145/145, E2E 57/57, Docker green, drills exit 0).
- **Evidence:** Three heads, no combined tree: code `8dcb9a9` (P0+P1+P2 + OPEN-1), docs `0b51182` (P3+DOCS), docs branch `9f695c8` (final deliverables + scorecard 76%). The docs branch does NOT contain either candidate's content (diff `23d622d..9f695c8` is `docs/project/` + `docs/testing/` only). The docs candidate's `MASTER_COMPLETION_REPORT.md` DIVERGES from the docs branch's final version (diff `0b51182..9f695c8` on `docs/project/`: 10 files, +2,862/−951, incl. the 33-section execution report + OPEN-1 updates). Overlap risk: both candidates touch `docs/project/` (code candidate: `27PCT_P0/P1/P2_LOG.md`, `RC4_CODE_CANDIDATE.md`, `FINANCIAL_POLICY_OPTIONS.md`; docs candidate: `27PCT_P3/DOCS_LOG.md`, `RC4_DOCS_CANDIDATE.md`, `GAP_MATRIX_27_PERCENT.md`, scorecard, ledger) and `docs/erp/` vs `docs/commercial/` vs `docs/operations/` are split across them — a merge needs a file-by-file conflict check, not an assumption of cleanliness. The 76% scorecard credits work on unmerged branches; `main` is still RC-3.
- **Files:** the merge itself (all three trees). **Risk:** any release claim ("76%", "candidate green") made against one branch does not hold for the others; merging without a combined verification battery could silently drop or conflict content (e.g. the two `docs/recovery/` versions, the two master-report versions). **Required:** merge the three trees into one release candidate (order: code candidate + docs candidate + docs-branch deliverables, resolving `docs/project/` and `docs/recovery/` file-by-file); run the FULL verification battery on the combined tree (API suite, web vitest + tsc/eslint/build, full E2E, Docker build + fail-closed + role check, ruff/mypy, secret scan, pip-audit, eval re-run if C-01 lands first). **Tests:** the full battery, on the combined tree only — no per-branch number transfers. **Depends on:** D-07 (merge approvals); C-01/N-03 and the other §16 fixes should land BEFORE this, or the battery must be re-run after them. **Blocker:** none (integration is local work; the merge approvals are D-07). **Next action:** §16 capstone (rank 21), after all fixes land. **Owner:** Coordinator + Engineering.

## N-03 — R1 decision race: concurrent approve + reject can end `approved` despite a rejection
- **Status:** Completed + verified (closed as NOT REPRODUCED / likely false finding, coordinator decision). **Priority:** P0.
- **Update (Final 24%):** 30 attempts, 0 reproductions (c1d8eb9 test); pre-existing FOR UPDATE serialization + posting re-check pin as the defense. No speculative fix; the finding is recorded as likely false, not as fixed code.
- **Update (Final 21% — P10):** closure as not-reproduced stands; Phase 7's concurrency tests (7 new, incl. concurrent post+decision on the same invoice) add supporting evidence that the paths serialize.
- **Evidence:** P1 log (`docs/project/27PCT_P1_LOG.md:107-133` on `8dcb9a9`): "Concurrent approve + reject on different exceptions can end `approved` despite a rejection — P0 file, NOT fixed." Mechanism: each decider counts open exceptions after its own update and flips the invoice status; two concurrent decisions can both count 0 open and the approve wins. P1's scratch decision-race probe did NOT reproduce it (concurrency timing), so it is a REPORTED finding on code reading, not a reproduced defect — but the code path is real and the consequence is a rejected invoice ending `approved`. Ownership assigned to the P0 file, not fixed by P0 or P1.
- **Files:** `services/exceptions.py` (`decide_exception` + invoice status flip), `tests/integration/test_concurrency.py` (extend). **Risk:** a rejected invoice ends `approved` and can then be posted to the ERP — the exact outcome the rejection-final rule (P0 D-1/D-2) exists to prevent. **Required:** design + implement a fix (P1's sketch: hold the invoice-row `FOR UPDATE` lock across the open-count + status flip so both paths always see a consistent state; verify the lock ordering against the posting lock to avoid the P1 deadlock class). **Tests:** deterministic concurrency test (approve + reject racing on different exceptions of one invoice → invoice ends `rejected`, never `approved`); full API suite re-run. **Depends on:** none (engineering design decision, not founder). **Blocker:** none. **Next action:** §16 rank 2. **Owner:** Engineering.

## N-04 — R3 pool starvation: 5 concurrent uploads block every other request
- **Status:** Completed + verified. **Priority:** P1.
- **Update (Final 24%):** 180c713: release the DB connection + audit lock during extraction; pool-starvation test green on the combined tree.
- **Evidence:** P1 log (`27PCT_P1_LOG.md:143-159` on `8dcb9a9`): "Pool starvation: 5 concurrent uploads block every other request — needs a design decision, NOT fixed." DEMONSTRATED (not merely theorised) by P1. Root causes: uploads hold a pooled DB connection through extraction (C-15's buffered read is part of the same shape) and the 5-connection pool (`SimpleQueue` in `db.py`) has no reserve. This is also why P1 chose human-only retry for C-07 (no in-request backoff holding a connection).
- **Files:** `services/invoices.py` (upload path), `db.py` (pool), `api/invoices.py` (see C-15). **Risk:** at pilot scale a burst of uploads makes the whole API unresponsive (including approvals) until extractions finish — a reliability failure in the exact flow a customer uses most. **Required:** design decision + restructure (options: stream/cap the upload read — C-15 — so connections are held briefly; reserve a connection for non-upload requests; bound concurrent extractions; async extraction). Implement the chosen option. **Tests:** load test (5 concurrent uploads + an approval request completes promptly); existing upload tests still pass. **Depends on:** engineering design decision (not founder). **Blocker:** none. **Next action:** §16 rank 10 (after C-15). **Owner:** Engineering.

## N-05 — `render.yaml` validated by no gate
- **Status:** Completed + verified. **Priority:** P2.
- **Update (Final 24%):** bddb947 (with C-12): blueprint gate test (2 passed); `render-blueprint` job drafted on Candidate B.
- **Update (Final 21% — P10):** render-blueprint job present on the combined tree df333b8 docker-smoke.yml; closure stands.
- **Evidence:** P1 log (`27PCT_P1_LOG.md:179` on `8dcb9a9`): "R5. `render.yaml` is validated by no gate". The docker-smoke comment on `8dcb9a9` agrees: "`render.yaml` (the Render blueprint — Dockerfile path, health check, env vars — is applied in the dashboard, never read here)" is still NOT covered by any gate. C-12 is the content fix (stale values); this gap is the absence of any check that would have caught the staleness.
- **Files:** `.github/workflows/` (new or extended job), `render.yaml`. **Risk:** the deploy blueprint can drift silently (wrong service name, wrong Dockerfile path, wrong health-check path) and the drift is only discovered at deploy time — or never, if the file is applied by hand. **Required:** a CI check that parses `render.yaml` and asserts the service name, Dockerfile path, health-check path, and plan/region match the live deployment record (or at minimum that the file parses and its names match the documented production service `payablefix`). **Tests:** CI run proving the check fails on a deliberately wrong value and passes on the correct one. **Depends on:** C-12 (fix the values first, or the gate will fail on the current file — do them together). **Blocker:** none. **Next action:** §16 rank 13 (with C-12). **Owner:** Engineering.

## N-06 — P0 audit observations O-1 / O-2 / O-3 (not vulnerabilities, still open)
- **Status:** Blocked by founder permission. **Priority:** P3. (Changed Final 21% — P10; was "Still missing, locally implementable".)
- **Update (Final 24%):** PARTIAL: O-2 dummy-hash login verify + O-3 production CSP drops `localhost:8000` done (d3f394b; 12 tests). O-1 Idempotency-Key persistence still open — a separate product decision, not bundled.
- **Update (Final 21% — P10):** RECLASSIFIED still-missing → founder-blocked. O-2 and O-3 re-verified FIXED by Phase 6 (dummy-hash login verify + production CSP drops localhost:8000, tests green); O-1 storage verified PRESENT by Phase 7 (keys already persist in erp_postings, unique (tenant_id, idempotency_key) + stored result payload) — the remaining work is the POLICY decision, now drafted as FR-30 (FR-P7-01: Option 1 recommended — keys stay in erp_postings, add UI Retry-posting action, retention window at first real provider). No new storage is implemented, per the brief. The blank-key pattern on the decision endpoint (flagged by P7) was a separate defect, fixed in P10 as N-11.
- **Update (Preflight §15):** §12 re-verified the FR-30 wording on the final tree and confirmed it accurate (§5–§6 of `docs/erp/PHASE12_ERP_POLICY.md`: keys persist in `erp_postings`, UI mints a fresh key per click so a UI retry today is a fresh key, no "Retry posting" action exists; FR-30 and FR-P7-01 are the same decision under two labels). Status unchanged.
- **Update (FR-40 GAPS2 — Milestone 2):** O-2/O-3 re-verified FIXED on this tree: dummy-hash verify present (`api/auth.py:24–26`, used :118–121) with focused login-timing tests 2/2 pass (log 03); production CSP excludes `localhost:8000` (`next.config.ts:25–30`) with focused vitest security-headers 5/5 pass (log 05). O-1 storage verified present (per register). No status change — FR-30 policy decision still owed.
- **Evidence:** P0 audit (`docs/security/AUDIT_27PCT.md` on `8dcb9a9`, "Observations"): **O-1** — the `Idempotency-Key` value is never stored; the decision endpoint requires the header but idempotency is enforced by the (decider, decision, reason) replay rule, so same-key different-body requests are treated as independent decisions; the key is effectively advisory. **O-2** — login timing oracle: for an unknown email the endpoint skips the PBKDF2 verify, so the response is measurably faster than for a known email with a wrong password (body does not leak — identical 401 envelope, new test exists). Fix is a dummy-hash verify on the unknown-user path; NOT implemented "because no reliable automated test exists for a timing property (TDD rule). One-line follow-up." **O-3** — production `connect-src` still lists `http://localhost:8000` (seen in the live Netlify CSP). Harmless in practice, but a dev origin in a production policy that should be dropped in a production-only CSP pass.
- **Files:** `api/exceptions.py` (O-1, if pursued), `api/auth.py` (O-2), `apps/web/next.config.ts` (O-3). **Risk:** O-1 low (replay/409 rules already bound the damage); O-2 low (user-enumeration via timing, no body leak); O-3 negligible (a user's browser reaching their own localhost). **Required:** O-2 one-line dummy-hash verify; O-3 drop `localhost:8000` from the production CSP; O-1 is a product change (persist keys) — decide separately, do not bundle it with the two one-liners. **Tests:** O-2 — no reliable automated timing test exists (record as a manual check); O-3 — assert the production CSP contains no `localhost`. **Depends on:** none. **Blocker:** none (O-1's product decision, if pursued, is separate). **Next action:** §16 rank 14. **Owner:** Engineering.

## N-07 — P2 OCR eval evidence incomplete (RapidOCR variant-2 never run; Tesseract timeout; header error)
- **Status:** Completed + verified. **Priority:** P2.
- **Update (Final 24%):** ENG re-runs + C11E: RapidOCR variant-2 run, Tesseract `layout_standard-2` re-run, report header fixed; V1 200/200 perfect, RW RapidOCR recall 1.0, 0 false auto-approvals both engines + variant-2.
- **Update (Final 21% — P10):** confirmed resolved on the combined tree df333b8 (docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md §4.2: RapidOCR variant-2 run 34/34, fields 160/170 = 0.941, 0 false auto-approvals; Tesseract layout_standard-2 TIMEOUT reproduced on the same case; report header fixed to n=1 per cell). Closure stands.
- **Evidence:** P2's eval doc (`docs/ocr/OCR_EVAL_27PCT.md` on `8dcb9a9`) records all three honestly: (1) RapidOCR ran **17/17 variant-1 only** — "Variant-2 (faulty) cases were only run under Tesseract; no RapidOCR variant-2 comparison exists — a follow-up run would need ~6 min of quiet VM time." (2) Tesseract `layout_standard-2` TIMEOUT after 300 s, recorded as an error not a verdict (VM shared with other workstreams' pytest/Playwright, load 9.5–11.5 on 4 CPUs; the category row covers only the 1 completed case). (3) "Caveat: the RapidOCR report file's header says 'n=2 per cell' (copied template text) — RapidOCR ran n=1 per cell (variant-1 only)." The per-case report files live in `eval/reports/27pct/` (gitignored, local only) — not on any branch.
- **Files:** `eval/run_27pct.py`, `eval/reports/27pct/` (regenerate, not committed). **Risk:** the RapidOCR numbers (fields 0.941, lines 0.815) are clean-variant only — faulty-variant behaviour under RapidOCR is unmeasured, so the "0 false auto-approvals" claim for RapidOCR rests on the clean leg + the failure probes, not a faulty-variant run. The Tesseract timeout leaves one layout cell at n=1. **Required:** (1) run RapidOCR variant-2 (~6 min quiet VM); (2) re-run Tesseract `layout_standard-2` on a quiet VM; (3) fix the report header template (n=1 vs n=2). **Tests:** the eval re-runs themselves; no fixture changes. **Depends on:** a quiet VM window (serialised test/OCR capacity). **Blocker:** none (scheduling only). **Next action:** §16 (with C-11, rank 16). **Owner:** Engineering.

## N-08 — DOCS sweep S-01 / S-09 founder decisions owed
- **Status:** Blocked by founder permission. **Priority:** P2 (S-01) / P3 (S-09).
- **Update (Final 21% — P10):** re-checked 2026-11-23, unchanged — S-01 literal re-verified present by Phase 6 (scripts/db-start.sh:8, scripts/db-migrate.sh:8, value not reproduced); S-09 procedure still unvalidated. FR-24 legs (b)/(c) still open.
- **Evidence:** DOCS log (`docs/project/27PCT_DOCS_LOG.md` on `0b51182`, §7): **S-01** — "Local Postgres superuser password is a hardcoded literal in tracked `scripts/db-start.sh` + `scripts/db-migrate.sh` (same value in both). Local-only cluster, not hosted; moving it to `.env` changes every provisioning script + the Makefile + the documented recovery path, and needs the founder's call on where the value lives. Flagged in SETUP §4a; value never reproduced." **S-09** — "Fresh-cluster `initdb` procedure missing (`scripts/db-init.sh` never existed). Procedure is unverified; writing untested setup steps would violate verification-before-completion. Recorded in SETUP §4b; needs a scratch-cluster validation (founder decision)."
- **Files:** `scripts/db-start.sh`, `scripts/db-migrate.sh`, `SETUP.md` §4a/§4b (when decided). **Risk:** S-01 — a hardcoded local superuser password in tracked scripts (local-only cluster; exposure is limited to anyone with repo access, but it is a credential in version control). S-09 — the next VM replacement / fresh-cluster recovery has no verified `initdb` procedure (the 27% program hit 3+ VM replacements; recovery currently depends on tribal knowledge). **Required:** founder calls (S-01) where the value lives and (S-09) authorises validating the fresh-cluster procedure on a scratch cluster. **Tests:** S-09 — a scratch-cluster validation run. **Depends on:** founder decisions. **Blocker:** founder decisions. **Next action:** founder decides (both are in the Founder Action Plan queue already — confirm they are listed there). **Owner:** Founder.

## N-09 — No vendor-consistency leg in matching (found by Phase 6, Final 21%)
- **Status:** Blocked by founder permission. **Priority:** P2.
- **Update (Preflight §15):** CORRECTION — this entry cited decision FR-31 for the vendor leg; the Founder Decision Register assigns FR-31 to the ERP retry ratification (C-07) and FR-32 to this vendor leg (F-1), and the scorecard agrees (FR-32/FR-33 for F-1/F-2). The Required/Blocker lines below are corrected FR-31 → FR-32. No status change; the decision itself is still owed.
- **Evidence:** Phase 6 six-check review of the OCR PO-number repair (`docs/project/21PCT_P6_SECURITY.md` §6, checks 5–6, on `work/21pct-p6-security`): the matcher never compares the invoice's vendor to the matched PO's vendor — `domain/matching.py` mentions `vendor_id` only at `:70` (`InvoiceInput.vendor_id`), `:97` (`POInput.vendor_id`), and `:223` (`if invoice.vendor_id is None` → `VENDOR_UNKNOWN`). The repair itself passed all six checks (bounded, OCR-path-only, exact-lookup, raw evidence preserved, FALLBACK 0.85, cannot move money without human approval). The missing leg widens the wrong-PO conjunction slightly: a `P0-` → `PO-` repair that matches a real PO of a different vendor can clear if the other four legs agree, and the invoice then reserves quantity on the wrong PO's lines (cumulative GRN accounting counts `matched` invoices).
- **Files:** `domain/matching.py` (new reason code + leg), `services/invoices.py` (match inputs), eval harness + reports (re-run required). **Risk:** a wrongly-matched invoice clears review silently and reserves the wrong PO's quantity; the money risk stays bounded (no auto-approval anywhere; posting needs human approval of all open exceptions — a `matched` invoice has none — so a wrong-PO clear alone cannot post a draft). The scenario needs a genuine external `P0-YYYY-NNNN` PO reference on a real document PLUS a same-year-sequence `PO-YYYY-NNNN` in the tenant PLUS all four legs agreeing; in the pilot (system-issued `PO-…` only) the first condition cannot arise from system data. **Required:** founder/product decision (FR-32): add the leg (both-known-and-differ raises a mismatch finding) or decline it for the first pilot. If added: implement + full eval re-run (RW + V1) before any release claim, since every measured number was measured without the leg. **Tests:** vendor-mismatch unit/integration tests; eval re-run deltas. **Depends on:** none (engineering design decision framed as a product call because it changes match outcomes). **Blocker:** founder decision FR-32. **Next action:** founder decides (a) add or (b) decline; revisit on real-invoice evidence (E-08). **Owner:** Founder (decision); Engineering (build + eval if (a)).

## N-10 — Repaired-PO signal is unconsumed in the match evidence (found by Phase 6, Final 21%)
- **Status:** Blocked by founder permission. **Priority:** P3.
- **Update (Preflight §15):** CORRECTION — this entry cited decision FR-32 for the repaired-PO signal; the Founder Decision Register assigns FR-32 to the vendor leg (N-09, F-1) and FR-33 to this signal (F-2), and the scorecard agrees. The Required/Blocker lines below are corrected FR-32 → FR-33. No status change; the decision itself is still owed.
- **Evidence:** Phase 6 §6 check 5 (`docs/project/21PCT_P6_SECURITY.md`): the repaired PO value is recorded at FALLBACK `0.85`, not EXACT `0.99` — but (a) `_check_confidence` gates only invoice_number, invoice_date, currency, subtotal, tax_total, total + line qty/unit_price/amount — `po_number` is NOT in the required set, so the 0.85 never produces `LOW_CONFIDENCE_FIELD`; (b) `0.85 > 0.70` anyway; (c) `confidence_min` is write-only — nothing in the API or web reads it; (d) `apply_ocr_confidence` cannot cap the repaired value (it looks up the repaired token among the OCR words, finds no match, keeps the parse confidence). Net: the 0.85 is informational only — nothing distinguishes a repaired-PO clear from a verbatim-PO clear in the match outcome. The signal IS preserved where a reviewer looks: `field_confidence["po_number"] == 0.85` and `field_bbox["po_number"]` (the printed misread token) in `extraction_runs.raw_output`, surfaced on the invoice detail.
- **Files:** `extraction/_parse.py` (repair site), `services/invoices.py` (match inputs/evidence), `domain/matching.py` (evidence), web invoice detail (display). **Risk:** none to money — display-only. A reviewer cannot see from the match outcome alone that a clear rested on a repaired PO link. **Required:** founder/product decision (FR-33): surface a `po_number_repaired` flag (or the PO field confidence) in the match evidence, or leave the signal in the extraction record only. **Tests:** flag-present / flag-absent tests; no match-outcome change (the flag must never affect a decision). **Depends on:** none. **Blocker:** founder decision FR-33. **Next action:** founder decides (a) surface or (b) leave it. **Owner:** Founder (decision); Engineering (build if (a)).

## N-11 — Whitespace-only Idempotency-Key accepted on the decision endpoint (found by Phase 7, fixed by Phase 10)
- **Status:** Completed + verified. **Priority:** P2.
- **Update (Final 21% — P10):** FIXED on `work/21pct-p10-code`: `api/exceptions.py:82` now rejects blank keys (`if not idempotency_key or not idempotency_key.strip()`, mirroring P7's post-route fix). TDD red → green: new test `test_decision_with_whitespace_only_idempotency_key_is_400` FAILED before the fix (the decision went through under `"   "`) and passes after; adjacent missing-key test green throughout. Full API suite on the branch: 464 passed / 2 skipped / 0 failed (with coverage, 91.0%).
- **Evidence:** Phase 7 noted the pattern (`docs/erp/PHASE7_ERP_VERIFICATION.md` §5: "The same blank-key pattern also exists on the decision endpoint (`api/exceptions.py`) — out of this phase's ERP scope, noted for the owner"). Verified by P10 in code: the route checked `if not idempotency_key`, so a header of `"   "` (truthy string) was accepted as a key and the decision was recorded under it. The post route had the identical defect and was fixed by P7 (`api/invoices.py:369` on `work/21pct-p7-erp`); the decision endpoint was the only remaining occurrence (`grep 'if not idempotency_key'` over `apps/api/src/` finds only the two routes, both now guarded).
- **Files:** `apps/api/src/ap_invoice/api/exceptions.py`, `apps/api/tests/integration/test_p0_adversarial.py`. **Risk if left:** a whitespace key is a valid-looking but meaningless idempotency key — replays under `"   "` collide across unrelated decisions (same key, different exceptions), and the replay/mismatch accounting becomes nonsense. Bounded: the (decider, decision, reason) replay rule still applied, so no double-decision was possible — but the key carried no identity. **Required:** done (one-line fix + test). **Tests:** the new test above; full API suite green. **Depends on:** none. **Blocker:** none (merge approval only, D-07). **Next action:** merge with the P10 code branch (final worker). **Owner:** Engineering.

## N-12 — `membership_for_user` invocable by `anon`/`authenticated` hosted + its migration unregistered in two lists (Gate B G-B1 + G-B3, Preflight §15)
- **Status:** Blocked by founder permission. **Priority:** P0. **(Changed FR-40 GAPS initial pass; was "Implemented, not sufficiently tested".)**
- **Update (FR-40 GAPS — initial pass):** fix verified on the integrated final tree `60e6e4e` — migration `20261123120001` + Gate B test file present (`git ls-tree`); Gate B tests 14/14, 0 failures, inside the Gate G2 full suite 501 passed / 2 skipped / 0 failed (JUnit `02a-api-full-junit.xml` re-parsed). Nothing local remains: merge approval (FR-02) + FR-39 channel + hosted application + post-application proacl re-check are all founder/hosted steps. Same reclassification rule as C-07/C-09 in Phases 15–16.
- **Update (FR-40 GAPS2 — Milestone 2):** fix re-verified on `533d318` (migration `20261123120001` present + registered in all 4 lists); focused Gate B tests 14/14 pass on this tree (log 03). Nothing local remains. No status change.
- **Evidence:** Gate B audit (`docs/project/FINAL_MIGRATION_SECURITY_REVIEW.md` §4.3/§5, branch `work/preflight-gate-b` @ `9f45da1`): migration `20261123120000_decider_membership_lookup.sql` (the P6-01 fix, on `ae0e757`) does `REVOKE ALL … FROM PUBLIC` only (file `:37`) and grants EXECUTE only to `ap_invoice_app` — but on hosted Supabase, new `public` functions also carry per-role EXECUTE grants for `anon`, `authenticated`, `service_role` (platform default privileges), and `REVOKE … FROM PUBLIC` does not remove per-role grants. Proof is the sibling: hosted `auth_user_by_id` proacl (Management API, read-only, 2026-11-23) is `{postgres=X, anon=X, authenticated=X, service_role=X, ap_invoice_app=X}`, while locally it is `{postgres=X, ap_invoice_app=X}`. No repo file grants EXECUTE to those roles; a live anon RPC probe was NOT performed (the only anon key in the checkout belongs to the local stub). Impact if `20261123120000` were applied hosted as written: any unauthenticated internet caller could `POST /rest/v1/rpc/membership_for_user` with arbitrary `(p_user_id, p_tenant_id)` and learn that pair's `role` + `approval_limit`, bypassing RLS through SECURITY DEFINER — an oracle (exact pairs only, no dump), but approval limits are authorization data and UUIDs leak through the product itself (audit `actor_id`, approval `decided_by`). Severity High. NOTE: not yet exploitable hosted — Gate B verified `membership_for_user` does NOT exist hosted yet (the migration was never applied there). G-B3 (same workstream): P6 registered `20261123120000` in only 2 of the 4 hardcoded lists — `scripts/migrate-ci.py` and `scripts/validate-hosted-supabase.sh` were missing it (verified on `ae0e757`: present in `db-migrate.sh:21` and conftest `:120`/`:139`, absent from both scripts). Consequence: the CI E2E smoke job would fail on a DB without the function (`function public.membership_for_user does not exist`, 42883), and the hosted validator's drift guard refused to run (diff exit 1).
- **Fix on branch (not on `ae0e757`):** `work/preflight-gate-b` @ `9f45da1` adds corrective migration `20261123120001_membership_lookup_revoke_anon.sql` (guarded DO blocks revoking EXECUTE from `anon`/`authenticated` where they exist; `service_role` deliberately NOT revoked — it bypasses RLS by design and already has direct SELECT; `ap_invoice_app` keeps EXECUTE; idempotent), registers BOTH migrations in all four lists, and adds `tests/integration/test_gateb_membership_lookup.py` (14 tests, 14/14 green on re-run, log `13-gateb-rerun2.log`; combined run 27/1 with the single failure test-only — schema-USAGE layer, fixed in the test). Red/green verified on a scratch DB with simulated Supabase defaults (logs `03`/`04`/`08`/`11`).
- **Files:** `supabase/migrations/20261123120001_membership_lookup_revoke_anon.sql`, `scripts/migrate-ci.py`, `scripts/validate-hosted-supabase.sh`, `scripts/db-migrate.sh`, `apps/api/tests/integration/conftest.py`, `apps/api/tests/integration/test_gateb_membership_lookup.py`. **Risk:** as Evidence — an unauthenticated authorization-data oracle the moment the P6-01 migration reaches hosted without the corrective file; plus a CI smoke failure on the release candidate. **Required:** merge the Gate B branch (or carry its two files + registration + tests into the canonical tree); apply BOTH migrations hosted in order (file 2 never before file 1) via the D-9 channel (N-14); re-check the hosted proacl after application (must be `{postgres, ap_invoice_app, service_role}`). **Tests:** the 14 Gate B tests (already green on the branch); post-application hosted proacl read-back. **Depends on:** N-14 (hosted channel) for the hosted half; D-07 (merge approval). **Blocker:** founder merge approval + D-9 channel decision + founder-authorized hosted application. **Next action:** integration worker carries the Gate B files into the canonical tree; founder decides the channel (N-14), then authorizes the hosted application. **Owner:** Engineering (integration); Founder (channel + hosted application).

## N-13 — `auth_user_by_id` invocable by `anon`/`authenticated` hosted (Gate B G-B2, pre-existing, Preflight §15)
- **Status:** **Completed + verified — CLOSED 2026-11-24 (post-hotfix milestone).** **Priority:** P0.
- **Evidence:** Gate B audit (`FINAL_MIGRATION_SECURITY_REVIEW.md` §6): the sibling SECURITY DEFINER function `auth_user_by_id` (migration `20261115130000`, on `main` since 2026-11-15) ALREADY carries `anon` + `authenticated` EXECUTE on the hosted pilot today — proacl verified read-only 2026-11-23: `{postgres=X, anon=X, authenticated=X, service_role=X, ap_invoice_app=X}`. Its file revokes only from PUBLIC (`:119`) and grants only to `ap_invoice_app` (`:151`) — the same pattern as N-12. Through PostgREST RPC, an unauthenticated caller can pass any user UUID and receive that user's `(id, email)` — an id/email oracle over `auth.users`, bypassing the deliberate "no SELECT on `auth.users` for the app role" design. (`auth_user_credential`, which returns `password_hash`, does NOT exist hosted — its creation is guarded on the stub-only `password_hash` column — so no credential oracle exists.) This function is NOT mentioned anywhere in the prior 89-gap register — the finding is new to this register, though the exposure predates it. The §11 security/financial review's "no HIGH-confidence vulnerability" verdict does NOT cover this surface: its F-14 row took the revoke-from-PUBLIC at face value and never checked the hosted proacl.
- **Fix shape (specified, NOT implemented here):** a new migration revoking EXECUTE on `auth_user_by_id` from `anon` and `authenticated` (same guarded pattern as `20261123120001`), registered in all four lists, with a regression test and a post-application proacl re-check. The API's own use (`api/deps.py:71`, as `ap_invoice_app`) is unaffected by that revoke. Gate B designated this a separate founder-authorized step, so this workstream documents it rather than writing the migration — the coordinator/founder authorizes the step, then it is small, safe, local, and testable.
- **Files (when built):** new `supabase/migrations/2026…_auth_user_by_id_revoke_anon.sql`, the four registration lists, a regression test mirroring Gate B test 10. **Risk:** a live unauthenticated id/email oracle on the hosted pilot today; user UUIDs + emails are the keys to targeted phishing and to the N-12 oracle's pair inputs. **Required:** authorize + build the corrective migration (as above) + register + test; apply hosted via the D-9 channel (N-14); re-check the hosted proacl. **Tests:** regression test (simulated hosted grants → migration → ACL `{postgres, ap_invoice_app, service_role}`); hosted proacl read-back. **Depends on:** N-14 (hosted channel) for the hosted half; founder authorization for the step itself. **Blocker:** founder authorizes the corrective step (per Gate B) + the hosted application. **Next action:** founder authorizes; engineering builds the migration + test on a branch. **Owner:** Founder (authorization); Engineering (build).
- **Update (FR-40 GAPS — initial pass):** verified STILL MISSING on `60e6e4e` — no revoke migration for `auth_user_by_id` exists (`git ls-tree` on the canonical tree: no matching file; migration log shows no such commit). Owned by the FR-40 hotfix workstream (`work/fr40-hotfix`, worktree `fr40-hotfix`); this workstream does not duplicate it. Founder's ruling 2026-11-23 20:28 PKT: prepare the security correction locally = APPROVED; apply to hosted = NOT yet authorized (recorded in the Founder Decision Register as FR-40, with the hosted-application half as new decision FR-41). No status change.
- **Update (FR-40 GAPS2 — Milestone 2):** RECLASSIFIED still-missing → founder-blocked. The fix is built + tested on `533d318` (migration `20261123120002`, sha256 `f92eceea45c5…`, 10/10 tests); this workstream re-ran the file focused on this tree — 10/10 pass inside the 28-passed focused run (log 03). NOT Completed: hosted remediation has not happened and there is no merge. Remaining: FR-41 (hosted application) + FR-39 channel + hosted proacl re-check.
- **Update (FR-40 post-hotfix milestone — CLOSED 2026-11-24):** FR-41 (a) + FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT; migration `20261123120002` applied hosted via SQL Editor ~06:32–06:36 PKT; parent re-verified read-only ~06:36–06:38 PKT — proacl `{postgres, service_role, ap_invoice_app}` (anon + authenticated gone), ledger 7 rows incl. `02`, `/health` still `v1+v2-applied`, counts unchanged, approver smoke passed. Meets the acceptance criterion (build + test on `533d318` + hosted proacl re-check as `{postgres, ap_invoice_app, service_role}`) and runbook §H4 step 7 (steps 1–6 all pass). First gap closed since the Final 21% program. Full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.

## N-14 — Hosted migration application channel undecided (Gate B D-9, Preflight §15)
- **Status:** Blocked by founder permission. **Priority:** P0.
- **Evidence:** Gate B procedure (`docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md` §3, branch `work/preflight-gate-b`): "D-9 (UNRESOLVED): the hosted migration application channel is not decided." Two methods are specified with exact steps. Option A — Supabase SQL Editor (RECOMMENDED: the only channel that works as written today): paste each file's entire contents (sha256-verified) into the dashboard SQL Editor as `postgres`, then record both files in `public.schema_migrations` by hand (the editor does not do this automatically). Option B — `scripts/validate-hosted-supabase.sh` apply mode (BLOCKED as written — do not use until fixed): the script would be the scripted channel, but its apply path is a local-dev-only stub. `scripts/db-migrate.sh` must NOT be used against hosted (hardcoded `127.0.0.1`, local databases, local superuser password). Hosted migration state verified read-only 2026-11-23: project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`, ap-southeast-1, Free, `ACTIVE_HEALTHY`); 6 migrations applied (all 2026-11-15 13:16–13:17 UTC); `20261114130000_auth_stub.sql` correctly NOT applied (local-dev only); `membership_for_user` does not exist hosted yet. Until the founder picks a channel, NEITHER `20261123120000` nor `20261123120001` can be applied hosted — so the P6-01 fix cannot reach production and the N-12 fix cannot either. No gap in the prior 89 tracked the migration-application channel (D-02 tracks the backup drill, D-07 the merge approvals, N-02 the tree integration).
- **Files:** `docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md` (procedure only — the migration has NOT been executed hosted; no hosted change is authorized by that document alone). **Risk:** the release cannot land its two pending migrations hosted at all; every further migration queues behind the same undecided channel. **Required:** founder picks Option A or Option B explicitly (and, for B, authorizes fixing the stub first). **Tests:** the procedure's §6 post-application checks (proacl re-check for both functions) after the first application. **Depends on:** founder's choice; the applying session must run as `postgres` (founder holds the dashboard/credentials; agents do not). **Blocker:** founder channel decision. **Next action:** founder decides (suggested approval wording is in the procedure §11). **Owner:** Founder.
- **Update (FR-40 post-hotfix milestone, 2026-11-24):** the channel IS decided for the Path H scope only — FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT (`FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check`); `02` applied hosted via SQL Editor ~06:32–06:36 PKT and verified ~06:36–06:38 PKT. The Path R scope (both migrations `00` + `01`) is still undecided — this gap stays founder-blocked. The "6 migrations applied" figure in the Evidence paragraph above is the 2026-11-23 read-only check; hosted is now 7 rows incl. `02`. Full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`.

## N-15 — `monitoring.yml` asserts the pre-B-04 `schema_version`, fails every run after the deploy (Gate C, Preflight §15)
- **Status:** Blocked by founder permission. **Priority:** P1. **(Changed FR-40 GAPS initial pass; was "Implemented, not sufficiently tested".)**
- **Update (FR-40 GAPS — initial pass):** fix verified on the integrated final tree `60e6e4e` — `monitoring.yml` two-value allowlist with post-deploy value `20261123120001_membership_lookup_revoke_anon.sql`; monitoring tests 8/8, 0 failures, inside the Gate G2 full suite; live check ACCEPT/ACCEPT/ACCEPT/REJECT (`07e-monitoring-live-check.log`). Nothing local remains except merge approval + narrowing the allowlist to the filename only once the deploy is confirmed live. Same reclassification rule as C-07/C-09.
- **Update (FR-40 GAPS2 — Milestone 2):** NEW defect D-GAPS2-1 found + fixed TDD on this branch — the FR-40 hotfix added migration `20261123120002` without updating the allowlist, so the probe would fail on a healthy post-deploy backend (same class as G-01). `monitoring.yml` post-deploy value is now `20261123120002…`, `20261123120001…` now REJECTED; `test_monitoring_workflow.py` 8 → 9 tests (RED 3 failed / 6 passed, log 01; GREEN 9/9, log 02). **Tree changed** — Wave 3 re-verification required. Still founder-blocked: merge + deploy + narrowing owed.
- **Evidence:** Gate C report (`docs/project/FINAL_MONITORING_COMPATIBILITY_REPORT.md` §2, branch `work/preflight-gate-c` @ `816bf8c`): `.github/workflows/monitoring.yml:64` on `ae0e757` asserts `h['schema_version'] == 'v1+v2-applied'` — but B-04 changed `/health` to report the exact applied migration filename (`SELECT max(filename) …`), so the moment the release deploys, `/health` reports `20261123120000_decider_membership_lookup.sql` and the workflow's bare equality assertion fails every scheduled run (4×/day) until someone edits the workflow. The workflow's own comment acknowledged this ("then update it to the filename pattern") but no update had been made. Production still runs pre-B-04 code, so the probe passes TODAY — the defect bites only post-deploy. The docker-smoke assertion (`docker-smoke.yml:127-133`) was already fixed in `ae0e757` (generic filename regex) and is consistent in direction; monitoring is deliberately stricter (exact allowlist) because it is the standing production probe.
- **Fix on branch (not on `ae0e757`):** `work/preflight-gate-c` @ `816bf8c` replaces the equality with an exact two-value allowlist — `v1+v2-applied` (pre-deploy) and `20261123120000_decider_membership_lookup.sql` (post-deploy) — nothing else accepted, plus `tests/unit/test_monitoring_workflow.py` (7 tests: old/new accepted, missing/unknown/status-failure/db-down rejected) and B-04 re-run 2/2 (logs `03-green-run.log`, `05-health-b04.log`). Follow-up owed once the deploy is confirmed live: narrow the allowlist to the filename only.
- **Files:** `.github/workflows/monitoring.yml`, `apps/api/tests/unit/test_monitoring_workflow.py`. **Risk:** shipping `ae0e757` as-is ships a failing monitoring check — the pilot's only standing probe goes red 4×/day on the release that is supposed to be the verified one, and a real outage during that window is indistinguishable from the known-false failure. **Required:** merge the Gate C branch (or carry its workflow change + tests into the canonical tree); after the deploy is confirmed live, narrow to the filename only. **Tests:** the 7 unit tests (already green on the branch); the first post-deploy scheduled monitoring run passing. **Depends on:** D-07 (merge approval); the deploy itself for the narrowing follow-up. **Blocker:** founder merge approval. **Next action:** integration worker carries the Gate C change into the canonical tree. **Owner:** Engineering (integration); Founder (approval).

## N-16 — Admin-role scope undecided; no new Admin membership until FR-38 is decided (§11, Preflight §15)
- **Status:** Blocked by founder permission. **Priority:** P1.
- **Evidence:** §11 security/financial review (`docs/project/FINAL_SECURITY_FINANCIAL_REVIEW.md` §7–§8 + `docs/project/ADMIN_LEAST_PRIVILEGE_PROPOSAL.md` §4–§5, branch `work/preflight-sec` @ `550c480`, 217 focused tests, docs only, no HIGH-confidence vuln in the financial controls): the admin role's current scope was verified in candidate code (`services/exceptions.py:147-148, :214`): an admin may approve any PKR total (the approval-limit check is `role != "admin"`), reject any exception, upload / correct / rematch / read / download / export, post an invoice, and change matching tolerances (admin-only `PUT /settings`). The one limit that binds admin: foreign-currency approval. Earlier docs overstated admin as "review-only" — wrong, corrected in the Phase 13 legal review. FR-38 (Founder Decision Register, deliverables branch `0e3322a` §FR-38) asks whether the scope is intended policy or over-permissive, with options (a) intended as-is, (b) narrow naming the powers, (c) defer until the first admin. §11 recommends (C): defer new Admin memberships until the founder chooses a policy — the next admin membership created inherits the full scope otherwise. No admin membership exists on hosted today, so nothing is exercised there yet. This decision had NO gap row in the prior 89 (the scorecard's founder bucket named FR-38 but no gap tracked it) — now tracked here. Note: FR-38 exists only on the deliverables-branch decision register (`0e3322a`); the `ae0e757` register predates it (max FR-29) — the Wave 4 rebase must carry the register.
- **Files:** none until decided (then `PLAN.md` + corrected docs for (a)/(c); code + tests for (b)). **Risk:** the first admin created before the decision inherits unlimited approval + tolerance-change powers by default; narrowing after the fact is a code change with its own verification gate. Bounded today: no admin membership exists hosted. **Required:** founder answers FR-38 ((a), (b) naming powers, or (c) defer until first admin). **Tests:** none for (a)/(c); narrowing tests for (b). **Depends on:** founder decision only. **Blocker:** founder decision FR-38. **Next action:** founder decides. **Owner:** Founder.

---

# Prioritised list — locally implementable engineering gaps (input for the §16 workstream)

Ranked by risk × value, smallest-safe-first. Fixes land BEFORE the N-02 integration capstone, or the battery must be re-run after them. "Owner: Engineering" throughout; founder merge approvals (D-07) gate every landing.

| Rank | Gap | One line |
|---|---|---|
| 1 | C-01 | Merge PR #8 (OCR recall 1.0) + re-run the eval on the merged tree — the largest verified quality gain still on a branch. |
| 2 | N-03 | Fix the R1 decision race (approve + reject → must end `rejected`, never `approved`) — P0 correctness, deterministic concurrency test. |
| 3 | C-05 | Settings tolerance range validation — close the fail-open hole in the matching contract (TDD, S). |
| 4 | C-16 / B-08 | Add decision-time total + currency (+ limit) to the `exception_decided` audit payload — the audit trail's trust claim. |
| 5 | C-06 | Audit logging for downloads, exports, and failed logins — close the trail exactly where an investigation would start. |
| 6 | B-06 | Write the mandatory full-E2E release-gate rule + refresh the checklist's stale numbers (40/40 → 46, 223.7 → 192.8) — XS docs. |
| 7 | C-07 (remainder) | Add `get_draft_status` to the adapter interface + adapter timeout config (mock-side failure recording is done). |
| 8 | C-15 | Upload size pre-check (`Content-Length` / capped reader) — stop buffering the whole file before the check. |
| 9 | C-08 | 422 handler that returns field names + generic messages without echoing submitted values (P1 R4). |
| 10 | N-04 | R3 pool-starvation restructure — bound concurrent extractions / reserve a connection (design + implement, M). |
| 11 | B-04 | `/health` exact `schema_version` from `schema_migrations` instead of the table-existence heuristic. |
| 12 | C-04 | Merge the session-expiry regression tests (5 specs) into the next justified release — makes B-01 repeatable. |
| 13 | N-05 | CI gate validating `render.yaml` (parse + service/Dockerfile/health-check names) — do with C-12. |
| 14 | N-06 | P0 observations: O-2 dummy-hash verify (one line) + O-3 drop `localhost:8000` from the production CSP (O-1 key persistence is a separate product decision). |
| 15 | C-10 | Ruff format cleanup (24 files, fresh-checked) as one format-only commit + enforce `ruff format --check` in lint/CI. |
| 16 | C-11 + N-07 | OCR eval residuals (b)–(e) + RapidOCR variant-2 run + Tesseract `layout_standard-2` re-run + fix the n=2 header — after C-01. |
| 17 | C-09 | Coverage gate mechanism + propose the floor (API 89% / web baseline measured) — founder sets the floor policy first. |
| 18 | C-12 | Fix `render.yaml` (service name, Vercel mentions) + RELEASE_CHECKLIST API-first order + B-10 lag note — coordinate with C-02/C-03 merges. |
| 19 | C-13 + C-03/#3 | Stale product docs pass (PRD/DESIGN/RULES/PLAN/PROGRESS) + merge PR #3 (assessment record, on neither candidate). |
| 20 | B-05 (log half) | Start the 1-week monitoring schedule-adherence log (the remedy itself is D-11, founder). |
| 21 | N-02 | CAPSTONE: integrate code + docs candidates + docs branch into one release candidate + run the FULL verification battery on the combined tree only. |

## Locally implementable prep items (not gap rows — do them alongside §16)

- **D-15 script (XS):** write the step-by-step hosted session-expiry check script under `docs/operations/` (sign in → record token expiry → wait/force expiry → probe protected route + API → record results). The execution stays founder-blocked.
- **E-08 protocol (S):** draft the real-data eval protocol under `docs/evaluation/` (consent, anonymization, labelled spot-check set, recall/FAA on the pilot's first N invoices). Execution waits for the pilot.
- **C-03/#9 coverage check (XS):** line-compare P1's rewritten `docs/recovery/` against PR #9's 16-gap register (G-01..G-16) and record which gaps the rewrite covers; the founder then closes #9 as superseded or merges the delta.

---

# Gaps this workstream could NOT verify (and why)

1. **C-02's two number refreshes** — whether the overhaul's own pages carry Netlify 192.8/300 and the `main` @ `23d622d` head refs. The 192.8 figure appears in P3's compliance docs, not verified in the overhaul's pages line-by-line.
2. **C-03/#7's questionnaire annotation** — whether PR #7's own questionnaire file (not P3's compliance responses) carries the corrected "CI runs pip-audit" answer.
3. **C-03/#9 coverage** — whether P1's rewritten `docs/recovery/` covers all 16 gaps (G-01..G-16) of PR #9's register. The P1 register is 29 lines vs PR #9's 218; not line-compared.
4. **C-03/#10's 9 doc fixes** — which of the 9 are applied on the docs candidate. `REVIEW-2026-11-18.md` (327 lines) is absent; only small diffs to three ops files were seen.
5. **E-05's Tesseract memory figure** — P2 reports ~139–150 MB max RSS vs the old matrix's 686 MB. The per-case report files (`eval/reports/27pct/`) are gitignored and local-only, on no branch; the measurement could not be re-verified. Flagged as a discrepancy, not adopted as fact.
6. **Hosted state** — B-01/B-02/B-03/B-11 (no hosted inspection by this workstream); Netlify balance since 00:42 PKT 2026-11-22; monitoring runs since 2026-11-21; D-12 2FA status; D-13 service still exists; D-14 notification settings. All founder-side / hosted reads, not probed here.
7. **Suite numbers on `8dcb9a9`** — API 346/3, web 137/137, E2E 46/46 are taken from the OPEN-1 commit message and the coordinator's verification record. This workstream ran no test suite (docs-only; no test DB used) and did not re-run them.
8. **D-02's hosted half** — the local drill passed, but no hosted backup/restore has been executed or observed by anyone in this program; the hosted gate is unverified by construction.
9. **P1's R1 non-reproduction** — the scratch decision-race probe did not reproduce R1, so N-03 rests on code reading (P1's own characterisation), not a failing test. The fix must include a deterministic reproducing test.

# Discrepancies found (for the coordinator)

1. **E-05 Tesseract memory:** old matrix "Tesseract 686 MB, still over 512 MB" vs P2's measured ~139–150 MB max RSS (`docs/ocr/OCR_EVAL_27PCT.md`: "max RSS ~150 MB"; cross-engine read "~680 MB vs ~139 MB"). If P2's figure is right, Tesseract FITS the 512 MB Render free tier and the hosted-OCR decision should be revisited with corrected numbers. The 686 MB figure looks like RapidOCR's memory misattributed to Tesseract. Not re-verifiable from branch content (reports are gitignored).
2. **C-10 file count:** old matrix "26 files would be reformatted"; fresh `ruff format --check` (ruff 0.17.5, `apps/api/src` + `apps/api/tests`) gives **24 files on both `main` and `8dcb9a9`**. The matrix likely counted a different scope.
3. **Scorecard "39 files" (P3):** the scorecard on `9f695c8` (area 11) says "P3: 39 files (+4,184 lines: 10 ops, 18 compliance, 9 commercial, 1 demo, 1 log)". The coordinator's state file already notes this is 38 docs + 1 log. Cosmetic; no score effect claimed here.
4. **Stale numbers inside the docs candidate:** `RELEASE_CHECKLIST.md` says "last full run: 40/40" (code candidate runs 46 E2E specs) and "223.7/300" Netlify credits (balance is 192.8/300). The checklist is the 2026-11-18 PR #10 version, not a P3 refresh — which is why B-06 was reclassified to still-missing.
5. **RapidOCR report header:** P2's own caveat — the report file says "n=2 per cell" but RapidOCR ran n=1 (variant-1 only). Carried forward as N-07.
6. **Two master reports:** the docs candidate's `MASTER_COMPLETION_REPORT.md` and the docs branch's final version diverge (10 files, +2,862/−951 in `docs/project/`). N-02 owns the merge.
7. **Two recovery specs:** PR #9's `docs/recovery/` (218-line gap register) vs P1's rewritten `docs/recovery/` on the code candidate (29-line register; 309 insertions / 907 deletions vs the branch). PR #9 must not be merged over P1's rewrite without the coverage check (see prep items).
8. **D-08's old classification:** the matrix listed it as class D ("Blocked — decided (declined)"). Under the new 7-status taxonomy it is "no longer necessary" — a reclassification, not a new decision. The founder's decline stands; do not re-raise.
9. **Scorecard weight column vs executed sums (§15):** `FINAL_COMPLETION_SCORECARD.md` claims "the same weighted methodology as the 24% program" and prints weights `[15, 10, 10, 10, 8, 12, 8, 7, 5, 5, 5, 5]` in its table and Python block — but its sums (7,876 / 7,938) were computed with the 24% program's weights `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` (verified in Python by §15: 7,876/7,938 reproduce exactly under the old weights, 8,111/8,176 under the printed ones). The published 79% headline is correct under the EXECUTED weights; the printed weight column is wrong and must be corrected by the final-docs worker (or the sums re-run under the new weights with a re-issued headline). The readiness formula is unaffected (it reproduces as printed: area 9 carries weight 10 in readiness, divisor 45).
10. **FR-number collision: N-09/N-10 vs the decision register (§15):** this register's P10 entries cite FR-31 for the vendor leg (N-09) and FR-32 for the repaired-PO signal (N-10), but the Founder Decision Register (`0e3322a`) assigns FR-31 to the ERP retry ratification (C-07), FR-32 to the vendor leg, FR-33 to the repaired-PO signal — and the scorecard agrees (FR-32/FR-33 for F-1/F-2). Corrected in §15 (N-09 → FR-32, N-10 → FR-33); the P10 historical paragraphs still carry the old numbers.
11. **§11 "no HIGH-confidence vulnerability" superseded for the function-ACL surface (§15):** the §11 review (217 tests) passed every financial control, but its F-14 row took the `REVOKE … FROM PUBLIC` at face value and never checked the hosted proacl — Gate B then found HIGH G-B1 (new, in the P6-01 fix) and HIGH G-B2 (pre-existing, live hosted). The §11 verdict stands for the financial controls it tested; it does not stand as a whole-tree "no HIGH" claim. Recorded as N-12/N-13.
12. **"7 migrations" is stale in live docs (§15):** `supabase/migrations/` on `ae0e757` holds 8 files (the 8th is `20261123120000`); Gate B adds a 9th. Live docs still saying "7 migrations": `docs/DEPLOYMENT.md:24`, `docs/compliance/BACKUP_RESPONSIBILITIES.md:19`, `docs/compliance/TENANT_ISOLATION_MODEL.md:21`, `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md:15`, `docs/project/COST_AND_FREE_TIER_REVIEW.md:172`, `docs/project/EXECUTION_LEDGER.md:48`. Historical docs (phase-2 report, GAP_MATRIX, master reports) are records and must NOT be edited. Separately, `KNOWN_GOOD_DEPLOYMENTS.md:15` says "7 migrations applied" hosted — Gate B's read-only check (2026-11-23) found 6 applied hosted (`20261114130000_auth_stub.sql` correctly not applied). Flagged for the final-docs worker; not fixed here.
13. **B-05 window rows live only on the deliverables branch (§15):** the 2 window rows (11-22 12:17 MISSED, 11-22 18:17 +86 min) are in `MONITORING_SCHEDULE_LOG.md` on `0e3322a` but the `ae0e757` copy has an EMPTY window table. Same pattern as the register itself and the decision register (FR-30–FR-38 exist only on `0e3322a`; `ae0e757`'s register stops at FR-29): the Wave 4 integration must carry the deliverables-branch versions of these three files, or the evidence is lost from the canonical tree.
14. **D-ERP-1 / D-ERP-2 (§12, carried into §15):** (1) `INTEGRATION_DESIGN.md:272` states "At most **3 attempts** per posting action" unscoped, while the code imposes no cap on human retries — ratifying FR-31 (a) ratifies uncapped manual retries. (2) The decision register's FR-31 entry cites "full API 470/2/0 on the P7 branch"; the final tree is 479/2/0. Both are final-docs-worker fixes; neither changes C-07's status.
15. **D-GAPS2-1 (NEW defect, fixed this pass):** the FR-40 hotfix (`533d318`) added migration `20261123120002` and registered it in all four lists, but did NOT update the monitoring allowlist in `.github/workflows/monitoring.yml` or its test — the same defect class Gate G caught as G-01, one migration later. On this tree a live `/health` reports `20261123120002…`, which the shipped allowlist rejects, so the 6-hourly probe would fail on the first run after deploy on a healthy backend. The hotfix docs contain zero mentions of "monitoring". Fixed TDD on this branch (test 8 → 9; RED 3 failed / 6 passed, GREEN 9/9). Lesson carried forward: any migration-adding change must update the monitoring allowlist in the same commit (the allowlist names the newest migration explicitly by design).
16. **D-GAPS2-2 (B-04 staleness in live docs, fixed this pass):** `API.md:64` and `DATABASE.md:73` still described `/health` `schema_version` as the table-existence heuristic as current behaviour, although B-04 changed it to the exact migration-filename read; `DATABASE.md:70` still said "7 migrations" (10 files on this tree) and "two lists" (four lists since Gate B / G-B3). Fixed in place. Dated historical records were NOT edited.
17. **D-GAPS2-3 (docs-line carriage gaps on the code line):** four docs-line files are absent from this tree although the register references them — `docs/project/FINAL_COMPLETION_SCORECARD.md` (carried onto this branch from `8f4ca03` by this workstream, with a GAPS2 re-verification note), `docs/project/C03_PR9_COVERAGE_CHECK.md` (exists on `work/fr40-gaps`; NOT carried — the coordinator's integration must carry it), `docs/project/FOUNDER_DECISION_REGISTER.md` beyond FR-29 (FR-30–FR-41 exist only on `work/fr40-gaps`; NOT carried — RUNBOOK merged `work/fr40-gaps` @ `b7d2332`), and `docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md` (exists on `work/fr40-gaps`; NOT carried). Same pattern as §15 discrepancy #13 (B-05 window rows, register, decision register on the deliverables branch only). The canonical-tree integration must carry the docs-line versions of all four, or the evidence is lost from the canonical tree.
18. **D-GAPS2-4 (directive split vs GAPS-verified counts):** the milestone directive quotes the older 7/28 split (7 implemented-not-tested / 28 founder-blocked); the GAPS initial pass re-verified it as 5/30 after N-12 and N-15 moved to founder-blocked, and this pass moves it to 5/31 (N-13). The GAPS-verified counts are used throughout this register; the directive's figures are the pre-GAPS state, not a re-count.
19. **D-GAPS2-5 (scorecard header vs table):** `FINAL_COMPLETION_SCORECARD.md` header line "This preflight re-issue (Wave 4, on `60e6e4e`) … remaining 21% (eng 4 / founder 13 / customer 2 / infra 2)" is the §15 split, while the same document's "Remaining work" table was updated by the FR-40 GAPS pass to eng 3 / founder 14 — and by GAPS2 to eng 2 / founder 14 (rounded parts sum to 20, rounding artifact). The header line was left as the historical §15 statement; the GAPS2 re-verification section in the scorecard states the current split. The Final 21% header line's "customer 3" is correct under the gap-count method for its 40-gap actionable set (5/40 × 21 = 2.625 ≈ 3); its rounded parts sum to 22, an unnoted rounding artifact of the same kind.

# Limitations of this reconciliation (honest)

1. No test suites were run by this workstream (docs-only; no test DB used), except the read-only `ruff format --check` on `8dcb9a9`. Suite numbers are cited from the OPEN-1 commit message and the coordinator's verification record.
2. No live hosted inspection beyond `git`/`gh` (open PRs verified live via `gh pr list` 2026-11-22). Hosted state is taken from the RC-3 package's 2026-11-22 00:27–00:42 PKT read-only checks and the workstream logs.
3. The 76% scorecard on `9f695c8` is NOT re-derived here. This register reconciles gaps against it but does not recompute it; a recomputation belongs with the §16 integration (N-02), on the combined tree.
4. Effort estimates are local engineering time, excluding founder wait time, third-party provisioning, and serialised-test-DB contention.
5. No new functionality was invented. Where the record shows a deliberate non-decision (no retry loop, no multi-engine OCR fallback, no SSR rewrite, no price), this register records it as founder-blocked or not-necessary rather than converting it into a build item.
6. The old matrix's "Deliberately not gaps" section (no general per-endpoint rate limit, no MFA by itself, dark-mode live render, connection-pool size, unused `jobs` table) was not re-audited item by item; N-04 (pool starvation) partially revisits the pool-size note with new demonstrated evidence from P1.
7. Preflight §15 adds: this workstream ran NO test suite (docs + read-only `git`/`gh` verification only; suite numbers are cited from the Gate B/C/sec/erp/backup workstreams' logs, whose tails were read and checked — Gate B 14/14, Gate C 7 + B-04 2, §11 169 + 48 = 217, §12 ERP 46/46, §14 drills exit 0 — not re-run here). No hosted state was re-probed (Gate B's read-only Management API evidence is cited, not repeated). No full-suite run was attempted — that is Gate G's job. `main` was verified at `23d622d` first and last; nothing was merged, deployed, spent, or executed against hosted.

# Source map (where each claim was checked)

- Old matrix: `docs/project/GAP_MATRIX_27_PERCENT.md` on `9f695c8` (1,756 lines, 78 gaps).
- Code candidate: `rc/27pct-code-candidate-a` @ `8dcb9a9` (diff vs `23d622d`: 40 files, +6,521/−86) — P0 log `docs/project/27PCT_P0_LOG.md`, P1 log `27PCT_P1_LOG.md` + `27PCT_P1_RELIABILITY_REVIEW.md`, P2 log `27PCT_P2_LOG.md`, `docs/security/AUDIT_27PCT.md`, `docs/erp/*`, `docs/recovery/*`, `docs/ocr/OCR_EVAL_27PCT.md`, `docs/project/FINANCIAL_POLICY_OPTIONS.md`, `docs/adr/0008-approved-invoices-terminal.md`, `scripts/restore-drill.sh`.
- Docs candidate: `rc/27pct-docs-candidate` @ `0b51182` (diff vs `23d622d`: 65 files, +12,385/−249) — P3 log, DOCS log, `docs/commercial/*`, `docs/compliance/*`, `docs/operations/*`, `docs/testing/COVERAGE-2026-11-22.md`, `docs/testing/PERFORMANCE-2026-11-22.md`, core-doc rewrites, `docs/project/RC4_DOCS_CANDIDATE.md`.
- Docs branch: `docs/master-completion-report` @ `9f695c8` — `MASTER_27_PERCENT_EXECUTION_REPORT.md` (33 sections), `COMPLETION_SCORECARD.md` (76%), `FOUNDER_ACTION_PLAN.md`, `FINAL_RELEASE_CANDIDATE_PACKAGE.md`, `EXECUTIVE_SUMMARY.md`, `EXECUTION_LEDGER.md`, `REMAINING_GATES.md`.
- OCR branch: `ocr/eval-improvements` @ `cfa51e2` (merge-base `f2ced52`; diff vs merge-base: 7 files, +854/−33).
- Open PRs: live `gh pr list` 2026-11-22 — 8 open drafts (#3, #6, #7, #8, #9, #10, #11, #14).
- Fresh check: `ruff format --check apps/api/src apps/api/tests` on `8dcb9a9` (ruff 0.17.5) → 24 files would be reformatted, 55 already formatted.

---

## Wave 4 addendum (FINALDOCS, 2026-11-24) — counts unchanged, 0 closed

**Branch:** `work/fr40-finaldocs`. Wave 4 is a docs workstream: it
re-verified no gap, closed no gap, and ran no test (Rule B). The
counts below are the GAPS2 counts, restated — not recomputed from
scratch, and not moved.

| Status | Count |
|---|---|
| Completed + verified | **37** |
| Implemented, not sufficiently tested | **5** |
| Still missing, locally implementable | **0** |
| Blocked by founder permission | **31** |
| Blocked by external customer evidence | **5** |
| Blocked by infrastructure or budget | **4** |
| No longer necessary for first paying customer | **12** |
| **Total** | **94** |

**Actionable: 45** (5 + 0 + 31 + 5 + 4). **Engineering gaps
completed + verified in this milestone: 0** (N-13 moved to
founder-blocked in GAPS2, not Completed; the D-GAPS2-1 allowlist fix
closes no register gap). **N-13 stays founder-blocked:** its fix is
built + tested on `533d318` (migration `20261123120002`, sha256
`f92eceea…`; Wave 3 battery on `4d21cad` green), and nothing remains
except FR-41 (a) + FR-39 channel + hosted proacl re-check.

**Remainder split — current:** eng 2 / founder 14 / customer 2 /
infra 2 (was eng 4 / founder 13 at §15; N-12, N-15 → founder-blocked
in GAPS; N-13 → founder-blocked in GAPS2). The §15 header line in
the scorecard is history; the current split is stated in
`FINAL_COMPLETION_SCORECARD.md` (Wave 4 milestone scorecard).

**What would close a gap next:** FR-41 (a) + FR-39 channel + hosted
proacl re-check closes N-13 (the first gap closed since the Final
21% program). FR-01 passing closes the hosted-recovery gaps.
The first verified interview moves the five customer-blocked gaps
(E-01–E-04, E-08) — the plan is ready, the tracker is EMPTY.

---

## Post-hotfix milestone addendum (2026-11-24) — N-13 closed, 1 gap closed

**Branch:** `work/posthotfix-milestone` (from `work/fr40-pathh-corrections` @
`d6170fa`). This addendum is the post-hotfix update to the Wave 4 addendum
above; the Wave 4 counts and statements above are left as the Wave 4 record.

| Status | Count |
|---|---|
| Completed + verified | **38** (was 37 — N-13 closed) |
| Implemented, not sufficiently tested | **5** |
| Still missing, locally implementable | **0** |
| Blocked by founder permission | **30** (was 31 — N-13 left this bucket) |
| Blocked by external customer evidence | **5** |
| Blocked by infrastructure or budget | **4** |
| No longer necessary for first paying customer | **12** |
| **Total** | **94** |

**Actionable: 44** (was 45). **Engineering gaps completed + verified in this
milestone: 1** (N-13). **N-13 is CLOSED:** FR-41 (a) + FR-39 (Path H scope)
GIVEN 2026-11-24 ~06:29 PKT; migration `20261123120002` applied hosted via
SQL Editor ~06:32–06:36 PKT; parent re-verified read-only ~06:36–06:38 PKT
(proacl `{postgres, service_role, ap_invoice_app}`, ledger 7 rows incl. `02`,
`/health` still `v1+v2-applied`, counts unchanged, approver smoke passed).

**Remainder split — current:** eng 2 / founder 14 / customer 2 / infra 2
rounded (unrounded 2.39 / 14.32 / 2.39 / 1.91 = 21.00; rounded parts sum to
20 — rounding artifact). The split's rounded values are unchanged from GAPS2;
only the actionable set (45 → 44) and the unrounded parts moved.

**What would close a gap next:** FR-01 passing closes the hosted-recovery
gaps. FR-02 + FR-39 (Path R scope) + hosted application + proacl re-check
closes N-12 (G-B1). The first verified interview moves the five
customer-blocked gaps (E-01–E-04, E-08) — the plan is ready, the tracker is
EMPTY.

---

## Phase 9 addendum (master completion program, 2026-11-25) — 6 gaps closed, 13 implemented-locally, 1 deferred

**Main:** `3287987` (Phase 1 docs merge `fecd0c8` + FR-02/03/39 corrections `9be0752` + commercial-docs merge `fa93776` + FR-34 closure `3287987`; `docs/validation/` kit carried from `docs/validation-kit` @ `2f87084` in this addendum's branch).
**Release candidate (NOT merged, NOT deployed):** `work/final-combined-candidate` @ `b15e35e831165582a6412f621a999daf482e7b45` (115 files, +8290/−1767 vs `3287987`; merges deps `c67942d` + session `1a3a9ee` + financial `609845e` + ops `134afc8`; 3 new migrations). Full battery on the candidate: lint clean, API **565 passed / 2 skipped**, web **150/150**, E2E **63/63**, eval 200 all-pass, Docker build verified, local backup drill PASSED, OSV 0, pnpm audit clean. **One WARN:** web coverage **68.4%** vs the proposed 79.0 floor (new session/financial UI code dilutes it; gate is Stage 2 warning, not enforced); API coverage on the combined tree unmeasured. Production still runs `f6487d4` — nothing in this addendum is deployed.
**New status used:** **Implemented + verified locally** — built and verified on the candidate branch (`b15e35e`) with a green battery, but unmerged and undeployed. A founder policy decision is NOT counted as completed implementation; a customer-dependent item is NOT marked completed without customer evidence; a locally-green item is NOT counted as deployed. (Per the master prompt Phase 9 vocabulary.)

| Status | Count | IDs |
|---|---|---|
| Completed + verified | **49** | A-01–A-15 (15), B-03, B-04, B-06, B-07, B-08, B-09, B-10, B-11, C-01, C-02, C-03, C-04, C-05, C-06, C-08, C-10, C-11, C-12, C-13, C-15, C-16, C-17, D-04, D-05, D-07, N-02, N-03, N-04, N-05, N-07, N-11, N-12, N-13, N-14 |
| Implemented + verified locally (candidate `b15e35e`) | **13** | C-07, C-09, C-14, D-03, D-06, D-09, D-10, N-06, N-08, N-09, N-10, N-15, N-16 |
| Implemented, not sufficiently tested | **1** | B-05 |
| Still missing, locally implementable | **0** | — |
| Blocked by founder permission | **9** | B-01, B-02, D-01, D-02, D-11, D-12, D-13, D-14, D-15 |
| Blocked by external customer evidence | **5** | E-01, E-02, E-03, E-04, E-08 |
| Blocked by infrastructure or budget | **4** | D-16, E-05, E-06, E-07 |
| No longer necessary for first paying customer | **13** | D-08, F-01–F-11, N-01 |
| **Total** | **94** | 49 + 13 + 1 + 0 + 9 + 5 + 4 + 13 = 94 ✓ |

**Actionable: 32** (13 + 1 + 0 + 9 + 5 + 4). Was 39 (Completed 43 → 49, Founder-blocked 29 → 9, No-longer-necessary 12 → 13).

**Per-gap dispositions (founder-blocked 29 → 9):**

| Gap | Old → New | Change / evidence (this program) | Remaining dependency |
|---|---|---|---|
| B-01 | Founder-blocked → Founder-blocked | Curl-only hosted checks passed 2026-11-25 (no ACAO leak, Secure/CORS surface as documented); interactive hosted session-expiry check still founder-blocked | FR-19 execution (founder session) |
| B-02 | Founder-blocked → Founder-blocked | Rides B-01; Secure-flag steps verified in the check script | FR-19 (rides B-01) |
| B-03 | Founder-blocked → **Completed + verified** | Hosted probe 2026-11-25: bucket `invoice-originals` — no bucket/object/metadata visible to an unauthenticated caller. Evidence: `docs/operations/HOSTED_STORAGE_BUCKET_CHECK.md` on candidate `b15e35e` | None |
| B-11 | Founder-blocked → **Completed + verified** | Hosted CORS check PASS 2026-11-25 (foreign origin → no ACAO). Evidence: `docs/operations/HOSTED_SESSION_EXPIRY_CHECK.md` on candidate `b15e35e` | None |
| C-07 | Founder-blocked → Implemented + verified locally | FR-31 same-key manual retry implemented + tested on `b15e35e`; ratification given in the master prompt (recorded in `FINAL_PHASE9_ACCOUNTING.md`) | Merge + deploy + hosted check |
| C-09 | Founder-blocked → Implemented + verified locally | FR-24 Stage 2: floors moved on measured evidence (API 90.9% hosted / 91.2% local → floor 90.0; web 79.9% → floor 79.0). **Caveat:** combined-tree web coverage 68.4% (WARN) — floor stability on the release tree unproven | Stage 3 (block) founder approval + stable floors on the release tree |
| C-14 | Founder-blocked → Implemented + verified locally | FR-29: stale human-checkpoint claim fixed in `docs/agents/ai-mcp-engineer.md` on `b15e35e`; no review workflow built (per instruction) | Merge + deploy |
| D-01 | Founder-blocked → Founder-blocked | Hold ACTIVE by design; no lift statement exists | FR-05 explicit lift (separate founder decision, evidence in the manifest) |
| D-02 | Founder-blocked → Founder-blocked | **First hosted backup taken** 2026-11-25 (`~/workspace/payablefix-backup-recovery/backup-20261125/`, manifest SHA-256 `f01a68cb…`; schema + 714 rows + 3 Storage objects + 2 Auth identities; audit chain 81/81 intact). **Drill NOT run:** no $0 target exists (project creation 403 ×2; free limit is 2 projects across all orgs, founder holds CaseThread + ap-invoice-pilot) | FR-04 spend decision (Pro $25/mo, ~$35 first month, $25/mo thereafter — proposed budget, NOT authorization), then drill + measure RTO + destroy scratch |
| D-03 | Founder-blocked → Implemented + verified locally | FR-06 PKR-only, FR-07 credit notes (two-step approver→admin, duplicate prevention), FR-08 policy bundle (disputed/voided states) implemented + tested on `b15e35e` (API 537/3/0, eval 200 all-pass). **FR-08 count resolved:** six sub-decisions, five options-paper proposals, four in the package's wording — "five" was wrong in both package and register; nothing invented | Merge + deploy + hosted check |
| D-04 | Founder-blocked → **Completed + verified** | FR-11 commercial structure approved (master prompt) + approval pack + provisional PKR recommendation (PKR 150,000 pilot / PKR 50,000 per month, hypothesis with stated assumptions) merged to main (`fa93776`) | Founder confirms the actual fee + agreement (commercial milestone) |
| D-05 | Founder-blocked → **Completed + verified** | FR-10: DPA/privacy/retention/deletion drafts approved as the basis for qualified legal review + concise review package (10 gaps, counsel questions Q1–Q10, fee-quote request text) merged to main (`fa93776`) | Fee quote, then counsel engagement (separate founder decision; no fees authorized) |
| D-06 | Founder-blocked → Implemented + verified locally | FR-14: INV-2026-207 (USD 342,694.42) documented as the open synthetic unsupported-currency guard-test artifact under the PKR-only policy (docs + code comments on `b15e35e`); invoice untouched, live status still `exception` | Merge + deploy |
| D-09 | Founder-blocked → Implemented + verified locally | FR-18: Supabase-native password recovery + TOTP MFA implemented + tested with synthetic accounts on `b15e35e` (AAL2 enforced for approvers/admins) | Merge + deploy + hosted check |
| D-10 | Founder-blocked → Implemented + verified locally | FR-16 option **b** (SSR HttpOnly cookies, per the decision register's recommendation; package option lettering was inconsistent and is resolved in ARCHITECTURE.md §11): BFF proxy, CSRF double-submit, `revoked_tokens` + logout kill switch; revocation limits documented honestly. Tested on `b15e35e` (25 new session-auth tests, E2E session specs 28/28) | Merge + deploy + hosted session-expiry verification |
| D-11 | Founder-blocked → Founder-blocked | Window advanced: decided slots **4/11 covered (36.4%)**, 7 missed; 2026-11-25 00:17 slot MISSED. Window ends 2026-11-29 12:17 UTC; remedy NOT applied, no manual dispatch fired | Window completes 2026-11-29 + verdict; remedy FR-22 |
| D-12 | Founder-blocked → Founder-blocked | FR-20 2FA checklist prepared on candidate (`docs/operations/GITHUB_2FA_CHECKLIST.md`); deadline 2026-12-08 still future | Founder enables 2FA + stores recovery codes |
| D-13 | Founder-blocked → Founder-blocked | FR-23: deletion recommendation prepared on candidate; **PRESERVE** — founder delete authorization + value check owed. Active `payablefix` backend never touched | Founder delete authorization + value check |
| D-14 | Founder-blocked → Founder-blocked | FR-21: notification settings doc prepared on candidate (`docs/operations/NOTIFICATION_SETTINGS.md`); enablement needs dashboard confirmations | Founder-side dashboard confirmations |
| D-15 | Founder-blocked → Founder-blocked | Check script verified present and covering B-02 + B-11; execution still founder-side | FR-19 execution |
| N-01 | Founder-blocked → **No longer necessary** | FR-09: future correction/supersession workflow **explicitly deferred** until a genuine customer requirement exists (master prompt); approved invoices remain final | None (reopen on customer requirement) |
| N-06 | Founder-blocked → Implemented + verified locally | FR-30: stored idempotency-key reuse for manual ERP posting retries implemented + tested on `b15e35e`; keys stay in `erp_postings`, no new table | Merge + deploy + hosted check |
| N-08 | Founder-blocked → Implemented + verified locally | FR-24 legs (b)/(c): S-01 superuser-password literal moved to protected untracked configuration (`.env` `LOCAL_PG_SUPERUSER_PASSWORD`; tracked files hold only a CHANGEME placeholder) + fresh-cluster initialization validated and documented (`docs/operations/FRESH_CLUSTER_INIT.md`, `scripts/db-init.sh`) on `b15e35e` | Merge + deploy |
| N-09 | Founder-blocked → Implemented + verified locally | FR-32 vendor-consistency verification implemented (`VENDOR_MISMATCH` reason code) + matching evaluation rerun 200/200 all-pass on `b15e35e` | Merge + deploy + hosted check |
| N-10 | Founder-blocked → Implemented + verified locally | FR-33 repaired-PO signal surfaced (`po_number_repaired` / `po_number_raw` in match details, exception evidence, invoice detail + web banner) on `b15e35e` | Merge + deploy + hosted check |
| N-12 | Founder-blocked → **Completed + verified** | **Late-recorded release closure (no new work):** migration `20261123120001` applied hosted 2026-11-24 18:45 PKT (Gate 3, one atomic SQL Editor transaction); proacl re-checked `{postgres, service_role, ap_invoice_app}`; privilege matrix anon f/f, authenticated f/f (Gate 3/4, execution ledger). The stated remaining dependency is fully satisfied | None |
| N-14 | Founder-blocked → **Completed + verified** | FR-39 channel **decided**: Supabase SQL Editor with exact-script integrity verification and pre/post checks (master prompt); recorded in the decision register (Phase 1). This is a channel decision, NOT blanket authorization for future production DB changes; never reapply migrations `00`/`01`/`02` | None (each future migration needs its own authorization) |
| N-15 | Founder-blocked → Implemented + verified locally | Monitoring schema-version allowlist narrowed to the actual deployed migration filename on `b15e35e` | Merge + deploy + verify the next applicable monitoring run |
| N-16 | Founder-blocked → Implemented + verified locally | FR-38: approval limit binds admin exactly as approvers (fail-closed NULL/non-finite, at decide time and again at posting); `PUT /memberships/{user_id}` admin-only, downward-only, never self, never above setter's limit, audited; no new hosted Admin memberships provisioned | Merge + deploy; governing-policy decision at deployment |

**Other items recorded (no gap-ID move):** FR-35 bogus-login probe **ran live** 2026-11-25 ~03:40 UTC, result matched expected (403 FORBIDDEN), side effects disclosed (two log lines; `login_failed` audit event as documented) — founder acknowledgment still owed; FR-17 nonce CSP implemented **Report-Only only** on `b15e35e` (enforcement needs a separate founder decision); FR-36/FR-37 explicitly deferred (discounts, deskew — no gap-ID move grounded); FR-12 ERP selection deferred until interview evidence; FR-26 text-layer-only pilot (disclosures verified honest; E-05 stays infra-blocked); FR-20/FR-21/FR-23 founder actions outstanding as above; FR-13 discovery kit + FR-27 onboarding ladder + E-02/E-04 scopes delivered and merged to main (`fa93776`) — the gaps E-01–E-04, E-08 stay customer-blocked (0 interviews, 0 contacts, 0 commitments, 0 paying customers).
**Corrections recorded in this addendum:** (1) Approved-count reconciliation — live counts are invoices 24 / exceptions 15 / open 9 / **approvals 6 (decisions recorded: 4 approved + 2 rejected)** / audit 81; the Phase 2 "approved 4 vs brief's 6" note was a misreading of the shorthand (6 = decisions, 4 = currently-approved). Verified live by the coordinator 2026-11-25 (baseline script). (2) FR-15 final-rejection adversarial file has **26** tests, not 22 as the register stated. (3) `docs/validation/` stale references fixed by carrying the 7-file kit from `docs/validation-kit` @ `2f87084` (secret scan clean). (4) FR-08 count resolved (see D-03). (5) FR-16 option lettering resolved (see D-10).

**Remainder split — current:** eng **9** / founder **6** / customer **3** / infra **3** (rounded; unrounded 9.06 / 5.83 / 3.24 / 2.59 = 20.72; rounded parts sum to 21 — rounding artifact, same treatment as prior scorecards). Method: remainder 20.72 over the 32 actionable gaps (eng = implemented-locally 13 + impl-not-tested 1 = 14; founder 9; customer 5; infra 4).

**What would close a gap next:** the batched release authorization (manifest `docs/project/NEXT_RELEASE_MANIFEST.md`) merges `b15e35e`, applies its 3 migrations hosted, redeploys, and re-runs hosted smoke — moving the 13 implemented-locally gaps to Completed (subject to hosted verification). FR-04's spend decision unblocks the FR-01 drill. The B-05 verdict lands 2026-11-29. The first verified interview moves E-01–E-04, E-08.
