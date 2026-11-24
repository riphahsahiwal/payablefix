# Final Monitoring Compatibility Report — Gate C (Preflight)

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION (Founder Master
Directive 2026-11-23 ~14:33 PKT). **Gate:** C — monitoring compatibility.
**Worker session:** `1828c286-6a78-4ce7-bf74-05279124cad0`.
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-c`,
branch `work/preflight-gate-c`, from final candidate `ae0e757`.
**Date:** 2026-11-23. **Status:** DONE — fix implemented, TDD-verified, committed,
pushed branch-only. No merge, no deploy, no hosted change, $0 spent.

> **Wave 4 correction (2026-11-23, final-docs worker):** this report was
> written against `ae0e757`, where the newest migration — and therefore the
> post-deploy `schema_version` — was `20261123120000_decider_membership_lookup.sql`.
> On the canonical release tree `work/preflight-gate-g` @ `60e6e4e` (tree
> `d5db9edd…`) the newest migration is `20261123120001_membership_lookup_revoke_anon.sql`
> (Gate B), and Gate G found the Gate C allowlist still naming the old value
> (defect **G-01**, fixed in `60db429`, verified live in the Gate G2 battery:
> live value ACCEPTED, pre-deploy `v1+v2-applied` still ACCEPTED, superseded
> `20261123120000` now REJECTED). Every post-deploy value in this report is
> corrected in place below to `20261123120001…`; the Gate C diff in §5 is kept
> verbatim as the as-committed Gate C diff on `ae0e757` (historical record) and
> is annotated, not rewritten. The live allowlist is
> `{v1+v2-applied, 20261123120001_membership_lookup_revoke_anon.sql}` — see
> `.github/workflows/monitoring.yml` on `60e6e4e`.

> **Post-hotfix correction (2026-11-24, combined merge):** the live allowlist on the release tree is now `{v1+v2-applied, 20261123120002_auth_user_by_id_revoke_anon.sql}`
> — the FR-40 hotfix added migration `02` (see `.github/workflows/monitoring.yml` on `work/posthotfix-candidate` @ `949a5ba`); `20261123120001…` is now likewise
> superseded (it means the FR-40 migration is missing). The Wave 4 corrections above describe the `60e6e4e` canonical tree and are preserved as that tree's record.
## 1. Baseline re-verified (before starting)

- Main `23d622d` (`23d622dcf420fc082e3dcc7e449a59366febf4d6`).
- Final candidate `work/21pct-final-integrated` @ `ae0e757`
  (`ae0e7578feff51ba3de1221680e831e5313e48db`), tree
  `a61139be42238b3a5ba8f2be5ea40795fb36a775` — matches the coordinator's
  baseline.
- The assigned worktree `preflight-gate-c` did **not** exist when this
  task started (no such directory, no such branch). It was created from
  `ae0e757` as `work/preflight-gate-c` and set up per the brief
  (symlinks: root `.env`, `apps/api/.venv`, `apps/web/node_modules`
  from the main checkout).
- No execution-risk notice fired at any point in this workstream.

## 2. The workflow + health behaviour as found

### 2.1 Monitoring workflow — `.github/workflows/monitoring.yml`

- Schedule `17 */6 * * *` UTC (00:17/06:17/12:17/18:17 UTC) plus
  `workflow_dispatch`. **Schedule unchanged by this fix.**
- `permissions: contents: read`; no checkout step (deliberately reads
  nothing from the repo); `concurrency: group: monitoring-probe`,
  `cancel-in-progress: false`; job timeout 15 minutes.
- Three steps: (1) Netlify site + `/login` 200 + tagline grep;
  (2) Render `/health` with bounded retries (3 attempts, 90 s apart,
  60 s timeouts), then an inline `python3 -c` assertion block;
  (3) bogus-login probe expecting 403 `FORBIDDEN`
  ("Password login is disabled").
- The health assertion as found (lines 57–68):

```python
import json
h = json.load(open('/tmp/health.json'))
assert h['status'] == 'ok', h
assert h['db'] == 'up', h
# B-04 changed /health to report the exact migration
# filename; production still runs the pre-B-04 code, so
# this probe keeps the old value UNTIL the B-04 deploy
# lands — then update it to the filename pattern.
assert h['schema_version'] == 'v1+v2-applied', h
assert h['llm_provider'] == 'none', h
assert h['erp_adapter'] == 'mock', h
print('health OK:', h)
```

- There is **no monitoring helper script**: the check is inline Python
  in the workflow. The fix therefore lives in the workflow file itself.
  The no-checkout posture was deliberately preserved (a probe that
  depends on a repo checkout fails for the wrong reason when checkout
  fails); no checkout step was added.

### 2.2 Health behaviour — `apps/api/src/ap_invoice/main.py:195-245`

- `GET /health` returns `status` (`ok` if DB up, else `degraded`),
  `db` (`up`/`down`), `llm_provider`, `erp_adapter`, and
  `schema_version`.
- B-04: `schema_version` is the latest filename in
  `public.schema_migrations` (`SELECT max(filename) ...`); if the
  tracker table is absent or the query fails, it falls back to the
  table-existence heuristic (`v1-not-applied` / `v1-applied` /
  `v1+v2-applied`). If the DB is unreachable, `db` is `down`,
  `status` is `degraded`, and `schema_version` stays at its initial
  `v1-not-applied`. The endpoint never raises.
- The newest migration in `supabase/migrations/` on the final tree is
  `20261123120001_membership_lookup_revoke_anon.sql` (Gate B corrective
  migration; **Wave 4 correction:** Gate C wrote `20261123120000…` here
  because that was newest on `ae0e757` — G-01/`60db429` moved the value),
  so that filename is the exact expected post-deploy `schema_version`.
  Verified: `db-migrate.sh` output on the shared test DB lists it as
  "already applied", and `test_health_b04.py` asserts
  `/health` returns exactly `max(filename)` from the tracker.

### 2.3 Docker-smoke consistency — `.github/workflows/docker-smoke.yml:127-133`

- Already fixed in `ae0e757` (P8/INT): the smoke assertion is the
  generic filename regex
  `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"`. It accepts **any**
  well-formed migration filename. The monitoring fix is deliberately
  stricter (exact two-value allowlist, §3) because monitoring is the
  standing production probe: a generic filename match there would
  silently pass a deployment that applied the wrong migrations. The
  two assertions are consistent in direction (both accept the new
  filename, both reject the old heuristic) and differ only in
  strictness, which is the correct split: docker-smoke guards "a
  migration filename is reported", monitoring guards "the known
  schema state is reported". The docker-smoke fix was **not**
  re-litigated or changed.

### 2.4 The defect as found

- Production still runs pre-B-04 code, so it currently reports
  `v1+v2-applied` and the workflow passes today.
- The moment the release deploys, `/health` will report
  `20261123120001_membership_lookup_revoke_anon.sql` (**Wave 4
  correction:** Gate C wrote `20261123120000…`; G-01 corrected it) and
  the workflow's bare equality assertion will fail every scheduled run
  (4×/day) until someone edits the workflow — i.e. shipping `ae0e757`
  as-is ships a failing monitoring check. (On the canonical tree the
  fix is already in: the allowlist in `monitoring.yml` accepts the new
  value — see the header note.) The workflow's own comment
  acknowledged this ("then update it to the filename pattern") but no
  update had been made.

## 3. Transitional assertion design

### 3.1 Exact accepted values (allowlist, nothing else)

| Value | Meaning |
|---|---|
| `v1+v2-applied` | Pre-deploy production state (current live backend). |
| `20261123120001_membership_lookup_revoke_anon.sql` | Post-deploy state (newest migration on the canonical tree; **Wave 4 correction** — Gate C named `20261123120000…`, superseded by the Gate B migration; G-01, `60db429`). |

### 3.2 Exact rejected values

- Missing `schema_version` key (now via `h.get(...)` → `None`, a
  clean `AssertionError` carrying the full body, instead of a bare
  `KeyError`).
- Any other filename, including the older B-04 filename
  `20261115130001_fix_auth_uid_empty_claims.sql`, the **superseded
  `20261123120000_decider_membership_lookup.sql`** (Wave 4 / G-01: that
  value now means the Gate B security migration is missing, so it must
  FAIL the probe), and any future migration filename (e.g.
  `20261199999999_some_future_migration.sql`).
- All legacy heuristic values other than the pre-deploy one:
  `v1-applied`, `v1-not-applied`.
- Malformed values: empty string, trailing whitespace
  (`v1+v2-applied `), any non-string / wrong-type value (not a set
  member → rejected).
- Any body whose `status` is not `ok` or whose `db` is not `up`,
  regardless of `schema_version` — including the real db-down body
  (`status: degraded`, `db: down`, `schema_version: v1-not-applied`).

### 3.3 What was deliberately NOT done

- **No "any non-empty string" assertion.** That would hide a real
  database problem (missing migrations, tracker absent, wrong
  migrations applied) — the exact failure the probe exists to catch.
- **No generic filename regex** (unlike docker-smoke). Monitoring must
  pin the known schema state; a regex would pass a deploy that
  applied an unexpected migration set.
- **No hosted schedule change.** Cron `17 */6 * * *` untouched.
- **No post-deployment hotfix.** The fix is in the release tree
  before deployment, so no untested edit is needed after the deploy
  to silence failures.
- **No change to the other two probe steps** (site/login check,
  bogus-login 403 probe) or to `llm_provider` / `erp_adapter`
  assertions.

### 3.4 Follow-up (owed after the deploy is confirmed live)

Once the deployed backend is confirmed reporting the new filename
and monitoring has passed on it, narrow the allowlist to the filename
only (remove `v1+v2-applied`). The workflow comment records this.
Until then the old value must stay: removing it now would break
monitoring during the pre-deploy window. This follow-up is a separate
change, not part of this fix.

## 4. Implementation (TDD, red → green)

### 4.1 The fix — `.github/workflows/monitoring.yml` only

The single equality assertion was replaced with an exact two-value
membership check (full diff in §6). The rest of the workflow is
byte-identical.

### 4.2 Test design

New test file `apps/api/tests/unit/test_monitoring_workflow.py`
(7 tests). The tests execute the **real snippet extracted verbatim
from the workflow file** (only the health-file path substituted for a
scratch file), so a green suite proves the shipped workflow — not a
mirror of it — behaves as specified. The file also guards that the
workflow stays valid YAML with its schedule intact.

| # | Test | Required behaviour |
|---|---|---|
| (a) | `test_old_schema_version_accepted_during_transition` | `v1+v2-applied` → exit 0 |
| (b) | `test_new_schema_version_accepted_after_deploy` | `20261123120000_decider_membership_lookup.sql` → exit 0 — **as run on `ae0e757`; on the canonical tree the test's `NEW_SCHEMA_VERSION` is `20261123120001_membership_lookup_revoke_anon.sql` (G-01, `60db429`) and a new test `test_superseded_schema_version_rejected` covers the old value** |
| (c) | `test_missing_schema_version_rejected` | key absent → non-zero |
| (d) | `test_unknown_schema_version_rejected` | future filename, older filename, `v1-applied`, `v1-not-applied`, `""`, trailing-whitespace value → non-zero |
| (e) | `test_health_status_failure_rejected` | `status: degraded` → non-zero |
| (f) | `test_database_down_state_rejected` | real db-down body (`degraded`/`down`/`v1-not-applied`) → non-zero |

### 4.3 Test evidence

| Run | Log | Result |
|---|---|---|
| RED (before fix) — first attempt | `~/workspace/preflight-final-logs/gate-c/01-red-run.log` | 3 failed / 4 passed — failed for the **wrong** reason: the extracted snippet kept its YAML indentation (`IndentationError`) and PyYAML reads the `on:` key as boolean `True`. Test-harness bugs, not the feature. Fixed the harness (`textwrap.dedent`, `data.get("on", data.get(True))`) and re-ran. |
| RED (before fix) — corrected harness | `~/workspace/preflight-final-logs/gate-c/02-red-run.log` | **1 failed / 6 passed** — exactly test (b), failing at `assert h['schema_version'] == 'v1+v2-applied'` against the new filename. This is the reported bug, reproduced by the test before any production code changed. |
| GREEN (after fix) | `~/workspace/preflight-final-logs/gate-c/03-green-run.log` | **7 passed in 3.34 s** (all six required cases + YAML/schedule guard). |
| Ruff on the new test file | `~/workspace/preflight-final-logs/gate-c/04-ruff.log` | `All checks passed!` (one finding fixed during the run: PLW1510 missing explicit `check=False` on `subprocess.run`.) |
| Existing B-04 health tests | `~/workspace/preflight-final-logs/gate-c/05-health-b04.log` | **2 passed in 12.68 s** (both B-04 tests; confirms `/health` returns the new migration filename on the final tree). |

### 4.4 Existing monitoring/workflow tests

There were **no** pre-existing monitoring/workflow tests in the repo
(grep for `monitoring` across `apps/api/tests/` and `scripts/`:
zero hits). The nearest existing coverage is the B-04 integration
test `apps/api/tests/integration/test_health_b04.py` (2 tests: `/health`
returns the latest applied migration filename; it is not one of the
old heuristic values). It was run as the regression check for the
health behaviour this fix depends on: **2 passed in 12.68 s**
(`test_health_schema_version_is_latest_applied_migration`,
`test_health_schema_version_is_not_the_old_heuristic`), log
`~/workspace/preflight-final-logs/gate-c/05-health-b04.log`. This
independently confirms, against the live test DB on the final tree,
that `/health` returns `20261123120000_decider_membership_lookup.sql`
— the exact value the new monitoring assertion accepts **on the
`ae0e757` tree (Wave 4: on the canonical tree the value is
`20261123120001_membership_lookup_revoke_anon.sql`; the B-04 tests
still pass — Gate G2 ran them as part of the 501-test suite)**.

## 5. Exact tree diff introduced by this fix

Branch `work/preflight-gate-c` vs base `ae0e757` (final candidate).
**3 files, +472/−5:** the workflow fix, the new test file, and this
report. No other file touched.

```
 .github/workflows/monitoring.yml            | 19 ++++++++++++++-----
 apps/api/tests/unit/test_monitoring_workflow.py | new file
```

Workflow diff (complete — **Gate C's as-committed diff on `ae0e757`,
kept verbatim as a historical record; the post-deploy value in it was
later corrected `20261123120000` → `20261123120001` by G-01 in `60db429`**):

```diff
@@ -57,11 +57,20 @@ jobs:
           h = json.load(open('/tmp/health.json'))
           assert h['status'] == 'ok', h
           assert h['db'] == 'up', h
-          # B-04 changed /health to report the exact migration
-          # filename; production still runs the pre-B-04 code, so
-          # this probe keeps the old value UNTIL the B-04 deploy
-          # lands — then update it to the filename pattern.
-          assert h['schema_version'] == 'v1+v2-applied', h
+          # Transitional (Gate C, preflight): /health reports the exact
+          # applied migration filename since B-04, so the post-deploy
+          # value is the new migration filename while pre-deploy
+          # production still reports the old heuristic value. Accept
+          # EXACTLY these two known states — nothing else — so the
+          # probe passes both before and after the deploy but still
+          # fails on any unexpected, missing, or malformed schema
+          # value. Follow-up once the deploy is confirmed live:
+          # narrow this to the filename only.
+          accepted_schema_versions = {
+              "v1+v2-applied",  # pre-deploy (current production)
+              "20261123120000_decider_membership_lookup.sql",  # post-deploy
+          }
+          assert h.get("schema_version") in accepted_schema_versions, h
           assert h['llm_provider'] == 'none', h
           assert h['erp_adapter'] == 'mock', h
           print('health OK:', h)
```

## 6. Consequence — a newly verified final candidate is required

- The fix changes the release tree, so `ae0e757` / tree `a61139be…`
  is **no longer the final candidate**. The integration phase must
  fold this branch's diff (§5) into the new canonical tree and
  re-verify it.
- **Which release gates must re-run on the new canonical tree:**
  the full Gate G battery (the new tree has not had a full run), and
  the monitoring check itself must be re-verified against the new
  tree's workflow file (the Gate C tests live in the new tree, so
  they re-run as part of the suite). The docker-smoke assertion is
  unaffected by this change (different file, different assertion)
  but re-runs with the suite anyway. No gate can be carried over
  from `ae0e757` to the new tree on the strength of this report
  alone.
- Nothing in this fix requires a founder decision. The §3.4
  narrowing follow-up is a post-deploy change for the integration /
  release procedure, not a gate on this release.

## 7. Discrepancies and open items

1. **Assigned worktree did not exist.** The brief stated worktree
   `preflight-gate-c` / branch `work/preflight-gate-c` from `ae0e757`;
   neither existed at task start. Created as specified; baseline
   SHAs verified first (see §1). No impact on the work.
2. **Stale `v1+v2-applied` expectations in docs (pre-existing, not
   introduced by this fix; out of Gate C scope, recorded for the
   integration/docs phase):**
   - `docs/operations/MONITORING.md` §4 item 2 (manual check):
     "confirm `ok` / `up` / `v1+v2-applied` / `mock`" — stale since
     B-04. (§2 of the same file already documents the filename
     correctly.)
   - `docs/operations/HEALTH_CHECK_RUNBOOK.md:17,47` — expects
     `schema_version: v1+v2-applied`.
   - `API.md:64` and `DATABASE.md:73` — still describe `/health`
     `schema_version` as the table-existence heuristic, not the B-04
     migration-ledger read. Pre-existing on `ae0e757`.
   - `docs/project/RELEASE_SEQUENCE_24PCT.md:193` and
     `CI_GATE_24PCT.md:180` — already recorded as stale in the
     preflight state (same `v1+v2-applied` expectation); Gate C does
     not change them.
3. **No pre-existing monitoring tests existed** (§4.4). The new test
   file is the first coverage of the monitoring workflow. The
   workflow file itself is not exercised by CI (it has no checkout
   and no unit-test hook in `ci.yml`); the Gate C tests run with the
   API unit suite and are the only automated guard on the workflow
   content.
4. **Long shared-test-lock waits.** The preflight `flock` queue is
   contended across Wave 1 workers (waits of ~8–10 minutes per
   pytest run were observed). No test was skipped because of it;
   all required runs completed.
5. **Branch HEAD / tree hash:** the fix itself is commit
   `90d96def553421775059a801f37da4d71c6d9a11`, tree
   `3b503d5a94d51310fe9dfb129c08d8dbfdd23339` on branch
   `work/preflight-gate-c` (this report's §7.5 was finalised in a
   follow-up commit on the same branch; the branch-tip HEAD and tree
   at push time are in the coordinator handoff). Commit messages
   carry `[skip netlify]`; pushed branch-only, no PR.

## 8. Boundaries observed

$0 spent. No merge into main. No deploy/publish. No hosted changes
(including no change to the hosted monitoring schedule). No financial
actions. No customer contact. No real data (synthetic `/health`
bodies only in tests; the test DB already held the P6-01 migration
from prior work — no migration was applied by this task). No
credentials exposed or handled. Push is branch-only with
`[skip netlify]`; no PR created. No execution-risk notice fired.
