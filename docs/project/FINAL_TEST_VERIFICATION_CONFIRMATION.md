# Final Test Verification — Gate G Confirmation Battery (60e6e4e)

Confirmation re-run of the full Gate G battery on the exact fixed canonical
tree, to confirm the evidence recorded in
`FINAL_TEST_VERIFICATION.md` (which was gathered on `4eab8b7`, plus
affected-area re-verification of the fix in `60db429`) holds on the
integration + fix + record tree itself.

## Trees

| Item | Commit | Tree |
|---|---|---|
| Battery tree (prior evidence) | `4eab8b7` | `dbdb344d7440646ac69aef104cac67968b4412fa` |
| Fix commit (G-01 + EXE001 + format nit) | `60db429` | `bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab` |
| **Tree tested here** | **`60e6e4e`** | **`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`** |

Diff `4eab8b7..60e6e4e` verified before starting: only the four listed items
(`.github/workflows/monitoring.yml` post-deploy value
`20261123120000` → `20261123120001`; `apps/api/tests/unit/test_monitoring_workflow.py`
7 → 8 tests; `scripts/migrate-ci.py` mode 100644 → 100755, no content change;
`docs/project/FINAL_TEST_VERIFICATION.md` record). No production code changed.

**Main is unchanged:** `main` is still `23d622d`
(`23d622dcf420fc082e3dcc7e449a59366febf4d6`), verified first and last.
Nothing merged, deployed, or spent. **Hosted CI has NOT run on this tree —
do not report it as green.**

Worktree: `~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-g2`,
branch `work/preflight-gate-g2` (pushed for review only; no PR, no merge).
Log directory: `~/workspace/preflight-final-logs/gate-g2/`.

## Verdicts per area

| Area | Verdict | Headline |
|---|---|---|
| A. API / database (full suite) | **PASS** | 501 passed / 2 skipped / 0 failed / 0 errors, 37:14, exit 0 (was 500/2 on 4eab8b7; +1 is the new `test_superseded_schema_version_rejected`) |
| B. Frontend (vitest / tsc / eslint / build) | **PASS** | vitest 145/145 (23 files); tsc 0 errors; eslint 0; `pnpm build` exit 0, 11 routes |
| C. E2E (full suite) | **PASS** | Run 1: 57/57 in 25.5m, exit 0 — clean first run, no interruption |
| D1. Ruff / mypy | **PASS** (with dispositions) | `ruff check src tests` exit 0; `ruff format --check` exit 0 (98 files); mypy 0 issues / 42 files; repo-wide ruff 57 errors, identical file list to the post-fix run on 4eab8b7 |
| D2. Secret scan (CI `secrets` job patterns) | **PASS** | No matches, exit 0 |
| D3. Dependency audits | **MIXED** | pip-audit PASS (no known vulnerabilities); npm audit **BLOCKED** (egress proxy 403 `policy_denied` — not a PASS) |
| D4. Docker (buildah) | **PASS** | Build exit 0 (image `299691715d3e`, 561 MB); fail-closed exit 1 + guard; healthy /health ok with `schema_version` `20261123120001…`; app-role confirmed; monitoring snippet ACCEPTS live value, ACCEPTS `v1+v2-applied`, REJECTS superseded `20261123120000` |
| D5. Migration compatibility | **PASS** | All 9 migrations apply cleanly in order on an empty scratch DB; re-run idempotent; `schema_migrations` = 9 rows, max = `20261123120001_membership_lookup_revoke_anon.sql` |
| E. Recovery (backup + restore drills) | **PASS** | Both drills exit 0; 9 migrations; 21 tables; 21 policies; audit chain intact (137 events); RLS ALL PASS |
| **Overall (tree 60e6e4e)** | **CONFIRMED** | Every 4eab8b7 result is confirmed on the fixed tree; the G-01 fix is verified live (see §D4) |

## 1. API / database — full suite (log `02a-api-full.log`, junit `02a-api-full-junit.xml`)

Command (under `flock ~/workspace/preflight-test-lock`, `PYTHONPATH=src`,
`TMPDIR` under the worktree):
`apps/api/.venv/bin/python -m pytest -q` over the whole `apps/api/tests`.

**Result: `501 passed, 2 skipped, 477 warnings in 2234.71s (0:37:14)`,
`PYTEST_EXIT=0`. Zero failures, zero errors.** JUnit: 503 tests, 0 failures,
0 errors, 2 skipped.

Per-file counts (from the junit XML): agent_explainer 18, audit 6,
audit_events_c06 7, audit_payload 3, auth_supabase 12, concurrency 8,
config 19, corrections 6, cumulative_matching 4, db_role 4, decision_guards 20,
erp_24pct 9, erp_adapter_c07 4, erp_p7 7, erp_posting 11, eval_runner 12,
extraction_ocr 29, extraction_pdf 10, extraction_text 5, extraction_timeout 5,
gateb_membership_lookup 14, health 1, health_b04 2, invoice_flow 30,
logging 11, login_timing_n06 2, matching 33, mcp_server 13, money 4,
**monitoring_workflow 8** (was 7), p0_adversarial 26, p1_reliability 7,
p6_security 6, pool_starvation_n04 1, reliability 15, render_blueprint 2,
rls 5, rls_app_role 15, sec_financial_adversarial 20, sec_option_a 24,
security 9, session_security 3, settings_validation 9, storage 16,
storage_supabase 5, supabase_auth 15, upload_precheck 5,
validation_errors_c08 3.

Skipped cases (both identical to the 4eab8b7 run):
- `tests/integration/test_storage_supabase.py::test_live_supabase_upload_download` —
  live hosted-bucket test; run via `run-live-storage-test.py`.
- `tests/unit/test_extraction_ocr.py::test_real_paddleocr_on_rendered_scan` —
  paddleocr not installed.

The dev and test DBs were migrated by `scripts/db-migrate.sh` before the
battery (log `01-db-migrate.log`, exit 0; both DBs hold all 9). The cluster
was confirmed up with `scripts/db-start.sh` first (log `01b-db-start.log`,
exit 0); no VM replacement occurred during this battery.

## 2. Frontend (logs `04a-vitest.log`, `04b-tsc.log`, `04c-eslint.log`, `04d-build.log`)

- **vitest: 23 test files, 145 passed / 0 failed, exit 0** (`pnpm test`, 65 s).
- **TypeScript: `pnpm exec tsc --noEmit` exit 0, 0 errors.**
- **ESLint: `pnpm lint` exit 0, 0 errors/warnings.**
- **Production build: `pnpm build` exit 0** — 11 routes (/, /approvals, /audit,
  /exceptions, /exceptions/[id], /invoices, /invoices/[id], /login,
  /master-data, /settings, /_not-found). Built with no dev server running
  (per the AGENTS.md rule).

## 3. E2E — full suite, honest run history

### Run 1 — 57/57 PASS (log `05a-e2e-run1.log`)

`pnpm exec playwright test` (full suite, 57 tests, 1 worker) under the test
lock. **Result: `57 passed (25.5m)`, `E2E_RUN1_EXIT=0`, zero failures, zero
flakes.** Unlike the 4eab8b7 battery, this run completed cleanly on the first
attempt — no runtime restart, no interruption, no re-run needed. Per spec:
a11y 9, screen-reader 8, session-security 6, errors 6, session-expiry 5,
security-headers 5, login 5, zoom-200 4, reject 2, p2-frontend-fixes 2,
upload-clear 1, exception-approve 1, duplicate 1, audit 1, + 1 auth-setup = 57.
E2E fixture PDFs were regenerated by the run and reverted afterwards
(`git checkout -- apps/web/e2e/fixtures/`); the `tsconfig.tsbuildinfo` build
artifact was reverted and the untracked `storage/` run scratch removed.

## 4. Security / infrastructure

### Ruff (logs `03a/03b/03c`)

- `ruff check src tests` (CI / make-lint scope): **exit 0, "All checks passed!"**.
- `ruff format --check src tests`: **exit 0, 98 files already formatted** —
  the format nit from 4eab8b7 is confirmed fixed on this tree.
- `ruff check .` (repo-wide, informational — wider than CI scope):
  **57 errors, identical file list to the post-fix run on 4eab8b7**
  (verified by file-list diff against `09d-ruff-repo-after-fix.log`).
  All 57 are pre-existing findings in `scripts/`, `eval/`, and the E2E
  fixture generator, outside the CI scope; none is in any file changed
  between `4eab8b7` and `60e6e4e`.

### mypy (log `03e-mypy.log`)

`mypy src`: **exit 0 — "Success: no issues found in 42 source files"**.

### Secret scan (log `03d-secret-scan.log`)

The CI `secrets` job's exact grep patterns (private keys, `AKIA…`,
`sk-live-…`, `ghp_…`, `xox[baprs]-…`, excluding `.git`/`node_modules`/`.venv`/
`.next`/lockfiles): **no matches, exit 0 — PASS**.

### Dependency audits

- **pip-audit (log `03f-pip-audit.log`): PASS — "No known vulnerabilities
  found", exit 0** (ran as `uv run --with pip-audit pip-audit`, the same
  audit the CI job runs; `uv`/`pnpm` live in `~/.local/bin`, not on the
  default shell PATH in this environment).
- **npm audit (log `03g-npm-audit.log`): BLOCKED, exit 1 — NOT a PASS.**
  The egress proxy denies the audit endpoint, same as on 4eab8b7:
  `ERR_PNPM_AUDIT_BAD_RESPONSE … 403: {"detail":"POST /-/npm/v1/security/audits
  not permitted by policy","error":"policy_denied"}`. Environment block,
  not a vulnerability finding; recorded as BLOCKED rather than called a pass.

### Docker (logs `07a–07f`)

Built with `buildah --isolation=chroot --storage-driver vfs` (flag passed to
every buildah subcommand), proxy build-args, and a uv-cache volume mount.
No proxy credentials appear in the build log (checked: 0 occurrences).

- **Build (`07a-docker-build.log`): exit 0.** Image
  `localhost/ap-invoice-api:gate-g2`, id `299691715d3e…`, 561 MB.
- **Fail-closed (`07c-docker-failclosed.log`): PASS, exit 1**, with the
  superuser guard message ("DATABASE_URL is the built-in superuser default …
  The server will not silently connect as the Postgres superuser"). Note:
  `buildah run` takes a container, not an image — a working container was
  created with `buildah from` first (recorded in `07c-docker-container.txt`,
  removed after the checks). Procedural note: `buildah copy` does NOT accept
  `--isolation` (first healthy-start attempt failed on that flag; the env
  file was re-copied with `--storage-driver vfs` only — see
  `docker-healthy.sh`).
- **Healthy startup (`07d-docker-health.json`, `07d-docker-server.log`):
  PASS.** The container's uvicorn served `/health` as:
  `{"status":"ok","service":"ap-invoice-api","llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"20261123120001_membership_lookup_revoke_anon.sql"}`.
- **Restricted app role (`07f-docker-role-check.log`): PASS, exit 0** —
  `app role confirmed: ('ap_invoice_app', False, False)` (not superuser, no
  `bypassrls`).
- **docker-smoke.yml health assertion: PASS** — the live `schema_version`
  matches its filename regex `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"`.
- **Monitoring assertion (Gate C two-value allowlist, G-01 fix verified live,
  `07e-monitoring-live-check.log`): PASS.** The real workflow snippet, run
  verbatim against the built image's captured `/health`, exits 0
  (ACCEPTED); controls: live value `20261123120001…` ACCEPTED, pre-deploy
  `v1+v2-applied` ACCEPTED, superseded `20261123120000` REJECTED. The
  G-01 defect found on 4eab8b7 is confirmed fixed on this tree.

### Migration compatibility (log `07b-migrate-ci-scratch.log`)

`scripts/migrate-ci.py` against an empty scratch DB
(`ap_invoice_gate_g2_migrate`, dropped afterwards): **all 9 migrations
applied cleanly in order** (auth stub first, then v1, …
`20261123120000`, `20261123120001`), exit 0; `schema_migrations` = 9 rows,
max = `20261123120001_membership_lookup_revoke_anon.sql`. A second run
reported all 9 "already applied", exit 0 (idempotent).

## 5. Recovery — local synthetic backup + restore (logs `08a-backup-drill.log`, `08b-restore-drill.log`)

Source: `ap_invoice_dev` in its post-E2E-run-1 seeded state (35 invoices,
137 audit events). A worktree `apps/storage` symlink to the main checkout's
storage was created for the drills (documented worktree convention;
untracked, not committed).

### Backup drill (`scripts/backup-drill.sh`) — PASS, exit 0

- 21 public tables snapshotted; dump 128 KB (sha256 recorded in the
  manifest); storage copy 312 files / 7.7 MB.
- Restore into scratch DB `ap_invoice_drill`: **7 s**; row counts all match;
  app-role grants re-applied.
- Documents: **1 checked, 0 missing, 0 hash mismatches** (the drill's own
  fixture invoice guarantees ≥1 in-scope check); **13 out of scope** — these
  are E2E run-1 uploads whose `storage_path` points at the worktree-root
  `storage/` directory, which was removed as run scratch after the E2E run;
  the drill's documented classification reports such rows, it does not fail
  on them. 22 seed invoices have no path recorded (no file ever uploaded).
- Audit chain: tenant `11111111-…` **intact=True, 137 events checked**;
  tenant `22222222-…` intact=True, 0 events.
- RLS as the app role: **ALL PASS** (SELECT on 20 tables; no-claims sees 0
  invoices; own-tenant sees 36; cross-tenant probe denied; cross-tenant
  INSERT denied).
- Manifest lists all **9 migrations**.

### Restore drill (`scripts/restore-drill.sh` on the backup above) — PASS, exit 0

- Manifest dump SHA-256 matches; restore into scratch DB
  `ap_invoice_restore_drill`: **6 s**.
- **Schema version matches the repo: 9 files** (the drill compares against
  the repo's migration list dynamically).
- Row counts: **all 21 tables match the manifest**; FORCE RLS on all public
  app tables; **21 policies, matching the source**.
- Documents: storage copy matches `storage.sha256`; **1 checked, 0 missing,
  0 mismatches**, 13 out of scope (same 13 as above).
- Audit chain: tenant `11111111-…` intact=True, 137 checked;
  tenant `22222222-…` intact=True, 0 checked.
- RLS as the app role: **ALL PASS** (same five checks as the backup drill).

The drills prove the tooling and procedure on local synthetic data only.
They are NOT a hosted restore; the recovery gate stays open until a restore
is verified against the hosted project with founder approval (see
`docs/recovery/GAP_REGISTER.md`).

## 6. Environment notes during this battery

1. **No interruptions.** No runtime restart, no VM replacement, no
   environment kill during this battery (unlike the 4eab8b7 battery, whose
   E2E run 1 was interrupted). The API suite took 37:14 (vs 48:23 on
   4eab8b7) and E2E run 1 took 25.5m (vs 27.0m for run 2 on 4eab8b7) —
   faster, consistent with lighter sibling-worker contention.
2. **Sibling worker:** a Gate D delta worker ran concurrently; all
   pytest/E2E runs were serialized with `flock
   ~/workspace/preflight-test-lock` as instructed.
3. **No new execution-risk notices fired** during this battery. (The
   prior authorization applies only to the OCR worktree; no OCR work was
   done here.)
4. **Procedural notes:** `uv`/`pnpm` are in `~/.local/bin`, not on the
   default shell PATH — audits used the full PATH. `buildah copy` rejects
   `--isolation` (see §D4). One self-inflicted shell kill: a `pkill -f`
   pattern matched the invoking shell itself; no work was lost (the
   fail-closed result was already logged) and the healthy check was
   re-run cleanly from `docker-healthy.sh`.

## 7. What was NOT verified

- **Hosted CI: NOT RUN.** No GitHub Actions run exists for this tree. Nothing
  in this record implies it.
- **No real-data readiness.** All data is synthetic; no customer data, no
  real ERP, no charging, no hosted financial action was performed. The
  financial-action hold remains active.
- **No deploy, no merge, no Netlify preview, no hosted changes.** The branch
  `work/preflight-gate-g2` is pushed for review only (no PR, no merge to main).

## 8. Log index

`01-db-migrate.log` · `01b-db-start.log` · `02a-api-full.log` +
`02a-api-full-junit.xml` · `03a-ruff-repo.log` · `03b-ruff-lint-scope.log` ·
`03c-ruff-format.log` · `03d-secret-scan.log` · `03e-mypy.log` ·
`03f-pip-audit.log` · `03g-npm-audit.log` · `04a-vitest.log` · `04b-tsc.log` ·
`04c-eslint.log` · `04d-build.log` · `05a-e2e-run1.log` ·
`07a-docker-build.log` · `07b-migrate-ci-scratch.log` ·
`07c-docker-container.txt` · `07c-docker-failclosed.log` ·
`07d-docker-server.log` + `07d-docker-server.pid` + `07d-docker-health.json` ·
`07e-monitoring-live-check.log` · `07f-docker-role-check.log` ·
`08a-backup-drill.log` · `08b-restore-drill.log` · `docker-checks.sh` ·
`docker-healthy.sh`.

All logs under `~/workspace/preflight-final-logs/gate-g2/`.
