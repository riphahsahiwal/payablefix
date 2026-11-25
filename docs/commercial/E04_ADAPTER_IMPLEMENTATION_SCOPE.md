# PayableFix — E-04 Real ERP Adapter: Implementation Scope (Scope Only — Not Built)

**Scope:** E-04. Adapter implementation scope, prepared before any vendor
is chosen. **Status:** SCOPE DOCUMENT ONLY. No adapter exists, no vendor
is chosen, no sandbox exists, no code is authorized by this document.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews, 0 contacts. The first ERP is deferred
until interview evidence identifies it (`FR12_ERP_SELECTION_DEFERRAL.md`).
This scope becomes executable only after FR-12 is answered **and** the
founder approves this scope for the named vendor.

## 1. Prerequisites (all must hold before any adapter work starts)

| # | Prerequisite | Evidence it holds |
|---|---|---|
| P1 | First ERP chosen from interview evidence (FR-12 answered, naming the system and the evidence) | Founder's FR-12 reply recorded |
| P2 | Founder approval of this scope for the named vendor | Founder's reply recorded (E-04 approval) |
| P3 | **Vendor sandbox access obtained** (no payment, or founder-approved spend — $0 rule: no paid sandbox without a separate founder decision) | Sandbox reachable; credentials held by the founder only, never in the repo or chat |
| P4 | Vendor API documentation + posting semantics confirmed in writing (draft-then-post or equivalent; idempotency support; error model) | Doc references recorded; gaps listed, not assumed |
| P5 | FR-27 ladder walked for any real-data use of the adapter (real invoices through a real adapter need the recovery gate, pilot terms, price, and lifted hold — same as any real data) | Ladder record |
| P6 | Retry policy ratified (FR-31) and idempotency-key policy decided (FR-30) — the adapter must implement the ratified policy, not invent one | Register replies recorded |

**If any prerequisite fails, the adapter does not start.** In particular:
no sandbox (P3) means no adapter — do not build against documentation
alone and call it an integration.

## 2. Current state (facts — what the adapter builds on)

- Posting today is **mock-only**: approvals produce a mock `draft_id`,
  not a real ERP draft. The adapter interface exists behind the mock
  (`integrations/erp.py`, `services/erp_posting.py`).
- Retry semantics verified in code: `record_posting_failure`,
  `invoice_posting_failed` audit event, failed `erp_postings` row,
  transient/permanent distinction, human retry with the same key,
  timeout-after-commit replay test. Policy ratification (FR-31) is still
  owed; the "at most 3 attempts" wording is scoped to the future
  background worker's automatic retries — human manual retries are
  uncapped and audited.
- `get_draft_status` + `health_check` are verified implemented but
  `get_draft_status` stays deliberately unwired for the mock — it needs
  a real adapter (E-04). No automatic retry by design (pool starvation);
  no circuit breaker until a real provider exists.
- No real provider, no contract test, no integration record exists.

## 3. Scope (what the adapter build includes)

1. **Adapter behind the existing interface.** Implement the chosen
   vendor's adapter in `integrations/` (timeout, retry, circuit breaker
   per the repo's integration rules — AGENTS.md Architecture rule 6).
   The interface does not change to fit the vendor; if the vendor's model
   does not fit (FR-12 criterion C5), that is a finding for the founder,
   not a reason to bend the interface silently.
2. **Draft-then-post + reconciliation.** Real draft creation; `get_draft_status`
   wired for the real adapter; reconciliation procedure for failed posts
   (reconcile-first before any retry of a timeout-after-commit).
3. **Idempotency.** Same-key retry per the decided FR-30 policy; keys kept
   in `erp_postings`; no new table unless the FR-30 decision requires one.
4. **Contract tests.** Contract tests against the vendor sandbox for
   every operation the adapter exposes (create draft, read draft status,
   post, failure modes) — run against the sandbox, recorded with date and
   sandbox version. A contract test that only runs against the mock is
   not a contract test.
5. **Synthetic verification first.** The adapter is verified on synthetic
   data first (same rule as every real-data step): synthetic invoices
   through the real adapter in the sandbox, full suite green on the
   implementing tree, eval re-run. No real customer invoice touches the
   real adapter until the FR-27 ladder is walked and the customer consents.
6. **Audit + failure records.** Every posting attempt writes the same
   audit events and `erp_postings` rows as the mock path (same
   transaction rule: every state change writes an `audit_events` row).
   Transient vs permanent failure distinction preserved; permanent
   failures are never re-called automatically.

## 4. Acceptance criteria (all must be true to claim E-04)

- [ ] Contract test results against the vendor sandbox, recorded (date,
  sandbox version, pass/fail per operation).
- [ ] Integration record against the vendor, verified on synthetic data
  first (synthetic invoices through the real adapter; no real data).
- [ ] Full test battery green on the implementing tree (API + web + E2E
  as applicable; no test suppression).
- [ ] `get_draft_status` wired and exercised against the sandbox
  (including a timeout-after-commit replay).
- [ ] Retry policy as ratified (FR-31) demonstrated, not just documented.
- [ ] No real customer data used in verification (synthetic only until
  FR-27 + consent).

## 5. Non-goals (explicitly out of scope)

- Payment execution. Auto-posting without human approval. Any second
  vendor's adapter (one vendor per scope approval). Any change to the
  matching, extraction, or approval semantics to fit the vendor. Any
  production deployment of the adapter (separate release approval).
- Building the adapter before FR-12, P3, or P6 — see §1.

## 6. Effort + cost (planning figures, not commitments)

- Effort: L–XL engineering (per the decision package), after the choice.
  Sandbox access and adapter build need their own scoping per vendor —
  this document is that scoping template, not the estimate for a named
  vendor (no vendor is named yet, so no estimate can be real).
- Money: $0 for the scope itself. Sandbox fees, if any, are a founder
  spend decision — the $0 rule forbids assuming a paid sandbox.

## Related documents

- `docs/project/FOUNDER_DECISION_REGISTER.md` FR-12, FR-30, FR-31;
  decision package §§5.3, 5.5
- `docs/commercial/FR12_ERP_SELECTION_DEFERRAL.md` (the choice this waits for),
  `FR13_DISCOVERY_KIT_INDEX.md` (the evidence that makes the choice)
- `docs/erp/` (existing ERP design docs), `docs/project/FINAL_REMAINING_GAPS.md` E-04
