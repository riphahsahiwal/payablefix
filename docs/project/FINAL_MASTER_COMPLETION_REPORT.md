# PayableFix — Final Master Completion Report ("Final 24%" program)

**Date:** 2026-11-22. **Program:** close the final 24% from the
2026-11-22 76% scorecard. **Result: 79% complete, 21% remaining.**
**Base:** `main` @ `23d622d` (RC-3, production head, unchanged
throughout). **Candidates:** A
`work/24pct-c11e-po-normalization` @ `d17a9c7` (tree `76ff91b1…`),
B `work/24pct-docs-integration` @ `9b80d9f` (tree `88fb973a…`).
**Combined verification tree:** `work/24pct-final-combined` @
`53c7d3b` (tree `c18a1ff6`). **Nothing was merged into `main`,
deployed, published, or spent. $0.**

Companion documents (same directory unless noted):
`FINAL_COMPLETION_SCORECARD.md` (arithmetic),
`FINAL_REMAINING_GAPS.md` (86-gap reconciled register),
`FINAL_RELEASE_APPROVAL_PACKAGE.md` (release decision),
`FOUNDER_DECISION_REGISTER.md` (29 decisions, 1 closed in this
program), `FIRST_PAYING_CUSTOMER_PLAN.md`,
`CUSTOMER_VALIDATION_TRACKER.md` (0 interviews),
`FINAL_EXECUTION_LEDGER.md` (full history of this program),
`EXECUTIVE_SUMMARY.md`, `NEXT_SESSION_HANDOFF.md`.

## 1. Executive summary

The founder ordered the final 24% closed in one program on
2026-11-22, locally, on isolated branches, with nothing merged,
deployed, or charged without his separate approval. Sixteen
workstreams ran (GAP, AUDIT, DOCS, FOUNDER, CUSTOMER, SEC, AUTH,
ERP, OCR-blocked, BACKUP, FRONT, CI, ENG-RESUME, C11E, DOCSINT,
FINAL), plus the coordinator's integration. The program closed
19 of the 86 reconciled gaps (17 implemented, N-03 closed as
not-reproduced, N-07 evidence completed), merged the OCR
improvement branch and the session-expiry tests into the code
candidate, fixed eleven further engineering gaps in code
(C-05, C-06, C-08, C-15, C-16/B-08, N-04, B-04, C-07 remainder,
N-06 O-2/O-3, C-10, C-12+N-05, C-13), and integrated both
release candidates plus the docs branch inputs into one combined
tree that passed the full verification battery green
(API 463/2/0, vitest 145/145, E2E 57/57, Docker green, local
restore drills exit 0).

The score moved 76% → **79%** (core 83% → 86%, readiness 65% →
68%, path 58% → 61%). The remainder is now 21% (4 engineering /
12 founder / 3 customer / 2 infra points, GAP-count basis over
38 still-open actionable gaps). The founder share grew because
the engineering share shrank: the work is done; the decisions
are owed.

**What did not move, and must not be misread:** no founder
decision was taken (29 open → 28 open; FR-25 closed because its
engineering items finished, not because the founder ruled);
0 interviews were conducted; no hosted backup exists; the
hosted financial-action hold stays in force; real-data readiness
for real financial data is effectively **0** until the hosted
recovery gate is met, whatever the 68% says.

## 2. Baseline (what this program started from)

- `main` @ `23d622d` (RC-3, released 2026-11-22 ~00:19 PKT);
  production: Netlify deploy `6b01eda00da4112d6b93b5c8` @
  `23d622d`, Render deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`.
  Both unchanged throughout this program (re-checked 2026-11-22
  ~20:15 UTC: Netlify `/login` 200; Render `/health` empty on a
  10 s timeout — free tier asleep, not evidence of outage).
- Prior scorecard (`docs/master-completion-report` @ `9f695c8`):
  76% overall, core 83%, readiness 65%, path 58%, remaining 24%
  = 13 engineering / 7 founder / 4 customer (GAP-count basis
  over 51 actionable gaps).
- Prior candidates: code `rc/27pct-code-candidate-a` @ `8dcb9a9`
  (tree `7936da8c`, OPEN-1 Option A), docs
  `rc/27pct-docs-candidate` @ `0b51182` (tree `4461c942`).
- Gap register: 86 gaps (78 old + 8 new N-01–N-08) on
  `work/24pct-gap-reconciliation` @ `b90bcba`.
- Open draft PRs: #3, #6, #7, #8, #9, #10, #11, #14 (unchanged;
  PR #3 and #8 branches were merged directly into the
  candidates; the PRs themselves were not closed).

## 3. What changed (by workstream)

| Stream | Head | What it delivered (verified) |
|---|---|---|
| GAP | `b90bcba` | 86-gap reconciled register (628 lines); 10 reclassifications; E-05 Tesseract memory contradiction flagged; C-10 count corrected 26 → 24. |
| AUDIT | report only | Candidate diff audit (40 files +6,521/−86, tree confirmed); no HIGH-confidence findings; 6 uncovered items incl. stale `RC4_CODE_CANDIDATE.md`. |
| DOCS | `83d76d3` | Docs-candidate reconciliation (65 files: 48 needed-absent, 7 candidate-newer, 4 branch-newer, 6 identical, 7 contradictions; C-1 HIGH: approved invoice "can still be corrected" — patched in integration); Netlify balance NOT freshly verified (no CLI in env). |
| FOUNDER | `91ae931` | Founder Decision Register (1,413 lines, 29 open decisions FR-01–FR-29, 5 decided with evidence, 9 superseded/dropped). |
| CUSTOMER | `15b2cab` | Customer plan (906 lines), tracker (0 interviews, fields empty), 3 compliance drafts; no outreach, no price, no SOC 2/ISO claims. |
| SEC | `3c99fdf` | 4 defects fixed TDD (SEC-01 HIGH phantom-exception un-approval → 409; SEC-02 HIGH negative-amount corrections → 400; SEC-03 HIGH 500s on 4 inputs → 400; SEC-04 MEDIUM tax-rate bound 0–1); full API 390/3/0 on its branch. |
| AUTH | `73a8b8a` | 7 new tests, no app code changed; HTTPS probe: `ap_token` secure:true ×2; live CSP has NO unsafe-eval; unsafe-inline cannot be reduced safely (proven by proxy rewrite); FORCE RLS on 20 tables (new test); Docker gate green. |
| ERP | `c054273` | D-ERP-1 fixed (lock_timeout 10 s/5 s, 503 `ERP_POSTING_LOCK_TIMEOUT`); V1 deadlock fix re-verified; full API 355/3/0 on its branch; R1 NOT reproduced (5 rounds). |
| OCR | blocked | Execution-risk notice on worktree setup; worker stopped before any test/eval run; escalated for founder go-ahead. Its evidence items were closed by ENG-RESUME/C11E instead (N-07 done, OCR docs written). Worktree untouched since. |
| BACKUP | `5006d72` | Local restore drills PASSED; scripts hardened (pg-tools robust binary resolution, `pg_restore_checked`, manifest with SHA + tables + migrations, `--strict` doc check); 5 negative tests fail correctly; hosted proposal + acceptance tests. |
| FRONT | `3c96c79` | Vitest 143/143 (was 137); 4 defects fixed TDD (F1 variance cents, F2 negative-zero money, F3 search scope, F4 approvals truncation at 100); tsc/eslint/build exit 0, 11/11 pages. |
| CI | `4ade6f5` | CI gate proposal + release sequence + draft workflows (`workflow_dispatch`, paths filter dropped, `render-blueprint` job); correction: GitHub Actions is NOT billing-blocked for this repo (CI run 45000173314 success). |
| ENG-RESUME | `f30a24e` | Merged SEC+AUTH+ERP+BACKUP+FRONT + PR #8 (C-01) + §16 fixes: C-05, C-16/B-08, C-06, B-06, C-07 remainder, C-15, C-08, N-04, B-04, C-04, C-13, C-12+N-05, N-06 (O-2/O-3), C-10, C-11 code parts, C-09 partial (mechanism, not enforced), C-03/#3, B-05 log half, D-15/E-08/C-03#9 prep. Full API 458/2/0; eval re-runs green (V1 200/200, RW RapidOCR recall 1.0, FAA 0 both engines + variant-2); N-07 closed; N-03 coordinator decision: NOT REPRODUCED / likely false finding (30 attempts). |
| C11E | `d17a9c7` | C-11(e) PO-normalization guard `_repair_ocr_po_number` (OCR-path only, exact PO shape, FALLBACK confidence); full API 463/2/0; RW RapidOCR po_number F1 0.8469 → 1.0, PO_NOT_FOUND precision 0.25 → 1.0, PRICE_ABOVE_PO recall 0.5 → 1.0; E-05 resolved (686 MB = whole-runner-process peak; isolated Tesseract ~139–150 MB; RapidOCR 652 MB floor does not fit 512 MB). Candidate A final HEAD. |
| DOCSINT | `9b80d9f` | Candidate B base: docs candidate `0b51182` + precondition patch (C-1/C-2/C-4) + GAP/FOUNDER/CUSTOMER/DOCS/CI merges; 82 files +19,871/−260, docs-only except 2 draft workflow files; code == main's; ADR-0008 absent (forward reference — arrives with the code merge). |
| FINAL | `53c7d3b` / deliverables `see §13` | Combined tree + full §22 battery + scorecard + this report set. |

## 4. Every completed gap (19)

Closed as implemented + verified: B-04, B-06, B-08, C-01, C-04,
C-05, C-06, C-08, C-10, C-11, C-12, C-13, C-15, C-16, N-02,
N-04, N-05 (17). Closed as not-reproduced (coordinator
decision, 30 attempts, pre-existing FOR UPDATE guard + posting
re-check pin): N-03. Closed from implemented-not-tested (evidence
completed by ENG-RESUME/C11E re-runs): N-07. Full per-gap
evidence in `FINAL_REMAINING_GAPS.md` (each entry carries an
"Update (Final 24%)" line; counts verify 36/6/2/21/5/4/12 = 86).

## 5. Every unresolved gap (38 still open)

- **Still missing, locally implementable (2):** C-09 coverage
  gate (mechanism prepared, NOT enforced — founder floor policy
  owed), N-06 O-1 Idempotency-Key persistence (separate product
  decision; O-2/O-3 done).
- **Implemented, not sufficiently tested (6):** B-05 (monitoring
  log started, no 1-week log yet), B-07/C-17 (docker-smoke
  trigger fixed in draft, no CI run yet), C-02 (docs overhaul on
  Candidate B, vehicle decision owed), C-03 (PR merges partial:
  #3 merged, #9 coverage-checked, #7/#11/#14 on B, #10 partial),
  C-07 remainder (founder retry-policy ratification owed).
- **Founder-blocked (21):** B-01, B-02, B-03, B-11, C-14, D-01–
  D-07, D-09–D-15, N-01, N-08. Top-3: FR-01 backup/restore,
  FR-02 approve Candidate A, FR-04 Supabase Pro.
- **Customer-blocked (5):** E-01, E-02, E-03, E-04, E-08.
  0 interviews; no price; no pilot; no real invoices.
- **Infra/budget-blocked (4):** D-16, E-05, E-06, E-07.
- **No longer necessary (12):** D-08, F-01–F-11 (deferred by
  design; not part of the 21%).

## 6. Financial security

SEC-01–SEC-04 fixed + verified; Option A terminal rule pinned
by 24 tests; 9-path mutation audit (every path blocks with 409
or provably cannot alter an approved invoice); C-05/C-06/C-08/
C-16 close the fail-open holes found in this program. No Admin
bypass exists anywhere (verified: the approved-terminal guard
applies to all roles). Remaining caps: nonce-CSP not
implemented; no JWT revocation; hosted session expiry
unverified; O-1 open; N-01 no genuine-correction workflow
(the accepted cost of Option A — a wrong approved invoice has
no in-product correction path until the founder specifies the
un-approve/re-approval workflow). Score 90 → 92.

## 7. Authentication & sessions

Stub password login (403 on hosted) + Supabase Auth; rate limit
5/min per IP and per email; `ap_token` Secure ×2 (HTTPS probe);
live CSP has no `unsafe-eval` (0 occurrences); unsafe-inline
cannot be reduced safely (proven). FORCE RLS on 20 tables;
restricted-role tests 15 + 5; session-expiry tests merged and
passing 5/5 in E2E; session-security E2E 5/5. Remaining: no
HttpOnly/SSR, no JWT revocation, `ap_token` not HttpOnly,
hosted session expiry unverified (B-01), hosted cookie-flag
inspection never performed (B-02). Score 72 → 75.

## 8. Database isolation, RLS & audit

No migration changes in either candidate (latest
`20261115130001_fix_auth_uid_empty_claims.sql`, confirmed by the
Docker `/health` exact read). RLS + FORCE RLS on 20 tables;
audit hash chain append-only (trigger-enforced) and intact in
both restore drills (137 + 0 events). Audit payloads now carry
decision/posting-time total + currency + limit (C-16/B-08);
downloads, exports, and failed logins are audited (C-06).
Pre-change events cannot be backfilled — recorded honestly.
`/health` `schema_version` is now an exact migration read
(B-04), not a table-existence heuristic. Score 88 → 91.

## 9. ERP & posting

Mock adapter only; contract-tested (11 + 9 + 4 tests). Posting
re-check + terminal guard; failed-post recording with
`invoice_posting_failed` event + failed `erp_postings` row +
human retry with the same key; lock waits bounded (503
`ERP_POSTING_LOCK_TIMEOUT`); `get_draft_status` +
`health_check` on the interface; timeouts 5 s/30 s. No real
provider exists (E-04); no reconciliation; no circuit breaker;
founder retry-policy ratification owed. Score 78 → 81.

## 10. OCR & extraction

Text-layer default on hosted; RapidOCR default locally;
Tesseract alternative. C-01 merged: RW recall 0.5833 → 1.0.
C-11(e) guard: po_number F1 0.8469 → 1.0. Eval re-runs: V1
200/200 perfect; RW RapidOCR recall 1.0; 0 false
auto-approvals both engines + variant-2. E-05 corrected:
Tesseract ~139–150 MB fits the 512 MB free tier; RapidOCR
~652 MB floor does not. Hosted OCR still disabled (founder
deployment decision owed, FR-26). All quality numbers are
synthetic-fixture-only (E-08). Score 82 → 87.

## 11. Frontend

Vitest 145/145 (23 files); tsc/eslint/build exit 0, 11/11
pages. F1–F4 fixed (variance cents, negative-zero money,
search scope, approvals truncation at 100). E2E 57/57 incl.
approve/reject journeys, a11y (9 tests), screen-reader (8),
200% zoom + 320px reflow, session-expiry (5), session-security
(5). Mobile responsiveness: PASS by inspection only (no layout
measurement was possible) — stated, not upgraded. Copy-claims
audit: no unsupported claims found.

## 12. Docker & CI

Local Docker gate green via buildah (setns blocks `docker run`
on this VM): image `a8492d11e4e1…` (4th attempt — first three
failed on flaky PyPI downloads, the 4th with the host uv cache
mounted succeeded); fail-closed exit 1 + superuser guard (no
`.env` in the image); healthy `/health` ok, db up, exact
migration; in-container role `('ap_invoice_app', False,
False)`. Hosted CI: **no run exists on any combined candidate**
(branch pushes trigger nothing; a PR would create an
unapproved Netlify preview — none was created). GitHub Actions
is NOT billing-blocked for this repo (CI run 45000173314
success). Post-merge CI is therefore the first hosted-CI run
of the tree and is a hard gate before any deploy
(`CI_GATE_24PCT.md` §6). Score 79 → 81.

## 13. Recovery

Local backup drill exit 0 + restore drill exit 0 on the final
tree (backup 2026-11-22 ~20:51 PKT): dump 124 K, SHA-256
`58d1a043…`, storage 312 files/7.7 M, restore 4 s, 21 tables
match, manifest SHA matches, 7 migrations match repo +
manifest, FORCE RLS + 21 policies match source, documents
checked 1 (0 missing, 0 mismatches; 13 out-of-scope ambient
uploads reported, not failed, per design), audit chain intact
137 + 0. Scripts hardened; 5 negative tests fail correctly.
**Hosted backup still NOT implemented; the binary gate is
unmet; real-data readiness stays 0.** Score 35 → 40 (capped
hard by the hosted gate).

## 14. Operations & customer

Operations: monitoring log started (B-05); mandatory full-E2E
gate rule written (B-06 — note: the cited run count 46/46 needs
a refresh to 57/57 at the next checklist edit); ops docs +
checklists (2FA, old Render service, notifications, hosted
session-expiry check script). Monitoring remains GitHub
best-effort; D-11 remedy not applied. Score 70 → 72.
Customer: plan + tracker + compliance drafts complete;
**0 interviews, all real-response fields empty, no price, no
pilot, no outreach** — preparation only, never counted as
validation. Score 33 → 35. Documentation: Candidate B +
FINAL_* deliverables; score 90 → 93.

## 15. Test evidence (combined tree `53c7d3b`)

| Check | Result | Log |
|---|---|---|
| Full API suite | **463 passed / 2 skipped / 0 failed** (875 s, exit 0) | `24pct-final-logs/api-full.log` |
| Web vitest | **145/145** (23 files) | `vitest.log` |
| tsc `--noEmit` | exit 0 | `tsc.log` |
| ESLint | exit 0 | `eslint.log` |
| Production build | exit 0, 11/11 pages | `web-build.log` |
| E2E (canonical `make e2e`) | **57/57, single clean run, 15.3 min, exit 0** | `e2e-full.log` |
| ruff check / format | clean / 93 files formatted | `ruff.log`, `ruff-format.log` |
| mypy (`src`) | clean, 42 files | `mypy.log` |
| CI secret-scan grep | 0 matches | `secret-scan.log` |
| pip-audit | 0 vulnerabilities | `pip-audit.log` |
| Docker build (buildah) | image `a8492d11e4e1…`, exit 0 (4th attempt) | `docker-build*.log` |
| Docker fail-closed | exit 1 + superuser guard | `docker-failclosed.log` |
| Docker healthy | `/health` ok, db up, exact migration | `docker-health.json`, `docker-healthy.log` |
| Docker in-container role | `('ap_invoice_app', False, False)` | `docker-role.log` |
| Backup drill | exit 0 (restore 4 s, 21 tables, audit intact) | `backup-drill.log` |
| Restore drill | exit 0 (SHA match, 21 tables, 21 policies) | `restore-drill.log` |

Per-file API counts (from the run's collect): adversarial 25 +
20, decision guards 20, Option-A 24, concurrency 8, ERP posting
11 + 9 + 4, reliability 15 + 7, RLS app-role 15, audit events 7
+ payload 3, extraction 27 + 10 + 5 + 5, settings validation 9,
C-08 validation 3, health/B-04 2, blueprint 2. E2E breakdown (sums to 57): a11y 9, screen-reader 8, errors 6,
session-security 6, login 5, security-headers 5, session-expiry
5, zoom-200 4 (3 at 200% + 1 reflow at 320px), p2 fixes 2,
reject 2, audit 1, duplicate 1, exception-approve 1,
upload-clear 1, auth setup 1.

Incidents during verification: pnpm missing post-VM-replacement
(reinstalled 9.12.3 to `~/.local/bin`); buildah missing
post-VM-replacement (reinstalled 1.33.7 via apt); Docker builds
1–3 failed on flaky PyPI downloads (4th with host uv cache
mounted succeeded); backup drill first attempt failed on a
missing `apps/storage` symlink in the worktree (added, re-ran
green); a `pkill` cleanup pattern matched its own shell and
killed the exec (role check had already succeeded and was
logged; cleanup completed in a follow-up call). E2E fixture
PDFs are regenerated by `global.setup.ts` on every run (13
files, 2-line diffs) and were restored afterwards; the tree
stayed at the verified HEAD.

## 16. Commit hashes

- Production: `main` @ `23d622d`; Netlify
  `6b01eda00da4112d6b93b5c8`; Render `dep-dc0jj5m1egvs7385fp1g`
  @ `804e36f`. Rollback targets (unchanged).
- Candidate A: `work/24pct-c11e-po-normalization` @ `d17a9c7`,
  tree `76ff91b12fa5b316319d9da94f428d12d0c44254` (from `8dcb9a9`
  via ENG `f30a24e`; full API suite ran on `ec99b7e`,
  `d17a9c7` differs by a docs-only commit).
- Candidate B: `work/24pct-docs-integration` @ `9b80d9f`, tree
  `88fb973a76a130b81b0ca90d54297c318c0fd962` (docs-only vs main
  except 2 draft workflow files; code == main's).
- Combined verification tree: `work/24pct-final-combined` @
  `53c7d3b`, tree `c18a1ff63015a38852dc8c886245d7fe8518ee52`
  (merge `aa2cb84`: B first — clean, tree == B's tree; then A —
  6 doc/workflow conflicts, no application code, resolved by
  hand; fix-up `53c7d3b` for an ADR table row break). App code
  on the combined tree is byte-identical to Candidate A
  (verified: `git diff d17a9c7 HEAD -- apps/ supabase/ eval/
  scripts/ Makefile` is empty; the only non-`.md` differences
  vs A are the 2 CI workflow files from B).
- Deliverables branch: `work/24pct-final-deliverables` (from
  `9b80d9f`; HEAD + tree in `NEXT_SESSION_HANDOFF.md`).

## 17. Scores

Overall **79%** (was 76%); core **86%** (was 83%);
real-customer readiness **68%** (was 65%, software only —
effectively 0 for real data until the backup gate is met);
path to first paying customer **61%** (was 58%). Remaining
**21%** = 4 engineering / 12 founder / 3 customer / 2 infra
(GAP-count basis over 38 still-open actionable gaps).
Full arithmetic in `FINAL_COMPLETION_SCORECARD.md`
(Python re-checked).

## 18. Remaining founder actions (in order)

FR-01 hosted backup + restore authorization (the biggest
single lever) · FR-02 approve Candidate A `d17a9c7` (merge +
deploy) · FR-04 Supabase Pro $25/mo (or alternative scratch
target) · FR-03 approve Candidate B `9b80d9f` (merge) · FR-05
lift the hosted financial-action hold · FR-06 currency policy ·
FR-07 credit-note workflow · FR-10 pilot terms · FR-11 price ·
FR-13 lead the 10 + 5 interviews · FR-12 first ERP · FR-16
session security · FR-15 rejection-final semantics · FR-08
pilot financial-policy bundle · FR-09 future correction
workflow · FR-19 hosted session-expiry check · FR-18
password-reset + MFA scope · FR-17 nonce-CSP · FR-27 real-data
onboarding criteria · FR-14 INV-2026-207 disposition · FR-20
GitHub 2FA by 2026-12-08 · FR-21 notification settings ·
FR-22 monitoring remedy · FR-26 hosted OCR option (with the
corrected Tesseract figures) · FR-24 coverage-gate policy +
S-01 + S-09 · FR-23 old Render service fate · FR-28
security-disclosure contact · FR-29 explainer checkpoint.
FR-25 is CLOSED in this program (R1/R3/R5 engineering items
finished; no founder reply needed). Full text + one-line reply
formats in `FOUNDER_DECISION_REGISTER.md`.

## 19. Remaining customer actions

None by agents: no outreach, no invented interviews, no real
invoices, no real ERP, no charges. The founder leads the 10 +
5 discovery interviews personally; the tracker stays empty
until real findings exist. The first paying customer is blocked
by FR-01, FR-02/FR-03, FR-04, FR-05, FR-06/FR-07, FR-10,
FR-11, and E-01 — all still open.

## 20. Next release strategy

1. Founder approves Candidate B `9b80d9f` (docs merge,
   `[skip netlify]`, no publish) and Candidate A `d17a9c7`
   (merge + deploy), each naming its exact commit.
2. Merge B first, then A, each with a merge commit (never
   squash/fast-forward); verify tree-equality after each merge.
3. Post-merge CI gate on the exact new `main` head (CI 5 jobs +
   Docker smoke, `CI_GATE_24PCT.md` §6) — the first hosted-CI
   run of the tree; no deploy before it passes.
4. Render redeploy first, verify `/health` + read-only smoke;
   then Netlify publish (fresh credit-balance read first:
   last verified 192.8/300, projected ~177.8 after one publish;
   balance NOT freshly verified — re-read it).
5. Hosted smoke (read-only first, SELECT-only count checks
   before/after); update `RELEASE_CHECKLIST.md` rollback targets
   to the new deploy IDs; record everything in the ledger.
6. Separately afterwards: hosted backup authorization (FR-01),
   recovery gate, pilot terms, price, interviews — the ladder in
   the scorecard's "Readiness is not permission".

## 21. Discrepancies and honest limits (carried forward)

- E-05 Tesseract memory: RESOLVED (686 MB was RapidOCR's memory
  misattributed; isolated Tesseract ~139–150 MB).
- C-10 count: 24 files (not 26); now closed (ruff format clean).
- P3 "39 files" = 38 docs + 1 log (cosmetic).
- Stale numbers inside the docs candidate: `RELEASE_CHECKLIST.md`
  cited "last full run: 40/40" then "46/46" — the full suite is
  now 57/57; the count needs a refresh at the next checklist
  edit (B-06 rule itself is in force).
- Two master reports diverged (docs candidate vs docs branch);
  this FINAL report supersedes both for the 24% program.
- Two recovery specs (PR #9 vs P1's rewrite): coverage check
  done (`docs/recovery/PR9_COVERAGE_CHECK.md`); PR #9 must not
  be merged over P1's rewrite blindly.
- PRs #3 and #8 branches were merged directly into the
  candidates; the PRs themselves were not closed.
- Netlify credit balance NOT freshly verified (192.8/300,
  2026-11-22 00:42 PKT); the 177.8 projection is arithmetic.
- No GitHub Actions run exists on any combined candidate; all
  verification evidence in this program is local-only.
- Mobile responsiveness PASS BY INSPECTION ONLY.
- The OCR execution-risk block stands: the OCR worktree was not
  touched; its evidence was closed by other streams.
- VM replacements #13–14 wiped buildah/pnpm/PostgreSQL binaries
  during this program; all recovered per `~/AGENTS.md`.
