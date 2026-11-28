# PayableFix — Restricted Internal Demo: operating instructions

**Status: OPEN as a restricted, synthetic-data-only internal demo**
(approved by the founder 2026-11-17 ~00:42 PKT).
**This is NOT a public launch, NOT customer onboarding, and NOT approval
for real invoices, a real ERP, or any charges.**

## Live URLs

- **Web app (sign in here):** https://payablefix.netlify.app
- **API:** https://payablefix.onrender.com
- API health: https://payablefix.onrender.com/health
  (should read `{"status":"ok","db":"up",...}`).
- Repo (private): https://github.com/riphahsahiwal/payablefix

## Who can use it

Exactly two existing pilot users. No new accounts, no invitations,
no self-registration (sign-up is disabled).

- **AP Clerk** — uploads invoices, corrects fields, views exceptions.
  Cannot approve anything.
- **Approver** — decides exceptions and posts approved invoices.
  Approval limit **PKR 500,000** per invoice. Cannot decide an
  exception on an invoice he uploaded or last edited (segregation
  of duties).

Sign in with the password set for your own account. Never share
passwords in chat. If you forget yours, the founder resets it in
the Supabase dashboard.

## What you can do

- Upload a synthetic invoice (text-layer PDF). The app extracts it,
  matches it against the PO, GRN, contract price, tax, and totals,
  and explains any exception.
- Review exceptions, correct invoice fields, approve or reject
  exceptions as the approver, and post approved invoices.
- Everything is audited: every state change writes an audit event.
- The demo data is the current synthetic dataset (22 seeded invoices
  plus 2 test uploads, and 20 vendors in the demo tenant — a 21st
  vendor belongs to the second, isolation-test tenant and does not
  appear on the demo dashboard) plus whatever the two pilot
  users upload. These counts change as pilot users test the app. One
  synthetic test invoice (E2E-1002) has an exception nobody can
  decide — the approver uploaded it, so segregation of duties blocks
  him. That is the control working, not a bug.

## What you must NOT do

- Do not upload real supplier invoices or real customer data.
- Do not connect a real ERP or make a real payment. Postings are
  mock-only (draft IDs start with `MOCK-`).
- Do not scan invoices for automatic processing — scanned invoices
  go to manual review. The app reads text-layer PDFs only.
- Do not create accounts, invite anyone, or announce the demo.
- Do not upgrade any service or add a payment method.

## Free-tier behaviour (normal, not faults)

- **First load can be slow.** The free API service sleeps after ~15
  minutes idle; the first request can take up to a few minutes to
  wake it. Wait and retry — it normally wakes after inactivity; report
  persistent failures.
- **Supabase pauses after 7 days without activity.** If the app
  stops answering with a database error after a quiet week, tell
  the founder — the project is resumed from the Supabase dashboard.
- **Quotas (as last checked):** Netlify 177.4 of 300 credits left
  this period (last known; expires Dec 15, 2026 — recheck on the
  billing page; each production publish costs a flat 15 credits);
  Render 4.33 of 750 free hours (Nov 17 figure — not re-checked
  since); Supabase within free limits. Current charges are $0;
  monitor usage and billing.

## If something goes wrong

- Tell the founder exactly what you did and what you saw. Do not
  retry a payment or a posting more than once — re-posting with a
  different key is blocked by design (409).
- Do not touch the Render, Netlify, or Supabase dashboards yourself.
- **There is one backup, and it is stale.** One hosted backup was
  created 2026-11-25 (66 tables, 8 auth users, 23 storage files,
  3.6 MB) — it captured only 9 migrations vs 13 live, the daily
  schedule was never installed, and no restore has ever been
  performed. Hosted recovery is **NOT VERIFIED**. If the hosted data
  is lost, it is re-seeded and every pilot decision since that backup
  is lost. That is the accepted risk.

## Before any real-data use (standing condition)

Protected routes were verified live as PASSING on 2026-11-17
(production verification: all protected routes redirect to `/login`
when signed out). The expired-session browser check is still open: it
was not performed live (the verification browser cannot delete
cookies), and the automated regression tests cover it only in local
stub mode — real hosted Supabase session expiration is NOT
independently verified. Both the expired-session verification and a
separate explicit founder approval are required before any real-data
use; this demo approval does not cover it.

## Scope lock

The demo's scope is exactly what the founder approved: two pilot
users, synthetic data only, mock ERP, existing RLS / segregation of
duties / audit / PKR 500,000 limit, public production login page,
private deployment previews, free hosting only. Do not expand it
without his explicit authorization.
