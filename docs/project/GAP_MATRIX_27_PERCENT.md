# PayableFix — Gap Matrix for the Final 27%

> **Reconciliation note (2026-11-22, "Final 24%" program, workstream GAP):** this matrix is
> preserved as the historical record of the 27% program as audited on `main` @ `23d622d`.
> It has been fully re-examined gap by gap against the code candidate
> `rc/27pct-code-candidate-a` @ `8dcb9a9`, the docs candidate `rc/27pct-docs-candidate`
> @ `0b51182`, and the docs branch @ `9f695c8`. The reconciled register is
> [`FINAL_REMAINING_GAPS.md`](FINAL_REMAINING_GAPS.md) (86 gaps: the 78 here + 8 new,
> N-01–N-08). Ten classifications CHANGED (B-06, B-08, B-09, B-10, C-02, C-03, C-07,
> C-14, C-17, D-08); counts by status there are completed 17 / implemented-not-tested 7 /
> missing-locally-implementable 20 / founder-blocked 21 / customer-blocked 5 /
> infra-or-budget-blocked 4 / no-longer-necessary 12. No scores were raised by the
> reconciliation. Do not act on this matrix without reading the new register first.

**Workstream:** GAP (gap reconciliation, directive §4 of the "Final 27%" program)
**Date:** 2026-11-22
**Base audited:** `main` @ `23d622d` (RC-3 merge, 2026-11-22 00:14 PKT; tree `78316c03…`;
production frontend `23d622d` + backend `804e36f` on Render deploy `dep-dc0jj5m1egvs7385fp1g`)
**Deliverable branch:** `docs/master-completion-report` (this worktree)
**Authoritative inputs:** `MASTER_COMPLETION_REPORT.md` (2026-11-18, base `f2ced52`),
`COMPLETION_SCORECARD.md` (73% overall; core 81%; real-customer readiness 62% software-only;
first-customer path 55%), `REMAINING_GATES.md`, `EXECUTION_LEDGER.md`,
`RELEASE_APPROVAL_PACKAGE_RC3.md` (§6 verification, §10 release outcome).
**Method:** fresh read-only inspection of `main` @ `23d622d` (code, migrations, CI,
deploy config, docs), live `git`/`gh` state (heads, branches, open PRs), and the
master-report evidence. No app code was changed. No API pytest or E2E suite was run
(per directive — this workstream does not need them; every "verified" claim below
cites a prior run by ID/log or a direct code read on `main`, never a fresh suite).
**Standing constraints restated:** financial-action hold ACTIVE; hosted data is
SYNTHETIC ONLY (24 invoices, 15 exceptions / 9 open, 6 approvals, 2 memberships,
81 audit events; INV-2026-207 open/undecided); $0 budget; no merge, no deploy,
no customer contact, no spend by this workstream.

## How to read this matrix

Every remaining requirement is classified once:

| Class | Meaning |
|---|---|
| **A** | Already implemented **and** verified — no work needed |
| **B** | Implemented but inadequately verified — evidence/tests needed, no new feature |
| **C** | Missing and executable locally — implement now, by another workstream |
| **D** | Blocked by founder approval — prepare everything possible without the prohibited action |
| **E** | Blocked by real customer input or a third-party service — prerequisites + exact dependency |
| **F** | Not necessary for the first paying customer — deferral justified explicitly |

**Severity:** P0 = blocks any real-data use; P1 = blocks a reliable paid pilot;
P2 = blocks a smooth first-customer experience; P3 = nice-to-have / hygiene.
**Effort:** XS < 0.5 day · S 0.5–2 days · M 3–5 days · L 1–2 weeks · XL > 2 weeks
(local engineering time only; founder/third-party wait time is not counted).
"Completion status" is the status **on `main` @ `23d622d` as audited**, not on any branch.

## Counts

| Class | Count | Share |
|---|---|---|
| A — implemented + verified | 15 | 19% |
| B — implemented, under-verified | 11 | 14% |
| C — missing, executable locally | 17 | 22% |
| D — blocked by founder approval | 16 | 21% |
| E — blocked by customer / third party | 8 | 10% |
| F — not needed for first customer | 11 | 14% |
| **Total gaps classified** | **78** | 100% |

The 27% that is not complete is not one thing: roughly a fifth is **mergeable work
already written on branches** (class C, mostly PRs #6–#11, #14 and the OCR branch),
roughly a fifth is **founder decisions** (class D), a tenth is **customer/third-party
input** (class E), and the rest is **verification debt** (class B) plus **deliberate
deferrals** (class F). Nothing in class C requires a founder decision to *build* —
only to *merge*; nothing in class D can be built past its gate without the named approval.

## Scorecard reconciliation (where the 27% lives)

| Scorecard area (score) | Gaps in this matrix | What would move the score |
|---|---|---|
| 1 Financial security (88) | A-01, A-10, B-08, C-05, C-06 | C-05 + C-06 closed; B-08 evidence completed |
| 2 Auth & sessions (72) | A-02, A-03, B-01, B-02, D-09, D-10, D-15, C-04 | B-01 verified hosted; D-09/D-10 decided |
| 3 Matching & workflows (85) | A-05, A-11, C-14 | C-14 decided/implemented |
| 4 OCR & extraction (82) | C-01, C-11, E-05, F-03, F-04 | C-01 merged + re-verified |
| 5 ERP & posting (75) | A-06, C-07, E-03, E-04 | C-07 built; E-03/E-04 need customers |
| 6 Database, RLS & audit (88) | A-04, A-09, B-03, B-04, C-06 | B-03/B-04 verified |
| 7 Testing & verification (80) | A-08, B-06, B-09, B-11, C-09, C-10, F-06, F-07 | C-09/C-10 closed; B-06/B-09 evidenced |
| 8 CI & DevOps (78) | A-08, B-07, C-12, C-17, D-08 | C-17 closed; D-08 decided |
| 9 Backup & recovery (25) | D-02, D-16, E-07 | D-02 executed — the single biggest score lever |
| 10 Ops & monitoring (70) | B-05, B-10, C-12, D-11, D-14, E-08 | D-11/D-14 closed |
| 11 Documentation (85) | C-02, C-03, C-12, C-13 | C-02/C-03/C-13 merged |
| 12 Customer validation (30) | C-03, D-04, D-05, E-01, E-02 | E-01 interviews; D-04/D-05 set |

Gates cross-reference: G-1 done (RC-2/RC-3 released); G-2 resolved/declined (live probe
declined 2026-11-19, do not re-ask); G-3 = D-02; G-4 = B-01/D-15; G-5 = D-01;
M-1..M-6 satisfied/closed (M-4 closed by RC-3 §6); C-1 = D-03; C-2 = D-03;
C-3 = D-04; C-4 = D-05; C-5 = E-01; C-6 = E-03; C-7 = D-14; C-8 = D-12;
C-9 = D-11; C-10 = D-13.

## Live repo state verified 2026-11-22 (not assumed)

- `main` = `23d622d` (merge of PR #18, parents `804e36f` + `90ea8ac`, tree == RC-3
  candidate tree `78316c03…` exact). Post-merge CI run **44939877740: SUCCESS, all 5 jobs**.
- Merged into `main` (verified by code presence, not by PR status): PR #4 (F1/F3),
  PR #16 (config `_ROOT`), reliability branch (PR #15), PR #17/RC-2 (Docker `_ROOT`),
  PR #5 (F2 headers), PR #12 (B1), PR #13 (CI coverage/smoke). PRs #5/#12/#13 show
  MERGED via #18, not merely closed.
- Open draft PRs (8, all `gh pr list` 2026-11-22): **#3** docs/project-assessment,
  **#6** docs/overhaul, **#7** docs/commercial-readiness, **#8** ocr/eval-improvements,
  **#9** docs/backup-readiness, **#10** docs/ops-review, **#11** docs/erp-design,
  **#14** docs/master-completion-report. No other open PRs.
- Unmerged branches on origin: the 8 PR branches above + `chore/session-expiry-test`,
  `docs/validation-kit`, `docs/operations-plan`, `feat/professional-ui-redesign`,
  `release/rc-1`, `release/rc-2` (historical candidates; `release/rc-3` merged).
- Local-only `work/27pct-*` branches (p0-security, p1-reliability, p2-mvp, p3-commercial,
  docs-metrics) all sit at `23d622d` with **zero diff** — the sibling 27% workstreams
  have not landed code yet; there is no overlap with this matrix.
- Monitoring workflow: schedule `17 */6 * * *`; recent runs all success, but the
  schedule is GitHub best-effort (see B-05). Latest main CI run 44939877740 green;
  latest monitoring run 44940298020 (2026-11-21 19:19 UTC) success in 8s.
- `docs/validation/`, `docs/commercial/`, `docs/recovery/`, `docs/erp/`,
  `docs/evaluation/` do **not** exist on `main` — they live only on their branches.
- `main` docs still stale (verified by grep): `README.md:22` "Next.js + React +
  TypeScript (Vercel)", `:25` "PaddleOCR fallback"; `ARCHITECTURE.md` Vercel +
  PaddleOCR throughout (§14.3, §14.4 area), `render.yaml` names service
  `ap-invoice-api` and says "The web frontend runs on Vercel".

---

# Class A — Already implemented + verified (no work needed)

## A-01 — F1 approval guards (fail-closed decision guards)
- **Feature/requirement:** `decide_exception` approves only valid positive PKR totals
  within the decider's configured limit; NULL/NaN/non-finite total, NULL/NaN limit,
  non-PKR/NULL currency, zero/negative total all fail closed with distinct 403 codes.
- **Severity:** P0 (was the top financial-security risk). **Business consequence if
  absent:** approver could approve a USD 400,000 invoice against a PKR 500,000 limit,
  or an invoice with no total at all — direct overpayment exposure.
- **Current status:** Implemented and verified on `main`. Code present at
  `apps/api/src/ap_invoice/services/exceptions.py:36,242` (`SUPPORTED_CURRENCY = "PKR"`,
  guards in APPROVE-only path). 20 guard tests in
  `tests/integration/test_decision_guards.py`. Shipped in RC-2 (PR #4 merged as
  `e79a952`); live on Render @ `804e36f`. Hosted read-only check: zero completed
  approvals bypassed the limit; INV-2026-207 still open/undecided.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None (suite already covers; full API 315/2/0 on RC-3 candidate).
- **Evidence location:** Master report §4; `RELEASE_APPROVAL_PACKAGE_RC3.md` §10
  (post-merge CI 44939877740 green; read-only hosted smoke 00:27–00:29 PKT 2026-11-22).
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-02 — F3 failed-sign-out fallback chain
- **Feature/requirement:** Sign-out must actually end the local session even when the
  network/global sign-out fails (global → local-scope fallback → direct session-cookie
  removal), so a user is never silently re-authenticated after believing they signed out.
- **Severity:** P1. **Business consequence if absent:** shared-device session persistence;
  a user who "signed out" is still logged in.
- **Current status:** Implemented and verified. `apps/web/lib/auth.tsx` `logout()`;
  8 unit tests in `__tests__/auth.test.tsx`; E2E logout test (redirect to /login, reload
  stays on /login). Shipped in RC-2. Live RC-3 smoke: sign-out works, protected
  `/invoices` redirects to `/login` after sign-out.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None. Hosted session *expiry* (as opposed to sign-out) is a
  separate gap — see B-01.
- **Evidence location:** Master report §5; RC-3 package §10.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-03 — F2 security headers + Secure cookies
- **Feature/requirement:** HTTP security headers (nosniff, DENY, Referrer-Policy,
  Permissions-Policy, interim CSP) and `Secure` flag on `ap_token` + Supabase session
  cookies over HTTPS, with set/delete attribute parity so sign-out clears them.
- **Severity:** P1. **Business consequence if absent:** clickjacking/MIME-sniffing
  exposure; session cookie sent over plain HTTP.
- **Current status:** Implemented and verified on `main` (`apps/web/next.config.ts`,
  `lib/api.ts` `cookieSecureSuffix()`, `lib/supabase.ts`). Production CSP excludes
  `'unsafe-eval'` (dev-only exception, `c8f0544`); live `/login` headers verified
  2026-11-22 00:27 PKT: all five headers present, `script-src 'self' 'unsafe-inline'`,
  no `unsafe-eval`. Shipped in RC-3 (PR #5 via #18).
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None for the shipped behavior. The *live DevTools inspection*
  of the Secure flag itself was not possible in the controlled browser — see B-02.
  The nonce-based CSP follow-up is D-10 (architecture decision), not a defect in this item.
- **Evidence location:** Master report §5; RC-3 package §5, §10.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-04 — Config `_ROOT` fix + silent-superuser startup guard + app-role operation
- **Feature/requirement:** The API server must read the repo-root `.env` and must never
  silently run as the Postgres superuser (which bypasses RLS); it must run as the
  restricted `ap_invoice_app` role (`rolsuper=f, rolbypassrls=f`).
- **Severity:** P0. **Business consequence if absent:** every local/E2E run bypasses
  RLS; all RLS evidence from such runs is invalid.
- **Current status:** Implemented and verified on `main`. `config.py` resolves the root
  correctly (verified by read: comment pins the `parents[3]` vs `parents[4]` history)
  with `_refuse_silent_superuser_default()` guard; `test_db_role.py` + `test_config`
  + `test_rls_app_role.py` pass; full E2E 39/39 as `ap_invoice_app` on the integration
  candidate (role verified three ways incl. `pg_stat_activity`); RC-3 E2E effectively
  39/39 as the app role. Shipped via PR #16 + RC-2.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None.
- **Evidence location:** Master report §14 (caveat lifted 2026-11-19); ledger Phase 1b;
  RC-3 package §6.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-05 — Reliability fixes: rematch guard, CSV cap, posting re-check, MCP lock, extraction timeout
- **Feature/requirement:** (1) Rematch refuses terminal invoices (approved/rejected/
  posted) with 409 instead of silently un-approving them. (2) CSV export capped at
  10,000 rows. (3) Posting re-verifies approval against *current* total/currency/limit
  and poster SoD (poster ≠ uploader and ≠ last field editor). (4) MCP audit writes take
  the same advisory lock as `write_audit`. (5) Extraction times out (120 s; Tesseract
  300 s/page) instead of hanging the request.
- **Severity:** P1 (rematch + posting re-check are financial-integrity controls).
  **Business consequence if absent:** a decided invoice could be silently un-approved;
  a stale approval could post after the total/currency changed; concurrent MCP calls
  could fork the audit chain; a hung extractor could hang uploads indefinitely.
- **Current status:** Implemented and verified on `main` — all five confirmed by direct
  read: `services/invoices.py:56` (`CSV_EXPORT_MAX_ROWS = 10000`), `:51`
  (`EXTRACTION_TIMEOUT_SECONDS = 120`), `:893–1085` (`INVOICE_TERMINAL` guard),
  `mcp_server/store.py:244` (advisory lock), `services/erp_posting.py:26,134`
  (imports `SUPPORTED_CURRENCY` from `services.exceptions` — M-2 unification done).
  15 integration tests + 4 timeout unit tests, full API suite green. Shipped via
  reliability branch in RC-2.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None.
- **Evidence location:** Master report §8; ledger Phase 5/7 (15/15 integration,
  full API 271/2/0 on branch, 282/2/0 with ERP contract tests).
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-06 — Mock ERP posting contract (idempotent, tenant-scoped, audited)
- **Feature/requirement:** `post_draft` writes one `erp_postings` row idempotently on
  `(tenant_id, idempotency_key)`, deterministic mock draft_id, replay returns the stored
  draft, key mismatch → 409, cross-tenant post → 404, clerk post → 403, one
  `invoice_posted` audit event per post, replay writes no second event.
- **Severity:** P1. **Business consequence if absent:** duplicate postings to an ERP,
  cross-tenant posting visibility, unaudited postings.
- **Current status:** Implemented and verified on `main`. 11 contract tests in
  `tests/integration/test_erp_posting.py` (11/11 on the reliability branch; full API
  282/2/0). Vendor-neutral design on branch `docs/erp-design` (PR #11, unmerged —
  the *design doc* merge is C-03, not this item).
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None. Failed-post recording and retry/timeout design are
  separate gaps — see C-07. A real ERP provider is E-04.
- **Evidence location:** Master report §12; ledger Phase 6.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-07 — B1 exception-detail total flash fix
- **Feature/requirement:** The exception detail page must show the invoice total from
  the exception payload instead of flashing "Invoice total —" while the invoice loads.
- **Severity:** P2 (correctness/clarity defect on the decision screen).
  **Business consequence if absent:** approvers see a blank total on the screen where
  they approve money — confusion, delayed or wrong decisions.
- **Current status:** Implemented and verified on `main` (`page.tsx`: `invoiceTotal =
  exception.invoice_total ?? invoice?.total`, all four use sites). Unit regression test
  6/6; **E2E-level verification done in RC-3** (gate M-4 CLOSED: full E2E 38/39 + login
  5/5 re-run + retry-proof 5/5, effectively 39/39 as `ap_invoice_app`; approve flow
  renders the detail with the total). Live RC-3 smoke: "Invoice total PKR 11,800.00 ·
  Your approval limit is PKR 500,000.00" on INV-2026-204. Shipped in RC-3 (PR #12).
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None.
- **Evidence location:** Master report §9; RC-3 package §6, §10.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-08 — CI: pip-audit + E2E smoke + docker-smoke jobs, green on `main`
- **Feature/requirement:** CI runs API + web + secret scan + pip-audit + E2E smoke
  (login + approve/reject, 9 specs) on PRs; docker-smoke builds/starts the production
  image and proves `/health` + restricted role on `apps/api/**` changes.
- **Severity:** P1. **Business consequence if absent:** dependency vulnerabilities and
  Docker-layout startup failures (the RC-2 `_ROOT` IndexError class) reach `main`.
- **Current status:** Implemented and verified on `main`. `.github/workflows/ci.yml`
  (5 jobs) + `docker-smoke.yml`. Post-merge CI on `23d622d` run **44939877740: SUCCESS,
  all 5 jobs**; docker-smoke run 44875341913 green at `804e36f` (image unchanged since —
  `apps/api` tree identical). Shipped via PR #13 (CI) in RC-3 and PR #17 (docker-smoke)
  in RC-2.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None. The web-only-release trigger gap is B-07/C-17, not this item.
- **Evidence location:** RC-3 package §6, §10; ledger Phase 3 (CI run 4 green
  44390399428), M-6.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-09 — Database: RLS + FORCE RLS + hash-chained append-only audit
- **Feature/requirement:** All 20 tenant tables RLS + `FORCE RLS`; API runs as restricted
  `ap_invoice_app`; every state change writes an `audit_events` row in the same
  transaction; chain hash-linked with per-tenant advisory lock; append-only enforced by
  BEFORE UPDATE OR DELETE trigger (the app role *does* hold UPDATE on `audit_events` —
  the trigger, not the grant, enforces append-only).
- **Severity:** P0. **Business consequence if absent:** cross-tenant data leakage;
  tamperable audit history — the product's core trust claim fails.
- **Current status:** Implemented and verified on `main`. 7 migrations (no new migration
  since `20261115130001`); `test_rls.py` + `test_rls_app_role.py` pass in the full suite
  and in CI; `verify_chain` passes; MCP lock fix shipped (A-05). No production audit
  history rewritten.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None. Bucket `public` setting is B-03; audit-payload
  completeness (total/currency) is B-08.
- **Evidence location:** Master report §7, §13; ledger Phase 7.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-10 — Segregation of duties + role authorization + approval limits
- **Feature/requirement:** Clerk uploads/corrects but cannot decide; approver decides
  within PKR 500,000 limit; admin is escalation/review but cannot approve non-PKR or
  zero/negative totals; uploader cannot decide own invoice; poster cannot be uploader
  or last field editor; every request authorized against membership/role/tenant.
- **Severity:** P0. **Business consequence if absent:** self-approval and
  over-limit approval — the two classic AP fraud paths.
- **Current status:** Implemented and verified on `main` (decision guards A-01 +
  posting re-check A-05 + role checks on all 23 routes). Hosted memberships verified
  read-only: approver limit 500,000.0000 correct; clerk `ap_clerk` limit NULL correct.
  Live E2E SoD journey passes (incl. E2E-1002 SoD block in smoke checks).
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None.
- **Evidence location:** Master report §4, §6, §7; RC-3 package §10 (smoke: SoD on
  E2E-1002, approver PKR 500,000.00).
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-11 — Deterministic four-leg matching engine + exception lifecycle
- **Feature/requirement:** PO, GRN, contract-price, tax/total matching with reason codes
  (duplicate, PRICE_ABOVE_CONTRACT, PRICE_ABOVE_PO, PO_NOT_FOUND, LOW_CONFIDENCE,
  CURRENCY_MISMATCH, overbilling); duplicate detection; invalid transitions fail safely
  (re-decision: same decision+reason → 200 replayed; different reason → 409).
- **Severity:** P0 (the product's core function). **Business consequence if absent:**
  no product.
- **Current status:** Implemented and verified on `main`. Matching well-tested (unit +
  integration + E2E duplicate spec); eval: V1 text-layer set 200 cases all field F1 1.0;
  E2E upload → exception → evidence → approve → ERP post journey passes as app role.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None. OCR *extraction* quality feeding the matcher is C-01;
  matching reads POs/GRNs from the local DB only (no live ERP lookup) — see E-04.
- **Evidence location:** Master report §10, §11; ledger integration candidate 39/39 E2E.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-12 — Decimal money handling + idempotent posting + LLM-disabled operation
- **Feature/requirement:** Money is `Decimal`/`numeric(18,4)` everywhere, never floats;
  posting idempotent on `(tenant_id, key)`; system works with `LLM_PROVIDER=none`
  (template explanations; LLM never decides approval/amounts/permissions, has no write tools).
- **Severity:** P0. **Business consequence if absent:** rounding errors on money;
  duplicate ERP drafts; dependence on a paid LLM for the core flow.
- **Current status:** Implemented and verified on `main`. Live `/health` on Render:
  `{"status":"ok","db":"up","llm_provider":"none","erp_adapter":"mock"}`.
  No floats near any financial decision (grep-verified in master report §7).
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None.
- **Evidence location:** Master report §7, §12; RC-3 package §10 (live `/health`).
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-13 — Rate limiting (login + upload)
- **Feature/requirement:** Login 5/min per IP **and** per email (failed attempts count,
  checked before authentication); upload 10/min per user.
- **Severity:** P1. **Business consequence if absent:** credential-stuffing and
  upload-flooding exposure.
- **Current status:** Implemented and verified on `main` (`api/auth.py:54,58`,
  `api/invoices.py:82`). Negative rate-limit test exists
  (`test_security.py::test_login_rate_limited_per_account_not_just_per_ip`).
  The limit's interaction with E2E is handled (auth.setup once per role + storageState;
  login helper 65 s retry proven to fire in RC-3).
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None. No general per-endpoint rate limit exists — judged
  out of scope for the first customer (see F-class note in §"Deliberately not gaps").
- **Evidence location:** Master report §7, §14; RC-3 package §4 (Defect 2).
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-14 — Test suite breadth on `main` (API + web + E2E, all green at the release head)
- **Feature/requirement:** Full API suite, full web suite, and full 39-test E2E pass on
  the release candidate as the restricted app role; lint/type checks clean; secret scan clean.
- **Severity:** P1. **Business consequence if absent:** regressions ship silently.
- **Current status:** Verified at the RC-3 head `90ea8ac` (== merged tree): API
  **315 passed / 2 skipped / 0 failed**; web **129/129**; E2E effectively **39/39**
  (38/39 run 2 + 5/5 login re-run + 5/5 retry-proof); ruff + mypy (42 files) + ESLint +
  `tsc --noEmit` + production build + secret scan clean; CI on exact head 44930425865
  all 5 jobs success; post-merge CI 44939877740 success. The two skips are the known
  paddleocr-not-installed and live-hosted-bucket tests.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None — but note the *coverage gate* (C-09) and *format drift*
  (C-10) are separate, unclosed items; a green suite is not a coverage claim.
- **Evidence location:** RC-3 package §6, §10; ledger integration candidate.
- **Estimated effort:** 0. **Completion status:** Complete. **Founder decision:** None.

## A-15 — INV-2026-207 guard evidence (local reproduction + read-only hosted inspection)
- **Feature/requirement:** Proof that the F1c foreign-currency guard blocks approval of
  the one live at-risk invoice (USD 342,694.42, `CURRENCY_MISMATCH`, open since 2026-11-15).
- **Severity:** P0. **Business consequence if absent:** the only known live exposure
  (numerically under the PKR 500,000 limit under pre-fix code) is unverified.
- **Current status:** Verified to the extent authorized. Safe local reproduction with the
  exact hosted figures returns 403 for approver **and** admin; read-only hosted
  inspection confirms the exception is still open/undecided with denominators unchanged
  (24/15/9/6/2/81). The **live guard probe was DECLINED by founder decision 2026-11-19
  (G-2 resolved) — do not re-ask.** INV-2026-207 stays open and undecided; the hold
  (D-01) is the compensating control.
- **Required implementation:** None. **Dependencies:** None. **Files affected:** None.
- **Test requirements:** None.
- **Evidence location:** `REMAINING_GATES.md` G-2; master report §6; RC-3 package §10.
- **Estimated effort:** 0. **Completion status:** Complete (as decided). **Founder decision:** None — already decided; do not re-raise.

---

# Class B — Implemented but inadequately verified (evidence/tests needed)

## B-01 — Hosted session expiry unverified (G-4)
- **Feature/requirement:** A signed-in session must actually expire after the token
  lifetime (Supabase default 1 h access JWT; stub 8 h) and the app must force re-login;
  a stale token must not keep working past expiry on the hosted pilot.
- **Severity:** P0 (blocks real-data use). **Business consequence:** sessions that never
  effectively expire on the hosted app — a stolen or abandoned session stays usable.
- **Current status:** Implemented in the sense that Supabase Auth issues expiring JWTs
  and the API verifies tokens per request — but **never verified on hosted**. Local E2E
  runs in stub mode (no Supabase client), so the F3 failed-network path is unit-verified
  only. The 5 expired-session regression tests exist on branch
  `chore/session-expiry-test` @ `7d046d2` (unmerged; merge is C-04) and are local-only.
- **Required implementation:** None in code. Verification only: a real-browser hosted
  check (sign in, wait past expiry / force expiry, confirm protected routes redirect
  and API rejects the stale token). Needs the founder's browser or a verified method.
- **Dependencies:** D-15 (founder performs or authorizes the hosted check); C-04 (merge
  the regression tests first so the check has a repeatable form).
- **Files affected:** None (verification only). **Test requirements:** Hosted manual
  verification, recorded with timestamps; then the 5 regression tests in CI/local.
- **Evidence location:** Master report §5 ("Hosted session expiration is still not
  independently verified"), §22; `REMAINING_GATES.md` G-4.
- **Estimated effort:** XS (verification run) + founder time. **Completion status:**
  Not verified. **Founder decision:** Authorize/perform the hosted expiry check (G-4).

## B-02 — Secure cookie flag: live inspection never performed
- **Feature/requirement:** The `Secure` flag must be observably present on `ap_token`
  and the Supabase session cookie in a real HTTPS browser session.
- **Severity:** P2. **Business consequence:** if the flag were silently dropped, session
  cookies could travel over plain HTTP — the F2 fix would be theater.
- **Current status:** Code-verified on both set and delete paths
  (`cookieSecureSuffix()` returns `"; Secure"` only on `https:`, deletions carry
  identical attributes); unit tests pass (https/jsdom spy + http negative tests).
  **Live inspection was NOT possible** in the controlled browser used for the RC-3
  smoke (DevTools unavailable) — stated as an honest limitation in RC-3 §10.
  Sign-out demonstrably cleared the session (protected redirect after sign-out).
- **Required implementation:** None in code. Verification only: one DevTools cookie
  inspection on the live site (founder's browser or a DevTools-capable check).
- **Dependencies:** D-15 (same hosted-verification session as B-01 can cover this).
- **Files affected:** None. **Test requirements:** Single recorded inspection.
- **Evidence location:** RC-3 package §10 limitations (b).
- **Estimated effort:** XS. **Completion status:** Code-verified; live-inspection
  pending. **Founder decision:** None beyond the B-01 hosted check.

## B-03 — Storage bucket `public=false` unverified on hosted
- **Feature/requirement:** Invoice files must live in a non-public Supabase bucket;
  file access must go through authenticated, tenant-scoped paths only.
- **Severity:** P1. **Business consequence:** a public bucket would expose every
  uploaded invoice to anyone with the URL — a confidentiality failure on financial documents.
- **Current status:** Bucket setting listed as requiring external validation in Phase A
  and still unverified (master report §13: "bucket `public` unverified"). Local
  `test_storage_supabase.py` covers the storage backend path; the *hosted bucket
  setting itself* was never read back from the Supabase dashboard/API.
- **Required implementation:** None in code (unless the check fails). Verification only:
  read-only read of the hosted bucket's public flag + one authenticated/unauthenticated
  access probe (read-only, no file download of another tenant's data).
- **Dependencies:** Founder authorization for the hosted read (dashboard or Management API).
- **Files affected:** None unless the flag is wrong (then a hosted config fix, founder-only).
- **Test requirements:** Recorded read-back of the flag; negative access probe result.
- **Evidence location:** Master report §13, §23 (area 6 basis).
- **Estimated effort:** XS. **Completion status:** Not verified. **Founder decision:**
  Authorize the hosted bucket read-back.

## B-04 — `/health` `schema_version` is a table-existence heuristic, not a migration read
- **Feature/requirement:** `/health` must report the true schema/migration state so
  operators and monitors can tell whether the DB matches the deployed code.
- **Severity:** P3. **Business consequence:** a partially-migrated DB reports
  `v1+v2-applied` (both tables exist) while a later migration is missing — silent drift.
- **Current status:** Implemented as a heuristic — verified by read of `main.py:162–195`:
  `SELECT to_regclass('public.invoices'), to_regclass('public.tenant_settings')`;
  `v1+v2-applied` means only "both tables exist". The live value (`v1+v2-applied`) is
  consistent with the 7 applied migrations but does not prove it.
- **Required implementation:** Read the migration version from `schema_migrations`
  (or the Supabase migration history) and report the latest applied migration id;
  add a test asserting the value matches the migration list.
- **Dependencies:** None. **Files affected:** `apps/api/src/ap_invoice/main.py`,
  `apps/api/tests/unit/test_health.py` (or equivalent), `docs/operations/`.
- **Test requirements:** Unit test (heuristic replaced by exact read); `/health` probe
  in CI smoke or release checklist.
- **Evidence location:** Master report §13 ("`/health`'s `schema_version` is a
  table-existence heuristic"); `main.py:162–195` on `main` @ `23d622d`.
- **Estimated effort:** XS–S. **Completion status:** Implemented (heuristic); exactness
  not verified. **Founder decision:** None.

## B-05 — Monitoring schedule fires late or not at all (GitHub best-effort)
- **Feature/requirement:** The 6-hourly hosted probe must actually run on schedule so a
  dead pilot is noticed within hours, not days.
- **Severity:** P1. **Business consequence:** the pilot can be down for hours with no
  alert; "monitored" is overstated in release claims.
- **Current status:** Workflow live (`.github/workflows/monitoring.yml`,
  cron `17 */6 * * *`) and recent runs succeed — but the schedule is unreliable by
  GitHub's own best-effort semantics, and the pattern is documented: 06:17 UTC slot
  never fired, 12:17 fired 3h25m late and passed, 18:17 missed (2026-11-18); monitoring
  tally per MEMORY: last 6 slots 4 missed / 2 fired late and passed; 06:17 UTC
  2026-11-20 confirmed 5th miss (4h20m late, past the 3h30m window). Manual dispatch
  is the fallback; no paging/SMS/on-call; failure mail goes to the founder's GitHub
  notification email only.
- **Required implementation:** No code change fixes GitHub's scheduler. Evidence needed:
  a 1-week run log (scheduled vs actual start times) to quantify lateness; then apply
  the remedy (D-11). Engineering prep: a one-line workflow re-save PR ready to file.
- **Dependencies:** D-11 (founder chooses: re-save via PR, or toggle off/on in Actions).
- **Files affected:** `.github/workflows/monitoring.yml` (re-save only, no content change
  unless the remedy changes it).
- **Test requirements:** 1-week schedule-adherence log; post-remedy observation window.
- **Evidence location:** Master report §22; ledger Phase 9; MEMORY.md (monitoring misses).
- **Estimated effort:** XS (log) + founder step. **Completion status:** Implemented;
  schedule adherence NOT verified as reliable. **Founder decision:** Remedy choice (D-11).

## B-06 — Full 39-test E2E is a manual release gate; CI covers only 9 smoke specs
- **Feature/requirement:** Every release must be proven by the full E2E suite, not just
  the login/approve/reject subset, so regressions in upload, SoD, audit, a11y, and
  correction flows cannot slip through CI.
- **Severity:** P2. **Business consequence:** a release can pass CI while a non-smoke
  journey (e.g. corrections, audit view, a11y navigation) is broken — as happened
  pre-RC-3 when the CSP defect broke 33/39 while the smoke job was the only CI E2E.
- **Current status:** CI E2E smoke (9/9) green on every PR and on `main`; full 39-test
  E2E is run manually per release (RC-3: effectively 39/39). The gap is *automation
  coverage*, not test existence. Full E2E in CI would cost ~10x the smoke job's
  minutes (~27 min locally); November Actions usage was 705 min of a 2,000-min allowance.
- **Required implementation:** None now (deliberate cost decision). Evidence needed:
  a written release-gate rule (full E2E mandatory before every production publish,
  with log filed) so the manual step cannot be skipped silently.
- **Dependencies:** None. **Files affected:** `docs/operations/RELEASE_CHECKLIST.md`
  (or the release-package template) — rule text only.
- **Test requirements:** None new; enforce the existing manual gate by procedure.
- **Evidence location:** Master report §15; RC-3 package §6–§7.
- **Estimated effort:** XS. **Completion status:** Implemented (smoke in CI, full manual);
  full-suite automation not present by design. **Founder decision:** None (running the
  full suite in CI would be a cost decision — see F-06).

## B-07 — `docker-smoke` does not run on web-only releases (path filter)
- **Feature/requirement:** Every production release must have Docker-startup evidence
  for the exact image it ships (or a sound substitute), so a layout regression cannot
  ship unnoticed.
- **Severity:** P2. **Business consequence:** RC-3 (web-only) shipped with no
  `docker-smoke` run — the gate was satisfied by image-identity argument only
  (`apps/api` tree identical to the proven `804e36f` image). If that argument is ever
  wrong, the regression ships.
- **Current status:** Implemented with a known limitation, honestly recorded in RC-3
  §7–§8 and `REMAINING_GATES.md` M-6. Trigger is `push: branches: [main], paths:
  apps/api/**` (verified in `docker-smoke.yml`). Making it a *blocking* required check
  needs GitHub branch protection — unavailable on a free private repo (403); founder
  declined a GitHub upgrade in the 2026-11-21 release approval (D-08).
- **Required implementation:** See C-17 (extend the trigger or add an image-identity
  check job). Until then the release procedure (cite run ID or image-identity evidence
  in every package) is the control.
- **Dependencies:** D-08 for the blocking-check variant; C-17 for the trigger variant.
- **Files affected:** `.github/workflows/docker-smoke.yml` (C-17).
- **Test requirements:** A web-only release must still cite its startup evidence.
- **Evidence location:** RC-3 package §7, §8, §10; M-6.
- **Estimated effort:** XS (C-17). **Completion status:** Implemented with a documented
  trigger gap. **Founder decision:** Branch-protection/upgrade decision (D-08).

## B-08 — Audit payloads omit decision-time total and currency
- **Feature/requirement:** An `exception_decided` audit event must record the total and
  currency the decision was made against, so a past approval can be reconstructed
  without trusting current stored values.
- **Severity:** P2. **Business consequence:** decision-time totals/currencies **cannot
  be proven** for the 6 completed hosted approvals — only current stored values exist
  (master report §6 uncertainties). In a dispute, the audit trail cannot answer "what
  amount was approved, in what currency, at that moment".
- **Current status:** Audit events exist for all six decisions (ids 59, 60, 62, 64, 70, 79)
  with decision, reason, invoice id, approval id — **not** total or currency.
  The chain itself is intact and verified; the payload is incomplete.
- **Required implementation:** Add `total` + `currency` (and limit applied) to the
  `exception_decided` payload in `decide_exception` and the posting re-check path;
  migration NOT needed (payload is JSONB); backfill is impossible for past events —
  record that honestly.
- **Dependencies:** None (code + test only; merges need founder approval per D-07).
- **Files affected:** `apps/api/src/ap_invoice/services/exceptions.py`,
  `apps/api/src/ap_invoice/services/erp_posting.py`,
  `tests/integration/test_decision_guards.py` (assert payload fields),
  `DATABASE.md` §4 (payload contract).
- **Test requirements:** Integration test asserting the payload carries total/currency/
  limit for approve and reject; `verify_chain` still passes.
- **Evidence location:** Master report §6 (uncertainties), §13.
- **Estimated effort:** S. **Completion status:** Implemented (events exist);
  payload completeness not verified/complete. **Founder decision:** None (merge
  approval only, D-07).

## B-09 — Coverage measured but no gate set; web include dilutes the number
- **Feature/requirement:** Coverage must be a enforced floor, not a one-off measurement,
  so new code cannot silently drop below the measured baseline.
- **Severity:** P3. **Business consequence:** coverage decays unnoticed; the 89%/80.7%
  figures become stale marketing within a few merges.
- **Current status:** Measured once (2026-11-18): API **89%** statements (2,965 stmts,
  260 missed, 890 branches, 128 partial); web **80.7%** stmts / 72.9% branches /
  65.3% functions. No gate exists (`fail_under` absent — verified by grep; no coverage
  config in `ci.yml`). Web include pattern covers e2e helpers/configs/layouts that unit
  tests never import, diluting the total; `vitest.config.ts:8` include is only
  `__tests__/**/*.test.tsx` (the coverage include is the separate un-narrowed setting
  noted in the master report). Lowest real module: `integrations/erp` 61%.
- **Required implementation:** See C-09 (gate decision + implementation). This B item
  is the *evidence* half: re-measure coverage on `main` @ `23d622d` (the 89%/80.7%
  numbers predate RC-2/RC-3) before setting any floor.
- **Dependencies:** C-09 (founder sets the floor policy).
- **Files affected:** None for re-measurement. **Test requirements:** Fresh coverage run
  on `main`; record per-module table.
- **Evidence location:** Master report §14; ledger Phase 3; `docs/testing/
  COVERAGE-2026-11-18.md` (branch `fix/ci-coverage`, merged via RC-3 — verify the file
  landed on `main` when re-measuring).
- **Estimated effort:** S (re-measure). **Completion status:** Measured once (stale);
  no gate. **Founder decision:** Coverage-floor policy (C-09).

## B-10 — Netlify credit balance needs a post-RC-3 re-check
- **Feature/requirement:** The Netlify Free balance (300 credits/period) must be known
  accurately before the next publish decision (each production publish costs a flat 15).
- **Severity:** P3. **Business consequence:** publishing blind risks hitting the cap
  mid-release with no rollback publish available.
- **Current status:** RC-3 publish `6b01eda00da4112d6b93b5c8` @ `23d622d`; the 15-credit
  deduction **posted late** — verified 00:42 PKT 2026-11-22: 7 production deploys /
  105 credits, 107.2 consumed, **192.8/300 remaining** (0.1 vs the expected 192.9 is
  compute-usage drift 1.3→1.4). Balance is healthy; the gap is only that billing
  lags the publish by ~15–30 min, so a same-night second publish decision must not
  trust a just-read balance.
- **Required implementation:** None. Process note: re-read the balance before any
  publish decision and treat a <30-min-old reading as provisional.
- **Dependencies:** None. **Files affected:** `docs/operations/RELEASE_CHECKLIST.md`
  (one-line note, optional).
- **Test requirements:** None.
- **Evidence location:** MEMORY.md (RC-3 release record); RC-3 package §10 limitations (a).
- **Estimated effort:** 0. **Completion status:** Verified 00:42 PKT 2026-11-22;
  lag documented. **Founder decision:** None.

## B-11 — CORS live value not re-read after RC-3
- **Feature/requirement:** The hosted API's CORS allow-list must be exactly the
  production frontend origin(s) — no wildcard, no stale preview origin.
- **Severity:** P2. **Business consequence:** an over-permissive CORS setting would let
  any site call the API with the user's credentials.
- **Current status:** The Render CORS setting was verified as production-only in an
  earlier check; the live value was **not re-read** in this execution or in RC-3
  (master report §13: "the live value was not re-read here"). No evidence of a problem;
  no evidence of correctness either.
- **Required implementation:** None in code. Verification only: read-only read of the
  Render CORS setting + one cross-origin probe from a non-allowed origin expecting rejection.
- **Dependencies:** Founder authorization for the hosted read (Render dashboard).
- **Files affected:** None unless the value is wrong.
- **Test requirements:** Recorded read-back + probe result.
- **Evidence location:** Master report §13.
- **Estimated effort:** XS. **Completion status:** Not re-verified. **Founder decision:**
  Authorize the hosted CORS read-back (can ride with B-01/B-03 in one hosted check).

---

# Class C — Missing and executable locally (implement now, by another workstream)

## C-01 — Merge the OCR improvement branch (PR #8) + re-verify after merge — HIGHEST PRIORITY
- **Feature/requirement:** Overbilling recall ≥ 0.95 gate: the three extraction fixes
  (orphan tax% row join + 4-part row parsing; text-layer fallback chain
  pdfplumber → PyMuPDF → OCR; OCR 180° retry + header recognition by column labels)
  must be on `main` and re-proven there.
- **Severity:** P1. **Business consequence:** `main` still ships the 0.5833-recall
  extractor — 5 of 12 overbilled synthetic invoices slip past the matcher into
  "clean" (false auto-approval is still 0.0, so they go to review rather than being
  paid, but the review burden and miss rate are the product's core quality claim).
  Hosted OCR stays disabled regardless (E-05); this item is the *code* half.
- **Current status:** Implemented on branch `ocr/eval-improvements` @ `ef86cbf`
  (PR #8, draft, open since 2026-11-18), **not on `main`** — verified: `main`'s
  `ocr.py`/`_parse.py` contain zero `rotate_180`/`_ORPHAN` matches; diff
  `main...origin/ocr/eval-improvements` is 10 files, +1,120/−34. Locally verified on
  the branch: recall 1.0 (12/12) RapidOCR, false auto-approval 0.0, line accuracy
  0.9709; Tesseract validated as an alternative (recall 1.0, lines 206/206, lighter/faster).
- **Required implementation:** Merge PR #8 (merge commit, founder approval D-07).
  Known merge conflict with the reliability code already on `main`: `ocr.py` 2 hunks
  (timeout constant vs `_ORPHAN_TAX`; timeout wrapper vs `rotate_180` argument) —
  mechanical keep-both, no semantic conflict (probed 2026-11-19 from `release/rc-1`).
  Then **re-run the full eval on the merged tree** (the branch numbers do not transfer
  automatically) + full API suite + E2E smoke.
- **Dependencies:** D-07 (founder merge approval naming the exact head after any
  rebase); E2E/pytest capacity (serialized test DB).
- **Files affected:** `apps/api/src/ap_invoice/extraction/{ocr,_parse,pdf}.py`,
  `apps/api/tests/unit/test_extraction_{ocr,pdf}.py`, `test_eval_runner.py`,
  `eval/runner.py`, `docs/evaluation/{METHODOLOGY,BASELINE,FINAL}.md`.
- **Test requirements:** RW realistic set re-run on merged tree (recall ≥ 0.95, FAA 0.0);
  V1 text-layer set still perfect; touched unit tests 43 passed / 1 skipped (paddleocr).
- **Evidence location:** Master report §11; ledger Phase 4; PR #8.
- **Estimated effort:** S (merge + re-verify; the code already exists).
  **Completion status:** Implemented on branch; **not merged, not re-verified on `main`**.
  **Founder decision:** Merge approval for PR #8 naming the exact head.

## C-02 — Merge the documentation overhaul (PR #6) — HIGHEST PRIORITY
- **Feature/requirement:** README, ARCHITECTURE, API.md, DATABASE.md, SETUP.md,
  TESTING.md, PLAN.md and ADRs 001–004 must describe the product as shipped
  (Netlify not Vercel, RapidOCR, live limits, F1/F2/F3 truth, no invented routes/codes).
- **Severity:** P2. **Business consequence:** operators, the founder, and any future
  engineer work from docs that are wrong in material ways — wrong host, wrong OCR,
  wrong rate limits, invented error codes, stale hosting/claims. The live product's
  own docs mislead its operators (risk R15).
- **Current status:** Implemented on branch `docs/overhaul` @ `c17cd02` (PR #6, draft,
  open), **not on `main`** — verified by grep on `main` @ `23d622d`: README still says
  Vercel + PaddleOCR fallback; ARCHITECTURE still Vercel/PaddleOCR throughout;
  `render.yaml` still names `ap-invoice-api` and says the frontend runs on Vercel.
  Diff is 14 files, +629/−291. Secret scan clean; no tests needed (docs-only).
- **Required implementation:** Merge PR #6 (merge commit with `[skip netlify]` in the
  message; docs-only, no publish). Before merging, refresh the two numbers most likely
  stale since 2026-11-18: Netlify credits (now 192.8/300, not 223.6) and `main` head
  references (`f2ced52` → `23d622d`).
- **Dependencies:** D-07 (merge approval). **Files affected:** the 14 files in the diff.
- **Test requirements:** None (docs); verify `[skip netlify]` behavior — it does NOT
  suppress deploy previews for code changes, but this branch has none.
- **Evidence location:** Master report §17; ledger Phase 11; PR #6.
- **Estimated effort:** XS (merge + 2 number refreshes). **Completion status:**
  Implemented on branch; not merged. **Founder decision:** Merge approval for PR #6.

## C-03 — Merge the remaining docs-only branches (PRs #3, #7, #9, #10, #11, #14)
- **Feature/requirement:** The assessment record (#3), commercial kit (#7), backup
  spec + 20 checks + 16-gap register (#9), ops/monitoring review + 9 fixes (#10),
  ERP design + contract test plan (#11), and this master report itself (#14) must be
  on `main` so the repo — not just scattered branches — is the source of truth.
- **Severity:** P2 (docs) / P1 for #9 (the backup spec is the precondition paperwork
  for D-02). **Business consequence:** the recovery spec, the ERP design, and the
  commercial kit exist only on branches an operator will not find; the next release
  re-derives decisions already made.
- **Current status:** All implemented on their branches, all draft PRs open, none merged.
  PR #7's questionnaire predates the CI pip-audit job — update its "no dependency
  scanning in CI" answer when merging. PR #11's contract test plan is now partly
  implemented (11 tests live on `main` via the reliability branch) — annotate, don't
  re-do. `docs/validation/` remains the single home for validation (per the Phase A
  reconciliation); only the FEEDBACK_TEMPLATE is genuinely new.
- **Required implementation:** Merge each PR (merge commits, `[skip netlify]`); apply the
  two annotations above; verify no branch touches app code (docs-only).
- **Dependencies:** D-07 (merge approval per PR or as a batch, founder's choice).
- **Files affected:** `docs/{project-assessment,commercial,recovery,operations,erp,project}/`
  (new files only, no existing file touched except #10's 9 small doc fixes).
- **Test requirements:** None (docs); secret-scan patterns over new files.
- **Evidence location:** Master report §16, §18, §19, §21; ledger Phases 6, 8, 9, 12.
- **Estimated effort:** XS per PR. **Completion status:** Implemented on branches;
  not merged. **Founder decision:** Merge approvals.

## C-04 — Merge the session-expiry regression tests (`chore/session-expiry-test`)
- **Feature/requirement:** The 5 expired-session regression tests must be on `main` so
  the B-01 hosted verification has a repeatable, committable form.
- **Severity:** P2. **Business consequence:** without the tests, the hosted expiry check
  is a one-off manual probe that cannot be re-run at the next release.
- **Current status:** Implemented on branch `chore/session-expiry-test` @ `7d046d2`
  (6 files, +265/−3; `e2e/session-expiry.spec.ts` 111 lines + follow-up findings docs),
  local only, no PR. Per `REMAINING_GATES.md`: merge into the next justified release,
  merge commit not squash. Deferred by decision, not blocking.
- **Required implementation:** Open a draft PR, run CI on it, merge with a merge commit
  into the next justified release (do not squash).
- **Dependencies:** D-07 (merge approval, batched with the next release).
- **Files affected:** `apps/web/e2e/session-expiry.spec.ts`, `docs/ui-redesign/*`.
- **Test requirements:** The 5 specs pass locally (stub mode) + CI smoke unaffected.
- **Evidence location:** `REMAINING_GATES.md` ("What is NOT a gate"); `git log`
  `origin/chore/session-expiry-test`.
- **Estimated effort:** XS. **Completion status:** Implemented on branch; not merged.
  **Founder decision:** Merge approval with the next release.

## C-05 — Settings tolerance range validation (R13)
- **Feature/requirement:** Matching tolerances set by an admin must be range-validated
  server-side (price/qty/amount tolerances sane; confidence threshold 0–1 already is).
- **Severity:** P2. **Business consequence:** an admin (or a bad request) can set a
  negative or absurd tolerance (e.g. price tolerance −50% or 10,000%), silently
  changing what counts as "matched" for every invoice in the tenant — a
  correctness hole in the matching contract.
- **Current status:** Missing on `main` — verified by read of
  `api/readonly.py:140–175`: only `confidence_threshold` is range-checked
  (`0 <= x <= 1`); `price_tolerance_pct`, `qty_tolerance_pct`, `amount_tolerance`
  are accepted as any Decimal and stored.
- **Required implementation:** Validate ranges in the settings-update endpoint
  (e.g. tolerances ≥ 0 with documented maxima; reject negatives with
  `VALIDATION_ERROR`); unit + integration tests (negative, zero, huge, valid).
  Document the accepted ranges in API.md/DATABASE.md.
- **Dependencies:** None. **Files affected:** `apps/api/src/ap_invoice/api/readonly.py`,
  `apps/api/tests/integration/test_security.py` (or a settings test file), `API.md`.
- **Test requirements:** TDD red → green; full API suite re-run (serialized test DB).
- **Evidence location:** Master report §7 ("settings tolerances lack range validation"),
  §19 R13; `readonly.py:140–175` on `main`.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:**
  None (merge approval only, D-07). Note: the *values* of the maxima are an engineering
  choice; if the founder wants specific bounds, that is a D-03-adjacent policy call.

## C-06 — Audit logging for downloads, exports, and failed logins (R14)
- **Feature/requirement:** Every download, CSV export, and failed login attempt must
  write an audit event, like every other state-changing or security-relevant action.
- **Severity:** P2. **Business consequence:** invoice data can leave the system (CSV
  export, file download) with no trace of who took it; failed-login patterns (possible
  credential stuffing) are invisible in the audit trail — the trail is incomplete
  exactly where an investigation would start.
- **Current status:** Missing on `main` — verified: `write_audit` call sites are only
  in `services/{erp_posting,exceptions,invoices,readonly}.py` (12 sites); no audit call
  in the download/export paths or the login-failure path (`api/auth.py`).
  Rate limiting already counts failed logins (A-13) but does not log them as audit events.
- **Required implementation:** Add audit events: `invoice_downloaded` (invoice id,
  actor, no file content), `invoices_exported` (row count, actor, filters),
  `login_failed` (email hash or actor id if known, IP — never the password or full
  email in plaintext beyond existing practice); keep the events out of the hash-chain
  fork risk by using `write_audit` (advisory lock) consistently.
- **Dependencies:** None. **Files affected:** `apps/api/src/ap_invoice/api/invoices.py`,
  `api/auth.py`, `services/audit_log.py` (if a new event type is needed),
  `tests/integration/test_security.py` / new audit test file.
- **Test requirements:** Integration tests asserting one event per action and chain
  integrity after concurrent downloads; no PII in payloads (assert no document text).
- **Evidence location:** Master report §7, §19 R14.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:**
  None (merge approval only).

## C-07 — Failed-post recording + adapter timeout/retry design
- **Feature/requirement:** A failed ERP post must be recorded (`invoice_post_failed`
  audit event), the adapter must have timeouts, and retries must be bounded and
  reconcile-first — so a failed post is visible, diagnosable, and safely retryable
  instead of silently failed-until-a-human-notices.
- **Severity:** P2. **Business consequence:** today a failed post stays failed until a
  human retries it, with no failure event in the trail; there is no retry loop, no
  adapter timeout, and no `get_draft_status` reconciliation call — the contract test
  plan's §3–§5 items are explicitly "not implementable against the current code".
- **Current status:** Missing on `main` — verified: no `invoice_post_failed` string
  anywhere in `apps/api/src/`; no `retry`/`circuit` in `integrations/erp.py` or
  `services/erp_posting.py`; the mock makes no network call so it cannot time out.
  The design exists on paper (`docs/erp/INTEGRATION_DESIGN.md` §§3–4, branch PR #11):
  reconcile-before-retry, provider idempotency as a disqualifier.
- **Required implementation:** (1) Founder design decision on retry policy (P2-2 in the
  master report — bounded retries vs human-only retry). (2) Implement: failure event,
  adapter timeout config, `get_draft_status` interface method, bounded retry with
  same-key resend, reconciliation path. (3) Contract tests for the plan's §3–§5.
- **Dependencies:** Founder design decision (retry policy) — prepare the design + tests
  against the mock first; the real-provider behavior needs E-04.
- **Files affected:** `apps/api/src/ap_invoice/integrations/erp.py`,
  `services/erp_posting.py`, `tests/integration/test_erp_posting.py`, `docs/erp/`.
- **Test requirements:** Failed-post event test; timeout test (mock adapter with
  injected latency); retry-bound test (no infinite loop); reconcile-first test.
- **Evidence location:** Master report §12 ("Not implementable against the current
  code"), §24 P2-2; ledger Phase 6.
- **Estimated effort:** M (design + implement + tests). **Completion status:** Not
  implemented; design exists on branch. **Founder decision:** Retry policy (bounded
  auto-retry vs human-only retry).

## C-08 — 422 validation responses echo submitted values
- **Feature/requirement:** Error responses must not echo untrusted submitted values
  back to the caller (information disclosure / reflected-content risk).
- **Severity:** P3. **Business consequence:** low — submitted values are the caller's
  own input in most paths — but echoing them in errors can leak data across
  tenant/context boundaries in edge cases and is flagged in the Phase A findings.
- **Current status:** Present on `main` — verified: `main.py:121` notes the 422 detail
  "keeps FastAPI's" default shape (a list echoing submitted values). No sanitization
  layer exists.
- **Required implementation:** Custom validation-error handler that returns field names
  + generic messages without echoing values (or redacts values); tests asserting no
  submitted value appears in 422 bodies for representative payloads.
- **Dependencies:** None. **Files affected:** `apps/api/src/ap_invoice/main.py`,
  `apps/api/tests/integration/test_security.py` (or unit test file), `API.md` (error format).
- **Test requirements:** Tests with distinctive sentinel values in the payload,
  asserting the sentinel is absent from the 422 response.
- **Evidence location:** Master report §7 ("422 responses echo submitted values");
  `main.py:121` on `main`.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:** None.

## C-09 — Coverage gate + per-module floors + narrowed web include
- **Feature/requirement:** A coverage floor enforced in CI (API + web) with per-module
  floors for `exceptions.py`, `invoices.py`, `audit_log.py`, `integrations/erp.py`,
  and a narrowed web coverage include (app/lib/components only) so e2e helpers and
  configs stop diluting the total.
- **Severity:** P3. **Business consequence:** without a gate the measured 89%/80.7%
  decays silently; without the narrowed include the web number understates real app
  coverage and the gate misfires.
- **Current status:** Missing — verified: no `fail_under`/`fail-under` in repo config
  (only the coverage package's own source matched the grep); `make lint` runs
  `ruff check` + `mypy` only, not `ruff format --check`; B-09 re-measurement on `main`
  is the prerequisite (the 2026-11-18 numbers predate RC-2/RC-3).
- **Required implementation:** (1) Re-measure coverage on `main` @ `23d622d`. (2) Founder
  sets the floor policy (P1-6). (3) Implement: `fail_under` in coverage config +
  CI step that fails below the floor; narrow the web include; record the baseline in
  `docs/testing/COVERAGE-*.md`.
- **Dependencies:** B-09 (fresh measurement); founder floor policy.
- **Files affected:** `apps/api/pyproject.toml` (or `.coveragerc`), `apps/web/vitest.config.ts`,
  `.github/workflows/ci.yml`, `docs/testing/`.
- **Test requirements:** CI run proving the gate fails below the floor (temporary
  threshold test) and passes at it.
- **Evidence location:** Master report §14, §24 P1-6/P1-7; ledger Phase 3.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:**
  Coverage-floor policy (which numbers, per-module or global).

## C-10 — Ruff format drift cleanup (26 files)
- **Feature/requirement:** The codebase must pass `ruff format --check` so formatting
  is enforced rather than drifting.
- **Severity:** P3 (hygiene). **Business consequence:** none functional — but every
  future diff carries formatting noise, and `make lint` cannot honestly claim to
  enforce style while 26 files (24 pre-existing drift on `main`) fail the check.
- **Current status:** Missing — `make lint` never runs the formatter; under ruff 0.17.5,
  26 files "would be reformatted". Deliberately not done inside any feature PR (kept
  out of the PR #4/CI branches to keep diffs clean).
- **Required implementation:** One formatting-only commit (`ruff format` on the 26
  files, no logic changes), then add `ruff format --check` to `make lint` and the CI
  API job; verify the full API suite still passes (format-only, but verify anyway).
- **Dependencies:** None. **Files affected:** the 26 drift files + `Makefile` +
  `.github/workflows/ci.yml`.
- **Test requirements:** Full API suite green after the format commit (no behavior change).
- **Evidence location:** Master report §14; ledger Phase 1 (ruff format note), Phase 1b.
- **Estimated effort:** XS. **Completion status:** Not implemented. **Founder decision:** None.

## C-11 — OCR eval residuals (engine in reports, more fields, duplicate recall, PO recall)
- **Feature/requirement:** (a) Record the OCR engine in eval reports. (b) Score subtotal /
  currency / PO as fields. (c) Measure duplicate recall on the RW set. (d) Tesseract PSM
  tuning. (e) Lift PRICE_ABOVE_PO recall from 0.5 (PO misread as `P0-…` fails safe to
  review, not to approval — a quality gap, not a safety hole).
- **Severity:** P2 (quality). **Business consequence:** the 1.0 overbilling-recall headline
  hides a 0.5 PRICE_ABOVE_PO recall and unmeasured duplicate recall — the matcher is
  only as good as the fields feeding it, and the eval cannot yet prove the weak spots
  are covered.
- **Current status:** Open residuals on the OCR branch (PR #8), recorded in master
  report §11 and ledger Phase 4. Not started on `main` (the branch itself is unmerged).
  6/206 lines still wrong (SKU truncation `LAP-14` → `LAP-1`); clean-wrongly-flagged
  0.3462 (review burden, not a safety issue).
- **Required implementation:** Implement (a)–(d) in `eval/runner.py` + report schema;
  investigate (e) — likely a PO-reference normalization guard (explicitly NOT
  normalizing `P0-` → `PO-` without evidence; the earlier experiment (c) declined it
  because it would invent a PO reference). Re-run the RW set and record deltas.
- **Dependencies:** C-01 (merge the OCR branch first; these residuals build on it).
- **Files affected:** `eval/runner.py`, `eval/reports/*`, `docs/evaluation/FINAL.md`,
  possibly `extraction/_parse.py` for (e).
- **Test requirements:** Eval re-runs (RW + V1) with the new fields scored; no fixture
  changes (empty diff under `eval/datasets/` must hold).
- **Evidence location:** Master report §11 (residuals), §24 P2-5.
- **Estimated effort:** S–M. **Completion status:** Not implemented. **Founder decision:** None.

## C-12 — Stale deploy/ops docs on `main` (`render.yaml`, release checklist, ops review gaps)
- **Feature/requirement:** Deploy and operations docs must name the real services and
  the real release order (Render API first, then Netlify; API-first order stated).
- **Severity:** P2. **Business consequence:** an operator following `render.yaml` would
  create a service named `ap-invoice-api` (the failed old service's name — see D-13)
  and believe the frontend runs on Vercel; the release checklist never states the
  API-first order, so a future release can publish the frontend against a stale backend.
- **Current status:** Stale on `main` — verified: `render.yaml` header says "The web
  frontend runs on Vercel, not here" and names `ap-invoice-api`; ops-review gap G-1
  (RELEASE_CHECKLIST §6 never states the API-first order) and G-2 (stale monitoring
  note in the release-sequence doc) are recorded but unfixed on `main`. Partly fixed
  on branches (`docs/overhaul` C-02, `docs/ops-review` C-03).
- **Required implementation:** Fix `render.yaml` (service name, hosting note, region/
  plan accuracy) + RELEASE_CHECKLIST §6 (API-first order) + release-sequence monitoring
  note; keep the "this file creates NOTHING on its own" warning.
- **Dependencies:** C-02/C-03 (coordinate so the fixes don't conflict with the
  overhaul/ops-review merges — do this *in* those merges if possible).
- **Files affected:** `render.yaml`, `docs/operations/RELEASE_CHECKLIST.md`,
  `docs/security/release-sequence-2026-11-18.md` (or its successor).
- **Test requirements:** None (docs); YAML re-parse after editing `render.yaml`.
- **Evidence location:** Master report §17; ledger Phase 9 (gaps G-1/G-2);
  `render.yaml` on `main`.
- **Estimated effort:** XS. **Completion status:** Not implemented on `main`.
  **Founder decision:** None.

## C-13 — Remaining stale product docs (PRD, DESIGN, RULES, PROGRESS, PLAN.md)
- **Feature/requirement:** PRD.md, DESIGN.md, RULES.md, repo MEMORY.md, docs/PROGRESS.md
  and PLAN.md "Next steps" item 1 must stop carrying settled/false claims.
- **Severity:** P3. **Business consequence:** the product's own requirements doc still
  asks "Where to host the FastAPI/OCR service (Vercel Python functions may not fit
  PaddleOCR)?" with a 2026-11-29 date (PRD.md:111–118) — answered months ago in
  practice; PLAN.md item 1 still references the settled backup decision.
- **Current status:** Stale on `main` — out of the overhaul brief's scope, recorded in
  master report §17. Verified by grep: PRD.md still references Vercel/PaddleOCR/Ollama.
- **Required implementation:** Focused corrections pass (not a rewrite): update the
  hosting/OCR answers in PRD/DESIGN, correct RULES §10 if it references removed
  behavior, close PLAN.md item 1, refresh PROGRESS.md status. Do not invent new
  requirements.
- **Dependencies:** C-02 (coordinate with the overhaul merge to avoid edit conflicts).
- **Files affected:** `PRD.md`, `DESIGN.md`, `RULES.md`, `MEMORY.md`, `docs/PROGRESS.md`,
  `PLAN.md`.
- **Test requirements:** None (docs).
- **Evidence location:** Master report §17 ("Still stale, out of scope"), §24 P2-6.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:** None.

## C-14 — Explainer "human checkpoint" is auto-confirmed immediately
- **Feature/requirement:** The LangGraph human checkpoint must either genuinely pause
  for a human or be honestly documented as auto-confirmed; the architecture must not
  imply a human reviews every explanation before it is shown.
- **Severity:** P3 (low risk — explanations don't decide money). **Business consequence:**
  the "human-in-the-loop" claim overstates the control: `services/invoices.py:290`
  calls `confirm_explanation(exception_id, True)` immediately after `explain_exception`,
  so the `interrupt()` in `human_review` is resumed with approval in the same call.
  A wrong or misleading explanation reaches the approver with no human gate — the
  approver is the gate, but the design doc implies otherwise.
- **Current status:** Present on `main` — verified by read (`invoices.py:275–300`,
  `agent/explainer.py:395–425`). The code comment is honest ("Confirming the
  *explanation draft* is not an invoice approval"); the architecture-level claim is
  the gap. Deliberately not in the master execution's scope (Phase A finding).
- **Required implementation:** Founder design choice (two honest options): (a) keep
  auto-confirm and correct the architecture doc to say explanations are template/LLM
  drafts reviewed implicitly by the approver at decision time; or (b) build a real
  explanation-review step (draft → human approves/rejects → shown). Option (a) is
  XS; (b) is M and changes the exception workflow.
- **Dependencies:** Founder design choice (a) vs (b).
- **Files affected:** `ARCHITECTURE.md` (§11/§7) for (a); `services/invoices.py`,
  `agent/explainer.py`, exception UI for (b).
- **Test requirements:** For (a): none beyond doc accuracy. For (b): integration tests
  for the pending-explanation state + timeout behavior.
- **Evidence location:** Master report §8 ("The explainer's LangGraph 'human checkpoint'
  is still auto-confirmed immediately"); `invoices.py:290` on `main`.
- **Estimated effort:** XS for (a); M for (b). **Completion status:** Auto-confirm
  present; honest documentation incomplete. **Founder decision:** Choose (a) or (b).

## C-15 — Upload size check happens after the full file is buffered
- **Feature/requirement:** An oversize upload must be rejected before its bytes are
  fully read into memory (defense against memory-exhaustion via large uploads).
- **Severity:** P3. **Business consequence:** bounded but real — the route reads the
  entire file (`api/invoices.py:83` `content = file.file.read()`) and only then does
  the service check `len(content) > MAX_UPLOAD_BYTES` (10 MB, `services/invoices.py:566`).
  A flood of 10 MB uploads can still consume worker memory; the check is correct but late.
- **Current status:** Present on `main` — verified by read. The 10 MB cap itself works
  (E2E oversize test passes); the *ordering* is the gap. Rate limiting (10/min/user)
  bounds the abuse window.
- **Required implementation:** Pre-check `Content-Length` (when present) in the route
  before reading, and/or stream with a capped reader that aborts past 10 MB + a small
  tolerance; keep the service-side check as defense in depth. Tests: oversize rejected
  with bounded memory (assert via Content-Length path) + existing oversize test still passes.
- **Dependencies:** None. **Files affected:** `apps/api/src/ap_invoice/api/invoices.py`,
  `services/invoices.py`, tests.
- **Test requirements:** Unit/integration test for the pre-check path; oversize E2E
  unaffected.
- **Evidence location:** Master report §13 ("Uploads are buffered before the size check
  (F4 finding, not fixed)"); `api/invoices.py:83`, `services/invoices.py:566` on `main`.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:** None.

## C-16 — Audit-payload completeness (decision-time total/currency) — implementation half
- **Feature/requirement:** See B-08. This entry is the *implementation* half (B-08 is
  the evidence half); listed here so the build work is not lost.
- **Severity:** P2. **Business consequence:** as B-08.
- **Current status:** Not implemented (payloads lack total/currency).
- **Required implementation:** As B-08. **Dependencies:** None.
  **Files affected:** `services/exceptions.py`, `services/erp_posting.py`,
  `tests/integration/test_decision_guards.py`, `DATABASE.md` §4.
- **Test requirements:** As B-08. **Evidence location:** Master report §6.
- **Estimated effort:** S. **Completion status:** Not implemented. **Founder decision:** None.

## C-17 — `docker-smoke` trigger extension (web-only releases)
- **Feature/requirement:** See B-07. Extend the trigger so a web-only release still
  produces Docker-startup evidence (or an explicit image-identity check job).
- **Severity:** P2. **Business consequence:** as B-07.
- **Current status:** Not implemented; trigger is `paths: apps/api/**` only.
- **Required implementation:** Either (a) run `docker-smoke` on every push to `main`
  regardless of paths (cost: ~2 min/run, well within the Actions allowance), or
  (b) add a lightweight job that asserts the `apps/api` tree hash equals the last
  docker-smoke-proven tree. Option (a) is simpler and stronger; record the choice in
  the release package template.
- **Dependencies:** None. **Files affected:** `.github/workflows/docker-smoke.yml`,
  release-package template.
- **Test requirements:** A web-only test push/merge proving the job runs (or a
  `workflow_dispatch` dry run) + CI green.
- **Evidence location:** RC-3 package §7–§8; M-6.
- **Estimated effort:** XS. **Completion status:** Not implemented. **Founder decision:** None.

---

# Class D — Blocked by founder approval (prepare everything possible without the prohibited action)

## D-01 — Lift the hosted financial-action hold (G-5)
- **Feature/requirement:** Explicit founder lift of the hold on hosted approvals,
  rejections, and mock ERP postings, only after G-1 passes and verification is done.
- **Severity:** P0 (gating). **Business consequence:** until lifted, the two pilot users
  cannot use the hosted demo for real decisions even on synthetic data — the product
  is demonstrably safe but not usable.
- **Current status:** G-1 is DONE (RC-2 released 2026-11-19, RC-3 released 2026-11-22;
  hosted smoke passed with no financial action). **The hold is still in force — NOT
  lifted.** The hold currently rests on the pilot users (it cannot be technically
  enforced without a forbidden production change).
- **Required implementation:** None by agents. Preparation done: release verification
  (§10 RC-3), read-only smoke procedure, rollback targets documented. What remains is
  the founder's explicit lift statement.
- **Dependencies:** None outstanding (G-1 passed). **Files affected:** None.
- **Test requirements:** None. **Evidence location:** `REMAINING_GATES.md` G-5;
  RC-3 package §10.
- **Estimated effort:** 0 (founder decision only). **Completion status:** Blocked.
  **Founder decision:** "Lift the hosted financial-action hold" — explicit, after
  reviewing the RC-3 release outcome.

## D-02 — First hosted backup + restore drill (G-3) — THE BIGGEST SINGLE LEVER
- **Feature/requirement:** First hosted backup executed, RPO/RTO targets set, restore
  drilled and verified on a scratch target. Until this gate is met, real-customer
  readiness for real financial data is effectively **0**, whatever the 62% says.
- **Severity:** P0 (binary gate). **Business consequence:** with no backup at all, RPO
  today is everything since seeding (unbounded) and RTO is undefined. One Supabase
  incident, one bad migration, one deletion destroys the pilot's financial record
  with no recovery path. No real customer can be onboarded.
- **Current status:** NOT IMPLEMENTED / NOT VERIFIED. Engineering preparation is complete
  and merged-ready on branch `docs/backup-readiness` (PR #9): `RECOVERY_SPEC.md`
  (9 components, 12-step recovery order, backup-set definition, 5 doc contradictions
  C-1..C-5), `RESTORE_VERIFICATION.md` (20 checks A-1..G-2), `GAP_REGISTER.md`
  (16 gaps G-01..G-16). RPO/RTO are **provisional** (RPO 24 h, RTO 48 h, set
  2026-11-19) — the founder sets the real targets. No backup, export, restore, drill,
  or scratch project has been executed (founder deferral 2026-11-16, still in force).
- **Required implementation (preparation, no prohibited action):** Already prepared
  (PR #9). Remaining preparation: none — the next step *is* the founder-authorized
  execution. Do NOT execute a backup/export/restore/drill/scratch-project without
  authorization; do NOT follow the stale "reset the database password first" line in
  `docs/first-backup-guide-2026-11-16.md` (would break the live API's DATABASE_URL).
- **Dependencies:** D-16 (scratch target needs a free Supabase slot — none exists — or
  Pro $25/mo); D-05-adjacent (retention rule is part of pilot terms); C-03 (merge PR #9
  so the spec is on `main` before execution).
- **Files affected:** None until authorized (execution is a hosted action, not a code change).
- **Test requirements:** The 20 restore-verification checks (on the scratch target only);
  first real drill replaces the provisional RTO with a measured time.
- **Evidence location:** Master report §16; `REMAINING_GATES.md` G-3; PR #9 gap register.
- **Estimated effort:** Execution ~0.5–1 day of founder + agent time once authorized
  (plus provisioning wait); preparation 0 (done). **Completion status:** Blocked.
  **Founder decision:** (1) Authorize the first backup + restore drill; (2) set RPO/RTO
  targets (or confirm the provisional 24 h / 48 h); (3) authorize the scratch target
  (see D-16).

## D-03 — Currency policy + credit-note / zero-negative workflow (C-1, C-2)
- **Feature/requirement:** Formal policy — which currencies are supported, who converts,
  at what rate/source, who approves — and a separately specified workflow for
  zero/negative totals (credit notes, adjustments, zero-value documents).
- **Severity:** P0 for real-data use. **Business consequence:** today every non-PKR
  invoice and every zero/negative invoice fails closed for approval *including admin*
  (correct fail-closed, but no path forward): INV-2026-207 (USD 342,694.42) can never
  be decided, and the legitimate hosted credit note CN-2026-001 (PKR −201,231.30) has
  no approval path if one is ever needed. A paying customer with USD suppliers or
  credit notes cannot use the product.
- **Current status:** Fail-closed guards implemented (A-01); policy and workflow do not
  exist. No exchange rate is invented anywhere (correct). Founder policy decisions
  2026-11-18 16:48 PKT govern the interim: admin is escalation/review for foreign
  currency but cannot finalize approval; zero/negative totals fail closed for all roles.
- **Required implementation (preparation):** Draft the policy options paper (currencies
  in scope, rate source + timestamp rule, who performs conversion, approval path per
  currency) and the credit-note workflow sketch (states, who approves, how it posts)
  for the founder to choose from — without implementing either.
- **Dependencies:** E-01 (customer evidence: which currencies customers actually use).
- **Files affected:** New docs under `docs/commercial/` or `docs/financial/` (draft only).
- **Test requirements:** None until a policy is chosen; then decision-guard tests
  mirroring the 20 F1 tests for the new paths.
- **Evidence location:** Master report §4, §24 P2-1; `REMAINING_GATES.md` C-1, C-2.
- **Estimated effort:** S (options paper). **Completion status:** Blocked.
  **Founder decision:** Currency policy + credit-note workflow specification.

## D-04 — Price (C-3)
- **Feature/requirement:** A set price for the paid pilot / first paying customer.
- **Severity:** P1 (blocks the first paying customer by definition). **Business
  consequence:** no price → no paid pilot, no revenue, no "first paying customer" —
  the 55% path-to-first-customer figure cannot move. The ROI template's return is
  "not calculable" until a price exists.
- **Current status:** No price exists anywhere. Pricing *discovery* framework is ready
  on branch `docs/commercial-readiness` (PR #7): questions only, "never name a price
  first". The Paddle sandbox price map (Student $25, Starter $50, Team $120, Business
  $200, Enterprise $500/mo) and the founder-ruled $49 flat "Solo" plan (Option A,
  2026-10-24) exist as *platform* pricing context, not as PayableFix pricing.
  Economics work (Agent F, Cycle 5) shows the product loses money at every interview
  test point including PKR 10,000 — no price is approved.
- **Required implementation (preparation):** None further — the discovery framework is
  done. Do not invent a price.
- **Dependencies:** E-01 (willingness-to-pay evidence from interviews).
- **Files affected:** None until decided. **Test requirements:** None.
- **Evidence location:** Master report §18, §24 P3-2; `REMAINING_GATES.md` C-3.
- **Estimated effort:** 0 (founder decision only). **Completion status:** Blocked.
  **Founder decision:** Set the price.

## D-05 — Pilot terms: DPA / privacy / retention / deletion (C-4)
- **Feature/requirement:** Data-processing agreement, privacy terms, retention rule,
  and deletion terms for the first real pilot, plus a pilot agreement.
- **Severity:** P0 for real-data use. **Business consequence:** without a DPA and a
  retention/deletion rule, no company can legally hand over real invoices — the pilot
  cannot start regardless of software readiness. Retention is also open for the
  backup story (D-02) and for account deletion (CaseThread D-002 analogue — no,
  PayableFix-specific: no account-deletion flow is specified here either).
- **Current status:** None exist. The procurement/security questionnaire (33 Qs, PR #7)
  answers honestly NO / NOT VERIFIED throughout (no DPA, no SLA, no hosted backup,
  no restore verification, no pen test). Onboarding checklist Part A is all Blocked
  or Founder decision.
- **Required implementation (preparation):** Draft the terms skeleton (data categories,
  retention options, deletion procedure, sub-processors: Supabase/Render/Netlify free
  tiers) for founder + counsel review. Do not present a draft as agreed terms.
- **Dependencies:** Possibly external legal counsel (third-party, E-class if engaged);
  D-02 (retention interacts with backup retention).
- **Files affected:** New docs under `docs/commercial/` (draft only).
- **Test requirements:** None. **Evidence location:** Master report §18, §24 P3-3;
  `REMAINING_GATES.md` C-4.
- **Estimated effort:** M (draft skeleton). **Completion status:** Blocked.
  **Founder decision:** Approve pilot terms (and whether counsel is engaged).

## D-06 — Final disposition of INV-2026-207
- **Feature/requirement:** A decision on the one live open exception that can never be
  approved under current policy (USD 342,694.42, `CURRENCY_MISMATCH`, open since
  2026-11-15): who decides it, under what policy, and when — or an explicit decision
  to leave it open indefinitely as a known artifact.
- **Severity:** P2. **Business consequence:** an undecided exception sits open on the
  hosted pilot forever; every future audit of "open exceptions" must explain it; if a
  customer ever sees the pilot data, it looks like neglected work.
- **Current status:** Open and undecided, by design (founder decisions 2026-11-18/19:
  live probe declined, G-2 resolved — do not re-ask *the probe*). The *disposition*
  itself has never been decided. The hold (D-01) covers it meanwhile.
- **Required implementation:** None by agents. Preparation: a one-paragraph disposition
  options note (decide under D-03 policy once set; close as won't-fix with a recorded
  reason; leave open as a permanent guard-test artifact).
- **Dependencies:** D-03 (a currency policy would likely decide it).
- **Files affected:** None. **Test requirements:** None.
- **Evidence location:** Master report §6; `REMAINING_GATES.md` G-2.
- **Estimated effort:** 0. **Completion status:** Blocked (undecided).
  **Founder decision:** Disposition of INV-2026-207 (or defer explicitly to D-03).

## D-07 — Merge + deployment approvals for every unmerged branch (M-5)
- **Feature/requirement:** Founder approval naming the exact head for each branch merge
  and each production deploy (Render redeploy, Netlify publish), one decision at a time.
- **Severity:** P1 (gating). **Business consequence:** without it, finished work (OCR
  recall 1.0, docs overhaul, backup spec, commercial kit, ERP design, ops review,
  this report) sits on branches while `main` and production run older code/docs.
- **Current status:** 8 draft PRs open (#3, #6, #7, #8, #9, #10, #11, #14) + 3
  un-PR'd branches (`chore/session-expiry-test`, `docs/validation-kit` stays unmerged
  by decision, `docs/operations-plan`, `feat/professional-ui-redesign`). The merge
  order that worked (RC-2, RC-3) is: security first, then reliability, then web/CI,
  then docs — with mandatory post-merge CI on the exact final `main` commit and a
  tree-equality check before any deploy. `[skip netlify]` belongs in docs-only merge
  messages; release merges must NOT contain it.
- **Required implementation (preparation):** Per-PR release packages in the RC-3
  pattern (candidate head + tree hash + CI run IDs + verification evidence + rollback
  targets) — prepared by the coordinator on request, one PR at a time.
- **Dependencies:** Class C items must be merge-ready (conflicts resolved, e.g. C-01).
- **Files affected:** None until approved. **Test requirements:** Post-merge CI per package.
- **Evidence location:** `REMAINING_GATES.md` M-5; master report §22.
- **Estimated effort:** 0 (founder decisions) + S per release package.
  **Completion status:** Blocked. **Founder decision:** Approve each merge/deploy
  naming the exact commit (never a bundled approval).

## D-08 — Branch protection / blocking required checks (docker-smoke as a required check)
- **Feature/requirement:** Make `docker-smoke` (and CI) a *blocking* required check so
  `main` cannot advance without it.
- **Severity:** P2. **Business consequence:** without it, the Docker gate is mandatory
  by procedure only — a release package that forgets to cite it can still merge.
- **Current status:** Unavailable on a free private repo (GitHub returns 403 for branch
  protection settings). Founder **declined a GitHub upgrade** in the 2026-11-21 release
  approval. The procedural substitute (every release package must cite its run ID or
  image-identity evidence) is in force and worked for RC-2/RC-3.
- **Required implementation (preparation):** None — the decision is made (declined).
  Revisit only if the founder re-opens it (public repo vs Pro upgrade).
- **Dependencies:** A paid GitHub tier or a public repo — both founder decisions with
  cost/visibility consequences.
- **Files affected:** None. **Test requirements:** None.
- **Evidence location:** `REMAINING_GATES.md` M-6; RC-3 package §8.
- **Estimated effort:** 0. **Completion status:** Blocked — decided (declined).
  **Founder decision:** None owed (already declined; do not re-raise unasked).

## D-09 — Password-reset flow + MFA verification (scope decision)
- **Feature/requirement:** A password-reset flow (none exists in code despite an old
  architecture claim) and MFA verification for accounts that touch financial approvals.
- **Severity:** P2. **Business consequence:** a pilot user who forgets a password has
  no self-service recovery (founder must intervene via Supabase dashboard); accounts
  approving payments have only password + session-token protection.
- **Current status:** Absent in code — verified: no `reset_password`/MFA/TOTP code in
  `apps/api/src` or `apps/web/{lib,app}` (grep, 2026-11-22). The old architecture claim
  was removed in the overhaul (PR #6). Supabase Auth *supports* both natively; the
  work is wiring + UI + email templates, not inventing auth.
- **Required implementation (preparation):** A scope note: Supabase-native reset
  (email link) vs custom flow; MFA options (TOTP via Supabase); email-sender
  implications (Supabase free-tier email limits); whether MFA is required for
  approvers/admins or optional. Build only after the scope decision.
- **Dependencies:** D-05 (email/privacy implications are minor); founder scope decision.
- **Files affected (when approved):** `apps/web/app/(app)/` (reset + MFA pages),
  `lib/auth.tsx`, `lib/supabase.ts`, Supabase Auth config (dashboard, founder-only).
- **Test requirements:** E2E reset journey (request → link → new password → login);
  MFA enroll + verify + reject-wrong-code tests.
- **Evidence location:** Master report §7, §19 R11, §24 P2-3.
- **Estimated effort:** M (after scope decision). **Completion status:** Blocked (scope).
  **Founder decision:** Scope: reset flow yes/no, MFA required/optional/for whom.

## D-10 — JWT revocation list or SSR HttpOnly cookies (architecture decision)
- **Feature/requirement:** Either a server-side JWT revocation list (sign-out instantly
  revokes issued tokens) or Supabase SSR with HttpOnly cookies (tokens never readable
  by JS) — the architectural fix for the session-token exposure class.
- **Severity:** P2. **Business consequence:** today an issued access JWT stays valid
  until expiry (Supabase default 1 h) after sign-out, and session cookies are
  JS-readable (F2 interim hardening mitigates with headers + Secure flag, but the
  exposure class remains). A stolen token is usable for up to an hour with no kill switch.
- **Current status:** Documented, not implemented — the limitation is noted in code
  (`lib/auth.tsx` F3 NOTE) and in the master report §5. The interim F2 hardening
  (A-03) is the accepted mitigation. The prompt forbade a broad auth rewrite in the
  master execution; it needs a founder architecture call.
- **Required implementation (preparation):** An architecture options note: revocation
  list (storage, lookup cost per request, cleanup) vs SSR migration (middleware,
  cookie handling, E2E re-verification) vs accept-the-risk with the 1 h window
  documented. Build only after the decision.
- **Dependencies:** None technical; founder architecture decision.
- **Files affected (when approved):** `apps/api/src/ap_invoice/api/deps.py` (+ a
  revocation table + migration) for the list; `apps/web/` (middleware, `lib/supabase.ts`,
  `lib/auth.tsx`) for SSR.
- **Test requirements:** Revocation test (sign out → old token 401s); SSR test (no token
  in `document.cookie`; sign-out clears HttpOnly cookie).
- **Evidence location:** Master report §5, §19 R12, §24 P2-4.
- **Estimated effort:** L (either option). **Completion status:** Blocked (architecture).
  **Founder decision:** Revocation list vs SSR vs accept the 1 h window (documented).

## D-11 — Monitoring-schedule remedy
- **Feature/requirement:** Fix or work around the GitHub Actions schedule lateness
  (B-05): either re-save the workflow file via PR or toggle the workflow off/on in
  the Actions tab.
- **Severity:** P1. **Business consequence:** as B-05 — "monitored" is overstated until
  the schedule is reliable or the fallback is formalized.
- **Current status:** Neither remedy applied. Founder was told 2026-11-18 23:39 PKT
  with the two agreed remedies; the 06:17 UTC 2026-11-20 slot was the 5th miss since.
  Manual dispatch remains the fallback. The re-save remedy needs a PR (founder merge
  approval); the toggle is the founder's own step in the Actions tab.
- **Required implementation (preparation):** A re-save PR can be prepared (no content
  change — re-saving re-registers the schedule). The toggle cannot be done by agents.
- **Dependencies:** B-05 (1-week adherence log to judge whether the remedy worked).
- **Files affected:** `.github/workflows/monitoring.yml` (re-save only).
- **Test requirements:** Post-remedy observation window (next 6–12 scheduled slots).
- **Evidence location:** Master report §22; `REMAINING_GATES.md` C-9.
- **Estimated effort:** XS. **Completion status:** Blocked. **Founder decision:**
  Choose the remedy (PR re-save or Actions toggle) and apply/approve it.

## D-12 — GitHub 2FA before 2026-12-08 (C-8)
- **Feature/requirement:** Two-factor authentication enabled on the founder's GitHub
  account (which owns the repo, Actions, and deploy credentials).
- **Severity:** P1 (account-takeover risk on the account that can merge, deploy, and
  read secrets-adjacent config). **Business consequence:** a compromised GitHub account
  is a compromised repo, CI, and deployment pipeline.
- **Current status:** Not done (founder-side item, deadline 2026-12-08). Agents cannot
  do it (founder's account, founder's device).
- **Required implementation:** None by agents. **Dependencies:** Founder's device/time.
- **Files affected:** None. **Test requirements:** None.
- **Evidence location:** `REMAINING_GATES.md` C-8.
- **Estimated effort:** 0 (founder step). **Completion status:** Blocked.
  **Founder decision/action:** Enable GitHub 2FA before 2026-12-08.

## D-13 — Fate of the old failed Render service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`)
- **Feature/requirement:** Decide: delete the failed old Render service or keep it
  (and why), so the Render dashboard has exactly one live API service and no
  confusion about which deploy is production.
- **Severity:** P3. **Business consequence:** a stale failed service invites
  misdirected redeploys and confuses every future operator (and `render.yaml` still
  carries its name — see C-12).
- **Current status:** Service still exists (failed, not running). Founder decides its fate.
- **Required implementation:** None by agents (Render dashboard, founder-only).
- **Dependencies:** None. **Files affected:** None (hosted only).
- **Test requirements:** None (verify production deploy unchanged afterwards).
- **Evidence location:** `REMAINING_GATES.md` C-10; MEMORY.md.
- **Estimated effort:** 0. **Completion status:** Blocked. **Founder decision:**
  Delete or keep the old service.

## D-14 — Confirm Netlify / Render / Supabase notification settings (C-7)
- **Feature/requirement:** Alerting confirmed on all three hosted platforms (only
  GitHub's failure mail is verified): deploy failures, function errors, DB health,
  usage-limit warnings.
- **Severity:** P2. **Business consequence:** a failed deploy, a down database, or a
  free-tier limit breach can go unnoticed until a user reports it — the monitoring
  workflow only probes `/health` + login, it does not cover platform events.
- **Current status:** Unconfirmed (founder's accounts; agents cannot change notification
  settings on his accounts). The monitoring review (PR #10) documents the GitHub-side
  alerting accurately and flags this gap.
- **Required implementation:** None by agents. Preparation: a one-page checklist of
  exactly which settings to confirm on each dashboard (deploy notifications, error
  alerts, usage alerts, recipient address) so the founder's check takes minutes.
- **Dependencies:** Founder's accounts. **Files affected:** None (hosted settings).
- **Test requirements:** A test deploy-failure or usage-threshold alert observed
  end-to-end (optional; at minimum the settings read-back).
- **Evidence location:** Master report §9 (alerting gap); `REMAINING_GATES.md` C-7.
- **Estimated effort:** XS (checklist) + founder time. **Completion status:** Blocked.
  **Founder decision/action:** Confirm the three platforms' notification settings.

## D-15 — Hosted session-expiry verification needs the founder's hands (G-4 execution)
- **Feature/requirement:** See B-01. The *execution* of the hosted check is a founder
  action (his browser / a DevTools-capable session), not an agent action.
- **Severity:** P0. **Business consequence:** as B-01.
- **Current status:** Blocked on the founder's hands. Local regression tests exist
  (C-04); the hosted check has no authorized method yet.
- **Required implementation (preparation):** A step-by-step hosted check script
  (sign in → record token expiry → wait/force expiry → probe protected route + API →
  record results) ready for the founder to run or to authorize an agent to run in a
  DevTools-capable session. B-02 and B-11 can ride in the same session.
- **Dependencies:** C-04 (merge the regression tests first). **Files affected:** New
  doc under `docs/operations/` (check script only).
- **Test requirements:** The recorded check itself. **Evidence location:** B-01.
- **Estimated effort:** XS (script). **Completion status:** Blocked.
  **Founder decision:** Perform or authorize the hosted expiry check.

## D-16 — Supabase Pro upgrade ($25/mo) for scratch slot + automatic backups
- **Feature/requirement:** A paid Supabase tier (or an alternative free slot) to provide
  (a) a scratch project for restore drills and (b) automatic backups.
- **Severity:** P1 (it is the unblocker for D-02). **Business consequence:** the org
  holds 2 projects (CaseThread + pilot) against the 2-project free allowance — **no
  free slot exists** for a scratch restore target (Phase 8 gap G-03). Without Pro (or
  another slot), the restore drill has nowhere to run and automatic backups don't exist.
- **Current status:** Not approved; $0 rule forbids any paid tier until the first paying
  customer unless the founder explicitly approves. Manual `pg_dump`-based backup does
  not need Pro — but the scratch *target* does need a project slot.
- **Required implementation (preparation):** A cost/options note: Pro $25/mo vs manual
  backup + local-Postgres scratch restore (a local restore proves the dump, not the
  hosted restore path — say so honestly) vs pausing another project (not recommended).
- **Dependencies:** D-02 (the drill it unblocks). **Files affected:** None.
- **Test requirements:** None. **Evidence location:** Master report §16, §20;
  Phase 8 gaps G-01/G-03.
- **Estimated effort:** 0 (founder cost decision). **Completion status:** Blocked.
  **Founder decision:** Approve $25/mo Pro, or direct the manual-backup + local-scratch
  alternative (with its honest limitation recorded).

---

# Class E — Blocked by real customer input or a third-party service

## E-01 — Customer discovery interviews (10 + 5) — founder leads
- **Feature/requirement:** Real discovery interviews with prospect AP owners/finance
  leads (10 + 5 per the founder's earlier decision), findings recorded in the
  validation tracker with prospect IDs only, no contact details in the repo.
- **Severity:** P1 (blocks price, ERP choice, pilot scope, and every willingness-to-pay
  claim). **Business consequence:** every commercial claim remains a labeled hypothesis
  (H-1–H-13 on PR #7). Without interviews there is no evidence for who buys, at what
  price, for which ERP, or whether the 0.5 PRICE_ABOVE_PO recall even matters to buyers.
- **Current status:** **Zero interviews, zero prospect conversations, zero
  willingness-to-pay, zero paying customers.** The kit is ready (`docs/validation/`
  accepted branch `2f87084`, unmerged by decision; commercial kit PR #7): interview
  guides, FEEDBACK_TEMPLATE with field-to-scorecard mapping, qualification checklist
  (8 must-haves, 6 nice-to-haves, 10 disqualifiers), ROI template (worked example uses
  clearly-labeled invented numbers — never to be quoted).
- **Required implementation (preparation):** None further — the kit is complete.
  No agent-sent outreach, no invented interviews/feedback/demand. The tracker stays
  empty until the founder supplies real findings.
- **Dependencies:** Founder's time and network (he leads the conversations personally).
- **Files affected:** `docs/validation/` tracker (only when real findings exist).
- **Test requirements:** None. **Evidence location:** Master report §18, §24 P3-1;
  `REMAINING_GATES.md` C-5.
- **Estimated effort:** Founder time (10 + 5 interviews). **Completion status:** Blocked.
  **Founder/third-party action:** Founder conducts the interviews; prospects must agree
  to talk.

## E-02 — First paying customer / first qualified paid pilot
- **Feature/requirement:** One company, one approver, up to two clerks, four weeks,
  DPA + retention terms in place, backup/recovery verified before any real financial
  data lands (per the paid-pilot scope on PR #7).
- **Severity:** P1 (the program's goal). **Business consequence:** this is the outcome
  the 27% is measured against; until it exists, the 55% path-to-first-customer figure
  is arithmetic, not progress.
- **Current status:** Not started. Blocked by D-02 (backup gate), D-04 (price), D-05
  (terms), E-01 (evidence), and D-01 (hold lift for the demo path).
- **Required implementation (preparation):** The pilot scope doc exists (PR #7:
  Required vs Deferrable). No customer contact, no real invoices, no real ERP, no
  charges without separate authorization.
- **Dependencies:** D-01, D-02, D-04, D-05, E-01 — all of them.
- **Files affected:** None until a customer exists. **Test requirements:** Pilot
  acceptance criteria (from the scope doc) verified at pilot end.
- **Evidence location:** Master report §18, §26 step 4; `REMAINING_GATES.md` C-3/C-4/C-5.
- **Estimated effort:** 4-week pilot once unblocked. **Completion status:** Blocked.
  **Founder/third-party action:** Founder signs the first pilot; the customer must
  exist and agree.

## E-03 — First target ERP chosen from interview evidence (C-6)
- **Feature/requirement:** The first real ERP provider to integrate with, chosen from
  what prospects actually run — no vendor assumed.
- **Severity:** P1. **Business consequence:** building any real ERP adapter before this
  choice risks building the wrong one (SAP vs Oracle vs Odoo vs QuickBooks vs Xero vs
  Dynamics have different idempotency, auth, and draft APIs). The vendor-neutral design
  (PR #11) deliberately defers the choice.
- **Current status:** No vendor assumed, none chosen. The design + first-provider
  selection criteria exist on PR #11; the mock adapter is the only implementation.
- **Required implementation (preparation):** None further — the selection criteria are
  written. The choice comes out of E-01.
- **Dependencies:** E-01 (interview evidence of which ERP prospects run).
- **Files affected:** None until chosen. **Test requirements:** None.
- **Evidence location:** Master report §12, §24; `REMAINING_GATES.md` C-6.
- **Estimated effort:** 0 (decision from evidence). **Completion status:** Blocked.
  **Founder/third-party action:** Founder chooses from interview evidence.

## E-04 — Real ERP provider integration (any vendor)
- **Feature/requirement:** A live adapter for the chosen ERP: real `post_draft` against
  the provider, provider-side idempotency, `get_draft_status` reconciliation, timeouts,
  bounded retries, failure recording.
- **Severity:** P1 for real-data use (posting to a real ERP is the product's payoff).
  **Business consequence:** until this exists, posting is mock-only — approvals produce
  a mock draft_id, not a real ERP draft. No customer gets end-to-end value.
- **Current status:** Not started, correctly. The mock adapter is contract-tested
  (A-06); the vendor-neutral design is written (PR #11); the retry/timeout/failure
  design is C-07. Provider idempotency support is a *disqualifier* per the design —
  a provider that cannot deduplicate on our key cannot be integrated safely.
- **Required implementation (preparation):** None until E-03. Then: provider sandbox
  access, adapter implementation behind the existing interface, contract tests against
  the sandbox, reconciliation procedure.
- **Dependencies:** E-03 (which provider); the provider's sandbox/API availability and
  its idempotency support; C-07 (retry/failure design); D-07 (merge approval).
- **Files affected (when approved):** `apps/api/src/ap_invoice/integrations/<provider>.py`,
  `services/erp_posting.py` (provider selection), `config.py` (`erp_adapter` becomes
  live), tests, `docs/erp/`.
- **Test requirements:** Sandbox contract tests (replay, mismatch, timeout, reconcile);
  no real-customer data in tests.
- **Evidence location:** Master report §12; ledger Phase 6.
- **Estimated effort:** L–XL (per provider). **Completion status:** Blocked.
  **Founder/third-party action:** Founder chooses the provider (E-03); the provider
  must offer sandbox access + idempotency support.

## E-05 — Hosted OCR enablement (deployment decision + Render memory ceiling)
- **Feature/requirement:** OCR actually running on the hosted pilot so scanned
  (image-only) invoices are extracted there, not just text-layer PDFs.
- **Severity:** P2. **Business consequence:** hosted extraction is text-layer only
  today; a scanned invoice uploaded to the pilot extracts nothing (or fails) — the
  demo cannot show its OCR quality to a prospect with paper scans.
- **Current status:** Disabled on hosted by design. RapidOCR runs ~1.3 GB in-process
  against a 512 MB Render free tier — it does not fit. Tesseract is lighter (686 MB
  measured) but still over 512 MB. The local engines are validated (C-01); the hosted
  deployment is the blocker, not the code.
- **Required implementation (preparation):** A deployment options note: (a) accept
  text-layer-only hosted + local OCR for scans; (b) a separate OCR worker/container
  on a free container host; (c) a paid Render tier (founder cost decision, $0 rule);
  (d) an OCR API (paid, not needed — local engines suffice). No implementation until
  the founder picks an option.
- **Dependencies:** Founder deployment decision; the chosen host's memory/CPU.
- **Files affected (when approved):** `render.yaml`/deploy config, `config.py`
  (`OCR_ENGINE`), `docs/operations/`.
- **Test requirements:** Hosted OCR smoke (one scanned synthetic invoice, recall
  spot-check) after enablement.
- **Evidence location:** Master report §11 ("Hosted OCR stays disabled"), §20;
  `render.yaml` ADR-005 note (text-layer only).
- **Estimated effort:** M (option b/c implementation). **Completion status:** Blocked.
  **Founder/third-party action:** Founder picks the deployment option (and approves
  any spend); the host must provide the memory.

## E-06 — Supabase free-tier project slot for a scratch restore target
- **Feature/requirement:** A project slot (free or Pro) in which to run the restore drill.
- **Severity:** P1 (unblocks D-02). **Business consequence:** as D-16 — the drill has
  nowhere to run.
- **Current status:** The org holds 2 projects (CaseThread + pilot) against the
  2-project free allowance — **no free slot exists** (Phase 8 gap G-03). This is a
  third-party platform limit, not a code gap.
- **Required implementation (preparation):** The options note under D-16. No action
  available to agents (no scratch project may be created without authorization).
- **Dependencies:** D-16 (Pro decision) or a slot freed by another decision (not
  recommended, not the agent's to make).
- **Files affected:** None. **Test requirements:** None.
- **Evidence location:** Master report §16, §20; Phase 8 gap G-03.
- **Estimated effort:** 0. **Completion status:** Blocked.
  **Founder/third-party action:** Founder approves Pro ($25/mo) or directs an alternative.

## E-07 — GitHub Actions schedule reliability (third-party best-effort)
- **Feature/requirement:** Scheduled workflows that run on time (monitoring probe).
- **Severity:** P2. **Business consequence:** as B-05 — the monitoring schedule cannot be
  made reliable by any code change; GitHub schedules are best-effort by design.
- **Current status:** Best-effort confirmed by observation (misses + multi-hour lateness).
  Mitigations that exist: manual dispatch fallback; failure mail; the D-11 remedy
  (re-save/toggle) which sometimes re-registers the schedule.
- **Required implementation:** None — this is a platform property. If schedule
  reliability ever becomes a hard requirement, the alternative is an external cron
  (another service) triggering `workflow_dispatch` — itself a third-party dependency
  and a founder decision.
- **Dependencies:** GitHub (platform); D-11 (remedy attempt).
- **Files affected:** None. **Test requirements:** B-05 adherence log.
- **Evidence location:** Master report §22; ledger Phase 9.
- **Estimated effort:** 0. **Completion status:** Blocked (platform limitation).
  **Founder/third-party action:** None — accept best-effort + manual fallback, or
  direct an external-cron alternative.

## E-08 — Validation on real invoices (matching/OCR quality beyond synthetic fixtures)
- **Feature/requirement:** Proof that matching and OCR perform on real-world invoices
  (varied vendors, layouts, scan quality) as they do on the frozen synthetic sets.
- **Severity:** P2. **Business consequence:** every quality number (recall 1.0, field
  F1 1.0, line accuracy 0.9709) is measured on synthetic fixtures the team built.
  Real invoices will be messier; the first real customer is the first real test.
  Clean-wrongly-flagged 0.3462 already hints at the review burden on messier input.
- **Current status:** Unmeasured and unmeasurable without real data — correctly so:
  no real invoices may be used (synthetic-only rule; no real customer data until D-02
  + D-05 + E-02). The eval harness is frozen and honest (no fixture was modified to
  inflate performance; empty diff under `eval/datasets/`).
- **Required implementation (preparation):** A real-data eval protocol ready to run at
  the first pilot (consent, anonymization, labeled spot-check set, recall/FAA
  measurement on the pilot's first N invoices) — drafted, not executed.
- **Dependencies:** E-02 (a pilot customer with real invoices + consent).
- **Files affected:** New doc under `docs/evaluation/` (protocol draft only).
- **Test requirements:** The protocol itself, executed at pilot time.
- **Evidence location:** Master report §11 (datasets are synthetic labeled fixtures).
- **Estimated effort:** S (protocol draft). **Completion status:** Blocked.
  **Founder/third-party action:** A pilot customer must supply real invoices with consent.

---

# Class F — Not necessary for the first paying customer (deferral justified)

## F-01 — `/health` unauthenticated + discloses internals
- **Feature/requirement:** Restrict `/health` to authenticated callers or strip its detail.
- **Severity:** P3. **Business consequence if left:** an unauthenticated caller learns
  `llm_provider: none`, `erp_adapter: mock`, `db: up/down`, and a schema heuristic —
  all non-sensitive configuration, no secrets, no PII, no tenant data. The endpoint
  must stay unauthenticated for Render's health check and the monitoring probe.
- **Current status:** Unauthenticated by design (`main.py:43,60,162` — skipped by the
  request logger; returns only the fields above). Verified by read on `main`.
- **Justification for deferral:** the disclosed values are already public knowledge
  (the demo's own docs say LLM none + mock ERP); restricting it would break the
  platform health check and the monitor. Revisit only if `/health` ever carries
  anything sensitive (it must not — see B-04, which changes the *accuracy* of the
  schema field, not its sensitivity).
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred by design.
  **Founder decision:** None.

## F-02 — `netlify.toml` ignore rule (deferred future improvement)
- **Feature/requirement:** An ignore rule so docs-only pushes skip Netlify builds.
- **Severity:** P3. **Business consequence if left:** docs-only pushes still trigger a
  Netlify build (fractional credits). The `[skip netlify]` marker already prevents
  *publishing*; previews are not published and cost fractions of a credit.
- **Current status:** Deferred as a future improvement per `REMAINING_GATES.md`
  ("must never suppress real app changes"). No `ignore` key exists in `netlify.toml`
  (verified by grep).
- **Justification for deferral:** the cost is negligible and the risk of a wrong rule
  silently skipping a real app change outweighs it. The correct fix (if ever) needs
  a path-based rule tested against a real app change — not worth it before the first
  customer.
- **Estimated effort:** XS (when done). **Completion status:** Deferred.
  **Founder decision:** None.

## F-03 — PaddleOCR support on this VM
- **Feature/requirement:** Make PaddleOCR (the originally specified engine) run locally.
- **Severity:** P3. **Business consequence if left:** none — two engines are already
  validated (RapidOCR default, recall 1.0; Tesseract alternative, recall 1.0, lines
  206/206, lighter/faster). PaddleOCR's runtime is broken on this VM
  (`NotImplementedError … onednn … PIR`, both flag workarounds tried, no effect) and
  the `paddleocr` engine value is retained in `extraction/ocr.py` for environments
  where PaddlePaddle works.
- **Justification for deferral:** the requirement is "OCR that works", not "PaddleOCR
  specifically"; it is satisfied twice over. Revisit only if a deployment target
  supports PaddlePaddle and neither validated engine works there.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred (superseded).
  **Founder decision:** None.

## F-04 — Multi-engine OCR fallback
- **Feature/requirement:** Fall back to a second OCR engine when the first returns zero lines.
- **Severity:** P3. **Business consequence if left:** none measurable — the zero-lines
  trigger fires on **zero** RW cases (98-case set); there is nothing to rescue.
- **Justification for deferral:** a fallback adds code paths, config, and failure modes
  for a case that never occurs in the measured data. Revisit if E-08 (real invoices)
  shows zero-line extractions in practice.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred.
  **Founder decision:** None.

## F-05 — Real-LLM explanation ladder (beyond template-only)
- **Feature/requirement:** LLM-written explanations (the "LLM ladder" ADR-0003) instead
  of template explanations.
- **Severity:** P3. **Business consequence if left:** none for the first customer —
  template explanations are deterministic, auditable, and free; the LLM never decides
  anything (A-12). Real LLM explanations would add cost, PII exposure (client
  documents to a free-tier LLM — forbidden by AGENTS.md without approval), latency,
  and non-determinism.
- **Current status:** ADR-0003 status is "Accepted as design, **not implemented**"
  (on PR #6). `LLM_PROVIDER=none` is the live setting.
- **Justification for deferral:** the product's value is deterministic matching +
  human approval, not eloquent explanations. Revisit after the first paying customer,
  with a paid LLM, explicit PII handling, and a founder decision.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred.
  **Founder decision:** None now (would be needed to enable it later).

## F-06 — Full 39-test E2E in CI
- **Feature/requirement:** Run the full E2E suite on every PR instead of the 9-spec smoke.
- **Severity:** P3. **Business consequence if left:** none if the manual release gate
  (B-06) is enforced — the full suite runs before every production publish, just not
  on every PR. CI cost would rise ~10x per PR run (~27 min locally); November usage
  (705/2,000 min) has headroom, but the spend is unjustified before the first customer.
- **Justification for deferral:** the smoke job catches the release-blocking classes
  (login, approve, reject); the full suite is the release gate. Revisit when PR volume
  or regression history justifies it.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred by design.
  **Founder decision:** None (a cost decision if revisited).

## F-07 — Higher coverage thresholds / 100% coverage
- **Feature/requirement:** Coverage floors above the measured baseline, or 100%.
- **Severity:** P3. **Business consequence if left:** none — a floor at the measured
  baseline (C-09) prevents decay; chasing 100% would force tests of entry points
  (`mcp __main__` 0%, 3 stmts), configs, and layouts with no safety value.
- **Justification for deferral:** coverage is not a security claim (master report §14);
  the decision guards, posting re-check, and audit chain are pinned by assertion, not
  by percentage. The right gate is the baseline floor, not a higher number.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred.
  **Founder decision:** The floor itself is C-09; anything above baseline needs a
  separate justification.

## F-08 — FBR transmission, payment execution, auto-posting
- **Feature/requirement:** Out-of-scope capabilities sometimes assumed for an AP product.
- **Severity:** —. **Business consequence if built:** would change the product from
  "AI reads, deterministic code decides, humans approve" into a money-movement system
  with regulatory, liability, and security consequences far beyond the first customer.
- **Current status:** Explicitly forbidden in repo AGENTS.md ("Don't build FBR
  transmission, payment execution or auto-posting"). No code exists for any of them.
- **Justification for deferral:** not a gap — a boundary. The product posts *drafts*
  to a mock ERP for human-controlled onward processing; it never moves money.
- **Estimated effort:** 0 (not to be built). **Completion status:** Out of scope.
  **Founder decision:** Would need a new product decision, not a gap closure.

## F-09 — Second vector store, queue, or ORM
- **Feature/requirement:** Additional infrastructure (vector DB, job queue, ORM layer).
- **Severity:** —. **Business consequence if built:** new dependencies, new failure
  modes, new cost — for no requirement: matching is deterministic SQL, the `jobs`
  table exists but no code uses it (ADR-006 was dropped for that reason), and the
  system works with `LLM_PROVIDER=none`.
- **Justification for deferral:** explicitly forbidden in repo AGENTS.md. Revisit only
  if a concrete requirement (e.g. semantic search over contracts) is validated with a
  customer.
- **Estimated effort:** 0 (not to be built). **Completion status:** Out of scope.
  **Founder decision:** None.

## F-10 — Public repo / GitHub Pro for branch protection
- **Feature/requirement:** Make the repo public or buy GitHub Pro so branch protection
  can enforce the Docker/CI gates.
- **Severity:** P3. **Business consequence if left:** the gates are procedural, not
  technical (D-08) — but the procedure worked for RC-2 and RC-3 (every package cited
  its run IDs; no merge skipped CI).
- **Justification for deferral:** founder already declined the upgrade (2026-11-21);
  making the repo public has visibility/IP consequences disproportionate to the
  benefit. Do not re-raise unasked.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred (decided).
  **Founder decision:** None owed.

## F-11 — Staging environment
- **Feature/requirement:** A separate staging Supabase project + staging deploys.
- **Severity:** P3. **Business consequence if left:** releases are verified locally
  (full suites as the app role) + CI + read-only hosted smoke — no staging leg.
  A staging project would need a third Supabase project (no free slot — E-06) or Pro,
  plus staging env management, for marginal verification gain over the current
  local-as-app-role + CI evidence.
- **Justification for deferral:** the local verification already runs against the real
  schema with the real restricted role; the hosted smoke is read-only by design.
  Revisit when a second customer or a riskier change class justifies it.
- **Estimated effort:** 0 (deferred). **Completion status:** Deferred.
  **Founder decision:** None now.

---

# Highest-priority C items (for the next workstream)

In order — these close the most 27% per unit of effort and unblock the D decisions:

1. **C-01 — Merge PR #8 (OCR recall 1.0) + re-run the eval on the merged tree.**
   The largest verified quality gain still sitting on a branch; known 2-hunk conflict,
   mechanical keep-both. Needs D-07 naming the head.
2. **C-02 — Merge PR #6 (docs overhaul) + refresh 2 numbers** (Netlify 192.8/300;
   `main` @ `23d622d`). The repo's own docs still say Vercel/PaddleOCR.
3. **C-05 — Settings tolerance range validation.** Small, fail-open hole in the
   matching contract; TDD, S effort.
4. **C-06 / C-16 — Audit logging for downloads/exports/failed logins + decision-payload
   completeness.** The audit trail is the product's trust claim; both halves are S.
5. **C-03 — Merge PRs #9, #10, #11, #7, #3, #14.** Docs-only; PR #9 unblocks D-02's
   paperwork being on `main` before execution.
6. **C-07 — Failed-post recording + retry design.** Needs the founder's retry-policy
   decision first; the mock-side prep (event + timeout interface) can start now.
7. **C-04 — Merge the session-expiry tests** into the next justified release (with C-09's
   coverage re-measurement and C-10's format cleanup batched as hygiene in the same window).

# D/E blockers — exact action needed

| Blocker | Exact action needed | From whom |
|---|---|---|
| D-01 hold lift | Explicit "lift the hold" statement after reviewing RC-3 | Founder |
| D-02 backup + drill | Authorize first backup + restore drill; set RPO/RTO (or confirm 24 h/48 h provisional); authorize scratch target | Founder |
| D-03 currency + credit notes | Specify the currency policy and the credit-note workflow | Founder |
| D-04 price | Set the price | Founder |
| D-05 pilot terms | Approve DPA/privacy/retention/deletion terms (counsel if wanted) | Founder |
| D-06 INV-2026-207 | Decide its final disposition (or defer to D-03 explicitly) | Founder |
| D-07 merges/deploys | Approve each PR merge + deploy naming the exact head | Founder |
| D-09 password reset/MFA | Choose scope (reset yes/no; MFA required/optional/for whom) | Founder |
| D-10 JWT/SSR | Choose revocation list vs SSR vs accept the 1 h window | Founder |
| D-11 monitoring remedy | Choose + apply the remedy (PR re-save or Actions toggle) | Founder |
| D-12 GitHub 2FA | Enable 2FA before 2026-12-08 | Founder |
| D-13 old Render service | Delete or keep `srv-dbt1s58ae00c739dvbdg` | Founder |
| D-14 notifications | Confirm Netlify/Render/Supabase notification settings | Founder |
| D-15 hosted expiry check | Perform or authorize the hosted session-expiry check (B-01) | Founder |
| D-16 Supabase Pro | Approve $25/mo Pro, or direct the manual-backup alternative | Founder |
| E-01 interviews | Conduct 10 + 5 discovery interviews; supply real findings | Founder + prospects |
| E-03/E-04 first ERP | Choose the provider from interview evidence; provider must offer sandbox + idempotency | Founder + provider |
| E-05 hosted OCR | Pick the deployment option (accept text-layer-only, separate worker, or paid tier) | Founder |
| E-06 scratch slot | Resolved by D-16 (or a slot freed elsewhere) | Founder / Supabase |
| E-08 real-invoice validation | Supply real invoices with consent at pilot time | First pilot customer |

# Deliberately not gaps (checked and set aside)

- **No general per-endpoint rate limit** (only login + upload are limited): judged
  sufficient at demo/pilot scale; the API is not public-facing beyond the pilot.
- **No MFA by itself**: covered under D-09 (scope decision), not a standalone gap.
- **Dark-mode live render**: verified locally pre-merge in the earlier redesign work;
  not re-checked here and not a functional gap.
- **Connection-pool size** (5 connections, `SimpleQueue` in `db.py`): unchanged, no
  evidence it is a problem at demo scale (master report §8).
- **`jobs` table unused**: no code uses it; ADR-006 was dropped for lack of evidence —
  not a gap, a dead table to leave alone.

# Limitations of this audit (honest)

1. **No test suites were run** (per directive). Every "verified" claim rests on a prior
   run cited by ID/log, or on a direct read of `main` @ `23d622d` in this audit.
   Coverage numbers (89%/80.7%) predate RC-2/RC-3 and need re-measurement (B-09).
2. **No live hosted inspection beyond `git`/`gh`.** Hosted state (Render deploy,
   Netlify publish, Supabase data, bucket flag, CORS value, notification settings) is
   taken from the RC-3 package's 2026-11-22 00:27–00:42 PKT read-only checks and MEMORY.md,
   not re-probed by this workstream. B-01/B-02/B-03/B-11 are the open hosted verifications.
3. **Sibling 27% workstreams were checked only for overlap** (their branches sit at
   `23d622d` with zero diff at audit time). If they land code after this matrix, the
   affected gaps' statuses change — re-check before acting on them.
4. **Effort estimates are local engineering time**, excluding founder wait time,
   third-party provisioning, and the serialized-test-DB contention that makes full
   suite runs ~7–27 min each.
5. **The 73% / 62% / 55% scorecard figures are not re-derived here.** This matrix
   reconciles against them (see "Scorecard reconciliation") but does not recompute
   them; a recomputation belongs to the docs-metrics workstream after the C items land.
6. **No new functionality was invented.** Where the master report records a deliberate
   non-decision (e.g. no retry loop, no multi-engine OCR fallback, no SSR rewrite),
   this matrix records it as F or D rather than silently converting it into a C.
