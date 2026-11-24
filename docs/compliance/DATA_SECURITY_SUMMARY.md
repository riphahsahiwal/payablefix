# PayableFix — Data Security Summary (First Customer)

**Scope:** a one-page consolidated summary of how PayableFix protects a
first customer's data — what is true, what is not yet true, and where the
detail lives. **Status:** 2026-11-23 (reconciled Phase 13). **Branch:**
`work/24pct-customer-readiness` (Final 24% program, workstream CUSTOMER,
§20).
**DRAFT — pending founder + professional review. Do not send this summary
to a customer as agreed terms until reviewed and approved.**
**This is a summary, not a certification.** PayableFix holds **no SOC 2, no
ISO 27001, no penetration test, and no security audit**. Do not claim any
certification. If a prospect asks for more detail than this page gives, use
the source document named in each row — do not improvise a stronger answer.

## The summary

| Area | What is true today | Source (detail) |
|---|---|---|
| **Tenant isolation** | One tenant per customer organisation. Row-level security on every table, enforced through a restricted database role (`FORCE RLS`); the two pilot-user demo tenant is never reused for a customer. | `TENANT_ISOLATION_MODEL.md` (P3) |
| **Access control** | Role-based: clerk uploads and reviews; approver decides within a limit (admin is exempt from the limit — see `ACCESS_CONTROL_MATRIX.md`); approver cannot decide their own upload; admin functions are founder-only. Approval limits are agreed per pilot (the demo's PKR 500,000 is the demo's limit, not a customer's). | `ACCESS_CONTROL_MATRIX.md` (P3) |
| **Authentication** | Sign-in through Supabase Auth; password login to the API is disabled. No MFA, no SSO, no JWT revocation — stated as gaps in the pilot agreement. | `AUTHENTICATION_MODEL.md` (P3) |
| **What the AI does** | AI explains exceptions in plain language. It never decides approval, amounts, or permissions, and has no write tools. Matching is deterministic code (PO, goods-received note, contract price, tax/total). A human approves before anything posts. Hosted config runs with `LLM_PROVIDER=none` — no invoice data is sent to any language-model provider. | `FIRST_CUSTOMER_SECURITY_FAQ.md` (P3); `DATA_FLOW_DIAGRAM.md` (P3) |
| **Audit trail** | Every state change writes an `audit_events` row in the same transaction; the chain is hash-linked and verifiable. Weekly verification PASS on the demo (81 events, 2026-11-18). Target for a pilot tenant: 100% of decisions with actor + reason + audit event. Candidate adds per-download, per-export, failed-login (known accounts), and failed-posting events (C-06) — not in production. | `AUDIT_LOGGING_POLICY.md` (P3) |
| **Fail-closed rules** | Approver cannot approve above their limit, cannot decide their own upload, cannot approve a non-PKR invoice; zero/negative totals cannot be approved. (Reject is not gated by the total/currency/limit guards — an authorised decider may still reject such an invoice; see `ACCESS_CONTROL_MATRIX.md`.) If the audit trail ever fails to verify, the system is paused. | `FIRST_CUSTOMER_SECURITY_FAQ.md` (P3) |
| **Data at rest / in transit** | Database, Auth, and private Storage (bucket `invoice-originals`) on Supabase (ap-southeast-1); web on Netlify; API on Render (Oregon). No invoice data is stored by Netlify or Render. | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` (P3) |
| **What does NOT touch customer data** | No analytics. No LLM provider (hosted). No payment provider. No real ERP — the ERP adapter is a mock that records a posting and never calls an external system. | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` (P3); `DATA_FLOW_DIAGRAM.md` (P3) |
| **Subprocessors** | Netlify, Render, Supabase, GitHub. **No DPA is in place with any of them yet.** Obtaining DPAs (or explicitly accepting their absence on advice) is part of the pilot agreement before real data. | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` (P3); `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT, P3) |
| **Backup / recovery** | **Hosted disaster recovery does NOT exist.** No backup of hosted data; no restore has ever been performed against the hosted project; Supabase Free has no automatic backups. RPO 24h / RTO 48h are provisional planning targets, not guarantees. No real customer data until a backup is authorised, executed, and a restore is drilled and verified on a scratch target (gate G-3). | `BACKUP_RESPONSIBILITIES.md` (P3) |
| **Retention / deletion** | Proposals exist as **DRAFTS** requiring founder approval: retention periods, deletion procedure (founder-authorised, verified, recorded). Audit events are preserved unless a separately authorised deletion is agreed. | `RETENTION_POLICY_PROPOSAL.md` (DRAFT, P3); `DATA_DELETION_PROCEDURE_PROPOSAL.md` (DRAFT, P3) |
| **Incident response** | Documented plan (founder-led). Notification terms for real customer data are **undecided** and must be agreed in the pilot agreement (timing, content, contact) before real data arrives. | `INCIDENT_RESPONSE_PLAN.md` (P3) |
| **Data handling rules** | No document text, tokens, or personal data in logs. No free-tier LLM calls with real or client documents. Synthetic data only until the gates are met. | `CUSTOMER_DATA_HANDLING_POLICY.md` (P3); `DATA_INVENTORY.md` (P3) |
| **Privacy / terms / DPA** | Privacy policy is a **DRAFT**; terms-of-service issues are a **checklist for the founder + professional review** (no final ToS); DPA starter is a **DRAFT** clause checklist for a lawyer. All require review before use. | `PRIVACY_POLICY_DRAFT.md` (DRAFT, P3); `TERMS_OF_SERVICE_ISSUES.md` (P3); `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT, P3) |
| **Security testing** | No penetration test, no certifications. Dependency scanning runs in CI (pip-audit + secret scan, post-merge run 44939877740 all 5 jobs success on `23d622d`); no dynamic/application vulnerability scan on record. A disclosure process is proposed (founder approval required before publishing a contact route). | `SECURITY_QUESTIONNAIRE_RESPONSES.md` (P3); `SECURITY_DISCLOSURE_PROCESS.md` (P3) |

## Honest statements to a prospect (use these, not stronger ones)

- "Your data is isolated per tenant, sign-in is through Supabase Auth, every
  decision is recorded in a hash-chained audit trail, and files live in a
  private bucket."
- "We have no backup of hosted data yet, no penetration test, and no
  certifications — those are gates we close in the pilot agreement before
  your real data arrives, not things we pretend are done."
- "No LLM provider, no real ERP, and no payment provider touches your data."
- "There is no automatic backup on the free tiers; backup and restore terms
  are agreed before the pilot, not assumed."
- "We host on Netlify (web), Render (API, Oregon), and Supabase
  (database/Auth/storage, ap-southeast-1), all on free tiers. No DPA is in
  place with any of them yet."

## What this summary is not

- Not a certification, audit report, or pen-test result — none exists.
- Not a DPA, privacy policy, or terms of service — those are drafts elsewhere
  in this folder and require review.
- Not a promise of uptime, recovery, or any service level — none can be
  promised on free tiers.

## Related documents

- `FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` (this workstream) — §20 coverage
  map: every required item → the P3 file that covers it → status → gaps.
- `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` (this workstream) — the
  per-pilot security steps at onboarding.
- `SECURITY_QUESTIONNAIRE_RESPONSES.md` (P3) — the full answers; use this
  when a prospect asks for more detail than this summary.
- `FIRST_CUSTOMER_SECURITY_FAQ.md` (P3) — the short answers for a first
  conversation.
