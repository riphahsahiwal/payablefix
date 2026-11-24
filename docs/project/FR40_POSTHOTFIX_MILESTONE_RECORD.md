# FR-40 Post-Hotfix Milestone Record — Path H executed + verified (2026-11-24)

**Workstream:** W1 (docs/milestone), PayableFix Post-Hotfix Release Completion program.
**Branch:** `work/posthotfix-milestone` (from `work/fr40-pathh-corrections` @ `d6170fa`).
**Date:** 2026-11-24 (all times PKT unless noted).
**Status:** the FR-40 security hotfix (G-B2 / N-13) is **APPLIED HOSTED and VERIFIED**.
G-B2 is **CLOSED**; N-13 is **CLOSED** — the first gap closed since the Final 21%
program. Nothing was merged, deployed, published, spent, or charged. The
financial-action hold stays **ACTIVE**. Path R (broader release) stays **NO-GO**.

This record reconciles the post-application evidence. It does NOT duplicate the
execution procedure: the procedure and its authorization record live in
`docs/project/FINAL_CANONICAL_RELEASE_RUNBOOK.md` §H1–§H7 (Path H corrections
branch `work/fr40-pathh-corrections` @ `d6170fa`) and in
`docs/project/FR40_SECURITY_HOTFIX_PACKAGE.md` §9–§11. This record cites §H2/§H4
and records the outcome against them.

## 1. Timeline (PKT, 2026-11-24)

| When | What |
|---|---|
| ~06:29 | Founder **GIVES** FR-41 (a) + FR-39 (Path H scope) — exact wordings in §2. Path H becomes authorized for execution. |
| ~06:32–06:36 | Migration `20261123120002_auth_user_by_id_revoke_anon.sql` **applied hosted** via Supabase SQL Editor (Option A, runbook §H3): paste + run → "Success. No rows returned"; tracking INSERT into `public.schema_migrations` done. |
| ~06:36–06:38 | Parent independently **re-verifies read-only** via the Management API + smoke test (§H4 steps 1–6, §4 below). All six checks pass. |

## 2. Authorizations (as given — exact wordings, runbook §H2 steps 1–2)

- **FR-41 (a), GIVEN 2026-11-24 ~06:29 PKT:**
  `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check`
- **FR-39 (Path H scope), GIVEN 2026-11-24 ~06:29 PKT:**
  `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check`

FR-41 (b) ("with the FR-02 release") was NOT given and is NOT treated as given.
FR-39 for the Path R scope (both migrations `00` + `01`) was NOT given. FR-02,
FR-03, FR-34, FR-01, FR-04, FR-05 were NOT given by this event and remain open.

## 3. File identity (verified locally on this branch against runbook §H1)

| Item | Value |
|---|---|
| Migration file | `supabase/migrations/20261123120002_auth_user_by_id_revoke_anon.sql` (54 lines) |
| sha256 | `f92eceea45c54d69517af1084d652b7a2e775e2423883a8699c02507c4567481` (verified: `git show 4d21cad:<file> \| sha256sum`) |
| Blob | `b4570968b2f9cba083528c2431343083d709ba93` (identical on `4d21cad`, `5c57797`, `307c548`) |
| Battery-verified candidate | `work/fr40-final` @ `4d21cadcbaec4612cf1650f51052d8eb794df227` (`4d21cad`), tree `e4ba3cde…` |
| File source | `work/fr40-final` @ `5c5779746b55c82b63b19f0c9ab8eccc609773f1` (`5c57797`), tree `3c07117b…` |
| Branch tip (record only) | `work/fr40-final` @ `307c54870459c1c13468c88d44ecc03e10dda5bd` (`307c548`), tree `e6030d7f…` |
| Channel | Supabase SQL Editor, Option A (runbook §H3) — the only channel verified as working as written. Option B (`validate-hosted-supabase.sh` apply mode) remains BLOCKED as written and was not used. |
| Applying session | `postgres` (SQL Editor default), project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`). |

## 4. Verification — runbook §H4 steps 1–6, all pass

Evidence below is the parent's independent read-only re-verification
(~06:36–06:38 PKT), taken as the verified baseline for this workstream. This
workstream ran no hosted checks of its own (parent owns hosted state) and no
test suites (docs only).

| §H4 step | Expected (runbook) | Observed | Result |
|---|---|---|---|
| 1. Proacl read-back | Exactly `{postgres=X/postgres, ap_invoice_app=X/postgres, service_role=X/postgres}` — no `anon`, no `authenticated`, no PUBLIC | `{postgres, service_role, ap_invoice_app}` — `anon` + `authenticated` GONE (was `{postgres, anon, authenticated, service_role, ap_invoice_app}`) | **PASS** — grantee set matches the expected set exactly. (The parent's read-back is reported as the grantee set; the `=X/postgres` privilege suffixes are the runbook's expected-value form — the REVOKE removes the grantees entirely, which is what the set shows.) |
| 2. Tracking row | 1 row for `20261123120002_auth_user_by_id_revoke_anon.sql` in `public.schema_migrations` (7 rows total: the 6 in §1.2 + `02`) | Ledger 7 rows incl. `02` | **PASS** |
| 3. Hosted smoke | Supabase login as a pilot user → `/auth/me` 200 → one read-only API call; no `permission denied`, no new 500s | Read-only approver smoke test passed: dashboard 24 invoices / 9 open exceptions, list 24, detail loads, no errors, no financial action; Netlify `/login` 200 | **PASS** on the approver smoke evidence — login + read-only API reads exercised end to end with no errors. Note: the `/auth/me` 200 status in the runbook's step-3 form was not separately quoted in the verification handoff; the smoke result (dashboard + list + detail all loading) is the evidence recorded. |
| 4. `/health` | Still `{"status":"ok","db":"up","schema_version":"v1+v2-applied",…}` — `20261123120002` does NOT appear (RC-3 backend has no B-04 filename reporting) | `/health` ok, `schema_version` `v1+v2-applied` | **PASS** |
| 5. Monitoring probe | Next scheduled probe asserts `v1+v2-applied` (the `monitoring.yml` on `main`) and should PASS; no monitoring change needed | `/health` is unchanged at `v1+v2-applied`, which is exactly what the probe asserts — the precondition holds | **Precondition met** — no probe run was observed inside the ~06:36–06:38 verification window, so no probe result is claimed. The next scheduled run is the first live check of this step. |
| 6. Counts after | All denominators identical to §H2 step 5; audit-event count grown by zero | Unchanged: 24 invoices / 15 exceptions (9 open) / 6 approvals / 2 memberships / 81 audit events; INV-2026-207 still open (status `exception`) | **PASS** — audit events 81 before and after (grown by zero, as §H4 requires: a migration application writes no audit row). |

Runbook §H4 step 7: *"Close G-B2 in the gap register only after steps 1–6 all
pass."* Steps 1–6 pass (step 5 as a met precondition with the next scheduled
probe run still to be observed). G-B2 is closed (§5).

## 5. Closure case — N-13 / G-B2

### N-13 acceptance criterion (register, "Acceptance criteria (FR-40 GAPS initial pass)")

> "Corrective migration built + tested locally on `work/fr40-hotfix` @ `533d318`
> (migration `20261123120002`, registered in all 4 lists, regression test 10/10
> with red/green demonstrated, focused re-run 10/10 on the GAPS2 tree — log 03);
> hosted proacl re-checked as `{postgres, ap_invoice_app, service_role}`"

Evidence required: "Branch SHA + test log + hosted proacl read-back".

Match, element by element:

| Criterion element | Evidence |
|---|---|
| Migration built + tested locally on `533d318` | `533d318` (tree `77d565a6…`): migration `20261123120002`, sha256 `f92eceea45c5…`; FR-40 suite 10/10 (RED 2 failed/8 passed → GREEN 10/10); focused regression 81/0; full API 510/3/0; E2E auth 17/17 clean rerun. Wave 3 battery on the exact final tree `4d21cad`: API 511/3/0, web 145/145, E2E 57/57, Docker + drills PASS, Phase 16 rollback RED→GREEN→RED→GREEN. |
| Registered in all 4 lists | `scripts/db-migrate.sh:23`, `scripts/migrate-ci.py:36`, `scripts/validate-hosted-supabase.sh:73`, `apps/api/tests/integration/conftest.py:122` (apply) + `:143` (record) — runbook §H1. |
| Hosted application (the N-13 entry's "Required": "authorize + build … + register + test; apply hosted via the D-9 channel (N-14); re-check the hosted proacl") | FR-41 (a) + FR-39 (Path H scope) GIVEN ~06:29 PKT (§2); applied hosted via SQL Editor (Option A — the D-9 channel as decided for this scope) ~06:32–06:36 PKT, "Success. No rows returned", ledger INSERT done. |
| Hosted proacl re-checked as `{postgres, ap_invoice_app, service_role}` | Parent Management API read-back ~06:36–06:38 PKT: `{postgres, service_role, ap_invoice_app}` — same set, `anon` + `authenticated` gone. |

**N-13: CLOSED.** Status in `FINAL_REMAINING_GAPS.md`: Founder-blocked →
Completed + verified. First gap closed since the Final 21% program.

### G-B2 closure criterion (Gate B review §6)

> "Recommended fix (separate founder-authorized step): a new migration revoking
> EXECUTE on `auth_user_by_id` from `anon` and `authenticated` (same guarded
> pattern as `20261123120001`), registered in all four lists, with a regression
> test and a post-application proacl re-check."

Match: migration `02` (guarded revoke, same pattern as `01`) applied hosted
§1–§3; registered in all four lists (§5 table above); regression test 10/10
with red/green demonstrated; post-application proacl re-check passed (§4
step 1). **G-B2: CLOSED.** The live unauthenticated id/email oracle over
`auth.users` no longer exists on the hosted pilot.

No criterion is unmet. The two noted limits are not closure criteria: step 3's
`/auth/me` 200 was not separately quoted (smoke evidence recorded instead), and
step 5's next scheduled probe run has not yet been observed (precondition met).

## 6. Scorecard — before / after (existing methodology, executed weights unchanged)

Weights (executed): `[15, 10, 10, 8, 8, 10, 10, 5, 10, 5, 4, 5]` = 100.
Methodology unchanged from the preflight re-issue: overall = weighted mean;
core = mean of areas 1–8; readiness = weighted mean of areas 1, 2, 9, 10, 12
over 45; path = mean of (overall rounded, area-12 score, readiness rounded).

| # | Area | Weight | Before | After | Δ | Why |
|---|---|---|---|---|---|---|
| 1 | Financial security | 15 | 92 | **93** | +1 | G-B2 remediated live (§4–§5). See the judgment note below. |
| 2 | Auth & sessions | 10 | 76 | 76 | 0 | No change. |
| 3 | Matching | 10 | 90 | 90 | 0 | No change. |
| 4 | OCR | 10 | 87 | 87 | 0 | No change. |
| 5 | ERP | 8 | 82 | 82 | 0 | No change. |
| 6 | DB / RLS / audit | 10 | 92 | 92 | 0 | No change. |
| 7 | Testing | 10 | 89 | 89 | 0 | No change. |
| 8 | CI & DevOps | 5 | 81 | 81 | 0 | Hosted CI still never run. |
| 9 | Backup | 10 | 40 | 40 | 0 | Hosted gate still unmet (FR-01). |
| 10 | Ops | 5 | 71 | 71 | 0 | N-15 fix still unmerged; B-05 verdict still owed 2026-11-29. |
| 11 | Documentation | 4 | 94 | 94 | 0 | Documentation alone does not raise the score. |
| 12 | Customer validation | 5 | 35 | 35 | 0 | 0 interviews, 0 commitments. |

Arithmetic (recomputed in Python with the executed weights):

- Overall: 7,913 / 100 = **79.13 → 79%** before; 7,928 / 100 = **79.28 → 79%** after.
  **Overall stays 79% rounded — unchanged.** (Even under the stricter reading in
  the judgment note below, overall would be 79.13 → 79%. The headline is
  unaffected by that call either way.)
- Core: 689 / 8 = 86.125 → 86% before; 690 / 8 = 86.25 → 86% after. **Unchanged.**
- Readiness (software-only): 3,070 / 45 = 68.22 → 68% before; 3,085 / 45 =
  68.56 → **69%** after. **Moves 68% → 69% rounded** (area 1 is a readiness
  input). Effective real-data readiness stays **0** until the hosted recovery
  gate (FR-01) passes.
- Path: (79 + 35 + 68) / 3 = 60.67 → 61% before; (79 + 35 + 69) / 3 = 61.0 →
  **61%** after. **Unchanged.**

**Judgment note — why area 1 recovers now (and the honest counter-reading).**
The scorecard's own milestone section pre-wrote the rule for exactly this event:
*"FR-41 (a) + FR-39 channel, then hosted proacl re-check passes: M-1 becomes
'remediated live'; N-13 closes (first gap closed since the Final 21% program);
area 1 recovers."* That event has now occurred exactly as specified, and the
live HIGH it names is closed by independent hosted read-back — the strongest
evidence class in this program, not documents. The −1 was for TWO HIGHs; the
live one (G-B2) is gone, and the other (G-B1) has no live hosted exposure — the
`membership_for_user` function does not exist hosted yet, so there is nothing
for `anon`/`authenticated` to invoke there; its fix (migration `01`, 14/14
tests) is built and verified locally but still unapplied hosted and unmerged,
tracked by N-12, which stays founder-blocked and open. Area 1 returns to 93 —
the level credited in the Final 21% program before Gate B's adverse findings —
not above it. Counter-reading, recorded honestly: the scorecard's "What would
move the score next" section splits the recovery as "part" (FR-39 + both
migrations applied hosted) and "the rest" (FR-40 applied hosted). If the
coordinator rules the single point requires BOTH events, area 1 reverts to 92
(one-line change: overall 79.28 → 79.13, still 79% rounded; readiness 69% →
68%). This record follows the milestone section's explicit rule; the reversion
path is stated here so the call is checkable, not hidden.

**Gap counts — before / after** (register, 94 gaps total, unchanged):

| Status | Before (GAPS2) | After |
|---|---|---|
| Completed + verified | 37 | **38** (N-13) |
| Implemented, not sufficiently tested | 5 | 5 |
| Still missing, locally implementable | 0 | 0 |
| Founder-blocked | 31 | **30** |
| Customer-blocked | 5 | 5 |
| Infra/budget-blocked | 4 | 4 |
| No longer necessary | 12 | 12 |
| **Total** | **94** | **94** |
| **Actionable** | **45** | **44** |

Remainder split: eng 5/44 × 21 = 2.39 ≈ **2**; founder 30/44 × 21 = 14.32 ≈
**14**; customer 5/44 × 21 = 2.39 ≈ **2**; infra 4/44 × 21 = 1.91 ≈ **2**.
Rounded parts sum to **20** (unrounded parts sum to 21.00 — rounding artifact,
same treatment as before).

**Milestone scorecard:** M-1 (FR-40 hotfix) VERIFIED LOCAL → **REMEDIATED LIVE**;
M-2 (engineering gaps completed + verified this milestone) 0 → **1** (N-13).
M-3–M-8 unchanged: canonical release passes local gates only; production NOT
deployed; hosted recovery NOT demonstrated; customer discovery 0/10; validation
0/5; paid pilot — no commitment.

## 7. What did NOT change

- `main` @ `23d622d` (RC-3) unchanged; no merge, no deploy, no Netlify publish,
  no Render redeploy, $0, no Netlify credits spent.
- Financial-action hold **ACTIVE** (FR-05 not given; D-05/FR-05 untouched).
  No invoice action, no real data, no real ERP, no charges.
- Path R (broader release) stays **NO-GO**: FR-02/FR-03 NOT approved, FR-34
  outstanding, hosted CI never run. Running Path R as written is now ALSO
  blocked by §R11: Path H ran first, so the hosted ledger is 7 rows and the
  last-migration health assumption (`20261123120001…`) no longer holds — Path R
  needs the new integrated tree built, verified, and approved by its new SHA
  first; do not re-apply `02`.
- N-12 (G-B1) stays founder-blocked and open: migration `01` still unapplied
  hosted and unmerged. N-14 (D-9 channel) stays founder-blocked for the Path R
  scope (both migrations) — only the Path H scope (`02` only, SQL Editor) was
  decided. N-15 stays founder-blocked (merge + deploy + narrowing owed).
- Hosted migration count is now **7 applied** (`02` added); `00` and `01` are
  still NOT applied hosted. The monitoring probe on `main` still asserts
  `v1+v2-applied` and is unaffected (no code ships on Path H).
- Customers: 0 interviews, 0 commitments, 0 paying customers (unchanged).
- Backout (§H5) was NOT performed and is NOT authorized: re-granting EXECUTE
  to `anon`/`authenticated` would RESTORE the vulnerability and needs separate
  explicit founder authorization as an emergency measure (proven legitimate
  caller failing with `permission denied for function auth_user_by_id` — none
  is known).

## 8. Sources and limits (honest)

- Hosted evidence in §4 is the parent's independent read-only re-verification
  (Management API + smoke test, 2026-11-24 ~06:36–06:38 PKT), taken as the
  verified baseline for this workstream per the directive. This workstream ran
  NO hosted checks, NO test suites, and NO live browser checks.
- File identity in §3 was verified locally by this workstream (`git rev-parse`
  for `4d21cad` / `5c57797` / `work/fr40-final`; `sha256sum` and blob hash of
  the migration file at `4d21cad`).
- The two step-3/step-5 notes in §4 are the only verification gaps: the
  `/auth/me` 200 status was not separately quoted, and the next scheduled
  monitoring probe run has not yet been observed. Neither is a closure
  criterion; both are recorded here rather than smoothed over.
- `PLAN.md` carries no FR-40 section (it is the 2026-11-14–18 product plan,
  untouched by Wave 4), so no PLAN.md line was added. The §H4 step 7 record
  lives in this milestone record + the `FINAL_EXECUTION_LEDGER.md` post-hotfix
  entry, which is the docs line's execution record.
- Dated pre-application reports were NOT rewritten: each carries a dated
  status addendum at the top pointing here. Only living documents were
  corrected in place (scorecard, register, decision register, ledger, runbook
  status, checklist, hosted procedure, handoff, hotfix package, ops deployment
  register, cost review, backup-responsibilities note).
