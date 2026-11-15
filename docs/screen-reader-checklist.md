# Screen-reader testing checklist — PayableFix pilot (human pass)

Prepared 2026-11-15 (Phase 5). This is the human pass with a real
screen reader. It is founder-side: no screen reader exists on the
agent's VM, so it cannot be done there.

Related documents: `docs/accessibility-review.md` (the automated
checks already done and the defects already fixed),
`docs/hosted-smoke-test.md` section C (the six login checks — the
screen-reader pass runs after the deployment, on the same pilot
URLs).

## What is already covered — do not repeat it

The automated checks are done and green. This human pass builds on
them; it does not redo them.

- **Screen-reader tree audit, 8 tests** (`apps/web/e2e/screen-reader.spec.ts`):
  every control with a role in {button, link, textbox, searchbox,
  checkbox, combobox, spinbutton, radio, slider, menuitem, tab,
  heading, img, switch} has a non-empty accessible name; exactly
  one `main` landmark; the first heading is `h1`; heading levels
  never skip. Plus Tab-order tests (dashboard ≥ 8 stops, all named;
  login stops are email → password → sign in).
- **200% zoom and 320px reflow, 4 tests**
  (`apps/web/e2e/zoom-200.spec.ts`): no horizontal overflow and no
  clipped text at 640 CSS px and at 320 CSS px.
- **Axe, 4 tests** (`apps/web/e2e/a11y.spec.ts`): zero violations
  at any impact on login, dashboard, invoices, exceptions.
- **Manual keyboard pass** (`docs/accessibility-review.md`): every
  control reachable by Tab in a logical order, focus visible
  (2px outline), every input labelled, one `<h1>` per page.
- **Four real reflow defects fixed in that pass:** tables now scroll
  inside `.table-wrap`; `.main` has `width: 100%`; grid items have
  `min-width: 0`; the 64-character file hash breaks with
  `overflow-wrap: anywhere`.

Total: 16 automated checks (8 screen-reader + 4 zoom/reflow + 4
axe), all passing in the last full E2E run. What they cannot tell
you is what the app actually *sounds like* to a person using a
screen reader — whether the order makes sense, whether a result is
announced when it happens, whether a table reads as a table. That
is what this pass is for.

## Setup

- **Tool:** NVDA on Windows, or VoiceOver on macOS. Use the one
  the tester already uses — do not install an unfamiliar screen
  reader for this pass.
- **Where:** the deployed pilot web URL (`<pilot-web-url>`). Run
  this after the deployment, against the real project — the login
  page's Supabase Auth mode still needs live verification, and the
  automated specs ran in stub mode.
- **Accounts:** a pilot clerk account and a pilot approver account
  (see `docs/pilot-onboarding-guide.md`). Walk the clerk flow as
  the clerk and the decision flow as the approver.
- **How:** navigate by keyboard only (Tab / Shift+Tab, Enter,
  arrow keys in lists and tables). Do not use the mouse. Listen to
  everything the screen reader announces, including what it does
  *not* announce.

## The walk — page by page

### 1. Login

- Tab from the top: the stops are email → password → sign in, in
  that order, with nothing unreachable or skipped.
- Each field is announced with a clear name ("Email", "Password"),
  not "edit text" or a placeholder alone.
- Sign in with the wrong password: the error is announced when it
  appears (not only visible on screen).
- Sign in with the right password: the move to the dashboard is
  announced, and the dashboard heading is read.

### 2. Dashboard

- The single `<h1>` is announced first and says what the page is.
- The navigation landmarks read as one main region, not two.
- Every card, link and button is announced with a name that says
  what it does — no "link" with a UUID fragment and no unnamed
  button.
- Any numbers or statuses on the page are announced with their
  labels, so a listener knows what each number is.

### 3. Invoice list

- The table is announced as a table, with its column headers, and
  moving through rows announces the row's values against those
  headers — not a stream of numbers with no context.
- The file input is announced with its full label ("Invoice file
  (PDF, PNG, JPG or TXT, max 10 MB)").
- Filters and search, if used, are announced with their names and
  their current values.
- At 200% zoom, nothing is lost: every row and control is still
  reachable, and no text is clipped. At a 320px-wide viewport the
  table scrolls inside its region instead of pushing the page wider.

### 4. Invoice detail

- The invoice number, vendor, amounts and status are announced in
  an order that makes sense — identity first, then money, then
  status.
- The 64-character file hash is announced as one string and does
  not break the layout.
- "Correct fields" and "Re-run match" are announced as buttons
  with those names, and opening the correction form announces the
  form and its fields in order (invoice number, date, PO number,
  vendor, currency, subtotal, tax, total). The form is inline, not
  a modal — there must be no focus trap.
- After a correction, the result (match re-run, new status) is
  announced. If nothing is announced, that is a finding.

### 5. Exception decide (exception detail)

- The exception reason, the amounts in dispute, and the explanation
  are announced in full and in order — a listener must be able to
  understand *why* the invoice is an exception without seeing the
  screen.
- The approve / reject controls are announced with clear names,
  and the approver's limit is announced or visible in text near
  the controls.
- Deciding announces the result ("Exception approved" or the
  rejection) and the invoice's new status. A silent decision is a
  finding.
- As the clerk, the decide controls must not be present at all —
  not merely disabled without explanation. As the viewer, the same.

### 6. Upload

- The upload control is reachable by Tab and announced with its
  full label and the accepted file types.
- After choosing a file and submitting, the outcome is announced:
  success, duplicate (409 — the file was already uploaded), or
  failure with the reason.
- Uploading a scanned / image-only PDF ends with the failure
  announced ("OCR is not enabled") — the pilot is text-layer only,
  and the announcement must say so rather than failing silently.

## How to record a finding

One finding per row. Write what was announced, not what was on
screen — the gap between the two is the finding.

| Field | What to write |
|---|---|
| Page | Login / dashboard / invoice list / invoice detail / exception decide / upload |
| Step | What you were doing (e.g. "tabbing from the password field", "approving the exception") |
| Announced | Exactly what the screen reader said (or "nothing announced") |
| Expected | What it should have said |
| Severity | Blocker / major / minor (see below) |

Severity:

- **Blocker** — the task cannot be completed with the screen
  reader (a control is unreachable, a result is never announced,
  a decision cannot be made). Blockers must be fixed before the
  pilot opens.
- **Major** — the task can be completed, but only with difficulty
  or guesswork (a control's name is unclear, the order is
  confusing, a table reads without headers).
- **Minor** — an annoyance that does not block the task (wording,
  an extra stop, a repeated announcement). Log it for the next
  round.

## Pass bar

- **All blockers fixed before the pilot opens.** No exceptions:
  a pilot user who navigates by screen reader must be able to log
  in, upload, read an exception, decide it, and verify the result.
- **Major findings** are fixed before opening if they touch the
  decide flow or the login flow; other majors are logged with an
  owner and a date.
- **Minor findings** are logged for the next round. They do not
  hold the pilot.

Record the result in `docs/PROGRESS.md`: the date, the tool used
(NVDA / VoiceOver), the account roles walked, the findings table,
and the pass / fail call. A walkthrough with no written record did
not happen.

## Not covered by this pass

- Reduced-motion behaviour and colour contrast beyond axe — axe's
  colour-contrast rule ran with no violations; a reduced-motion
  pass was not done (`docs/accessibility-review.md`).
- The login page in stub mode — this pass is against the deployed
  Supabase Auth login, which is the point.
