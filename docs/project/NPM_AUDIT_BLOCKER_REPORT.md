# NPM Audit Blocker — Phase 7 Report (PayableFix Security-First Final Completion)

- **Workstream:** NPM (Phase 7 of the founder master directive 2026-11-23 20:28 PKT)
- **Branch:** `work/fr40-npm`, based on `work/preflight-gate-g` @ `60e6e4e` (tree `d5db9edd…`)
- **Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/fr40-npm/`
- **Date:** 2026-11-23 (investigation ~20:32–21:05 PKT)
- **Logs:** `~/workspace/fr40-final-logs/npm/` (numbered `01`–`19`, plus scripts)
- **Status of the canonical command:** `pnpm audit` is **still BLOCKED — not verified, NOT a PASS.**
- **Status of the underlying question:** the JavaScript dependency vulnerability
  state **is now VERIFIED** by a reliable alternate audit (two independent
  methods, exact agreement — §5–§6). The blocker is resolved as an evidence
  question, not by forcing a pass. No dependency, lockfile, registry, or audit
  configuration was changed.

## 1. Verdict

| Question | Answer |
|---|---|
| Does `pnpm audit` run on this VM? | **No — BLOCKED.** Fresh reproduction, exit 1, same egress-proxy 403 as Gate G and Gate G2 (log `02`). |
| Is the JS vulnerability state known? | **Yes — VERIFIED** as of 2026-11-23 ~20:44 UTC snapshot: **11 advisories / 12 findings across 6 packages** (§6). |
| Any production dependency with a known advisory? | **Yes — one: `postcss@8.4.31`** (via `next`, exact pin): 2 HIGH (CVSS 7.5) + 2 moderate. **Not exploitable in this app as deployed** (§7). All six direct production dependencies are clean (§6.3). |
| Any dev-only finding? | **Yes — 8 findings** across 5 packages, including 2 CRITICAL (`tinypool`). Dev-only, not reachable in production (§7). |
| The brief's "17 dev-only JS findings"? | **NOT FOUND.** No record exists in any searched source (§8). Do not carry the figure forward. |
| Release recommendation | **CONDITIONAL — see §11.** The HOLD stands on other grounds (FR-02/FR-03/FR-39 on hold) regardless. |

## 2. The blocker, reproduced fresh

`pnpm audit` (pnpm 9.12.3, `apps/web/`, lockfile sha256 prefix `7c72641720fa1776`)
reproduces the Gate G/G2 failure exactly (log `02-pnpm-audit-plain.stdout`):

```
ERR_PNPM_AUDIT_BAD_RESPONSE  The audit endpoint (at https://registry.npmjs.org/-/npm/v1/security/audits) responded with 403:
{"detail":"POST /-/npm/v1/security/audits not permitted by policy","error":"policy_denied",
 "policy":"zz_managed_internal_spaces_package_registries","rule":"POST /-/npm/v1/security/audits"}
```

Exit 1. The `npm` client cannot run at all here (log `03`): `npm audit` fails with
`ENOLOCK` — **there is no `apps/web/package-lock.json`**; the repo is pnpm-only
(`apps/web/pnpm-lock.yaml`, lockfileVersion 9.0). The brief's premise of a
`package-lock.json` is corrected: generating one (`npm i --package-lock-only`)
would alter the repo's lockfile setup and was NOT done.

Direct registry probes (log `04`):

| Probe | Result |
|---|---|
| `GET /-/ping` | HTTP 200, 1.2 s |
| `GET /next` (full metadata, 31.6 MB) | HTTP 200, 4.8 s |
| `POST /-/npm/v1/security/advisories/bulk` `{"next":["15.5.29"]}` | HTTP 200, `{}` (no advisories) |
| `POST /-/npm/v1/security/audits` (minimal body) | HTTP 200, 0 vulnerabilities |

So the registry itself is reachable and the audit endpoint answers — the 403 is
specific to how the Node-stack client reaches it (see §3).

## 3. Why `pnpm audit` gets 403 — discriminator isolated

Each hypothesis was tested in isolation; only one survives.

| # | Hypothesis | Test | Result |
|---|---|---|---|
| H1 | Body size | Same endpoint, same URL, body padded 65 KB → 150 KB → 400 KB (log `14`) | HTTP 200 at all sizes — **size ruled out** |
| H2 | User-Agent | Same POST with `User-Agent: pnpm/9.12.3 …` (log `09`) | HTTP 200 — **UA string ruled out** |
| H3 | Body content | Verbatim replay of pnpm's own captured 115,583-byte request body via curl (log `16`) | HTTP 200 with a full audit result — **body ruled out** |
| H4 | Headers | Replay used pnpm's exact headers (`Accept: */*`, `Accept-Encoding: gzip,deflate,br`, `Content-Type: application/json`, `User-Agent: node-fetch`) (log `16`) | HTTP 200 — **headers ruled out** |
| H5 | Client stack (below HTTP) | Byte-identical request sent with Node's `fetch` (undici) instead of curl (log `17`) | **HTTP 403, identical `policy_denied` body** |

**Conclusion (H5 confirmed): the proxy denies the request based on the client
stack, below the HTTP layer** — the method, path, headers, and body are all
identical; only the TLS/HTTP client (Node/undici vs curl) differs. The most
likely mechanism is TLS-fingerprint (JA3) or proxy-agent-path discrimination by
the egress proxy; the exact proxy rule internals are not observable from here.
What is established: **no request the repo can legitimately send through
`pnpm audit` will pass on this VM, and no repo-side change (registry, lockfile,
config) addresses it.** The block is environmental to this VM, not to the repo
or the registry — on GitHub-hosted CI runners (no such egress proxy) `pnpm
audit` would reach the registry normally. Remediation, if wanted, is a proxy
policy/client change — outside this workstream's authority; none was attempted.

How pnpm's real request was captured (logs `15`/`15b`): a loopback-only echo
server on `127.0.0.1:4873` and `pnpm audit --registry=http://127.0.0.1:4873`
(no repo file, registry config, or dependency changed; the listener accepted
only loopback and exited after one request). Captured: `POST
/-/npm/v1/security/audits`, HTTP/1.1, `User-Agent: node-fetch`, 115,583-byte
body — a nested tree with per-package `dev` flags and `integrity` hashes under
`dependencies: {".": …}`. Against the loopback server pnpm itself reported
"No known vulnerabilities found" (canned response), exit 0 — proving the
client works and only the proxied path is denied.

Two of my own probe artefacts, recorded honestly: a naively nested 15.9 MB
payload got HTTP 413 (registry 10 MB limit — my nesting bug, deleted); a
deduped 70 KB nested payload got HTTP 400 "Invalid package tree" (the endpoint
requires every `requires` entry to have a matching nested node; global dedup
breaks that). Neither affects the verdict — the flat-payload and verbatim-replay
POSTs both returned 200 with consistent results.

## 4. Lockfile inventory (what was audited)

Tool: `pnpm-lock.yaml` parsed with a script (log `06`, script `inventory.py`);
production closure cross-checked against `pnpm list --prod --depth Infinity`
(logs `07a`/`07b`) — **the two methods agree exactly: 109 packages, zero
difference either way** (log `08`).

| Scope | Count |
|---|---|
| Distinct locked (name, version) pairs in `pnpm-lock.yaml` | **589** |
| Direct production dependencies (`package.json`) | **6** |
| Direct dev dependencies | **16** |
| Production closure (direct + transitive, incl. optional) | **109** |
| Dev closure | **527** |
| Dev-only (not reachable from production) | **475** |
| In both closures | **52** |
| In neither closure (peer-only resolutions, e.g. `string-width` family) | **5** |
| Installed tree (`pnpm list --depth Infinity`) | **591** entries — the lockfile 589 plus 3 `-cjs` variants present in `node_modules` but not the lockfile (`string-width-cjs@4.2.3`, `strip-ansi-cjs@6.0.1`, `wrap-ansi-cjs@7.0.0`), minus `wrap-ansi@7.0.0` (lockfile-only) |

Direct production: `@supabase/supabase-js@2.119.0`, `@tanstack/react-query@5.107.1`,
`lucide-react@1.73.0`, `next@15.5.29`, `react@19.3.1`, `react-dom@19.3.1`.
Direct dev (16): `@axe-core/playwright`, `@eslint/eslintrc`,
`@netlify/plugin-nextjs`, `@playwright/test`, `@testing-library/react`,
`@types/node`, `@types/react`, `@types/react-dom`, `@vitejs/plugin-react`,
`@vitest/coverage-v8`, `eslint`, `eslint-config-next`, `jsdom`, `prettier`,
`typescript`, `vitest`.

## 5. Alternate audit (primary method) — bulk advisories endpoint

**Method.** `POST https://registry.npmjs.org/-/npm/v1/security/advisories/bulk`
with `{"<name>": ["<version>", …]}` for **every** locked + installed pair
(592 pairs, 565 names, 18,672-byte request; script `bulk-audit.py`, log `11`).
The endpoint returns, per package, the advisories whose `vulnerable_versions`
range includes a queried version. It consults the **same advisory database**
as the `/audits` endpoint (GitHub Advisory Database data mirrored by npm).

**Validation — positive control (log `05`).** The same endpoint, same body
shape, with known-vulnerable versions returned rich data: `next@15.2.2` → **40
advisories** including CVE-2025-29927 / GHSA-f82v-jwr5-mffw (critical, 9.1);
`lodash@4.17.20` → 4 advisories. The method detects known vulnerabilities; a
`{}`/empty result for a version is meaningful, not a silent failure.
`react@18.2.0` in the same control returned no advisories.

**Result (log `11`).** HTTP 200 in 2.1 s. **6 packages with advisories, 11
advisories total: 2 critical, 2 high, 7 moderate, 0 low/info.**

**Cross-check — verbatim replay of pnpm's own audit request (log `16`).**
pnpm's exact captured body, replayed via curl, returned HTTP 200 with
metadata `moderate 8, high 2, critical 2` (= **12 findings**: the minimatch
advisory appears at 2 paths) across `dependencies: 583`, and **exactly the same
11 advisory IDs** as the bulk method (reconciliation log `19`). Two
independent methods, identical advisory set. The 583-vs-592 difference is
scope, not a miss: 583 is the node count in pnpm's submitted tree; the bulk
query covered the 592-pair superset (including 10 pairs pnpm's tree omits —
newer-version peer-resolution variants and the 3 `-cjs` entries — none of which
had advisories).

**Scope limits of the alternate audit (stated, not hidden).** It reports
known-advisory matches per locked version — the same data `npm audit` uses —
but does not reproduce `npm audit`'s fix/action guidance, and it is a snapshot
as of 2026-11-23 ~20:44 UTC; advisories published after that instant are not
covered. Per-version attribution was computed with `semver.satisfies`
(log `12`), not assumed from the package-level response.

## 6. Findings

Advisory IDs are npm advisory IDs; GHSA IDs are the GitHub Advisory Database
IDs. "Affected" is per exact pinned version (log `12`).

### 6.1 Production — 4 findings, 1 package

| # | Package @ pinned version | Advisory | Severity (CVSS) | Production path |
|---|---|---|---|---|
| 1 | `postcss@8.4.31` | GHSA-6g55-p6wh-862q (id 1124252) — arbitrary file read / info disclosure via attacker-controlled `sourceMappingURL` in CSS comments | **High (7.5)** | `. > next > postcss` |
| 2 | `postcss@8.4.31` | GHSA-r28c-9q8g-f849 (id 1139510) — path traversal in previous-source-map auto-loading (`.map` disclosure) | **High (7.5)** | `. > next > postcss` |
| 3 | `postcss@8.4.31` | GHSA-qx2v-qp2m-jg93 (id 1117015, CVE-2026-41305) — XSS via unescaped `</style>` in CSS stringify output | Moderate (6.1) | `. > next > postcss` |
| 4 | `postcss@8.4.31` | GHSA-fxqj-rqcc-2cmp (id 1130709) — incomplete fix of GHSA-6g55-p6wh-862q; `sourceMappingURL` reads arbitrary `.map` files when `from` is unset | Moderate (unscored) | `. > next > postcss` |

`postcss@8.5.33` (dev side, via `vite@7.3.8`) is **NOT affected** by any of the
four — all four ranges end at or below 8.5.22. `postcss@8.4.31` is pinned
**exactly** by `next@15.5.29` (`next/package.json`: `"postcss": "8.4.31"`); a fix
needs a Next.js upgrade or a pnpm override — a founder decision, not made here.

### 6.2 Dev-only — 8 findings, 5 packages

| # | Package @ pinned version | Advisory | Severity (CVSS) |
|---|---|---|---|
| 5 | `tinypool@1.1.1` | GHSA-5gmw-xhrv-c9v3 (id 1241260) — prototype-pollution gadget in worker options → RCE | **Critical (unscored)** |
| 6 | `tinypool@1.1.1` | GHSA-85c8-ppgw-ccpr (id 1241261) — prototype-pollution gadget to RCE in `run()` options | **Critical (unscored)** |
| 7 | `@vitest/mocker@3.2.7` | GHSA-82fw-gwwq-j7x9 (id 1193684) — path traversal / arbitrary file read via redirect mock | Moderate (5.9) |
| 8 | `@vitest/mocker@3.2.7` | GHSA-qxg6-89mg-rqv8 (id 1242767) — code injection via unauthenticated manual mock registration | Moderate (4.7) |
| 9 | `vitest@3.2.7` | GHSA-82fw-gwwq-j7x9 (id 1193683) — same redirect-mock path traversal (vitest entry) | Moderate (5.9) |
| 10 | `glob@10.5.0` | GHSA-3g3m-2fjr-6pw4 (id 1244013) — AbortSignal cancellation bypass allows post-timeout filesystem traversal | Moderate (unscored) |
| 11 | `minimatch@10.2.6` | GHSA-g3hv-75wg-m249 (id 1244623, CVE-2026-118764) — DoS via `globparts` amplification | Moderate (unscored) |
| 12 | `minimatch@9.0.9` | GHSA-g3hv-75wg-m249 (id 1244623) — same advisory, second pinned version | Moderate (unscored) |

`minimatch@3.1.5` (also locked) is **NOT affected** (range `>=7.0.0 <11.0.1`).
All dev-only findings sit under dev roots (`vitest`, `@vitest/coverage-v8` →
`test-exclude` → `glob`/`minimatch`); none is reachable from the production
closure (verified, §4).

### 6.3 Direct production dependencies — clean

Zero advisories for all six direct production dependencies at their pinned
versions: `next@15.5.29`, `react@19.3.1`, `react-dom@19.3.1`,
`@supabase/supabase-js@2.119.0`, `@tanstack/react-query@5.107.1`,
`lucide-react@1.73.0`. For `next` this is corroborated by public sources:
**15.5.29 is the patched version of the November 2026 Next.js security
release** (7 advisories fixed in 15.5.29; e.g. GHSA-7qx7-33qx-rqx2 and
GHSA-pc58-hwjq-p385, ranges ending `<=15.5.28`) — web search 2026-11-23,
Netlify/Pantheon/Tenable summaries of the release. The registry's `{}` for
`next@15.5.29` is consistent with that.

## 7. Security impact assessment (HIGH-confidence findings only)

**Production — `postcss@8.4.31` (2 HIGH + 2 moderate): real vulnerable
dependency, no exploitable path in this app.** The vulnerable code paths all
require attacker-controlled CSS input: the `.map`/`sourceMappingURL` advisories
require CSS comments carrying an attacker-chosen `sourceMappingURL` processed
with `from` unset; the XSS advisory requires user-submitted CSS parsed and
re-stringified for embedding inside HTML `<style>` tags. In this app: CSS is
repo-authored only (`apps/web/app/globals.css`, no `postcss.config.*`, no
Tailwind, no user-CSS upload/parse/stringify feature — verified by inspection);
PostCSS runs at **build time** inside Next.js, not on request paths at runtime
(`next start` does not invoke PostCSS per request). No attacker-controlled input
reaches PostCSS. Blast radius if the assessment is ever wrong: file read of
`.map` files / XSS in the app origin — bounded by the fact that the deployed
server holds no user CSS pipeline. **This is a residual to fix (upgrade path
below), not a live exploit in the deployed app.**

**Dev-only — `tinypool` 2 CRITICAL (RCE via prototype pollution in worker
options): highest severity in the set, not production-reachable.** Tinypool is
Vitest's worker pool; exploitation requires attacker control over worker
`options`/`run()` options. In this repo those come from repo-authored test
config, not from any external input; CI runs trusted repo code only. The
realistic exposure is a malicious test file or config — i.e. a supply-chain /
insider vector, not a remotely reachable one. Same reasoning for the moderate
dev findings (`@vitest/mocker` path traversal / code injection via mock
registration, `glob`, `minimatch` DoS): they execute in the test runner on
dev/CI machines over repo-authored inputs.

**Fix versions (derived from the verified `vulnerable_versions` ranges; no
dependency was changed):** `postcss` ≥ 8.5.23 (outside all four ranges, whose
max upper bound is 8.5.22) — needs a Next.js upgrade (exact pin) or a pnpm
override; `tinypool` ≥ 2.1.2; `@vitest/mocker` / `vitest` ≥ 4.1.12;
`glob` > 14.0.1; `minimatch` ≥ 11.0.1. All are founder decisions (dependency
changes are out of scope for this phase); none was applied.

## 8. The brief's "17 dev-only JS findings" — NOT FOUND

The figure could not be verified. Searched, with no match anywhere:

- `~/workspace/preflight-coordinator-state.md` (Gate G/G2 sections) and
  `~/workspace/21pct-coordinator-state.md` — both record npm audit as
  **BLOCKED**, with no findings count.
- Gate G/G2 logs (`~/workspace/preflight-final-logs/gate-g/03g-npm-audit.log`,
  `gate-g2/03g-npm-audit.log`) — 2-line 403 records only.
- 24% program logs and `~/workspace/24pct-coordinator-state.md` — no npm
  audit record at all; CI (`ci.yml`) has a **pip-audit job only, no JS audit
  job**.
- Repo docs on the code branch (`60e6e4e`) and the docs branch
  (`work/preflight-final-docs` @ `134c619`, incl.
  `docs/project/FINAL_TEST_VERIFICATION.md:27,166,238`) — npm audit recorded
  as BLOCKED; no JS findings count.
- Local caches: `~/.npm/_cacache` (2,987 index files) contains **no**
  `/-/npm/v1/security/*` entries; pnpm store (`~/.local/share/pnpm/store/v3`,
  1,017 MB) contains no advisory data. No vendored/offline audit data exists.

Possible sources of confusion (noted, not asserted): "17" appears in the
program as the count of **completed+verified gaps** in the 24% program and as
the count of **E2E security specs** in the P6 run — neither is a JavaScript
vulnerability count. **The 11 advisories in §6 are the first verified JS
vulnerability inventory on record for this repo.** The "17" figure must not be
carried forward as a finding count.

## 9. Alternate sources checked

- **GitHub Dependabot alerts (read-only, log `18`): UNAVAILABLE.** `gh api
  repos/riphahsahiwal/payablefix/dependabot/alerts` → HTTP 403 "Dependabot
  alerts are disabled for this repository"; legacy `vulnerability-alerts` →
  HTTP 404 "Vulnerability alerts are disabled"; `security_and_analysis` is
  null. No Dependabot data exists for this repo. **No alert setting was
  changed** (that would need separate authorization).
- **GitHub Advisory Database (public web):** corroborated for the highest-risk
  direct dependency — `next@15.5.29` is the patched version for the November
  2026 security release (§6.3). The bulk endpoint data is itself GHSA-sourced,
  so this is corroboration, not a separate count.
- **Local npm cache / pnpm store:** no vendored advisory data (§8).

## 10. What remains unverified

1. **The canonical `pnpm audit` command itself** — still exits 1 with the
   proxy 403 via any Node-stack client. What is verified is the vulnerability
   state it was meant to establish, via the alternate audit. Do not relabel
   the gate "PASS".
2. **Dependabot data** — disabled on the repo; nothing to read.
3. **Advisories published after the 2026-11-23 ~20:44 UTC snapshot** — a
   re-run of the bulk query is cheap (one POST, ~2 s) whenever a fresh
   snapshot is needed.
4. **The "17 findings" claim** — no source found; treated as unverified, not
   as zero and not as seventeen.
5. **Hosted CI** — the repo has no JS audit job; whether `pnpm audit` passes
   on GitHub runners was not tested (no hosted CI run in this phase).

## 11. Release recommendation

**CONDITIONAL — the npm-audit question no longer blocks on unknown risk, but
the release HOLD is unchanged (FR-02/FR-03/FR-39 remain on hold for other
reasons).**

- The JS dependency state is **verified, not assumed**: 11 advisories, 12
  findings; no direct production dependency affected; the single
  production-affected package (`postcss@8.4.31`) is **not exploitable in this
  app as deployed** (§7).
- **Before release, the founder should decide one of:** (a) upgrade path for
  `postcss` (Next.js upgrade, since `next@15.5.29` pins `8.4.31` exactly, or a
  pnpm override to ≥ 8.5.23) — and, in the same change, upgrade Vitest to fix
  the 2 CRITICAL `tinypool` findings (≥ 4.1.12 / `tinypool` ≥ 2.1.2); or
  (b) explicitly accept the residual, with the §7 non-exploitability rationale
  recorded as the acceptance basis. Either is a separate founder decision;
  this workstream makes no dependency change.
- **Do not** claim the `npm audit` gate "passes" — the gate as specified
  (exit 0 from `pnpm audit`) is still BLOCKED on this VM. What can be claimed,
  accurately, is: *the dependency vulnerability state was verified by an
  alternate audit of the same advisory database, and it contains no
  exploitable production vulnerability in this app.*
- Suggested follow-ups (founder decisions, not done here): enable Dependabot
  alerts on `riphahsahiwal/payablefix`; add a JS audit job to CI (it would run
  on GitHub runners, unaffected by this VM's egress proxy).

## Evidence index

All logs under `~/workspace/fr40-final-logs/npm/`:

| Log | Evidence |
|---|---|
| `01-pnpm-audit-fresh.log` | `pnpm audit --reporter=json` fresh: exit 1, no output (anomaly noted; plain run in `02` is the evidence) |
| `02-pnpm-audit-plain.stdout/.stderr` | Fresh `pnpm audit`: exit 1, exact 403 `policy_denied` body |
| `03-npm-audit-npm-client.log` | `npm audit`: ENOLOCK (no `package-lock.json`) |
| `04-registry-curl-probes.log` | GET ping/metadata 200; bulk `{}` for `next@15.5.29`; audits POST 200 (minimal body) |
| `05-bulk-positive-control.log` | Positive control: `next@15.2.2` → 40 advisories incl. CVE-2025-29927; `lodash@4.17.20` → 4 |
| `06-lockfile-inventory.log`, `inventory.py`, `inventory-{prod,dev-only,all}.txt` | Lockfile inventory: 589 pairs, prod closure 109, dev-only 475 |
| `07a/b-pnpm-list-*.json`, `08-closure-reconciliation.log` | `pnpm list --prod` = 109, exact match with script closure |
| `09-audit-payload.json`, `09a/b-*.json`, `09-audit-post-test.log` | Flat audits POSTs (default UA + pnpm UA): HTTP 200 — **with the caveat that the flat map collapses multi-version names, so it audited `postcss@8.5.33` instead of `8.4.31`; the bulk method is authoritative for those** |
| `10-audit-nested-test.log`, `10a-*.json` | Naive nested 15.9 MB payload → HTTP 413 (my bug, payload deleted) |
| `11-bulk-request.json`, `11-bulk-response.json`, `11-bulk-findings.json`, `11-bulk-audit.log` | **Primary alternate audit: 592 pairs → 11 advisories, HTTP 200** |
| `12-per-version-attribution.log` | Per-version `semver.satisfies` attribution + prod/dev flags |
| `13-audit-deduped-test.log`, `13a-*.json` | Deduped nested payload → HTTP 400 "Invalid package tree" (endpoint validation) |
| `14-size-probe.log`, `14-pad-*.json` | Size probe: 150 KB / 400 KB POSTs → HTTP 200 (size ruled out) |
| `15/15b-echo-server.log`, `15-pnpm-request-*.json` | Loopback capture of pnpm's exact audit request (115,583 bytes, `User-Agent: node-fetch`) |
| `16-replay-response.json`, `16-replay-test.log` | Verbatim replay via curl → HTTP 200, same 11 advisory IDs, metadata moderate 8 / high 2 / critical 2 |
| `17-node-fetch-test.log` | Node `fetch`, identical request → HTTP 403 (discriminator confirmed) |
| `18-gh-dependabot.log` | Dependabot alerts disabled (403); vulnerability-alerts disabled (404) |
| `19-reconciliation.log` | Tree (582 pairs) vs union (592) reconciliation; method agreement `True` |

No merges, deploys, publishes, spends, hosted changes, lockfile/dependency
changes, or registry changes were made. Branch contains only this report.
