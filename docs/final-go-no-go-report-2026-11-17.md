# Final Restricted-Demo Launch Verification — PayableFix

**Date:** 2026-11-17 ~00:25 PKT (verification run 2026-11-17 00:05–00:25 PKT)
**Repo:** `riphahsahiwal/payablefix`, branch `main`
**Verdict:** GO.

## Plain-English summary

Everything the founder asked to be verified has been checked and passes.
The hosted pilot is healthy, secure, and still costs $0. The demo may open
for the two pilot users only, with synthetic data only, once the founder
approves this GO decision. Nothing is opened or announced by this report.

## 1. The role-display fix — deployed and verified live for both accounts

- Commit `9799b28` ("Fix dashboard role display: read the role from the
  membership"), pushed to `main`, verified on the remote.
- Netlify production deploy `6afb534d90896e485e34b2f8`, **Published**,
  built 2026-11-17 00:02–00:03 PKT (59 s). It is the currently published
  production deploy.
- Approver (abdullahshafique2019@gmail.com), live browser check 00:08 PKT:
  the dashboard sidebar shows **"Role: Approver"** and
  **"Approval limit: 500000.0000"**. Sign-out returned to the login page.
- Clerk (abdullahshafique9d16363@gmail.com), live browser check 00:37 PKT:
  the dashboard sidebar shows **"Role: AP Clerk"** and **no
  approval-limit line** anywhere in the sidebar footer. Sign-out returned
  to the login page. (He first typed a wrong address and corrected it
  before signing in — his typo, not a finding.)
- Regression tests: web suite **59 passed** (was 45; 10 new membership
  tests + 4 new Shell role tests), `make lint` 0 errors (1 pre-existing
  warning), `pnpm build` exit 0. Server-side authorization, RLS, approval
  limits, and segregation of duties are untouched by the change.

## 2. The four founder tasks — verified

1. **Separate strong passwords.** Founder-confirmed, and independently
   corroborated: both users' `updated_at` is past the 23:22 PKT baseline
   (approver 2026-11-16 19:08:53 UTC, clerk 18:41:59 UTC). Both users have
   signed in with the new passwords since (clerk 23:40 PKT, approver
   23:49 and 00:08 PKT). Separateness and strength cannot be verified
   without the values, which must never be shared.
2. **Netlify visibility.** Verified live in the dashboard 00:19–00:23 PKT:
   **Production Public, Deploy Preview Private.**
3. **Approver web sign-in.** Verified live 23:49 PKT (sign-in, dashboard,
   refresh with session persistence, sign-out) and again 00:08 PKT with
   the correct role label.
4. **Windows Narrator walkthrough.** Founder-confirmed PASSED, no blocking
   accessibility issues. (His word; the walkthrough itself was his.)

## 3. Accounts and memberships

- Exactly **2** Supabase Auth users, both active, both with a membership:
  approver `approver`, approval limit `500000.0000`; clerk `ap_clerk`,
  no approval authority. No other users, no other memberships, no demo
  accounts.
- Self-registration is **disabled** (`disable_signup: true`, verified via
  the Management API). New users can only be created by the controlled
  path.
- `site_url` is `https://payablefix.netlify.app`.

## 4. API health and the restricted database role

- `GET /health` returns HTTP 200 on the first try:
  `{"status":"ok","db":"up","schema_version":"v1+v2-applied"}`.
- Live sessions after health checks: **2 `ap_invoice_app` sessions** via
  the Supavisor pooler, plus only Supabase's internal `pg_net` worker as
  `postgres`. The app runs as the restricted role; the superuser
  connection is gone.
- Live Render deploy is unchanged: `dep-dbtainbm8hqs73abmdog`, commit
  `c767438`, 2026-11-16 11:57:33 PKT. The API code has not changed since
  the 23:13 PKT battery, so the authenticated API checks below rest on
  that battery.

## 5. Security checks — still passing

- **Tenant isolation:** RLS probe as the app role with the clerk's claims:
  pilot member sees 24 pilot invoices, 20 pilot vendors, 81 pilot audit
  events; **0** rows from the other tenant. No claims: 0 rows everywhere.
  FORCE RLS on 20 tables; DELETE grants exactly
  {exceptions, invoice_lines, match_results}.
- **Approval limit PKR 500,000:** the above-limit exception on
  INV-2026-209 (638,641.72 PKR) is still **open**; the approver's
  membership limit is `500000.0000`. The live 403 was verified in the
  23:13 battery.
- **Segregation of duties:** the E2E-1002 exception is still **open** —
  only one approver exists and he is its uploader. The live 403 was
  verified in the 23:13 battery.
- **Mock ERP idempotency:** no invoice has more than one posting (3
  postings, 3 posted invoices). The live replay/409 behaviour was
  verified in the 23:13 battery.
- **Private Storage:** bucket `invoice-originals` is private
  (`public: false`); 3 objects (the Phase 4 test `.txt` leftover and the
  two uploaded PDFs).
- **Audit integrity:** `verify-audit-chain.py` → **PASS**, 81 events,
  chain intact, append-only trigger blocks UPDATE.
- Current data (unchanged since 23:13 PKT): 24 invoices, 81 audit events,
  15 exceptions (9 open), 21 vendors, 3 postings, 2 memberships.

## 6. Free plans — $0, no new charges

- **Netlify:** Free, 239.5 of 300 credits remaining, billing period
  Nov 15 – Dec 14, no card on file.
- **Render:** service Free, Live; 6 of 750 free hours, 14 MB of 5 GB
  bandwidth, $0.00 unbilled, $0.00 projected for November. (The workspace
  plan shows "Hobby" — that is Render's name for the free workspace tier,
  not a paid plan.)
- **Supabase:** org on the Free plan, spend cap enabled, no invoices.
  Two projects in the org (ap-invoice-pilot and case_thread) — both
  pre-existing, within the 2-project free limit.

## 7. Remaining blockers

None. The clerk's live role label — the last open check — was verified
at 00:37 PKT.

### Open items (not GO blockers)

1. **Protected-routes and expired-session web outcomes** — the founder
   checked these himself on 2026-11-16 22:46 but never confirmed whether
   they behaved as expected. They are recorded as *checked, not passed*.
   Mitigating evidence: anonymous visitors see only the login page
   (verified 21:44–21:45), sign-out redirects to login (verified live
   four times across both accounts), and the API returns 401 for
   missing/invalid tokens (verified in the battery). These two are not
   GO blockers for a two-user synthetic demo, but they are open items.

## 8. Permitted demo scope (if the founder approves GO)

- **Who:** exactly the two existing pilot users (AP clerk and Approver).
  No other users, no invitations, no self-registration.
- **What:** the hosted pilot at https://payablefix.netlify.app, API at
  https://payablefix.onrender.com. Synthetic data only; no real supplier
  invoices, no real customer data.
- **Rules:** mock ERP only, no real payments or ERP postings; scanned
  invoices go to manual review (OCR stays text-layer only); the PKR
  500,000 approval limit, segregation of duties, RLS, and the audit
  chain stay in force; every state change is audited.
- **Not in scope:** any external user, any public announcement, any
  paid service or upgrade.

## 9. Risks the founder is accepting

- **No backup or recovery readiness.** Backup and restore are DEFERRED
  BY FOUNDER (2026-11-16 23:07). There is no manual dump and no restore
  drill. If the hosted database is lost, the synthetic pilot data is
  lost; recovery would mean re-seeding from scratch and losing every
  pilot decision since seeding.
- **Free-tier pause.** Supabase Free pauses after 7 days of inactivity;
  Render Free spins down after ~15 minutes (first request after idle
  can take minutes — the evening wake took ~6 minutes once).
- **Free-tier limits.** Netlify 239.5 of 300 credits left this period;
  Render 6 of 750 hours; Supabase within its free limits. Current
  charges are $0; monitor usage and billing. (A card is on file in
  the Render workspace, so the "nothing can bill" guarantee does not
  hold as stated — the $0 figure is what the dashboards show, not a
  guarantee.) Services can pause at the caps.
- **The two unconfirmed web checks** (§7 item 2).
- **The SoD exception on E2E-1002 stays open by design** — only one
  approver exists and he uploaded that invoice, so nobody can decide
  it. It is synthetic demo data demonstrating the control.
- **The leftover Phase 4 `.txt` test object** in the private bucket is
  harmless synthetic data; deletion is optional cleanup.

## 10. Decision

**GO — APPROVED by the founder 2026-11-17 ~00:42 PKT.**

He explicitly approved opening PayableFix as a **restricted,
synthetic-data-only internal demo**, strictly limited to: the two
existing pilot users (AP Clerk and Approver); synthetic invoice and
vendor data only; mock ERP only — no real postings or payments;
existing RLS, segregation of duties, audit logging, and the PKR
500,000 approval limit; public production login page, private
deployment previews; free hosting only, no paid upgrades; no new
accounts, external invitations, or public launch announcement.

He acknowledged that backup and restore are deferred and that
synthetic pilot activity may be lost, and that the protected-route
and expired-session browser outcomes remain unconfirmed — they stay
documented and their verification must be completed before any
real-data use.

**This is NOT approval to onboard customers, process real invoices,
connect a real ERP, or incur charges. Do not expand the demo's scope
without his explicit authorization.**

Operating instructions: `docs/restricted-demo-operating-instructions-2026-11-17.md`.
Live URLs: web https://payablefix.netlify.app, API
https://payablefix.onrender.com (both verified up at approval time:
API /health `ok`, login page 200 with the pilot sign-in text).
