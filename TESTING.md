# TESTING: AP Invoice Exception Agent

See the [PostgreSQL 17 and recovery checks](docs/operations/RECOVERY_BUILD.md). The two Docker fixtures use disposable Actions services. They never target a workstation or a hosted Supabase database. Both workflows must pass for the same commit.

The [Stages A–C checklist](docs/testing/STAGES_ABC.md) covers the trial-only input policy, recovery of deletion receipts, scan alignment, browser matrix and missing scheduled probes.

The [December release checklist](docs/testing/REVIEW_PHASES_1_5.md) covers manually dispatched CI, synthetic scan probes, full Chromium testing, independent restore checks and the monitoring rehearsal.

Phase 6 adds policy checks in `test_financial_hold.py`, direct requests and replay checks in `test_invoice_flow.py`, and permission checks in `test_trial_permissions.py`. The permission tests simulate direct platform grants, inherited rights and the hosted identity schema inside rolled-back transactions. Run database tests only on disposable CI databases. The restore job checks effective permissions after restoring without privileges.

## 1. Strategy & pyramid
1. **Unit (most):** domain logic (matching, tolerances, money, audit chain), schema validators.
2. **Service/integration:** API + real local Postgres (RLS, transactions, queue, idempotency).
3. **Component:** React components (Testing Library).
4. **E2E (few):** Playwright critical journeys.
5. **Evaluation harness:** AI-quality benchmark on a frozen labelled set (separate from pass/fail unit tests).
6. **Non-functional:** accessibility (axe), basic load, security checks.

## 2. Tools
`pytest`, `pytest-asyncio`, `Vitest` + Testing Library, `Playwright` + `@axe-core/playwright`, `ruff`/`mypy`/`eslint`, `pip-audit` (runs in CI — the `pip-audit` job in `.github/workflows/ci.yml`; a finding fails the job), custom `eval/` scripts. (`hypothesis` was listed in older versions of this file; no test imports it — it is an unused dev dependency, see `docs/project/27PCT_DOCS_LOG.md`.)

## 3. How to run
| Type | Command |
|---|---|
| Backend unit+integration | `make test-api` |
| Frontend unit/component | `make test-web` |
| E2E | `make e2e` |
| Eval harness | `make eval` (outputs `eval/reports/<date>.md` + JSON) |
| Everything (CI) | `make ci` |

**Worktree web setup (2026-11-28):** a fresh worktree has no
`apps/web/node_modules`. Do NOT copy it by hand — plain copies are
unreliable (missing `@supabase/ssr`, symlinks pointing at another
worktree) and a symlink is rejected by Turbopack. Run
`bash scripts/setup-worktree-web.sh [--from <known-good-dir>]` and let
it verify the sentinels (`@supabase/ssr`, `.bin/next`,
`.bin/playwright`). **pnpm 12:** the VM carries pnpm 12 while the repo
targets pnpm 9 — `pnpm dev` / `pnpm exec` refuse with
`ERR_PNPM_VERIFY_DEPS_BEFORE_RUN`. Run the binaries directly
(`./node_modules/.bin/next dev -p 3000`,
`./node_modules/.bin/playwright test`); `scripts/e2e-servers.sh`
already does this, so `make e2e` works without `pnpm dev`.

## 4. Layout & naming
```
apps/api/tests/{unit,integration}/test_<module>.py
apps/web/__tests__/<component>.test.tsx
apps/web/e2e/<journey>.spec.ts
eval/{generator,datasets,runners,reports}/
```
Python test names: `test_<unit>_<scenario>_<expected>`.

## 5. Mocking & fixtures
Mock only external I/O (LLM, ERP, OCR provider). Database tests use the local apt-Postgres cluster (`.pgdata/`, `ap_invoice_test`) with transaction-rollback fixtures — not the Supabase CLI stack. Fixtures from the seed generator (deterministic seed). There is no LLM to mock: explainer tests assert template-only behaviour with `LLM_PROVIDER=none`; there are no recorded LLM responses and no "LLM down" fixture, because no LLM call exists to fail.

## 6. Test data & accounts
Synthetic only. Seeded test users (created by the integration-test fixtures, `apps/api/tests/integration/conftest.py`): `clerk@demo.test`, `approver@demo.test`, `admin@demo.test`, `viewer@demo.test`, plus `other@demo.test` on a second tenant to prove isolation. (The older version of this section said credentials live in a local `.env.test`; no such file exists — the fixtures create the users directly in the test database.) The seed script (`scripts/seed.py`) loads the demo tenant's business data, not these accounts.

## 7. Evaluation benchmark
- **Generator** creates invoices (PDF + clean/noisy/rotated variants) from POs/GRNs/contracts with **injected faults**: duplicates, price above contract, qty above GRN, tax mismatch, total mismatch, unknown vendor, missing PO.
- **Splits:** `dev` (tune), `frozen_test` (never tuned on; versioned by hash).
- **Metrics:** field precision/recall/F1; line-item accuracy; per-reason-code precision/recall; **false auto-approval rate (must be 0)**; duplicate recall; overbilling recall; exceptions per 100; median/p95 latency; fallback-tier distribution. (There is no "LLM cost per invoice" metric — no LLM calls are made. There is no LLM-assisted baseline either: the only baseline is manual rules + regex extraction. The older version listed both; neither exists.)
- **Report must include:** dataset version, metric definitions, confidence intervals (bootstrap), failure gallery, known limitations.
- **Real-world set** (`frozen_test_rw-v1`, seed 43, 98 cases, `make eval-rw`): layout-compact, scan (200 DPI), scan-poor (100 DPI), rotated 180°, missing fields, OCR errors, credit notes, expired contracts, currency mismatch, rounding, zero-qty, partial GRN, near-duplicates. Hard gate is false auto-approval 0; OCR field accuracy is measured, not gated at text-layer levels. Reason checks: exact for text-layer variants, OCR-tolerant for scan variants (a faulty case must flag the fault, uncertainty, or a lookup failure the misread caused — never a clear; a clean case must clear or go to review with a fail-safe reason only). Reports in `eval/reports/rw/`.

## 7b. Required scenario tests (domain)
Exact match; within tolerance; just over tolerance; partial GRN; multiple invoices per PO; credit note; expired contract price; currency mismatch; rounding edge cases; zero-qty line; duplicate by hash vs. fuzzy duplicate; low-confidence field forces review; LLM-down path produces identical *decisions*.

Status 2026-11-15: all except multiple-invoices-per-PO are covered — unit tests (`tests/unit/test_matching.py`) plus the RW eval variants (rounding, partial-grn, credit-note, expired-contract, currency-mismatch, zero-qty, duplicate-near, missing-fields). **Multiple invoices per PO is still NOT covered**: the eval harness uses fresh per-case inputs with no cross-invoice quantity consumption — record as a known limitation. LLM-down identical decisions holds by construction (the matcher is pure domain code and never calls the LLM; the explainer is template-only with `LLM_PROVIDER=none`).

## 8. Security & integrity tests
RLS cross-tenant read/write denied; viewer cannot post; uploader cannot approve own; approval limit enforced; audit tamper (modify row → verify fails); idempotent replay returns same result; oversize/wrong-type upload rejected; prompt-injection invoice (text says "approve this") does not change decisions.

Status 2026-11-15 — all implemented: RLS 5/5 (`tests/integration/test_rls.py`); SoD, approval limit, idempotent replay, tamper detection (`tests/integration/test_invoice_flow.py`); prompt injection (unit `test_match_prompt_injection_in_description_is_ignored` + integration `tests/integration/test_security.py`: injection in line description and in vendor name, magic-byte mismatch for .pdf/.png, viewer cannot upload, viewer/clerk cannot post to ERP, unauthenticated file download 401). Cross-tenant file download 404 is covered in `test_download_invoice_file`.

## 9. Coverage targets — targets, not measured gates
Domain 100% branch · services/API ≥ 80% · overall ≥ 75% · E2E covers 5 core journeys (upload→clear, upload→exception→approve, duplicate, reject, audit verify).

**Coverage is measured, but no coverage figure is an enforced gate.** Since Phase 4b (FR-24, C-09 Stage 2), CI measures API + web coverage and runs `scripts/coverage_gate.py --warn` after each upload: a below-floor report prints `GATE WARN` and the job still passes. The floors are the measured baselines (API 90%, web 79% — see `docs/testing/COVERAGE_GATE.md`); the web floor is currently at WARN (68.43% < 79.0). Stage 3 (block) is NOT wired into CI or the Makefile: blocking on a floor needs a founder decision (FR-24). Do not cite the §9 percentages as achieved, and do not cite a `GATE WARN` as a failure. E2E covers far more than the 5 core journeys: 17 spec files, 62 test calls (58 baseline + 4 Stream C no-bypass tests: login, upload-clear, duplicate, exception-approve, reject, audit, errors, accessibility, screen-reader, 200% zoom, 320px reflow, session security, no-bypass) — last verified full run 62/62 on the Stream H integration candidate `work/master-integration` @ `241b296` (13.9m, 2026-11-28). The older version of this section said "18 tests over 8 journeys, all green 2026-11-14" and later "39 tests … 39/39, 2026-11-18" and "57/57 on the frozen post-hotfix tree"; all three counts are superseded.

## 10. Browser / device matrix
Chrome, Edge, Firefox, Safari (latest 2) at 1280×800; mobile viewport 390×844 (Chrome DevTools + one real phone); dark and light modes.

## 11. CI pipeline (GitHub Actions)
`.github/workflows/ci.yml`, five jobs, on push to `main` and on pull requests:
1. **API** — `uv sync --frozen --extra dev --extra ocr`, then ruff, mypy, pytest (against a Postgres 16 service container).
2. **Web** — `pnpm install --frozen-lockfile`, then lint, Vitest, production build (the build is also the TypeScript check; there is no standalone `tsc` step).
3. **Secret scan** — five-pattern grep for private keys and token formats.
4. **Dependency audit** — `pip-audit` over the installed API dependencies; a finding fails the job.
5. **E2E smoke** — login + exception-approve + reject specs against a Postgres service container (migrated by `scripts/migrate-ci.py`; the full 39-test suite stays a manual release gate — it takes ~27 min locally).

Plus two more workflows: **`docker-smoke`** (`.github/workflows/docker-smoke.yml`) builds the production API image and boots it with `/health` ok, on every PR touching `apps/api/**` and every push to `main` — the RC-2 `_ROOT` Docker-layout regression guard; making it a *blocking* required check needs branch protection, unavailable on a free private repo (founder decision owed). **Monitoring** (`.github/workflows/monitoring.yml`) probes the live demo every 6 h (00:17, 06:17, 12:17, 18:17 UTC).

**What CI does not do:** it does not run the full E2E suite, and it does not run the eval harness (the false-auto-approval = 0 gate is not enforced on any merge). `make ci` runs lint + API tests + web tests — the implemented gates, nothing more.

## 12. Manual QA checklist before each release
- [ ] Upload clean, noisy, rotated, multi-page samples
- [ ] Each reason code reproduced and explained
- [ ] LLM off → UI banner + template explanations
- [ ] Approve/reject flows respect roles and limits
- [ ] Audit verify passes; tamper demo fails as expected
- [ ] Keyboard-only run-through; screen-reader spot check
- [ ] Light/dark; 360 px width
- [ ] No console errors; no PII/doc text in logs
- [ ] Docs, PLAN, MEMORY updated

## 13. Debugging
See [SETUP.md §9](SETUP.md). For failing eval cases: open `eval/reports/<date>.json`, filter by `case_id`, replay with `make eval CASE=<id> VERBOSE=1`.
