**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. N-13 is since closed; area 1 is 93 (79.28, still 79% rounded) and readiness is 69%. The recommendation remains NO-GO for the broader release (§23).

---

# PAYABLEFIX — FINAL PRE-RELEASE VERIFICATION AND REMAINING-WORK REPORT

**DRAFT — for the coordinator to verify and deliver as the final
version. Status: 2026-11-23, Wave 4 (Preflight). Nothing in this
report merges, deploys, publishes, or spends anything. The
recommendation is NO-GO (§23).**

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION (Founder
Master Directive 2026-11-23 ~14:33 PKT; founder order 2026-11-23
15:56 PKT for the Wave 2 + Wave 3 master completion directive — this
report is the Wave 4 final-documents delivery under that program).
**Base:** `main` @ `23d622d` (RC-3, released 2026-11-22 ~00:19 PKT),
verified first and last, unchanged throughout. **Standing rules:**
$0; no merge, no deploy, no hosted change, no spending, no Netlify
preview, no customer/prospect contact, no real customer data, no
hosted financial actions; financial-action hold ACTIVE.

---

## (1) Starting overall completion: 79%

The program started from the 24% program close: overall **79%**,
remaining **21%** (eng 4 / founder 12 / customer 3 / infra 2),
core **86%**, readiness **68%** (software-only), first-customer
path **61%**. The Final 21% program (Phases 15–16, on `ae0e757`)
left the overall at 79% (79.38), core 86%, readiness 69%,
path 61%.

## (2) Final evidence-based completion: 79% (79.13)

Overall **79%** (79.13 — UNCHANGED rounded), core **86%** (86.125),
readiness **68%** (68.22, software-only), first-customer path **61%**
(60.67). Three areas moved −1 on preflight evidence: area 1
Financial security 93→92 (Gate B HIGHs G-B1/G-B2), area 8 CI &
DevOps 82→81 (G-B3 registration gap), area 10 Ops 72→71 (N-15
monitoring defect). Nine areas unchanged. Full arithmetic with the
CORRECTED executed weights `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]`
(reproducing 7,876 → 7,938 → 7,913): `FINAL_COMPLETION_SCORECARD.md`.
The printed weight column in the Final 21% scorecard never
reproduced its own figures (8,111 vs published 7,876) — corrected
in this re-issue; no score changes because of it.

## (3) Percentage remaining: 21%

Remainder **21%** split eng 4 / founder 13 / customer 2 / infra 2
(unrounded 3.73 / 13.07 / 2.33 / 1.87 over 45 actionable gaps;
rounded parts sum to 21). 94 gaps total: Completed 37,
Implemented-not-tested 7, Still missing locally 1,
Founder-blocked 28, Customer-blocked 5, Infra/budget-blocked 4,
No-longer-necessary 12. **0 of the original 89 gaps changed
status; 5 NEW gaps (N-12–N-16)** were found by the preflight
evidence. Full register: `FINAL_REMAINING_GAPS.md`.

## (4) Core software completion: 86% (86.125)

Mean of areas 1–8: 689/8 = 86.125 → **86%** (was 86.375 on
`ae0e757`). The core got better verified, not better scored: the
Gate G + G2 batteries ran clean on the exact canonical tree, the
rollback is proven, and the monitoring defect is fixed — while the
verification found three credited areas weaker than claimed.

## (5) First-paying-customer readiness: 68% software-only; 0 effective real-data readiness

Readiness **68%** (68.22 — down from 69%) measures code, tests,
docs, and local drills only. **Effective real-data readiness stays
0** until the hosted recovery gate passes (FR-01): a hosted backup
taken and restored on the hosted database, with the audit chain
verified. **Real-data permission stays CLOSED.** No real invoices,
no real ERP, no real customer data, no charges — until FR-01 passes
AND FR-02/FR-03 are approved AND post-merge CI is green AND the
founder lifts the hold (FR-05).

## (6) Number of remaining actionable gaps: 45

Of 94 gaps, **45 are actionable**: 7 implemented-not-tested + 1
still missing locally (N-13, the G-B2 corrective migration) + 28
founder-blocked + 5 customer-blocked + 4 infra/budget-blocked.
37 are completed + verified; 12 are no longer necessary for the
first paying customer (with justification each).

## (7) Exact final application SHA and tree

**`work/preflight-gate-g` @ `60e6e4e`**
(full `60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`),
**tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`**.
It is `ae0e757` + Gate B (migration `20261123120001` + 14 tests +
registration) + Gate C (monitoring allowlist + 7 tests) + the Gate G
fixes in `60db429` (G-01 monitoring post-deploy value
`20261123120000` → `20261123120001`, EXE001, format nit) + the Gate G
test-verification record (`60e6e4e`). Diffs verified by Wave 4:
`ae0e757..4eab8b7` 12 files +1845/−5; `4eab8b7..60e6e4e` 4 files
+290/−18; `ae0e757..60e6e4e` 13 files +2117/−5. `ae0e757` is
SUPERSEDED as the release candidate — do not approve it. The Gate G2
confirmation doc lives on `work/preflight-gate-g2` @ `31f1381`
(tree `04d3d454…`) — referenced, NOT merged into the release tree.

## (8) Exact documentation SHA and tree

**Branch `work/preflight-final-docs`** (from
`work/24pct-final-deliverables` @ `0e3322a`, tree `e7062b3f…`).
**Tip SHA + tree: recorded in the push log
`~/workspace/preflight-final-logs/finaldocs/03-push.log` at push
time — the coordinator fills the exact values here when delivering
the final version.** (This draft was written before the final push;
the handoff `NEXT_SESSION_HANDOFF.md` §1 points at the same log as
the authority for the tip SHA.) The docs branch carries the
16-artifact final set (§19 of the coordinator brief) and supersedes
the Final 21% 14-doc set naming `ae0e757` / `9b80d9f`.

## (9) Whether scratch merge reproduction passed: YES

**Gate A: PASS.** From-`main` scratch reproduction of the full
staged sequence: **10/10 stages tree-identical** to their recorded
references; every stage's full-tree diff empty; final tree
`a61139be…` — the exact tree of `ae0e757` (826 files vs 826).
Branch `work/preflight-gate-a` @ `ea2d8bd`. Record:
`FINAL_STAGED_MERGE_REPRODUCTION.md`; logs
`~/workspace/preflight-final-logs/gate-a/`.

## (10) Whether migration security review passed: PASS WITH FINDINGS

**Gate B: PASS with findings.** Branch `work/preflight-gate-b` @
`9f45da1` (tree `7c3fdf86…`). **G-B1 HIGH found + fixed:** the P6-01
function `membership_for_user` would have been invocable by hosted
`anon`/`authenticated` via PostgREST RPC (a cross-tenant role/limit
oracle) — fixed by corrective migration `20261123120001` (sha256
`7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`;
`20261123120000` byte-identical, sha256 `3964d3cf…`, not edited).
**G-B2 HIGH pre-existing NOT fixed:** sibling `auth_user_by_id`
ALREADY carries `anon` + `authenticated` EXECUTE on the hosted
pilot today — a live unauthenticated id/email oracle (proacl
verified read-only 2026-11-23); needs the separate
founder-authorized corrective migration (FR-40 / N-13).
**G-B3 fixed:** both migrations now in all 4 registration lists.
Gate B tests **14/14**. Residuals R-1–R-5 LOW/INFO. Records:
`FINAL_MIGRATION_SECURITY_REVIEW.md`,
`FINAL_HOSTED_MIGRATION_PROCEDURE.md`; logs
`~/workspace/preflight-final-logs/gate-b/`.
**The §11 "no HIGH-confidence vulnerability" verdict is SUPERSEDED
for the function-ACL surface** — §11's F-14 row took the
revoke-from-PUBLIC at face value and never checked the hosted proacl.

## (11) Whether monitoring compatibility is fixed: YES

**Gate C: PASS + G-01 correction verified live.** Branch
`work/preflight-gate-c` @ `816bf8c` (tree `9e0bb5d6…`; fix commit
`90d96de`). The `monitoring.yml` assertion now accepts exactly
`{v1+v2-applied, 20261123120001_membership_lookup_revoke_anon.sql}`
— the post-deploy value corrected from `20261123120000` by Gate G
defect **G-01** (fix `60db429`). Gate G2 verified live:
ACCEPT (live value) / ACCEPT (`v1+v2-applied`) / REJECT
(superseded `20261123120000`). Record:
`FINAL_MONITORING_COMPATIBILITY_REPORT.md` (corrected in Wave 4);
logs `~/workspace/preflight-final-logs/gate-c/`. Follow-up owed
once the deploy is confirmed live: narrow the allowlist to the
filename only.

## (12) Whether complete rollback rehearsal passed: YES (Git)

**Gate D: ROLLBACK PROVEN (Git)** for `4eab8b7` (proof `b957744`,
tree `78316c03…`; 116 commits, 13 first-parent reverts, zero
conflicts) and **delta PROVEN for `60e6e4e`** (proof `3e508b4`,
tree `78316c03…`; 118 commits, 15 first-parent reverts, zero
conflicts). Hosted redeploys NOT executed; preserved deploy IDs:
Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`, Render
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Migrations persist across
Git rollback; DROP documented, never executed hosted. Records:
`FINAL_ROLLBACK_REHEARSAL.md` + `FINAL_ROLLBACK_REHEARSAL_DELTA.md`;
logs `~/workspace/preflight-final-logs/gate-d/` and `gate-d2/`.

## (13) Full API, web, E2E, Docker and recovery results

**Gate G battery on `4eab8b7`** (logs
`~/workspace/preflight-final-logs/gate-g/`): API **500 passed / 2
skipped / 0 failed** (48:23, exit 0); web vitest **145/145**
(23 files); tsc 0 errors; ESLint 0; `pnpm build` exit 0, 11 routes;
E2E run 2 **57/57** (27.0m, exit 0 — run 1 interrupted by a runtime
restart); ruff lint-scope 0; `ruff format --check` exit 0 after
fix; mypy 0 issues / 42 files; secret scan 0 matches; pip-audit
PASS; **npm audit BLOCKED** (egress proxy 403 — not a PASS);
Docker buildah exit 0 + fail-closed (exit 1 + guard) + healthy
`/health` ok + app-role confirmed; monitoring assertion FAILED on
`4eab8b7` (G-01) and was fixed in `60db429` and verified live;
9 migrations clean (empty scratch DB, idempotent re-run);
backup + restore drills PASS (9 migrations, 21 tables, 21 policies,
audit chain intact 137 events, RLS ALL PASS).

**Gate G2 confirmation battery on `60e6e4e`** (logs
`~/workspace/preflight-final-logs/gate-g2/`): API **501 passed / 2
skipped / 0 failed** (37:14, exit 0 — +1 is the new
`test_superseded_schema_version_rejected`); web **145/145**; tsc 0;
ESLint 0; build exit 0; E2E **57/57 FIRST run** (25.5m, exit 0);
ruff format exit 0 (98 files); mypy 0/42; secret scan 0; pip-audit
PASS; **npm audit BLOCKED** (egress proxy 403 `policy_denied`);
Docker PASS (image `299691715d3e`, 561 MB; fail-closed; healthy
`/health` with `schema_version` `20261123120001…`; app-role
confirmed; monitoring ACCEPT/ACCEPT/REJECT); 9 migrations clean;
drills PASS. **ZERO failures.** Full records:
`FINAL_TEST_VERIFICATION.md` +
`FINAL_TEST_VERIFICATION_CONFIRMATION.md`.

**Recovery:** local backup + restore drills PASS on the
9-migration tree (Gate G/G2, step 7 ALL PASS). Hosted backup +
restore: NOT performed, capability NOT VERIFIED (FR-01 open).

## (14) Hosted CI status: NEVER RUN

**No hosted CI has run on any candidate tree.** Branch pushes
trigger nothing (push triggers are `main`-only); the only pre-merge
route would be a PR — rejected, because a PR would build an
unapproved Netlify deploy preview. `workflow_dispatch` cannot gate
the first merge that introduces it (the workflow must be in the
default branch; `main`'s `ci.yml` has no dispatch trigger).
Post-merge CI is therefore the first hosted-CI run of this tree and
is a **hard gate before any deploy**: all 7 required jobs (CI 5 +
docker-smoke 2) must conclude success+completed on the merge SHA
(`FINAL_CI_RELEASE_GATE.md`, §10). Branch protection is a
procedural substitute only (GitHub 403 on the free private repo).
**Do NOT claim hosted CI as green.** GitHub Actions is NOT
billing-blocked for this repo (CI run 45000173314 succeeded
2026-11-22).

## (15) Netlify publishing-lock verification status: NOT RE-VERIFIED

**FR-34 is open and is a release blocker.** Last verified read-only
observation: **2026-11-21 ~01:41–01:43 PKT** (badge present,
"Publishing is locked to this deploy", published deploy `6aff0d15`
@ `e79a952`). The RC-3 "auto-publishing stays LOCKED" wording is
carried forward from that observation, NOT a fresh verification.
It cannot be re-verified from this environment (no Netlify CLI, no
connector, no dashboard access). Founder dashboard action:
site `payablefix` → Deploys — the published deploy
`6b01eda00da4112d6b93b5c8` must show the "Auto Publishing Locked"
badge and "Publishing is locked to this deploy". If the badge is
absent: STOP — do not merge.

## (16) Netlify credit balance verification status: NOT FRESHLY VERIFIED

Last verified balance: **192.8/300** (2026-11-22 00:42 PKT; 107.2
consumed, period Nov 15 – Dec 14, 2026; Free plan $0.00, no payment
method). **NOT freshly verified** — re-read the dashboard before
publishing. One publish costs a flat **15 credits** (projected
~177.8 after one publish).

## (17) Hosted migration application-channel status: UNDECIDED (D-9, open)

**FR-39 (new decision, separate from FR-02).** Option A —
Supabase SQL Editor — **works as written today** (RECOMMENDED):
paste each file's entire contents (sha256-verified) into the
dashboard SQL Editor as `postgres`, in order, then record both
files in `public.schema_migrations` by hand. Option B —
`scripts/validate-hosted-supabase.sh` apply mode — **BLOCKED as
written** (local-dev-only stub). `scripts/db-migrate.sh` must NEVER
be used against hosted (hardcoded `127.0.0.1`, local databases,
local superuser password). The two files, in order:
(1) `20261123120000_decider_membership_lookup.sql`, sha256
`3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a`;
(2) `20261123120001_membership_lookup_revoke_anon.sql`, sha256
`7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`.
Hosted state verified read-only 2026-11-23: project
`ap-invoice-pilot` (`aizmwpvdherbyuznpzur`, ap-southeast-1, Free,
`ACTIVE_HEALTHY`); 6 migrations applied (all 2026-11-15
13:16–13:17 UTC); `20261114130000_auth_stub.sql` correctly NOT
applied; `membership_for_user` does not exist hosted yet. Until
the founder picks a channel, NEITHER migration can be applied
hosted — and the new backend REQUIRES both first (every ERP post
500s without them). Full procedure:
`FINAL_HOSTED_MIGRATION_PROCEDURE.md`.

## (18) Exact remaining release blockers

1. **FR-02 NOT approved** (founder 2026-11-23 ~14:33 PKT).
2. **FR-03 NOT approved** (same ruling).
3. **FR-39 (D-9) open** — hosted migration channel undecided.
4. **FR-34 NOT re-verified** (last 2026-11-21).
5. **Hosted CI never run** — post-merge CI is a hard gate.
6. **G-B2 live oracle open** (FR-40 / N-13) — live on hosted today.
7. **FR-01 hosted backup/restore open** — effective real-data
   readiness 0.
8. **Netlify credits NOT freshly verified** (192.8/300, 2026-11-22).
9. **Release HOLD in force** (FR-05).

Items 1–5 + 8 block THIS release. Items 6–7 do not block the code
release (synthetic pilot, hold in force) but DO block any real-data
use. Full table with what clears each:
`FINAL_RELEASE_GO_NO_GO.md` §2.

## (19) Exact founder approvals needed

Separate one-line replies, in this order (do not bundle):

1. `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8`
2. `FR-02: approve merge + deploy of 60e6e4e (Gate G + G2 verified, rollback proven)`
3. `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check` (or `(b) fix apply mode first, then authorize` / `defer`)
4. `FR-03: approve merge of work/preflight-final-docs (tip SHA per handoff); vehicle = this branch (PR #6 superseded)`
5. FR-35 recorded at smoke time: `bogus-login probe run, 403 as expected, log lines only, no audit event`

Then, on their own tracks (not release blockers for the code):
FR-01 (hosted backup/restore), FR-04 (Pro $25/mo — PITR is a
separate $100/mo add-on; Pro + 7-day PITR ≈ $125–130/mo), FR-38
(admin scope — §11 recommends (C) interim deferral of new Admin
memberships), FR-40 (G-B2 corrective migration), FR-05 (hold lift
— only after the FR-27 checklist is met). **39 open decisions
total** (FR-01–FR-40, FR-25 closed): `FOUNDER_DECISION_REGISTER.md`.

## (20) Exact customer-validation actions needed

**0 verified interviews, 0 contacts, 0 commitments.** The founder
leads prospect conversations personally — the agent never conducts
outreach, contacts a prospect, or interviews a customer. Actions
needed (founder-led, §17):

1. Lead the **10 + 5 discovery interviews** (FR-13) using the
   inlined checklists in `FIRST_PAYING_CUSTOMER_PLAN.md`
   (§6.4, §6.5, §5.14, §B-3a); record every response in
   `CUSTOMER_VALIDATION_TRACKER.md` (currently empty — all
   response fields blank, as they must be until real interviews
   happen).
2. Decide the **6–8-week pilot** recommendation (founder decides).
3. Run acceptance tests **T-1–T-10**; staged onboarding Stages 0–7
   with a **hard real-data stop at Stage 3**.
4. Decide **pricing** (all PROPOSED with amounts blank — no price
   exists yet) and **paid-pilot terms** (FR-11), **first target ERP**
   (FR-12), and **pilot terms: DPA / privacy / retention / deletion
   + counsel** (FR-10).
5. Decide **INV-2026-207 disposition** (FR-14; still open/undecided).

Nothing in this program counts as customer evidence. No interview,
contact, or commitment may be invented, inferred, or back-filled.

## (21) Actual production state

**Unchanged throughout.** `main` @ `23d622d` (RC-3, merge PR #18);
Netlify deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` (published
2026-11-22 ~00:19 PKT); Render deploy `dep-dc0jj5m1egvs7385fp1g` @
`804e36f`, `/health` ok. Hosted denominators (SELECT-only, unchanged):
24 invoices, 15 exceptions (9 open), 6 approvals, 2 memberships,
81 audit events; INV-2026-207 open/undecided. Old Render service
`ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) still exists (failed,
not running) — disposition owed (FR-23). Two pilot users only,
synthetic data only, mock ERP only. Financial-action hold ACTIVE.

## (22) Cash spending and credit usage

**$0 spent.** $0 money in this program and in the whole preflight;
no paid tier, no paid API, no payment method on any service. Netlify
credits: **192.8/300 remaining as of 2026-11-22 00:42 PKT (NOT
freshly verified)** — 107.2 consumed, 7 production deploys / 105
credits, period Nov 15 – Dec 14, 2026; the 15-credit RC-3 deduction
posted. One release publish costs 15 credits (projected ~177.8).
No other credit consumption in this program (all commits carry
`[skip netlify]`; no preview was built).

## (23) Recommendation: NO-GO

**NO-GO. Do not merge, deploy, or publish.** The code tree is the
best-verified tree this program has ever produced — Gate A 10/10,
Gate B findings fixed where fixable, Gate C + G-01 verified live,
Gate G 500/2/0 and Gate G2 501/2/0 with ZERO failures, E2E 57/57
first run, rollback PROVEN — but the release is blocked on founder
decisions and founder-side checks that no battery can close:
FR-02/FR-03 not approved (founder 2026-11-23 ~14:33 PKT, release
HOLD), the hosted migration channel undecided (FR-39), the Netlify
lock not re-verified (FR-34), hosted CI never run, the G-B2 live
oracle open (FR-40), the hosted backup gate open (FR-01), and the
credit balance not freshly verified.

**Exact conditions that would change it to GO** (all of them, in
order — no partial GO exists):

1. FR-34 passes (lock re-verified in the dashboard, recorded).
2. FR-02 approved naming `60e6e4e`.
3. FR-03 approved naming `work/preflight-final-docs` (tip SHA per
   the handoff).
4. FR-39 approved naming the channel (Option A recommended) and
   authorizing BOTH migrations hosted, in order, with the proacl
   re-check.
5. Staged merges land on `main`; tree-equality check passes
   (merged tree == `60e6e4e` tree, byte for byte).
6. Post-merge CI green on the merge SHA (all 7 required jobs
   success+completed).
7. Both migrations applied hosted; `/health` reports
   `20261123120001_membership_lookup_revoke_anon.sql`; hosted
   proacl re-check passes.
8. Render redeploy, then Netlify publish (15 credits; balance
   re-read first), then release smoke (FR-35 recorded).
9. The hold (FR-05) stays in force after the release — the demo
   stays synthetic-only until FR-01 passes and FR-05 is separately
   lifted.

If any step fails, the verdict returns to NO-GO at that step: stop,
report, do not deploy.

---

## Sources (all coordinator-verified; re-read by Wave 4)

- Gate A: `work/preflight-gate-a` @ `ea2d8bd` — logs
  `~/workspace/preflight-final-logs/gate-a/`.
- Gate B: `work/preflight-gate-b` @ `9f45da1` — logs
  `~/workspace/preflight-final-logs/gate-b/`.
- Gate C: `work/preflight-gate-c` @ `816bf8c` — logs
  `~/workspace/preflight-final-logs/gate-c/`.
- Integration: `work/preflight-integration` @ `4eab8b7` — logs
  `~/workspace/preflight-final-logs/integration/`.
- Gate G: `work/preflight-gate-g` @ `60e6e4e` — logs
  `~/workspace/preflight-final-logs/gate-g/`.
- Gate G2: `work/preflight-gate-g2` @ `31f1381` — logs
  `~/workspace/preflight-final-logs/gate-g2/`.
- Gate D / D2: `work/preflight-gate-d-scratch` @ `009a7c4`,
  `work/preflight-gate-d2-scratch` @ `de7fc5e` — logs
  `~/workspace/preflight-final-logs/gate-d/`, `gate-d2/`.
- §15 gaps: `work/preflight-gaps15` @ `a0967e4` — logs
  `~/workspace/preflight-final-logs/gaps15/`.
- §11: `work/preflight-sec` @ `550c480`; §12: `work/preflight-erp`
  @ `995f9f9`; §14: `work/preflight-backup` @ `49d27d2`; §17:
  `work/preflight-customer` @ `adeaaf0`; §10: `work/preflight-ci`
  @ `ba8e4a0`.
- Wave 4 (this package): `work/preflight-final-docs` (tip SHA +
  tree in `~/workspace/preflight-final-logs/finaldocs/03-push.log`).
