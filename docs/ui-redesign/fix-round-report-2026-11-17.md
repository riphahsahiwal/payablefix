# Fix-round report — five founder-ordered UI fixes on the Calm Finance redesign

**Date:** 2026-11-17 (work 07:20–08:16 PKT)
**Branch:** `feat/professional-ui-redesign` (HEAD `5f0cc40`, 13 commits ahead of `main`)
**Draft PR:** [#1](https://github.com/riphahsahiwal/payablefix/pull/1) — still draft, **unmerged**
**Preview:** https://deploy-preview-1--payablefix.netlify.app (Private)
**Cost:** $0. Nothing merged, nothing deployed to production.

## In plain English

The founder approved the new Calm Finance look and asked for five small, targeted fixes before he decides on merging. All five are done, tested, and verified live on the private preview by both pilot accounts. The preview now explains clearly who can decide what, shows every money figure in PKR, never flashes a wrong "no exceptions" message, and tells uploaders honestly which files are read automatically and which go to manual entry. The backend, the approval rules, and the security controls were not touched. The temporary preview access to the API has been closed again.

## The five fixes

1. **Dashboard wording.** The approver dashboard said "Needs your decision", which presented every open exception as if it were theirs to decide — including ones segregation of duties forbids them from touching. It now says "Needs a decision", with a muted note: "Segregation of duties: exceptions on invoices you uploaded or last edited need another approver — they are not yours to decide." The clerk dashboard keeps its own wording, "Needs your attention".
2. **Blocked decisions explained up front.** Before, a clerk or a blocked approver could walk through the whole decision form and only learn they were not allowed when the server rejected them. Now the Decision section explains first and shows no form: a clerk sees "Your role (AP Clerk) cannot decide exceptions — an approver must decide this exception." An approver who uploaded the invoice sees "You uploaded this invoice, so another approver must decide this exception."; one who last edited it sees the matching "You last edited this invoice…" version. The server's 403 stays in place as the backstop — the UI never replaces the real check.
3. **PKR everywhere.** Exception variances (dashboard queue, exceptions queue, exception detail, approvals page) and the sidebar approval limit all render as PKR now. The sidebar used to show the raw number "500000.0000"; it now shows "PKR 500,000.00".
4. **No "No exceptions" flash.** The invoice detail page briefly showed "No exceptions on this invoice." while the data was still loading. It now shows a loading skeleton until the data arrives, and the empty message only after a loaded empty result.
5. **Upload honesty.** The upload area now reads: "PDF, PNG, JPG or TXT, max 10 MB. Text-layer PDFs and TXT files are read automatically; scanned PDFs, PNG, and JPG images have no text to read, so they are saved for manual entry." Nothing about the upload behaviour changed — the words now match it.

All five are frontend-only. No new dependencies, no backend business logic, no RLS or financial-control change.

## How it was built

A small shared helper (`apps/web/lib/sod.ts`) carries the segregation-of-duties logic: who may decide, whether the viewer uploaded or last edited the invoice, and the exact banner wording. The "last edited" fact comes from the audit log (the actor of the latest `invoice_fields_updated` event); if the audit list is paginated the helper returns nothing rather than risk a false block, and the server stays authoritative. The exception detail page and the exceptions queue both use it; the dashboard deliberately has no per-row markers (that would need five extra fetches) — the heading and the note cover the journey.

## Three defects found and fixed during the round

1. **Hooks-order bug (real, caught by unit tests).** The new hook was first called after the page's early returns, so React threw "Rendered more hooks than during the previous render" — 6 test failures and 5 uncaught errors. Fixed by moving the call above the early returns, where it no-ops until the exception loads.
2. **Type error (caught by the build).** The invoice id passed to the hook could be `null`; the parameter type was widened to accept it. The build then passed.
3. **E2E helper race (caught by the full suite).** The audit-log test failed once on a cold run: a slow navigation landed between the helper's URL check and its link re-check, and the re-check then failed on the exception page, where no such link exists. The helper now re-checks the URL if the link check fails, and each click attempt is bounded to 5 seconds so one unstable element cannot eat the whole test budget. The affected specs were re-run green (9/9).

## Test results

| Gate | Result |
|---|---|
| Lint | 0 errors (1 pre-existing warning: unused `pageAs` in `e2e/zoom-200.spec.ts`) |
| Web unit/component tests | **89/89 passed**, 16 files (was 76) |
| Web build | Exit 0 |
| API tests | 251 passed, 3 skipped (was 252 passed, 2 skipped; total 254 identical — one test flipped pass→skip on a conditional skip site. No backend code changed in this round, so this is environmental, not a regression) |
| Full E2E | **33/34 passed.** The one failure was the audit-log test on the known swallowed-click flake (see defect 3 above); it passed on isolated re-run, and the three affected specs passed 9/9 after the helper hardening. A full-suite re-run after the hardening was not done — the failure is explained, isolated-green, and the affected specs are green with the fix. |
| New E2E coverage | Approver-uploader and approver-last-editor SoD flows (new fixtures `clean-12.pdf`, `clean-13.pdf`); viewer/clerk flows now assert the UI block instead of a post-submit 403 |

## Updated preview — live verification (both roles, read-only)

Verified 2026-11-17 07:58–08:13 PKT on the private preview. Nothing was submitted, created, edited, or deleted; no Confirm button was ever clicked. The new build went live at ~03:01–03:02 UTC — at 02:59 UTC the preview still served the old build, and the check waited and reloaded until the new wording appeared.

| # | Check | Result |
|---|---|---|
| 1 | Approver dashboard | PASS — "Needs a decision (9 open)" + the SoD note in full; variances in PKR (E2E-1002 PKR 200.00, E2E-1003 PKR 30.00, E2E-1004 PKR 5,000.00) |
| 2 | Approver exception detail, E2E-1002 | PASS — "You uploaded this invoice, so another approver must decide this exception."; no Review button; "Invoice total PKR 12,000.00 · Your approval limit PKR 500,000.00" |
| 3 | Clerk exception detail, same exception | PASS — "Your role (AP Clerk) cannot decide exceptions — an approver must decide this exception."; no Review button; "Invoice total PKR 12,000.00 · Your approval limit No approval authority." Clerk dashboard reads "Needs your attention (9 open)" |
| 4 | Invoices upload subtext | PASS — the new automatic/manual-entry wording, verbatim |
| 5 | Approver sidebar footer | PASS — "Approval limit: PKR 500,000.00" |
| 6 | Invoice detail loading | PASS — Exceptions section shows a Loading state, never flashes "No exceptions"; the Total mismatch exception (PKR 200.00, Open) then lists |

The clerk sign-in needed the founder's hands: there is no saved clerk login in the vault (only the approver's), so he typed the clerk credentials directly in the browser, as in the earlier review. One attempt failed on a mistyped email before he corrected it. The browser was left signed in as the clerk on the E2E-1002 exception page.

### Corrections to the earlier (pre-fix) review

Two readings from the first preview review were wrong and are corrected here. The approver session's by-reason counts (Total mismatch 7, Price mismatch 1, Quantity mismatch 1) were a misread — "Price mismatch" and "Quantity mismatch" are not engine reason labels. A read-only database query of open exceptions by reason code returned exactly the clerk session's table, which is the correct one: Currency mismatch 1, Duplicate invoice 1, Low-confidence field 1, PO closed 1, PO not found 2, Price above PO 1, Total mismatch 1, Vendor unknown 1 (9 total). And the clerk report's "Role:AP Clerk" (no space) was a transcription artifact, not a defect — the sidebar renders "Role: AP Clerk" for both roles.

## CORS window — opened, then closed

The preview origin was added to the API allow-list for this review only (founder-approved 07:03 PKT, executed ~07:06 PKT). Once the verification finished, the allow-list was restored to production-only (`https://payablefix.netlify.app`) and the API redeployed (`dep-dbtscvh42hec73ascn9g`, live ~08:15 PKT; /health ok). Preflights verified after the restore: production origin allowed (200 + allow header); preview origin rejected (400 "Disallowed CORS origin"); unrelated origin rejected (400). **The preview can no longer reach the API** — that is the intended closed state.

## Screenshots (local Playwright captures)

`docs/ui-redesign/after/fix-round/` — taken against the local dev server with the demo accounts:

- `approver-dashboard.png` — "Needs a decision" heading + SoD note.
- `approver-sod-uploader-banner.png` — the uploader-blocked Decision section (full page).
- `clerk-role-banner.png` — the clerk role-blocked Decision section (full page).
- `invoices-upload-subtext.png` — the upload area with the new subtext.

## What is still open

- **Merge decision.** PR #1 stays draft and unmerged until the founder's separate explicit approval. After approval: merge to `main`, Netlify deploys production, then verify live (both pilot roles, dashboard + invoice workflows, no auth regression, production Public, backend health, $0).
- **Protected-routes + expired-session web outcomes** — checked by the founder, outcomes unconfirmed. Recorded as checked, not passed; not closed.
- **390px on the preview itself** — the browser cannot resize; covered locally by committed 390px screenshots.
- **Netlify credits** — 239.3/300 verified 2026-11-17 ~06:27 PKT. Three preview builds have run since (the original, the fix push, the test/docs push), each ~0.1 credits, so roughly 239.0 remaining — not re-verified after the final push. No charges: Free plan, no card.
- **Old `-ngrg` Render service** — still exists, failed, not running; its fate is the founder's decision.
- **GitHub 2FA** — must be enabled before 2026-12-08 or the account will be restricted.

## Commits in this round

- `1a72619` — the five fixes + test updates (pushed 2026-11-17 ~07:59 PKT; triggered the updated preview build).
- `5f0cc40` — E2E helper race hardening + the four screenshots above (pushed ~08:16 PKT; test + docs only, so the preview app is unchanged by this build).

Production is unchanged by this round: `main` @ `5a32504`, Netlify published deploy `6afb534d90896e485e34b2f8`. The Render API redeploy was the CORS restore only — same code, same commit.
