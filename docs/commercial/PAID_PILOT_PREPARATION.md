# PayableFix — Paid-Pilot Preparation

**Scope:** everything that must be ready before the first paid pilot is
proposed, agreed, and run. **Status:** 2026-11-22.
**Relationship to existing documents:** the pilot *scope* (scope template,
minimal first-paid-pilot proposal, required vs deferrable, what the pilot is
not, ending the pilot) is `docs/commercial/PAID_PILOT_SCOPE.md`
(`docs/commercial-readiness` branch). The *criteria* a paid pilot must answer
are `docs/validation/PAID_PILOT_CRITERIA.md` (eight questions,
`docs/validation-kit` branch). Customer onboarding steps are
`docs/commercial/ONBOARDING_CHECKLIST.md`. This document is the
**preparation companion**: proposal structure, success metrics, acceptance
criteria, duration options, checklists, trial-to-paid framework, contractual
questions, exit criteria, security prerequisites, and operational
responsibilities. It does not repeat the scope template — it tells the founder
how to prepare, agree, and run the pilot the scope describes.

## 0. Preconditions — no pilot is proposed until these are true

| # | Precondition | Gate | State today |
|---|---|---|---|
| 1 | Hosted backup + restore authorised, executed, drilled (RPO 24h / RTO 48h are provisional targets, not guarantees) | G-3 | **Not met** — no hosted backup exists |
| 2 | Hosted session expiry verified in a real browser | G-4 | **Not met** — unverified |
| 3 | Hosted financial-action hold lifted explicitly by the founder | G-5 | **Not met** — hold still in force |
| 4 | Currency policy specified by the founder | C-1 | **Not met** |
| 5 | Credit-note workflow specified by the founder | C-2 | **Not met** |
| 6 | Price set by the founder | C-3 | **Not met** — no price exists |
| 7 | Pilot terms agreed (DPA / privacy / retention / deletion) | C-4 | **Not met** — all are drafts |
| 8 | First target ERP chosen from interview evidence | C-6 | **Not met** — no vendor assumed |
| 9 | At least one qualified prospect (scorecard 24–30, no disqualifier) with a
      named buyer and a named budget signal | Evidence | **Not met** — no interviews exist; tracker is empty |

A pilot proposed before these are met is a promise the product cannot keep.
Do not propose one.

## 1. Proposal (structure — fill in per prospect)

1. **The problem, in their words** (quotes from the interview notes — not our
   value proposition).
2. **What the pilot will do** (scope — from `PAID_PILOT_SCOPE.md` Part 1).
3. **What it will not do** (`PAID_PILOT_SCOPE.md` Part 4 — including: no real
   ERP integration unless agreed, no payment execution, no auto-approval).
4. **Users and data** (who, how many invoices, which period — synthetic first
   if the gates require it, real only when the preconditions are met).
5. **Success metrics and acceptance criteria** (§2 below — agreed before the
   pilot starts, in writing).
6. **Duration** (§3 below).
7. **Fee** (founder-set, per `PRICING_MODELS_COMPARED.md` — fixed pilot fee;
   no binding offer is made in this document).
8. **Security prerequisites** (§7 below — what is already true, what is agreed
   as part of the pilot).
9. **Exit criteria** (§6 below — including data return/deletion).
10. **Operational responsibilities** (§8 below — who does what, weekly).

## 2. Success metrics and acceptance criteria

Agreed **before** the pilot starts, in writing, in the prospect's words
wherever possible. Measured during the pilot — never estimated afterwards.

| # | Measure | How it is measured | Accept threshold (fill in per pilot) |
|---|---|---|---|
| M-1 | Exception handling time | Time from exception raised to decision, per exception, from the audit trail (timestamps) — not from memory | From ___ min to ___ min average |
| M-2 | Exceptions caught that the old process missed | Count of duplicates / overbilling cases the product flagged that the prospect confirms their old process would have missed | At least ___ |
| M-3 | Audit completeness | Share of decisions with actor + reason + hash-chained audit event | 100% (verifiable via `verify-audit-chain.py`) |
| M-4 | False flags | Share of flagged exceptions the prospect judges not to be real exceptions | Below ___% (agreed — a high false-flag rate is a finding, not a tuning exercise on the pilot's data) |
| M-5 | User adoption | Share of the pilot's exceptions decided in the product (vs worked around outside it) | At least ___% |
| M-6 | Month-end effect | Change in month-end close time / delay attributable to exceptions (their measure) | ___ (their words) |

**Acceptance rule:** the pilot is accepted if the agreed measures meet the
agreed thresholds. A pilot that "felt good" but measured nothing is not
accepted. A pilot that misses its measures is a finding — record it, do not
redefine the measures afterwards.

## 3. Duration options (founder + prospect agree one)

| Option | Length | Suits | Risk |
|---|---|---|---|
| Short | 4 weeks | A prospect with a clear, narrow scope and a fast decision path | Too short to see month-end — the pain point (H-3) may not appear |
| Standard (recommended) | 6–8 weeks | Most first pilots — covers at least one month-end | Needs the prospect's sustained attention for two months |
| Extended | 12 weeks | A prospect with a monthly cycle that needs two month-ends to judge | Attention fades; scope creeps; the pilot becomes the product |

Duration is agreed before the pilot starts and is not extended silently — an
extension is a new agreement, with the same acceptance criteria (or new ones,
agreed in writing).

## 4. Founder checklist (before proposing the pilot)

- [ ] All §0 preconditions met (or the specific unmet one explicitly accepted
      by the founder, recorded, and disclosed to the prospect — never hidden).
- [ ] Prospect qualified (scorecard 24–30, no disqualifier, evidence in
      `EVIDENCE_TRACKER.md`).
- [ ] Proposal drafted per §1, using the prospect's own words for the problem.
- [ ] Fee set by the founder (gate C-3) — never invented on the call.
- [ ] Success metrics + acceptance criteria drafted (§2) for the prospect to
      agree — not imposed.
- [ ] Security prerequisites reviewed (§7) — what is true, what is agreed.
- [ ] Exit criteria drafted (§6) — including data return/deletion.
- [ ] Demo prepared and rehearsed (`docs/demo/SALES_PACKAGE.md`) — on
      synthetic data, or on the prospect's agreed pilot data only.
- [ ] No outreach, no invented evidence: the proposal cites only real
      interviews, real scores, and real product behaviour.

## 5. Onboarding checklist (once the pilot is agreed)

Use `docs/commercial/ONBOARDING_CHECKLIST.md` (Parts A–F: preconditions,
tenant/user setup, data loading, training/go-live, weekly during the pilot,
pilot close) as the runbook. The preparation additions are:

- [ ] Tenant created and isolated (RLS verified; the two pilot-user demo
      tenant is **not** reused for a customer — a customer gets their own
      tenant).
- [ ] Users created with correct roles and limits (approver limit agreed per
      pilot — the demo's PKR 500,000 is the demo's limit, not a customer's).
- [ ] Reference data loaded (POs, GRNs, contract prices) and verified complete
      enough to match against — incomplete reference data is recorded as a
      pilot risk, not hidden.
- [ ] Training delivered (clerk + approver, separately — they use different
      parts of the product).
- [ ] Weekly check-in scheduled (same time each week; the pilot's measures
      reviewed, not just "how is it going").

## 6. Trial-to-paid framework and exit criteria

**Trial-to-paid:** if the pilot meets its acceptance criteria, the prospect
converts to the agreed recurring model (recommended: per-organisation flat
fee — see `PRICING_MODELS_COMPARED.md`) on the terms agreed before the pilot.
The conversion terms (fee, term, what is included) are written into the pilot
agreement — they are not negotiated for the first time at the end of the pilot.

**Exit criteria (agreed before the pilot starts):**

| Outcome | What happens |
|---|---|
| Pilot accepted (measures met) | Convert to the agreed recurring model; data stays; onboarding continues. |
| Pilot not accepted (measures missed) | The prospect may walk away with no further fee. The founder and prospect agree in writing what was learned — the miss is a finding, not a dispute. |
| Pilot stopped early (by either side) | Either side may stop with written notice (period agreed in advance, e.g. one week). Fees already paid are not refunded unless the pilot agreement says so — the refund position is agreed before the pilot, not at the exit. |
| Data at exit (any outcome) | The customer's data is returned (export — CSV, 10,000-row cap noted) and/or deleted per the agreed retention/deletion terms. Audit events are preserved unless a separately authorised deletion is agreed (see `docs/compliance/RETENTION_POLICY_PROPOSAL.md`). The exit is recorded; the customer is told what was deleted, when, and what was kept (and why). |

## 7. Security prerequisites (per pilot — what is true vs agreed)

| Prerequisite | State today | For the pilot |
|---|---|---|
| DPA / privacy / retention / deletion terms | All drafts, none approved | Must be agreed before real data (gate C-4) |
| Subprocessor DPAs (Netlify / Render / Supabase) | None in place | Position stated honestly in the pilot agreement; DPAs obtained or explicitly accepted on advice |
| Hosted session-expiry verification | Unverified (gate G-4) | Verified before real data |
| Tenant isolation | Implemented + tested (RLS, FORCE RLS, app role) | Verified for the new tenant before data loads |
| Audit-chain verification | Weekly, PASS (81 events, 2026-11-18) | Run for the pilot tenant; verified at pilot close |
| Incident-notification terms | Undecided for real data | Agreed in the pilot agreement (timing, content, contact) |
| MFA / SSO / JWT revocation | None | Stated as gaps; the prospect accepts them explicitly or the pilot does not proceed on real data |
| Backup / restore | None hosted (gate G-3) | Authorised, executed, drilled before real data |

## 8. Operational responsibilities (during the pilot)

| Responsibility | Owner |
|---|---|
| Tenant + user setup, reference-data loading | Founder (agent prepares; founder executes/authorises) |
| Weekly check-in with the prospect (measures reviewed) | Founder |
| Health checks + monitoring (6-hourly probe + weekly manual checks) | Founder (see `docs/operations/HEALTH_CHECK_RUNBOOK.md`); note the probe's limits — missed/late slots happen |
| Incident response (if any) | Founder-led; see `docs/operations/INCIDENT_RUNBOOK.md` and `docs/compliance/INCIDENT_RESPONSE_PLAN.md` |
| Audit-chain verification (weekly) | Founder-run, read-only |
| Data handling (no data leaves the system; no LLM provider; mock ERP unless a real one is agreed) | Founder + agent (agent read-only) |
| Pilot close (measures judged against the agreed criteria; exit executed) | Founder, with the prospect |

## 9. Contractual questions (to resolve with the prospect + professional advice before signing)

- Who is the contracting entity on each side (names, addresses)?
- What is the pilot fee, when is it payable, and is any part refundable?
- What is the pilot term, and how is it extended (if at all)?
- What are the success measures and the acceptance rule (§2)?
- What happens to the customer's data at exit (§6)?
- What are the incident-notification terms (timing, content, contact)?
- What is the liability position (cap, exclusions) — founder + professional advice; no figure is proposed here.
- What is the governing law / jurisdiction — founder + professional advice.
- What is excluded (payment execution, auto-approval, real ERP integration
  unless agreed, OCR accuracy guarantees, uptime SLA — none can be promised
  on free tiers)?

## Related documents

- `docs/commercial/PAID_PILOT_SCOPE.md` (scope),
  `ONBOARDING_CHECKLIST.md` (onboarding runbook),
  `PRICING_DISCOVERY.md` (pricing phases)
  (`docs/commercial-readiness` branch).
- `docs/validation/PAID_PILOT_CRITERIA.md` (eight questions,
  `docs/validation-kit` branch).
- `PRICING_MODELS_COMPARED.md`, `BUYING_PROCESS_AND_OBJECTIONS.md`,
  `QUALIFICATION_SCORECARD.md` (this folder).
- `docs/compliance/SECURITY_QUESTIONNAIRE_RESPONSES.md`,
  `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT).
- `docs/demo/SALES_PACKAGE.md` (demo preparation).
