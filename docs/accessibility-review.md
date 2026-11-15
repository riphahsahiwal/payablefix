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

## Not covered by this review

- **Screen-reader walkthrough with a real screen reader** (NVDA /
  VoiceOver): the checks above are structural + keyboard. A
  founder-side pass with a screen reader before the pilot opens is
  recommended but was not possible on this VM.
- **Reduced-motion / zoom 200% / colour-contrast beyond axe:**
  axe's colour-contrast rule ran with no violations; a 200% zoom
  layout pass was not done.
- **The login page's Supabase Auth replacement** (Phase 2 P2 open
  item): the new login flow must be re-checked with this same spec
  when it lands.
