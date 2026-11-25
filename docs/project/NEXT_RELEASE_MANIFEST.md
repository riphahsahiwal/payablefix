# NEXT RELEASE — EXECUTION MANIFEST (single batched authorization requested)

**Candidate:** `work/final-combined-candidate` @ `b15e35e831165582a6412f621a999daf482e7b45`
**Parent:** main `32879874f2ae685f4e68f5382e14619ebc364061` (Phase 1 docs + FR-34 closure + commercial docs + validation kit).
**Production now:** main `f6487d4` / Netlify `6b05992bc7823e62efdb66db` / Render `dep-dc2pc0jrjlhs73ddj880` / Supabase ledger 9. Nothing here is deployed.

## Changes (115 files, +8290/−1767 vs `3287987`)

| Stream | Branch | Contents |
|---|---|---|
| Dependencies | `work/deps-postcss-minimatch` @ `c67942d` | Vitest 3.2.7 → 4.1.12, coverage-v8 → 4.1.12 (removes glob/tinypool/minimatch-9 outright); postcss 8.5.33, minimatch 11.0.9 (overrides kept) |
| Session + auth | `work/final-p4a-session` @ `1a3a9ee` | SSR HttpOnly cookies + BFF proxy + CSRF double-submit; `revoked_tokens` + logout kill switch; password reset + TOTP MFA (AAL2 for approvers/admins); nonce CSP Report-Only; admin limits bind admin as approvers |
| Financial + product | `work/final-p5-financial` @ `609845e` | PKR-only operation; credit-note workflow (two-step approver→admin); disputed/voided states; vendor-consistency matching; repaired-PO signal |
| Operations | `work/final-p4b-ops` @ `134afc8` | Monitoring allowlist narrowed to the deployed filename; coverage floors API 90.0 / web 79.0 (Stage 2); S-01 password literal moved to untracked config; fresh-cluster init docs; 2FA checklist; notification settings |

**Migrations to apply hosted (3, NEW — via SQL Editor, exact-script verification, pre/post checks):**
`20261125120000_p5_financial_policy.sql`, `20261125120000_session_revocation.sql`, `20261125120001_membership_limit_admin.sql`.
**Never reapply** `20261123120000`, `20261123120001`, `20261123120002` (ledger already 9).

## Mandatory test results (all on the exact candidate SHA, fresh)

- Lint: ruff + format + mypy + eslint + tsc — clean.
- API pytest: **565 passed, 2 skipped, 0 failed** (16m25s).
- Web vitest: **150 passed, 0 failed** (24 files). **WARN — coverage 68.4% vs proposed 79.0 floor** (new session/financial UI dilutes it; gate is Stage 2 warning, not enforced). API coverage on the combined tree unmeasured.
- E2E Playwright: **63 passed, 0 failed** (12.8m).
- Eval: 200 cases, all field F1 1.0, overbilling recall 1.0, false auto-approval 0.0, all gates PASS.
- Docker: image built + config-verified (Dockerfile byte-identical to the build-verified version).
- Local backup drill: **PASSED** (restore 4s, row counts match, 14 documents hash-verified, audit chain intact 143 rows, RLS all PASS).
- OSV full graph: **0 findings** (342 npm + 123 Python). pnpm audit: no known vulnerabilities. npm audit: N/A (pnpm project — no PASS claimed).
- Secret scan over the merged docs + carried kit: clean.

## Recovery status

- **First hosted backup taken 2026-11-25** and artifact-verified (schema + 714 rows + 3 Storage objects + 2 Auth identities; audit chain 81/81). Stored under `~/workspace/payablefix-backup-recovery/backup-20261125/` (700/600).
- **Hosted restore drill: NOT RUN.** No $0 isolated target exists (project creation 403 ×2; free limit is 2 projects across all orgs — founder holds CaseThread + ap-invoice-pilot). RTO unmeasured. FR-01 stays open.
- Live production verified untouched by this program (counts 24/15/9/6/81, INV-2026-207 open, ledger 9, ACTIVE_HEALTHY).

## Expected spending

- **$0 money.** Render redeploy $0 (free tier). No subscription, no purchase.
- **Netlify: ≤15 credits** for one manual locked-build publish (same as the pilot release; Auto Publishing stays Locked). Credits were 177.5/300 at the release — re-check immediately before publishing.
- **NOT included:** Supabase Pro ($25/mo) — separate decision, still owed. PITR ($100/mo extra) — not recommended, not included.

## What this authorization covers (and only this)

1. Merge `b15e35e` to main (non-fast-forward, `[skip netlify]`).
2. Apply the 3 migrations hosted via SQL Editor (one verified transaction per the FR-39 channel; pre/post checks; never reapply 00/01/02).
3. Render manual redeploy of the merged SHA; verify `/health` + schema version.
4. Netlify manual locked-build of the merged SHA; verify build + functions; publish (≤15 credits); Auto Publishing stays Locked.
5. Hosted smoke re-run (read-only + authorized synthetic accounts); verify counts, ledger 12, and the new session/financial behavior.
6. If any step fails: STOP, preserve rollback targets (Netlify `6b05992bc7823e62efdb66db` @ `f6487d4`; Render `dep-dc2pc0jrjlhs73ddj880` @ `f6487d4`), report.

## NOT authorized by this manifest

No paid subscription. No PITR. No Netlify auto-publishing. No real financial actions (hold stays ACTIVE). No real customer data. No hosted OCR. No live ERP. No new Admin memberships. No CSP enforcement (Report-Only only). No coverage-floor blocking (Stage 3 needs a separate decision).

## Known caveats (stated, not hidden)

- Web coverage 68.4% vs the 79.0 proposed floor (WARN) — the floor move was measured on the pre-combined tree; it is not yet stable on this candidate.
- API coverage on the combined tree was not measured in this battery.
- Hosted session-expiry interactive check still needs a founder session (FR-19).
- FR-35 bogus-login probe ran + passed live; founder acknowledgment still owed.
- B-05 monitoring verdict owed 2026-11-29 (4/11 slots covered, 36.4%).
- Automatic Netlify build delivery still unresolved — manual locked-build fallback remains the proven path; observe delivery on this release's push.
- The vulnerability exception retires only once this release is verified **and deployed** — not on merge alone.
