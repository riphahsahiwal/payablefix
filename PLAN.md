# PLAN: PayableFix — AP Invoice Exception Agent

**Current phase:** Restricted demo live (opened 2026-11-17) + security remediation (Phase A assessment, draft PR #3; F1/F3 fixes, draft PR #4).
**Phase goal:** keep the 2-user synthetic demo safe and running, land the security fixes with founder approval, and validate commercial demand before building more.
**Timeline:** the 2026-11-16 → 2027-02-07 milestone plan below was overtaken by events — the product was built and the demo opened in November, while the M0 interviews never happened. The milestone table is kept as history; the "Re-baseline" note under it states what is actually true now. Dates are targets, adjust honestly.

## Milestones
| ID | Target | Milestone | Exit criteria |
|---|---|---|---|
| M0 | 2026-11-29 | Discovery & scaffold | ≥10 interviews booked/done; repo, CI, Supabase, Makefile, docs committed; coding-agent skills installed and local MCP setup verified where supported |
| M1 | 2026-12-13 | Deterministic core | Schemas, ingestion + dedupe, audit chain, match engine v1, synthetic generator v1, eval harness runs |
| M2 | 2026-12-27 | Working product | Upload → extract → match → queue → approve UI; roles + RLS; mock ERP; Figma link |
| M3 | 2027-01-10 | AI added carefully | LLM extraction + explanations, fallback ladder, MCP server, agent checkpoint |
| M4 | 2027-01-24 | Evaluate & harden | Frozen test report, security tests, accessibility pass, backup drill |
| M5 | 2027-02-07 | Pilot & publish | Deployed demo, video, README metrics, 1-3 design-partner trials, go/no-go |

**Re-baseline (2026-11-18):** M1, M2, and M4's work is done — the deterministic core, the working product, the frozen eval reports, the security tests, the accessibility pass, and the local backup drill all shipped in November, and the demo opened 2026-11-17 (see "Recently completed"). M3 did **not** happen as written: no LLM extraction or explanations were ever wired in — explanations are template-only (`LLM_PROVIDER=none`) and the "fallback ladder" is a design intent, not a component (ADR-003). The MCP server and the explainer checkpoint *were* built. M0's interviews never happened (0 interviews; the validation kit exists on branch `docs/validation-kit`, unmerged) and M5's design-partner trials have not started. The remaining plan is therefore: land the PR #4 security fixes, then founder-led customer discovery (M0/M5), not the original M1–M4 sequence.

## Task checklist
**Phase 0**
- [ ] (todo) Interview script + 10 target contacts
- [x] (done 2026-11-14) Repo scaffold, Makefile, CI, pre-commit — scaffold done; `.github/workflows/ci.yml` written (ruff, mypy, pytest, pnpm lint/test/build, secret scan; Postgres service container); `make ci` green (122 API + 30 web tests).
- [x] (done 2026-11-14) Run [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md): install project-local skills and verify agent discovery — 14/14 skills installed and listed; see [docs/agent-setup-report.md](docs/agent-setup-report.md). Superpowers pending user action (no `muse` CLI in this environment).
- [x] (done 2026-11-14, partial) Configure Context7, local Supabase and Playwright MCP in the detected coding-agent host; mark GitHub/Figma OAuth pending until authorized — `.mcp.json` template written (credential-free); Playwright MCP handshake verified; Context7 only partially verified (endpoint reachable, handshake timed out); Supabase MCP blocked on Docker daemon.
- [x] (done 2026-11-14) Verify Node 22, pnpm 9, Python 3.12, uv, Docker, Supabase CLI and Make; record actual versions in the setup report — actuals: Node v24.22.1, pnpm 9.15.9, Python 3.12.3, uv 0.13.0, Supabase CLI 3.1.0, Make 4.3, Docker CLI 29.1.3 with daemon BLOCKED (no NET_ADMIN in this VM).
- [x] (done 2026-11-14, resolved) Database environment blocker — local PostgreSQL 16.15 installed via apt and verified live at 127.0.0.1:5432 (`ap_invoice_dev` / `ap_invoice_test`); Docker daemon remains blocked, no paid/hosted service used. Local-dev auth (JWT) + storage (disk) deviations recorded in [docs/implementation-contract.md](docs/implementation-contract.md) §0–§1.
- [ ] (todo) Supabase projects (dev/staging/prod) — RLS baseline DONE locally (21 policies; corrective migration `20261114130002_fix_memberships_rls.sql` fixed the infinite-recursion policy; `tests/integration/test_rls.py` 5/5 pass); remote Supabase projects NOT created (need user account; local Postgres is the dev environment)
- [x] (done 2026-11-15) Decide ADR-005 (worker hosting) — decided: public demo runs text-layer only on Render free tier (OCR_ENGINE=text_layer); OCR worker deferred to a founder decision on a ≥1 GB free host. Evidence: RapidOCR peak RSS 652 MB bare / 693 MB in-app (measured 2026-11-15), exceeding Render free tier's 512 MB. See docs/adr/0005-worker-hosting.md, docs/deployment-architecture.md, apps/api/Dockerfile, render.yaml (Dockerfile build-verified 2026-11-15 via buildah — Phase 2 P3; plain `docker build` cannot execute on this VM, sandbox blocks setns).
- [ ] (todo) Accountant/tax reviewer identified

**Phase 1: deterministic core**
- [x] (done 2026-11-14) Migrations v1 + seed — v1 + auth-stub + tenant_settings + RLS-fix migrations applied to both dev and test DBs; `make seed` exit 0 (21 vendors, 60 POs, 80 GRNs, 15 contracts, 22 invoices).
- [x] (done 2026-11-14) Upload, SHA-256 dedupe, immutable storage — live-verified with sample PDFs; `GET /invoices/{id}/file` returns the stored original.
- [x] (done 2026-11-14) Audit hash chain + verify — live `POST /audit/verify` reports intact (80 events checked in the smoke run); tamper detection covered by tests.
- [x] (done 2026-11-14) Match engine (PO, GRN, contract, tax/total) + reason codes — all 11 PRD §7 codes, live-verified (clean → clear; price-above-contract → exception).
- [ ] (in progress 2026-11-14) Synthetic data generator + frozen test split (Document AI agent)
- [ ] (in progress 2026-11-14) Eval harness + baseline (regex/rules) report (Document AI agent)

**Phase 2: product**
- [x] (done 2026-11-14) Auth + roles + approval limits + segregation of duties — live-verified (uploader/clerk decision → 403; approver approves; approval limit enforced in tests).
- [ ] (in progress 2026-11-14) Invoice list/detail, document viewer with field highlights (Frontend agent)
- [ ] (in progress 2026-11-14) Exception queue + evidence panel + decision flow (Frontend agent)
- [x] (done 2026-11-14) Mock ERP adapter with idempotency — live-verified (post → MOCK draft; same Idempotency-Key replay → replayed: true, one posting).
- [ ] (todo) Dashboard basics (Frontend agent, in progress)

**Phase 3: AI**
- [ ] (todo) LLM client interface + router (free-tier → Ollama → none) — `LLM_PROVIDER=none` is the verified default; template explanations first
- [ ] (in progress 2026-11-14) Structured extraction with schema validation and confidence (Document AI agent)
- [x] (done 2026-11-14) Agent explanation flow (LangGraph checkpoint) — backend wiring done: `_explain` calls `explain_exception` with flat evidence + `confirm_explanation(approved=True)`; local template fallback REMOVED; live explanation cites contract clause + formatted money ("Unit price PKR 1,150.00 exceeds contract price PKR 1,000.00 (+15.0%) for RB-100 (contract cl.5.1)."). Prompt versioning still with AI/MCP agent.
- [ ] (in progress 2026-11-14) MCP server (read-only tools) (AI/MCP agent)
- [ ] (todo) Langfuse/log tracing + cost tracking

**Phase 4-5: harden & publish**
- [x] (done 2026-11-15) Frozen-set eval report + failure gallery — v1 (200 cases): all gates pass, field F1 1.0, duplicate recall 1.0, overbilling recall 1.0, FAA 0.0. Real-world set `frozen_test_rw-v1` (98 cases): all measured gates pass, field F1 1.0, line accuracy 0.9271, FAA 0.0. Reports in eval/reports/ + eval/reports/rw/.
- [x] (done 2026-11-15) Security test suite, axe + manual a11y pass — security suite done: RLS 5/5, SoD, approval limit, idempotent replay, audit tamper, prompt-injection (unit + integration), magic-byte validation, RBAC on upload/post/file, login rate limit per IP + per account, JWT startup guard (tests/integration/test_security.py, 9 tests; tests/unit/test_config.py, 4 tests; all green). Axe a11y 0 critical on dashboard + invoices (Playwright E2E, 2026-11-14); manual a11y pass done Phase 2 (2 findings fixed); Phase 3 added screen-reader tree/Tab-order checks (8 tests), 200% zoom + 320px reflow (4 tests) — 13/13 pass, 4 real reflow defects fixed. A real NVDA/VoiceOver walkthrough is still founder-side.
- [x] (done 2026-11-15) Backup/restore drill — `scripts/backup-drill.sh` PASSED 2026-11-15: 21 tables counts matched, 7 stored documents hash-verified, audit chain intact (109 events). Runbook: docs/backup-restore.md.
- [x] (done 2026-11-15) Product hardening (founder order) — correction interface complete (PO/lines/fields + audit + re-match), cumulative PO/GRN matching (engine 0.4.0), OCR comparison (Tesseract beats RapidOCR on the frozen scans; wired as an option; production readiness NOT claimed), concurrency/idempotency tests (7, incl. 2 real fixes), security review (docs/security-review.md), pilot prep (docs/pilot-prep.md; nothing deployed). Validation re-run green: API 174 passed/1 skipped, E2E 18/18, evals pass, build exits 0. Full write-up: docs/hardening-report-2026-11-15.md.
- [ ] (todo) Deploy demo, record 2-minute video, write case study
- [ ] (todo) Pilot with design partners; decide continue / pivot

## Feature implementation status
| Feature | Status | Owner | Linked tasks |
|---|---|---|---|
| F1 Upload/dedupe | done 2026-11-14 | Backend agent | Phase 1 |
| F2 Extraction | done, quality-gated | Document AI agent | Phase 3 |
| F3 Match engine | done 2026-11-14 | Backend agent | Phase 1 |
| F4 Exception queue | done 2026-11-17 | Frontend agent | Phase 2 |
| F5 Approvals/RBAC | done 2026-11-14, with a known defect | Backend agent | Phase 2 |
| F6 Audit chain | done 2026-11-14 | Backend agent | Phase 1 |
| F7 Agent explanations | done 2026-11-14 (template-only) | AI/MCP agent | Phase 3 |
| F8 MCP server | done | AI/MCP agent | Phase 3 |
| F9 Mock ERP | done 2026-11-14 | Backend agent | Phase 2 |
| F10 Eval harness | done 2026-11-15 | Document AI agent | Phase 1 |
| F11 Dashboard | done 2026-11-17 | Frontend agent | Phase 2 |

The previous version of this table listed every feature as "in progress", contradicting the checklist above it (which marks F1, F3, F5, F6, F9 done 2026-11-14, F10 done 2026-11-15, and F4/F11 verified live with the 2026-11-17 redesign). The table now matches the checklist. Qualifications: F2's extraction works but scanned-document quality is below the production gate (overbilling recall 0.5833 vs ≥ 0.95); F5's approval limit check fails open on NULL limits, NULL totals, and non-PKR currency on `main` (F1 — fix on draft PR #4); F7's explanations are templates, not LLM output.

## Currently active task
**Restricted internal demo OPEN 2026-11-17 ~00:42 PKT (founder-approved GO).** Two pilot users only, synthetic data only, mock ERP only; RLS / SoD / audit / PKR 500,000 limit in force; public production login, private deploy previews; free hosting only. **NOT approval for customers, real invoices, real ERP, or charges. Do not expand scope without his explicit authorization.** Protected routes **PASS** (verified live 2026-11-17, both roles); the expired-session outcome remains **NOT independently verified live** (stub-mode tests only) — verify before any real-data use. Backup/restore DEFERRED BY FOUNDER — no recovery readiness claimed. Live: web https://payablefix.netlify.app, API https://payablefix.onrender.com. Operating instructions: `docs/restricted-demo-operating-instructions-2026-11-17.md`.

**Correction (2026-11-18):** the previous version of this paragraph said protected-routes + expired-session outcomes remain "*checked, not passed*", while this file's own 2026-11-17 entry (below) records protected routes as PASS. The protected-routes half was wrong and is fixed above; only the expired-session half is still unverified. The trailing fragment in the old paragraph ("The pilot opens only after the hosted login, the six-point auth checklist…") described pre-open conditions — the pilot already opened, so that text is removed, not carried forward.

Open items: RTO/RPO + backup decision (founder-deferred), the real screen-reader walkthrough (founder-side), Phase 0 interviews (M0 — the founder leads them), the F1/F3 security fixes (draft PR #4, awaiting founder release approval), and the hosted financial-action hold until those fixes deploy. OCR stays text-layer only, ERP stays mock, all tests/gates/audit integrity/human approval preserved.

## Blockers & dependencies
- Access to 1-3 real design partners/accountant (not yet confirmed).
- ADR-005 hosting decision before M2 deployment. — **RESOLVED 2026-11-15:** decided — public demo runs text-layer only on Render Free; OCR worker deferred to a founder decision (see `docs/adr/0005-worker-hosting.md`). It was still listed here as an open blocker; it is not.
- Free-tier LLM choice and current quota check before M3. — **Superseded:** no LLM is wired in; explanations are template-only (ADR-003). There is no LLM choice to make until the founder approves wiring one in.
- RESOLVED 2026-11-14: database environment — local PostgreSQL 16.15 (apt) replaces the Docker-blocked local Supabase stack; no paid service used.
- RESOLVED 2026-11-15 (Phase 2 P1/P2): RLS now enforced by the app role + FORCE RLS (not the superuser); hosted auth is Supabase Auth (live project `ap-invoice-pilot` exists; API-level verification passed — password grant 200, ES256 JWT, `/auth/me` 200 with membership; web login verification deferred to post-deploy by founder decision, Option 2).
- RESOLVED 2026-11-15 (Phase 2 P3): Docker image build-verified via buildah; plain `docker build`/`run` cannot execute on this VM (sandbox blocks setns(2)) — Render builds/runs containers normally, so this does not block deployment.

## Next steps (3-5)
1. Founder decisions (see `docs/founder-approval-checklist.md` and
   `docs/phase5-founder-decision-report-2026-11-15.md` §5): pilot
   user list, revoke the chat-exposed PAT, backup decision
   (manual dumps vs Pro $25/mo — free tier has NO automatic
   backups), deploy approval, RTO/RPO targets, real screen-reader
   walkthrough before opening. Later rounds only: OCR host, real
   documents for the OCR eval set, Phase 0 interviews after the
   pilot.
2. ~~On approval: run the 9 pilot steps in docs/pilot-prep.md in order
   (hosted Supabase without the auth-stub migration → app role +
   FORCE RLS → Supabase Auth → Render blueprint with APP_ENV fixed
   → Netlify web → seed → pilot accounts → smoke test → manual
   backup dump + drill).~~ **Done — the pilot opened 2026-11-17.**
   The steps are historical; the "Vercel web" in the original text
   was also wrong (the web runs on Netlify). Validate the pilot env first with
   `scripts/validate-pilot-env.sh`.
3. Write the interview script; contact 10 AP/finance people (M0).
4. Real-document OCR eval (`eval/run_real_docs.py`) on
   founder-approved documents only — overbilling recall ≥ 0.95 on
   real documents is the gate for any production OCR claim.
5. ~~Recommended follow-up: application logging in `main.py`~~ —
   DONE in Phase 3 item 3 (structured JSON logging, 11 tests;
   see `docs/security-review.md` finding H).

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| No design partner | Medium | Medium | Synthetic benchmark + interviews; offer free pilot |
| Free-tier limits/pausing | Medium | Medium | Rules-only mode, dumps, demo video |
| Scope creep (ERP, email, FBR) | High | High | Non-goals in PRD; PR checklist |
| Solo time overrun | Medium | High | Cut F11/F12; keep P0 only |
| Over-claiming accuracy | Low | High | Publish dataset, splits, failure cases |

## Recently completed
- 2026-11-18: 6-hourly monitoring ENABLED (founder approval; PR #2, merge commit `bba191c`, CI green). Workflow `.github/workflows/monitoring.yml` on `main`, schedule `17 */6 * * *` UTC (00:17/06:17/12:17/18:17 UTC). First manual run `44229618098` PASS (site OK, health ok / db up / schema v1+v2-applied / mock, auth probe 403 FORBIDDEN as configured). Next scheduled run 06:17 UTC / 11:17 PKT. GitHub Actions billing verified: 705 min used in November, $0 billed (Compute $3.67/$12.00, 31%); monitoring adds ~240 min/mo. Notifications verified: System → Actions Email, Failed workflows only → abdullahmughal1749@gmail.com; scheduled-run mail goes to the workflow creator (riphahsahiwal). Netlify production deploy UNCHANGED (`6afc2e54`; no deploy record for the merge — `[skip netlify]` suppressed the build entirely); credits 223.7/300, Free $0.00. Demo unchanged, $0.
- 2026-11-18: Operations plan for the restricted demo (founder order): audit of the live system + 5 docs under docs/operations/ (OPERATIONS, MONITORING, INCIDENT_RUNBOOK, RECOVERY, RELEASE_CHECKLIST) + proposed 6-hourly monitoring workflow (draft only, not enabled). Live state verified read-only: /health ok / db up / schema v1+v2-applied; Netlify 200; audit chain PASS (81 events); Render live deploy dep-dbtscvh42hec73ascn9g @ 5a32504; Supabase ACTIVE_HEALTHY; CI green. Recovery capability NOT VERIFIED (hosted backups deferred by founder). Also corrected the stale "checked, not passed" paragraph in the restricted-demo operating instructions (protected routes now PASS; expired session still open, stub-mode tests only). Branch docs/operations-plan — not merged, not deployed.
- 2026-11-17: Calm Finance redesign MERGED + LIVE (founder approval 10:01 PKT at HEAD `716093c`; PR #1 merged 10:37 UTC, merge commit `658e8b7`). CI had been red on reviewed `600f511` — fixed CI/test-only in `cfc7b6f` + `751d74d` + `716093c` (timezone test, `--extra dev --extra ocr`, inline test PDF); CI green run 44022446003, local API 251/3. Netlify production deploy `6afc2e548dc8d7f505a6e0b1` (`658e8b7`) Published 15:37 PKT; Production Public, previews Private; credits 238.9/300. Live verification read-only, both roles: protected routes PASS, approver + clerk PASS (roles, limits, SoD block live, dialog shows invoice total + PKR 500,000 limit, closed without submitting), session persistence + sign-out PASS; expired session NOT PERFORMED (browser cannot delete cookies — code path + API 401s confirmed, live observation still open); dark render not checkable live (deployed CSS contains the rules); console none observed; production screenshots not saved as files (browser cannot write to repo). Anomalies resolved by live DB/code checks: 9 open exceptions across 8 invoices (correct), INV-2026-100 twice = two seeded rows (correct); one real minor polish issue: "Invoice total —" flashes while the invoice loads. Billing $0 all three (Render 4.33/750h, Supabase Free spend cap on). Report: `docs/ui-redesign/production-verification-report-2026-11-17.md`. Restricted demo unchanged.
- 2026-11-17: Final Professional UI Quality Pass on the Calm Finance redesign (founder order ~08:26 PKT; 33 audit findings F1–F33, all addressed frontend-only): truthful dashboard labels + role-aware copy ("Flagged overcharge", exception rate stated with counts), explanation provenance ("Rule-based explanation" + plain source line), invoice-total (not variance) in the decision confirmation, honest "Upload invoice" language + manual-entry banner, quantity variances as units not money, Comparison column on invoice detail, shared accessible Tabs + skip link + DecisionConfirm focus, timezone-named dates, role-aware approvals copy. Gates: web 118/118, lint 0, build exit 0, API untouched, full E2E **40/40 clean in 12.0m** (first run 24/39 on one stale selector in the shared upload helper — it still clicked the old button label; fixed in `3a35f74`, no test weakened). Axe zero violations light + dark; responsive 1440/1280/768/390/320 + 200% zoom. 12 screenshots in `docs/ui-redesign/after/quality-pass/` (the dark "N" circle in them is the Next.js dev-mode indicator, not the app). Commits `e04bd1c`–`3a35f74` (10); branch HEAD `3a35f74`, 24 commits ahead of `main`; PR #1 still draft, unmerged. Report: `docs/ui-redesign/quality-pass-report-2026-11-17.md`. Still open: merge decision (founder's separate approval — the pass ends by asking for it).
- 2026-11-17: Founder-ordered fix round on the Calm Finance redesign (5 targeted UI fixes: dashboard SoD wording — "Needs a decision" + SoD note; blocked-decision explanations up front for clerk role and approver uploader/last-editor, backend unchanged; PKR everywhere incl. sidebar limit; no "No exceptions" flash while loading; upload subtext distinguishing automatic vs manual-entry file types). Gates: web 89/89, lint 0 errors, build exit 0, API 251 passed / 3 skipped (no backend change), E2E 33/34 in the full run (audit.spec once on the known swallowed-click flake, passed on re-run; affected specs 9/9 after the helper hardening). Verified live on the private preview 6/6, both roles, read-only. CORS window opened for the review and restored to production-only afterwards (preflights: production allowed, preview + unrelated rejected). Commits `1a72619` + `5f0cc40`; branch HEAD `5f0cc40`, 13 commits ahead of `main`; PR #1 still draft, unmerged. Report: `docs/ui-redesign/fix-round-report-2026-11-17.md`. Still open: merge decision (founder's separate approval).
- 2026-11-15: Phase 3 pilot-blocker work complete (items 1–4 + final validation): web login on Supabase Auth (15 Vitest tests; live verification owed); `render.yaml` APP_ENV `pilot` + `prod` hosted alias (security finding G closed); structured JSON logging with request IDs (11 tests; finding H closed, observability finding 1 done); screen-reader/Tab/zoom/reflow checks (13/13, 4 real defects fixed). Final validation: lint 0; API 232 passed / 1 skipped; web 45; eval v1 all gates pass; eval-rw Tesseract FAA 0.0, overbilling recall 0.75, reason gate FAILED (same 3 false positives as Phase 2 — documented, not loosened); E2E 32 passed (first full run 28/32 on fixture re-upload duplicates — fixed by extending the generator to 11 files — then 31/32 on a flaky swallowed click — fixed with a retry loop — then 32/32); `pnpm build` 0. Commits `4616a53`, `dc57a0b`, `815cede`, `9ed35cc` (+ this batch). Approval checklist: `docs/founder-approval-checklist.md`. Item 5 (hosted validation) is blocked on founder access.
- 2026-11-15: Phase 2 production-readiness work complete (P1–P5) + final validation: RLS app role + FORCE RLS with the `auth.uid()` empty-claims fix; Supabase Auth (HS256 + JWKS) with the stub refused in hosted envs; Docker image build-verified via buildah with one real bug fixed (container storage path); pilot env validator, users template, scheduled backup + restore verification, accessibility review (2 findings fixed), observability review; OCR safety (text-layer pilot default, fail-safe probe 0 false auto-approvals, real-document eval harness). Final validation: lint 0; API 218 passed / 1 skipped; web 30; eval v1 all gates pass; eval-rw Tesseract FAA 0.0, overbilling recall 0.75, reason gate FAILED (documented, not loosened); E2E 20 passed; `pnpm build` 0. Commits `a46f62f`–`f6573ad`. Full numbers in `docs/phase2-report-2026-11-15.md`.
- 2026-11-14: MVP development started. Database blocker resolved: local PostgreSQL 16.15 installed via apt, verified live at 127.0.0.1:5432 with `ap_invoice_dev` / `ap_invoice_test` (Docker daemon still blocked, no paid service used). Implementation contract written ([docs/implementation-contract.md](docs/implementation-contract.md)); API deps added (psycopg, PyJWT, pdfplumber, PyMuPDF, langgraph, langchain-core, mcp, reportlab, hypothesis) and web deps added (@tanstack/react-query, lucide-react); four specialist agents dispatched in parallel (Backend/Database, Document AI, Frontend, AI/MCP) with exclusive file ownership. Progress tracked in [docs/PROGRESS.md](docs/PROGRESS.md).
- 2026-11-14: Agent bootstrap run (AGENT_BOOTSTRAP.md): 14/14 project skills installed and verified; repo scaffolded (FastAPI health endpoint + Decimal money helpers, 5 pytest tests passing; Next.js scaffold, 1 Vitest test passing, build passes, `make ci` green); v1 core-schema migration written (19 tables, RLS in-migration, syntax-validated, not yet applied — local Supabase blocked on Docker daemon); seven engineering-agent role briefs written to `docs/agents/`; full report in `docs/agent-setup-report.md`.
- 2026-11-14: Project selected; documentation set drafted.
