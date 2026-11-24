# Final Test Verification — Gate G (PayableFix pre-release)

**Branch:** `work/preflight-gate-g` (worktree `~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-g`)
**Date:** 2026-11-23 (PKT). Verifier: Gate G worker (subagent, coordinator session `7fa5b153`).
**Wave 4 (FINALDOCS, 2026-11-24):** updated in place on
`work/fr40-finaldocs` — the Wave 3 mandatory final battery on the
exact tree `4d21cad` / `e4ba3cde…` is added as §11. No test was
re-run in Wave 4 (Rule B: the battery is done). §§1–10 are the Gate G
record on `4eab8b7` / `60db429`, unchanged.

## Trees tested

| Tree | HEAD | Tree hash | What ran on it |
|---|---|---|---|
| Battery tree (canonical release tree) | `4eab8b7` (`4eab8b700bdc5892c758241d1a509b216705992f`) | `dbdb344d7440646ac69aef104cac67968b4412fa` | Full battery: API suite, web, E2E, ruff/mypy/secret-scan/audits, Docker, migration compat, recovery drills |
| Fix commit (Gate G fixes, §G-01 + EXE001 + format nit) | `60db429` (`60db429aa23bacd0a7224b1a732c2b88a74ce99d`) | `bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab` | Affected-area re-verification only (see §7) |
| Record commit (this file) | — (record-only, no code) | — | — |

The battery tree is `ae0e757` + Gate B (migration `20261123120001_membership_lookup_revoke_anon.sql` + 14 tests + registration) + Gate C (monitoring two-value allowlist + 7 tests) + integration record. The prior candidate `ae0e757` / tree `a61139be…` is superseded and was NOT tested here.

**Main is unchanged:** `main` is still `23d622d` (`23d622dcf420fc082e3dcc7e449a59366febf4d6`), verified first and last. Nothing merged, deployed, or spent. **Hosted CI has NOT run on this tree — do not report it as green.**

## Verdicts per area

| Area | Verdict | Headline |
|---|---|---|
| A. API / database (full suite) | **PASS** | 500 passed / 2 skipped / 0 failed / 0 errors, 48:23, exit 0 |
| B. Frontend (vitest / tsc / eslint / build) | **PASS** | vitest 145/145 (23 files); tsc 0 errors; eslint 0; `pnpm build` exit 0, 11 routes |
| C. E2E (full suite) | **PASS** | Run 2: 57/57 in 27.0m, exit 0 (run 1 interrupted by a runtime restart — see §3) |
| D1. Ruff / mypy | **PASS** (with dispositions) | `ruff check src tests` exit 0; `ruff format --check` exit 0 after fix; mypy 0 issues / 42 files |
| D2. Secret scan (CI `secrets` job patterns) | **PASS** | No matches, exit 0 |
| D3. Dependency audits | **MIXED** | pip-audit PASS (no known vulnerabilities); npm audit **BLOCKED** (egress proxy denies the audit endpoint — not a PASS) |
| D4. Docker (buildah) | **PASS after fix** | Build exit 0; fail-closed exit 1 + guard; healthy /health ok; app-role confirmed; monitoring assertion **FAILED on 4eab8b7 (G-01), fixed in 60db429 and verified live** |
| D5. Migration compatibility | **PASS** | All 9 migrations apply cleanly in order on an empty scratch DB; re-run idempotent; Gate B 14/14 + B-04 health 2/2 in the full suite |
| E. Recovery (backup + restore drills) | **PASS** | Both drills exit 0; 9 migrations; 21 tables; 21 policies; audit chain intact (137 events); RLS ALL PASS |
| Overall (code tree 60db429) | **PASS with the §7 caveat** | One genuine defect (G-01) found on 4eab8b7, fixed in 60db429 with affected-area re-verification. Full-suite evidence is on 4eab8b7; the fix commit changed no production code, so no full re-run was done (see §7). |

Log directory for every run below: `~/workspace/preflight-final-logs/gate-g/` (log numbers cited inline).

---

## 1. API / database — full suite (log `02a-api-full.log`, junit `02a-api-full-junit.xml`)

Command (under `flock ~/workspace/preflight-test-lock`, `PYTHONPATH=src`, `TMPDIR` under the worktree):
`apps/api/.venv/bin/python -m pytest -q -rs` over the whole `apps/api/tests`.

**Result: `500 passed, 2 skipped, 477 warnings in 2903.88s (0:48:23)`, `PYTEST_EXIT=0`. Zero failures, zero errors.**

Per-file counts (from the junit XML; unit + integration files with the same module name are combined):

| File | Passed | Skipped |
|---|---|---|
| test_agent_explainer | 18 | 0 |
| test_audit | 6 | 0 |
| test_audit_events_c06 | 7 | 0 |
| test_audit_payload | 3 | 0 |
| test_auth_supabase | 12 | 0 |
| test_concurrency | 8 | 0 |
| test_config | 19 | 0 |
| test_corrections | 6 | 0 |
| test_cumulative_matching | 4 | 0 |
| test_db_role | 4 | 0 |
| test_decision_guards | 20 | 0 |
| test_erp_24pct | 9 | 0 |
| test_erp_adapter_c07 | 4 | 0 |
| test_erp_p7 | 7 | 0 |
| test_erp_posting | 11 | 0 |
| test_eval_runner | 12 | 0 |
| test_extraction_ocr | 28 | 1 |
| test_extraction_pdf | 10 | 0 |
| test_extraction_text | 5 | 0 |
| test_extraction_timeout | 5 | 0 |
| test_gateb_membership_lookup | 14 | 0 |
| test_health (root) | 1 | 0 |
| test_health_b04 | 2 | 0 |
| test_invoice_flow | 30 | 0 |
| test_logging | 11 | 0 |
| test_login_timing_n06 | 2 | 0 |
| test_matching | 33 | 0 |
| test_mcp_server | 13 | 0 |
| test_money (root) | 4 | 0 |
| test_monitoring_workflow | 7 | 0 |
| test_p0_adversarial | 26 | 0 |
| test_p1_reliability | 7 | 0 |
| test_p6_security | 6 | 0 |
| test_pool_starvation_n04 | 1 | 0 |
| test_reliability | 15 | 0 |
| test_render_blueprint | 2 | 0 |
| test_rls | 5 | 0 |
| test_rls_app_role | 15 | 0 |
| test_sec_financial_adversarial | 20 | 0 |
| test_sec_option_a | 24 | 0 |
| test_security | 9 | 0 |
| test_session_security | 3 | 0 |
| test_settings_validation | 9 | 0 |
| test_storage | 16 | 0 |
| test_storage_supabase | 4 | 1 |
| test_supabase_auth | 15 | 0 |
| test_upload_precheck | 5 | 0 |
| test_validation_errors_c08 | 3 | 0 |
| **Total** | **500** | **2** |

Area rollups (by file; a file is counted once in its primary area):
- Security adversarial: `test_p0_adversarial` 26 + `test_sec_financial_adversarial` 20 + `test_security` 9 + `test_sec_option_a` 24 + `test_p6_security` 6 = **85/85**.
- Approved-invoice terminal-state / decision guards: `test_decision_guards` 20 + `test_corrections` 6 = **26/26**.
- Financial authorization: `test_sec_financial_adversarial` 20 (also in adversarial) + approval-limit/SoD cases inside `test_invoice_flow` 30 = covered, **0 failures**.
- Cross-tenant: `test_rls` **5/5**.
- Restricted-role RLS: `test_rls_app_role` 15 + `test_db_role` 4 = **19/19**.
- Membership lookup (Gate B 14 + P6 3): `test_gateb_membership_lookup` **14/14**; the P6 3 are the integration half of `test_p6_security` (6 combined unit+integration).
- Concurrency: `test_concurrency` 8 + `test_pool_starvation_n04` 1 = **9/9**.
- ERP posting: `test_erp_posting` 11 + `test_erp_p7` 7 + `test_erp_24pct` 9 + `test_erp_adapter_c07` 4 = **31/31**.
- Idempotency: cases inside `test_invoice_flow` (30) — **0 failures**.
- Audit chain: `test_audit` 6 + `test_audit_events_c06` 7 + `test_audit_payload` 3 = **16/16**.
- OCR extraction: `test_extraction_ocr` 28 (+1 skip) + `test_extraction_pdf` 10 + `test_extraction_text` 5 + `test_extraction_timeout` 5 = **48 passed / 1 skipped**.
- Validation / errors: `test_validation_errors_c08` 3 + `test_settings_validation` 9 + `test_upload_precheck` 5 = **17/17**.
- Health / monitoring: `test_health_b04` 2 + `test_monitoring_workflow` 7 (8 after the §7 fix) + `test_health` 1 = **10/10** on the battery tree.
- Delta vs the superseded tree: 479 → 500 passed (+21 = Gate B 14 + Gate C 7), skips unchanged at 2.

### Skipped cases (every one, by name/reason)

1. `tests/integration/test_storage_supabase.py:240` — "live hosted-bucket test; run via run-live-storage-test.py" (hosted-only; never runs locally by design).
2. `tests/unit/test_extraction_ocr.py:438` — "paddleocr not installed" (PaddleOCR runtime is broken on this VM; RapidOCR is the working engine).

No other skips. 477 warnings in the log are pre-existing (mostly the pytest-asyncio fixture-loop-scope deprecation notice and test-only short-HMAC-key warnings from PyJWT); none is a failure.

---

## 2. Frontend (logs `04a-vitest.log`, `04b-tsc.log`, `04c-eslint.log`, `04d-build.log`)

- **vitest: 23 test files, 145 passed / 0 failed, exit 0** (`pnpm test`, 88 s). Per file: exceptions 4, exception-detail 6, invoices 9, p2-frontend-fixes 6, components 14, invoice-detail 4, design-system 13, dashboard 5, login 3, master-data 1, audit 2, front-24pct-fixes 6, settings 2, auth 8, approvals 3, supabase 9, variance 14, security-headers 5, dates 4, membership 15, sod 5, cookies-http 3, cookies-secure 4.
- **TypeScript: `pnpm exec tsc --noEmit` exit 0, 0 errors.**
- **ESLint: `pnpm lint` exit 0, 0 errors/warnings.**
- **Production build: `pnpm build` exit 0** — 11 routes (/, /approvals, /audit, /exceptions, /exceptions/[id], /invoices, /invoices/[id], /login, /master-data, /settings, /_not-found). Built with no dev server running (per the AGENTS.md rule).
- Named areas: authentication (`auth.test.tsx` 8 + `login.test.tsx` 3 = 11), session-expiry (E2E, §3: `session-expiry.spec.ts` 5 + `session-security.spec.ts` 6 = 11), financial formatting (`variance.test.tsx` 14 + `dates.test.tsx` 4 = 18), exception detail (`exception-detail.test.tsx` 6) — all green.

---

## 3. E2E — full suite, honest run history

### Run 1 — INTERRUPTED (log `05a-e2e-run1.log` + note `05a-e2e-run1-INTERRUPTED.txt`)

`pnpm exec playwright test` (full suite, 57 tests, 1 worker) under the test lock. **Interrupted ~4m46s in by a runtime restart** that killed every process (Playwright, servers, and the PostgreSQL binaries — see §6). 3 of 57 tests had completed: setup PASS, `login.spec.ts` "clerk can sign in and reaches the dashboard" **FAIL (40.5 s timeout)**, `login.spec.ts` "wrong password shows an error" PASS. **No exit code, no summary — this is NOT a result.** The single failure is not counted as a product failure: the run was killed mid-suite by the environment, under heavy CPU contention (sibling PactScope runs were active). It is recorded here so the history is complete.

### Run 2 — 57/57 PASS (log `05b-e2e-run2.log`)

Full re-run after the environment recovery (§6). **Result: `57 passed (27.0m)`, `E2E_RUN2_EXIT=0`, zero failures, zero flakes.** The login test that timed out in run 1 passed in run 2 in 18.1 s, supporting the environment-slowness explanation. Per spec: a11y 9, audit 1, duplicate 1, errors 6, exception-approve 1, login 5, p2-frontend-fixes 2, reject 2, screen-reader 8, security-headers 5, session-expiry 5, session-security 6, upload-clear 1, zoom-200 4, + 1 auth-setup = 57. E2E fixture PDFs were regenerated by the run and reverted afterwards (`git checkout -- apps/web/e2e/fixtures/`); the worktree was clean of fixture changes at the end (a `tsconfig.tsbuildinfo` build artifact and an untracked `storage/` scratch dir from the run were also removed).

---

## 4. Security / infrastructure

### Ruff (logs `03a/03b/03c`, after-fix `09a–09d`)

- `ruff check src tests` (CI / make-lint scope): **exit 0, "All checks passed!"** — on 4eab8b7 and after the fix.
- `ruff format --check src tests`: **exit 1 on 4eab8b7** (1 file would be reformatted: `tests/unit/test_monitoring_workflow.py:140`), **exit 0 after the fix** (98 files formatted).
- `ruff check .` (repo-wide, informational — wider than CI scope): **58 errors on 4eab8b7, 57 after the fix**. The integration worker's 26-error baseline is a strict subset of this run (its scope excluded `eval/` and `apps/web/e2e/fixtures/`); all 57 remaining are pre-existing findings in `scripts/`, `eval/`, and the E2E fixture generator, outside the CI scope, and **none is in any file changed between ae0e757 and 4eab8b7** (verified by file-list diff).
- **EXE001 disposition — FIXED in 60db429:** `scripts/migrate-ci.py` had a shebang with mode 100644. Fixed with `chmod +x` (mode-only change, 100644 → 100755, no code change). Re-verified: EXE001 no longer appears in the repo-wide run (58 → 57 errors). It was present on ae0e757 too, i.e. pre-existing, but sat on a file Gate B touched, so fixing it here was the cleanest disposition.
- **Format-nit disposition — FIXED in 60db429:** `ruff format` reflowed `tests/unit/test_monitoring_workflow.py:140` (one line, no semantic change) as part of the G-01 test update. Re-verified: `ruff format --check` exit 0 and the monitoring tests 8/8 (see §7).

### mypy (log `03e-mypy.log`)

`mypy src`: **exit 0 — "Success: no issues found in 42 source files"**.

### Secret scan (log `03d-secret-scan.log`)

The CI `secrets` job's exact grep patterns (private keys, `AKIA…`, `sk-live-…`, `ghp_…`, `xox[baprs]-…`, excluding `.git`/`node_modules`/`.venv`/`.next`/lockfiles): **no matches, exit 0 — PASS**. Note: the repo has no gitleaks configuration; the CI grep job is the repo's configured secret scan, and that is what ran.

### Dependency audits

- **pip-audit (log `03f-pip-audit.log`): PASS — "No known vulnerabilities found", exit 0** (ran as `.venv/bin/pip-audit`, the same audit the CI job runs via `uv run --with pip-audit`).
- **npm audit (log `03g-npm-audit.log`): BLOCKED, exit 1 — NOT a PASS.** The egress proxy denies the audit endpoint: `ERR_PNPM_AUDIT_BAD_RESPONSE … 403: {"detail":"POST /-/npm/v1/security/audits not permitted by policy","error":"policy_denied"}`. This is an environment block, not a vulnerability finding, and it is recorded as BLOCKED rather than called a pass.

### Docker (logs `07a–07f`)

Built with `buildah --isolation=chroot --storage-driver vfs` (flag passed to every buildah subcommand), proxy build-args, and a uv-cache volume mount. No proxy credentials appear in the build log (checked: 0 occurrences).

- **Build (`07a-docker-build.log`): exit 0.** Image `localhost/ap-invoice-api:gate-g`, id `26ca3469e039…`, 561 MB.
- **Fail-closed (`07c-docker-failclosed.log`): PASS, exit 1**, with the superuser guard message ("DATABASE_URL is the built-in superuser default … The server will not silently connect as the Postgres superuser"). Note: `buildah run` takes a container, not an image — a working container was created with `buildah from` first (recorded in `07c-docker-container.txt`, removed after the checks).
- **Healthy startup (`07d-docker-health.json`, `07d-docker-server.log`): PASS.** The container's uvicorn served `/health` as: `{"status":"ok","service":"ap-invoice-api","llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"20261123120001_membership_lookup_revoke_anon.sql"}`.
- **Restricted app role (`07f-docker-role-check.log`): PASS, exit 0** — `app role confirmed: ('ap_invoice_app', False, False)` (not superuser, no `bypassrls`).
- **docker-smoke.yml health assertion: PASS** — the live `schema_version` matches its filename regex `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"`.
- **Monitoring assertion (Gate C two-value allowlist): FAILED on 4eab8b7 — defect G-01 (§7).** The real workflow snippet, run verbatim against the built image's `/health`, exited 1 (`AssertionError` on `schema_version`). Control check (`07e-monitoring-control-check.log`): the snippet accepts exactly the two allowlisted values and rejects the live value. **Fixed in 60db429 and verified live after the fix** (`09f-monitoring-live-after-fix.log`): the live value is ACCEPTED, pre-deploy `v1+v2-applied` still ACCEPTED, the superseded `20261123120000` value now REJECTED.

### Migration compatibility (log `07b-migrate-ci-scratch.log`)

`scripts/migrate-ci.py` against an empty scratch DB (`ap_invoice_gate_g_migrate`, dropped afterwards): **all 9 migrations applied cleanly in order** (auth stub first, then v1, … `20261123120000`, `20261123120001`), exit 0; `schema_migrations` = 9 rows, max = `20261123120001_membership_lookup_revoke_anon.sql`. A second run reported all 9 "already applied", exit 0 (idempotent). The dev and test DBs were migrated by `scripts/db-migrate.sh` before the battery (log `01-db-migrate.log`, exit 0; both DBs hold all 9). The new SQL security tests passed in the full suite (Gate B 14/14, B-04 health 2/2).

---

## 5. Recovery — local synthetic backup + restore (logs `08a-backup-drill.log`, `08b-restore-drill.log`)

Source: `ap_invoice_dev` in its post-E2E-run-2 seeded state (35 invoices, 137 audit events). A worktree `apps/storage` symlink to the main checkout's storage was created for the drills (documented worktree convention; untracked, not committed).

### Backup drill (`scripts/backup-drill.sh`) — PASS, exit 0

- 21 public tables snapshotted; dump 128 KB (sha256 recorded in the manifest); storage copy 312 files / 7.7 MB.
- Restore into scratch DB `ap_invoice_drill`: **7 s**; row counts all match; app-role grants re-applied.
- Documents: **1 checked, 0 missing, 0 hash mismatches** (the drill's own fixture invoice guarantees ≥1 in-scope check); **13 out of scope** — these are E2E run-2 uploads whose `storage_path` points at the worktree-root `storage/` directory, which was removed as run scratch after the E2E run; the drill's documented classification reports such rows, it does not fail on them. 22 seed invoices have no path recorded (no file ever uploaded).
- Audit chain: tenant `11111111-…` **intact=True, 137 events checked**; tenant `22222222-…` intact=True, 0 events.
- RLS as the app role: **ALL PASS** (SELECT on 20 tables; no-claims sees 0 invoices; own-tenant sees 36; cross-tenant probe denied; cross-tenant INSERT denied).
- Manifest lists all **9 migrations**.

### Restore drill (`scripts/restore-drill.sh` on the backup above) — PASS, exit 0

- Manifest dump SHA-256 matches; restore into scratch DB `ap_invoice_restore_drill`: **6 s**.
- **Schema version matches the repo: 9 files** (the drill compares against the repo's migration list dynamically — the task brief's "eight-migration" wording predates Gate B; the drill now expects and reports 9, and the manifest's `[migrations]` list also matches at 9).
- Row counts: **all 21 tables match the manifest**; FORCE RLS on all public app tables; **21 policies, matching the source**.
- Documents: storage copy matches `storage.sha256`; **1 checked, 0 missing, 0 mismatches**, 13 out of scope (same 13 as above).
- Audit chain: tenant `11111111-…` intact=True, 137 checked; tenant `22222222-…` intact=True, 0 checked.
- RLS as the app role: **ALL PASS** (same five checks as the backup drill).

The drills prove the tooling and procedure on local synthetic data only. They are NOT a hosted restore; the recovery gate stays open until a restore is verified against the hosted project with founder approval (see `docs/recovery/GAP_REGISTER.md`).

---

## 6. Environment interruptions during this gate (recorded, not hidden)

1. **Runtime restart during E2E run 1** (~11:35 PKT): killed the E2E run, all servers, and the PostgreSQL binaries + `postgres` user + buildah/pnpm-adjacent tools. Run 1 is recorded as INTERRUPTED (§3), not as a result.
2. **Recovery:** the runtime's os-intent replay was already reinstalling packages (apt lock held by PID 813) — waited for it instead of fighting it. After the replay, `pg_isready`/`tesseract`/`psql`/`buildah` were back and `postgres` existed as uid 103/gid 105, matching the surviving `.pgdata` ownership, so no `chown` convergence was needed. Cluster restarted with `bash scripts/db-start.sh` (log `06b-db-restart.log`, exit 0; `check_test_env` ready as `ap_invoice_app`). My own `apt-get update` attempt failed once with exit 100 (lock held) and was not retried — the replay covered it.
3. **CPU contention:** sibling workers (PactScope post-merge pytest/Playwright, Elarigent jobs) ran concurrently on the shared VM throughout; the API suite took 48 min and E2E run 2 took 27 min, slower than the prior candidate's runs, consistent with contention. No test was weakened or skipped because of it.

---

## 7. Defect G-01 (found on 4eab8b7, fixed in 60db429) + fix re-verification

**Finding:** the Gate C monitoring allowlist (`.github/workflows/monitoring.yml`) accepted exactly `{v1+v2-applied, 20261123120000_decider_membership_lookup.sql}`. But Gate B added migration `20261123120001_membership_lookup_revoke_anon.sql`, and `/health` reports `max(schema_migrations)` — so on this tree a fully-migrated backend reports `20261123120001…`, which the probe rejects. Verified live: the real workflow snippet run verbatim against the built image's `/health` exited 1. Impact if shipped: the 6-hourly monitoring probe would fail on the first run after deploy on a healthy backend. The Gate C test's docstring also claimed `20261123120000` was "the newest migration on the final tree", which Gate B had made false.

**Fix (commit `60db429`, 3 files, no production code changed):**
- `monitoring.yml`: post-deploy value is now `20261123120001_membership_lookup_revoke_anon.sql`; the comment records why the old value must now fail (a DB reporting it is missing the Gate B security migration).
- `tests/unit/test_monitoring_workflow.py`: `NEW_SCHEMA_VERSION` updated; new constant `SUPERSEDED_SCHEMA_VERSION`; new test `test_superseded_schema_version_rejected` (the old value must fail); docstring corrected; the `ruff format` nit at line 140 reflowed in the same edit.
- `scripts/migrate-ci.py`: mode 100644 → 100755 (EXE001 fix; no code change).

**Re-verification after the fix (logs `09b–09f`):** monitoring tests **8 passed in 1.96 s, exit 0** (was 7 on the battery tree); live workflow snippet **ACCEPTS** the built image's captured `/health` (exit 0), still ACCEPTS `v1+v2-applied`, and **REJECTS** the superseded `20261123120000` value; `ruff check src tests` exit 0; `ruff format --check src tests` exit 0; repo-wide ruff 57 errors, EXE001 gone, none in changed files.

**Scope caveat (stated plainly):** the full API suite (500/2/0/0) and the full E2E suite (57/57) were run on `4eab8b7`; the fix commit `60db429` was verified by affected-area re-runs only. That is justified because the fix changed no production code (one workflow YAML allowlist value + one unit-test file + one file mode bit), and every check that can see those files was re-run green. A full-suite re-run on `60db429` was not done; if the coordinator wants one, it is a ~75-minute job (48 min API + 27 min E2E).

**Stale docs (not rewritten — recorded):** `docs/project/FINAL_MONITORING_COMPATIBILITY_REPORT.md` and `docs/project/FINAL_CANONICAL_TREE_INTEGRATION.md` still state `20261123120000` as the post-deploy value. They are accurate records of the Gate C / integration tree (4eab8b7); on the fixed tree (60db429) the post-deploy value is `20261123120001`. If those reports are re-issued for the fixed tree, they need the same one-line update.

---

## 8. Known findings carried forward (not defects in this gate)

- **npm audit BLOCKED** (§4) — proxy policy, not a vulnerability verdict. pip-audit passed.
- **Repo-wide ruff: 57 pre-existing errors** outside the CI scope (`scripts/`, `eval/`, E2E fixture generator) — unchanged by this tree except EXE001, which is now fixed.
- **`ap_token` not HttpOnly** — known Final 24% residual; the E2E suite asserts the current behaviour (`security-headers.spec.ts`: "ap_token is SameSite=Lax, path-wide, session-lived, not HttpOnly") and passes. Not re-litigated here.
- **HMAC key-length warnings** in test logs (test-only short keys) — pre-existing, not failures.
- **`docs/operations/RECOVERY.md` says "7 files in `supabase/migrations/`"** — stale; there are now 9. The recovery drills themselves compare dynamically and passed at 9.
- **Multiple-invoices-per-PO** remains uncovered by the eval harness (TESTING.md §7b known limitation) — out of scope for this gate; no new evidence either way.

## 9. What was NOT verified

- **Hosted CI: NOT RUN.** No GitHub Actions run exists for this tree. Nothing in this record implies it.
- **No real-data readiness.** All data is synthetic; no customer data, no real ERP, no charging, no hosted financial action was performed. The financial-action hold remains active.
- **No deploy, no merge, no Netlify preview, no hosted changes.** The branch `work/preflight-gate-g` is pushed for review only (no PR, no merge to main).

## 10. Log index

All logs under `~/workspace/preflight-final-logs/gate-g/`:
`00-worktree.log` · `01-db-migrate.log` · `02a-api-full.log` + `02a-api-full-junit.xml` · `03a-ruff-repo.log` · `03b-ruff-lint-scope.log` · `03c-ruff-format.log` · `03d-secret-scan.log` · `03e-mypy.log` · `03f-pip-audit.log` · `03g-npm-audit.log` · `04a-vitest.log` · `04b-tsc.log` · `04c-eslint.log` · `04d-build.log` · `05a-e2e-run1.log` + `05a-e2e-run1-INTERRUPTED.txt` · `05b-e2e-run2.log` · `06a-apt-update.log` (failed, lock held — see §6) · `06b-db-restart.log` · `07a-docker-build.log` · `07b-migrate-ci-scratch.log` · `07c-docker-failclosed.log` · `07d-docker-server.log` + `07d-docker-health.json` · `07e-monitoring-live-check.log` · `07e-monitoring-control-check.log` · `07f-docker-role-check.log` · `08a-backup-drill.log` · `08b-restore-drill.log` · `09a-ruff-format-fix.log` · `09b-ruff-lint-scope-after-fix.log` · `09c-ruff-format-after-fix.log` · `09d-ruff-repo-after-fix.log` · `09e-monitoring-tests-after-fix.log` · `09f-monitoring-live-after-fix.log`.

---

## 11. Wave 3 mandatory final battery — on the exact tree `4d21cad` / `e4ba3cde…` (FINALDOCS, 2026-11-24)

**This section is the Wave 3 battery record, added in Wave 4. No test
was re-run in Wave 4 (Rule B).** Full record:
`FINAL_INTEGRATION_RECORD.md` (§5–§6); logs
`~/workspace/fr40-final-logs/final/`. The battery ran on the exact
final tree `4d21cad` / `e4ba3cde…` (verified at the head of the E2E
and Docker-build logs). The tree is `5c57797` + the runbook
reconciliation (docs only); the code + migrations are identical to
`533d318`'s hotfix line plus the GAPS2 allowlist fix.

### 11.1 API suite — GREEN (run 2)

| Run | Result | Log |
|---|---|---|
| Run 1 | **INTERRUPTED, not failed** — SIGTERM at ~19:59 UTC, ~42% + 14 dots (~230/514 tests), 0 failures shown. Cause: VM replacement wiped apt PostgreSQL binaries + the `postgres` OS user mid-run. | `02-api-full.log` + `02-api-full-RUN1-INTERRUPTED.txt` |
| Run 2 (clean rerun) | **511 passed, 3 skipped, 0 failed**, 481 warnings, 42:47, exit 0. 514 tests collected. +1 passed vs 510 on `533d318` = the new GAPS2 monitoring test (8→9). | `02b-api-full-rerun.log` |

Command: `cd apps/api && PYTHONPATH=src TMPDIR=<worktree>/_final-tmp
flock ~/workspace/fr40-test-lock .venv/bin/python -m pytest tests/ -q`.
The 3 skips are the pre-existing/environmental ones (paddleocr not
installed; tesseract binary not installed; live hosted-bucket test) —
see the FR-40 test report §5. No test was weakened or skipped
because of the interruption: run 1 is not counted as a result.

### 11.2 Web — GREEN

vitest **145 passed / 145** (23 files), exit 0; `tsc --noEmit` exit 0;
`pnpm lint` (ESLint) exit 0; `pnpm build` exit 0, 11 routes. Log
`05-web.log`. The build ran BEFORE any dev server started (AGENTS.md
rule). pnpm 9.12.3, node v24.22.1.

### 11.3 E2E — GREEN (run 2, full suite, honest history)

| Run | Result | Log |
|---|---|---|
| Run 1 | **INTERRUPTED, not failed** — SIGTERM at ~21:50 UTC by a second VM replacement (same pattern: PG binaries + `postgres` user wiped). At kill: **41 passed, 4 failed, 12 never ran**. The 4 failures were all timeouts, consistent with environment slowness under sibling load, and Playwright prints failure details only at the end, so no per-failure error text survives from run 1: #2 login.spec "clerk can sign in and reaches the dashboard" (50.9s); #4 login.spec "approver and viewer can sign in" (48.2s); #11 a11y.spec "exception detail page has no accessibility violations" (57.5s); #16 audit.spec "audit log lists events and the hash chain verifies intact" (1.4m). Fixture PDFs regenerated by run 1 were reverted; `tsconfig.tsbuildinfo` reverted; run scratch `storage/` removed. | `06a-e2e-run1.log` + `06a-e2e-run1-INTERRUPTED.txt` |
| Run 2 (clean rerun) | **57 passed / 57, 16.9m, exit 0.** All four run-1 timeouts passed: login #2 in 12.6s, login #4 in 1.6m, a11y #11 in 44.2s, audit #16 in 58.1s — confirming the run-1 failures were environmental slowness, NOT app defects. No code changed between runs. | `06b-e2e-run2.log` |

Run 2 per-spec counts (56 specs + 1 auth.setup = 57): a11y 9,
screen-reader 8, session-security 6, errors 6, session-expiry 5,
security-headers 5, login 5, zoom-200 4, reject 2,
p2-frontend-fixes 2, upload-clear 1, exception-approve 1, duplicate 1,
audit 1. Post-E2E dev DB state (superuser count): **35 invoices, 137
audit events, 2 tenants** — identical to Gate G's drill source state.
(The app role reads 0 without a tenant claim — expected RLS.)

### 11.4 Lint / types / secrets / dependencies — GREEN

All in `03-lint-types.log`: `ruff check src tests` exit 0; `ruff
format --check src tests` exit 0 (99 files); `mypy src` exit 0
("Success: no issues found in 42 source files"); secret scan (CI
`secrets` job exact grep patterns) **NO MATCHES, exit 0**;
`pip-audit` **"No known vulnerabilities found", exit 0** (cache
warnings only).

### 11.5 npm audit — BLOCKED (never PASS)

`04-npm-audit.log`: `pnpm audit` → `ERR_PNPM_AUDIT_BAD_RESPONSE`,
403 `policy_denied` on
`https://registry.npmjs.org/-/npm/v1/security/audits`, exit 1.
Recorded as BLOCKED, never a PASS. The NPM workstream's alternate
audit (11 advisories / 12 findings, CONDITIONAL; prod postcss 2 HIGH
+ 2 moderate not exploitable) stands; it was not re-run here.

### 11.6 Docker (buildah) — GREEN

Image `localhost/ap-invoice-api:fr40-final`, id `ce3abcc976da…`,
561 MB. Build log `07a-docker-build.log`: **exit 0; 0 occurrences
of the proxy credential** in the log. (Base images re-pulled: VM
replacements wipe `/var/lib/containers`, so the Gate G image was
gone.)

| Check | Result | Log |
|---|---|---|
| Fail-closed | **PASS, exit 1** — no `DATABASE_URL` → the superuser guard message. `buildah run` takes a container, not an image — working container created with `buildah from` first. | `07c-docker-failclosed.log`, `07c-docker-container.txt` |
| Healthy startup | **PASS** — `/health` = `{"status":"ok","service":"ap-invoice-api","llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"20261123120002_auth_user_by_id_revoke_anon.sql"}` — exactly the expected post-hotfix value. | `07d-docker-health.json`, `07d-docker-server.log` |
| Monitoring snippet (verbatim allowlist from `monitoring.yml`) | **PASS, exit 0** — live value ACCEPTED; control: `20261123120001…` REJECTED, `v1+v2-applied` still ACCEPTED. | `07e-monitoring-live-check.log` |
| docker-smoke.yml health assertion | **PASS** — live `schema_version` matches its exact regex (line 133). | `07d-docker-health.json` |
| Restricted app role | **PASS, exit 0** — `ap_invoice_app`, not superuser, no `bypassrls`. | `07f-docker-role-check.log` |

The app-role `DATABASE_URL` was passed via an env file copied into
the working container at `/app/.env` (the RC4 pattern — `buildah run`
has no `--env-file` flag). Working container removed after the checks;
env file deleted; port 8000 free; image retained locally. Cosmetic:
build log carries the HEALTHCHECK warning "HEALTHCHECK is not
supported for OCI image format and will be ignored" (same as Gate G).

### 11.7 Migration compatibility — GREEN

`07b-migrate-ci-scratch.log`: `scripts/migrate-ci.py` against an
empty scratch DB `ap_invoice_scratch` — **all 10 migrations applied
cleanly in order** (auth stub first, then v1, …,
`20261123120001`, `20261123120002`), exit 0; `schema_migrations` =
**10 rows**, max = `20261123120002_auth_user_by_id_revoke_anon.sql`.
Second run: all 10 "already applied", exit 0 (**idempotent**).
Scratch DB dropped afterwards.

### 11.8 Local synthetic backup + restore drills (all 10 migrations) — GREEN

Source: `ap_invoice_dev` in its post-E2E-run-2 seeded state (35
invoices, 137 audit events).

| Drill | Result | Log |
|---|---|---|
| Backup (`scripts/backup-drill.sh`) | **PASS, exit 0.** 21 tables snapshotted; dump 128K, sha256 `82ef49d5e909a7c04e1d7be7a53ca425da24ac7940cff4bb8176e4c784f63236`; storage 312 files, 7.7M; manifest lists all 10 migrations; restore into drill DB 7s; row counts all match; documents 1 checked / 0 missing / 0 hash mismatches (13 out of scope — other worktrees' E2E uploads, expected locally); audit chain intact (137 events, tenant 1); RLS ALL PASS (20 tables). | `08a-backup-drill.log` |
| Restore (`scripts/restore-drill.sh _bootstrap-logs/backup-drill`) | **PASS, exit 0.** Manifest dump SHA-256 matches; restore 9s; schema_migrations matches the repo (10 files) AND the manifest (10 files); all 21 tables match the manifest; FORCE RLS on all app tables, 21 policies; storage copy matches `storage.sha256`; documents 1 checked / 0 missing / 0 mismatches; audit chain intact (137); RLS ALL PASS. | `08b-restore-drill.log` |

(First restore-drill invocation, without the backup-dir argument,
exited 1 on usage — operator error, not a drill failure; the correct
invocation passed. The drills prove the tooling and procedure on
local synthetic data only. They are NOT a hosted restore; the
recovery gate stays open until a restore is verified against the
hosted project with founder approval.)

### 11.9 Hotfix rollback, Phase 16 — PASS (summary)

Log `09-phase16-rollback.log`; full table in
`FINAL_INTEGRATION_RECORD.md` §6 and `FINAL_ROLLBACK_REHEARSAL.md`
(Wave 4 addendum). RED → GREEN → RED → GREEN; every proacl exact;
anon refused in both GREEN states; intended caller unaffected.

### 11.10 What this section does NOT claim

- **Hosted CI: NOT RUN** on this tree or any candidate tree. Nothing
  here implies it. Post-merge CI remains a hard release gate.
- **No real-data readiness.** All data is synthetic; no customer
  data, no real ERP, no charging, no hosted financial action.
- **No deploy, no merge, no Netlify preview, no hosted changes.**
- The Gate G2 confirmation battery on `60e6e4e` (API 501/2/0, E2E
  57/57 FIRST run) stands as the broader-release evidence; this
  section is the hotfix line's evidence. The two trees are different
  paths — do not mix their numbers.
