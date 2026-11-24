# Release Sequence — 24% Program (Candidate 1A)

**Workstream:** CI (CI/CD and release engineering). **Branch:**
`work/24pct-ci-gate` (from `docs/master-completion-report` @ `9f695c8`).
**Status: DRAFT — no step here has been executed. No merge, no
deploy, no publish, no PR.** Every step below requires the
founder/coordinator go-ahead named in the step. If any step fails,
stop at that step; do not skip ahead.

Companion document: `docs/project/CI_GATE_24PCT.md` (§14 CI
strategy: trigger table, safe-pre-merge-CI verdict, post-merge
gate proposal, `docker-smoke` path-filter finding, drafted workflow
changes). This file is the sequence; that file is the evidence and
the gate. Read both before executing.

## 1. What is being released (exact identity)

| Field | Value |
|---|---|
| Candidate | Candidate 1A — code candidate (OPEN-1 resolved, Option A: approved invoices are terminal for direct correction; ADR-0008 on the branch) |
| Branch | `rc/27pct-code-candidate-a` (pushed to origin) |
| Source commit | `8dcb9a9cd210f3d0b760b20c09ec69ace02152c1` |
| Source tree | `7936da8cc9a2e85a4aebe25d99fd0459cea87c46` |
| Parent | `031c68d` (one commit on top; no rebase, no history rewrite) |
| Base | `origin/main` @ `23d622d` (`23d622dcf420fc082e3dcc7e449a59366febf4d6`) — verified still the origin/main head at time of writing |
| Diff vs main | **40 files, +6,521/−86** |
| Diff vs `031c68d` | 5 files, +298/−8 (Option A only) |
| Merge simulation (this workstream) | `git merge-tree --write-tree origin/main 8dcb9a9` → `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`, **exactly the candidate tree, no conflicts** |

**If the final HEAD changes** (any new commit on top of `8dcb9a9`,
or main moving from `23d622d`), this sequence is void for the new
HEAD until: the new SHA + tree are recorded here, the
`merge-tree` simulation is re-run, and the local battery + CI gate
are re-established against the new tree. Do not substitute a
different SHA into the steps below.

## 2. What changes (backend / frontend / database)

### Backend — a Render redeploy IS required

Production backend is Render deploy `dep-dc0jj5m1egvs7385fp1g` @
`804e36f`; the candidate's backend differs.

| File | Change in one line |
|---|---|
| `apps/api/src/ap_invoice/services/erp_posting.py` | ERP posting reliability (P1): re-check + lock, terminal-guard enforcement |
| `apps/api/src/ap_invoice/services/invoices.py` | Invoice service reliability fixes (P1) |
| `apps/api/src/ap_invoice/services/exceptions.py` | Exception-service fixes (P0/P1) |
| `apps/api/src/ap_invoice/api/invoices.py` | API-layer guard changes (P0) |
| `apps/api/src/ap_invoice/auth.py` | Auth changes (P0) |
| `apps/api/src/ap_invoice/integrations/erp.py` | ERP adapter contract work (P1) |
| `apps/api/src/ap_invoice/services/repo.py` | Repo fix incl. D-4 approved-invoice correction FK fix (P0) |
| `apps/api/tests/integration/test_p0_adversarial.py` | New: 25 adversarial tests (P0) |
| `apps/api/tests/integration/test_p1_reliability.py` | New: reliability tests (P1) |
| `scripts/restore-drill.sh` | New: restore-drill script (P1) |
| `eval/*` (`run_27pct.py`, `generator_27pct.py`, `_ocr_worker_27pct.py`) | New: OCR eval harness (P2) — eval-only, not shipped |
| `docs/adr/0008-approved-invoices-terminal.md`, `docs/erp/*`, `docs/recovery/*`, `docs/security/AUDIT_27PCT.md`, `docs/demo/*`, `docs/ocr/*`, `docs/project/*` | Docs + ADR (no runtime effect) |
| `.github/workflows/docker-smoke.yml` | Path-filter widened (migrations, DB scripts, `pyproject.toml`/`uv.lock`) + comment — CI only, no runtime effect |

### Frontend — a Netlify publish IS required

Shipped web code changed: `apps/web/app/(app)/exceptions/[id]/page.tsx`,
`apps/web/app/(app)/invoices/page.tsx`,
`apps/web/app/(app)/page.tsx`, `apps/web/lib/api.ts`, plus tests
(`__tests__/p2-frontend-fixes.test.tsx`,
`__tests__/security-headers.test.tsx`) and E2E specs
(`e2e/p2-frontend-fixes.spec.ts`, `e2e/security-headers.spec.ts`).

### Database dependencies — NONE (verified)

**Zero files under `supabase/migrations/`** in the diff vs main
(`git diff --name-only 23d622d 8dcb9a9 -- supabase/migrations`
returns nothing). No schema change, no RLS change, no seed change,
no migration rollback to prepare. The hosted Supabase project is
not touched by this release at all. (The local test/dev databases
were re-seeded by the E2E runs — standard seed data, no production
effect.)

## 3. CI evidence — stated honestly

- **Local-only, on the exact tree.** Full battery green on
  `8dcb9a9` / tree `7936da8c`, verified by the coordinator: API
  346 passed / 3 skipped / 0 failed; adversarial file 25/25;
  restricted-role RLS 21/21; vitest 137/137; tsc, ESLint,
  `pnpm build` exit 0; full E2E 46/46 in a single clean run;
  Docker gate via buildah green (fail-closed, healthy start,
  app-role confirmed); ruff/mypy clean; secret scan and pip-audit
  clean. Logs:
  `~/workspace/ap-invoice-exception-agent-worktrees/27pct-rc4-open1a-logs/`.
- **No GitHub Actions run exists for `8dcb9a9`.** No safe
  pre-merge route exists: branch pushes trigger nothing
  (`push` is main-only); the only trigger that would reach the
  candidate is a PR, and a PR would build an unapproved Netlify
  deploy preview (see `CI_GATE_24PCT.md` §3 for the evidence and
  the rejected alternatives). **Never claim CI ran on this
  candidate.**
- **Post-merge CI is therefore the first hosted-CI run of this
  tree** and is a hard gate before any deploy
  (`CI_GATE_24PCT.md` §6): CI (all 5 jobs) + Docker smoke (real
  production image, real start) on the merge SHA, plus
  tree-equality (`<merge>^{tree}` =
  `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`).

## 4. Pre-deployment checks (after the post-merge CI gate passes)

Run these **after** §5 step 2 (post-merge CI green) and
**before** any redeploy. All are founder-dashboard or read-only
actions; none is executed by this workstream.

1. **Render service identity.** The live service is `payablefix`
   (Free tier) per the brief; `render.yaml` in the repo names the
   service `ap-invoice-api`. Confirm in the Render dashboard that
   the service to redeploy is the one serving
   `https://payablefix.onrender.com`, and that its settings match
   the blueprint: Docker runtime, `dockerfilePath:
   apps/api/Dockerfile`, `healthCheckPath: /health`, `plan: free`,
   `autoDeploy: false`. If the dashboard disagrees with the
   blueprint, stop and resolve it — do not redeploy on an
   assumption. (The drafted `render-blueprint` CI job checks the
   repo side of this; it cannot check the dashboard side.)
2. **Render environment variables unchanged.** No new env vars are
   needed for this release (no new integration, no LLM change:
   `LLM_PROVIDER=none`, `ERP_ADAPTER=mock`,
   `OCR_ENGINE=text_layer` per the live `/health`). Confirm the
   dashboard still holds `DATABASE_URL` (app role
   `ap_invoice_app`, never superuser) and the Supabase keys. Do
   not rotate, add, or re-enter secrets as part of this release.
3. **Netlify credit balance — fresh read.** Last verified
   **192.8/300 on 2026-11-22 00:42 PKT**; one publish costs a flat
   **15 credits** → **177.8 projected** after this publish.
   That projection is arithmetic, not a verified balance. **Re-read
   the balance in the Netlify dashboard (Billing → General)
   immediately before publishing**; the DOCS workstream owns the
   re-verification. Per `docs/operations/RELEASE_CHECKLIST.md`
   §3: the balance after this publish must stay above zero, and if
   it would not, stop and tell the founder — do not publish. Also
   confirm auto-publishing is still LOCKED (the publish in §5
   step 4 is a manual dashboard publish of the built deploy, not
   an auto-publish).
4. **CORS allow-list (pre-check).** Render `CORS_ORIGINS` must
   allow the production origin `https://payablefix.netlify.app`
   only. Note it before the release so the post-deploy check (§5
   step 5) has something to compare against.
5. **Freeze the tree.** No further merges to main between the CI
   gate and the deploys. If anything lands on main in between,
   the deployed commit is no longer the gated tree — stop and
   re-gate.

## 5. Deployment sequence (exact order — do not reorder)

### Step 0 — Founder approval (gate, not a formality)

Founder approval must name the exact commit `8dcb9a9`
(Candidate 1A). A generic "ship it" does not authorise this
sequence. Record the approval (who, when, exact SHA) in the
execution ledger before Step 1.

### Step 1 — Merge (coordinator/founder git action)

```
git merge --no-ff rc/27pct-code-candidate-a
```

- Merge commit, **never squash, never fast-forward**, message
  **without** `[skip netlify]` (else Netlify skips that push's
  build and there is nothing to publish — see `CI_GATE_24PCT.md`
  §6.1).
- Immediately verify: `git rev-parse <merge-sha>^{tree}` =
  `7936da8cc9a2e85a4aebe25d99fd0459cea87c46`, and the merge has
  exactly 2 parents (`23d622d...`, `8dcb9a9...`). If either check
  fails, stop — do not proceed to CI, do not deploy.
- Push `main` only after the tree check passes.

### Step 2 — Post-merge CI gate (hard gate, no deploy before it)

Wait for the push-triggered runs **on the merge SHA** and require
all green: CI (5 jobs) + Docker smoke (real image build + actual
start + `/health` + restricted-role check). Exact commands and
pass criteria: `CI_GATE_24PCT.md` §6.2–6.3. **Any failure or any
tree mismatch = NO-GO: stop, report, do not deploy.**

### Step 3 — Render redeploy FIRST (backend before frontend)

Founder dashboard action (`autoDeploy: false`, so this is manual):

1. Redeploy the `payablefix` service from the merged `main`
   head (the merge SHA from Step 1 — not `8dcb9a9` directly, not
   an older deploy). Record the new Render deploy ID and time.
2. Wait for the deploy to report Live, then verify `/health`
   (bounded retries for cold starts — Render free tier sleeps):
   ```
   curl -fsS https://payablefix.onrender.com/health
   # require: {"status":"ok","db":"up","schema_version":<allowlisted>,
   #           "llm_provider":"none","erp_adapter":"mock"}
   # allowlisted schema_version (Gate C + G-01, Wave 4 correction —
   # the old bare `v1+v2-applied` expectation was stale since B-04):
   #   `v1+v2-applied` (pre-deploy production) OR
   #   `20261123120001_membership_lookup_revoke_anon.sql` (post-deploy).
   # The superseded `20261123120000…` value = STOP (Gate B migration missing).
   ```
   `db` must be `up` and `schema_version` must be one of the two
   allowlisted values above. Any other value = stop, do not proceed to
   Netlify.
3. Read-only smoke against the live API (no writes, no financial
   action): `GET /health` as above; confirm a bogus login is
   refused with 403 `FORBIDDEN` "Password login is disabled"
   (the monitoring probe's exact expectation); confirm the login
   page path on the API is not leaking anything new. Do **not**
   approve, reject, correct, upload, or post anything on
   production during this smoke.
4. If Step 3 fails: **do not publish the frontend.** Roll back
   the backend first (see §7), then diagnose. A new frontend
   talking to a broken backend is strictly worse than the old
   frontend talking to a broken backend.

### Step 4 — Netlify publish SECOND (frontend after verified backend)

Founder dashboard action, only after Step 3 is fully green:

1. Confirm the fresh credit balance from §4 step 3 (must stay
   above zero after the 15-credit publish).
2. Publish the built deploy for the merged `main` head via the
   dashboard (auto-publishing stays LOCKED; this is a manual
   publish of the built deploy, per the RC-2/RC-3 pattern).
   Record the new Netlify deploy ID and publish time, and the
   balance after publishing (balance minus 15).
3. Confirm the build log shows "Using Next.js Runtime" and the
   Functions page lists functions. **0 functions means the
   runtime missed again (the 2026-11-16 incident) — stop and fix
   it; do not call the release done.**

### Step 5 — Post-deployment smoke (hosted, read-only first)

1. Site: `https://payablefix.netlify.app/` and `/login` load and
   contain "AI reads and explains. Deterministic code decides.
   Humans approve." (the monitoring probe's exact assertion).
2. API: `/health` as in Step 3 (re-check after the frontend
   publish — the backend must be unaffected).
3. Auth path: bogus login → 403 `FORBIDDEN`, "Password login is
   disabled".
4. CORS: preflight from the production origin
   `https://payablefix.netlify.app` returns 200; preflight from
   an unrelated origin is refused (never a wildcard).
5. Read-only data check: SELECT-only count verification before
   and after (per the Candidate 1A package) — no production rows
   created, modified, or deleted by this release.
6. The next scheduled 6-hourly monitoring probe
   (`monitoring.yml`) is passive confirmation, not a gate — but
   if it goes red within the first cycle, treat it as a release
   regression until proven otherwise.

### Step 6 — Record and close

1. Update `docs/operations/RELEASE_CHECKLIST.md` rollback
   targets to the new deploy IDs (it still lists the 2026-11-17
   targets — see `CI_GATE_24PCT.md` §7).
2. Record in the execution ledger: merge SHA, tree hash, CI run
   IDs + conclusions, Docker smoke run ID, Render deploy ID,
   Netlify deploy ID + publish time, credit balance before/after,
   smoke results.
3. The docs branch (`docs/master-completion-report` @ `9f695c8`,
   incl. this file's branch) merges **separately, after** this
   release, as a docs-only change with `[skip netlify]` — it must
   not ride on this release's publish. Its workflow files are an
   old base and it never touched them (verified: empty diff since
   merge-base `f2ced52`), so merging it takes main's workflow
   files silently; still, verify that after its merge.

## 6. Rollback targets (before the release — do not overwrite until §5 step 6)

| Layer | Rollback target | How to roll back |
|---|---|---|
| Web (Netlify) | Deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` (published RC-3) | Publish that deploy again from the Netlify dashboard (re-publish a prior deploy; no code change, no new build). |
| API (Render) | Deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` | Redeploy that prior Render deploy from the dashboard. |
| Git (if merged but not yet deployed) | Do not deploy; revert the merge: `git revert -m 1 <merge-sha>` on main | See §7 for what the revert restores. |
| Database | None — no migration in this release | Nothing to roll back. |

## 7. Irreversible operations

**None in the release itself, except one spend:**

- **Netlify 15 credits, once published.** The credits are not
  refunded if the publish is later rolled back. That is the only
  non-recoverable cost; it is why §4 step 3 (fresh balance read)
  precedes §5 step 4.
- Merge: revertible (`git revert -m 1 <merge-sha>`).
- Render redeploy: re-redeployable to the prior deploy (§6).
- Netlify publish: re-publishable to the prior deploy (§6).
- No data deletion, no migration, no schema change, no secret
  rotation, no hosted financial action, no customer contact in
  this release. No production data is written by any step except
  the deploys themselves.

**Correction to the Candidate 1A package's revert wording.**
`FINAL_RELEASE_CANDIDATE_PACKAGE.md` (Candidate 1A rollback plan)
says reverting the merge "restores `031c68d`'s tree exactly". That
is incorrect. `git revert -m 1 <merge-sha>` applies the inverse of
(merge tree − first-parent tree); the merge tree is the candidate
tree `7936da8c` and the first parent is main @ `23d622d`, so the
revert restores **main @ `23d622d`'s tree** — i.e. the pre-release
production tree — not `031c68d`'s tree (`031c68d` is the
pre-Option-A tree, which was never on main). The operational
conclusion is unchanged (revert = back to RC-3 production), but
the wording matters if anyone diffs the reverted tree expecting
`031c68d`.

## 8. What this sequence deliberately does NOT include

- No PR creation (would trigger an unapproved Netlify preview;
  see `CI_GATE_24PCT.md` §3).
- No change to Netlify settings, Render settings, or hosted
  secrets.
- No hosted Supabase action of any kind (no migration to apply).
- No change to the monitoring schedule or probe.
- No adoption of the drafted workflow changes
  (`CI_GATE_24PCT.md` §5) — those are proposals for review, to
  be merged separately after this release, not smuggled into it.
- No docs-branch merge (separate, after, §5 step 6.3).
- No spending beyond the single 15-credit Netlify publish.
