# PayableFix UI redesign — before / after visual review

How to review: each screen shows the old UI (before, left) against the
redesigned UI (after, right). Desktop shots are 1440px, mobile shots
390px. All shots use the same local demo data (clerk@demo.test, 22
seeded invoices), so the numbers are directly comparable. The black
circular "N" in the corner of some shots is the test browser's overlay,
not part of the app.

Dark-mode shots are in `after/dark/` (dashboard, invoices,
invoice-detail, exception-detail, login). 768px shots are in
`after/w768/` (dashboard, invoices, invoice-detail, exceptions,
login). 1280px shots are in `after/w1280/` (dashboard, invoices).

What to look for on every screen: readable reason labels instead of
raw codes, vendor names, tabular money with PKR labels, statuses
shown as text + color (never color alone), and no horizontal overflow.

## 1. Dashboard

| Before | After |
|---|---|
| ![dashboard before](before/desktop/dashboard.png) | ![dashboard after](after/desktop/dashboard.png) |

Mobile (390px):

| Before | After |
|---|---|
| ![dashboard before mobile](before/mobile/dashboard.png) | ![dashboard after mobile](after/mobile/dashboard.png) |

Check: the attention queue (top 5 open exceptions with reason labels
and severity badges), the metric cards (Total invoices, Open
exceptions + rate, Flagged savings), and the status / by-reason
tables. The old dashboard repeated the signed-in role in a footer
line the sidebar already shows; that line is gone.

## 2. Invoice list (includes upload)

| Before | After |
|---|---|
| ![invoices before](before/desktop/invoices.png) | ![invoices after](after/desktop/invoices.png) |

Mobile (390px):

| Before | After |
|---|---|
| ![invoices before mobile](before/mobile/invoices.png) | ![invoices after mobile](after/mobile/invoices.png) |

Check: the **upload drop zone** at the top (drag-and-drop, file chip
with name and size, "Text-layer PDFs only — scanned pages go to
manual review"), the **Vendor column** (the old list showed no vendor
name), the corrected search placeholder ("Invoice number…"), the
dropped always-empty Match column, and "Showing N invoices".

## 3. Invoice detail

| Before | After |
|---|---|
| ![invoice detail before](before/desktop/invoice-detail.png) | ![invoice detail after](after/desktop/invoice-detail.png) |

Mobile (390px):

| Before | After |
|---|---|
| ![invoice detail before mobile](before/mobile/invoice-detail.png) | ![invoice detail after mobile](after/mobile/invoice-detail.png) |

Check: the header carries the actions (Download original only when a
file was stored, Correct fields, Re-run match, Post to ERP), the
match results show the four legs (PO / GRN / Contract price / Tax &
totals) as passed rows when there are no findings, findings and
exceptions use readable labels with severity badges, and confidence
chips render only when a score exists.

## 4. Exceptions queue

| Before | After |
|---|---|
| ![exceptions before](before/desktop/exceptions.png) | ![exceptions after](after/desktop/exceptions.png) |

Mobile (390px):

| Before | After |
|---|---|
| ![exceptions before mobile](before/mobile/exceptions.png) | ![exceptions after mobile](after/mobile/exceptions.png) |

Check: readable reason labels everywhere (queue rows, filter options),
severity badges, search that also matches reason labels and invoice
numbers, and the count line. The exception detail page (see
`after/desktop/exception-detail.png` and `after/dark/exception-detail.png`)
adds the two-step decision confirmation.

## 5. Upload

Upload is a section of the invoice list, not a separate page — see
§2 above. The drop zone is the top card of the invoices page. Before:
a bare file input with no drag-and-drop and no selection-time
validation. After: drag-and-drop zone with a file chip (name + size),
validation on selection, the duplicate-409 link kept, and the
"Upload and extract" button enabled with no file (it shows "Choose a
file first." instead of silently doing nothing).

## 6. Login

| Before | After |
|---|---|
| ![login before](before/desktop/login.png) | ![login after](after/desktop/login.png) |

Mobile (390px):

| Before | After |
|---|---|
| ![login before mobile](before/mobile/login.png) | ![login after mobile](after/mobile/login.png) |

Check: the PayableFix wordmark with teal "Fix", the tagline ("AI
reads and explains. Deterministic code decides. Humans approve."),
the show/hide password toggle (eye button), and the `<h1>` heading
(restored — the redesign had briefly lost it). The auth flow,
protected routes, and session handling are unchanged.

## Dark mode

Dark mode follows the system `prefers-color-scheme` setting; the
token set is in `globals.css`. Verified 2026-11-17 with Playwright
(`colorScheme: 'dark'`): screenshots in `after/dark/` for dashboard,
invoices, invoice-detail, exception-detail, and login, and axe scans
with **zero violations** on dashboard, invoices, and login in dark
mode. The sidebar teal accent is `#14b8a6` (7.17:1 on navy).

## Responsive (768px and 1280px)

- 1280px: dashboard + invoices in `after/w1280/`.
- 768px: dashboard, invoices, invoice-detail, exceptions (detail),
  login in `after/w768/`.
- 390px: all routes in `after/mobile/`.
- Tables scroll inside `.table-wrap` at every width; no page-level
  horizontal overflow. The 768px invoice detail stacks to a single
  column; the exception detail keeps the decision section
  (amount + approval limit + Review decision) fully visible.

## Known cosmetic notes (not regressions)

- The Evidence panel's "Candidates" JSON value is a long single line;
  it scrolls inside its table on narrow screens rather than wrapping.
  That rendering is unchanged from the old UI.
- The black circular "N" overlay in some screenshots is the test
  browser's button, not the app.
