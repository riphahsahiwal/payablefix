# PayableFix — Final Professional UI Quality Pass

**Date:** 2026-11-17
**Branch:** `feat/professional-ui-redesign` (PR #1, draft, unmerged)
**Status:** COMPLETE — all gates green, full E2E run clean (40/40), screenshots verified.

## Plain-English summary

This pass fixed the wording and numbers on the screens an Accounts Payable professional actually reads. The dashboard no longer promises decisions a clerk cannot make, and it no longer labels flagged overcharges as savings. The exception screens now say plainly whether an explanation came from a rule template or from an AI model, and they never imply the AI decides anything. The approval confirmation now shows the invoice total — the amount the PKR 500,000 limit is checked against — instead of the variance. Uploads say "Upload invoice" instead of promising extraction for files that cannot be extracted, and a file with no readable text now points to manual entry. Nothing about the matching engine, the financial rules, the backend, or the database changed. Every fix is frontend-only.

The pass also made the app easier to use with a keyboard and a screen reader: a skip link, real tab controls with arrow-key navigation, and a confirmation panel that takes focus when it opens and gives it back when it closes. Dates now name their timezone.

## A. Findings (audit, before any fix)

Line numbers are as found during the audit, on branch HEAD `0609c52`.

### P1 — dashboard communication

- **F1** `apps/web/app/(app)/page.tsx:33-35` — The subtitles over-promise. The approver reads "Decisions waiting for you…", the clerk reads "…clear exceptions", but clerks cannot decide anything.
- **F2** `page.tsx:61-64,80` — The exception-rate label is ambiguous and its maths looks wrong: "Exception rate: 33.3%" sits under "Open exceptions 9", while 9 of 24 invoices is 37.5%. The rate is actually invoices in exception status (8) divided by all invoices (24).
- **F3** `page.tsx:85-90` — "Flagged savings" mislabels the metric. It is the sum of open price-above-contract variances: money flagged above contract, not money saved or recovered.
- **F4** `page.tsx:96-103` — The queue heading "Needs a decision (9 open)" presents the open-exception total as the number of actions the current user can take. No accurately filtered actionable queue exists.
- **F5** `page.tsx:51`, `exceptions/page.tsx:222`, `invoices/page.tsx:373` — Read-error boxes say "Nothing was posted." That sentence belongs to a posting flow, not to a failed read.

### P1 — explanation provenance

- **F6** `exceptions/[id]/page.tsx:149-152,196-204` — The page shows both an "AI explanations are unavailable" notice and an "Agent explanation" section. The heading contradicts the notice. The queue's decision panel shows the explanation as a bare paragraph with no heading or source.
- **F7** `exceptions/[id]/page.tsx:198-203` — The source line reads "Source: template", which means nothing to a finance reviewer.

### P1 — upload language

- **F8** `invoices/page.tsx:297-299` — The button "Upload and extract" promises extraction for scanned PDFs and image files, which have no text to read and are saved for manual entry.
- **F9** — No explicit "manual entry required" state after upload. The workflow exists (the Correct fields form and the "failed" banner), but an invoice with no extracted text or lines shows only "No extracted text available for this invoice." with no pointer to manual entry.

### P1 — financial accuracy

- **F10** — Quantity variances are formatted as money everywhere (dashboard queue, exception detail and subtitle, exceptions queue, approvals, invoice detail tables). A quantity over-receipt is not a PKR amount.
- **F11** — Variance direction is unstated. Negative variances exist (a test fixture has "-1000.0000"); nothing says whether a variance is over or under.
- **F12** `exceptions/page.tsx:301-305` — The queue's decision confirmation shows the variance as the amount, while the limit is checked against the invoice total. The detail page already showed the total correctly.
- **F13** `exceptions/[id]/page.tsx:142-143` — "Your approval limit No approval authority" reads as broken grammar, and an approver with no recorded limit is unlimited, not unauthorised.

### P2 — invoice and exception detail usability

- **F14** — The invoice detail match table shows Reason, Severity, Variance only. There is no invoice-versus-expected comparison.
- **F15** — The Evidence card has a large empty area: the two-column grid has no vertical alignment, so cards stretch to match.
- **F16** — EvidencePanel renders a nested `<section aria-label="Evidence">` inside the parent's identically labelled section.
- **F17** — Tabs lack full semantics (no aria-controls, no tabpanel, no arrow keys) in EvidencePanel and on the master-data page.
- **F18** — Duplicate candidates render as raw JSON through EvidencePanel's generic value formatter.
- **F19** — The invoice detail "Duplicate of {uuid}" link shows a raw UUID.

### P2 — invoice list efficiency

- **F20** — The upload card and the five always-visible filter fields push the table down. The tall dropzone and the date filters dominate the first screen.
- **F21** `invoices/page.tsx:386-389` — A vendor cell shows "—" when no vendor was resolved, which implies nothing was found rather than saying so.
- **F23** `exceptions/page.tsx:227-229` — "Showing N exceptions." does not name the status and silently caps the list at 25 (`data.next_cursor` is available).

### P2 — consistency and accessibility

- **F24** `approvals/page.tsx:40-54` — The approvals subtitle is wrong for clerks: it says "no approval limit recorded (admins are unlimited)" for a clerk, who is not an admin and cannot approve at all. The empty state "Nothing is waiting for your decision." is false for clerks.
- **F25** — No skip link. The Shell renders sidebar navigation before `<main>`, and `<main>` has no id.
- **F26** `exceptions/[id]/page.tsx:194`, `components/AuditTimeline.tsx:21` — Dates use `toLocaleString()` with no timezone; the invoice list shows raw ISO dates.
- **F27** — Summary label cells are `<td>`, not `<th scope="row">` (exception detail Summary, invoice detail FieldRow).
- **F28** — DecisionConfirm has no focus management: when the panel appears, focus stays where it was.
- **F29** `app/layout.tsx` — The document title is the codename "AP Invoice Exception Agent". No theme-color.
- **F30** `components/Shell.tsx` — Sidebar nav links carry redundant `title={label}` tooltips.

### Checked, not findings

- The `aria-selected` attribute on the queue table row is valid (allowed on `role="row"`) and styled — kept.
- The toast region (`role="status"`), the dropzone `:focus-within` ring, and reduced-motion handling are all correct — kept.
- Input focus uses `outline: none` with a box-shadow replacement — valid.

## B. Implemented fixes and rationale

### Shared helpers — `e04bd1c`

New `apps/web/lib/dates.ts`: `formatDateTime` renders "Nov 16, 2026, 11:12 PM GMT+5" (explicit components plus a short timezone name; this Node ICU build rejects `dateStyle`/`timeStyle` combined with `timeZoneName`, and its data renders the zone as "GMT+5" rather than "PKT"). `formatDate` renders "Nov 16, 2026" from a `YYYY-MM-DD` string with a round-trip validity check, because JavaScript silently rolls month 13 over.

New `apps/web/lib/variance.ts`: `formatVariance` renders a quantity variance as "2.50 units over received" and money variances as signed PKR; `varianceExplanation` adds the direction sentence ("Invoice price is PKR 150,000.00 above the agreed contract price."); `comparisonText` builds the invoice-versus-expected pair per reason from the finding's evidence.

`lib/membership.ts` gained `approvalLimitText` (formatted amount or "None") and `decisionLimitText` (a full clause: "Your approval limit is PKR 500,000.00", or, with no limit, "You have no approval limit — you can approve any amount" for an approver and "You have no approval authority" for anyone else — the backend only blocks when a limit is set).

### Dashboard — `67fd02b`

Subtitles are role-aware: the approver reads "Open exceptions, decisions, and what has already been approved."; the clerk reads "Review what is waiting, upload new invoices, and prepare exceptions for approval." The rate line now reads "Exception rate: X% of invoices are in exception status (N of M)", using the status counts. "Flagged savings" became "Flagged overcharge" with its definition kept. The approver queue heading is "Open exceptions"; the clerk heading "Needs your attention" was already accurate and is unchanged. "Nothing was posted" is gone from the read-error box. Queue variances use `formatVariance`.

### Exception detail — `8ee3fa5`

The explanation heading is "Rule-based explanation" when the source is a template and "AI-generated explanation" otherwise; the source line reads "Source: rule-based template — no AI model ran. The explanation cites only values from the evidence below." Summary labels are row headers. The variance cell uses `formatVariance` plus the direction sentence. Created dates use `formatDateTime`. All three decision context lines read "Invoice total {…} · {limit clause}." The two-column grid aligns to the top, fixing the Evidence card's empty area. The nested Evidence `<section>` became a `<div>`, and duplicate candidates render as a readable list instead of JSON.

### Exceptions queue + decision confirmation — `e718386`

The confirmation now shows the **invoice total** as the amount, with the variance as its own row (new optional `varianceText` prop; `ApiException` gains the joined `invoice_total`). The approval limit is checked against the invoice total, so showing the variance as the amount was misleading. Decision panels name the explanation provenance, state the limit as a full clause, and the blocked panels now link to the full detail page. The count line names the status and notes the 25-row cap. "Nothing was posted" is gone.

### Invoices list + detail — `93a4d69`

List: "Upload and extract" became "Upload invoice". Date filters moved under a "More filters" disclosure (collapsed by default, with a count of set date filters on the toggle) so the table sits higher. An unresolved vendor reads "Not identified" (no vendor) or "Unknown vendor" (id but no name in master data) instead of a bare dash, and the date column uses the formatted date. The dropzone is shorter (16px padding).

Detail: the match table gains a Comparison column (invoice versus expected value per reason). A banner points to manual entry with Correct fields when no text could be read and no lines exist. Summary labels are row headers, the duplicate link reads "the original invoice" instead of a raw UUID, and the vendor placeholder reads "Keep current vendor".

### Approvals + shell + layout — `1ac7f6c`

The approvals subtitle is based on the role, not on whether a limit is recorded: a clerk reads "You cannot approve exceptions. This list shows open exceptions awaiting an approver.", and the empty state matches. Variances use `formatVariance`. The Shell has a "Skip to main content" link (hidden until focused) targeting `main#main-content`, and the redundant nav `title` attributes are gone. The document title is "PayableFix — Invoice exception management" with a viewport theme-color for light and dark.

### Accessibility — `cec0fe1`

New shared `components/Tabs.tsx` (WAI-ARIA tabs pattern: `role=tablist/tab`, `aria-controls` plus `role=tabpanel`, arrow keys with automatic activation, Home/End), used by the evidence panel and the master-data page. AuditTimeline formats times with the named timezone. DecisionConfirm takes focus to its heading when it opens and returns focus to the Review decision button when it closes.

### E2E specs + build fixes — `f22eb09`, `7c33270`, `3a35f74`

The a11y suite gained exception-detail, approvals, and dark-mode (dashboard, invoices, login) axe passes — all asserting zero violations. The exception-approve spec asserts the new "Rule-based explanation" heading and source line. The production build caught a duplicated Tabs import, two type narrowings, and an unused import; all fixed, lint is 0 errors and 0 warnings.

The first full E2E run after the pass failed 15 of 39 tests. The cause was a single stale selector: the shared `uploadInvoice` helper (plus three specs) still clicked the old "Upload and extract" button, so every upload-dependent test timed out waiting for a button that no longer exists. No app bug. The four references were updated to the new label, and a targeted re-run of the three upload specs passed 9 of 9. No test was weakened or skipped.

## C. Before/after screenshots

Twelve screenshots, all captured locally against the dev database (seeded + E2E data, so counts differ from the hosted pilot): `docs/ui-redesign/after/quality-pass/`

- `approver-dashboard-1440.png` / `clerk-dashboard-1440.png` — role-aware subtitles; "Open exceptions" vs "Needs your attention"; exception rate stated with its counts ("42.9% of invoices are in exception status (12 of 28)"); "Flagged overcharge PKR 0.00" with its definition. Against the redesign's `after/desktop/dashboard.png`: the subtitle, the rate line, and the third metric's label all changed; the layout is unchanged.
- `exceptions-1440.png` — "Showing 13 open exceptions." names the status; variances are signed PKR or "—". Against `after/desktop/exceptions.png`: the count line and the variance column changed.
- `exception-detail-1440.png` — "Rule-based explanation" with the plain source line, the Created date with its timezone ("Nov 17, 2026, 9:42 AM GMT+5"), the variance direction sentence, and the decision line "Invoice total PKR 12,000.00 · Your approval limit is PKR 500,000.00." Against `after/desktop/exception-detail.png`: the explanation heading and source, the date format, and the decision context changed; the Evidence card no longer has a stretched empty area.
- `invoices-1440.png` — "Upload invoice" button, the honest upload subtext, and the "More filters" disclosure collapsed so the table sits higher; dates read "Nov 14, 2026". Against `after/desktop/invoices.png` and `after/fix-round/invoices-upload-subtext.png`: the button label and the filter layout changed.
- `invoice-detail-1440.png` (full page) — the Match results table now has a Comparison column; this shot shows it on a Duplicate finding ("—", correctly: a duplicate has no invoice-versus-expected pair). The per-reason comparison values are asserted in unit tests ("Unit price PKR 12,500.00 · Contract price PKR 11,000.00" for a price-above-contract finding). Against `after/desktop/invoice-detail.png`: the Comparison column is new.
- `approvals-1440.png` — the approver subtitle states the limit and the SoD block in one sentence; the sidebar footer shows the same limit. Against `after/desktop/approvals.png`: the subtitle is role-aware now.
- `approver-dashboard-dark-1440.png` — the same dashboard in dark mode; every metric, link, and badge stays readable.
- `approver-dashboard-390.png` / `clerk-dashboard-390.png` / `invoices-390.png` / `exception-detail-390.png` — at 390px the navigation becomes a top bar, cards stack, and nothing overflows horizontally.

Note: the small dark circle with an "N" at the bottom-left of every screenshot is the Next.js dev-mode indicator from the local dev server, not part of the app. It does not appear in production builds.

## D. Evidence that calculations, labels, amounts, and permissions are presented correctly

- Exception rate: invoices in exception status ÷ total invoices (`readonly.py:125`). Pilot: 8 of 24 = 33.3%. The dashboard now states the numerator and denominator.
- Flagged overcharge: sum of variances for open `PRICE_ABOVE_CONTRACT` exceptions only (`readonly.py:115-128`). It is money flagged above contract, not savings.
- Approval limit: checked against the invoice total, never the variance (`services/exceptions.py:173-176`); a null limit means unlimited. The confirmation shows the invoice total as the amount and the variance alongside it.
- Quantity variances are quantities, not money (`domain/matching.py`: `QTY_EXCEEDS_GRN` is cumulative quantity minus quantity received).
- Explanation source: `"template"` when no LLM ran (`agent/explainer.py:389`); the UI says so and never implies the AI approves or decides.
- Role copy is verified for both pilot roles in unit tests (dashboard, approvals, exceptions) and in the E2E suite.

## E. Full test results

- Web unit suite: **118/118 passed** (18 files), re-verified at the final HEAD on 2026-11-17 ~09:54 PKT.
- Lint: **0 errors, 0 warnings** (ruff + mypy + eslint), re-verified at the final HEAD.
- Production build: **exit 0** (11 routes), re-verified at the final HEAD.
- API suite: unchanged backend — no API code was touched in this pass. The fix round's result stands: 251 passed / 3 skipped.
- E2E, final clean run: **40 passed, 0 failed, 12.0 minutes** (started 2026-11-17 ~09:38 PKT). 39 product tests plus the one temporary screenshot test, which is deleted now. The first full run after the pass failed 15 of 39; the cause was a single stale selector in the shared upload helper (it still clicked the old "Upload and extract" button), fixed in commit `3a35f74`, confirmed by a targeted 9/9 re-run of the three upload specs, then the full suite ran clean. No test was weakened or skipped; the four spec changes only follow the deliberate button rename.

## F. Accessibility and responsive verification

- Axe: **zero violations** on dashboard, invoices, exceptions, login, exception detail, and approvals in light mode; dashboard, invoices, and login in dark mode (a11y.spec.ts, 9 tests, all in the final clean run).
- Keyboard and screen reader: the shared Tabs component (arrow keys, Home/End, automatic activation), the skip link, and DecisionConfirm focus take/return are covered by unit tests and by screen-reader.spec.ts, all passing in the final clean run. Login tab order (email, password, show password, sign in) is asserted end to end.
- Responsive: 1440, 1280, 768, 390, and 320px plus 200% zoom at 640px (zoom-200.spec.ts, 4 tests, all passing), and the 390px screenshots in section C. No horizontal overflow at any checked width.

## G. Git commits and PR

Branch `feat/professional-ui-redesign`, PR https://github.com/riphahsahiwal/payablefix/pull/1 (draft, unmerged).

Quality-pass commits (all local until the final push):

- `e04bd1c` feat(web): shared date, variance and approval-limit display helpers
- `67fd02b` fix(dashboard): truthful metric labels and role-aware copy
- `8ee3fa5` fix(exception): accurate explanation provenance and variance display
- `e718386` fix(decision): confirmation shows the invoice total, not the variance
- `93a4d69` fix(invoices): honest upload language, compact filters, comparison column
- `1ac7f6c` fix(a11y,copy): role-aware approvals copy, skip link, product title
- `cec0fe1` fix(a11y): shared accessible tabs, named audit times, confirmation focus
- `f22eb09` test(e2e): a11y coverage for detail, approvals, and dark mode
- `7c33270` fix(build): duplicate Tabs import, type narrowings, unused import
- `3a35f74` test(e2e): follow the 'Upload invoice' rename in specs

## H. Production unchanged, no charges

Verified 2026-11-17 ~09:55 PKT, before the push:

- `main` is at `5a32504`, unchanged. No merge, no production deploy, no CORS change (production-only, restored 2026-11-17 ~08:15 PKT). The remote branch is still at `0609c52` until this push.
- No new accounts, no financial decisions against the hosted pilot, no paid services. Netlify/Render/Supabase Free; $0. The push itself triggers one Netlify Deploy Preview build on the PR (the site is GitHub-linked; previews stay Private), which is the single preview build this push was approved for — no production build is triggered.

## I. Remaining issues

- Protected-routes and expired-session web outcomes were checked by the founder himself (2026-11-16) but he never confirmed whether they behaved as expected. They stay recorded as checked, not passed, and are not closed by this pass. They are covered locally by the E2E login/redirect specs.
- 390px verification on the live preview itself is still unverified (the browser cannot resize); it is covered locally at 390px and 320px.
- The 1280px screenshot coverage is dashboard and invoices only.
- Netlify credits after the fix-round builds are estimated at ~239.0/300, not re-verified.
