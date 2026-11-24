# PayableFix — Log Review Procedures

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @
`23d622d`, RC-3). **Status:** 2026-11-22.
**Honest limit, stated first:** there is **no log aggregation, no retention
policy, and no error-rate alerting**. Logs live in each platform's own log
stream and are reviewed manually, weekly, by the founder. Nothing here claims
otherwise.

## Where the logs live

| Source | Location | What it shows | Retention |
|---|---|---|---|
| Render API | Render dashboard → service `payablefix` → Logs | API request logs, startup errors, out-of-memory kills, `ApiError` lines with `request_id` | Render free-tier log stream only; no export configured |
| Netlify web | Netlify dashboard → site `payablefix` → Deploys / Functions logs | Deploy/build logs; the static site itself produces no application log stream | Netlify dashboard only |
| Supabase | Supabase dashboard → project `ap-invoice-pilot` → Logs / Database | Postgres and Auth logs (dashboard view) | Supabase free-tier dashboard retention only |
| GitHub Actions | Repo → Actions → workflow runs | Monitoring probe runs, CI runs (including the 6-hourly probe log, which names the failing check and observed status) | GitHub retention for the repo |
| Audit trail (not a log) | `audit_events` table, via `scripts/verify-audit-chain.py` | Every state change, hash-chained, append-only by trigger | Permanent by design while the table exists — but **no backup exists** (see `RECOVERY.md`) |

## What the API logs contain — and what they must never contain

- Every request gets a `request_id` (`req_<12 hex>`), returned on responses and
  in error envelopes. **Quote the `request_id` when reporting any failure** —
  it is how a failure is traced in the Render logs.
- Logs redact Bearer tokens and secrets (`apps/api/src/ap_invoice/logging.py`).
- **Never log, paste, or quote credentials, tokens, invoice contents, or
  personal data while investigating.** If a log line contains such data, do not
  copy it into an incident note, a chat message, or a document — describe it
  ("a token appeared in the log at <time>") and tell the founder.

## Weekly log review (~15 minutes, founder)

1. **Render logs — skim for repeats.** Look for:
   - Repeated `ApiError 401` lines — unexpected auth failures (see
     `MONITORING.md` §2 item 5). A few 401s can come from expired sessions;
     a burst from one IP/email is not normal. Note: the bogus-login probe
     expects **403**, not 401 — a 401 from the probe would mean the
     configuration drifted, not that the probe is "normal" output.
   - Repeated 500s or database connection errors — if `/health` is also
     failing, this is the incident, not the symptom; follow the runbook.
   - Startup errors or out-of-memory kills — the Render Free service has
     512 MB RAM and 0.1 CPU. An OOM kill looks like a sudden outage with a
     clean restart; note the time and the request that preceded it.
   - Any line mentioning a credential, token, or invoice document text — if
     found, stop, do not copy it, tell the founder (possible logging defect).
2. **Monitoring workflow runs.** `gh run list` / Actions tab for the
   "Monitoring (6-hourly probe)" workflow: confirm the last runs passed. A
   failed run names the failing check — open the runbook at that section.
   Record missed/late slots (see `MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`).
3. **Netlify deploys.** Confirm the published deploy is still
   `6b01eda00da4112d6b93b5c8` and no unapproved deploy published.
4. **Supabase dashboard.** Project status `ACTIVE_HEALTHY`; usage within free
   limits (database is kilobytes against 500 MB; storage 1 GB; egress 5 GB).
5. **Record the review.** One line in `PLAN.md` (or the weekly note) with the
   date, what was checked, and anything found — even "nothing found". A
   review with no record did not happen.

## Log review during an incident

1. Note the time of the first failure, the URL, the exact error/status, and
   the `request_id` if the app returned one — **before** opening any log.
2. Render logs for the time of the first failure only; do not go fishing
   through unrelated history while the demo may still be serving errors.
3. For auth incidents: `ApiError` lines around the login attempts, quoted by
   `request_id`; Supabase Auth JWKS endpoint reachability (the founder-run
   `scripts/validate-hosted-supabase.sh --check-only` reports it).
4. For database incidents: Render logs for connection errors; Supabase
   dashboard for project status and database health; `git log` on
   `supabase/migrations/` to confirm no migration or grant changed recently.
5. Preserve the evidence: do not delete logs, audit rows, or files during an
   investigation. Pausing the API/site preserves evidence; deletion destroys it.

## What log review cannot do

- It cannot prove tenant isolation, Storage privacy, or ERP idempotency —
  those are verified by tests, the smoke test, and periodic founder-run
  checks, not by reading logs.
- It cannot reconstruct lost data — there is no hosted backup.
- It cannot see anything between the 6-hourly probes except what a pilot user
  reports. A quiet log is not proof of a healthy system; it is proof nobody
  looked, or nothing logged.

## Related documents

- `docs/operations/MONITORING.md` §2 items 5, 11 and §4 (weekly manual checks).
- `docs/operations/INCIDENT_RUNBOOK.md` §0 (identify → contain → tell → investigate → resolve).
- `docs/observability-review.md` (logging and monitoring gaps as of 2026-11-15).
