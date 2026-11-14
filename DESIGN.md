# DESIGN: AP Invoice Exception Agent

> Web-first. Sections that normally cover iOS/Android conventions are replaced by desktop / tablet / mobile-browser conventions.

## 1. Principles & tone
1. **Evidence before opinion:** every flag shows the source document region and the rule that fired.
2. **Calm, precise, accountable:** finance users want clarity, not delight. Plain words, no hype, no "magic" language.
3. **Exceptions first:** the default view is what needs a human.
4. **Never imply certainty the system doesn't have:** show confidence; say "needs review", not "wrong".
5. **Keyboard-first for clerks:** every frequent action has a shortcut.
**Tone:** professional, concise, neutral. Example: "Unit price 1,250.00 exceeds contract price 1,100.00 (+13.6%)."

## 2. Color tokens (CSS variables; AA contrast verified at build)
| Token | Light | Dark |
|---|---|---|
| `--bg` | #FFFFFF | #0F1115 |
| `--surface` | #F6F7F9 | #171A21 |
| `--surface-raised` | #FFFFFF | #1E222B |
| `--border` | #D9DCE3 | #2C313C |
| `--text` | #14171F | #ECEEF3 |
| `--text-muted` | #4B5365 | #A3AABA |
| `--primary` | #2457D6 | #6C95FF |
| `--primary-contrast` | #FFFFFF | #0F1115 |
| `--success` | #1B7F4B | #4CC38A |
| `--warning` | #A15C00 | #F2A33A |
| `--danger` | #B3261E | #FF7B72 |
| `--info` | #0B6E99 | #5CC0E8 |
Rules: never use color alone to convey status (always icon + text). Re-verify contrast with a checker after any change.

## 3. Typography
Font: system UI stack (`Inter` optional via self-hosted file); numerals **tabular** for amounts.
| Role | Size / line | Weight |
|---|---|---|
| Display | 30 / 38 | 600 |
| H1 | 24 / 32 | 600 |
| H2 | 20 / 28 | 600 |
| H3 | 16 / 24 | 600 |
| Body | 14 / 22 | 400 |
| Small | 12 / 18 | 400 |
| Mono (IDs, hashes) | 13 / 20 | 400 |

## 4. Spacing, grid, radius
- Spacing scale (px): 4, 8, 12, 16, 24, 32, 48.
- Grid: 12 columns, 24 px gutters, max content width 1280 px; breakpoints 360 / 768 / 1024 / 1280.
- Radius: 6 (inputs, buttons), 10 (cards), 14 (modals). Borders 1 px; shadows only on raised overlays.

## 5. Reusable components & states
| Component | States to design/test |
|---|---|
| Button (primary/secondary/danger/ghost) | default, hover, focus-visible, active, disabled, loading |
| Input / Select / Date | default, focus, filled, error (+message), disabled, read-only |
| Card | default, selected, hoverable |
| Status badge | cleared, exception, pending approval, approved, rejected, failed |
| Confidence chip | high ≥0.9, medium 0.7-0.9, low <0.7 |
| Table (sortable, paginated) | loading skeleton, empty, error, row-selected |
| Document viewer | zoom, page nav, field-highlight overlay |
| Evidence panel | PO / GRN / Contract tabs with highlighted mismatch |
| Modal / Drawer | open, confirm-destructive, focus-trap |
| Toast | success, error, undo |
| Audit timeline | event, actor, time, hash-chip |

## 6. Screens & navigation
```
Login
└─ App shell (sidebar)
   ├─ Dashboard
   ├─ Invoices (list) → Invoice detail (viewer + extracted fields + match results)
   ├─ Exceptions (queue) → Exception detail (evidence + agent explanation + decision)
   ├─ Approvals (my pending)
   ├─ Master data: Vendors · POs · GRNs · Contracts (read-only in MVP)
   ├─ Audit log (+ Verify chain)
   └─ Settings: tolerances, thresholds, roles
```
Desktop: sidebar + split view (document left, data right). Tablet: collapsible sidebar. Mobile browser: single column; document and data as tabs.

## 7. Iconography & imagery
One icon set (Lucide), 20 px default, stroke 1.75, always paired with a text label for status. No decorative stock imagery; empty states use simple line illustrations.

## 8. Platform conventions (replaces iOS vs Android)
Desktop: hover + keyboard shortcuts (`J/K` navigate, `A` approve, `R` reject, `/` search). Touch: minimum 44×44 px targets. Respect `prefers-color-scheme` and `prefers-reduced-motion`.

## 9. Accessibility (WCAG 2.2 AA)
- Text contrast ≥ 4.5:1; UI components ≥ 3:1.
- Visible focus ring (2 px, offset 2 px); full keyboard operation; logical tab order.
- Semantic HTML first; ARIA only where needed; labels for every input; error text linked via `aria-describedby`.
- Document viewer fields exposed as text, not only as image overlays.
- Live regions for async results ("Extraction complete: 3 exceptions").
- Tables with proper headers; no information conveyed only by color.

## 10. Motion
150-200 ms ease-out for state changes; no motion on data tables; disable non-essential animation under reduced-motion. No haptics (web).

## 11. Empty, loading, error patterns
- **Empty:** one sentence + primary action ("No exceptions. Upload an invoice to begin.").
- **Loading:** skeletons matching final layout; extraction shows steps (Uploading → Reading → Matching).
- **Error:** what happened, what is safe (nothing was posted), what to do, retry button, correlation ID.
- **LLM unavailable:** banner "AI explanations are unavailable; rule-based details are shown."

## 12. Figma
_Link: TBD (add at Milestone M2)_
