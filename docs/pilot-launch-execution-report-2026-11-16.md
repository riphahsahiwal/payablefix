# PayableFix pilot launch — execution report (2026-11-16, 03:05 PKT)

**Launch decision: NOT OPEN.** The website is fully
configured and the database is verified. The API is not
running yet, there are no pilot users, and the smoke test
and the backup drill have not run. This report says exactly
what was done, what was verified, what is blocked, and who
must do what next. It does not declare the pilot open.

## Short version

Everything the agent can do without the founder's secrets
is now done. The three website settings were added, the
site redeployed, and the sign-in page now shows the pilot
text instead of the demo hint. The CORS setting was saved
on the API service without a redeploy. Supabase was
re-verified from scratch this morning: project healthy,
security rules intact, seeded data correct, audit chain
intact, file bucket private.

Still missing, all founder-side: the two API secrets, the
two pilot email addresses, and revoking the exposed token.
Until the secrets are in, the API cannot start, the smoke
test cannot run, and the backup drill cannot run. The cost
is still $0.

## 1. Completed and independently verified work

### Audit (fresh, 2026-11-16 ~03:00 PKT)

The repository, the deployed services, and Supabase were
re-checked rather than taken from earlier notes:

- **GitHub:** private repo `riphahsahiwal/payablefix`,
  remote HEAD `176f166`, local tree clean. The deployed
  website commit is `176f166`; the app code in it is
  identical to the tested commit `4833c42` — every commit
  since is documentation only.
- **Supabase:** the readiness check passed every item
  (credential works, project ACTIVE_HEALTHY, Singapore,
  Free plan, 6 migrations, auth stub excluded, app role
  not a superuser and cannot bypass row security, forced
  row security on 20 tables, delete rights on exactly
  the three allowed tables, counts 22 invoices / 66 audit
  events / 0 memberships / 21 vendors, JWKS ES256).
- **Audit chain:** verified intact with the app's own
  verification script — 66 events, every invoice has an
  upload event, every exception has a creation event, the
  four decided exceptions match, the one posted invoice
  matches, and the append-only trigger blocks updates.
- **File storage:** the bucket `invoice-originals` is
  confirmed private (one bucket, public = false).
- **Project count corrected:** the organisation holds
  one Supabase project, not two. The free tier allows
  two, so a scratch project for the restore drill would
  fit. An earlier note said two; that was wrong.

### Website (Netlify Free) — fully configured

All three settings were added (public-safe client
values, including the publishable key that is designed
to ship in the browser bundle):

- `NEXT_PUBLIC_SUPABASE_URL` — the project URL.
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` — the publishable key.
- `NEXT_PUBLIC_API_BASE_URL` —
  `https://payablefix.onrender.com`.

The site was redeployed at 03:00 PKT (production deploy
main@`176f166`, 1-minute build, one server function).
Verified live: the sign-in page now reads "Pilot sign-in
— use the account created for you in Supabase." The
demo-accounts hint is gone. The site is still Private.
Credits: 270 of 300 remain (the billing page still shows
30 used from the two earlier production deploys; the
03:00 redeploy's use was not yet reflected when checked).

### API (Render Free) — configured except for two secrets

The CORS setting was saved on the `payablefix` service
with "Save only", so no redeploy was triggered:
`CORS_ORIGINS = https://payablefix.netlify.app`. Nine
environment keys are now present. The two secrets and
nothing else are still missing. The last deploy is still
the first one, failed as expected (47.1s, commit
`8c670e2` — the app refuses to start without the service
key, which is its designed fail-closed behaviour).

### Pilot accounts — prepared, not created

The membership script (`scripts/pilot-users.template.sql`)
was re-checked and is ready. It targets the existing
seeded tenant "PayableFix Pilot" by name, refuses to run
if the tenant is missing, and refuses to run until the
two Supabase users exist. No email addresses were
invented and no accounts were created. It waits for the
founder's two addresses: one clerk (no limit), one
approver (PKR 500,000).

## 2. Live URLs

- Website: `https://payablefix.netlify.app` (Private).
- API: `https://payablefix.onrender.com` (not answering
  yet — down until the secrets are pasted and it is
  redeployed).
- Database/Auth/Storage:
  `https://aizmwpvdherbyuznpzur.supabase.co`.
- Code: `https://github.com/riphahsahiwal/payablefix`
  (private, main, HEAD `176f166`).

## 3. Actual deployed commit

- **Website:** `176f166` — "Full launch report
  (stages 1-7)". App code identical to `4833c42`, the
  commit that fixed the Netlify runtime problem. That
  commit was verified locally before pushing (build
  exit 0, web tests 45 passed, lint 0 errors). The full
  test battery (API 252 passed, web 45, E2E 32,
  evaluation gates pass) was run on the Phase 5 code;
  since then the only code change is the Netlify plugin
  pin, which adds no app code.
- **API:** no working deployment exists yet. The only
  deploy (commit `8c670e2`) failed at startup for the
  missing service key. The next deploy, after the
  secrets, will be from the latest commit.

## 4. Smoke-test results — NOT RUN

The hosted smoke test (`docs/hosted-smoke-test.md`) has
**not run**. It cannot run yet, for two concrete reasons:

1. The API is not running. Every check in the smoke
   test — login, session, protected routes, roles,
   tenant isolation, upload, download, exception
   detection, approval, segregation of duties, ERP mock
   posting, audit verification, error handling — needs
   a live API. The API cannot start until the founder
   pastes `DATABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`
   and redeploys.
2. There are no pilot users. The login, role, and
   segregation checks need the clerk and the approver
   accounts to exist.

What is already verified locally, not on the hosted
stack: the full test battery (API 252 passed, web 45,
E2E 32) and the evaluation gates, all green on the Phase
5 code. Those are local results, not hosted proof, and
are not presented as such.

## 5. Security verification

- **Replacement credential works.** Verified live in
  this morning's re-check (project read returns 200).
- **Exposed token: revocation NOT confirmed.** The
  token pasted in chat on 2026-11-15 ~18:23 is still
  owed a revocation in the Supabase dashboard. Until
  then it must be treated as exposed.
- **Row security:** forced on 20 tables, app role has
  no superuser or bypass rights, delete rights exactly
  the three allowed tables, all re-verified this morning.
- **Audit chain:** intact (see §1), append-only trigger
  verified.
- **File bucket:** private, re-verified this morning.
- **No secret was printed** in any log, report, or
  message. The two API secrets were never entered by
  the agent and are not in this report.
- **Secrets the agent did handle:** only the
  public-safe website values (project URL, publishable
  key, API URL). The publishable key is designed to be
  public and ships inside the website's own code.

## 6. Backup and restore results — NOT RUN

The manual backup and restore drill has **not run**.
The blocker is the database dump: this machine cannot
reach the hosted database directly (the egress proxy
blocks direct Postgres connections — verified in Phase
4), and the Render free tier offers no shell or one-off
job to run the dump from. The dump must be taken from a
machine that can reach the database — the founder's
machine, using the procedure in
`docs/pilot-backup-restore.md` (dump after every pilot
session, minimum weekly; record date, filename, size,
and row counts).

What changed for the better: a scratch project for the
restore half of the drill **is** possible — the free
tier allows two projects and the organisation holds
only one. The earlier assumption that the slots were
full was wrong. Once a dump file exists, the restore
goes into a scratch project first, never over the pilot,
and is verified by row counts and the audit-chain script.

Current recovery position: there is no dump yet, so
there is currently no recovery point. The seeded data
can always be re-created from `scripts/seed-hosted.py`,
but that loses every pilot decision made since seeding.

## 7. Remaining risks

- **The API still cannot start.** Until the two secrets
  are pasted and the service redeploys, nothing hosted
  can be proven end to end.
- **No recovery point exists.** See §6. The first dump
  should be taken the day the pilot opens.
- **The exposed token is still unrevoked.** See §5.
- **A card is on file in the PayableFix workspace**
  (founder-added, for Render's identity check). The
  "nothing can bill" guarantee is weakened while a card
  is on file, in both Render workspaces. Pilot traffic
  is kilobytes, so no overage is expected — but the
  guarantee as first stated no longer holds.
- **Free-tier limits:** the Render service sleeps after
  15 minutes idle (about a minute to wake); Supabase
  pauses after 7 days of inactivity (manual resume);
  Netlify pauses all sites if the 300 monthly credits
  run out (270 remain); Netlify Free is single-seat.
  If any service pauses or hits a limit, it will be
  reported, never upgraded automatically.
- **The old workspace is nearly out of free hours**
  (628.48/750 in November) and its old failed service
  is still there. Nothing was touched there; the
  founder decides its fate.
- **Scan OCR is not production-ready** (overbilling
  recall 0.5833 measured, not gated). The pilot stays
  text-layer only; scanned invoices go to manual entry.

## 8. Founder decisions still required

1. **Paste the two API secrets** in the Render
   `payablefix` service (`DATABASE_URL` and
   `SUPABASE_SERVICE_ROLE_KEY`), then redeploy.
   Everything after this is blocked on this step.
2. **Send the two pilot email addresses** (one clerk,
   one approver), and create the two users in the
   Supabase dashboard first (Authentication > Users >
   Add user, auto-confirm).
3. **Revoke the token pasted in chat on 2026-11-15**
   (dashboard > Access Tokens). If the two tokens
   cannot be told apart, stop and ask — do not guess.
4. **Take the first manual database dump** from a
   machine that can reach the hosted database, and
   copy the file bucket the same day.
5. **Decide the fate of the old `ap-invoice-api-ngrg`
   service** in "My Workspace" (failed, not running).
6. **After the smoke test and the backup drill pass:**
   approve the final results before the pilot opens.
   The pilot is not open until then.

## Appendix — cost

| Service | Plan | Cost |
|---|---|---|
| GitHub `payablefix` | Private repo | $0 |
| Render, PayableFix workspace | Hobby (Free), 0/750 hours | $0.00 billed / projected |
| Netlify `payablefix` | Free, 270/300 credits | $0 |
| Supabase `ap-invoice-pilot` | Free | $0 |
| **Total** | | **$0/month** |

No paid plan, paid add-on, usage-based service, or
upgrade was activated. No payment method was added by
the agent; the only card on file is the one the founder
added himself in the PayableFix workspace.
