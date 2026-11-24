# PayableFix — Incident Communication and Escalation

**Scope:** the restricted, synthetic-data-only internal demo (production `main` @
`23d622d`, RC-3). **Status:** 2026-11-22.
**Companion to:** `docs/operations/INCIDENT_RUNBOOK.md` (severity levels and
technical steps). This document covers the human side: who is told, in what
order, with what words, and who owns recovery. Nothing here authorises a
destructive recovery action.

## Severity classification (summary — the runbook is authoritative)

| Level | Meaning | Examples |
|---|---|---|
| **SEV-1 Critical** | Trust or safety is broken, or data may be exposed or lost. Demo stays closed until resolved and verified. | Tenant-isolation failure; audit-chain failure; private file-access exposure; database down with data at risk; Supabase project deleted |
| **SEV-2 Major** | Demo unusable, but trust intact. | Application unavailable; authentication outage; failed deployment now live; Supabase project paused |
| **SEV-3 Minor** | Degraded or confusing, but the demo works and data is safe. | Incorrect approval permissions on one exception (display-only); unexpected billing/consumption; a failed deploy that never went live |
| **SEV-4 Low** | Cosmetic or informational. | A single slow cold start; a stale dashboard number; a docs error |

Security, tenant-isolation, and audit-integrity failures are always SEV-1.
When in doubt between two levels, take the higher one.

## Escalation — who decides what

There is one owner: **the founder**. He holds every dashboard account, resets
passwords, resumes a paused Supabase project, and approves every production
change. There is no second operator and no documented credential handover —
that is a known single-point-of-failure risk, recorded here rather than
assumed away.

| Step | Who | What |
|---|---|---|
| Detect and report | Pilot user, agent, or monitoring email | Report what happened, when, what was seen (URL, exact error/status, `request_id` if any). Do not diagnose, do not retry a payment or posting more than once. |
| Contain | Founder, or agent on founder instruction | Pause the API (Render suspend) and/or unpublish the site (Netlify) — see "Taking the demo offline fast" in the runbook. Containment never deletes anything. |
| Investigate | Founder-led; agent prepares read-only evidence | Logs, health checks, `git log` on the changed area. Never log credentials, tokens, invoice contents, or personal data while investigating. |
| Decide the fix | Founder | Every next step for SEV-1; every production change, rollback, restore, or configuration change at any severity. |
| Verify and reopen | Founder (with the agent's read-only verification) | Corrected release smoke (`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.2, P5) re-run; counts verified unchanged by SELECT-only queries; only then is the demo reopened. Do NOT run hosted-smoke §B/§C wholesale — §B contains state-changing uploads/decisions, which need separate founder authorisation. |
| Record | Agent / founder | `PLAN.md`: what happened, when, severity, cause, fix, what would have caught it sooner. If the runbook was wrong, fix the runbook in the same change. |

**Escalation timing:** SEV-1 — tell the founder immediately, before
investigating further than containment. SEV-2 — tell the founder the same day,
with the symptom and what has been done. SEV-3/4 — record and report in the
next regular update, unless the founder has asked to hear sooner. If the
founder cannot be reached during a SEV-1, the demo stays paused — it is never
reopened on an agent's authority alone.

## Incident communication templates

Copy, fill in the bracketed fields, and send. Keep the language plain; never
state a cause that is not yet proven.

### Template 1 — To the founder (first notice, any severity)

> Subject: [SEV-?] PayableFix demo — [one-line symptom]
>
> What happened: [symptom in one sentence]
> When: [date, time PKT, and time UTC]
> Where: [URL — site, API, or dashboard page]
> What I saw: [exact error/status; `request_id` if the app returned one]
> What I did: [containment action taken, or "nothing yet"]
> What is still unknown: [the open questions]
> Demo state: [open / paused — and why]
> Next step needed from you: [the decision or action]

### Template 2 — To the pilot users (demo paused)

> The PayableFix demo is paused while we look into [plain-language symptom,
> e.g. "the site is not responding"]. Please do not upload invoices or make
> decisions until we tell you it is open again. Your work so far is safe —
> nothing has been deleted. We will tell you when it is open again and whether
> your last action went through. If you saw anything unusual before the pause,
> please tell the founder what you did and what you saw.

### Template 3 — To the pilot users (demo reopened)

> The PayableFix demo is open again. The problem was [plain-language cause,
> only if known] and it is fixed. Please check [what they should verify, e.g.
> "that your dashboard still shows your invoices"]. If anything looks wrong,
> tell the founder straight away and do not retry the action.

### Template 4 — Security incident (SEV-1, to the founder — first notice)

> Subject: [SEV-1] PayableFix — possible [isolation / audit / file-exposure]
> failure
>
> What was seen: [exactly what, by whom, which request — URL, time,
> `request_id`]
> Containment: [API paused at <time> / site unpublished at <time> / not yet
> contained — and why]
> What I did NOT do: [no repeat probe, no deletion, no edit of audit rows —
> state this explicitly]
> Evidence preserved: [logs, audit events, database — untouched]
> Decision needed from you: [every next step]

**Rules for security communication:** do not repeat a probe "to be sure" (one
sighting is enough to act); do not share an exposed file URL further and do
not test it from additional accounts; do not describe the exposure in a
channel the affected data could leak through. For this synthetic demo the
exposure would be of test data — but the same procedure applies, because the
procedure is what a future real-data incident will follow.

## Recovery ownership

| Recovery action | Owner | Notes |
|---|---|---|
| Pause / resume API or site | Founder (or agent on founder instruction) | Dashboard actions only; never a code change as containment. |
| Resume a paused Supabase project | Founder | Dashboard action; wait for `ACTIVE_HEALTHY`, then smoke test. |
| Roll back a deploy | Founder | Redeploy the known-good deploy from `KNOWN_GOOD_DEPLOYMENTS.md`; see `ROLLBACK_CHECKLIST.md`. |
| Fix code and release | Founder approves; agent prepares | Through `RELEASE_CHECKLIST.md`; CI must pass; smoke test before reopening. |
| Restore data from backup | Founder only | **No hosted backup exists** (capability NOT VERIFIED, `RECOVERY.md`). There is currently nothing to restore from; re-seeding restores seed data, not pilot work. Do not promise a restore. |
| Password reset for a pilot user | Founder | In Supabase dashboard; never share passwords in chat. |
| Credential rotation / secret handling | Founder, via the secure route | Never in chat, never in the repo, never in a document. |
| Notifying anyone outside the pilot | Founder only | No customer, regulator, or public notification is made by the agent. For a future real-data incident, the notification duty is a founder decision — see `docs/compliance/INCIDENT_RESPONSE_PLAN.md`. |

## Security incident checklist (SEV-1 — run in order)

- [ ] Contain first: pause the API (Render suspend); unpublish the site if the
      exposure is through the web tier. Record the time.
- [ ] Tell the founder with Template 4. Do not wait for a full diagnosis.
- [ ] Preserve evidence: do not delete logs, audit rows, files, or deploys.
      Do not edit audit rows to "repair" a chain.
- [ ] Do not repeat the probe. Do not test an exposed URL from more accounts.
- [ ] Record exactly what was seen, by whom, which request (URL, time,
      `request_id`).
- [ ] Founder-led investigation: which table/policy/code path changed —
      `git log` on migrations, API code, RLS tests, storage/download code.
- [ ] Local verification before reopening: RLS integration tests
      (`test_rls.py`, `test_rls_app_role.py`) must pass; hosted isolation
      verification (Phase 4 procedure) re-run; corrected release smoke
      (`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.2, P5) — not §B/§C
      wholesale.
- [ ] Record the incident in `PLAN.md` and fix the runbook if it was wrong or
      incomplete.
- [ ] If a real document was ever exposed (not the case for the synthetic
      demo), the severity and the notification duty change — founder decides;
      see `docs/compliance/INCIDENT_RESPONSE_PLAN.md`.

## After every incident

1. Record it in `PLAN.md` (what, when, severity, cause, fix, what would have
   caught it sooner).
2. If the runbook was wrong or incomplete, fix the runbook in the same change.
3. If the incident exposed a missing check, add the check to `MONITORING.md`
   rather than relying on memory next time.

## Related documents

- `docs/operations/INCIDENT_RUNBOOK.md` — severity levels and technical steps.
- `docs/operations/ROLLBACK_CHECKLIST.md` (this folder) — rollback steps.
- `docs/operations/RECOVERY.md` — recovery capability NOT VERIFIED.
- `docs/compliance/INCIDENT_RESPONSE_PLAN.md` — the compliance-side plan
  (including future real-data notification duties).
