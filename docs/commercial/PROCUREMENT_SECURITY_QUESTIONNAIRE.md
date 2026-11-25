# PayableFix — Procurement / Security Questionnaire

**Status: ANSWERS AS OF 2026-11-18, from the Phase A assessment
evidence. Anything marked NOT VERIFIED or NO means the product
cannot answer it today — do not improvise an answer for a prospect.
If a prospect asks a question this document cannot answer, say so
and record the question; the founder decides how to answer it.**

**Sources:** `docs/completion/project-assessment.md` (Phase A,
branch `docs/project-assessment`, draft PR #3);
`docs/security/hosted-risk-check-2026-11-18.md`;
`docs/operations/` (OPERATIONS, MONITORING, INCIDENT_RUNBOOK,
RECOVERY, RELEASE_CHECKLIST) on `main`;
`docs/ui-redesign/production-verification-report-2026-11-17.md`.
Where an answer cites the project record rather than a test, it
says so.

## 1. Product and scope

**Q1. What does PayableFix do?**

It checks supplier invoices against the purchase order, the goods
receipt, and the contract price; explains mismatches in plain
language; routes exceptions to a human approver with a configured
limit; and records every step in an audit trail. It does not post
to any ERP, does not pay suppliers, and never approves anything
automatically.

**Q2. What does it not do?**

No ERP posting (mock adapter only), no payment execution, no
auto-approval, no reliable reading of scanned paper invoices on the
hosted demo (text-layer PDFs only; measured overbilling recall
0.5833 against the project's ≥0.95 gate). It does not replace the
customer's accounting package.

**Q3. Is there a live product we can see?**

Yes — a restricted demo at https://payablefix.netlify.app with
synthetic data only, two pilot users, and mock ERP. It is a demo,
not a production service for customer data.

## 2. Hosting and subprocessors

**Q4. Where is it hosted?**

- Web frontend: Netlify (Free tier), site `payablefix`.
- API: Render (Free tier), service `payablefix`, Oregon region.
- Database, authentication, and file storage: Supabase (Free tier),
  project `ap-invoice-pilot`, region ap-southeast-1 (Singapore) —
  per the project record; not re-verified in this phase.
- Source control and CI: GitHub (private repository, GitHub
  Actions Free).
- No other subprocessors. No paid services are used anywhere.

**Q5. Is customer data processed by any AI provider?**

No. The hosted path uses a template-only explainer; the language
model is not called for hosted work (the application works with
`LLM_PROVIDER=none`). No customer document is sent to any AI
provider in the hosted demo. The language model never decides
approval, amounts, or permissions, and has no write tools.

**Q6. What are the uptime or availability commitments?**

None. There is no service-level agreement, explicitly. Hosting is
free-tier: Render's free service sleeps when idle (cold starts of
seconds), and GitHub Actions scheduled monitoring has missed runs
(see Q22). Do not promise any uptime figure.

## 3. Data protection and residency

**Q7. Where is customer data stored, and in which country?**

In the Supabase project above (ap-southeast-1, Singapore, per the
project record). Invoice files are stored in private Supabase
Storage. No data is stored anywhere else by the application.

**Q8. Is there a data-processing agreement (DPA) or privacy policy?**

**No.** Neither exists yet. This is a known gap (dashboard item
4.4). No DPA or privacy terms may be promised until the founder
creates them, before any real customer data is accepted.

**Q9. How long is data retained, and how is it deleted?**

**No documented retention or deletion procedure exists.** The
synthetic demo data has no retention policy stated. For a pilot,
retention and deletion terms must be agreed in writing before the
customer's data is loaded (see
`docs/commercial/PAID_PILOT_SCOPE.md`). Do not state a retention
period.

**Q10. Who can access customer data?**

Access is role-based: AP Clerk (checks, no approval authority),
Approver (decides within a configured limit), and Admin (review /
escalation). All data access is tenant-scoped, and row-level
security is enforced on all 20 tables with FORCE RLS. The
application connects through a restricted database role
(`ap_invoice_app`), not a superuser. Cross-tenant access is covered
by tests.

## 4. Authentication and access control

**Q11. How do users sign in?**

Supabase Auth (email + password). The hosted API's password-login
endpoint returns 403 FORBIDDEN as configured — password login is
disabled on the hosted API; sign-in goes through Supabase Auth.
Pilot accounts are created by the founder; there is no
self-registration.

**Q12. Is there multi-factor authentication?**

**Not verified.** No MFA configuration has been documented or
tested for the pilot accounts. Do not claim MFA exists.

**Q13. Is there a password-reset flow?**

**No.** No password-reset flow exists in code, although the
architecture document promises one. A locked-out user today depends
on a manual/dashboard reset by the founder.

**Q14. How are sessions handled, and what happens on logout?**

Sessions use Supabase Auth tokens. Access tokens are stored in
JavaScript-readable cookies (`SameSite=Lax`, session lifetime, no
HttpOnly, Secure flag set). A logout fix (F3, merged 2026-11-19 as
PR #4, `e79a952`, deployed on main @ `23d622d`) clears local credentials and state even when the remote
sign-out fails, so a failed sign-out does not leave the browser
silently authenticated. Two limitations are documented: an issued
access token stays valid until it expires even after sign-out (no
revocation list; Supabase default 1 hour, stub 8 hours), and hosted
Supabase session expiry has **not been independently verified** in a
real browser.

**Q15. Is there a Content-Security-Policy or security headers?**

**Partially.** An interim CSP and Secure cookies are merged and
deployed (Secure flag in PR #4; interim CSP in `security/f2-headers`,
deployed on main @ `23d622d`). Tokens remain in JavaScript-readable
cookies (no HttpOnly — still true). No cross-site scripting vector
was found in the Phase A audit; the remaining hardening scope is a
founder decision (dashboard item 5.7).

## 5. Authorization and financial controls

**Q16. Who can approve an invoice, and what limits them?**

Only users with the Approver role (or Admin, for review actions)
can decide an exception. Approvers must have an explicitly
configured approval limit; a missing limit fails closed. The
approver cannot approve an invoice above their limit, cannot
approve their own upload (segregation of duties), and cannot
approve an invoice from another tenant.

**Q17. What happens with foreign-currency invoices?**

A PKR approval limit is never applied to a non-PKR amount. Ordinary
approvers cannot approve non-PKR invoices. Admin may investigate,
defer, or reject a foreign-currency invoice, but cannot approve it
until a formal currency policy exists. No exchange rate is invented
and no conversion is performed. (This is the revised PR #4 policy,
merged 2026-11-19 as PR #4, `e79a952`, deployed on main @ `23d622d`.
Hosted approvals, rejections, and postings stay paused under the
founder's financial-action hold, which only the founder can lift.)

**Q18. What happens with a missing, zero, or negative invoice total?**

Approval fails closed for every role, including Admin. Rejection
remains possible for authorized deciders. Credit notes and
adjustments need a separately specified workflow, which does not
exist yet. (Same status as Q17: merged 2026-11-19 as PR #4,
`e79a952`, deployed on main @ `23d622d`.)

**Q19. Is any financial decision made automatically?**

No. The false auto-approval rate is 0.0 in every evaluation run.
Deterministic code decides whether an exception exists; a human
decides every approval and rejection.

## 6. Audit trail

**Q20. Is there an audit trail, and can it be tampered with?**

Every state change writes an audit event in the same transaction.
Events are append-only and hash-chained
(`SHA256(prev_hash || canonical_json)`), and the chain is
verifiable. Two honest caveats from the Phase A audit: the
application database role holds an UPDATE grant on the audit table
(so append-only is enforced by application code and review, not
solely by the database grant), and the MCP audit writer had a
hash-formula race that was fixed — concurrent MCP calls remain a
low-severity residual risk (R12). Hosted audit history has never
been modified.

**Q21. What does an audit event record?**

The event, the actor, the timestamp, and the invoice/exception it
concerns. Note: decision payloads record the decision, reason, and
invoice, but not the invoice total or currency at decision time —
so a historical decision's amount can only be shown from the
invoice's current stored values, not proven as of the decision
moment (hosted risk check, 2026-11-18).

## 7. Monitoring, incidents, and operations

**Q22. How is the service monitored?**

A GitHub Actions workflow probes the site, the login page, and the
API health endpoint every 6 hours, plus an auth-path probe that
expects 403 FORBIDDEN. Failure mails go to the founder's GitHub
notification email. **Known limitation:** the scheduled runs have
not fired reliably — the 06:17 and 12:17 UTC runs on 2026-11-18
both missed, while manual dispatches pass. Monitoring is therefore
not yet proven to run unattended. There is no 24/7 monitoring, no
latency or error-rate tracking, and no paid monitoring service.

**Q23. What happens when something fails?**

An incident runbook exists (`docs/operations/INCIDENT_RUNBOOK.md`)
and a weekly manual operational review is the standing practice.
There is no on-call rotation and no second operator — all
dashboards, passwords, approvals, and recovery steps are
founder-only (recorded risk R11).

**Q24. What are the rate limits?**

Login: 5 attempts per minute per IP and per email. Upload: 10 per
minute per user. No general API rate limit exists (the API
documentation's claim of one is wrong). The limiter is in-memory,
per process, and resets on restart.

## 8. Backup, recovery, and resilience

**Q25. Are backups taken?**

**No hosted backup exists.** Hosted backup and restore are deferred
by founder decision and must not be performed without separate
authorization. If the hosted database vanished today, everything
since seeding would be permanently lost except the seed data
itself. A local backup/restore drill passed on the development
database in 2026-11-15; that proves the procedure locally, not the
hosted capability.

**Q26. Has a restore ever been tested on the hosted system?**

**No. Hosted restore is NOT VERIFIED.** This is a launch gate: no
real customer data may be accepted until a backup exists and a
restore into a scratch target has been drilled and passed.

**Q27. What is the recovery point / recovery time objective?**

None is set. RPO/RTO targets are a founder decision (dashboard
item 5.3). Do not state any figure.

## 9. Data handling in the product

**Q28. How are invoice files stored and protected?**

Invoice files are stored in private Supabase Storage. Downloads go
through the application with tenant checks. File content is not
logged. Uploads are limited to 10 MB; the size check happens after
the file is buffered in memory (recorded Low finding F4).

**Q29. Is uploaded document content used to train any model?**

No. Nothing is sent to any training service.

**Q30. What personal data is held?**

Pilot user email addresses and roles, and the names of vendors and
contacts as they appear on synthetic invoices. No real customer
personal data is held. There is no data-subject request procedure
documented yet.

## 10. Security testing and vulnerabilities

**Q31. Has the application been penetration tested?**

**No.** No external security assessment has been performed.

**Q32. Is dependency vulnerability scanning run?**

**Mostly yes.** CI runs `pip-audit` and a secret scan on every push
(post-merge CI run 45405214285, all 7 jobs success on `f6487d4`).
`npm audit` is BLOCKED in CI by the egress proxy (HTTP 403); OSV
evidence is used as the alternative. No Dependabot step. The
remaining gap (risk R9) is the blocked `npm audit` and the absence
of Dependabot.

**Q33. Are there known security issues outstanding?**

Yes, honestly stated:

- Two blockers (F1 approval-limit fail-open; F3 failed sign-out
  re-authentication) were fixed and merged 2026-11-19 as PR #4
  (`e79a952`), deployed on main @ `23d622d`, and verified in the
  production release smoke test (2026-11-24). Hosted financial
  actions remain paused under the founder's financial-action hold
  until the founder lifts it.
- One Medium, partially remediated: tokens remain in
  JavaScript-readable cookies (no HttpOnly); interim CSP and Secure
  cookies are merged and deployed (F2 / R5) — remaining hardening
  scope is a founder decision.
- Low findings F4–F10 (upload buffering, partial rate limiting,
  `/health` disclosure, 422 error echo, no password reset, settings
  validation, audit gaps on downloads/exports/failed logins) —
  open, recorded in the Phase A assessment.
- No finding permits cross-tenant access. No XSS vector was found.

## 11. What we cannot answer yet

The following have no answer in the product today. If a prospect
asks, say so plainly and record the question:

- Any uptime, response-time, or support commitment (no SLA exists).
- Any data-processing, privacy, retention, or deletion commitment
  (no terms exist).
- Any price (none is set).
- MFA availability, SSO, or SCIM.
- Encryption specifics beyond the platforms' defaults (not
  independently verified — confirm against Netlify / Render /
  Supabase documentation, do not assert from memory).
- Any compliance certification (none exists; none has been sought).
- A second operator or support contact (founder-only today).

## How to use this document

- Give a prospect the answers that exist, exactly as written.
- For every NO / NOT VERIFIED answer, say it in the same sentence
  as the question — do not bury it.
- After any prospect conversation, add their new questions to the
  "cannot answer yet" list with the date, and tell the founder.
- Do not edit an answer to sound better. If the product improves,
  update the answer with the new evidence (commit, test, or live
  verification) and the date.

## Related documents

- `docs/completion/project-assessment.md` — the evidence for most
  answers (branch `docs/project-assessment`, draft PR #3).
- `docs/security/hosted-risk-check-2026-11-18.md` — hosted exposure
  evidence (branch `security/f1-f3-fixes`).
- `docs/operations/RECOVERY.md` — backup/restore status (on
  `main`).
- `docs/commercial/PAID_PILOT_SCOPE.md` — what a pilot requires
  before real data.
