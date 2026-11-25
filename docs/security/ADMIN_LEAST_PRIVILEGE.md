# Admin least privilege (FR-38)

**Phase 4a, branch `work/final-p4a-session`. Governing policy: admin
status is a role, not a bypass.**

## The rule

Admin status does **not** bypass:

- self-approval restrictions (segregation of duties binds admin
  exactly like approvers — the decider may not be the uploader or
  the last field editor),
- financial limits (the approval limit now binds admin exactly as
  approvers — see below),
- audit requirements (every admin config change writes an audit
  event in the same transaction),
- the financial-action hold (no approval or posting while the hold
  is in force, for anyone).

## What changed in Phase 4a

### 1. The approval limit binds admin

Previously, `decide_exception` exempted admin from the *limit*
check (only the currency/total checks applied). Now the same
fail-closed rule applies to every decider, at decision time and
again at posting time:

- NULL or non-finite limit → 403 `APPROVAL_LIMIT_NOT_CONFIGURED`
- NULL/non-finite/zero/negative total → 403 `INVOICE_TOTAL_MISSING` /
  `INVOICE_TOTAL_INVALID`
- non-PKR currency → 403 `CURRENCY_NOT_SUPPORTED`
- total above the limit → 403 `APPROVAL_LIMIT_EXCEEDED`

Admin may still **reject** (never approve) a foreign-currency
invoice. The decider must also still hold approver/admin role at
posting time — a decider demoted between decision and posting is
refused with FORBIDDEN.

### 2. Approval limits are settable only downward

`PUT /memberships/{user_id}` (admin-only; privileged UPDATE via the
SECURITY DEFINER function `set_approval_limit`, migration
`20261125120001_membership_limit_admin.sql`):

| Rule | Outcome |
|---|---|
| Admin sets their own limit | 403 |
| Admin with a NULL limit grants any limit | 403 (fail-closed: a limitless admin cannot create limits) |
| New limit above the setter's own limit | 403 |
| Target is not a member of the tenant | 404 |
| `null` as the new limit | Removes the limit (fail-closed — a NULL limit blocks approval) |

Every change writes an `approval_limit_changed` audit event in the
same transaction. The seeded demo admin limit is PKR 10,000,000.00.

### 3. Admin config changes are audited

Settings changes already wrote `settings_updated` audit events
(`services/readonly.py::update_settings`); Phase 4a added a test
proving it. No admin configuration change happens without an audit
row.

## Separation of permissions (as far as practical in the MVP)

| Permission | Who holds it |
|---|---|
| Administrative configuration (settings, approval limits) | admin only |
| Financial approval (decide exception) | approver, admin — both bound by limit + SoD |
| Posting to ERP | approver, admin — re-checked at posting time |
| Upload / field correction | clerk, approver, admin (never viewer) |
| View audit | all roles (read-only) |

The MVP does not split "admin" into separate config-admin and
finance-admin roles — that is a larger role-model change, not part
of Phase 4a. What Phase 4a does is remove the places where the
single admin role could bypass the financial controls, and make
every limit change auditable and downward-only.

## What was NOT done

- **No new hosted Admin memberships were provisioned.** The
  founder decision on FR-38 (the governing policy itself) is still
  open; this change implements the recommended least-privilege
  behaviour on a branch for founder review — it does not claim the
  founder has decided it.
- No admin can approve INV-2026-207 (USD 342,694.42) — non-PKR,
  and the financial-action hold is in force.
