# PayableFix — Release Approval Checklist (operator-ready)

**Branch:** `work/fr40-finaldocs`. **Status:** 2026-11-24 (Wave 4
FINALDOCS). **Purpose:** the ONE concise checklist an operator
follows to release. It is not a report and not a plan — every line
is a check with a stop condition. **Do not tick a box on memory or
on an old verification. Re-verify at the time you run it.**

**Two paths, two verdicts — never combine them:**
- **Path H** (standalone FR-40 hotfix): hotfix candidate
  `work/fr40-final` @ `4d21cad`, tree `e4ba3cde…` (file source
  `5c57797`, tree `3c07117b…`; branch tip `307c548`, docs-only).
- **Path R** (broader release): app candidate
  `work/preflight-gate-g` @ `60e6e4e`, tree `d5db9edd…`.
- **Docs:** this branch, `work/fr40-finaldocs` (tip SHA per the
  push log `~/workspace/fr40-final-logs/finaldocs/` + the Wave 4
  coordinator delivery — a doc inside a commit cannot name that
  commit's own future SHA).

**Current verdicts: Path H EXECUTED 2026-11-24 ~06:32–06:36 PKT (FR-41 (a) + FR-39 (Path H scope) GIVEN ~06:29 PKT; verified ~06:36–06:38 PKT — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`). Path R: NO-GO.** This checklist is the path to GO for Path R; it does not claim GO.

---

## Phase 0 — Founder authorizations (Batch A, in order)

| # | Check | Exact authorization wording | Stop if |
|---|---|---|---|
| 0.1 | **FR-41 (a)** — hotfix application authorized (Path H only) | `FR-41: (a) authorize applying the prepared FR-40 hotfix for auth_user_by_id hosted, via the FR-39 channel, with proacl re-check` — **GIVEN 2026-11-24 ~06:29 PKT; EXECUTED ~06:32–06:36 PKT** (see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`); do not re-execute | Reply text does not match verbatim. A "yes" to preparing it is NOT approval to apply it. |
| 0.2 | **FR-39** — hosted migration channel authorized | Path H scope: `FR-39 (Path H scope): authorize applying ONLY 20261123120002_auth_user_by_id_revoke_anon.sql hosted, via (a) SQL Editor, with proacl re-check` — **GIVEN 2026-11-24 ~06:29 PKT; EXECUTED ~06:32–06:36 PKT**. Path R scope (both migrations) is a SEPARATE decision and is NOT given. | Channel not named, or migration list not exact. |
| 0.3 | **FR-34** — Netlify lock re-verified (founder dashboard action, pre-merge) | `FR-34: Netlify lock verified [date + time] — Auto Publishing Locked on 6b01eda00da4112d6b93b5c8` | Lock not re-verified today. Last verification was 2026-11-21 ~01:41–01:43 PKT — STALE. |
| 0.4 | **FR-02** — app release authorized (Path R only) | `FR-02: approve merge + deploy of 60e6e4e (Gate G + G2 verified, rollback proven)` | Not approved 2026-11-23 ~14:33 PKT. Still NOT approved. |
| 0.5 | **FR-03** — docs release authorized | `FR-03: approve merge of work/fr40-finaldocs @ <tip-SHA>` | Tip SHA not confirmed from the push log. |

**Batch B and Batch C are NOT part of this checklist** — FR-01/FR-04/
FR-05 (hosted recovery, spend, hold lift) are separate decisions
that gate real customer data, not the release itself. Never bundle
them into one authorization.

---

## Phase 1 — Pre-merge verification (Path R only; skip for Path H)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 1.1 | App tree is the canonical tree | `git rev-parse 60e6e4e^{tree}` = `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40` | Any other tree. **Do NOT add anything to `60e6e4e`** — a change invalidates the Gate D rollback proof and the Gate G battery. |
| 1.2 | Docs tree is this branch tip | `git rev-parse HEAD^{tree}` matches the tip tree in the push log | Mismatch — the docs being merged are not the docs that were verified. |
| 1.3 | No uncommitted / unpushed drift | `git status` clean; branch pushed; `[skip netlify]` on every commit | Drift exists. Commit or discard it first — never merge a dirty tree. |
| 1.4 | Netlify credits re-read | Dashboard balance read today; one publish costs 15 credits; last read 192.8/300 on 2026-11-22 00:42 PKT (NOT current) | Balance unknown or < 15 credits. Do not publish on a stale balance. |

---

## Phase 2 — Merge (Path R only)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 2.1 | Staged merges land on `main` in order | Follow `FINAL_CANONICAL_RELEASE_RUNBOOK.md` §R2; record each merge SHA | Any merge conflicts or any stage skipped. |
| 2.2 | **Tree equality on merged `main`** | `git rev-parse main^{tree}` = `d5db9edd…` (the canonical tree) | Any other tree — the merge did not reproduce the verified tree. Roll back (see Phase 7). |

---

## Phase 3 — Post-merge hosted CI (Path R only)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 3.1 | GitHub CI runs on the merge SHA | CI run appears for the merge commit on `main` | No run appears — `workflow_dispatch` cannot gate the first merge; CI triggers are push-to-main + PRs only. |
| 3.2 | **All 7 required jobs green** | `ci.yml` (5): `api` (API — ruff, mypy, pytest), `web` (Web — lint, test, build), `secrets` (Secret scan), `pip-audit` (Dependency audit — pip-audit), `e2e-smoke` (E2E smoke — login, approve, reject); `docker-smoke.yml` (2): `docker-smoke` (Docker build and start), `render-blueprint` (Render blueprint references check). All green on the merge SHA. (The old list — API, Web, E2E, Docker, Security, Migration, Docs — was wrong: there is NO Migration job and NO Docs job in either workflow.) | Any job red, skipped, or missing. Hosted CI has NEVER run on any candidate tree — do not claim it green until this run is green. |
| 3.3 | Branch protection re-check | Required-checks enforcement re-tested (it 403'd in preflight) | Still unenforceable — record it; the CI result above is the gate, not the protection setting. |

---

## Phase 4 — Hosted migrations (FR-39 channel)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 4.1 | Channel is the FR-39-authorized channel | Named in the FR-39 reply | Channel differs from the authorization. |
| 4.2 | Migrations applied in order | Path R: `20261123120000…` then `20261123120001…`. Path H: `20261123120002…` only. | Wrong order, wrong file, or a file applied twice. |
| 4.3 | **proacl re-check** | Path H: `auth_user_by_id` proacl = `{postgres, ap_invoice_app, service_role}` after applying `02`. Path R: `auth_user_by_id` proacl — pre-Path H it remained the 5-grantee set `{postgres, anon, authenticated, service_role, ap_invoice_app}` (`02` is NOT part of Path R); Path H executed 2026-11-24, so it is now the 3-grantee set `{postgres, ap_invoice_app, service_role}` — the Path R proacl re-check is on `membership_for_user` = `{postgres, ap_invoice_app, service_role}`. | Path H: `anon`/`authenticated` still present — the G-B2 oracle is still open; roll back per runbook §H5 (separate authorization). Path R: `membership_for_user` still shows `anon`/`authenticated` — the G-B1 fix did not land. |
| 4.4 | `/health` schema version | Path R (alone): `schema_version` = `20261123120001…`. Path H: still `v1+v2-applied` (the RC-3 backend has no B-04 filename reporting; the `02` migration does not change the version string). **If Path H ran first, Path R as written must NOT run — after H-then-R the value is `20261123120002…` (new backend reports the max applied migration filename); see runbook §R11.** | Any other value. |
| 4.5 | Monitoring allowlist | Path R (alone): `20261123120001…` accepted. Path H: the live probe (monitoring.yml on `main`) asserts exactly `v1+v2-applied` — UNCHANGED (no backend ships, so the `02` value never appears on Path H; the 02-accepting allowlist lives on the hotfix tree only). After H-then-R: `20261123120002…` must be accepted — the new tree must carry the GAPS2 allowlist fix (runbook §R11). | Monitoring rejects the live value. |

---

## Phase 5 — Deploy (Path R only)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 5.1 | Render redeploy | New deployment ID recorded; `/health` responds 200 with the expected `schema_version` | `/health` timeout or wrong version. Render free-tier sleep is NOT a pass — wait for a real 200. |
| 5.2 | Netlify publish | Published from the lock-verified commit `6b01eda00da4112d6b93b5c8` lineage; 15 credits consumed; balance re-read | Published from any other commit, or credits not re-read. |
| 5.3 | Limited hosted smoke | `FINAL_CANONICAL_RELEASE_RUNBOOK.md` smoke steps; FR-35 recorded: `bogus-login probe run, 403 as expected, log lines only, no audit event` | Any smoke step fails, or the bogus-login probe returns anything other than 403. |

---

## Phase 6 — Post-release hold (explicit)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 6.1 | **Hold stays ACTIVE** | No invoice action, no real data, no real ERP, no charges, no customer contact beyond the founder-led interview track | Anyone proposes lifting the hold as part of the release — FR-05 is a separate founder decision, prohibited until gates pass. |
| 6.2 | B-05 monitoring window verdict | Owed 2026-11-29 (2 window rows logged in `docs/operations/MONITORING_SCHEDULE_LOG.md`) | Verdict not recorded by the date — chase it; do not silently drop it. |
| 6.3 | Post-deploy follow-up | Narrow the monitoring allowlist to the filename only (remove `v1+v2-applied`) | Not done — record as owed, with a date. |

---

## Phase 7 — Rollback (if any gate fails)

| # | Check | How to verify | Stop if |
|---|---|---|---|
| 7.1 | Git rollback (Path R) | Revert the staged merges in reverse order; `main` tree returns to `78316c03…` (pre-release tree). Gate D proof: 15 reverts, 0 conflicts, on `3e508b4`. | Revert conflicts — do not force-push; escalate to the coordinator. |
| 7.2 | Migration rollback (Path H) | **No routine rollback.** Re-grant (`FR40_SECURITY_HOTFIX_PACKAGE.md` §10) ONLY on separate explicit founder authorization as an emergency when a legitimate caller is proven failing with `permission denied for function auth_user_by_id`; it restores the vulnerability. Otherwise there is no rollback (no code ships). If the migration itself failed mid-apply, re-run the idempotent file. | Re-grant performed without separate authorization — escalate. proacl still shows `anon`/`authenticated` after a re-applied revoke — the oracle is still open; escalate. |
| 7.3 | Hosted state | Netlify re-publish from the pre-release commit if a publish went out; Render redeploy to the pre-release deployment | Any step unverified — record exactly what is live and what is not. |
| 7.4 | Record | Write the rollback into `FINAL_EXECUTION_LEDGER.md` with SHAs, times, and what failed | No record — an unrecorded rollback is an unverified state. |

---

## Never claim

- **CI green** — unless Phase 3 ran green on the merge SHA.
- **Lock verified** — unless FR-34 was re-verified today.
- **Migration applied** — unless Phase 4 ran on the FR-39 channel with the proacl re-check.
- **Release live** — unless Phase 5 smoke passed.
- **Hold lifted** — unless FR-05 was separately approved.
- **Backup exists** — no hosted backup exists today (FR-01 open).

## Sources (full procedures, not repeated here)

- `FINAL_CANONICAL_RELEASE_RUNBOOK.md` — the single executable runbook.
- `FR40_SECURITY_HOTFIX_PACKAGE.md` — hotfix package + rollback.
- `FINAL_CI_RELEASE_GATE.md` — post-merge CI gate.
- `FINAL_ROLLBACK_REHEARSAL.md` — rollback proofs.
- `FOUNDER_DECISION_REGISTER.md` §1A — decision batches A/B/C.
- `DRAFT_ACCELERATED_COMPLETION_REPORT.md` — the 16-item final report.
