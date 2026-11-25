# PayableFix — Commercial Inventory and Gaps

> **DRAFT — for founder review only. $0 preparation. Limitations disclosed throughout. Not a binding offer, not a price list, not customer evidence. No prospect has been contacted; no commitment exists.**
>
> Prepared 2026-11-25 on branch `work/commercial-zero-cost`, from `main` @ `097a755`. Evidence status at writing: 0 interviews, 0 contacts, 0 commitments, 0 paying customers.

## 1. What already existed on main (inventory)

### `docs/commercial/` — 29 files

| File | One-line summary |
|---|---|
| `BUYER_HYPOTHESES.md` | Hypotheses about who buys and why (untested). |
| `BUYING_PROCESS_AND_OBJECTIONS.md` | Expected buying process, trial acceptance criteria, objection catalogue (O-1–O-8). |
| `COMPETITIVE_POSITIONING.md` | Positioning vs AP-automation incumbents and ERP modules. |
| `CURRENT_WORKFLOW_QUESTIONNAIRE.md` | Questions to map a prospect's current invoice workflow. |
| `DEMO_NARRATIVE.md` | Story arc of the 20-minute demo; synthetic demo numbers as of 2026-11-18 (24 invoices, 9 exceptions, 21 vendors). |
| `DISCOVERY_INTERVIEW_GUIDE.md` | Commercial-call runbook for founder-led discovery interviews. |
| `E02_CUSTOMER_ACQUISITION_AND_PAID_PILOT_SIGNING.md` | E-02 process: acquisition through to paid-pilot signing. |
| `E04_ADAPTER_IMPLEMENTATION_SCOPE.md` | Scope only (not built) for a real ERP adapter. |
| `EVIDENCE_TRACKER.md` | Where validation evidence is recorded. |
| `FEEDBACK_TEMPLATE.md` | Feedback capture form for interviews/demos. |
| `FIRST_CUSTOMER_AND_RECOVERY_OPTIONS.md` | First-customer options and recovery options (post-hotfix §8). |
| `FR10_PILOT_TERMS_REVIEW_PACKAGE.md` | FR-10 pilot-terms review package for qualified legal review. |
| `FR11_PRICING_APPROVAL_PACK.md` | FR-11 approval pack + provisional PKR recommendation: 4-week pilot PKR 150,000; conversion PKR 50,000/mo (both PROVISIONAL, founder confirmation required). |
| `FR12_ERP_SELECTION_DEFERRAL.md` | First target ERP deferred; selection criteria recorded. |
| `FR13_DISCOVERY_KIT_INDEX.md` | FR-13 discovery-kit delivery index (founder-led). |
| `FR27_REAL_DATA_ONBOARDING_LADDER.md` | FR-27 real-data onboarding ladder, approval pack + procedures, incl. consent wording. |
| `INTERVIEW_NOTES_TEMPLATE.md` | Template for recording interview notes. |
| `OBJECTION_HANDLING_GUIDE.md` | How to handle objections in discovery and demo. |
| `ONBOARDING_CHECKLIST.md` | Customer onboarding readiness checklist. |
| `PAID_PILOT_PREPARATION.md` | Preparation steps before a paid pilot starts. |
| `PAID_PILOT_SCOPE.md` | Paid-pilot scope template + minimal 4-week pilot proposal. |
| `PRICING_DISCOVERY.md` | Pricing discovery process, phases 1–5 (cost of problem first; fee only after phases 1–4). |
| `PRICING_MODELS_COMPARED.md` | Model comparison; recommends fixed-fee paid pilot then flat per-organisation subscription; rejects per-exception pricing. |
| `PROCUREMENT_SECURITY_QUESTIONNAIRE.md` | Procurement/security questionnaire for buyers. |
| `PROSPECT_QUALIFICATION_CHECKLIST.md` | Checklist to qualify a prospect against the ICP. |
| `QUALIFICATION_SCORECARD.md` | Scorecard for recording qualification per prospect. |
| `RECRUITMENT_CRITERIA.md` | Criteria for recruiting discovery-interview participants. |
| `ROI_TEMPLATE.md` | ROI calculation formulas + clearly labelled illustrative example. |
| `VALIDATION_RECONCILIATION.md` | Reconciliation of validation evidence against claims. |
| `VALUE_PROPOSITION.md` | Value proposition: checks invoice vs PO/GRN/contract, explains, routes to a human. |

### `docs/validation/` — 7 files

| File | One-line summary |
|---|---|
| `CUSTOMER_INTERVIEW_GUIDE.md` | Discovery interview questions that test the ICP hypotheses. |
| `DEMO_SCRIPT.md` | Minute-by-minute screen-share demo script (synthetic data). |
| `IDEAL_CUSTOMER_PROFILE.md` | ICP hypotheses: 20–200 employees, PO-based buying, 50–500 invoices/mo, Pakistan first, finance team 2–10, separate approver required. |
| `OUTREACH_MESSAGES.md` | Short honest outreach drafts (research ask: 20 minutes; founder sends; nothing sent). |
| `PAID_PILOT_CRITERIA.md` | Eight questions a paid pilot must answer. |
| `USABILITY_TEST_PLAN.md` | Usability test plan for the demo/pilot. |
| `VALIDATION_SCORECARD.md` | Scorecard recording validation evidence per hypothesis. |

### `docs/project/FINAL_DECISION_PACKAGE.md` — FR-10 / FR-11 / FR-13 / FR-27 packages

Decision package covering pilot terms (FR-10), pricing approval (FR-11), discovery kit (FR-13) and the real-data onboarding ladder (FR-27). Copy at `~/workspace/release-exec-logs/decision-package/FINAL_DECISION_PACKAGE.md`.

## 2. Gaps identified against the brief

| Required piece | Status before this work | What this branch adds |
|---|---|---|
| Qualified prospect list | Criteria existed (`RECRUITMENT_CRITERIA.md`, `PROSPECT_QUALIFICATION_CHECKLIST.md`, `QUALIFICATION_SCORECARD.md`, ICP) but **no named prospects** | `PROSPECT_CRITERIA_AND_LIST.md` — criteria restated + 20 researched prospects |
| Personalized outreach drafts | Generic research-ask drafts existed (`OUTREACH_MESSAGES.md`); **no segment-personalized first-touch drafts, no limitations disclosure in the message** | `OUTREACH_DRAFTS_SEGMENTED.md` — per-segment email + LinkedIn drafts with disclosure block |
| Synthetic-data demo | Script + narrative existed (`DEMO_SCRIPT.md`, `DEMO_NARRATIVE.md`); **no packaged demo pack tying script to the seeded synthetic fixture set, limitations, and a runbook** | `SYNTHETIC_DEMO_PACK.md` — demo pack reusing the existing synthetic figures |
| Sales presentation | **None** | `SALES_PRESENTATION.md` — concise Markdown slide deck |
| Conditional paid-pilot agreement | Terms review package (FR-10) and scope template existed; **no draft agreement text** | `PAID_PILOT_AGREEMENT_DRAFT.md` — plain-language draft, conditional, marked for legal review |
| Organic acquisition strategy | Acquisition process existed (E-02); **no $0 channel strategy with cadence and metrics** | `ORGANIC_ACQUISITION_STRATEGY.md` |
| Pricing / pilot proposal sheet | FR-11 pack + models comparison existed; **no single-page proposal sheet a founder can hand to a prospect after confirming the fee** | `PRICING_AND_PILOT_PROPOSAL_SHEET.md` — all figures PROVISIONAL |

## 3. What is still NOT done (needs founder or paid/legal input)

- **No prospect contacted.** The list is research only; every first touch needs the founder's per-person approval (per `OUTREACH_MESSAGES.md` rules).
- **No legal review.** The pilot agreement draft is not legal advice and must pass qualified legal review before use (FR-10).
- **No price confirmed.** Every figure is PROVISIONAL. Note: the brief's "PKR 10,000/mo pilot hypothesis" does **not** match the FR-11 pack, which recommends a PKR 150,000 4-week pilot and PKR 50,000/mo conversion (both provisional). The proposal sheet follows FR-11 and flags the discrepancy for the founder to resolve — do not quote either figure until he confirms.
- **No hosted recovery drill.** FR-01 is OPEN; real-data readiness is effectively 0% until a hosted backup/restore drill passes. The demo and pilot materials disclose this.
- **No PDF build of the deck.** Markdown deck only (no $0 PDF tooling verified in this run); a PDF can be produced from the Markdown when the founder wants it.
