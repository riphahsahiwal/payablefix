# RULES: Engineering Standards

## 1. Coding standards
- **Python:** 3.12, `ruff` (lint + format), `mypy --strict` on `domain/` and `services/`. Max function length ~40 lines; max file ~400 lines. Names: `snake_case` functions/vars, `PascalCase` classes, `UPPER_SNAKE` constants.
- **TypeScript:** `strict: true`, ESLint + Prettier (single quotes off, semicolons on, 100 cols). `camelCase` vars, `PascalCase` components, `kebab-case` files.
- **Money:** only `Decimal` / `numeric`; construct from strings, never floats. Currency always travels with amount.
- **No business logic** in routers, React components or SQL triggers (except audit protection).
- **Domain layer is pure:** no I/O, no clock/random (inject them), no LLM.

## 2. Commit & branching
- Trunk-based with short-lived branches: `feature/<id>-slug`, `fix/<id>-slug`, `chore/...`, `docs/...`.
- **Conventional Commits:** `feat(match): add contract price check`, `fix(api): reject oversize upload`.
- PRs ≤ 400 changed lines where possible; squash-merge; PR template includes checklist (tests, docs, migration, RLS). Exception: `docs/operations/RELEASE_CHECKLIST.md` §6 requires a **merge commit (not squash)** when the branch contains a `[skip netlify]` docs commit — a squash would carry the marker into the merge and skip the release deploy.

## 3. Documentation standards
- Public functions/classes: docstring (Python) / TSDoc (TS) stating purpose, inputs, errors.
- Inline comments explain *why*, not *what*.
- Any architectural decision → ADR in `docs/adr/`. Any gotcha → [MEMORY.md](MEMORY.md).
- API changes update OpenAPI + [API.md](API.md) in the same PR.

## 4. Dependency management
- Pin exact versions (`uv`/`pip-tools` lockfile; `pnpm-lock.yaml`).
- Before adding a package: need justified in PR, licence checked (permissive preferred), maintenance and download health checked, no overlap with existing deps.
- **New releases:** prefer versions at least two weeks old; run `pip-audit` / `pnpm audit` in CI.
- No second vector DB, no second queue, no second ORM.

## 5. Error handling
- Backend: raise typed domain errors (`DomainError` subclasses) → mapped to the standard error envelope in one place (API layer).
- **Domain functions never raise for expected business outcomes**; they return result objects (`Exception findings`).
- Never swallow exceptions; never `except Exception: pass`.
- External calls: timeout + bounded retry + circuit breaker; non-idempotent calls need an idempotency key.
- UI: error boundary per route; show safe-state message + request ID; no raw stack traces.
- Every error log carries `request_id`, `tenant_id`, `error_code`.

## 6. Logging & observability
- Structured JSON logs, levels: `DEBUG` dev only, `INFO` lifecycle events, `WARN` degraded paths (fallback used), `ERROR` failures.
- **Never log:** document contents, full invoice text, tokens, API keys, personal data. Log IDs, hashes, counts, durations.
- Every LLM call logs model, tokens, latency, cache hit, fallback tier.
- Trace ID propagates web → API → worker → agent.

## 7. Security rules
- Parameterised queries only; tenant filter in every repo method; RLS on every table.
- Secrets only via env; never commit `.env`; CI secret scan blocks merges.
- Invoice/document text is **untrusted input** to the LLM; LLM output is parsed to schemas; LLM has no write tools.
- Uploads: allow-list type, verify magic bytes, size cap.

## 8. Testing rules
- Domain: 100% branch coverage on match engine, tolerances, money, audit chain.
- Services/API: ≥ 80% line coverage; overall ≥ 75% gate in CI. **These are targets, not an enforced gate:** coverage is measured and Stage 2 warn runs in CI, but Stage 3 (block) is NOT wired — blocking needs a founder decision (FR-24; see TESTING.md §9 and `scripts/coverage_gate.py`). Do not cite the percentages as enforced or achieved.
- Naming: `test_<unit>_<scenario>_<expected>` (Python); `*.spec.ts` (E2E/unit TS).
- **Mock only external I/O** (LLM, ERP, OCR, email). Never mock the database in integration tests; use the local Supabase/Postgres.
- Any bug fix starts with a failing regression test.
- A change touching extraction, rules or prompts must run the **eval harness** and report deltas; the *false auto-approval rate must stay 0*.

## 9. Accessibility rules
- Semantic HTML first; ARIA only to fill gaps; all inputs labelled.
- Contrast ≥ 4.5:1 text, 3:1 UI; never color-only status.
- Full keyboard operation; visible focus; modals trap focus and restore it.
- Automated check (axe) in Playwright on key screens; manual screen-reader pass before each milestone demo.

## 10. AI/LLM rules
- Prompts are inline in `apps/api/src/ap_invoice/agent/explainer.py` (there is no separate `agent/prompts/` directory); changes require eval run.
- Explanations may cite only values present in the evidence bundle; validator rejects unseen numbers.
- Free-tier or hosted endpoints: **synthetic data only** (enforced by `tenants.is_synthetic`).
