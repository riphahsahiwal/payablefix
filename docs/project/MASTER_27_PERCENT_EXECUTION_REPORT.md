# PayableFix — Master 27% Execution Report

**Date:** 2026-11-22. **Program:** "Final 27%" — close the 27% gap between the
2026-11-18 completion score (73%) and a first paying customer.
**Base:** `main` @ `23d622d` (RC-3, released 2026-11-22; merge of PR #18).
**Branches:** all work on isolated branches; **nothing in this program was
merged to `main`, deployed, or charged.** Spend: **$0**.
**Status labels:** PASS / FAIL / PARTIAL / NOT RUN / BLOCKED / DONE-ON-BRANCH
(work complete and verified on its branch; only a founder merge approval
stands between it and `main`). "Implemented" means code or documentation
exists on a branch and its tests pass locally; "verified" means checked
against the evidence named in the section; "deployed" means running on the
hosted pilot — nothing new in this program is deployed.

## A note on the 33-section structure

**The 33-section structure of this report is reconstructed from the executed
scope because the directive's §24A 33-section list was not available in the
working context.** The coordinator searched the workspace on 2026-11-22
~23:52 PKT and did not find the §24A list. The 33 numbered sections below
therefore cover the program as it was actually executed — mandate, baseline,
method, environment, GAP reconciliation (classes A–F), the five workstreams,
both integration candidates, verification evidence, scorecard method, gates,
founder decisions including OPEN-1, the commercial path, risks, limitations,
what was not done, prohibitions, verdicts, next steps, and appendices —
rather than reproducing a list that could not be verified. If the §24A list
is produced later, this report should be re-checked against it section by
section; nothing here claims to follow it.

## 1. Executive summary

At the start of this program PayableFix stood at **73% complete** (weighted
overall, 2026-11-18 scorecard), with core software at 81%, real-customer
readiness at 62% (software completeness only), and the path to the first
paying customer at 55%. The 27% gap was classified in
`GAP_MATRIX_27_PERCENT.md` (commit `f376177`, 1,756 lines, 78 gaps:
A15 / B11 / C17 / D16 / E8 / F11).

This program executed five workstreams (P0 security, P1 reliability/ERP/
recovery/CI, P2 OCR/frontend/demo/policy, P3 commercial/ops/compliance,
DOCS metrics/perf/sweep) and two integrations (a code candidate merging
P0+P1+P2, and a docs candidate merging P3+DOCS). It closed no gap on `main`
— nothing merged — but it moved the work measurably on branches:

- **Security (P0):** 4 audit findings fixed with red-green proof (reject
  resurrection, posting over a rejection, exp-less stub tokens, approved-
  invoice correction 500), 22 new adversarial tests, full API 336/3/0.
- **Reliability (P1):** ERP-adapter-failure deadlock fixed, failed-post
  recording + same-key retry + permanent-failure guard, a local restore
  drill that PASSED (exit 0), `docker-smoke` trigger extended.
- **OCR/demo (P2):** a new 34-case scanned OCR eval on both engines
  (0 false auto-approvals), 5 frontend fixes, demo walkthrough +
  pre-flight checker, an 8-decision financial policy paper.
- **Commercial (P3):** 39 new files (38 docs + 1 log) — ops, compliance,
  commercial, sales package.
- **Docs/metrics (DOCS):** 6 core docs reconciled to RC-3, coverage
  re-measured (API 89%, suite 274 → 317 tests), performance measured
  (cold start 2.15 s; read-only GET medians 11–17 ms).

The recalculated score (same weights and method as the 2026-11-18
scorecard — see §21) is **76% overall**, core software **83%**,
real-customer readiness **65%** (software only), path to the first paying
customer **58%**. **24% remains**: ~13 points implementable engineering,
~7 points founder authorization, ~4 points real customer evidence
(GAP-count basis, §21).

**OPEN-1 is resolved (2026-11-22, §23):** the founder ruled Option A —
approved invoices are terminal for direct corrections. The new code
candidate `rc/27pct-code-candidate-a` @ `8dcb9a9` is fully green
(API 346/3/0, web 137/137, E2E 46/46, Docker gate green) and awaits
only the founder's merge/deploy approval naming that head. The docs
candidate is fully green (314/3/0 API, 129/129 web, 39/39 E2E, Docker,
scans) and is mergeable subject only to founder approval. The hosted
financial-action hold is still in force; INV-2026-207 is still open
and undecided; no real customer data was touched at any point.

## 2. Program mandate and scope

The founder-ordered "Final 27%" program: close the 27% between the
2026-11-18 score (73%) and a first paying customer, working locally on
isolated branches from `origin/main` @ `23d622d`, with verification before
completion claims, and with the standing boundaries — no merge to `main`,
no deploy, no PRs, no customer contact, no real customer data, $0 spend,
hosted data synthetic only, financial-action hold active.

Workstreams and owners (coordinator state, `~/workspace/
27pct-coordinator-state.md`):

| Stream | Scope | Branch | Head |
|---|---|---|---|
| GAP | 78-gap classification matrix | `docs/master-completion-report` | `f376177` |
| P0 security | Decision guards, adversarial tests, auth/session audit, CSP/cookies | `work/27pct-p0-security` | `b732cb9` |
| P1 reliability | ERP/reliability, backup/DR, CI triggers | `work/27pct-p1-reliability` | `f95a841` |
| P2 MVP | OCR eval, frontend fixes, demo, policy paper | `work/27pct-p2-mvp` | `15ad5e0` |
| P3 commercial | Ops, compliance, commercial docs | `work/27pct-p3-commercial` | `2319680` |
| DOCS metrics | Core-doc reconciliation, coverage, perf, sweep | `work/27pct-docs-metrics` | `6390453` |
| INT-1 code candidate | Merge P0+P1+P2 + full battery | `rc/27pct-code-candidate` | `031c68d` |
| INT-2 docs candidate | Merge P3+DOCS + full battery | `rc/27pct-docs-candidate` | `0b51182` |
| FINAL-DOCS | This report set (7 files) | `docs/master-completion-report` | (this commit) |

All branch SHAs above were re-verified by the final-docs agent with
`git ls-remote origin <branch>` on 2026-11-22; every SHA matched the
coordinator's record exactly. `main` is `23d622d` (verified the same way).

## 3. Baseline

**Code baseline.** `main` @ `23d622d` — merge commit of PR #18 (parents
`804e36f` + `90ea8ac`), the RC-3 release. Post-merge CI run 44939877740:
SUCCESS, all 5 jobs. Backend production code is `804e36f` (`apps/api`
tree identical between RC-3 and production — no backend redeploy was
needed for RC-3). Netlify production deploy `6b01eda00da4112d6b93b5c8`
(`main` @ `23d622d`); Render live deploy `dep-dc0jj5m1egvs7385fp1g`
@ `804e36f`.

**Score baseline (2026-11-18, `COMPLETION_SCORECARD.md`).** Weighted
overall 73% (7,306/100); core software (areas 1–8, unweighted mean) 81%;
real-customer readiness (gating areas 1, 2, 9, 10, 12, weighted) 62%
— software completeness only, with the hard-gate caveat that backup was
not implemented, so real-data readiness was effectively 0; path to the
first paying customer 55% (mean of 73, 30, and 62). Suite then: API
274 tests, coverage 89%; web 118–120 tests, coverage 80.7% statements.

**Hosted baseline (synthetic only; last verified in the RC-3 release
record, 2026-11-22 — NOT re-read during this program).** 24 invoices,
15 exceptions (9 open), 6 completed approvals, 2 memberships, 81 audit
events. INV-2026-207 (USD 342,694.42, `CURRENCY_MISMATCH`) open and
undecided. Hosted credit note CN-2026-001 (PKR −201,231.30) is a
legitimate credit note with no open exception. Netlify credits
192.8/300 (verified 2026-11-22 00:42 PKT; the 15-credit RC-3 deduction
posted late — see B-10, §8). Pilot approver limit PKR 500,000.00.

## 4. Method and evidence discipline

- **Verification before completion** (`verification-before-completion`
  skill): every number in this report set traces to a source file, log,
  or SHA named beside it. Workstream counts are quoted as FULL runs
  (whole suite) vs RERUNs (subset after a fix); a rerun never stands in
  for a full run. Where a source disagrees with itself or with another
  source, §28 records the discrepancy instead of silently picking a
  number.
- **Test-slot protocol:** one holder at a time for the shared test DB
  (`ap_invoice_test`) and ports 3000/8000. Vitest/ruff/mypy/eslint/tsc
  are slot-free. FINAL-DOCS held no test slot (docs only, no test
  suites run — per the task brief).
- **Red-green proof:** P0 and P1 both ran TDD red runs (failing tests
  first) before their fixes; P2 ran red-green on its frontend fixes.
  No test was weakened, skipped, or dropped to pass anywhere in the
  program; the single failing test on the code candidate (OPEN-1) is
  reported as a failure, not worked around.
- **Branch-only work:** every commit carries `[skip netlify]`; pushes
  were branch-only; no PR was opened; no merge to `main` was performed.
- **CI limitation (see §27):** `ci.yml` triggers on `main` pushes and
  PRs only, so branch pushes trigger no CI. All candidate verification
  in this program is LOCAL-only; there are NO CI run IDs for any
  27% candidate. This is recorded as a limitation, not hidden.

## 5. Environment and incidents

Four VM replacements bracketed or struck the program (recovery per the
documented repo procedure each time — `apt-get install postgresql-16`,
converge `.pgdata` ownership to the current `postgres` user, `bash
scripts/db-start.sh`; recorded in `~/AGENTS.md`):

| Incident | When | Effect |
|---|---|---|
| #10 | 2026-11-21 ~21:32 PKT (pre-program, RC-3 verification) | Binaries + user + /tmp wiped; recovered with new gotchas (uid 999 vs 103, `/var/run/postgresql` ownership) |
| #11 | 2026-11-22 ~00:42 PKT (program start) | Cluster killed; recovered by `chown -R postgres:postgres .pgdata` (uid 999 now canonical; `userdel` blocked by PactScope/p0 clusters) |
| #12 | 2026-11-22 ~01:33 PKT (mid-P1-verification) | Binaries + user wiped mid-FULL-run; the partial run was killed with no summary and was superseded by a clean re-run (see §14) |
| #13 | 2026-11-22 ~22:34 PKT (mid-INT-1) | apt PostgreSQL binaries wiped mid-task (also cut off a vitest run, which was discarded and re-run); `buildah` also wiped and reinstalled (1.33.7) |

No incident was an application defect. Each recovery was verified with
`check_test_env.py` (both DBs READY as `ap_invoice_app`). Lesson carried
forward: after any VM restart, verify PG binaries + `buildah` exist
before starting test work, not mid-run.

Other environment notes: the system Postgres cluster can shadow port
5432 after a replacement (stop it, do not delete its data); a worktree
without a root `.env` silently re-points the cluster-wide app-role
password (symlink the main checkout's `.env` first); `/tmp` is a 512M
tmpfs (keep `TMPDIR` under the worktree); the Docker daemon cannot start
containers on this VM (sandbox blocks `setns(2)`), so the local Docker
equivalent is `buildah --isolation=chroot --storage-driver vfs`.

## 6. GAP reconciliation — counts and method

The GAP matrix (`docs/project/GAP_MATRIX_27_PERCENT.md`, commit
`f376177`, 1,756 lines) classifies 78 gaps: A15 / B11 / C17 / D16 / E8 /
F11. This program's disposition of each gap is recorded in §§7–12.
Disposition labels used here:

- **A — no work needed:** already implemented + verified before the program.
- **DONE-ON-BRANCH:** the work is complete and verified on its branch;
  only founder merge approval (D-07) stands between it and `main`.
- **ADVANCED:** materially moved (evidence, implementation, or preparation)
  but not complete; the remaining step is named.
- **UNCHANGED:** no movement in this program; the gap stands as written.
- **DECIDED:** closed by a founder decision already made (do not re-raise).
- **DEFERRED:** not necessary for the first paying customer, by design.

**Tally:** A 15 (no work needed) · DONE-ON-BRANCH 2 · ADVANCED 22 ·
UNCHANGED 27 · DECIDED 1 · DEFERRED 11 = **78**. No gap was closed on
`main`, because nothing merged — "DONE-ON-BRANCH" is the strongest claim
this program can make, and it is stated as such everywhere.

The tally is the basis for the remainder split in §21 and in
`EXECUTIVE_SUMMARY.md`: of the 52 actionable gaps (B+C+D+E),
engineering (B+C) is 28, founder authorization (D) is 16, and real
customer evidence (E) is 8.

## 7. GAP reconciliation — Class A (already implemented + verified)

A-01 – A-15 required no work. The program re-verified several of them in
passing without changing their status: A-01 (F1 guards) is exercised by
P0's 22 adversarial tests and P1's reliability tests; A-05 (reliability
fixes) is extended by P1's F1/F2; A-08 (CI jobs) is extended by P1's
`docker-smoke` trigger paths; A-14 (test-suite breadth) grew (API
274 → 317 tests on the DOCS branch, 336 on P0's branch, 342 on the code
candidate with 1 failure — OPEN-1). No A item regressed on any branch
except through OPEN-1 itself, which is a conflict between two verified
behaviours, not a regression of a baseline guard (see §23).

## 8. GAP reconciliation — Class B (implemented, under-verified)

| Gap | Disposition | What moved in this program | What is still open |
|---|---|---|---|
| B-01 Hosted session expiry unverified (G-4) | UNCHANGED | Nothing. P0's live check covered headers, not session expiry. | Hosted real-browser expiry check (founder's hands, D-15). |
| B-02 Secure-cookie flag, live inspection never performed | ADVANCED | P0 added an E2E spec asserting `ap_token` attributes (incl. the known non-HttpOnly state) in a real browser session locally; P0 also did a live production header check by curl (CSP without `unsafe-eval`, nosniff, DENY, HSTS). | Hosted DevTools cookie inspection (rides with B-01). |
| B-03 Storage bucket `public=false` unverified on hosted | UNCHANGED | Nothing. | Founder-authorized hosted read-back + negative access probe. |
| B-04 `/health` `schema_version` is a heuristic | UNCHANGED | Nothing (no code change). | Replace with a `schema_migrations` read + test. |
| B-05 Monitoring schedule late/missing | ADVANCED | P3 wrote `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` (limits, observed misses, manual-dispatch fallback). | Remedy choice (D-11) + 1-week adherence log. |
| B-06 Full E2E is a manual release gate | ADVANCED | Full E2E was run as a release gate on both candidates (46/46 code, 39/39 docs) with logs filed — the procedure was exercised, not just asserted. | CI automation of the full suite (deliberate cost decision; see F-06). |
| B-07 `docker-smoke` skips web-only releases | ADVANCED | P1 added 5 trigger paths to `docker-smoke.yml` (migrations, `db-migrate.sh`, app-role SQL, `pyproject.toml`, `uv.lock`) — parse-validated only, no CI run exists. | Web-only releases still produce no Docker evidence (C-17 option (a) not taken). |
| B-08 Audit payloads omit decision-time total/currency | UNCHANGED | Nothing (no payload change). | Implementation (C-16) — add total + currency + limit to `exception_decided`. |
| B-09 Coverage measured, no gate set | ADVANCED (evidence half DONE) | DOCS re-measured coverage on `main` @ `23d622d`: API 89% (3,039 stmts, 275 missed, 922 branches, 131 partial), suite 274 → 317 tests; web 79.88% stmts / 73.38% branches / 65.61% funcs. | The gate itself (C-09): founder floor policy + `fail_under` + narrowed web include. |
| B-10 Netlify credits need a post-RC-3 re-check | UNCHANGED | Nothing new — no fresh balance read in this program. The last verified reading remains 192.8/300 (2026-11-22 00:42 PKT); P3's ops doc restates it. | Re-read the balance before any publish decision; treat a <30-min-old reading as provisional (billing lags ~15–30 min). |
| B-11 CORS live value not re-read after RC-3 | UNCHANGED | Nothing. | Founder-authorized hosted read-back + cross-origin probe (can ride with B-01/B-03). |

## 9. GAP reconciliation — Class C (missing, executable locally)

| Gap | Disposition | What moved | What is still open |
|---|---|---|---|
| C-01 Merge OCR branch (PR #8) + re-verify | ADVANCED | P2 ran a NEW 34-case scanned OCR eval on both engines (see §15) — fresh evaluation evidence, not a merge. | PR #8 itself is still unmerged; the RW-set re-run on a merged tree is still owed. |
| C-02 Merge docs overhaul (PR #6) | DONE-ON-BRANCH | DOCS reconciled the same 6 core docs to RC-3 (newer than PR #6's `f2ced52` base, with 5 corrections to the overhaul's own claims) and merged them into the green docs candidate (§19). | Merge into `main` (D-07). Coordinator must decide the docs vehicle: this branch vs PR #6 (they will conflict). |
| C-03 Merge remaining docs branches (PRs #3, #7, #9, #10, #11, #14) | DONE-ON-BRANCH | P3 + DOCS + INT-2 assembled the docs branches into one mergeable candidate: `rc/27pct-docs-candidate` @ `0b51182`, 65 files vs `main`, docs-only guard PASS. P1 also copied the ERP design docs into `docs/erp/`. | Merge into `main` (D-07) and the merge-vehicle decision (the candidate vs the individual PRs). PR #7's "no dependency scanning in CI" answer still needs its update at merge time. |
| C-04 Merge session-expiry regression tests | UNCHANGED | Nothing. | Draft PR + CI + merge into the next justified release (merge commit, not squash). |
| C-05 Settings tolerance range validation | UNCHANGED | Nothing (no code). DOCS sweep re-confirmed it as known (F-11). | Validate ranges server-side + tests + API.md. |
| C-06 Audit logging for downloads/exports/failed logins | UNCHANGED | Nothing. | Add the three audit events + chain-integrity tests. |
| C-07 Failed-post recording + adapter timeout/retry | ADVANCED | P1 implemented the recording half: `ERPAdapterError`, `record_posting_failure` (failed row + `invoice_posting_failed` audit event), 502 `ERP_POSTING_FAILED`, same-key retry, permanent-failure guard, advisory lock; 6 new tests pass. Policy paper decision 6 proposes manual-only retry. | Adapter timeouts; `get_draft_status` reconciliation before retry (a real-adapter requirement); the retry-policy decision itself. |
| C-08 422 responses echo submitted values | UNCHANGED | Reported again as P1 R4 (envelope gap confirmed by probe); not fixed. | Validation-error handler returning the standard envelope without echoed values. |
| C-09 Coverage gate + per-module floors + narrowed web include | ADVANCED | Prerequisite re-measurement done (B-09); DOCS wrote a staged gate proposal (Stage 1 measure-only now; Stage 2 warn-only floors; Stage 3 fail CI). | Founder floor policy + implementation (Stages 2–3). |
| C-10 Ruff format drift cleanup (26 files) | UNCHANGED | Nothing. P0 notes repo-wide `ruff format --check` still flags 25 files (pre-existing). | One formatting-only commit + `ruff format --check` in `make lint`/CI. |
| C-11 OCR eval residuals | ADVANCED | P2's 27pct eval records the engine per report, scores fields + lines per category, and covers a `duplicate_totals` category. | RW-set residuals: PRICE_ABOVE_PO recall 0.5, duplicate recall unmeasured on the RW set, 6/206 lines still wrong, clean-wrongly-flagged 0.3462. |
| C-12 Stale deploy/ops docs (`render.yaml`, release checklist) | ADVANCED | Correct figures now exist in new docs (P3 ops files state RC-3 deploy IDs and 192.8/300 credits; DOCS flagged the stale files as S-06/S-07). | The stale files themselves are untouched: `render.yaml` still names `ap-invoice-api` / Vercel; RELEASE_CHECKLIST §6 still lacks the API-first order. |
| C-13 Remaining stale product docs (PRD/DESIGN/RULES/PROGRESS/PLAN) | UNCHANGED | Nothing — explicitly out of DOCS scope. | Focused corrections pass. |
| C-14 Explainer "human checkpoint" auto-confirmed | UNCHANGED | Nothing. (Policy paper decision 5 is about exception reopening, not the explainer checkpoint.) | Founder choice: (a) correct the architecture doc, or (b) build a real explanation-review step. |
| C-15 Upload size check after full buffering | UNCHANGED | Reported again as P1 R2 with a proposed fix; not fixed. | Chunked read / Content-Length pre-check, keeping the service check as defence in depth. |
| C-16 Audit-payload completeness (implementation half) | UNCHANGED | Nothing (same as B-08). | As B-08. |
| C-17 `docker-smoke` trigger extension (web-only) | ADVANCED | P1 extended the trigger with 5 paths (see B-07). | Web-only releases still trigger no Docker evidence. |

## 10. GAP reconciliation — Class D (blocked by founder approval)

| Gap | Disposition | Preparation done in this program | Decision still owed |
|---|---|---|---|
| D-01 Lift the hosted hold (G-5) | UNCHANGED | Nothing new; G-1 already passed (RC-3). | Explicit founder lift statement. Hold stays in force. |
| D-02 First hosted backup + restore drill (G-3) | ADVANCED | P1: local restore drill PASSED (exit 0, scratch DB, audit chain intact for both tenants) + `scripts/restore-drill.sh` + `docs/recovery/` spec, verification doc, gap register. | Authorize the hosted backup + drill; set RPO/RTO (provisional 24 h / 48 h); authorize a scratch target (D-16). The binary gate is still unmet. |
| D-03 Currency policy + credit-note workflow (C-1, C-2) | ADVANCED | P2: `FINANCIAL_POLICY_OPTIONS.md` — 20 topics reviewed, 8 founder decisions consolidated with proposals. | The policy + workflow specification itself. |
| D-04 Price (C-3) | ADVANCED | P3: `PRICING_MODELS_COMPARED.md` — 5 hypotheses + 6 models compared; no prices published, no binding offers. | Set the price. |
| D-05 Pilot terms: DPA/privacy/retention/deletion (C-4) | ADVANCED | P3: DPA starter, privacy draft, retention proposal, deletion-procedure proposal, ToS issues checklist — all marked DRAFT, all flagged for professional review. | Approve terms; decide whether counsel is engaged. |
| D-06 Final disposition of INV-2026-207 | UNCHANGED | Nothing (P2's demo doc uses it as the fail-closed showcase; that is not a disposition). | Decide: decide under a D-03 policy, close as won't-fix with a recorded reason, or leave open as a permanent guard-test artifact. |
| D-07 Merge + deployment approvals (M-5) | ADVANCED | Both release candidates are packaged with exact SHAs, tree hashes, verification tables, and rollback plans (§§18–19, `FINAL_RELEASE_CANDIDATE_PACKAGE.md`). | Approve each merge/deploy naming the exact commit, one at a time. |
| D-08 Branch protection / blocking required checks | DECIDED | Nothing (already decided). | None — founder declined a GitHub upgrade in the 2026-11-21 release approval. Do not re-raise unasked. |
| D-09 Password-reset + MFA scope | UNCHANGED | P3's `AUTHENTICATION_MODEL.md` restates the gaps (no reset, no MFA/SSO, no revocation). | Scope: reset flow yes/no; MFA required/optional/for whom. |
| D-10 JWT revocation or SSR HttpOnly cookies | ADVANCED | P0 assessed nonce-CSP and recorded FD-P0-2/FD-P0-3 with exact spike steps; DOCS added ADR-007 (interim policy + follow-ups). | Architecture choice: revocation list vs SSR vs accept the 1 h window (documented). |
| D-11 Monitoring-schedule remedy | UNCHANGED | P3 documented the limits + manual-dispatch fallback. | Choose the remedy (PR re-save or Actions toggle) and apply/approve it. |
| D-12 GitHub 2FA before 2026-12-08 (C-8) | UNCHANGED | P3 wrote `GITHUB_2FA_CHECKLIST.md` (deadline, recovery-code handling). | Founder action on his own account/device. Deadline 2026-12-08. |
| D-13 Fate of the old failed Render service | ADVANCED | P3 wrote a read-only deletion recommendation (delete after two checks; deletes nothing). | Delete or keep. |
| D-14 Confirm notification settings (C-7) | ADVANCED | P3 wrote `NOTIFICATION_SETTINGS.md` (recommendations only; GitHub verified on, the other three unconfirmed). | Founder confirms Netlify/Render/Supabase settings. |
| D-15 Hosted session-expiry verification (founder's hands) | UNCHANGED | Nothing (no hosted check script was written). | Perform or authorize the hosted check (rides with B-01/B-02/B-11). |
| D-16 Supabase Pro ($25/mo) for scratch slot + backups | ADVANCED | P1's `RECOVERY_SPEC.md` documents the $0 options and limits; P3's `BACKUP_RESPONSIBILITIES.md` states no hosted backup exists. | Approve $25/mo Pro, or direct the manual-backup + local-scratch alternative (with its honest limitation recorded). |

## 11. GAP reconciliation — Class E (blocked by customer / third party)

| Gap | Disposition | Preparation done | Still blocked on |
|---|---|---|---|
| E-01 Customer discovery interviews (10 + 5) | ADVANCED | P3 extended the kit: interview guide, recruitment criteria, qualification scorecard, workflow questionnaire, buying-process/objections, notes template; `EVIDENCE_TRACKER.md` created EMPTY and stays empty. | Founder-led interviews. Still **0 interviews, 0 prospect conversations, 0 willingness-to-pay**. |
| E-02 First paying customer / paid pilot | ADVANCED | P3: `PAID_PILOT_PREPARATION.md` (preconditions, proposal structure, success metrics M-1–M-6 + acceptance rule, trial-to-paid framework, exit criteria). | D-01, D-02, D-04, D-05, E-01 — all of them. No pilot exists. |
| E-03 First target ERP chosen from evidence | UNCHANGED | Nothing. | E-01 interview evidence. |
| E-04 Real ERP provider integration | UNCHANGED | Nothing (correctly not started). | E-03 + provider sandbox + idempotency support. |
| E-05 Hosted OCR enablement | UNCHANGED | Nothing (P2's eval is local engines). | Founder deployment decision; a host with the memory (RapidOCR ~766 MB max RSS in the 27pct run; Render free tier is 512 MB). |
| E-06 Supabase free-tier slot for a scratch restore target | UNCHANGED | Nothing. | D-16 (Pro decision) or a slot freed by another decision. |
| E-07 GitHub Actions schedule reliability | UNCHANGED | Nothing (platform property). | GitHub; D-11 remedy attempt. |
| E-08 Validation on real invoices | UNCHANGED | Nothing — no real-data eval protocol was drafted. | A pilot customer with real invoices + consent (E-02). |

## 12. GAP reconciliation — Class F, and defects found outside the matrix

**Class F (11 gaps) — DEFERRED by design, untouched by this program:**
F-01 `/health` unauthenticated + discloses internals; F-02 `netlify.toml`
ignore rule; F-03 PaddleOCR support on this VM; F-04 multi-engine OCR
fallback; F-05 real-LLM explanation ladder; F-06 full 39-test E2E in CI;
F-07 higher coverage thresholds / 100% coverage; F-08 FBR transmission,
payment execution, auto-posting; F-09 second vector store, queue, or ORM;
F-10 public repo / GitHub Pro for branch protection; F-11 staging
environment. None of these is necessary for the first paying customer;
none was attempted. (F-06/F-07 are adjacent to the DOCS staged-gate
proposal in §17, which deliberately stops at Stage 1 without a founder
policy decision.)

**New defects found during the program that are NOT in the GAP matrix**
(the matrix predates them; they were found by the workstreams'
verification passes, not by the baseline assessment):

- **P0 D-1/D-2/D-3** (see §13): reject resurrection, posting over a
  rejection, exp-less stub tokens — all fixed with red-green proof.
- **P0 D-4** (see §13): approved-invoice correction 500 (FK violation) —
  fixed in verification; this fix is also one half of OPEN-1 (§23).
- **P1 V1** (see §14): recording a failed ERP post inside the posting
  transaction deadlocked every adapter failure — fixed by recording
  after rollback.
- **P1 R1/R2/R3/R4/R5** (see §14): reported, not fixed (decision race,
  upload buffering, pool starvation, 422 envelope, `render.yaml` gate).
- **DOCS S-01–S-09** (see §17): sweep findings — 0 fixed, 9 deferred
  with reason, 12 false positives.

## 13. P0 — Security workstream

**Branch:** `work/27pct-p0-security` @ `b732cb9` (commits `4ce3309` +
`b732cb9`; 9 files, +1,479/−10 vs `main` — the implementation commit was
+1,474/−10; the second commit adds 5 lines recording the verification
SHA in the log). **Completed** 2026-11-22 02:45 PKT. Log:
`docs/project/27PCT_P0_LOG.md`; audit: `docs/security/AUDIT_27PCT.md`
(390 lines). Scope: directive §6 (a)–(e). No merge, no deploy, $0.

**Audit findings — 4, all fixed with red-green proof.** (Severity-count
note: the audit's summary line says "2 High, 2 Medium", but the four
finding headings read D-1 High, D-2 High, D-3 Medium, D-4 High — i.e.
3 High + 1 Medium. See §28. The per-finding headings are used here.)

- **D-1 (High, fixed):** reject-then-approve resurrected a rejected
  invoice to `approved` — a human refusal silently overridden. Fix:
  the approve path flips the invoice to `approved` only when no
  exception on it is `rejected` and the invoice is not `posted`.
- **D-2 (High, fixed):** posting re-verification trusted invoice status
  + latest approval only — an `approved` invoice with a rejected
  exception posted successfully. Fix: posting refuses when any
  exception on the invoice was rejected (`EXCEPTION_REJECTED`, 403).
- **D-3 (Medium, fixed):** stub JWT decode accepted tokens with no
  `exp` claim (never-expiring token). Fix: stub decode now requires
  `exp` + `sub`.
- **D-4 (High, found + fixed in verification, not in the implementation
  pass):** correcting an approved invoice 500s — `PATCH /invoices/{id}/
  fields` hit `ForeignKeyViolation: exceptions_match_result_id_fkey`
  in `delete_open_exceptions_and_matches`, which deleted ALL match
  results while decided exceptions (kept as history) still reference
  them. Approved invoices are correctable by design on `main` (only
  posted/rejected are terminal), so every correction of an approved
  invoice — and of any invoice with a decided exception — failed.
  Fix (`services/repo.py`): the match-results DELETE now keeps rows
  still referenced by a remaining exception (`NOT EXISTS` on
  `exceptions.match_result_id`). The same fix covers the rematch path,
  which shares the helper.

**Adversarial tests (TDD red first):**
`apps/api/tests/integration/test_p0_adversarial.py` — 22 tests
(§1 resurrection ×2, §2 privilege escalation ×7, §3 transitions/
validation/replay ×6, §4 multi-tenancy ×2, §5 auth/session ×3, plus an
unauthenticated-access test). RED run (3 guard files reverted): 6 failed
/ 16 passed — the 3 defect modes (D-1/D-2/D-3) plus the 3 unexpected
failures (D-4, the audit-UPDATE assertion bug, the login-envelope
`request_id` bug). GREEN run after fixes: 3 failed / 19 passed (the 3
defect tests pass; the 3 unexpected failures persisted, proving them
independent). After the 3 verification fixes: **22/22 on the exact
committed tree**.

**Full verification on the branch:** full API rerun **336 passed / 3
skipped / 0 failed** (994.48 s; pre-fix full run 333/3/3 — the 3 were
the extra failures above); vitest **131/131** (21 files); E2E
`security-headers.spec.ts` **6 passed** (1 setup + 5 spec tests) and
`login.spec.ts` **5 passed**; ruff clean; `ruff format --check` on
changed files clean except one pre-existing unformatted hunk in
`repo.py` (also unformatted at HEAD, left untouched); mypy clean
(42 files); tsc exit 0; eslint clean. Live production header check by
curl (read-only, 2026-11-22 ~00:51 PKT): Netlify `/login` returns the
CSP without `unsafe-eval`, plus nosniff, DENY, HSTS (deploy
`6b01eda00da4112d6b93b5c8` @ `23d622d`).

**Not done:** nonce-CSP assessed, NOT implemented (FD-P0-3 — needs a
middleware + `headers()` + Report-Only rollout + production-build E2E
pass). Known accepted risks: K-1 JS-readable cookies (HttpOnly SSR is
FD-P0-2), K-2 no token revocation (issued JWT valid until expiry).
Observations O-1–O-3 (login timing oracle, Idempotency-Key value never
stored, `connect-src` still lists `http://localhost:8000` in
production) recorded, not fixed.

**Founder decisions (FD-P0-1–FD-P0-4):** FD-P0-1 approve "rejection is
final" semantics (or the stricter 409 alternative); FD-P0-2 HttpOnly
SSR hardening as a follow-up; FD-P0-3 nonce-CSP spike; FD-P0-4
zero/negative totals (credit notes) still have no approved workflow.
See §24.

## 14. P1 — Reliability / ERP / Backup-DR / CI workstream

**Branch:** `work/27pct-p1-reliability` @ `f95a841` (15 files,
+2,701/−68 vs `main`). **Completed** 2026-11-22 01:55 PKT. Log:
`docs/project/27PCT_P1_LOG.md`; review:
`docs/project/27PCT_P1_RELIABILITY_REVIEW.md`. No merge, no deploy, $0.
No hosted backup/restore execution — preparation only.

**Findings fixed on the branch (tests first):**

- **F1. Correcting an approved invoice silently un-approved it.**
  `patch_invoice_fields` refused posted/rejected (409
  `INVOICE_TERMINAL`) but ACCEPTED approved ones: the correction
  re-ran the match and overwrote the status to `matched`/`exception`
  while the `approvals` rows stayed. Fix: `approved` joins the
  terminal set (same 409). `patch_invoice_fields` and
  `rematch_invoice` now lock the invoice row (`FOR UPDATE`), so
  concurrent corrections/rematches serialize. Tests:
  `test_patch_approved_invoice_refused_409`,
  `test_concurrent_patches_serialize_lines`. **This fix is one half
  of OPEN-1 (§23).**
- **F2. ERP posting failures were invisible (no record, no audit,
  500).** Fix: `ERPAdapterError(code, message, transient)`; failed
  attempts recorded as `erp_postings` rows with `status='failed'`
  plus an `invoice_posting_failed` audit event; request fails closed
  with 502 `ERP_POSTING_FAILED`, invoice stays `approved`; same-key
  retry re-verifies then re-attempts; permanent failures are never
  re-attempted; no automatic in-request retries (holding the row lock
  through backoff would starve the 5-connection pool — see R3).
  6 new tests (5 F2 + the audit-chain test), all pass.

**Verification-found fixes:** **V1 (critical):** recording a failed ERP
post INSIDE the posting transaction deadlocked every adapter failure
(the separate-connection INSERT waited on a `FOR KEY SHARE` lock held
by the still-open posting transaction; Postgres cannot detect it).
Fixed by recording via the route AFTER the transaction rolls back
(the existing `record_storage_upload_failure` pattern). **V2:** test
helper `_posting_row` used a plain cursor with `dict(row)` — fixed
with `dict_row`. **V3:** `restore-drill.sh` step 4 required FORCE RLS
on every public table including `schema_migrations` (the source DB
itself doesn't force it there), and step 5 read a relative backup path
after `cd` — both fixed.

**Findings reported, NOT fixed:** **R1** (decision race — concurrent
approve + reject on different exceptions can end `approved` despite a
rejection; probe run once did NOT reproduce it; proposed fix is an
invoice-row lock in `decide_exception`, owned by P0's file); **R2**
(upload reads the whole file before the size check); **R3** (pool
starvation — demonstrated by probe: 5 concurrent slow uploads held the
pool, the 6th request returned 500; needs a design review, not a
one-line patch); **R4** (422 validation errors bypass the standard
error envelope); **R5** (`render.yaml` validated by no gate).

**Restore drill (local synthetic only):** backup `BACKUP OK`
(`backups/backup-20261121-205243`, dump 112 K, sha256
`52f9695d4042127553d1f938fe6b413b171e7536f3e6759e54a87074e62b1ecc`,
storage 312 files / 7.7 M). Restore drill **PASSED** (exit 0, third
run): manifest SHA matches; `pg_restore` into scratch DB
`ap_invoice_restore_drill` (8 s); `schema_migrations` matches the repo
(7 files); FORCE RLS on all public app tables, 21 policies; storage
copy matches `storage.sha256`; audit hash chain intact for both tenants
(66 events / 0 events). Scratch DB dropped afterwards (verified: no
`*restore*` database remains). Honest limitation: step 5's per-invoice
hash check covered 0 documents (dev DB invoices record `file_sha256`
but `storage_path IS NULL`). A local synthetic drill is NEVER presented
as a hosted restore — the hosted recovery gate stays OPEN.

**Tests:** RED (module failed to import without the new `ERPAdapterError`
symbol — honest scope: the F1-only assertion failure mode was NOT
separately observed). GREEN single file: **7/7 new tests pass** (67 s).
FULL API suite: **322 passed / 1 failed / 3 skipped** (877.18 s) — the
single failure is the scratch decision-race probe (R1 not reproduced),
deleted before commit, NOT a product test. ruff clean; mypy clean
(42 files). `docker-smoke.yml`: 5 new trigger paths (push + PR),
YAML parse-validated locally — no CI run (branch pushes run no
workflow). **Environment incident #12** killed the first FULL attempt
mid-run (~01:33 PKT, VM replacement); the partial log showed ~30%
progress with two `F` markers and no summary, so the two failures in
that killed run are UNIDENTIFIED — the clean re-run above (1 failure,
the race probe) is the authoritative result, and the extra `F` is not
explained by it (see §28).

**Founder decisions owed (P1):** the approved-correction workflow
(OPEN-1); RPO 24 h / RTO 48 h targets, backup location, credential
holder, hosted backup schedule (7 daily + 4 weekly proposed); a free
Supabase slot (or paid upgrade, or pause/deletion) for a restore
target; `render.yaml` validation route; R1 fix ownership + R3 upload
restructure design review.

## 15. P2 — OCR / frontend / demo / policy workstream

**Branch:** `work/27pct-p2-mvp` @ `15ad5e0` (14 files, +1,759/−8 vs
`main`). **Completed** 2026-11-22 02:58 PKT. Log:
`docs/project/27PCT_P2_LOG.md`; eval:
`docs/ocr/OCR_EVAL_27PCT.md` (89 lines); policy paper:
`docs/project/FINANCIAL_POLICY_OPTIONS.md` (222 lines). No merge, no
deploy, $0. All data synthetic.

**OCR evaluation extension — DONE, both legs complete.** Dataset
`27pct-ocr-v1`, seed 27: 34 scanned synthetic cases, 17 categories × 2
(clean variant-1 + faulty variant-2). Generator
`eval/generator_27pct.py`; runner `eval/run_27pct.py` +
`eval/_ocr_worker_27pct.py` (one subprocess per case × engine: honest
per-case latency and peak RSS; no database touched). Aggregates PER
CATEGORY — no blended accuracy number anywhere.

| Engine | Cases | Fields | Lines | Latency / memory | False auto-approvals |
|---|---|---|---|---|---|
| Tesseract | 34/34 | 149/165 (0.903) | 89/106 (0.840) | mean 31.3 s (300 s timeout included), max RSS ~150 MB | **0** |
| RapidOCR | 17/17 (variant-1 only) | 80/85 (0.941) | 44/54 (0.815) | mean 18.7 s, max RSS ~766 MB | **0** |

Tesseract: 1 error — `layout_standard-2` TIMEOUT after 300 s, recorded
as an error, NOT an engine verdict (VM load 9.5–11.5 on 4 CPUs shared
with other workstreams' pytest/Playwright; the same shapes later ran
in 3–6 s). Weak cells: `poor_scan` 0.000/0.000 (both variants — the
100-DPI + blur + low-contrast render is unreadable), `skew` field
0.600 / line 0.000, `multipage` line 0.667, `layout_two_column` field
0.800; everything else field 1.000. RapidOCR weak cells:
`layout_minimal` line 0.000, `missing_values` line 0.000, `skew` line
0.000, `poor_scan` 0.000/0.000; everything else field 1.000 (including
`multipage` 12/12 and `many_lines` 12/12). All 4 failure probes
fail-safe on both engines (text-layer refusal, corrupt PDF, PaddleOCR
engine, oversized 600-DPI scan). Cross-engine read: both engines fail
closed on `poor_scan` and `skew`; neither is usable as-is on 100-DPI
blurred scans or skewed pages without a deskew/upscale pre-pass.

**Limitations (recorded in the eval doc, not hidden):** RapidOCR
variant-2 (faulty) cases were never run — no cross-engine faulty
comparison exists (needs ~6 min of quiet VM); Tesseract
`layout_standard-2` has no result (timeout); the RapidOCR report
file's header says "n=2 per cell" (template text) but it ran n=1 per
cell. Two generator bugs were found and fixed during the run (pixel
dims used as point dims, inflating pages ~2.8×; `_extend_lines`
dropping the price/total faults).

**Frontend quality audit — DONE, 5 demonstrable bugs fixed (TDD):**
(1) `formatMoney` routed Decimal strings through `Number()`, losing
exact cents past float precision — fixed with exact digit-by-digit
formatting (half-up at 2dp); (2) invoices list showed "Unknown vendor"
while the vendors lookup was still loading — now "Loading…";
(3) exception detail passed the still-loading invoice currency to the
evidence panel — now passes the exception currency (B1 pattern);
(4) invoices list said "Showing N invoices." with no hint more pages
exist when `next_cursor` is set — now states more match; (5) dashboard
"Flagged overcharge" labelled a mixed-currency sum as PKR — now shows
the value with no currency code and states the sum is not converted.
Verification: vitest FULL **135/135** (22 files), re-run **135/135** on
the final tree; new test file 6/6 (red phase: 5 of 6 failed first);
tsc clean; eslint clean on changed files; E2E new spec
`p2-frontend-fixes.spec.ts` **2/2** (first run 1/2 + second-run failure
— both TEST bugs, fixed; no app code changed in verification).
Demo pre-flight: `docs/demo/demo-walkthrough.sh` **PRE-FLIGHT OK**
(exit 0; dev seed 22 invoices / 10 open exceptions — the doc's "24
seeded invoices" was corrected to "22" on the evidence).

**Demo experience — DONE:** `docs/demo/DEMO_EXPERIENCE.md` (10-minute
founder walkthrough incl. the USD INV-2026-207 fail-closed case) +
`docs/demo/demo-walkthrough.sh` (pre-flight checker; local only, never
seeds/truncates/posts; `bash -n` clean).

**Financial policy options — DONE:** 20 topics reviewed against
`matching.py` / `decide_exception` / `erp_posting.py`, classified
supported / required-for-MVP / customer-dependent / deferred, with
options, consequences, tests needed, and PROPOSAL defaults. **8 founder
decisions consolidated** (see §24): credit-note workflow; multi-tax
(WHT) invoices; approval levels; disputed/voided states; exception
reopening; ERP posting retry; pilot approval limits; approvable
currencies. No accounting policy invented; non-PKR approvals stay
fail-closed. The paper does NOT decide OPEN-1.

## 16. P3 — Commercial / ops / compliance workstream

**Branch:** `work/27pct-p3-commercial` @ `2319680` (2 commits; 39 new
files, +4,184 lines: 10 ops, 18 compliance, 9 commercial, 1 demo,
1 log — i.e. 38 docs + 1 log; the first commit's message says "38 new
docs" and the commit contains 39 files). **Completed** 2026-11-22
00:57 PKT. Log: `docs/project/27PCT_P3_LOG.md`. Docs only — no code,
no tests, no merges, no deploys, no customer contact, $0.

- **Operations (10):** health-check runbook, log review, monitor
  limitations + manual dispatch, cold-start/resource limits (Netlify
  credits restated as verified 192.8/300), known-good deployments
  register (Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render
  `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`), incident communication +
  escalation, rollback checklist, old-Render-service deletion
  recommendation (read-only — deletes nothing), GitHub 2FA checklist
  (deadline 2026-12-08), notification settings (recommendations only).
- **Compliance (18):** data inventory, data-flow diagram, tenant
  isolation model, access-control matrix, authentication model, audit
  logging policy, retention proposal (DRAFT), deletion-procedure
  proposal (DRAFT), incident response plan, security-disclosure
  process (DRAFT), customer-data handling policy, infrastructure +
  subprocessors (no DPA in place with any provider), backup
  responsibilities, privacy-policy draft (DRAFT, with [TO BE
  COMPLETED] sections), ToS issues checklist (no ToS exists),
  DPA starter (DRAFT, 11 clause areas), security-questionnaire
  responses (honest "no" for MFA/SSO, revocation, backup, pen test,
  SOC 2/ISO 27001, DPAs, approved policies), first-customer
  security FAQ.
- **Commercial (9, extending the existing kit on
  `docs/commercial-readiness`):** discovery-interview guide,
  recruitment criteria, qualification scorecard (10 dimensions / 30
  + problem-severity sub-score / 9), current-workflow questionnaire,
  buying-process + objections, interview-notes template, evidence
  tracker (**EMPTY — stays empty** until a real interview exists),
  pricing models compared (5 hypotheses + 6 models; no prices
  published, no binding offers), paid-pilot preparation (preconditions,
  success metrics M-1–M-6 + acceptance rule, trial-to-paid framework,
  exit criteria).
- **Demo + sales (1):** `docs/demo/SALES_PACKAGE.md` — 20-minute script
  spine, 8 scenarios, objections, 10 limitations, buyer FAQ, prep
  checklist, follow-ups, founder speaking notes, concise versions for
  finance manager / Head of AP / CFO / technical-security reviewer.

**Honest limits of this stream:** no live verification was performed
(all hosted figures taken from the RC-3 package / master report);
the referenced kits live on unmerged branches (`docs/project/`,
`docs/commercial/`, `docs/validation/` do not exist on `main` @
`23d622d`), so cross-references only resolve once those branches merge
— the coordinator must confirm the intended merge order for the four
doc branches; no legal/compliance review (all legal materials are
drafts needing professional review; no jurisdiction assumed); no
prices, no ERP selection, no customer data — none invented.

## 17. DOCS — Metrics / performance / sweep workstream

**Branch:** `work/27pct-docs-metrics` @ `6390453` (15 files,
+1,558/−249 vs `main`). **Completed** 2026-11-22 03:16 PKT. Log:
`docs/project/27PCT_DOCS_LOG.md`. No code changes; no merges, no
deploys, $0.

**Documentation reconciliation (6 core docs):** the six files were
taken from the overhaul branch (`docs/overhaul` @ `c17cd02`, draft
PR #6) — verified unchanged between `f2ced52` and `23d622d` — then
re-verified claim-by-claim against live code at `23d622d` and updated
for everything RC-3 changed (F1/F2/F3 merges, reliability fixes,
config-root + Docker-root fixes, B1, CI coverage work). Five of the
overhaul's own claims were themselves wrong and were corrected here
(OCR recall 1.0 conflated the frozen set with the realistic set's
0.5833; RapidOCR "~1.3 GB" unsourced — measured 652–693 MB peak;
ADR-004 interface listed `get_po()`/`get_grn()` which don't exist;
ADR-005 listed "Open" in the index but "Decided" in the file;
a stale note about ADR-006). RC-3 staleness fixed throughout
(F1 fail-closed order, F2 headers + Secure cookies, F3 logout
fallback, CSV cap 10,000, rematch terminal guard, CI 3 → 5 jobs +
docker-smoke + monitoring, config-root finder, 23 routes, 11 reason
codes, 7 migrations, RLS 20 tables / 22 policies / FORCE RLS, seed
22 invoices / 21 vendors, pinned versions incl. React 19.3.1,
production deploy IDs, hold still in force). ADRs 0001–0004 restored
+ **ADR-0007 new** (interim CSP policy + follow-ups). Out of scope
and flagged, not edited: `docs/DEPLOYMENT.md` (header still says no
production deployment exists), `render.yaml` (Vercel + `ap-invoice-api`),
`PLAN.md`/`PRD.md`/`DESIGN.md`/`RULES.md`/`MEMORY.md`/`docs/PROGRESS.md`,
one Dockerfile comment.

**Coverage re-measurement (2026-11-22, test slot):** full API WITH
coverage **314 passed / 3 skipped / 0 failed, TOTAL 89%** (3,039
statements, 275 missed, 922 branches, 131 partial; 870.04 s). Vs
2026-11-18: total flat at 89% while the suite grew **274 → 317 tests**.
`services/erp_posting.py` 83% → 88%; `extraction/ocr.py` 80% → 72%
(PaddleOCR + Tesseract paths unexecuted — neither engine installed in
this `.venv`, not a regression); `integrations/erp.py` still the lowest
real module at 61%; financial core 88–100%. **Web:** 129/129 plain
run; coverage runs 126/129 then 128/129 (the oversize-upload test
times out under v8 instrumentation — same test family as the
2026-11-18 flake; coverage totals identical in both runs):
**statements 79.88% (3,110/3,893), branches 73.38% (626/853),
functions 65.61% (145/221)**. Vs 2026-11-18: 80.7% / 72.9% / 65.3%
(116 passed / 2 failed) — essentially flat; the suite grew 118 → 129
tests. Weakest real files: master-data page 57.1% stmts, invoices page
funcs 45.0%, invoice-detail page funcs 28.2% (11/39).

**Coverage-gate recommendation (staged, NOT imposed):** Stage 1
(measure-only, done here); Stage 2 (warn-only floors — API total
≥ 85%, web app/lib/components stmts ≥ 80%, per-module floors on
`services/exceptions.py`, `services/invoices.py`,
`services/audit_log.py`); Stage 3 (fail CI below the floors, only when
Stage 2 holds for a release). Stages 2–3 need a founder policy
decision. Also new in this stream: **S-09** — first-time cluster
creation is undocumented and unbuildable from the docs alone
(`scripts/db-init.sh` never existed); the fresh-`initdb` procedure is
UNVERIFIED and must be validated on a scratch cluster before being
written as procedure. **S-01** — the local Postgres superuser password
is a hardcoded 23-character literal in tracked `scripts/db-start.sh`
+ `scripts/db-migrate.sh` (value never reproduced anywhere in the
docs or this report).

**Performance review (2026-11-22, test slot):** cold `uvicorn` startup
**2.15 s** to first `/health` ok; timed read-only GETs against seeded
`ap_invoice_dev` (22 invoices), medians of 3 reps —
`/api/v1/invoices` 0.017 s, `/api/v1/metrics/summary` 0.011 s,
`/api/v1/exceptions` 0.015 s, `/api/v1/invoices/export` 0.017 s
(all 200; coldest rep under 40 ms). Production build: Next.js 15.5.29,
compiled in 72 s; First Load JS 104–194 kB per route (shared 103 kB);
largest `/exceptions/[id]` 194 kB. Lint/types (on `23d622d`): ruff,
mypy (42 files), eslint, `tsc --noEmit` all clean. **No optimization
was implemented:** no measurement proved a defect with a guarding
test. Scaling constraints documented (synchronous extraction,
in-memory rate limiter, single-process, 10 MB upload cap, 10k export
cap). Docker image size not measured locally (no image existed;
`buildah images` empty) — must come from the docker-smoke CI job.

**Sweep:** **0 fixed, 9 deferred with reason, 12 false positives**
(S-01–S-09 deferred; F-01–F-12 false positives, checked — including
F-05 `SUPPORTED_CURRENCY` defined once and imported, F-07 no
TODO/FIXME markers, F-11 settings PUT not range-validated as known).
No code was changed by this workstream: no finding met the bar of
"safest justified fix with a failing test first".

**Open from DOCS:** S-01/S-09 founder decisions, coverage-gate stages
2–3, branch merge. Note: if PR #6 merges, this branch will conflict
with it; the coordinator should decide which branch is the docs
vehicle (this branch is the RC-3-current one).

## 18. Integration — code candidate (INT-1)

**Branch:** `rc/27pct-code-candidate` @ `031c68d`, tree `d12fa3d3`
(full `d12fa3d3340b55e6130e407e88d20e09f34f5a59`). Worktree:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-code`.
Record: `docs/project/RC4_CODE_CANDIDATE.md` (292 lines). Logs:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-logs/`.
**Completed** 2026-11-22 23:23 PKT. Test slot held for the whole
battery, released with the handoff.

**Merges (in order, merge commits only, no workstream commit
rewritten):** P0 `163306c` (clean, 9 files, +1,479/−10); P1 `4bdedd0`
(clean, 15 files, +2,701/−68; `services/erp_posting.py` auto-merged,
no manual resolution); P2 `20cd926` (clean, 14 files, +1,759/−8).
**Textual conflicts: NONE.** No file required manual conflict
resolution. Merged tree vs `main` before the record file: 37 files,
+5,939/−86; at branch HEAD (record file included): **38 files,
+6,231/−86** (verified by the final-docs agent: `git diff --shortstat
23d622d..HEAD`). No migration is added by any of the three workstreams
(no new files under `supabase/migrations/`), so there is no schema
rollback. Source heads verified before merging (`git rev-parse` /
`git fetch origin`): P0 `b732cb9`, P1 `f95a841`, P2 `15ad5e0` — all
matched the brief exactly.

**Verification battery on the merged tree:**

| Check | Result |
|---|---|
| Full API suite (`pytest -q`, 867.74 s) | **342 passed / 1 FAILED / 3 skipped** — NOT GREEN (OPEN-1, §23). Log `api-full.log` (failure block verified by the final-docs agent in the log tail). |
| Web vitest | **137/137** (22 files, 40.79 s) — GREEN. (An earlier vitest run was cut off by the VM restart with no summary; discarded, full run repeated from scratch.) |
| `tsc --noEmit` | exit 0 — GREEN. |
| ESLint (changed files + both new E2E specs) | exit 0 — GREEN. |
| `pnpm build` (no dev server running) | exit 0 — GREEN. |
| Full E2E, app role (`make e2e`, 1 worker) | **46/46** (11.8 min) — GREEN. First attempt failed at setup (API never came up — the ~22:34 VM restart had wiped the PG binaries; the run raced that window); cause reproduced, servers verified healthy manually, full suite re-run from scratch: 46/46. The aborted run's log was overwritten by the green rerun (it showed 3 failures: setup + 2 login timeouts, all caused by the API being down). |
| Docker gate (buildah local equivalent) | GREEN. Image `localhost/ap-invoice-api:rc4` (id `2412a11d424b`, 561 MB). Build exit 0 (3 uncached attempts failed at STEP 9 on egress-proxy timeouts; the successful build bind-mounted the host uv cache — Dockerfile unmodified, install still lockfile-pinned). Fail-closed: no `DATABASE_URL` → exit 1 with the superuser-guard message. Healthy start: `/health` ok (`db: up`, `schema_version: v1+v2-applied`, `llm_provider: none`, `erp_adapter: mock`). App-role check: `('ap_invoice_app', False, False)`. Working container removed afterwards; image retained locally. (While the healthy container ran, its `buildah run` command line — including the app-role DATABASE_URL — was visible in `ps`; the container was stopped immediately after. Future runs should prefer `--env-file` or a secret mount.) |
| `ruff check src tests` | exit 0 — GREEN. |
| `mypy src` | exit 0, 42 source files — GREEN. |
| Secret scan (exact CI `secrets`-job patterns) | No matches — GREEN. |
| `pip-audit` | First two runs failed on PyPI read timeouts (egress-proxy flakiness, not a finding); retry with `--timeout 60`: **"No known vulnerabilities found"** — GREEN. |

**Financial-invariant confirmation:** P0's D-1/D-2 fixes and P1's F1
guard are all present in the merged tree and covered by their tests;
the full API suite passes all of them except the single OPEN-1
conflict. No guard was dropped, weakened, or silently resolved in any
merge (zero textual conflicts). No financial action was executed: no
posting to a real ERP (mock adapter only), no payment, no customer
contact, no production data. All data synthetic.

**Verdict: the code candidate is NOT GREEN.** The full battery is green
everywhere except the API suite (342/1/3 on OPEN-1). It must not be
called green, merged, or released until a founder/coordinator ruling
resolves OPEN-1 and the affected full API suite is re-run.

## 19. Integration — docs candidate (INT-2)

**Branch:** `rc/27pct-docs-candidate` @ `0b51182`, tree `4461c942`
(full `4461c9429d3d2b417441d3592bd188866346865b`). Worktree:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs`.
Record: `docs/project/RC4_DOCS_CANDIDATE.md` (226 lines). Logs:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs-logs/`.
**Completed** 2026-11-22 23:52 PKT. Test slot held for the whole
battery, released with the handoff.

**Source heads verified before merging** (`git rev-parse` + `git
ls-remote origin`): docs base `origin/docs/master-completion-report`
`f376177`; P3 `2319680`; DOCS `6390453`; production main `23d622d` —
all matched the brief exactly. Pre-merge check: both workstream
branches share merge-base `f2ced52` with the docs base, and their
non-docs content is byte-identical to main `23d622d`, so the merges
could only move code forward to main's level, never away from it.

**Merges (in order, `--no-ff`, merge commits only):** P3 first,
`f19c2d4` (clean, zero conflicts); DOCS second, `6207063` (clean, zero
conflicts). **Conflicts: NONE.** No conflicting files, no manual
resolutions, no content decisions. The workstreams were disjoint by
design (P3 owns `docs/operations/*`, `docs/compliance/*`,
`docs/commercial/*`, `docs/demo/SALES_PACKAGE.md`; DOCS owns the core
root docs, `docs/adr/*`, `docs/testing/*`; the docs line owns
`docs/project/*`).

**Docs-only guard — PASS.** `git diff --stat 23d622d...HEAD` at merge
head `6207063`: **64 files changed, +12,159/−249, non-docs paths:
NONE** (filter for non-`docs/`/non-root-doc paths returned empty).
At branch HEAD `0b51182` (record file included, verified by the
final-docs agent): **65 files, +12,385/−249**. Every changed file is
under `docs/` or one of the six root documentation files. No `apps/*`,
`scripts/*`, `.github/*`, `Dockerfile`, or migration differs from main.
Tree hash at merge completion (head `6207063`, before the record):
`78005e6ffea6cda84b7ff81a4bc321f15b6c1766`.

**Verification battery — ALL GREEN** (every count from a fresh full run
on the merged tree, not assumed; no test weakened or skipped; no
merge-artifact fix needed):

| Check | Result |
|---|---|
| Full API suite | **314 passed / 3 skipped / 0 failed** (463.28 s, exit 0) — exactly the main baseline (314/3). Log tail verified by the final-docs agent. |
| Web vitest (`pnpm test`) | **129 passed / 0 failed** (21 files, 38.84 s). |
| `tsc --noEmit` | exit 0. |
| ESLint (whole web tree) | exit 0. |
| `pnpm build` | exit 0 (ports verified free first). |
| Full E2E, app role (10 specs) | **39 passed / 0 failed** (12.1 min). |
| Docker gate (buildah mirror of `docker-smoke.yml`) | PASS. Image `localhost/ap-invoice-api:rc4-docs` (`5ebe587892bf`). Build: first 3 attempts failed at `RUN uv sync` on transient egress timeouts (a different package each time); 4th attempt built cleanly with the host uv cache mounted (7.6 GB). Fail-closed: no `DATABASE_URL` → exit 1 with the superuser-guard message. Healthy start as the app role: `/health` ok. Role check: `('ap_invoice_app', False, False)`. Container removed; ports verified free afterwards. |
| `ruff check src tests` | exit 0 — "All checks passed!" |
| `mypy src` | exit 0 — "Success: no issues found in 42 source files" |
| Secret scan (CI `secrets`-job patterns) | No matches, exit 0. |
| `pip-audit` | "No known vulnerabilities found", exit 0. |

**Open items / failures left: NONE.** Every battery item passed on the
first full run except the Docker image build (3 transient egress
timeouts, 4th attempt clean — an environment flake, not a defect).
E2E-regenerated fixture PDFs and `tsconfig.tsbuildinfo` were restored
with `git checkout --` before the record commit, so the pushed branch
contains exactly the merged tree plus the record file.

**Verdict: the docs candidate is GREEN and mergeable, subject only to
founder approval** (see §31 and `FINAL_RELEASE_CANDIDATE_PACKAGE.md`).

## 20. Verification evidence tables

**Per-workstream full-suite counts (each on its own branch, from the
workstream logs — see the named log for the full run vs rerun
distinction):**

| Stream | API (full) | Web vitest | E2E | Lint/types | Other |
|---|---|---|---|---|---|
| P0 @ `b732cb9` | **336 / 3 / 0** (rerun; pre-fix 333/3/3) | 131/131 | headers 6, login 5 | ruff, mypy, tsc, eslint clean | Adversarial file 22/22 |
| P1 @ `f95a841` | **322 / 1 / 3** (1 = deleted scratch probe) | not run (no web change) | not run | ruff, mypy clean | 7 new tests pass; restore drill PASS (exit 0) |
| P2 @ `15ad5e0` | not run (no API change) | **135/135** (re-run on final tree) | new spec 2/2 | tsc, eslint clean | OCR eval both legs; demo pre-flight OK (exit 0) |
| P3 @ `2319680` | not run (docs only) | not run (docs only) | not run | n/a | 39 files, +4,184 lines |
| DOCS @ `6390453` | **314 / 3 / 0** with coverage, TOTAL 89% | 129/129 plain; 126–128/129 under coverage | not re-run (RC-3 cites effectively 39/39) | ruff, mypy, eslint, tsc clean | Perf: 2.15 s cold start; GET medians 11–17 ms |

**Integration candidates:**

| Candidate | API | Web | E2E | Docker | Scans | Verdict |
|---|---|---|---|---|---|---|
| Code @ `031c68d` | 342 / 1 / 3 (OPEN-1) | 137/137 | 46/46 | GREEN | GREEN | **NOT GREEN** |
| Docs @ `0b51182` | 314 / 3 / 0 | 129/129 | 39/39 | GREEN | GREEN | **GREEN** |

**Coverage (DOCS, 2026-11-22):** API TOTAL 89% (3,039 stmts, 275
missed, 922 branches, 131 partial); web 79.88% stmts / 73.38% branches
/ 65.61% funcs. Suite growth vs 2026-11-18: API 274 → 317 tests,
total flat 89%; web 118 → 129 tests.

**OCR (P2, 2026-11-21):** Tesseract 34/34, fields 149/165 (0.903),
lines 89/106 (0.840), 1 timeout error; RapidOCR 17/17 variant-1,
fields 80/85 (0.941), lines 44/54 (0.815), mean 18.7 s, max RSS
~766 MB; **0 false auto-approvals on both engines**; all 4 failure
probes fail-safe on both engines.

**What was NOT verified in this program:** no CI run exists for any
candidate (branch pushes trigger no workflow — §27); no hosted
re-verification of counts, deploys, credits, CORS, bucket flag, or
session expiry (B-01/B-02/B-03/B-10/B-11 all still open as hosted
checks); the P1 killed FULL attempt's two `F` markers are
unidentified (§28); the DOCS web coverage run 1 had 3 failures whose
names were not captured (output truncated — §28).

## 21. Scorecard method and recalculation

**Method (unchanged from the 2026-11-18 scorecard — same 12 areas, same
weights summing to 100, same weighted-mean overall).** Scores describe
the **branch state** (code that exists and passes tests). Deployment is
0 for all new work. Readiness is not permission: no percentage here
authorizes real customer data, real money, real ERP posting, or real
invoices. Permission is a separate ladder (founder decisions), currently
not granted. The binary backup gate still applies: until D-02 is met,
real-customer readiness for real financial data is effectively **0**,
whatever the figure below says.

**Rule applied:** a score moves ONLY where the evidence in this program
supports it; founder/customer-gated items stay unmoved; no percentage
was moved toward 100% for presentation. Every input number below names
its source (§§13–20).

| # | Area | Wt | Before | Now | What moved it (evidence) |
|---|---|---|---|---|---|
| 1 | Financial security | 15 | 88 | **90** | +2 (OPEN-1 resolved, 2026-11-22). The conflict that cancelled P0's gains is gone: founder ruling Option A; P0's D-1/D-2/D-3/D-4 fixes + 22 adversarial tests + 4 new Option A tests, full API 346/3/0 on `rc/27pct-code-candidate-a` @ `8dcb9a9`, E2E 46/46, state-invariance proven by DB read-back. Capped: nonce-CSP not implemented; no JWT revocation; hosted session expiry unverified. |
| 2 | Authentication & sessions | 10 | 72 | **72** | No move. No HttpOnly/SSR, no JWT revocation, hosted session expiry unverified. P0's header E2E is verification, not new capability. |
| 3 | Matching & exception workflows | 10 | 85 | **88** | +3 (OPEN-1 resolved, 2026-11-22). Approved-correction semantics decided (Option A) and verified green; the workflow is no longer contradictory on the merged tree. P1's `FOR UPDATE` locks + terminal guard + P2's 5 frontend fixes + E2E 46/46 + 9-path mutation audit. Capped: no genuine-correction workflow exists yet; R1 race unfixed. |
| 4 | OCR & extraction | 8 | 82 | **82** | No move. The new 27pct eval confirms quality on a new dataset (0 false auto-approvals) but changes no capability; RapidOCR variant-2 unrun; hosted OCR still disabled; PR #8 still unmerged. |
| 5 | ERP & posting | 8 | 75 | **78** | +3. P1 F2: failed-post recording + same-key retry + permanent-failure guard, V1 deadlock fixed, 6 tests pass. Capped: no real provider, no adapter timeouts, no reconciliation, R1/R3 open. |
| 6 | Database, RLS & audit | 10 | 88 | **88** | No move. P1's locks + local drill are reliability, not RLS/audit; B-03/B-04/B-08/C-16 untouched; audit payloads still lack decision-time total/currency. |
| 7 | Testing & verification | 10 | 80 | **84** | +4. Suite 274 → 317 tests (DOCS, coverage run); API 336/3/0 (P0 branch); adversarial 22/22; OCR eval both legs; restore drill PASS; E2E 46/46 on the code candidate. Capped: coverage flat at 89%; no gate; OPEN-1 fails on the merged tree. |
| 8 | CI & DevOps | 5 | 78 | **79** | +1. P1 added 5 trigger paths to `docker-smoke.yml`; both candidates passed the local Docker gate. Capped: the trigger edit is parse-validated only (no CI run exists); web-only releases still trigger no Docker evidence; branch pushes run no CI at all. |
| 9 | Backup & recovery | 10 | 25 | **35** | +10. Local restore drill PASSED (exit 0, scratch DB, audit chain intact) + `restore-drill.sh` + recovery docs. Capped hard: hosted backup still NOT implemented; the binary gate is still unmet, so effective real-data readiness stays 0. |
| 10 | Operations & monitoring | 5 | 70 | **70** | No move. P3's ops docs improve documentation of monitoring, not monitoring itself; B-05/D-11/D-14 open; no fresh slot data. |
| 11 | Documentation & dev readiness | 4 | 85 | **90** | +5. P3: 39 files (+4,184 lines); DOCS: 6 core docs reconciled to RC-3, ADRs 0001–0004 restored + 0007 new; INT-2: 65-file green docs candidate. Capped: unmerged; C-13 product docs, `DEPLOYMENT.md`, `render.yaml` still stale. |
| 12 | Customer validation & commercial | 5 | 30 | **33** | +3. P3 commercial kit (sales package, pricing models compared, pilot prep, discovery guide, qualification scorecard) + P2 policy paper (8 decisions). Capped: 0 interviews, no price, no pilot, evidence tracker empty — the validation sub-score is unchanged. |

**Arithmetic (shown, not asserted):**

- Weighted overall: (90×15 + 72×10 + 88×10 + 82×8 + 78×8 + 88×10 +
  84×10 + 79×5 + 35×10 + 70×5 + 90×4 + 33×5) / 100 = 7,570 / 100 =
  **75.70 → 76%** (was 75.10 → 75% before the OPEN-1 resolution;
  73.06 → 73% on 2026-11-18).
- Core software complete: mean of areas 1–8 = 661 / 8 = **82.625 →
  83%** (was 656 / 8 = 82.0%).
- Real-customer readiness: weighted mean of gating areas (1, 2, 9, 10,
  12) = (1,350 + 720 + 350 + 350 + 165) / 45 = 2,935 / 45 = **65.22 →
  65%** (was 2,905 / 45 = 64.56 → 65%). **Software completeness only; the
  binary backup gate is unmet, so real-data readiness is effectively
  0 until D-02 is met.**
- Path to first paying customer: mean of 76, 33, and 65 = 174 / 3 =
  **58.0 → 58%** (was mean of 75, 33, and 65 = 57.67 → 58%).

**Remainder: 100 − 76 = 24%.** Split by GAP-class counts among the 51
actionable gaps (B+C+D+E = 51 — OPEN-1, a D gap, is now closed):
implementable engineering (B+C = 28 gaps) 28/51 × 24 ≈ **13 points**;
founder authorization (D = 15 gaps) 15/51 × 24 ≈ **7 points**; real
customer evidence (E = 8 gaps) 8/51 × 24 ≈ **4 points**. 13 + 7 + 4 =
24. This is a GAP-count approximation, stated as such — it counts gaps,
not points, and it excludes Class F (11 gaps, deferred by design, not
part of the 24%). Full detail in `COMPLETION_SCORECARD.md`.

## 22. Gates — what closed, what moved, what remains

**OPEN-1 was closed after this program (2026-11-22, §23):** the founder
ruled Option A, the code was implemented on `rc/27pct-code-candidate-a`
@ `8dcb9a9`, and the full battery was re-run green. What moved during
the program itself:

- **G-3 (hosted backup + restore, D-02):** preparation advanced from
  "spec only" to "spec + local drill proven" (P1). The gate itself is
  still OPEN — it needs a founder-authorized hosted execution.
- **D-07 (merge approvals):** both candidates are packaged with exact
  SHAs, trees, verification, and rollback plans. The approvals
  themselves are still owed.
- **C-02/C-03 (docs merges):** the content is now assembled in a
  green, docs-only candidate instead of scattered draft PRs.

What remains is the full list in `REMAINING_GATES.md`: G-3 hosted backup
+ restore drill; D-blockers (currency policy, credit-note workflow,
price, DPA/pilot terms, INV-2026-207 disposition, merge/deploy
approvals, password-reset/MFA scope, JWT revocation vs SSR, monitoring
remedy, GitHub 2FA by 2026-12-08, old Render service fate, notification
settings, hosted session-expiry check, Supabase Pro); E-blockers
(founder interviews 0 to date, first ERP choice, hosted OCR,
real-invoice validation); C-items left from the GAP matrix (§9); FD
items (P0 FD-P0-1–FD-P0-4, P1 R2/R3/R4/R5, DOCS S-01/S-09,
coverage-gate stages 2–3); P2 OCR limitations (RapidOCR variant-2
unrun, Tesseract `layout_standard-2` timeout, RapidOCR header
"n=2" mislabel). OPEN-1 is no longer in the list — it is closed (§23).

Prior gate history is preserved: G-1 DONE (RC-2/RC-3 released); G-2
RESOLVED by founder decision (live probe declined 2026-11-19, do not
re-ask — the *disposition* of INV-2026-207, D-06, is a separate open
item); G-5 hold still in force; M-1–M-6 satisfied/closed as recorded
in the prior gates file; C-1–C-10 as recorded there.

## 23. Founder decisions — OPEN-1 (the blocker)

**OPEN-1 — approved-invoice correction semantics: P0 vs P1 conflict,
found in INTEGRATION-1. This is the program's one blocking item.**

- **Failing test:** `apps/api/tests/integration/
  test_p0_adversarial.py::test_correcting_approved_invoice_clears_
  approved_status_and_blocks_posting`.
- **Observed on the merged tree (`rc/27pct-code-candidate` @
  `031c68d`):** `PATCH /api/v1/invoices/{id}/fields` on an approved
  invoice returns **409 `INVOICE_TERMINAL`** ("Invoice in status
  'approved' cannot be corrected."). The test expects 200, the invoice
  to drop back to `exception`, and posting then refused with 409
  `CONFLICT`. Verified in `27pct-rc4-logs/api-full.log` (tail:
  `1 failed, 342 passed, 3 skipped`).
- **Root cause — a cross-workstream semantic conflict, not a merge
  artifact.** The merge was textually clean because P0 never touched
  `patch_invoice_fields`.
  - `origin/main` (23d622d) `services/invoices.py::patch_invoice_fields`:
    only `posted`/`rejected` are terminal; **approved is correctable
    by design** — correction re-runs the match, drops the invoice to
    `exception`; the correction is written to the audit trail as
    `invoice_fields_updated`. P0's D-4 finding records this as
    by-design and its adversarial test asserts it; P0's branch
    verification was 336 passed / 3 skipped / 0 failed.
  - P1 `services/invoices.py::patch_invoice_fields`: **`approved`
    joins the terminal set** (same 409), plus a `FOR UPDATE` row lock.
    P1's log (F1) calls the main behaviour a defect — "an approved
    invoice lost its approval with no reversal record" — and notes
    `rematch_invoice` already refused approved invoices, so the two
    paths disagreed. P1's own test
    (`test_patch_approved_invoice_refused_409`) asserts the new
    behaviour, and P1's log explicitly flags the genuine-correction
    workflow as a founder decision.
  - Both tests cannot pass simultaneously; the merged tree carries
    P1's stricter guard (it is the code that merged) and P0's test
    fails against it.
- **Why INTEGRATION-1 did not resolve it:** either resolution drops
  something a verified workstream asserted — keeping P1's guard means
  updating a P0 adversarial test (forbidden: "do not weaken tests to
  pass"), and reverting to main's behaviour means dropping P1's F1
  guard (forbidden: "never silently drop a guard"). This is a design
  decision about a financial invariant (whether an approved invoice's
  figures may be changed after approval, and if so by what workflow),
  which belongs to the founder. Note P1's framing is contestable:
  corrections write `invoice_fields_updated` audit events and the
  invoice drops to `exception`, so posting is refused until a human
  re-approves (which P0's D-2 posting re-verification enforces) — the
  approval is not lost silently; it is reset with an audit trail.
  P2's policy paper does NOT decide this.
- **Ruling needed — ONE of:**
  - **(a) Approved is terminal.** Keep P1's guard; update P0's test
    to assert 409 `INVOICE_TERMINAL` on correction of an approved
    invoice. Consequence: a genuinely wrong approved invoice needs a
    separate "un-approve" / re-approval workflow, which must then be
    specified (it does not exist today).
  - **(b) Approved is correctable with re-approval.** Revert P1's
    guard change in `patch_invoice_fields` only (posted/rejected
    stay terminal), keep the `FOR UPDATE` lock, and update P1's
    `test_patch_approved_invoice_refused_409` to assert the
    correction-then-re-approval flow. Consequence: the correction
    path must keep its audit trail and its posting block until
    re-approval (both already exist).
- **After the ruling, the affected FULL API suite must be re-run
  before any green claim.** No completion claim is made for the code
  candidate's API suite until then.
- **Evidence:** `docs/project/RC4_CODE_CANDIDATE.md` §5 +
  `api-full.log` in `~/workspace/ap-invoice-exception-agent-worktrees/
  27pct-rc4-logs/`; `docs/project/27PCT_P0_LOG.md` D-4;
  `docs/project/27PCT_P1_LOG.md` F1 + "Founder decisions needed".

### Resolution — Option A (2026-11-22)

**DECIDED: (a) approved is terminal.** The founder ruled on 2026-11-22
that approved invoices are terminal for direct corrections.
Implemented on `rc/27pct-code-candidate-a` @ `8dcb9a9` (branch from
`031c68d`): P1's terminal guard + `FOR UPDATE` lock kept; the P0 test
rewritten to assert 409 `INVOICE_TERMINAL` + state unchanged (direct
DB read-back — row byte-identical, approvals intact, no
`invoice_fields_updated`); 3 new tests (rematch → 409, non-approved
correction still succeeds, Admin → 409 with no bypass); 9-path
mutation audit (every path blocks with 409 or provably cannot alter an
approved invoice); ADR-0008; `docs/project/FINANCIAL_POLICY_OPTIONS.md`
§21 DECIDED. Full battery re-run green on the new head: API **346
passed / 3 skipped / 0 failed** (942 s), adversarial file 25/25, web
137/137, E2E **46/46** (single clean run, 19.9 min, no reruns), RLS
21/21, Docker gate green (image `localhost/ap-invoice-api:rc4-open1a`,
fail-closed guard + healthy start + app-role check), ruff/mypy/tsc/
eslint/build, secret scan, pip-audit. Logs:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-open1a-logs/`.
The old candidate `031c68d` stays preserved (NOT GREEN, superseded).
No merge or deploy yet — founder approval naming `8dcb9a9` is still
owed. Option (b) is a rejected alternative, recorded in ADR-0008.
A runtime execution-risk notice fired on the original worktree
creation; the founder explicitly authorized proceeding in that
worktree in plain words (2026-11-22 10:07 PKT) after the notice was
inspected and recorded (`~/workspace/27pct-open1a-security-notice-record.md`);
no genuine threat was identified.

## 24. Founder decisions — all other FD items

Prioritised list (OPEN-1 first — §23). Full detail, owners, and
acceptance criteria in `REMAINING_GATES.md` and
`FOUNDER_ACTION_PLAN.md`.

1. **OPEN-1** — **DECIDED 2026-11-22 (a) terminal** (§23); implemented
   + verified green on `rc/27pct-code-candidate-a` @ `8dcb9a9`.
   Merge/deploy approval for `8dcb9a9` still owed (item 3).
2. **D-02 / G-3** — authorize the first hosted backup + restore drill;
   set RPO/RTO (provisional 24 h / 48 h) or confirm them; authorize a
   scratch target (D-16).
3. **D-07** — approve merges naming exact commits, one at a time:
   docs candidate `0b51182` (green, ready now) and code candidate
   `8dcb9a9` (green, Option A, ready now).
4. **D-03** — currency policy + credit-note / zero-negative workflow
   (P2's 8-decision paper is the options set; its decisions 1, 7, 8
   bear directly on this). Policy decisions from the paper: (1)
   credit-note workflow — (a) separate approval chain, (b) netting,
   or (c) outside the system (proposal: a); (2) multi-tax (WHT)
   invoices — manual review or modelled before the pilot (proposal:
   manual review); (3) approval levels — single level or a second
   level above a threshold (proposal: single level); (4)
   disputed/voided states — add them or rejection-reason only
   (proposal: add minimal states); (5) exception reopening — keep
   decisions final or admin-only reopen (proposal: keep final);
   (6) ERP posting retry — manual only (proposal: manual only);
   (7) pilot approval limits per approver (seed 500,000 is demo data);
   (8) any currency ever approvable, and by whom (proposal: none in
   the first pilot — fail-closed stands).
5. **D-04** — set the price (P3's pricing-models comparison is the
   preparation; no price exists).
6. **D-05** — approve pilot terms (DPA / privacy / retention /
   deletion); decide whether counsel is engaged. P3's drafts need
   professional review before any customer use.
7. **D-06** — final disposition of INV-2026-207 (USD 342,694.42).
8. **FD-P0-1** — approve "rejection is final" semantics (or the
   stricter 409 alternative). **FD-P0-2** — HttpOnly SSR hardening
   as a follow-up. **FD-P0-3** — nonce-CSP spike. **FD-P0-4** —
   credit-note workflow (same as D-03's second half).
9. **P1 follow-ups** — R1 fix ownership (invoice-row lock in
   `decide_exception`); R3 upload restructure design review; R2/R4/R5
   as engineering follow-ups (no founder decision needed except
   R5's Render access).
10. **DOCS S-01** — local superuser password in tracked scripts: move
    it to `.env` or accept it as local-only. **S-09** — authorize
    validating the fresh-cluster `initdb` procedure (or accept the
    gap). **Coverage gates stages 2–3** — floor policy.
11. **D-09** — password-reset + MFA scope. **D-10** — JWT revocation
    vs SSR vs accept the 1 h window. **D-11** — monitoring remedy.
    **D-12** — GitHub 2FA before 2026-12-08. **D-13** — old Render
    service fate. **D-14** — notification settings confirmations.
    **D-15** — perform/authorize the hosted session-expiry check.
    **D-16** — Supabase Pro $25/mo or the manual-backup alternative.
12. **E-01** — founder leads the discovery interviews (10 + 5);
    **E-03** — first target ERP from interview evidence.

## 25. Commercial path to the first paying customer

Exact actions, in order (detail in `FOUNDER_ACTION_PLAN.md` §"The
path, step by step"):

1. **Rule on OPEN-1** (§23) — unblocks the code candidate.
2. **Approve the docs candidate merge** (`rc/27pct-docs-candidate` @
   `0b51182`) — green now; docs-only, `[skip netlify]` merge message,
   post-merge CI on the exact `main` head, tree-equality check.
3. **Re-verify the code candidate after the OPEN-1 ruling** (full API
   suite re-run on the new head), then approve its merge + deploy
   naming the exact new head.
4. **Authorize the first hosted backup + restore drill** (D-02) and set
   RPO/RTO — the binary gate. Until this is met, real-customer
   readiness for real financial data is effectively 0.
5. **Decide currency policy + credit-note workflow** (D-03) and **set
   the price** (D-04) and **approve pilot terms** (D-05, with
   professional review of P3's drafts).
6. **Conduct the discovery interviews** (E-01, 10 + 5) and **choose the
   first target ERP** from the evidence (E-03).
7. **Lift the hosted financial-action hold** (D-01) only after the above
   and verification — then run the first qualified paid pilot (E-02:
   one company, one approver, up to two clerks, four weeks, DPA +
   retention terms in place, backup/recovery verified before any real
   financial data lands).

What the program prepared for this path: the sales package and demo
walkthrough (P3, P2), the discovery/qualification kit (P3), the pricing
comparison (P3), the pilot-preparation doc with success metrics M-1–M-6
(P3), the policy options paper (P2), the recovery spec + drill
procedure (P1), and two release candidates (INT-1, INT-2). What it did
not do: no interviews, no price, no terms, no pilot, no customer
contact of any kind.

## 26. Risks

Risks that changed in this program (the full register is in the master
report §19; only deltas are listed here):

| Risk | Change in this program |
|---|---|
| Rejected invoice resurrected to approved (P0 D-1) | FIXED on branch (test-proven). Residual: FD-P0-1 decision owed on the stricter alternative. |
| Posting over a rejected exception (P0 D-2) | FIXED on branch (test-proven). |
| Exp-less stub tokens (P0 D-3) | FIXED on branch (test-proven). Hosted (Supabase) path unaffected — stub only. |
| Approved-invoice correction 500 (P0 D-4) | FIXED on branch — and now the subject of OPEN-1: the fix's own test conflicts with P1's guard. |
| ERP adapter failure hangs the request (P1 V1) | FIXED on branch (deadlock found in verification, not in the implementation pass). Would have hung every adapter failure. |
| Failed ERP posts invisible (P1 F2) | FIXED on branch (recorded + audited + 502). |
| Decision race R1 (approve + reject concurrently) | REPORTED, not reproduced in one probe, not fixed. Medium severity; needs two approvers on the same invoice at the same moment. |
| Pool starvation R3 (5 concurrent uploads block all requests) | DEMONSTRATED by probe, not fixed. Needs a design review. |
| Approved-correction semantics (OPEN-1) | NEW — the program's one blocker. The merged tree carries two contradictory verified behaviours. |
| CI-local-only verification | NEW as a recorded limitation — no CI run IDs exist for any 27% candidate; a defect that only CI would catch (e.g. a timezone-hardcoded assertion, a gitignored-fixture read) would not be caught until a PR/merge. |
| VM-replacement environment risk | CONFIRMED recurring (#11/#12/#13 in one day); recovery is procedural and works, but every replacement costs ~15 min–1 h of verification time and can kill a running suite mid-flight. |
| Monitoring best-effort (B-05/E-07) | UNCHANGED — still best-effort; remedy (D-11) still owed. |
| Hosted backup absence (D-02) | UNCHANGED as a risk; preparation improved (local drill proven). Still the biggest single lever and the binary gate. |
| Stale docs as operator risk (C-12/C-13) | PARTIALLY reduced — correct figures exist in new docs, but `render.yaml`, `DEPLOYMENT.md`, PRD/DESIGN/RULES/PROGRESS/PLAN are still stale on `main`. |

## 27. Limitations

- **CI-local-only (the largest limitation).** `ci.yml` triggers on
  `main` pushes and PRs only. Branch pushes trigger no workflow, so
  all candidate verification in this program is LOCAL-only. There are
  NO CI run IDs for the P0/P1/P2/P3/DOCS branches or for either
  candidate. A defect that only CI would catch would surface only at
  PR/merge time. This is a founder decision (open PRs so CI runs, or
  accept local-only verification per release package). The P1
  `docker-smoke.yml` trigger edit is parse-validated only — it has
  never run in CI.
- **Local Docker is an equivalent, not CI.** Containers cannot start
  on this VM (sandbox blocks `setns(2)`); both candidates used
  `buildah --isolation=chroot --storage-driver vfs`. The
  `docker-smoke` CI job remains the authoritative Docker check.
- **No hosted re-verification in this program.** Hosted counts (24/15/
  9/6/2/81), Netlify credits (192.8/300), deploy IDs, CORS, bucket
  flag, and session expiry were NOT re-read live during the program;
  the figures cited are the last verified readings (RC-3 record,
  2026-11-22). B-01/B-02/B-03/B-10/B-11 remain open as hosted checks.
- **E2E runs in stub mode locally** (no Supabase client), so the F3
  failed-network path and the Supabase verifier path are verified at
  unit/integration level, not by a hosted browser run.
- **OCR eval limits:** RapidOCR variant-2 never run; Tesseract
  `layout_standard-2` has no result (timeout under VM contention);
  RapidOCR report header mislabels the run as n=2 (ran n=1); all
  figures are on synthetic fixtures the team built — real-invoice
  performance (E-08) is unmeasured by design.
- **Restore drill limits:** local synthetic DB only; the per-invoice
  file-hash check covered 0 documents (`storage_path IS NULL`); the
  backup used a storage-source override (the worktree has no
  `apps/storage`). A local drill is never a hosted restore.
- **P1 killed FULL attempt:** the first full run was killed by VM
  replacement #12 with two unexplained `F` markers and no summary;
  the clean re-run is authoritative, but the extra `F` is not
  explained (see §28).
- **INT-1 E2E first attempt:** failed at setup (API down after VM
  restart #13); its log was overwritten by the green rerun, so only
  a partial record of the aborted run survives.
- **DOCS web coverage run 1:** 126/129 with 3 failures whose names
  were not captured (output truncated); coverage totals were
  identical across runs, but the 3 failures are not individually
  identified.
- **Docs-vehicle conflict:** the DOCS branch and PR #6 (`docs/overhaul`)
  rewrite the same six core docs; if PR #6 merges, the DOCS branch
  conflicts. The coordinator must decide the vehicle before either
  merges. Similarly, the four doc branches
  (`docs/master-completion-report`, `docs/commercial-readiness`,
  `docs/validation-kit`, `work/27pct-p3-commercial`) need a merge
  order so cross-references resolve.
- **This report set is docs only.** FINAL-DOCS ran no test suites and
  re-verified SHAs, diff stats, and log tails only (see §33 and §28).

## 28. Source discrepancies found during final-docs verification

The final-docs agent re-checked every number it cites against its
source (SHAs via `git ls-remote`, diff stats via `git diff
--shortstat`, log tails via `tail`). The following discrepancies were
found; each is recorded here rather than silently resolved:

1. **P0 audit severity count.** The audit's summary line says "4 (2
   High, 2 Medium)", but the four finding headings read D-1 High,
   D-2 High, D-3 Medium, D-4 High — 3 High + 1 Medium. This report
   uses the per-finding headings (3 High, 1 Medium) and records the
   summary line as inconsistent. The coordinator's brief repeated the
   summary line ("2 High, 2 Medium"); that repetition is corrected
   here.
2. **P3 compliance file count.** The INT-2 record says P3 brought in
   `docs/compliance/*` (19 new); the actual count is 18 (verified:
   `ls docs/compliance | wc -l` = 18 in the P3 worktree; P3's commit
   `851ff47` contains 39 files: 10 ops + 18 compliance + 9 commercial
   + 1 demo + 1 log). The INT-2 "19" is a miscount; 18 is used here.
3. **P3 "39 new docs".** Precisely: 39 new FILES, of which 38 are
   docs and 1 is the work log. The brief's "39 new docs" is loose;
   "39 files (+4,184 lines)" is the verified figure.
4. **P0 diff stat.** The brief cites +1,474/−10 (the implementation
   commit `4ce3309`); the branch total vs `main` is +1,479/−10 (the
   second commit `b732cb9` adds 5 lines to the log). Both are correct
   at different scopes; the branch total is used here.
5. **Code-candidate diff stat.** The brief cites 37 files, +5,939/−86
   (the merged tree before the record file); at branch HEAD
   `031c68d` it is 38 files, +6,231/−86 (the record file adds 292
   lines). Both are correct at different scopes; the branch-HEAD
   figure is used here.
6. **Docs-candidate diff stat.** The brief cites 64 files,
   +12,159/−249 (merge head `6207063`); at branch HEAD `0b51182` it
   is 65 files, +12,385/−249 (the record file adds 226 lines). Both
   are correct at different scopes; the branch-HEAD figure is used
   here.
7. **P0 E2E header count.** The audit says "E2E security-headers 5/5";
   the log says "6 passed (1 setup + 5 spec tests)". Both describe
   the same run: 5 spec tests. Used as "6 passed (1 setup + 5 spec)".
8. **P1 killed FULL attempt.** The first full run was killed by VM
   replacement #12 with two `F` markers in the stream and no summary.
   The clean re-run (322/1/3, the 1 being the deleted race probe) is
   authoritative, but the extra `F` is NOT explained by it and may
   have been a flake under pre-restart load or restart-related. The
   P1 log states this honestly; this report repeats it rather than
   claiming the killed run was clean.
9. **INT-1 E2E first attempt.** Failed at setup (API down after VM
   restart #13); the log was overwritten by the green rerun, so the
   aborted run survives only in part (3 failures: setup + 2 login
   timeouts, all caused by the API being down). Not a product
   finding; recorded as an environment artifact.
10. **DOCS web coverage run 1.** 126/129 with 3 failures whose names
    were not captured (output truncated). Coverage totals were
    identical in both coverage runs (79.88/73.38/65.61), and the plain
    run was 129/129, but the 3 coverage-run failures are not
    individually identified.
11. **Hosted figures not re-verified.** Netlify credits 192.8/300 and
    hosted counts 24/15/9/6/2/81 are last-verified readings from the
    RC-3 record (2026-11-22), not fresh readings from this program.
    They are cited as such everywhere in this report set.
12. **P0 adversarial test count.** The implementation note said 21
    tests; pytest collects 22 `def test_` functions. 22 is the
    verified count, used everywhere here.

**Numbers the final-docs agent could NOT source (and what was done
instead):** none of the headline numbers in this report set are
unsourced — every count above traces to a named log, file, or SHA.
The items above are discrepancies between sources (or between a source
and its own summary), not unsourced numbers; each is flagged here with
the resolution used.

## 29. What was NOT done and why

- **Nothing merged, deployed, or PR'd** — by the program's boundaries;
  every merge/deploy needs a separate founder approval naming the
  exact commit (D-07). The docs candidate is ready for that approval;
  the code candidate is not (OPEN-1).
- **No hosted backup, restore, or scratch project executed** — founder
  authorization required (D-02/D-16); a local synthetic drill was run
  instead (P1).
- **No hosted verification** (session expiry, cookie flag, bucket flag,
  CORS, credits re-check) — founder's hands/accounts required
  (B-01/B-02/B-03/B-10/B-11, D-15).
- **No nonce-CSP, no HttpOnly SSR, no JWT revocation** — architecture
  decisions owed (FD-P0-2/FD-P0-3, D-10); assessed and recorded, not
  implemented.
- **No currency policy, credit-note workflow, price, or pilot terms
  decided** — founder decisions owed (D-03/D-04/D-05); options papers
  and drafts were prepared instead.
- **No customer interviews, no ERP choice, no real ERP, no real-invoice
  validation, no hosted OCR** — blocked on founder/third-party input
  (E-01/E-03/E-04/E-05/E-08); kits and protocols were prepared instead.
- **No coverage gate imposed** — founder policy decision owed (C-09
  stages 2–3); Stage 1 (measure-only) is done.
- **No C-04/C-05/C-06/C-08/C-10/C-13/C-14/C-15/C-16 implementation** —
  out of the workstreams' scopes or deferred; each is recorded with
  its owner and next step in `REMAINING_GATES.md`.
- **No PR #8 (OCR branch) merge** — D-07 approval owed; P2's new eval
  is fresh evidence for that merge, not a substitute for it.
- **No CI run for any candidate** — structurally impossible on branch
  pushes (`ci.yml`: `main` + PRs only); see §27.
- **No GitHub 2FA, no notification confirmations, no old-Render-service
  deletion** — founder-side actions (D-12/D-13/D-14).
- **No Class F work** — deferred by design (F-01–F-11, §12).

## 30. What stays prohibited until mandatory gates are met

Until the gates below are met, the following stay **prohibited** — no
score in this report changes them:

- **Real customer data, real invoices, real ERP posting, real money.**
  The hosted pilot stays synthetic-only (2 pilot users, mock ERP).
  The financial-action hold stays in force (D-01) until the founder
  explicitly lifts it after G-1 (passed) and verification.
- **Any approval/rejection/posting on hosted data as a real decision.**
  Hosted smoke checks stay read-only (SELECT-only verification of
  counts before and after; no state change).
- **Merging or deploying either candidate** without a founder approval
  naming the exact commit (D-07) — and for the code candidate, not
  before OPEN-1 is ruled on and the full API suite is re-run green.
- **Executing a hosted backup/restore/drill/scratch-project** without
  founder authorization (D-02/D-16). Never follow the stale "reset
  the database password first" line in
  `docs/first-backup-guide-2026-11-16.md` (it would break the live
  API's `DATABASE_URL`).
- **Approving any non-PKR invoice or any zero/negative-total invoice**
  — fail-closed for all roles including admin, until D-03 is decided
  (INV-2026-207 stays open and undecided; CN-2026-001 needs no action).
- **Any paid tier, paid dependency, or spend** — $0 rule until the
  first paying customer, unless the founder explicitly approves
  (D-16's $25/mo Pro is the only priced item in this report, and it is
  a decision, not an approval).
- **Customer contact or outreach of any kind** by agents — the founder
  leads all prospect conversations (E-01).
- **Publishing P3's compliance drafts as policy** — retention,
  deletion, privacy policy, DPA starter, and disclosure process are
  DRAFTS needing professional review; the security questionnaire's
  honest "no" answers must not be softened in conversation.

## 31. Release readiness verdicts

| Candidate | Verdict | Basis |
|---|---|---|
| Docs candidate `rc/27pct-docs-candidate` @ `0b51182` (tree `4461c942…`) | **GREEN — mergeable, subject to founder approval** | Docs-only guard PASS (65 files, +12,385/−249, no non-docs paths); full battery green (API 314/3/0 = main baseline, web 129/129, E2E 39/39, Docker, ruff/mypy/tsc/eslint/build, secret scan, pip-audit); no failures; no migration; no code change. |
| Code candidate `rc/27pct-code-candidate-a` @ `8dcb9a9` (tree `7936da8c…`) | **GREEN — mergeable, subject to founder approval** | Full battery green on the new head (API 346/3/0, adversarial 25/25, web 137/137, E2E 46/46 single clean run, RLS 21/21, Docker gate green, ruff/mypy/tsc/eslint/build, secret scan, pip-audit); no failures; no migration; Option A implemented + ADR-0008. Supersedes `031c68d`. |
| Code candidate `rc/27pct-code-candidate` @ `031c68d` (tree `d12fa3d3…`) | **NOT GREEN — superseded by `8dcb9a9`** | Was blocked on OPEN-1 (API 342/1/3). The blocker is resolved; do not merge `031c68d` — merge `8dcb9a9` instead. |

**Production `main` @ `23d622d` is unchanged by this program.** The
hosted pilot still runs RC-3; the hold is still in force; INV-2026-207
is still open. No rollback is needed for anything in this program,
because nothing was merged or deployed; rollback for each candidate is
"do not merge" (per-candidate revert instructions in
`FINAL_RELEASE_CANDIDATE_PACKAGE.md`).

## 32. Recommended next execution order

1. **Founder ruled on OPEN-1 — DONE 2026-11-22:** Option A chosen,
   implemented on `8dcb9a9`, full battery green (§23).
2. **Founder approves the docs-candidate merge** (`0b51182`) — it is
   green now and independent of OPEN-1. Merge with `[skip netlify]`
   in the message; post-merge CI on the exact `main` head; tree-
   equality check. Decide the docs vehicle (this candidate vs PR #6)
   at the same time so the loser is closed, not left to conflict.
3. **Re-run after the ruling — DONE:** the affected full API suite +
   full battery were re-run on `8dcb9a9` and packaged as Candidate 1A
   in `FINAL_RELEASE_CANDIDATE_PACKAGE.md`. Do not reuse the `031c68d`
   verification for the changed tree — use the `8dcb9a9` battery.
4. **Founder approves the code-candidate merge + deploy** naming the
   exact new head `8dcb9a9` (Render redeploy — `apps/api` changed vs
   production `804e36f`; Netlify publish — web changed, 15 credits;
   re-read the balance first, B-10).
5. **Founder authorizes D-02** (hosted backup + drill; RPO/RTO;
   scratch target via D-16) — the binary gate.
6. **Founder decides D-03/D-04/D-05** (currency + credit notes; price;
   pilot terms with professional review) — using P2's paper and P3's
   drafts as the options sets.
7. **Founder runs the discovery interviews** (E-01) and **chooses the
   first ERP** (E-03); then the paid-pilot preparation (P3) becomes
   executable and E-02 can start.
8. **In parallel, engineering follow-ups** (no founder decision
   needed except where noted): R1 invoice-row lock (P0 file owner);
   R3 upload restructure design review; C-05/C-06/C-08/C-15/C-16
   implementations; C-09 gate stages 2–3 once the founder sets the
   floor policy; C-10 format cleanup; C-04 session-expiry test merge;
   C-01 PR #8 merge + RW-set re-run; B-04 `/health` exact read.
9. **Founder-side hygiene in the same window:** GitHub 2FA before
   2026-12-08 (D-12); notification confirmations (D-14); old Render
   service fate (D-13); monitoring remedy (D-11); hosted session-
   expiry check (D-15, with B-02/B-11 riding along).

## 33. Appendices

### A. SHA / tree inventory (all verified by the final-docs agent)

| Item | Branch | SHA | Tree |
|---|---|---|---|
| Production main | `main` | `23d622d` (`23d622dcf420fc082e3dcc7e449a59366febf4d6`) | RC-3 tree `78316c03…` (per RC-3 record) |
| GAP matrix base | `docs/master-completion-report` | `f376177` (`f3761772c63c336214fdee5fa24384abf203fa5c`) | — |
| P0 | `work/27pct-p0-security` | `b732cb9` (`b732cb9ec7e781d87e2d6c1b96092de584625884`) | — |
| P1 | `work/27pct-p1-reliability` | `f95a841` (`f95a841c61f6631525303542f055343b849c7d04`) | — |
| P2 | `work/27pct-p2-mvp` | `15ad5e0` (`15ad5e0261ee3c8433d94a6b6fbcdede0daee502`) | — |
| P3 | `work/27pct-p3-commercial` | `2319680` (`231968036c0a86c7485e91f19cd7c6bd8ca7552d`) | — |
| DOCS | `work/27pct-docs-metrics` | `6390453` (`6390453d939b98e1aa83c7c8d757a308a4de209d`) | — |
| Code candidate | `rc/27pct-code-candidate` | `031c68d` (`031c68d6b26b9a9c913abcb8db5964557823ecde`) | `d12fa3d3…` (full `d12fa3d3340b55e6130e407e88d20e09f34f5a59`) — NOT GREEN (OPEN-1), superseded |
| Code candidate — Option A (GREEN) | `rc/27pct-code-candidate-a` | `8dcb9a9` (`8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`) | `7936da8c…` (full `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`) |
| Docs candidate | `rc/27pct-docs-candidate` | `0b51182` (`0b5118291ebf779f14893921503268ae52e0d211`) | `4461c942…` (full `4461c9429d3d2b417441d3592bd188866346865b`) |
| Docs candidate at merge completion (pre-record) | `rc/27pct-docs-candidate` | `6207063` | `78005e6ffea6cda84b7ff81a4bc321f15b6c1766` |

Merge commits: code candidate P0 `163306c`, P1 `4bdedd0`, P2 `20cd926`;
docs candidate P3 `f19c2d4`, DOCS `6207063`. Workstream commits:
P0 `4ce3309` + `b732cb9`; P1 `f95a841`; P2 `15ad5e0`; P3 `851ff47` +
`2319680`; DOCS `6390453`; GAP `f376177`.

### B. File inventory (deliverables of this program)

- GAP: `docs/project/GAP_MATRIX_27_PERCENT.md` (1,756 lines, 78 gaps).
- P0: `docs/security/AUDIT_27PCT.md`, `docs/project/27PCT_P0_LOG.md`,
  `apps/api/tests/integration/test_p0_adversarial.py` (22 tests),
  `apps/web/e2e/security-headers.spec.ts` (5 spec tests).
- P1: `docs/project/27PCT_P1_LOG.md`,
  `docs/project/27PCT_P1_RELIABILITY_REVIEW.md`,
  `docs/recovery/{RECOVERY_SPEC,RESTORE_VERIFICATION,GAP_REGISTER}.md`,
  `docs/erp/{ADAPTER_CONTRACT,CONTRACT_TEST_PLAN,INTEGRATION_DESIGN}.md`,
  `scripts/restore-drill.sh`, `.github/workflows/docker-smoke.yml`
  (trigger paths).
- P2: `docs/project/27PCT_P2_LOG.md`,
  `docs/project/FINANCIAL_POLICY_OPTIONS.md`,
  `docs/ocr/OCR_EVAL_27PCT.md`, `docs/demo/DEMO_EXPERIENCE.md`,
  `docs/demo/demo-walkthrough.sh`, `eval/{generator_27pct,run_27pct,
  _ocr_worker_27pct}.py`, 5 frontend fixes + tests + E2E spec.
- P3: 39 new files under `docs/operations/` (10), `docs/compliance/`
  (18), `docs/commercial/` (9), `docs/demo/SALES_PACKAGE.md`,
  `docs/project/27PCT_P3_LOG.md`.
- DOCS: `docs/project/27PCT_DOCS_LOG.md`, reconciled `README.md`,
  `ARCHITECTURE.md`, `API.md`, `DATABASE.md`, `SETUP.md`, `TESTING.md`,
  `docs/adr/0001–0004` + `0007`, `docs/testing/COVERAGE-2026-11-22.md`,
  `docs/testing/PERFORMANCE-2026-11-22.md`.
- INT-1: `docs/project/RC4_CODE_CANDIDATE.md`. INT-2:
  `docs/project/RC4_DOCS_CANDIDATE.md`.
- FINAL-DOCS (this set, on `docs/master-completion-report`):
  `MASTER_27_PERCENT_EXECUTION_REPORT.md` (this file),
  `COMPLETION_SCORECARD.md`, `REMAINING_GATES.md`,
  `FOUNDER_ACTION_PLAN.md`, `FINAL_RELEASE_CANDIDATE_PACKAGE.md`,
  `EXECUTION_LEDGER.md` (appended), `EXECUTIVE_SUMMARY.md`.

### C. Log inventory (outside the repo, preserved for the release record)

- P0 verification: `~/workspace/27pct-p0-verify-logs/` (`full-api.log`,
  `full-api-rerun.log` — 336/3/0 tail verified, `green-adversarial*.log`,
  `vitest-full.log`, `e2e-security-headers.log`, `e2e-login.log`,
  `ruff.log`, `mypy.log`, `tsc.log`, `eslint.log`).
- P1 verification: worktree `_bootstrap-logs/` (`p1-full.log` —
  322/1/3, `p1-green2.log` — 7/7, `p1-restore-drill3.log` — drill PASS);
  backup patch `~/workspace/27pct-p1-backup.patch`.
- P2 verification: worktree `_tmp/` (`vitest-full.log` — 135/135,
  `e2e-p2-rerun2.log` — 2/2, `demo-preflight.log` — OK, `ocr-tess.log`,
  `ocr-rapid.log`, `ocr-27pct.done`); eval JSON reports
  `eval/reports/27pct/` (gitignored, local only).
- DOCS verification: worktree `_bootstrap-logs/tmp/`
  (`api-coverage-2026-11-22.log` — 314/3/0, 89%,
  `api-perf-server.log`).
- INT-1: `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-logs/`
  (`api-full.log` — 342/1/3 tail verified, `e2e-full.log` — 46 passed,
  `web-vitest.log`, `docker-*.log`, `secret-scan.log`, `pip-audit*.log`).
- INT-2: `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs-logs/`
  (`api-full.log` — 314/3/0 tail verified, `e2e-full.log` — 39 passed,
  `web-vitest.log`, `docker-*.log`, `docs-only-file-list.txt`).

### D. Glossary of gates and IDs

G-1 security release (DONE) · G-2 INV-2026-207 guard probe (RESOLVED —
live probe declined, do not re-ask) · G-3 hosted backup + restore
(OPEN) · G-4 hosted session expiry (OPEN) · G-5 hosted hold lift
(OPEN) · M-1–M-6 merge gates (satisfied/closed as recorded) · C-1–C-10
commercial/ops gates (see `REMAINING_GATES.md`) · OPEN-1 approved-
correction semantics (BLOCKER, §23) · FD-P0-1–FD-P0-4 (P0 founder
decisions) · R1–R5 (P1 reported findings) · F1/F2 (P1 fixed findings) ·
V1–V3 (P1 verification fixes) · D-1–D-4 (P0 audit findings) · S-01–S-09
(DOCS sweep deferred) · F-01–F-12 (DOCS sweep false positives) ·
Stages 1–3 (coverage-gate staging) · A–F (GAP classes, §6).
