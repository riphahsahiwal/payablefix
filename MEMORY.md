# MEMORY: Decisions, Lessons, Gotchas

_Append-only. Newest first within each section. Date every entry._

## Decisions
| Date | Decision | Reason |
|---|---|---|
| 2026-11-14 | First flagship = AP Invoice Exception Agent | Best mix of income potential, agentic-AI portfolio signal, and feasibility on current hardware |
| 2026-11-14 | SAD-MPATI not finalised; keep this project independent but reuse audit/eval patterns later | FYP decision pending |
| 2026-11-14 | Supabase free + Vercel for hosting | User preference; all-free stack |
| 2026-11-14 | LLM: hosted free tier (synthetic only) → Ollama → rules-only | Free, resilient, hardware-aware |
| 2026-11-14 | Mock ERP first; ERPNext in v2 | Avoid integration risk in MVP |
| 2026-11-14 | Not an FBR integrator; no transmission in MVP | Licensing and scope |
| 2026-11-14 | Recommended project-local agent tooling: Superpowers; Supabase, LangChain/LangGraph, PaddleOCR and Vercel skills; Context7, local Supabase and Playwright MCP | Reusable coding workflows and current docs; installation and verification remain pending in the target agent environment |
| 2026-11-14 | Bootstrap outcome: 14/14 skills installed at project scope (`.agents/skills/`); scaffold passes `make ci`; v1 migration written but NOT applied (Docker daemon blocked); Superpowers pending (no `muse` CLI here); Context7 handshake unverified; GitHub/Figma OAuth pending | Verified live 2026-11-14 — see `docs/agent-setup-report.md` for the PASS/FAIL/BLOCKED table |
| 2026-11-15 | ADR-005: public demo is text-layer only on Render free tier; OCR worker deferred to a founder decision on a ≥1 GB free host | RapidOCR peak RSS 652 MB bare / 693 MB in-app exceeds the 512 MB free tier — see `docs/adr/0005-worker-hosting.md` |
| 2026-11-15 | Final validation green, NOT production-ready: nothing deployed; founder steps outstanding (hosted Supabase, JWT secret, dashboard secrets, blueprint apply, OCR-worker host, deploy approval) | Full numbers in `docs/final-validation-report-2026-11-15.md` |
| 2026-11-15 | Product-hardening phase complete; validation re-run green (API 174 passed/1 skipped, E2E 18/18, evals pass, build exits 0) — still NOT production-ready, nothing deployed | Full numbers + limitations + founder decisions in `docs/hardening-report-2026-11-15.md` |
| 2026-11-15 | Tesseract beats RapidOCR on the frozen scans (lines 16/16 vs 15/16, 148 MB vs 652–693 MB peak RSS) and is wired as `OCR_ENGINE=tesseract`; production OCR readiness NOT claimed until tested on diverse real-world documents | Measured in `eval/compare_ocr.py`; see `docs/ocr-comparison.md` |
| 2026-11-15 | Security review: app connects to Postgres as superuser, which bypasses RLS — isolation currently rests on app-level scoping (tested). Pilot fix: non-superuser app role + FORCE RLS; MCP store must set an RLS context first | `docs/security-review.md` finding A; `scripts/db-create-app-role.sql` |
| 2026-11-15 | Phase 2 P1: RLS enforced by app role `ap_invoice_app` + FORCE RLS on all 20 tenant tables; DELETE scoped to `{invoice_lines, exceptions, match_results}`; MCP service user has an unusable password; `auth.uid()` fixed for the empty-claims pooled-session bug | Migrations `20261115130000/1`; `tests/integration/test_rls_app_role.py` 12/12 |
| 2026-11-15 | Phase 2 P2: hosted auth is Supabase Auth (HS256 via secret + ES256/RS256 via JWKS); stub refused in hosted envs; verified with locally signed tokens — no live Supabase project exists yet | `apps/api/src/ap_invoice/supabase_auth.py`; 15 unit + 12 integration tests |
| 2026-11-15 | Phase 2 P3: Docker image build-verified via buildah (chroot isolation); plain `docker build`/`run` cannot execute on this VM — the sandbox blocks setns(2), proven empirically (nsenter -m fails EPERM as root with CAP_SYS_ADMIN) | `apps/api/Dockerfile`; build logs `_bootstrap-logs/p2-buildah-build*.log` |
| 2026-11-15 | Phase 2 P4: pilot ops — env validator, users template, scheduled backup (daily 02:00, 7 daily + 4 weekly); accessibility review done (2 findings fixed, zero axe violations at any impact); observability review (no application logging — recommendation, not implemented) | `scripts/validate-pilot-env.sh`, `scripts/backup-scheduled.sh`, `docs/accessibility-review.md`, `docs/observability-review.md` |
| 2026-11-15 | Phase 2 P5: OCR safety — pilot stays text-layer; scans go to manual entry (status `failed` + audit event); fail-safe probe under Tesseract: 0 false auto-approvals on the 98-case RW set; real-document eval harness ready, no real document used | `docs/ocr-safety.md`, `eval/run_real_docs.py` |
| 2026-11-15 | Phase 2 COMPLETE + final validation (~15:55 PKT): lint 0; API 218 passed / 1 skipped (paddleocr); web 30; eval v1 all gates pass; eval-rw Tesseract FAA 0.0, overbilling recall 0.75, `reason_checks_pass` gate FAILED (1 false-positive TAX_MISMATCH + 2 vendor misreads — safe direction, gate NOT loosened, OCR stays not production-ready); E2E 20 passed (first attempt 2/20 — `pnpm build` while `next dev` ran corrupted `.next`, all `/_next/static/*` 404; fixed by killing servers + `rm -rf .next`, recorded in AGENTS.md); `pnpm build` 0. VM replacement ~15:09 killed two runs; Postgres/Tesseract reinstalled from the local apt cache, no data lost. Report `docs/phase2-report-2026-11-15.md`. Pilot waits on founder decisions. | Commits `a46f62f`–`f6573ad` (+ report batch) |
| 2026-11-15 | Phase 3 pilot-blocker work COMPLETE + final validation (~17:20 PKT): web login on Supabase Auth (code + 15 Vitest tests; live verification owed); `render.yaml` APP_ENV `pilot` + `prod` as a hosted guard alias (finding G closed); structured JSON logging with request IDs (11 tests; finding H closed); screen-reader tree/Tab/200%-zoom/reflow checks 13/13 (4 real reflow defects fixed). Final validation: lint 0; API 232 passed / 1 skipped; web 45; eval v1 all gates pass; eval-rw Tesseract FAA 0.0, overbilling recall 0.75, `reason_checks_pass` FAILED (same 3 false positives as Phase 2 — gate NOT loosened); E2E 32 passed (first full run 28/32 on fixture re-upload duplicates, then 31/32 on a flaky swallowed click, then 32/32); `pnpm build` 0. Item 5 (hosted validation) BLOCKED on founder access. Checklist `docs/founder-approval-checklist.md`. | Commits `4616a53`, `dc57a0b`, `815cede`, `9ed35cc` (+ this batch) |

## Lessons learned
- 2026-11-14: Vercel skill names in the bootstrap draft were wrong — the repo names them `vercel-react-best-practices` / `vercel-composition-patterns`, not `react-best-practices` / `composition-patterns`. `npx skills add --list` shows the real names; SETUP.md and AGENTS.md now carry the corrected names.
- 2026-11-14: PaddleOCR's full repo clone is cancelled by the skills CLI (too large). Sparse-clone only `skills/` (`git clone --depth 1 --filter=blob:none --sparse`, `git sparse-checkout set skills`) and install from the local checkout; the 760K sparse checkout is kept under `_bootstrap-logs/paddleocr-src/` because `skills-lock.json` records it as the source.
- 2026-11-14: `uv sync` with an editable package fails in this VM — the isolated build cannot fetch `hatchling`. Fix used: `[tool.uv] package = false` + `PYTHONPATH=src` for running/testing the API (recorded in `apps/api/pyproject.toml`).
- 2026-11-14: Docker CLI installs fine on Ubuntu 24.04 (`apt install docker.io`), but `dockerd` cannot start in this VM — no `NET_ADMIN`, iptables NAT chain creation is denied. Docker-dependent steps (local Supabase, integration tests, Supabase MCP) must run on a machine with working Docker.
- 2026-11-14: `eslint-config-next` 15.5 exports legacy `{ extends }` objects, not flat-config arrays, and its ESM subpath imports fail under pnpm + Node 24. The working setup is a CommonJS `eslint.config.js` using `FlatCompat` from `@eslint/eslintrc`, with `next-env.d.ts` ignored.

- 2026-11-15: audit-chain hash formula must be ONE formula everywhere. The MCP store hashed only the inner payload while `write_audit`/`verify_chain` hash the full envelope (DATABASE.md §4) — any MCP read broke the verify endpoint. Fixed in `store._audit_tool_call`; the MCP test now verifies with the contract formula over ALL rows. It only surfaced in the full suite once the security tests added API-written rows — audit tests must run in the full suite, not alone. The MCP fixture never truncates the audit table, so stale pre-fix rows linger across manual runs.
- 2026-11-15: VM replacement wipes system packages + OS users, not just `/var/lib/postgresql`. Recovery: `apt-get install postgresql-16` (16.15, same as the cluster) + `chmod 711 /home/hatch` so the postgres user can traverse it, then `scripts/db-start.sh`. Also: after any pytest run, `db-start.sh` exits 3 on the test DB (conftest recreates `auth.users` without recording it) — `make db-reset` restores consistency before E2E.
- 2026-11-15: OCR row joins: a row cut mid-cell (trailing `|`) and a bare `SKU` header cell merging into the first data row both silently lose lines. `_join_split_rows` now handles both; line accuracy 0.8906 → 0.9271 on the RW set.
- 2026-11-15: a phase's own edit can regress a distant path — the priority-1 correction edit orphaned `DuplicateFileError.__init__`, so every duplicate upload 500'd; it was caught only by the priority-4 concurrency tests, not by the correction tests. Lesson: cross-cutting tests (duplicates, concurrency) must run after every edit, not just at the end of a phase.
- 2026-11-15: E2E audit test failed twice with the upload already 202'd — the first navigation to `/invoices/[id]` after a fresh `next dev` start (or after editing that page) cold-compiles the route (~8.6s on this VM), beating the 10s `toHaveURL` timeout. Diagnosed from the Playwright trace (POST 202, RSC 200 after 8.6s, URL flip just past the timeout). Fix: 30s timeout in `e2e/helpers.ts::uploadInvoice` with a comment; verified 18/18 on a cold `.next` cache. Do not "fix" it back to 10s.
- 2026-11-15: never `pkill -f <pattern>` — the pattern matches the calling shell's own command line and SIGTERMs it. Kill by port (`fuser -k <port>/tcp`) or by PID.
- 2026-11-15: E2E fixture PDFs are regenerated per run with a new ReportLab CreationDate — they show dirty in git after every run. Revert them (`git checkout -- apps/web/e2e/fixtures/`); the generator is the source of truth.
- 2026-11-15: a committed `SET LOCAL` leaves `request.jwt.claims` as the EMPTY STRING `''` for the rest of a pooled session — `RESET` and `set_config(NULL)` do NOT clear it. Any `auth.uid()` (or policy) reading it must guard with `nullif(..., '')`, or every RLS check on that connection 500s. Found when FORCE RLS exposed it; fixed in migration `20261115130001`.
- 2026-11-15: after any pytest run, `db-start.sh` exits 3 on the test DB (conftest recreates `auth.users` without recording it) — `make db-reset` restores consistency before E2E. **STALE since P1:** conftest now records `public.schema_migrations`, so `db-start.sh` exits 0 after a pytest run; `make db-reset` is no longer needed for that. The AGENTS.md gotcha still says exits 3 — update it (docs pass, Phase 2).
- 2026-11-15: plain `uv sync` prunes dev extras (pytest AND paddleocr disappeared mid-task). Restore with `uv sync --all-extras` (what `make setup` runs).
- 2026-11-15: dockerd runs on this VM with `--iptables=false --bridge=none` + a data-root under `~/workspace`, but containers cannot start: the sandbox blocks the setns(2) syscall runc needs (`nsenter -m` fails EPERM even as root with CAP_SYS_ADMIN). Build images with `buildah --isolation=chroot --storage-driver vfs` instead. Daemon registry pulls fail on Go TLS through the egress proxy — fetch layers with curl via the registry API (resumable, sha256-verified) and `docker import`.
- 2026-11-15: the eval runner crashed with `TypeError` on a dataset with no duplicate/overbilling cases (`None >= 0.98`). Recall gates now report "n/a" for missing fault families — never a vacuous pass, never a crash. A founder-provided real-doc set may legitimately contain neither.
- 2026-11-15: VM replacements wipe apt packages (Tesseract 5.3.4 was gone when P5 needed it) — reinstall with apt before re-running OCR work; the RW report's engine is not recorded, so re-run the eval under a known engine before quoting its numbers.
- 2026-11-15: `tests/unit/conftest.py` adds the repo root to `sys.path` (so unit tests can import `eval.*`); the integration conftest does NOT. An integration test importing the generator must insert `ROOT` (from `.conftest`) into `sys.path` itself.
- 2026-11-15: E2E fixture files may each be uploaded only ONCE per run — a second upload of the same file is a duplicate (409, correct app behaviour) and the helper's `toHaveURL` times out. New specs must use fresh fixtures: the generator now renders 11 (`COUNT = 11`, clean-8..clean-11 for the Phase 3 a11y specs). When a full-suite run fails only on `toHaveURL` after `uploadInvoice`, check fixture reuse first.
- 2026-11-15: a Playwright click can be swallowed without error when React Query replaces the clicked node mid-click (audit.spec failed once: click landed, URL never changed). A visibility wait before the click is not enough — retry the click (re-resolving the locator) until `waitForURL` succeeds, up to 3 attempts. Fixed in `e2e/helpers.ts::openExceptionFromInvoice`.
- 2026-11-15: reflow at 320px — three separate CSS traps, all fixed: (1) tables need `.table-wrap { overflow-x: auto }` (WCAG 1.4.10's data-table exception); (2) `.main { margin: 0 auto }` disables flex stretch in a column flex container, so the main sized to fit-content (549px) — needs an explicit `width: 100%`; (3) grid items default `min-width: auto`, so a long select option or a wide table forces its track wider than the viewport — `.grid-2 > *, .grid-3 > *, .split > * { min-width: 0 }`. The invoice detail page needed the `.split` half (its Extracted-fields card is a `.split` item). Also `.mono { overflow-wrap: anywhere }` so the 64-char file hash breaks inside narrow cards.
- 2026-11-15: probing a previous run's invoice by ID 404s — every Playwright run re-seeds the dev DB (`global.setup.ts` runs `make seed`). Reproduction must happen inside one session; a probe that only waits for `networkidle` can measure the loading/error state (no invoice data rendered yet) and falsely pass — wait for the content (e.g. the SHA text) instead.
- 2026-11-15: Playwright 1.65 removed `page.accessibility` — use `page.ariaSnapshotJSON()` for accessibility-tree audits. `status`/`alert` live regions get an empty computed accessible name; assert on their text, not their name.

## Known gotchas & quirks (pre-identified, verify)
- Agent skills and MCP configuration are host-specific; a written config is not proof of connectivity. Complete OAuth/restart steps manually where required and verify each server.
- Keep developer MCP servers separate from the product's tenant-scoped, read-only `ap-agent-mcp`; never share service-role or production credentials.
- Vercel serverless may not fit PaddleOCR/model weights → separate worker (ADR-005).
- Supabase free projects can pause when inactive and may lack point-in-time backups: keep nightly dumps and a demo video.
- Free LLM tiers may use submitted data and have rate limits: synthetic data only.
- 2 GB VRAM: local LLMs run mostly on CPU; keep Ollama for narrow tasks.

## Failed approaches
_(format: Tried X → failed because Y → instead we did Z)_

## Third-party bugs & workarounds
_(none yet)_

## Tech debt list
| Item | Impact | Plan |
|---|---|---|
| Urdu-English OCR unbenchmarked | Unknown accuracy on local docs | v2 benchmark |
| No SSE; polling only | Slight UX lag | v2 |
| Single worker | Throughput limit | acceptable for demo |

## User / stakeholder preferences
- Everything free-tier where possible.
- Portfolio goal: agentic AI engineer; show evals, guardrails, HITL, MCP.
- Wants markdown docs kept in sync with code.
