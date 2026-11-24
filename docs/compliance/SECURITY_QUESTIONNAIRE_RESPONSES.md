# PayableFix — Security Questionnaire Responses

**Scope:** honest answers to the security questions a first customer (or their
procurement / IT reviewer) will ask. **Status:** 2026-11-23 (reconciled
Phase 13).
**DRAFT — pending founder + professional review. Do not send these answers
to a customer as agreed terms until reviewed and approved.**
**How to use this document:** copy an answer when asked that question — do not
strengthen it. Where the answer is "no", "not yet", or "not verified", say so.
A "no" that is honest wins a pilot; a "yes" that is false loses the customer
and the product's credibility.
**Companion:** `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` (on the
`docs/commercial-readiness` branch, unmerged) is the buyer's question list;
this document is our side's answers.

## Product and scope

**Q: What does the product do?**
A: It extracts supplier invoices, runs a deterministic four-leg match (PO, GRN,
contract price, tax/total), explains exceptions, and routes them to human
approvers with a hash-chained audit trail. AI reads and explains; deterministic
code decides; humans approve. Nothing is auto-approved. It does not execute
payments.

**Q: What does it NOT do?**
A: It does not execute payments; it does not connect to a real ERP yet (mock
adapter only); hosted OCR is disabled; it does not auto-approve, auto-post, or
transmit filings. No real ERP, LLM provider, or payment provider is connected
in the hosted configuration.

**Q: Who uses it?**
A: Today: two pilot users (clerk and approver) on a synthetic-data demo. No
customer tenants exist.

## Hosting and subprocessors

**Q: Where is it hosted?**
A: Netlify (web), Render (API, Oregon, Free), Supabase (database, Auth, and
file storage, ap-southeast-1, Free). Repo and CI on GitHub (private).

**Q: Are DPAs in place with the subprocessors?**
A: **No.** No DPA is in place with Netlify, Render, Supabase, or GitHub. This
is a known gap to close in the pilot agreement before any real data is
processed.

**Q: What is the data residency?**
A: Database/Auth/storage: ap-southeast-1 (Supabase). API: Oregon (Render). Web:
served through Netlify's global CDN by default. **No residency commitment is
made** beyond those facts, and no transfer assessment has been performed.

## Data protection

**Q: What personal data do you hold?**
A: Today: only the two pilot users' email addresses and Auth identities. All
other hosted data is synthetic. A pilot would hold the customer's finance
staff identities and any supplier contact details on their invoices.

**Q: Is there a retention policy?**
A: **No approved policy exists.** A draft proposal exists
(`RETENTION_POLICY_PROPOSAL.md`) — it is not in force and needs founder
approval and professional review.

**Q: Is there a deletion procedure?**
A: **No approved procedure exists.** A draft proposal exists
(`DATA_DELETION_PROCEDURE_PROPOSAL.md`). Audit events are append-only by
database trigger and are preserved unless a separately authorised deletion is
agreed.

**Q: Is there a privacy policy?**
A: **Draft only** (`PRIVACY_POLICY_DRAFT.md`) — not approved, not published,
needs professional review.

## Authentication and access control

**Q: How do users sign in?**
A: Supabase Auth (JWT). Password login to the API is disabled on hosted (a
bogus login returns 403). Login rate limit: 5 attempts per 60 s per IP/email.
Secure cookies on `https:`; sign-out fixed so a failed sign-out no longer
silently re-authenticates (F3, PR #4, merged).

**Q: Is there MFA / SSO?**
A: **No.** No MFA, no SSO, no enterprise identity provider.

**Q: Can sessions be revoked server-side?**
A: **No revocation list exists for access tokens** — a copied access token
stays usable until it expires (1 h, both providers). What does exist:
sign-out revokes the refresh token server-side (Supabase Auth, global
scope), and removing a membership blocks a live token immediately, because
authorisation is re-read from `memberships` on every request (P6 §1 row 3).
Do not claim an access token can be killed on demand — it cannot.

**Q: Is hosted session expiry verified?**
A: **No** — gate G-4, to be verified in a real browser before any real-data use.

**Q: How is authorisation enforced?**
A: Server-side, in the API (not the UI): role, segregation of duties
(approver cannot decide an exception on an invoice he uploaded or last
edited), PKR 500,000 approval limit (approvers only — **admin is exempt
from the limit** and can approve any PKR total, SoD permitting), currency
rules (nobody can approve non-PKR; admin may reject or defer it;
zero/negative totals cannot be approved). The limit/currency/total guards
gate **approve only**: an authorised decider (approver or admin, SoD
permitting) may still **reject** an invoice whose approval is blocked.
Full approve-vs-reject split: `ACCESS_CONTROL_MATRIX.md` (corrected
2026-11-23 against the candidate code). Money is `Decimal` /
`numeric(18,4)` only.

## Audit trail

**Q: Is there an audit trail?**
A: Yes. Every state change writes a hash-chained `audit_events` row in the
same transaction; the table is append-only (BEFORE UPDATE OR DELETE trigger).
Verification: `scripts/verify-audit-chain.py` (read-only, weekly) — last
verified 2026-11-18: PASS, 81 events. A broken chain is SEV-1.

**Q: Is read access audited?**
A: **Ordinary reads: no.** List/detail reads are tenant-scoped and enforced
by RLS, but there is no per-read audit event. **Downloads and exports: yes,
in the candidate** (C-06, `work/21pct-final-combined` @ `df333b8`): each file
download writes `invoice_downloaded` and each CSV export writes
`invoices_exported`. In production `23d622d` neither event exists, so do not
claim download/export auditing of the live demo.

## Monitoring, incidents, and operations

**Q: How is the system monitored?**
A: A 6-hourly GitHub Actions probe (site, `/health`, bogus-login 403 check)
plus weekly manual checks. **Not 24/7.** Slots are frequently delayed or
missed: measured baseline 2026-11-18 → 2026-11-22 (16 slots) is **9 covered
(56%), 7 missed (44%)**, delays on covered slots 8–343 min (median 62 min),
worst gap between probes 15h22m (`docs/operations/MONITORING_SCHEDULE_LOG.md`,
B-05 log, in the release candidate; a 1-week observation window runs to
2026-11-29). Alerting is GitHub failure email only; Netlify / Render /
Supabase notification settings are unconfirmed.

**Q: What is the incident response process?**
A: Documented (`docs/operations/INCIDENT_RUNBOOK.md`,
`docs/compliance/INCIDENT_RESPONSE_PLAN.md`): severity SEV-1–4, contain
(pause API/site), founder-led investigation, smoke-test verification before
reopening. External notification duties for real customer data are **not yet
agreed** — they will be set in the pilot agreement before real data.

**Q: Is there a vulnerability disclosure process?**
A: Draft only (`SECURITY_DISCLOSURE_PROCESS.md`) — contact route not yet
published; no bug bounty; no response-time promise.

## Backup, recovery, and resilience

**Q: Is the data backed up?**
A: **No.** There is no backup of the hosted data and no restore has ever been
performed against the hosted project (capability NOT VERIFIED). The local
backup drill proved the tooling on the dev database only.

**Q: What are the RPO / RTO?**
A: Provisional planning targets: RPO 24h / RTO 48h. **Not guarantees.** They
describe what a future backup system should aim for.

**Q: What happens if a service fails?**
A: Render Free sleeps after ~15 min idle (cold starts of minutes); Supabase
Free pauses after 7 days without activity; Netlify pauses all sites if
credits hit zero (192.8/300 remaining, period to Dec 14, 2026). Rollback is
redeploying a known-good deploy (see `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md`).

## Data handling in the product

**Q: Does invoice data go to an LLM provider?**
A: **No** in the hosted configuration (`LLM_PROVIDER=none`). The explanation
agent has no write tools; the LLM never decides approval, amounts, or
permissions.

**Q: Is invoice data sent to a real ERP?**
A: **No.** The adapter is mock-only and never calls any external system.

**Q: Are files publicly accessible?**
A: **No by design** — bucket `invoice-originals` is private; files are served
only through authenticated, tenant-scoped signed URLs. Note: the bucket's
`public=false` setting itself remains externally unverified; the smoke test's
negative check (object URL without a token must fail) is the evidence.

## Security testing and vulnerabilities

**Q: Has the product been penetration tested?**
A: **No.** No penetration test has been performed.

**Q: Is there a SOC 2 / ISO 27001 certification?**
A: **No.** No certifications, no audits, no attestations of any kind. Do not
claim any.

**Q: Are dependencies scanned?**
A: Yes — CI runs pip-audit and a secret scan (post-merge CI run 44939877740,
all 5 jobs success on `23d622d`). E2E smoke runs in CI on the candidate head;
full E2E (39/39) runs locally.

**Q: What are the known security gaps?**
A: Stated plainly: no JWT revocation list (access tokens live 1 h; sign-out
revokes the refresh token, membership removal blocks a live token at once);
no MFA/SSO; no HttpOnly/SSR session handling (the migration is a future
architectural decision — P6 §2, founder approval required); hosted session
expiry unverified; no hosted backup; no pen test; no certifications; single
operator (the founder) with no second operator or credential handover;
bucket `public=false` externally unverified; monitoring is best-effort with
observed missed slots; **local-only:** the local superuser password literal
sits in tracked provisioning scripts (`scripts/db-start.sh`,
`scripts/db-migrate.sh` — S-01, founder decision owed; local cluster only,
never hosted, value never printed or logged).

## What we cannot answer yet

- Price (founder sets it — gate C-3).
- Currency policy beyond the fail-closed rules (gate C-1).
- Incident-notification timing/content for customer data (to be set in the
  pilot agreement).
- Any contractual uptime, backup, or accuracy commitment (none can be made on
  free tiers; see `TERMS_OF_SERVICE_ISSUES.md`).

## Related documents

- `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` (buyer's questions,
  `docs/commercial-readiness` branch).
- `FIRST_CUSTOMER_SECURITY_FAQ.md` (this folder) — the short version for
  first conversations.
