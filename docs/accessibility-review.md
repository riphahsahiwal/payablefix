# Accessibility review — manual pass (Phase 2 P4, 2026-11-15)

A manual accessibility review of the web app, run against the local
dev servers (API :8000 + web :3000). This is the review Priority 4
asked for: automated axe plus a real keyboard pass, not axe alone.

## Method

- **Automated:** `@axe-core/playwright` on login, dashboard, invoices,
  invoice detail, exceptions — first at all impacts, then as the
  strengthened suite spec (`apps/web/e2e/a11y.spec.ts`, now asserts
  zero violations at any impact on login, dashboard, invoices,
  exceptions).
- **Keyboard:** Tab-walked every page (login, dashboard, invoices,
  invoice detail incl. the correction form, exceptions) recording
  each stop's element, accessible name and computed focus outline;
  verified focus is visible, order is logical, and every control is
  reachable without a mouse.
- **Labels/names:** checked every input/select/textarea has an
  associated label and every button/link has a non-empty accessible
  name; checked one meaningful `<h1>` per page.
- **Correction form:** opened it on an exception invoice and tabbed
  through its fields; checked the form is inline (not a modal) and
  its fields are labelled and focusable.

Evidence logs: `_bootstrap-logs/p4-a11y-manual.log` (first pass),
`p4-a11y-followup.log`, `p4-a11y-followup2.log`, `p4-a11y-dialog.log`,
`p4-a11y-form.log`. The temporary probe specs used for the manual
pass were deleted after the review; the permanent coverage is the
strengthened `a11y.spec.ts`.

## Findings — fixed in this pass

### 1. Duplicate / nested `<main>` landmarks (axe: moderate, all authenticated pages) — FIXED
Every authenticated page rendered its own `<main>` inside the
`Shell` component's `<main className="main">`, producing three axe
violations per page (`landmark-main-is-top-level`,
`landmark-no-duplicate-main`, `landmark-unique`) — screen-reader
landmark navigation saw two mains, one nested in the other.
**Fix:** the 20 `<main>` elements in the 9 pages under
`app/(app)/` are now `<div>` (attributes preserved, including
`aria-live="polite"` on the loaded-content regions). The `Shell`
keeps the single `<main>`; the login page (outside the Shell) keeps
its own single `<main>`. Verified: `a11y.spec.ts` (now zero
violations at any impact) passes 5/5, `make lint` clean,
`make test-web` 30 passed.

### 2. Exception list invoice links read as UUID fragments (minor) — FIXED
The exceptions table linked each invoice by
`exc.invoice_id.slice(0, 12)…` — a screen reader announced a
meaningless fragment such as "0074ec90-2d5…". The API already
returned `invoice_number` for every exception row (the SQL selects
`i.invoice_number`); the frontend type just didn't declare it.
**Fix:** `ApiException` gains `invoice_number`, and the link text is
now the invoice number (`INV-2026-202`, …) with the UUID fragment
kept only as a fallback when no number exists. Verified live:
`GET /api/v1/exceptions` returns `invoice_number: INV-2026-202`.

## What passed

- **No critical violations** on any page, before or after the fix;
  the login page had zero violations at any impact throughout.
- **Keyboard:** every control on every page is reachable by Tab in a
  logical order (nav → page controls → sign out); the correction
  form's fields (invoice number, date, PO number, vendor, currency,
  subtotal, tax, total) are all labelled and reachable; the invoice
  detail's "Correct fields" / "Re-run match" buttons are reachable.
- **Focus visible:** every keyboard-focused control shows a solid
  2px outline (`rgb(36, 87, 214)`) — verified by computed style on
  focus, on Shift+Tab refocus, and on Tab from the search box.
- **Labels and names:** every input/select has an associated
  `<label>`; every button and link has a non-empty accessible name;
  the file input carries its full label ("Invoice file (PDF, PNG,
  JPG or TXT, max 10 MB)").
- **Headings:** one `<h1>` per page, meaningful ("AP Invoice
  Exception Agent", "Invoice INV-2026-100 Exception", …).
- **Correction form:** inline expanding form, not a modal — no focus
  trap, no Escape handling needed; it opens from a labelled button
  and its fields tab in order.

## Observations (not defects)

- Tabbing past the last control briefly lands on the Next.js portal
  container and then `body` (no outline, invisible) before wrapping
  to the top. This is Chromium/Next.js focus-wrap behaviour, not a
  product control; no action taken.
- A native `<input type="date">` moves Tab between its day/month/year
  segments without leaving the input, and its focus ring can flicker
  on one segment transition (Chromium quirk). The ring is solid on
  initial keyboard focus; the app correctly uses the native input.
  No action taken.

## Phase 3 — screen-reader structure, Tab order, 200% zoom, reflow (2026-11-15)

The two checks this review left open are now covered by permanent
Playwright specs, run against the same local dev servers:

- **`apps/web/e2e/screen-reader.spec.ts` (8 tests):** per-page
  accessibility-tree audit via `page.ariaSnapshotJSON()` (Playwright
  1.65 removed `page.accessibility`) on login, dashboard, invoices,
  invoice detail, exceptions, exception detail — every node with a
  role in {button, link, textbox, searchbox, checkbox, combobox,
  spinbutton, radio, slider, menuitem, tab, heading, img, switch}
  has a non-empty accessible name; exactly one `main` landmark;
  the first heading is `h1` and heading levels never skip. Plus
  Tab-order tests: dashboard ≥8 stops, all named, first nav stop
  within the first 4, Sign out reachable; login stops are
  email → password → sign in. `status`/`alert` live regions are
  deliberately not name-checked (Playwright computes an empty
  accessible name for them; their text is still in the tree and is
  what a screen reader announces).
- **`apps/web/e2e/zoom-200.spec.ts` (4 tests):** 200% zoom =
  640 CSS px viewport, WCAG 1.4.10 reflow = 320 CSS px, on
  dashboard, invoices, exceptions, invoice detail and login:
  no horizontal overflow and no clipped text at either width.

### Real defects found and fixed in this pass

1. **Tables overflowed the page at 320px (reflow failure).**
   The 6-column invoices table's min-content (~533px) and the
   exceptions table's (~549px) stretched the whole document.
   **Fix:** all 16 `<table>` elements (8 files) now scroll inside
   `<div className="table-wrap">` (`.table-wrap { overflow-x:
   auto; max-width: 100% }`) — the WCAG 1.4.10 exception for
   two-dimensional data tables.
2. **`.main { margin: 0 auto }` disabled flex stretch.**
   The main is a flex item in the column `.shell`; auto cross-axis
   margins mean stretch does not apply, so the main sized to
   fit-content — floored by its min-content (table width + padding
   = 549px at a 320px viewport). **Fix:** `.main { width: 100% }`
   (with the existing `max-width: 1280px` it stays a centred
   column on wide screens).
3. **Grid items could not shrink below their content.**
   `.grid-2`/`.grid-3`/`.split` items default to `min-width:
   auto`, so a long select option (exceptions reason filter:
   `PRICE_ABOVE_CONTRACT`) or a wide table forced its track wider
   than the viewport. **Fix:** `.grid-2 > *, .grid-3 > *,
   .split > * { min-width: 0 }`. (The invoice detail page needed
   the `.split` half: its Extracted-fields card is a `.split`
   grid item, and the 7-column Lines table's min-content
   propagated through it to a 582px document.)
4. **The 64-char file hash could not break.** The SHA-256 hex
   string in the Document card has no break opportunities and
   would spill out of its card at narrow widths. **Fix:** `.mono
   { overflow-wrap: anywhere }`.
5. **Test race in the shared helper.** `openExceptionFromInvoice`
   clicked the reason link before the match table finished
   re-rendering after a correction, landing on a node React Query
   was about to replace. **Fix:** wait for the link to be visible
   before clicking.

Result: 13/13 pass (screen-reader 8/8, zoom 4/4, plus the axe
spec's 5 — the full pair ran 12/13, then the reflow test passed
alone after the `.split` fix; the item-6 full suite re-runs all
of them together). Evidence logs: `_bootstrap-logs/p3-a11y-e2e*.log`.

### Observations (not defects)

- The `nextjs-portal` element (Next.js dev-tools overlay) is
  focusable under `next dev` and is skipped in the Tab walk; it
  does not exist in production builds.
- Probing a previous run's invoice by ID 404s: every Playwright
  run re-seeds the dev DB (`global.setup.ts` runs `make seed`),
  so cross-run invoice IDs are useless — reproduction must happen
  inside one session.

## Not covered by this review

- **Screen-reader walkthrough with a real screen reader** (NVDA /
  VoiceOver): the checks above are structural + keyboard. A
  founder-side pass with a screen reader before the pilot opens is
  recommended but was not possible on this VM (no screen reader
  exists on it).
- **The login page's Supabase Auth replacement** (Phase 2 P2 open
  item): the login flow is now wired to Supabase Auth (Phase 3
  item 1) and the tree/Tab specs cover the login page — but the
  E2E environment has no Supabase variables, so those specs ran
  in stub mode. The Supabase-mode login flow still needs live
  verification against the real project (Phase 3 item 5).
- **Reduced-motion / colour-contrast beyond axe:** axe's
  colour-contrast rule ran with no violations; a reduced-motion
  pass was not done.
