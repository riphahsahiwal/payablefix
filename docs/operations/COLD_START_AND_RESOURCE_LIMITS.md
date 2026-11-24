# PayableFix — Cold-Start Behaviour and Resource-Limit Monitoring

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @
`23d622d`, RC-3). **Status:** 2026-11-22. All figures below are the verified
post-RC-3 figures unless a different date is stated.

## Cold-start behaviour — what is normal

| Service | Behaviour | What it looks like | What to do |
|---|---|---|---|
| Render API (Free) | Sleeps after ~15 min idle; 512 MB RAM, 0.1 CPU | First request after idle can take minutes to wake; `/health` times out once, then answers | Bounded retries only: 3 attempts, 90 s apart, 60 s timeout each. One slow first response is normal. Three consecutive failures = incident (SEV-2). Never retry without a bound. |
| Netlify web (Free) | Static site; no sleep in the same sense | Serves immediately; a slow load is a network/CDN matter, not a wake | No retries needed. A non-200 is an incident, not a cold start. |
| Supabase (Free) | Pauses after 7 days without activity | Site loads but every action fails with database errors; `/health` reports `db: down` or times out | Founder resumes the project from the dashboard (`INCIDENT_RUNBOOK.md` §10). This is expected behaviour after a quiet week, not a bug. The 6-hourly probes generate activity as a by-product and normally keep the clock reset. |

**Rules:** never treat one slow response as an outage; never treat a cold start
as proof the system is healthy either (a service that wakes is not a service
that passed its checks — the checks still have to run). A demo given to a
prospect should be woken (one `/health` fetch) a few minutes before the call,
so the first thing the prospect sees is not a loading screen — see
`docs/demo/SALES_PACKAGE.md`.

## Resource limits (free tiers — what happens at the limit)

| Service | Allowance | At the limit | Current use (verified) |
|---|---|---|---|
| Netlify Free | 300 credits/month; production deploy 15 credits; 1 GB bandwidth 20 credits; 10k requests 2 credits; 1 GB-hour compute 10 credits | All sites pause until next cycle; **no charge possible** (no payment method on file) | **192.8/300 credits remaining** (verified 2026-11-22 00:42 PKT: 7 production deploys / 105 credits, 107.2 consumed, period Nov 15 – Dec 14, 2026). Next reset Dec 15, 2026. |
| Render Free | 750 instance-hours/month; 512 MB RAM; 0.1 CPU; 5 GB bandwidth; 500 build minutes | Services suspend for the rest of the month | Low single-digit hours used; monitoring wakes add ~30 instance-hours/month. A second always-on service would not fit. |
| Supabase Free | 500 MB database; 1 GB storage; 5 GB egress; 50k monthly active users; **no automatic backups** | Project pauses after 7 days without activity; spend cap prevents charges | Within limits; data is kilobytes; spend cap on. |
| GitHub Actions (private repo) | Published free allowance 2,000 minutes/month — confirm in Settings → Billing before enabling scheduled work | Extra minutes are billable — do not enable new scheduled work without checking | Monitoring ~240 min/month; CI adds roughly 80–190 min/month. Well under the allowance. |

## Netlify credit monitoring (weekly, founder — ~5 minutes)

1. Netlify dashboard → Billing → General. Record: credits remaining, credits
   consumed, production deploys this period, period end date.
2. **Current baseline (2026-11-22 00:42 PKT): 192.8/300 remaining; 7 production
   deploys / 105 credits; 107.2 consumed; Free plan $0.00; no payment method;
   period Nov 15 – Dec 14, 2026.**
3. Before any release, check the balance (`RELEASE_CHECKLIST.md` §3 / the
   release approval package): each production publish costs a flat 15 credits.
   At the current balance, ~12 more production publishes fit before the
   Dec 15 reset — but the balance also drifts by ~0.1–0.2 credits of compute
   use per publish (the RC-3 publish posted 107.2 consumed against an expected
   107.1). Budget for the drift.
4. **Cost-saving rules (mandatory):** every docs-only commit carries
   `[skip netlify]` in its message; releases are batched, never published one
   commit at a time; a failed build that never publishes costs nothing, but a
   published deploy that fails the smoke test costs 15 credits to publish
   *and* 15 more to roll back — which is why the smoke test runs before
   publishing, not after.
5. A sudden credit drop means a publish happened that nobody approved, or a
   deploy loop. That is an incident (`INCIDENT_RUNBOOK.md` §9): check the
   Netlify deploys page, list every deploy in the window with status and
   commit, match each 15-credit step to a deploy. The Nov 17 15.2-credit drop
   was investigated and explained (the release publish itself) — do not
   re-investigate it.
6. If credits hit zero, the sites pause until the next cycle (Dec 15, 2026).
   There is no way to buy more on the free plan and no payment method on file,
   so there is no charge to dispute. Tell the pilot users the demo is paused
   and why. **Never add a payment method to "fix" a pause.**

## Render availability checks (weekly, founder)

1. Render dashboard → service `payablefix` → confirm: live deploy
   `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`; status healthy; instance-hours used
   this month.
2. Confirm the service is still Free / Oregon / Auto-Deploy Off. Auto-Deploy
   Off matters: a push to `main` must never silently deploy. If it is ever on,
   that is a configuration drift to report, not to fix quietly.
3. Confirm the old failed service `ap-invoice-api`
   (`srv-dbt1s58ae00c739dvbdg`) is still present and still not running — see
   `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`. Do not delete it without
   the founder's decision.
4. Watch instance-hours and 5 GB bandwidth. A second always-on service does
   not fit the 750-hour allowance alongside the monitoring wakes.

## Supabase project status checks (weekly, founder)

1. Supabase dashboard → project `ap-invoice-pilot` → status `ACTIVE_HEALTHY`;
   usage within limits (database kilobytes vs 500 MB; storage vs 1 GB; egress
   vs 5 GB).
2. Confirm the spend cap is still on. Confirm no payment method has been added.
3. The 7-day inactivity pause is the limit that matters most — see
   `MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`. If pauses keep happening, the
   fix is more regular activity (the monitoring check) or a conversation about
   whether the demo needs a different home — not a paid upgrade without approval.
4. **No automatic backups exist on Supabase Free.** Backup/restore hosted
   execution is founder-deferred; RPO 24h / RTO 48h are provisional planning
   targets, not guarantees. See `docs/operations/RECOVERY.md` (capability
   NOT VERIFIED) and `docs/compliance/BACKUP_RESPONSIBILITIES.md`.

## Related documents

- `docs/operations/MONITORING.md` §2 item 10 (quota checks), §3 (scheduled check).
- `docs/operations/INCIDENT_RUNBOOK.md` §1, §9, §10.
- `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` — the deploy register.
- `docs/operations/RECOVERY.md` — what would be lost without a backup.
