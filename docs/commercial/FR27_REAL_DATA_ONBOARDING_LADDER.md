# PayableFix — FR-27 Real-Data Onboarding Ladder: Approval Pack + Procedures

**Scope:** FR-27 (E-08). Approval pack for the real-data onboarding ladder
and the procedures that execute it. **Procedures only — no customer data.**
**Status:** DRAFT for founder approval. DO NOT EXECUTE. Execution waits for
the ladder (§1) to be walked in order, a signed pilot customer, and that
customer's written consent.
**Date:** 2026-11-25. **Base:** `main` @ `9be0752`.
**Evidence status:** 0 interviews, 0 contacts, 0 commitments, 0 paying
customers, 0 real invoices validated. Nothing in this pack reports a
measurement — it defines how one will be made.

## 1. The ladder (nine rungs, in order — no rung skippable without a recorded exception the founder names)

| Rung | Requirement | Status at pack date |
|---|---|---|
| 1 | OPEN-1 ruled | DONE |
| 2 | Release approved (FR-02, FR-03) and merged | DONE — release accepted 2026-11-24, `main` `f6487d4`; this branch's base `9be0752` carries it |
| 3 | Deployment + hosted verification (Render first, then Netlify; production smoke checks pass) | Deploy live per release ledger (`/health` schema_version `20261123120002…`); founder to confirm the rung complete at approval time — do not treat "deploy live" as "hosted verification passed" |
| 4 | Recovery gate met (FR-01 + FR-04 — binary) | **NOT MET.** No hosted backup exists; no hosted restore has ever been performed. Until met, effective real-data readiness is 0 |
| 5 | Hosted session-expiry verified (FR-19) | **NOT DONE** (founder-browser check, script prepared) |
| 6 | Currency policy + credit-note workflow specified (FR-06, FR-07, FR-08) | **NOT DECIDED** |
| 7 | Pilot terms agreed (FR-10) and price set (FR-11) | **NOT DECIDED** — prepared by this stream (`FR10_PILOT_TERMS_REVIEW_PACKAGE.md`, `FR11_PRICING_APPROVAL_PACK.md`) |
| 8 | First ERP chosen (FR-12) | **NOT DECIDED** — deferred until interview evidence (`FR12_ERP_SELECTION_DEFERRAL.md`); mock ERP unless a real one is agreed |
| 9 | Hosted hold lifted (FR-05) | **NOT LIFTED — financial-action hold ACTIVE.** Lift is the last rung, by the founder's explicit statement only, after the ladder is met and verified |

**Pilot shape once the ladder is walked:** one company, one approver, up
to two clerks, four weeks (standard 6–8 weeks if the prospect's month-end
must be covered — `PAID_PILOT_PREPARATION.md` §3), mock ERP unless a real
one is agreed, no payment execution, no auto-approval. First real invoice
goes into a **fresh pilot tenant — never the two pilot-user demo tenant** —
with RLS verified for the new tenant **before** any data loads.

## 2. What this pack approves (founder decision)

(a) The ladder as stated (§1). (b) A first spot-check set of the pilot's
first **20 real invoices**, labelled by the customer's approver, with no
invoice text leaving the system (see §4–§5). (c) The validation protocol
`docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md` as the measurement
method (§6 of this pack states how recall and false auto-approval are
computed against the acceptance criteria — it does not change the
protocol's gates).

**Reply format:** `FR-27: (a) approve the ladder as stated; first
spot-check set 20 invoices` (or the founder's amendments, naming the
rung and the change).

## 3. Consent procedure (what the customer agrees to, in writing, before step 1)

Use the following text as the consent record. The founder obtains it;
nobody else contacts the customer. Fill the bracketed fields per pilot;
do not sign on the customer's behalf.

> **Real-data validation consent — PayableFix pilot [customer legal name]**
>
> 1. **What is processed.** The pilot's first 20 real invoices, in
>    arrival order, through the normal pipeline (extraction →
>    deterministic match → exception review → human approval) in the
>    pilot tenant. An invoice the customer marks sensitive is excluded
>    and replaced by the next arrival; only the exclusion count is
>    recorded, never the reason.
> 2. **What leaves the customer's system.** Nothing but aggregate counts
>    and reason codes (§6 report). No invoice text, vendor name, amount,
>    PO number, document image, or per-invoice detail leaves the pilot
>    tenant. Extraction runs inside the pilot tenant.
> 3. **Labelling.** The customer's approver labels each invoice's correct
>    outcome (true vendor, PO, quantities, prices, totals, true exception
>    list or "clean") — the approver is the ground truth, not the system.
>    Labels live in the pilot tenant only, one row per invoice (invoice
>    id, label, labeller, timestamp). Labels are never exported.
> 4. **Withdrawal.** The customer may withdraw any invoice from the set
>    at any time before the report is written; withdrawn invoices are
>    deleted from the labelled set and their counts removed.
> 5. **Scan limitation (stated honestly, before consent).** The hosted
>    product reads text-layer PDFs only; hosted OCR is disabled.
>    Scanned invoices need manual entry. Measured overbilling recall on
>    scanned-style documents is well below the 0.95 gate (Tesseract 0.75,
>    RapidOCR 0.5833 on the realistic scan set, against the 0.95 gate) —
>    the 1.0 figure sometimes quoted is the text-layer synthetic figure.
>    The pilot's invoices must therefore be text PDFs, or scanned
>    invoices must be entered manually; the customer is told which
>    before they consent.
> 6. **After the pilot.** The labelled set is retained per the agreed
>    retention policy (FR-10) or deleted at the customer's request — the
>    customer's call, recorded in writing (§7).
> 7. **Stop rules.** The customer is told the stop rules before the first
>    invoice: any false auto-approval stops real-data processing
>    immediately; overbilling recall below 0.95 means no expansion beyond
>    the 20 (§6).
>
> Signed: __________________ (customer approver, name + date) /
> __________________ (founder, name + date). One copy each; the
> founder's copy is filed with the pilot agreement.

**Consent is invalid if:** it is verbal only; it covers a different set
size or a different "what leaves" rule; or the scan limitation (§3.5)
was not stated. If any of these applies, stop and re-obtain consent.

## 4. Access procedure (who can touch real data, and how)

1. **Tenant first.** Create a fresh pilot tenant. Verify RLS for the new
   tenant **before** any data loads (the new tenant's users see only
   their own tenant's data; verify by signing in as a pilot user and
   confirming only that tenant's data is visible).
2. **People.** Only three roles exist for the pilot: the customer's
   approver (labels, approves), up to two clerks (upload, review), and
   the founder (admin). No agent, contractor, or other person is given
   pilot-tenant access. No new Admin membership is created before the
   admin-scope decision (FR-38) — the founder is the admin.
3. **Credentials.** Each person uses their own account. No shared
   passwords, no credential sharing in chat or email. The founder's
   GitHub 2FA deadline (2026-12-08, FR-20) is a precondition for
   founder-side hosted access.
4. **No customer data leaves the tenant.** No invoice, label, or document
   is copied to a local machine, a spreadsheet, a ticket, or a chat —
   for any reason, including debugging. Debugging uses counts and reason
   codes only; if a defect needs an invoice to reproduce, it is
   reproduced on synthetic data.
5. **Access ends with the pilot.** At pilot close, pilot-tenant accounts
   are removed or disabled per the pilot agreement, and access removal is
   recorded (§7).

## 5. Anonymization procedure (what "no invoice text leaves the system" means in practice)

Anonymization here is **containment, not redaction**: nothing leaves the
pilot tenant, so nothing needs to be scrubbed for export — because there
is no export. The procedure is:

1. Extraction runs inside the pilot tenant (same pipeline, same tenant).
2. Labels are written in the pilot tenant only (§3.3).
3. The only report that leaves the tenant contains counts and reason
   codes (§6) — no text, names, amounts, PO numbers, images, or
   per-invoice detail.
4. Any invoice the customer marks sensitive is excluded from the set and
   replaced by the next arrival in order. Record the exclusion count
   only — never the reason, the vendor, or any content.
5. Screenshots, logs, and support messages about the pilot contain no
   invoice content. If a log line would carry invoice text, it is not
   collected (see `CUSTOMER_DATA_HANDLING_POLICY.md`: do not log
   document text, tokens, or personal data).
6. **What this procedure does not do:** it does not anonymize invoices
   for sharing, training, or publication. There is no anonymized copy,
   no shared sample, and no training use — the DPA starter forbids
   secondary use, and no such use is authorized.

## 6. Accuracy measurement — how recall and false auto-approval are computed

Measured per `docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md` §3, on
the 20-invoice labelled set. Same gates as the synthetic eval; **do not
invent new gates for the first run. Do not re-tune on this set** — a
spent set is never re-used for tuning; any tuning afterwards uses a
fresh set.

| Metric | Definition (count it this way) | Gate |
|---|---|---|
| Overbilling recall | (truly-overbilled invoices the system flagged with *any* exception) ÷ (all truly-overbilled invoices in the 20) | ≥ 0.95 |
| False auto-approval rate | Count of invoices the system cleared (`matched`) that were in fact wrong. Reported as a count; the gate is on the count | **0.0 — any value above 0 stops the pilot (§6 stop rules)** |
| Per-reason recall | Per reason code: (invoices truly having that reason that the system flagged with it) ÷ (invoices truly having it). Reported per reason | No gate on first run |
| Clean-wrongly-flagged | (truly-clean invoices the system flagged) ÷ (all truly-clean invoices) — review burden, not safety (synthetic: 0.3462) | Reported, no gate |

**Counting worksheet (one row per invoice, in the pilot tenant only):**

| # | Invoice id | System verdict (clear / exception + reason codes) | Approver label (clean / exception + reason codes) | Agree? | Overbilled? (label) | Flagged? (system) | Cleared-but-wrong? |
|---|---|---|---|---|---|---|---|
| 1–20 | … | … | … | Y/N | Y/N | Y/N | Y/N |

**Worked counting rules (no real numbers — this is arithmetic, not evidence):**
- Overbilling recall: if 10 of the 20 are truly overbilled and the system
  flagged 9 of them, recall = 9 ÷ 10 = 0.90 → **below the 0.95 gate:
  do not expand beyond the 20** (protocol §5).
- False auto-approval: if even 1 of the 20 was cleared by the system and
  labelled wrong by the approver, the count is 1 → **STOP real-data
  processing immediately** (protocol §5). The cleared-but-wrong invoice
  is handled as a genuine-correction case outside the system with a
  recorded reason until the N-01 workflow exists.
- **Denominator honesty:** if the set has zero truly-overbilled invoices,
  overbilling recall is *undefined*, not 1.0 — report "n=0, gate not
  testable" and do not claim the gate passed. Same for any per-reason
  cell with a zero denominator.
- **Reporting:** the report leaving the tenant contains ONLY the four
  metrics, the per-reason recall table, the extraction-method split
  (text-layer vs OCR engine per invoice), the sensitive-exclusion count,
  and the labelling-disagreement count + how resolved (approver's label
  is final). Synthetic numbers stay labelled synthetic; real numbers are
  reported separately with set size (n=20) and the pilot's industry
  stated — never blended into a single headline.
- **Weekly re-measurement (only if the gates pass):** the next
  20-invoice window, same metrics, same reporting rule, for the pilot's
  duration.

## 7. Secure deletion procedure (validation set + pilot close)

1. **Trigger:** pilot end, customer request, consent withdrawal for an
   invoice, or the agreed retention expiry — whichever comes first.
   Deletion follows `docs/compliance/DATA_DELETION_PROCEDURE_PROPOSAL.md`
   (5 steps) with founder authorisation naming the scope; routine
   deletion does **not** delete audit events (retention decision FR-10
   governs; until decided, audit events are preserved and the deletion
   record notes that audit attribution was retained).
2. **Scope identification:** invoices, labels, invoice files (Storage),
   exceptions, decisions, approvals in the pilot tenant — identified by
   tenant + invoice id. Audit events are listed separately and excluded
   unless separately authorized on professional advice.
3. **Delete:** founder-executed or founder-supervised row deletion with
   the scope named. No deletion is performed by an agent.
4. **Verify:** re-run `scripts/verify-audit-chain.py` — the chain must
   still verify (a deletion that breaks the chain means audit rows were
   touched; stop and tell the founder). Confirm the tenant's rows are
   gone by count (counts only, no content). Record the deletion: date,
   scope, authorizer, verification result.
5. **Backups:** once backups exist, a deletion must also reach backup
   copies or the backups must age out within the retention window — this
   cannot be executed until backups exist (rung 4). Record the position
   honestly in the deletion record until then.
6. **Withdrawn invoices:** deleted from the labelled set immediately on
   withdrawal, counts removed from the report (§3.4).

## 8. Consistency with the validation protocol

- This pack and `docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md`
  agree: 20-invoice first set, arrival order, approver as ground truth,
  no invoice text leaving the system, same gates, same stop rules, no
  re-tuning on the set, counts-and-reason-codes-only reporting.
- **Carriage note:** the protocol was carried onto the canonical tree
  with the release (it is on `main` @ `9be0752` under `docs/evaluation/`);
  the earlier carriage gap (protocol existing only on `work/fr40-gaps`)
  is closed — verified by the file's presence on this branch's base.
  If the protocol file is absent from any future base, this pack is not
  executable until it is restored.
- If the protocol and this pack ever disagree, the protocol governs
  measurement and this pack governs approval/procedure; record the
  disagreement and get a founder ruling — do not silently pick one.

## Related documents

- `docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md` (measurement method)
- `docs/commercial/ONBOARDING_CHECKLIST.md` (Parts A–F, run at pilot start),
  `docs/compliance/CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md`
- `docs/compliance/CUSTOMER_DATA_HANDLING_POLICY.md`,
  `DATA_DELETION_PROCEDURE_PROPOSAL.md`, `RETENTION_POLICY_PROPOSAL.md`
- `docs/project/FOUNDER_DECISION_REGISTER.md` FR-27; decision package §4.3
- `docs/commercial/FR10_PILOT_TERMS_REVIEW_PACKAGE.md` (rung 7, terms),
  `FR11_PRICING_APPROVAL_PACK.md` (rung 7, price),
  `FR12_ERP_SELECTION_DEFERRAL.md` (rung 8)
