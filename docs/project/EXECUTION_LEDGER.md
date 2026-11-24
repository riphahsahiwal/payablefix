# PayableFix — Master Execution Ledger

Working ledger for the founder-ordered master execution (2026-11-18 ~20:21 PKT).
Updated as each phase lands. Evidence before claims: every "complete" below
names a commit, a test run, or a preserved log.

## Phase 0 — Repository baseline (complete, 2026-11-18)

- `main` HEAD: `f2ced52` (docs: record monitoring enablement + verification).
- Open PRs preserved: #3 Phase A assessment (`docs/project-assessment`, `1330f56`,
  draft), #4 F1/F3 security fixes (`security/f1-f3-fixes`, `1ef414b`, draft, CI
  green run 44306344278). Merged: #2 monitoring, #1 UI redesign.
- Branches on origin: `main`, `security/f1-f3-fixes`,
  `docs/project-assessment`, `docs/validation-kit`, `docs/operations-plan`,
  `chore/session-expiry-test`, `feat/professional-ui-redesign`.
- TODO/FIXME markers in app source: **none** (grep, 2026-11-18).
- Reported baselines (to re-verify per stream, not assumed): API 252 passed /
  2 skipped (Phase A); web 118; E2E 39/39; PR #4 revised battery API 258/3/0,
  web 120/120, E2E 39/39.
- Routing: Master Skill Router — primary `security-review`; supporting
  `test-driven-development`, `verification-before-completion`, `code-review`,
  `documents`. No installed OCR specialist skill (noted limitation).
- Environment incident during this execution: a VM replacement wiped the
  PostgreSQL apt binaries again (2026-11-18 evening); local cluster down
  from ~20:2x PKT. A PactScope recovery `apt-get install` (started 20:25
  PKT) is restoring the binaries; this execution waits on it rather than
  running a competing apt. pgserver fallback binaries exist but lack
  `pgcrypto`, so they cannot run the integration suite.
- Integration-test constraint (verified): conftest hardcodes the test DB
  (`ap_invoice_test`, superuser + app-role DSNs). Parallel pytest runs in
  different worktrees would corrupt each other — test runs are serialized
  and owned by the parent.

### Baseline matrix (component → status at execution start)

| Component | Existing functionality | Evidence | Missing / known gap | Authorized now? |
|---|---|---|---|---|
| F1 approval guards | Fail-closed guards, APPROVE-only, 7 tests | PR #4 `1ef414b`, battery green | Edge cases: NaN/Inf totals, NaN/invalid limits, at-limit, repeat/concurrent, post-correction | Yes — Phase 1 (this ledger) |
| F3 logout | Local-scope fallback + direct session removal, 2 unit tests | PR #4 `1ef414b` | Hosted failed-network path verified at unit level only (stub E2E) | Yes — reverify only |
| F2 tokens/CSP | JS-readable cookies, no CSP/headers | Phase A F2 (Medium) | No headers anywhere (`next.config.ts` empty); cookie Secure flag | Yes — Phase 2, separate PR |
| Web tests | 120/120 after timing fixes | PR #4 battery | — | Reverify |
| E2E | 39/39 after retry-click fix | PR #4 battery | — | Reverify |
| Coverage | No coverage measurement | Phase A §4 | No line/branch coverage reporting | Yes — Phase 3 |
| CI | lint + API + web + secret scan | `.github/workflows/ci.yml` | No E2E in CI; `pip-audit` not in CI | Yes — Phase 3 (affordable subset only) |
| OCR/extraction | Text-layer + RapidOCR (PaddleOCR broken on VM); overbilling recall ~0.5833 vs ≥0.95 gate | Phase A §4; `make eval` | Below gate; tesseract binary removed by VM replacement | Yes — Phase 4, local only, existing synthetic fixtures |
| Matching engine | 4-leg deterministic match | `domain/matching/` | Rematch has no terminal-state guard; no posting-time SoD/limit re-check; CSV export unbounded; MCP audit lock missing | Yes — Phases 5/7 |
| ERP | Mock adapter, idempotent on (tenant, key) | `services/erp_posting.py` | Posting checks status only, not approval validity | Yes — Phases 5/6 (contract tests + design; no real ERP) |
| DB/RLS/audit | 9 migration files in the canonical tree (7 + P6-01 + Gate B revoke), 6 applied hosted; FORCE RLS, hash chain [Wave 4 correction 2026-11-23: was "7 migrations"] | Phase A | See matching row | Yes — Phase 7 (verify; fix confirmed defects) |
| Backup/restore | Local drill evidence (PactScope pattern); hosted deferred | `docs/operations/RECOVERY.md` | Hosted backup NOT IMPLEMENTED; restore NOT VERIFIED | Docs only — Phase 8; NO execution |
| Monitoring | 6-hourly workflow, manual runs pass | Run 44306996622 (2026-11-18 12:45 UTC) | CORRECTED 2026-11-18 ~21:52 PKT: schedule fires very late, not dead — 06:17 UTC run never appeared, 12:17 UTC run fired 15:42 UTC (3h25m late) and PASSED (run 44338748952, verified via GitHub API) | Yes — Phase 9 (watch 18:17 UTC slot) |
| Frontend | Calm Finance UI, 10 web routes | PR #1 verification | B1 "Invoice total —" loading flash (root cause known) | Yes — Phase 10, meaningful defects only |
| Documentation | README/ARCHITECTURE/API.md materially stale | Phase A §4 | Routes, limits, hosting, OCR, ADRs 001–004/006 missing | Yes — Phase 11 |
| Commercial | Validation kit on `docs/validation-kit` (unmerged); dashboard delivered 2026-11-18 | `docs/validation/`; dashboard file | No interviews, no price, kit unmerged | Yes — Phase 12 (prep only, no outreach) |

## Phase 1 — F1 edge cases (COMPLETE, 2026-11-18 22:12 PKT)

- Branch: `security/f1-f3-fixes` (extends PR #4), commit
  `76254bf9af6fb858a80cc2777804017177947264`, pushed, verified via
  `git ls-remote`. PR #4 body updated to the new head.
- Tests: `test_decision_guards.py` 7 → 20 (+13): NaN total,
  Infinity total (schema test), NaN limit, negative/zero limit,
  at-limit, under-limit, admin PKR, clerk cannot decide, USD above
  limit, post-correction total, repeat conflict/replay, concurrent
  decisions (exactly one 200).
- RED run: 3 failed, 17 passed — NaN total, NaN limit (and
  Infinity at insert) produced a 500 `decimal.InvalidOperation`
  instead of a fail-closed 403. Fix: `is_finite()` checks before
  any Decimal comparison (total → INVOICE_TOTAL_INVALID, limit →
  APPROVAL_LIMIT_NOT_CONFIGURED). GREEN: 20 passed.
- Infinity finding: an infinite total can never exist in the DB
  (`numeric(18,4)` rejects it; NaN is accepted) — the test pins
  the schema guarantee.
- Full battery on `76254bf`: **API 272 passed / 2 skipped**
  (paddleocr + live hosted-bucket), **web 120/120**, **E2E 39/39**
  (27.2 min, log `docs/security/evidence/e2e-rev3-run1-2026-11-18.log`),
  ruff check + mypy clean, production build passes, secret scan
  clean (CI patterns). **CI on `76254bf`: GREEN** (run 44356068923
  — API, Web, Secret scan all pass; Netlify preview ready, NOT
  published; production unchanged).
- Lint note: `ruff format --check` fails on 24 other files —
  pre-existing drift, `make lint` never runs the formatter; do not
  reformat them in this PR.
- VM-replacement incident #3 (2026-11-18 ~21:19 PKT): runtime
  restart interrupted the first full-API run (log empty) and wiped
  PG binaries + `postgres` user again. New lesson: the runtime's
  os-intent replay restores package *files* but NOT the `postgres`
  OS user — recreate it as uid 103 / gid 105 to match `.pgdata`
  ownership, then `chmod 711 /home/hatch` + `bash
  scripts/db-start.sh`. `fuser` does not reliably report the
  dpkg-lock holder — wait on `pgrep -x apt-get/dpkg/apt` instead.
- **The release ask must now name `76254bf`, not `1ef414b`.**
  PR #4 stays draft, unmerged; no deploy without the founder's
  separate release decision.

## Phase 12 — Commercial readiness (complete, 2026-11-18 20:30 PKT)

- Branch: `docs/commercial-readiness`, commit `8f24d02`, pushed, verified via
  `git ls-remote`. 12 files, 2,090 lines, all under `docs/commercial/`.
  No existing file touched. No PR created (parent creates draft PRs).
- Contents: value proposition, 13 labeled buyer hypotheses, demo narrative
  (synthetic seed numbers only), competitive positioning (no vendor named),
  prospect qualification checklist, ROI template (illustrative numbers
  flagged as invented), paid-pilot scope (Required vs Deferrable per the
  master prompt), procurement/security questionnaire (33 Qs, honest NO /
  NOT VERIFIED answers), pricing discovery (questions only, no price),
  onboarding checklist, FEEDBACK_TEMPLATE, VALIDATION_RECONCILIATION
  (`docs/validation/` wins as the single home).
- Verified by parent: commit on origin, 12 files / 2,090 lines, no price set
  (only "contract price" / "no price exists" mentions outside the labeled
  ROI example), no invented customers/interviews.
- Still founder/customer-dependent: price setting, pilot agreement terms,
  backup/restore authorization before real-data pilot, PR #4 release decision,
  all validation execution (founder leads interviews personally).

## Phase 2 — F2 hardening (complete, 2026-11-18 20:44 PKT)

- Branch: `security/f2-headers`, commit `ea0015b`, pushed, verified via
  `git ls-remote`. No PR created yet (parent creates draft PRs).
- Changes (6 files): `next.config.ts` security headers (nosniff, DENY,
  strict-origin-when-cross-origin, Permissions-Policy, interim CSP with
  'unsafe-inline' still required by Next.js — object-src/base-uri/
  frame-ancestors pinned; connect-src allows only self, the API, and
  Supabase Auth); `Secure` cookie flag on HTTPS only for `ap_token` and
  the Supabase session cookie, with deletions carrying the same
  attributes so the browser actually removes a Secure cookie.
- Tests (TDD red → green): 8 new — Secure present on https, absent on
  http, headers config. Targeted run 23/23 (incl. existing supabase 9
  + auth 6). Full web suite 124/126: the 2 failures are the known
  pre-existing main flakes (exception-detail waitFor, invoices oversize
  timeout — same signatures as the PR #4 investigation, fixed there,
  deliberately NOT duplicated into this PR to keep the boundary clean).
- Lint: eslint clean on changed files. Build: passes (11 routes).
  Live check: all five headers served on /login (200) from a production
  build. The full nonce-based CSP remains a follow-up (documented in the
  config comment); HttpOnly SSR cookies remain a separate architecture
  change (out of scope for this PR).

## Phase 11 — Documentation overhaul (complete, 2026-11-18 20:52 PKT)

- Branch: `docs/overhaul`, commits `7260da3` + follow-up `b494a40`,
  pushed, verified via `git ls-remote`. No PR created yet (parent
  creates draft PRs). 13 files + 3 follow-up files; secret scan clean.
- Rewrote README / ARCHITECTURE / API.md (all 23 routes from code,
  rate limits corrected, invented error codes removed) / DATABASE.md
  (§8 conflation, grant + backup claims) / SETUP.md / TESTING.md /
  PLAN.md; ADRs 001–004 written in `docs/adr/` (ADR-006 dropped,
  evidence too thin); MONITORING.md reordered + §3 records the
  schedule-miss finding; OPERATIONS.md "not yet enabled" line fixed.
- Follow-up `b494a40` (parent, closing the agent's flagged gaps):
  ADR index corrected (002 title, 003 "not implemented", 006
  removed), Netlify credits 223.7 → 223.6/300 (verified 2026-11-18
  12:38 PKT), OPERATIONS.md main @ `f2ced52`, monitoring enablement
  removed from the founder-approval list.
- Known remaining stale material (out of scope, recorded for the
  report): PRD.md / DESIGN.md / RULES.md / MEMORY.md /
  docs/PROGRESS.md still carry stale claims; PLAN.md "Next steps"
  item 1 still references the settled backup decision.

## Phase 4 — OCR evaluation (COMPLETE + VERIFIED, 2026-11-18 21:51 PKT)

- Branch: `ocr/eval-improvements`, commit
  `ef86cbf5350208b3bd26b21b9c3b4ee8147394f4`, pushed, verified via
  `git ls-remote`. No PR created yet (parent creates draft PRs).
  8 files, +1063/−34.
- **VERDICT: the 0.95 overbilling gate is ACHIEVED — overbilling
  recall 1.0 (12/12) with RapidOCR, up from the reproduced baseline
  0.5833 (7/12), false auto-approval still 0.0.** Verified by the
  parent from the raw eval JSONs (not just the doc):
  `eval/reports/rw-baseline-rapidocr/2026-11-18.json`
  overbilling_recall 0.5833, false_auto_approval_rate 0.0;
  `eval/reports/rw-fix123/2026-11-18.json` overbilling_recall 1.0,
  false_auto_approval_rate 0.0. No eval fixtures modified
  (empty diff under `eval/datasets/`). Parent re-ran the touched
  unit tests: **43 passed, 1 skipped** (paddleocr skip only) —
  exactly matching the agent's claim.
- Per-change deltas (all on the frozen RW set, 98 cases): Fix 1
  orphan tax% row join + 4-part row parsing 0.5833 → 0.75 (9/12),
  incl. a Fix-1 regression on ocr-errors-053 (CJK-bracket line
  merged into the next row, fabricating a SKU) found by the eval
  run and fixed + pinned by a regression test; Fix 2 text-layer
  fallback chain pdfplumber → PyMuPDF → OCR (rotated text PDFs,
  extraction failures 6 → 0); Fix 3 OCR 180° retry + header
  recognition by column labels (upside-down scans; also fixed the
  SKUI header misread). Combined: recall 1.0, line accuracy 0.9709
  (200/206), field F1s 1.0, 294.5 s / 1277 MB. 300 DPI experiment
  tried and REVERTED (worse everywhere, incl. invoice-number
  misreads). Tesseract 5.3.4 measured as a validated alternative
  (recall 1.0, lines 206/206, 158.9 s / 686 MB, but vendor F1
  0.9796 + one spurious TAX_MISMATCH, so reason_checks_pass
  false) — no multi-engine fallback (zero-lines trigger fires on
  zero RW cases); default stays RapidOCR. V1 text layer still
  perfect after all fixes.
- Eval trio written: `docs/evaluation/METHODOLOGY.md`,
  `BASELINE.md`, `FINAL.md` (verdict, per-change deltas, failure
  examples, resource usage, deployment-readiness decision).
- Residuals (honest): PRICE_ABOVE_PO recall 0.5 (PO misread as
  P0-…, fail-safe to review); 6/206 lines still wrong (SKU
  truncation); clean-wrongly-flagged 0.3462 (review burden, not a
  safety issue). Hosted OCR stays DISABLED (RapidOCR ~1.3 GB
  in-process vs 512 MB Render free tier); enabling it needs a
  separate deployment decision. Still open: record the OCR engine
  in eval reports; score subtotal/currency/PO as fields; duplicate
  recall unmeasured on RW; PaddleOCR unmeasured on this VM.
- Environment: a VM replacement mid-session killed the first
  combined eval at 394 s and wiped tesseract + PG binaries; the
  eval was re-run cleanly; tesseract was installed by this stream
  (which is why the parent's full API suite now has 2 skips, not 3).

## Phase 8 — Backup/restore readiness (COMPLETE, 2026-11-18 21:55 PKT)

- Branch: `docs/backup-readiness`, commit
  `7ca4e15d1a58b71f8fdd17e8ed55eae3f3fddd17`, pushed, verified via
  `git ls-remote`. No PR created yet (parent creates draft PRs).
  3 new files, 909 insertions, no existing file touched.
- `docs/recovery/RECOVERY_SPEC.md` — 9 components a restore must
  cover together, 12-step recovery order, backup-set definition,
  restore rules, roles/approvals, 5 contradictions (C-1..C-5).
  `RESTORE_VERIFICATION.md` — 20 checks (A-1..G-2, verified by
  the parent from the headings) with exact command/query shape and
  pass criteria. `GAP_REGISTER.md` — 16 gaps (G-01..G-16, verified
  present), each labeled BLOCKED / NOT IMPLEMENTED / NOT VERIFIED.
- RPO/RTO are PROPOSALS, not guarantees: RPO ≤ 24 h (daily 02:00
  backup), RTO ≤ 4 h wall-clock to a verified restored scratch
  project. Current state stated plainly: with no backup at all,
  RPO today is everything since seeding (unbounded) and RTO is
  undefined.
- Top gaps: G-01 no hosted backup exists (BLOCKED); G-02 no hosted
  restore ever executed (BLOCKED); G-03 no free Supabase slot for
  a scratch target (BLOCKED — org holds CaseThread + pilot);
  G-04 no Auth export procedure tested (NOT IMPLEMENTED); G-05 no
  bucket-copy mechanism (NOT IMPLEMENTED).
- Contradictions found (both sides quoted in the spec): C-1 the
  "nightly pg_dump" that does not exist (DATABASE.md §10 / SETUP.md
  vs RECOVERY.md + founder deferral); C-2 "pilot does not open
  until a backup exists" — but it did open 2026-11-17; C-3 "run
  the drill before the pilot opens"; C-4 "reset the database
  password first" — do NOT follow now (would break the live API);
  C-5 two artifact homes, both gitignored local-only.
- Boundary kept: NO backup, export, restore, drill, scratch
  project, or database write was executed. Hosted backup remains
  NOT IMPLEMENTED; hosted restore remains NOT VERIFIED.

## Phase 10 — Frontend B1 flash fix (COMPLETE + VERIFIED, 2026-11-18 22:08 PKT)

- Branch: `fix/exception-total-flash`, commit `33cb7c6`, pushed,
  verified via `git ls-remote`. No PR created yet (parent creates
  draft PRs). 2 files, +53/−4.
- Fix: `apps/web/app/(app)/exceptions/[id]/page.tsx` line 140 —
  `const invoiceTotal = exception.invoice_total ?? invoice?.total`
  (mirrors the existing `invoice_currency` pattern); all four use
  sites switched (three Decision-section branches + the
  `DecisionConfirm` amountText). The invoice fetch is still needed
  for vendor name / invoice number / uploader — only the total
  stops depending on it. No other page touched, no redesign.
- TDD red → green: new regression test in
  `__tests__/exception-detail.test.tsx` ("shows the invoice total
  from the exception payload, not the invoice fetch (B1)") — the
  exception carries `invoice_total: "1100000.0000"` while the
  invoice fetch returns no total; asserts "Invoice total PKR
  1,100,000.00" renders, no "Invoice total —" appears, and the
  same amount reaches the decision confirmation dialog.
- Parent verification: re-ran the exception-detail file in the
  worktree — **6 passed (6)**. Full web suite on this branch:
  117 passed, 2 failed (119 total) — the 2 failures are the
  documented pre-existing main flakes (template-banner waitFor,
  oversize timeout), proven by the agent with a stash + clean-main
  re-run showing the same 2 failures; both are already fixed on
  PR #4 and deliberately not duplicated here. ESLint clean,
  production build passes. E2E not run in this stream (parent's
  E2E run covers the live behavior).

## Phase 6 — ERP readiness (design DONE + VERIFIED, 2026-11-18 22:21 PKT; contract tests still pending)

- Branch: `docs/erp-design`, commit
  `00320e3625a2ab760d1b2225a60f541f591b23c0`, pushed, verified via
  `git ls-remote`. No PR created yet (parent creates draft PRs).
  2 new files under `docs/erp/`: INTEGRATION_DESIGN.md (8
  sections — current mock state, vendor-neutral architecture,
  interface + idempotency, failure/retry/timeout spec, state
  transitions + reconciliation, security model, first-provider
  selection criteria, blocked items) and CONTRACT_TEST_PLAN.md
  (test names + assertions to write AFTER `fix/matching-reliability`
  merges, against the merged code — not implemented here).
- Three design decisions: (1) the approval core never knows which
  ERP it talks to — the service owns transaction/idempotency/
  status/audit, the adapter owns only the provider call;
  (2) provider idempotency support is a disqualifier, not a
  nice-to-have (delivery is at-least-once); (3) unknown outcome
  means reconcile before retrying, never blind-retry (a
  `get_draft_status` check first).
- Honest gaps recorded in the design doc: ARCHITECTURE.md §14.4
  claimed `get_po`/`get_grn` adapter methods and retries with
  exponential backoff + circuit breakers — neither exists in the
  code (POs/GRNs are read from the local DB; no retry queue or
  circuit breaker anywhere in `apps/api/src/`); the `erp_adapter`
  config value is inert (only echoed in /health); no dedicated
  posting test file exists (tests scattered across
  test_concurrency/test_invoice_flow/test_security); ADR-004 exists
  only on `docs/overhaul`, not on main. **Follow-up applied by
  the parent on `docs/overhaul` (commit `c17cd02`, pushed):**
  ARCHITECTURE.md §14.4 corrected (post_draft only; no retry
  queue/circuit breaker; pointer to the design doc) and §14.3
  OCR recall corrected 0.5833 → 1.0 (Phase 4) with the hosted
  disabled reason. Branch `docs/overhaul` HEAD is now `c17cd02`.
- Contract tests remain: implement after the reliability branch
  is verified (they target the merged posting-time re-check).

## Phase 9 — Operations/monitoring review (COMPLETE + VERIFIED, 2026-11-18 22:18 PKT)

- Branch: `docs/ops-review`, commit
  `ef5502e3e9ca7536cf5a8ebd0c66e3111c701cee`, pushed, verified via
  `git ls-remote`. No PR created yet (parent creates draft PRs).
  5 files, +343/−11. Worktree clean.
- New `docs/operations/REVIEW-2026-11-18.md` (327 lines): workflow
  config verified line-by-line against the docs — all match
  (schedule, contents:read, no checkout/secrets, concurrency,
  15-min timeout, /health retries, auth probe expecting 403).
  Schedule finding recorded accurately (late, not dead). Alerting
  documented and consistent (failure mail to the founder's GitHub
  notification email; scheduled-run mail to the workflow creator;
  no paging/SMS/on-call; no 24/7 claim). Release safety: checklist
  vs release-sequence doc agree on rollback targets (Netlify
  `6afc2e54` @ `658e8b7`; Render `dep-dbtscvh42hec73ascn9g` @
  `5a32504`), credit impact (flat 15, 223.6 → ~208.6), smoke tests.
  Health-check semantics, cold-start retries, free-tier usage all
  verified ($0).
- 9 small fixes applied in place (verified by the parent from the
  diff): E2E 40/40 → 39/39 (OPERATIONS.md, RELEASE_CHECKLIST.md);
  credits 223.7 → 223.6 in three places; GitHub Actions usage
  corrected (CI ~80–190 min/mo + monitoring ~240 min/mo; Nov
  actual 705 min, $0); `[skip netlify]` preview caveat added to
  RELEASE_CHECKLIST §3; "(once enabled)" removed from the
  runbook; MONITORING.md §2 clarified (automated /login check
  greps the tagline only). Fixes already on `docs/overhaul`
  deliberately NOT duplicated.
- Gaps found: G-1 RELEASE_CHECKLIST §6 never states the API-first
  release order (left as a finding — judgement call); G-2 the
  release-sequence doc's monitoring note is stale (lives on the
  PR #4 branch; needs the corrected finding on its next revision).
  Alerting gap: Netlify/Render/Supabase notification settings
  still unconfirmed founder actions. Open items already flagged
  in the docs: live Render /health health-check config
  unconfirmed; render.yaml stale (names ap-invoice-api, says
  Vercel). Verdict: nothing found blocks a release on its own —
  but a release should not be called "monitored" until the
  scheduler's lateness is understood or the remedy is applied.
- The 18:17 UTC / 23:17 PKT slot observation (parent, tonight):
  **MISSED — no run had started 22 minutes after the slot**
  (checked 23:37 and 23:39 PKT via the GitHub API; a late run
  could still appear, as the 12:17 precedent shows). Third
  consecutive scheduled slot missed on schedule: 06:17 never
  fired, 12:17 fired 3h25m late and passed, 18:17 no run.
  Founder told 23:39 PKT with the two agreed remedies (re-save
  the workflow file via PR — needs his approval to merge — or
  toggle off/on in the Actions tab, his step); neither applied.
  GitHub Actions schedules are best-effort, not guaranteed-time
  monitoring. Do not poll the API for a late run; revisit only
  on new evidence of material operational risk.

## Phase 3 — Coverage + CI (measurement DONE, branch committed; CI validation pending)

- Branch: `fix/ci-coverage`, commit
  `ae9d27e54a99e1236b41ce99dd482111338e00ac`, pushed, verified via
  `git ls-remote`. No PR created yet (parent creates draft PRs).
- **API coverage 89%** (2,965 stmts, 260 missed, 890 branches,
  128 partial), measured on the PR #4 head `76254bf` with
  coverage.py + pytest-cov (installed in the local `.venv` only,
  NOT a project dependency): full suite 272 passed / 2 skipped,
  585.92 s. Per-file: audit_log 100%, repo 99%, invoices 91%,
  exceptions 90%, main 90%, erp_posting 83%, storage 83%,
  supabase_auth 75%, integrations/erp 61% (lowest real module),
  mcp __main__ 0% (entry point, 3 stmts).
- **Web coverage 80.7% stmts (3,063/3,796), 72.9% branches,
  65.3% functions** (40 files), measured with
  @vitest/coverage-v8 3.2.4 (new devDependency on this branch):
  full suite 116 passed / 2 failed (the known pre-existing main
  flakes). lib/supabase 92.5%, lib/auth 90.1%, lib/api 77.4%;
  functions is the weakest dimension; 0% files are e2e helpers,
  configs and layouts that unit tests never import (the include
  pattern should be narrowed when a gate is set). Gotcha: the
  text reporter prints nothing on this setup, and the JSON report
  is only written if `--coverage.reportOnFailure` is passed when
  tests fail.
- **CI additions** (`.github/workflows/ci.yml`, YAML validated):
  `pip-audit` job (`uv run --with pip-audit pip-audit` — `uvx`
  would audit an empty ephemeral env and always pass; verified
  locally: **no known vulnerabilities found**) and `e2e-smoke`
  job (login + exception-approve + reject specs vs a Postgres
  service container; `global.setup.ts` skips `db-start.sh` when
  `CI_E2E=1`). Full 39-test E2E stays a manual release gate.
  Budget: Nov actual 705 min, $0; smoke job ~6–10 min/run,
  ~90–150 min/mo at ~15 PR runs — inside the 2,000-min allowance.
  **CI validation, run 1 (44364810495): smoke job FAILED** (pip-audit,
  API, secrets, web all passed). Two root causes, both fixed in
  `bd37cb8`: (1) the smoke job's POSTGRES_PASSWORD and DATABASE_URL
  were the literal string '<redacted>' in the committed file
  (editing artifact) — the seed died with psycopg.ProgrammingError;
  (2) the service DB starts EMPTY and nothing migrated it — new
  `scripts/migrate-ci.py` (same order + tracking as db-migrate.sh)
  plus a job step, verified locally against a scratch DB (migrate
  7/7, re-run skips 7/7, seed 22 invoices / 66 audit events).
  CI re-run 44366144776 queued on the fix. **Run 2 FAILED again on
  the smoke job** (all other jobs passed) — but it got past the
  migration AND the seed, then died in globalSetup:
  `make-fixtures.py` raised FileNotFoundError for the root .env,
  which does not exist on the runner. Its docstring promised env
  vars but the code read only .env. Fixed in `be84382` (environment
  first, then .env, admin-first precedence preserved; verified
  locally in a worktree with no .env — renders all 13 fixtures).
  CI re-run 3 (44366742778) FAILED again on the smoke job (all
  other jobs passed) — but the specs now RAN: 8 passed, 1 failed.
  The failure was `login.spec.ts:19` "approver and viewer can sign
  in": the API rate-limits logins at 5 per 60s per IP (failed
  attempts included, checked before authentication), and the run
  clustered 8 attempts in one window — 3 from the auth-setup
  project plus 5 UI logins in login.spec itself. The 6th attempt
  got 429 and the Dashboard heading never appeared (also on the
  retry). The full suite avoids this only because other specs run
  first (>60s gap) — it is fragile on a fast machine too. The
  negative rate-limit test already exists
  (`test_security.py::test_login_rate_limited_per_account_not_just_per_ip`:
  5×401 → 429 RATE_LIMITED with the IP bucket cleared, a different
  account unaffected).
  Fix in `8b9af84` (pushed, verified via `git ls-remote`):
  (a) new `chromium-nosetup` project in `playwright.config.ts` —
  login.spec runs under it with no setup dependency, so its 5 UI
  logins fit the limit exactly; `chromium` ignores login.spec, so
  the full suite still runs each spec once (34 + 5 = 39, verified
  with `playwright test --list` per project); (b) the smoke job
  now runs two commands (approve/reject under chromium, login
  under chromium-nosetup); (c) `e2e/helpers.ts login()` keeps a
  safety net — on the exact 'Rate limit' alert it waits 65s and
  retries once, any other failure re-throws. No production code
  touched; the limiter is unchanged. ESLint clean on the changed
  files. **CI run 4 (44390399428) in progress at ledger time.**
  Live local smoke verification still owed (local cluster down
  after a VM replacement at commit time). No coverage gate set
  (policy decision; numbers above are the baseline).
- Record: `docs/testing/COVERAGE-2026-11-18.md` (on this branch).

## Phase 5/7 — Reliability (fixes delivered; parent verification COMPLETE)

- Branch: `fix/matching-reliability`, now HEAD
  `b2c726ff95e9a1e8074b4c3a3ed7e85b8c1c9e14` (pushed, verified
  via `git ls-remote`). Commits: `68bf43a` (agent) +
  `b2c726f` (parent: dict-row fix, see below).
- Parent re-ran the integration file: **14 passed, 1 failed**
  (`test_posting_refused_when_poster_edited_fields_last` —
  `TypeError: tuple indices must be integers or slices, not str`
  at `audit_log.py:35`). Root cause: the TEST connected with a
  plain psycopg connection and called `write_audit`, which reads
  `row["hash"]` and needs the dict row factory — the codebase
  convention everywhere else (`db.get_conn`, test_rls,
  test_rls_app_role). Test bug, not an implementation bug. Fix
  applied by the parent on the branch (commit `b2c726f`): import
  `dict_row` and pass `row_factory=dict_row` on that one
  connection, with a comment. Re-run: **15 passed**.
- Full API suite on the branch: **271 passed, 2 skipped, 0 failed
  (442.45 s); ruff clean; mypy clean (42 files).** Reconciliation
  vs the f2ced52 base (252 passed): +15 reliability integration
  tests + 4 extraction-timeout unit tests = 271. The `.venv`
  symlink in the reliability worktree points at the main
  checkout's venv, so tests run with `PYTHONPATH=src` (verified
  the import resolves to the worktree's code).
- The five fixes (rematch terminal guard, CSV cap 10,000, posting
  re-check incl. poster-is-last-editor, MCP audit advisory lock,
  extraction timeout 120 s / tesseract 300 s/page) are all verified
  by the suite. Merge-time cleanup noted for the final report:
  `SUPPORTED_CURRENCY = "PKR"` is duplicated in `erp_posting.py`
  (the constant exists only on PR #4's branch); unify when the
  branches merge. The commit message on `68bf43a` says "14 new
  integration tests" — the actual count is 15.

## Phase 6 — ERP readiness (design DONE; contract tests DONE)

- Design: branch `docs/erp-design`, commit `00320e3` (see earlier
  entry). Contract tests implemented by the parent on the
  reliability branch (file
  `apps/api/tests/integration/test_erp_posting.py`, NOT yet
  committed at the time of this ledger entry): **11 passed**.
  - §1 replay: stored draft returned, same draft_id, one row,
    still posted; replay through a fresh client keeps one draft;
    missing key → 400 VALIDATION_ERROR, no row.
  - §2 mismatch: same key, different invoice → 409
    IDEMPOTENCY_REPLAY_MISMATCH, B stays approved, one row.
    Key reuse across tenants: both posts succeed (keys are
    per-tenant); the mock draft_id is sha256(key) only, so the
    same key yields the same draft_id in both tenants — expected
    mock behavior, asserted as such, with the two posting rows
    distinguished by invoice_id.
  - §3 second post with a new key → 409 CONFLICT (status gate).
    The different-key concurrency race is NOT duplicated — it is
    already covered by
    `test_concurrency.py::test_concurrent_posts_different_keys_both_rejected_after_first`.
  - §6 cross-tenant post → 404 NOT_FOUND; posting rows invisible
    to the other tenant's app-role read (RLS).
  - §7 successful post writes one `invoice_posted` event with
    `draft_id` + `adapter: "mock"`, chain intact; replay writes
    no second event; clerk post → 403, no post event, no row.
  - Two test bugs found and fixed by the parent (test-side, not
    implementation): (a) creating a second approved invoice by
    re-running the upload helper collides on the fixed vendor
    tax_id 'NTN-1000000' (UniqueViolation) — invoice B is now a
    direct-SQL fixture; (b) the cross-tenant draft_id assertion
    was wrong for the key-derived mock draft_id — corrected.
  - NOT implementable against the current code (recorded in the
    test file header and the final report): failed-post recording
    (no `invoice_post_failed` event exists), adapter timeouts
    (the mock makes no network call), retry bounds (there is no
    retry loop — a failed post stays failed until a human retries
    it). The plan's §5 presumes a retry mechanism that does not
    exist; adding retries is a design decision, not a test.
- Full-suite re-run with the new file: **282 passed, 2 skipped
  (446.66s); ruff clean; mypy clean.** The file is committed on
  the branch (`c96ffac`, pushed, verified via `git ls-remote`).
  The ruff run first flagged 1 import-sorting issue (I001) in the
  new file; fixed with `ruff check --fix` and the file re-run
  (11 passed) before committing.

## Streams in flight (subagents, 2026-11-18 evening)

- `docs/overhaul` (docs-overhaul worktree) — Phase 11. Not yet reported.
- `ocr/eval-improvements` (ocr-eval worktree) — Phase 4. Running an eval
  driver (RapidOCR) at last check; not yet reported.
- `docs/commercial-readiness` — Phase 12. COMPLETE (see above).

## Phase 1b — Database role safety: config `_ROOT` off-by-one (P0, founder checkpoint 2026-11-19)

- **Finding (2026-11-19 ~00:50 PKT, verified by direct
  inspection):** `apps/api/src/ap_invoice/config.py` used
  `parents[3]` (= `apps/`) instead of `parents[4]` (= repo root),
  so `Settings` never read the repo-root `.env` and silently ran on
  the built-in defaults — including the SUPERUSER database DSN.
  Every local/E2E server therefore connected as the Postgres
  superuser, bypassing RLS, while the API test suite (which builds
  its DSNs from `.env` directly) correctly used the app role.
  Hosted is unaffected (Render env vars take precedence over
  env_file and defaults). **Consequence for evidence: all prior
  local E2E passes, including the 39/39 on
  `fix/matching-reliability`, are functionally valid but NOT
  evidence for RLS under production-like permissions.** The re-run
  under the app role is the owed proof.
- **Fix (branch `fix/config-root-env-path`, commit `e612988`,
  pushed, draft PR #16):** `parents[3]` → `parents[4]` with a
  comment pinning the layout; new startup guard refuses to start
  on the silent superuser default when no `.env` exists and no
  `DATABASE_URL` env var is set (an explicitly configured
  superuser DSN, e.g. CI's test DSN, is allowed — it is a
  deliberate choice, not a silent default). New tests:
  root-resolution, env-file loading, three guard tests,
  `test_db_role.py` (connected role is `ap_invoice_app`, no
  CREATEDB/CREATEROLE, cannot CREATE DATABASE, cluster is the
  project cluster). `test_rls_app_role.py` already covered the
  role's RLS behaviour. `test_storage.py`'s `Settings`
  constructions are now isolated from the ambient `.env` — one
  test (`test_supabase_backend_requires_service_role_key`) had
  started failing once the real `.env` was actually read, because
  it carries a service role key.
- **Readiness check (same branch):**
  `scripts/check_test_env.py` — proves port 5432 is this
  project's cluster (data_directory), the target DB and app role
  exist, and the role connects as `ap_invoice_app`. Wired into the
  integration conftest (before any schema drop) and E2E
  globalSetup (before seeding). Verified live: ready for both DBs;
  fails clearly on a missing DB. Doc:
  `docs/testing/TEST_ENVIRONMENT.md`; lessons in `AGENTS.md`
  (repo) and `~/workspace/AGENTS.md`.
- **Targeted tests:** `test_config` + `test_storage` +
  `test_db_role` + `test_rls_app_role` = **31 passed** (the 16
  errors on the RLS file in that run were the local cluster being
  down after a VM replacement, not the code).
- **First full-suite run on the branch (before the guard/role
  tests): 253 passed / 1 failed / 2 skipped** — the one failure
  was the storage test above, fixed by the isolation change.
- **Still owed:** full API suite re-run + full E2E re-run as the
  app role (local cluster down after a VM replacement at commit
  time; apt replay in progress). CI run 44390552463 in progress
  at ledger time.

## Environment incident — second cluster loss (2026-11-19 ~01:15 PKT)

- A VM replacement killed the project `.pgdata` postmaster again
  (last log lines 01:15:17 PKT) and wiped the apt PostgreSQL
  binaries; the `postgres` OS user exists but with gid 1000 (not
  the 105 the data dir carries — owner uid 103 still matches).
  A stale `postmaster.pid` is present. `apt-get update` (PID 807)
  was running at last check — the replay is in progress; per the
  documented lesson, no competing apt was started. A waiter
  process watches for apt/dpkg to clear. Recovery once clear:
  `apt-get install -y postgresql-16 postgresql-client-16`,
  check/recreate the `postgres` user if needed, `chmod 711
  /home/hatch`, `bash scripts/db-start.sh`, then verify with
  `scripts/check_test_env.py`. No system cluster data was found
  this time (`/var/lib/postgresql/16/main/PG_VERSION` absent).
- Companion state: the app-role password was reset to the `.env`
  value at ~00:55 PKT (it had been re-pointed at the test
  fallback by an API suite run in a worktree without `.env` —
  conftest's documented fallback; cluster-level role). Verified
  by offline SCRAM comparison, not by guessing connects.

## Reliability web suite re-run (2026-11-19 ~01:00 PKT)

- Branch `fix/matching-reliability`: **116 passed / 2 failed
  (118)**. Both failures are the known pre-existing main flakes
  (`exception-detail` waitFor, `invoices` oversize test) — the
  same two already fixed on PR #4 and deliberately not duplicated
  into this branch. Nothing new broke.

## Cluster incident #2 — RESOLVED (2026-11-19 ~01:35 PKT)

- The second VM replacement's apt replay finished on its own
  (~15 min, no competing apt started). `pg_ctl` back in
  `/usr/lib/postgresql/16/bin`; the `postgres` OS user survived
  this time (uid 103 / gid 1000). No system cluster shadowed
  5432 this time (`/var/lib/postgresql/16/main/PG_VERSION`
  absent). `chmod 711 /home/hatch` + `bash scripts/db-start.sh`
  → project cluster (PID 10511) owns 5432, migrations up to
  date. `scripts/check_test_env.py` READY for both
  `ap_invoice_test` and `ap_invoice_dev` (as `ap_invoice_app`).
  Data intact: dev holds 35 invoices / 136 audit events /
  2 tenants. PactScope (5433) and p0-test-db (55432) untouched.

## Phase 3 — CI run 4 GREEN (2026-11-19 ~01:25 PKT)

- **CI run 44390399428: success, all 5 jobs pass.** The smoke
  job passes on its own PR for the first time: approve/reject
  **4 passed (1.5m)**, login (no saved session) **5 passed
  (37.3s)**. M-3 is satisfied in CI. PR #13 body updated
  through run 4. Local smoke re-run still owed (the cluster
  was down at commit time; now recovered — run after the
  config-root suite finishes, to avoid CPU contention).

## Phase 1b — config-root CI failures + fixes (2026-11-19 ~01:30 PKT)

- CI run 44390552463 (on `e612988`) failed the API job on
  ruff format/check (5 errors) → fixed in `b8d5314` (5 files
  only; 22 pre-existing-drift files reverted, not committed).
- CI run 44391803268 (on `b8d5314`) failed the API job:
  **3 failed, 257 passed, 3 skipped** — all three failures
  were tests asserting local-only environment facts, not
  implementation bugs: `test_test_cluster_is_the_project_cluster`
  asserted the data directory ends with the project `.pgdata`
  (CI's is `/var/lib/postgresql/data`); the two storage tests
  delenv'd `DATABASE_URL`, so the new startup guard fired first
  in CI (no `.env` there) and masked the asserted error. Fixed
  in `36dbe0d`: cluster test skipped when `CI` is set (with
  `bool()` — pytest evals a string skipif condition as code,
  and `"true"` is not valid Python); both storage tests pass an
  explicit test database URL so the guard is satisfied. Verified
  locally: targeted 47 passed; CI simulation (`CI=true`) 3
  passed / 1 skipped. CI re-run pending on `36dbe0d`.
- The readiness check is now CI-aware (`5227cf1`): in CI it
  reduces to the superuser connection + target DB existence,
  and `--db` defaults from `DATABASE_URL` when set. Documented
  in `TEST_ENVIRONMENT.md`, including that CI E2E (like local
  E2E before the `_ROOT` fix) runs as the superuser via the
  job's `DATABASE_URL` and is a functional check, not an RLS
  check.
- Full API suite re-run on `fix/config-root-env-path` @
  `36dbe0d` launched ~01:38 PKT (detached, log
  `_bootstrap-logs/tmp/api-config-root-rerun.log`). App-role
  E2E re-run still owed after it.

## Cluster incident #3 (2026-11-19 ~02:23 PKT) — RESOLVED same morning

- A third VM replacement killed the project postmaster again
  (last log 01:45:58 PKT, no shutdown line; uptime 15 min at
  02:38). The apt binaries survived this time (`pg_ctl`
  present); the `postgres` user survived (uid 103 / gid
  1000). `/var/lib/postgresql/16/main/PG_VERSION` exists
  again, but no system postmaster was running, so 5432 was
  free. `chmod 711 /home/hatch` + `bash scripts/db-start.sh`
  → postmaster PID 8771, migrations up to date. Readiness
  check READY for both DBs as `ap_invoice_app`. The suite
  result below had already completed before the replacement,
  so it is unaffected. The replacement killed the first two
  local smoke attempts mid-setup (db-start.sh failed in the
  worktree: no `.pgdata` there — the worktree relies on the
  main checkout's cluster being up).
- Self-inflicted note: a `pkill -f "next-server|uvicorn"` in
  the same command that verified readiness killed the agent's
  own shell (the pattern matched its own command line). Never
  `pkill -f` with a pattern that appears in the invoking
  command; kill by port/PID instead.

## Phase 1b — PR #16 verification COMPLETE (2026-11-19 ~01:45 PKT)

- Full API suite re-run on `fix/config-root-env-path` @
  `36dbe0d`: **261 passed, 2 skipped, 0 failed (394.39s)**,
  log `_bootstrap-logs/tmp/api-config-root-rerun.log`. Count
  reconciles exactly (252 base + 5 config + 4 role tests).
- CI run 44393218661 (on `36dbe0d`): **success, all 3 jobs** —
  API pytest **259 passed, 4 skipped, 0 failed (39.19s)**,
  ruff "All checks passed!", web + secret scan success. The
  two extra skips vs local are the CI-only cluster test and
  the tesseract test (no binary on the runner); 263 collected
  in both environments. PR #16 body updated with both results.
- **Fail-closed demonstrated live:** a detached worktree at
  `36dbe0d` with no `.env` and no `DATABASE_URL` refuses to
  start Settings with the superuser-default error; with an
  explicit app-role URL it starts as `ap_invoice_app`; with
  an explicitly set superuser URL it starts as `postgres`
  (deliberate explicit-is-allowed boundary). Worktree removed
  afterwards.
- **CI exceptions do not weaken real checks:** only the
  data-directory assertion and the readiness-check reduction
  are CI-specific; the RLS tests run unweakened in CI as the
  app role and passed there.
- App-role E2E re-run still owed.

## Phase 1b — app-role E2E COMPLETE (2026-11-19 ~03:09 PKT)

- Full E2E on `fix/config-root-env-path` @ `36dbe0d`:
  **38 passed, 1 failed (15.5m)**, log
  `_bootstrap-logs/tmp/e2e-config-root-run1.log`. The single
  failure is `a11y.spec.ts:55` — the known raw-click race
  (`toHaveURL(/\/exceptions\/[0-9a-f-]{36}/)` timeout; the
  line-60 raw click never navigated). This branch does not
  contain PR #4's `openFirstExceptionFromList` retry fix, so
  the flake can still fire here; it is a UI flake, not a
  config or RLS failure. Every approval / SoD / audit /
  tenant journey passed, including the full upload →
  exception → evidence → approve → ERP post journey (58.4s).
- **The server ran as the app role for the whole run,
  verified three ways:** (1) the readiness check in
  `global.setup.ts` asserts it before seeding; (2) the
  settings probe shows the DSN user `ap_invoice_app`;
  (3) `pg_stat_activity` mid-run showed the server's pool
  backends connected as `ap_invoice_app` (two backends,
  idle, last query COMMIT). Role flags recorded beforehand:
  `rolsuper=f, rolbypassrls=f, rolcanlogin=t, rolcreatedb=f,
  rolcreaterole=f`.
- **Consequence:** the §23 caveat on areas 6/7 is LIFTED
  (report text updated); the scores stand. The candidate's
  E2E, which includes PR #4's fix, is the clean 39/39
  confirmation to come. Fixtures reverted afterwards.
- Setup note: the first `make e2e` attempt in this worktree
  failed instantly (`pnpm exec playwright test` → "unknown
  command 'test'") because the worktree had no
  `apps/web/node_modules` — pnpm fell back to a stale global
  Playwright 1.63.0. Fixed by symlinking the main
  checkout's `node_modules` (local 1.65.1); the same symlink
  trick as the other worktrees.

## Environment incident #4 (2026-11-19 ~03:19 PKT) — runtime restart; RECOVERED 03:31 PKT

- A runtime restart killed the candidate API suite mid-run
  (log `api-candidate-run1.log` ends at ~23% with no summary;
  the partial result is invalid and the suite was re-run
  from scratch) and wiped the apt PostgreSQL binaries for
  the fourth time. The `postgres` user survived (uid 103 /
  gid 1000); no system-cluster shadow this time
  (`/var/lib/postgresql/16/main/PG_VERSION` absent).
- Recovery script `_bootstrap-logs/tmp/recover-2026-11-19.sh`
  (log `recover-2026-11-19.log`): waited for the runtime's
  own apt replay (PID 782) to clear, installed
  postgresql-16 + client + pgvector, `chmod 711
  /home/hatch`, `db-start.sh` (exit 0), dropped/recreated
  `ap_invoice_test` and re-applied migrations (up to date,
  exit 0). **Correction:** the script's step-6 readiness
  check silently failed — `scripts/check_test_env.py`
  exists only on the `fix/config-root-env-path` branch, not
  on the main checkout's `security/f1-f3-fixes` branch, so
  both calls printed "can't open file" and the script (no
  `set -e`) carried on. Readiness was verified separately
  from the config-root worktree afterwards: both DBs READY
  as `ap_invoice_app`. **Future recoveries must run the
  readiness check from a worktree that has the script, or
  the check must land on main first; a silent skip is not
  a pass.**
- The candidate API suite re-run (run 2, log
  `api-candidate-run2.log`) was launched after the verified
  recovery.

## Integration candidate — combined verification (2026-11-19 ~03:44 PKT)

- **API suite GREEN: 311 passed, 2 skipped, 0 failed
  (671.11s)**, log `api-candidate-run2.log`. The count
  reconciles exactly: PR #4's 272 + reliability's 15
  integration + 4 timeout + 11 ERP contract tests + the
  config branch's 5 settings + 4 role tests. Skips: the
  usual two (PaddleOCR not installed; live hosted-bucket
  test). Run 1 (killed by incident #4 at ~23%) is discarded.
- **Web suite GREEN: 120 passed (120), 50.2s.** The
  candidate's web code is PR #4's exactly (neither merge
  touched a web file), so this matches PR #4's 120/120.
- **Full E2E launched 03:45 PKT** (log
  `e2e-candidate-run1.log`, `make` PID 18523) — the clean
  confirmation: it carries both the `_ROOT` fix (server as
  the app role) and PR #4's a11y retry fix.
- **Full E2E GREEN: 39 passed, 0 failed (10.0m)**
  (2026-11-19 ~03:55 PKT). The a11y:55 flake that failed on
  the config branch passed here — PR #4's retry fix works,
  and the server ran as the app role throughout. **Combined
  verification on the candidate is COMPLETE: API 311/2/0 +
  web 120/120 + E2E 39/39.** Fixtures reverted afterwards;
  ports 3000/8000 free. The candidate stays LOCAL ONLY
  (detached HEAD, never pushed, no PR).
- **No-deployment check (2026-11-19 ~03:55 PKT):** origin
  `main` tip still `f2ced52`; all 14 open PRs (#3–#16)
  still draft; Netlify site 200; Render `/health`
  `{"status":"ok","db":"up","schema_version":"v1+v2-applied",
  "llm_provider":"none","erp_adapter":"mock"}` — the live
  deployment is unchanged. Nothing merged, nothing
  deployed, $0 spent.

## Phase 3 — local smoke re-run (2026-11-19 ~02:40 PKT, IN PROGRESS)

- CI run 4 already green. Local re-run on `fix/ci-coverage`
  @ `8b9af84`: first invocation (approve/reject) finished
  **3 passed, 1 failed** — `exception-approve.spec.ts:9`
  "upload -> exception -> evidence -> approve -> ERP post"
  (5.7m). The same specs passed 4/4 in CI on the same code.
  The failure detail was lost from stdout (`tail -3`) and no
  `test-results/` directory was written; a single-spec re-run
  with full output capture is owed to diagnose it (contention
  flake vs real local issue — the candidate mypy run and
  another chat's pytest were running concurrently). Second
  invocation (login, chromium-nosetup) still running at last
  check. Setup note: the retry first failed at
  `make-fixtures.py` with `ModuleNotFoundError: reportlab` —
  the worktree's `.venv` lacked it; fixed with the same
  `uv sync --frozen --extra dev --extra ocr` CI uses.

## Phase 4 — reliability web flakes confirmed on PR #4 (2026-11-19)

- The two exact files that failed on the reliability branch
  (`exception-detail.test.tsx`, `invoices.test.tsx`) pass on
  the PR #4 branch @ `76254bf`: **14 passed (2 files)**.
  PR #4's flake fixes are confirmed; nothing duplicated.

## Integration candidate (LOCAL ONLY, 2026-11-19 ~02:43 PKT)

- Worktree `integration-candidate`, detached at PR #4 head
  `76254bf`, merged `fix/config-root-env-path` @ `36dbe0d`
  (commit `2751568`) and `fix/matching-reliability` @
  `c96ffac` (commit `f8102d1`) — **both merges clean, zero
  textual conflicts**. The one semantic conflict is resolved
  in `77c2cd2`: `erp_posting` now imports
  `SUPPORTED_CURRENCY` from `services.exceptions` (identity
  verified: `SUPPORTED_CURRENCY is S2` → True); no behaviour
  change. Candidate lint/type state: ruff "All checks
  passed!", format clean, mypy "Success: no issues found in
  42 source files". **Not pushed, not merged, not deployed.**
  Combined verification (full API suite + web + E2E) still
  owed, after the smoke run finishes.

## Not started

- Final founder message. (All phases 0–12 are complete or in the
  states recorded above; Phase 1b verification and Phase 3 CI run 4
  are the remaining in-flight items.)

## Release preparation (2026-11-19, founder decision: master execution ACCEPTED, controlled release preparation authorized)

- **Release candidate preserved:** branch `release/rc-1` @
  `77c2cd2ddf19fe347ab5f4db03a2890a107613a2`, pushed and verified
  via `git ls-remote` (exact match with the detached HEAD).
  No PR created for it — so no Netlify deploy preview can exist
  (previews are PR-triggered; production builds only on `main`).
  The push triggered no CI run and no GitHub deployment (only one
  deployment has ever existed for this repo — Render, 2026-11-15).
  `main` still `f2ced52`.
- **Candidate verified against the latest PR heads:** all 14 heads
  match the recorded values (#4 `76254bf`, #16 `36dbe0d`, #15
  `c96ffac`, #8 `cfa51e2`, #13 `8b9af84`, #14 `a9bcd9f`, others
  unchanged). Merge probes from a scratch worktree off `rc-1`
  (discarded afterwards): OCR branch CONFLICTS in `ocr.py`
  (2 hunks — timeout constant vs `_ORPHAN_TAX`, timeout wrapper vs
  `rotate_180` argument; mechanical keep-both, no semantic
  conflict); B1 branch merges CLEAN (the expected
  `exception-detail.test.tsx` conflict did not materialize);
  CI-coverage CONFLICTS in `e2e/global.setup.ts` (1 hunk —
  `db-start.sh` guard vs readiness check; keep both, the check is
  CI-aware); `helpers.ts` clean. F2 has no file overlap with the
  candidate and composes with F3. All docs branches: no overlap.
- **PR #4 re-review on the candidate:** guard code re-read
  (order + codes as specified); guard tests 20/20; F3 auth tests
  8/8. Logout chain confirmed in code (sync clear → global →
  local → cookie removal; JWT-valid-until-expiry boundary noted).
- **INV-2026-207 (founder declined the live probe):** safe local
  reproduction with the exact hosted figures (USD 342,694.42 vs
  PKR 500,000 limit) — 403 `CURRENCY_NOT_SUPPORTED` for approver
  AND admin, admin reject 200; scratch test deleted after the run
  (1 passed). Read-only hosted inspection (SELECT-only): still
  open/undecided; denominators identical to 2026-11-18
  (24/9/15/6/2/81); 6 approvals + 6 `exception_decided` events;
  approver limit 500,000.0000. Nothing on hosted changed.
- **PR #16 re-verification:** guard condition re-read (3-part
  AND); Render service carries 11 env vars INCLUDING
  `DATABASE_URL` (keys verified via the Render API; values never
  read or printed) — the guard cannot fire on hosted, and no
  hosted env change is required. Hosted `/health` live and
  unchanged (ok/db up/schema v1+v2-applied/llm none/erp mock).
- **Environment incident #5 (2026-11-19 ~13:58 PKT):** local DB
  cluster down at the start of this pass (5th VM replacement;
  binaries and the `postgres` user survived this time, gid 105).
  Recovered with `chmod 711 /home/hatch` + `db-start.sh`
  (postmaster PID 13080, project `.pgdata` owns 5432, migrations
  current); readiness check READY for both DBs as
  `ap_invoice_app`. All evidence in this pass was collected
  after the recovery.
- **Scorecard reconciled:** `COMPLETION_SCORECARD.md` gained a
  "Readiness is not permission" section (6-rung permission
  ladder, none met) and the 62% figure is now labeled software
  completeness only; stale rows corrected (reliability E2E now
  run, smoke validated in CI run 4 + locally, candidate
  311/2/0 + 120/120 + 39/39). Report §27 updated to match.
- **Deliverable:** `docs/project/RELEASE_APPROVAL_PACKAGE.md`
  (this branch) — HEAD SHAs, PR order, compatibility, CI
  evidence, deploy sequence, smoke tests, rollback, credits,
  recovery gate, founder decisions. STOP before any merge,
  deploy, hosted write, payment, or customer access change.

## PR #4 security-only release — EXECUTED 2026-11-19 (founder conditional approval, naming `76254bf`)

- **Preflights (all 7 passed before the merge):**
  1. HEAD exactly `76254bf9af6fb858a80cc2777804017177947264`
     (PR + `git ls-remote` agree; mergeable, mergeState CLEAN).
  2. CI green on that HEAD (API/Web/Secret scan, run
     44356068923). Netlify deploy-preview check showed
     "Deploy Preview canceled" — noted, not blocking (the
     production deploy on merge is independent).
  3. Backend-first deployable: Render `autoDeploy: no`
     (manual), Netlify auto-publish locked before merging.
  4. Netlify auto-publish LOCKED via the dashboard
     ("Lock to stop auto publishing"; "Auto Publishing
     Locked" badge confirmed).
  5. Credits fit: 223.3/300 remaining, Free plan $0.00,
     publish costs 15.
  6. Rollback targets available and confirmed: Render live
     `dep-dbtscvh42hec73ascn9g` @ `5a32504`; Netlify
     published `6afc2e54` @ `658e8b7`.
  7. Diff (31 files): no migrations, no env/seed/config/
     secret changes — code + tests + docs/security only.
- **Merge:** first attempt refused ("Pull Request is still
  a draft"); PR marked ready-for-review (status flip, no
  content change), then merged with a merge commit:
  `e79a9527d303bd0536bc23a1dce50cf28d07a3be` (parents
  `f2ced52` + `76254bf`), 2026-11-19T14:52:03Z. Message
  carries no `[skip netlify]`. PR #4 MERGED.
- **Backend (first):** Render manual redeploy
  `dep-dbvgqaks728c73e54bb0` @ `e79a952`, live
  2026-11-19T14:53:32Z (51.9s); `/health` green
  (`ok`/`db up`/`v1+v2-applied`/`none`/`mock`). Deploy log
  clean ("Application startup complete", "Your service is
  live"); two benign 404 warnings for requests to `/`
  (no root route — pre-existing).
- **Frontend (second):** Netlify deploy `6aff0d15`
  @ `e79a952` built in 57s, published via the dashboard
  2026-11-19 ~19:54 PKT; `/login` 200. Auto-publishing
  **stays locked**.
- **Smoke (read-only, approver saved login):** sign-in ok,
  Role Approver, limit PKR 500,000.00; 24 invoices,
  9 open exceptions; INV-2026-207 USD 342,694.42,
  CURRENCY_MISMATCH, still Open; approval dialog on
  INV-2026-204 (PKR 11,800.00) closed with Back without
  submitting; exceptions list still 9 Open; audit log has
  no new `exception_decided` for the checked exception.
  No approval, no rejection, no ERP posting, no live
  guard probe.
- **DB-level confirmation (SELECT-only):** 24 invoices,
  15 exceptions (9 open), 6 approvals, 2 memberships,
  81 audit events, INV-2026-207 open — identical to the
  pre-release inspection. Zero state change.
- **Credits:** exactly 15.0 (76.7 → 91.7 consumed,
  223.3 → 208.3 remaining of 300; production deploys
  5 → 6). No payment method on file; no other charges.
  **$0 spent.**
- **Hold: still in force — NOT lifted.**
- **Not verified in this release:** clerk-side login +
  SoD UI on the clerk's own upload (needs the founder to
  type the clerk password himself); hosted session expiry
  (still unverified); no error-rate instrumentation exists
  (verification rests on deploy status, `/health`, smoke
  checks and the 6-hourly probe).
- **Founder decisions recorded 2026-11-19:** RPO 24h,
  RTO 48h (provisional planning targets, not guarantees)
  — package §11, gates G-3, scorecard area 9 updated.
  Monitoring schedule unchanged. $0 budget, two-user
  synthetic-only, hosted OCR disabled, no ERP provider
  chosen — all preserved. `release/rc-1` @ `77c2cd2`
  stays preserved.
- **Recommended next release candidate:** PR #16 — fresh
  integration candidate from new `main` (`e79a952`) +
  PR #16 (`36dbe0d`) + reliability (`c96ffac`), verified,
  awaiting a separate release approval. **STOPPED here.**

## Release candidate rc-2 — RELEASE ATTEMPTED 2026-11-20 — DEPLOY FAILED (Docker `_ROOT` bug); PRODUCTION SAFE ON `e79a952` (founder authorization 2026-11-20 03:32 PKT; Option 1 approved 13:48 PKT)

- **Heads verified before integration:** PR #16 still
  `36dbe0dbd763b9e315cab5882b4f0bf328993049` (OPEN), PR #15
  still `c96ffac928e346157d305a81ecc1787f895a69c8` (OPEN),
  production `main` still `e79a952`. No branch moved; no
  substitution.
- **Environment incident #6 (2026-11-20 ~03:33 PKT):** local
  DB cluster down again at the start of this pass (VM
  replacement overnight; binaries survived, `postgres` user
  uid 103/gid 105, no shadow cluster). Recovered with
  `chmod 711 /home/hatch` + `db-start.sh` (migrations
  current, 5432 accepting); readiness check READY for both
  DBs as `ap_invoice_app`.
- **Candidate built:** new isolated worktree
  `release-rc-2`, branch `release/rc-2`, from production
  main `e79a952`. PR #16 merged clean (`12c9f32`, 9 files,
  +564/-44); PR #15 merged clean (`09c519b`, 8 files,
  +1033/-16). No conflicts in either merge.
- **Reconciliation (semantic, not textual):** the same
  dual `SUPPORTED_CURRENCY` definition from rc-1 was
  present — `exceptions.py` (PR #4, deployed) and
  `erp_posting.py` (reliability) each defined `"PKR"` with
  a "stay in sync" comment. Unified as candidate commit
  `cb32584`: `erp_posting` imports the single definition
  from `services.exceptions` (identity verified
  `is` → True). No behaviour change. The rematch guard
  lives in `invoices.py` (rematch path) and does not touch
  PR #4's decide guards. `_ROOT` resolves to the worktree
  root (verified in Python).
- **Verification COMPLETE (2026-11-20, local, rc-2 worktree):**
  API **311 passed / 2 skipped / 0 failed** (411.24s, log
  `api-rc2-run1.log`); web **120/120** (18 files, 28.38s); E2E **39/39**
  (10.0m, log `e2e-rc2-run1.log`) as `ap_invoice_app` — the run's readiness
  check logged `ready … as ap_invoice_app` before the first spec; ruff
  check pass; mypy pass (42 files); ESLint pass; `tsc --noEmit` pass;
  production build pass; secret scan (exact CI grep) no matches. `ruff
  format --check` shows 23 files on rc-2 vs 25 on main — pre-existing
  drift, not a CI gate, not introduced by rc-2, no reformat applied.
  rc-2 itself has no CI run (branch-only push, no PR, by design);
  constituent PRs green: #16 run 44393218661, #15 run 44365168054.
- **Candidate pushed:** `release/rc-2` @
  `cb32584984133772b79375991dde94270c5dfb0f` (ls-remote verified, no PR).
  E2E fixtures reverted after the run. Package:
  `RELEASE_APPROVAL_PACKAGE_RC2.md` — backend-only release, no migrations,
  no env/config changes, no shipped web code; rollback Render
  `dep-dbvgqaks728c73e54bb0` / Netlify `6aff0d15` @ `e79a952`; expected
  cost 15 Netlify credits, $0; hold still in force. **STOPPED for the
  founder's separate deployment approval naming `cb32584`.**
- **Master report updated:** `MASTER_COMPLETION_REPORT.md`
  final word now records the actual PR #4 production
  outcome (merged `e79a952`, Render live, Netlify
  published, 15 credits, hold still in force).
- **RELEASE OUTCOME 2026-11-20 (Option 1 — post-merge CI, approved 13:48 PKT):**
  Pre-merge gates re-verified (heads unchanged, both PRs MERGEABLE/CLEAN,
  Netlify lock re-confirmed 13:49–13:50 PKT). PR #16 merged as `2e9786b`
  (parents `e79a952` + `36dbe0d`); PR #15 merged as `90953e4` (parents
  `2e9786b` + `c96ffac`); candidate reconciliation `cb32584` cherry-picked
  onto main as `ad3a7d0`. Final main tree `c272daa4` EXACTLY equals the
  tested rc-2 tree. GitHub CI on final main GREEN (run 44705846655: API,
  Web, Secret scan all success). **Render deploy `dep-dc00l7mi0phs73bc7ed0`
  @ `ad3a7d0` FAILED** (`update_failed`, 41s): the Docker build succeeded,
  but uvicorn crashed at startup with `IndexError: 4` at
  `config.py:23` (`_ROOT = Path(__file__).resolve().parents[4]`).
  Root cause PROVEN (local Docker-layout reproduction + production deploy
  log, identical traceback): PR #16's `_ROOT` fix is correct in the repo
  layout (`apps/api/src/...`) but the Docker image flattens it to
  `/app/src/...`, where `parents` has only indices 0–3. CI and local runs
  never execute the app in the Docker layout, so nothing caught it.
  **Production SAFE:** previous deploy `dep-dbvgqaks728c73e54bb0` @
  `e79a952` still live, `/health` ok (db up, v1+v2-applied); no outage, no
  data change, no rollback redeploy needed. Netlify untouched (lock still
  on, published `6aff0d15` @ `e79a952`, no publish, no 15-credit spend;
  balance verified post-merge 13:57 PKT: 208.1/300 remaining, 91.9 used,
  production deploys still 90 credits / 6 deploys — the merges' automatic
  builds cost only 0.1 compute credit).
  No retry (would fail identically), no main revert, no unapproved fix.
  **OPEN:** fix `_ROOT` for both layouts (new PR + Docker-layout
  verification + fresh release approval); main (`ad3a7d0`) and production
  (`e79a952`) are diverged — revert-or-hold is the founder's decision;
  add a Docker image build/start gate before future backend releases.
  Hold still in force; INV-2026-207 untouched.

- **RC-2 RECOVERY 2026-11-20–21 (fix round, founder-authorized 2026-11-20
  14:07 PKT; Phases A–F complete, STOPPED for separate merge/deployment
  approval):**
  Root cause: `config.py:23` `_ROOT = parents[4]` — correct in the repo
  layout, `IndexError: 4` in the Docker image (`/app/src/...`).
  Fix on branch `fix/docker-root-path`: `_find_project_root()` (repo
  marker → Docker app home → last-resort parent; never raises, never
  returns an unrelated parent), guard unchanged, explicit DATABASE_URL
  still works; 4 new regression tests (repo, Docker, arbitrary
  installed layout, stray-parent-.env). New CI gate
  `.github/workflows/docker-smoke.yml` (build real image, fail-closed
  check with guard-message assertion, start as app role, /health +
  role check); `db-migrate.sh` takes `AP_INVOICE_DBS`.
  **Verification on PR #17 head `deadc91`:** API **315 passed / 2
  skipped / 0 failed** (run 2; run 1 had 1 failure — a test defect:
  the suite's TMPDIR sits inside the repo, so the test's throwaway
  tree fell under the real repo root; test fixed to use system /tmp,
  now 19/19 config tests); web **120/120**; E2E **39/39 as
  `ap_invoice_app`** (9.7m, readiness `ready — ap_invoice_dev … as
  ap_invoice_app`, fixtures reverted); ruff + mypy (`src`, 42 files) +
  ESLint + tsc + production build + secret scan clean. Production
  image built locally twice (ids `68f7543817c2`, `3a4a63e95bf2`):
  import OK `_ROOT=/app`, fail-closed without DATABASE_URL, live
  uvicorn `/health` ok/db up/v1+v2-applied, role
  `('ap_invoice_app', False, False)`. **GitHub CI GREEN on `deadc91`:**
  run 44813285399 (Secret scan, Web, API) + run 44813285251 (Docker
  build and start — fail-closed, /health, role check all in the CI
  log). Draft PR #17 OPEN, MERGEABLE/CLEAN. **Environment:** VM
  replacements #7, #8, #9 wiped Postgres binaries / buildah / images
  / `/app` (recovered: apt reinstall, `chmod 711`, `db-start.sh`;
  run 1 of the API suite was killed mid-run and discarded, outcome
  unknown, not counted); `mypy .` 577 errors are pre-existing
  out-of-CI-scope (CI checks `src` only). **Production unchanged:**
  main `ad3a7d0`, Render live `dep-dbvgqaks728c73e54bb0` @ `e79a952`
  (/health ok), auto-deploy OFF, Netlify locked (`6aff0d15` @
  `e79a952`, 208.1/300 credits, $0, verified fresh 2026-11-21 01:42
  PKT). Package: `RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md` (11
  items). **OPEN:** founder's separate merge/deployment approval for
  PR #17; branch protection unavailable (free private repo — founder
  decision) so the Docker gate is mandatory by procedure, not
  enforced by GitHub. Hold still in force; INV-2026-207 untouched.

## 2026-11-21 — RC-2 RECOVERY RELEASED (PR #17 merged + deployed, founder approval 11:21 PKT)
**Outcome: RELEASED, all gates passed, no rollback.** Pre-merge: PR #17
head exactly `deadc91`, main exactly `ad3a7d0`; CI green on the PR head
(44813285399 + Docker smoke 44813285251); diff exactly 5 files
(+260/−16); Render auto-deploy off; Netlify locked (`6aff0d15` @
`e79a952`, 208.1/300 credits, $0, dashboard-verified 11:23 PKT);
rollback `dep-dbvgqaks728c73e54bb0` @ `e79a952` live. **Merge commit
`804e36f96316fa5feac7b17df2f681983f78b730`** (parents `ad3a7d0` +
`deadc91`, 11:23:45 PKT); merged tree `077bf13a…` == `deadc91` tree
EXACT. **Post-merge CI on `804e36f`: CI 44875341925 success +
Docker smoke 44875341913 success** (log: fail-closed ran, /health ok/
db up/v1+v2-applied, role `('ap_invoice_app', False, False)`).
**Render deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` LIVE 11:27:36
PKT** (47.3s); log "Application startup complete" / "Your service is
live", no IndexError/traceback; /health ok/db up. **Read-only smoke:**
approver PKR 500,000.00; 24 invoices, 9 open exceptions; INV-2026-207
Open USD 342,694.42 CURRENCY_MISMATCH; approval dialog on INV-2026-204
viewed only, nothing submitted, counts unchanged. **DB SELECT-only:**
24/15 (9 open)/6/2/81 — identical to pre-release; INV-2026-207
`exception`/`open`. **$0 spent; no Netlify publish; no Supabase/env/
schema change. Production now runs `804e36f`.** Hold still ACTIVE.
No further release authorized without a separate founder approval.
Outcome recorded in `RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md` §12.

## 2026-11-21 — RC-3 PREPARATION COMPLETE, awaiting founder approval (candidate `90ea8ac`)
**Outcome: READY FOR FOUNDER REVIEW — no merge, no deploy, no publish.**
Founder authorization 2026-11-21 20:45 PKT (RC-2 accepted; RC-3 preparation).
Candidate `release/rc-3` @ `90ea8ac` (tree `78316c03…`), from production main
`804e36f`: PR #5 `ea0015b` (F2 headers + Secure cookie) + PR #12 `33cb7c6`
(B1 total) + PR #13 `8b9af84` (coverage + pip-audit + E2E smoke CI), draft
PR #18. One merge conflict (`e2e/global.setup.ts`) resolved with both
local-only steps inside the `CI_E2E !== '1'` guard. **Two genuine defects
found + fixed on the candidate:** (1) F2 CSP without `'unsafe-eval'` broke
`next dev` hydration — CI e2e-smoke failed (run 44921514500), local E2E
6/39; fixed with a dev-only `'unsafe-eval'` exception (`c8f0544`),
production policy unchanged; (2) E2E login helper's rate-limit retry never
fired (ambiguous `alert` locator, strict-mode violation swallowed) —
fixed with a filtered locator (`90ea8ac`), retry proven to fire (test took
1.5m). Also a test-mock fix (`9002340`: `cookieSecureSuffix` missing from
the `lib/api` mock). **Verification:** API 315/2/0; web 129/129; E2E 38/39
full run 2 + login 5/5 + retry-proof 5/5 (effectively 39/39 — **closes
gate M-4**); ruff, mypy, ESLint, tsc, production build, secret scan clean;
**CI on exact head `90ea8ac` ALL 5 jobs success** (run 44930425865,
incl. E2E smoke 9/9). `apps/api` tree identical to production
(`df6ae44d…`) — no backend redeploy needed; Netlify publish REQUIRED
(15 credits, 208/300 → 193, verified 20:53 PKT, lock holds).
**Docker note:** `docker-smoke` does not trigger on web-only changes
(path filter); image identical to the one proven at `804e36f`.
**Environment incident #10:** VM replacement ~21:32 PKT (binaries + user
+ /tmp wiped); recovered with two new gotchas (`postgres` uid 999 from
apt → recreate uid 103; `/var/run/postgresql` re-chown) — environmental,
not an application defect. Package:
`RELEASE_APPROVAL_PACKAGE_RC3.md`. **OPEN:** founder's separate
merge/deployment approval naming `90ea8ac`. Hold still in force;
INV-2026-207 untouched.

## 2026-11-22 — RC-3 RELEASED (PR #18 merged + Netlify published, founder approval 00:09 PKT)
**Outcome: RELEASED, all gates passed, no rollback.** Founder approved
RC-3 at `90ea8ac` with the merge method changed to merging combined
PR #18 once (not #5/#12/#13 + cherry-picks). Pre-merge: head/main
exact, CI 44930425865 all 5 jobs success, E2E reconciled (6/39 →
38/39 → login 5/5 → retry-proof 5/5, no unresolved failure),
production CSP proven without `unsafe-eval` (code + production-mode
server), Secure-cookie code verified, `apps/api` tree identical
(no Render redeploy), Netlify locked (207.9/300, $0). **Merge commit
`23d622d`** (parents `804e36f` + `90ea8ac`, 00:14:37 PKT); merged
tree `78316c03…` == candidate tree EXACT. **Post-merge CI on
`23d622d`: run 44939877740 SUCCESS, all 5 jobs**; `docker-smoke`
did not run by trigger design (web-only merge, `paths: apps/api/**`;
image unchanged, proven by run 44875341913 at `804e36f`).
**Netlify deploy `6b01eda00da4112d6b93b5c8`** (main @ `23d622d`)
published ~00:19 PKT; "Published main @23d622d". **Credits: the
15-credit deduction had NOT posted by 00:27 PKT** (still 207.9/300;
expected 192.9 once it posts). **$0 charged.** **Read-only smoke:**
approver PKR 500,000.00; 24 invoices, 9 open exceptions;
INV-2026-207 Open; B1 total renders (PKR 11,800.00, matches invoice);
sign-out + protected redirect work; live CSP has no `unsafe-eval`;
Render `/health` ok. **DB SELECT-only before/after identical**
(24/15 (9 open)/6/2/81; INV-2026-207 open). **Zero state change.**
Limitations: credit deduction pending; console + Secure flag not
directly inspectable in the controlled browser (DevTools unavailable;
no visible page errors; sign-out cleared the session). Hold still
ACTIVE. Outcome recorded in `RELEASE_APPROVAL_PACKAGE_RC3.md` §10.
PRs #5/#12/#13 show as MERGED in GitHub (their commits reached main
through #18; not merged separately — no duplicate changes). Production now runs main `23d622d`
(frontend) + backend `804e36f`.

## 2026-11-22 — "Final 27%" program (GAP + P0 + P1 + P2 + P3 + DOCS + INT-1 + INT-2 + FINAL-DOCS)

Program: close the 27% between the 2026-11-18 score (73%) and a first
paying customer. Base `origin/main` @ `23d622d` (RC-3). All work on
isolated branches; **nothing merged to `main`, nothing deployed, no PRs,
$0 spent**. Hosted data synthetic only; financial-action hold ACTIVE.
Coordinator state: `~/workspace/27pct-coordinator-state.md`. Full
record: `MASTER_27_PERCENT_EXECUTION_REPORT.md` (33 sections);
recalculated scorecard: `COMPLETION_SCORECARD.md` (73% → 75%).

### GAP — Gap matrix (COMPLETE 00:53 PKT)

- Branch `docs/master-completion-report`, commit `f376177` ("docs: gap
  matrix for 27% program — 78 gaps classified A–F on main 23d622d
  [skip netlify]"), 1,756 lines. 78 gaps: A15 / B11 / C17 / D16 / E8 /
  F11. Verified branch head + line count. Reconciliation after the
  program (execution report §§6–12): A 15 (no work needed) ·
  DONE-ON-BRANCH 2 · ADVANCED 22 · UNCHANGED 27 · DECIDED 1 (D-08,
  already declined) · DEFERRED 11 (Class F) = 78.

### P0 — Security (COMPLETE 02:45 PKT)

- Branch `work/27pct-p0-security` @ `b732cb9` (commits `4ce3309` +
  `b732cb9`; 9 files, +1,479/−10 vs `main` — implementation commit
  +1,474/−10, log commit +5). Log `docs/project/27PCT_P0_LOG.md`;
  audit `docs/security/AUDIT_27PCT.md` (390 lines).
- Audit findings, all fixed with red-green proof: D-1 HIGH (reject
  resurrection), D-2 HIGH (posting over a rejection), D-3 Medium
  (exp-less stub tokens), D-4 HIGH (approved-invoice correction 500,
  FK violation — found + fixed in verification). NOTE: the audit's
  summary line says "2 High, 2 Medium"; the finding headings read
  3 High + 1 Medium — recorded as a source discrepancy in the
  execution report §28; the per-finding headings are used.
- New adversarial file (22 tests): RED 6 failed / 16 passed; GREEN
  3 failed / 19 passed (defect tests pass; the 3 unexpected failures
  persisted, proving independence); after the 3 verification fixes,
  22/22 on the exact committed tree. FULL API rerun **336 passed /
  3 skipped / 0 failed** (994.48 s; pre-fix full run 333/3/3).
  Vitest 131/131; E2E security-headers 6 passed (1 setup + 5 spec),
  login 5 passed; ruff/mypy/tsc/eslint clean. Live production header
  check by curl (read-only): CSP without `unsafe-eval`, nosniff, DENY,
  HSTS (Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`).
- Nonce-CSP assessed, NOT implemented (FD-P0-3). Known risks K-1
  (JS-readable cookies), K-2 (no revocation). FD-P0-1–FD-P0-4 open.

### P1 — Reliability / ERP / Backup-DR / CI (COMPLETE 01:55 PKT)

- Branch `work/27pct-p1-reliability` @ `f95a841` (15 files,
  +2,701/−68). Log `docs/project/27PCT_P1_LOG.md`; review
  `docs/project/27PCT_P1_RELIABILITY_REVIEW.md`.
- Fixed: F1 (approved joins the terminal set in `patch_invoice_fields`
  + `FOR UPDATE` locks — one half of OPEN-1); F2 (failed-post
  recording, 502 `ERP_POSTING_FAILED`, same-key retry,
  permanent-failure guard, advisory lock). Verification fixes: V1
  (critical — recording a failed post inside the posting transaction
  deadlocked every adapter failure; fixed by recording after
  rollback), V2 (test-helper `dict_row`), V3 (restore-drill script
  bugs). Reported, not fixed: R1 (decision race — probe did NOT
  reproduce), R2 (upload buffering), R3 (pool starvation —
  demonstrated by probe: 5 concurrent uploads, 6th request 500),
  R4 (422 envelope), R5 (`render.yaml` gate). `docker-smoke.yml`:
  5 new trigger paths (parse-validated only, no CI run).
- Restore drill (local synthetic): **PASSED** (exit 0, third run;
  scratch DB `ap_invoice_restore_drill` dropped afterwards; audit
  chain intact for both tenants). Limitation: per-invoice file-hash
  check covered 0 documents (`storage_path IS NULL`). Hosted
  recovery gate stays OPEN.
- Tests: 7 new tests pass (67 s). FULL API **322 passed / 1 failed /
  3 skipped** (877.18 s) — the 1 failure is the deleted scratch
  race probe, not a product test. ruff/mypy clean.
- Environment incident #12 (~01:33 PKT): VM replacement wiped PG
  binaries + user mid-FULL-run; the killed run showed two
  unidentified `F` markers with no summary — superseded by the clean
  re-run; the extra `F` is unexplained (recorded honestly in the P1
  log and the execution report §28).

### P2 — OCR / frontend / demo / policy (COMPLETE 02:58 PKT)

- Branch `work/27pct-p2-mvp` @ `15ad5e0` (14 files, +1,759/−8). Log
  `docs/project/27PCT_P2_LOG.md`; eval `docs/ocr/OCR_EVAL_27PCT.md`;
  policy paper `docs/project/FINANCIAL_POLICY_OPTIONS.md` (222 lines,
  20 topics, 8 founder decisions with proposals).
- OCR eval (dataset `27pct-ocr-v1`, seed 27, 34 scanned cases):
  Tesseract 34/34, fields 149/165 (0.903), lines 89/106 (0.840),
  1 timeout error (`layout_standard-2`, 300 s, VM contention);
  RapidOCR 17/17 variant-1, fields 80/85 (0.941), lines 44/54
  (0.815), mean 18.7 s, max RSS ~766 MB; **0 false auto-approvals on
  both engines**; all 4 failure probes fail-safe on both engines.
  Limitations: RapidOCR variant-2 never run; RapidOCR report header
  says "n=2" but ran n=1.
- Frontend: 5 bugs fixed (TDD) — `formatMoney` float-precision loss,
  "Unknown vendor" loading state, evidence-panel currency, missing
  pagination hint, mixed-currency sum labelled PKR. Vitest **135/135**
  (re-run on final tree); new test file 6/6; tsc/eslint clean; E2E new
  spec 2/2 (first run 1/2 + second-run failure — both TEST bugs, no
  app code changed in verification). Demo pre-flight OK (exit 0; dev
  seed 22 invoices / 10 open exceptions; "24 seeded invoices"
  corrected to "22").

### P3 — Commercial / ops / compliance (COMPLETE 00:57 PKT)

- Branch `work/27pct-p3-commercial` @ `2319680` (2 commits `851ff47`
  + `2319680`; 39 new files, +4,184 lines: 10 ops, 18 compliance,
  9 commercial, 1 demo, 1 log — i.e. 38 docs + 1 log). Log
  `docs/project/27PCT_P3_LOG.md`. Docs only.
- Ops 10, compliance 18 (incl. DRAFT retention/deletion/privacy/DPA/
  disclosure materials, all flagged for professional review),
  commercial 9 (incl. `EVIDENCE_TRACKER.md`, created EMPTY and staying
  empty), `docs/demo/SALES_PACKAGE.md`. No live verification performed;
  referenced kits live on unmerged branches — merge order for the four
  doc branches still to be confirmed. No prices, no ERP selection, no
  customer data — none invented. Still 0 interviews.

### DOCS — Metrics / performance / sweep (COMPLETE 03:16 PKT)

- Branch `work/27pct-docs-metrics` @ `6390453` (15 files,
  +1,558/−249). Log `docs/project/27PCT_DOCS_LOG.md`.
- 6 core docs reconciled to RC-3 (from `docs/overhaul` @ `c17cd02`,
  verified unchanged `f2ced52`→`23d622d`; 5 of the overhaul's own
  claims corrected); ADRs 0001–0004 restored + 0007 new. Out of scope
  and flagged: `DEPLOYMENT.md`, `render.yaml`, PRD/DESIGN/RULES/
  PROGRESS/PLAN.md, one Dockerfile comment.
- Coverage re-measured (test slot): full API WITH coverage **314
  passed / 3 skipped / 0 failed, TOTAL 89%** (3,039 stmts, 275 missed,
  922 branches, 131 partial); suite grew 274 → 317 tests, total flat
  89%. `erp_posting` 83% → 88%; `extraction/ocr` 80% → 72% (engines
  not installed in `.venv`, not a regression); `integrations/erp`
  lowest at 61%; financial core 88–100%. Web 129/129 plain;
  79.88% stmts / 73.38% branches / 65.61% funcs (coverage runs
  126/129 then 128/129 — oversize-upload timeout under v8
  instrumentation; the run-1 3 failures' names were not captured,
  output truncated).
- Perf: cold uvicorn 2.15 s; read-only GET medians 11–17 ms
  (invoices 0.017 s, metrics 0.011 s, exceptions 0.015 s, export
  0.017 s; coldest rep <40 ms). Build 72 s; First Load JS 104–194 kB.
  No optimization implemented (no measurement proved a defect).
- Sweep: 0 fixed, 9 deferred with reason (S-01–S-09, incl. S-01
  hardcoded local superuser password in tracked scripts, S-09
  missing fresh-cluster `initdb` procedure), 12 false positives.
  Coverage-gate proposal staged (Stage 1 measure-only done; Stages
  2–3 need a founder policy decision).

### INT-1 — Code candidate (COMPLETE 23:23 PKT)

- Branch `rc/27pct-code-candidate` @ `031c68d`, tree `d12fa3d3`
  (full `d12fa3d3340b55e6130e407e88d20e09f34f5a59`). Merges P0
  `163306c` + P1 `4bdedd0` + P2 `20cd926`, **zero textual conflicts**;
  38 files, +6,231/−86 vs `main` (37 files, +5,939/−86 before the
  record file). Record `docs/project/RC4_CODE_CANDIDATE.md`; logs
  `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-logs/`.
- Battery: web vitest **137/137**, tsc/eslint/build clean, E2E
  **46/46**, Docker GREEN (buildah; image
  `localhost/ap-invoice-api:rc4`, fail-closed guard + healthy start),
  ruff/mypy clean, secret scan + pip-audit GREEN. **API 342 passed /
  1 FAILED / 3 skipped — NOT GREEN (OPEN-1).**
- Environment incident #13 (~22:34 PKT): VM/service restart wiped apt
  PG binaries mid-task (also cut off a vitest run, discarded and
  re-run) and `buildah` (reinstalled 1.33.7). E2E first attempt failed
  at setup (API down in the restart window); full suite re-run from
  scratch: 46/46. The aborted run's log was overwritten by the green
  rerun (partial record only).

### INT-2 — Docs candidate (COMPLETE 23:52 PKT)

- Branch `rc/27pct-docs-candidate` @ `0b51182`, tree `4461c942`
  (full `4461c9429d3d2b417441d3592bd188866346865b`). Merges P3
  `f19c2d4` + DOCS `6207063`, **zero conflicts**. Record
  `docs/project/RC4_DOCS_CANDIDATE.md`; logs
  `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-docs-logs/`.
- Docs-only guard PASS: 65 files, +12,385/−249 vs `main` (64 files,
  +12,159/−249 at merge head `6207063`); non-docs paths: NONE.
- Battery ALL GREEN: API **314/3/0** (exactly the main baseline);
  vitest **129/129**; tsc/eslint/build exit 0; E2E **39/39**; Docker
  PASS (image `localhost/ap-invoice-api:rc4-docs`); ruff/mypy clean;
  secret scan + pip-audit clean. No failures. **Mergeable, subject to
  founder approval.**

### OPEN-1 — Blocker (founder ruling owed)

- P0 D-4: an approved invoice is CORRECTABLE by design (correction
  re-runs match, audited `invoice_fields_updated`). P1 F1: approved
  joins the TERMINAL set + `FOR UPDATE` lock. Test
  `test_correcting_approved_invoice_clears_approved_status_and_blocks_posting`
  fails on the merged tree (PATCH approved → 409 INVOICE_TERMINAL,
  test expects 200 + drop to exception). Not a merge artifact. P2's
  policy paper does NOT decide this. Ruling: (a) approved terminal
  (keep P1 guard, update P0 test to assert 409) or (b) approved
  correctable with re-approval (revert P1 guard only, keep lock,
  update P1 test). After the ruling, re-run the affected FULL API
  suite before any green claim. Evidence: `RC4_CODE_CANDIDATE.md` §5
  + `api-full.log` in `27pct-rc4-logs/`. Code candidate is NOT GREEN.

### Environment incidents during the program

- VM replacements #11 (~00:42 PKT 2026-11-22, program start), #12
  (~01:33 PKT, mid-P1-verification), #13 (~22:34 PKT, mid-INT-1);
  #10 (~21:32 PKT 2026-11-21) bracketed the program during RC-3
  verification. All recovered per the repo procedure; recorded in
  `~/AGENTS.md`. Lesson: after any VM restart, verify PG binaries +
  `buildah` exist before starting test work, not mid-run.

### CI limitation (recorded, not hidden)

- Branch pushes trigger no CI (`ci.yml`: `main` + PRs only). All
  candidate verification in this program is LOCAL-only; there are NO
  CI run IDs for the candidates. Recorded as a limitation in the
  execution report §27 and the candidate package.

### FINAL-DOCS — This report set (2026-11-22)

- Branch `docs/master-completion-report` (head `f376177` before this
  commit). 7 files under `docs/project/`:
  `MASTER_27_PERCENT_EXECUTION_REPORT.md` (33 sections — reconstructed
  from the executed scope; the directive's §24A 33-section list was
  NOT found in the workspace despite a coordinator search 2026-11-22
  ~23:52 PKT, stated plainly in the report's introduction),
  `COMPLETION_SCORECARD.md` (recalculated, same weights/method:
  73% → 75% overall; core 81% → 82%; readiness 62% → 65% software
  only; path 55% → 58%; remainder 25% = engineering 13 / founder
  authorization 8 / customer evidence 4), `REMAINING_GATES.md`
  (updated, prior entries kept), `FOUNDER_ACTION_PLAN.md`,
  `FINAL_RELEASE_CANDIDATE_PACKAGE.md`, `EXECUTION_LEDGER.md`
  (this entry), `EXECUTIVE_SUMMARY.md` (rewritten for this program).
- Verification performed by FINAL-DOCS (docs only, no test slot, no
  test suites run): all 9 branch SHAs re-verified with
  `git ls-remote origin`; diff stats re-verified with `git diff
  --shortstat` in each worktree; log tails re-verified
  (INT-1 `api-full.log` 342/1/3, INT-2 `api-full.log` 314/3/0,
  P0 `full-api-rerun.log` 336/3/0, INT-1 E2E 46 passed, INT-2 E2E
  39 passed). Discrepancies found and recorded in the execution
  report §28 (P0 audit severity count; P3 compliance count 18 vs
  INT-2's 19; P3 "39 docs" = 39 files / 38 docs + 1 log; P0/code/
  docs-candidate diff stats at commit vs branch-HEAD scope; P1 killed
  run's unexplained `F` markers; INT-1 E2E first-attempt log
  overwritten; DOCS coverage run-1 failures unnamed). No headline
  number in the report set is unsourced.
- Commit with `[skip netlify]`; push the BRANCH ONLY (never main,
  never force-push, never open a PR).

## 2026-11-22 — OPEN-1 RESOLVED (Option A) — code candidate GREEN @ `8dcb9a9`
**Outcome: OPEN-1 CLOSED by founder ruling (a) approved terminal (2026-11-22 10:07 PKT for the worktree authorization; ruling in the founder decision message).** New branch `rc/27pct-code-candidate-a` from `031c68d`, head **`8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`**, tree `7936da8cc9a2e85a4aebe25d99fd0459cea87c46` (ls-remote-verified). 5 files, +298/−8 (guard comments, test rewrite + 3 new tests, ADR-0008, ADR index, policy-paper §21). **Full battery GREEN on the new head:** API **346 passed / 3 skipped / 0 failed** (942 s, clean re-run after a VM replacement killed the first attempt at ~41%); adversarial file 25/25; RLS restricted-role 21/21; web vitest 137/137 (22 files); tsc + ESLint + production build exit 0; **E2E 46/46 single clean run (19.9 min, no reruns, 0 flaky/retry markers)**; Docker gate green (image `localhost/ap-invoice-api:rc4-open1a`, id `e98d6e98…`, fail-closed guard + healthy start + role `('ap_invoice_app', False, False)`); ruff/mypy/scans clean; pip-audit clean. **Mutation audit: 9 paths** (patch BLOCKS 409, rematch BLOCKS 409, re-extraction provably impossible, no other mutation endpoints, upload-duplicate BLOCKS 409, ERP posting intact as the normal flow, exception decisions terminal, admin settings touch no invoice rows, MCP read-only). **State invariance:** blocked attempts leave the approved row byte-identical (DB read-back), approvals intact, no `invoice_fields_updated`, invoice still posts 200 afterwards. **Security re-review: no high-confidence vulnerabilities.** Environment: VM replacement mid-verification (PG binaries + user wiped; apt lock held ~25 min; one stalled `apt-get update` killed after ~23 min with 0 CPU, retry succeeded); pnpm/uv/buildah re-located or reinstalled. **Runtime execution-risk notice** fired on the original `git worktree add` result; founder explicitly authorized proceeding in plain words after inspection + record (`~/workspace/27pct-open1a-security-notice-record.md`); no genuine threat identified. **Docs-branch updates (this commit):** gates (OPEN-1 closed, M-5 now names `8dcb9a9`), scorecard Areas 1 (88→90) and 3 (85→88) with arithmetic re-checked (7,570/100 = 75.70 → **76%**; core 661/8 = 82.625 → **83%**; readiness 2,935/45 = 65.22 → 65%; path 58% unchanged; remainder **24%** split 13/7/4 over 51 actionable gaps), founder plan (item 1 decided, item 9 ready for approval naming `8dcb9a9`), master report (§§1/21/22/23/24/31/32/33A), release package (Candidate 1A), executive summary. **Old candidate `031c68d` preserved (NOT GREEN, superseded). Docs candidate `0b51182` untouched. $0 spent; nothing merged/deployed; no PRs.** Next: founder approval naming `8dcb9a9` (merge + deploy; Render redeploy + Netlify publish 15 credits, balance last verified 192.8/300).
