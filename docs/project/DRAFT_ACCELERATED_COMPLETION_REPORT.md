**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. Item (15)'s GO conditions are now met (FR-41 (a) + FR-39 channel given; `02` applied hosted; proacl re-checked; `/health` still `v1+v2-applied`; smoke passed); item (16), the broader release, is still NO-GO.

---

# PAYABLEFIX — ACCELERATED COMPLETION AND RELEASE DECISION REPORT

**Program:** PayableFix — Accelerated Completion (founder directive
2026-11-23 ~23:58 PKT, milestone-based execution).
**Status:** DRAFT — prepared by workstream FINALDOCS (Wave 4,
`work/fr40-finaldocs`); the coordinator verifies and delivers the
final version. **Date:** 2026-11-24.
**Verdicts (two separate verdicts — do not combine):**
**(15) security hotfix: NO-GO. (16) broader release: NO-GO.**
Both verdicts are NO-GO because founder authorization is missing,
not because the engineering is unverified — the local work is done
and green; the hosted steps are not authorized and not done.

**How to read this report:** every item states what is EVIDENCE
(a verified run, a named commit, a named file) and what is NOT.
Section (A) is completed engineering work. Section (B) is ready but
awaiting permission (exact commits/migration files named). Section
(C) is founder decisions needed now. Section (D) is external
dependencies. Section (E) is commercial progress (real interviews /
commitments / paid pilots — all zero). Nothing planned is counted
as completed, no local hotfix is counted as remediated live, no
candidate is counted as deployed, and no prepared tracker is
counted as validation.

---

## (1) Starting completion: 79%

At the founder's 2026-11-23 ~23:58 PKT directive, PayableFix stood
at **79%** (7,913/100 = 79.13; weighted scorecard, executed weights
`[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]`), core **86%**
(689/8 = 86.125), readiness **68%** (68.22, software-only),
first-customer path **61%** (60.67), effective real-data readiness
**0**. Hold ACTIVE. Production: Netlify `6b01eda00da4112d6b93b5c8` @
`23d622d`; Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. 94 gaps
(37 completed / 5 implemented-not-tested / 0 still missing locally /
31 founder-blocked / 5 customer-blocked / 4 infra-blocked / 12
no-longer-necessary). 40 open founder decisions (FR-01–FR-41,
FR-25 closed). 0 customer interviews.

## (2) Final evidence-based completion: 79% — UNCHANGED

**The weighted scorecard is UNCHANGED: 79% (79.13), core 86%
(86.125), readiness 68% (68.22), first-customer path 61% (60.67),
effective real-data readiness 0.** Wave 4 closed **0 gaps** and
moved no score — it is a documentation workstream: it verified,
reconciled, and finalized the evidence for work other workstreams
already did, and ran no test (Rule B). The milestone scorecard
(`FINAL_COMPLETION_SCORECARD.md`) records what the weighted number
cannot:

| Milestone | Status |
|---|---|
| M-1 FR-40 hotfix verified-local | **YES** (hosted remediation NOT done) |
| M-2 Engineering gaps completed + verified | **0** (N-13 moved to founder-blocked, not Completed) |
| M-3 Canonical release (final hotfix tree passes mandatory gates) | **YES — local gates only** |
| M-4 Production release | **NOT deployed** |
| M-5 Hosted recovery demonstrated | **NOT demonstrated** |
| M-6 Customer discovery | **0/10 interviews** |
| M-7 Customer validation | **0/5 interviews** |
| M-8 Paid pilot | **No commitment** |

## (3) Remaining: 21%

**21% remains** (current split: eng 2 / founder 14 / customer 2 /
infra 2 — the §15 header line "eng 4 / founder 13" is history; the
current split follows the GAPS/GAPS2 bucket moves: N-12, N-15, N-13
→ founder-blocked). The remainder is dominated by founder decisions
(14) — the engineering is the smallest part of what is left. What
would move the number: FR-41 (a) + FR-39 channel + hosted proacl
re-check closes N-13 (the first gap closed since the Final 21%
program); FR-01 passing closes the hosted-recovery gaps; the first
verified interview moves the five customer-blocked gaps.

## (4) Engineering gaps actually closed in this program: 0

**0 gaps closed.** No gap changed status in the Final 21% /
Accelerated Completion work. The work that was completed is
verification and preparation, not gap closure:
- GAPS2: monitoring allowlist fix 001→002 (D-GAPS2-1) — closes no
  register gap; N-13 moved to founder-blocked.
- MIG4: migration inventory complete (10 files / 6 applied / 3
  awaiting / 1 stub); sequence 82/82; MIG4-01 resolved by the
  GAPS2 fix; MIG4-02/03 recorded as observations.
- FR-40: hotfix built + tested locally (see item 5) — the gap
  closes only when the hosted application + proacl re-check pass.
- FIN (217/0, 16 safeguards PASS), NPM (CONDITIONAL — pnpm audit
  BLOCKED), ERP (46/46) — audits, not closures.

## (5) FR-40 status: verified locally, NOT remediated hosted

**Status: the hotfix is ready; the live vulnerability is still
open.** The function `auth_user_by_id` is a SECURITY DEFINER
function with an `anon`/`authenticated` EXECUTE grant — an oracle
that lets any unauthenticated caller test whether an arbitrary UUID
is a registered user (G-B2, HIGH). Hosted proacl confirmed fresh
2026-11-23: `{postgres, anon, authenticated, service_role,
ap_invoice_app}`.

**Exact hotfix candidate (battery-verified):**
`work/fr40-final` @ `4d21cad`
(`4d21cadcbaec4612cf1650f51052d8eb794df227`), tree
`e4ba3cde0f36648cdbddeaa3a584887b6dddc58a`.
File source (what the operator pastes/checks): `5c57797`
(`5c5779746b55c82b63b19f0c9ab8eccc609773f1`), tree
`3c07117b089ec99ddc58fbe88ed01441419420d4`.
Branch tip (record only, docs-only delta): `307c548`
(`307c54870459c1c13468c88d44ecc03e10dda5bd`), tree
`e6030d7fcdb516dcf92ad4be24bc8252ca63fec3`.
The three trees differ ONLY in docs — `4d21cad` is the tested one.

**Migration:** `20261123120002_auth_user_by_id_revoke_anon.sql`
(54 lines, sha256
`f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481`).
**Local evidence:** FR-40 suite 10/10 (RED 2 failed/8 passed →
GREEN 10/10); focused regression 81/0; full API 510/3/0; E2E auth
17/17 clean rerun; Wave 3 battery on `4d21cad` green (see item 7).
**Standalone verdict: YES** (no code change, no dependency on
`20261123120000`/`01`). **Hosted application: NOT authorized**
(founder 2026-11-23 20:28 PKT — prepare locally approved, apply
hosted not yet authorized). §2.4 audit: no other genuine exposure.

## (6) Release candidate: SHA + tree

**Broader release (Path R):** `work/preflight-gate-g` @ `60e6e4e`
(`60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`), tree
`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`.
Gate A PASS (staged-merge reproduction 10/10 tree-identical);
Gate D rollback PROVEN via `3e508b4` (tree `78316c03…` = main tree;
15 reverts, 0 conflicts); Gate G2 501/2/0 + E2E 57/57 first run.
**Do NOT add anything to `60e6e4e`** — a change invalidates the
Gate D proof and the Gate G battery.
**Docs (FR-03):** `work/fr40-finaldocs` (tip SHA + tree per the
push log `~/workspace/fr40-final-logs/finaldocs/` and the Wave 4
coordinator delivery — a doc inside a commit cannot name that
commit's own future SHA).

## (7) Required test results (all carried, none re-run in Wave 4)

| Suite | Result | Notes |
|---|---|---|
| API (Gate G2, `60e6e4e`) | **501/2/0** | PASS |
| API (Wave 3 battery, `4d21cad`) | **511/3/0** | PASS; run 1 SIGTERM-interrupted ~19:59 UTC at ~42%, 0 failures — clean rerun 42:47 |
| Web vitest (both) | **145/145** | PASS |
| E2E (Gate G2) | **57/57 FIRST run** | PASS |
| E2E (Wave 3 battery) | **57/57** | PASS; run 1 SIGTERM-interrupted ~21:50 UTC (41 passed / 4 timeouts / 12 never ran) — all 4 timeouts passed on rerun (environmental) |
| FR-40 focused | **10/10, 81/0** | RED→GREEN |
| E2E auth | **17/17** | Clean rerun |
| MIG4 sequence | **82/82** | PASS |
| Docker (buildah) | **PASS** | Image `ce3abcc976da…`, 561 MB; fail-closed exit 1; healthy `/health` |
| Backup + restore drills | **PASS** | Dump sha256 `82ef49d5…`, 21 tables, audit chain 137 events, RLS ALL PASS |
| Rollback (Phase 16) | **PASS** | RED→GREEN→RED→GREEN |
| Ruff / mypy / secret-scan / pip-audit | **Clean** | |
| npm audit | **BLOCKED** | Egress proxy 403 `policy_denied` — never PASS. Alternate audit: 11 advisories / 12 findings; prod postcss 2 HIGH + 2 moderate, not exploitable (CONDITIONAL) |

## (8) Hosted CI status: NEVER RUN

**Hosted CI has never run on any candidate tree.** The CI gate is
procedure-only (`FINAL_CI_RELEASE_GATE.md`): 7 required jobs (API,
Web, E2E, Docker, Security, Migration, Docs) are defined, but no
run exists. `workflow_dispatch` cannot gate the first merge that
introduces it (the workflow must be in the default branch; main's
`ci.yml` has no dispatch trigger); CI triggers are push-to-main +
PRs only. Branch protection required-checks enforcement 403'd in
preflight (unenforceable). **Post-merge CI green on the merge SHA
is a hard release gate — it has not happened and cannot be claimed.**

## (9) Security + recovery blockers

- **G-B2 (HIGH, live):** `auth_user_by_id` anon/authenticated
  EXECUTE oracle — see item (5). Closes only with FR-41 (a) +
  FR-39 channel + hosted proacl re-check.
- **Hosted backup: DOES NOT EXIST.** No hosted backup, no restore
  drill, no PITR (FR-01 open; FR-04 spend decision owed: Pro
  $25/mo does NOT include PITR — PITR is a $100/mo add-on; Pro +
  7-day PITR ≈ $125–130/mo). Effective real-data readiness is 0
  until this gate passes. Local drills pass on synthetic data only.
- **Financial-action hold: ACTIVE** (FR-05 — prohibited until
  gates pass; a separate founder decision, not part of the release).
- **Session security (FR-16/FR-19):** `ap_token` not HttpOnly, no
  JWT revocation, client-side-only route protection, a timing
  oracle — residuals from the Final 24% program, still open.
- **Admin role (FR-38):** broad by design; §11 recommends (C)
  interim deferral of new Admin memberships.
- **S-01 (FR-24):** password-literal location still owed as a
  founder decision (literal verified in `scripts/db-start.sh:8`
  and `scripts/db-migrate.sh:8`; value never reproduced in docs).
- **Netlify lock (FR-34):** last verified 2026-11-21 ~01:41–01:43
  PKT — STALE; must be re-verified by the founder before any merge.
- **FR-40 standalone verdict YES does not change the live state:**
  until the hosted application runs, the oracle is open.

## (10) Founder approvals needed immediately — Batch A

Only Batch A dominates immediate release preparation. Each item is
one decision with one recommended option, cost, and exact
authorization wording (`FOUNDER_DECISION_REGISTER.md` §1A).
Recommendations are NOT approvals.

| # | Decision | Recommended option | Cost / consequence |
|---|---|---|---|
| A-1 | **FR-41 (a)** — apply the prepared FR-40 hotfix hosted | (a) Authorize applying the prepared hotfix via the FR-39 channel, with proacl re-check | $0; closes G-B2 live; standalone, no code change |
| A-2 | **FR-39** — hosted migration channel | Authorize the channel + exact migration list (BOTH in order for Path R; `02` only for Path H) | $0; the channel decision is the only thing between the prepared migrations and the hosted DB |
| A-3 | **FR-34** — Netlify lock re-verification | Founder dashboard check before any merge | $0; 2 minutes; without it, a merge could publish an unverified build |
| A-4 | **FR-02** — app release (`60e6e4e`) | Approve merge + deploy of the verified tree | $0; deploys the verified candidate; does not lift the hold |
| A-5 | **FR-03** — docs release (this branch) | Approve merge of `work/fr40-finaldocs` @ tip SHA | $0; publishes the final docs as the record |

Batch B (before real customer data): FR-01, FR-04, FR-05, FR-16/
FR-19, FR-38, FR-10, FR-27, FR-13. Batch C (commercial/future):
pricing (FR-11), first ERP (FR-12), currency/FX (FR-06), credit
notes (FR-07), approved-invoice amendments (FR-09), ERP retry
policy (FR-31), hosted OCR (FR-26), remaining operational
refinements. 40 open decisions total (FR-01–FR-41, FR-25 closed).

## (11) Customer interviews completed: 0

**0 interviews. 0 contacts. 0 commitments.** No prospect has been
contacted, no interview has been conducted, no quote, score, or
number from any real person or company exists anywhere in the
program. The tracker (`CUSTOMER_VALIDATION_TRACKER.md`) is EMPTY
and was re-verified EMPTY in Wave 4. The plan is ready (10
discovery + 5 follow-up interviews; 10-question discovery script,
5-question validation script, buyer qualification checklist,
security-objection FAQ, ROI calculator, founder checklist for the
first five conversations — `FIRST_PAYING_CUSTOMER_PLAN.md`, M8
finalized). Interviews can begin before the production release —
founder-led, product honestly described as a synthetic-data pilot —
but they have not begun.

## (12) First-paying-customer readiness: plan ready, evidence zero

**Ready:** ICP, role question sets, outreach drafts, scorecard,
eligibility checklist, data/security/ERP requirements, success
measures, 6–8-week pilot timeline (subject to founder approval),
pricing hypotheses (clearly labelled UNAPPROVED), invoice-volume
assumptions (labelled, not measured), onboarding checklist, support
plan, conversion-to-paid criteria, data-processing/contractual
requirements, founder checklist for the first five conversations.
**Not ready:** no interview, no validated problem, no named buyer,
no budget signal, no security requirement tested, no DPA/terms
agreed (FR-10), no hosted backup (FR-01), no hold lift (FR-05).
**Honest statement:** the first paying customer is a plan with
zero evidence, not a pipeline. The next step is the founder
leading the first five conversations personally — nothing else
moves this number.

## (13) Actual cash + credits spent: $0, 0 credits

**$0 cash. 0 Netlify credits. $0 across the whole Accelerated
Completion program.** No paid tier, no payment method added, no
merge, no deploy, no publish, no hosted action of any kind.
Netlify credits: 192.8/300 last verified 2026-11-22 00:42 PKT —
NOT freshly verified (no Netlify CLI in env); projected ~177.8
after one 15-credit publish (arithmetic, not a verified balance).
The release itself costs $0 in credits beyond the 15-credit publish
and $0 in cash unless FR-04 (Pro $25/mo) or PITR ($100/mo add-on)
is approved — both are separate founder decisions, not approved.

## (14) Production state: UNCHANGED

**Production is unchanged from the pre-program baseline.**
Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d` (live app shell,
HTTP 200 re-verified 2026-11-24 ~03:22 PKT, 2.5 s). Render
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f` — `/health` TIMEOUT after
20 s on 2026-11-24 (0 bytes, HTTP 000): NOT verified up, NOT
verified down; consistent with Render free-tier sleep (the same
pattern was recorded in the Final 24% program; Wave 3 recorded
HTTP 200 with `schema_version: v1+v2-applied` on 2026-11-24).
**The Render re-check is owed at release time (release-smoke
step) — it is not claimed here.** Hold ACTIVE. No production
secret, env, or data change in this program.

## (15) Final security-hotfix GO/NO-GO: **NO-GO**

**NO-GO.** The hotfix is verified locally and the standalone
verdict is YES — but the live oracle is still open because the
hosted application is not authorized (FR-41 (a) + FR-39 channel,
Batch A). A local fix is not a live fix. The hotfix becomes GO
when: FR-41 (a) + FR-39 channel are approved; `02` is applied
hosted via that channel; the proacl re-check shows
`{postgres, ap_invoice_app, service_role}`; `/health` still
reports `v1+v2-applied`; smoke passes. Until then, NO-GO — and the
G-B2 exposure remains live, which is itself a reason to answer
Batch A promptly, not a reason to delay it.

## (16) Final broader-release GO/NO-GO: **NO-GO**

**NO-GO.** The broader release candidate (`60e6e4e`) is verified
locally — Gate A PASS, Gate D rollback proven, Gate G2 green —
but the release is not authorized and not executable as GO today:
FR-02/FR-03 were NOT approved (2026-11-23 ~14:33 PKT); FR-34 lock
verification is stale (2026-11-21); hosted CI has never run;
hosted migrations are not authorized (FR-39); hosted backup does
not exist (FR-01); the hold is ACTIVE (FR-05). The release becomes
GO when Batch A is approved in order, the staged merges land with
tree equality on merged `main`, post-merge CI is green on the
merge SHA, both migrations are applied hosted with the proacl
re-check, Render is redeployed, Netlify is published from the
lock-verified commit, and limited hosted smoke passes — with the
hold staying in force throughout. **The two verdicts are separate:
the hotfix (15) and the broader release (16) are authorized,
applied, and verified independently; neither implies the other.**

---

## (A) Completed engineering work

FR-40 hotfix built + tested locally (migration `20261123120002`,
10/10 + 81/0 + 510/3/0 + 17/17); Wave 3 battery green on
`4d21cad` (511/3/0, 145/145, 57/57, Docker + drills + Phase 16
rollback PASS); Gate G2 green on `60e6e4e` (501/2/0, 145/145,
57/57 first run); Gate D rollback proven (`3e508b4`); MIG4
inventory complete; GAPS2 allowlist fix; FIN/NPM/ERP audits;
runbook (two-path, Strategy A conditional); 16 final artifacts +
operator checklist + this report, on `work/fr40-finaldocs`.

## (B) Ready but awaiting permission

- FR-40 hotfix: `work/fr40-final` @ `4d21cad` / `e4ba3cde…`;
  migration `20261123120002` (sha256 `f92eceea…`) — needs FR-41 (a)
  + FR-39 channel.
- Broader release: `work/preflight-gate-g` @ `60e6e4e` /
  `d5db9edd…` — needs FR-02 + FR-34 + FR-39 + post-merge CI.
- Docs: `work/fr40-finaldocs` @ tip SHA (push log) — needs FR-03.
- Hosted migrations: `20261123120000…` + `20261123120001…`
  (Path R) / `20261123120002…` (Path H) — needs FR-39.
- Hosted backup/restore drill: prepared locally, needs FR-01 +
  FR-04 (spend) — NOT part of the release.

## (C) Founder decisions needed now

Batch A only (item 10): FR-41 (a), FR-39, FR-34, FR-02, FR-03.
Each is a separate one-line reply; a generic "ship it" authorizes
nothing. Batch B and Batch C are recorded in the register (§1A)
and are NOT needed for the release itself.

## (D) External dependencies

- Render free tier: sleep behaviour on `/health` (re-check owed
  at release time); no paid tier without FR-04.
- Supabase free tier: no automatic backups — manual dumps only;
  hosted migration application needs the FR-39 channel.
- Netlify: lock re-verification (founder dashboard) + 15 credits
  per publish; balance not freshly verified.
- GitHub Actions: not billing-blocked for this repo (CI run
  45000173314 success 2026-11-22) — but hosted CI has never run
  on a candidate tree.
- npm registry egress: 403 `policy_denied` — npm audit BLOCKED,
  never PASS.

## (E) Commercial progress

**Zero.** 0 interviews, 0 commitments, 0 paid pilots, 0 real
invoices, 0 real ERP connections, $0 revenue. The validation kit
(branch `docs/validation-kit`, commit `2f87084`, unmerged) is
accepted for research use; the tracker is EMPTY; the founder
leads the initial prospect conversations personally. No invented
interviews, feedback, demand, or willingness-to-pay exists in
this program.

---

## Discrepancies recorded in Wave 4 (for the coordinator)

1. **Execution-risk notice** on the baseline-verification exec
   (call id `call_01a20a80d4f370ff8c82b75f70361b43`) — flagged
   content (a read-only `git rev-parse` output) was not processed;
   recorded in `FINAL_EXECUTION_LEDGER.md`, the runbook Appendix
   A (A-20), and the baseline log; coordinator asked to confirm
   the scoping.
2. **Remainder split:** brief states §15 "eng 4 / founder 13";
   the scorecard's own GAPS/GAPS2 sections record the current
   split as eng 2 / founder 14. Wave 4 states the current split.
3. **`307c548` deleted four listed artifacts** (CI gate, rollback
   rehearsal, execution ledger, handoff) and the migration
   inventory exists only on `e171eb9` — Wave 4 carried the base
   `d30157b` versions and restored the inventory; no content lost.
4. **FR-03 self-reference:** this report and the other docs name
   the branch `work/fr40-finaldocs` + tip SHA per the handoff /
   push log + coordinator delivery, exactly like the preflight
   precedent — a doc inside a commit cannot name that commit's own
   future SHA.
5. **Render `/health` not re-verified** in Wave 4 (20 s timeout) —
   recorded as not-verified, not as an outage.

## Sources (detail, not repeated here)

`FR40_SECURITY_HOTFIX_PACKAGE.md` · `FR40_FUNCTION_PRIVILEGE_AUDIT.md` ·
`FR40_MIGRATION_TEST_REPORT.md` · `FINAL_TEST_VERIFICATION.md` ·
`FINAL_MIGRATION_INVENTORY.md` · `FINAL_CI_RELEASE_GATE.md` ·
`FINAL_ROLLBACK_REHEARSAL.md` · `FINAL_REMAINING_GAPS.md` ·
`FOUNDER_DECISION_REGISTER.md` · `FINAL_COMPLETION_SCORECARD.md` ·
`FINAL_EXECUTION_LEDGER.md` · `FINAL_CANONICAL_RELEASE_RUNBOOK.md` ·
`FINAL_RELEASE_APPROVAL_PACKAGE.md` · `FINAL_RELEASE_GO_NO_GO.md` ·
`FIRST_PAYING_CUSTOMER_PLAN.md` · `CUSTOMER_VALIDATION_TRACKER.md` ·
`FINAL_RELEASE_APPROVAL_CHECKLIST.md` · `NEXT_SESSION_HANDOFF.md` ·
`FINAL_INTEGRATION_RECORD.md` (carried battery record).
Logs: `~/workspace/fr40-final-logs/` (`fr40/`, `gaps/`, `gaps2/`,
`mig4/`, `runbook/`, `final/`, `fin/`, `npm/`, `erp/`, `finaldocs/`).
