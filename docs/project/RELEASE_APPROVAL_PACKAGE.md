# PayableFix — Release Approval Package

**Prepared:** 2026-11-19. **Status: PREPARATION ONLY.**
Nothing in this package is merged, deployed, or changed on any
hosted system. Every step below requires a separate founder
decision (see §12). The demo stays synthetic-only, two pilot
users, mock ERP, and the hosted financial-action hold stays in
force until §12.1 is approved **and** the §7 smoke checks pass.

**Base:** `main` @ `f2ced52` (unchanged). **Spend: $0.**

## 1. The release candidate

Branch **`release/rc-1`** @
`77c2cd2ddf19fe347ab5f4db03a2890a107613a2` (pushed 2026-11-19,
verified via `git ls-remote`). It preserves the exact passing
local integration candidate — no new code, no rebase:

| Layer | Commit | Source |
|---|---|---|
| Base | `76254bf` | PR #4 — F1 fail-closed guards + F3 robust sign-out |
| Merge | `2751568` | PR #16 @ `36dbe0d` — `_ROOT`/role fix + startup guard |
| Merge | `f8102d1` | Reliability @ `c96ffac` — rematch guard, posting re-check, CSV cap, MCP audit lock, extraction timeout, 11 ERP contract tests |
| Fix | `77c2cd2` | `SUPPORTED_CURRENCY` unified — `erp_posting` imports it from `services.exceptions` (identity verified) |

**No Netlify build was triggered.** No PR was created for
`release/rc-1`, so no PR-triggered deploy preview can exist;
production builds trigger only on pushes to `main`. The push
also triggered no CI run and no GitHub deployment (only one
deployment has ever existed for this repo — Render, 2026-11-15).

**Combined verification on this exact commit (local):**
API **311 passed / 2 skipped / 0 failed** (671.11s);
web **120 / 120** (50.2s); E2E **39 passed / 0 failed**
(10.0m), run as the restricted `ap_invoice_app` role with
PR #4's a11y retry fix. Re-verified in this pass: guard
tests 20/20, F3 auth tests 8/8, INV-2026-207 local
reproduction 1/1 (see §4).

## 2. PR dependency order (all 14 PRs preserved; never a batch)

Heads verified against origin 2026-11-19. Merge **one at a
time, in this order, verifying after each** — never as a batch.

| Order | PR | Branch @ HEAD | Contents |
|---|---|---|---|
| 1 | #4 | `security/f1-f3-fixes` @ `76254bf` | F1 guards + F3 sign-out (the release; see §4) |
| 2 | #16 | `fix/config-root-env-path` @ `36dbe0d` | `_ROOT` fix, startup guard, role tests, readiness check |
| 3 | #15 | `fix/matching-reliability` @ `c96ffac` | Reliability fixes + ERP contract tests |
| 4 | #5 | `security/f2-headers` @ `ea0015b` | Security headers + Secure cookie |
| 5 | #12 | `fix/exception-total-flash` @ `33cb7c6` | B1 total-flash fix |
| 6 | #13 | `fix/ci-coverage` @ `8b9af84` | Coverage baseline, pip-audit, E2E smoke job |
| 7 | #8 | `ocr/eval-improvements` @ `cfa51e2` | OCR recall 0.5833 → 1.0 (local); hosted OCR stays disabled |
| 8 | #6 | `docs/overhaul` @ `c17cd02` | Docs + ADRs 0001–0004 |
| 9 | #7 | `docs/commercial-readiness` @ `8f24d02` | Commercial kit (no price set) |
| 10 | #9 | `docs/backup-readiness` @ `7ca4e15` | Recovery spec + 20 checks + 16 gaps (docs only) |
| 11 | #10 | `docs/ops-review` @ `ef5502e` | Operations/monitoring review |
| 12 | #11 | `docs/erp-design` @ `00320e3` | ERP design + contract test plan |
| 13 | #14 | `docs/master-completion-report` @ `a9bcd9f` | This report set (updated by this package) |
| — | #3 | `docs/project-assessment` @ `1330f56` | Phase A assessment — **keep open and separate, do not merge** |

**Zero migrations in the whole release set.** No PR adds,
alters, or drops a database object — the F1/F3/config/
reliability fixes are code-only. Nothing to migrate on deploy.

## 3. Compatibility checks (merge probes, 2026-11-19)

Each overlapping branch was test-merged into a scratch
worktree off `release/rc-1` (probes discarded afterwards).
Textual conflicts found; **no semantic conflicts found**.

| Branch | Result | Detail |
|---|---|---|
| #8 OCR | **Textual conflict** in `extraction/ocr.py` (2 hunks) | Both sides insert near line 47–56 (timeout constant vs `_ORPHAN_TAX` regex) and both touch the tesseract call (timeout wrapper vs `rotate_180` argument). Resolution is mechanical: keep both — the rotated call inside the timeout wrapper. Semantically independent (timeout bounds a hung run; rotation changes the input). After merging, re-run the eval trio — the timeout must not change extraction results. |
| #12 B1 | **Clean merge** | Earlier expectation of a conflict in `exception-detail.test.tsx` was wrong — git auto-merged. PR #4 changed a `waitFor` timeout; B1 added a test and changed the page. Different tests, different code. |
| #13 CI | **Textual conflict** in `e2e/global.setup.ts` (1 hunk); `helpers.ts` clean | PR #16 adds the readiness check after an unconditional `db-start.sh`; CI guards `db-start.sh` behind `CI_E2E !== '1'`. Resolution: keep the guard around `db-start.sh` **and** keep the readiness check — the check is itself CI-aware (it reduces to a superuser + DB-existence check when `CI` is set). Semantically complementary, not conflicting. |
| #5 F2 | **No file overlap** | F2 touches `next.config.ts`, `lib/api.ts`, `lib/supabase.ts`; the candidate touches none of them. It composes with F3: F2's Secure-aware cookie removal is what F3's logout calls, so the two strengthen each other over HTTPS. |
| Docs (#3, #6, #7, #9, #10, #11, #14) | **No file overlap** | Docs-only; merge anytime after the code PRs. |

**Backend/frontend compatibility:** the first wave (PRs #4,
#16, #15) ships API and web from the same candidate, so no
version skew. Later PRs are backward-compatible: F2 headers
are additive, B1 is a display fix, CI changes are test/CI
only, and the OCR merge changes no hosted behaviour (hosted
OCR is disabled — §8). No API contract changes anywhere.

## 4. Security review (re-verified on the candidate, 2026-11-19)

### PR #4 — financial authorization (`decide_exception`)

Guard order, all under `if decision == "approve"` only:

1. Total `None` → 403 `INVOICE_TOTAL_MISSING`
2. Total non-finite (NaN/Inf) → 403 `INVOICE_TOTAL_INVALID`
   (checked *before* any comparison — without it, an infinite
   total would approve for admin and a NaN total 500s)
3. Total ≤ 0 → 403 `INVOICE_TOTAL_INVALID` (zero/negative
   fail closed **for every role including admin**; credit
   notes need a separately specified workflow, not authorized)
4. Approver with NULL or non-finite limit → 403
   `APPROVAL_LIMIT_NOT_CONFIGURED` (NULL is not silently
   unlimited for approvers; admin is exempt from the *limit*
   only)
5. Currency `None` or ≠ `PKR` → 403 `CURRENCY_NOT_SUPPORTED`
   (**every role including admin**; no conversion anywhere)
6. Approver total > limit → 403 `APPROVAL_LIMIT_EXCEEDED`
   (strict `>`; at-limit approves)

**REJECT stays usable** for an authorized decider (role +
SoD still apply) — rejection authorizes no payment, so it is
the escalation path for over-limit, missing-total,
foreign-currency and zero/negative cases. **SoD:** the
uploader and the last field editor cannot decide; the
posting-time re-check (reliability branch) re-enforces
poster SoD, approval existence, decider membership, and the
same F1 guards against current totals/limits/currency.

**Tests on the candidate: 20/20 guard tests pass.**
Discrimination is proven, not assumed: the pre-fix RED run
returned 200 approvals for the NULL-limit, NULL-total and
USD cases (and 500s for the non-finite cases).

### PR #4 — logout (F3)

`logout()` clears `ap_token` + UI state synchronously, then
`signOut()` (global scope); on error falls back to
`signOut({scope: "local"})`; if that errors, removes the
Supabase session cookie directly; a thrown `signOut` goes
through the same chain. **Honest boundary:** issued access
JWTs stay valid until expiry (Supabase default 1h, stub 8h)
even after a successful sign-out — the API verifies
statelessly and there is no revocation list. E2E verifies the
user-visible outcome (redirect to /login, stays there on
reload); the failed-network path is verified at unit level
with mocked supabase-js. **Tests on the candidate: 8/8 auth
tests pass.**

### INV-2026-207 — no live probe (founder decision)

The founder **declined** the live approval attempt: a
defective guard could change financial state. What was done
instead:

- **Safe local reproduction (scratch test, deleted after
  running):** the exact hosted figures — USD 342,694.42
  against the seeded approver's PKR 500,000 limit — approving
  locally returns **403 `CURRENCY_NOT_SUPPORTED` for the
  approver AND for admin**, the exception stays open, and
  admin rejection returns 200. **1 passed.**
- **Read-only hosted inspection (2026-11-19, SELECT-only):**
  INV-2026-207 is still **open and undecided** (USD
  342,694.42, `CURRENCY_MISMATCH`, open since 2026-11-15).
  Denominators are **identical** to the 2026-11-18 check:
  24 invoices, 9 open / 15 total exceptions, 6 approvals,
  2 memberships, 81 audit events. All 6 approvals still have
  matching `exception_decided` audit events; no new approvals.
  Approver limit still 500,000.0000; clerk limit NULL; zero
  NULL-limit approvers. **Nothing on hosted has changed.**

### PR #16 — database configuration safety

- `_ROOT` is now `parents[4]` (repo root), with the incident
  documented in a code comment and pinned by
  `test_config_root_is_the_repository_root`.
- The startup guard refuses to start only when **all three**
  hold: the built-in superuser DSN is in effect **and** no
  `DATABASE_URL` env var is set **and** no repo-root `.env`
  exists. An explicitly configured superuser DSN is allowed
  (deliberate, not silent). Demonstrated live: no `.env` +
  no env var → `ValidationError`, server refuses to start.
- **Hosted needs no environment change.** The Render service
  `payablefix` carries 11 environment variables **including
  `DATABASE_URL`** (keys verified via the Render API
  2026-11-19; values never read or printed). Environment
  variables take precedence over env-file and defaults in
  pydantic-settings, so the guard **cannot fire** on hosted,
  and the hosted server keeps using the Render-supplied
  DATABASE_URL (pooler, `ap_invoice_app` role, per the env
  rebuild checklist). Hosted `/health` confirms the live
  service is unchanged: `{"status":"ok","db":"up",
  "schema_version":"v1+v2-applied","llm_provider":"none",
  "erp_adapter":"mock"}`.

## 5. CI evidence

| Check | Result |
|---|---|
| PR #4 CI (run 44356068923, on `76254bf`) | GREEN |
| PR #16 CI (run 44393218661, on `36dbe0d`) | GREEN — API 259 passed / 4 skipped, ruff clean |
| Reliability CI (run 44365168054, on `c96ffac`) | GREEN |
| CI smoke job (run 44390399428, on `8b9af84`) | GREEN — approve/reject 4/4, login 5/5 |
| Local smoke re-run (2026-11-19) | 4/4 + 5/5 (one contention flake, re-run passed) |
| Candidate combined (local, `77c2cd2`) | API 311/2/0, web 120/120, E2E 39/39 (as the app role) |
| Coverage | API 89%, web 80.7% statements (no gate set — policy decision) |
| pip-audit (local, 2026-11-18) | No known vulnerabilities |

**Verification environment note:** the local DB cluster was
down at the start of this pass (5th VM replacement; binaries
and the `postgres` user survived this time) and was recovered
13:58 PKT (postmaster PID 13080, project `.pgdata` owns
5432, migrations current). All test evidence in this package
was collected **after** recovery, with the readiness check
reporting both DBs READY as `ap_invoice_app`.

## 6. Production deployment sequence

Per merge, in the §2 order. **Render (API) first, then
Netlify (web)** — the release-sequence doc is explicit and
the checklist's Netlify-first reading is a known wording gap
(G-1 in the ops review), not a second sequence.

1. Founder approves the PR #4 release naming **`76254bf`**
   (§12.1). Merge with a **merge commit, not squash**; the
   merge message does **NOT** carry `[skip netlify]`.
2. **Render manual redeploy** (Auto-Deploy Off). Verify the
   deploy commit matches the merge and `/health` reports
   `status: ok`, `db: up`, `schema_version: v1+v2-applied`,
   `llm_provider: none`, `erp_adapter: mock`.
3. **Netlify auto-publishes on merge.** Verify the Published
   deploy and the Next.js runtime/functions, then `/login`
   returns 200.
4. Run the §7 smoke checks. **Lift the hosted
   financial-action hold only after they pass.**
5. Repeat steps 1–4 for PR #16, then #15, then #5 + #12,
   then #13, then the docs PRs — one at a time, verifying
   after each. The later merges carry no migrations and no
   API contract changes, so each redeploy is a code-only
   swap; still verify §7 after each.

## 7. Production smoke tests (after each deploy)

All read-only except the dialog check, which is closed
**without submitting** — no approval, rejection, upload, or
mock ERP posting is performed to test a release.

- `/health` fields exactly as §6.2.
- Netlify site 200; `/login` 200.
- Approver login: limit shows PKR 500,000.00; 24 invoices,
  9 open exceptions.
- Clerk login: protected routes work; no decision controls.
- Approval dialog on INV-2026-204 shows total PKR 11,800.00
  + limit; closed with Back, **nothing submitted**.
- SoD check on E2E-1002: the uploader cannot decide their
  own upload.
- CORS: production origin only.
- Auth probe: bogus login returns 403 FORBIDDEN (password
  login disabled on hosted).

## 8. Rollback

- **Render:** dashboard redeploy of `dep-dbtscvh42hec73ascn9g`
  @ `5a32504` (the current live deploy).
- **Netlify:** dashboard redeploy of `6afc2e548dc8d7f505a6e0b1`
  @ `658e8b7` (the current published deploy).
- Procedure per `docs/operations/RELEASE_CHECKLIST.md` §5/§8.
  A rollback publish costs another 15 Netlify credits (§9).

## 9. Netlify credit impact

- **15 credits per production publish.** Balance was
  223.6/300 at the last verified check (2026-11-18 12:38
  PKT, period Nov 15 – Dec 14) → ~208.6 after the first
  publish. **Re-check the balance before merging** — the
  figure is a day old.
- A rollback publish costs another 15. Deploy previews are
  not publishes; the previews already built for the draft
  PRs are sunk cost. `[skip netlify]` does **not** suppress
  previews for pushes containing application code — it only
  belongs on docs-only commits.

## 10. What is NOT in this release

- **Hosted OCR: stays disabled.** Local benchmark evidence
  is preserved (RapidOCR recall 1.0, 294.5s / 1277 MB;
  Tesseract faster/lighter but with a vendor misread and a
  spurious TAX_MISMATCH). A 512 MB Render free tier cannot
  run either engine in-process. Enabling hosted OCR needs a
  separate deployment decision.
- **Hosted backup/restore: NOT executed.** Still deferred
  while the demo is synthetic-only (§11).
- **Monitoring: unchanged.** The schedule stays `17 */6 * * *`
  UTC; GitHub's scheduler is best-effort — 2 of the last 4
  scheduled slots missed, the latest (00:17 UTC) fired 8
  minutes late and passed (run `44428830096`). **Manual
  dispatch is the documented fallback**; do not claim a
  guaranteed six-hour interval. The remedy choice (re-save
  the workflow vs toggle off/on) is still the founder's and
  is not blocking this release.
- **No batch merge.** §2 is sequential by design.
- **No customer access changes, no payments, no new users.**

## 11. Recovery gate for real customer onboarding (documented, not executed)

Before any real customer onboarding is proposed, all of
these must be true — this is the complete authorized gate,
not a partial list:

1. Founder authorizes the **first hosted backup** (and sets
   RPO/RTO targets — **set by the founder 2026-11-19
   (provisional planning targets, not operational
   guarantees): RPO 24 hours, RTO 48 hours.**
2. A **scratch Supabase target** exists — currently BLOCKED:
   the org holds CaseThread + the pilot against the 2-project
   free allowance; no free slot.
3. Auth identities exported and restorable with stable IDs;
   storage objects copied; the backup set (dump + storage
   copy + Auth export + manifest, same window, no secrets)
   defined and held by a named custodian.
4. A **restore drill executed** on the scratch target and
   **all 20 verification checks** in
   `docs/recovery/RESTORE_VERIFICATION.md` passing
   (data, Auth, memberships/limits, RLS + app role, audit
   chain, storage, env, smoke test, INV-2026-207 still open).
5. RPO/RTO replaced by **measured** times from the drill.
6. The permission ladder in `COMPLETION_SCORECARD.md`
   ("Readiness is not permission") fully met.

Current state, stated plainly: **HOSTED BACKUP: NOT
IMPLEMENTED. HOSTED RESTORE: NOT VERIFIED. REAL CUSTOMER
DATA GATE: BLOCKED.** Full detail:
`docs/recovery/RECOVERY_SPEC.md`, `RESTORE_VERIFICATION.md`,
`GAP_REGISTER.md` (16 gaps, G-01…G-16).

## 12. Required founder decisions (in order)

1. **Approve the PR #4 release** — merge and deploy naming
   the exact commit **`76254bf`** (not `1ef414b`, which is
   superseded). This is the only decision that starts a
   deployment.
2. **Approve the §2 merge order** for the remaining PRs (or
   adjust it). Each merge still needs its own go-ahead at
   the time — this package does not bundle them.
3. **INV-2026-207 stays open and undecided** — already
   decided; restated here so the release does not
   accidentally resolve it. The live probe is declined.
4. **First hosted backup + RPO/RTO targets** — targets are
   now set (RPO 24h, RTO 48h, provisional, 2026-11-19);
   the first hosted backup itself still needs separate
   authorization before any real-data conversation (§11).
5. **Monitoring remedy** — re-save the workflow via a small
   PR, or toggle off/on in the Actions tab. Not blocking
   the release; decide whenever ready.
6. **GitHub 2FA before 2026-12-08** — founder-side.
7. **Old failed Render service** (`ap-invoice-api`) — its
   fate is still yours to decide; untouched by this release.

## 13. Release outcome (executed 2026-11-19)

PR #4 was released under the founder's conditional
security-only approval (2026-11-19, naming `76254bf`).
All 7 preflight conditions passed before the merge; the
deployment ran backend-first (Render, then Netlify with
auto-publishing locked throughout).

- **Merged:** `e79a9527d303bd0536bc23a1dce50cf28d07a3be`
  (parents `f2ced52` + `76254bf`), 2026-11-19T14:52:03Z.
  PR #4 MERGED. (GitHub refused the first merge attempt
  because the PR was still a draft; it was marked
  ready-for-review — a status flip, no content change —
  and then merged.)
- **Backend:** Render deploy `dep-dbvgqaks728c73e54bb0`
  @ `e79a952`, live 2026-11-19T14:53:32Z (51.9s build);
  `/health` green (`ok`/`db up`/`v1+v2-applied`/`none`/
  `mock`). Deploy log clean; two benign 404 warnings for
  requests to `/` (the API has no root route — pre-existing).
- **Frontend:** Netlify deploy `6aff0d15`
  (`6aff0d1555d969c8b6281fa1`) @ `e79a952`, published
  2026-11-19 ~19:54 PKT; `/login` 200. Auto-publishing
  **stays locked** for the next release.
- **Smoke (read-only, approver login):** limit
  PKR 500,000.00; 24 invoices / 9 open exceptions;
  INV-2026-207 still open/undecided; approval dialog on
  INV-2026-204 closed with Back without submitting; no
  financial action anywhere. DB counts verified identical
  before/after (24/15/9/6/2/81).
- **Credits:** exactly 15 (76.7 → 91.7 consumed,
  223.3 → 208.3 remaining of 300). No payment method on
  file; no other charges. **$0 spent.**
- **Hold:** still in force — NOT lifted.
- **Not verified in this release:** clerk-side login and
  the SoD UI check on the clerk's own upload (needs the
  founder to type the clerk password himself); hosted
  session expiry (still unverified); no error-rate
  instrumentation exists for this app (verification rests
  on deploy status, `/health`, smoke checks and the
  6-hourly monitoring probe).
- **Rollback targets (unchanged, still available):**
  Render `dep-dbtscvh42hec73ascn9g` @ `5a32504`;
  Netlify `6afc2e54` @ `658e8b7`. No rollback was needed.
- **Recommended next release candidate:** PR #16
  (restricted-role configuration) — build a fresh
  integration candidate from the new `main` (`e79a952`)
  + PR #16 (`36dbe0d`) + reliability (`c96ffac`),
  verify, and wait for a separate release approval.
  Nothing further is merged without it.

---

**Sources:** `docs/project/MASTER_COMPLETION_REPORT.md`
(§14, §21–§23, §27), `COMPLETION_SCORECARD.md`,
`REMAINING_GATES.md`, `docs/security/release-sequence-2026-11-18.md`,
`docs/operations/RELEASE_CHECKLIST.md`,
`docs/recovery/{RECOVERY_SPEC,RESTORE_VERIFICATION,GAP_REGISTER}.md`,
`docs/security/hosted-risk-check-2026-11-18.md`.
