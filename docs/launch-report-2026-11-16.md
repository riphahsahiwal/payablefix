# PayableFix pilot launch — full report (2026-11-16)

**Status: IN PROGRESS, not fully complete.** Stages 1 and 2 are done
except for two secrets the founder pastes himself. Stages 3–5
cannot run until those secrets are in. This report covers
everything done and verified so far, and names exactly what is
still owed and by whom. The final report — with the hosted
smoke-test results and the pilot-open decision — follows after
the founder steps below are done.

## Short version

The code is on GitHub in a private repo, verified clean of
secrets. The website is live on Netlify Free and renders the
real sign-in page. The API service exists on Render Free in
its own workspace at `https://payablefix.onrender.com`, but
it is not running yet: it refuses to start until the founder
pastes two secrets into its dashboard. The database, logins,
and file storage on Supabase Free are ready and were verified
earlier. No pilot users exist yet — the founder has not sent
their email addresses. The exposed Supabase token from
2026-11-15 has not been confirmed revoked. Nothing has been
paid. The total cost so far is $0.

**What is blocking completion:** three founder actions.
Paste the two API secrets and redeploy; add three settings
to Netlify; send the two pilot email addresses and revoke
the exposed token. Then the smoke test, the backup drill,
and the final report can run.

## 1. GitHub — DONE and verified

A private repository named `payablefix` was created at
`https://github.com/riphahsahiwal/payablefix` on 2026-11-16
~02:00 PKT. The complete local history was pushed: 48
commits, remote HEAD `9feef0e`, verified live with
`git ls-remote` at 02:52 PKT. The repository is private,
never public.

Before pushing, the whole history was audited: 40 commits
and 540 files at the time, scanned for API keys, passwords,
tokens, database credentials, and private keys. The scan
found none. The audit also confirmed the demo password
`demo1234` appears in local-only test and seed files, and
that no real personal email is in the repo.

One failure happened on the way. The first push was refused
because the GitHub CLI token lacked the `workflow` scope,
which GitHub requires to push workflow files. The founder
authorised the extra scope himself in the browser, and the
push then succeeded. No code or history was changed to work
around it.

## 2. Hosting — DONE except for two secrets

### 2.1 API on Render Free — service created, not running

The API service is **`payablefix`** in a new Render
workspace also called **PayableFix**. Its URL is
**`https://payablefix.onrender.com`**. It is on the Free
plan (Docker, Oregon region, auto-deploy off, health check
path `/health`). Eight non-secret settings are confirmed
set. The two secrets and the CORS setting are still unset,
for the founder to paste.

The first deploy ran once and failed, exactly as expected.
The build succeeded, then the app stopped at startup with
a settings error: the service key is required when file
storage is on Supabase. That is the app protecting itself
— it refuses to start half-configured. It was not retried.

The service was reached in steps, and two of them changed
the plan:

- The first service was created in the old workspace ("My
  Workspace"), which already runs the four Elarigent
  services. That workspace's free hours were already at
  628.48 of 750 for November. The 750 hours are shared
  across the whole workspace, not per service, so about a
  day of running was left. A card was also already on file
  there, before this work began.
- The founder chose a separate workspace. The new
  workspace was created on the free plan with a fresh
  0 of 750 hours and no card on file.
- But Render would not create any service in the new
  workspace without a card on file — both the Blueprint
  path and the manual path stopped at an "Add Card"
  dialog (a temporary $1 authorisation, "You won't be
  charged"). No card was entered by the agent.
- The founder added a card himself in the new workspace.
  The service was then created there.
- The founder then asked for the clean URL
  `payablefix.onrender.com`. Renaming the service did not
  move its URL — the name changed, the address stayed on
  the old suffixed URL. The old service (never ran, no
  data) was deleted and recreated under the clean name,
  which was free. The new service ID is
  `srv-dbt2h6mi0phs73egp68g`.

Billing in the new workspace: card on file (founder-added),
0 of 750 free hours used, $0.00 unbilled, $0.00 projected
for November. The old workspace was not touched. Its old
service (`ap-invoice-api-ngrg`) still exists there, failed
and not running; the founder decides its fate.

Checked at 02:52 PKT: `https://payablefix.onrender.com/health`
does not answer (the request times out). That is the
expected down state until the secrets are pasted and the
service is redeployed.

### 2.2 Website on Netlify Free — live and rendering

The site is **`https://payablefix.netlify.app`**, on the
Free plan. It renders the real app: the home page
redirects to the sign-in form. It is still Private — only
the signed-in owner sees it.

The first deploy built cleanly but showed a "Page not
found" on every page, even for the owner. The cause was
that Netlify did not run the Next.js Runtime for this
monorepo: it published the raw build folder as a static
site and uploaded zero functions, so nothing served the
pages. The fix was to declare the runtime plugin
explicitly (`@netlify/plugin-nextjs` 5.16.7, in the app's
package and in `netlify.toml`). The redeploy was verified
live at 02:25 PKT: the build log shows the runtime
running, one server function is active, and the pages
render.

Verified again at 02:53 PKT: **270 of 300 credits
remain** for the period Nov 15 – Dec 14. The published
production deploy is the runtime-fix deploy (02:24 PKT);
four later doc-only pushes were cancelled by Netlify
before running, so they cost nothing. The site is still
Private, and no environment variables are set yet.

The sign-in page currently shows the demo-accounts hint.
That is the display for when the Supabase settings are
missing. It switches to the pilot sign-in text once the
founder adds the three settings below.

Checked at 02:52 PKT: the site answers HTTP 401 to an
anonymous request. That is the Private-site protection
working, not an error — the owner view renders the app.

### 2.3 Supabase Free — ready and verified

The hosted project is **`ap-invoice-pilot`**
(`https://aizmwpvdherbyuznpzur.supabase.co`), Free plan,
Singapore region. Verified through the Supabase
Management API, most recently 2026-11-16 ~01:00 PKT:
project healthy, 6 migrations applied, forced row-level
security on 20 tables, the app role has no superuser or
bypass rights, delete rights are exactly the three tables
the design allows, and the seeded data counts match the
local seed (22 invoices, 66 audit events, 0 memberships,
21 vendors). The audit hash chain was verified intact.
The private file bucket `invoice-originals` is confirmed
private. The live storage check in Phase 4 proved an
upload, a byte-identical download, a cross-tenant denial
(404, never the bytes), and a deletion.

One gap in the latest browser check: the Supabase
dashboard could not be opened in the browser because
that browser has no signed-in Supabase session, so it
landed on the sign-in page. The project state above was
verified through the API, not the dashboard, and stands.

## 3. Pilot accounts — NOT STARTED, waiting on the founder

No pilot users exist. The founder has not yet sent the two
email addresses. Nothing was invented: no demo accounts
and no default passwords were created on the hosted
project, and none will be.

Everything is ready for when the addresses arrive. The
membership script targets the existing seeded tenant
"PayableFix Pilot" (it was corrected in Phase 5 — the old
version would have created an empty tenant). One clerk
with no approval limit, one approver with a limit of
PKR 500,000. The founder creates the two users in the
Supabase dashboard first (Authentication > Users > Add
user, auto-confirm), then the agent runs the membership
script and verifies one row per user with the approver
limit set.

## 4. Security — replacement credential verified; revocation NOT confirmed

The replacement Supabase credential works: it was
verified live most recently at ~01:00 PKT (project read
returns 200, project healthy). No secret has been printed
in any log or report.

The token the founder pasted in chat on 2026-11-15
~18:23 has **not been confirmed revoked**. That is a
founder dashboard step (Supabase dashboard > Access
Tokens). Until it is revoked, it must be treated as
exposed. If the two tokens cannot be told apart by name
and creation time, stop and ask — do not guess which one
to revoke.

## 5. Verification — NOT RUN, blocked on the API

The hosted smoke test (`docs/hosted-smoke-test.md`) is
written and ready. It cannot run yet because the API is
not up: it needs the two secrets pasted, a redeploy, and
a 200 from `/health`. The Netlify settings must also be
in first, so the website and the API can talk to each
other. The mandatory six-point login checklist (sign-in,
sign-out, session after refresh, protected routes,
expired-session handling, tenant and role checks) is part
of that run.

The manual backup and restore drill is also still owed.
On the free tier there are no automatic backups — that
was corrected in Phase 5. Recovery is a manual database
dump after each pilot session (minimum weekly) plus a
same-day copy of the file bucket, with the restore drill
run into a scratch project, never over the pilot. No dump
exists yet, so there is currently no recovery point.

## 6. Launch conditions — holding

OCR stays disabled: scanned invoices go to manual entry,
and the pilot stays text-layer only. The ERP stays in
mock mode. No real payments and no real ERP transactions.
No external users have been invited, and the pilot is not
open. It opens only when the smoke test, the backup drill,
and the approval checks all pass with evidence, and only
when the founder explicitly approves those final results.

## 7. Failures and limitations — stated plainly

- **Render needs a card for a new workspace.** The
  pre-push audit said Render needs no card. That was
  wrong for a new workspace: Render requires a card for
  identity verification before the first service can be
  created, even on free. The founder added the card
  himself. Every other free backend host evaluated also
  asks for a card, so switching hosts would not have
  avoided this.
- **A card on file weakens the "nothing can bill"
  guarantee.** With a card on file, overage charges could
  bill instead of suspending. Both Render workspaces now
  have a card on file (the old one pre-existing, the new
  one founder-added). The pilot's traffic is kilobytes,
  so no overage is expected — but the guarantee as first
  stated no longer holds.
- **Renaming a Render service does not move its URL.**
  Confirmed live twice now. A new URL needs a
  delete-and-recreate.
- **Netlify's auto-detection missed the Next.js Runtime
  for this monorepo.** Fixed by declaring the plugin
  explicitly; the log line must be checked after every
  deploy.
- **Free hours are shared per workspace, not per service.**
  The old workspace is nearly exhausted (628.48/750).
  The new workspace starts fresh (0/750).
- **Free-tier limits that still apply:** the Render
  service sleeps after 15 minutes idle (about a minute
  to wake); Supabase pauses after 7 days of inactivity
  (manual resume from the dashboard); no automatic
  backups on Supabase Free; Netlify pauses all sites on
  the account if the 300 monthly credits run out (270
  remain); Netlify Free is single-seat.

## 8. Actual monthly cost — $0

| Service | Plan | Cost |
|---|---|---|
| GitHub `payablefix` | Private repo, free | $0 |
| Render, PayableFix workspace | Hobby (Free), 0/750 hours | $0.00 billed, $0.00 projected |
| Netlify `payablefix` | Free, 270/300 credits | $0 |
| Supabase `ap-invoice-pilot` | Free | $0 |
| **Total** | | **$0/month** |

No paid service, subscription, or trial was activated.
The only card on file in the new workspace is the one
the founder added himself for Render's identity check.

## 9. Remaining actions — in order

**Founder:**

1. In the Render dashboard, open the `payablefix`
   service and paste `DATABASE_URL` (app-role connection;
   the password is in the file he holds) and
   `SUPABASE_SERVICE_ROLE_KEY` (the legacy service key
   from the Supabase dashboard, Settings > API > Legacy
   API keys). Then redeploy the service.
2. In Netlify (Site settings > Environment variables),
   add `NEXT_PUBLIC_SUPABASE_URL`
   (`https://aizmwpvdherbyuznpzur.supabase.co`),
   `NEXT_PUBLIC_SUPABASE_ANON_KEY` (the publishable key
   from the file he holds), and `NEXT_PUBLIC_API_BASE_URL`
   (`https://payablefix.onrender.com`). Then redeploy
   the site (or let the next push deploy it).
3. Send the two pilot email addresses (one clerk, one
   approver), and create the two users in the Supabase
   dashboard first.
4. Revoke the token pasted in chat on 2026-11-15 ~18:23
   (dashboard > Access Tokens).
5. Decide what to do with the old `ap-invoice-api-ngrg`
   service in "My Workspace" (failed, not running).
   Leaving it costs nothing while it is not running.

**Agent, once the above are done:**

6. Verify `GET https://payablefix.onrender.com/health`
   returns 200. Set `CORS_ORIGINS` on Render to exactly
   `https://payablefix.netlify.app` and redeploy the API.
7. Run the membership script for the two pilot users
   and verify the approver limit of PKR 500,000.
8. Run the full hosted smoke test, including the
   six-point login checklist, tenant isolation, upload
   to approval, ERP mock posting, and audit-chain
   verification.
9. Take the first manual backup and run the restore
   drill into a scratch project, timed.
10. Issue the final report with the smoke-test results.
    The pilot opens only on the founder's explicit
    approval of those results.

## Appendix — evidence and file map

- Repo: `https://github.com/riphahsahiwal/payablefix`
  (private, main, 48 commits, HEAD `9feef0e`).
- API: `https://payablefix.onrender.com` (service
  `payablefix`, `srv-dbt2h6mi0phs73egp68g`, PayableFix
  workspace, Free).
- Website: `https://payablefix.netlify.app` (site
  `payablefix`, Free, Private).
- Database/Auth/Storage:
  `https://aizmwpvdherbyuznpzur.supabase.co`
  (project `ap-invoice-pilot`, Free).
- Report sources: `docs/PROGRESS.md` (stage log),
  `docs/zero-budget-launch-plan.md` (the $0 plan),
  `docs/pre-push-audit-report-2026-11-16.md` (pre-push
  audit), `docs/hosted-smoke-test.md` (the pending
  verification), `docs/pilot-env-values.md` (exact
  values), `docs/FOUNDER-LAUNCH-PLAN.md` (execution
  plan), `PLAN.md` (current status).
