# PayableFix — Audit Logging Policy

**Scope:** the product as built (production `main` @ `23d622d`, RC-3;
candidate `work/21pct-final-combined` @ `df333b8` where noted).
**Status:** 2026-11-23 (reconciled Phase 13 — see
`docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` §21).

## Policy

1. **Every state change writes an `audit_events` row in the same transaction
   as the change.** No state change without its audit event; a change whose
   audit write fails does not land.
2. **The audit table is append-only.** A BEFORE UPDATE OR DELETE trigger
   blocks edits and deletes. There is no "edit the audit log" procedure —
   any such request is refused.
3. **The chain is hash-linked.** Each event's hash covers the previous
   event's hash (envelope formula per `DATABASE.md` §4). The MCP store once
   hashed only the inner payload and silently broke the chain — fixed in
   `store._audit_tool_call`; the lesson is recorded in `AGENTS.md`: audit
   tests must run in the full suite, because unit-only runs passed while the
   chain was broken.
4. **Verification is read-only and routine.** `scripts/verify-audit-chain.py`
   (founder-run, weekly) recomputes the chain with the application's own
   domain functions, checks event coverage, and confirms the append-only
   trigger blocks UPDATE inside a rolled-back transaction. `POST
   /api/v1/audit/verify` checks the chain via the API. Last verified
   2026-11-18: **PASS, 81 events, chain intact.**
5. **A broken chain is SEV-1.** Pause the API; do not "repair" the chain by
   editing audit rows — that destroys the evidence. Only the founder decides
   the resolution. If the chain cannot be verified, the demo stays closed
   (`INCIDENT_RUNBOOK.md` §5).

## What is audited

Every invoice upload, match/exception creation, decision (approve/reject,
including replays — a replay writes no second event), ERP posting (one
`invoice_posted` event with `draft_id` + `adapter: "mock"`; a replay writes
no second event), rematch refusal, and membership-relevant change.

**Candidate only (C-06, in `work/21pct-final-combined` @ `df333b8`, NOT in
production `23d622d`):** the candidate also writes an audit event for
each file download (`invoice_downloaded`), each CSV export
(`invoices_exported`), each failed login against a **known** account
(`login_failed` — payload is the SHA-256 of the email + client IP, never
the password or the raw email), and each failed posting attempt
(`invoice_posting_failed` — exact name; an earlier version of this
document said no failed-posting event exists, which was true of
production and is no longer true of the candidate). A failed login
against an **unknown** email writes no event (there is no tenant to scope
it to). **The monitoring bogus-login probe therefore writes no hosted
audit event:** it uses a nonexistent email, so its only hosted side
effects are two ephemeral Render log lines (P5,
`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.1, on
`work/21pct-p5-release`).

## What is NOT in the audit log

- Ordinary list/detail reads are not audited per-row (reads are
  tenant-scoped and enforced by RLS, but there is no per-read audit event).
  Do not tell a customer that every view is logged — it is not. **The
  exception is downloads and exports:** in the candidate (C-06) each file
  download writes `invoice_downloaded` and each CSV export writes
  `invoices_exported`. In production `23d622d` neither event exists.
- Monitoring probes write no audit events (they perform no state change).
- The MCP server's tool calls are audited through the same chain (fixed
  formula above).

## Retention and deletion — interaction with the audit log

- The audit log is currently retained indefinitely (it is 81 events of
  synthetic-demo history). Any future retention or deletion policy must
  decide explicitly what happens to audit events: deleting them destroys the
  evidence the product's value rests on. See `RETENTION_POLICY_PROPOSAL.md`
  and `DATA_DELETION_PROCEDURE_PROPOSAL.md` — both are **DRAFT proposals**,
  not approved policy. No audit row has ever been deleted.
- **No backup exists.** The audit log's permanence in the live database is
  not a backup: if the Supabase project is deleted or its data lost, the
  audit history is gone with it (recovery capability NOT VERIFIED).

## Related documents

- `DATA_INVENTORY.md` (audit events are data category 7).
- `docs/operations/HEALTH_CHECK_RUNBOOK.md` Check 6 (weekly chain check).
- `docs/operations/INCIDENT_RUNBOOK.md` §5 (audit-chain failure).
- `DATABASE.md` §4 (repo root) — the hash formula.
