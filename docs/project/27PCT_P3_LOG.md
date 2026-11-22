# PayableFix — "Final 27%" Workstream P3 (Commercial + Ops + Compliance): Work Log

**Workstream:** P3-COMMERCIAL (directive §§14, 15, 16, 17).
**Branch:** `work/27pct-p3-commercial` (from `origin/main` @ `23d622d`).
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/27pct-p3`.
**Date:** 2026-11-22. **Type:** documentation only — no code changes, no
tests, no merges, no deploys, no customer contact, no spend ($0).

## What was produced (39 new documents)

> NOTE (2026-11-22, DOCSINT integration): 39 new files, of which 38 are
> docs and 1 is this work log.

### Operations — `docs/operations/` (10 new files; existing 2026-11-18 set untouched)

| File | Contents |
|---|---|
| `HEALTH_CHECK_RUNBOOK.md` | 7 current checks (web, API health with cold-start retries, Supabase status, auth-path 403 probe, browser smoke, audit chain, live deploys) with RC-3 deploy IDs and counts |
| `LOG_REVIEW.md` | Where logs live, weekly review steps, incident log review, what logs must never contain, honest limits (no aggregation/retention/alerting) |
| `MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` | Scheduled-monitor limits (6h window, observed missed/late slots, 60-day GitHub disable, email-only alerting, what probes cannot verify) + manual-dispatch fallback |
| `COLD_START_AND_RESOURCE_LIMITS.md` | Cold-start behaviour per service; free-tier limits; Netlify credit monitoring (verified 192.8/300); Render availability; Supabase status checks |
| `KNOWN_GOOD_DEPLOYMENTS.md` | Deploy register: current (Netlify `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`) + previous known-good + how to verify + how to update |
| `INCIDENT_COMMUNICATION_AND_ESCALATION.md` | Severity summary, escalation (founder is the only owner), 4 communication templates, recovery ownership table, SEV-1 security checklist |
| `ROLLBACK_CHECKLIST.md` | Rollback steps for web + API, cost check (15 Netlify credits per publish), what rollback does NOT do, post-rollback verification |
| `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md` | Read-only recommendation: delete `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) after two checks; founder decision (gate C-10); deletion steps if approved; **deletes nothing** |
| `GITHUB_2FA_CHECKLIST.md` | Founder checklist with the 2026-12-08 deadline (gate C-8); recovery-code handling; what not to do |
| `NOTIFICATION_SETTINGS.md` | Recommendations only (changes none): GitHub verified on; Netlify/Render/Supabase unconfirmed (gate C-7); how to record confirmations |

### Compliance — `docs/compliance/` (18 new files)

| File | Contents |
|---|---|
| `DATA_INVENTORY.md` | 10 data categories; what is NOT stored; hosted volumes; classification proposal; only real personal data is the 2 pilot users' Auth identities |
| `DATA_FLOW_DIAGRAM.md` | Text system map + flows F1–F6 (upload, review, decide, mock posting, audit verification, monitoring probes) + trust boundaries |
| `TENANT_ISOLATION_MODEL.md` | RLS + FORCE RLS on 20 tables, restricted app role, API as enforcement point; unverified items stated (bucket `public=false`) |
| `ACCESS_CONTROL_MATRIX.md` | Roles (clerk / approver PKR 500,000 / Admin escalation-only / founder / agent) × actions; SoD, limit, currency, zero/negative rules |
| `AUTHENTICATION_MODEL.md` | Supabase Auth, password login disabled (403 probe), Secure cookies, F3 sign-out fix, F2 headers/CSP, rate limit; gaps (no JWT revocation, MFA/SSO, HttpOnly/SSR; session expiry unverified) |
| `AUDIT_LOGGING_POLICY.md` | Same-transaction audit rows, append-only trigger, hash chain, read-only verification (PASS 81 events 2026-11-18), SEV-1 on failure, read access not audited |
| `RETENTION_POLICY_PROPOSAL.md` | **DRAFT proposal, not policy** — proposed retentions (incl. 7-year audit placeholder to be confirmed), 3 tensions for the founder, professional-review flag |
| `DATA_DELETION_PROCEDURE_PROPOSAL.md` | **DRAFT proposal, not procedure** — 5-step procedure, audit events preserved, founder authorisation mandatory |
| `INCIDENT_RESPONSE_PLAN.md` | Compliance view of incidents; roles; lifecycle; notification duties today (none external — synthetic data) vs future (undecided, to be set in the pilot agreement) |
| `SECURITY_DISCLOSURE_PROCESS.md` | **DRAFT** disclosure process — proposed contact route (founder approves before publishing), no bounty, no response-time promise, no pen test |
| `CUSTOMER_DATA_HANDLING_POLICY.md` | Principles + handling rules; preconditions for real data (gates G-3, G-4, G-5, C-1, C-2, C-3, C-4, C-6) |
| `INFRASTRUCTURE_AND_SUBPROCESSORS.md` | Inventory (Netlify / Render / Supabase / GitHub; no LLM, ERP, payment, or analytics provider); **no DPA in place with any provider** |
| `BACKUP_RESPONSIBILITIES.md` | No hosted backup; capability NOT VERIFIED; responsibility table; what would be lost; RPO/RTO provisional targets, not guarantees |
| `PRIVACY_POLICY_DRAFT.md` | **DRAFT, not approved/published** — full draft with [TO BE COMPLETED] sections; mandatory professional review before any customer use |
| `TERMS_OF_SERVICE_ISSUES.md` | Checklist of issues to decide before any ToS is drafted (no ToS exists); what NOT to promise (no SLA, no backup guarantee, no accuracy guarantee) |
| `DATA_PROCESSING_AGREEMENT_STARTER.md` | **DRAFT starter, not an agreement** — 11 clause areas with honest "not yet" positions; mandatory legal rewrite before customer use |
| `SECURITY_QUESTIONNAIRE_RESPONSES.md` | Honest answers (incl. "no" for MFA/SSO, revocation, backup, pen test, SOC 2/ISO 27001, DPAs, approved retention/deletion/privacy policy) |
| `FIRST_CUSTOMER_SECURITY_FAQ.md` | Short answers for first conversations; "don't improvise" rule |

### Commercial — `docs/commercial/` (9 new files extending the existing kit)

| File | Contents |
|---|---|
| `DISCOVERY_INTERVIEW_GUIDE.md` | Commercial call runbook (scheduling, consent, timing, flow, buying-process questions, live objection handling, close, 24h follow-up) — role question sets stay in the validation kit guide, referenced not repeated |
| `RECRUITMENT_CRITERIA.md` | Recruit (R-1–R-7), prioritise, do-not-recruit (X-1–X-5), how many / when to stop |
| `QUALIFICATION_SCORECARD.md` | 10 dimensions scored 0–3 (out of 30) + problem-severity sub-score (out of 9) + interpretation bands; disqualifiers override the score |
| `CURRENT_WORKFLOW_QUESTIONNAIRE.md` | Structured capture form (intake, matching, exceptions, approval/payment, systems) + opportunity-cost assessment (their numbers only) |
| `BUYING_PROCESS_AND_OBJECTIONS.md` | Buying-process questions P1–P7, objection catalogue O-1–O-10 with honest answers, trial acceptance criteria T-1–T-9 |
| `INTERVIEW_NOTES_TEMPLATE.md` | Per-interviewee notes template (verbatim quotes, numbers, severity, buying process, objections, hypotheses, scorecard, next step) |
| `EVIDENCE_TRACKER.md` | **EMPTY — stays empty** until a real interview exists (no rows, no prospects, no scores) |
| `PRICING_MODELS_COMPARED.md` | 5 pricing hypotheses + 6 models compared (flat / per-invoice / per-exception / tiered / paid pilot / setup fee) with candidate recommendations; **no prices published, no binding offers** |
| `PAID_PILOT_PREPARATION.md` | Preconditions (§0 gates), proposal structure, success metrics M-1–M-6 + acceptance rule, duration options, founder + onboarding checklists, trial-to-paid framework, exit criteria, security prerequisites, operational responsibilities, contractual questions |

### Demo + sales enablement — `docs/demo/` (1 new file)

| File | Contents |
|---|---|
| `SALES_PACKAGE.md` | Complete synthetic-data demo package: data (§1), 20-min script spine (§2, flow in the existing demo script/narrative), 8 scenarios (§3: currency mismatch, overbilling, missing info, approval-limit, rejection+escalation, audit walkthrough, mock ERP, security/privacy), objections (§4), limitations (§5 — 10 items), buyer FAQ (§6), prep checklist (§7), follow-up materials (§8), founder speaking notes (§9), concise versions for finance manager / Head of AP / CFO / technical-security reviewer (§10) |

### This log — `docs/project/27PCT_P3_LOG.md`

## Sources used (read, not modified)

- `~/workspace/ap-invoice-exception-agent/AGENTS.md` (repo house rules, in full).
- `~/workspace/custom-skills/verification-before-completion/SKILL.md`.
- `docs/operations/{OPERATIONS,MONITORING,INCIDENT_RUNBOOK,RECOVERY,RELEASE_CHECKLIST}.md`
  (2026-11-18, in this worktree) — existing ops set; figures superseded where
  this workstream states newer verified figures.
- `docs/project/MASTER_COMPLETION_REPORT.md` (§§1, 2, 4–15, 19),
  `COMPLETION_SCORECARD.md`, `REMAINING_GATES.md` (gates C-1–C-10, G-1–G-5,
  M-1–M-6), `RELEASE_APPROVAL_PACKAGE_RC3.md` §10 — on the
  `docs/master-completion-report` branch (worktree `master-report`, @ `739e7cd`).
  **Note:** `docs/project/` does not exist on `main` @ `23d622d`; it lives on
  that unmerged branch. Only this log file was created under `docs/project/`
  in this worktree.
- `docs/commercial/` kit (12 files: value proposition, buyer hypotheses, demo
  narrative, positioning, qualification checklist, ROI template, pilot scope,
  pricing discovery, procurement questionnaire, onboarding, feedback template,
  validation reconciliation) — on the `docs/commercial-readiness` branch
  (worktree `commercial-readiness`, @ `8f24d02`). **Note:** `docs/commercial/`
  does not exist on `main` @ `23d622d`; it lives on that unmerged branch. The
  9 new commercial files in this worktree were written to extend that kit
  without duplicating it; where a topic already exists there (value
  proposition, ROI template, pricing discovery phases, pilot scope, onboarding
  checklist, procurement questionnaire, qualification checklist, demo
  narrative, buyer hypotheses), the new file cross-references it instead of
  restating it.
- `docs/validation/` kit (7 files) — on the `docs/validation-kit` branch
  (`2f87084`, accepted 2026-11-18, stays unmerged). The interview guide,
  ideal customer profile, paid-pilot criteria, validation scorecard, demo
  script, outreach messages, and usability plan were read and are referenced,
  not duplicated. The validation tracker stays empty, as does the new
  `EVIDENCE_TRACKER.md` here.
- Task brief verified facts (Netlify credits 192.8/300 verified 2026-11-22
  00:42 PKT; Render `payablefix` `srv-dbt2h6mi0phs73egp68g` Free/Oregon,
  Auto-Deploy Off, live `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`; old failed
  Render service `ap-invoice-api` `srv-dbt1s58ae00c739dvbdg`; GitHub 2FA
  deadline 2026-12-08; monitoring slots delayed/missed; RPO/RTO provisional;
  currency policy; two pilot users; founder leads prospect conversations).

## Key content decisions

1. **No duplication by design.** The commercial kit and validation kit already
   cover value proposition, ROI template, pricing discovery phases, pilot
   scope, onboarding, procurement questionnaire, qualification checklist, demo
   narrative, role question sets, ICP hypotheses, and pilot criteria. New
   files cover only the gaps (call runbook, recruitment, scored qualification,
   workflow capture form, buying process/objections, notes template, evidence
   tracker, pricing models compared, pilot preparation) and cross-reference
   the existing files. No new ICP-hypotheses document was written — the ICP
   already exists in the validation kit and the segment hypotheses in the
   commercial kit.
2. **Every draft is marked DRAFT.** Retention, deletion, privacy policy, DPA
   starter, and disclosure process are all labelled draft/proposal, flagged
   for professional review, and never presented as in force or as commitments.
3. **No unsupported claims.** Every compliance answer states what is *not*
   true (no SOC 2/ISO 27001, no pen test, no DPA, no backup, no MFA/SSO, no
   JWT revocation, no approved retention/deletion/privacy policy, session
   expiry unverified, bucket `public=false` externally unverified, monitoring
   best-effort with observed missed slots, RPO/RTO provisional not guaranteed).
4. **Stale figures superseded explicitly.** The 2026-11-18 ops set names old
   deploy IDs (Netlify `6afc2e54` @ `658e8b7`; Render `dep-dbtscvh42hec73ascn9g`
   @ `5a32504`) and old credits (223.7/300). The new ops files state the RC-3
   figures and keep the old deploys only as fallback rollback targets (with
   the warning that the old Render deploy is pre-F1-fix code). The existing
   2026-11-18 files were **not edited** (new documents only, per the task).
5. **Evidence tracker stays empty.** No interviews, customers, commitments,
   prices, or willingness-to-pay findings exist. Nothing was invented.
6. **Demo discipline.** The sales package forbids modifying hosted demo
   financial records (no Approve/Reject, no upload, no posting as a demo)
   and requires SELECT-only verification of counts before and after a demo.
7. **Old Render service: recommendation only.** The deletion recommendation
   deletes nothing; deletion needs the founder's decision (gate C-10) after
   two checks, with the live service ID to be confirmed before confirming.

## Limitations (what this workstream did not / could not do)

- **No live verification was performed.** All hosted figures are taken from
  the task brief and the RC-3 release package (§10) / master report as
  verified on 2026-11-22. No health check, dashboard check, or smoke test was
  run by this workstream (docs only; no browser, no hosted queries).
- **The referenced kits are on unmerged branches.** `docs/project/`,
  `docs/commercial/`, and `docs/validation/` do not exist on `main` @
  `23d622d`. Cross-references to them in this workstream's files point at
  branch locations that will only resolve once those branches merge (or if
  the reader checks out the named branches/worktrees). The coordinator should
  confirm the intended merge order for the four doc branches
  (`docs/master-completion-report`, `docs/commercial-readiness`,
  `docs/validation-kit`, `work/27pct-p3-commercial`) so references resolve.
- **No legal/compliance review.** All legal/compliance materials are drafts
  needing professional review; no jurisdiction is assumed (the ToS issues
  checklist explicitly leaves governing law open).
- **No prices, no ERP selection, no customer data.** None exists; none was
  invented. Pricing models are compared structurally; the pilot fee is
  founder-set after discovery (gate C-3).
- **Monitoring figures** (missed/late slots) are as reported in the standing
  record as of 2026-11-20; no fresh slot history was checked by this
  workstream.
- **No testing** (docs only, per the task). No pytest/E2E run.

## Founder decisions needed (from this workstream)

- C-1 currency policy; C-2 credit-note workflow; C-3 price; C-4 pilot terms
  (DPA/privacy/retention/deletion — the drafts here need professional review
  + approval); C-5 customer evidence (founder leads interviews); C-6 first
  target ERP; C-7 notification settings (Netlify/Render/Supabase — only
  GitHub's verified); C-8 GitHub 2FA by 2026-12-08; C-9 monitoring lateness
  remedy; C-10 old Render service fate.
- G-3 hosted backup + restore authorisation; G-4 hosted session-expiry
  verification; G-5 lifting the hosted financial-action hold (still in force).
- Merge order / decision for the four doc branches (see Limitations).
- Approval of the security-disclosure contact route before it is published
  anywhere.
- Whether the retention proposal's 7-year audit placeholder and the
  audit-vs-deletion tension resolution are accepted (professional advice).

## Files changed

- **Added:** 39 new files (10 ops, 18 compliance, 9 commercial, 1 demo,
  1 log). **Modified:** none. **Deleted:** none. No app code, tests,
  workflows, or existing docs touched. No `docs/recovery`, `docs/security`,
  `docs/ocr`, or top-level README/ARCHITECTURE/API/DATABASE touched.
- First commit: `851ff47` ("docs: P3 commercial + ops + compliance kit for
  Final 27% (38 new docs) [skip netlify]" — the message's "38" is a count
  error; the commit contains 39 files). Branch:
  `work/27pct-p3-commercial`. Push: branch only, never main, never
  force-push, no PR. This log fix is a second commit on the same branch.
