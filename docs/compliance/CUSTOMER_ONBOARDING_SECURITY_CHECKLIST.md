# PayableFix — Customer Onboarding Security Checklist

**Scope:** the security steps for onboarding one pilot customer, in order.
**Status:** 2026-11-23 (reconciled Phase 13). **Branch:** `work/24pct-customer-readiness` (Final
24% program, workstream CUSTOMER, §20).
**DRAFT — pending founder + professional review. Do not use this checklist
to onboard a real customer until the pilot agreement and the gates it cites
are approved.**
**Relationship to existing documents:** the general onboarding runbook is
`docs/commercial/ONBOARDING_CHECKLIST.md` (Parts A–F,
`docs/commercial-readiness` branch). This checklist is the **security slice**
of that runbook — it does not repeat the general steps, it adds the security
gates and verifications for each one. The security prerequisites table it
applies is `docs/commercial/PAID_PILOT_PREPARATION.md` §7 (P3). The general
compliance sources are the P3 `docs/compliance/*` kit.

**Rule:** no step below is skipped silently. A step that cannot be done is
recorded as a gap, disclosed to the prospect, and accepted explicitly by the
founder — or onboarding on real data does not proceed.

## Before onboarding starts (all must be true)

- [ ] **Gates verified** — §9 of
      `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md`: hosted backup authorised
      + executed + drilled (G-3), hosted session expiry verified (G-4),
      financial-action hold lifted explicitly by the founder (G-5), currency
      policy set (C-1), credit-note workflow specified (C-2), price set
      (C-3), pilot terms agreed (C-4), first target ERP chosen (C-6).
      Any unmet gate is explicitly accepted by the founder, recorded, and
      disclosed to the prospect.
- [ ] **Pilot agreement signed** — including DPA / privacy / retention /
      deletion terms (all drafts until reviewed — see
      `DATA_PROCESSING_AGREEMENT_STARTER.md`,
      `PRIVACY_POLICY_DRAFT.md`, `RETENTION_POLICY_PROPOSAL.md`,
      `DATA_DELETION_PROCEDURE_PROPOSAL.md`, P3), incident-notification
      terms (timing, content, contact), fee + refund position, term +
      extension rule, exit + data return/deletion terms, liability position
      and governing law (founder + professional advice).
- [ ] **Subprocessor position stated** — Netlify, Render, Supabase, GitHub
      listed in the agreement; DPAs obtained or explicitly accepted on
      advice. No DPA is in place with any provider today.
      (`INFRASTRUCTURE_AND_SUBPROCESSORS.md`, P3.)
- [ ] **Security requirements named by the customer are recorded verbatim**
      — from the interview notes. Each requirement is marked satisfiable,
      satisfiable-with-work, or not satisfiable. Nothing is promised on the
      call; the list is checked against
      `SECURITY_QUESTIONNAIRE_RESPONSES.md` (P3) before the agreement is
      signed.
- [ ] **"Not yet" items disclosed in writing** — no hosted backup until
      drilled; no MFA/SSO/JWT revocation; no certifications; no pen test; no
      uptime SLA; hosted OCR not enabled; real ERP not connected; approved
      invoices terminal (OPEN-1, Option A). The prospect accepts these
      explicitly or the real-data pilot does not proceed.

## Tenant and user setup

- [ ] **New tenant created for this customer** — the two pilot-user demo
      tenant is never reused for a customer.
- [ ] **Tenant isolation verified for the new tenant** — RLS verified
      (tenant-scoped queries; app role; `FORCE RLS`). Record the check and
      its result; do not load data until it passes.
      (`TENANT_ISOLATION_MODEL.md`, P3.)
- [ ] **Users created with correct roles and limits** — clerk, approver(s)
      with the agreed approval limit (the demo's PKR 500,000 is the demo's
      limit, not a customer's), founder/admin. **Note the API truth: admin
      is exempt from the approval limit** (it can approve any PKR total,
      SoD permitting) — so an "agreed limit" for an admin user is not
      enforced by the API; if the customer expects admin approvals to be
      limited, that is a founder decision, not a configuration. No shared
      accounts. (`ACCESS_CONTROL_MATRIX.md`, P3.)
- [ ] **Segregation of duties confirmed** — the approver cannot decide their
      own upload; the customer names who approves what.
- [ ] **Credentials handled by the founder only** — no credential is shared
      in chat, email, or a document. No service-role key is given to the
      customer or used in browser code.

## Data loading

- [ ] **Reference data loaded and verified** — POs, GRNs, contract prices
      complete enough to match against. Incomplete reference data is recorded
      as a pilot risk, not hidden.
- [ ] **Data minimisation checked** — only the data the pilot needs is
      loaded. No unrelated customer data, no personal data beyond what the
      pilot requires. (`DATA_INVENTORY.md`, P3.)
- [ ] **No data leaves the system** — no invoice data sent to any LLM
      provider (hosted `LLM_PROVIDER=none`); no free-tier LLM calls with
      real documents; no document text, tokens, or personal data in logs.
      (`CUSTOMER_DATA_HANDLING_POLICY.md`, P3.)
- [ ] **Invoice files land in the private bucket only**
      (`invoice-originals`) — never in a public bucket, never emailed around.
- [ ] **Data residency stated** — Render: Oregon; Supabase: ap-southeast-1;
      Netlify: global CDN by default. Do not promise a residency the CDN
      does not provide.

## Training and go-live

- [ ] **Training delivered separately** — clerk and approver, separately
      (they use different parts of the product). Training covers: what the
      AI explanation is and is not (it never decides), the approval limits
      and SoD rules, what is refused (above limit, own upload, non-PKR,
      zero/negative total), and how to report a problem.
- [ ] **Support procedure agreed** — founder as contact, agreed hours, no
      24/7, incident route, bug-report format (invoice + exception
      reference). See `FIRST_PAYING_CUSTOMER_PLAN.md` Part II §B-17.
- [ ] **Incident-notification terms confirmed** — timing, content, contact,
      as agreed in the pilot agreement. (`INCIDENT_RESPONSE_PLAN.md`, P3.)
- [ ] **Go-live check** — demo awake (`/health`), tenant isolation
      re-verified, audit chain verified for the pilot tenant before the first
      real decision.

## During the pilot (weekly)

- [ ] **Audit-chain verification, weekly** — run for the pilot tenant;
      record PASS/FAIL. If the chain ever fails to verify, pause the system.
- [ ] **Weekly check-in with the prospect** — measures reviewed (B-9: M-1 to
      M-6), not just "how is it going". False-flag rate (M-4) is watched, not
      tuned away on the pilot's data.
- [ ] **Access review** — users still correct? Anyone left the customer's
      team? Remove promptly; record the change.
- [ ] **Health checks** — founder-run; note the monitoring probe's limits
      (missed/late slots happen). (`docs/operations/HEALTH_CHECK_RUNBOOK.md`.)

## Pilot close

- [ ] **Measures judged against the agreed criteria** — accepted or not,
      in writing, with the prospect. A "felt good" pilot with no measures is
      not accepted.
- [ ] **Audit chain verified at close** for the pilot tenant.
- [ ] **Exit executed per the agreement** — data returned (CSV export,
      10,000-row cap noted) and/or deleted per the agreed retention/deletion
      terms; audit events preserved unless a separately authorised deletion
      is agreed. The customer is told what was deleted, when, and what was
      kept (and why). The exit is recorded.
- [ ] **Learning recorded** — including a pilot that missed its measures.
      The miss is a finding, not a dispute.

## Related documents

- `docs/commercial/ONBOARDING_CHECKLIST.md` — the general onboarding
  runbook (Parts A–F).
- `docs/commercial/PAID_PILOT_PREPARATION.md` §5, §7 (P3) — onboarding
  checklist additions + security prerequisites.
- `FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` (this workstream) — §20 coverage
  map and gaps.
- `DATA_SECURITY_SUMMARY.md` (this workstream) — the one-page summary.
