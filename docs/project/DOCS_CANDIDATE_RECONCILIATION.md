# Docs-Candidate Reconciliation — `rc/27pct-docs-candidate` @ `0b51182`

**Date:** 2026-11-22. **Agent:** DOCS workstream (Final 24% program).
**Scope:** reconcile the docs candidate against production `main` @ `23d622d`,
the Option A code candidate `rc/27pct-code-candidate-a` @ `8dcb9a9`, and the
docs branch `docs/master-completion-report` @ `9f695c8`. No merge performed.
Nothing merged, deployed, published, or spent. All figures below were
re-derived from the git objects in this task (blob comparisons, diff stats,
`git grep` on the cited revisions), not copied from the integration record.

## 1. Topology — read this first, it changes the merge math

The three lines do **not** share the base the briefs imply:

| Line | Head | Base / ancestry |
|---|---|---|
| Production main | `23d622d` | RC-3 release (merge of PR #18) |
| Docs candidate | `0b51182` | Docs line @ `f376177` (gap matrix) + P3 merge `f19c2d4` + DOCS merge `6207063` + record `0b51182`. Its merge-base with main is `23d622d`, but its first-parent history runs through the old docs line, **not** through main. |
| Code candidate A | `8dcb9a9` | Main `23d622d` + P0 + P1 + P2 + OPEN-1 Option A delta. Merge-base with main is `23d622d`. |
| Docs branch | `9f695c8` | Old master-report line (pre-RC-3 base) + gap matrix `f376177` + final deliverables `c28346d` + OPEN-1 resolution `9f695c8`. Merge-base with the docs candidate is `f376177`; with the code candidate, `f2ced52`. |

Two consequences, both verified by diff:

1. **The docs branch carries STALE CODE.** `git diff 23d622d 9f695c8` touches
   35 code files, all regressions against main — e.g. `config.py` on the
   branch lacks `_find_project_root()` (the RC-2 Docker fix that main has),
   and the branch deletes test files main has (`test_db_role.py`,
   `test_decision_guards.py`, `test_erp_posting.py`, `test_reliability.py`,
   `test_extraction_timeout.py`, `cookies-http/secure.test.tsx`,
   `security-headers.test.tsx`) plus `docs/security/*` evidence and
   `docs/testing/TEST_ENVIRONMENT.md`. The `f376177 → 9f695c8` delta itself
   is docs-only (7 files), so the staleness predates the final deliverables.
   **Never merge `docs/master-completion-report` wholesale into main.**
   Only its docs may move, cherry-picked or rebased onto the new main.
2. **The docs candidate's code equals main's code.** The P3/DOCS merges
   (both main-based) restored main's code over the old docs-line base
   (`f376177 → 0b51182`: 120 files, incl. the 35 code files back to main's
   versions). Hence the docs-only guard result stands: `23d622d → 0b51182`
   is **65 files, +12,385/−249, all docs/root docs** (64 files +12,159/−249
   at merge head `6207063`; the record commit `0b51182` adds the 65th file,
   `RC4_DOCS_CANDIDATE.md`, +226 lines — the same scope note as execution
   report §28.6).

## 2. Disposition summary (65 files)

| Disposition | Count | Meaning |
|---|---|---|
| NEEDED — absent from the docs branch | 48 | New content the branch does not have at all. Take the candidate's version. |
| NEEDED — candidate newer (branch == main) | 7 | Branch still has main's version; candidate's edit is the newer one. Take the candidate's version. |
| FLAG — branch newer, do NOT take candidate version | 4 | Candidate carries the 2026-11-18 versions; the branch recalculated them on 2026-11-22. Merging the candidate as-is puts stale files on main (see C-5). |
| COVERED — byte-identical on the branch | 6 | Same blob on both lines. Merging the candidate changes nothing for these files. |
| **Total** | **65** | |

Contradictions found: **7** (C-1 High, C-4/C-5 Medium, C-2/C-3/C-6 Low,
C-7 info). Duplicates/obsolete: **0 pure duplicates**; 2 superseded-but-keep
records (see §5). Files the docs candidate **lacks** (live elsewhere):
17 code-candidate docs + 3 branch-only final deliverables (see §6).

## 3. File-by-file disposition

`C` = candidate `0b51182`, `B` = branch `9f695c8`, `M` = main `23d622d`,
`A` = code candidate A `8dcb9a9`. "Blob" comparison is exact
(`git rev-parse <rev>:<path>`).

### 3.1 NEEDED — absent from the docs branch (48)

| # | File | Note |
|---|---|---|
| 1 | `docs/adr/0001-ai-reads-deterministic-decides.md` | Restored by DOCS stream; absent from main and branch. |
| 2 | `docs/adr/0002-supabase-netlify-free-tier.md` | As above. |
| 3 | `docs/adr/0003-llm-ladder.md` | As above. |
| 4 | `docs/adr/0004-mock-erp-first.md` | As above. |
| 5 | `docs/adr/0007-interim-csp-secure-cookies.md` | New (F2 interim policy; nonce CSP + HttpOnly SSR cookies remain follow-ups). Consistent with live headers in `KNOWN_GOOD_DEPLOYMENTS.md` (CSP `script-src 'self' 'unsafe-inline'`, no `unsafe-eval`). |
| 6 | `docs/commercial/BUYING_PROCESS_AND_OBJECTIONS.md` | P3; 9 commercial files, all absent from branch. |
| 7 | `docs/commercial/CURRENT_WORKFLOW_QUESTIONNAIRE.md` | P3. |
| 8 | `docs/commercial/DISCOVERY_INTERVIEW_GUIDE.md` | P3. |
| 9 | `docs/commercial/EVIDENCE_TRACKER.md` | P3. |
| 10 | `docs/commercial/INTERVIEW_NOTES_TEMPLATE.md` | P3. |
| 11 | `docs/commercial/PAID_PILOT_PREPARATION.md` | P3. |
| 12 | `docs/commercial/PRICING_MODELS_COMPARED.md` | P3. |
| 13 | `docs/commercial/QUALIFICATION_SCORECARD.md` | P3. |
| 14 | `docs/commercial/RECRUITMENT_CRITERIA.md` | P3. |
| 15 | `docs/compliance/ACCESS_CONTROL_MATRIX.md` | P3; 18 compliance files, all absent from branch (see C-2 on the "19" miscount). |
| 16 | `docs/compliance/AUDIT_LOGGING_POLICY.md` | P3. |
| 17 | `docs/compliance/AUTHENTICATION_MODEL.md` | P3. |
| 18 | `docs/compliance/BACKUP_RESPONSIBILITIES.md` | P3. States plainly there is **no hosted backup** and Supabase Free has none — consistent with the execution report (gate G-3 unmet). No contradiction. |
| 19 | `docs/compliance/CUSTOMER_DATA_HANDLING_POLICY.md` | P3. |
| 20 | `docs/compliance/DATA_DELETION_PROCEDURE_PROPOSAL.md` | P3. |
| 21 | `docs/compliance/DATA_FLOW_DIAGRAM.md` | P3. |
| 22 | `docs/compliance/DATA_INVENTORY.md` | P3. |
| 23 | `docs/compliance/DATA_PROCESSING_AGREEMENT_STARTER.md` | P3. |
| 24 | `docs/compliance/FIRST_CUSTOMER_SECURITY_FAQ.md` | P3. |
| 25 | `docs/compliance/INCIDENT_RESPONSE_PLAN.md` | P3. |
| 26 | `docs/compliance/INFRASTRUCTURE_AND_SUBPROCESSORS.md` | P3. Subprocessor table (Netlify 192.8/300, Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`, Supabase `ap-invoice-pilot`, no auto backups) matches `KNOWN_GOOD_DEPLOYMENTS.md`. No contradiction. |
| 27 | `docs/compliance/PRIVACY_POLICY_DRAFT.md` | P3. |
| 28 | `docs/compliance/RETENTION_POLICY_PROPOSAL.md` | P3. |
| 29 | `docs/compliance/SECURITY_DISCLOSURE_PROCESS.md` | P3. |
| 30 | `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md` | P3. |
| 31 | `docs/compliance/TENANT_ISOLATION_MODEL.md` | P3. |
| 32 | `docs/compliance/TERMS_OF_SERVICE_ISSUES.md` | P3. |
| 33 | `docs/demo/SALES_PACKAGE.md` | P3. Hosted synthetic-data sales demo (20-min script, scenarios S-1–S-6). Complementary to, not a duplicate of, code candidate A's `DEMO_EXPERIENCE.md` (local 10-min walkthrough, demo accounts) — different audience, scope, and data. Keep both. |
| 34 | `docs/operations/COLD_START_AND_RESOURCE_LIMITS.md` | P3. Free-tier limits + credit monitoring + `[skip netlify]` cost rules; figures agree with the cost review (`COST_AND_FREE_TIER_REVIEW.md`). |
| 35 | `docs/operations/GITHUB_2FA_CHECKLIST.md` | P3. |
| 36 | `docs/operations/HEALTH_CHECK_RUNBOOK.md` | P3. |
| 37 | `docs/operations/INCIDENT_COMMUNICATION_AND_ESCALATION.md` | P3. |
| 38 | `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` | P3. The deploy register: Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`, Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`, credits 192.8/300 verified 2026-11-22 00:42 PKT. Authoritative for hosted figures. |
| 39 | `docs/operations/LOG_REVIEW.md` | P3. |
| 40 | `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` | P3. |
| 41 | `docs/operations/NOTIFICATION_SETTINGS.md` | P3. |
| 42 | `docs/operations/OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md` | P3. Recommends deleting only the old failed service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`), after two checks, founder decision (gate C-10). Deletes nothing itself. Consistent with `KNOWN_GOOD_DEPLOYMENTS.md`. |
| 43 | `docs/operations/ROLLBACK_CHECKLIST.md` | P3. |
| 44 | `docs/project/27PCT_DOCS_LOG.md` | DOCS work log. Keep as record. Contains the C-1 stale claim at line 82 (see §4). |
| 45 | `docs/project/27PCT_P3_LOG.md` | P3 work log (39 files; "39 new documents" — see C-3). Keep as record. |
| 46 | `docs/project/RC4_DOCS_CANDIDATE.md` | Integration record. Keep as record. Contains the C-2 miscount (§2 says compliance "19 new"). |
| 47 | `docs/testing/COVERAGE-2026-11-22.md` | DOCS. API 314/3/0, 89% (3,039 stmts), web 79.88/73.38/65.61 — scoped to the **main baseline**. Supersedes the branch-deleted `COVERAGE-2026-11-18.md`. Stale after the code-candidate merge (API 346/3/0 on `8dcb9a9`); re-measure then, do not block on it now. |
| 48 | `docs/testing/PERFORMANCE-2026-11-22.md` | DOCS. Scoped to worktree @ `23d622d`, local VM, 22-invoice seed; no enterprise-scale claims. Keep. |

### 3.2 NEEDED — candidate newer, branch still has main's version (7)

| # | File | Note |
|---|---|---|
| 1 | `API.md` | DOCS reconciled to RC-3 (23 routes enumerated from routers; F1 guards, export cap, rematch terminal guard). **BUT see C-1**: lines 102/169 state an approved invoice "can still be corrected" — overturned by the Option A ruling. Take the candidate's version only with the C-1 fix applied. |
| 2 | `ARCHITECTURE.md` | DOCS reconciled to RC-3 (§§11–14, OCR §14.3). OCR figures agree with ADR-0005 (RapidOCR 652–693 MB vs 512 MB Render; hosted `text_layer` only) and correct the old unsourced "~1.3 GB" figure. No contradiction with the code candidate. |
| 3 | `DATABASE.md` | DOCS reconciled to RC-3. No contradiction found. |
| 4 | `README.md` | DOCS reconciled to RC-3. No contradiction found. |
| 5 | `SETUP.md` | DOCS reconciled to RC-3. No contradiction found (no CSP/header claims that conflict with P0). |
| 6 | `TESTING.md` | DOCS reconciled to RC-3. No approved/terminal claims. No contradiction found. |
| 7 | `docs/adr/README.md` | DOCS rewrote the ADR index: ADR-002 Vercel→Netlify, ADR-003 "not implemented", ADR-005 decided, ADR-007 added, ADR-006 dropped with reason (see C-6). Take the candidate's version; the code candidate's ADR-008 row must be appended by hand at code-merge time (see §7). |

### 3.3 FLAG — branch newer, do NOT take the candidate's version (4)

| # | File | Candidate (stale) | Branch (correct) |
|---|---|---|---|
| 1 | `docs/project/COMPLETION_SCORECARD.md` | 2026-11-18, base main @ `f2ced52`, overall **73%** | 2026-11-22 recalculation, base `23d622d` + 27% branches, **75% → 76%** after OPEN-1 Option A (areas 1 and 3 moved +2/+3; remainder 25% → 24%). Diff `0b51182 → 9f695c8`: +100/−52. |
| 2 | `docs/project/EXECUTION_LEDGER.md` | Pre-program ledger (ends 2026-11-18) | +242 lines, pure addition: full 27% program record (GAP/P0/P1/P2/P3/DOCS/INT-1/INT-2/FINAL-DOCS) + OPEN-1 resolution. |
| 3 | `docs/project/EXECUTIVE_SUMMARY.md` | 2026-11-18, 27-section master report as evidence | 2026-11-22 rewrite (+133/−56): 75% → **76%**, core 81% → **83%**, readiness 62% → **65%** (software only), path 55% → **58%**, with the hosted-backup caveat (real-customer readiness effectively 0 until the backup gate is met). |
| 4 | `docs/project/REMAINING_GATES.md` | 2026-11-18 gates | +127/−18: 2026-11-22 update preserving prior entries, incl. the full OPEN-1 resolution record (founder ruled Option A; `8dcb9a9` battery API 346/3/0, web 137/137, E2E 46/46; `031c68d` superseded). |

Resolution (see §7): merging the candidate first puts the stale 2026-11-18
versions on main; that is acceptable **only** if the branch's newer versions
are applied immediately afterwards (step 3 of the release order). The four
files must never be merged in the candidate→branch direction.

### 3.4 COVERED — byte-identical on the branch (6)

| # | File | Note |
|---|---|---|
| 1 | `docs/project/GAP_MATRIX_27_PERCENT.md` | Identical blob (`f376177`). 78 gaps A15/B11/C17/D16/E8/F11. |
| 2 | `docs/project/MASTER_COMPLETION_REPORT.md` | Identical blob — the pre-program 27-section report. No OPEN-1 mention. Superseded as the *current* record by the branch-only `MASTER_27_PERCENT_EXECUTION_REPORT.md` (33 sections), which the candidate lacks — see §6. Keep as historical record; do not delete. |
| 3 | `docs/project/RELEASE_APPROVAL_PACKAGE.md` | Identical blob. Historical. |
| 4 | `docs/project/RELEASE_APPROVAL_PACKAGE_RC2.md` | Identical blob. Historical. |
| 5 | `docs/project/RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md` | Identical blob. Historical. |
| 6 | `docs/project/RELEASE_APPROVAL_PACKAGE_RC3.md` | Identical blob. Historical. |

## 4. Contradictions (with resolution recommendations)

### C-1 — HIGH — Approved-invoice correction: candidate says correctable, the ruling says terminal

- **Candidate side:** `API.md:102` — "Posted and rejected invoices cannot
  be corrected (409 `INVOICE_TERMINAL`); an approved invoice can still be
  corrected, but its decided exceptions are history and are not
  regenerated." `API.md:169` — the 409 row repeats it ("field-correction
  on a posted or rejected invoice — an approved invoice can still be
  corrected"). `docs/project/27PCT_DOCS_LOG.md:82` — "field-correction
  terminal on posted/rejected only (an approved invoice can still be
  corrected)."
- **Correct side:** code candidate A — ADR-0008
  (`docs/adr/0008-approved-invoices-terminal.md`, "Decided 2026-11-22,
  founder ruling, OPEN-1 Option A"), `FINANCIAL_POLICY_OPTIONS.md` §21
  ("Approved-invoice correction (OPEN-1 — DECIDED 2026-11-22)"), and the
  branch's `REMAINING_GATES.md` / execution report §23. `PATCH
  /invoices/{id}/fields` on an approved invoice is refused with 409
  `INVOICE_TERMINAL`; the terminal set is `posted`, `rejected`,
  `approved` on both the correction and rematch paths; no admin bypass.
  The candidate's text describes main `23d622d` behaviour (approved was
  correctable by design on RC-3), which the founder's ruling overturns.
- **Evidence:** `git show 8dcb9a9:docs/adr/0008-approved-invoices-terminal.md`;
  `git show 0b51182:API.md` lines 102/169; execution report §23
  (resolution, 2026-11-22).
- **Recommendation:** do NOT merge the candidate's `API.md` as-is. Apply a
  docs-only patch first (or as part of the merge resolution): change line
  102 to "Posted, rejected, and approved invoices cannot be corrected
  (409 `INVOICE_TERMINAL`); a genuinely wrong approved invoice has no
  correction path today — see ADR-0008"; fix the line-169 409 row the same
  way; annotate `27PCT_DOCS_LOG.md:82` as superseded by ADR-0008
  (logs are records — annotate, do not rewrite history). Cost: $0,
  `[skip netlify]`.

### C-2 — LOW — P3 compliance count: "19" vs 18

- **Candidate side:** `RC4_DOCS_CANDIDATE.md` §2 says P3 brought in
  `docs/compliance/*` "(19 new)".
- **Correct side:** **18** — verified by file list (§3.1 rows 15–33,
  18 files) and by the P3 log ("Compliance — `docs/compliance/` (18 new
  files)"). Already recorded in execution report §28.2.
- **Recommendation:** correct the one line in `RC4_DOCS_CANDIDATE.md`
  (or annotate it) in the same docs-only patch as C-1.

### C-3 — LOW — P3 "39 new docs" vs 39 files

- **Candidate side:** `27PCT_P3_LOG.md:9` "39 new documents".
- **Correct side:** **39 new files, of which 38 are docs and 1 is the work
  log** (10 ops + 18 compliance + 9 commercial + 1 demo + 1 log).
  Already recorded in execution report §28.3.
- **Recommendation:** annotate the log line; no content action.

### C-4 — MEDIUM — `RELEASE_CHECKLIST.md` (old 2026-11-18 file) carries stale hosted figures

- **Candidate-internal conflict:** `docs/operations/RELEASE_CHECKLIST.md`
  §3 says the Netlify balance is "current: 223.7/300" and §5 names
  rollback targets Netlify `6afc2e548dc8d7f505a6e0b1` (@ `658e8b7`,
  2026-11-17) and Render `dep-dbtscvh42hec73ascn9g` (@ `5a32504`).
  The candidate's own `KNOWN_GOOD_DEPLOYMENTS.md` + `COLD_START_AND_RESOURCE_LIMITS.md`
  + `INFRASTRUCTURE_AND_SUBPROCESSORS.md` say **192.8/300 (verified
  2026-11-22 00:42 PKT)** and rollback targets `6b01eda00da4112d6b93b5c8`
  (@ `23d622d`) and `dep-dc0jj5m1egvs7385fp1g` (@ `804e36f`).
- **Correct side:** 192.8/300 and the newer deploy IDs (RC-3 record).
  The checklist is a pre-existing 2026-11-18 file the P3 stream
  deliberately did not touch (P3 log; execution report §12 C-12 records
  the checklist as stale, §6 lacking the API-first order).
- **Recommendation:** update `RELEASE_CHECKLIST.md` §§3/5 figures in the
  same docs-only patch as C-1 (docs-only, `[skip netlify]`). The §6
  merge-order gap (API-first) is already tracked as C-12; fixing the
  figures does not close C-12.

### C-5 — MEDIUM — Four project files: candidate's 2026-11-18 versions vs branch's 2026-11-22 versions

- See §3.3. Candidate: scorecard 73% (base `f2ced52`); branch: 76%
  (base `23d622d`, OPEN-1 resolved). The candidate's versions are not
  wrong for their date — they are superseded.
- **Recommendation:** merge order handles it (§7 step 3): docs candidate
  first, then immediately apply the branch's newer four files plus the
  three branch-only files. Never apply them in the reverse direction.

### C-6 — LOW — ADR-006 dropped by the candidate, kept by the code candidate's index edit

- **Candidate side:** `docs/adr/README.md` drops the ADR-006 row
  ("Postgres queue instead of Redis/Celery") with the note "the evidence
  is too thin — the `jobs` table exists but no code uses it."
- **Code-candidate side:** `8dcb9a9`'s `docs/adr/README.md` edit only
  appends the ADR-008 row after the ADR-006 row, keeping ADR-006 listed
  as Accepted.
- **Correct side:** the candidate's drop (the DOCS stream verified the
  claim from code). The two README edits overlap textually and will need
  a manual merge either way.
- **Recommendation:** at the code-candidate merge, resolve
  `docs/adr/README.md` by hand: keep the candidate's table (incl. the
  ADR-006 drop and ADR-007 row) and append the ADR-008 row. Do not let a
  textual auto-merge silently resurrect ADR-006 or drop ADR-008.

### C-7 — INFO — OCR memory figures differ between measurements, same conclusion

- ADR-0005 (on main, 2026-11-15): RapidOCR peak RSS **652 MB bare /
  693 MB in-app**, ~850 MB combined with the API worker.
- P2 eval (`docs/ocr/OCR_EVAL_27PCT.md`, code candidate A, 2026-11-21):
  RapidOCR max RSS **~766 MB** (17 variant-1 cases); ~680 MB vs
  Tesseract ~139 MB in the cross-engine read.
- **No contradiction:** different measurements (single 200-DPI scan vs
  17-case eval); both exceed the 512 MB Render free tier, so the decision
  (hosted `text_layer` only, OCR worker deferred) is unchanged. The
  candidate's `ARCHITECTURE.md` §14.3 already corrects the old unsourced
  "~1.3 GB" figure. Note the newer 766 MB figure in the cost review;
  no doc change required.

### Checked and NOT contradictory

- `BACKUP_RESPONSIBILITIES.md`, `INFRASTRUCTURE_AND_SUBPROCESSORS.md`:
  no hosted backup, Supabase Free no auto backups, RPO 24h / RTO 48h
  provisional planning targets — agree with the execution report.
- `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`: only the old failed
  service, founder decision, deletes nothing — agrees with the register.
- `COLD_START_AND_RESOURCE_LIMITS.md` credit figures (192.8/300,
  15-credit publishes, ~0.1–0.2 drift, reset Dec 15) agree with the
  RC-3 record and the cost review.
- `SALES_PACKAGE.md` vs `DEMO_EXPERIENCE.md`: complementary, not
  duplicates (§3.1 row 34).
- `COVERAGE-2026-11-22.md` / `PERFORMANCE-2026-11-22.md`: correctly
  scoped to the main baseline; stale after the code merge, not wrong now.

## 5. Duplicates / obsolete

- **No pure duplicates** in the candidate: no file duplicates another
  file's content under a different name.
- **Superseded but keep:** `MASTER_COMPLETION_REPORT.md` (27-section,
  pre-program) — superseded as the current record by the branch-only
  `MASTER_27_PERCENT_EXECUTION_REPORT.md`; keep as the historical record.
- **Superseded, already handled:** `COVERAGE-2026-11-18.md` was deleted
  on the branch; the candidate does not restore it — correct.
- **Work logs** (`27PCT_DOCS_LOG.md`, `27PCT_P3_LOG.md`,
  `RC4_DOCS_CANDIDATE.md`): records, not user-facing docs; keep, with
  the C-1/C-2 annotations above.

## 6. What the docs candidate does NOT contain (gaps, not defects)

These live elsewhere and must not be assumed to arrive with the docs merge:

| Files | Where they live | Arrives with |
|---|---|---|
| ADR-0008, `FINANCIAL_POLICY_OPTIONS.md`, `DEMO_EXPERIENCE.md`, `demo-walkthrough.sh`, `docs/erp/*` (3), `docs/ocr/OCR_EVAL_27PCT.md`, `docs/recovery/*` (3), `docs/security/AUDIT_27PCT.md`, `27PCT_P0_LOG.md`, `27PCT_P1_LOG.md`, `27PCT_P1_RELIABILITY_REVIEW.md`, `27PCT_P2_LOG.md`, `RC4_CODE_CANDIDATE.md` (17 files) | Code candidate A `8dcb9a9` | Code-candidate merge (§7 step 2). |
| `MASTER_27_PERCENT_EXECUTION_REPORT.md` (33 sections, 1,508 lines), `FINAL_RELEASE_CANDIDATE_PACKAGE.md` (incl. Candidate 1A), `FOUNDER_ACTION_PLAN.md` | Docs branch `9f695c8` only | Step 3 of the release order, rebased onto the new main. Never by merging the docs branch. |
| `docs/adr/0005-worker-hosting.md` | Already on main | — (candidate's README references it correctly). |
| `docs/adr/0006-*` | Does not exist anywhere (ADR-006 was never a file; only a README row) | — (the candidate's drop of the row is consistent). |

## 7. Proposed release order

This order **keeps** execution report §32's sequence (docs first, code
second) and adds the preconditions this reconciliation found. It
minimizes conflicts (one manual file) and Netlify builds (one publish
total for both merges).

| Step | Action | Cost | Notes |
|---|---|---|---|
| 0 | **Precondition patch (docs-only):** C-1 `API.md` fix (2 spots) + `27PCT_DOCS_LOG.md:82` annotation; C-2 "19"→"18" in `RC4_DOCS_CANDIDATE.md`; C-4 `RELEASE_CHECKLIST.md` §§3/5 figures. Commit with `[skip netlify]`. | $0 / 0 credits | Apply on top of the docs candidate line (or as the merge resolution). Do not merge the candidate's `API.md` unpatched. |
| 1 | **Founder approves docs-candidate merge** (`0b51182` + step-0 patch). Merge commit (not squash) with `[skip netlify]` in the message. Post-merge CI on the exact new `main` head + tree-equality check, per the RC-2/RC-3 pattern. | $0 / 0 credits | **Decide the docs vehicle at the same time:** PR #6 `[DRAFT] docs: documentation overhaul` (`docs/overhaul` @ `c17cd02`, OPEN, unmerged — verified via `gh pr view 6` 2026-11-22) rewrites the same six core docs (README/API/ARCHITECTURE/DATABASE/SETUP/TESTING: +444/−224 vs main) and will conflict with the candidate. One vehicle wins; the loser is closed, not left to conflict. |
| 2 | **Founder approves code-candidate-A merge + deploy** naming `8dcb9a9`. Merge commit, **NO** `[skip netlify]` (a code release). Manual resolution of exactly one file: `docs/adr/README.md` (candidate's table + ADR-008 row — see C-6). Post-merge CI + tree check. Then Render redeploy FIRST (verify `/health` + read-only smoke), then Netlify publish, then hosted smoke checks. | **15 credits** (+ ~0.1–0.2 compute drift) | A Render-only release is **not** the candidate: shipped web code changed (4 files, +55/−8 — `lib/api.ts` money formatting, 3 pages), so a Netlify publish is required for the web half. See `COST_AND_FREE_TIER_REVIEW.md` §4. Re-read the Netlify balance before publishing (B-10 — still open; last verified 192.8/300, 2026-11-22 00:42 PKT). |
| 3 | **Master-report updates:** apply the branch's newer 4 files (§3.3) + 3 branch-only files (§6) onto the new main — cherry-pick/rebase of the docs commits, docs-only, `[skip netlify]`. | $0 / 0 credits | **Never merge `docs/master-completion-report` wholesale** — its code is 35 files behind main (§1). |
| 4 | **Follow-ups (no founder decision):** re-measure coverage/perf on the merged tree (API baseline moves 314 → 346); update `KNOWN_GOOD_DEPLOYMENTS.md` after the publish; close the losing docs vehicle (PR #6 or the candidate, per step 1). | $0 | Coverage re-measurement is a follow-up, not a merge blocker. |
| 5 | **Founder-gated (unchanged from §32):** D-02 hosted backup + drill (binary gate); D-03/D-04/D-05 policy decisions; E-01 interviews; E-03 first ERP. | — | Out of scope for this reconciliation. |

### Merge-conflict forecast

- **Docs-candidate merge (step 1):** no conflicts expected against main
  (docs-only, disjoint from main's code; verified clean in INT-2).
  Conflict risk is only against PR #6 if it merges first — hence the
  vehicle decision in step 1.
- **Code-candidate merge (step 2):** exactly one textual overlap with
  the merged docs: `docs/adr/README.md` (C-6). Everything else is
  disjoint (code candidate's 17 docs files are new paths the docs
  candidate does not touch; the docs candidate's 48 new files are paths
  the code candidate does not touch).
- **Step 3:** no conflicts expected (the 7 files are new/updated docs
  applied onto the post-merge tree; the 4 stale files are overwritten by
  their newer versions, which is the intended direction).

## 8. Verification notes (how this was checked)

- Heads verified: `git rev-parse` — main `23d622d`, docs candidate
  `0b51182`, code candidate A `8dcb9a9`, docs branch `9f695c8`; worktree
  HEAD `9f695c8` on branch `work/24pct-docs-reconciliation`.
- Per-file classification: blob hashes at all four revisions for all 65
  candidate files (`git rev-parse <rev>:<path>`); counts 48/7/4/6 sum to
  65. Scratch: `~/workspace/24pct-docs-scratch/disposition.tsv`.
- Diff stats: `23d622d → 0b51182` 65 files +12,385/−249; `23d622d →
  9f695c8` 78 files incl. 35 stale code files; `f376177 → 9f695c8` 7 files
  docs-only; `f376177 → 0b51182` 120 files (code restored to main).
- Content checks via `git show <rev>:<path>` + `git grep` on the cited
  revisions: C-1 (`API.md:102,169`, DOCS log:82, ADR-0008, policy §21),
  C-2/C-3 (counts), C-4 (checklist §§3/5 vs register), C-5 (four diffs),
  C-6 (README three-way), C-7 (ADR-0005 vs OCR eval), PR #6 state
  (`gh pr view 6`: OPEN, DRAFT, head `docs/overhaul`, unmerged).
- No tests were run (docs + read-only cost checks; no test DB needed).
  No merge was attempted. No branch was pushed by this workstream
  except its own (`work/24pct-docs-reconciliation`).
