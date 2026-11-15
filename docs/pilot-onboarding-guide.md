# Pilot onboarding guide — PayableFix controlled pilot

Prepared 2026-11-15 (Phase 5). The pilot runs on synthetic data only,
with the mock ERP adapter and no LLM. Nothing in this guide deploys
anything, connects a real ERP, or touches real financial data.

Related documents: `docs/pilot-prep.md` (pilot scope and the 9 founder
steps), `docs/pilot-env-values.md` (Render and Vercel values),
`docs/hosted-smoke-test.md` (the smoke test that must pass before the
pilot opens), `docs/phase4-report-2026-11-15.md` (what is already
verified).

## Who the pilot users are

The pilot is the founder's team only: the founder plus up to 2 pilot
users (`docs/pilot-prep.md`). No external users, no public URL shared
anywhere. Nobody is onboarded until the founder names them — this
guide invents no user identities, emails, or credentials. Every
`<...>` below is a placeholder the founder replaces with a real value.

Roles (from `scripts/pilot-users.template.sql`; the role names are the
database values, use them exactly):

| Role | What they can do | Approval limit |
|---|---|---|
| `ap_clerk` | Upload invoices, correct invoice fields | None — no approval authority |
| `approver` | Decide exceptions (approve / reject) | `<pilot-approver-limit>` — the maximum amount, in PKR, they may approve. NULL means they may not approve anything. |
| `admin` | Settings, plus unlimited approval | Unlimited (the limit column is ignored for admin; leave it NULL) |
| `viewer` | Read-only | None |

Starting point from the founder-approval checklist (a starting point,
not a decision): **one clerk, one approver, approver limit 500,000
PKR**. The founder confirms the final list and limits.

## Step 1 — Founder creates each auth user in the Supabase dashboard

Do this first. Nobody can be given a membership until their auth
account exists.

1. Open the Supabase dashboard for project `ap-invoice-pilot`
   (ref `aizmwpvdherbyuznpzur`).
2. Go to **Authentication > Users > Add user**.
3. Enter the pilot user's email (`<pilot-user-email>`) and a strong
   password. Choose a password the user can change later; never send
   a password through chat, and never write one into the repo.
4. Enable **auto-confirm** for the user, so no confirmation email is
   needed. (If auto-confirm is off, the user must click the
   confirmation link in their email before they can sign in.)
5. Repeat for each pilot user (clerk, approver, and admin if the
   pilot has one).

Done looks like: each pilot user appears in **Authentication >
Users** with a confirmed email. If a user does not appear, they were
not created — do not move on to step 2 for them.

## Step 2 — Memberships from the template

Memberships connect an auth user to the pilot tenant and give them
their role. The agent runs this step once the founder has filled in
the placeholders.

**Read this before running the template.** The template targets
the EXISTING seeded tenant **"PayableFix Pilot"** (corrected
2026-11-15, Phase 5 — an earlier version created a new tenant,
which would have split the pilot data). It looks the tenant up by
name and fails loudly if it is missing, and fails loudly if any
listed email has no Supabase Auth user. Re-running it is safe
(`ON CONFLICT DO NOTHING`). Do not run the unfilled template: the
`<...>` placeholders fail the lookup on purpose.

The founder fills in these placeholders (nothing else):

- `<pilot-clerk-email>` — the clerk's email, exactly as created in step 1.
- `<pilot-approver-email>` — the approver's email, exactly as created in step 1.
- `<pilot-approver-limit>` — the approver's limit, e.g. `500000.00` (PKR).
- `<pilot-admin-email>` — the admin's email, if the pilot has an admin.
- Delete the membership rows for roles the pilot does not use.

Then the agent (or the founder, as the database owner, in the
Supabase SQL editor) runs the corrected file. The template looks
each user up by email in `auth.users`; a typo fails the whole
transaction instead of silently creating nothing — that is the
intended behaviour.

Verify after the run (the query is in the template's footer):

```sql
SELECT u.email, m.role, m.approval_limit
FROM public.memberships m JOIN auth.users u ON u.id = m.user_id
JOIN public.tenants t ON t.id = m.tenant_id
WHERE t.name = 'PayableFix Pilot';
```

Done looks like: one row per pilot user, the roles and limits match
what the founder named, and no demo accounts appear. The seed's demo
accounts (`demo1234`) must never exist on hosted — they were never
created there, and they must never be recreated.

## Step 3 — First login

Each pilot user signs in at the pilot web URL
(`<pilot-web-url>`, the Vercel deployment) with their email and
password.

Done looks like: the dashboard loads and shows the pilot tenant's
data (the seeded synthetic invoices). If the dashboard loads but is
empty, or shows another tenant's data, stop — that is an incident
(see `docs/pilot-rollback-incident-response.md`), not a login problem.

This is also the first run of the mandatory login checks in
`docs/hosted-smoke-test.md` section C (sign-in, sign-out, session
persistence after refresh, protected routes, expired-session
handling, tenant and role authorization). All six must pass before
the pilot opens.

## Step 4 — The clerk uploads one synthetic invoice

The clerk signs in and uploads `eval/datasets/samples/sample-03.pdf`
— the clean synthetic invoice from the smoke test
(`docs/pilot-prep.md` step 2). Use a synthetic file only. Never
upload a real supplier invoice.

Done looks like: the upload returns 202, the invoice appears in the
list, and it matches clean (no exception). The file is stored in the
private `invoice-originals` bucket under the tenant-scoped key
`{tenant_id}/{invoice_id}/{file_sha256}.pdf`, and the download
through the API returns the same bytes.

## Step 5 — The approver decides one exception within their limit

The approver signs in, opens an open exception (there are 9 seeded
exceptions), reads the explanation, and approves or rejects it —
staying within their approval limit. The seeded data includes
exceptions below 500,000 PKR; the approver must not approve anything
above their limit — the API returns 403 if they try, and that 403 is
correct behaviour.

Done looks like: the exception shows `approved` (or `rejected`),
an `exception_decided` audit event exists, and the invoice status
updates. The clerk cannot do this step — deciding as the clerk
returns 403, which is also correct behaviour.

## Step 6 — The admin verifies the audit trail

The admin (or the founder) verifies the audit chain after steps 4
and 5. Either run `POST /api/v1/audit/verify` against the deployed API, or
run the verifier from the repo:

```bash
cd apps/api && PYTHONPATH=src uv run python ../../scripts/verify-audit-chain.py
```

Done looks like: `AUDIT VERIFICATION: PASS`, with the event count
grown by the new events from steps 4 and 5 (invoice_uploaded,
match_completed, exception_created if any, exception_decided).
If the chain fails, stop — that is an incident.

## If a step fails

| What you see | What it means | What to do |
|---|---|---|
| Wrong password / sign-in rejected | The auth account's password is wrong, or the account is not confirmed | Reset the password in the dashboard (**Authentication > Users >** the user **> Reset password**); check the email is confirmed (step 1, auto-confirm) |
| 403 "User has no tenant membership" | The auth account exists but has no membership row in the pilot tenant | Check the membership row with the step-2 verification query; re-run the corrected template for that user |
| 403 when deciding or approving | The role or the limit does not allow it | Check the role and `approval_limit` in the verification query; a clerk deciding, or an approver above their limit, is supposed to get 403 |
| 429 on login | The login rate limit (5 logins per 60 seconds, per IP and per email) was hit | Wait 60 seconds and try once; do not retry in a loop |
| Upload returns 409 `DUPLICATE_FILE` | The same file was already uploaded | Expected — upload a different synthetic file; the duplicate check is working |
| Upload of a scanned / image-only PDF ends `failed` with "OCR is not enabled" | The pilot is text-layer only; scans go to manual entry | Expected — do not enable OCR; enter the invoice manually or use a text-layer PDF |
| Browser calls blocked / CORS error | `CORS_ORIGINS` on Render does not yet list the web origin | Set `CORS_ORIGINS` to the deployed web origin and redeploy the API (`docs/pilot-env-values.md` step 3) |
| Dashboard empty or shows another tenant's data | Tenant isolation failure | Stop. This is an incident — see `docs/pilot-rollback-incident-response.md` |

## Rules for the whole pilot

- Synthetic data only. No real supplier invoices, no real PO/GRN
  data, no real money, no real ERP posting (the mock adapter only,
  `ERP_ADAPTER=mock`).
- No LLM (`LLM_PROVIDER=none`). No OCR on scans (text-layer only).
- Never share a password or a credential through chat, and never
  write one into the repo or a document.
- The pilot opens only when the hosted smoke test
  (`docs/hosted-smoke-test.md`) passes end to end, including the
  six login checks. If any step fails, the failure goes in
  `docs/PROGRESS.md` with what was seen — never a claim that it
  passed.
