# PayableFix — First-Customer Compliance Addendum (§20 Coverage Map)

**Scope:** maps every §20 requirement (security, legal and privacy
preparation for the first customer) to the document that covers it, states
its status honestly, and lists the genuine gaps. **Status:** 2026-11-22.
**Branch:** `work/24pct-customer-readiness` (Final 24% program, workstream
CUSTOMER, §20).

## Branch note — read this first (for the coordinator)

The P3 compliance kit (18 files) and commercial kit (9 files) live on
`work/27pct-p3-commercial` (and `rc/27pct-docs-candidate`). They are **not**
on this branch's base (`docs/master-completion-report` @ `9f695c8`).
This workstream therefore did **not** re-create those 18 files here:
re-creating them would produce duplicate files with the same names at
integration. The three files this workstream **did** create under
`docs/compliance/` are new filenames that extend the kit:

- `DATA_SECURITY_SUMMARY.md` — one-page consolidated security summary (new
  synthesis; the detail stays in the P3 docs).
- `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` — per-pilot onboarding
  security steps (new; the general runbook is
  `docs/commercial/ONBOARDING_CHECKLIST.md`).
- `FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` — this file (the §20 coverage map
  and gap list).

If the integration merges this branch with `rc/27pct-docs-candidate`, the
P3 files and these three files coexist with no filename conflicts. If the
P3 kit is ever removed or superseded, this addendum's "covered by" column
must be re-checked — it points at files that do not exist on this branch
alone.

## §20 coverage map

| # | §20 requirement | Covered by (P3 unless noted) | Status |
|---|---|---|---|
| 1 | Access-control matrix | `ACCESS_CONTROL_MATRIX.md` | Covered — roles, matrix, never-change rules, verification |
| 2 | Tenant isolation summary | `TENANT_ISOLATION_MODEL.md` | Covered — model, layers, known-unverified items, failure mode |
| 3 | Authentication summary | `AUTHENTICATION_MODEL.md` | Covered — incl. four-way token distinction; limitations stated honestly |
| 4 | Audit logging summary | `AUDIT_LOGGING_POLICY.md` | Covered — what is audited, what is not, retention/deletion interaction |
| 5 | Retention proposals | `RETENTION_POLICY_PROPOSAL.md` | **DRAFT proposal** — each line is a founder decision, not a fact |
| 6 | Deletion proposals | `DATA_DELETION_PROCEDURE_PROPOSAL.md` | **DRAFT proposal** — founder authorisation mandatory; verification step included |
| 7 | Incident response plan | `INCIDENT_RESPONSE_PLAN.md` | Covered for synthetic demo; notification duties for real data **NOT decided** (founder + professional advice) |
| 8 | Data security summary | `DATA_SECURITY_SUMMARY.md` (**this workstream**) + `CUSTOMER_DATA_HANDLING_POLICY.md` (P3) + `DATA_FLOW_DIAGRAM.md` (P3) + `DATA_INVENTORY.md` (P3) | Covered by this workstream's new summary; detail in P3 docs |
| 9 | Infrastructure providers | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Covered — Netlify / Render / Supabase / GitHub inventory |
| 10 | Backup responsibilities + recovery limitations | `BACKUP_RESPONSIBILITIES.md` | Covered — states plainly: **hosted DR does NOT exist yet**; no backup, no restore ever performed hosted; RPO/RTO provisional targets only |
| 11 | Subprocessors list | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Covered as an inventory — **not** an agreement; **no DPA is in place with any provider** |
| 12 | Privacy policy DRAFT | `PRIVACY_POLICY_DRAFT.md` | **DRAFT requiring review** — 10 sections; not final |
| 13 | Terms-of-service considerations | `TERMS_OF_SERVICE_ISSUES.md` | Covered as an issues checklist for founder + professional review — **no final ToS drafted** (deliberate; order of work is stated in the doc) |
| 14 | Data-processing agreement starter | `DATA_PROCESSING_AGREEMENT_STARTER.md` | **DRAFT starter** — clause checklist for a lawyer; not a signed agreement |
| 15 | Security questionnaire (honest answers + "not yet") | `SECURITY_QUESTIONNAIRE_RESPONSES.md` | Covered — incl. an explicit "What we cannot answer yet" section |
| 16 | Customer onboarding security FAQ | `FIRST_CUSTOMER_SECURITY_FAQ.md` | Covered — short honest answers; plus `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` (**this workstream**) for the per-pilot steps |
| 17 | Data-flow / data-inventory detail (supporting) | `DATA_FLOW_DIAGRAM.md`, `DATA_INVENTORY.md`, `CUSTOMER_DATA_HANDLING_POLICY.md`, `SECURITY_DISCLOSURE_PROCESS.md` | Covered (supporting) |

**Result: all 16 §20 items are covered** — 13 by the P3 kit, 1 by this
workstream's new summary (item 8, with P3 detail behind it), 1 extended by
this workstream's onboarding checklist (item 16), and 1 mapped by this
addendum. No §20 item required a new duplicate file.

## Genuine gaps — the "not yet" list (do not hide these)

These are not missing documents. They are missing **facts, decisions, or
agreements** that no document can paper over:

| Gap | What is missing | Who decides / what unblocks it |
|---|---|---|
| Hosted backup + restore | No backup of hosted data; no restore ever performed hosted; Supabase Free has no automatic backups | Founder authorises (G-3); then execute + drill on a scratch target |
| Hosted session-expiry verification | Unverified in a real browser | Verify (G-4) |
| Financial-action hold | Hold still in force | Founder lifts explicitly (G-5) |
| Currency policy | Undecided (product refuses non-PKR today) | Founder (C-1) |
| Credit-note workflow | Not specified, not built | Founder (C-2) |
| Price | No price exists | Founder (C-3 / D-04), after pricing discovery |
| Pilot terms (DPA / privacy / retention / deletion) | All drafts, none approved | Founder + professional advice (C-4) |
| Subprocessor DPAs | None in place with Netlify, Render, Supabase, GitHub | Founder: obtain or explicitly accept on advice |
| Incident-notification terms for real data | Undecided (timing, content, contact) | Agreed in the pilot agreement |
| MFA / SSO / JWT revocation | None exists | Stated as gaps; prospect accepts explicitly or no real-data pilot |
| Certifications | No SOC 2, no ISO 27001, no pen test, no security audit | Founder decision on scope/timing/cost if a prospect requires one |
| First target ERP | No vendor assumed | Chosen from interview evidence (C-6) |
| Uptime SLA | None can be promised on free tiers | Do not promise one |
| Tenant-isolation "known unverified" items | Listed in `TENANT_ISOLATION_MODEL.md` ("What is known to be unverified") | Verify per new tenant before data loads |

## What must NOT be claimed

- **No SOC 2, no ISO 27001, no certification of any kind.**
- **No production disaster recovery.** Hosted DR does not exist.
- No "we back up daily", "your data is safe", or any other backup claim.
- No uptime SLA. No OCR accuracy guarantee. No DPA in place with any
  provider.
- All legal documents (privacy policy, DPA starter, retention/deletion
  proposals, ToS issues checklist) are **drafts requiring review**. None is
  final, none has been sent externally, and none should be presented to a
  prospect as an agreed term.

## Related documents

- `DATA_SECURITY_SUMMARY.md`, `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md`
  (this workstream).
- P3 compliance kit (18 files) on `work/27pct-p3-commercial` — see the
  coverage map above for the file per item.
- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` Part II §B-8, §B-15 — security
  prerequisites and contractual issues in the pilot package.
- `docs/project/REMAINING_GATES.md` — gates G-3, G-4, G-5, C-1–C-4, C-6.
