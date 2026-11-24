# PayableFix — Data Deletion Procedure Proposal

**Status: DRAFT PROPOSAL — NOT an approved procedure. NOT in force.**
**Date:** 2026-11-22. **Decided by:** nobody yet — founder decision required
(gate C-4 in `docs/project/REMAINING_GATES.md`). **Do not present this to a
customer as a commitment.**
**Flag for professional review:** this procedure has had no legal review. It
must be reviewed by an appropriately qualified professional before customer
use.

## Current state (facts, not proposal)

- No deletion procedure exists. No deletion of hosted data has ever been
  performed. The demo's data is synthetic; deleting it would be housekeeping,
  not a privacy act.
- **No account-deletion flow is specified anywhere in the product** (gap
  register D-05: "no account-deletion flow is specified here either"). There
  is **no API endpoint for deleting a user or a membership** — verified
  against the candidate code (no DELETE route for users/memberships exists).
  Removing an Auth identity today means the founder removing it in the
  Supabase dashboard (the same founder-only dashboard path as password
  resets — see `AUTHENTICATION_MODEL.md`); removing membership rows means a
  founder-authorised database operation under this procedure. Neither step
  has ever been performed on the hosted project.
- **What can actually be deleted today vs what needs a decision:** today,
  only founder-executed manual steps exist (dashboard Auth removal; scoped
  row deletion with founder authorisation naming the scope, per Steps 2–5
  below) — and no deletion of any kind has ever been performed hosted. What
  needs a decision first: this procedure itself, the retention policy (the
  audit-events tension), and — for any deletion that must reach audit events
  — a separately authorised operation on professional advice (audit rows are
  append-only by trigger and are preserved by default).
- The audit table is append-only by trigger (BEFORE UPDATE OR DELETE blocks
  edits). Any deletion procedure must work *with* that trigger, not around it.
- No hosted backup exists, so "delete from backups" is currently a null step
  — it becomes real the day backups exist, and the procedure must be
  re-checked then.

## Proposed procedure (for founder decision)

### Step 1 — Receive and validate the request

- The request must come through the founder (the only operator). Record: who
  requested it, what data (tenant, user, invoice, or "everything for tenant
  X"), why, and the date.
- Validate scope: is the requester entitled to ask for this data to be
  deleted? (A pilot user may ask for their own Auth identity to be removed;
  only the founder may authorise deletion of tenant data.) If entitlement is
  unclear, stop and ask the founder — do not delete first and check later.

### Step 2 — Founder authorisation (mandatory)

- No deletion without the founder's explicit approval for that deletion,
  naming the scope. The agent never deletes hosted data on its own authority.
- Authorisation is recorded in `PLAN.md` with the scope and date.

### Step 3 — Identify everything in scope

- Database rows (invoices, exceptions, decisions, postings, memberships) for
  the tenant/user, in all 20 tenant tables.
- Storage objects in `invoice-originals` for those invoices.
- **Audit events:** do NOT delete audit rows as part of a routine deletion.
  The append-only trigger will block it, and it should. The proposal in
  `RETENTION_POLICY_PROPOSAL.md` (audit retention vs deletion rights) must be
  decided first; until it is, audit events are preserved and the deletion
  record notes that audit attribution was retained. If the founder, on
  professional advice, decides audit events must be deleted, that is a
  separate, explicitly authorised operation with its own record — never a
  side effect of a routine deletion.
- Backups: none exist today. When they do, list the backup copies in scope.

### Step 4 — Delete (founder-executed or founder-supervised)

- Delete Storage objects first, then database rows, in tenant-scoped
  transactions, verifying counts before and after.
- **Auth identities:** remove the Auth identity in the Supabase dashboard
  (founder only). There is no API endpoint for this; do not improvise one.
  Remove the identity *after* the database rows, so the membership rows are
  gone before the identity they point at — and record both steps.
- Never delete by broad SQL (`DELETE ... WHERE tenant_id = ...` without first
  selecting and reviewing the rows). List, review, then delete.
- Never "fix" data by writing to the database outside this procedure.

### Step 5 — Verify and record

- Re-run the counts: the scoped rows/objects must be gone; everything outside
  scope must be untouched.
- Re-run `scripts/verify-audit-chain.py` — the chain must still verify (a
  deletion that breaks the chain means audit rows were touched; stop and tell
  the founder).
- Record in `PLAN.md`: what was deleted, scope, date, who authorised it,
  verification result. Keep the record — the deletion itself is audited by
  the record of it, not by an audit row (no audit row is written for data
  that no longer exists; the procedure record is the evidence).

## What this procedure does NOT do

- It does not delete audit events (see Step 3).
- It does not delete data from backups that do not exist yet.
- It does not handle a regulator-ordered or court-ordered deletion — that is
  a founder decision with professional advice, not this procedure.
- It does not apply to the demo's synthetic data as a privacy matter — but
  the same steps apply as housekeeping, because the discipline is the point.

## Related documents

- `RETENTION_POLICY_PROPOSAL.md` — **DRAFT** retention proposal.
- `AUDIT_LOGGING_POLICY.md` — the append-only rule.
- `DATA_INVENTORY.md` — what exists to delete.
- `DATA_PROCESSING_AGREEMENT_STARTER.md` — **DRAFT** DPA starter (deletion
  obligations belong in the DPA, once one exists).
