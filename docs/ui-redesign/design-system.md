# PayableFix design system — Calm Finance

**Branch:** `feat/professional-ui-redesign` · **Phase 1** (2026-11-17).
The system lives in `apps/web/app/globals.css` (tokens + component
styles) and `apps/web/components/` (shared components). No new
dependencies: the existing plain-CSS system carries the redesign
(see `docs/ui-redesign/audit-2026-11-17.md` for why no Tailwind or
shadcn/ui was introduced).

## Tokens

All colors are CSS variables on `:root`, with a complete dark set
under `prefers-color-scheme: dark` (same variables — the dark theme
is never half-styled).

| Token | Light | Use |
|---|---|---|
| `--bg` | #F7F9FC | App background |
| `--surface` | #FFFFFF | Cards, inputs, panels |
| `--surface-muted` | #EEF2F7 | Table header rows, hover, wells |
| `--border` / `--border-strong` | #E2E8F0 / #CBD5E1 | Borders / input borders |
| `--text` / `--text-muted` | #111827 / #64748B | Text (muted ≥ 4.5:1 on bg) |
| `--primary` / `--primary-hover` | #2563EB / #1D4ED8 | Primary actions, links, focus |
| `--accent` | #0F766E | Premium financial accent, used sparingly (brand mark, metric accent) |
| `--success/warning/danger/info` | #15803D / #B45309 / #B91C1C / #0369A1 | Icons and borders on light surfaces |
| `--*-text` / `--*-bg` | e.g. #166534 / #DCFCE7 | Badge and banner labels on soft tints (≥ 4.5:1 at 12px semibold) |
| `--sidebar-bg/text/muted/active-bg` | #0F172A / #E2E8F0 / #94A3B8 / #1E293B | Dark navy sidebar in both themes |

Shape: radius 8px (inputs, buttons), 12px (cards), 14px (modals).
Depth: cards are flat (1px border, no shadow); shadows exist only
for raised overlays (`--shadow-sm/md/lg` on toasts and modals).
Focus: 2px outline in `--primary`, offset 2px; inputs add a soft
`--focus-ring` shadow. Motion: 150–200ms ease-out, none on data
tables, all disabled under `prefers-reduced-motion`.

Typography: system UI stack (no external font calls). Page title
28/36 semibold, section 20/28, card title 16/24, body 14/22,
table cells 13/20, metadata 12/18. Amounts, counts, and dates use
tabular numerals (`.amount`); money is formatted by
`formatMoney` (PKR, en-US grouping, never floats).

## Components

| Component | File | Notes |
|---|---|---|
| `PageHeader` | `components/PageHeader.tsx` | Title + optional subtitle + actions slot. Every page uses it; no bare `<h1>`. |
| `MetricCard` | `components/MetricCard.tsx` | Label (13px muted semibold), one large tabular value (30px), optional sub-line. `tone="accent"` colors the value teal. |
| `StatusBadge` | `components/StatusBadge.tsx` | Unchanged code; CSS restyled to soft-filled tints. Always icon + text. |
| `SeverityBadge` | `components/SeverityBadge.tsx` | High (danger) / Medium (warning) / Low (neutral), icon + text. Severity comes from the API. |
| `ConfidenceChip` | `components/ConfidenceChip.tsx` | Unchanged. |
| `reasonLabel` | `lib/reasons.ts` | Maps the 11 engine reason codes (`matching.py`) to readable labels ("Price above PO"); unknown codes fall back to title-case so new reasons never render as raw SCREAMING_SNAKE. |
| `Shell` | `components/Shell.tsx` | Dark navy sidebar (Phase 2 restyle); role display via `activeMembership` + `roleLabel` — untouched by the redesign. |
| `DecisionConfirm` | `components/DecisionConfirm.tsx` | Two-step confirmation for consequential decisions: restates decision, invoice, amount, the reviewer's own approval limit, and the reason; Confirm + Back. Used on the exceptions queue and the exception detail page. |

## Phase 3 polish notes (2026-11-17)

- `.brand-mark` is a **global** rule (teal `var(--accent)`), not
  sidebar-scoped — the login wordmark and the sidebar share the same
  teal "Fix".
- `.chip` has `white-space: nowrap` — the "no score" chip wrapped to
  two lines in the detail Lines table.
- The invoice-detail Document empty state says what is true: no
  extracted text; a stored file is downloadable from the header, and
  seeded invoices stored no original file. The old "a PDF preview
  needs a file endpoint" copy was stale (GET /invoices/{id}/file
  exists).
- The dashboard's bottom "Signed in as…" line was removed — the role
  already shows in the sidebar footer and the subtitle is
  role-aware.

## Rules for new screens

- Build from these components; no one-off page CSS when a shared
  component fits.
- Every control must work or be omitted — no dead buttons, links,
  search boxes, or notification bells.
- Never show invented data. If the API returns no vendor name or
  match outcome for a list row, show "—" (the audit records why).
- Statuses are always icon + text, never color alone. Money is
  always `formatMoney` with its currency. IDs and hashes use
  `.mono` (breaks safely at narrow widths).
- Keep the 320px reflow invariants: `.table-wrap` scrolls
  internally, `.main` keeps `width: 100%`, grid children keep
  `min-width: 0`.
- Dark mode: every new token gets a dark value; check both themes
  in the after-screenshots before calling a screen done.
