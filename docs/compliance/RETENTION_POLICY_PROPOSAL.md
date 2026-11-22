# PayableFix — Retention Policy Proposal

**Status: DRAFT PROPOSAL — NOT an approved policy. NOT in force.**
**Date:** 2026-11-22. **Decided by:** nobody yet — founder decision required
(gate C-4 in `docs/project/REMAINING_GATES.md`: pilot terms, including
retention). **Do not present this to a customer as a commitment.**
**Flag for professional review:** this proposal has had no legal review. It
must be reviewed by an appropriately qualified professional before customer
use, and adapted to the customer's jurisdiction and contracts.

## Current state (facts, not proposal)

- No retention policy exists. The audit log and all demo data are retained
  indefinitely by default — because nothing deletes them, not because anyone
  decided they should be kept.
- No hosted backup exists (capability NOT VERIFIED). "Retained indefinitely"
  describes the live database, not a durable archive: if the Supabase
  project is lost, the data is gone.
- All hosted data is synthetic test data. Retention of synthetic data is a
  housekeeping question, not a legal one — the proposal below is written for
  the future real-data case and must not be read back onto the demo as if
  real data were involved.

## Proposal (for founder decision — each line is a decision, not a fact)

| Data | Proposed retention | Proposed basis (to be confirmed) |
|---|---|---|
| Audit events (`audit_events`) | Retain for the life of the customer relationship **plus 7 years** after it ends, unless a contract or law requires longer | Audit trail is the product's evidence; deleting it destroys the proof of decisions. The 7-year figure is a **placeholder to be confirmed** by professional advice — it is not a legal conclusion. |
| Invoices, exceptions, decisions, approvals | Same as audit events (they are the records the audit events describe) | Consistency: a decision without its invoice is unverifiable. |
| Invoice files (Storage) | Same as above | Same reasoning. |
| ERP posting records (mock now; real later) | Same as above | Posting records are financial records. |
| Auth identities / memberships | Delete within 30 days of the user leaving or the relationship ending, except where an audit event must keep the actor's identity | Identity data is minimised; audit attribution is preserved separately (see the tension below). |
| Logs (Render / platform log streams) | Platform defaults; no separate retention proposed — see `docs/operations/LOG_REVIEW.md` | No log aggregation exists; a retention promise about logs cannot be made until aggregation exists. |
| Monitoring probe logs | GitHub retention defaults | Probes log only URLs/status codes — no personal data. |
| Backups (future) | Backups, once they exist, retain data for the backup retention window the founder sets (provisional RPO 24h / RTO 48h are **planning targets, not guarantees**) | A backup retention window must be set when backups are authorised (gate G-3). Until then there is nothing to retain. |

## Tensions the founder must resolve (not decided here)

1. **Audit permanence vs deletion rights.** The audit log is append-only by
   trigger. A deletion request that reaches audit events cannot be honoured
   by editing the chain without destroying the evidence. Options to be
   decided with professional advice: (a) keep audit events with actor
   identities pseudonymised; (b) keep the events but delete the link to the
   person; (c) treat audit retention as overriding deletion for the
   retention period, and say so in the contract. **No option is chosen here.**
2. **Synthetic vs real data.** The demo's synthetic data needs no retention
   policy. The first real-data pilot needs one *before* data arrives — that
   is gate C-4.
3. **Backup copies.** Once backups exist, a deletion must also reach backup
   copies (or the backups must age out within the retention window). This
   cannot be decided until backups exist.

## What happens if the founder approves this proposal

- It becomes policy only when the founder says so, in writing, naming this
  document and version. Approval of the proposal does not approve any
  deletion — deletions follow `DATA_DELETION_PROCEDURE_PROPOSAL.md`, which
  is separately a draft.
- The approved version is recorded in `PLAN.md` with its date, and this
  document is updated to say "APPROVED <date>" instead of DRAFT.

## Related documents

- `DATA_DELETION_PROCEDURE_PROPOSAL.md` — **DRAFT** deletion procedure.
- `AUDIT_LOGGING_POLICY.md` — the append-only rule this proposal must not contradict.
- `CUSTOMER_DATA_HANDLING_POLICY.md` — handling rules.
- `BACKUP_RESPONSIBILITIES.md` — backup state (none hosted).
