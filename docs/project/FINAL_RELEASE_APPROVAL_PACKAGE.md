**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. Package H has since been executed 2026-11-24 (G-B2 closed). Package R remains NO-GO.

---

# PayableFix — Final Release Approval Package ("Final 21%" program)

**Date:** 2026-11-23. **Status: AWAITING FOUNDER APPROVAL — nothing
here merges, deploys, publishes, or spends anything. Deployment
stays a plan only (see §25).**
**Base:** `main` @ `23d622d` (RC-3, production head, unchanged
throughout this program).
**Production (unchanged):** Netlify deploy
`6b01eda00da4112d6b93b5c8` @ `23d622d`; Render deploy
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (backend `804e36f`).
**Rollback targets are those two deploys — do not overwrite them
until the release is recorded complete (see §21–§22).**

Companions: `FINAL_MASTER_COMPLETION_REPORT.md`,
`FINAL_COMPLETION_SCORECARD.md` (79%),
`FINAL_REMAINING_GAPS.md` (89 gaps),
`docs/project/RELEASE_PROCEDURE_21PCT.md` (the executable
procedure — this package is the approval document; the procedure
is the steps),
`docs/project/RELEASE_TREE_EQUIVALENCE_REPORT.md`,
`FOUNDER_DECISION_REGISTER.md` (FR-02, FR-03, FR-34, FR-35),
`docs/project/PHASE8_CI_COVERAGE_REPORT.md` (§8 post-merge gate),
`docs/project/21PCT_P6_SECURITY.md`,
`docs/project/21PCT_P10_GAPS_REPORT.md`,
`docs/recovery/HOSTED_RECOVERY_PROPOSAL.md`.

This package supersedes the 24% program's
`FINAL_RELEASE_APPROVAL_PACKAGE.md` (which named `d17a9c7` /
`9b80d9f` / `53c7d3b`) and the Phase 5 procedure's tree references
(which were written against `c18a1ff6…`).

> **Wave 4 update (Preflight, 2026-11-23): THIS package supersedes
> the Final 21% approval package (which named `ae0e757` / `9b80d9f`).
> The release tree is now the canonical tree
> `work/preflight-gate-g` @ `60e6e4e` (tree `d5db9edd…`) — Gate G
> battery + Gate G2 confirmation on the exact tree, rollback PROVEN
> (Gate D delta). The docs candidate is now this branch,
> `work/preflight-final-docs`. The release now carries TWO migrations
> (`20261123120000` + `20261123120001`); applying them hosted is the
> separate decision FR-39 (D-9 channel), NOT bundled into FR-02.
> **STATUS: FR-02/FR-03 NOT approved** (founder 2026-11-23 ~14:33
> PKT; release HOLD). Where a section below still describes
> `ae0e757`, the Wave 4 correction is marked inline — read the
> correction as current. Nothing in this package merges, deploys,
> publishes, or spends anything by itself. Every SHA, tree, count,
and log cited below was re-verified by the final-docs worker on
2026-11-23 (remote `ls-remote` + local `rev-parse` + log tails in
`~/workspace/21pct-final-logs/final/`). Where this package
corrects an earlier document, the correction is named in §23 and
in the procedure's §3.3/D-9–D-12 — nothing is silently fixed.

> **Wave 4 FINALDOCS (2026-11-24, `work/fr40-finaldocs` — this branch):**
> Package H now states all three SHAs wherever it names the candidate:
> **battery-verified `4d21cad` / tree `e4ba3cde…`** (the tree the
> mandatory final battery ran on: API 511/3/0, web 145/145, E2E 57/57,
> Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN);
> **file source `5c57797` / tree `3c07117b…`** (what the operator
> pastes, checks, and cherry-picks); **branch tip `307c548` / tree
> `e6030d7f…`** (adds ONLY `FINAL_INTEGRATION_RECORD.md`, docs-only).
> The three trees differ ONLY in docs. FR-03 now names this branch,
> `work/fr40-finaldocs`; the tip SHA is recorded in
> `NEXT_SESSION_HANDOFF.md` §1 and the Wave 4 coordinator delivery.
> Both verdicts stay NO-GO. The single executable source remains
> `docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md`.**

> **Runbook update (2026-11-23, `work/fr40-runbook`): this package now contains
> TWO approval packages. §0 defines them; §1–§26 below are Package R (the broader
> release, as re-pointed by Wave 4); §27 is Package H (the standalone FR-40
> security hotfix, complete). The single executable source for either path is
> `docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md` — it states each path's SHA,
> tree, migration sequence, health expectation, merge sequence, CI gate, publish
> step, and rollback with no inline supersession. Where a section below still
> describes `ae0e757`, the runbook — not the inline note — is current. Nothing
> in this package merges, deploys, publishes, or spends anything by itself.**

## §0 — Two packages (read first)

This file is the approval record for TWO separate founder decisions. They are
not stages of one release and must never be bundled into one reply.

| | **Package H — standalone FR-40 hotfix** | **Package R — broader release** |
|---|---|---|
| Defined in | §27 (complete) + runbook Path H | §1–§26 below + runbook Path R |
| Candidate | `work/fr40-final` @ `4d21cad`, tree `e4ba3cde…` — **battery-verified** (file source `5c57797`, tree `3c07117b…`; branch tip `307c548`, docs-only — §27.1) | `work/posthotfix-candidate` @ `949a5ba`, tree `72223e07…` |
| Migrations hosted | `20261123120002` ONLY | `20261123120000` + `20261123120001`, in order |
| `/health` after | `v1+v2-applied` (UNCHANGED — no code ships) | `20261123120002_auth_user_by_id_revoke_anon.sql` |
| Deploy / publish | NONE (no Render redeploy, no Netlify publish, 0 credits) | Render redeploy + Netlify publish (15 credits) |
| Authorizations | **FR-41 (a) + FR-39 channel (scoped to `02` only)** | **FR-34 → FR-02 → FR-03 → FR-39 (both migrations)** |
| Verdict now | **NO-GO** (FR-41 + FR-39 outstanding) | **NO-GO** (FR-02/FR-03/FR-39/FR-34 outstanding, hosted CI never run) |

Package H closes G-B2 only. Package R closes G-B1, P6-01, P7, P10, OCR F-1, and
the docker-smoke fix — and leaves G-B2 open unless `02` is applied separately.
Strategy recommendation (evidence + dependency analysis):
`docs/project/FR40_RELEASE_STRATEGY.md` — Strategy A (standalone hotfix)
recommended as the safer approach, conditional on FR-41 + FR-39.

## §1 — Exact identity: branches, SHAs, trees

| Ref | Branch | Head (full SHA) | Tree |
|---|---|---|---|
| Pre-release `main` | `main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` (`23d622d`) | `78316c03435ee1f3596e6d9688a68fbd1fe0e468` |
| Candidate A (code) | `work/24pct-c11e-po-normalization` | `d17a9c71d858b5c41ed6ea3b9387e592e91c289b` (`d17a9c7`) | `76ff91b12fa5b316319d9da94f428d12d0c44254` |
| Candidate B (docs) | `work/24pct-docs-integration` | `9b80d9fdce0235dab8aaa7987b44e72a60f56a5c` (`9b80d9f`) | `88fb973a76a130b81b0ca90d54297c318c0fd962` |
| OCR work | `work/24pct-ocr` | `b365b73` (from `8dcb9a9`; F-1 one-line fix) | — (merged, see §2) |
| P6 security | `work/21pct-p6-security` | `bb61f56` | — (merged, see §2) |
| P7 ERP | `work/21pct-p7-erp` | `4b1d819` | — (merged, see §2) |
| P10 code | `work/21pct-p10-code` | `ffa7da4` | — (merged, see §2) |
| P9 backup | `work/21pct-p9-backup` | `d4f2826` | — (port, see §2/§26) |
| 24% combined tree (SUPERSEDED) | `work/24pct-final-combined` | `53c7d3b` | `c18a1ff63015a38852dc8c886245d7fe8518ee52` |
| 21% combined tree (SUPERSEDED) | `work/21pct-final-combined` | `df333b8` | `df565822eb94beb9d3a71e38a15b04737e5f2f10` |
| FINAL integrated tree (SUPERSEDED) | `work/21pct-final-integrated` | `ae0e7578feff51ba3de1221680e831e5313e48db` (`ae0e757`) | `a61139be42238b3a5ba8f2be5ea40795fb36a775` |
| **Canonical release tree (the release tree)** | **`work/preflight-gate-g`** | **`60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da` (`60e6e4e`)** | **`d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`** |
| Deliverables (this package) | `work/preflight-final-docs` | (see `NEXT_SESSION_HANDOFF.md` §1 for the final HEAD + tree) | — |

Do **not** approve `d17a9c7`, `53c7d3b`, `df333b8`, or `ae0e757`
as the release — all four are superseded. The approval names
`60e6e4e` (§24). A generic "ship it" does not authorise this
release.

## §2 — The combined verified tree

The release tree is the FINAL integrated tree
`work/21pct-final-integrated` @ `ae0e757`, tree `a61139be…`. It
is the only tree that passed the full Phase 14 battery (§11),
and it is the only tree FR-02 may name.

History (all merges `--no-ff`, in this order — verified from
`git log` on the branch):

```
df333b8  (21% combined tree: B then A + OCR merge + docker-smoke fix)
  → 0e6f54b  merge P6  work/21pct-p6-security @ bb61f56
  → 5b32e05  merge P7  work/21pct-p7-erp @ 4b1d819
  → aa333d8  merge P10 work/21pct-p10-code @ ffa7da4
  → db595c5  P9 step-7 port (6 scripts-only files from work/21pct-p9-backup @ d4f2826)
  → ae0e757  step-7 drill-script wiring follow-up (55 lines, no content change vs the drilled tree)
```

`df333b8` itself is `53c7d3b` + the OCR merge (commit
`f484010`, one conflict in `eval/run_27pct.py`, resolution
preserves both sides) + the docker-smoke one-line fix
(commit `df333b8`). The P9 port is an extra integration step
beyond the three named merges — disclosed in full in §26, not
hidden as a merge. The wiring follow-up `ae0e757` fixes a
staging miss in `db595c5` (wiring edits left unstaged); the
drill was re-run on the final tree, so the battery in §11 is on
exactly `ae0e757`.

Why `53c7d3b` and `df333b8` are NOT releasable: `53c7d3b`
fails its own docker-smoke gate (P8 finding — the merged
`docker-smoke.yml` greps `'v1+v2-applied'` while the tree's
`/health` returns the migration filename) and lacks the OCR,
P6, P7, and P10 content. `df333b8` fixes the smoke assertion
but still lacks P6/P7/P10 and the step-7 port.

**Wave 4 — why `ae0e757` is NOT releasable:** `ae0e757` is the
tree this package used to name. It is superseded by `60e6e4e`:
`60e6e4e` = `ae0e757` + Gate B (migration `20261123120001` +
14 tests + registration in all 4 lists) + Gate C (monitoring
two-value allowlist + 7 tests) + the Gate G fixes in `60db429`
(G-01 monitoring post-deploy value `20261123120000` →
`20261123120001`, EXE001, format nit) + the Gate G record
(`60e6e4e`). The integration (`4eab8b7`, tree `dbdb344d…`) was
an exact B+C union with zero conflicts; Gate G ran the full
battery on it (API 500/2/0, E2E 57/57 run 2) and Gate G2
re-ran the full battery on `60e6e4e` itself (API 501/2/0,
E2E 57/57 FIRST run, zero failures). The staged merge
sequence in §15 ends at `ae0e757`; the release sequence for
`60e6e4e` is that sequence PLUS the Gate B merge, the Gate C
merge, the G-01 fix, and the Gate G record — all verified
conflict-free, all re-verified by battery. The scratch
reproduction precondition (Gate A, 10/10 stages tree-identical
to `ae0e757`) covers the §15 prefix.

## §3 — Changed-file inventory (`main` @ `23d622d` → `ae0e757`)

226 files changed, **+38,813 / −866** (`git diff --shortstat`,
verified 2026-11-23).

| Area | Files | Insertions | Deletions |
|---|---|---|---|
| `docs/` (project, compliance, ops, OCR, ERP, recovery, commercial, evaluation, testing) | 117 | 27,834 | 40 |
| `apps/` (API + web, code + tests) | 74 | 7,453 | 448 |
| `scripts/` (+ `scripts/tests/`) | 14 | (in the 23-file group below) | — |
| `eval/` | 5 | — | — |
| `.github/workflows/` | 3 | — | — |
| `supabase/migrations/` | 1 | — | — |
| `render.yaml` + root docs (`API.md`, `DATABASE.md`, `ARCHITECTURE.md`, `README.md`, `PRD.md`, `PLAN.md`, `SETUP.md`, `TESTING.md`, `RULES.md`, `MEMORY.md`, `Makefile`) | 12 | — | — |
| **Total** | **226** | **38,813** | **866** |

By extension: 125 Markdown files, 66 Python files, 16
TypeScript/TSX files. The `scripts/` + `eval/` + `.github/` +
`supabase/` group is 23 files, +2,982 / −92. The single
`supabase/` file is the P6 migration (§9). The three workflow
files are `ci.yml`, `docker-smoke.yml`, `monitoring.yml` (B's
versions: `workflow_dispatch` added, `docker-smoke.yml` paths
filter dropped, `render-blueprint` job added — see §8).

Application-code diff vs Candidate A is NOT empty in this
release (unlike the 24% tree, where it was): the final tree
adds the OCR changes, P6/P7/P10 code, and the P9 drill scripts
on top of A. The code that ships is exactly the code that
passed the §11 battery on `ae0e757` — nothing was added after
the battery ran (the only post-battery commit is none; the
battery ran on `ae0e757` itself, and the tree is unchanged
since — verified by the E2E-rerun worker at the start and end
of log 25).

## §4 — Security impact

Fixes shipped in this release (all verified on `ae0e757`):

- **P6-01 (HIGH): admin could not post an approver-approved
  invoice.** The posting re-check looked up the decider's
  membership under the poster's RLS context; the memberships
  policy shows a user only their own rows, so it 403'd whenever
  poster ≠ decider. Fixed via SECURITY DEFINER
  `membership_for_user` + migration `20261123120000` (§9).
  Test RED (403, false message) → GREEN. In the 2-user pilot
  this meant an approved invoice was unpostable whenever its
  approver was unavailable.
- **Stub JWT expiry 8 h → 1 h** (`config.py`). Stub is dev/E2E
  only; hosted is Supabase mode (1 h + rotating refresh
  already). Test RED (28800 s) → GREEN (3600 s).
- **RateLimiter stale-key pruning** (`api/deps.py`): `_hits`
  grew forever (one entry per distinct login IP/email ever
  seen); now pruned on every check. Limits/429s unchanged.
- **N-11: whitespace-only Idempotency-Key rejected (400)** on
  the decision endpoint (`api/exceptions.py:82`), mirroring
  P7's fix on the posting endpoint. Test RED → GREEN.
- **OCR PO-repair six-check: PASS, no correction**
  (`docs/project/21PCT_P6_SECURITY.md` §6): `_repair_ocr_po_number`
  is OCR-path only, bounded (`^P0-(\d{4}-\d{4})$` → `PO-\1`),
  exact-lookup only, original preserved in `bbox_text` /
  `raw_output`. Follow-ups F-1 (vendor-consistency leg, FR-32)
  and F-2 (consume the repaired-PO signal, FR-33) are founder
  decisions, not defects.
- **P7 divergent-replay reconcile:** a `posted` row with the
  invoice still `approved` now flips the invoice to `posted` +
  writes the `invoice_posted` event in the same transaction.
  (Also §6.)

Residuals NOT fixed (accepted, tracked, none blocks this
release — full table in `21PCT_P6_SECURITY.md` §1/§5):

- `ap_token` not HttpOnly — architectural migration (HttpOnly
  SSR-cookie plan documented; founder decision required,
  FR-16). Mitigations verified: no tokens in localStorage;
  membership re-checked per request; token carries no role
  claim; membership removal 403s a live token immediately.
- No JWT revocation list — accepted residual, window now 1 h.
- S-01: superuser password literal in `scripts/db-start.sh:8`
  + `scripts/db-migrate.sh:8` — documented only, founder
  decision owed; the value is never reproduced in any report.
- Timing oracle O-2 already fixed in the 24% program
  (`hmac.compare_digest`); `localhost:8000` in prod CSP (O-3)
  already fixed (dev-gated); client-side-only route protection
  premise wrong (real boundary is server-side).
- No auto-approval path anywhere (verified). No Admin bypass
  anywhere (the approved-terminal guard applies to all roles).
  **New founder decision from the Phase 13 legal review:**
  FR-38 — admin-role scope (admin may approve any PKR total,
  reject any exception, post, change matching tolerances) — is
  that the intended policy or over-permissive? No admin
  membership exists hosted, so nothing is exercised there yet.

## §5 — Auth impact

- Stub JWT lifetime 8 h → 1 h (§4). Supabase access tokens
  are already 1 h + rotating refresh; hosted behaviour is
  unchanged by this change. E2E security specs 17/17 green on
  the P6 branch; the full E2E suite 57/57 on the final tree
  includes the session-expiry (5) and session-security (5)
  specs.
- No change to the login flow, the Supabase Auth integration,
  the rate limit (5/60 s per IP and per email), or the CORS
  allow-list. Password login stays disabled on hosted (403
  `FORBIDDEN` — see §18).
- The `membership_for_user` function (§9) is the only new
  auth-adjacent surface: it returns exactly one
  (user, tenant) pair's role + limit, EXECUTE granted to
  `ap_invoice_app` only, and cannot enumerate memberships.
- Hosted session-expiry verification (B-01) is still
  unverified — FR-19 owed. GitHub 2FA by 2026-12-08 is
  founder-side (FR-20). The GitHub notification email
  re-confirmation is flagged (2026-11-18 record
  `abdullahmughal1749@gmail.com` vs the Google primary change
  2026-11-04) — re-confirm with the 2FA work.

## §6 — ERP impact

- **Divergent replay state — FIXED (P7).** `_reconcile_posted_invoice`
  (`services/erp_posting.py:351`) flips the invoice to `posted`
  + writes the event on both replay paths, same transaction, no
  adapter call, restricted to status `approved`. One existing
  test was deliberately updated to assert the reconcile (it had
  pinned the gap: 0 audit events).
- **Whitespace-only Idempotency-Key — FIXED (P7):** `"   "` now
  400 `VALIDATION_ERROR` on the posting endpoint; P10 fixed the
  same pattern on the decision endpoint (N-11, §4). No length
  cap added (column is `text`).
- **Idempotency keys are ALREADY persisted:** `erp_postings`
  has `unique (tenant_id, idempotency_key)` + the full result
  payload; replay returns the stored response; exactly one row
  per key, ever. What is missing is POLICY, not storage —
  FR-30: keys stay in `erp_postings`, no new table; UI
  Retry-posting action reusing the stored key; retention decided
  at first real provider selection. Option C (client-held only)
  rejected.
- 14/14 ERP safeguards verified on the P7 branch (deadlock both
  shapes, lock order, timeouts, failed-post recording, retry
  semantics, idempotency, ambiguous-response, duplicate
  prevention, audit sequencing, tenant, approval re-check,
  rollback, whitespace key). Full API 470/2/0 on the P7 branch;
  all 7 P7 tests green in the final-tree 479.
- Still mock ERP only. No real provider (E-04), no circuit
  breaker, no automatic/background retry, no `get_draft_status`
  wiring for the mock (deliberate), no `void_draft`, no
  scheduled reconciliation. Retry-policy ratification is FR-31.

## §7 — OCR impact

- **F-1 fix shipped:** line-item confidence capping was a
  silent no-op (0-based enumerate indices vs 1-based `line_no`
  keys); fixed to `line.line_no`. TDD red/green proven
  (`0.99 == 0.594` before, passes after). Safety impact nil
  (line confidence is not consulted for auto-clear).
- **Scan accuracy is far below the production gates, on both
  engines — the release does not claim otherwise.**
  Fresh RW runs (98 cases/engine, `8dcb9a9`/`b365b73`): overbilling
  recall **0.75 Tesseract / 0.5833 RapidOCR** vs the 0.95 gate;
  `PRICE_ABOVE_PO` recall 0.4167 / 0.25; `PO_NOT_FOUND`
  precision 0.3333 / 0.25. **0 false auto-approvals in all 508
  evaluated case-runs.** V1 text-layer set 200/200 perfect.
- **Provenance reconciliation (the numbers, with their sources
  — do not blend them):** the C11E report on `d17a9c7`
  (`docs/ocr/OCR_EVAL_24PCT.md:28`) records the pre-guard
  baseline (po_number F1 **0.8469**, PO_NOT_FOUND precision
  0.25, PRICE_ABOVE_PO recall 0.5) and line 99 the pre→post-guard
  table (PRICE_ABOVE_PO recall 0.5 → **1.0**). "→1.0" is the
  C11E **post-guard** result (the C-11(e) repair), not an
  OCR-engine improvement and not the text-layer V1 set. The
  Phase 3 claim that "0.8469 appears in no record" was wrong —
  it had searched `8dcb9a9` only. Full reconciliation in
  `docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md` (addendum).
- **Memory, both numbers with conditions:** Tesseract plausibly
  fits 512 MB for normal pages (~350 MB combined; isolated peak
  135–163 MB) but EXCEEDS it on oversized 600-DPI scans
  (452–590 MB). RapidOCR ≥ 1 GB (measured peak 783 MB, growing
  over sequential extractions). Neither engine honestly fits the
  Render free tier (~512 MB). Concurrency + timeout-cleanup not
  measured (open). **Hosted OCR stays OFF; the pilot stays on
  the text layer (FR-26).**
- Harness gap (recorded, fails safe): `missing_vendor-1` clears
  on both engines because the matcher gets the label vendor id;
  production fails safe via `VENDOR_UNKNOWN`. No fuzzy PO
  matching was added (must not be).

## §8 — Docker / CI impact

- **Docker-smoke P0 fix (P8):** the combined tree `c18a1ff6…`
  WOULD FAIL post-merge docker-smoke — `docker-smoke.yml:127`
  grepped `'v1+v2-applied'` but the tree's `/health` returns
  the migration filename. Fixed in the final tree (filename
  regex at `docker-smoke.yml:133`; `v1+v2-applied` appears only
  in a comment saying it MUST NOT be used). Verified locally:
  the corrected assertion PASSES against the real `/health`
  body; the old assertion FAILS against the same body.
  `monitoring.yml` dropped A's B-04 comment in the combined
  tree — the first scheduled probe after a B-04 deploy will
  fail until the assertion is flipped (explicit release step,
  §13/§16).
- **C-09 stage 1 (report-only) CI coverage implemented** (P10
  code, in the final tree): CI `api` job runs `pytest --cov` +
  uploads `coverage.xml`; `web` job runs `vitest --coverage` +
  uploads; `permissions: contents: read`; `pytest-cov` 7.1.0
  added to dev deps. **NO blocking gate introduced** — no
  `--cov-fail-under` anywhere. Stages 2–3 (warn, then block at
  API <90% / web app-only <80%) need FR-24.
- Candidate B's draft files are SAFE AS-IS: `ci.yml` (only bare
  `workflow_dispatch` + comment vs main) and `docker-smoke.yml`
  on B alone (job body byte-identical to main's).
- **Hosted CI: NOT run** (§12). Local ≠ hosted CI.

## §9 — Migrations (all 9, with what each does + verification)

**Wave 4 correction:** the release adds exactly **TWO** migrations
(the 8th and 9th). Hosted has **6 applied** (Gate B read-only check
2026-11-23 — the local-dev auth stub is correctly not applied hosted); production `/health` still reports `v1+v2-applied` because
it runs pre-B-04 code. The other seven files are in the repo; only
six are applied hosted.

| # | Migration | What it does | Phase 14 verification |
|---|---|---|---|
| 1 | `20261114120000_v1_core_schema.sql` | Core schema: 20 tenant tables, RLS enabled, audit chain | Already on hosted; in the drill |
| 2 | `20261114130000_auth_stub.sql` | Local-dev auth schema stub (local only; Supabase provides `auth` hosted) | In the drill |
| 3 | `20261114130001_tenant_settings.sql` | Per-tenant matching tolerances + confidence threshold | In the drill |
| 4 | `20261114130002_fix_memberships_rls.sql` | Fixes infinite recursion in `memberships_read_own` | In the drill |
| 5 | `20261114130003_explanation_source.sql` | Adds `explanation_source` to exceptions | In the drill |
| 6 | `20261115130000_force_rls_app_role.sql` | Enforces RLS for the app role + MCP service user | In the drill |
| 7 | `20261115130001_fix_auth_uid_empty_claims.sql` | Local auth stub `auth.uid()` tolerates empty JWT claims | In the drill; latest migration on hosted today (local `/health` read) |
| 8 | **`20261123120000_decider_membership_lookup.sql` (NEW — P6)** | SECURITY DEFINER `membership_for_user(p_user_id, p_tenant_id)` returning exactly that pair's role + approval limit; EXECUTE revoked from PUBLIC, granted to `ap_invoice_app` only; fixes P6-01 (§4). Registered in all **four** migration lists (`scripts/db-migrate.sh`, `scripts/migrate-ci.py`, `scripts/validate-hosted-supabase.sh`, integration conftest apply + record lists — Wave 4 correction: Gate B G-B3 fixed the two missing registrations) | **Applied in the Gate G/G2 drills** (9 migrations; backup + restore PASSED, step 7 ALL PASS both drills, audit chain intact 137 events); **NOT yet on hosted** — applying it to hosted needs the separate FR-39 authorization (D-9 channel; see §16) | 
| 9 | **`20261123120001_membership_lookup_revoke_anon.sql` (NEW — Gate B, G-B1 fix)** | Revokes EXECUTE on `membership_for_user` from Supabase's `anon` and `authenticated` roles. Without this file the P6-01 function would be invocable by unauthenticated callers via PostgREST RPC (a cross-tenant role/limit oracle). sha256 `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`; `20261123120000` was NOT edited (byte-identical, sha256 `3964d3cf…`). Registered in all four lists | **Applied in the Gate G/G2 drills** (9 migrations, idempotent re-run); Gate B tests 14/14; **NOT yet on hosted** — same FR-39 authorization as #8, applied AFTER #8, with a hosted proacl re-check (must be `{postgres, ap_invoice_app, service_role}`) |

Both migrations are additive (functions + grants; no table,
column, policy, or data change). No down-migration exists.
Rolling the deploys back does not require removing them — they
are inert without the new code (§22). The new backend REQUIRES
both migrations first: without them every ERP post 500s. (Wave 4.)

## §10 — Config requirements

- **No new REQUIRED environment variables.** Two new optional
  settings with safe defaults: `erp_connect_timeout_seconds`
  (5.0) and `erp_read_timeout_seconds` (30.0) — the mock
  adapter ignores them; a real adapter must honour them.
- `jwt_expiry_hours` default changed 8 → 1 (stub only;
  Supabase mode ignores it).
- Unchanged: `APP_ENV=pilot`, `AUTH_PROVIDER=supabase`,
  `LLM_PROVIDER=none`, `ERP_ADAPTER=mock`,
  `OCR_ENGINE=text_layer`, `STORAGE_BUCKET=invoice-originals`,
  `STORAGE_BACKEND=supabase`; Render `autoDeploy: false`,
  plan free, Oregon; `render.yaml` service name `payablefix`
  (do NOT rename to `ap-invoice-api` — the old failed service).
- No secret rotation, no env-var value change, no new service,
  no plan change is part of this release. Any dashboard value
  change is out of scope and prohibited.

## §11 — Complete local test results (final tree `ae0e757` — SUPERSEDED; see Wave 4 note)

> **Wave 4:** the Phase 14 battery below ran on `ae0e757` and is
> superseded for the canonical tree by the Gate G battery on
> `4eab8b7` and the Gate G2 confirmation battery on `60e6e4e`
> (full record: `docs/project/FINAL_TEST_VERIFICATION.md` +
> `FINAL_TEST_VERIFICATION_CONFIRMATION.md`; logs
> `~/workspace/preflight-final-logs/gate-g/` and `gate-g2/`).
> Headlines: Gate G API **500/2/0** (48:23), web 145/145,
> E2E **57/57 run 2** (27.0m); Gate G2 API **501/2/0** (37:14),
> web 145/145, E2E **57/57 FIRST run** (25.5m), Docker PASS,
> drills PASS, **ZERO failures**. One genuine defect (G-01)
> found on `4eab8b7`, fixed in `60db429`, verified live. npm
> audit BLOCKED in both batteries (egress proxy 403 — not a PASS).
> The Phase 14 numbers below are kept as the record of the
> `ae0e757` battery; do not cite them as the canonical tree's
> evidence.

All runs on the exact tree `ae0e757` / `a61139be…`. Logs:
`~/workspace/21pct-final-logs/final/` (log numbers below).
Nothing was added to the tree after the battery ran.

| Check | Result | Log |
|---|---|---|
| Full API suite | **479 passed / 2 skipped / 0 failed**, 21m09s (481 collected = 464 baseline + 6 P6 + 1 P6 OCR test + 7 P7 + 1 P10) | `06-api-full.log` |
| Web vitest | **145/145**, 23 files | `07-web-vitest.log` |
| tsc `--noEmit` | exit 0 (empty log) | `08-web-tsc.log` |
| ESLint | exit 0 (empty log) | `09-web-eslint.log` |
| Production build | exit 0, **11/11 pages** | `10-web-build.log` |
| E2E full — FIRST run | **55 passed / 2 failed / 0 retries**, 32.1m | `11-e2e-full.log` |
| E2E full — CLEAN FULL RERUN (settled verdict) | **57 passed / 0 failed / 0 retries**, 28.9m, **EXIT=0** | `25-e2e-full-rerun.log` |
| E2E rerun of the 2 specs only (history, not a verdict) | 11/11 | `12-e2e-rerun-2specs.log` |
| ruff check / format | clean / 96 files already formatted | `12-ruff-check.log`, `13-ruff-format.log` |
| mypy | clean, 42 source files | `14-mypy.log` |
| CI secret-scan grep | 0 matches (empty log) | `15-secret-scan.log` |
| pip-audit | 0 known vulnerabilities | `16-pip-audit.log` |
| Docker build (buildah) | image `ba94c2beb9f7`, 561 MB | `19-docker-build.log` |
| Docker fail-closed | exit 1 + superuser-guard message | `20-docker-failclosed.log` |
| Docker healthy start | `/health` ok, `schema_version` = `20261123120000_decider_membership_lookup.sql` (the `ae0e757` battery's value — that tree's max migration was `20261123120000`; the canonical tree `60e6e4e` Gate G2 Docker health reports `20261123120001_membership_lookup_revoke_anon.sql`), role `ap_invoice_app` non-superuser | `21-docker-health.json`, `21-docker-run.log` |
| Backup drill (8 migrations incl. P6) | **PASSED 11.7s** | `04-backup-drill-step7.log` |
| Restore drill (8 migrations incl. P6) | **PASSED 8.6s** | `05-restore-drill-step7.log` |
| Drill step 7 (RLS/grants verifier) | **ALL PASS both drills** | `04`, `05` |
| Drill audit chain | intact both tenants (**66 + 0**) | `04`, `05` |
| API coverage | **90%** (3,352 stmts; was 91.0% on `d17a9c7` — statements grew 3,039 → 3,352, covered lines grew, % dipped 1 point) | `22-api-coverage.log` |
| Web coverage | **83.87% stmts app-only / 79.89% all-files** (was 84.26% app-only) | `17-web-coverage.log` |

### The E2E history, stated plainly (both runs)

- **First full run (log 11): 55/57, 2 failed, 0 retries, 32.1m.**
  Failures: `a11y.spec.ts:55` (exception detail page a11y) and
  `audit.spec.ts:9:1` (audit log hash chain) — both navigation
  timeouts on a loaded 1.5-CPU VM; no app assertion was reached
  in either. Both specs pass in isolation (11/11 rerun, log 12).
  Per program discipline a failed full run + passing rerun is
  NEVER a clean full pass — so a single clean full rerun was
  required before FR-02 could name this tree green.
- **Clean full rerun (log 25): 57/57, 0 failed, 0 retries,
  28.9m, EXIT=0.** Verified by the coordinator: tail "57 passed
  (28.9m)" + "EXIT=0"; grep count of ✓ lines = 57; zero "failed"
  matches; both previously-failing specs pass in this full run
  (a11y 1.0m, audit 1.8m). The tree was unchanged at the start
  and end of the rerun (HEAD `ae0e757` / tree `a61139be…`).
  **This rerun is the settled verdict: the tree IS green on full
  E2E.** The 55/57 first run stands as history, not as the
  verdict. (One run during the rerun session was SIGTERM-killed
  by a VM replacement at 8/57 — an external kill, not a test
  failure; it does not count as a run or a retry.)

### Coverage note

The API coverage run (log 22) itself reports "478 passed,
3 skipped" — one test (Tesseract) skipped in that run because
the coverage run re-ran after a Tesseract reinstall; the
authoritative suite result is log 06 (479/2/0). The coverage
percentages (API 90%, web 83.87% app-only) are from logs 22/17
and are the re-measured final-tree figures. B-09's figure is
now 90% on the final tree (was 91.0% on `d17a9c7`).

### Incidents during the Phase 14 battery (recorded, not hidden)

VM replacement mid-session wiped apt PostgreSQL / tesseract /
buildah / docker; cluster recovered per `~/AGENTS.md`
(postgres recreated uid 103/gid 105 matching all three
`.pgdata` dirs — no chown needed, PactScope/p0 untouched);
Docker build attempts 1–2 failed on flaky PyPI egress, attempt
3 succeeded with the host uv cache; port 3000 was briefly
occupied by another track's `next start` (exited on its own).
E2E regenerated 13 fixture PDFs + `tsconfig.tsbuildinfo` —
restored via `git checkout`; HEAD/tree unchanged.

## §12 — Hosted CI status (not run — why, and what gates instead)

**No GitHub Actions run exists on this tree, on any candidate,
or on any combined tree.** Branch pushes trigger nothing
(`push` triggers are `main`-only on all three workflows in every
version). The only pre-merge route would be a PR — rejected,
because a PR would build an unapproved Netlify deploy preview
(`CI_GATE_24PCT.md` §3). `workflow_dispatch` cannot gate the
first merge that introduces it: GitHub requires the workflow to
be in the DEFAULT branch, and `main`'s `ci.yml` has no dispatch
trigger (0 matches); `--ref` only picks which copy runs. Today
`gh workflow run ci.yml --ref <candidate>` 404s. The route
becomes available only AFTER a dispatch-enabled merge lands on
`main`.

**GitHub Actions is NOT billing-blocked for this repo** (CI run
45000173314 success 2026-11-22; re-verified live via `gh run list`
2026-11-23: completed/success, workflow CI, 2026-11-22T07:52:14Z;
monitoring runs 45133053915 / 45062408101 also succeeding). The
billing-block note belongs to Elarigent. One stale line still says
otherwise: `docs/recovery/PR9_COVERAGE_CHECK.md:65` ("GitHub Actions is
billing-blocked per the…"). **Runbook correction (2026-11-23): that file
now EXISTS on this docs branch** — carried verbatim from `60e6e4e`
(71 lines, byte-identical) by the GAPS merge (`8f4ca03`). Its lines 1–71
are NOT edited (verbatim carry); a dated correction footer is appended
to the file on this branch, and the correction is recorded in
`FINAL_CANONICAL_RELEASE_RUNBOOK.md` Appendix A (item A-2) and
`FINAL_RELEASE_GO_NO_GO.md` §7. The canonical tree `60e6e4e` still
carries the wrong line — correct it when the file is next touched on the
code line; do not re-open the tree for it.

**Local ≠ hosted CI.** Post-merge CI on the exact new `main`
head is therefore the first hosted-CI run of this tree and is a
**hard gate before any deploy** (§13). Never claim CI ran on
these candidates.

## §13 — Post-merge CI procedure (hard gate — no deploy before it passes)

After the staged merges (§15) land on `main` and the tree check
passes, wait for the push-triggered runs **on the merge SHA**
(the final merge commit — the wiring follow-up commit if the
founder prefers the final HEAD instead, but record which SHA was
gated). Full procedure: `docs/project/FINAL_CI_RELEASE_GATE.md`
(§10, which supersedes `PHASE8_CI_COVERAGE_REPORT.md` §8 and
`CI_GATE_24PCT.md` §6 for this release). Required jobs: 7 across
CI + docker-smoke — all must conclude success+completed on the
merge SHA. (Wave 4.)

| Workflow | Run to check | Pass criteria |
|---|---|---|
| CI (`.github/workflows/ci.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow ci.yml --limit 3`, then `gh api repos/riphahsahiwal/payablefix/actions/runs/<id>/jobs` | **All 5 jobs `success`**: API (ruff, ruff format, mypy, pytest), Web (lint, test, build), Secret scan, Dependency audit (pip-audit), E2E smoke (approve/reject + login). Any other conclusion (`failure`, `cancelled`, `skipped`) fails the gate. |
| Docker smoke (`.github/workflows/docker-smoke.yml`) | The `push` run on the merge SHA: `gh run list --branch main --workflow docker-smoke.yml --limit 3` | **Both jobs `success`**: `docker-smoke` (real production image built, fail-closed guard proven, container started as `ap_invoice_app`, `/health` `status: ok`, `db: up`, `schema_version` matching the filename pattern `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"` — **NOT** `v1+v2-applied`; the expected value on the canonical tree is `20261123120001_membership_lookup_revoke_anon.sql` (Wave 4 correction, G-01) and `render-blueprint` (all five `render.yaml` references OK). |
| Monitoring (`.github/workflows/monitoring.yml`) | — | **Not a gate.** Schedule/`workflow_dispatch` only; it probes the live deployment after release. Do not wait for it before deploying. **Wave 4 correction — the old "WILL fail" event is RESOLVED:** Gate C replaced the bare equality assertion with an exact two-value allowlist (`v1+v2-applied` pre-deploy, migration filename post-deploy) and G-01 corrected the post-deploy value to `20261123120001_membership_lookup_revoke_anon.sql` (`60db429`, verified live in Gate G2: ACCEPT/ACCEPT/REJECT). The first scheduled probe after the deploy should PASS on the new tree. Follow-up owed once the deploy is confirmed live: narrow the allowlist to the filename only. |

**Any failure or any tree mismatch = NO-GO: stop, report, do not
deploy.** Post-merge CI does NOT re-verify the full 57-spec E2E
suite (CI runs only the approve/reject/login smoke specs) —
full-E2E evidence for the merged tree is the local run on the
identical tree (§11). It also does not re-verify `render.yaml`
dashboard values, and the full API suite runs in CI without
coverage (coverage is a local measurement; a coverage regression
is invisible to CI until the C-09 stage-1 reporting is adopted
post-merge). Local Docker evidence uses buildah; hosted CI uses
the real Docker daemon — post-merge CI is the first real-Docker
run of this tree, which is precisely why the gate must pass
before any deploy.

**Correction to P5 §1.7:** P5's docker-smoke pass criterion
still said `schema_version: v1+v2-applied`. That is stale for
this tree and is corrected here (filename pattern above). The
same correction applies to P5 §3.2 step 2's `/health`
expectation — see §16.

## §14 — Correct tree-equality gate

The tree-equality gate is the ONLY acceptance criterion for the
merges. Never compare merged `main` solely to Candidate A's tree
(B contributes 82 files, including docs and CI workflows), and
never declare equivalence on application files alone while
ignoring changed CI workflows.

```bash
# After each stage (see §15 for the stage targets):
git rev-parse HEAD^{tree}   # must equal the stage target below
git diff <stage-reference> HEAD   # must be EMPTY — zero files differ
```

Stage targets: Stage 1 → `c18a1ff63015a38852dc8c886245d7fe8518ee52`
(reference `53c7d3b`); Stage 2 → `df565822eb94beb9d3a71e38a15b04737e5f2f10`
(reference `df333b8`); Final → `a61139be42238b3a5ba8f2be5ea40795fb36a775`
(reference `ae0e757`). If any stage's tree differs, the merge
introduced something never tested — STOP, do not deploy. Commit
SHAs on the real run will differ from the verification runs
(timestamps and merge messages differ). Tree hashes must match
exactly; SHAs must not be expected to match.

## §15 — Correct merge sequence (staged: B, then A, then the rest)

The release is a STAGED sequence, not a single merge. Each stage
has its own tree gate (§14). All merges use `--no-ff` (never
squash, never fast-forward — a fast-forward would put a marked
commit on `main`; a squash would carry a marked commit into the
squashed message; either way Netlify skips that push's build
and there is nothing to publish).

### Stage 1 — B, then A, then the ADR fix (P5 procedure, reproducibility-PROVEN)

1. **Preconditions:** founder approval names the exact commits
   `d17a9c7` (A) and `9b80d9f` (B); `origin/main` is still
   `23d622d` (if main moved, STOP — re-run the simulation);
   Netlify lock re-verified (FR-34, §17); no PR is created.
2. **Merge B** (docs, clean, zero conflicts):
   `git merge --no-ff work/24pct-docs-integration -m "final: merge docs candidate B work/24pct-docs-integration @ 9b80d9f (docs-only) [skip netlify]"`.
   Verify: tree == `88fb973a…` (B's tree).
3. **Merge A** (code): `git merge --no-ff work/24pct-c11e-po-normalization -m "final: merge code candidate A work/24pct-c11e-po-normalization @ d17a9c7"` —
   message must NOT contain `[skip netlify]` (or Netlify skips
   that push's build and there is nothing to publish). Expected:
   exactly the **six** historical conflicts below, all
   docs/workflow, **no application-code conflict**. Any seventh
   conflict, or any conflict under `apps/` or `supabase/`, means
   the tree has moved: STOP and report.

   | # | File | Resolution (verified byte-for-byte against `aa2cb84`) |
   |---|---|---|
   | 1 | `.github/workflows/docker-smoke.yml` (2 hunks) | Take the B/CI version wholesale (`git checkout --ours`). Paths filter dropped, `workflow_dispatch` added, `render-blueprint` job present. |
   | 2 | `API.md` (2 hunks) | Keep B's full 23-route table + "Notes on the table"; insert A's C-05 paragraph under `### Invoices` with **no blank line** between heading and paragraph. Keep B's 409 row (incl. `INVOICE_TERMINAL`); corrected 422 row (Pydantic errors only) with the appended sentence that `EXTRACTION_FAILED` does not exist — reproduce the joined-line artifact (422 and 429 rows on **one line**). Trailing paragraph's last sentence replaced with the C-08 wording naming `validation_error_handler`. |
   | 3 | `DATABASE.md` (2 hunks) | Keep B's audit-chain bullet (append-only enforced by the trigger, **not** by grants) + append A's C-16/B-08 payload bullet, with **no blank line** before `## 5. Row-Level Security`. Keep B's §10 backup paragraph. File has **no trailing newline** in the merged tree. |
   | 4 | `SETUP.md` (1 hunk) | Take B wholesale, then **no blank line** between the backups bullet and the `## 10.` heading. |
   | 5 | `docs/adr/README.md` (1 hunk) | Keep B's ADR-005 ("Decided 2026-11-15") and ADR-007 rows; add A's ADR-008 row; **no ADR-006 row**. Reproduce the defect: ADR-007 and ADR-008 rows **joined on one line** (fixed in step 4). |
   | 6 | `docs/operations/RELEASE_CHECKLIST.md` (1 hunk) | B's balance line + A's billing-lag note (`; billing lags ~15–30 min, so a` …). **No blank line** between that line and the `- [ ] Confirm this release is worth a publish.` item. |

   Verify each file byte-for-byte (`git diff aa2cb84 -- <file>`
   must be EMPTY for all six) before committing. Verify:
   tree == `2cee17810aa762b6e2cefa7d28114694b8e773f7`
   (`aa2cb84`'s tree); `git diff d17a9c7 HEAD -- apps supabase Makefile`
   must be EMPTY (app code = A exactly).
4. **ADR fix commit** (docs-only, carries `[skip netlify]`):
   split the joined ADR-007/008 line into two rows.
   **Stage-1 gate:** tree == `c18a1ff6…`; `git diff 53c7d3b HEAD`
   EMPTY. (Proven from scratch by P5: `work/21pct-p5-repro` @
   `e216941`, tree identical.)

### Stage 2 — OCR integration + docker-smoke fix (INT, verified on its branch)

5. **Merge OCR** `work/24pct-ocr` @ `b365b73` (`--no-ff`).
   Expected: exactly one conflict, `eval/run_27pct.py` (both
   sides fixed the "n=2 per cell" header) — resolution preserves
   both (OCR's probes-only conditional + HEAD's
   `_cell_n_label(agg)`). Any other conflict: STOP.
6. **Docker-smoke fix commit:** replace the `'v1+v2-applied'`
   grep in `.github/workflows/docker-smoke.yml` with Candidate
   A's filename-regex assertion (byte-identical to
   `d17a9c7:.github/workflows/docker-smoke.yml:140`).
   **Stage-2 gate:** tree == `df565822…`;
   `git diff df333b8 HEAD` EMPTY. (INT verified: diff vs
   `4ffdd18` is EXACTLY 7 files — 6 OCR + `docker-smoke.yml`.)

### Stage 3 — P6, P7, P10 merges + P9 port + wiring (FINAL-INT, verified on its branch)

7. **Merge P6** `work/21pct-p6-security` @ `bb61f56` (`--no-ff`).
8. **Merge P7** `work/21pct-p7-erp` @ `4b1d819` (`--no-ff`).
9. **Merge P10-code** `work/21pct-p10-code` @ `ffa7da4`
   (`--no-ff`). Order P6 → P7 → P10 is the FINAL-INT order;
   do not reorder.
10. **P9 step-7 port (NOT a merge):** apply the 6 scripts-only
    files from `work/21pct-p9-backup` @ `d4f2826` (same
    merge-base `d17a9c7`; the patch applies cleanly — see §26
    for the file list). Commit as a normal (non-merge) commit.
11. **Wiring follow-up commit:** the step-7 drill-script wiring
    (55 lines; the `db595c5` staging miss — wiring edits left
    unstaged in the port commit). **Final gate:** tree ==
    `a61139be…`; `git diff ae0e757 HEAD` EMPTY.
    **This final commit's message must NOT carry `[skip netlify]`**
    (it is the last commit pushed; Netlify must build the final
    tree). All earlier stage commits carry `[skip netlify]`
    except the Stage-1 A merge (step 3, no marker — see above).

### Honest limit on this sequence

Stages 2–3 tree equality was verified on the integration
branches (INT/FINAL-INT), NOT by a fresh from-main scratch
reproduction of the whole staged sequence. **A scratch
reproduction is therefore a REQUIRED pre-merge step:** replay
stages 1–3 from `main` @ `23d622d` in a scratch worktree,
require tree equality at each stage gate, and do not merge
anything to `main` until the replay lands exactly on
`a61139be…`. The procedure (`RELEASE_PROCEDURE_21PCT.md` §1)
states this as a hard precondition. Do not substitute SHAs.

## §16 — Render sequence (backend first)

1. **Apply the P6 migration to hosted FIRST** (before the
   redeploy — the new code calls `membership_for_user`, the old
   code does not, so applying early is safe and the function is
   inert until the new code lands). File:
   `supabase/migrations/20261123120000_decider_membership_lookup.sql`
   (44 lines, additive). **OPEN STEP — the application channel
   is not established in any repo doc:** `scripts/db-migrate.sh`
   is local-only (127.0.0.1, local superuser). The operator must
   name the channel before the deploy — Supabase dashboard SQL
   editor with the file contents, or `psql` against the hosted
   connection string — and record which was used. Do not invent
   a channel at deploy time. Verify after applying:
   `SELECT` the function exists and `public.schema_migrations`
   records the filename (or the equivalent check the channel
   allows); then verify hosted `/health` still returns ok on the
   OLD code.
2. **Render redeploy SECOND:** redeploy the `payablefix` service
   from the merged `main` head (autoDeploy is off — this is a
   manual dashboard redeploy). Wait for Live.
3. Verify `/health` =
   `{"status":"ok","db":"up","schema_version":"20261123120001_membership_lookup_revoke_anon.sql","llm_provider":"none","erp_adapter":"mock"}`
   — **the filename, NOT `v1+v2-applied`** (correction to P5
   §3.2 step 2 and to the 24% package, which expected the
   heuristic value; the hosted API now carries Candidate A's
   B-04 `/health`). **Runbook correction (2026-11-23): the expected
   filename is `20261123120001…`, NOT `20261123120000…` — `20261123120000`
   was the superseded P6 value; the canonical tree's max migration — and
   the Gate G2-verified Docker health value — is `20261123120001…`.**
   Bounded retries for Render free-tier cold
   starts. Read-only smoke: bogus login → 403 `FORBIDDEN`
   "Password login is disabled" (§18). If this step fails: **do
   not publish the frontend** — roll the backend back first
   (§21).
4. Flip the monitoring probe's `schema_version` assertion to
   the filename pattern (§13) as part of the deploy.

## §17 — Netlify sequence (frontend second)

1. **Founder-side pre-merge step (FR-34, hard precondition —
   no merge until it passes):** re-verify in the Netlify
   dashboard (site `payablefix` → Deploys) that the published
   deploy `6b01eda00da4112d6b93b5c8` shows the **"Auto
   Publishing Locked"** badge and the text **"Publishing is
   locked to this deploy"**. Record the badge state + time in
   the execution ledger. If the badge is absent, or publishing
   is locked to a different deploy, **STOP — do not merge**.
   Evidence status, stated honestly: last VERIFIED observation
   **2026-11-21 ~01:41–01:43 PKT**; it cannot be re-verified
   read-only from this environment (no Netlify CLI, no
   connector, no dashboard access). That is why this is a
   founder-side step, not an agent assertion. Do not treat the
   RC-3 package's "auto-publishing stays LOCKED" wording as a
   fresh verification.
2. **`[skip netlify]` is NOT a substitute for the lock.** It is
   a Netlify-documented commit-message marker that skips that
   push's build; it controls whether a build runs, not whether
   publishing is locked. With the lock ON, no push auto-publishes
   regardless of the marker. With the lock OFF, an unmarked push
   would auto-publish immediately. Whether it suppresses a
   PR-triggered preview build is NOT established by any repo doc.
3. **Manual publish (after Render is verified):** publish the
   built deploy for the merged `main` head from the dashboard
   (auto-publishing stays LOCKED). Confirm the build log shows
   "Using Next.js Runtime" and the Functions page lists
   functions — 0 functions means the runtime missed again: stop,
   do not call the release done. Cost: **15 credits** (§19–§20).
4. Post-deployment smoke (§18), then record and close (§18
   step 9).

## §18 — Smoke classification (every proposed hosted smoke operation)

Classification per P5 §3.0 (read-only = writes nothing: no DB
row, no audit event, no session, no rate-limit counter, no
file, no setting). Full table with evidence in
`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.0 (S1–S20).

| # | Operation | Class | In release smoke? |
|---|---|---|---|
| S1 | `GET /health` | (a) truly read-only HTTP | Yes |
| S2 | `GET /` and `/login`, tagline present (+ CSP check) | (a) truly read-only HTTP | Yes |
| S3 | CORS preflight (production origin → 200; unrelated → refused) | (a) truly read-only HTTP | Yes |
| S4 | CSP / security headers on `/login` | (a) truly read-only HTTP | Yes (record the CSP value; do not claim the hosted CSP was re-read if it was not — B-11 open) |
| S5 | Deliberately invalid login (bogus email) | (c) authentication operation — see below | **Yes, with disclosed side effect + founder acknowledgment** |
| S6 | SELECT-only count verification before/after | (b) read-only DB query | Yes |
| S7 | Valid pilot login + reads (founder in the browser) | (c) authentication operation (Supabase session row created) | Yes (founder's own sign-in) |
| S8 | Approval dialog opened + closed with Back, no submit; SoD observed | (a) dialog render + (c) via S7 session | Yes (no `exception_decided` written) |
| S9 | Protected routes redirect to `/login` when signed out | (a) truly read-only HTTP | Yes |
| S10–S12 | Uploads (clean / duplicate / scanned PDF) | (d) financial state-changing | **EXCLUDED** |
| S13–S14 | Decide an exception / refused decisions | (d) / (c) | **EXCLUDED** (S13 also prohibited by the hold) |
| S15 | Cross-tenant download attempt | (c) | **EXCLUDED** |
| S16 | Rate-limit probe (6th login → 429) | (c) — consumes budget | **EXCLUDED** (would lock pilot logins out for a minute) |
| S17 | Sign-out / session persistence / expiry | (c) | **EXCLUDED** from release smoke |
| S18 | Full E2E suite against the pilot URL | (d) | **EXCLUDED** |
| S19 | Audit-chain re-verification after smoke | (b) read-only DB query | Yes (required) |
| S20 | Netlify credit / Render / Netlify dashboard reads | reads, not changes | Yes (reads only; any dashboard write is out of scope) |

**Nothing in release smoke is class (d) or (e).** The only
authentication operations are S5 and S7.

### The invalid-login check (S5) — correction to the safety reasoning

**The deliberately invalid login does NOT create a hosted audit
record.** Hosted 403 fires before the rate limiter, DB access,
and Supabase Auth; no `write_audit` call exists anywhere in the
auth path. Its only hosted side effects are two ephemeral Render
log lines (`http_request` INFO + `api_error` WARNING, code +
status only, no email/password/token). The probe email
(`monitoring-probe@invalid.test`) never appears in any log or
record. Two earlier justifications were mechanism-wrong and are
corrected here: `MONITORING.md` §5 justified the probe by the
rate limit ("far below it") — in hosted mode the 403 fires
**before** the limiter, so the probe consumes no budget at all;
`docs/hosted-smoke-test.md` §B2 expected 401 — on hosted the
correct expectation is **403 FORBIDDEN "Password login is
disabled"** (corrected in the smoke-test doc; 401 applies only
in stub/local mode). **Recommendation: KEEP the check**, with
the disclosed side-effect note and a founder acknowledgment
step (FR-35) — it is the only probe that proves the hosted auth
configuration (password login disabled) has not drifted, and
the monitoring probe already produces the same two lines every
6 hours. Never probe with a pilot user's real email or password.
A 200, 401, 500, or timeout is an incident — STOP.

### Release smoke procedure (in order, after Render + Netlify)

1. Counts before (SELECT-only, §3.2 pre-step): invoices 24,
   exceptions 15 (9 open), approvals 6, memberships 2, audit
   events 81; INV-2026-207 present and `open`. (RC-3 values;
   the requirement is *before == after*, not the absolute
   numbers.)
2. Site + `/login` → 200, tagline present.
3. `/health` → ok / db up / filename schema_version (see §16).
4. Bogus login → 403 (S5, disclosed side effect).
5. CORS preflight checks (S3). 6. Security headers (S4).
7. Protected routes redirect (S9). 8. Signed-in reads (S7/S8,
   founder in the browser; dialog opened and closed WITHOUT
   submitting; SoD still blocks the approver on his own upload).
9. Counts after + audit-chain re-verification (S6/S19): all
   counts identical; event count grown by **zero**.
10. Record + acknowledge: merge SHA, tree hash, CI run IDs,
    Docker smoke run ID, Render deploy ID, Netlify deploy ID +
    publish time, credit balance before/after, smoke results,
    and the one-line bogus-login acknowledgment ("bogus-login
    probe run, 403 as expected, log lines only, no audit
    event") in the execution ledger.
11. **Financial-action hold stays in force throughout.
    INV-2026-207 is untouched. No approvals, rejections,
    rematching, postings, corrections, uploads, or settings
    changes — by anyone, for any reason, during smoke.**
    If any step fails: do not fix it in production. Roll back
    per §21, re-run smoke against the rolled-back deploy,
    record the failure in `PLAN.md`.

## §19 — Expected credits

One publish costs a flat **15 Netlify credits**. The docs
merge (Stage 1, B) costs 0 credits (message carries
`[skip netlify]`). The staged code merges cost 0 credits
except the final push, which builds the publishable deploy.
No other spend: $0 money; no paid tier, no payment method, no
subscription is part of this release.

## §20 — Verified-or-unverified balance

Last verified balance: **192.8/300** (2026-11-22 00:42 PKT,
period Nov 15 – Dec 14, 2026). **NOT freshly verified** (no
Netlify CLI in this environment) — re-read the balance in the
Netlify dashboard immediately before publishing. Projected
**~177.8** after one publish — the projection is arithmetic,
not a verified balance. If the fresh balance would not stay
above zero after the publish, stop and tell the founder — do
not publish. The billing-lag note applies: billing lags
~15–30 min, so a reading less than 30 minutes old is
provisional — re-read before deciding.

## §21 — Exact rollback targets

| Layer | Rollback target (exact — do not overwrite until the release is recorded complete) | How |
|---|---|---|
| Web (Netlify) | Deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` (the RC-3 production deploy) | Re-publish that deploy from the Netlify dashboard (no code change, no new build). |
| API (Render) | Deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (the RC-3 production deploy) | Re-redeploy that prior Render deploy from the dashboard. |
| Git (merged, not yet deployed) | §22 (staged revert, reverse order) | Restores `main` @ `23d622d`'s tree. |
| Database | **None for the data — but note the migration.** The P6 migration (§9) is additive and inert without the new code; rolling the deploys back does not require removing it. No down-migration exists. If removal is ever wanted, it needs a separate founder-authorized DROP — not part of this procedure. | — |

**Coordinator ruling (D-8, RESOLVED — do not re-open):** the
rollback targets are the RC-3 production deploys above. The
pre-RC-3 IDs (Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952`,
Render `dep-dbvgqaks728c73e54bb0` @ `e79a952`) are RC-3's OWN
rollback targets; rolling this release back to them would also
undo RC-3 (its security headers, cookie flag, and B1 fixes).
They are recorded here only as the previous generation's
targets.

Order of operations when the release is already deployed:
**roll the deploys back first** (stop serving the bad code —
Netlify re-publish, then Render re-redeploy, verifying
`/health` and the smoke in §18 after each), **then** correct
the Git history per §22. When the merges are on `main` but
nothing was deployed, §22 alone suffices.

**Irreversible operations:** none in the release itself, except
the 15 Netlify credits once published (not refunded if the
publish is later rolled back). No data deletion, no migration
rollback, no schema change, no secret rotation, no hosted
financial action, no customer contact.

## §22 — Correct multi-merge Git recovery procedure

### The error being corrected

The 24% approval package (and the release sequence §7, for the
single-merge case) said: revert the merge commit and the
pre-release tree is restored. **That is wrong for a multi-merge
release.** `git revert -m 1 <merge-sha>` applies the inverse of
(merge tree − first-parent tree) for that merge only. Reverting
only one of several merge commits leaves the other merges'
content in place. **Proven by experiment (P5 §2.1):**
reverting ONLY the A merge left tree `88fb973a…` (= the B tree),
82 files differing from pre-release `main` — all of Candidate
B's content still on `main`. Two-revert (A first, then B)
restored the tree exactly (`5553e02`, tree `78316c03…`).
Wrong order (B first) conflicts on 5 files. The P5 experiment
covered B+A only.

### Correct procedure for THIS release (staged, reverse order)

Do it on `main`, as new revert commits (never rewrite `main`'s
history, never force-push). Revert in strict reverse
chronological order — most recent first — verifying the tree
after each step against the known stage trees (§14):

1. Revert the wiring follow-up commit (`git revert <sha>`,
   non-merge revert). Expected: clean. Verify tree.
2. Revert the P9 port commit (`git revert <sha>`,
   non-merge revert). Expected: clean (scripts-only files).
   Verify tree.
3. Revert the P10 merge (`git revert -m 1 <sha>`).
4. Revert the P7 merge (`git revert -m 1 <sha>`).
5. Revert the P6 merge (`git revert -m 1 <sha>`).
6. Revert the docker-smoke fix commit (`git revert <sha>`).
7. Revert the OCR merge (`git revert -m 1 <sha>`).
8. Revert the ADR fix commit (`git revert <sha>`).
9. Revert the A merge (`git revert -m 1 <sha>`) — expected:
   one conflict, `docs/adr/README.md` (the ADR-fix follow-up
   touches the same lines the revert removes — resolve by
   deleting the ADR-008 row, keeping the pre-A table), then
   `git add docs/adr/README.md && GIT_EDITOR=true git revert --continue --no-edit`.
   Verify: tree == `88fb973a…` (the B-merge tree).
10. Revert the B merge (`git revert -m 1 <sha>`). Expected:
    clean, no conflicts.
11. **Hard check:** `git rev-parse HEAD^{tree}` must equal
    `78316c03435ee1f3596e6d9688a68fbd1fe0e468`
    (pre-release `main`'s tree); `git diff 23d622d HEAD` must
    be EMPTY. Then `git push origin main`.

If a revert conflicts on a file other than
`docs/adr/README.md` (step 9), do **not** improvise a
resolution: `git revert --abort`, report the conflicted files,
and let the coordinator decide. A wrong manual resolution
silently ships a tree nobody tested. If either revert is
aborted part-way, `git revert --abort` returns the worktree to
the pre-revert state — nothing is half-applied. The revert
commits are ordinary commits on `main`; they do not delete
history and they do not un-publish anything. If the release
was already deployed, Git recovery alone is **not** a rollback
— see §21.

### Honest limit

The full 10-step revert above has NOT been proven by
experiment — P5 proved only the B+A two-revert. The step order
follows the same rule P5 proved (most recent merge first), and
each step's tree is verifiable against the stage gates, but the
operator must verify each step's tree as they go and stop at
the first unexpected conflict. If the release needs to be
undone and the revert chain fights back, the fallback is the
deploy rollback (§21) first, then the coordinator decides the
Git recovery — never a force-push.

## §23 — Every outstanding release risk

| # | Risk | Severity | Status / mitigation |
|---|---|---|---|
| R-1 | Hosted CI has never run on this tree (or any candidate). A hosted-only failure (real Docker daemon, GitHub runner env) is undiscovered until post-merge. | High | Post-merge CI is a HARD gate (§13) — no deploy before it passes. Local Docker evidence uses buildah, not real Docker. |
| R-2 | The full staged merge sequence (§15) has never been replayed from `main` in one scratch run. A stage could introduce an unproven tree. | High (CLOSED as a risk — Wave 4) | **DONE — Gate A:** scratch reproduction from `main` replayed all 10 stages; every stage tree-identical to the recorded ref (final tree `a61139be…` = `ae0e757`); logs `~/workspace/preflight-final-logs/gate-a/`. The §15 prefix is proven; Gate B/C/G merges were verified conflict-free by integration. |
| R-3 | The full 10-step Git revert (§22) is unproven beyond B+A. | Medium (CLOSED as a risk — Wave 4) | **PROVEN — Gate D + delta:** 13 first-parent reverts (116 commits, `4eab8b7`) and 15 first-parent reverts (118 commits, `60e6e4e`), zero conflicts, tree restored to pre-release `78316c03…` in both runs. Hosted redeploys NOT executed (preserved deploy IDs §21). Migrations persist across Git rollback; DROP documented, never executed hosted. |
| R-4 | The hosted migration application channel is unspecified (§16 step 1). | High (release blocker — Wave 4) | **Now the separate decision FR-39 (D-9):** Option A (SQL Editor) works as written; Option B (apply-mode script) blocked by a local-dev-only stub; `db-migrate.sh` never against hosted. BOTH migrations need FR-39 authorization; without them the new backend 500s on every ERP post. Procedure: `FINAL_HOSTED_MIGRATION_PROCEDURE.md` (checksums `3964d3cf…` + `7c865b01…`). |
| R-5 | Netlify lock last verified 2026-11-21; balance unverified (192.8/300, 2026-11-22). An unlocked publish or an insufficient balance would surface at deploy time. | Medium | FR-34 lock re-verification is a hard pre-merge step (§17); fresh balance read before publishing (§20). |
| R-6 | The first monitoring probe after deploy WILL fail on the old `schema_version` assertion (§13). | Low (RESOLVED — Wave 4) | Gate C + G-01 fixed the assertion in-tree (two-value allowlist, post-deploy `20261123120001…`, verified live in Gate G2). The probe should PASS after the deploy. Follow-up: narrow the allowlist to the filename only once the deploy is confirmed live. |
| R-7 | `ap_token` not HttpOnly; no JWT revocation (window 1 h); S-01 password literal in scripts. | Medium (accepted) | Mitigations in §4; FR-16 / S-01 founder decisions owed. None is introduced by this release. |
| R-8 | Admin-role scope (FR-38) undecided — admin may approve any PKR total and change matching tolerances. | Low (no admin exists hosted) | Decide before the first admin membership is created; the release does not create one. |
| R-9 | Scan OCR accuracy far below gates (0.75 / 0.5833 vs 0.95); neither engine fits Render free honestly. | Medium (pilot scope) | Hosted OCR stays OFF; pilot is text-layer only (FR-26). The release makes no OCR-accuracy claim. |
| R-10 | No hosted backup/restore exists; the binary recovery gate is unmet. | High (real-data) | Does NOT block this code release (synthetic pilot, hold in force) — but real-data readiness stays effectively 0. FR-01/FR-04 owed. Note the corrected cost: Pro $25/mo does NOT include PITR ($100/mo add-on; Pro + 7-day PITR ≈ $125–130/mo). |
| R-11 | B-05 monitoring adherence: window completes 2026-11-29; verdict owed. Baseline 56% coverage. | Low | Log lives on the code line + this branch (`docs/operations/MONITORING_SCHEDULE_LOG.md`); verdict due 2026-11-29. |
| R-12 | GitHub 2FA by 2026-12-08 (founder-side) + GitHub notification-email re-confirmation. | Low | FR-20; flagged in §5. |
| R-13 | Stale wrong line ships in this tree: `docs/recovery/PR9_COVERAGE_CHECK.md:65` says GitHub Actions is billing-blocked (false — run 45000173314 succeeded). | Low (docs) | Correct when the file is next touched on the code line; do not re-open the tree for it. **Runbook update:** the file now exists on this docs branch (GAPS verbatim carry) with a dated correction footer appended; lines 1–71 untouched. |
| R-19 | **Path H repo/hosted drift (NEW — Runbook):** if the hotfix is applied hosted but never merged to `main`, hosted records `20261123120002` while the repo does not contain the file. A later validator run or release would see the drift. | Medium (process) | Reconciliation is a named, separately-authorized step (runbook §H6): cherry-pick onto `main` (Wave 3 FINAL: the scratch tree `d0df86b9…` is SUPERSEDED by the real chain `work/fr40-final` @ `5c57797`; reconciliation is the real branch, not the scratch tree) or defer to a new FR-02 tree (`60e6e4e` + `02`). Never leave it unrecorded. |
| R-20 | **NEVER merge `work/fr40-hotfix` or `work/fr40-final` (NEW — Runbook):** `533d318`'s parent is `60e6e4e`; merging either branch would merge the entire broader release (~118 commits) onto `main` under the guise of a hotfix. | High (process) | Hard rule in runbook §H7 + strategy §2.3. The correct repo form is a cherry-pick of the single commit onto `main` (now `5c57797` on `work/fr40-final`; the old resolved tree `d0df86b9…` is SUPERSEDED). |
| R-14 | The 55/57 first E2E run is history, but it shows the suite is load-sensitive on this VM (navigation timeouts under sibling load). | Low | Settled by the clean 57/57 rerun (§11); future runs should keep the shared test-lock discipline. |
| R-15 | Coverage dipped (API 91.0% → 90%, web app-only 84.26% → 83.87%) as statements grew. No blocking gate exists (C-09 stage 1 is report-only). | Low | FR-24 floor policy owed; the dip is a denominator effect (covered lines grew), not lost coverage. |
| R-16 | No real ERP, no real invoices, no price, no pilot terms, 0 interviews — the release ships fixed code, not a business. | — | FR-01/FR-03/FR-05/FR-06/FR-07/FR-10/FR-11/FR-12/FR-13 owed; see §24 and the register. |
| R-17 | **G-B2 live oracle (NEW — Wave 4):** `auth_user_by_id` already carries `anon`+`authenticated` EXECUTE on the hosted pilot today — an unauthenticated id/email oracle (proacl verified read-only 2026-11-23). | High (live) | Separate founder-authorized corrective migration (FR-40, N-13); fix shape specified; rides a LATER release, not this one. The §11 "no HIGH" verdict is superseded for this surface. |
| R-18 | **FR-34 Netlify lock NOT re-verified + credits NOT freshly verified (Wave 4).** Last lock observation 2026-11-21; balance 192.8/300 as of 2026-11-22. | High (pre-merge blocker) | FR-34 is a hard pre-merge step (§17); fresh balance read before publishing (§20). Neither can be verified from this environment — founder dashboard action. |

**What this release does NOT authorize:** real customer data,
real invoices, real money, real ERP posting, hosted OCR, the
hosted financial-action hold lift (FR-05), or any spend beyond
the 15 Netlify credits. The hold stays in force until FR-05 is
separately answered. The demo stays synthetic-only, two pilot
users, mock ERP.

## §24 — Required founder approvals (exact one-line wordings, separate per authorization)

Each approval is a separate one-line reply naming its exact
commit, amount, or scope. A generic "ship it" does not
authorise any of them. Approvals are listed in the order they
must be given (FR-34 first — it is a precondition of FR-02;
FR-35 is recorded at smoke time).

| # | Decision | Exact reply |
|---|---|---|
| 0 | FR-41 — Standalone FR-40 hotfix application (Package H only; separate from FR-02/FR-39/FR-05) | `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` (or `(b) with the FR-02 release` / `(c) decline, accepted risk`) |
| 0b | FR-39 — Hosted migration channel, Path H scope (`02` only) | `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check` |
| 1 | FR-34 — Netlify lock re-verified (founder-side, pre-merge) | `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8` |
| 2 | FR-02 — Approve the canonical tree (merge + deploy) | `FR-02: approve merge + deploy of 949a5ba (post-hotfix candidate, final battery verified, rollback proven)` |
| 3 | FR-39 — Hosted migration authorization (BOTH migrations, D-9 channel) | `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check` (or `(b) fix apply mode first, then authorize` / `defer`) |
| 4 | FR-03 — Approve the docs branch (merge) | **`work/finalunblock-finaldocs`.** `FR-03: approve merge of work/finalunblock-finaldocs @ 65c6a5037526f76b0bb78820e4764eebaac0dcaf` — the exact documentation SHA is the FR-03 approval item, recorded in the coordinator's final release report; verify with `git rev-parse work/finalunblock-finaldocs` before replying. A reply naming any other branch/SHA authorizes nothing. |
| 5 | FR-35 — Hosted smoke-check acknowledgment (bogus-login probe) | Recorded in the execution ledger at smoke time: `bogus-login probe run, 403 as expected, log lines only, no audit event` (see §18) |

Notes on the wordings:

- **FR-02 names `60e6e4e`, not `ae0e757`, `d17a9c7`, `53c7d3b`, or
  `df333b8`.** Approving any of those would approve a superseded
  tree. **FR-02's approval does NOT cover applying the migrations
  hosted** — that is the separate FR-39 (Wave 4 change: the Final
  21% package bundled the single migration into FR-02; with TWO
  migrations and an undecided channel, the authorization is split
  out so it is never granted by accident).
- **FR-02, FR-03, and FR-39 are separate decisions.** FR-03 merges
  the docs branch `work/preflight-final-docs`; FR-02 merges the
  staged code sequence ending at `60e6e4e`; FR-39 authorizes applying
  BOTH migrations hosted via the chosen channel. Do not bundle them
  into one reply — hosted migrations, money, deployment, and lifting
  the hold are never one authorization.
- **FR-02 does NOT lift the hold.** FR-05 (lift the hosted
  financial-action hold) is a separate decision, only after
  FR-01, FR-19, FR-06, FR-07, FR-10, FR-11 are met and
  verified (see FR-27).
- **FR-04 (Pro $25/mo) is NOT required for this release.**
  It is required for the FR-01 hosted restore drill. Its
  wording must not imply PITR is included: PITR is a separate
  $100/mo add-on; Pro + 7-day PITR ≈ $125–130/mo (§23 R-10).
  The FR-04 reply formats are in the register
  (`FR-04: approve Pro $25/mo` / `FR-04: manual backup + local
  scratch only`).
- **Other decisions owed (not release blockers):** FR-01
  (hosted backup + restore), FR-05 (hold lift), FR-06
  (currency), FR-07 (credit notes), FR-10 (pilot terms), FR-11
  (price), FR-12 (first ERP), FR-13 (lead the 10 + 5
  interviews), FR-16 (session security), FR-30 (idempotency
  policy), FR-31 (retry ratification — with the "3 attempts"
  scoping gap noted in Wave 4), FR-32 (vendor leg), FR-33
  (repaired-PO signal), FR-38 (admin scope — §11 recommends (C)
  interim deferral), FR-40 (G-B2 corrective migration — prepared on
  `work/fr40-hotfix` @ `533d318`; the still-open apply-hosted half is
  FR-41, §27). Full text
  + reply formats: `FOUNDER_DECISION_REGISTER.md` (**40 open
  decisions, FR-01–FR-41, FR-25 closed** — FR-41 created by the GAPS
  workstream on `work/fr40-gaps`).

## §25 — Deployment stays a plan only

**Nothing in this package merges, deploys, publishes, spends,
or authorizes anything by itself. (Wave 4: FR-02/FR-03 were NOT
approved — founder 2026-11-23 ~14:33 PKT; release HOLD. This
package is the approval ask, not an approval.)** The sequences in §15–§18
are a plan: every step requires the founder approvals in §24
(FR-34, then FR-02 + FR-03), the scratch-reproduction
precondition (§15), the post-merge CI gate (§13), and the
operator checks named in each step. Production is unchanged
(`main` @ `23d622d`; Netlify `6b01eda00da4112d6b93b5c8`;
Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`); the hosted
denominators are unchanged (24 invoices, 15 exceptions / 9
open, 6 approvals, 2 memberships, 81 audit events;
INV-2026-207 open/undecided); $0 was spent in this program;
nothing was merged or deployed. If the founder declines or
defers, nothing changes: production keeps running RC-3, the
candidates stay on their branches, the hold stays in force,
INV-2026-207 stays open. No cost, no cleanup, no partial state.

## §26 — The P9 step-7 port disclosure

The final tree contains one integration step that is NOT one of
the three named merges (P6, P7, P10): the P9 step-7 port
(commit `db595c5`).

**What it is:** 6 scripts-only files from
`work/21pct-p9-backup` @ `d4f2826` (same merge-base `d17a9c7`,
patch applied cleanly), in two commits: the port commit
`db595c5` adds 3 new files (`scripts/db-apply-app-role-grants.sql`,
`scripts/verify_restored_rls.py`,
`scripts/tests/test_verify_restored_rls.sh`), and the wiring
follow-up `ae0e757` modifies 3 drill scripts
(`scripts/backup-drill.sh`, `scripts/restore-drill.sh`,
`scripts/pg-tools.sh` — the `apply_app_role_grants` wiring).
No application code, no migration, no config, no workflow
changed in the port.

**Why it is in the tree:** the drill scripts in `df333b8` had
no step 7 at all. Without the port, the Phase 14 backup/restore
drill could not run its RLS verification, and the exact G-15
failure mode P9 found — `pg_restore --no-owner --no-privileges`
does not restore GRANTs, so the restored DB had 0 table ACLs and
the app role got `permission denied` on every query while all
superuser-only checks passed — was untestable on the final tree.
The port is integration, not scope creep: it makes the required
verification possible. Red/green verified by P9's own test
(verifier FAILS naming grants on a grant-less restore, PASSES
after grants, idempotent — 3/3).

**The staging miss (recorded, not hidden):** the wiring edits
were left unstaged in `db595c5` and fixed by the follow-up
commit `ae0e757` (55 lines, no content change vs the drilled
tree). The drill was re-run on the final tree (§11, logs 04/05),
so the battery evidence is on exactly `ae0e757`, not on the
pre-wiring tree.

**Release-sequence consequence:** the port is reproduced in the
release as step 10 of §15 (a patch application, not a merge),
and the wiring follow-up as step 11. The scratch reproduction
precondition (§15) must reproduce both steps exactly — the
final tree gate (`a61139be…`) is what proves it.

---

## §27 — Package H: standalone FR-40 security hotfix approval package (COMPLETE)

**Status: AWAITING FOUNDER APPROVAL — nothing here merges, deploys, publishes,
or spends anything. The hotfix stays local-only until FR-41 (a) + the FR-39
channel are both given. Deployment stays a plan only (see §27.8).**
**Strategy recommendation:** `docs/project/FR40_RELEASE_STRATEGY.md` (Strategy A
recommended as the safer approach, conditional on these two authorizations).
**Executable steps:** `docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md`, Path H
(§H1–§H7). This section is the approval record; the runbook is the execution
record. If they disagree, the runbook governs execution and the disagreement is
reported to the coordinator.

### §27.1 — Exact identity

| Item | Value |
|---|---|
| Candidate branch (file source) | `work/fr40-final` @ `5c5779746b55c82b63b19f0c9ab8eccc609773f1` (`5c57797`), tree `3c07117b089ec99ddc58fbe88ed01441419420d4` |
| **Battery-verified final candidate (Wave 4)** | `work/fr40-final` @ `4d21cadcbaec4612cf1650f51052d8eb794df227` (`4d21cad`), tree `e4ba3cde0f36648cdbddeaa3a584887b6dddc58a` — the tree the mandatory final battery ran on (API 511/3/0, web 145/145, E2E 57/57, Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN; `FINAL_INTEGRATION_RECORD.md` §5–§6). The file source above is what the operator pastes/checks/cherry-picks; the battery-verified tree is what was tested. Branch tip `307c548` / `e6030d7f…` adds ONLY the integration record (docs-only). The three trees differ ONLY in docs. |
| Parent chain | `60e6e4e` → `533d318` (hotfix commit) → `3295b14` (GAPS2) → `5c57797` (carriage) → `4d21cad` (runbook reconciliation — battery tree) → `307c548` (record only). The hotfix content descends from the broader release tree — this does NOT make the hotfix a merge of the broader release. |
| Migration file | `supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql` (54 lines) |
| Migration sha256 | `f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481` |
| Registration (all four lists, hotfix branch) | `scripts/db-migrate.sh:23`, `scripts/migrate-ci.py:36`, `scripts/validate-hosted-supabase.sh:73`, `apps/api/tests/integration/conftest.py:122` (apply) + `:143` (record) |
| Standalone repo tree (scratch, uncommitted) | `d0df86b99aaf96ac22c43ae8033b75c51ef26256` — SUPERSEDED (Wave 3 FINAL): the hotfix content now lives on the real branch `work/fr40-final` @ `5c57797` (chain `60e6e4e` → `533d318` → `3295b14` → `5c57797`). Do NOT use the scratch tree. The earlier hash `e272e342…` is VOID (buggy first resolution) — never cite it. |
| Base production | `main` @ `23d622d`; Netlify `6b01eda00da4112d6b93b5c8`; Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`; hold ACTIVE |
| Full hotfix package | `docs/project/FR40_SECURITY_HOTFIX_PACKAGE.md` (538 lines on `work/fr40-finaldocs` — 479 on `work/fr40-hotfix`, + Wave 4 addendum — carried to `work/fr40-final` @ `5c57797` and updated in place here) + `FR40_FUNCTION_PRIVILEGE_AUDIT.md` (238 lines, + Wave 4 §7) + `FR40_MIGRATION_TEST_REPORT.md` (263 lines, + Wave 4 §9) |

### §27.2 — The finding (HIGH confidence, G-B2)

`public.auth_user_by_id(p_id uuid)` — SECURITY DEFINER, owner `postgres`,
returns `(id, email)` from `auth.users` for an exact UUID — carries EXECUTE for
`anon` and `authenticated` on the hosted pilot, proacl verified read-only
2026-11-23: `{postgres, anon, authenticated, service_role, ap_invoice_app}`.
With the anon key published in the hosted site's JS bundle, any unauthenticated
caller can resolve the email of any UUID they know (one email per call, no dump,
no password data). The end-to-end anonymous RPC call was NOT executed by any
workstream (no authorization for a live-function invocation through
unauthenticated endpoints); exploitability is not claimed as demonstrated. The
grant itself is the verified HIGH-confidence finding. Full evidence:
`FR40_SECURITY_HOTFIX_PACKAGE.md` §1.

### §27.3 — The correction (exactly one function, exactly two roles)

- `REVOKE ALL ON FUNCTION public.auth_user_by_id(uuid) FROM anon` (guarded: only
  if the role exists — keeps the migration runnable on plain local Postgres).
- `REVOKE ALL ON FUNCTION public.auth_user_by_id(uuid) FROM authenticated`
  (same guard).
- Deliberately NOT changed: `service_role` keeps EXECUTE (bypasses RLS by
  design; its key is never shipped to a browser); `ap_invoice_app` keeps EXECUTE
  (the only intended caller, stub path only); no PUBLIC revoke (already 0); no
  SECURITY DEFINER / search_path / ownership change; no schema move; no `ALTER
  DEFAULT PRIVILEGES`. No other function is touched. `20261115130000` itself is
  NOT edited (already applied hosted; repo rule: add a new migration).

### §27.4 — Dependency evidence (why this is independently deployable)

- **Hosted app never calls the function.** The only production caller in
  `apps/api/src` (all trees checked) is `api/deps.py::_load_user`, stub-provider
  path only (calls it only when the token carries no email). `render.yaml`:
  `AUTH_PROVIDER` = `supabase` — the hosted email comes from the verified token.
  No caller in the web app, MCP server, RLS policies, or Supabase Auth. Logout /
  token refresh have no server endpoint at all (supabase-js client operations).
- **No dependency on the unapplied migrations.** The file references only
  `public.auth_user_by_id(uuid)` (zero references to `membership_for_user`).
  `auth_user_by_id` exists hosted (created 2026-11-15 by `20261115130000`).
  Proven on the current hosted state: scratch DB from exactly the 6 hosted
  migrations — fix applies, `membership_for_user` absent, anon refused after
  (hotfix log `06b-hosted-state-demo.log`). The header comment "applies cleanly
  after 20261123120001" is a sequencing note, NOT a dependency.
- **No code change.** One additive SQL migration. Old backend (`804e36f`) and new
  candidate (`60e6e4e`) both work identically with or without it.
- **Test evidence:** full API suite **510 passed / 3 skipped / 0 failed** on
  `533d318` (23:43); FR-40 suite **10/10** (RED→GREEN proacl, idempotent); E2E
  auth specs **17/17** (clean re-run); **10/10** on the resolved standalone tree
  `d0df86b9…` (runbook log `03` — that tree is SUPERSEDED, Wave 3 FINAL; the
  mandatory final battery on the exact final tree is in
  `FINAL_INTEGRATION_RECORD.md`). Full 57/57 E2E was NOT re-run on `533d318`
  (only the 3 auth specs) — immaterial for this package (no code ships);
  material for any future FR-02 tree that includes the fix (runbook §H6).
- **Backout is one statement** (§27.6). No data is modified, so no backup/restore
  is required. The standing hosted backup gate (FR-01) is unaffected either way.

### §27.5 — Application steps (summary — the runbook Path H governs execution)

1. Founder gives FR-41 (a) + the FR-39 channel (scoped to `02` only) — §27.7.
2. Operator (founder-held credentials, session as `postgres`) verifies the file
   sha256 (`f92eceea…`) and the hosted preflight (project ref
   `aizmwpvdherbyuznpzur`; 6 migrations applied; `02` absent; proacl is the
   5-grantee set).
3. Apply via SQL Editor (Option A): paste the entire file, run, confirm success.
4. Record the tracking row:
   `INSERT INTO public.schema_migrations (filename) VALUES
   ('20261123120002_auth_user_by_id_revoke_anon.sql') ON CONFLICT DO NOTHING;`
5. Verify: proacl read-back must be exactly
   `{postgres, ap_invoice_app, service_role}`; tracking row present; `/health`
   still `v1+v2-applied` (**UNCHANGED — this is the expected value on Path H**);
   pilot login → `/auth/me` 200 → one read-only API call, no `permission denied`,
   no new 500s; counts before == after; audit events grown by zero.
6. Record date, channel, sha256, pre/post proacl, `/health`, smoke result in the
   execution ledger and `PLAN.md`. Close G-B2 in the gap register only after all
   checks pass.
7. **NO merge, NO Render redeploy, NO Netlify publish, NO spend.** Repo
   reconciliation (§27.9) is separate.

### §27.6 — Backout

```sql
-- As postgres, through the same channel:
GRANT EXECUTE ON FUNCTION public.auth_user_by_id(uuid) TO anon, authenticated;
DELETE FROM public.schema_migrations
WHERE filename = '20261123120002_auth_user_by_id_revoke_anon.sql';
```

Back out **only** if a legitimate caller is discovered failing with `permission
denied for function auth_user_by_id` (none is known). Backout restores the
pre-fix ACL byte-for-byte — **it restores the vulnerability**. If the migration
itself fails mid-apply, the ACL is unchanged (revokes are atomic per statement)
— re-run the file; it is idempotent.

### §27.7 — Required founder approvals (exact one-line wordings, separate)

| # | Decision | Exact reply |
|---|---|---|
| 1 | FR-41 — Standalone hotfix application | `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` (or `(b) with the FR-02 release` / `(c) decline, accepted risk`) |
| 2 | FR-39 — Channel, Path H scope (`02` only) | `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check` |

FR-41 (b) is a deferral to the broader release, not a Path H authorization — if
(b) is given, execute neither path as written; a new canonical tree (`60e6e4e` +
`02`) must be built and verified first. FR-41 does NOT authorize FR-02, FR-03,
FR-39's broader scope, FR-05 (hold lift), any deploy, publish, spend, or
production data change.

### §27.8 — This package authorizes nothing by itself

**Nothing in §27 merges, deploys, publishes, spends, or authorizes anything by
itself.** It is the approval ask, not an approval. The hotfix stays local-only
until both approvals in §27.7 are given. If the founder declines or defers,
nothing changes: production keeps running RC-3, the oracle stays live (record
the accepted risk with a date if (c)), the hold stays in force, $0 is spent.

### §27.9 — Repo reconciliation (separate authorization — not part of this package)

Applying the migration hosted without merging it leaves repo/hosted drift.
Reconciliation options (coordinator decides; neither is authorized by FR-41):
(a) cherry-pick `5c57797` onto `main` (the old resolved tree `d0df86b9…` is
SUPERSEDED, Wave 3 FINAL — recompute the expected tree at execution time;
commit with `[skip netlify]`; post-merge CI on the merge SHA is a hard
gate); or (b) defer to a new FR-02 tree (`60e6e4e` + `02`, full-battery
confirmation required — full 57/57 E2E has NOT been run on any `60e6e4e`+`02`
tree). **NEVER `git merge work/fr40-hotfix` or `work/fr40-final` into `main`** — it would merge the
entire broader release (~118 commits) under the guise of a hotfix.

---

## §28 — Wave 4 addendum (FINALDOCS, 2026-11-24)

**Branch:** `work/fr40-finaldocs`. This section is the Wave 4 change
record for this package (plus the header box, §0, §24 FR-03 row, and
§27.1 edits above). §§1–§27 are the Wave 3 FINAL record, unchanged
except as noted. The two-package structure is unchanged: **Package H
(§27) + Package R (§§1–§26)**.

### What Wave 4 changed

- **Package H candidate now states all three SHAs:** battery-verified
  `4d21cad` / `e4ba3cde…`; file source `5c57797` / `3c07117b…`;
  branch tip `307c548` / `e6030d7f…` (docs-only). The operator never
  has to guess which SHA is the tested one.
- **Package H evidence is now the full battery:** API 511/3/0 on the
  exact tree, E2E 57/57 full suite, Docker + drills PASS, Phase 16
  rollback RED→GREEN→RED→GREEN, npm audit BLOCKED.
  (`FINAL_TEST_VERIFICATION.md` §11; `FINAL_INTEGRATION_RECORD.md`.)
- **FR-03 now names this branch** (`work/fr40-finaldocs`); the tip
  SHA is recorded in `NEXT_SESSION_HANDOFF.md` §1 and the Wave 4
  coordinator delivery.
- **Decision batches** are in `FOUNDER_DECISION_REGISTER.md` §1A
  (Batch A dominates immediate release preparation; Batch B before
  real customer data; Batch C commercial/future). Recommendations
  are not approvals.
- **Operator checklist:** `FINAL_RELEASE_APPROVAL_CHECKLIST.md`
  (one concise checklist). **Draft final report:**
  `DRAFT_ACCELERATED_COMPLETION_REPORT.md` (16 items, two separate
  verdicts).

### What Wave 4 did NOT change

- **Both verdicts stay NO-GO.** Package H: FR-41 (a) + FR-39 channel
  outstanding. Package R: FR-02/FR-03/FR-39/FR-34 outstanding,
  hosted CI never run, credits not freshly verified.
- No test was re-run, no code or migration was changed, nothing was
  merged, deployed, published, or spent ($0). Production is
  unchanged (`main` @ `23d622d`; hold ACTIVE).
- §§1–§26 (Package R) still describe the broader release on
  `60e6e4e`; the `ae0e757`-era inline corrections in those sections
  are historical and are NOT re-edited — the runbook is the
  operator's source where they conflict (runbook Appendix A).
