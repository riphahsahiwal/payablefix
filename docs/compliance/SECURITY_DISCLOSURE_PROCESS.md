# PayableFix — Security Disclosure Process

**Scope:** how an outsider reports a security vulnerability in PayableFix to
us, and what we do with the report. **Status:** 2026-11-22.
**Status of the process itself:** DRAFT — the contact route below is proposed,
not yet published anywhere. Do not publish a security contact until the
founder approves the route and the wording.

## Proposed contact route (founder approval required before publishing)

- **Report to:** the founder, at the public contact address used on Elarigent
  brand pages (the founder's personal Gmail, per the standing rule that his
  personal Gmail is the account/login email on all brand accounts). The exact
  address is **not** written in this document to avoid publishing a contact
  the founder has not approved for this purpose — the founder names the
  address when he approves publication.
- **Do not** report vulnerabilities through a public post, a social-media
  reply, or an issue on the private repo (outsiders cannot see it).
- **What to include in a report:** what was found, where (URL, feature,
  steps to reproduce), what data was accessed (if any), and the reporter's
  contact details. Screenshots are welcome; credentials, tokens, or real
  customer data must not be included.

## What we promise (proposed — founder approval required)

- **Acknowledgement:** we will acknowledge receipt. (A time commitment —
  e.g. "within 3 business days" — is **not** promised here; the founder sets
  it when he approves publication. Do not promise a response time that has
  not been agreed.)
- **No legal action** against a good-faith reporter who follows this process,
  does not access or delete data beyond what is needed to demonstrate the
  issue, and does not disclose it publicly before we have had a chance to fix
  it. (This is a proposed statement, not a legal commitment — it needs
  professional review before publication.)
- **No bounty.** There is no bug-bounty programme and no payment for reports.
  Say so plainly rather than implying one.

## What we ask of a reporter (proposed)

- Do not access, modify, or delete data beyond the minimum needed to
  demonstrate the issue.
- Do not repeat a probe "to be sure" once the issue is demonstrated.
- Do not test with real customer data (none exists in the demo — all data is
  synthetic) and do not attempt to access other tenants' data.
- Do not disclose the issue publicly before we have fixed it or an agreed
  disclosure date has passed.
- Do not use automated scanning that degrades the service (the free tiers
  have hard limits; a scan that suspends the service harms the pilot users).

## How we handle a report (internal)

1. **Triage (founder, same day for a credible report):** is it a real
   vulnerability, and what is the severity (SEV-1 if isolation, audit, or
   file-exposure is involved)? Acknowledge receipt.
2. **Contain** per the runbook (pause the API/site if SEV-1). Preserve
   evidence; do not delete anything.
3. **Fix** in code → CI → release through `RELEASE_CHECKLIST.md`; verify
   with the smoke test before reopening.
4. **Record** in `PLAN.md` (what, when, severity, fix, verification). If the
   reporter's name is recorded, keep it private unless the reporter agrees
   to be credited.
5. **Tell the reporter** the outcome (fixed / not a vulnerability / needs
   more information). Do not share internal incident detail beyond the
   outcome.
6. **If the report concerns real customer data** (not the case today): the
   notification duties in `INCIDENT_RESPONSE_PLAN.md` apply, and the founder
   decides external notification with professional advice.

## What this process is not

- It is not a bug bounty, not a penetration-test authorisation, and not a
  promise of any specific response time.
- It does not authorise anyone to probe the hosted demo with pilot
  credentials, to perform financial actions, or to upload real data.
- **No penetration test has been performed on PayableFix.** Do not claim
  otherwise. If a customer asks for a pen test, that is a founder decision
  (scope, tester, timing, cost — $0 rule applies until the founder decides).

## Related documents

- `INCIDENT_RESPONSE_PLAN.md` (this folder).
- `FIRST_CUSTOMER_SECURITY_FAQ.md` — the answers a prospect will actually ask.
- `docs/operations/INCIDENT_RUNBOOK.md` — technical response.
