# OSV follow-up — postcss / tslib / minimatch (coordinator addendum to T5)

Date: 2026-11-24 ~16:35 PKT. Queries run by the coordinator directly against
https://api.osv.dev/v1/querybatch (raw response saved as `osv-followup.json`;
full advisory records saved as `osv-GHSA-*.json`). This closes T5 honest
limits L2 and L3. It CORRECTS one prior claim; it does not change the frozen
candidate and does not upgrade any dependency.

## Results

| Package@version | OSV result |
|---|---|
| postcss@8.4.31 | **4 findings** (all GHSA, npm) — see table below |
| tslib@2.8.1 | NO FINDINGS (clean) |
| minimatch@10.2.6 | GHSA-g3hv-75wg-m249 (same advisory as minimatch@9.0.9; dev-only chain, identical to the 9.0.9 instance) |

### postcss@8.4.31 findings (production closure — transitive dep of next@15.5.29)

| Advisory | Summary | Severity | Fixed in |
|---|---|---|---|
| GHSA-6g55-p6wh-862q | Arbitrary file read / information disclosure via attacker-controlled `sourceMappingURL` in CSS comments | CVSS 3.1, C:H | 8.5.12 |
| GHSA-r28c-9q8g-f849 | Path traversal in previous source-map auto-loading (`sourceMappingURL`) → arbitrary `.map` file disclosure | CVSS 3.1, C:H | 8.5.18 |
| GHSA-qx2v-qp2m-jg93 | XSS via unescaped `</style>` in CSS stringify output | CVSS 3.1, S:C, C:L/I:L | 8.5.10 |
| GHSA-fxqj-rqcc-2cmp | Incomplete fix of GHSA-6g55 — attacker-controlled `sourceMappingURL` reads arbitrary `.map` files when `from` is unset | CVSS 4.0, VC:L | 8.5.23 |

All four ranges are `introduced: 0, fixed: <version above>`; 8.4.31 is inside
every affected range. (A second lockfile instance, postcss@8.5.33, is above
all four fixed versions and is NOT affected.)

## Correction to the prior claim

The battery/T5 statement "production runtime deps clean" was verified ONLY
for the versions actually queried (next 15.5.29, react 19.3.1, supabase-js
2.119.0). postcss@8.4.31 was never queried by the battery script (dedup by
package name skipped 27 version-instances). It is affected. The claim is
corrected here, not hidden: **the frozen candidate's production closure
contains one affected package, postcss@8.4.31, with 4 advisories.**

## Exploitability in THIS deployment (evidence, not assumption)

Checked against the frozen candidate tree `949a5ba` / `72223e07…`:
- No `postcss`, `tailwind`, or `autoprefixer` entry in `apps/web/package.json`;
  no `postcss.config.*`, no tailwind config, no `postcss` reference anywhere
  in `apps/web/src`, `next.config.ts`, or app source (`git grep` clean).
- postcss@8.4.31 enters only as a dependency of `next@15.5.29` itself
  (lockfile snapshot: next's deps list `postcss: 8.4.31`). Next.js uses
  PostCSS internally at BUILD time for its CSS handling (`next build`).
- The app never parses user-supplied CSS: it handles invoices (PDFs), not
  stylesheets. No runtime code path invokes PostCSS.
- T5's `.next/` trace check found only `next` + `styled-jsx` in the 16
  server-trace `*.nft.json` files — PostCSS is not in the runtime server
  bundle traces; it runs in the build compiler.

Consequence per advisory:
- GHSA-6g55 / GHSA-r28c / GHSA-fxqj (sourceMappingURL file read): require
  attacker-controlled CSS passed to `postcss.process()`. At build time the
  only CSS inputs are repo-owned stylesheets; at runtime PostCSS does not
  run. Not exploitable in the deployed app. Exploitation would require a
  malicious CSS file committed to the repo (supply-chain), not a runtime
  request.
- GHSA-qx2v (XSS via `</style>`): requires user-submitted CSS parsed and
  re-stringified into `<style>` tags. The app never does this. Not
  applicable.

Residual exposure is therefore confined to the BUILD environment (Netlify
build + local builds), with repo-owned CSS only. That is a real but narrow
exposure: it is not a runtime vulnerability in the shipped app, and it does
not touch financial data, auth, or the audit chain.

## Updated residual-risk statement (for founder acceptance, replaces T5 §6)

The founder is asked to accept, for THIS release only:
1. postcss@8.4.31 in the production closure carries 4 known advisories
   (GHSA-6g55, GHSA-r28c, GHSA-qx2v, GHSA-fxqj; fixed in 8.5.10–8.5.23),
   with build-time-only, repo-owned-CSS exposure as analysed above and no
   known runtime exploit path in this application.
2. minimatch@10.2.6 carries GHSA-g3hv (same advisory as the 9.0.9 instance),
   dev-only by the identical chain.
3. tslib@2.8.1 is clean (OSV-verified).
4. npm audit remains BLOCKED (egress proxy 403) — never a PASS.
5. NO dependency upgrade into the frozen candidate: fixing postcss means
   overriding next@15.5.29's transitive dependency (or upgrading Next.js),
   which changes the candidate and needs its own test run. Post-release
   follow-up: upgrade path (postcss ≥ 8.5.23 via next upgrade or npm
   override) + vitest/tinypool/glob/minimatch major bumps, with a full
   battery on the new tree.

## Files
- `osv-followup.json` — raw querybatch response (3 queries).
- `osv-GHSA-6g55-p6wh-862q.json`, `osv-GHSA-fxqj-rqcc-2cmp.json`,
  `osv-GHSA-qx2v-qp2m-jg93.json`, `osv-GHSA-r28c-9q8g-f849.json` — full
  advisory records.
- T5 assessment: `DEPENDENCY_RISK_ASSESSMENT.md` (its §6 statement is
  superseded by the statement above; T4 must fold BOTH files into the docs
  branch at `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` + this addendum).
