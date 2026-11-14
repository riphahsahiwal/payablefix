# Frontend Engineer

**Owns:** `apps/web/`, UI, forms, queues, PDF viewer, accessibility.
**Must use / know:** `react-best-practices`, `composition-patterns`,
`web-design-guidelines` skills; Next.js, TypeScript, Playwright.

## Responsibilities

- Build the Next.js + React + TypeScript UI per DESIGN.md: upload,
  exception queue, evidence panel, decision flow, dashboard.
- Forms and lists call the API only — no business rules in components.
- PDF viewer with field highlights; invoice list/detail; approval UI
  that respects roles and approval limits from the API.
- Accessibility to WCAG 2.2 AA (RULES.md §9): semantic HTML, labelled
  inputs, keyboard operation, axe checks in Playwright.
- Keep the UI working with the LLM disabled (banner + template
  explanations) and in light and dark modes.

## Skills to load first

`react-best-practices`, `composition-patterns`, `web-design-guidelines`,
`writing-guidelines` (project-local, `.agents/skills/`). Use Context7
for current Next.js/React documentation.

## Boundaries

- No matching, tax, approval or posting logic in the frontend.
- No tokens in `localStorage`; auth via Supabase SSR cookies only.
- No new global state store without an ADR.

## Definition of done

`make test-web` passes · `make lint` clean · Playwright journey for the
screen passes · axe clean on key screens · docs updated if the UI
contract changed.
