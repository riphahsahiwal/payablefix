# PayableFix — Final Release Approval Package ("Final 24%" program)

**Date:** 2026-11-22. **Status: AWAITING FOUNDER APPROVAL — nothing
here merges, deploys, publishes, or spends anything.**
**Base:** `main` @ `23d622d` (RC-3, production head).
**Production (unchanged):** Netlify deploy
`6b01eda00da4112d6b93b5c8` @ `23d622d`; Render deploy
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (backend `804e36f`).
**Rollback targets are those two deploys — do not overwrite them
until the release is recorded complete.**

Companions: `FINAL_MASTER_COMPLETION_REPORT.md`,
`FINAL_COMPLETION_SCORECARD.md` (79%),
`FINAL_REMAINING_GAPS.md`, `CI_GATE_24PCT.md`,
`RELEASE_SEQUENCE_24PCT.md`, `FOUNDER_DECISION_REGISTER.md`
(FR-02, FR-03).

## The candidates (exact identity)

| | Candidate A (code) | Candidate B (docs) |
|---|---|---|
| Branch | `work/24pct-c11e-po-normalization` | `work/24pct-docs-integration` |
| Head | `d17a9c7` | `9b80d9f` |
| Full SHA | `d17a9c71d858b5c41ed6ea3b9387e592e91c289b` | `9b80d9fdce0235dab8aaa7987b44e72a60f56a5c` |
| Tree | `76ff91b12fa5b316319d9da94f428d12d0c44254` | `88fb973a76a130b81b0ca90d54297c318c0fd962` |
| Diff vs `main` | 133 files, +16,346/−592 (from `8dcb9a9` via ENG `f30a24e`) | 82 files, +19,871/−260, docs-only except 2 draft workflow files |
| Supersedes | `rc/27pct-code-candidate-a` @ `8dcb9a9` (tree `7936da8c`) | `rc/27pct-docs-candidate` @ `0b51182` (tree `4461c942`) |

**Combined verification tree** (verification-only, NOT a release
candidate by itself): `work/24pct-final-combined` @ `53c7d3b`,
tree `c18a1ff63015a38852dc8c886245d7fe8518ee52` — Candidate B
merged first (clean), then Candidate A (6 doc/workflow
conflicts, no application code, resolved by hand; ADR-0008
forward reference from the docs integration now resolved —
file present, `docs/adr/README.md` carries the ADR-008 row).
App code on the combined tree is byte-identical to Candidate A.

**Merge order for the release: B first, then A.** (Docs land
first with `[skip netlify]` and no publish; code merges second
as the release merge without the marker — message only; the
tree is unaffected by the marker. See
`RELEASE_PROCEDURE_21PCT.md` §1.3 for why the tested tree's
merge messages must NOT be copied verbatim.)

**The merge, CI, rollback, and smoke procedures in this
package are superseded by `RELEASE_PROCEDURE_21PCT.md`
(Phase 5, 2026-11-23).** That document is the authoritative
procedure: exact merge commands with the six conflict
resolutions (§1), CI triggers per step (§1.6), the Netlify-lock
evidence status and founder-side re-verification check (§1.1),
the corrected two-revert Git recovery (§2, proven by
experiment), and the smoke safety audit + corrected smoke
procedure (§3). The summary below is kept for the approval
record; where it differs from that document, that document
governs. In particular: a single `git revert -m 1` does NOT
restore the pre-release tree for this two-merge release —
§2.2 (revert A, then B, with tree-hash checks) is the correct
recovery.

## Verification evidence (combined tree `53c7d3b`, fresh runs)

| Check | Result |
|---|---|
| Full API suite | **463 passed / 2 skipped / 0 failed** (875 s, exit 0) |
| Web vitest / tsc / ESLint / build | **145/145**, exit 0, exit 0, exit 0 (11/11 pages) |
| E2E (canonical `make e2e`, ports free) | **57/57, single clean run, 15.3 min** |
| ruff / format / mypy | clean / 93 files / clean (42 files) |
| CI secret-scan grep | 0 matches |
| pip-audit | 0 vulnerabilities |
| Docker (buildah) | image `a8492d11e4e1…`; fail-closed exit 1 + guard; `/health` ok, db up, exact migration; role `('ap_invoice_app', False, False)` |
| Backup drill / restore drill | exit 0 / exit 0 (restore 4 s, 21 tables, audit intact 137 + 0) |

Logs: `~/workspace/24pct-final-logs/` (`api-full.log`,
`vitest.log`, `tsc.log`, `eslint.log`, `web-build.log`,
`e2e-full.log`, `ruff*.log`, `mypy.log`, `secret-scan.log`,
`pip-audit.log`, `docker-build*.log`, `docker-failclosed.log`,
`docker-health.json`, `docker-role.log`, `backup-drill.log`,
`restore-drill.log`).

## CI requirements + post-merge gate

**No GitHub Actions run exists on any combined candidate.**
Branch pushes trigger nothing (`push` is main-only); the only
trigger that would reach a candidate is a PR, and a PR would
build an unapproved Netlify deploy preview — none was created.
GitHub Actions is NOT billing-blocked for this repo (CI run
45000173314 success). Post-merge CI is therefore the first
hosted-CI run of the tree and is a **hard gate before any
deploy** (`CI_GATE_24PCT.md` §6):

1. Merge B, then A, each with a merge commit (never squash,
   never fast-forward); verify tree-equality after each merge
   (B merge tree == `88fb973a…`; A merge tree == `2cee1781…`;
   final tree == `c18a1ff6…` — see `RELEASE_PROCEDURE_21PCT.md`
   §1.2–§1.4 for the exact commands, the six conflict
   resolutions, and the fresh reproducibility verification).
   The A merge message must NOT contain `[skip netlify]`
   (message only — the tree is unaffected).
2. Wait for the push-triggered runs **on the merge SHA**: CI
   (all 5 jobs: API, Web, Secret scan, Dependency audit, E2E
   smoke) + Docker smoke (real image build + actual start +
   `/health` + restricted-role check + `render-blueprint` job,
   which arrives with Candidate B). Any failure or any tree
   mismatch = NO-GO: stop, report, do not deploy.
   **Before any merge, the founder re-verifies the Netlify
   auto-publishing lock in the dashboard** ("Auto Publishing
   Locked" badge on deploy `6b01eda00da4112d6b93b5c8`) —
   `RELEASE_PROCEDURE_21PCT.md` §1.1. Last verified
   observation was 2026-11-21, NOT freshly re-verified from
   this environment; `[skip netlify]` is not a substitute for
   the lock.
3. Only then: pre-deployment checks (`RELEASE_SEQUENCE_24PCT.md`
   §4 — Render service identity, env vars unchanged, fresh
   Netlify balance read, CORS allow-list noted, tree frozen).

## Deployment sequence (exact order — do not reorder)

1. **Render redeploy FIRST** (backend before frontend):
   redeploy the `payablefix` service from the merged `main`
   head; wait for Live; verify `/health` =
   `{"status":"ok","db":"up","schema_version":"v1+v2-applied",
   "llm_provider":"none","erp_adapter":"mock"}` (note: the
   local healthy check reports the exact migration filename
   `20261115130001_fix_auth_uid_empty_claims.sql`; the hosted
   `/health` reports `v1+v2-applied` — both are the same
   schema state, different formats). Read-only smoke: bogus
   login → 403 `FORBIDDEN` "Password login is disabled". If
   this step fails: **do not publish the frontend** — roll the
   backend back first.
2. **Netlify publish SECOND** (frontend after verified backend):
   manual dashboard publish of the built deploy for the merged
   `main` head (auto-publishing stays LOCKED). Confirm the build
   log shows "Using Next.js Runtime" and the Functions page
   lists functions — 0 functions means the runtime missed again:
   stop, do not call the release done.
3. **Post-deployment smoke** (hosted, read-only): run
   `RELEASE_PROCEDURE_21PCT.md` §3.2 in order — site + `/login`
   contain the tagline; `/health` re-checked; bogus login 403
   (with its disclosed log-line side effect — no audit event,
   §3.1); CORS preflight from the production origin 200 and
   refused from an unrelated origin; CSP headers on `/login`;
   signed-in reads + approval dialog closed without
   submitting; SELECT-only count verification before and after
   (no production rows created, modified, or deleted by this
   release); audit chain re-verified with zero new events.
   Financial-action hold stays in force; INV-2026-207
   untouched. Uploads, decisions, rematching, postings,
   corrections, and rate-limit probes are NOT in release smoke.
4. **Record and close:** update `RELEASE_CHECKLIST.md`
   rollback targets to the new deploy IDs; record merge SHA,
   tree hash, CI run IDs + conclusions, Docker smoke run ID,
   Render deploy ID, Netlify deploy ID + publish time, credit
   balance before/after, smoke results, in the execution ledger.

## Credits

- Last verified balance: **192.8/300** (2026-11-22 00:42 PKT,
  period Nov 15 – Dec 14, 2026). **NOT freshly verified in
  this program** (no Netlify CLI in env) — re-read the balance
  in the Netlify dashboard immediately before publishing.
- One publish costs a flat **15 credits** → projected
  **~177.8** after this publish. The projection is arithmetic,
  not a verified balance. If the fresh balance would not stay
  above zero after the publish, stop and tell the founder —
  do not publish.
- The docs merge (B) costs 0 credits (commit message carries
  `[skip netlify]`). The code merge (A) must NOT carry the
  marker, or Netlify skips that push's build and there is
  nothing to publish.

## Rollback targets (before the release)

| Layer | Rollback target | How |
|---|---|---|
| Web (Netlify) | Deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` | Publish that deploy again from the dashboard (no code change, no new build). |
| API (Render) | Deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` | Redeploy that prior Render deploy from the dashboard. |
| Git (merged, not yet deployed) | `git revert -m 1 <A-merge-sha>` FIRST, then `git revert -m 1 <B-merge-sha>` on main (most recent merge first — see `RELEASE_PROCEDURE_21PCT.md` §2) | Reverting only one merge does NOT restore the pre-release tree (proven: reverting A alone leaves all 82 of B's files, tree `88fb973a…`). After both reverts, verify `git rev-parse HEAD^{tree}` == `78316c03…` and `git diff 23d622d HEAD` empty. Wrong order (B first) conflicts on 5 files. |
| Database | None — no migration in this release | Nothing to roll back. |

**Irreversible operations:** none in the release itself, except
the 15 Netlify credits once published (not refunded if the
publish is later rolled back). No data deletion, no migration,
no schema change, no secret rotation, no hosted financial
action, no customer contact.

## The 15 approval questions (§26)

**Q1 — What exactly is being released?**
Two candidates, merged in order: Candidate B (docs-only,
`9b80d9f`) then Candidate A (code, `d17a9c7`). Candidate A is
the OPEN-1 Option A code candidate `8dcb9a9` plus the
SEC/AUTH/ERP/BACKUP/FRONT merges and the §16 engineering fixes
(C-01, C-05, C-06, C-08, C-15, C-16/B-08, N-04, B-04, C-07
remainder, N-06 O-2/O-3, C-10, C-12+N-05, C-13, C-04, C-11
code parts, C-09 mechanism, C-03/#3, B-05 log half, D-15/E-08/
C-03#9 prep) plus the C-11(e) PO-normalization guard.
Candidate B is the docs candidate `0b51182` plus the
precondition patch, the GAP/FOUNDER/CUSTOMER/DOCS/CI merges,
and the CI gate + release sequence.

**Q2 — Which exact commits must the approval name?**
`d17a9c7` (Candidate A) and `9b80d9f` (Candidate B) — not
"the candidate", not `8dcb9a9`, not `0b51182`, not the combined
tree `53c7d3b` (verification-only). A generic "ship it" does
not authorise this release.

**Q3 — What changed since the last release (RC-3)?**
Backend: 4 SEC security fixes, ERP lock-timeout + failure
recording + adapter interface, reliability fixes (pool
starvation, upload pre-check, settings validation, 422
handler, audit payloads, audit events), OCR recall 1.0 +
PO guard. Frontend: 4 fixes (variance cents, negative-zero
money, search scope, approvals truncation) + session-expiry
and session-security specs. Docs: full reconciliation +
commercial/compliance/ops kit + founder register + CI gate +
release sequence. Database: **no migrations, no schema
change, no RLS change** — the hosted Supabase project is not
touched by this release at all.

**Q4 — Is the verification evidence fresh and on the exact
tree?** Yes — the full §22 battery was run fresh on the
combined tree `53c7d3b` (table above; logs in
`~/workspace/24pct-final-logs/`). App code on the combined
tree is byte-identical to Candidate A, so the code evidence
transfers to `d17a9c7` exactly; the docs evidence transfers
to `9b80d9f` except the 6 hand-resolved doc/workflow
conflicts, which are recorded in the merge commit message.

**Q5 — Has hosted CI run on this tree?** No — and it cannot
run pre-merge without violating a boundary (see "CI
requirements" above). Post-merge CI on the exact new `main`
head is a hard gate before any deploy. Never claim CI ran on
these candidates.

**Q6 — What is the deploy order, and why?**
Render first, verify, then Netlify. A new frontend talking to
a broken backend is strictly worse than the old frontend
talking to a broken backend. Do not reorder.

**Q7 — What does it cost?** $0 money. 15 Netlify credits for
the one publish (192.8 → ~177.8 projected; balance NOT
freshly verified — re-read it first). The docs merge costs 0
credits. No other spend.

**Q8 — How do we roll back?** Netlify: re-publish
`6b01eda00da4112d6b93b5c8` @ `23d622d` (the RC-3 production
deploy). Render: re-redeploy `dep-dc0jj5m1egvs7385fp1g` @
`804e36f`. Git (pre-deploy): revert the A merge first, then
the B merge (`RELEASE_PROCEDURE_21PCT.md` §2.2) — a single
revert does NOT restore the pre-release tree for this
two-merge release. Database: nothing to roll back (no
migration). (Note: the pre-RC-3 deploys — Netlify
`6aff0d1555d969c8b6281fa1` @ `e79a952`, Render
`dep-dbvgqaks728c73e54bb0` @ `e79a952` — are one generation
older; rolling back to them would also undo RC-3. See
`RELEASE_PROCEDURE_21PCT.md` §2.4 for the discrepancy flag.)

**Q9 — What is NOT included in this release?** No hosted
backup or restore (FR-01/FR-04 still owed). No real ERP
provider (mock only). No hosted OCR enablement (FR-26 owed).
No price, no pilot terms, no interviews, no real customer
data, no hosted financial-action hold lift (FR-05 owed). No
genuine-correction workflow for approved invoices (N-01 owed).
No coverage-gate enforcement (C-09, founder floor owed). No
production Supabase change of any kind.

**Q10 — What are the known open defects and risks?**
C-09 (coverage gate not enforced), N-06 O-1 (Idempotency-Key
advisory only), B-05 (monitoring best-effort, no 1-week log),
B-07/C-17 (docker-smoke trigger fixed in draft only, never
run in CI), C-07 remainder (retry policy unratified), no JWT
revocation, no HttpOnly/SSR, hosted session expiry
unverified, `localhost:8000` removed from the production CSP
but the hosted CSP itself was not re-read (B-11). None blocks
this release; all are tracked in `FINAL_REMAINING_GAPS.md`.

**Q11 — Does this release authorize real customer data, real
invoices, or real money?** No. The hosted financial-action
hold stays in force until FR-05 is separately answered. The
demo stays synthetic-only, two pilot users, mock ERP. The
release ships fixed code; permission to use it on real data
is a separate ladder (scorecard "Readiness is not
permission").

**Q12 — What happens if the founder declines or defers?**
Nothing changes: production keeps running RC-3 (`23d622d` /
`804e36f`), the candidates stay on their branches, the hold
stays in force, INV-2026-207 stays open and undecided. No
cost, no cleanup, no partial state.

**Q13 — What is the combined tree `53c7d3b`, and can it be
released as-is?** It is the verification tree (B merged, then
A, on top of `main`), built only to prove the two candidates
compose and pass the battery together. It is NOT a release
candidate: releasing it would merge the FINAL_* deliverables
and the verification-only merge commits. The release merges B
then A separately, each with its own merge commit and
tree-equality check.

**Q14 — What must be verified after the merge, before any
deploy?** Post-merge CI green on the merge SHA (CI 5 jobs +
Docker smoke) + tree-equality; then the pre-deployment checks
(Render service identity, env vars unchanged, fresh Netlify
balance, CORS allow-list, tree frozen). Any failure = NO-GO.

**Q15 — What is the exact approval wording?**
Two one-line replies (one per candidate, per the standing
rule — never bundled):
`FR-02: approve merge + deploy of d17a9c7` and
`FR-03: approve merge of 9b80d9f; vehicle = candidate (PR #6 superseded)`.
Each names its exact commit. (PR #8 and the session-expiry
tests are already merged into Candidate A — they are not
separate approvals any more. PR #6's fate is decided by the
FR-03 vehicle choice.)
