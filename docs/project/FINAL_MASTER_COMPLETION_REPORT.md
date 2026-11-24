**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. N-13 is since closed (first gap closed since the Final 21% program); area 1 is 93 and readiness is 69%. The broader release remains NO-GO.

---

# PayableFix — Final Master Completion Report ("Final 21%" program)

**Date:** 2026-11-23. **Program:** close the final 21% from the
2026-11-22 79% scorecard. **Result: 79% complete, 21% remaining —
UNCHANGED.** **Base:** `main` @ `23d622d` (RC-3, production head,
unchanged throughout). **Candidates:** A
`work/24pct-c11e-po-normalization` @ `d17a9c7` (tree `76ff91b1…`),
B `work/24pct-docs-integration` @ `9b80d9f` (tree `88fb973a…`).
**Final integrated tree:** `work/21pct-final-integrated` @
`ae0e757` (tree `a61139be…`). **Nothing was merged into `main`,
deployed, published, or spent. $0.**

> **Wave 4 update (Preflight, 2026-11-23): this report is re-issued
> for the canonical tree `work/preflight-gate-g` @ `60e6e4e` (tree
> `d5db9edd…`). Result: 79% complete, 21% remaining — UNCHANGED
> rounded (79.13; was 79.38 on `ae0e757`). Core 86% (86.125),
> readiness 68% (68.22 — down from 69%), path 61% (60.67). Gaps
> 94 (was 89; 0 of the original 89 changed status, 5 new N-12–N-16).
> Decisions 39 open (was 37; +FR-39 hosted migration channel,
> +FR-40 G-B2 corrective migration). FR-02/FR-03 NOT approved
> (founder 2026-11-23 ~14:33 PKT; release HOLD). This re-issue
> supersedes the Final 21% master report naming `ae0e757`; sections
> below that still describe `ae0e757` carry Wave 4 corrections
> inline. Nothing was merged, deployed, published, or spent. $0.**

Companion documents (same directory unless noted):
`FINAL_COMPLETION_SCORECARD.md` (arithmetic),
`FINAL_REMAINING_GAPS.md` (94-gap reconciled register — Wave 4),
`FINAL_RELEASE_APPROVAL_PACKAGE.md` (release decision),
`FOUNDER_DECISION_REGISTER.md` (39 open decisions — Wave 4),
`FIRST_PAYING_CUSTOMER_PLAN.md`,
`CUSTOMER_VALIDATION_TRACKER.md` (0 interviews),
`FINAL_EXECUTION_LEDGER.md` (full history of both programs),
`EXECUTIVE_SUMMARY.md`, `NEXT_SESSION_HANDOFF.md`,
`RELEASE_PROCEDURE_21PCT.md` (re-pointed at `ae0e757`),
`RELEASE_TREE_EQUIVALENCE_REPORT.md` (INT recon + addendum),
`docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md` (OCR provenance),
`docs/project/SECURITY_NOTICE_REVIEW.md`,
`docs/founder-approval-checklist.md` (Final 21% release section).

## 1. Executive summary

The founder ordered the final 21% closed in one program on
2026-11-22, locally, on isolated branches, with nothing merged,
deployed, or charged without his separate approval. Nine
workstreams ran (P5 release procedure, P6 security, P7 ERP, P8
CI/coverage, P9 backup, P10 gaps, P11 founder register, P12
customer, P13 legal), plus INT (integration), FINAL-INT (final
integration), the E2E rerun, and FINAL-DOCS. The program
integrated Candidate A, Candidate B, the OCR fix, P6, P7, and
P10-code into one final tree that passed the full verification
battery green — API 479/2/0, web vitest 145/145, **clean full
E2E rerun 57/57**, Docker green, 8-migration backup/restore
drills PASS with step 7 — and reconciled the release package,
the gap matrix (89 gaps), the decision register (37 open), the
customer plan, and the legal corrections into a 14-document
final deliverables set.

The score stayed **79%** (core 86%, readiness 68% → **69%**
software-only, path 61%). The remainder is still 21% (3
engineering / 14 founder / 3 customer / 2 infra points,
GAP-count basis over 40 still-open actionable gaps). The
founder share grew because the engineering share shrank: the
work is done; the decisions are owed.

**What did not move, and must not be misread:** no founder
decision was taken (36 open → 37 open — one new decision, FR-38
admin-role scope, added by P13; FR-25 stays closed); 0 interviews
were conducted; no hosted backup exists; the hosted
financial-action hold stays in force; real-data readiness for
real financial data is effectively **0** until the hosted
recovery gate is met, whatever the 69% says. The overall did not
move because seven areas rose +1 each (weighted gain 0.62pp —
78.76 → 79.38, both rounding to 79%). The tree got better; the
customer is no closer.

## 2. Baseline (what this program started from)

- `main` @ `23d622d` (RC-3, released 2026-11-22 ~00:19 PKT);
  production: Netlify deploy `6b01eda00da4112d6b93b5c8` @
  `23d622d`, Render deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`,
  both live and unchanged throughout this program.
- 24% program close: overall 79%, remaining 21% (eng 4 / founder
  12 / customer 3 / infra 2), core 86%, readiness 68%
  (software-only), path 61%. Candidates A (`d17a9c7`) and B
  (`9b80d9f`); combined tree `53c7d3b` (tree `c18a1ff6…`).
- 86 reconciled gaps; 36 open founder decisions (FR-01–FR-37,
  FR-25 closed); 0 verified interviews; OCR scan accuracy below
  the production gates; hosted CI never run; hosted backup gate
  unmet.

## 3. Workstream table (P5–P13, INT, FINAL-INT, E2E rerun, FINAL-DOCS)

| Workstream | Branch / head | What it did | Verdict |
|---|---|---|---|
| P5 release procedure | `work/21pct-p5-release` @ `8bd163a` | Merge reproducibility (B clean, A exactly six historical conflicts, ADR fix → tree `c18a1ff6…`); single-revert PROVEN wrong; two-revert restores pre-release tree exactly; wrong order conflicts on 5 files; invalid-login check creates no hosted audit record; Netlify lock last verified 2026-11-21. | Complete. Re-pointed at `ae0e757` in Phases 15–16 (staged sequence, §§1.8–1.9; D-9–D-13 added; D-8 resolved). |
| P6 security | `work/21pct-p6-security` @ `bb61f56` | Stub JWT 8h→1h; RateLimiter stale-key pruning; P6-01 HIGH fixed (SECURITY DEFINER `membership_for_user` + migration `20261123120000`); `_repair_ocr_po_number` six-check PASS; `ap_token` not HttpOnly NOT fixed (FR-16); S-01 documented only. | Complete. Merged into the final tree; verified by the Phase 14 battery. |
| P7 ERP | `work/21pct-p7-erp` @ `4b1d819` | `_reconcile_posted_invoice` divergent-replay fix; whitespace-only idempotency key 400. Policy only remains (FR-30). | Complete. Merged into the final tree; verified by the Phase 14 battery. |
| P8 CI / coverage | `work/21pct-p8-ci` @ `f789ef2` | P0: combined tree `c18a1ff6…` WOULD FAIL post-merge docker-smoke (`v1+v2-applied` grep) — fixed in the final tree (filename regex `:133`); coverage floors staged (report-only → warn → block; no blocking gate); post-merge CI procedure (§8). | Complete. Fix in the final tree; locally verified. |
| P9 backup | `work/21pct-p9-backup` @ `d4f2826` | Local drills passed; grants defect found + fixed (step-7 verifier); PITR pricing CORRECTION (PITR is a $100/mo add-on, NOT in Pro $25/mo). | Complete. Step-7 ported into the final tree (see §8); hosted gate still unmet (FR-01). |
| P10 gaps | docs `work/21pct-p10-gaps` @ `a365d19`; code `work/21pct-p10-code` @ `ffa7da4` | 89-gap matrix; new gaps N-09 (F-1), N-10 (F-2), N-11 (blank key on decision endpoint — fixed); C-09 Stage 1 report-only CI coverage; PR inventory (#3/#8 close as merged, #9 SUPERSEDED do-not-merge, #6/#7/#11/#14 per FR-02/FR-03, #10 partial). | Complete. Code merged into the final tree; matrix updated in Phases 15–16 (C-07/C-09 → Founder-blocked). |
| P11 register | `work/21pct-p11-register` @ `a984c74` | 36 open decisions (FR-01–FR-37, FR-25 closed), 8 new (FR-30–FR-37). | Complete. FR-02 updated to `ae0e757` in Phases 15–16; FR-38 added (P13 admin-role scope). Now 37 open. |
| P12 customer | `work/21pct-p12-customer` @ `4c5927f` | Plan 1,814 lines, tracker 228 lines; 0 verified interviews, 0 contacts, 0 commitments. | Complete. V-9 + all 8h references updated to 1h in Phases 15–16. |
| P13 legal | `work/21pct-p13-legal` @ `a611363` | 27 files. Admin role corrected (not "review-only" — admin may approve any PKR total, reject any exception, upload/correct/rematch/read/download/export, post, change tolerances; cannot approve foreign-currency invoices). NEW founder decision FR-38. OCR "recall 1.0" → 0.75/0.5833; RapidOCR memory 783 MB peak; failed-posting events exist; CI runs pip-audit + secret scan. | Complete. Corrections carried into the 14-doc set. |
| INT | `work/21pct-final-combined` @ `df333b8` | Merged OCR (`b365b73`, one conflict in `eval/run_27pct.py`, both sides preserved) + docker-smoke fix → tree `df565822…`. Verified: API 464/2/0, vitest 145/145, E2E 20/20 (upload/extraction/session), docker-smoke new assertion PASS / old WOULD-FAIL. | Complete. |
| FINAL-INT | `work/21pct-final-integrated` @ `ae0e757` | Merged P6 (`0e6f54b`), P7 (`5b32e05`), P10-code (`aa333d8`); P9 step-7 port (`db595c5`); wiring follow-up (`ae0e757`, 55 lines). Full Phase 14 battery green on this tree. | Complete — the release candidate. |
| E2E rerun | logs `~/workspace/21pct-final-logs/final/25-*` | Clean full rerun on `ae0e757`: **57/57, 0 failed, 0 retries, 28.9m, EXIT=0**. Settled verdict after the 55/57 first run (two navigation timeouts, not product defects). | Complete. |
| FINAL-DOCS | `work/24pct-final-deliverables` (this branch) | Release approval package (§§1–26), 14-doc deliverables set, final scorecard. Docs only — no code, no merges to main, no deploys, no spending. | Complete (this document). |

## 4. The final tree — what it is and what it carries

- **Head (Wave 4):** `60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`, tree
  `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40` — `ae0e757` + Gate B +
  Gate C + Gate G fixes (`60db429`) + Gate G record (`60e6e4e`).
  The `ae0e757` head below is the superseded Final 21% tree:
  `ae0e7578feff51ba3de1221680e831e5313e48db`, tree
  `a61139be42238b3a5ba8f2be5ea40795fb36a775`.
- **History:** `df333b8` → P6 merge `0e6f54b` (`bb61f56`) → P7
  merge `5b32e05` (`4b1d819`) → P10 merge `aa333d8` (`ffa7da4`)
  → P9 step-7 port `db595c5` → wiring follow-up `ae0e757`.
- **Changed-file inventory main → `ae0e757`:** 226 files,
  +38,813 / −866. Docs 117 files (+27,834/−40); apps 74
  (+7,453/−448); scripts 14; eval 5; `.github` 3; supabase 1;
  `render.yaml` 1; root docs 9. By extension: 125 Markdown, 66
  Python, 16 TS/TSX.
- **Migrations (9 — Wave 4):** `20261114120000_v1_core_schema`,
  `20261114130000_auth_stub`, `20261114130001_tenant_settings`,
  `20261114130002_fix_memberships_rls`,
  `20261114130003_explanation_source`,
  `20261115130000_force_rls_app_role`,
  `20261115130001_fix_auth_uid_empty_claims`,
  `20261123120000_decider_membership_lookup` (NEW, P6 —
  SECURITY DEFINER `membership_for_user`, EXECUTE granted to
  `ap_invoice_app` only; additive, no down-migration; inert
  without the new code) **+ `20261123120001_membership_lookup_revoke_anon`
  (NEW, Gate B — revokes anon + authenticated EXECUTE on
  `membership_for_user`; without it the function is an unauthenticated
  oracle)**. All 9 applied in the Gate G/G2 drills; 6 applied hosted
  (auth stub correctly not applied hosted).
- **Config:** two new optional settings with defaults
  (`erp_connect_timeout_seconds` 5.0, `erp_read_timeout_seconds`
  30.0); `jwt_expiry_hours` 8→1 (stub only). No new REQUIRED env
  vars. `render.yaml`: autoDeploy false, service `payablefix`,
  plan free, Oregon.

## 5. Phase 14 verification battery (all on `ae0e757`) — SUPERSEDED for the canonical tree; see Wave 4 note

> **Wave 4:** the battery below ran on `ae0e757`. The canonical tree
> `60e6e4e` carries the Gate G battery on `4eab8b7` (API **500/2/0**,
> 48:23; web 145/145; E2E **57/57 run 2**, 27.0m; Docker green;
> drills PASS on the 9-migration tree) and the Gate G2 confirmation
> battery on `60e6e4e` itself (API **501/2/0**, 37:14; web 145/145;
> E2E **57/57 FIRST run**, 25.5m; ruff format + mypy 0/42 + secret
> scan + pip-audit clean; Docker PASS; monitoring live
> ACCEPT/ACCEPT/REJECT; drills PASS; **ZERO failures**). One genuine
> defect (G-01) found on `4eab8b7`, fixed in `60db429`, verified live.
> npm audit BLOCKED in both batteries (egress proxy 403 — not a
> PASS). Rollback PROVEN (Git) for `60e6e4e` (Gate D delta: 118
> commits, 15 first-parent reverts, zero conflicts). Full records:
> `FINAL_TEST_VERIFICATION.md`,
> `FINAL_TEST_VERIFICATION_CONFIRMATION.md`,
> `FINAL_ROLLBACK_REHEARSAL.md` + `FINAL_ROLLBACK_REHEARSAL_DELTA.md`.
>
> Logs: `~/workspace/preflight-final-logs/gate-g/` and `gate-g2/`.
> The Phase 14 numbers below are the `ae0e757` record.

Logs: `~/workspace/21pct-final-logs/final/` (logs 01–25).

- API full: **479 passed / 2 skipped / 0 failed**, 21m09s (log 06;
  481 collected = 464 baseline + 6 P6 + 1 P6 OCR test + 7 P7 + 1
  P10). Log 22 (coverage run) shows 478/3 — one Tesseract test
  skipped in that run; log 06 is authoritative.
- Web vitest: **145/145**, 23 files (log 07). tsc clean, ESLint
  clean (logs 08/09). Prod build **11/11 pages** (log 10).
- E2E first full run: **55/57**, 2 failed, 0 retries, 32.1m
  (log 11: `a11y.spec.ts:55` + `audit.spec.ts:9:1`, both
  navigation timeouts). **Clean full rerun: 57/57, 0 failed, 0
  retries, 28.9m, EXIT=0 (log 25) — the settled verdict.**
- Ruff check/format clean; mypy clean (42 files); secret scan
  clean; pip-audit clean (logs 12–16).
- Docker: buildah image `ba94c2beb9f7`, 561 MB; fail-closed PASS
  (exit 1); healthy start PASS; `/health` schema_version =
  `20261123120000_decider_membership_lookup.sql`; role
  `ap_invoice_app` non-superuser (logs 19–21).
- Backup/restore drill: backup PASSED 11.7s, restore PASSED 8.6s,
  step 7 ALL PASS both drills, audit chain intact both tenants
  (66 + 0) (logs 04/05).
- Coverage: API 90% (3,352 stmts; was 91.0% on `d17a9c7` —
  statements grew 3,039→3,352, covered lines grew, % dipped 1pp);
  web 83.87% stmts app-only / 79.89% all-files (was 84.26%
  app-only) (logs 17/22).
- Hosted CI: **NOT run** (no PR opened — a PR would create an
  unapproved Netlify preview). Local ≠ hosted CI. Post-merge CI
  is a hard release gate (P8 §8).

## 6. Scorecard (summary — full arithmetic in `FINAL_COMPLETION_SCORECARD.md`)

Three areas −1 on preflight evidence (1 Financial security 93→92:
Gate B HIGHs G-B1/G-B2; 8 CI & DevOps 82→81: G-B3 registration gap;
10 Ops 72→71: N-15 monitoring defect); nine unchanged (2 Auth 76;
3 Matching 90; 4 OCR 87; 5 ERP 82; 6 DB/RLS/audit 92; 7 Testing 89;
9 Backup 40; 11 Documentation 94; 12 Customer validation 35).
**Overall 79.13 → 79% (UNCHANGED rounded; was 79.38). Core 86.125
→ 86% (UNCHANGED rounded). Readiness 68.22 → 68% (software-only;
effective real-data readiness stays 0; was 69%). Path 60.67 → 61%
(UNCHANGED rounded).** Remainder 21% split 4/13/2/2 (rounded parts
sum to 21). **CORRECTION:** the printed weight column was wrong —
the executed weights are `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]`
(see `FINAL_COMPLETION_SCORECARD.md` for the full correction).
Full arithmetic in `FINAL_COMPLETION_SCORECARD.md`.

## 7. Gaps (summary — full matrix in `FINAL_REMAINING_GAPS.md`)

94 gaps total: Completed 37, Implemented-not-tested 7, Still
missing locally 1, Founder-blocked 28, Customer-blocked 5,
Infra/budget-blocked 4, No-longer-necessary 12. Actionable: 45.
**0 of the original 89 gaps changed status in §15** — Completed
stays 37. Five NEW gaps (N-12–N-16): N-12 G-B1 (fixed on Gate B,
unmerged), N-13 G-B2 live oracle (FR-40), N-14 D-9 channel
(FR-39), N-15 monitoring defect (fixed on Gate C + G-01,
unmerged), N-16 admin-scope decision gap (FR-38, §11 recommends
(C) deferral). (Wave 4; the 89-gap figures below are the Final 21%
record.)

## 8. OCR provenance reconciliation

Do not blend the three number sets — each has its own provenance
(full reconciliation in `docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md`):

- **C11E report on `d17a9c7`** (`docs/ocr/OCR_EVAL_24PCT.md`):
  pre-guard baseline po_number F1 0.8469, PO_NOT_FOUND precision
  0.25, PRICE_ABOVE_PO recall 0.5; pre→post-guard 0.5 (6/6) →
  1.0 (12/0).
- **Phase 3 fresh runs on `8dcb9a9`/`b365b73`:** PRICE_ABOVE_PO
  recall 0.25 RapidOCR; overbilling recall 0.75 Tesseract /
  0.5833 RapidOCR vs 0.95 gate; 0 false auto-approvals in 508
  case-runs.
- **`_repair_ocr_po_number` DOES exist on Candidate A and the
  final tree** (`extraction/_parse.py:70`, OCR-only, bounded
  `^P0-(\d{4}-\d{4})$` → `PO-\1`, fallback 0.85); the Phase 3
  "no PO repair exists" claim was scoped to `8dcb9a9`. Six-check
  verdict PASS; follow-ups F-1 (FR-32) and F-2 (FR-33).
- **Memory, both numbers with conditions:** Tesseract plausibly
  fits 512 MB for normal pages (~350 MB combined; isolated peak
  135–163 MB) but exceeds on oversized 600-DPI scans (452–590
  MB); RapidOCR ≥1 GB (peak 783 MB). Concurrency +
  timeout-cleanup not measured (open).

## 9. P9 step-7 port disclosure

The final tree carries an extra integration step beyond the three
named merges: the P9 step-7 port. The port brings exactly 6
scripts-only files from `work/21pct-p9-backup` @ `d4f2826`
(same merge-base `d17a9c7`): the port commit `db595c5` adds 3
new files (`scripts/db-apply-app-role-grants.sql`,
`scripts/verify_restored_rls.py`,
`scripts/tests/test_verify_restored_rls.sh`), and the wiring
follow-up `ae0e757` modifies 3 drill scripts
(`scripts/backup-drill.sh`, `scripts/restore-drill.sh`,
`scripts/pg-tools.sh` — the `apply_app_role_grants` wiring).
No application code, no migration, no config, no workflow
changed. Reason: the `df333b8` drill scripts had no step 7 at
all; without the port the G-15 grants failure mode was
untestable. The wiring edits were left unstaged in `db595c5`
and fixed by `ae0e757` (55 lines, no content change vs the
drilled tree).

## 10. Admin-role scope (FR-38) and PITR correction

- **FR-38 (new, from P13):** the API truth is that admin may
  approve any PKR total, reject any exception,
  upload/correct/rematch/read/download/export, post, and change
  matching tolerances (admin-only PUT /settings); admin cannot
  approve foreign-currency invoices. Docs had overstated admin
  as "review-only". Founder decision: (a) admin scope intended
  as-is, or (b) narrow admin with specified powers, or (c) defer
  until first admin.
- **PITR correction (P9, verified against Supabase docs):** PITR
  is a $100/mo/project add-on (7-day; $200/14-day, $400/28-day),
  NOT included in Pro $25/mo; Pro includes daily backups (7-day
  retention) only; Pro + 7-day PITR ≈ $125–130/mo. FR-04's
  "$25/mo" wording must not imply PITR is included.

## 11. Founder decisions (summary — full register in `FOUNDER_DECISION_REGISTER.md`)

39 open (FR-01–FR-40, FR-25 closed), 6 decided. Top: FR-01
(hosted backup/restore), FR-02 (app release — now `60e6e4e`),
FR-39 (hosted migration channel — NEW, separate from FR-02),
FR-40 (G-B2 corrective migration — NEW), FR-03 (docs release,
this branch `work/preflight-final-docs`), FR-04 (Pro — corrected
PITR wording), FR-05 (hold stays), FR-38 (admin-role scope — §11
recommends (C) interim deferral). Exact approval wordings are in
the release approval package §24 and the register. (Wave 4.)

## 12. Customer evidence

**0 verified interviews, 0 contacts, 0 commitments.** The 10+5
plan is ready and the tracker is empty. No first ERP choice, no
real-invoice validation, pricing undecided. Nothing in this
program counts as customer evidence.

## 13. Discrepancies and limits (carried, not hidden)

- **Brief vs register numbering:** the task brief says F-1/F-2
  are founder decisions "FR-31/FR-32", but the register has
  FR-31 = ratify ERP retry policy, FR-32 = F-1 (vendor leg),
  FR-33 = F-2 (repaired-PO signal). The register is the
  authority.
- **PR9_COVERAGE_CHECK.md billing-block line:** the file exists
  only on the code line; line 65 says "GitHub Actions is
  billing-blocked per the…" — wrong (CI run 45000173314
  succeeded 2026-11-22). The wrong line ships in the final tree;
  correct when next touched; do not re-open the tree for it.
- **Monitoring-log merge note:** the brief/P10 said the file is
  "added in both — take the docs-branch version (strict
  superset)", but the file does NOT exist on `aea7a3f` at all —
  it exists only on the code line (`df333b8`, 82 lines). P10's
  version was taken (it extends it). The "added in both" premise
  was wrong.
- **P13's hosted-smoke-test.md already includes P5's B2
  correction verbatim** (P13 incorporated P5); no separate P5
  application was needed for that file.
- **P9's `HOSTED_RECOVERY_PROPOSAL.md` is a NEW file** (does not
  exist on `aea7a3f`) — safe checkout, no clobber risk. P9's
  `backup-restore.md` diff vs `aea7a3f` is purely additive (+90).
- **Register §6 line ~1910** still says "PRICE_ABOVE_PO recall
  from 0.5" in a follow-up row — stale pointer; the provenance
  is now documented in the OCR report addendum. Noted, not
  silently fixed.
- **Staged revert — PROVEN (Wave 4, Gate D + delta):** 13
  first-parent reverts (116 commits, `4eab8b7`) and 15 first-parent
  reverts (118 commits, `60e6e4e`), zero conflicts, tree restored
  to pre-release `78316c03…` in both runs. Hosted redeploys NOT
  executed; preserved deploy IDs in the register §3 D-06.
- **Hosted migration application channel — now the separate
  decision FR-39 (Wave 4, D-9 / N-14):** Option A (SQL Editor)
  works as written; Option B (apply-mode script) blocked by a
  local-dev-only stub; `db-migrate.sh` never against hosted.
  BOTH migrations need FR-39 authorization; without them the new
  backend 500s on every ERP post.
- **Scratch reproduction of the full staged sequence — DONE
  (Wave 4, Gate A):** all 10 stages replayed from `main`, every
  stage tree-identical to the recorded ref (final tree `a61139be…`
  = `ae0e757`); logs `~/workspace/preflight-final-logs/gate-a/`.
  The §15 prefix is proven; Gate B/C/G merges were verified
  conflict-free by integration.
- **E2E rerun worker's first launch failed** (pnpm not in
  non-login shell PATH — fixed); a VM replacement mid-run
  SIGTERM-killed the first real rerun attempt at 8/57 (external
  kill, not a test failure; restarted from scratch, does not
  count as a run or retry).
- **Netlify credits NOT freshly verified** (192.8/300 as of
  2026-11-22 00:42 PKT); release publish = 15 credits, projected
  ~177.8. Re-read the dashboard before publishing.
- **Hosted CI NOT run.** Post-merge CI is a hard release gate.

## 14. Founder actions, in order

1. **FR-34** — Netlify lock re-verification (founder dashboard
   action, pre-merge): `FR-34: Netlify lock verified [date +
   time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8`.
2. **FR-02** — app release: `FR-02: approve merge + deploy of
   60e6e4e (Gate G + G2 verified, rollback proven)`.
3. **FR-39** — hosted migration authorization (BOTH migrations,
   D-9 channel): `FR-39: (a) SQL Editor — authorize applying
   20261123120000 + 20261123120001 hosted, in order, with proacl
   re-check`.
4. **FR-03** — docs release: `FR-03: approve merge of
   work/preflight-final-docs (tip SHA per handoff); vehicle = this
   branch (PR #6 superseded)`.
5. **FR-35** — smoke acknowledgment (recorded at smoke time):
   `bogus-login probe run, 403 as expected, log lines only, no
   audit event`.
6. **FR-01** — hosted backup/restore (the single biggest step to
   a first paying customer; unlocks real-data readiness).
7. **FR-04** — Pro $25/mo (or manual backup + local scratch
   only) — with the PITR correction: Pro does NOT include PITR.
8. **FR-38** — admin-role scope: intended as-is, narrow, or
   defer (§11 recommends (C) interim deferral of new Admin
   memberships).
9. **FR-40** — G-B2 corrective migration (authorize the build;
   rides a later release, not this one).
10. **FR-05** — the hold stays until FR-01 passes, FR-02/FR-03
    are approved, post-merge CI is green, and the founder lifts
    it. (Wave 4: FR-02/FR-03 NOT approved 2026-11-23 ~14:33 PKT.)

A generic "ship it" does not authorise the release. Each
approval is a separate one-line reply naming the exact commit.

## 15. What this program did NOT do

No merge into `main`. No deploy, no publish, no Netlify or
Render settings change. No production Supabase change. No
production secrets/env change. No hosted financial action. No
real customer data. No external accounts. No prospect/customer
contact. $0 spent. Production unchanged: main `23d622d`,
Netlify `6b01eda00da4112d6b93b5c8`, Render
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f`, live.

## 16. 24% program history (baseline, kept for the record)

The 24% program (2026-11-22) moved the score 76% → 79%
(core 83% → 86%, readiness 65% → 68%, path 58% → 61%) by
closing 19 of 86 reconciled gaps, integrating Candidates A and
B into the combined tree `53c7d3b` (API 463/2/0, vitest 145/145,
E2E 57/57 on that tree, Docker green, local restore drills
exit 0). Its full record is in `FINAL_EXECUTION_LEDGER.md`.
This 21% program builds on it: the final tree `ae0e757`
supersedes `53c7d3b` (which is NOT releasable — the P8 P0
docker-smoke defect — and `df333b8` supersedes it in turn).
