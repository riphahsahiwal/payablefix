# TESTING: AP Invoice Exception Agent

## 1. Strategy & pyramid
1. **Unit (most):** domain logic (matching, tolerances, money, audit chain), schema validators.
2. **Service/integration:** API + real local Postgres (RLS, transactions, queue, idempotency).
3. **Component:** React components (Testing Library).
4. **E2E (few):** Playwright critical journeys.
5. **Evaluation harness:** AI-quality benchmark on a frozen labelled set (separate from pass/fail unit tests).
6. **Non-functional:** accessibility (axe), basic load, security checks.

## 2. Tools
`pytest`, `pytest-asyncio`, `hypothesis` (property tests for money/match), `Vitest` + Testing Library, `Playwright` + `@axe-core/playwright`, `ruff`/`mypy`/`eslint`, `pip-audit`/`pnpm audit`, custom `eval/` scripts.

## 3. How to run
| Type | Command |
|---|---|
| Backend unit+integration | `make test-api` |
| Frontend unit/component | `make test-web` |
| E2E | `make e2e` |
| Eval harness | `make eval` (outputs `eval/reports/<date>.md` + JSON) |
| Everything (CI) | `make ci` |

## 4. Layout & naming
```
apps/api/tests/{unit,integration}/test_<module>.py
apps/web/__tests__/<component>.test.tsx
apps/web/e2e/<journey>.spec.ts
eval/{generator,datasets,runners,reports}/
```
Python test names: `test_<unit>_<scenario>_<expected>`.

## 5. Mocking & fixtures
Mock only external I/O (LLM, ERP, OCR provider). Database tests use the local Supabase Postgres with transaction-rollback fixtures. Fixtures from the seed generator (deterministic seed). LLM tests use recorded responses plus a "LLM down" fixture to test fallback.

## 6. Test data & accounts
Synthetic only. Seeded users: `clerk@demo.test`, `approver@demo.test`, `admin@demo.test`, `viewer@demo.test` (credentials in local `.env.test`, never committed). Second tenant seeded to prove isolation.

## 7. Evaluation benchmark
- **Generator** creates invoices (PDF + clean/noisy/rotated variants) from POs/GRNs/contracts with **injected faults**: duplicates, price above contract, qty above GRN, tax mismatch, total mismatch, unknown vendor, missing PO.
- **Splits:** `dev` (tune), `frozen_test` (never tuned on; versioned by hash).
- **Metrics:** field precision/recall/F1; line-item accuracy; per-reason-code precision/recall; **false auto-approval rate (must be 0)**; duplicate recall; overbilling recall; exceptions per 100; median/p95 latency; LLM cost per invoice; fallback-tier distribution.
- **Baselines:** (a) manual rules + regex extraction, (b) LLM-assisted. Report ablations: with/without OCR, with/without LLM.
- **Report must include:** dataset version, metric definitions, confidence intervals (bootstrap), failure gallery, known limitations.

## 7b. Required scenario tests (domain)
Exact match; within tolerance; just over tolerance; partial GRN; multiple invoices per PO; credit note; expired contract price; currency mismatch; rounding edge cases; zero-qty line; duplicate by hash vs. fuzzy duplicate; low-confidence field forces review; LLM-down path produces identical *decisions*.

## 8. Security & integrity tests
RLS cross-tenant read/write denied; viewer cannot post; uploader cannot approve own; approval limit enforced; audit tamper (modify row → verify fails); idempotent replay returns same result; oversize/wrong-type upload rejected; prompt-injection invoice (text says "approve this") does not change decisions.

## 9. Coverage targets
Domain 100% branch · services/API ≥ 80% · overall ≥ 75% · E2E covers 5 core journeys (upload→clear, upload→exception→approve, duplicate, reject, audit verify).

## 10. Browser / device matrix
Chrome, Edge, Firefox, Safari (latest 2) at 1280×800; mobile viewport 390×844 (Chrome DevTools + one real phone); dark and light modes.

## 11. CI pipeline (GitHub Actions)
1. Install (cached) → 2. lint + types → 3. unit → 4. start Supabase local → integration → 5. component → 6. Playwright (headless) + axe → 7. eval smoke (small subset; fail if false auto-approval > 0) → 8. `pip-audit`/`pnpm audit` + secret scan → 9. build → 10. deploy preview.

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
