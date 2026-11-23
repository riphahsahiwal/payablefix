# PayableFix — Incident Response Plan (Compliance)

**Scope:** the restricted, synthetic-data-only internal demo today; the plan
is written so it still works the day real customer data arrives.
**Status:** 2026-11-23 (reconciled Phase 13).
**Standing of this plan:** the synthetic-demo procedure below is as stated.
The real-data notification duties are **DRAFT — undecided, pending founder +
professional review** (see "Notification duties — today vs in future"). Do
not present this plan to a customer as agreed notification terms.
**Companion to:** `docs/operations/INCIDENT_RUNBOOK.md` (technical steps) and
`docs/operations/INCIDENT_COMMUNICATION_AND_ESCALATION.md` (who is told, with
what words). This document is the compliance view: duties, decisions, and
records. Nothing here authorises a destructive recovery action.

## Principles

1. **Stop the harm, preserve the evidence, tell the founder** — in that order.
2. A security, tenant-isolation, or audit-integrity failure is SEV-1, always.
   When in doubt between two levels, take the higher one.
3. No notification to anyone outside the pilot is made by the agent. Ever.
   External notification is a founder decision.
4. The demo's data is synthetic — but the procedure is practised as if it
   were real, because the procedure is what a future real-data incident will
   follow. Do not weaken a step "because it is only test data".

## Roles

| Role | Person | Duties in an incident |
|---|---|---|
| Incident owner | Founder | Decides every next step for SEV-1; approves every production change, rollback, restore, or configuration change; decides external notification. |
| Responder | Agent (Muse), on founder instruction | Read-only evidence gathering, containment actions the founder instructed, drafting, recording. Never deletes, never edits audit rows, never notifies externally. |
| Reporter | Pilot user / monitoring email | Reports what was seen (time, URL, exact error/status, `request_id`). Does not diagnose, does not retry a payment/posting more than once. |
| (Future) Customer contact | Founder only | The single point of contact for any affected customer, if and when customers exist. No customer contact exists today. |

There is no second operator, no on-call rotation, and no documented
credential handover. That is a known gap, recorded here.

## Incident lifecycle (compliance view)

| Phase | Actions | Record |
|---|---|---|
| Detect | Monitoring email, pilot-user report, manual check, CI failure | Time, source, symptom |
| Classify | Severity per the runbook (SEV-1–4) | Severity + rationale; if in doubt, the higher level |
| Contain | Pause API (Render suspend) and/or unpublish site (Netlify); containment never deletes anything | Time contained, method |
| Notify (internal) | Founder immediately for SEV-1, same day for SEV-2; pilot users told the demo is paused and why (Template 2) | Who was told, when, with what words |
| Investigate | Founder-led; logs, health checks, `git log` on the changed area; preserve evidence | Evidence list; what was NOT done (no repeat probe, no deletion, no audit edit) |
| Eradicate / recover | Fix in code → CI → release through `RELEASE_CHECKLIST.md`; or resume project; or roll back (see `docs/operations/ROLLBACK_CHECKLIST.md`) | Fix, CI run ID, verification evidence |
| Verify / reopen | Hosted smoke test §B and §C; SELECT-only counts identical; RLS tests pass (isolation incidents) | Verification evidence |
| Close / learn | Record in `PLAN.md`; fix the runbook if it was wrong; add the missing check to `MONITORING.md` | Incident record |

## Notification duties — today vs in future

### Today (synthetic demo, no customers)

- **No external notification duty exists**, because no customer data exists
  and no customer is affected. The only people told are the founder and the
  two pilot users.
- Do not invent a notification: do not tell a regulator, a platform, or the
  public about a synthetic-demo incident.

### In future (real customer data) — NOT decided, founder + professional advice required

The following must be decided **before** the first real-data pilot, and
written into the pilot agreement / DPA (see `DATA_PROCESSING_AGREEMENT_STARTER.md`):

- [ ] Who notifies affected customers, and within what time (e.g. "without
      undue delay" — the exact wording is a legal decision, not this plan's).
- [ ] What is notified (nature of the incident, categories of data, likely
      consequences, measures taken) — the content list is a legal decision.
- [ ] Whether any regulator notification duty applies, in which jurisdiction,
      and within what time — a legal decision. **This plan makes no claim
      about any specific regulation or deadline.**
- [ ] How notification is evidenced (who was told, when, with what words).
- [ ] Whether the hosting platforms (Netlify / Render / Supabase) have their
      own incident-notification duties as processors — to be confirmed when
      DPAs exist. **No DPA is in place with any subprocessor today.**

Until those items are decided, the honest statement to any prospect is:
"incident notification terms for customer data are not yet agreed; they will
be set in the pilot agreement before any real data is processed."

## Evidence preservation

- Do not delete logs, audit rows, files, or deploys during an investigation.
- Do not edit audit rows to "repair" a chain.
- Do not repeat a probe, do not test an exposed URL from more accounts.
- Pausing the API/site preserves evidence; deletion destroys it.

## Security incident checklist

See `docs/operations/INCIDENT_COMMUNICATION_AND_ESCALATION.md` (security
incident checklist, SEV-1, run in order). The compliance additions are:
notify per the "Notification duties" section above, and keep the incident
record (below) complete.

## Incident record (minimum contents, in `PLAN.md`)

What happened; when (PKT and UTC); severity; what was seen (URL, time,
`request_id`); containment (time, method); who was told and when; cause;
fix; verification evidence; what would have caught it sooner; whether the
runbook was wrong (and the fix to it).

## Related documents

- `docs/operations/INCIDENT_RUNBOOK.md`, `INCIDENT_COMMUNICATION_AND_ESCALATION.md`.
- `SECURITY_DISCLOSURE_PROCESS.md` (this folder) — how outsiders report a
  vulnerability to us.
- `DATA_PROCESSING_AGREEMENT_STARTER.md` — **DRAFT** DPA starter.
- `FIRST_CUSTOMER_SECURITY_FAQ.md` — honest answers for prospects.
