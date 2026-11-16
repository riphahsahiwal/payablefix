# PayableFix — Final hosted validation report (2026-11-16)

**Supersedes** `docs/hosted-verification-report-2026-11-16.md`
(the 11:35 report and its 12:00 fix note).

## Plain-English summary

PayableFix is verified working on its free hosting. The API
answers with the database up, the two pilot users can sign
in, the clerk cannot approve anything, the approver cannot
approve above PKR 500,000, nobody can approve their own
upload, tenant data stays separated, the audit trail is
intact, and ERP postings are mock-only with exactly one
posting per invoice. All three services cost $0 this month.

**One thing is NOT verified: backup and recovery.** The
founder decided on 2026-11-16 at ~23:07 PKT not to do the
manual backup or the restore drill now, and he accepts the
risk of losing the current synthetic pilot data. So this
report does not claim backup or recovery readiness. If the
pilot data is lost, it is re-created from the seed script —
every decision made since seeding would be lost with it.

**The pilot is NOT open.** Opening a restricted,
synthetic-data-only demo needs the founder's explicit
approval of this report. Four small items are still open
for him (§11).

No code changed for this report. The verification below is
all against the live deployment; no local test re-run was
needed.

## 1. What was verified, and when

- **2026-11-16 ~12:15 PKT — API smoke test, 20/20 PASS.**
  Unauthenticated and invalid-token requests get 401.
  Clerk and approver sign in and see only their own
  tenant. One invoice uploaded, matched, and its file
  downloaded byte-identical. Clerk cannot decide (403).
  Approver approves under the limit (200) and is blocked
  above it (403 APPROVAL_LIMIT_EXCEEDED). One mock ERP
  posting, idempotent, exactly one posting in the
  database. Cross-tenant reads all return 0 or 404.
  Audit chain intact.
- **2026-11-16 ~23:08–23:13 PKT — fresh verification
  battery, 16 checks, all PASS** (script
  `_bootstrap-logs/tmp/verify-final.py`, log
  `_bootstrap-logs/tmp/verify-final.log`). Two checks
  first printed FAIL and were both traced to wrong
  expectations in the new script, not to the pilot:
  the bucket count (a leftover test file from 2026-11-15,
  §7) and a migration-name substring match (the word
  "auth" inside the legitimate `fix_auth_uid_empty_claims`
  migration, §4). Both were re-verified by hand and pass.
- **2026-11-16 ~23:10 PKT — audit chain, independent
  script, PASS** (`scripts/verify-audit-chain.py`):
  81 events, chain intact, coverage complete,
  append-only trigger blocks UPDATE.
- **2026-11-16 ~23:10 PKT — billing, read-only browser
  check.** Render and Netlify both $0.00 (see §8).
- **2026-11-16 22:00 + 22:46 PKT — web checks, done by
  the founder himself** (see §2).

## 2. Web checks (founder-verified, with two outcomes unconfirmed)

The six-point login checklist:

1. Supabase sign-in — clerk, confirmed 22:00.
2. Sign-out — confirmed 22:00.
3. Session persistence after refresh — confirmed 22:00.
4. Protected routes — checked by the founder himself,
   22:46. **Outcome not confirmed by him — not recorded
   as passed.** (The browser task's earlier check also
   showed the clerk's dashboard, one invoice, one open
   exception, and approve/reject controls, with no
   Other Traders data.)
5. Expired-session handling — checked by the founder
   himself, 22:46. **Outcome not confirmed by him — not
   recorded as passed.** (API level, verified tonight:
   an invalid token gets 401.)
6. Tenant and role authorization — API level verified
   tonight (§3, §4). Web level: the approver signed in on
   the live site 23:49 PKT (sign-in, dashboard, refresh,
   sign-out all pass; `last_sign_in_at` verified
   18:49:48 UTC). **Defect found: the dashboard's Role
   line is blank for both users.** The frontend renders
   `Role: {user.role}` from a top-level `role` field
   (`Shell.tsx:69`, `Me` in `types.ts:160`), but
   `/auth/me` returns the role nested under
   `memberships[]`, so nothing displays. The earlier
   claim that the clerk's role was visible is withdrawn
   — it was never verified and the same defect hides it
   for the clerk too. Role *enforcement* is server-side
   and unaffected (verified §3); only the label is
   missing. Fix proposed: take the role from the first
   membership in the web app and redeploy the web app;
   approval owed (no deploys without approval).

## 3. Permissions — clerk and approver

Verified tonight against the live API:

- Clerk decides an exception → **403 FORBIDDEN**.
  The clerk has no approval authority, as designed.
- Approver approves INV-2026-203 (TOTAL_MISMATCH,
  PKR 286,970.98, under the limit) → **200, approved**.
- Approver approves INV-2026-209 (PRICE_ABOVE_PO,
  PKR 638,641.72, over the limit) →
  **403 APPROVAL_LIMIT_EXCEEDED**. The exception stays
  open. The PKR 500,000 limit is enforced.
- **Segregation of duties — verified tonight.** The
  approver uploaded a new invoice (E2E-1002), corrected
  its total to force a TOTAL_MISMATCH, then tried to
  decide it → **403 SEGREGATION_OF_DUTIES**. The
  uploader cannot decide their own invoice's exceptions.
  That exception stays open by design: there is only
  one approver, and he is the uploader. It is synthetic
  demo data, and it demonstrates the control working.
- A fresh pilot-viewer check was not run with a new
  temporary user tonight. The role-enforcement path it
  would test is the same one the clerk 403 proves
  (a role outside approver/admin gets FORBIDDEN), and
  the noon cross-tenant viewer checks passed
  (other-tenant viewer: 0 pilot rows, 404 on pilot
  invoice and file).

## 4. RLS and tenant isolation

- Project `ap-invoice-pilot` (ref
  `aizmwpvdherbyuznpzur`), Singapore, Free, PostgreSQL
  **17.11**, ACTIVE_HEALTHY.
- Exactly the **6 hosted migrations** applied; the
  local-only auth stub is absent (verified: no filename
  contains "stub", none starts `20261114130000`).
- **FORCE RLS on 20 tables.** DELETE grants exactly
  {exceptions, invoice_lines, match_results}.
  The app role `ap_invoice_app` is not a superuser and
  cannot bypass RLS.
- **RLS probe tonight (as the app role):** with the
  clerk's claims, the pilot member sees 23 invoices,
  20 pilot vendors, 14 exceptions, 72 audit events —
  and **0 rows from the other tenant**. With no claims,
  **0 rows everywhere**.
- The app connects as the restricted role through the
  Session pooler (`ap_invoice_app.<ref>`,
  port 5432). The direct host does not work from
  Render. The superuser connection is gone.
- The broad `anon`/`authenticated` grants on the public
  tables are Supabase's default privileges, present in
  any fresh project — the 21 RLS policies are the real
  control, and the probe above proves they hold.
  Anonymous PostgREST reads return 0 rows.

## 5. Audit integrity

- **API:** `POST /api/v1/audit/verify` →
  `{"intact": true, "checked": 81}`.
- **Script:** `scripts/verify-audit-chain.py` → **PASS**.
  81 events: invoice_uploaded 24, match_completed 25,
  exception_created 15, exception_decided 6 (matches
  the database), invoice_posted 3 (matches the
  database), extraction_completed 2,
  invoice_fields_updated 1. No missing
  invoice_uploaded or exception_created events.
  The append-only trigger blocks UPDATE.
- Every state change in tonight's battery wrote its
  audit event in the same transaction, as designed.

## 6. Mock ERP functionality

- `ERP_ADAPTER=mock` on the live service
  (`/health` reports `"erp_adapter": "mock"`).
- Tonight: INV-2026-203 approved, then posted →
  **200, draft id `MOCK-A5A5091A4311`**. Re-posting with
  the same Idempotency-Key replays (`replayed: true`).
  Re-posting with a different key → **409**.
  Exactly **1 posting** for that invoice in the
  database. No real ERP is connected and no real
  payment can happen.

## 7. Storage

- Private bucket `invoice-originals`. Anonymous list
  returns empty; a direct file URL returns 400.
- The noon smoke-test upload downloads byte-identical
  (md5 `2ae59360becaa5034347415057eadb40` matches the
  local fixture).
- The bucket holds **3 objects**, all accounted for:
  (1) a `.txt` test file from the Phase 4 live storage
  test (2026-11-15 18:47 PKT) — a leftover; the Phase 4
  cleanup check missed it. It is synthetic test data in
  a private bucket, harmless, and can be deleted.
  (2) the noon upload E2E-1001. (3) tonight's SoD
  upload E2E-1002.

## 8. Free plans — $0

Re-verified tonight (read-only):

- **Render, workspace "PayableFix":** service
  `payablefix` Live, deploy `dep-dbtainbm8hqs73abmdog`
  (commit `c767438`, 2026-11-16 11:57:33 PKT).
  Hobby plan, Free instance. **4.98 / 750 free hours**,
  **$0.00 unbilled, $0.00 projected** for November.
  Bandwidth 14 MB / 5 GB. A payment method is on file
  (MasterCard ending 0412, founder-added) — no charge
  is accruing, but the "nothing can bill" guarantee
  does not hold in that workspace the way it would
  with no card at all. The old `ap-invoice-api`
  service in "My Workspace" was viewed and left
  untouched (failed deploy, as before).
- **Netlify, site `payablefix`:** Free plan,
  **254.7 / 300 credits** (Nov 15 – Dec 14), no credit
  card saved. Published production deploy is still
  main@`176f166` (2026-11-16 03:00 PKT); the 12 newer
  doc-only deploys all show Canceled and cost nothing.
  Visibility: Production **Public**, Deploy Preview
  **Public** — the previews still need to go back to
  Private (§11).
- **Supabase:** Free plan, 1 of 2 project slots used.
- **Sign-up is disabled** (`disable_signup: true`),
  so nobody can self-register now that the login page
  is public. New pilot users are created only through
  the dashboard or Admin API.
- Note on the browser's live-site observation: the
  browser opened the site and saw the full dashboard
  with data — because that browser profile already
  held the clerk's signed-in session from the
  founder's earlier sign-in. It did not sign in, and
  nothing was leaked. A truly anonymous visitor still
  sees only the login page (verified 2026-11-16
  21:44–21:45 by anonymous curl and an anonymous
  browser check: `/`, `/login`, `/invoices`,
  `/exceptions` all show the login form, no data).

## 9. Backup and restore — DEFERRED BY FOUNDER

**Not completed. No backup or recovery readiness is
claimed in this report.**

On 2026-11-16 at ~23:07 PKT the founder decided not to
perform the manual database backup or the restore drill
at this stage, and explicitly accepted the risk of
losing the current synthetic pilot data. No dump files,
PostgreSQL installs, or scratch Supabase projects are
to be requested for it.

What that means in practice: the Supabase free tier has
no automatic backups, and no manual dump exists. If the
pilot project is lost or its data is corrupted, the
recovery path is re-running `scripts/seed-hosted.py`
into a fresh project — which restores the seeded data
only. Every decision made since seeding (approvals,
postings, uploads) would be lost. That is the accepted
risk, and it is acceptable only because all pilot data
is synthetic.

The corrected restore procedure (v3, `-L` list
selection, Auth recovery) and the backup guide are
retained unchanged in `docs/safe-restore-plan-2026-11-16.md`
and `docs/first-backup-guide-2026-11-16.md` for when he
asks for them.

## 10. Current data state (2026-11-16 ~23:13 PKT)

- Invoices **24** (22 seeded + 2 uploaded in
  verification: E2E-1001 at noon, E2E-1002 tonight).
- Audit events **81**, chain intact.
- Exceptions **15 total, 9 open** (8 seeded open,
  plus the SoD exception on E2E-1002, minus the
  one approved tonight).
- ERP postings **3** (1 seeded + INV-2026-202 at noon
  + INV-2026-203 tonight), all mock.
- Memberships **2** (clerk + approver, PKR 500,000
  limit on the approver).
- Vendors **21** (20 pilot + 1 other tenant).
- Bucket objects **3** (§7).
- Auth users **2**, both confirmed. Both still share
  the single simple test password set at the founder's
  request on 2026-11-16 ~21:55 — individual strong
  passwords are needed before opening (§11).

## 11. Still open before the demo opens

Founder-side, in order:

1. **Approver web sign-in.** The clerk's web round-trip
   is confirmed; the approver's own sign-in on the live
   site has not been done yet. Five minutes, by him.
2. **Netlify Deploy Preview visibility back to
   Private.** Production Public is his confirmed
   choice; previews being Public contradicts his own
   "keep previews private" instruction. One setting,
   by him.
3. **Individual strong passwords** for the two pilot
   users. They still share one simple test password.
   Set them in the Supabase dashboard; never send them
   in chat.
4. **Real screen-reader walkthrough** before opening
   (checklist item 9, founder/pilot user). The
   automated a11y checks (16) pass; a real
   screen-reader pass has not been done.

Not open: OCR stays text-layer only (scans go to
manual review), ERP stays mock, no real invoices,
no real payments, all services $0.

## 12. The ask

**Approval to open a restricted, synthetic-data-only
demo** — the two pilot users only, synthetic data only,
no external users invited, no real invoices, no real
ERP, no real payments, OCR text-layer only, and no
backup or recovery readiness claimed. The pilot stays
closed until the founder explicitly approves this
report.

## Appendix — live URLs and evidence

- Web: https://payablefix.netlify.app
- API: https://payablefix.onrender.com
  (`/health` → `{"status":"ok","db":"up",
  "schema_version":"v1+v2-applied"}`)
- Supabase project: `ap-invoice-pilot`
  (`aizmwpvdherbyuznpzur`), Singapore, Free,
  PostgreSQL 17.11
- GitHub: `riphahsahiwal/payablefix` (private),
  `main`
- Evidence files (one-off, not committed):
  `_bootstrap-logs/tmp/verify-final.py` +
  `_bootstrap-logs/tmp/verify-final.log`
  (tonight's battery); `_bootstrap-logs/tmp/smoke-api.sh`
  + `smoke-api-results.txt` (noon 20/20).
- Committed docs: `docs/hosted-smoke-test.md`,
  `docs/first-backup-guide-2026-11-16.md`,
  `docs/safe-restore-plan-2026-11-16.md`,
  `docs/pilot-backup-restore.md`,
  `docs/founder-approval-checklist.md`,
  `docs/pilot-env-values.md` (DATABASE_URL corrected
  to the pooler form in this commit).
