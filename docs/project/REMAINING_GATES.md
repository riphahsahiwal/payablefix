# PayableFix — Remaining Gates

**Date:** 2026-11-22 (updated for the "Final 27%" program; prior
2026-11-18 entries preserved below, unchanged). Every gate below needs
the founder, a hosted action, or a customer/third party; none can be
cleared by the agent alone. Detail and evidence: `MASTER_27_PERCENT_
EXECUTION_REPORT.md` (esp. §§6–12, 22–24) and `GAP_MATRIX_27_PERCENT.md`
(78 gaps, commit `f376177`).

## 2026-11-22 update — what the 27% program changed

- **OPEN-1 CLOSED 2026-11-22 ~12:30 PKT (founder ruling: Option A —
  approved invoices are TERMINAL for direct corrections).** Implemented
  on `rc/27pct-code-candidate-a` @ `8dcb9a9` (from `031c68d`): P1's
  terminal guard + `FOR UPDATE` lock kept; the P0 test rewritten to
  assert 409 `INVOICE_TERMINAL` + state unchanged (DB read-back);
  3 new tests (rematch 409, non-approved correction still works,
  Admin 409 — no bypass); 9-path mutation audit (all block or
  provably cannot alter); ADR-0008; full battery green — API
  **346/3/0**, web 137/137, E2E **46/46** single clean run, Docker
  gate green, ruff/mypy/scans clean. The old candidate `031c68d`
  stays preserved (NOT GREEN, superseded by `8dcb9a9`). No merge or
  deploy yet — founder approval naming `8dcb9a9` is still owed.
- **OPEN-1 (was the blocker, now closed):** approved-invoice correction
  semantics. P0 (verified 336/3/0) said approved is CORRECTABLE by
  design; P1 (verified 322/1/3) made approved TERMINAL + `FOR UPDATE`
  lock. The merged code candidate failed exactly one API test (342/1/3).
  The founder ruled (a) approved terminal on 2026-11-22; the losing
  test was updated to assert the ruled behaviour and the FULL API suite
  was re-run green on the new head (`8dcb9a9`, 346/3/0).
- **G-3 moved (preparation only):** local synthetic restore drill
  PASSED (exit 0, P1) + `scripts/restore-drill.sh` + `docs/recovery/`.
  The hosted gate is still OPEN — it needs founder authorization.
- **D-07 moved (packaging only):** both release candidates are packaged
  with exact SHAs, trees, verification tables, and rollback plans
  (`FINAL_RELEASE_CANDIDATE_PACKAGE.md`). The approvals are still owed.
- **D-03/D-04/D-05 moved (preparation only):** P2's policy options
  paper (8 decisions) and P3's pricing comparison + DPA/privacy/
  retention/deletion drafts. The decisions are still owed.
- **No gate was fully closed by this program.** Nothing merged, nothing
  hosted, nothing decided by the founder during it.

## New gates from the 27% program (P0)

| Gate | What clears it | Who | Cost |
|---|---|---|---|
| OPEN-1 Approved-correction semantics | **CLOSED 2026-11-22:** founder ruled (a) approved terminal; implemented on `rc/27pct-code-candidate-a` @ `8dcb9a9` (test rewritten to assert 409 + state unchanged; 3 new tests; full API 346/3/0 green). Merge/deploy approval for `8dcb9a9` still owed (see M-5). | Founder (ruled) | $0 |
| OPEN-2 (none) | No second open item from integration. The INT-1 environment item (VM restart #13) is closed — recovered, no code impact. | — | — |

## Gates that block real-data use (P0)

| Gate | What clears it | Who | Cost |
|---|---|---|---|
| G-1 Security release | **DONE 2026-11-19:** PR #4 approved naming `76254bf`, merged (merge commit `e79a952`), Render redeploy `dep-dbvgqaks728c73e54bb0` live, Netlify deploy `6aff0d15` published, hosted smoke tests passed (approver login, limit PKR 500,000.00, 24/9 counts, INV-2026-207 still open, dialog closed without submitting, no financial action) | Founder | 15 Netlify credits (spent; 208.3/300 remaining) |
| G-2 INV-2026-207 guard probe | **RESOLVED 2026-11-19 by founder decision: live probe DECLINED.** Evidence instead: safe local reproduction with the exact hosted figures (403 for approver + admin) + read-only hosted inspection (still open/undecided, denominators unchanged). Do not re-ask. Note: the *disposition* of INV-2026-207 (D-06) is a separate open item. | Founder | $0 |
| G-3 Hosted backup + restore | Founder authorises the first backup and a restore drill; RPO/RTO targets set 2026-11-19 (provisional: RPO 24h, RTO 48h). **2026-11-22 update:** local synthetic drill PASSED (P1, exit 0, scratch DB dropped, audit chain intact) — preparation advanced; hosted execution still owed. Scratch target needs D-16 (no free Supabase slot; Pro $25/mo or an alternative). | Founder | $0–25/mo (may need Supabase Pro for a scratch slot) |
| G-4 Hosted session expiry | Verified in a real browser before any real-data use. **2026-11-22 update:** unchanged — no hosted check in this program. Local regression tests still on `chore/session-expiry-test` (C-04, unmerged). | Founder | $0 |
| G-5 Hosted hold lifted | Only after G-1 passes and the founder explicitly lifts it. G-1 passed 2026-11-19; **the hold is still in force — NOT lifted.** **2026-11-22 update:** unchanged. | Founder | $0 |

## Gates that block merges (P1)

| Gate | What clears it | Who |
|---|---|---|
| M-1 Reliability branch E2E | **Satisfied** — 39/39 on `fix/matching-reliability` (superuser caveat); superseded by the clean confirmation: **39/39 on the local integration candidate as the app role** (2026-11-19, log `e2e-candidate-run1.log`) | Agent (local) |
| M-2 `SUPPORTED_CURRENCY` unification | **Satisfied on the integration candidate** — `erp_posting` imports the constant from `services.exceptions` (`77c2cd2`, identity verified); the same cleanup applies at merge time | Agent (at merge) |
| M-3 CI smoke-job validation | **Satisfied in CI** — run 4 (44390399428) GREEN: approve/reject 4/4, login 5/5. **Local smoke re-run also DONE** (2026-11-19): approve/reject 4/4 + login 5/5 after one contention-flake re-run | CI (done); local re-run agent |
| M-4 B1 E2E verification | **CLOSED 2026-11-21:** the RC-3 candidate `release/rc-3` @ `90ea8ac` verifies the B1 fix at E2E level — full local E2E 38/39 + login 5/5 re-run + retry-proof 5/5 (effectively 39/39 as `ap_invoice_app`), including the approve flow rendering the exception detail with the total; CI E2E smoke 9/9 on the exact head (run 44930425865). Evidence in `RELEASE_APPROVAL_PACKAGE_RC3.md` §6. The RC-3 release itself still needs the founder's separate merge/deployment approval. | Agent (done); Founder (release approval) |
| M-5 Merge approvals | Founder approves each branch merge (PR #4 first, then reliability, F2, B1, CI, docs). **CLOSED 2026-11-21 for PR #17:** merged as `804e36f` and deployed to Render (deploy `dep-dc0jj5m1egvs7385fp1g`, live) — see `RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md` §12. Next release still needs a separate founder approval. **2026-11-22 update:** two candidates await approval — docs candidate `rc/27pct-docs-candidate` @ `0b51182` (GREEN, ready now) and code candidate `rc/27pct-code-candidate-a` @ `8dcb9a9` (GREEN, Option A, replaces superseded `031c68d` which was blocked on OPEN-1 — now closed). | Founder |
| M-6 Docker-layout startup verification | **SATISFIED 2026-11-21:** the RC-2 `_ROOT` Docker-layout bug is fixed on PR #17 (`deadc91`); full API 315/2/0, E2E 39/39 as `ap_invoice_app`, production image built + started locally with `/health` ok and the restricted role confirmed; the new `docker-smoke` CI gate is GREEN on the PR (run 44813285251) and runs on every PR touching `apps/api/**` and every push to `main`. **RELEASED 2026-11-21:** PR #17 merged as `804e36f` (tree == `deadc91` tree, exact); post-merge CI green on both workflows (CI 44875341925, Docker smoke 44875341913); Render deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` live, `/health` ok. **Limitation:** making it a *blocking* required check needs GitHub branch protection, unavailable on a free private repo (403) — founder decision (Pro upgrade or public repo); founder declined a GitHub upgrade in the 2026-11-21 release approval. Until then it is mandatory by release procedure: every release package must cite its run ID and conclusion. **2026-11-22 update:** P1 extended the `docker-smoke` trigger with 5 paths (migrations, `db-migrate.sh`, app-role SQL, `pyproject.toml`, `uv.lock`) — parse-validated only, no CI run; web-only releases still trigger no Docker evidence (C-17/B-07). | Agent (done); Founder (branch-protection decision) |

## Gates that block the first paid pilot (P2/P3)

| Gate | What clears it | Who |
|---|---|---|
| C-1 Currency policy | Formal policy: which currencies, who converts, at what rate, who approves. **2026-11-22 update:** P2's `FINANCIAL_POLICY_OPTIONS.md` is the options paper (8 decisions with proposals); the policy itself is still undecided. | Founder |
| C-2 Credit-note workflow | Separately specified workflow for zero/negative totals. **2026-11-22 update:** policy paper decision 1 proposes (a) separate approval chain; still undecided. | Founder |
| C-3 Price | Founder sets a price (discovery framework ready; none exists). **2026-11-22 update:** P3's `PRICING_MODELS_COMPARED.md` compares 5 hypotheses + 6 models; no price set. | Founder |
| C-4 Pilot terms | DPA / privacy / retention / deletion terms; pilot agreement. **2026-11-22 update:** P3's drafts exist (DPA starter, privacy draft, retention + deletion proposals) — all DRAFT, all needing professional review; nothing approved. | Founder |
| C-5 Customer evidence | Founder leads discovery interviews; findings recorded in the scorecard. **2026-11-22 update:** still 0 interviews. P3 extended the kit (guide, recruitment criteria, qualification scorecard, notes template); `EVIDENCE_TRACKER.md` stays empty. | Founder |
| C-6 First target ERP | Chosen from interview evidence (no vendor assumed). **2026-11-22 update:** unchanged — no interviews, no choice. | Founder |
| C-7 Notification settings | Netlify / Render / Supabase alerts confirmed (only GitHub's are verified). **2026-11-22 update:** P3 wrote `NOTIFICATION_SETTINGS.md` (recommendations only); confirmations still owed. | Founder |
| C-8 GitHub 2FA | Enabled before 2026-12-08. **2026-11-22 update:** P3 wrote `GITHUB_2FA_CHECKLIST.md`; 2FA itself not done (founder-side). | Founder |
| C-9 Monitoring lateness | 18:17 UTC slot observed; remedy applied if the pattern continues. **2026-11-22 update:** P3 documented limits + manual-dispatch fallback; remedy (D-11) still not applied. | Founder (PR route) or agent (toggle) |
| C-10 Old Render service | Fate of failed `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) decided. **2026-11-22 update:** P3 wrote a read-only deletion recommendation (delete after two checks; deletes nothing); decision still owed. | Founder |

## Founder decisions from the 27% program (FD items)

| Item | Owner | Action | Cost | Risk if not done | Acceptance criteria |
|---|---|---|---|---|---|
| FD-P0-1 "Rejection is final" semantics | Founder | Approve the implemented behaviour (remaining exceptions stay decidable; invoice outcome held at `rejected`) or the stricter alternative (409 on any decision for a terminal invoice's open exceptions) | $0 | Stricter alternative strands open exceptions in the queue; unapproved behaviour ships on the next merge | Written decision recorded in the release package |
| FD-P0-2 HttpOnly SSR cookies | Founder | Approve the SSR hardening as a follow-up (design + E2E pass) or defer | $0 now; L effort if approved | Session tokens stay JS-readable (K-1); XSS can steal a live session | Decision recorded; if approved, a scoped design + tests |
| FD-P0-3 Nonce-CSP spike | Founder | Approve the spike (middleware + `headers()` + Report-Only rollout + production-build E2E) or keep the interim CSP | $0 now | Interim CSP keeps `'unsafe-inline'`; no nonce protection | Decision recorded; if approved, a spike branch + production-build verification |
| FD-P0-4 Credit-note workflow | Founder | Specify the workflow (see C-2 / policy paper decision 1) | $0 | Zero/negative totals stay fail-closed for all roles incl. admin; a customer with credit notes cannot use the product | A specified workflow doc + decision-guard tests mirroring the F1 tests |
| P1 F1 follow-up (OPEN-1) | **CLOSED with OPEN-1 (2026-11-22):** Option A implemented + verified green on `8dcb9a9`. | $0 | — | Done (see OPEN-1 above) |
| P1 R1 fix ownership | Founder/coordinator | Assign the invoice-row lock fix in `decide_exception` (P0's file) | $0 | Concurrent approve + reject can end `approved` despite a rejection (medium; needs two approvers at the same moment) | Fix merged + a concurrency test that reproduces the race deterministically |
| P1 R2 upload buffering | Agent (owner of `api/invoices.py`) | Chunked read / Content-Length pre-check, keeping the service check as defence in depth | $0 | Multi-hundred-MB uploads exhaust memory before the size check | Test: oversize rejected with bounded memory + existing oversize test still passes |
| P1 R3 pool starvation | Founder/coordinator + agent | Design review: split the upload so the connection is released during extraction | $0 | 5 concurrent uploads block every other request incl. `/health` (demonstrated by probe) | Design approved + probe re-run showing the 6th request no longer 500s |
| P1 R4 422 envelope | Agent (owner of `main.py`) | `RequestValidationError` handler mapping to the standard envelope (`VALIDATION_ERROR`) | $0 | Clients see a non-envelope 422; 422 bodies echo submitted values (C-08) | Test asserting envelope shape + no echoed sentinel values |
| P1 R5 `render.yaml` gate | Founder | Provide a Render-access validation route (or accept no gate) | $0 | A bad `render.yaml` value breaks the deploy with no gate catching it | A validation step that runs (CI or founder check) |
| DOCS S-01 hardcoded superuser password | Founder | Authorize moving the literal to `.env` (touches `db-start.sh`, `db-migrate.sh`, Makefile, recovery docs) or accept it as local-only | $0 | A credential stays in the tracked repo (local-only cluster) | Decision recorded; if moved, scripts + docs updated and the recovery path re-verified |
| DOCS S-09 fresh-cluster `initdb` | Founder | Authorize validating the scratch-cluster procedure and writing it into SETUP.md, or accept the gap | $0 | A new developer cannot set up from the docs alone on a fresh machine | Validated procedure in SETUP.md, or an accepted-gap note |
| Coverage gates stages 2–3 | Founder | Set the floor policy (Stage 2 warn-only: API ≥ 85%, web app/lib/components stmts ≥ 80%, per-module floors on `exceptions.py`/`invoices.py`/`audit_log.py`; Stage 3 fail CI) | $0 | Coverage decays unnoticed; the 89%/79.88% figures become stale | Policy recorded; gate implemented + CI run proving it fails below the floor and passes at it |
| P2 OCR limitations | Agent (follow-up) | Run RapidOCR variant-2 (~6 min quiet VM); re-run Tesseract `layout_standard-2`; fix the RapidOCR report header ("n=2" → n=1) | $0 | No cross-engine faulty comparison; one Tesseract cell has no result; the header mislabels the run | Completed eval addendum with both engines on both variants |
| D-09 Password-reset + MFA scope | Founder | Scope: reset flow yes/no; MFA required/optional/for whom | $0 now; M effort if approved | A pilot user who forgets a password has no self-service recovery; approver accounts have password-only protection | Scope note; if approved, E2E reset + MFA tests |
| D-10 JWT revocation vs SSR | Founder | Choose: revocation list vs SSR vs accept the 1 h window (documented) | $0 now; L effort if approved | A stolen token stays usable for up to 1 h after sign-out with no kill switch | Decision recorded; if approved, revocation test or SSR test |
| D-11 Monitoring remedy | Founder | Choose the remedy (PR re-save or Actions toggle) and apply/approve it; then a 1-week adherence log | $0 | "Monitored" stays overstated; the pilot can be down for hours with no alert | Post-remedy observation window (next 6–12 slots) recorded |
| D-13 Old Render service | Founder | Delete or keep `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) after P3's two checks | $0 | Stale failed service invites misdirected redeploys | Decision recorded; production deploy verified unchanged afterwards |
| D-14 Notification settings | Founder | Confirm Netlify/Render/Supabase settings (P3's checklist) | $0 | A failed deploy, down DB, or limit breach goes unnoticed | Settings read-back recorded per platform |
| D-15 Hosted session-expiry check | Founder | Perform or authorize the hosted check (sign in → force expiry → probe protected route + API); B-02/B-11 ride in the same session | $0 | Sessions may never effectively expire on hosted (B-01, P0) | Recorded check with timestamps + the 5 regression tests merged (C-04) |
| D-16 Supabase Pro $25/mo | Founder | Approve $25/mo Pro, or direct the manual-backup + local-scratch alternative (with its honest limitation recorded) | $25/mo if approved; $0 otherwise | No scratch target exists (2/2 free slots used) — the hosted restore drill has nowhere to run; no automatic backups | Decision recorded; if Pro, the drill runs on the scratch project |

## E-blockers (customer / third party)

| Item | Owner | Action | Cost | Risk if not done | Acceptance criteria |
|---|---|---|---|---|---|
| E-01 Interviews (10 + 5) | Founder | Conduct the interviews; findings recorded in the validation tracker (prospect IDs only) | Founder time | Every commercial claim stays a labeled hypothesis; no evidence for who buys, at what price, for which ERP | 10 + 5 interviews recorded; tracker no longer empty |
| E-02 First paying customer / paid pilot | Founder + customer | Sign the first pilot (one company, one approver, up to two clerks, four weeks; DPA + retention in place; backup verified first) | Pilot fee (founder-set) | No revenue; the 58% path figure stays arithmetic, not progress | Pilot acceptance criteria (P3 doc) verified at pilot end |
| E-03 First target ERP | Founder | Choose from interview evidence (no vendor assumed) | $0 | Building any real adapter first risks building the wrong one | Choice recorded with the evidence behind it |
| E-04 Real ERP integration | Founder + provider | Provider sandbox access; adapter behind the existing interface; sandbox contract tests; reconciliation procedure | L–XL effort | Posting stays mock-only; approvals produce a mock draft_id, not a real ERP draft | Sandbox contract tests green (replay, mismatch, timeout, reconcile) |
| E-05 Hosted OCR | Founder | Pick a deployment option (accept text-layer-only hosted; separate OCR worker; paid Render tier; OCR API) | $0–paid tier | A scanned invoice uploaded to the pilot extracts nothing — the demo cannot show OCR quality to a prospect with paper scans | Hosted OCR smoke: one scanned synthetic invoice, recall spot-check |
| E-06 Supabase free-tier slot | Founder | See D-16 | See D-16 | The drill has nowhere to run | A scratch project exists |
| E-07 GitHub schedule reliability | GitHub (platform) | Accept best-effort + manual fallback, or direct an external-cron alternative | $0 | Monitoring schedule cannot be made reliable by any code change | Decision recorded (accept or external cron) |
| E-08 Real-invoice validation | Founder + pilot customer | Draft the real-data eval protocol (consent, anonymization, labeled spot-check set); run it on the pilot's first N invoices | S effort (protocol draft) | Every quality number stays synthetic-fixture-only; real invoices will be messier | Protocol executed at pilot time; recall/FAA measured on real invoices |

## C-items left from the GAP matrix (implementable engineering)

| Item | Owner | Action | Acceptance criteria |
|---|---|---|---|
| C-01 Merge PR #8 (OCR branch) + re-verify | Founder (approval) + agent | Merge naming the exact head; resolve the known `ocr.py` conflict (mechanical keep-both); re-run the RW eval + full API + E2E smoke on the merged tree | RW recall ≥ 0.95, FAA 0.0, on the merged tree |
| C-04 Merge session-expiry tests | Founder (approval) + agent | Draft PR, CI, merge commit (not squash) into the next justified release | 5 specs pass locally (stub) + CI smoke unaffected |
| C-05 Settings tolerance validation | Agent | Range-validate tolerances server-side + tests + API.md | Negative/zero/huge/valid cases tested |
| C-06 Audit logging (downloads/exports/failed logins) | Agent | Add the three audit events via `write_audit`; no PII in payloads | Integration tests assert one event per action + chain intact |
| C-08 422 echo (see also R4) | Agent | Validation-error handler without echoed values | Sentinel values absent from 422 bodies |
| C-09 Coverage gate (see also stages 2–3) | Founder (policy) + agent | `fail_under` + CI step + narrowed web include | CI run proves fail-below / pass-at |
| C-10 Ruff format drift (26 files) | Agent | One formatting-only commit + `ruff format --check` in `make lint`/CI | Full API suite green after the format commit |
| C-11 OCR eval residuals | Agent | Score subtotal/currency/PO as fields; duplicate recall on the RW set; Tesseract PSM tuning; PRICE_ABOVE_PO recall from 0.5 | Eval re-runs (RW + V1) with the new fields scored |
| C-12 Stale deploy/ops docs | Agent | Fix `render.yaml` (service name, hosting note) + RELEASE_CHECKLIST §6 (API-first order) + release-sequence monitoring note | YAML re-parse clean; docs name the real services |
| C-13 Stale product docs | Agent | Focused corrections: PRD/DESIGN hosting + OCR answers, RULES §10, PLAN.md item 1, PROGRESS.md status | No settled/false claims remain in the six files |
| C-14 Explainer checkpoint | Founder (choice) + agent | (a) Correct the architecture doc, or (b) build a real explanation-review step | Doc accurate, or pending-explanation state tested |
| C-15 Upload size check ordering (see also R2) | Agent | Content-Length pre-check / capped streaming reader | Oversize rejected with bounded memory |
| C-16 Audit-payload completeness (see also B-08) | Agent | Add total + currency (+ limit) to `exception_decided` payloads; record that backfill is impossible for past events | Integration test asserts payload fields; `verify_chain` still passes |
| C-17 `docker-smoke` trigger (web-only) | Agent | (a) Run on every push to `main` regardless of paths, or (b) an image-identity check job; record the choice | A web-only test push/merge proves the job runs + CI green |

## What is NOT a gate

- The `chore/session-expiry-test` merge (next justified
  release, merge commit not squash) — deferred by decision,
  not blocking.
- The `netlify.toml` ignore rule — deferred as a future
  improvement; must never suppress real app changes.
- PR #3 (project assessment) — stays open and separate; it is
  a record, not a release.
- The `docs/validation-kit` merge — stays unmerged; the kit is
  used from its branch.
- OPEN-1 was ruled (a) approved terminal on 2026-11-22 and the
  affected FULL API suite was re-run green on the new head
  (`8dcb9a9`, 346/3/0) before any green claim — the (b) option is
  now a rejected alternative, recorded in ADR-0008.
- The docs candidate's green battery does not transfer to any other
  tree: a merge that changes the tree (conflict resolution, rebase)
  needs its own verification on the new head.
