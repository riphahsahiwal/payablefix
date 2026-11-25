# PayableFix — Bogus-Login Smoke Probe (FR-35)

**Scope:** the hosted smoke check's bogus-login probe — the only
non-purely-read operation in release smoke and in the 6-hourly
monitoring workflow.
**Status:** documented + live-verified 2026-11-25 (Phase 4b,
`work/final-p4b-ops`). The founder acknowledgment itself is still
owed — see "Acknowledgment owed" below.

## The probe, exactly

- **Request:** `POST https://payablefix.onrender.com/api/v1/auth/login`
  with body `{"email":"monitoring-probe@invalid.test","password":"not-a-real-password"}`
  (monitoring workflow) — a **fictitious account**: the email domain
  `.invalid.test` cannot exist, and the password is not a real password.
- **Expected result:** HTTP **403 FORBIDDEN**, body
  `{"error":{"code":"FORBIDDEN","message":"Password login is disabled: sign in through Supabase Auth.",...}}`.
  The hosted API has password login disabled (sign-in goes through
  Supabase Auth), so 403 proves the auth path is answering **and**
  that the disabled-password-login configuration is still intact.
  A 500, a timeout, a 401, or a 200 for a bogus login is an incident:
  the auth path is down, or the configuration drifted (password login
  re-enabled).
- **Frequency:** once per monitoring run (every 6 hours, when the
  schedule fires) and once per hosted smoke test.

## Disclosed side effects (acknowledged here)

- The probe writes **no audit event, no session, no database row**.
  The email is nonexistent, so the `login_failed` audit event (known
  accounts only) does not fire.
- Its only hosted side effects are **two ephemeral Render log lines**
  (the rejected request and the rate-limit bookkeeping, per
  `docs/project/RELEASE_PROCEDURE_21PCT.md` §3.1). Render log lines
  rotate; they are not stored in the application database and are not
  visible to pilot users.
- Do not look for the probe in `audit_events` — it is not there, and
  its absence is not a gap.
- Rate limit: 5 login attempts per 60 seconds per IP and per email.
  One bogus login every 6 hours is far below it.

## What is never done

- **Never probe with a pilot user's real email or password**, and
  never automate a successful login. Only the two pilot users (or the
  founder, with their cooperation) can test real sign-in, and that is
  part of the post-release smoke test, not a probe.
- Never fire the probe in a burst: repeated manual dispatches risk
  tripping the 5-per-60s login rate limit. One probe per run; one
  manual run replaces one missed slot at most.

## Live verification (this phase)

- **2026-11-25 ~03:40 UTC** (Phase 4b, read-only probe from the VM):
  `POST /api/v1/auth/login` with the fictitious account above
  returned **HTTP 403** with `code: FORBIDDEN` and message
  "Password login is disabled: sign in through Supabase Auth."
  (request id observed in the response, not recorded here — it is
  ephemeral). Matches the expected result exactly.
- The same probe inside scheduled monitoring run **45501320105**
  (2026-11-24 18:17 slot) never executed: that run failed earlier, at
  the health step, on a workflow quoting defect (see
  `docs/operations/MONITORING_SCHEDULE_LOG.md` failure note). The
  defect is in the workflow file, not in the auth path — the direct
  probe above proves the auth path itself is healthy.

## Acknowledgment owed (founder)

The decision package requires the founder's recorded statement:

`FR-35: (a) keep the bogus-login check in hosted smoke; side effect acknowledged (two log lines only, no audit event)`

Until that line is recorded, this probe stays **documented and
verified, acknowledgment pending** — the check is not removed, and
its side effects are as disclosed above.

## Related documents

- `docs/operations/MONITORING.md` §2 item 5 (auth-path monitoring)
  and §3 (the scheduled check).
- `.github/workflows/monitoring.yml` — "Probe auth path" step.
- `docs/project/FOUNDER_DECISION_REGISTER.md` — FR-35 (§2 + §1A C-22).
- `docs/operations/MONITORING_SCHEDULE_LOG.md` — run 45501320105
  failure note.
