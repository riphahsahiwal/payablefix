# PayableFix Calm Finance redesign — Production verification report

**Date:** 2026-11-17 (merge 10:37 UTC / 15:37 PKT; verification 15:37–16:37 PKT)
**Status:** MERGED AND LIVE. All checks that could be run in this environment passed.
**Scope:** UI redesign only. No backend, database, RLS, auth, financial-rule, or hosting change.

## Summary

The Calm Finance redesign is merged into `main` and live on the production site.
Both pilot users were verified live: the approver and the clerk sign in, see the
correct roles and limits, and the approval dialog shows the invoice total and the
PKR 500,000 limit. Nothing was submitted — no decision was approved or rejected,
nothing was uploaded, nothing was posted to ERP. Protected routes send signed-out
visitors to the login page. The restricted demo is unchanged and everything still
costs $0.

Three things could **not** be verified live in this environment, and this report
does not pretend otherwise:

1. **Expired-session redirect** — the verification browser cannot delete cookies,
   so no session could be invalidated to test it. The code path is confirmed and
   the API returns 401 for invalid tokens (proven live), but the live browser
   observation is still open.
2. **Dark-mode render** — the browser cannot emulate a dark color scheme. The
   deployed CSS does contain the dark-mode rules, and dark mode was verified
   locally before the merge, but the production dark render was not seen.
3. **Production screenshots as files** — the verification browser captured the
   screens but cannot save files into the repo, and headless screenshots from
   this machine are blocked by the network proxy. No production screenshot files
   exist to attach. The visual evidence remains the quality-pass screenshots of
   the identical code.

Two things that looked wrong in the live data turned out not to be bugs (see §C).
One small real polish issue was found: the exception page briefly shows
"Invoice total —" while the invoice data is still loading (§C, item 3).

## A. Merge and deploy

- **PR:** https://github.com/riphahsahiwal/payablefix/pull/1 — MERGED, draft removed first.
- **Reviewed HEAD merged:** `716093cf3ab63091c326a5d7ce57a3c5a9ae9277` (28 commits: redesign,
  fix round, quality pass, plus 3 CI/test-only commits the founder accepted).
- **Merge commit:** `658e8b717e25da2bb0f9a8aedfc52a519f09187c`, merged 2026-11-17 10:37 UTC.
- **GitHub checks on the merged HEAD (run 44022446003):** API pass, Web pass,
  secret scan pass. Local API suite: 251 passed, 3 skipped.
- **Netlify production deploy:** ID `6afc2e548dc8d7f505a6e0b1`, commit `658e8b7`,
  Published 15:37 PKT (build 1m 6s). Previous production deploy `main@9799b28`
  is superseded. Production visibility: Public. Deploy Preview visibility: Private.
- **Independent check:** the served production login page contains the new UI —
  PayableFix wordmark, the tagline "AI reads and explains. Deterministic code
  decides. Humans approve.", and the show/hide password toggle. The old
  "AP Invoice Exception Agent" heading is gone.
- **API health (checked live):** `{"status":"ok","service":"ap-invoice-api",
  "llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"v1+v2-applied"}`.
- **CORS (checked live):** production origin `https://payablefix.netlify.app` → 200
  (allowed). Deploy-preview origin and an unrelated origin → "Disallowed CORS
  origin". Production-only allow-list preserved.

## B. Live verification results (production, read-only)

| # | Check | Result | Evidence |
|---|-------|--------|----------|
| 1 | Protected routes (`/`, `/invoices`, `/exceptions` signed out) | **PASS** | Each redirected to `/login`, no app data shown. (`/invoices` briefly showed a blank loading page first.) |
| 2 | New login UI | **PASS** | Wordmark, tagline, show/hide password toggle, "Pilot sign-in" text. |
| 3 | Approver sign-in + role | **PASS** | `abdullahshafique2019@gmail.com`, "Role: Approver", "Approval limit: PKR 500,000.00", "Restricted demo". |
| 4 | Approver dashboard | **PASS** | Total invoices 24; Open exceptions 9; exception rate 33.3% (8 of 24); Flagged overcharge PKR 0.00; by status: Exception 8, Matched 12, Posted 3, Rejected 1. |
| 5 | Invoices list + invoice detail | **PASS** | 24 invoices. E2E-1002 (Alpha Steel): Total PKR 12,000.00, Total mismatch, High, Variance PKR 200.00, PO expected PKR 11,800.00, PO-2026-011. |
| 6 | Exceptions + segregation of duties | **PASS** | 9 open. E2E-1002 cannot be decided by its uploader: "You uploaded this invoice, so another approver must decide this exception." |
| 7 | Approval dialog shows invoice total + limit, closed without submitting | **PASS** | On decidable exception INV-2026-204 (Vendor unknown): dialog showed **Invoice total PKR 11,800.00** and **"Your approval limit PKR 500,000.00"**, with Confirm approval / Back. Closed with Back. Exception stayed Open. Nothing submitted. |
| 8 | Approvals page | **PASS** | `/approvals` opens and lists the 9 open exceptions as a queue. (It is a queue, not a history page — see §C.5.) |
| 9 | Approver session persistence + sign-out | **PASS** | Reload kept the same user signed in. Sign out landed on `/login`; `/invoices` afterwards redirected to `/login`. |
| 10 | Clerk sign-in + role | **PASS** | `abdullahshafique9d16363@gmail.com` (founder typed the credentials directly in the browser), "Role: AP Clerk", **no** approval-limit line. |
| 11 | Clerk dashboard + invoices | **PASS** | Same metrics as approver (24 invoices, 9 open exceptions, Flagged overcharge PKR 0.00). |
| 12 | Clerk exception detail | **PASS** | Role banner: "Your role (AP Clerk) cannot decide exceptions — an approver must decide this exception." No Review/decision button, no Approve/Reject buttons, no reason field. |
| 13 | Clerk session persistence + sign-out | **PASS** | Reload kept the clerk signed in. Sign out landed on `/login`; `/invoices` afterwards redirected to `/login`. |
| 14 | Expired session (invalidated session must redirect to `/login`) | **NOT PERFORMED** | The verification browser has no cookie/devtools control, so the session could not be invalidated. Do not count as passed. See §D.1. |
| 15 | Browser console errors | **NONE OBSERVED** | No red errors, error banners, or failed requests were visible on any page visited. The browser has no devtools console access, so this is "none observed", not a definitive "zero console errors". |
| 16 | Dark mode (live render) | **NOT CHECKABLE** | The browser cannot emulate a dark color scheme and the app has no in-app theme toggle. The deployed CSS contains the dark-mode rules (see §D.2). |
| 17 | Production screenshots as files | **NOT PRODUCED** | Screens were captured in the browser but it cannot save files into the repo. See §D.3. |

No decision was approved, rejected, posted to ERP, uploaded, or submitted at any
point. The only text typed was an unsubmitted reason field ("Read-only
verification only — closing without submitting.") needed to open the dialog on
INV-2026-204; the exception stayed Open. Final state: signed out, on the login page.

## C. Anomalies found, and what they turned out to be

1. **"Open exceptions 9" vs "Exception 8" (dashboard). NOT A BUG.** Verified
   against the live database (read-only SQL): 9 open exception rows across 8
   distinct invoices — one invoice carries 2 open exceptions. Invoices by status
   (Exception 8, Matched 12, Posted 3, Rejected 1) counts invoices; "Open
   exceptions 9" counts exception rows. The rate "33.3% — 8 of 24" is correct.
2. **INV-2026-100 appears twice in the invoices list. NOT A UI BUG.** The live
   database holds two distinct invoice rows with that number (same total, same
   timestamp — seeded test data), one Matched and one Exception. The list
   correctly shows both rows.
3. **"Invoice total —" in the exception Decision summary. REAL, MINOR, TRANSIENT.**
   The exception detail page loads the invoice through a separate query, and the
   Decision summary renders "Invoice total —" until that query returns. Proof it
   is the loading state, not missing data: the approval dialog on the same page
   reads the same value and showed the correct total (PKR 11,800.00 for
   INV-2026-204). Suggested fix for the backlog: render the summary from
   `exception.invoice_total`, which the API already returns, or show a loading
   state instead of a dash. No data is wrong and no decision is affected — the
   limit check runs server-side against the real total.
4. **"Review decision" does not open until a reason is typed. BY DESIGN.** With
   an empty reason, clicking it marks the reason field invalid ("A reason is
   required"). The two-step flow requires the reason first.
5. **`/approvals` is an open-exceptions queue, not an approval-history page.
   BY DESIGN.** It lists open exceptions awaiting an approver. History lives in
   the audit trail (`/audit`). Only the name invites the other reading.

## D. What could not be verified live, and the supporting evidence

1. **Expired session.** The verification browser cannot delete cookies (no
   cookie/devtools control; `chrome://` URLs rejected). Separately confirmed:
   the server returns the app shell for `/invoices` with no cookie and with an
   expired-token cookie alike (HTTP 200, no server redirect) — the redirect is
   client-side, as the signed-out checks confirmed. The client code path is
   sound: `AuthProvider` treats a failed session restore as unauthenticated,
   pages redirect to `/login` when there is no user, and the API returns 401
   for invalid tokens (proven live in smoke tests). What is still missing is
   only the live browser observation. Fastest way to close it: sign in, delete
   the site's cookies in devtools, reload, confirm the login page.
2. **Dark mode (live render).** The deployed production CSS
   (`_next/static/css/c42ac4027efd55a8.css`, HTTP 200) contains
   `prefers-color-scheme:dark` and the dark tokens (`#0B1220`, `#111827`). Dark
   mode was verified locally on the identical code before the merge (axe 0
   violations in dark mode on dashboard/invoices/login, plus dark screenshots).
   The production dark render itself was not observed.
3. **Production screenshots.** The verification browser captured login, approver
   dashboard, invoices, invoice detail, exception detail (dialog open and
   closed), approvals, clerk dashboard, and clerk exception detail (about
   1920 px wide), but it has no filesystem access and could not save them into
   `docs/ui-redesign/after/production/`. Headless screenshots from this machine
   are blocked by the network proxy (`ERR_TUNNEL_CONNECTION_FAILED`). No
   production screenshot files exist to attach to this report.

## E. Billing — $0 on all three services (verified live in dashboards)

- **Netlify:** Free plan, 300 credits/month. **238.9 / 300 credits remaining**
  for Nov 15 – Dec 14 (header rounds to 239). $0.00. Production deploy used
  ~0.1 credits.
- **Render:** Free plan (workspace plan shown as "Hobby", Render's free-plan
  name). Service Live. **4.33 / 750 free hours** this month; 18 MB / 5 GB
  bandwidth; 1/25 services. Unbilled month-to-date **$0.00**, projected
  November **$0.00**. No past invoices.
- **Supabase:** Free plan, spend cap **on** ("you will not incur any charges
  for exceeding the Free Plan limits"). Project `ap-invoice-pilot`
  ACTIVE_HEALTHY (Nano, ap-southeast-1). No invoices, no payment methods on
  file, $0.00 credit balance.

## F. Scope preserved

- Exactly two pilot users; no new accounts created.
- Synthetic data only (24 invoices, 81 audit events, 9 open exceptions).
- Mock ERP only; no real invoices, payments, or ERP postings.
- No backend, database, RLS, auth, financial-rule, or hosting change.
- RLS, segregation of duties, audit integrity, and the PKR 500,000 approval
  limit all verified in force (SoD block observed live on E2E-1002; the
  above-limit 403 was proven in the hosted smoke test).
- Backup and restore remain deferred by the founder.
- This approval covered the UI redesign only — not a public or customer launch.

## G. Remaining issues

1. Expired-session live browser check — still open (see §D.1). Not a blocker
   for the demo; verify before any real-data use, as the founder already ruled.
2. Dark-mode production render — not observed live (§D.2). Low risk: same code
   verified locally; deployed CSS contains the rules.
3. Production screenshots as files — not produced (§D.3).
4. "Invoice total —" flash on the exception page while the invoice loads (§C.3).
   Backlog polish; the decision dialog itself always shows the correct total.
5. `/approvals` naming vs its queue content (§C.5). Cosmetic; no change proposed.
6. Protected-routes and expired-session outcomes were previously "checked, not
   passed" — protected routes are now **PASSED**; expired session remains open.

## Post-report note (16:55 PKT)

The verification report and the project records were committed to `main` as
`52abd48` ("docs: post-merge production verification report + PLAN/MEMORY
records") and pushed. Netlify started a deploy for that commit
(`6afc40795ff012c8850dee94`) but it ended **Canceled, build Skipped** — no new
deploy was published. **Production is still the verified deploy
`6afc2e548dc8d7f505a6e0b1` (commit `658e8b7`)**, re-confirmed live at 16:55 PKT:
the site loads, redirects to `/login`, and shows the wordmark and tagline.
Netlify credits at 16:55 PKT: **223.7 / 300** (Free, $0.00), down from 238.9
at 15:37 PKT. **Explained 2026-11-17 ~18:17 PKT (follow-up findings report):**
Netlify charges a flat 15 credits per production deploy; the drop is the
15:37 PKT publish of deploy `6afc2e54` (15 credits) plus ~0.2 credits of
fractional usage. The 238.9 reading was taken just before that charge posted.
The two docs-only deploys (4:54 PM, 4:56 PM) were Canceled with the build
skipped and cost nothing. Period total used 76.3 = 5 production deploys (75)
+ requests 0.3 + compute 0.8 + bandwidth 0.2; there is no build-minutes
credit line.
