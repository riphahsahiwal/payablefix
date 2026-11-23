# PayableFix — First-Customer Compliance Addendum (§20 Coverage Map)

**Scope:** maps every §20 requirement (security, legal and privacy
preparation for the first customer) to the document that covers it, states
its status honestly, and lists the genuine gaps. **Status:** 2026-11-23
(reconciled Phase 13 — §21 below).
**DRAFT — pending founder + professional review. Do not send this addendum
to a customer as agreed terms until reviewed and approved.**
**Branch:** `work/24pct-customer-readiness` (Final 24% program, workstream
CUSTOMER, §20).

## Branch note — read this first (for the coordinator)

The P3 compliance kit (18 files) and commercial kit (9 files) live on
`work/27pct-p3-commercial` (and `rc/27pct-docs-candidate`). On the branch
this workstream was written from (`docs/master-completion-report` @
`9f695c8`) they were **not** present, so this workstream did **not**
re-create those 18 files here: re-creating them would have produced
duplicate files with the same names at integration. **On this branch
(`work/24pct-final-deliverables` @ `aea7a3f`, and this Phase 13 branch
from it) the P3 kit IS present** — it arrived via
`work/24pct-docs-integration` @ `9b80d9f`. The three files this workstream
**did** create under `docs/compliance/` are new filenames that extend the
kit:

- `DATA_SECURITY_SUMMARY.md` — one-page consolidated security summary (new
  synthesis; the detail stays in the P3 docs).
- `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` — per-pilot onboarding
  security steps (new; the general runbook is
  `docs/commercial/ONBOARDING_CHECKLIST.md`).
- `FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` — this file (the §20 coverage map
  and gap list).

If the integration merges this branch with `rc/27pct-docs-candidate`, the
P3 files and these three files coexist with no filename conflicts. (On the
`work/24pct-final-deliverables` base that integration already happened: the
P3 kit and these three files coexist in `docs/compliance/` — 21 files
total.) If the P3 kit is ever removed or superseded, this addendum's
"covered by" column must be re-checked — it points at files that do not
exist on this branch alone.

## §20 coverage map

| # | §20 requirement | Covered by (P3 unless noted) | Status |
|---|---|---|---|
| 1 | Access-control matrix | `ACCESS_CONTROL_MATRIX.md` | Covered — roles, matrix, never-change rules, verification |
| 2 | Tenant isolation summary | `TENANT_ISOLATION_MODEL.md` | Covered — model, layers, known-unverified items, failure mode |
| 3 | Authentication summary | `AUTHENTICATION_MODEL.md` | Covered — incl. four-way token distinction; limitations stated honestly |
| 4 | Audit logging summary | `AUDIT_LOGGING_POLICY.md` | Covered — what is audited, what is not, retention/deletion interaction |
| 5 | Retention proposals | `RETENTION_POLICY_PROPOSAL.md` | **DRAFT proposal** — each line is a founder decision, not a fact |
| 6 | Deletion proposals | `DATA_DELETION_PROCEDURE_PROPOSAL.md` | **DRAFT proposal** — founder authorisation mandatory; verification step included |
| 7 | Incident response plan | `INCIDENT_RESPONSE_PLAN.md` | Covered for synthetic demo; notification duties for real data **NOT decided** (founder + professional advice) |
| 8 | Data security summary | `DATA_SECURITY_SUMMARY.md` (**this workstream**) + `CUSTOMER_DATA_HANDLING_POLICY.md` (P3) + `DATA_FLOW_DIAGRAM.md` (P3) + `DATA_INVENTORY.md` (P3) | Covered by this workstream's new summary; detail in P3 docs |
| 9 | Infrastructure providers | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Covered — Netlify / Render / Supabase / GitHub inventory |
| 10 | Backup responsibilities + recovery limitations | `BACKUP_RESPONSIBILITIES.md` | Covered — states plainly: **hosted DR does NOT exist yet**; no backup, no restore ever performed hosted; RPO/RTO provisional targets only |
| 11 | Subprocessors list | `INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Covered as an inventory — **not** an agreement; **no DPA is in place with any provider** |
| 12 | Privacy policy DRAFT | `PRIVACY_POLICY_DRAFT.md` | **DRAFT requiring review** — 10 sections; not final |
| 13 | Terms-of-service considerations | `TERMS_OF_SERVICE_ISSUES.md` | Covered as an issues checklist for founder + professional review — **no final ToS drafted** (deliberate; order of work is stated in the doc) |
| 14 | Data-processing agreement starter | `DATA_PROCESSING_AGREEMENT_STARTER.md` | **DRAFT starter** — clause checklist for a lawyer; not a signed agreement |
| 15 | Security questionnaire (honest answers + "not yet") | `SECURITY_QUESTIONNAIRE_RESPONSES.md` | Covered — incl. an explicit "What we cannot answer yet" section |
| 16 | Customer onboarding security FAQ | `FIRST_CUSTOMER_SECURITY_FAQ.md` | Covered — short honest answers; plus `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` (**this workstream**) for the per-pilot steps |
| 17 | Data-flow / data-inventory detail (supporting) | `DATA_FLOW_DIAGRAM.md`, `DATA_INVENTORY.md`, `CUSTOMER_DATA_HANDLING_POLICY.md`, `SECURITY_DISCLOSURE_PROCESS.md` | Covered (supporting) |

**Result: all 16 §20 items are covered** — 13 by the P3 kit, 1 by this
workstream's new summary (item 8, with P3 detail behind it), 1 extended by
this workstream's onboarding checklist (item 16), and 1 mapped by this
addendum. No §20 item required a new duplicate file.

## Genuine gaps — the "not yet" list (do not hide these)

These are not missing documents. They are missing **facts, decisions, or
agreements** that no document can paper over:

| Gap | What is missing | Who decides / what unblocks it |
|---|---|---|
| Hosted backup + restore | No backup of hosted data; no restore ever performed hosted; Supabase Free has no automatic backups | Founder authorises (G-3); then execute + drill on a scratch target |
| Hosted session-expiry verification | Unverified in a real browser | Verify (G-4) |
| Financial-action hold | Hold still in force | Founder lifts explicitly (G-5) |
| Currency policy | Undecided (product refuses non-PKR today) | Founder (C-1) |
| Credit-note workflow | Not specified, not built | Founder (C-2) |
| Price | No price exists | Founder (C-3 / D-04), after pricing discovery |
| Pilot terms (DPA / privacy / retention / deletion) | All drafts, none approved | Founder + professional advice (C-4) |
| Subprocessor DPAs | None in place with Netlify, Render, Supabase, GitHub | Founder: obtain or explicitly accept on advice |
| Incident-notification terms for real data | Undecided (timing, content, contact) | Agreed in the pilot agreement |
| MFA / SSO / JWT revocation | None exists | Stated as gaps; prospect accepts explicitly or no real-data pilot |
| Certifications | No SOC 2, no ISO 27001, no pen test, no security audit | Founder decision on scope/timing/cost if a prospect requires one |
| First target ERP | No vendor assumed | Chosen from interview evidence (C-6) |
| Uptime SLA | None can be promised on free tiers | Do not promise one |
| Tenant-isolation "known unverified" items | Listed in `TENANT_ISOLATION_MODEL.md` ("What is known to be unverified") | Verify per new tenant before data loads |

## What must NOT be claimed

- **No SOC 2, no ISO 27001, no certification of any kind.**
- **No production disaster recovery.** Hosted DR does not exist.
- No "we back up daily", "your data is safe", or any other backup claim.
- No uptime SLA. No OCR accuracy guarantee. No DPA in place with any
  provider.
- All legal documents (privacy policy, DPA starter, retention/deletion
  proposals, ToS issues checklist) are **drafts requiring review**. None is
  final, none has been sent externally, and none should be presented to a
  prospect as an agreed term.

## Related documents

- `DATA_SECURITY_SUMMARY.md`, `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md`
  (this workstream).
- P3 compliance kit (18 files) on `work/27pct-p3-commercial` — see the
  coverage map above for the file per item.
- `docs/project/FIRST_PAYING_CUSTOMER_PLAN.md` Part II §B-8, §B-15 — security
  prerequisites and contractual issues in the pilot package.
- `docs/project/REMAINING_GATES.md` — gates G-3, G-4, G-5, C-1–C-4, C-6.

## §21 — Phase 13 reconciliation note (2026-11-23, Final 21% program)

Branch `work/21pct-p13-legal` (from `work/24pct-final-deliverables` @
`aea7a3f`). Every legal/privacy/ops document was reviewed against the
current deployed version (production `main` @ `23d622d` / Render @
`804e36f`) **and** the prepared release candidate
(`work/21pct-final-combined` @ `df333b8`), and against the Wave 1 reports
(P5 release procedure, P6 security, P7 ERP, P8 CI/coverage). Verdicts:
**accurate** (no change), **corrected** (a factual error was fixed in
place), or **draft-only** (the document is a draft/proposal/checklist, not
an approved policy — its draft marking is confirmed in the table). No
document claims a certification, a guaranteed recovery, or a production
feature that does not exist. Recovery limits (no hosted backup/restore;
RPO 24h / RTO 48h provisional targets, not guarantees), OCR limits (not
production-ready on scans; pilot stays on the text layer), and the ERP
limit (mock only; no real integration) are stated plainly in the documents
listed below.

### Per-document verdicts

| Document | Verdict | What changed (2026-11-23) |
|---|---|---|
| `PRIVACY_POLICY_DRAFT.md` | Draft-only, accurate | No change. Draft marking verified present. |
| `TERMS_OF_SERVICE_ISSUES.md` | Draft-only, corrected | OCR accuracy line corrected: the "1.0 recall" is the text-layer V1 set (200/200, no OCR in it); scan overbilling recall is 0.75 (Tesseract) / 0.5833 (RapidOCR) vs the 0.95 gate. Explicit DRAFT/checklist-only status line added. |
| `DATA_PROCESSING_AGREEMENT_STARTER.md` | Draft-only, corrected | §7 gaps refined: no *access-token* revocation list (sign-out revokes the refresh token; membership removal blocks a live token at once); HttpOnly/SSR migration is a future architectural decision (P6 §2). |
| `RETENTION_POLICY_PROPOSAL.md` | Draft-only, accurate | No change. Draft marking verified present. |
| `DATA_DELETION_PROCEDURE_PROPOSAL.md` | Draft-only, corrected | "What can be deleted today" stated explicitly: no account-deletion flow is specified (D-05); no API endpoint deletes users/memberships; Auth identities are removed by the founder in the Supabase dashboard; audit events are preserved unless a separately authorised deletion is agreed. Auth-dashboard step added to Step 4. |
| `ACCESS_CONTROL_MATRIX.md` | Corrected | **Largest fix.** The Admin column contradicted the API: admin CAN approve PKR invoices of any amount (limit-exempt), CAN reject any exception (F1 guards gate approve only), CAN upload / correct / rematch / read / download / export, and CAN change matching tolerances (admin-only endpoint). Approve/reject rows are now split. No admin membership exists in the hosted pilot, so none of this is exercised there. Open founder decision recorded: is admin-decides intended policy, or should the API be tightened to review-only? Viewer role (seed/local only, reads only) documented. |
| `TENANT_ISOLATION_MODEL.md` | Corrected | `/health` `schema_version`: production is the table-existence heuristic (`v1+v2-applied`); the candidate (B-04) reads the exact filename from `public.schema_migrations`. |
| `AUTHENTICATION_MODEL.md` | Corrected | JWT revocation refined (no access-token revocation list; refresh-token revocation on sign-out + membership-removal block exist — P6 §1 row 3). HttpOnly/SSR: future architectural migration (P6 §2); stub token lifetime 8 h → 1 h is on the P6 branch, pending integration. |
| `AUDIT_LOGGING_POLICY.md` | Corrected | Candidate (C-06) events added: `invoice_downloaded`, `invoices_exported`, `login_failed` (known accounts only), `invoice_posting_failed` (exact name — the old "no failed-posting event" line was true of production, not of the candidate). Reads refined: ordinary reads unaudited; downloads/exports audited in the candidate. Monitoring bogus-login probe writes no hosted audit event (P5). |
| `DATA_FLOW_DIAGRAM.md` | Corrected | F1 OCR: "~1.3 GB / recall 1.0" replaced with measured figures (scan overbilling recall 0.75 / 0.5833 vs 0.95 gate; 1.0 is text-layer V1; RapidOCR peak 783 MB and growing, ≥ 1 GB budget). F3: admin limit-exempt; reject ungated by total/currency/limit guards. F4: C-07 timeout config exists (5 s / 30 s) but the mock makes no network call; P7 divergent-replay reconcile + blank-key 400 noted (pending integration). F6: probe writes no audit event (P5). B-04 note on `/health`. |
| `DATA_INVENTORY.md` | Accurate | No change. Dated hosted counts (2026-11-22) verified consistent. |
| `DATA_SECURITY_SUMMARY.md` | Draft-only, corrected | "No vulnerability scan on record" corrected: CI runs pip-audit + secret scan (run 44939877740, all 5 jobs success); no *dynamic/application* scan on record. Audit row notes the C-06 candidate events. Access-control row notes admin limit-exempt. Fail-closed row notes reject is ungated. DRAFT marking added. |
| `SECURITY_QUESTIONNAIRE_RESPONSES.md` | Draft-only, corrected | Session-revocation answer refined (access tokens vs refresh token vs membership removal). Read-audit answer split (ordinary reads no; downloads/exports yes in the candidate). Monitoring miss counts replaced with the B-05 baseline (9/16 slots covered, 7 missed, median delay 62 min, worst gap 15h22m). Known gaps add the local-only S-01 credential literal. DRAFT marking added. |
| `FIRST_CUSTOMER_SECURITY_FAQ.md` | Draft-only, corrected | Fail-closed sentence tightened ("zero/negative totals cannot be *approved*"; reject ungated). DRAFT marking added. |
| `FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` | Draft-only, corrected | Branch note corrected (the P3 kit IS present on the deliverables base). This §21 note added. |
| `CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md` | Draft-only, corrected | Admin limit-exempt note added to the roles/limits step. DRAFT marking added. |
| `CUSTOMER_DATA_HANDLING_POLICY.md` | Accurate | No change. |
| `INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Accurate | No change. Credits figure (192.8/300, 2026-11-22 00:42 PKT) verified. |
| `BACKUP_RESPONSIBILITIES.md` | Accurate (+ forward note) | One parenthetical: an 8th migration exists on the P6 branch, pending integration. |
| `INCIDENT_RESPONSE_PLAN.md` | Corrected (marking) | Standing clarified: synthetic-demo procedure as stated; real-data notification duties are DRAFT, undecided. |
| `SECURITY_DISCLOSURE_PROCESS.md` | Draft-only, accurate | No change. Draft marking verified present. |
| `docs/operations/MONITORING.md` | Corrected | Netlify credits 223.7 → **192.8/300** (2026-11-22 00:42 PKT); deploy IDs in §2 item 11 corrected to the RC-3 known-good (`6b01eda00da4112d6b93b5c8` @ `23d622d`, `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`); "last 3 runs green (2026-11-18)" → post-merge CI run 44939877740, all 5 jobs success; B-04 note on `schema_version` (§2 item 2, §4); P5 probe-audit note (§2 item 5). |
| `docs/operations/OPERATIONS.md` | Corrected | Stale 2026-11-18 snapshot refreshed: live deploys, `main` @ `23d622d`, credits 192.8/300, CI 3 → **5 jobs**, E2E 40/40 → **39/39** (RC-3; 57 specs on the candidate), monitoring doc-list line (the check is enabled, not proposed), Render hours marked as the Nov 17 figure (not re-checked). |
| `docs/operations/INCIDENT_RUNBOOK.md` | Corrected | §1 + §8 rollback deploy IDs corrected to the RC-3 known-good. §0: verification after an incident uses the corrected release smoke (P5 §3.2), not §B/§C wholesale. |
| `docs/operations/INCIDENT_COMMUNICATION_AND_ESCALATION.md` | Corrected | "Verify and reopen" row: corrected release smoke (P5 §3.2); §B uploads/decisions only under separate founder authorisation. |
| `docs/operations/HEALTH_CHECK_RUNBOOK.md` | Corrected | B-04 note on `schema_version` (Check 2); P5 probe-audit note (Check 4). |
| `docs/operations/RELEASE_CHECKLIST.md` | Corrected | §1: CI jobs 3 → **5** (API, Web, Secret scan, Dependency audit, E2E smoke); E2E 40/40 → **39/39** (RC-3; 57 specs on the candidate). §7: corrected release smoke per P5 §3.2 (do NOT run hosted-smoke §B/§C wholesale — §B contains state-changing uploads/decisions); B-04 note on the `/health` line. |
| `docs/operations/ROLLBACK_CHECKLIST.md` | Corrected | B-04 note on the `/health` line. Otherwise accurate (deploy IDs + credits already current). |
| `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` | Accurate (+ B-04 note) | B-04 footnote on the `/health` check. |
| `docs/operations/LOG_REVIEW.md` | Corrected | 401-bullet tightened: the bogus-login probe expects 403, not 401 — a 401 is not "normal" probe output. |
| `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` | Corrected | Miss counts replaced with the B-05 baseline (9/16 covered, 7 missed, median delay 62 min, worst gap 15h22m, 2026-11-18 → 2026-11-22); 1-week observation window runs to 2026-11-29; log file cited (`MONITORING_SCHEDULE_LOG.md`, in the release candidate). |
| `docs/operations/RECOVERY.md` | Accurate (+ re-check note) | Re-checked 2026-11-23: no change (no hosted backup; capability NOT VERIFIED). [Wave 4 correction: 9 migration files in the candidate tree, 6 applied hosted — was "7 migrations on production and the candidate".] |
| `docs/operations/NOTIFICATION_SETTINGS.md` | Accurate | No change. |
| `docs/operations/COLD_START_AND_RESOURCE_LIMITS.md` | Accurate | No change. |
| `docs/operations/OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md` | Accurate | No change. |
| `docs/operations/GITHUB_2FA_CHECKLIST.md` | Accurate | No change. |
| `docs/hosted-smoke-test.md` | Corrected | B2: "401, no token" → **403 on hosted** (401 is stub/local only; a 401 on hosted means drift — P5). §B header service name `ap-invoice-api` → `payablefix`. Intro: "pilot is NOT deployed yet" marked as the 2026-11-15 pre-deploy record (superseded by `HEALTH_CHECK_RUNBOOK.md`). B7: clarified the approved invoice is the posted one (11 + 9 + 1 rejected + 1 posted = 22 seeded). B11: downloads now write `invoice_downloaded` in the candidate (C-06). |

### What was verified and did not change

- **20 tenant tables, FORCE RLS on all 20** (`20261115130000_force_rls_app_role.sql` lists exactly 20 `ALTER TABLE ... FORCE RLS`; 21 `CREATE TABLE` statements in the migrations = 20 public tables + the `auth.users` stub). **9 migration files** in the candidate tree; **6 applied** on hosted production. [Wave 4 correction — was "7 migrations on production and on the candidate".]
- **Rate limit 5 per 60 s per IP and per email** (`api/auth.py`, candidate code).
- **CSV export cap 10,000 rows** (`CSV_EXPORT_MAX_ROWS = 10000`, candidate code).
- **ERP idempotency keys already persist in `erp_postings`** (P7: no new storage needed).
- **No SOC 2 / ISO 27001 / pen test / certification of any kind; no hosted backup or restore; no DPA with any subprocessor; hosted OCR disabled; mock ERP only; synthetic data only; two pilot users; hold in force** — stated in the documents above and re-verified against the candidate code and the Wave 1 reports.
- **CI runs on push to `main` and on pull requests** (5 jobs) — but P8: no safe pre-merge hosted-CI route exists for the exact candidate (a PR also triggers an unapproved Netlify deploy preview), so the post-merge gate is hard.

### Pending-integration items (not errors in these docs — record, do not fix by editing)

- **P5** (`work/21pct-p5-release`): `docs/project/RELEASE_PROCEDURE_21PCT.md` (the full corrected release procedure) is not on this branch; `RELEASE_CHECKLIST.md` §7 now cites its §3.2 by reference. The §B/§C wholesale pointers are corrected in place here.
- **P6** (`work/21pct-p6-security`): 8th migration + admin-post fix + stub JWT 1 h + rate-limiter pruning. Docs now cite the P6 outcomes; the code itself is not on this branch or the candidate.
- **P7** (`work/21pct-p7-erp`): divergent-replay reconcile + blank-key 400. Docs note it as pending.
- **P8** (`work/21pct-p8-ci`): CI/coverage report; the `MONITORING_SCHEDULE_LOG.md` (B-05) it cites lives in the release candidate, not on this branch.

### Open items for the founder (from this review, not decided here)

1. **Admin role: intended policy or over-permissive?** The API permits admin to approve any PKR total and to reject any exception. Decide: intended (keep the corrected matrix) or tighten the API to review-only for admin (code change + tests).
2. **Incident-notification terms for real customer data** — still undecided (timing, content, contact).
3. **GitHub notification email re-confirmation** — the 2026-11-18 verification records `abdullahmughal1749@gmail.com`; the Google account's primary email changed on 2026-11-04. The GitHub notification email is a separate setting and the 2026-11-18 record stands, but it should be re-confirmed at the next check (with the 2FA work, deadline 2026-12-08).
4. **Monitoring adherence** — the B-05 baseline (56% coverage) and the observation window to 2026-11-29; the D-11 remedy is founder-owned (gate C-9).
