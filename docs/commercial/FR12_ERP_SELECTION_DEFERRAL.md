# PayableFix — FR-12 First Target ERP: Deferral Record + Selection Criteria

**Scope:** FR-12 (E-03). **Status:** DEFERRAL RECORDED — no ERP is chosen.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews, 0 contacts, 0 commitments. No ERP
vendor has been named by any prospect, because no prospect has been
interviewed. Choosing now would be guessing, and building the wrong
adapter first wastes the largest engineering effort in the program (L–XL).

## 1. Deferral (the decision recorded here)

**The first target ERP is deferred until customer interview evidence
identifies it.** No recommendation is made in this document. Do not
choose here. This deferral is the decision package's recommendation
(§5.3) prepared as a record for the founder's FR-12 reply — the founder
still gives the reply; this document does not give it for them.

**What stays true while deferred:**
- Posting stays **mock-only**: approvals produce a mock `draft_id`, not
  a real ERP draft. No real provider exists; no real posting happens.
- No vendor is contacted, no sandbox is requested, no adapter is built
  (see `E04_ADAPTER_IMPLEMENTATION_SCOPE.md` — scope only).
- No sales or onboarding material names a first ERP or promises an
  integration with any named system.

## 2. Selection criteria (apply these to the interview evidence — in this order)

| # | Criterion | How it is evidenced |
|---|---|---|
| C1 | **Named by prospects.** The system is named by interviewed prospects as the system they actually run | ERP-vendor tally in `docs/commercial/EVIDENCE_TRACKER.md` §6 — count of prospects per vendor, from discovery interviews only |
| C2 | **Concentration, not a single mention.** More than one qualified prospect (score 24–30, no disqualifier) runs it, or one qualified prospect runs it *and* names ERP posting as a pilot requirement | Tally + qualification scores; a single unqualified mention does not choose the ERP |
| C3 | **Pilot-relevant.** The system's customers match the FR-13 profile (PO-based finance team, email-or-PDF intake, finance manager/CFO buyer) | Recruitment criteria + prospect qualification checklist |
| C4 | **Integration is feasible at $0 pilot scale.** A vendor sandbox is obtainable without payment, and the vendor publishes an API / contract-testable interface | Verified at scoping time (E-04 prerequisites) — not assumed from marketing pages |
| C5 | **Posting semantics fit.** The system supports draft-then-post (or an equivalent) so the existing interface (mock `draft_id` → real draft, `get_draft_status` reconciliation) maps onto it without inventing semantics | E-04 scope §3; if the vendor's model does not fit, that is a finding, not a reason to force it |

**Tie-break:** if two systems tie on C1–C2, prefer the one whose
qualified prospects also named a budget signal and a pilot willingness
(E-02 inputs) — the ERP that serves a paying pilot beats the ERP that
serves a conversation.

**Explicitly not criteria:** founder preference, market share in general,
what competitors integrate with, or which adapter looks easiest to build.
If interview evidence and ease of build conflict, evidence wins and the
conflict is recorded for the founder.

## 3. How the tally is built (so the choice is auditable later)

1. Every discovery interview records the prospect's ERP/accounting system
   (FIRST_PAYING_CUSTOMER_PLAN §5.9; CURRENT_WORKFLOW_QUESTIONNAIRE
   Part E) — verbatim system name, version if given, "not given" if not.
2. The tally lives in `EVIDENCE_TRACKER.md` §6 (ERP-vendor tally): one
   row per vendor — prospects naming it, of which qualified (24–30, no
   disqualifier), of which naming ERP posting as a pilot requirement.
3. The tally is read **after the 10 discovery interviews** (or after the
   first batch of 10 / 3 if the founder calls the read early) — not after
   one interview, and not from a single anecdote.
4. The founder's FR-12 reply names the system **and the interview
   evidence for it**: `FR-12: first ERP is [system], because [interview
   evidence]`.

## 4. Candidate systems (mentioned in the register — NOT ranked, NOT shortlisted)

SAP, Oracle, Odoo, QuickBooks, Xero, Dynamics, or another system the
interviews name. Listing them here records the register's wording; it is
not a shortlist and not a preference order. A system not listed here that
prospects name is a valid candidate under C1.

## 5. What choosing late costs, honestly

- The pilot runs on mock ERP. A prospect for whom real ERP posting is a
  precondition is not a first-pilot prospect (objection O-3) — that is a
  real cost of deferral, and it is cheaper than building the wrong
  adapter (L–XL effort, unrecoverable).
- The choice, once made, needs its own scoping (E-04) and founder
  approval before any adapter is built. Deferral does not authorize
  building later without that approval.

## Related documents

- `docs/project/FOUNDER_DECISION_REGISTER.md` FR-12; decision package §5.3
- `docs/commercial/EVIDENCE_TRACKER.md` (§6 tally),
  `FR13_DISCOVERY_KIT_INDEX.md` (the interviews that produce the tally),
  `E04_ADAPTER_IMPLEMENTATION_SCOPE.md` (what happens after the choice)
- `docs/commercial/BUYER_HYPOTHESES.md` H-12 (ERP integration is a want,
  not a precondition, for the first customers — to be tested, not asserted)
