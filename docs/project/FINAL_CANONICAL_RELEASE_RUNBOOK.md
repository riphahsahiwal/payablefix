# PayableFix — Canonical Release Runbook (FINAL)

**Status:** EXECUTABLE RUNBOOK — the single current source for release execution.
**Date:** 2026-11-23 (Wave 3 FINAL reconciliation 2026-11-24). **Branch:** `work/fr40-final` (from `work/fr40-gaps2`
@ `3295b14`, carriage commit `5c57797`; the docs line was carried from `work/fr40-runbook`
@ `d30157b`, which merged `work/fr40-gaps` @ `8f4ca03` as `b7d2332`).
**Supersedes as the operator's source:** every earlier release procedure, sequence,
and approval package section that describes a different SHA, tree, migration set,
health expectation, merge sequence, CI gate, publish step, or rollback — including
`RELEASE_PROCEDURE_21PCT.md`, `RELEASE_SEQUENCE_24PCT.md`, and the `ae0e757`-era
sections of `FINAL_RELEASE_APPROVAL_PACKAGE.md` (which remains the approval record;
this runbook is the execution record). Old reports remain for history; **do not
execute from them**.

> **Wave 3 FINAL reconciliation (2026-11-24, `work/fr40-final`):** Path H now
> points at the file source `5c57797` (tree `3c07117b…`) — the carriage
> commit that carries the docs-line files from `work/fr40-runbook` @ `d30157b`
> (chain `60e6e4e` → `533d318` → `3295b14` → `5c57797`). The scratch
> cherry-pick tree `d0df86b9…` is SUPERSEDED by this real commit chain — do
> not use it. MIG4-01 is RESOLVED on the hotfix tree (GAPS2 allowlist fix:
> `02` accepted, `01` rejected). FR-03 must name the Wave 4 docs branch tip
> SHA — that branch is NOT YET BUILT (TBD-pending-Wave-4). Both verdicts stay
> NO-GO. The battery-verified final candidate tip SHA/tree is recorded in
> `FINAL_INTEGRATION_RECORD.md` (this runbook cannot name its own future tip
> SHA; the record is the authority for the tip).
>
> **Wave 4 FINALDOCS (2026-11-24, `work/fr40-finaldocs` — this branch):**
> Path H now states all three SHAs wherever it names the candidate, so the
> operator never has to guess which SHA is the tested one:
> **battery-verified candidate `4d21cad` / tree `e4ba3cde…`** (the tree the
> mandatory final battery ran on); **file source `5c57797` / tree
> `3c07117b…`** (the carriage commit — what the runbook's Path H steps
> paste, check, and cherry-pick, because a runbook cannot name its own
> future SHA); **branch tip `307c548` / tree `e6030d7f…`** (adds ONLY
> `FINAL_INTEGRATION_RECORD.md`, docs-only). The three trees differ ONLY
> in docs. FR-03 now names this branch, `work/fr40-finaldocs`; the tip
> SHA is recorded in `NEXT_SESSION_HANDOFF.md` §1 and the Wave 4
> coordinator delivery. Both verdicts stay NO-GO.
>
> **Path H corrections (2026-11-24, `work/fr40-pathh-corrections`):** the three Path H SHAs are separated everywhere — battery-verified `4d21cad` / `e4ba3cde…` (tested), file source `5c57797` / `3c07117b…` (paste/check/cherry-pick the file bytes), branch tip `307c548` / `e6030d7f…` (docs-only record). The old §H2 step 3 check (`git rev-parse work/fr40-final` must be `5c57797…`) was WRONG — a branch name resolves to its tip (`307c548`), never to the file-source commit — and is VOID. **FR-41 (a) + FR-39 (Path H scope) were GIVEN 2026-11-24 ~06:29 PKT** (exact wordings in §H2) — Path H is authorized for execution; Path R remains NO-GO. §H5 re-grant is now restricted (separate explicit authorization only). Running Path H first INVALIDATES Path R as written — see §R11; do not run Path R unchanged after Path H.

> **Final combined sequence (2026-11-24, T4, `work/finalunblock-finaldocs`): §F governs execution.** Path R as written (§R1–§R10, the `60e6e4e` staged sequence) is superseded for execution — §F states the two-merge sequence, the 2-revert rollback, and the corrected FR-02/FR-03 wordings. Path H stays EXECUTED (do not re-execute; do not re-apply `02`).

**Nothing in this runbook merges, deploys, publishes, spends, or authorizes anything
by itself.** Every step requires the founder approvals named in its own path
section. Production is unchanged (`main` @ `23d622d`) until a path is executed
under its approvals. The financial-action hold stays in force throughout both
paths. $0 has been spent in this program.

**How to use this runbook under pressure:** (1) Read §0 and pick exactly ONE path.
(2) Execute ONLY that path's sections, in order. (3) At every STOP condition, stop
— do not improvise, do not borrow a step from the other path. (4) Values are
per-path: a SHA, tree, migration file, health value, or rollback that is true for
one path is NEVER true for the other. Any value in this runbook that contradicts
another document is resolved in favour of this runbook; the contradiction is
listed in Appendix A.

---

## §F — Final combined release sequence (2026-11-24; GOVERNS execution)

**Status: this section supersedes §R1–§R10 (Path R as written) for execution.**
Path R as written reproduces the superseded `60e6e4e` tree and must NOT be
executed. §R1–§R10 below remain as the historical record of Path R as written
on that tree; where they contradict this section, this section governs. §R11's
H-then-R analysis is discharged by the integrated tree below — its "Exact final
release tree: None exists yet" is closed by `949a5ba` (see the dated note in
§R11). Path H stays EXECUTED (do not re-execute; do not re-apply `02`).

| Item | Value |
|---|---|
| Application candidate (frozen) | `work/posthotfix-candidate` @ `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`, tree `72223e07d72a051e9c72adc928c40c4653e1e22b` — mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills PASS; npm audit BLOCKED |
| Documentation vehicle | `work/finalunblock-finaldocs` @ SHA per the coordinator's final release report (this branch; verify with `git rev-parse work/finalunblock-finaldocs` before merging). Supersedes `work/posthotfix-finaldocs` @ `e682fad` and `work/fr40-finaldocs` as the FR-03 vehicle. |
| Base | `main` @ `23d622d`, tree `78316c03435ee1f3596e6d9688a68fbd1fe0e468` |
| Combined rehearsal (proof only) | `work/finalunblock-combined` @ `04aa9ed747bbdad7d2cc16093ecba3f40b7adf88`, tree `f16d1d55ac2081e0f2bcf70e9b61360b5d400dd9` — app merge `37f2df5` then docs merge of `e682fad`, 29 conflicts, all docs-only. This tree is the rehearsal proof for the `e682fad` docs side, NOT the final tree: the docs tip has since moved to this branch, so the final combined tree is recomputed at execution (the app-merge tree stays `72223e07…`). |
| Post-release `/health` | `20261123120002_auth_user_by_id_revoke_anon.sql` (max applied filename); ledger 9 rows (6 baseline + `02` + `00` + `01`). `20261123120001…` is superseded and rejected by the monitoring allowlist. |
| Post-merge CI | 7 jobs, all `success` + `completed`, on the app-merge SHA: `ci.yml` `api`, `web`, `secrets`, `pip-audit`, `e2e-smoke`; `docker-smoke.yml` `docker-smoke`, `render-blueprint`. Verified against the combined-tree workflows, byte-identical to the candidate's (T1). No Migration job, no Docs job. Hosted CI has NEVER run. |
| Dependency risk | See `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` + `docs/security/OSV_FOLLOWUP_POSTCSS.md`. Updated residual risk (the addendum governs; T5 §6 is superseded): postcss@8.4.31 in the production closure carries 4 advisories (GHSA-6g55, GHSA-r28c, GHSA-qx2v, GHSA-fxqj; fixed 8.5.10–8.5.23), build-time-only with repo-owned-CSS exposure, no known runtime exploit path in this app; minimatch@10.2.6 GHSA-g3hv dev-only; tslib@2.8.1 clean; npm audit stays BLOCKED (never a PASS). No dependency upgrade into the frozen candidate. The founder accepts this statement for THIS release only. |

### §F.1 — Merge sequence (exactly two merges, in this order, no PR; checklist Gate 5)

1. **App merge FIRST (the triggering push).** `git merge --no-ff work/posthotfix-candidate -m "final: merge post-hotfix candidate work/posthotfix-candidate @ 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac"` — message must contain NEITHER `[skip netlify]` NOR `[skip ci]`. Verify `git rev-parse HEAD^{tree}` = `72223e07d72a051e9c72adc928c40c4653e1e22b` and `git diff 949a5ba HEAD` EMPTY. Record the merge SHA. `--no-ff` is mandatory: a fast-forward would put marked commit `949a5ba` itself on `main` and Netlify would skip the build. Docs-first breaks Gate 5: the app merge would then need docs-conflict resolution and the tree would NOT equal `72223e07…`.
2. **Build verification (before the docs merge).** Netlify builds exactly ONE production deploy for the app-merge push (the lock keeps it unpublished — 0 production-deploy credits while locked; only the manual publish costs 15). Operator confirms in the dashboard: a new deploy entry for `main` at the app-merge SHA (short SHA + exact message + timestamp); build log shows production context, `Using Next.js Runtime - v5.x.x`, `pnpm build` compiled successfully with the 11-route table; Functions page lists functions (count > 0 — 0 functions = STOP); the Published marker is STILL on `6b01eda00da4112d6b93b5c8` with the "Auto Publishing Locked" badge. Full operator checklist: `~/workspace/finalunblock-logs/t3-netlify/NETLIFY_BUILD_TRIGGER_CORRECTION.md` §4.
3. **Docs merge SECOND (must NOT trigger a build).** Only after step 2 passes: `git merge --no-ff work/finalunblock-finaldocs -m "final: merge docs work/finalunblock-finaldocs @ <SHA-from-final-release-report> (docs-only) [skip netlify]"` — SHA confirmed with `git rev-parse work/finalunblock-finaldocs` immediately before merging; if it does not equal the SHA in the final release report: STOP. Resolution is docs-only: verify `git diff <app-merge-SHA> HEAD -- apps supabase .github` EMPTY. Record the docs-merge SHA. After pushing, confirm NO new deploy entry appeared in Netlify (the token suppresses the build); if one did: STOP and report.
4. **No other push to `main`** between the app merge and the publish decision except the marked docs merge. Any unmarked push triggers a NEW production build of the then-current tree. Do NOT use dashboard "Trigger deploy" / "Retry deploy" as a substitute for the merge push, and do NOT unlock auto-publishing at any point.

### §F.2 — Rollback for the combined tree (exactly 2 reverts, docs first; checklist Gate 15)

Deploy rollback first (Netlify re-publish `6b01eda00da4112d6b93b5c8` @ `23d622d`; Render re-redeploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`; verify `/health` + smoke after each), then Git recovery on `main` as new revert commits (never rewrite history, never force-push), in this order:

```bash
git revert --no-edit -m 1 <docs-merge-SHA>   # most recent first
git revert --no-edit -m 1 <app-merge-SHA>    # then the app merge
```

Hard checks: after the docs revert, tree == `72223e07…`; after the app revert, tree == `78316c03…` and `git diff 23d622d HEAD` EMPTY. Proven in the T1 rehearsal (`~/workspace/finalunblock-logs/t1-combined-merge/rollback.log`): both reverts zero conflicts; wrong order (app merge first) conflicts on 51 files. **The FR-40 DB fix survives every Git/deployment rollback:** the `02` row stays in `schema_migrations` and `auth_user_by_id` stays restricted — DB state, not Git state. Re-grant ONLY on separate explicit founder authorization as an emergency (it restores the vulnerability). The 15-revert sequence in §R9 below is the historical recovery for the superseded `60e6e4e` tree only — do NOT execute it on the combined tree.

## §0 — Path selection (read first, pick one)

There are TWO candidate paths. They are not stages of one release and they must
never be mixed in one session.

| | **Path H — standalone FR-40 security hotfix** | **Path R — broader release** |
|---|---|---|
| What it ships | One SQL migration only. No code, no deploy, no publish. | The full release tree (code + 2 migrations + deploy + publish). |
| Candidate | `work/fr40-final` @ `4d21cad`, tree `e4ba3cde…` — **battery-verified** (file source `5c57797`, tree `3c07117b…`; branch tip `307c548`, docs-only — §H1) | `work/preflight-gate-g` @ `60e6e4e`, tree `d5db9edd…` |
| Migrations applied hosted | `20261123120002_auth_user_by_id_revoke_anon.sql` ONLY | `20261123120000_decider_membership_lookup.sql` + `20261123120001_membership_lookup_revoke_anon.sql`, in that order |
| Hosted migration count after | 7 applied (6 + `02`) | 8 applied (6 + `00` + `01`) |
| `/health` `schema_version` after | **`v1+v2-applied` — UNCHANGED** (no code ships) | **`20261123120001_membership_lookup_revoke_anon.sql`** |
| Render redeploy | **NO** | YES (manual dashboard redeploy) |
| Netlify publish | **NO — 0 credits** | YES — 15 credits (FR-34 lock + fresh balance read first) |
| Merge to `main` | **NO merge to execute** (reconciliation is a separate step, §H6) | YES — staged merges (§R3), then post-merge CI (§R4) |
| Rollback | **No routine rollback** — re-grant ONLY on separate explicit founder authorization as an emergency (§H5); otherwise none (no code ships) | Deploy rollback first, then 15-revert Git sequence (§R9) |
| Authorizations needed | **FR-41 (a) + FR-39 channel (scoped to `02` only) — BOTH GIVEN 2026-11-24 ~06:29 PKT (see §H2)** | **FR-34 → FR-02 → FR-03 → FR-39 (both migrations)** in that order |
| Verdict now | **EXECUTED 2026-11-24 ~06:32–06:36 PKT** (FR-41 (a) + FR-39 (Path H scope) GIVEN ~06:29 PKT; verified ~06:36–06:38 PKT) — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`; do NOT re-execute (re-applying `02` is blocked by §H2 step 4) | **NO-GO** (FR-02/FR-03/FR-39/FR-34 outstanding, hosted CI never run) |
| Closes | G-B2 (`auth_user_by_id` oracle) | G-B1, P6-01, P7, P10, OCR F-1, docker-smoke. G-B2 already closed by Path H (`02` applied hosted 2026-11-24). |

**Decision rule:** If the founder gave FR-41 (a) + the FR-39 channel, execute **Path H
only** (GIVEN 2026-11-24 ~06:29 PKT — Path H may now execute). If the founder gave FR-34 + FR-02 + FR-03 + FR-39 (both migrations),
execute **Path R only**. If the founder gave both sets, execute **Path H first,
then Path R** — never simultaneously, and re-read §R5 + §R11 before Path R: Path H first INVALIDATES Path R as written (hosted count becomes 7, and the last-migration health assumption `20261123120001…` no longer holds) — Path R needs the new integrated tree built, verified, and approved by its new SHA first; do not re-apply `02`. If the founder gave FR-41 (b) ("with the
FR-02 release"), execute **neither path as written** — stop and report to the
coordinator: Path R needs a new canonical tree (`60e6e4e` + `02`) built and
verified first (see §R1 note and §R11).

---

## §1 — Common ground (both paths)

### §1.1 Production state (Path H executed 2026-11-24; Path R not executed)

| Layer | Current production value |
|---|---|
| `main` | `23d622dcf420fc082e3dcc7e449a59366febf4d6` (`23d622d`), tree `78316c03435ee1f3596e6d9688a68fbd1fe0e468` |
| Netlify (web) | Deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` (RC-3 production deploy — rollback target, do not overwrite until the release is recorded complete) |
| Render (API) | Deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (RC-3 production deploy — rollback target) |
| Hosted DB | Supabase project `ap-invoice-pilot`, ref `aizmwpvdherbyuznpzur`, region `ap-southeast-1`, plan Free. **7 migrations applied** (6 + `02`, applied hosted 2026-11-24; see §1.2). `/health` reports `v1+v2-applied` (RC-3 code). |
| Hosted data (denominators) | 24 invoices, 15 exceptions (9 open), 6 approvals, 2 memberships, 81 audit events; INV-2026-207 open/undecided. The requirement after any path is *before == after*, not the absolute numbers. |
| Hold | **Financial-action hold ACTIVE.** No approvals, rejections, rematching, postings, corrections, uploads, or settings changes — by anyone, for any reason — during either path. INV-2026-207 is untouched. |
| Netlify credits | Last verified **192.8/300** (2026-11-22 00:42 PKT, period Nov 15 – Dec 14, 2026). **NOT freshly verified** — re-read in the dashboard before any publish. Projected ~177.8 after one Path R publish (arithmetic, not a verified balance). Billing lags ~15–30 min; a reading less than 30 minutes old is provisional. |

### §1.2 Migration inventory (per branch — never state one count for all)

| Branch / state | Migration files present | Hosted applied |
|---|---|---|
| `main` @ `23d622d` | 7 | 6 of them (the local-dev auth stub `20261114130000_auth_stub.sql` is correctly NOT applied hosted; hosted uses real Supabase Auth) |
| `work/preflight-gate-g` @ `60e6e4e` (Path R tree) | 9 (7 + `20261123120000` + `20261123120001`) | 6 (the 2 new ones are NOT applied hosted) |
| `work/fr40-final` @ `5c57797` (Path H file source) | 10 (9 + `20261123120002`) | 7 (the 2 new ones `00` + `01` are NOT applied hosted; `02` applied hosted 2026-11-24) |
| Hosted, after Path H | — | 7 (6 + `02`) |
| Hosted, after Path R | — | 8 (6 + `00` + `01`) |
| Hosted, after Path H then Path R | — | 9 (6 + `00` + `01` + `02`) |

The 7 hosted-applied files (6 verified read-only 2026-11-23 + `02` applied hosted 2026-11-24): `20261114120000_v1_core_schema.sql`,
`20261114130001_tenant_settings.sql`, `20261114130002_fix_memberships_rls.sql`,
`20261114130003_explanation_source.sql`, `20261115130000_force_rls_app_role.sql`,
`20261115130001_fix_auth_uid_empty_claims.sql` (all applied 2026-11-15 13:16–13:17 UTC),
`20261123120002_auth_user_by_id_revoke_anon.sql` (applied 2026-11-24 ~06:32–06:36 PKT, Path H).

### §1.3 Rules that apply to both paths

1. **Only the founder holds hosted credentials.** The applying session must run
   as the `postgres` role (database owner). Agents do not hold hosted credentials
   and must not apply any migration. The operator for hosted steps is the founder
   (or a person he names in the approval) — never an agent session.
2. **Never use `scripts/db-migrate.sh` against hosted.** It is local-only
   (hardcoded `127.0.0.1`, local databases, local superuser password). Running it
   "against hosted" would target the local cluster, not the pilot.
3. **Never edit an applied migration.** New changes go in a new migration file.
4. **Verify by read-back, never by trusting SQL text alone.** Every migration
   step ends with a catalog query (`proacl`, `schema_migrations`) whose output
   must match the expected value exactly.
5. **Record everything in the execution ledger** (`docs/project/FINAL_EXECUTION_LEDGER.md`
   or the run's log dir): date/time, channel, file sha256, pre/post proacl,
   `/health` reads, deploy IDs, credit balance before/after (Path R only).
6. **Test-slot protocol for any local verification run:** `flock
   ~/workspace/preflight-test-lock <command>` for ALL pytest/E2E runs. Check `ps`
   for sibling pytest first — a second lock file does not serialize against this
   one (see Appendix A, item 12).
7. **If any step fails:** stop, report, do not deploy anything on top of it. Do
   not improvise a resolution. A failed proacl re-check, a tree mismatch, or a
   failed post-merge CI run each stop the path on their own.

---

# PATH H — Standalone FR-40 security hotfix

## §H1 — Path H identity (the ONLY values for this path)

| Item | Value |
|---|---|
| Candidate branch (file source) | `work/fr40-final` @ `5c5779746b55c82b63b19f0c9ab8eccc609773f1` (`5c57797`), tree `3c07117b089ec99ddc58fbe88ed01441419420d4` |
| **Battery-verified final candidate** | `work/fr40-final` @ `4d21cadcbaec4612cf1650f51052d8eb794df227` (`4d21cad`), tree `e4ba3cde0f36648cdbddeaa3a584887b6dddc58a` — **the tree the mandatory final battery ran on** (API 511/3/0, web 145/145, E2E 57/57, Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN; `FINAL_INTEGRATION_RECORD.md` §5–§6). The file source above is what the operator pastes/checks/cherry-picks; the battery-verified tree is what was tested. Never cite `5c57797` as the tested tree, and never cite `4d21cad` as a merge source. |
| Branch tip (record only) | `work/fr40-final` @ `307c54870459c1c13468c88d44ecc03e10dda5bd` (`307c548`), tree `e6030d7fcdb516dcf92ad4be24bc8252ca63fec3` — adds ONLY `FINAL_INTEGRATION_RECORD.md` (docs-only). The three trees differ ONLY in docs. |
| Parent chain | `60e6e4e` → `533d318` (hotfix commit) → `3295b14` (GAPS2) → `5c57797` (this carriage). The hotfix content descends from the broader release tree — **this does NOT make the hotfix a merge of the broader release.** |
| Migration file | `supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql` (54 lines) |
| Migration sha256 | `f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481` — blob `b4570968b2f9cba083528c2431343083d709ba93`, byte-identical on `4d21cad`, `5c57797`, and `307c548` (verified 2026-11-24). The file bytes are the same on all three commits, so the file source and the battery commit are interchangeable FOR THE FILE BYTES ONLY — never as commit identities. |
| Registration | All four lists on the hotfix branch: `scripts/db-migrate.sh:23`, `scripts/migrate-ci.py:36`, `scripts/validate-hosted-supabase.sh:73`, `apps/api/tests/integration/conftest.py:122` (apply) + `:143` (record) |
| Standalone repo tree (scratch, uncommitted) | `d0df86b99aaf96ac22c43ae8033b75c51ef26256` — SUPERSEDED (Wave 3 FINAL): the hotfix content now lives on the real branch `work/fr40-final` (file source `5c57797`; battery-verified `4d21cad`; tip `307c548` — chain `60e6e4e` → `533d318` → `3295b14` → `5c57797` → `4d21cad` → `307c548`). Do NOT use the scratch tree. (The earlier hash `e272e342…` from a buggy first resolution is VOID — never cite it.) |
| Evidence on `533d318` | Full API **510 passed / 3 skipped / 0 failed** (23:43); FR-40 suite **10/10**; E2E auth specs **17/17** (clean re-run); hosted-state demo on the exact 6-migration hosted state (log `06b-hosted-state-demo.log`). Full 57/57 E2E was NOT re-run on `533d318` — immaterial here (no code ships). |
| Evidence on the final tree | Mandatory final battery on the exact final tree — see `FINAL_INTEGRATION_RECORD.md` (logs `~/workspace/fr40-final-logs/final/`). The old resolved-tree evidence (FR-40 suite **10/10**, 47.42 s; log `~/workspace/fr40-final-logs/runbook/03-fr40-tests-resolved-tree-clean.log`) was on the superseded scratch tree `d0df86b9…` and is retained for history only. |
| Expected proacl after | `{postgres=X/postgres, ap_invoice_app=X/postgres, service_role=X/postgres}` — no `anon`, no `authenticated`, no PUBLIC. |
| Expected `/health` after | **`v1+v2-applied` (UNCHANGED).** See §H4 step 4 — this is the most likely operator error on this path. |
| Expected `schema_migrations` after | 7 rows: the 6 in §1.2 + `20261123120002_auth_user_by_id_revoke_anon.sql`. |
| Cost | $0, 0 Netlify credits. No merge, no deploy, no publish. |

## §H2 — Path H preconditions (all must pass before §H3)

1. **FR-41 (a) GIVEN 2026-11-24 ~06:29 PKT.** Exact reply:
   `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check`
2. **FR-39 (Path H scope) GIVEN 2026-11-24 ~06:29 PKT.** Exact reply:
   `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check`
   (Option A — Supabase SQL Editor — is the only channel verified as working as
   written. Option B — `validate-hosted-supabase.sh` apply mode — is BLOCKED as
   written; do not use it until fixed.)
3. **File identity check (operator, local)** — verify ALL THREE commits, then the file bytes from the battery commit:
   ```bash
   git rev-parse 4d21cad        # must be 4d21cadcbaec4612cf1650f51052d8eb794df227 (battery-verified; tree e4ba3cde…)
   git rev-parse 5c57797        # must be 5c5779746b55c82b63b19f0c9ab8eccc609773f1 (file source; tree 3c07117b…)
   git rev-parse work/fr40-final  # must be 307c54870459c1c13468c88d44ecc03e10dda5bd (branch tip; tree e6030d7f…)
   git show 4d21cad:supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql | sha256sum
   # must be f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481
   ```
   The old check (`git rev-parse work/fr40-final` must be `5c57797…`) was WRONG and is VOID: a branch name resolves to its tip (`307c548`), never to the file-source commit. Never label one of the three commits as another: `4d21cad` is the battery-verified candidate, `5c57797` is the file source, `307c548` is the docs-only branch tip. The migration blob (`b4570968…`) is identical on all three, so the file bytes are the same — but the commit identities are not interchangeable.
   If any value differs: **STOP.** Do not paste a different file.
4. **Hosted preflight (read-only, before applying):** project ref is
   `aizmwpvdherbyuznpzur` (`ap-invoice-pilot`, `ACTIVE_HEALTHY`); hosted
   `schema_migrations` lists exactly the 6 files in §1.2 and does NOT contain
   `20261123120002…`; `auth_user_by_id` exists (`pg_proc` count 1); its proacl
   is the 5-grantee set `{postgres, anon, authenticated, service_role,
   ap_invoice_app}`. If any value differs: **STOP** — do not apply to a different
   project or a different state; report to the coordinator.
5. **Production denominators recorded** (counts before: invoices 24, exceptions
   15 / 9 open, approvals 6, memberships 2, audit events 81; INV-2026-207 open).
   The requirement is *before == after*.

## §H3 — Path H application (SQL Editor, Option A)

The applying session runs as `postgres` (SQL Editor default). Paste the file
**exactly as verified in §H2 step 3 — the bytes of `4d21cad:supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql`** (sha256 `f92eceea…`; blob `b4570968…`, byte-identical on `5c57797` and `307c548`) — verify the sha256 in §H2 step 3 first. The
file is pure SQL (no `psql` meta-commands), so it runs unchanged in the editor.
The file's header comment says it "applies cleanly after 20261123120001" — that
is a sequencing note from its branch of origin, **not a dependency and not a
precondition**. `20261123120001` is NOT applied hosted and is NOT required. Do
not wait for it.

1. Supabase dashboard → project `ap-invoice-pilot` → SQL Editor → New query.
2. Paste the entire contents of
   `20261123120002_auth_user_by_id_revoke_anon.sql`. Run. Confirm success (no
   error) and note the result.
3. Record the file in the tracking table (the editor does not do this
   automatically). In a new query, run:
   ```sql
   INSERT INTO public.schema_migrations (filename) VALUES
     ('20261123120002_auth_user_by_id_revoke_anon.sql')
   ON CONFLICT DO NOTHING;
   ```
   Without this row, later validator runs will report the file as MISSING and may
   try to re-apply it.
4. Run the §H4 post-application checks in the editor before closing the session.

## §H4 — Path H verification (do not skip; do not trust the REVOKE text alone)

1. **Proacl read-back** (read-only Management API query or SQL Editor):
   ```sql
   SELECT proacl FROM pg_proc
   WHERE proname = 'auth_user_by_id' AND pronamespace = 'public'::regnamespace;
   ```
   Expected exactly: `{postgres=X/postgres, ap_invoice_app=X/postgres,
   service_role=X/postgres}`. **If `anon` or `authenticated` is still present:
   STOP — do not deploy anything on top of it; report.**
2. **Tracking row:**
   ```sql
   SELECT filename FROM public.schema_migrations
   WHERE filename = '20261123120002_auth_user_by_id_revoke_anon.sql';
   ```
   Expected: 1 row.
3. **Hosted smoke:** Supabase login as a pilot user → `/auth/me` 200 → one
   read-only API call. Confirm no `permission denied` in the Render log and no
   new 500s. (Login is Supabase Auth; the hosted app never calls the function —
   §2.1 of `FR40_RELEASE_STRATEGY.md` — so a login failure here would be a
   separate incident, not an expected effect of the migration. STOP and report
   it as such.)
4. **`/health`:** still `{"status":"ok","db":"up","schema_version":"v1+v2-applied",…}`.
   **This is the EXPECTED value on Path H.** The RC-3 backend has no B-04
   filename reporting; `20261123120002` will NOT appear in `/health`. If you see
   any other `schema_version`, that is an incident — STOP.
5. **Monitoring probe:** the next scheduled probe asserts `v1+v2-applied` (the
   `monitoring.yml` on `main`) and should PASS. No monitoring change is needed.
6. **Counts after** (SELECT-only): all denominators identical to §H2 step 5;
   audit-event count grown by **zero**. (A migration application writes no audit
   row; the proacl change writes no invoice/exception/approval row.)
7. **Record:** date, channel, file sha256, pre/post proacl, `/health` read,
   smoke result in the execution ledger and `PLAN.md`. Close G-B2 in the gap
   register only after steps 1–6 all pass.

## §H5 — Path H backout

**Re-granting EXECUTE to `anon`/`authenticated` RESTORES the vulnerability (G-B2). It is NOT a routine or automatic rollback.** It is permitted ONLY on separate explicit founder authorization as an emergency measure, when a legitimate caller is proven failing with `permission denied for function auth_user_by_id` after the migration (none is known). Without that separate authorization, there is NO rollback for Path H: no code ships, so there is nothing to roll back to. Back out **only** under those two conditions (proven legitimate-caller failure + separate explicit founder authorization). Backout restores the pre-fix ACL byte-for-byte — **it restores the vulnerability**. The old backend does not need the grants, so backout is never needed for a code rollback.

```sql
-- As postgres, through the same channel:
GRANT EXECUTE ON FUNCTION public.auth_user_by_id(uuid) TO anon, authenticated;
DELETE FROM public.schema_migrations
WHERE filename = '20261123120002_auth_user_by_id_revoke_anon.sql';
```

(The `DELETE` is required: if the row stays, a later re-apply via the migration
lists would be skipped while the grants are back — an inconsistent state.)
Then re-run the §H4 checks: proacl must show the 5-grantee set again, the
tracking row must be gone. If the migration itself fails mid-apply, the ACL is
unchanged (revokes are atomic per statement) — re-run the file; it is
idempotent. No backup/restore is required for this change (no data modified).

## §H6 — Path H repo reconciliation (SEPARATE authorization — not part of execution)

Applying the migration hosted without merging it leaves repo/hosted drift: hosted
records `02`, `main` does not contain the file. Reconciliation is a named step,
not an afterthought — but it is **not** authorized by FR-41, and it must not be
folded silently into Path H execution. Two options, coordinator decides:

- **Option H6-a (cherry-pick onto `main`):** `git cherry-pick --no-commit
  5c57797` onto `main` @ `23d622d` — cherry-pick the migration file content from the FILE SOURCE `5c57797` (the file bytes are identical to the battery commit `4d21cad`, blob `b4570968…`). `5c57797` is NOT the battery tree and must never be cited as the tested tree; `4d21cad` is the battery-verified candidate and is never a cherry-pick or merge source. Expect conflicts in exactly the 4
  registration files; resolve by keeping `main`'s 7-entry lists and adding
  **only** the `20261123120002` line (`20261123120000/01` must NOT leak in).
  The 3 carried docs-line files in `5c57797` are new files (no conflicts);
  they ride along as documentation. Verify: `bash -n` on both shell files,
  `py_compile` on both Python files, no conflict markers anywhere, migration
  sha256 still `f92eceea…`, drift guard (validator list == `db-migrate.sh`
  list). Expected tree: RECOMPUTE at execution time — the old expected tree
  `d0df86b99aaf96ac22c43ae8033b75c51ef26256` is SUPERSEDED (Wave 3 FINAL; it
  was a scratch cherry-pick of `533d318`, now replaced by the real chain
  `60e6e4e` → `533d318` → `3295b14` → `5c57797`). Run the FR-40 suite on the
  recomputed tree (10/10 expected). Commit with `[skip netlify]`,
  push branch-only, then merge under its own approval; post-merge CI on the
  merge SHA is a hard gate (7 jobs, §R4) — if it fails, revert the cherry-pick.
- **Option H6-b (defer to the broader release):** leave `main` unchanged. The
  next FR-02 tree must then be a **new** canonical tree (`60e6e4e` + `02`), not
  `60e6e4e` — and that tree needs a full-battery confirmation on the exact tree
  (full 57/57 E2E has NOT been run on any `60e6e4e`+`02` tree; only API 510/3/0
  on `533d318` + auth E2E 17/17 exist — the Wave 3 FINAL mandatory battery ran
  on the `work/fr40-final` tip tree, which is the hotfix line, not a
  `60e6e4e`+`02` tree, so it does not close this). If H6-b is chosen and FR-02
  still names `60e6e4e`, G-B2 stays open hosted after the broader release until
  a later `02` application (pre-Path H wording — `02` was applied hosted
  2026-11-24, so G-B2 is now closed; §R11 governs the new tree).

## §H7 — Path H prohibitions (read before acting)

- **NEVER `git merge work/fr40-hotfix` or `work/fr40-final` into `main`.** `533d318`'s parent is
  `60e6e4e`; merging the branch would merge the entire broader release (~118
  commits) under the guise of a hotfix.
- **NEVER apply `20261123120000` or `20261123120001` as part of Path H.** They
  belong to Path R and need FR-39 scoped to them. Applying them here would
  silently start the broader release's DB change without its approvals.
- **NEVER redeploy Render or publish Netlify on Path H.** There is no new code
  to deploy and nothing to publish. A redeploy/publish here would be an
  unauthorized production change, not a safety measure.
- **NEVER edit the migration file** (not even its header comment). Its sha256
  is its identity.
- **NEVER treat FR-41 (b) ("with the FR-02 release") as a Path H authorization.**
  It is a deferral to Path R; execute neither path as written — report to the
  coordinator.

---

# PATH R — Broader release

> **SUPERSEDED FOR EXECUTION (2026-11-24, §F).** Path R as written below
> (§R1–§R10) reproduces the superseded `60e6e4e` tree on the pre-Path H
> 6-migration ledger and must NOT be executed — Path H has run (ledger 7
> rows), so every Path-R-alone value in it (candidate `60e6e4e`,
> `/health` `20261123120001…`, 8-row ledger, 15-revert rollback) is
> invalid for this release. The section remains as the historical record
> of Path R as written. Execute §F instead (checklist Gates 1–15).

## §R1 — Path R identity (the ONLY values for this path)

| Item | Value |
|---|---|
| Candidate branch | `work/preflight-gate-g` @ `60e6e4ec0ff4ba1f0d33fdd8caf69137f88ec5da` (`60e6e4e`), tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40` |
| Base | `main` @ `23d622d`, tree `78316c03…` |
| Docs branch | **This branch: `work/finalunblock-finaldocs`.** FR-03 must name this branch and its tip SHA verbatim (`FR-03: approve merge of work/finalunblock-finaldocs @ <tip-SHA>`); the tip SHA is recorded in the coordinator's final release report — verify with `git rev-parse work/finalunblock-finaldocs` before replying. A reply naming any other branch or SHA authorizes nothing. Do NOT name `134c619`, `work/preflight-final-docs`, `work/fr40-runbook`, `work/fr40-final`, `work/posthotfix-finaldocs` @ `e682fad` (superseded vehicle), or `work/fr40-finaldocs` — none of them is the FR-03 vehicle. (2026-11-24 T4 correction: was `work/fr40-finaldocs`.) |
| Superseded (do NOT approve) | `ae0e757` / `a61139be…`, `d17a9c7`, `53c7d3b` / `c18a1ff6…`, `df333b8` / `df565822…`, `8dcb9a9`, `9b80d9f`. A generic "ship it" authorizes nothing. |
| Migrations (2, in order) | 1. `20261123120000_decider_membership_lookup.sql` (44 lines, sha256 `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a`) — SECURITY DEFINER `membership_for_user`, fixes P6-01. 2. `20261123120001_membership_lookup_revoke_anon.sql` (sha256 `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`) — revokes EXECUTE on it from `anon`/`authenticated` (G-B1 fix). G-B1 is a LATENT defect, not a live hosted exposure: `membership_for_user` does not exist hosted yet — it becomes a live exposure only if `00` is applied without `01`. Path R closes it by applying `00` then `01` in order. |
| Expected proacl after (`membership_for_user`) | `{postgres, ap_invoice_app, service_role}` — no `anon`, no `authenticated`, no PUBLIC. |
| Expected `/health` after | **`20261123120001_membership_lookup_revoke_anon.sql`** (the filename, NOT `v1+v2-applied`; NOT `20261123120000…` — the approval package §11/§16 lines naming `20261123120000` as the expected value are stale and corrected here). **ONLY if Path R runs on the current 6-migration hosted ledger. If Path H ran first, this value is INVALID — the new backend reports the max applied migration filename (`main.py:197-229` on `60e6e4e`), so the expectation becomes `20261123120002_auth_user_by_id_revoke_anon.sql`; see §R11. Path R as written must NOT run after Path H.** |
| Expected `schema_migrations` after | 8 rows: the 6 in §1.2 + `20261123120000…` + `20261123120001…`. (`20261123120002…` is NOT part of Path R.) **If Path H ran first: 9 rows (the 8 above + `20261123120002…`) — and Path R as written must NOT run; see §R11.** |
| Evidence on `60e6e4e` | Gate G2 confirmation battery: API **501/2/0** (37:14), web vitest **145/145**, tsc 0, ESLint 0, build exit 0, E2E **57/57 FIRST run** (25.5m), ruff lint-scope 0, format 0 (98 files), mypy 0/42, secret scan 0, pip-audit PASS, Docker buildah exit 0 + fail-closed exit 1 + healthy `/health` ok + schema `20261123120001…`, 9 migrations clean + idempotent, backup + restore drills PASS. **Zero failures.** npm audit BLOCKED (egress proxy 403 — recorded as BLOCKED, never a PASS). Gate G battery on `4eab8b7`: API 500/2/0, E2E 57/57 run 2; one genuine defect (G-01) found and fixed in `60db429`. |
| Rollback proof | Gate D + delta: **15 first-parent reverts, zero conflicts**, tree restored to `78316c03…` (proof HEAD `3e508b4`, `git diff 23d622d` empty). Hosted redeploys NOT executed (deploy IDs preserved). |
| Cost | **15 Netlify credits** for the one publish. $0 money; no paid tier, no payment method, no subscription. |
| Note on FR-41 (b) | If the founder chose FR-41 (b), Path R as written is WRONG (it lacks `02`). Stop — a new canonical tree (`60e6e4e` + `02`) must be built and verified first. |

## §R2 — Path R preconditions (in order — no partial GO)

1. **FR-34 passes** (founder-side, hard pre-merge): Netlify dashboard (site
   `payablefix` → Deploys) shows the published deploy `6b01eda00da4112d6b93b5c8`
   with the **"Auto Publishing Locked"** badge and the text **"Publishing is
   locked to this deploy"**. Record badge state + date/time in the execution
   ledger. Last VERIFIED observation 2026-11-21 ~01:41–01:43 PKT — it cannot be
   re-verified from this environment. If the badge is absent, or publishing is
   locked to a different deploy: **STOP — do not merge.** `[skip netlify]` is NOT
   a substitute for the lock (it controls whether a build runs, not whether
   publishing is locked).
2. **FR-02 approved naming the frozen candidate `949a5ba` exactly (see §F / checklist Gate 2):**
   `FR-02: approve merge + deploy of 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac (post-hotfix integrated tree 72223e07…, mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED)`
   (2026-11-24 T4 correction: was `FR-02: approve merge + deploy of 60e6e4e (Gate G + G2 verified, rollback proven)` — `60e6e4e` is superseded; a reply naming it authorizes nothing.) FR-02 authorizes merging the exact candidate above; the merge SHA itself is only knowable AFTER the merge — FR-02 is conditional on post-merge CI passing on the resulting merge SHA (§R4 / checklist Gate 6).
   FR-02 does NOT cover applying the migrations hosted (that is FR-39) and does
   NOT lift the hold (that is FR-05).
3. **FR-03 approved naming the docs branch tip SHA** (see §R1).
4. **FR-39 approved naming the channel + BOTH migrations:**
   `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check`
   (or `(b) fix apply mode first, then authorize` / `defer`).
5. **`origin/main` is still `23d622d`.** If `main` moved: **STOP** — re-run the
   scratch reproduction; do not merge onto a moved `main`.
6. **Path H state check (STOP condition):** read hosted `schema_migrations`. If `20261123120002…` is already recorded (Path H ran first): **STOP — do NOT run Path R as written.** The hosted ledger is 7 rows, the last-migration health assumption (`20261123120001…`) is invalidated, and the Gate D rollback proof + Gate G battery do not cover this state. Path R needs the new integrated tree (`60e6e4e` + `02`, including the GAPS2 monitoring allowlist fix) built and verified locally under separate authorization and approved by its new exact SHA (§R11).
7. **No PR is created.** Merges are direct, `--no-ff`, per §R3.

## §R3 — Path R merge sequence (staged — each stage has a tree gate)

All merges use `--no-ff` (never squash, never fast-forward — a fast-forward
would put a marked commit on `main`; a squash would carry a marked commit into
the squashed message; either way Netlify skips that push's build and there is
nothing to publish). Commit SHAs on the real run will differ from the
verification runs (timestamps and merge messages differ). **Tree hashes must
match exactly; SHAs must not be expected to match.** After each stage:
`git rev-parse HEAD^{tree}` must equal the stage target; `git diff
<stage-reference> HEAD` must be EMPTY. Any mismatch: **STOP, do not deploy.**

### Stage 1 — B, then A, then the ADR fix (reproduces `53c7d3b`, tree `c18a1ff6…`)

1. Merge B (docs, clean, zero conflicts):
   `git merge --no-ff work/24pct-docs-integration -m "final: merge docs candidate B work/24pct-docs-integration @ 9b80d9f (docs-only) [skip netlify]"`
   Verify: tree == `88fb973a…` (B's tree).
2. Merge A (code):
   `git merge --no-ff work/24pct-c11e-po-normalization -m "final: merge code candidate A work/24pct-c11e-po-normalization @ d17a9c7"`
   Message must NOT contain `[skip netlify]`. Expected: exactly the **six**
   historical conflicts below, all docs/workflow, **no application-code
   conflict**. Any seventh conflict, or any conflict under `apps/` or
   `supabase/`, means the tree has moved: STOP and report. (Resolutions are
   byte-specified in `FINAL_RELEASE_APPROVAL_PACKAGE.md` §15 steps 3–4; verify
   each file byte-for-byte against `aa2cb84` before committing. Tree after the
   merge: `2cee1781…`; `git diff d17a9c7 HEAD -- apps supabase Makefile` must be
   EMPTY.)
3. ADR fix commit (docs-only, carries `[skip netlify]`): split the joined
   ADR-007/008 line into two rows. **Stage-1 gate:** tree == `c18a1ff6…`;
   `git diff 53c7d3b HEAD` EMPTY. (Proven from scratch by Gate A: 10/10 stages
   tree-identical, `FINAL_STAGED_MERGE_REPRODUCTION.md`.)

### Stage 2 — OCR integration + docker-smoke fix (reproduces `df333b8`, tree `df565822…`)

4. Merge OCR `work/24pct-ocr` @ `b365b73` (`--no-ff`). Expected: exactly one
   conflict, `eval/run_27pct.py` — resolution preserves both sides. Any other
   conflict: STOP.
5. Docker-smoke fix commit: replace the `'v1+v2-applied'` grep in
   `.github/workflows/docker-smoke.yml` with Candidate A's filename-regex
   assertion (byte-identical to `d17a9c7:.github/workflows/docker-smoke.yml:140`).
   **Stage-2 gate:** tree == `df565822…`; `git diff df333b8 HEAD` EMPTY.

### Stage 3 — P6, P7, P10 merges + P9 port + wiring (reproduces `ae0e757`, tree `a61139be…`)

6. Merge P6 `work/21pct-p6-security` @ `bb61f56` (`--no-ff`).[^p6-conflict] (P6 may conflict on `ARCHITECTURE.md` — see footnote; P7/P10 merged clean.)
7. Merge P7 `work/21pct-p7-erp` @ `4b1d819` (`--no-ff`).
8. Merge P10-code `work/21pct-p10-code` @ `ffa7da4` (`--no-ff`). Order P6 → P7
   → P10 is the verified order; do not reorder.
9. P9 step-7 port (**NOT a merge**): apply the 6 scripts-only files from
   `work/21pct-p9-backup` @ `d4f2826` (same merge-base `d17a9c7`; patch applies
   cleanly). Commit as a normal (non-merge) commit.
10. Wiring follow-up commit: the step-7 drill-script wiring (55 lines).
    **Stage-3 gate:** tree == `a61139be…`; `git diff ae0e757 HEAD` EMPTY.
    **This commit's message must NOT carry `[skip netlify]`** (it is the last
    commit pushed at this stage; all earlier stage commits carry it except the
    Stage-1 A merge — see above).

    [^p6-conflict]: **P6 can conflict on `ARCHITECTURE.md`.** Steps 6–8 as
    written state no conflict expectation for P6/P7/P10; that is wrong for
    P6. In the W6 rehearsal (2026-11-24, `work/posthotfix-rehearsal`) the
    P6 merge conflicted on `ARCHITECTURE.md` (both-modified — one genuine
    historical conflict), resolved to the historical P6-merge commit
    `0e6f54b`'s bytes (`git diff 0e6f54b` 0 lines); the P6 tree gate passed
    (`5b9b25cc…`). P7 and P10 merged clean in the same rehearsal. If P6
    conflicts on `ARCHITECTURE.md`, resolve to `0e6f54b`'s bytes and verify
    the tree gate before proceeding; any other conflicted file, or any
    conflict at P7/P10, is a STOP — report, do not improvise.

### Stage 4 — Gate B + Gate C integration (reproduces `4eab8b7`, tree `dbdb344d…`)

11. Merge Gate B `work/preflight-gate-b` @ `9f45da1` (`--no-ff`, `[skip netlify]`).
    Expected: zero conflicts (exact union — verified by integration).
    Intermediate gate: tree == `7c3fdf86…` (the Gate B branch tree).
12. Merge Gate C `work/preflight-gate-c` @ `816bf8c` (`--no-ff`, `[skip netlify]`).
    Expected: zero conflicts.
    Intermediate gate: tree == `a094db27…` (merge-only HEAD `d8822b3`'s tree).
    **Stage-4 gate:** tree == `dbdb344d…`; `git diff 4eab8b7 HEAD` EMPTY.
    (Integration record: 12 files +1845/−5 vs `ae0e757`; focused tests 28/28 +
    9/9.)

### Stage 5 — Gate G fixes + record (reproduces `60e6e4e`, tree `d5db9edd…`)

13. Cherry-pick `60db429` (G-01 monitoring post-deploy value `20261123120000` →
    `20261123120001`, EXE001, format nit). Gate: tree == `bbbbcceb…`.
14. Cherry-pick `60e6e4e` (Gate G final test verification record).
    **Final gate:** tree == `d5db9edd…`; `git diff 60e6e4e HEAD` EMPTY.
    **This commit's message must NOT carry `[skip netlify]`** (it is the last
    commit pushed; Netlify must build the final tree).
15. Push `main`. Then §R4 (post-merge CI) before ANY deploy.

## §R4 — Path R post-merge CI (hard gate — no deploy before it passes)

Wait for the push-triggered runs **on the merge SHA**. Full procedure:
`docs/project/FINAL_CI_RELEASE_GATE.md`. Required: **7 jobs, all
`success` + `completed`** — CI (`ci.yml`) 5 jobs: `api` (API — ruff, mypy, pytest), `web` (Web — lint, test, build), `secrets` (Secret scan), `pip-audit` (Dependency audit — pip-audit), `e2e-smoke` (E2E smoke — login, approve, reject) + Docker smoke (`docker-smoke.yml`) 2 jobs: `docker-smoke` (Docker build and start), `render-blueprint` (Render blueprint references check). Job names verified against the workflow files on the combined tree `work/finalunblock-combined` @ `04aa9ed` (2026-11-24, T1 — byte-identical to the candidate's tested workflows; the docs branch's workflow edits do not survive into the combined tree). There is NO Migration job and NO Docs job in either workflow. Any other
conclusion (`failure`, `cancelled`, `skipped`) or a missing job fails the gate.
**Any failure or any tree mismatch = NO-GO: stop, report, do not deploy.**

Notes: post-merge CI does NOT re-verify the full 57-spec E2E suite (CI runs only
the approve/reject/login smoke specs) — full-E2E evidence for the merged tree is
the local run on the identical tree (§R1). It does not re-verify `render.yaml`
dashboard values. Local Docker evidence uses buildah; hosted CI uses the real
Docker daemon — post-merge CI is the first real-Docker run of this tree, which
is precisely why the gate must pass before any deploy. Monitoring
(`monitoring.yml`) is **not a gate** (schedule/`workflow_dispatch` only); it
probes the live deployment after release. The Gate C two-value allowlist
(`v1+v2-applied` pre-deploy / `20261123120001…` post-deploy, G-01 corrected)
means the first scheduled probe after the deploy should PASS; follow-up owed
once the deploy is confirmed live: narrow the allowlist to the filename only.

**GitHub Actions is NOT billing-blocked for this repo** (CI run 45000173314
succeeded 2026-11-22, re-verified live 2026-11-23; monitoring runs 45133053915 /
45062408101 also succeeding). The stale billing-block line in
`docs/recovery/PR9_COVERAGE_CHECK.md:65` is corrected by a dated footer appended
to that file (lines 1–71 untouched — verbatim carry from `60e6e4e`).

## §R5 — Path R hosted migrations (before the Render redeploy)

The new backend REQUIRES both migrations first: without them every ERP post 500s
(42883 — `membership_for_user` does not exist). The old backend does not call the
function, so applying early is safe and the function is inert until the new code
lands. Apply via the FR-39 channel (Option A — SQL Editor — recommended; Option B
blocked as written). Full procedure: `docs/project/FINAL_HOSTED_MIGRATION_PROCEDURE.md`.

**Preflight (read-only, before applying):** project ref `aizmwpvdherbyuznpzur`;
hosted `schema_migrations` lists exactly the 6 files in §1.2. If Path H already
applied `02`, the list has 7 — record that, do NOT re-apply `02`, and **STOP the Path R sequence here**: Path R as written is invalidated (see §R2 step 6 / §R11) until the new integrated tree is built, verified, and approved by its new SHA;
`membership_for_user` does NOT exist hosted yet; `ap_invoice_app` role exists
(not superuser, no BYPASSRLS). If any value differs: **STOP**.

**Apply, in order, as `postgres`:**
1. Paste the entire contents of `20261123120000_decider_membership_lookup.sql`
   (sha256 `3964d3cf…` — verify before pasting). Run. Confirm success.
2. In a new query, paste the entire contents of
   `20261123120001_membership_lookup_revoke_anon.sql` (sha256 `7c865b01…` —
   verify before pasting). Run. Confirm success. File 2 must never be applied
   before file 1 (its REVOKE errors if the function does not exist yet).
3. Record both files in the tracking table:
   ```sql
   INSERT INTO public.schema_migrations (filename) VALUES
     ('20261123120000_decider_membership_lookup.sql'),
     ('20261123120001_membership_lookup_revoke_anon.sql')
   ON CONFLICT DO NOTHING;
   ```

**Post-application checks (immediately after, before any redeploy):**
- Tracking: both filenames present in `public.schema_migrations`.
- `membership_for_user` exists with the expected signature; proacl is exactly
  `{postgres, ap_invoice_app, service_role}` (re-check — never trust the REVOKE
  text alone).
- `/health` still returns ok on the OLD code (still `v1+v2-applied` — the old
  code has no B-04 reporting; the `20261123120001` value appears only after the
  redeploy in §R6).

## §R6 — Path R Render sequence (backend first)

1. **Migrations first** (§R5). Then redeploy the `payablefix` service from the
   merged `main` head (autoDeploy is off — manual dashboard redeploy). Wait for
   Live.
2. Verify `/health` =
   `{"status":"ok","db":"up","schema_version":"20261123120001_membership_lookup_revoke_anon.sql","llm_provider":"none","erp_adapter":"mock"}`
   — **the filename, NOT `v1+v2-applied`, NOT `20261123120000…`** (Path R alone; if Path H ran first, STOP — see §R11, the value would be `20261123120002…`). Bounded
   retries for Render free-tier cold starts. Read-only smoke: bogus login → 403
   `FORBIDDEN` "Password login is disabled" (§R8). If this step fails: **do not
   publish the frontend** — roll the backend back first (§R9).

## §R7 — Path R Netlify sequence (frontend second)

1. **Fresh balance read** in the Netlify dashboard immediately before
   publishing (last verified 192.8/300, 2026-11-22 — NOT fresh). If the balance
   would not stay above zero after the publish, stop and tell the founder — do
   not publish. Projected ~177.8 after one publish (arithmetic, not verified).
   The locked build itself costs **0 production-deploy credits** (only the
   manual publish costs 15; failed deploys are not metered) — see §F.1 step 2.
2. **Manual publish** (after Render is verified in §R6): publish the built
   deploy for the merged `main` head from the dashboard (auto-publishing stays
   LOCKED — FR-34, §R2 step 1). In the final combined sequence the built deploy
   is the one for the **app-merge** head (§F.1 step 1); the docs merge lands
   after the build is verified and must NOT trigger a build. Confirm the build
   log shows "Using Next.js Runtime" and the Functions page lists functions — 0 functions means the
   runtime missed again: stop, do not call the release done. Cost: **15
   credits**.
3. Post-deployment smoke (§R8), then record and close.

## §R8 — Path R release smoke (after Render + Netlify)

Classification: read-only = writes nothing (no DB row, no audit event, no
session, no rate-limit counter, no file, no setting). Full table (S1–S20) in
`docs/project/RELEASE_PROCEDURE_21PCT.md` §3.0 / approval package §18.

1. Counts before (SELECT-only): invoices 24, exceptions 15 (9 open), approvals
   6, memberships 2, audit events 81; INV-2026-207 present and `open`. (RC-3
   values; the requirement is *before == after*.)
2. Site + `/login` → 200, tagline present.
3. `/health` → ok / db up / `20261123120001_membership_lookup_revoke_anon.sql` (Path R alone; §R11 if Path H ran first).
4. Bogus login → 403 (S5, disclosed side effect: two ephemeral Render log lines
   only, no audit event, no rate-limit budget consumed — the 403 fires before
   the limiter; probe email `monitoring-probe@invalid.test` never appears in any
   log or record; never probe with a pilot user's real email or password).
   Recorded at smoke time (FR-35): `bogus-login probe run, 403 as expected, log
   lines only, no audit event`. A 200, 401, 500, or timeout is an incident —
   STOP.
5. CORS preflight checks (S3). 6. Security headers (S4). 7. Protected routes
   redirect (S9). 8. Signed-in reads (S7/S8, founder in the browser; dialog
   opened and closed WITHOUT submitting; SoD still blocks the approver on his own
   upload).
9. Counts after + audit-chain re-verification (S6/S19): all counts identical;
   event count grown by **zero**.
10. Record + acknowledge: merge SHA, tree hash, CI run IDs, Docker smoke run ID,
    Render deploy ID, Netlify deploy ID + publish time, credit balance
    before/after, smoke results, and the one-line bogus-login acknowledgment in
    the execution ledger.
11. **Financial-action hold stays in force throughout. INV-2026-207 is
    untouched. No approvals, rejections, rematching, postings, corrections,
    uploads, or settings changes — by anyone, for any reason, during smoke.**
    If any step fails: do not fix it in production. Roll back per §R9, re-run
    smoke against the rolled-back deploy, record the failure in `PLAN.md`.

**EXCLUDED from release smoke:** uploads (S10–S12), decide/refuse an exception
(S13–S14 — S13 also prohibited by the hold), cross-tenant download attempt
(S15), rate-limit probe (S16 — would lock pilot logins out for a minute),
sign-out / session persistence / expiry (S17), full E2E suite against the pilot
URL (S18).

## §R9 — Path R rollback

**Order of operations when the release is already deployed: roll the deploys
back first** (stop serving the bad code — Netlify re-publish, then Render
re-redeploy, verifying `/health` and the smoke in §R8 after each), **then**
correct the Git history below. When the merges are on `main` but nothing was
deployed, the Git recovery alone suffices.

### Deploy rollback targets (do not overwrite until the release is recorded complete)

| Layer | Rollback target | How |
|---|---|---|
| Web (Netlify) | Deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` | Re-publish that deploy from the Netlify dashboard (no code change, no new build). |
| API (Render) | Deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` | Re-redeploy that prior Render deploy from the dashboard. |
| Database | **None for the data.** The two migrations are additive and inert without the new code; rolling the deploys back does not require removing them. No down-migration exists. If removal is ever wanted, it needs a separate founder-authorized DROP — not part of this procedure. | — |

(The pre-RC-3 IDs — Netlify `6aff0d1555d969c8b6281fa1` @ `e79a952`, Render
`dep-dbvgqaks728c73e54bb0` @ `e79a952` — are RC-3's OWN rollback targets;
rolling this release back to them would also undo RC-3. Recorded only as the
previous generation's targets. Coordinator ruling D-8, RESOLVED — do not
re-open.)

**Irreversible operations:** none in the release itself, except the 15 Netlify
credits once published (not refunded if the publish is later rolled back).

### Git recovery — exactly 2 reverts, docs merge first (proven, T1; checklist Gate 15)

**SUPERSEDES the 15-revert sequence below for this release (2026-11-24, T4).**
The release lands as exactly two merges on `main` (app merge, then docs merge
— §F.1). Do it on `main`, as new revert commits (never rewrite `main`'s history, never
force-push). Revert in strict reverse chronological order — most recent first,
i.e. the **docs merge first, then the app merge**. **Proven: both reverts applied
cleanly on the first attempt, zero conflicts** — revert docs → tree `72223e07…`
(the app-merge tree); revert app → tree `78316c03…` (pre-release `main`'s tree)
(`~/workspace/finalunblock-logs/t1-combined-merge/rollback.log`). **Wrong order
(app merge first) PROVEN to conflict on 51 files** — never revert the app merge
first. Verify the tree after each step; stop at the first unexpected conflict
(`git revert --abort`, report, let the coordinator decide — a wrong manual
resolution silently ships a tree nobody tested).

```bash
git revert --no-edit -m 1 <docs-merge-SHA>   # most recent first
git revert --no-edit -m 1 <app-merge-SHA>    # then the app merge
```

**Hard check at the end:** `git rev-parse HEAD^{tree}` must equal
`78316c03435ee1f3596e6d9688a68fbd1fe0e468` (pre-release `main`'s tree);
`git diff 23d622d HEAD` must be EMPTY. Then `git push origin main`. Git recovery
alone is **not** a rollback if the release was deployed — see the deploy table
above.

**The FR-40 DB fix survives this rollback:** the `02` row stays in
`schema_migrations` and `auth_user_by_id` stays restricted — DB state, not Git
state (see §F.2). Re-grant ONLY on separate explicit founder authorization as
an emergency (it restores the vulnerability).

**Why the single-revert error must not be repeated:** reverting only one of
the two merge commits leaves the other merge's content in place — reverting
only the app merge not only leaves the docs merge in place, it conflicts (51
files, proven above). The docs-first two-revert is the whole recovery.

#### Historical note — 15-revert sequence for the superseded `60e6e4e` tree (DO NOT EXECUTE)

The 15 first-parent reverts (Gate D delta, proof HEAD `3e508b4`, zero conflicts,
tree restored to `78316c03…`) were the recovery for the §R3 staged sequence on
the superseded `60e6e4e` tree as-is on the 6-migration ledger. That sequence
does NOT cover the combined tree (different tree, different ledger, different
merge sequence) and must NOT be executed on it. The full 15-command list is
preserved in the historical record `FINAL_ROLLBACK_REHEARSAL_DELTA.md` (not
reproduced here, so no operator mistakes it for the live procedure). (Why 15
reverts, not 118: each merge revert undoes that merge's whole side branch
wholesale; reverting all 118 commits would double-revert shared commits and
fail.)

## §R10 — Path R prohibitions

- **Do not approve `ae0e757`, `d17a9c7`, `53c7d3b`, `df333b8`, or `9b80d9f` as
  the release.** All are superseded. FR-02 names `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac` only (see §F / checklist Gate 2); a reply naming `60e6e4e` authorizes nothing.
- **Do not bundle FR-02, FR-03, FR-39, or FR-05 into one reply.** Hosted
  migrations, money, deployment, and lifting the hold are never one
  authorization.
- **Do not apply `20261123120002` as part of Path R** unless FR-41 (b) was
  chosen — and then stop: Path R as written does not include it (see §R1 note).
- **Do not deploy before post-merge CI passes** (§R4). Local ≠ hosted CI.
- **Do not fix a failed smoke step in production.** Roll back per §R9, re-run
  smoke against the rolled-back deploy, record the failure in `PLAN.md`.

---

## §R11 — Broader-release strategy after Path H (Phase 4, 2026-11-24)

**Status: Path R as written (`60e6e4e`) is SUPERSEDED for release purposes the moment Path H runs.** The current `60e6e4e` tree is still the valid release candidate ONLY on the current 6-migration hosted ledger. After Path H, a new integrated tree is required. Do NOT approve or deploy `60e6e4e` after Path H runs.

### Migrations 00 / 01 / 02

- `00` + `01` belong to Path R (create `membership_for_user`, then revoke its `anon`/`authenticated` EXECUTE — the G-B1 fix). `02` belongs to Path H only (revoke `anon`/`authenticated` EXECUTE on `auth_user_by_id` — the G-B2 fix).
- After Path H, the hosted ledger is 7 rows (6 + `02`). Path R as written would then apply `00` + `01` to reach 9 rows — but the tree it deploys (`60e6e4e`) does not contain the `02` file, so source and hosted diverge: the deployed tree's migration list would be missing a file the hosted ledger records. `02` must never be re-applied, and `60e6e4e` must never be deployed onto the 7-row ledger.

### Source vs hosted state

| State | Migration files in tree | Hosted ledger |
|---|---|---|
| Before either path (pre-Path H snapshot, 2026-11-24) | `60e6e4e`: 9 files (no `02`) | 6 rows |
| After Path H | `60e6e4e` still 9 files (no `02`) | 7 rows (6 + `02`) |
| After Path R alone | `60e6e4e`: 9 files | 8 rows (6 + `00` + `01`) |
| After H then R (new tree) | new tree: 10 files (9 + `02`) | 9 rows (6 + `00` + `01` + `02`) |

### Correct `/health` expectation (verified from code, not assumed)

- The RC-3 backend (`804e36f`, `main.py:163-188`) reports `schema_version` from a table-existence heuristic: `v1+v2-applied` whenever the `invoices` and `tenant_settings` tables exist. It never reads `schema_migrations`. That is why Path H leaves `/health` at `v1+v2-applied` (no code ships).
- The `60e6e4e` backend (`main.py:197-229`, B-04) reports `schema_version` as `SELECT max(filename) AS latest FROM public.schema_migrations` — the latest APPLIED migration filename, not a backend-expected value. The filename heuristic (`_schema_heuristic`, returning `v1+v2-applied`) is only the fallback when the tracker table is absent or empty.
- Consequences: Path H alone → `v1+v2-applied`. Path R alone → `20261123120001_membership_lookup_revoke_anon.sql`. H then R (new backend on the 9-row ledger) → **`20261123120002_auth_user_by_id_revoke_anon.sql`** (the max filename). Any procedure expecting `20261123120001…` after H-then-R is wrong.

### Monitoring compatibility

- `monitoring.yml` on `60e6e4e` accepts `{v1+v2-applied, 20261123120001…}` — after H-then-R the live value (`02`) would FAIL that probe. The new integrated tree MUST carry the GAPS2 monitoring allowlist fix from the hotfix tree (`3295b14`: accepts `{v1+v2-applied, 20261123120002…}`, rejects `20261123120001…` — MIG4-01). The fix lives on the hotfix tree, NOT on `60e6e4e`; folding `02` in without it re-introduces MIG4-01. The new tree's allowlist should accept `{v1+v2-applied, 20261123120002…}` and reject `20261123120001…` (superseded).

### Git rollback

- The Gate D rollback proof (15 first-parent reverts, zero conflicts, tree restored to `78316c03…`, proof HEAD `3e508b4`) stands ONLY for `60e6e4e` as-is on the 6-migration ledger. It does NOT cover H-then-R: different tree, different ledger, different merge sequence. A new rollback rehearsal (scratch merge reproduction + revert chain) is required on the exact new tree before its FR-02 approval. Migrations are persistent across a Git rollback in either case — the `02` row stays in `schema_migrations` even if the code is reverted.

### Hosted CI

- The new tree needs post-merge CI green on its merge SHA: the same 7 jobs (§R4 — `ci.yml`: `api`, `web`, `secrets`, `pip-audit`, `e2e-smoke`; `docker-smoke.yml`: `docker-smoke`, `render-blueprint`). Hosted CI has NEVER run on any candidate tree.

### Exact final release tree

- **None exists yet.** The new integrated tree (`60e6e4e` + `02` + GAPS2 monitoring allowlist fix) must be built and verified locally under separate authorization, with the mandatory final battery (API, web, E2E 57/57, Docker, backup/restore drills) run on the EXACT new tree — the `4d21cad` battery does not transfer (different tree) and the `60e6e4e` Gate G2 battery does not cover `02`. FR-02 must name the new tree's exact SHA; a reply naming `60e6e4e` after Path H authorizes nothing.
- **Update (2026-11-24, T4 — this paragraph is now discharged): the integrated tree EXISTS — `work/posthotfix-candidate` @ `949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac`, tree `72223e07d72a051e9c72adc928c40c4653e1e22b` (10 migration files incl. `02`; GAPS2 monitoring allowlist fix carried — allowlist accepts `{v1+v2-applied, 20261123120002…}`, rejects `20261123120001…`).** Mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills PASS; npm audit BLOCKED. Combined merge rehearsed (T1): app merge `37f2df5` then docs merge `04aa9ed`, 29 conflicts, all docs-only; 2-revert rollback proven. See §F for the governing sequence. The "None exists yet" sentence above is the pre-integration record.

---

## Appendix A — Stale claims corrected by this runbook

Live documents corrected in this workstream. Historical reports are labelled,
NOT edited — the old claim was true when written.

| # | Stale claim (where) | Correction (this workstream) |
|---|---|---|
| A-1 | Approval package §11:422 + §16:681: post-deploy `/health` `schema_version` = `20261123120000_decider_membership_lookup.sql` | Path R post-deploy value is `20261123120001_membership_lookup_revoke_anon.sql` (G-01, `60db429`). `20261123120000` is the superseded value and is now REJECTED by the monitoring allowlist. Corrected in place in the approval package (§11, §16). |
| A-2 | Approval package §12 + GO/NO-GO §7 item 1: `docs/recovery/PR9_COVERAGE_CHECK.md` "exists only on the code line … does NOT exist on this docs branch" | The file now EXISTS on this branch — carried verbatim from `60e6e4e` (71 lines, byte-identical) by the GAPS merge (`8f4ca03`). Its line 65 still says GitHub Actions is billing-blocked (false — CI run 45000173314 succeeded 2026-11-22, re-verified live 2026-11-23). Lines 1–71 are NOT edited (verbatim carry); a dated correction footer is appended to the file, and the correction is recorded here and in GO/NO-GO §7. |
| A-3 | Approval package §2/§3/§11/§14/§15/§16/§22 written against `ae0e757` with inline Wave-4 correction notes ("read the correction as current") | Dangerous for an operator under pressure. This runbook is now the operator's source: each path states its own SHA/tree/migration sequence/health value/merge sequence/CI gate/publish step/rollback with no inline supersession. The approval package is retained as the approval record, with a §0 two-package header + §27 Package H added. |
| A-4 | "All nine migrations are live" (Wave-4 correction of `DEPLOYMENT.md:24`) | Now TEN files in the repo on the hotfix line (`60e6e4e`: 9; `533d318`: 10; `5c57797`: 10); SIX applied hosted (unchanged). Per-branch counts: §1.2. Never state one migration count for all branches. |
| A-5 | Obsolete release-candidate names as current (`ae0e757`, `8dcb9a9`, `d17a9c7`) | Superseded. Current: Path R `60e6e4e` / `d5db9edd…`; Path H battery-verified `4d21cad` / `e4ba3cde…` (file source `5c57797` / `3c07117b…`, branch tip `307c548` / `e6030d7f…`; built on `533d318` / `77d565a6…`). Resolved tree `d0df86b9…` (scratch) is SUPERSEDED by the real chain (Wave 3 FINAL) — never cite it as current. (2026-11-24 T4: this row's "Current: Path R `60e6e4e`" is itself now superseded — see A-23; current is `949a5ba` / `72223e07…`, §F.) |
| A-6 | GO/NO-GO B-6: "FR-40 fix not built — authorize FR-40; engineering builds the corrective migration" | BUILT: `work/fr40-final` — battery-verified @ `4d21cad` / `e4ba3cde…` (file source `5c57797`, carried from `work/fr40-hotfix` @ `533d318`: full API 510/3/0, FR-40 suite 10/10, E2E auth 17/17; mandatory final battery on the final tree in `FINAL_INTEGRATION_RECORD.md`). The blocker is now authorization (FR-41 + FR-39), not construction. B-6 reworded in the updated GO/NO-GO. |
| A-7 | GO/NO-GO §6: "39 open decisions (FR-01–FR-40, FR-25 closed)" | **40 open** (FR-01–FR-41, FR-25 closed) after the GAPS merge (FR-41 created on `work/fr40-gaps`). |
| A-8 | Register FR-40 tradeoffs: "adding it to `60e6e4e` would invalidate the Gate D rollback proof and the Gate G confirmation battery" (stated without the follow-on) | Still true — and now precise: the FR-40 content exists on `work/fr40-final` (battery-verified `4d21cad` / `e4ba3cde…`; file source `5c57797`, carried from `533d318`) with its own API evidence (510/3/0) and the Wave 3 FINAL mandatory battery on the final tree (see `FINAL_INTEGRATION_RECORD.md`). Any future FR-02 tree including `02` needs that confirmation on the exact tree. Recorded in `FR40_RELEASE_STRATEGY.md` §6.5 and runbook §H6. |
| A-9 | Migration `20261123120002` header comment: "applies cleanly after 20261123120001" | Sequencing note, NOT a dependency or precondition. Applicability on the current 6-migration hosted state is proven (hosted-state demo, log `06b`). The file is never edited (sha256 is its identity). |
| A-10 | Hotfix package §11.3 "NOT required for this fix: no merge" (read as "the file never needs to reach `main`") | No contradiction once stated plainly: Path H *execution* needs no merge; repo *reconciliation* is a separate, separately-authorized step (§H6). The runbook states both. |
| A-11 | This workstream's own first scratch tree hash `e272e342a7b6722a38e1158e26f3e2ddd491c476` | **VOID** — produced by a buggy first regex resolution (unanchored `<<< HEAD` left a `<<<<` prefix; `bash -n` failed). Fixed and re-verified; the correct resolved tree was `d0df86b99aaf96ac22c43ae8033b75c51ef26256`. **Wave 3 FINAL: that resolved tree is now SUPERSEDED by the real commit chain (`60e6e4e` → `533d318` → `3295b14` → `5c57797`) — never cite it as current.** Never cite the void hash. |
| A-12 | Test-slot protocol assumed one lock file serializes all runs | **False in practice:** MIG4 runs pytest under `~/workspace/fr40-test-lock`; the program protocol is `~/workspace/preflight-test-lock`. Two different lock files do not serialize against each other — this caused two failed verification runs in this workstream (9/10 teardown collision, then 10/10 setup errors) before a clean 10/10 re-run. Future verification runs must check `ps` for sibling pytest AND use the program lock. |
| A-13 | "7 migrations" / "8 migrations" counts scattered through historical docs | Per GO/NO-GO §7 (Wave 4): historical reports labelled, not edited. Current per-path counts are §1.2 of this runbook. |
| A-14 | CI run 45000173314 / GitHub Actions billing status (PR9 line 65, approval package R-13) | Re-verified live via `gh run list` 2026-11-23: completed/success, workflow CI, 2026-11-22T07:52:14Z. Actions is NOT billing-blocked for this repo. The billing-block note belongs to Elarigent. |
| A-16 | MIG4-01 (monitoring allowlist rejects `20261123120002`) | **RESOLVED on the hotfix tree** (Wave 3 FINAL / GAPS2 `3295b14`): the allowlist fix accepts `{v1+v2-applied, 20261123120002…}` and rejects `20261123120001…` (monitoring tests 8→9, RED 3/6 → GREEN 9/9). The fix lives on the hotfix tree, NOT on `60e6e4e`. Any future fold-in of `02` into the broader release MUST carry the allowlist fix with it, or the broader tree re-introduces MIG4-01. |
| A-17 | FR-03 docs-branch SHA | **TBD-pending-Wave-4.** FR-03 must name the Wave 4 docs branch tip SHA; that branch is not yet built (§R1). No existing branch SHA satisfies FR-03. |
| A-15 | **`60db429` tree abbreviation transposed in the carried records** — `FINAL_ROLLBACK_REHEARSAL_DELTA.md:107, :127` and the coordinator state both write `bbbbccbe…` | Correct value (verified by `git rev-parse 60db429^{tree}`): `bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab` — first 8 chars `bbbbcceb…` (positions 7–8 transposed in the records). The runbook cites the corrected form. The delta doc itself is a carried verification record and is NOT edited here; the revert sequence in it uses commit SHAs (unaffected) and its proof (HEAD `3e508b4`, tree `78316c03…`) is unaffected. |
| A-18 | **Wave 4 (FINALDOCS, 2026-11-24): three SHAs for Path H, not one** — the Wave 3 runbook named only the file source `5c57797`, leaving the operator to guess which SHA was tested | Path H now states all three wherever it names the candidate (§0, §H1): battery-verified `4d21cad` / `e4ba3cde…` (tested); file source `5c57797` / `3c07117b…` (paste/check/cherry-pick); branch tip `307c548` / `e6030d7f…` (docs-only record). The three trees differ ONLY in docs. |
| A-19 | **Wave 4 (FINALDOCS, 2026-11-24): FR-03 vehicle is now built** — the Wave 3 runbook said the Wave 4 docs branch was "NOT YET BUILT" | FR-03 now names `work/fr40-finaldocs`; the tip SHA is recorded in `NEXT_SESSION_HANDOFF.md` §1 and the Wave 4 coordinator delivery (a doc inside a commit cannot name that commit's own future SHA — the handoff/push log is the authority for the tip SHA, per the preflight precedent). |
| A-20 | **Wave 4 (FINALDOCS, 2026-11-24): execution-risk notice on the baseline-verification exec** (call id `call_01a20a80d4f370ff8c82b75f70361b43`) | The notice fired on a read-only `git rev-parse` / `git branch -a` output (SHA strings and branch names; no file delivered). The flagged content was not executed, run, extracted, or sourced, and was not re-run. Recorded in `~/workspace/fr40-final-logs/finaldocs/01-baseline-verification.log` §5 and `FINAL_EXECUTION_LEDGER.md` (Wave 4 incident); reported to the coordinator, who is asked to confirm the scoping. No test, build, install, or hosted action was run in Wave 4.
| A-21 | **Path H corrections (2026-11-24, `work/fr40-pathh-corrections`)** — (1) §H2 step 3 branch-tip check was invalid (`git rev-parse work/fr40-final` resolves to the tip `307c548`, never `5c57797`); replaced with three-commit verification + sha256 from the battery commit `4d21cad`; migration blob `b4570968…` identical on all three commits. (2) `5c57797` / `4d21cad` / `307c548` separated everywhere (A-5/A-6/A-8, §H6, §H1 scratch row, Wave 3 note). (3) Path H `/health` stays `v1+v2-applied` (RC-3 backend has no B-04 reporting — verified in code, `804e36f` `main.py:163-188`); no doc on this branch expected the `02` filename on Path H. (4) Path R `auth_user_by_id` proacl stays the 5-grantee set (checklist §4.3 corrected; the Path R proacl re-check is on `membership_for_user`). (5) H-then-R stop condition added (§R2 step 6, §R5, §R11): Path R as written is invalidated once Path H runs. (6) §H5 re-grant restricted to separate explicit founder authorization as an emergency. (7) CI jobs reconciled to the actual workflow jobs (§R4, checklist §3.2): `ci.yml` 5 (`api`, `web`, `secrets`, `pip-audit`, `e2e-smoke`) + `docker-smoke.yml` 2 (`docker-smoke`, `render-blueprint`); no Migration or Docs job exists. (8) G-B1 corrected to a latent defect (hotfix package Appendix A, runbook §R1). FR-41 (a) + FR-39 (Path H scope) recorded GIVEN 2026-11-24 ~06:29 PKT (§H2, checklist Phase 0). | Corrected in place on this branch. No SQL, candidate, or workflow file changed. | |

| A-22 | **Post-hotfix milestone (2026-11-24, `work/posthotfix-milestone`)** — Path H executed: FR-41 (a) + FR-39 (Path H scope) GIVEN ~06:29 PKT, `02` applied hosted ~06:32–06:36 PKT, verified ~06:36–06:38 PKT (§H4 steps 1–6 pass); G-B2 closed, N-13 closed. Status corrections in place on this branch: top table verdict Path H AUTHORIZED → EXECUTED (do not re-execute); §1.1 hosted count 6 → 7; §1.2 `work/fr40-final` row 6 → 7 (`00` + `01` still NOT applied hosted); §1.2 file list 6 → 7 (+ `02`); §H6-b G-B2 sentence date-scoped as pre-Path H wording; §R11 state-table "Now" row relabelled as the pre-Path H snapshot. §H2 step 4 (pre-application proacl/ledger preflight) is intentionally unchanged — it now correctly STOPs any re-run of Path H. Full record: `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. | Corrected in place on this branch. No SQL, candidate, or workflow file changed. | |
| A-23 | **Final combined release sequence (2026-11-24, T4, `work/finalunblock-finaldocs`)** — Path R as written (§R1–§R10, staged reproduction of superseded `60e6e4e`) must NOT be executed: FR-02 still named `60e6e4e` (§R2 step 2, Appendix C); §R9 was the 15-revert recovery for the superseded tree; checklist Gate 15 covered the app merge only; FR-03 named `work/fr40-finaldocs`. | New §F governs execution: app candidate `949a5ba` / tree `72223e07…`, docs vehicle `work/finalunblock-finaldocs` @ SHA per final release report; exactly two merges (app first, token-free `--no-ff`, tree `72223e07…`; docs second, `(docs-only) [skip netlify]`, docs-only resolution); 7 CI jobs verified on the combined-tree workflows (byte-identical to the candidate's); rollback is exactly 2 reverts, docs merge first (T1 rehearsal: zero conflicts; wrong order conflicts on 51 files); post-release `/health` is `20261123120002…`, ledger 9 rows. §R11 "None exists yet" is discharged (integrated tree exists). §R1–§R10 remain as the historical Path R record. |
| A-24 | **Dependency risk (2026-11-24, T5 + coordinator addendum)** — OSV 7 findings, all dev-only, plus the unqueried production-closure versions. The battery/T5 statement "production runtime deps clean" was verified ONLY for the versions actually queried; postcss@8.4.31 (production closure, dep of next) was never queried and carries 4 GHSAs. | Corrected: `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` + `docs/security/OSV_FOLLOWUP_POSTCSS.md` placed on this branch; the addendum's updated residual-risk statement governs (postcss@8.4.31: 4 advisories, build-time-only / repo-owned-CSS exposure, no known runtime exploit path in this app; minimatch@10.2.6 GHSA-g3hv dev-only; tslib@2.8.1 clean; npm audit stays BLOCKED). The superseded "production deps clean" claim is NOT repeated in the runbook or checklist. No dependency upgrade into the frozen candidate. | |

## Appendix B — Evidence index (where every number in this runbook comes from)

| Claim | Evidence |
|---|---|
| `main` `23d622d` / tree `78316c03…`; `60e6e4e` / `d5db9edd…`; `134c619` / `6ea59bcf…`; `533d318` / `77d565a6…`; `8f4ca03`; `5c57797` / `3c07117b…` (Wave 3 FINAL carriage) | `git ls-remote` + `git rev-parse` (this workstream, 2026-11-23; Wave 3 FINAL 2026-11-24) |
| Migration `02` sha256 `f92eceea…` | `sha256sum` on `533d318` + on the resolved scratch tree (identical) |
| Migration `02` blob identical on `4d21cad` / `5c57797` / `307c548` (`b4570968…`); sha256 `f92eceea…` from `4d21cad` | `git ls-tree` + `git show 4d21cad:<path> | sha256sum` (this workstream, 2026-11-24) |
| `/health` `schema_version`: `60e6e4e` = max applied migration filename (`main.py:197-229`); `804e36f` = table heuristic `v1+v2-applied` (`main.py:163-188`) | `git show` on both commits (this workstream, 2026-11-24) |
| CI jobs (7): `ci.yml` `api` / `web` / `secrets` / `pip-audit` / `e2e-smoke`; `docker-smoke.yml` `docker-smoke` / `render-blueprint` | Workflows on the combined tree `work/finalunblock-combined` @ `04aa9ed`, verified byte-identical to the candidate's (T1, 2026-11-24) |
| Migrations `00` sha256 `3964d3cf…`, `01` sha256 `7c865b01…` | Gate B record, carried in the approval package §9 |
| Hosted 6 applied, proacl 5-grantee set, project ref | Gate B read-only checks 2026-11-23 + FR-40 hotfix package §1.1 (Management API read-only metadata) |
| Hosted app never calls `auth_user_by_id` | `git grep` on `23d622d`/`60e6e4e`/`533d318` + `render.yaml` AUTH_PROVIDER=supabase (this workstream) |
| Migration `02` independent of `00`/`01` | `grep -c membership_for_user` = 0; hosted-state demo log `06b` (hotfix package §6) |
| Full API 510/3/0 on `533d318`; E2E auth 17/17 | FR-40 hotfix package §6 (logs `~/workspace/fr40-final-logs/fr40/`); mandatory final battery on the exact final tree in `FINAL_INTEGRATION_RECORD.md` (logs `~/workspace/fr40-final-logs/final/`) |
| Gate G2 battery on `60e6e4e` (501/2/0, E2E 57/57) | `FINAL_TEST_VERIFICATION_CONFIRMATION.md` |
| Gate D rollback proof (15 reverts, zero conflicts) | `FINAL_ROLLBACK_REHEARSAL_DELTA.md` (proof HEAD `3e508b4`) — covers the SUPERSEDED `60e6e4e` tree only; see §F.2 / §R9 for the combined tree |
| Combined merge + 2-revert rollback proof (T1) | `work/finalunblock-combined` @ `04aa9ed`, tree `f16d1d55…` (app merge `37f2df5`, tree `72223e07…`; docs merge of `e682fad`; 29 conflicts, all docs-only); rollback rehearsal `~/workspace/finalunblock-logs/t1-combined-merge/rollback.log` (docs revert → `72223e07…`, app revert → `78316c03…`, zero conflicts; wrong order conflicts on 51 files) |
| Netlify build-trigger correction (T3) | `~/workspace/finalunblock-logs/t3-netlify/NETLIFY_BUILD_TRIGGER_CORRECTION.md` — locked build 0 credits, publish 15 credits; `[skip netlify]` governed by the head commit; merge order app-first/docs-second; operator verification checklist §4 |
| Dependency risk (T5 + addendum) | `docs/security/DEPENDENCY_RISK_ASSESSMENT.md` + `docs/security/OSV_FOLLOWUP_POSTCSS.md` (this branch) — OSV 7 findings dev-only; postcss@8.4.31 4 GHSAs build-time-only; npm audit BLOCKED |
| Gate A reproduction (10/10 stages) | `FINAL_STAGED_MERGE_REPRODUCTION.md` |
| Resolved standalone tree `d0df86b9…`, 10/10 | SUPERSEDED (Wave 3 FINAL) by the real chain `60e6e4e` → `533d318` → `3295b14` → `5c57797`. Scratch worktree + logs `~/workspace/fr40-final-logs/runbook/01-scratch-cherrypick-resolution.log`, `03-fr40-tests-resolved-tree-clean.log` (history only). |
| CI run 45000173314 success | `gh run list` (this workstream, 2026-11-23) |
| Post-merge CI gate (7 jobs) | `FINAL_CI_RELEASE_GATE.md` §2 |
| Hosted migration procedure (Option A/B, checks) | `FINAL_HOSTED_MIGRATION_PROCEDURE.md` |
| Scorecard 79% / 94 gaps / 40 open decisions | `FINAL_COMPLETION_SCORECARD.md`, `FINAL_REMAINING_GAPS.md`, `FOUNDER_DECISION_REGISTER.md` (as merged from `work/fr40-gaps`) |

## Appendix C — Exact founder authorization wordings (copy verbatim)

| Decision | Exact reply |
|---|---|
| FR-34 (Path R pre-merge, founder-side) | `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8` |
| FR-02 (Path R) | `FR-02: approve merge + deploy of 949a5ba7f8976d2e086fb4b3c9697c1efc08d0ac (post-hotfix integrated tree 72223e07…, mandatory final battery GREEN on the exact tree: API 512/2/0, web 145/145, E2E 57/57, Docker + drills + rollback PASS; npm audit BLOCKED)` — (2026-11-24 T4 correction: was `FR-02: approve merge + deploy of 60e6e4e (Gate G + G2 verified, rollback proven)`; `60e6e4e` is superseded.) FR-02 authorizes merging the exact candidate; the merge SHA is only knowable after the merge — FR-02 is conditional on post-merge CI passing on the resulting merge SHA. |
| FR-39 (Path R, both migrations) | `FR-39: (a) SQL Editor — authorize applying 20261123120000 + 20261123120001 hosted, in order, with proacl re-check` |
| FR-39 (Path H scope, `02` only) | `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check` |
| FR-41 (a) (Path H) | `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` |
| FR-41 (b) (defer to release) | `FR-41: (b) with the FR-02 release` |
| FR-41 (c) (decline) | `FR-41: (c) decline, accepted risk` |
| FR-03 (docs branch) | **This branch: `work/finalunblock-finaldocs`.** `FR-03: approve merge of work/finalunblock-finaldocs @ <tip-SHA>` — the tip SHA is recorded in the coordinator's final release report; verify with `git rev-parse work/finalunblock-finaldocs` before replying. A reply naming any other branch/SHA authorizes nothing. (2026-11-24 T4 correction: was `work/fr40-finaldocs`; `work/posthotfix-finaldocs` @ `e682fad` is superseded as the vehicle.) |
| FR-35 (recorded at Path R smoke time) | `bogus-login probe run, 403 as expected, log lines only, no audit event` |

A generic "ship it" does not authorize any of them. Each approval is a separate
one-line reply naming its exact commit, file, or scope.
