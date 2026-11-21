# PayableFix — Notification Settings (Recommendations)

**Scope:** the restricted, synthetic-data-only internal demo. **Status:** 2026-11-22.
**This document recommends settings; it changes none.** Every item below is a
dashboard setting the founder confirms (or changes) himself. The agent cannot
confirm dashboard settings from here and must not claim they are on.

## Current verified state

| Platform | Setting | State |
|---|---|---|
| GitHub | Failure emails for workflow runs (Settings → Notifications → System → Actions: "Notify me: on GitHub, Email. (Failed workflows only)"); notification email is the founder's GitHub notification email | **Verified on 2026-11-18.** Scheduled-run failure mail goes to the workflow's creator (`riphahsahiwal`), not to every watcher; the repo's watch state ("Participating" only) does not block it. |
| Netlify | Deploy notifications for site `payablefix` (success and failure) | **Unconfirmed.** |
| Render | Deploy and service notifications for service `payablefix` (failed deploys, service suspension) | **Unconfirmed.** |
| Supabase | Project notifications for `ap-invoice-pilot` (inactivity-pause warnings, usage alerts) | **Unconfirmed.** |

Gate C-7 in `docs/project/REMAINING_GATES.md` is exactly this: Netlify /
Render / Supabase alerts confirmed (only GitHub's are verified).

## Recommendations (founder action)

### GitHub — keep, and re-confirm after 2FA

- Keep failure emails on (see above). After enabling 2FA (deadline
  2026-12-08 — see `GITHUB_2FA_CHECKLIST.md`), re-confirm the notification
  email is one the founder reads and that failure mail is not going to spam.
- Note: GitHub disables scheduled workflows after 60 days without repository
  activity; any push re-enables the schedule. A notification setting cannot
  fix that — the weekly manual check is the backstop.

### Netlify — turn on deploy notifications

- Site settings → Notifications for the `payablefix` site: enable deploy
  success **and** failure notifications to the founder's email.
- Purpose: a publish nobody approved (or a failed deploy) is an incident
  (`INCIDENT_RUNBOOK.md` §8/§9) — the founder should hear about it from
  Netlify, not discover it a week later in a manual check.
- If the free tier does not offer the notification the founder wants, record
  that here rather than assuming it — the runbook's response times assume the
  founder is told by email when something fails.

### Render — turn on deploy and service notifications

- Account → Notifications, or the service's notification settings, for the
  `payablefix` service: enable failed-deploys and service-suspension
  notifications to the founder's email.
- Purpose: a suspended service (free-tier limit, or an OOM kill on 512 MB) is
  otherwise invisible until the next 6-hourly probe — or a pilot user reports it.
- Do not enable notifications for the old failed service `ap-invoice-api`
  (`srv-dbt1s58ae00c739dvbdg`) — it is not running and its fate is a separate
  founder decision (see `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`).

### Supabase — turn on project notifications

- Project `ap-invoice-pilot`: enable inactivity-pause warnings and usage
  alerts to an email the founder reads.
- Purpose: the 7-day inactivity pause is the most likely "outage" the demo
  will see, and a warning before the pause is worth more than a diagnosis
  after it. The monitoring probes normally keep the clock reset — a pause
  warning therefore also signals that the probes have stopped.
- Confirm the notification email is the same one used for GitHub/Netlify/
  Render, so failure mail does not scatter across inboxes.

## How to record the confirmations

For each platform, record one line (in `PLAN.md` or in this document's table
above, updated by the founder's confirmation): platform, setting, date
confirmed, and the email it goes to. **Never record a setting as "on" until
the founder has confirmed it in the dashboard.** If a setting cannot be
enabled on the free tier, record that fact and the consequence — do not
assume it.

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
