# FINAL Integration Record — PayableFix Wave 3 (FINAL)

**Workstream:** FINAL — Wave 3 integration + mandatory final regression (founder
directive 2026-11-23 ~23:58 PKT, milestone-based execution).
**Branch:** `work/fr40-final` (this branch). **Integration owner:** FINAL (Rule D).
**Date:** 2026-11-24. **Status:** COMPLETE — the mandatory final regression ran
on the exact final tree (Commit 2, `4d21cad` / tree `e4ba3cde…`) and is
**GREEN on every item except npm audit, which is BLOCKED (never PASS)** — see
§5 and §7. No battery item failed. No code was changed by this workstream
after Commit 2; Commit 3 adds only this file (docs-only, §9).

**Verdicts (unchanged by this workstream): Path H NO-GO, Path R NO-GO.**
Approvals outstanding: FR-41 + FR-39 (Path H); FR-02/FR-03/FR-39/FR-34 + hosted
CI + credits (Path R). Nothing here merges, deploys, publishes, spends, or
authorizes anything. $0 spent.

---

## 1. Baseline (verified 2026-11-24, log `01-baseline-verification.log`)

| Ref | SHA | Tree |
|---|---|---|
| `main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` | `78316c03435ee1f3596e6d9688a68fbd1fe0e468` |
| `work/preflight-gate-g` (Path R) | `60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da` | `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40` |
| `work/fr40-hotfix` | `533d318bc124287fa0b43eeb7ff39c716a5db65a` | `77d565a68d9a6672162e5da9fad90124761fb1be` |
| `work/fr40-gaps2` (Milestone 2) | `3295b140f51cff97fa02db8c7d9e65c21c72358e` | `90093d9172f4e3198424b62cd3333acfc93ca7a9` |
| `work/fr40-runbook` | `d30157b3a30be71d6cb6b70738937c3673bb2df2` | `17bbcbae74625a38296b2afde80f4412922993e1` |
| `work/fr40-mig4` | `e171eb9ae3842c82832d2aa7f82716e14188b7b6` | `05764c1ce8fb233bb8ab40f6dcd0fbf693df0530` |
| `work/fr40-gaps` | `8f4ca03ce92e66d140e71007679384df6f26a57a` | `1baaf686d8de35cef0e55c359e1dfbe4bbbb067c` |

All SHAs/trees match the coordinator brief exactly. Production health
(read-only GET, same log): Netlify `https://payablefix.netlify.app` HTTP 200;
Render `https://payablefix.onrender.com/health` HTTP 200 with
`{"status":"ok","service":"ap-invoice-api","llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"v1+v2-applied"}`.
Hold ACTIVE; 7 migrations applied hosted (incl. `20261123120002_auth_user_by_id_revoke_anon.sql`,
applied 2026-11-24, Path H); `20261123120000` / `20261123120001` not yet applied hosted.

**Worktree note:** the `fr40-final` worktree did not exist when this workstream
started; it was created by this workstream (`git worktree add -b work/fr40-final
~/workspace/ap-invoice-exception-agent-worktrees/fr40-final 3295b14`).

## 2. Carriage record (D-GAPS2-3) — Commit 1 `5c57797`

Carried from `work/fr40-runbook` @ `d30157b` (which had merged `work/fr40-gaps`
@ `8f4ca03` as `b7d2332`):

| File | Source SHA (blob on `d30157b`) | Carried blob |
|---|---|---|
| `docs/project/C03_PR9_COVERAGE_CHECK.md` | `5141ce6be34946497048177feade26a66978e155` (= blob on `8f4ca03`) | `5141ce6b…` (new file on this branch) |
| `docs/project/FOUNDER_DECISION_REGISTER.md` | `e431edf3d995a7cd5f070cbebbfda197986547eb` (= blob on `8f4ca03`; FR-30–FR-41 — base stopped at FR-29) | `e431edf3…` + D-ERP-2 fix (see below) |
| `docs/evaluation/REAL_DATA_VALIDATION_PROTOCOL.md` (E-08 protocol) | `f9538597c11e1fa6c698cf14f04cd038454b77fb` (= blob on `8f4ca03`) | `f9538597…` (new file on this branch) |

All three blobs were verified identical to the source after `git checkout d30157b -- <paths>`.

**D-ERP-2 fix** (applied while carrying the register; exactly one line changed,
verified by `git diff d30157b -- docs/project/FOUNDER_DECISION_REGISTER.md`):
in §FR-31, "Why it matters", replaced `full API 470/2/0 on the P7 branch` with
`full API 501 passed / 2 skipped / 0 failed on the canonical tree 60e6e4e (Gate G2 confirmation battery; 510/3/0 on the FR-40 hotfix tree 533d318)`.
Nothing else in the register was changed (the other `470/2/0` occurrences at
lines 1337, 1743, 2413 are different strings/contexts and are untouched).

Commit 1: `5c5779746b55c82b63b19f0c9ab8eccc609773f1`, tree
`3c07117b089ec99ddc58fbe88ed01441419420d4`, parent `3295b14`.

## 3. Runbook reconciliation — Commit 2 `4d21cad`

Carried from `d30157b` (source blobs: runbook `e8ad0984499a479914ac79381505ce015772f15a`,
approval package `39965eaa2d415bcf56aa51d9be5939638ea39e8e`,
GO-NO-GO `aee47300f691bd2237ecdd0fbcfc4e557150347d`):

- **Path H now points at `work/fr40-final` @ `5c57797`, tree `3c07117b…`**
  (the carriage commit — the hotfix content commit). Path R still `60e6e4e` /
  post-deploy `20261123120001…` / rollback proof `3e508b4`.
- **MIG4-01 is RESOLVED on the hotfix tree** by the GAPS2 allowlist fix
  (`3295b14`: accepts `{v1+v2-applied, 20261123120002…}`, rejects
  `20261123120001…`). Any future fold-in of `02` into the broader release MUST
  carry the allowlist fix with it — the fix lives on the hotfix tree, NOT on
  `60e6e4e`.
- **Scratch tree `d0df86b9…` is SUPERSEDED** by the real commit chain
  (`60e6e4e` → `533d318` → `3295b14` → `5c57797` → `4d21cad`). Do not use it.
- **FR-03: TBD-pending-Wave-4.** FR-03 must name the Wave 4 docs branch tip
  SHA; that branch is NOT YET BUILT. Exact instruction (runbook §R1,
  Appendix C): when the Wave 4 docs branch exists, FR-03's reply must name its
  branch name and its tip SHA verbatim
  (`FR-03: approve merge of <wave-4-docs-branch> @ <tip-SHA>`); a reply naming
  any other branch or SHA authorizes nothing. Do NOT name `134c619`,
  `work/preflight-final-docs`, `work/fr40-runbook`, or `work/fr40-final`.
- **Both verdicts stay NO-GO** (FR-41 + FR-39 for Path H; FR-02/FR-03/FR-39/
  FR-34 + CI + credits for Path R).

Commit 2: `4d21cadcbaec4612cf1650f51052d8eb794df227`, tree
`e4ba3cde0f36648cdbddeaa3a584887b6dddc58a`, parent `5c57797`.
**This is the battery tree: the mandatory final regression ran on this exact
tree (§5).**

## 4. Tree lineage (Gate A lineage check)

```
main 23d622d (tree 78316c03…)
  └─ 60e6e4e (tree d5db9edd…) — Path R candidate, UNCHANGED
       └─ 533d318 (tree 77d565a6…) — FR-40 hotfix commit
            └─ 3295b14 (tree 90093d91…) — GAPS2 (Milestone 2)
                 └─ 5c57797 (tree 3c07117b…) — Wave 3 carriage + D-ERP-2
                      └─ 4d21cad (tree e4ba3cde…) — Wave 3 runbook reconciliation
                           └─ <this record commit> (docs-only; see §9)
```

Verified with `git log --format='%h %p %s'` and `git rev-parse`: every parent
is as shown, no unexpected commits. The broader candidate remains `60e6e4e`
(separate path, unchanged).

**Self-reference note (for the coordinator):** a runbook inside a commit cannot
name that commit's own future SHA. The runbook's Path H therefore names the
carriage commit `5c57797` (the hotfix content commit, produced by step 2) — the
same convention as `d30157b`, whose runbook named `533d318` while itself being
a later commit. The battery-verified final candidate is Commit 2 (`4d21cad` /
tree `e4ba3cde…`); this record commit adds ONLY this file (docs-only, §9).

## 5. Mandatory final regression — ALL GREEN except npm audit (BLOCKED)

All items ran on the EXACT final tree `4d21cad` / tree `e4ba3cde…`
(verified at the head of the E2E and Docker-build logs). Log directory:
`~/workspace/fr40-final-logs/final/`. Every pytest/E2E run used ONLY
`flock ~/workspace/fr40-test-lock` plus a `ps` check for sibling pytest
before starting (per the task instruction — see §8 item 4 for the
runbook's differing "program lock" wording). TMPDIR was the worktree's
`_final-tmp/` throughout.

### 5.1 API suite — GREEN (run 2)

| Run | Result | Log |
|---|---|---|
| Run 1 | **INTERRUPTED, not failed** — SIGTERM at ~19:59 UTC, 42% + 14 dots (~230/514 tests), 0 failures shown. Cause: VM replacement wiped apt PostgreSQL binaries + the `postgres` OS user mid-run. | `02-api-full.log` + `02-api-full-RUN1-INTERRUPTED.txt` |
| Run 2 (clean rerun) | **511 passed, 3 skipped, 0 failed**, 481 warnings, 42:47, exit 0. 514 tests collected. +1 passed vs 510 on `533d318` = the new GAPS2 monitoring test (8→9). | `02b-api-full-rerun.log` |

Command: `cd apps/api && PYTHONPATH=src TMPDIR=<worktree>/_final-tmp flock
~/workspace/fr40-test-lock .venv/bin/python -m pytest tests/ -q`.

### 5.2 Web — GREEN

| Check | Result | Log |
|---|---|---|
| vitest | **145 passed / 145** (23 files), exit 0 | `05-web.log` |
| `tsc --noEmit` | exit 0 | `05-web.log` |
| `pnpm lint` (ESLint) | exit 0 | `05-web.log` |
| `pnpm build` | exit 0, 11 routes | `05-web.log` |

The build ran BEFORE any dev server started (AGENTS.md rule: never
`pnpm build` while `next dev` serves the same dir). pnpm 9.12.3
(`~/.local/bin` on PATH), node v24.22.1.

### 5.3 E2E — GREEN (run 2, full suite, honest history)

| Run | Result | Log |
|---|---|---|
| Run 1 | **INTERRUPTED, not failed** — SIGTERM at ~21:50 UTC by a second VM replacement (same pattern: PG binaries + `postgres` user wiped). At kill: **41 passed, 4 failed, 12 never ran**. The 4 failures were all timeouts, consistent with environment slowness under sibling load, and Playwright prints failure details only at the end, so no per-failure error text survives from run 1: #2 login.spec "clerk can sign in and reaches the dashboard" (50.9s); #4 login.spec "approver and viewer can sign in" (48.2s); #11 a11y.spec "exception detail page has no accessibility violations" (57.5s); #16 audit.spec "audit log lists events and the hash chain verifies intact" (1.4m). Fixture PDFs regenerated by run 1 were reverted; `tsconfig.tsbuildinfo` reverted; run scratch `storage/` removed. | `06a-e2e-run1.log` + `06a-e2e-run1-INTERRUPTED.txt` |
| Run 2 (clean rerun) | **57 passed / 57, 16.9m, exit 0.** All four run-1 timeouts passed: login #2 in 12.6s, login #4 in 1.6m, a11y #11 in 44.2s, audit #16 in 58.1s — confirming the run-1 failures were environmental slowness, NOT app defects. No code changed between runs. | `06b-e2e-run2.log` |

Run 2 per-spec counts (56 specs + 1 auth.setup = 57): a11y 9, screen-reader
8, session-security 6, errors 6, session-expiry 5, security-headers 5,
login 5, zoom-200 4, reject 2, p2-frontend-fixes 2, upload-clear 1,
exception-approve 1, duplicate 1, audit 1. Command: `cd apps/web &&
flock ~/workspace/fr40-test-lock pnpm exec playwright test`
(`make e2e`; webServer runs `scripts/e2e-servers.sh`, global.setup
re-seeds the dev DB — 22 invoices seeded in run 2 — and regenerates
fixtures). Post-E2E dev DB state (superuser count; the app role reads 0
without a tenant claim — expected RLS, see §8 item 5): **35 invoices,
137 audit events, 2 tenants** — identical to Gate G's drill source state.

### 5.4 Lint / types / secrets / dependencies — GREEN

All in `03-lint-types.log`: `ruff check src tests` exit 0 ("All checks
passed!"); `ruff format --check src tests` exit 0 (99 files); `mypy src`
exit 0 ("Success: no issues found in 42 source files"); secret scan =
CI `secrets` job exact grep patterns (private keys, `AKIA…`,
`sk-live-…`, `ghp_…`, `xox[baprs]-…`, excluding `.git`/`node_modules`/
`.venv`/`.next`/lockfiles): **NO MATCHES, exit 0**; `pip-audit`
(`.venv/bin/pip-audit`): **"No known vulnerabilities found", exit 0**
(cache warnings only).

### 5.5 npm audit — BLOCKED (never PASS)

`04-npm-audit.log`: `pnpm audit` → `ERR_PNPM_AUDIT_BAD_RESPONSE`, 403
`policy_denied` on `https://registry.npmjs.org/-/npm/v1/security/audits`,
exit 1. Recorded as BLOCKED, never a PASS. (The alternate audit from
the NPM workstream — 11 advisories, CONDITIONAL — stands; it was not
re-run here.)

### 5.6 Docker (buildah) — GREEN

Image `localhost/ap-invoice-api:fr40-final`, id `ce3abcc976da…`, 561 MB.
Built with `buildah --storage-driver vfs bud --isolation chroot`
(proxy build-args, host uv-cache volume mount). Build log
`07a-docker-build.log`: **exit 0; 0 occurrences of the proxy
credential** in the log. (Base images re-pulled: VM replacements wipe
`/var/lib/containers`, so the Gate G image was gone.)

| Check | Result | Log |
|---|---|---|
| Fail-closed | **PASS, exit 1** — no `DATABASE_URL` → the superuser guard message ("DATABASE_URL is the built-in superuser default … The server will not silently connect as the Postgres superuser"). `buildah run` takes a container, not an image — working container created with `buildah from` first. | `07c-docker-failclosed.log`, `07c-docker-container.txt` |
| Healthy startup | **PASS** — container's uvicorn served `/health` as `{"status":"ok","service":"ap-invoice-api","llm_provider":"none","erp_adapter":"mock","db":"up","schema_version":"20261123120002_auth_user_by_id_revoke_anon.sql"}` — exactly the expected post-hotfix value. | `07d-docker-health.json`, `07d-docker-server.log` |
| Monitoring snippet (verbatim allowlist from `monitoring.yml`) | **PASS, exit 0** — live value ACCEPTED; control: `20261123120001…` REJECTED, `v1+v2-applied` still ACCEPTED. | `07e-monitoring-live-check.log` |
| docker-smoke.yml health assertion | **PASS** — live `schema_version` matches its exact regex `"schema_version":"[0-9]{14}_[a-z0-9_]+\\.sql"` (line 133). | `07d-docker-health.json` |
| Restricted app role | **PASS, exit 0** — `ap_invoice_app`, not superuser, no `bypassrls` (equivalent to Gate G's `('ap_invoice_app', False, False)`). | `07f-docker-role-check.log` |

The app-role `DATABASE_URL` was passed via an env file copied into the
working container at `/app/.env` (the RC4 pattern — `buildah run` has
no `--env-file` flag; see §8 item 3). Working container removed after
the checks; env file deleted; port 8000 free; image retained locally.
Cosmetic: build log carries the HEALTHCHECK warning "HEALTHCHECK is not
supported for OCI image format and will be ignored" (same as Gate G).

### 5.7 Migration compatibility — GREEN

`07b-migrate-ci-scratch.log`: `scripts/migrate-ci.py` against an empty
scratch DB `ap_invoice_scratch` — **all 10 migrations applied cleanly
in order** (auth stub first, then v1, …, `20261123120001`,
`20261123120002`), exit 0; `schema_migrations` = **10 rows**,
max = `20261123120002_auth_user_by_id_revoke_anon.sql`. Second run:
all 10 "already applied", exit 0 (**idempotent**). Scratch DB dropped
afterwards. (Runs used the postgres OS user over the local socket: the
superuser has no TCP password — `host … scram-sha-256` — and the
worktree files are root-owned 770/660, so `chmod o+r`/`o+x` on
`scripts/migrate-ci.py` + `supabase/migrations/*` and `chmod a+rX` on
the system psycopg install were needed first; see §8 item 1.)

### 5.8 Local synthetic backup + restore drills (all 10 migrations) — GREEN

Source: `ap_invoice_dev` in its post-E2E-run-2 seeded state (35 invoices,
137 audit events). Worktree `apps/storage` symlink → main checkout's
storage (documented worktree convention, untracked, not committed).

| Drill | Result | Log |
|---|---|---|
| Backup (`scripts/backup-drill.sh`) | **PASS, exit 0.** 21 tables snapshotted; dump 128K, sha256 `82ef49d5e909a7c04e1d7be7a53ca425da24ac7940cff4bb8176e4c784f63236`; storage 312 files, 7.7M; manifest lists all 10 migrations; restore into drill DB 7s; row counts all match; documents 1 checked / 0 missing / 0 hash mismatches (13 out of scope — other worktrees' E2E uploads, expected locally); audit chain intact (137 events, tenant 1); RLS ALL PASS (20 tables; no-claims sees 0; demo claims see own-tenant 36 incl. fixture; cross-tenant probe denied; cross-tenant INSERT denied). | `08a-backup-drill.log` |
| Restore (`scripts/restore-drill.sh _bootstrap-logs/backup-drill`) | **PASS, exit 0.** Manifest dump SHA-256 matches; restore 9s; schema_migrations matches the repo (10 files) AND the manifest (10 files); all 21 tables match the manifest; FORCE RLS on all app tables, 21 policies (matches source); storage copy matches `storage.sha256`; documents 1 checked / 0 missing / 0 mismatches; audit chain intact (137); RLS ALL PASS. | `08b-restore-drill.log` |

(First restore-drill invocation, without the backup-dir argument,
exited 1 on usage — operator error, not a drill failure; the correct
invocation passed. See §8 item 2.)

## 6. Hotfix rollback verification, Phase 16 — PASS

Log `09-phase16-rollback.log`. Scratch DB `ap_invoice_fr40_rollback`,
built from the **6 hosted migrations** (v1, tenant_settings,
fix_memberships_rls, explanation_source, force_rls_app_role,
fix_auth_uid_empty_claims) — the local-only auth stub
(`20261114130000`) was applied as scaffolding only (v1 references
`auth.users`) and was NOT recorded in `schema_migrations`. Supabase
platform roles (`anon`, `authenticated`, `service_role`, NOLOGIN) were
created and EXECUTE on `auth_user_by_id` was granted to them to
simulate the hosted platform default privileges; a synthetic user
(`aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa`,
`rollback-synthetic@example.test`) was inserted into `auth.users` so
the oracle call had data to return. The function is owner `postgres`,
SECURITY DEFINER, `search_path=auth, public` — as recorded hosted.

| Step | proacl (`auth_user_by_id`) | anon oracle call |
|---|---|---|
| **RED baseline** (pre-hotfix hosted state) | `{postgres=X/postgres,ap_invoice_app=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres}` — the exact 5-grantee set | **SUCCEEDS** — returns the synthetic email (vulnerability reproduced on synthetic data) |
| **Apply `20261123120002`** | `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}` — the exact 3-grantee set; `schema_migrations` = 7 rows | **REFUSED** — `ERROR: permission denied for function auth_user_by_id`, exit 1. Intended caller `ap_invoice_app` still succeeds (returns the synthetic email). |
| **Backout** = `DROP FUNCTION public.auth_user_by_id(uuid)` + `DELETE FROM schema_migrations WHERE filename = '20261123120002…'` (function count 0, `schema_migrations` back to 6), then re-create from the creating migration (`20261115130000`, MIG4-02: restore must re-apply the creating migration first) + re-grant the platform defaults | `{postgres=X/postgres,ap_invoice_app=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres}` — the exact 5-grantee set again | **SUCCEEDS again** — returns the synthetic email. RED restored. |
| **Re-apply `20261123120002`** | `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}`; `schema_migrations` = 7 rows | **REFUSED again** — `permission denied`, exit 1. |

**Verdict: PASS — RED → GREEN → RED → GREEN, every proacl exact, anon
refused in both GREEN states, intended caller unaffected.**
Note: the runbook's operational backout (§H5) is the one-statement
re-grant (`GRANT EXECUTE … TO anon, authenticated` + DELETE row) and
reaches the same RED end state without dropping the function; the
DROP-function backout verified here is the Phase 16 procedure from the
task brief. Scratch DB and the three simulated platform roles were
dropped afterwards (nothing left behind).

The broader-release Git rollback proof `3e508b4` **STANDS** — the
`60e6e4e` tree is unchanged; it was not redone.

## 7. npm audit (recorded)

BLOCKED — see §5.5 (`04-npm-audit.log`): `pnpm audit` → 403
`policy_denied` on the npm audit endpoint, exit 1. Recorded as BLOCKED,
never a PASS. No npm audit result is claimed for the final tree.

## 8. Discrepancies found

1. **Two VM replacements hit this workstream** (SIGTERM kills, exitSignal
   15 — neither was a test failure; precedent followed: Gate G's
   interrupted-run-1 / clean-rerun-2 pattern). (a) API suite run 1
   interrupted ~19:59 UTC; (b) E2E run 1 interrupted ~21:50 UTC. Each
   wiped apt PostgreSQL binaries + the `postgres` OS user (`.pgdata`
   survived). Recovery, twice: the cell os-intent replay restored
   `postgresql-16` (16.15) and the `postgres` user as **uid 103** —
   matching `.pgdata` ownership, so NO chown was needed; the system
   cluster `/var/lib/postgresql/16/main` existed but was DOWN (no
   port-5432 shadowing either time); `chmod 711 /home/hatch` +
   `bash scripts/db-start.sh` from the MAIN checkout (the worktree has
   no `.pgdata`) recovered the cluster, exit 0 (logs `09b-db-restart.log`,
   `09d-db-restart2.log`). System-wide `psycopg[binary]` 3.3.9 had to be
   reinstalled after EACH replacement (logs `09c-`, `09e-psycopg-reinstall*.log`;
   needed by E2E global.setup's `python3 scripts/check_test_env.py`).
   `postgresql-16-pgvector` was NOT reinstalled the second time —
   verified unnecessary: the dev DB's only extension is `plpgsql`
   (no `vector` in use). **Umask trap found twice:** pip installs land
   with 770/660 perms under the VM's umask 0007, so the `postgres` OS
   user could not read the system psycopg (`import psycopg` resolved to
   an empty namespace package, `__file__ = None`) until `chmod -R a+rX`
   on the psycopg dist-packages dirs; the worktree files are likewise
   root-owned 770/660, so `chmod o+r`/`o+x` on `scripts/migrate-ci.py`
   + `supabase/migrations/*` was needed for the postgres-user runs.
2. **Restore-drill first invocation missing its argument** (exited 1 on
   usage: `restore-drill.sh <backup_dir> [source_db] [work_dir]`) —
   operator error, corrected; the correct invocation passed. Preserved
   honestly; the failed invocation is not counted as a drill result.
3. **`buildah run` has no `--env-file` flag** — the healthy-container run
   used the RC4 pattern instead (env file with the app-role DATABASE_URL
   copied into the working container at `/app/.env`, container + file
   removed afterwards). The credential never appeared on a command line
   or in any log (build log checked: 0 occurrences).
4. **Lock-file wording differs between the task and the runbook:**
   runbook appendix A-12 / GO-NO-GO §7 item 17 say "use the program
   lock" (`~/workspace/preflight-test-lock`); this workstream used ONLY
   `~/workspace/fr40-test-lock` per the task instruction. Recorded here;
   the historical docs were NOT edited.
5. **App-role counts read 0 without a tenant claim** — expected RLS
   behaviour, not missing data. The post-E2E dev DB holds 35 invoices /
   137 audit events as counted by the superuser; the app role sees 0
   with no claims set (verified in both drills' RLS step 7).
6. **Docker build log HEALTHCHECK warning** — "HEALTHCHECK is not
   supported for OCI image format and will be ignored. Must use `docker`
   format" — cosmetic, same as Gate G; the image's runtime behaviour is
   unaffected.
7. **MEMORY.md changed during this session** (PactScope F-19 completion,
   recorded 2026-11-24 ~03:12 PKT) — unrelated to this PayableFix
   workstream; noted only as background. No other file outside this
   branch was modified by this workstream.

## 9. This record commit (docs-only addendum)

This file is Commit 3 on `work/fr40-final`. A file cannot name its own
future SHA, so this section states the verification instead of a
self-referential hash: the commit's SHA and tree are recorded in the
coordinator's final report for this workstream. Verify with:

```
git log -1 --format='%H %T %P %s' work/fr40-final
git show --stat HEAD   # exactly 1 file changed: FINAL_INTEGRATION_RECORD.md
git diff 4d21cad HEAD --stat   # exactly 1 file, docs-only
```

The battery-verified final candidate remains Commit 2 (`4d21cad` / tree
`e4ba3cde…`); this commit adds ONLY this record file and changes no
code, migration, test, or runbook content. The final candidate for
Path H is therefore:

- **Hotfix candidate: `work/fr40-final` @ `4d21cadcbaec4612cf1650f51052d8eb794df227`, tree `e4ba3cde0f36648cdbddeaa3a584887b6dddc58a`.**
- Broader candidate (separate path, unchanged): `work/preflight-gate-g` @ `60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da`, tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`.
