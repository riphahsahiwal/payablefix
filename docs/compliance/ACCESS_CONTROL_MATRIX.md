# PayableFix — Access-Control Matrix

**Scope:** the product as built (production `main` @ `23d622d`, RC-3).
**Status:** 2026-11-22. The API is the enforcement point, not the UI. A
control shown in the UI but rejected by the API is a UI bug (SEV-3); a
control accepted by the API when it should be rejected is SEV-1.

## Roles

| Role | Who (today) | Approval limit | Notes |
|---|---|---|---|
| Clerk | Pilot user 1 | None — no approval authority | Uploads invoices, reviews exceptions. |
| Approver | Pilot user 2 | PKR 500,000 | Decides exceptions (approve / reject) within the limit and the currency rules. |
| Admin | Founder (escalation/review only) | — | **Admin is escalation/review for non-PKR but CANNOT finalise approval of unsupported non-PKR.** Admin is not a super-approver. |
| Founder / operator | Founder | — | Holds every dashboard account; approves every production change. Not an application role — dashboard access, not in-app permissions. |
| Agent (Muse) | — | — | Prepares checks and documentation; runs read-only verification. Never changes a dashboard, secret, deployment, or database without the founder's explicit approval for that step. |

Only two memberships exist. There is no self-registration, no invitation
flow, and no demo account.

## Matrix

| Action | Clerk | Approver | Admin | Unauthenticated |
|---|---|---|---|---|
| Sign in (Supabase Auth) | Yes | Yes | Via founder's own access | No |
| View own tenant's invoices / exceptions / dashboard | Yes | Yes | Review only (escalation) | No (signed-out `/invoices` → `/login`) |
| Upload invoice | Yes | Yes (but SoD then blocks him deciding it) | No (not an in-app action) | No |
| View invoice file (signed URL, tenant-scoped) | Yes (own tenant) | Yes (own tenant) | No | No |
| Rematch an invoice | Yes, except terminal invoices (approved / rejected / posted → 409) | Same | No | No |
| Approve / reject an exception ≤ PKR 500,000, PKR currency | **No** | **Yes**, unless SoD blocks it | **No — cannot finalise** | No |
| Approve / reject above PKR 500,000 | No | **No** (limit enforced server-side) | No | No |
| Approve / reject a non-PKR exception | No | **No** | **No — escalation/review only, cannot finalise** | No |
| Decide an exception on an invoice the user uploaded or last edited (SoD) | No (no approval authority) | **No** (SoD enforced server-side) | No | No |
| Decide a zero/negative-total exception | No | **No** (fails closed) | No | No |
| Post an approved invoice to ERP (mock) | **No** (403) | Yes, after approval, idempotently | No | No |
| View audit trail / verify chain | Yes (own tenant) | Yes (own tenant) | Review | No |
| Download / export invoice data (CSV, 10,000-row cap) | Yes (own tenant) | Yes (own tenant) | No | No |
| Change memberships, roles, limits, RLS, secrets, env vars | No | No | Founder decision + dashboard/code change only | No |
| Delete data / restore from backup | No | No | No — no hosted backup exists; deletion is a founder decision (see `DATA_DELETION_PROCEDURE_PROPOSAL.md`) | No |

## Rules that never change for the demo

- Nothing is auto-approved; a human approves before any ERP posting; every
  state change is audited.
- The LLM never decides approval, amounts, or permissions and has no write tools.
- Money uses `Decimal` / Postgres `numeric(18,4)` only — never floats.
- Every state change writes an `audit_events` row in the same transaction.

## How the matrix is verified

- **Tests:** SoD and limit tests; RLS tests (`test_rls.py`,
  `test_rls_app_role.py`); ERP contract tests (clerk post → 403, no row, no
  event; cross-tenant post → 404). Full API suite 315 passed / 2 skipped on
  the RC-3 candidate; E2E effectively 39/39.
- **Hosted (Phase 4/5 + RC-3 smoke):** approver login, limit PKR 500,000.00,
  24/9 counts, INV-2026-207 still open, decision dialog closed without
  submitting, no financial action. No approval, rejection, upload, or posting
  is performed as a check — the hold is in force.
- **Known gap:** hosted session expiry is unverified before any real-data use
  (gate G-4). Do not claim sessions are proven to expire correctly on hosted.

## Related documents

- `TENANT_ISOLATION_MODEL.md`, `AUTHENTICATION_MODEL.md`,
  `AUDIT_LOGGING_POLICY.md`.
- `docs/operations/INCIDENT_RUNBOOK.md` §7 (incorrect approval permissions).
- `MASTER_COMPLETION_REPORT.md` §4 (F1 guards) and §10 (matching rules) — on
  the `docs/master-completion-report` branch.
