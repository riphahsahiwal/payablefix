# 27% — Docs + Metrics work log (workstream DOCS-METRICS)

Branch `work/27pct-docs-metrics`, from `origin/main` @ `23d622d` (RC-3).
Worktree `~/workspace/ap-invoice-exception-agent-worktrees/27pct-docs`.
Owner: DOCS-METRICS. Files owned: `README.md`, `ARCHITECTURE.md`,
`API.md`, `DATABASE.md`, `SETUP.md`, `TESTING.md`, `docs/adr/*` (new
ADRs + corrections), `docs/testing/*`, this log. No merges, no deploys,
no customer contact, $0 spent.

## 0. Method note — the overhaul branch

The six core docs on this branch were materially stale (pre-RC-3
planning-era text). A prior branch, `docs/overhaul` @ `c17cd02`
(draft PR #6), had already rewritten them and verified the rewrite
against code at `f2ced52`. The six files were **unchanged between
`f2ced52` and `23d622d`** (verified: `git diff --stat f2ced52 23d622d`
shows only `docs/testing/*` changed), so the overhaul versions were
taken as the base (`git checkout docs/overhaul -- <six docs>
docs/adr/`) and then re-verified claim-by-claim against live code at
`23d622d` and updated for everything RC-3 changed (F1/F2/F3 merges,
reliability fixes, config-root + Docker-root fixes, B1, CI coverage
work). Nothing from the overhaul was trusted blindly: several of its
claims turned out to be wrong or newly stale (see §1).

## 1. Documentation reconciliation — what was wrong, what changed

All corrections below were verified against the live code at
`23d622d` (exact file:line evidence in the edit history; greps and
reads recorded in the coordinator's session, not reproduced here).

### 1a. Overhaul claims that were themselves wrong (corrected here)

1. **ARCHITECTURE §14.3 OCR recall: "1.0 on the realistic set" — WRONG.**
   `eval/reports/2026-11-15.md` (frozen set, 200 cases): overbilling
   recall **1.0**. `eval/reports/rw/2026-11-15.md` (realistic set, 98
   cases): overbilling recall **0.5833**, false auto-approval 0,
   clean wrongly flagged 0.359. The overhaul's `c17cd02` "correction
   0.5833 → 1.0" conflated the two sets. README's 0.5833 was right.
   Fixed §14.3 to state both numbers with their sets.
2. **ARCHITECTURE §14.3 "RapidOCR runs ~1.3 GB in-process" — UNSOURCED.**
   `docs/ocr-comparison.md` measures 652–693 MB peak RSS, "~700 MB in
   the worker" plus ~150–200 MB for the API worker (~850 MB combined).
   No source states 1.3 GB. Corrected to the measured figures.
3. **ADR-004 interface listed `get_po()` / `get_grn()`.** `integrations/erp.py`
   defines only `post_draft` (verified). Correction note added to
   ADR-004 (dated 2026-11-22) rather than rewriting the decision.
4. **docs/adr/README.md listed ADR-005 as "Open".** The ADR file and
   ARCHITECTURE §17 both say Decided 2026-11-15. Fixed the index.
5. **ARCHITECTURE §17 note claimed docs/adr/README.md "still lists
   ADR-006 as Accepted".** It does not — the overhaul README already
   records the drop. Note removed.

### 1b. RC-3 staleness fixed (all verified in code at 23d622d)

- **F1 fail-open → fail-closed.** `services/exceptions.py`
  `decide_exception`: approve-only guards in order — total NULL →
  `INVOICE_TOTAL_MISSING`; non-finite or ≤ 0 → `INVOICE_TOTAL_INVALID`;
  approver NULL/non-finite limit → `APPROVAL_LIMIT_NOT_CONFIGURED`;
  currency NULL or ≠ PKR → `CURRENCY_NOT_SUPPORTED`; non-admin over
  limit → `APPROVAL_LIMIT_EXCEEDED`. Admin exempt from the limit
  only. Reject bypasses the financial guards (role + SoD still
  apply). Posting-time currency re-check in `services/erp_posting.py`.
  Updated README, ARCHITECTURE §6/§11, API.md §5 + error table.
  PR #4 merged 2026-11-19 as `e79a952`; live on `main` @ `23d622d`.
- **F2: CSP + security headers + Secure cookies.** `next.config.ts`
  sets CSP, `X-Content-Type-Options: nosniff`, `X-Frame-Options:
  DENY`, `Referrer-Policy`, `Permissions-Policy` on every route
  (interim CSP: `'unsafe-inline'`, `'unsafe-eval'` in development
  only — RC-3 fix `c8f0544`). Cookies `Secure` on HTTPS only
  (`cookieSecureSuffix()`); still no HttpOnly. API sets no security
  headers of its own. Updated ARCHITECTURE §11/§12, README. New
  ADR-007 records the interim policy + follow-ups (nonce CSP,
  HttpOnly SSR cookies).
- **F3: logout fallback.** `apps/web/lib/auth.tsx` `logout()` now
  falls back to local-scope `signOut()` then direct session removal
  (verified in code). Updated ARCHITECTURE §11, README.
- **CSV export capped.** `CSV_EXPORT_MAX_ROWS = 10000`
  (`services/invoices.py:56,1112`), newest first. Updated API.md
  (was "unbounded").
- **Rematch terminal-state guard.** `INVOICE_TERMINAL` 409 on
  approved/rejected/posted rematch; field-correction terminal on
  posted/rejected only (an approved invoice can still be corrected).
  Updated API.md (was "no terminal-state guard").

  > NOTE (2026-11-22, DOCSINT integration): superseded by ADR-0008 —
  > approved invoices are terminal for field-correction too (409
  > `INVOICE_TERMINAL`), per the founder ruling on OPEN-1 (Option A).
  > The claim above described RC-3 behaviour; `API.md` now states the
  > terminal set as posted, rejected, and approved.
- **Settings still NOT range-validated.** `SettingsRequest` has no
  `ge=`/`le=` bounds — the overhaul claim stands, kept in API.md.
- **CI: 3 jobs → 5 jobs + docker-smoke + monitoring.**
  `.github/workflows/ci.yml` now has api, web, secrets, pip-audit,
  e2e-smoke; `docker-smoke.yml` builds + boots the production image
  on PRs touching `apps/api/**` and pushes to `main`; `monitoring.yml`
  probes every 6 h (00:17/06:17/12:17/18:17 UTC). Eval harness still
  not in CI; full E2E still a manual release gate. Updated
  ARCHITECTURE §13, TESTING §11.
- **Config root finder.** Fixed `parents[4]` was replaced by
  `_find_project_root()` (`config.py:17-57`), which handles both the
  repo layout and the Docker layout (`/app/src/...`) — the RC-2
  deploy failure (`IndexError`, 2026-11-20). The startup guard
  (refuse silent superuser default) is intact. Noted in SETUP §4a.
- **Routes: 23, verified by enumeration** (script over the routers +
  `main.py`). API.md table stands as-is.
- **Reason codes: 11** (`domain/matching.py:26-36`). ARCHITECTURE §6
  stands.
- **Migrations: 7 files.** `db-migrate.sh` order (auth stub before
  v1) and the conftest hardcoded-list sync requirement added to
  DATABASE §6.
- **RLS: 20 tables enabled, 22 policies, FORCE RLS** (counted from
  migrations). DATABASE §5 stands. App-role grants verified in
  `scripts/db-create-app-role.sql` (SELECT/INSERT/UPDATE all tables;
  DELETE only on `invoice_lines`, `exceptions`, `match_results`).
- **Seed: 22 invoices, 20 demo vendors + 1 other-tenant vendor = 21.**
  DATABASE §8 stands.
- **Eval numbers: frozen 1.0 / RW 0.5833** (see §1a.1).
- **Pinned versions:** FastAPI 0.162.7, Uvicorn 0.54.0, Pydantic
  2.14.3, Next.js 15.5.29, **React 19.3.1** (SETUP said 19.1.x —
  fixed), TypeScript 5.9.3, Node v24.22.1, pnpm 9.15.9, Python
  3.12.3, uv 0.13.0, Supabase CLI 3.1.0. Verified from `uv.lock`,
  `pnpm-lock.yaml`, installed `node_modules`, and binary versions.
- **Production deploys:** frontend Netlify `6b01eda00da4112d6b93b5c8`
  (`main` @ `23d622d`); backend Render `dep-dc0jj5m1egvs7385fp1g` @
  `804e36f` (`apps/api` identical to production — no backend redeploy
  for RC-3). Added to README + SETUP §6.
- **Financial-action hold: still in force** (founder lift pending).
  INV-2026-207 still open/undecided. README updated (was worded as
  if PR #4 were still a draft).
- **Dangling references removed:** ARCHITECTURE §14.4 linked
  `docs/erp/INTEGRATION_DESIGN.md` — no `docs/erp/` exists. Link
  removed with an explanation. (`docs/testing/COVERAGE-2026-11-18.md`
  also cites `docs/erp/CONTRACT_TEST_PLAN.md`, which does not exist;
  that file is a dated record and is left as-is — the new coverage
  report does not repeat the reference.)
- **DATABASE §9 retention/deletion rewritten as policy, not fact.**
  No `deleted_at` column exists anywhere in the schema; no
  soft-delete path and no account-deletion flow are implemented
  (ARCHITECTURE §11 agrees). Each item is now labelled *to be built*.
- **DATABASE §10:** added provisional RPO 24 h / RTO 48 h targets
  (set 2026-11-19) and a pointer to the unmerged
  `docs/backup-readiness` branch; hosted recovery stays NOT VERIFIED.
- **SETUP §1:** Ollama row corrected ("not used — no LLM is wired
  in"); §1a Docker summary line fixed ("daemon BLOCKED" contradicted
  the corrected paragraph below it — the daemon runs, containers
  cannot start); §2 now uses the real repo URL.
- **SETUP §8:** `401` row fixed (local stub mode makes `SUPABASE_URL`
  irrelevant to a local 401).
- **SETUP §10.3/§10.5:** Supabase local MCP corrected — there is no
  local Supabase stack in this project (apt Postgres has no MCP
  endpoint); the `.mcp.json` `supabase-local` entry is inert.
- **TESTING §2:** `pip-audit` now runs in CI (was "never invoked in
  CI"). **§5:** DB tests use the local apt-Postgres cluster, not
  "local Supabase Postgres"; the "recorded LLM responses + LLM-down
  fixture" claim was wrong — explainer tests assert template-only
  behaviour with `LLM_PROVIDER=none`; no recorded responses exist.
  **§11:** CI rewritten (5 jobs + docker-smoke + monitoring).
- **TESTING §9 + ARCHITECTURE §15:** updated after the 2026-11-22
  coverage re-measurement (see `docs/testing/COVERAGE-2026-11-22.md`).

### 1c. Stale docs OUTSIDE this workstream's scope (flagged, not edited)

- `docs/DEPLOYMENT.md`: header still says "Status 2026-11-14: …
  No production deployment exists yet" — production has existed
  since 2026-11-16. Needs its own update (owner: whoever owns
  deployment docs; not this workstream's files).
- `render.yaml`: still says "The web frontend runs on Vercel" (it
  runs on Netlify) and names the service `ap-invoice-api` (live
  service is `payablefix`). ARCHITECTURE §13 already warns it is a
  blueprint reference only; the file itself is stale.
- `PLAN.md`, `PRD.md`, `DESIGN.md`, `RULES.md`, `MEMORY.md`,
  `docs/PROGRESS.md`: known-stale per the master report; out of
  scope here.
- `apps/api/Dockerfile` comment says "reproducible install from the
  lockfile-free pyproject" — the Dockerfile copies `uv.lock` and
  runs `uv sync --frozen`. One-line comment fix, left for the
  workstream that owns the Dockerfile.

## 2. Setup-path verification (new developer, no superuser)

Verified 2026-11-22 (read-only checks + script reads; no DB writes):

- `python3 scripts/check_test_env.py --db ap_invoice_test` → exit 0:
  `ready — ap_invoice_test on
  /home/hatch/workspace/ap-invoice-exception-agent/.pgdata as
  ap_invoice_app`.
- `ap_invoice.__file__` in this worktree resolves to the worktree's
  own `src` with `PYTHONPATH=src` (the symlinked `.venv` does not
  redirect imports to the main checkout).
- **Boundary (documented in SETUP §4a):** superuser `postgres` is
  used ONLY by provisioning scripts (`db-start.sh`,
  `db-migrate.sh`, `make db-reset`, `make seed` via
  `ADMIN_DATABASE_URL`, conftest `_setup_app_role()`). The API
  server and the test suite run as `ap_invoice_app` only; the config
  startup guard refuses a silent superuser default.
- **GAP — first-time cluster creation is undocumented and
  unbuildable from the docs alone.** `db-start.sh` fails on a fresh
  machine with "No `.pgdata` cluster found; run `scripts/db-init.sh`
  first" — but `scripts/db-init.sh` never existed (verified: no such
  file in git history, no `initdb` invocation recorded in any doc).
  SETUP §4b records the gap and the verified VM-replacement
  recovery path; the fresh-`initdb` procedure itself is UNVERIFIED
  and must be validated on a scratch cluster before being written
  as procedure. **Founder decision owed.**
- **Hardcoded local superuser password in tracked scripts**
  (sweep finding S-01, see §5): the same 23-character literal is in
  `scripts/db-start.sh` and `scripts/db-migrate.sh`. Local-only,
  but a credential in the repo. Value is NOT reproduced anywhere
  in this log or in the docs.

## 3. Coverage re-measurement — 2026-11-22

Full report: `docs/testing/COVERAGE-2026-11-22.md`.

- **Web (Vitest 3.2.7 + @vitest/coverage-v8 3.2.4):** 129 tests.
  Plain run: **129/129 pass** (126.7 s). Coverage run 1:
  126/129 (3 failures, names not captured — output truncated).
  Coverage run 2: 128/129 (1 failure: `invoices.test.tsx >
  rejects an oversize file before uploading`, 15 s timeout under
  v8 instrumentation). Coverage totals identical in both coverage
  runs: **statements 79.9% (3110/3893), branches 73.4% (626/853),
  functions 65.6% (145/221)**. App/lib/components excluding
  layouts: 84.7% / 73.7% / 66.4%. Weakest real files: master-data
  page 57.1% stmts, invoices page funcs 45.0%, invoice-detail page
  funcs 28.2% (11/39). 0% files are e2e helpers, configs, and
  layouts — correctly excluded from any gate. Vs 2026-11-18:
  80.7% / 72.9% / 65.3% (116 passed / 2 failed) — essentially flat;
  the suite grew 118 → 129 tests.
- **API (pytest-cov):** **89% total** (3,039 statements, 275
  missed, 922 branches, 131 partial) — full suite **314 passed,
  3 skipped, 0 failed, 227 warnings, 870.04 s**, measured
  2026-11-22 in the granted test slot. Vs 2026-11-18: total flat
  at 89%, suite grew 274 → 317 tests. `services/erp_posting.py`
  83% → 88% (re-check merged); `extraction/ocr.py` 80% → 72%
  (PaddleOCR + Tesseract paths unexecuted — neither engine
  installed in this `.venv`); `integrations/erp.py` still the
  lowest real module at 61%; financial core 88–100%.
  Full details in `docs/testing/COVERAGE-2026-11-22.md` §2.
- **Flakiness signals:** web oversize-upload timeout under
  coverage (same test family as the 2026-11-18 flake); API
  3 skips, all justified (paddleocr not installed; tesseract
  binary not installed; live hosted-bucket test skipped outside
  its opt-in run). No test is skipped in the web suite; no
  `xfail` markers in the API suite; the full API run showed no
  flakiness (314/0 in one run).
- **Gate recommendation (staged, see coverage report §6):** Stage 1
  (now): measure-only, publish the baseline, narrow web `include`
  to app/lib/components. Stage 2 (next release): warn-only floors —
  API total ≥ 85%, web app/lib/components stmts ≥ 80%, per-module
  floors on `services/exceptions.py`, `services/invoices.py`,
  `services/audit_log.py`. Stage 3 (only when Stage 2 holds for a
  release): fail CI below the floors. No gate is imposed by this
  workstream — a gate is a founder policy decision.

## 4. Performance review — 2026-11-22

Full report: `docs/testing/PERFORMANCE-2026-11-22.md`.

- **Production build (measured):** Next.js 15.5.29, compiled in
  72 s. First Load JS 104–194 kB per route (shared 103 kB);
  largest `/exceptions/[id]` 194 kB. No bloat red flag; no
  optimization proposed.
- **Lint/types (measured):** ruff clean, mypy clean (42 files),
  eslint clean, `tsc --noEmit` clean, all on `23d622d`.
- **OCR memory (from `docs/ocr-comparison.md`, 2026-11-15):**
  RapidOCR 652–693 MB peak, ~10 s/page; Tesseract 148 MB,
  ~2.6 s/page; extraction bounded by a 120 s request timeout
  (Tesseract subprocess 300 s). No defect proven; no optimization
  implemented.
- **Upload memory:** whole file read into memory (`file.file.read()`),
  bounded by the 10 MB cap — acceptable, no change.
- **CSV export:** capped at 10,000 rows, built in memory — the cap
  is the bound; no change.
- **DB indexes:** 9 indexes verified in migrations; list/detail
  queries are `LIMIT`ed; the fuzzy-duplicate index exists.
- **Docker image size:** no local image exists (`buildah images`
  empty); not measured locally — size must come from the
  docker-smoke CI job. Dockerfile analysis only (python:3.12-slim,
  `uv sync --frozen --no-dev`, non-root `appuser`, `/health`
  HEALTHCHECK).
- **API response times / query performance / server startup:**
  measured 2026-11-22 in the granted test slot (see §6):
  cold `uvicorn` startup 2.15 s to first `/health` ok; timed
  read-only GETs against seeded `ap_invoice_dev` (22 invoices),
  medians of 3 reps — `/api/v1/invoices` 0.017 s,
  `/api/v1/metrics/summary` 0.011 s, `/api/v1/exceptions`
  0.015 s, `/api/v1/invoices/export` 0.017 s (all 200; coldest
  rep under 40 ms). Full details in
  `docs/testing/PERFORMANCE-2026-11-22.md` §3a.
- **No optimization was implemented:** no measurement proved a
  defect with a guarding test. Scaling constraints are documented
  in the perf report (synchronous extraction, in-memory rate
  limiter, single-process, 10 MB upload cap, 10k export cap).

## 5. Sweep findings

Searched `apps/`, `scripts/`, `eval/` for TODO/FIXME, skips,
dead code, unused deps, broad excepts, suppressions, unbounded
ops, missing tenant filters, duplicated rules, inconsistent types,
E2E helper stability. Counts: **0 fixed, 9 deferred with reason,
12 false positives** (details below). No code was changed by this
workstream: no finding met the bar of "safest justified fix with a
failing test first".

### Deferred (with reason)

| ID | Finding | Reason deferred |
|---|---|---|
| S-01 | Local Postgres superuser password is a hardcoded literal in tracked `scripts/db-start.sh` + `scripts/db-migrate.sh` (same value in both) | Local-only cluster, not hosted; moving it to `.env` changes every provisioning script + the Makefile + the documented recovery path, and needs the founder's call on where the value lives. Flagged in SETUP §4a; value never reproduced. |
| S-02 | `httpx` declared in `apps/api/pyproject.toml` dependencies, zero imports in `src/` or `tests/` | Removal needs a lockfile regen + full suite to prove nothing imports it transitively; a dependency removal is not a docs-workstream change. Recommend removal on a code branch. |
| S-03 | `langchain-core` declared, zero imports in `src/` or `tests/` | Same as S-02. (LangGraph is used; `langchain-core` is not imported anywhere.) |
| S-04 | `hypothesis` in dev extras, zero test imports | Same as S-02/S-03 (dev dep; harmless but dead weight). |
| S-05 | Web oversize-upload test times out under v8 coverage instrumentation (`invoices.test.tsx`, 15 s timeout, 20,990 ms in coverage run 2; 3 failures in coverage run 1, 0 in the plain run) | Nondeterministic; a timeout bump could mask real slowness and is a test change for the web workstream. Recorded as a known flake with evidence; recommend raising that test's timeout or splitting the file. |
| S-06 | `render.yaml` says the frontend runs on Vercel; live service is Netlify, live API service name is `payablefix` (not `ap-invoice-api`) | File is a blueprint reference, not the live deploy; ARCHITECTURE §13 already warns about it. Fix belongs to whoever owns deployment docs. |
| S-07 | `docs/DEPLOYMENT.md` header says no production deployment exists (since 2026-11-16 there is one) | Outside this workstream's files; needs its owner. |
| S-08 | Dockerfile comment "lockfile-free pyproject" contradicts the `uv.lock` copy + `--frozen` | One-line comment; Dockerfile is outside this workstream's ownership. |
| S-09 | Fresh-cluster `initdb` procedure missing (`scripts/db-init.sh` never existed) | Procedure is unverified; writing untested setup steps would violate verification-before-completion. Recorded in SETUP §4b; needs a scratch-cluster validation (founder decision). |

### False positives (checked, no action)

| ID | Finding checked | Why it is fine |
|---|---|---|
| F-01 | 2 `pytest.mark.skipif`s | Justified: CI-only cluster check; hosted-bucket test skipped outside CI. |
| F-02 | 4 broad `except Exception` (+ `noqa: BLE001`) | Each justified in a comment: pdfplumber/pdfminer variance (extraction failure, not 500); `/health` must never raise; any extractor failure is an extraction failure; JWKS fetch failure falls back to a stale copy or fails closed (`Unauthenticated`). |
| F-03 | `subprocess.run` in `extraction/ocr.py` (Tesseract) | Bounded by a 300 s timeout; `TimeoutExpired` handled. |
| F-04 | SQL `SELECT`s without `tenant_id` on the same line | All carry `tenant_id = %s` on a continuation line (verified per query: `erp_posting.py:81`, `readonly.py:101/109/115`, `repo.py:82/122/156`). RLS + `FORCE RLS` is the backstop regardless. |
| F-05 | `SUPPORTED_CURRENCY` in two files | Not duplicated: defined once in `services/exceptions.py:36`, imported by `services/erp_posting.py:26` (M-2 unification done). |
| F-06 | No `ts-ignore` / `eslint-disable` / `console.log` in web `app/` + `lib/` | Clean. |
| F-07 | No `TODO` / `FIXME` / `XXX` / `HACK` markers in `apps/`, `scripts/`, `eval/` | Clean. |
| F-08 | No web `.skip()` tests | Clean. |
| F-09 | `jobs` table unused | Known and documented (ADR-006 dropped); not dead code to delete — the table is schema, and deletion would be a migration. |
| F-10 | `llm_calls` table empty / `integrations/llm/` absent | Known and documented (ADR-003: ladder not implemented). |
| F-11 | Settings PUT not range-validated | Known (Phase A F9), documented in API.md; a validation change is a behaviour change for another workstream. |
| F-12 | 422 validation errors keep FastAPI's default body, not the error envelope | Known gap (API.md §6), documented; changing it is a behaviour change for another workstream. |

## 6. Test-slot record

- Slot requested: `READY-TO-TEST: DOCS — …` (see coordinator log).
- Slot granted: 2026-11-22 ~03:00 PKT (this verification run;
  sole holder of the shared test DB + E2E ports — no other
  agent was testing).
- API coverage command + result: `cd apps/api &&
  TMPDIR=<worktree>/_bootstrap-logs/tmp PYTHONPATH=src
  .venv/bin/python -m pytest -q --cov=ap_invoice --cov-branch`
  → **314 passed, 3 skipped, 0 failed, 227 warnings,
  870.04 s; TOTAL 89%** (3,039 stmts, 275 missed, 922
  branches, 131 partial). Full log:
  `_bootstrap-logs/tmp/api-coverage-2026-11-22.log` (local
  scratch, not committed). Pre-checks: `check_test_env.py
  --db ap_invoice_test` exit 0; `ap_invoice.__file__` resolves
  to the worktree's own `src` with `PYTHONPATH=src`. Targeted
  rerun (identifying 2 of the 3 skips):
  `tests/unit/test_extraction_ocr.py` 14 passed, 2 skipped,
  29.14 s.
- Perf measurement commands + results: cold `uvicorn`
  (`PYTHONPATH=src .venv/bin/python -m uvicorn
  ap_invoice.main:app --host 127.0.0.1 --port 8000`, no
  `--reload`) → first `/health` 200 in **2.15 s**; one login as
  seeded demo approver (stub auth) 200 in 0.614 s; timed
  read-only GETs vs seeded `ap_invoice_dev` (22 invoices),
  3 reps each, medians — invoices 0.017 s, metrics/summary
  0.011 s, exceptions 0.015 s, export 0.017 s (all 200).
  Server log: `_bootstrap-logs/tmp/api-perf-server.log`;
  server stopped afterwards, port 8000 free. No writes, no
  hosted calls. Note: an early `pkill -f uvicorn` in the probe
  matched the probing shell's own command line and SIGTERMed
  it; the server was restarted cleanly by PID afterwards —
  no data impact.
- Slot released: `TEST-SLOT-RELEASED: DOCS` with this report.

## 7. Founder decisions needed

1. **Fresh-cluster `initdb` procedure (S-09):** authorize validating
   the scratch-cluster procedure and writing it into SETUP.md, or
   accept the gap (a new developer cannot set up from the docs
   alone on a fresh machine).
2. **Local superuser password in tracked scripts (S-01):** authorize
   moving it to `.env` (touches `db-start.sh`, `db-migrate.sh`,
   Makefile, recovery docs), or accept it as local-only.
3. **Coverage gates:** Stage 1 (measure-only) is done here; Stages
   2–3 (warn-only, then fail CI) need a founder policy decision —
   see `docs/testing/COVERAGE-2026-11-22.md` §6.
4. **Branch-protection for the docker-smoke gate** (already owed
   from RC-3; restated here because TESTING §11 now documents the
   gate as mandatory-by-procedure only).
5. **Merge of this branch** (`work/27pct-docs-metrics`) — docs-only
   plus no code changes; no PR opened (per brief: push branch only).

## 8. Limitations

- API coverage + server-side perf numbers are now measured
  (§3, §4, §6): full suite 314 passed / 3 skipped / 0 failed,
  89% total; cold startup 2.15 s; GET medians 11–17 ms. The
  2026-11-18 API baseline is cited in the coverage report only
  as history for comparison.
- E2E was not re-run (27 min, shared ports; RC-3 package cites
  38/39 + login 5/5 + retry-proof 5/5, effectively 39/39).
- Eval harness was not re-run; eval figures cited are the
  2026-11-15 reports (`eval/reports/2026-11-15.md`,
  `eval/reports/rw/2026-11-15.md`).
- Docker image size was not measured locally (no image exists;
  `buildah images` empty).
- Hosted state was not re-verified live (counts, deploys) beyond
  the RC-3 release package figures cited in §1b; no hosted
  financial actions were performed (hold in force).
- The overhaul branch (`docs/overhaul` @ `c17cd02`, draft PR #6)
  rewrites the same six docs. If PR #6 merges, this branch will
  conflict with it; the coordinator should decide which branch is
  the docs vehicle (this branch is the RC-3-current one).
