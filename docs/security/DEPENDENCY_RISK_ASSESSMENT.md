# Dependency Risk Assessment — PayableFix frozen candidate 949a5ba

**Scope:** Task 5 of the Final Release Unblocking program (local verification +
documentation only). **Candidate:** `work/posthotfix-candidate` @
`949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`, tree
`72223e07d72a051e9c72adc928c40c4653e1e22b`. **Date:** 2026-11-24.
**Author:** Task 5 agent. **Status:** assessment only — no code, dependency,
or candidate change; no upgrade is proposed into the frozen candidate.

## Retained results (verbatim, final battery on frozen 949a5ba — GREEN all 12 areas)

- API: **512 passed / 2 skipped / 0 failed**
- Web: **vitest 145/145**, tsc 0, eslint 0, build 0 (11 routes)
- E2E: **57/57** (clean rerun)
- Monitoring: **9/9**
- Docker build + restricted-role smoke: **PASS**
- Local backup/restore drill: **PASS**
- gitleaks: 0 real secrets (17 raw findings classified false positives / synthetic)
- pip-audit: **PASS** ("No known vulnerabilities found", pip-audit 2.10.1)
- **npm audit: BLOCKED** — egress proxy 403 `policy_denied`
  (`POST /-/npm/v1/security/audits not permitted by policy`). It is recorded
  here as BLOCKED, not as a pass, and nothing in this document upgrades it.
- **Hosted CI: NEVER RUN.**
- OSV alternate (querybatch over the resolved lockfile): **7 findings, all in
  dev-only test tooling** (see §2). Risk LOW for the shipped bundle — this
  assessment is the evidence for that claim, including its limits (§5).

Battery evidence read for this assessment:
`~/workspace/posthotfix-final-logs/battery/SUMMARY.md` (area 12),
`12-osv-findings.json`, `12-osv.log`, `12-osv-deps.json`, `12-osv-run.py`,
`11-12-scans.log`.

## 1. Verification method

All checks were run read-only against the frozen-candidate worktree
`~/workspace/ap-invoice-exception-agent-worktrees/posthotfix-candidate/`
(HEAD re-verified `949a5ba`, tree `72223e07…`, `git status` clean before and
after). No commit, push, deploy, or hosted action was taken.

1. **Direct vs dev classification** — `apps/web/package.json`: `dependencies`
   are exactly `@supabase/supabase-js`, `@tanstack/react-query`,
   `lucide-react`, `next`, `react`, `react-dom` (lines 2–9). `vitest` is a
   `devDependency` (`"vitest": "^3.2.0"`, line 27); `@vitest/mocker`,
   `tinypool`, `glob`, `minimatch` appear **nowhere** in `package.json` — they
   are transitive only. `pnpm-lock.yaml` `importers` section confirms the
   split: `dependencies` lines 8–25 (`next` line 20, `react` line 23,
   `@supabase/supabase-js` line 11) vs `devDependencies` lines 26–76
   (`vitest` line 75, `@vitest/coverage-v8` line 57).
2. **Dependency-closure analysis** — the `snapshots:` section of
   `apps/web/pnpm-lock.yaml` was parsed into a dependency graph (dependencies
   and optionalDependencies kept separate). Two closures were computed from
   the six production roots (`next@15.5.29`, `react@19.3.1`,
   `react-dom@19.3.1`, `@supabase/supabase-js@2.119.0`,
   `@tanstack/react-query@5.107.1`, `lucide-react@1.73.0`):
   - **Production closure, non-optional edges only: 26 packages.**
   - **Production closure, optional edges included: 109 packages**
     (the extra 83 are `@next/swc-*` binaries, `sharp` + `@img/*`, `@babel/*`
     via `styled-jsx`, and `@playwright/test` via `next`'s optional
     dependency — none of them is a flagged package).
   - **None of the five flagged packages is in either production closure.**
     All five are reachable only from the dev roots (`vitest`,
     `@vitest/coverage-v8`).
3. **Fresh production build + bundle grep** — one verification-only
   `pnpm build` was run in the candidate worktree (no dev server running;
   `node_modules` there is a symlink to the main checkout's
   `apps/web/node_modules`, created by the battery). It exited 0 with the
   same 11 routes as the battery. The resulting `.next/` (161 files) was
   grepped for `vitest`, `tinypool`, `@vitest/mocker`, `minimatch`, and
   `glob` as a package reference. **Zero hits in shipped output** except one
   documented non-shipment below. The `.next/` directory and a scratch
   `TMPDIR` were deleted afterwards; `git status` is clean (the build also
   left tracked `apps/web/tsconfig.tsbuildinfo` unmodified).
4. **Server-trace check** — all 16 `.next/**/*.nft.json` server-trace files
   were inspected: the only `node_modules` packages they reference are
   `next` and `styled-jsx`. No flagged package appears in any server trace.
5. **API image** — `apps/api/Dockerfile`: `FROM python:3.12-slim`,
   `uv sync --frozen --no-dev`, copies only `apps/api/src`. There is no Node,
   no npm, and no web code in the image build. Root `.dockerignore`
   additionally excludes `apps/web/node_modules` and `apps/web/.next` from
   the build context. No npm package of any kind can be in the API image.
6. **Source-import check** — no file under `apps/web/app/`,
   `apps/web/components/`, or `apps/web/lib/` imports `vitest`,
   `@vitest/mocker`, `tinypool`, `glob`, or `minimatch`. `vitest` is imported
   only by test files under `apps/web/__tests__/` (e.g.
   `__tests__/approvals.test.tsx:2`,
   `import { beforeEach, describe, expect, it, vi } from "vitest"`) and by
   the dev-only `vitest.config.ts` (`import { defineConfig } from
   "vitest/config"`). Test files are never imported by application code and
   are not part of the `next build` output.
7. **Production runtime deps re-check** — `12-osv-deps.json` (the exact
   package→version map the battery queried) contains `next: 15.5.29`,
   `react: 19.3.1`, `@supabase/supabase-js: 2.119.0`, `react-dom: 19.3.1`,
   `@tanstack/react-query: 5.107.1`, `lucide-react: 1.73.0`; the OSV run
   returned **zero** findings for every one of them (the 7 findings in
   `12-osv-findings.json` are the complete result set over the 562 queried
   packages). Caveat in §5 (L3): two transitive production-closure versions
   were never queried because of the OSV script's name-dedup (see §5).

## 2. Per-finding verification (7/7 dev-only)

| # | Package | Version | Advisory | Severity | Fixed in | Why dev-only (exact chain) | Residual risk |
|---|---------|---------|----------|----------|----------|----------------------------|---------------|
| 1 | `vitest` | 3.2.7 | GHSA-82fw-gwwq-j7x9 (path traversal via redirect mock) | CVSS 3.1, Confidentiality: High (battery SUMMARY; numeric score not recorded in OSV JSON) | 4.1.11 | Direct `devDependency` (`package.json:27`, spec `^3.2.0`; lockfile importer `devDependencies`, line 75). Only reachable from dev roots; not in either production closure (§1.2). Imported only by `__tests__/*` and `vitest.config.ts`. | Local test runs only (§4). |
| 2 | `@vitest/mocker` | 3.2.7 | GHSA-82fw-gwwq-j7x9 (same advisory as #1) | CVSS 3.1, Confidentiality: High (as #1) | 4.1.11 | Transitive only (not in `package.json`). Direct dependency of `vitest@3.2.7` (lockfile snapshot line 5464: `'@vitest/mocker': 3.2.7(...)`). Chain: devDep `vitest` → `@vitest/mocker`; also devDep `@vitest/coverage-v8` → `vitest` → `@vitest/mocker`. Not in either production closure. No app-source import. | Local test runs only (§4). |
| 3 | `@vitest/mocker` | 3.2.7 | GHSA-qxg6-89mg-rqv8 (code injection via unauthenticated manual mock registration; requires a reachable dev server + a developer browser loading the mocked module) | Medium — CVSS 3.1 **4.7** (`AV:N/AC:H/PR:N/UI:R/S:C/C:L/I:L/A:N`) | 4.1.12 | Same chain as #2. | Local test runs only (§4). Note: the exploit path needs a *development* server; no dev server is deployed. |
| 4 | `glob` | 10.5.0 | GHSA-3g3m-2fjr-6pw4 (AbortSignal bypass / post-timeout filesystem traversal, DoS-ish) | Moderate | 14.0.2 | Transitive only. Direct dependency of `test-exclude@7.0.2` (lockfile snapshot line 4410–4416), which is a direct dependency of `@vitest/coverage-v8@3.2.4` (snapshot line 5290ff). Chain: devDep `@vitest/coverage-v8` → `test-exclude` → `glob`. Not in either production closure. No app-source import. | Local test runs only (§4). |
| 5 | `minimatch` | 9.0.9 | GHSA-g3hv-75wg-m249 (DoS via globparts amplification; needs an attacker-controlled glob pattern) | Medium — CVSS **6.9** | 11.0.1 | Transitive only. Direct dependency of `glob@10.5.0` (lockfile snapshot line 4414: `minimatch: 9.0.9`). Chain: devDep `@vitest/coverage-v8` → `test-exclude` → `glob` → `minimatch`. Not in either production closure. No app-source import. Patterns here come only from the repo's own test/coverage config, never from user input. | Local test runs only (§4). |
| 6 | `tinypool` | 1.1.1 | GHSA-5gmw-xhrv-c9v3 (prototype pollution in worker options → RCE) | Critical | 2.1.1 | Transitive only. Direct dependency of `vitest@3.2.7` (lockfile snapshot line 5480: `tinypool: 1.1.1`). Chain: devDep `vitest` → `tinypool`. Not in either production closure. No app-source import. Exploitable only when running untrusted code through vitest workers (local test runs). | Local test runs only (§4). Highest-severity item in this assessment; still dev-only. |
| 7 | `tinypool` | 1.1.1 | GHSA-85c8-ppgw-ccpr (prototype pollution in `run()` options → RCE) | Critical | 2.1.2 | Same chain as #6. | Local test runs only (§4). |

**Result: 7/7 findings verified dev-only. No exceptions.**

Severity note: the OSV output (`12-osv-findings.json`, `12-osv.log`) records
`severity: []` and an empty `summary` for all 7 findings — the battery script
kept only the advisory IDs. Severities and fixed versions in the table come
from the battery `SUMMARY.md` area-12 note (finding #1) and from the public
advisory records for the rest (GitHub/OSV advisory pages, consulted
2026-11-24). No severity figure was invented; where only a qualitative band
was available it is recorded as such.

## 3. What does NOT ship (the one grep hit, explained)

The bundle grep found exactly one file mentioning a flagged name:
`.next/cache/.tsbuildinfo` contains path strings such as
`.../node_modules/.pnpm/@vitest+spy@3.2.7/.../@vitest/spy/dist/index.d.ts`
(and the same for `@vitest/pretty-format`, `@vitest/utils`). This is **not**
shipped code:

- It is a TypeScript incremental-build info file: it lists the `.d.ts` files
  `tsc` saw while type-checking the test files (which import `vitest`). It
  contains file *paths only* — no executable code from any `@vitest/*`
  package, and no `vitest` / `tinypool` / `glob` / `minimatch` runtime code.
- It lives under `.next/cache/`, the build cache. The Netlify Next.js Runtime
  serves pages/functions built from `.next/server` + `.next/static` (traces
  in §1.4 reference only `next` and `styled-jsx`); the cache directory is
  not a served asset.
- The same path references already exist in the **tracked** file
  `apps/web/tsconfig.tsbuildinfo` in the candidate tree (it records the same
  `@vitest/*` `.d.ts` files from `tsc --noEmit` type-checking the tests).
  That file is build metadata in the repo, not application code and not part
  of the deployed bundle.

No other file in the 161-file production build output mentions any flagged
package. The deployed web artifact therefore contains none of the seven
findings' code, and the API image contains no npm code at all (§1.5).

## 4. Conclusion

**The dependencies genuinely do not affect the deployed application.**
All 7 OSV findings are in packages that are development-only test tooling
(`vitest`, `@vitest/mocker`, `tinypool`, `glob`, `minimatch`), reachable only
through the devDependencies `vitest` and `@vitest/coverage-v8`; none of them
is in the production dependency closure (26 packages non-optional, 109
including optional), none is imported by application source, none appears in
the fresh production build output or in any server trace, and none can be in
the Python-only API image. The production runtime dependencies named by the
battery (`next` 15.5.29, `react` 19.3.1, `@supabase/supabase-js` 2.119.0)
returned zero OSV findings at the queried versions.

## 5. Limits of this assessment (read before accepting)

- **L1 — npm audit stays BLOCKED, not passed.** The `pnpm audit` 403
  (`policy_denied`) is an egress-proxy block, not a clean result. The OSV
  querybatch is an *alternate* check, not an equivalent one. This assessment
  does not change that status.
- **L2 — OSV run did not query every resolved version.** The battery script
  (`12-osv-run.py`) builds its query map keyed by package *name*
  (`deps[name] = ver`, last wins), so of the 589 lockfile `packages` entries
  only 562 unique names were queried; **27 version-instances across 22
  multi-version names were never queried.** One of them matters for this
  assessment: **`minimatch@10.2.6`** — a direct dependency of
  `test-exclude@7.0.2` (same dev-only chain as finding #5) — falls inside
  the GHSA-g3hv-75wg-m249 affected range (7.0.0–<11.0.1) and is listed under
  that GHSA by OSV-derived sources, but the battery run never queried it.
  It is therefore an **eighth, same-advisory instance that is dev-only by
  the same chain but was not established by the battery's OSV run**.
  (`minimatch@3.1.5`, the third version in the lockfile, predates the
  affected range — the vulnerable code was introduced in 7.0.0 — and is not
  affected by this GHSA.)
- **L3 — Two unqueried versions sit inside the production closure.**
  `postcss@8.4.31` (a direct dependency of `next@15.5.29`) and
  `tslib@2.8.1` are in the 26-package non-optional production closure but
  were never queried (the run queried `postcss@8.5.33` and `tslib@2.9.1`
  instead). The "production runtime deps clean" claim in §4 is therefore
  verified **only for the versions actually queried** (including `next`,
  `react`, `react-dom`, `@supabase/supabase-js`, `@tanstack/react-query`,
  `lucide-react` themselves). For `postcss@8.4.31` and `tslib@2.8.1` this
  battery establishes **neither clean nor vulnerable — status unknown**.
  A targeted OSV query for exactly those two versions is the correct
  follow-up; it is not part of this release and does not change the
  candidate.
- **L4 — Severity gaps.** See the severity note in §2: OSV returned no
  severity/summary for any finding; the severities tabulated here come from
  the battery SUMMARY and public advisory records.

## 6. Residual-risk statement (for founder acceptance)

> **What the founder is accepting if this release proceeds with these
> dependencies unchanged:**
>
> 1. **Local test-run exposure only, no production exposure.** The seven
>     advisories (including the two Critical `tinypool` prototype-pollution
>     → RCE advisories) affect code that runs only when a developer runs the
>     test suite locally (`vitest` workers, coverage via
>     `@vitest/coverage-v8` → `test-exclude` → `glob`/`minimatch`). None of
>     that code ships in the deployed web app or the API image (§§2–3). The
>     realistic local exposure is: a malicious test file, mock, or glob
>     pattern in the repo (all of which are reviewed code in this private
>     repo) could abuse the test runner on the machine running the tests.
>     There is no known remote attack path against the deployed pilot from
>     these findings.
> 2. **An eighth same-advisory instance is accepted on the same basis:**
>     `minimatch@10.2.6` (GHSA-g3hv-75wg-m249, Medium 6.9) was not queried
>     by the battery's OSV run but sits in the identical dev-only chain;
>     it is accepted as dev-only, not as OSV-verified.
> 3. **Two production-closure versions are accepted with unknown OSV
>     status:** `postcss@8.4.31` and `tslib@2.8.1` were never queried by
>     the battery's OSV run (L3). No finding is known against them from
>     this work; equally, none was checked.
> 4. **npm audit remains BLOCKED** (egress-proxy 403), not passed. The OSV
>     alternate is accepted as the substitute evidence for this release.
> 5. **No upgrade into the frozen candidate.** Fixing these advisories
>     requires major-version bumps (`vitest` ≥ 4.1.12, `tinypool` ≥ 2.1.2,
>     `glob` ≥ 14.0.2, `minimatch` ≥ 11.0.1). None is applied here: any bump
>     would change the frozen candidate `949a5ba` and invalidate the
>     battery. The bumps are a **follow-up dependency update after this
>     release**, with its own test run — not part of this release.
> 6. **Follow-ups owed (not release blockers):** (a) targeted OSV query for
>     `postcss@8.4.31` + `tslib@2.8.1`; (b) targeted OSV query for
>     `minimatch@10.2.6` to close L2; (c) post-release dependency update
>     bumping the four packages above, verified by a full test run on its
>     own branch.
>
> Acceptance of this statement is acceptance of **known, bounded, local-only
> risk** — it is not a claim that the dependency tree is vulnerability-free.

## 7. Proposed placement on the new docs branch

- **File:** `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` (new directory
  `docs/security/`, alongside the existing `docs/compliance/` and
  `docs/evidence/` trees on the docs branch — no such directory exists there
  today, so this creates it).
- **Contents:** this document verbatim (it is written to stand alone: header
  with retained results, method, per-finding table, conclusion, limits,
  residual-risk statement).
- **References to add (by the docs-branch owner, not by this task — this task
  writes to the logs dir only):**
  - Release checklist / runbook security section: one line —
    "Dependency risk: OSV 7 findings, all dev-only — see
    `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` (§6 residual-risk
    statement requires founder acceptance; npm audit stays BLOCKED)."
  - Founder approval item: the §6 residual-risk statement is the text the
    founder accepts (do not paraphrase it into a shorter "dependencies OK").
- **Do not** file this under `docs/commercial/` (it is a security artifact,
  not a commercial one) and do not merge it into the battery `SUMMARY.md`
  (that file is the frozen battery record).

## Appendix — evidence index

| Evidence | Location |
|---|---|
| OSV findings (7) | `~/workspace/posthotfix-final-logs/battery/12-osv-findings.json` |
| OSV queried versions (562) | `~/workspace/posthotfix-final-logs/battery/12-osv-deps.json` |
| OSV run log | `~/workspace/posthotfix-final-logs/battery/12-osv.log` |
| OSV query script (shows name-keyed dedup) | `~/workspace/posthotfix-final-logs/battery/12-osv-run.py` |
| Battery summary, area 12 | `~/workspace/posthotfix-final-logs/battery/SUMMARY.md` |
| npm audit BLOCKED evidence | `~/workspace/posthotfix-final-logs/battery/11-12-scans.log` |
| Candidate `package.json` (deps lines 2–9, devDeps incl. `vitest` line 27) | candidate worktree `apps/web/package.json` @ `949a5ba` |
| Lockfile importers + snapshots | candidate worktree `apps/web/pnpm-lock.yaml` @ `949a5ba` |
| Fresh verification build (11 routes, exit 0) + `.next` grep | run 2026-11-24 in candidate worktree; `.next/` deleted afterwards, `git status` clean |
| API image (no Node/npm) | candidate worktree `apps/api/Dockerfile`, root `.dockerignore` @ `949a5ba` |
| Netlify publish shape (`publish = ".next"`, `command = "pnpm build"`) | candidate worktree `apps/web/netlify.toml` @ `949a5ba` |
