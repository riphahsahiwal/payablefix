# PayableFix — Access-Control Matrix

**Scope:** the product as built (production `main` @ `23d622d`, RC-3;
candidate `work/21pct-final-combined` @ `df333b8` where noted).
**Status:** 2026-11-23 (reconciled Phase 13 — see
`docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` §21). The API is
the enforcement point, not the UI. A control shown in the UI but rejected
by the API is a UI bug (SEV-3); a control accepted by the API when it
should be rejected is SEV-1. **Every row below states what the API
permits**, verified against the candidate code
(`apps/api/src/ap_invoice/api/*.py`,
`apps/api/src/ap_invoice/services/exceptions.py`) — not what the UI
shows or what policy intends. Where the API permits more than the
intended policy, the row says so and the open question is recorded
below the matrix.

## Roles

| Role | Who (today) | Approval limit | Notes |
|---|---|---|---|
| Clerk | Pilot user 1 | None — no approval authority | Uploads invoices, reviews exceptions. |
| Approver | Pilot user 2 | PKR 500,000 | Decides exceptions (approve / reject) within the limit and the currency rules. |
| Admin | **No hosted membership** — the role exists in code and seed data, but the hosted pilot has exactly two memberships (clerk, approver). The founder holds dashboard access, not an admin membership. | **None — admin is exempt from the approval limit** (see the matrix: the API permits an admin to approve any PKR total and to reject any exception, role + SoD permitting). | The API permits admin decisions; the hosted pilot exercises none of them, because no admin membership exists there. Whether admin-decides is intended policy or an over-permissive role is an **open founder decision** — see "Open question: what the Admin role may do" below. Do not describe admin as "review-only" as an API fact: it is not. |
| Viewer | Seed/local only (`viewer@demo.test`) | None | Reads only (any `get_context` read endpoint). Cannot upload, correct, rematch, decide, or post — those endpoints require clerk/approver/admin roles. No hosted membership. |
| Founder / operator | Founder | — | Holds every dashboard account; approves every production change. Not an application role — dashboard access, not in-app permissions. |
| Agent (Muse) | — | — | Prepares checks and documentation; runs read-only verification. Never changes a dashboard, secret, deployment, or database without the founder's explicit approval for that step. |

Only two memberships exist. There is no self-registration, no invitation
flow, and no demo account.

## Matrix

| Action | Clerk | Approver | Admin | Unauthenticated |
|---|---|---|---|---|
| Sign in (Supabase Auth) | Yes | Yes | Yes (Supabase Auth, like any member) — **no admin membership exists in the hosted pilot** | No |
| View own tenant's invoices / exceptions / dashboard | Yes | Yes | Yes (any `get_context` read; the API does not restrict admin to "review only") | No (signed-out `/invoices` → `/login`) |
| Upload invoice | Yes | Yes (but SoD then blocks him deciding it) | **Yes** (`CLERK_ROLES` includes admin) — no hosted admin membership exercises this | No |
| Correct extracted fields (PATCH) | Yes | Yes | **Yes** (`CLERK_ROLES` includes admin) | No |
| View invoice file (signed URL, tenant-scoped) | Yes (own tenant) | Yes (own tenant) | Yes (own tenant; `get_context` read) | No |
| Rematch an invoice | Yes, except terminal invoices (approved / rejected / posted → 409) | Same | **Yes**, same terminal rule (`CLERK_ROLES` includes admin) | No |
| **Approve** an exception ≤ PKR 500,000, PKR currency | **No** | **Yes**, unless SoD blocks it | **Yes** (limit-exempt; SoD still applies) | No |
| **Approve** an exception above PKR 500,000 | No | **No** (limit enforced server-side) | **Yes — admin is exempt from the approval limit** (`services/exceptions.py`: the limit check is `role != "admin"`) | No |
| **Approve** a non-PKR exception | No | **No** (currency guard, every role) | **No — cannot finalise approval of unsupported non-PKR** (currency guard, every role) | No |
| **Reject** an exception (any total, any currency) | No (no approval authority) | **Yes**, unless SoD blocks it | **Yes**, unless SoD blocks it — the F1 guards (total, currency, limit) gate **approve only**; reject authorises no payment, so an authorised decider may reject an invoice whose approval is blocked. Admin may reject or defer a foreign-currency invoice, never approve it. | No |
| Decide an exception on an invoice the user uploaded or last edited (SoD) | No (no approval authority) | **No** (SoD enforced server-side, approve and reject alike) | **No** (SoD enforced server-side, approve and reject alike) | No |
| Decide a zero/negative-total exception | No | **Approve: No** (fails closed). **Reject: Yes** (unless SoD blocks it) | **Approve: No** (fails closed). **Reject: Yes** (unless SoD blocks it) | No |
| Post an approved invoice to ERP (mock) | **No** (403) | Yes, after approval, idempotently | **Yes**, after approval, idempotently (`APPROVER_ROLES` = approver + admin; P6-01 fixed the RLS artefact that 403'd admin posts when the decider was someone else) | No |
| Change matching tolerances (PUT /settings) | No (403) | No (403) | **Yes — admin-only endpoint** | No |
| View audit trail / verify chain | Yes (own tenant) | Yes (own tenant) | Yes (own tenant; `get_context` read) | No |
| Download / export invoice data (CSV, 10,000-row cap) | Yes (own tenant) | Yes (own tenant) | Yes (own tenant; `get_context` read) | No |
| Change memberships, roles, limits, RLS, secrets, env vars | No | No | No API path — founder decision + dashboard/code change only | No |
| Delete data / restore from backup | No | No | No — no hosted backup exists; deletion is a founder decision (see `DATA_DELETION_PROCEDURE_PROPOSAL.md`) | No |

## Open question: what the Admin role may do (founder decision owed)

The rows above state the API truth, verified in the candidate code. They
differ from the earlier reading of this matrix ("admin is
escalation/review only") in three places, all corrected 2026-11-23
(Phase 13):

1. **Admin can approve PKR invoices of any amount** — the limit check
   exempts admin (`role != "admin"`), and the seed itself decides as
   admin "exempt from approval limits". Admin cannot approve non-PKR
   or zero/negative-total invoices (those guards apply to every role).
2. **Admin can reject any exception** (SoD permitting), including
   non-PKR and zero/negative-total ones — the F1 guards gate approve
   only. The same is true of the approver: "cannot approve" was
   previously written as "cannot decide", which overstated the block
   for reject.
3. **Admin can upload, correct fields, rematch, read, download, export,
   and change matching tolerances** — those endpoints admit the admin
   role. Only memberships/roles/limits/RLS/secrets/env vars have no API
   path.

None of this is exercised in the hosted pilot today, because no admin
membership exists there. The founder must decide whether admin-decides
is intended policy (in which case the earlier "review-only" language
was wrong and should stay corrected) or whether the API should be
tightened to review-only for admin (in which case that is a code change
with tests, not a doc edit). Until he decides, **do not tell a customer
that admin is review-only, and do not tell a customer that admin can
approve without limit as if it were agreed policy** — state the API
fact and the open decision together.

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
  the RC-3 candidate; E2E effectively 39/39. **Candidate
  (`work/21pct-final-combined` @ `df333b8`):** API 463 passed / 2 skipped /
  0 failed locally on the Final 24% combined tree (per the Final 24%
  verification); the 21% combined tree itself was not re-run as a whole in
  Phase 13 — do not quote a suite figure for it without a fresh run. The
  P7 branch adds 7 ERP tests (divergent-replay reconcile, blank-key 400);
  the P6 branch adds the admin-post fix test — both pending integration.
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
