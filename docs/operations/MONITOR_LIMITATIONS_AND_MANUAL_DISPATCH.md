# PayableFix — Scheduled-Monitor Limitations and Manual-Dispatch Fallback

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @
`23d622d`, RC-3). **Status:** 2026-11-22.
**The claim this document protects:** never tell a pilot user — or a future
customer — that the system is monitored around the clock. It is not.

## What the scheduled monitor is

A GitHub Actions workflow (`.github/workflows/monitoring.yml`), enabled
2026-11-18, running every 6 hours at `17 */6 * * *` UTC (00:17, 06:17, 12:17,
18:17 UTC; 05:17, 11:17, 17:17, 23:17 PKT), plus manual dispatch. Each run is
read-only: it fetches the Netlify site and `/login` (expects 200 + wordmark /
tagline), fetches `/health` with bounded retries for cold starts (3 attempts,
90 s apart, 60 s timeouts), checks the `status` / `db` / `schema_version` /
`llm_provider` / `erp_adapter` fields, and performs one bogus-login probe
expecting **403 FORBIDDEN** ("Password login is disabled"). It logs only URLs,
status codes, and the health JSON — never credentials, tokens, or response
bodies. It needs no secret. Permissions: `contents: read` only. Overall job
timeout: 15 minutes. Cost: $0 (about 240 GitHub Actions minutes/month, well
under the published 2,000-minute free allowance for private repositories;
~30 Render instance-hours/month of the 750-hour allowance; negligible
Supabase/Netlify use).

Alerting is GitHub's built-in failure notification email to the founder's
GitHub notification email. There is no paging, no SMS, no on-call rotation.

## Limitations — observed, not theoretical

1. **Detection window is up to 6 hours.** The check runs 4 times a day. An
   outage between probes is invisible until the next probe — or until a pilot
   user reports it.
2. **Slots have been delayed or missed — measured, not anecdotal.**
   Baseline 2026-11-18 12:17 → 2026-11-22 06:17 UTC (16 slots, B-05 log):
   **9 covered (56%), 7 missed (44%)**; delays on covered slots 8–343 min
   (median 62 min); worst gap between probes 15h22m (00:25 → 15:47 on
   2026-11-19, with the 06:17 slot missed). The log is
   `docs/operations/MONITORING_SCHEDULE_LOG.md` (in the release candidate);
   a 1-week observation window runs 2026-11-22 → 2026-11-29, and its
   verdict is the evidence for judging the D-11 remedy. A missed slot is
   not an outage — it is a gap in coverage — but a gap that coincides
   with an outage means nobody is told. The remedy for a continuing
   pattern is a founder decision (gate C-9 in
   `docs/project/REMAINING_GATES.md`); the workflow itself must not be
   silently "fixed" by an agent.
3. **GitHub disables scheduled workflows after 60 days without repository
   activity.** Any push re-enables the schedule. A quiet repo can therefore
   silently lose its monitoring; the weekly manual check (below) is the
   backstop that catches this.
4. **A failed run is only an email.** If the founder's GitHub notification
   email is not read, or notifications are off, a failure is silent. Only
   GitHub's failure emails are verified as on (2026-11-18); Netlify, Render,
   and Supabase notification settings are unconfirmed — see
   `NOTIFICATION_SETTINGS.md`.
5. **The probes cannot verify:** real-user login success; RLS / tenant
   isolation; private Storage exposure; mock ERP posting (never probed live);
   the protected-route redirect (client-side JavaScript — an HTTP probe sees
   the app shell, HTTP 200); log aggregation or error-rate alerting (none
   exists); anything between probes.
6. **A single slow response is a cold start, not an outage.** The bounded
   retries exist for this reason. Do not treat one slow first response as an
   incident, and do not retry without a bound.
7. **The probes keep the Supabase 7-day inactivity clock reset only while
   they keep running.** A paused monitoring workflow (or a long gap between
   checks) lets the clock run; a Supabase pause then looks like an API outage.

## Manual-dispatch fallback (when a slot is missed, late, or suspect)

Anyone (founder, or agent on founder instruction) can run the check by hand
at any time — no code change, no deploy, no secret needed.

1. **Manual workflow run (preferred — same checks as the schedule):**
   GitHub repo → Actions → "Monitoring (6-hourly probe)" → "Run workflow" →
   Run. Wait for the run; read its log, which names the failing check and the
   observed status on failure. A green manual run after a missed slot proves
   the system is up *now*; it does not prove the missed slot would have passed.
2. **Direct manual checks (if GitHub itself is unreachable):** follow
   `HEALTH_CHECK_RUNBOOK.md` Checks 1–4 (`/login` 200, `/health` with bounded
   retries, Supabase project status, bogus-login 403 probe). These are the
   same checks the workflow performs, run by hand.
3. **Record it.** Note the date, time, which slot was missed/late, which
   fallback was used, and the result — one line in `PLAN.md`. A missed slot
   with no record is a missed slot that will be missed again.
4. **Do not "catch up" by firing the workflow repeatedly.** One manual run
   replaces one missed slot. Repeated runs burn GitHub minutes and wake the
   Render service for no benefit, and a burst of bogus-login probes risks
   tripping the 5-per-60-seconds login rate limit (one probe per run is far
   below it; ten in a minute is not).

## If the schedule itself stops

1. Confirm in the Actions tab whether the workflow is disabled (GitHub
   disables it after 60 days without repository activity) or whether runs are
   failing/skipped for another reason.
2. Re-enable from the same menu ("Enable workflow") — founder action, or agent
   on founder instruction. Disabling/re-enabling monitoring changes no
   application, demo, or billing state; it only stops/starts the probes.
3. While the schedule is stopped, the manual checks in
   `HEALTH_CHECK_RUNBOOK.md` (weekly cadence at minimum, daily if the demo is
   in active use) are the monitoring. Do not leave the demo unmonitored and
   unrecorded.
4. If the pattern of missed/late slots continues, that is gate C-9 — a founder
   decision on the remedy, not an agent-side workaround.

## Disabling monitoring immediately

No code change and no deploy are needed. GitHub Actions UI: repo → Actions →
"Monitoring (6-hourly probe)" → "..." → "Disable workflow". Or delete
`.github/workflows/monitoring.yml` from `main`. A run already in progress
finishes. If GitHub itself is unreachable, the checks simply do not run;
fall back to the manual checks above.

## Related documents

- `docs/operations/MONITORING.md` §3 (the scheduled check), §5 (notifications),
  §6 (what monitoring does not cover), §7 (how to disable).
- `docs/operations/HEALTH_CHECK_RUNBOOK.md` — the manual checks.
- `docs/operations/INCIDENT_RUNBOOK.md` — what to do when a check fails.
