# PayableFix — Notification Settings (FR-21)

**Scope:** the restricted, synthetic-data-only internal demo.
**Status:** 2026-11-25 (Phase 4b, `work/final-p4b-ops`).
**Target email for all three platforms: `abdullahhshafiquee@gmail.com`** — the
founder's confirmed account email / public contact on brand accounts.
**This document recommends settings; it changes none.** Every item below is a
dashboard setting the founder confirms (or changes) himself. The agent cannot
confirm dashboard settings from here and must not claim they are on.

## What was tried via API/CLI (2026-11-25)

- **Render:** read-only API check via the connected Render client
  (`render-api.py GET /v1/services/...`): both services report
  `"notifyOnFail": "default"` — i.e. they use the account-default
  notification behaviour; that field does not show which email is
  configured. No notification-settings endpoint is exposed through the
  available Render API client, so the email preference itself is
  **dashboard-only**.
- **Netlify:** no Netlify credential or CLI is connected in this
  environment, so nothing could be read or changed via API — **dashboard-only**.
- **Supabase:** the connected Supabase tool (`sb.py`) exposes only
  `sql` / `functions-list` / `functions-deploy` — no notification
  surface. Supabase's pause-warning emails are in any case automatic:
  they go to the project owner (a warning ~1 week before a pause, and a
  confirmation once paused). There is no toggle to switch on — the
  check is that **the project owner's email is one the founder reads**.
- **GitHub:** already verified on (2026-11-18); see below. The only open
  GitHub item is the notification-email freshness check in
  `GITHUB_2FA_CHECKLIST.md` step 3 (older docs record
  `abdullahmughal1749@gmail.com`, which stopped being the account's
  primary email on 2026-11-04).

## Current verified state

| Platform | Setting | State |
|---|---|---|
| GitHub | Failure emails for workflow runs (Settings → Notifications → System → Actions: "Notify me: on GitHub, Email. (Failed workflows only)"); notification email is the founder's GitHub notification email | **Verified on 2026-11-18.** Scheduled-run failure mail goes to the workflow's creator (`riphahsahiwal`), not to every watcher; the repo's watch state ("Participating" only) does not block it. Re-confirm the email itself after 2FA (see `GITHUB_2FA_CHECKLIST.md` step 3). |
| Netlify | Deploy notifications for site `payablefix` (success and failure) to `abdullahhshafiquee@gmail.com` | **Unconfirmed — founder dashboard step below.** |
| Render | Deploy and service notifications for service `payablefix` (failed deploys, service suspension) to `abdullahhshafiquee@gmail.com` | **Unconfirmed — founder dashboard step below.** API read 2026-11-25: `notifyOnFail: default` on both services (default behaviour, not proof of the email). |
| Supabase | Project `ap-invoice-pilot` pause warnings + usage alerts (automatic to the project owner) | **Unconfirmed — founder dashboard step below.** No toggle exists; confirm the owner email is `abdullahhshafiquee@gmail.com` (or another inbox the founder reads). |

Gate C-7 in `docs/project/REMAINING_GATES.md` is exactly this: Netlify /
Render / Supabase alerts confirmed (only GitHub's are verified).

## Exact founder steps (click-by-click)

Do these in your own browser, signed in to each platform. Each takes ~2 minutes.

### Netlify — deploy notifications for site `payablefix`

1. Open https://app.netlify.com → select the **`payablefix`** site
   (not any other site).
2. **Site settings** (left sidebar, near the bottom) → **Notifications**
   (under "Build & deploy" / "General" — the exact section label varies;
   it is the Notifications page for the site).
3. Under **Deploy notifications** (or "Email notifications"), add a
   notification for **Deploy succeeded** and one for **Deploy failed**,
   each to **`abdullahhshafiquee@gmail.com`**. If the form offers a
   choice of events, enable at minimum: deploy started / succeeded /
   failed — failed is the one that matters; succeeded confirms an
   unexpected publish.
4. Save. Confirm the two entries list the address above.
5. If the free tier does not offer the notification you want, record
   that here rather than assuming it — the runbook's response times
   assume the founder is told by email when something fails.

### Render — deploy and service notifications for service `payablefix`

1. Open https://dashboard.render.com → **Account Settings** (avatar menu,
   top right) → **Notifications** (or, if the account page shows no
   Notifications section, open the **`payablefix`** service →
   **Settings** → notification / alert settings on the service page).
2. Enable email notifications for **failed deploys** and for **service
   suspension / service down** (free-tier wording may be "Deploy failed"
   and "Service suspended"), addressed to
   **`abdullahhshafiquee@gmail.com`**.
3. Save. Confirm the toggles are on and the address is the one above.
4. Do **not** enable notifications for the old failed service
   `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) — it is not running and
   its fate is a separate founder decision (see
   `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`).

### Supabase — project `ap-invoice-pilot` (no toggle; confirm the owner email)

1. Open https://supabase.com/dashboard → select project
   **`ap-invoice-pilot`**.
2. There is no pause-notification toggle to switch on: Supabase sends
   the inactivity-pause warning (~1 week before) and the paused
   confirmation automatically to the **project owner**. Confirm the
   project owner is the founder's account and its email is
   **`abdullahhshafiquee@gmail.com`** (or another inbox the founder
   reads daily). If the owner is a different account, note it here —
   the warning is only useful if the founder sees it.
3. While there: **Settings → Usage** — glance at database / storage /
   egress against the free limits (500 MB / 1 GB / 5 GB). No alert
   threshold needs setting on the free tier; the weekly manual check
   covers it.

### GitHub — keep, and re-confirm after 2FA

- Keep failure emails on (see above). After enabling 2FA (deadline
  2026-12-08 — see `GITHUB_2FA_CHECKLIST.md`), re-confirm the notification
  email is one the founder reads and that failure mail is not going to spam.
- Note: GitHub disables scheduled workflows after 60 days without repository
  activity; any push re-enables the schedule. A notification setting cannot
  fix that — the weekly manual check is the backstop.

## How to record the confirmations

For each platform, reply with one line (the agent records it in the
decision register and updates the table above):

`FR-21: Netlify on [date], Render on [date], Supabase on [date] — all to abdullahhshafiquee@gmail.com`

**Never record a setting as "on" until the founder has confirmed it in the
dashboard.** If a setting cannot be enabled on the free tier, record that fact
and the consequence — do not assume it.

## What notifications do not do

- They do not monitor RLS, Storage privacy, ERP idempotency, or real-user
  login success — those stay manual/test-based by design.
- They do not page, SMS, or rotate an on-call — there is no on-call. The
  founder is the whole escalation path.
- They do not replace the weekly manual checks (`HEALTH_CHECK_RUNBOOK.md`,
  `LOG_REVIEW.md`). A notification that never fires is not proof the system
  is healthy.

## Related documents

- `docs/operations/MONITORING.md` §5 (notifications to confirm) and §6 (what
  monitoring does not cover).
- `docs/operations/GITHUB_2FA_CHECKLIST.md` (this folder).
- `docs/project/REMAINING_GATES.md` — gate C-7.
- `docs/project/FOUNDER_DECISION_REGISTER.md` — FR-21 (§2 + §1A C-13).
