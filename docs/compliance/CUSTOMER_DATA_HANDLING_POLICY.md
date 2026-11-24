# PayableFix — Customer Data Handling Policy

**Scope:** how customer data is handled — today (synthetic demo only) and in
future (first real-data pilot). **Status:** 2026-11-22.
**The governing fact:** no real customer data exists in the system today. Every
"future" rule below is a rule for data that has not arrived yet. Do not present
this policy to a customer as if it described current practice with their data —
it describes the demo's practice with synthetic data, and the rules that will
apply when real data arrives.

## Principles

1. **Synthetic only, until the founder says otherwise.** No real invoices, no
   real ERP, no real payments, no real customer data — the hosted
   financial-action hold is in force and the demo stays synthetic-only, two
   pilot users, mock ERP.
2. **Least access.** Only the founder (operator) and the two pilot users can
   touch hosted data, each within their role (see `ACCESS_CONTROL_MATRIX.md`).
   The agent runs read-only verification and never changes hosted data without
   the founder's explicit approval for that step.
3. **No data leaves the system.** No invoice data goes to any LLM provider
   (hosted `LLM_PROVIDER=none`), no real ERP, no payment provider, no
   analytics. Files are never exposed via a public URL.
4. **No logging of document content.** Never log credentials, tokens, invoice
   contents, or personal data. Logs redact Bearer tokens and secrets.
5. **Tenant isolation is the control the product rests on.** A suspected
   isolation failure is SEV-1: pause first, investigate second.
6. **Every state change is audited** in the same transaction, hash-chained,
   append-only.

## Handling rules (apply today to synthetic data; apply in future to real data)

| Rule | Detail |
|---|---|
| Collection | Only what the product needs: invoice files + extracted fields, POs, GRNs, contract prices, decisions, audit events. No data is collected for any other purpose. |
| Use | Only for the demo / pilot purpose agreed with the customer. No secondary use, no training use, no marketing use of customer data. (No LLM training use exists: the hosted LLM is `none`.) |
| Access | Role-based (clerk / approver / admin-escalation only); tenant-scoped reads; dashboard access is founder-only. No shared logins; no self-registration. |
| Sharing | No customer data is shared with any third party beyond the hosting subprocessors that store/serve it (see `INFRASTRUCTURE_AND_SUBPROCESSORS.md`). **No DPA is in place with any subprocessor today** — that must be addressed before real data (gate C-4). |
| Retention | No approved retention policy exists — see `RETENTION_POLICY_PROPOSAL.md` (**DRAFT**). Until one is approved, data is retained indefinitely by default in the live database, with no backup. |
| Deletion | No approved deletion procedure exists — see `DATA_DELETION_PROCEDURE_PROPOSAL.md` (**DRAFT**). No deletion without founder authorisation naming the scope. Audit events are preserved (append-only trigger). |
| Breach / incident | `INCIDENT_RESPONSE_PLAN.md`. No external notification is made by the agent; notification duties for real data are undecided and must be set in the pilot agreement before real data arrives. |
| Cross-border transfer | Hosting is: Netlify (web), Render Oregon (API), Supabase ap-southeast-1 (database/Auth/storage). **No transfer assessment has been performed** and no residency commitment is made. Do not promise a customer their data stays in a particular country/region until that is verified and agreed. |
| Children's data | The product is a business finance tool; it is not intended for children's data and no such data is collected. |

## What staff (founder + agent) must not do

- Upload real customer data to the demo, or use the demo to process a real invoice.
- Call a free-tier LLM with real or client documents.
- Share a pilot user's password, a dashboard credential, or a PAT in chat, a
  document, or the repo.
- Copy hosted data (including synthetic data) out of the system for any
  purpose other than an approved, read-only verification — and never copy
  invoice contents into a chat message, document, or log.
- Use customer data (when it exists) for any purpose other than the agreed
  pilot purpose.

## When real data arrives (preconditions — all must be true)

1. Founder lifts the hosted financial-action hold explicitly (gate G-5 — the
   hold is still in force).
2. Hosted backup + restore authorised, executed, and drilled (gate G-3);
   RPO 24h / RTO 48h are provisional targets, not guarantees.
3. Hosted session expiry verified in a real browser (gate G-4).
4. Currency policy + credit-note workflow specified by the founder (gates
   C-1, C-2).
5. Pilot terms agreed: DPA / privacy / retention / deletion terms (gate C-4);
   price set by the founder (gate C-3).
6. First target ERP chosen from interview evidence (gate C-6); no vendor assumed.

Until every precondition is met, the answer to "can we process a real invoice?"
is **no**.

## Related documents

- `DATA_INVENTORY.md`, `DATA_FLOW_DIAGRAM.md`, `TENANT_ISOLATION_MODEL.md`.
- `RETENTION_POLICY_PROPOSAL.md`, `DATA_DELETION_PROCEDURE_PROPOSAL.md` (DRAFTs).
- `INFRASTRUCTURE_AND_SUBPROCESSORS.md`, `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT).
- `PRIVACY_POLICY_DRAFT.md` (DRAFT — needs professional review).
