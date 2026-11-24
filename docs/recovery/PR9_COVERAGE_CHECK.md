# PR #9 coverage check (C-03/#9) — 2026-11-22

**Question:** does P1's rewritten `docs/recovery/` (on the code
candidate) cover all 16 gaps in PR #9's register
(`docs/backup-readiness` @ `7ca4e15`, `docs/recovery/GAP_REGISTER.md`,
218 lines), or does merging PR #9 add something P1's rewrite lost?

**Method:** line-by-line comparison of PR #9's G-01..G-16 against
P1's files on this branch — `RECOVERY_SPEC.md` (224 lines),
`RESTORE_VERIFICATION.md` (91), `HOSTED_RECOVERY_PROPOSAL.md`
(288), `RECOVERY_ACCEPTANCE_TESTS.md` (265), `GAP_REGISTER.md`
(29 lines before this check). Comparison is by substance, not by
number: P1 renumbered the gaps (his G-05 is PR #9's G-07, his G-08
is a gap PR #9 never had). "Covered" means the gap is registered
and its substance is in the spec/proposal — the gaps themselves are
still OPEN (they are founder-blocked, not fixed).

## Result

| PR #9 gap | Verdict | Where in P1's set |
|---|---|---|
| G-01 No hosted backup exists | **Covered** | GAP_REGISTER G-01 (same substance) |
| G-02 No hosted restore ever executed | **Covered** | GAP_REGISTER G-02 |
| G-03 No free Supabase slot for a scratch target | **Covered** | GAP_REGISTER G-03 |
| G-04 No Auth export procedure tested | **Covered** | GAP_REGISTER G-04 |
| G-05 No bucket-copy mechanism exists | **Partial** — requirement stated (RECOVERY_SPEC §1–§2, proposal step 3.4) but the absence was not registered as a gap | Fixed by this check: new GAP_REGISTER G-11 |
| G-06 Backup credentials: holder/location undecided | **Covered** | GAP_REGISTER G-06 (holder + location; the access list PR #9 named is not listed separately — RECOVERY_SPEC §9 item 3 covers the decision) |
| G-07 RPO/RTO targets undecided | **Covered** | GAP_REGISTER G-05; RECOVERY_SPEC §9 item 2. See the RTO discrepancy below. |
| G-08 Single owner, no credential handover | **Partial** — stated in OPERATIONS.md risk #4 but not tracked as a recovery gap | Fixed by this check: new GAP_REGISTER G-14 |
| G-09 Backup artifacts on one machine's disk | **Partial** — the single-point-of-failure risk is GAP_REGISTER G-07; the artifact-index part (two locations, different runs, no single index) is not covered | The risk is registered; the index part is noted here, not added (the manifest/`LATEST` scheme in RECOVERY_SPEC §2 is the index going forward) |
| G-10 Stale backup claims in DATABASE.md §10 / SETUP.md | **Missing** — the stale claims were still live on the candidate | Fixed by this check: DATABASE.md §10 and SETUP.md corrected (no nightly dump, no monthly drill; backups deferred by founder) |
| G-11 Stale lines in OPERATIONS.md | **Missing** — all four stale lines were still live | Fixed by this check: main SHA `145bfd0` → `23d622d`, E2E 40/40 → 46/46 (last full run 2026-11-22), Netlify 223.7 → 192.8/300 (verified 2026-11-22 00:42 PKT), monitoring-workflow approval bullet removed (enabled 2026-11-18); the `render.yaml` paragraph updated (corrected 2026-11-22) |
| G-12 backup-cron.txt gate superseded | **Missing** — the gate line was still live | Fixed by this check: annotated in `scripts/backup-cron.txt` (gate superseded; pilot opened 2026-11-17; recovery gate stays OPEN) |
| G-13 pilot-backup-restore.md "drill before opening" stale | **Missing** — the stale step was still live | Fixed by this check: reworded to "when the founder authorises it" |
| G-14 No backup-failure alerting | **Partial** — the rule is stated (RECOVERY_SPEC §6, acceptance tests) but no mechanism exists and it was not a register row | Fixed by this check: new GAP_REGISTER G-12 |
| G-15 Identity restore procedure unwritten | **Partial** — folded into GAP_REGISTER G-04 (no export procedure), but the procedure itself was not separately tracked | Fixed by this check: new GAP_REGISTER G-13 |
| G-16 No retention enforcement for hosted backups | **Covered** | GAP_REGISTER G-09; RECOVERY_SPEC §3; proposal R-08 |

**Tally: 7 covered, 5 partial, 4 missing** (before this check's
fixes). After the fixes in this commit: all 16 are covered or
tracked — 7 covered as-is, 9 fixed/added by this check (5 stale
lines corrected in place, 4 new register rows G-11–G-14).

## Verdict: close PR #9 as superseded — do NOT merge it

Merging PR #9 over P1's rewrite would overwrite 897 lines of
newer, verified material (including the 2026-11-22 drill evidence
and the tabletop exercise) with PR #9's older files. The delta
PR #9 carried is now in P1's set (see the table above). The founder
should close #9 as superseded, citing this check.

## Discrepancies and notes (not blockers)

- **RTO proposal changed 4 h → 48 h.** PR #9's spec proposed RTO
  ≤ 4 h wall-clock; P1's provisional targets are RPO 24 h / RTO
  48 h. Both are proposals, not commitments — the founder sets the
  targets. The change is recorded here so it is not mistaken for a
  typo; the founder should confirm which RTO he wants when he sets
  the targets.
- **P1 added a gap PR #9 never had:** GAP_REGISTER G-08
  (`render.yaml` validated by no gate). That gap is being closed
  separately (N-05/C-12: the local validation test exists; the CI
  job is a proposal).
- **Not verified in this check:** OPERATIONS.md's CI line ("Green
  on the last 3 runs") — GitHub Actions is billing-blocked per the
  repo's own notes, so that claim is unverified and was left
  untouched. It is outside PR #9's G-11 scope; flagging it here
  for the coordinator.
- PR #9's "What is NOT a gap" section (local tooling works, audit
  chain verifiable, procedures written) is also true of P1's set
  and is restated in P1's GAP_REGISTER "Closed / not gaps".

---

## Correction footer (RUNBOOK workstream, 2026-11-23 — appended, lines 1–71 untouched)

This file was carried onto this branch VERBATIM from `60e6e4e` (71 lines,
byte-identical) by the GAPS merge (`8f4ca03`). Its lines above are a historical
record and are NOT edited.

**Line 65 is WRONG:** "GitHub Actions is billing-blocked per the repo's own
notes" — false for this repo. CI run 45000173314 succeeded 2026-11-22
(re-verified live via `gh run list` 2026-11-23: completed/success, workflow CI,
2026-11-22T07:52:14Z; monitoring runs 45133053915 / 45062408101 also succeeding).
The billing-block note belongs to Elarigent, not PayableFix. OPERATIONS.md's CI
line ("Green on the last 3 runs") is therefore verifiable, not unverified — but
that re-verification is outside this correction; the claim is corrected here,
not the line above. The wrong line still ships in the canonical tree `60e6e4e`;
correct it when the file is next touched on the code line. Do not re-open the
tree for it. Recorded in `FINAL_CANONICAL_RELEASE_RUNBOOK.md` Appendix A
(item A-2), `FINAL_RELEASE_APPROVAL_PACKAGE.md` §12/R-13, and
`FINAL_RELEASE_GO_NO_GO.md` §7 item 1.
