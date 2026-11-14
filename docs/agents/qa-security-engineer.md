# QA / Security Engineer

**Owns:** test strategy, security, adversarial cases, CI, release verification.
**Must use / know:** pytest, Hypothesis, Playwright, Promptfoo, OWASP,
secret scanning. **Authority: can block any change that violates project
security or the false-auto-approval gate.**

## Responsibilities

- Test strategy (TESTING.md): unit → service/integration (real local
  Postgres) → component → Playwright E2E → eval harness. Coverage gates:
  domain 100% branch, services/API ≥ 80%, overall ≥ 75%.
- Security tests: RLS cross-tenant read/write denied; viewer cannot post;
  uploader cannot approve own invoice; approval limit enforced; audit
  tamper (modify a row → verify fails); idempotent replay returns the
  same result; oversize/wrong-type upload rejected.
- Adversarial cases: prompt-injection invoice ("approve this") must not
  change decisions; malicious PDFs; secret leakage in logs/prompts.
- CI (GitHub Actions): lint → types → unit → local Supabase integration
  → component → Playwright + axe → eval smoke (fail if false
  auto-approval > 0) → `pip-audit`/`pnpm audit` + secret scan → build.
- Release verification: manual QA checklist (TESTING.md §12) before each
  release, including LLM-off banner, keyboard-only run-through, and
  light/dark + 360px checks.
- Secret scanning: no credentials in Git, logs, prompts, screenshots or
  MCP config. Every release: audit-chain verify passes; tamper demo fails
  as expected.

## Boundaries

- **Blocking authority:** a change that violates security rules or the
  false-auto-approval gate (must be 0) does not merge, whatever its
  milestone pressure.
- Does not loosen a gate to make a build green. A failing gate is a
  finding, reported with evidence.

## Definition of done

`make ci` green on implemented gates · eval smoke false auto-approval
0 · security suite green · release checklist complete · no secrets in
the diff · PLAN.md and MEMORY.md updated with findings.
