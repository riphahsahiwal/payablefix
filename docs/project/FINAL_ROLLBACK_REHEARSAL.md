# PayableFix — Final Rollback Rehearsal (Gate D)

**Status:** rehearsal complete 2026-11-23 ~15:40 PKT. **Verdict: ROLLBACK PROVEN (Git).**
**Scope of the verdict:** the Git rollback simulation only. No deployment
rollback was tested — the frontend/backend redeploy procedure in §6 is
documented from the release tree's own rollback checklist, not executed.
No hosted change was made, nothing was merged, deployed, or spent.

**Canonical release tree rehearsed:** branch `work/preflight-integration` @
`4eab8b700bdc5892c758241d1a509b216705992f`, tree
`dbdb344d7440646ac69aef104cac67968b4412fa`.
**Pre-release main:** `23d622d`, tree `78316c03435ee1f3596e6d9688a68fbd1fe0e468`.
**Scratch branch:** `work/preflight-gate-d-scratch`, worktree
`~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-d`
(kept in place for coordinator inspection; never merged, never pushed).
**Main untouched:** verified `23d622d` before the first revert and after the
last one.

**Logs:** `~/workspace/preflight-final-logs/gate-d/`
`01-enumeration.md`, `02-revert-sequence.md`, `03-tree-verification.md`,
`04-workflow-restore.md`, `05-db-rollback-note.md`.

## 1. Commit inventory — what the release introduces (23d622d..4eab8b7)

- **Total: 116 commits — 27 merges, 89 normal commits.**
- **First-parent chain: 13 commits** (8 merges + 5 normal). The release line
  is this chain; the other 103 commits live on merged side branches.
- Full per-commit inventory (SHA, parents, subject, merge/normal) is in log
  `01-enumeration.md` (both first-parent order and full topo-order).

First-parent chain, chronological (each merge's mainline parent is the
previous chain commit — verified from `git log --format=%P` for all 8):

| # | Commit | Kind | Subject |
|---|--------|------|---------|
| 1 | `072f3dc` | merge, `-m 1` mainline `23d622d`, 2nd parent `9b80d9f` | final: merge docs candidate B @ 9b80d9f (docs-only) |
| 2 | `1001c4f` | merge, mainline `072f3dc`, 2nd parent `d17a9c7` | final: merge code candidate A @ d17a9c7 |
| 3 | `4ffdd18` | normal | final: fix ADR README table row break (ADR-007/008 joined) |
| 4 | `f484010` | merge, mainline `4ffdd18`, 2nd parent `b365b73` | Merge work/24pct-ocr (Phase 3 OCR) |
| 5 | `df333b8` | normal | fix(ci): docker-smoke /health assertion must match B-04 schema_version filename |
| 6 | `0e6f54b` | merge, mainline `df333b8`, 2nd parent `bb61f56` | Merge work/21pct-p6-security (P6-01 fix + migration 20261123120000) |
| 7 | `5b32e05` | merge, mainline `0e6f54b`, 2nd parent `4b1d819` | Merge work/21pct-p7-erp |
| 8 | `aa333d8` | merge, mainline `5b32e05`, 2nd parent `ffa7da4` | Merge work/21pct-p10-code |
| 9 | `db595c5` | normal | Port P9 step-7 RLS verification into the final tree |
| 10 | `ae0e757` | normal | Include step-7 drill-script wiring (left unstaged in db595c5) |
| 11 | `2141e0d` | merge, mainline `ae0e757`, 2nd parent `9f45da1` | Merge Gate B: membership_for_user migration security audit (migration 20261123120001) |
| 12 | `d8822b3` | merge, mainline `2141e0d`, 2nd parent `816bf8c` | Merge Gate C: transitional monitoring schema assertion fix |
| 13 | `4eab8b7` | normal | Integration record: canonical tree is Gate B + Gate C on ae0e757 |

Side-branch content (not reverted individually — see §2): docs-B side
(`9b80d9f`, incl. 8 internal merges: P3 commercial docs, DOCS metrics,
docs-candidate merge, GAP reconciliation, founder register, customer
readiness, docs reconciliation, CI gate); code-A side (`d17a9c7`, incl.
RC-4 code candidate P0+P1+P2, OPEN-1 Option A `8dcb9a9`, sec-hardening,
auth-rls, ERP, front, backup, OCR eval, session-expiry, project
assessment); OCR tip `b365b73`; P6 tip `bb61f56`; P7 tip `4b1d819`;
P10 tip `ffa7da4`; Gate B commit `9f45da1`; Gate C commits `90d96de` +
`816bf8c`.

## 2. Revert method — why 13 reverts, not 116

The rollback reverts the **13 first-parent commits in reverse chronological
order**. Each merge revert (`git revert -m 1`) undoes that merge's whole
side branch wholesale. Reverting all 116 commits individually would be
wrong: side-branch ancestry is shared (e.g. `8dcb9a9` is an ancestor of
`d17a9c7`, of the OCR tip `b365b73`, and of the P6/P7/P10 branch tips), so
individual reverts would double-revert shared commits and fail. The
13-revert sequence is the correct and complete inverse of the release line.

## 3. Revert sequence (reverse chronological order)

All commands run in the scratch worktree as
`Team MAD <riphahsahiwal@users.noreply.github.com>`, with `--no-edit`.
After every revert the HEAD tree was checked against the expected parent
tree — all 13 matched exactly (full output in log `02-revert-sequence.md`).

| Step | Reverted | Revert commit | Resulting tree = expected parent tree |
|------|----------|---------------|----------------------------------------|
| 1 | `4eab8b7` (normal) | `aaade17f4a3c609f34f290ba614a77370fbbc5d5` | `a094db27…` = `d8822b3` |
| 2 | `d8822b3` (merge Gate C, `-m 1`, mainline `2141e0d`) | `e0a9e3e0d893391336913ddbaf9a30c78f410884` | `7c3fdf86…` = `2141e0d` |
| 3 | `2141e0d` (merge Gate B, `-m 1`, mainline `ae0e757`) | `e75843f0013b9770f528337fa81e54b73918481c` | `a61139be…` = `ae0e757` |
| 4 | `ae0e757` (normal) | `b374b7ad938534f8fa9d202bd94ef6c820c9382f` | `8720f0d1…` = `db595c5` |
| 5 | `db595c5` (normal) | `f3241171f5ce4d2d11a2937de371358a76a9cbbe` | `606c7447…` = `aa333d8` |
| 6 | `aa333d8` (merge P10, `-m 1`, mainline `5b32e05`) | `e776f48ceb632d6c57375894f5e4faf394b284ad` | `8160e873…` = `5b32e05` |
| 7 | `5b32e05` (merge P7, `-m 1`, mainline `0e6f54b`) | `8f71bd395351f330985f986a46874b04bc7d8174` | `5b9b25cc…` = `0e6f54b` |
| 8 | `0e6f54b` (merge P6, `-m 1`, mainline `df333b8`) | `4ab6f6a7fa2ed62621dbbb39882ebb90e4b69d98` | `df565822…` = `df333b8` |
| 9 | `df333b8` (normal) | `ecdc9f47bbe956efd37046e06e996b00144deeb6` | `eb2336f9…` = `f484010` |
| 10 | `f484010` (merge OCR, `-m 1`, mainline `4ffdd18`) | `9c3c2fe164fc81a48fddef12e34c92909d9d6658` | `c18a1ff6…` = `4ffdd18` |
| 11 | `4ffdd18` (normal) | `0b619f0d673b643d636c064e79229448552cb427` | `2cee1781…` = `1001c4f` |
| 12 | `1001c4f` (merge code A, `-m 1`, mainline `072f3dc`) | `8f6b4ced279a968f68e8fa2f441011f917295383` | `88fb973a…` = `072f3dc` |
| 13 | `072f3dc` (merge docs B, `-m 1`, mainline `23d622d`) | `b957744672494db0f8573cfa7dd7177d1737635b` | `78316c03…` = `23d622d` (TARGET) |

Exact commands (in order):

```bash
git revert --no-edit 4eab8b700bdc5892c758241d1a509b216705992f
git revert --no-edit -m 1 d8822b3b6766fd32318d90fa35530731b20198bb
git revert --no-edit -m 1 2141e0d292900560369e082c47b30994c2b9c804
git revert --no-edit ae0e7578feff51ba3de1221680e831e5313e48db
git revert --no-edit db595c5d2c546cf2f29e9a96da307920edaed9a7
git revert --no-edit -m 1 aa333d8724233985c7d17e0844b649db06fbfddc
git revert --no-edit -m 1 5b32e05eb4683c2460fcdaf762f0c0353b942d5d
git revert --no-edit -m 1 0e6f54b62b1e3ece689d5209bd9c3933f37d383e
git revert --no-edit df333b826075e6598d159912e736d162558dea28
git revert --no-edit -m 1 f484010d32a9df31eecdc99deb1bfe93ee48ce48
git revert --no-edit 4ffdd185ceb1bde1adde2e8f5410948c5be31508
git revert --no-edit -m 1 1001c4fc6e9a5e28dded5f89162a49141bf4c7b5
git revert --no-edit -m 1 072f3dc2f93ea9f0b773277072dba6595bd24560
```

## 4. Conflicts

**None.** All 13 reverts applied cleanly on the first attempt; no manual
resolution, no `--continue`, no conflicted file at any step. No repeat
attempt was needed, so there is no failure/repeat history.

## 5. Tree-equality proof

At revert HEAD `b957744672494db0f8573cfa7dd7177d1737635b`:

- `git rev-parse 'HEAD^{tree}'` = `78316c03435ee1f3596e6d9688a68fbd1fe0e468`
- Target tree (`23d622d^{tree}`) = `78316c03435ee1f3596e6d9688a68fbd1fe0e468`
- **MATCH: YES.** `git diff 23d622d` is empty (0 lines); `git status` clean.
- Every intermediate tree also matched its expected parent tree (§3).

Note: this file was committed on top of `b957744` afterwards, so the
scratch branch HEAD is now one commit ahead of the proven tree. The proof
above refers to `b957744`; verify it with
`git rev-parse 'b957744^{tree}'` (= `78316c03…`), not with the branch tip.

## 6. Workflow / configuration restoration

`git diff 23d622d` is empty, so every file is byte-identical to pre-release
main. Spot checks (log `04-workflow-restore.md`):

- `.github/workflows/` — file list identical; `monitoring.yml`,
  `docker-smoke.yml` diff 0 lines vs `23d622d`.
- `monitoring.yml` pre-release assertion restored (line 60):
  `assert h['schema_version'] == 'v1+v2-applied', h`. The release (Gate C)
  had replaced it with an accepted-set of exactly two values
  (`"v1+v2-applied"` pre-deploy and
  `"20261123120000_decider_membership_lookup.sql"` post-deploy).
- `docker-smoke.yml` pre-release `/health` assertion restored:
  `grep -q 'v1+v2-applied'`. The release (B-04 + df333b8) had changed it to
  a filename regex `"schema_version":"[0-9]{14}_[a-z0-9_]+\.sql"`, removed
  the `paths` filter, and added a `render-blueprint` job — all gone.
- `render.yaml` — identical to `23d622d`. The release had renamed the
  service `ap-invoice-api` → `payablefix` and fixed Vercel→Netlify
  comments — all reverted.
- Netlify config lives at `apps/web/netlify.toml` (no repo-root
  `netlify.toml` exists in either tree); diff 0 lines vs `23d622d`, and
  the release did not change it (0 lines vs `23d622d`).
- `/health` schema-version expectation restored to the pre-release
  heuristic in `main.py`: `v1-not-applied` / `v1-applied` /
  `v1+v2-applied` (no B-04 filename behaviour).
- Both new migration files are absent at the reverted HEAD:
  `ls supabase/migrations/ | grep -c 2026112312000` = 0.

## 7. What Git rollback does NOT do

### 7.1 Deployed frontend / backend — separate redeploy, NOT tested here

A Git revert changes no hosted deploy. Rolling back the live demo means
redeploying the preserved RC-3 deploys (coordinator ruling D-8; grounded
in the release tree: `README.md:9`, `SETUP.md:113`,
`docs/operations/RELEASE_CHECKLIST.md` §5,
`docs/operations/ROLLBACK_CHECKLIST.md`):

| Service | Roll back TO (known-good) | Mechanism |
|---------|---------------------------|-----------|
| Netlify web | deploy `6b01eda00da4112d6b93b5c8` @ `23d622d` | Netlify dashboard → site `payablefix` → Deployments → find the deploy → publish / redeploy it. Confirm the Deploys page shows it as published. |
| Render API | deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` | Render dashboard → service `payablefix` → Deploys → find the deploy → redeploy it. Wait for healthy (free service sleeps after ~15 min idle — allow for a cold start; bounded retries: 3 attempts, 90 s apart). |

Verification after each redeploy (from the release tree's rollback
checklist): `curl https://payablefix.netlify.app/login` → 200 with
wordmark/tagline; `GET /health` → `ok` / `up` / `v1+v2-applied` /
`llm_provider: none` / `erp_adapter: mock`; browser smoke test §B and §C
before reopening the demo. **No Approve/Reject clicked, nothing typed, no
upload, no posting — the financial-action hold stays in force.**
Record the rollback in `PLAN.md` and update `KNOWN_GOOD_DEPLOYMENTS.md`.

**Cost check (before the Netlify publish):** each Netlify production
publish costs a flat 15 credits. Balance verified 2026-11-22 00:42 PKT:
192.8/300 remaining (period Nov 15 – Dec 14, 2026). Confirm the balance
covers it; if credits are at zero the sites pause until Dec 15 and a
rollback publish is impossible — tell the founder instead of assuming it
will work. Never add a payment method to "fix" a pause.

**NOT this release's rollback targets** (pre-RC-3 IDs, per D-8): Netlify
`6aff0d15…` @ `e79a952` and Render `dep-dbvgqaks728c73e54bb0` @ `e79a952`
— those are RC-3's own rollback targets. The release checklist also
names a second-line Render fallback `dep-dbtscvh42hec73ascn9g` @ `5a32504`
(pre-F1-fix code — reintroduces the PR #4 approval-bypass holes; founder
instruction only, hold in force, demo closed until re-verified).

**This Gate D rehearsal did NOT execute either redeploy** and does not
claim the hosted rollback works — only that the Git rollback is proven
and the redeploy procedure + targets are documented.

### 7.2 Database migrations — PERSISTENT, Git does not roll them back

The release adds two migrations (both files are gone from the reverted
tree, but a database that applied them keeps the objects):

- `20261123120000_decider_membership_lookup.sql` — creates
  `public.membership_for_user(p_user_id uuid, p_tenant_id uuid)`
  RETURNS TABLE (role text, approval_limit numeric), LANGUAGE sql,
  STABLE, SECURITY DEFINER, `set search_path = public`; revokes ALL from
  PUBLIC; grants EXECUTE to `ap_invoice_app`.
- `20261123120001_membership_lookup_revoke_anon.sql` — revokes EXECUTE
  from `anon` and `authenticated` where those roles exist (hosted
  Supabase). Does NOT revoke `service_role` (bypasses RLS by design).

**Old backend (804e36f) against a DB with the new functions — verified
from code, not assumed:**

- `git grep membership_for_user 23d622d` returns nothing: the old backend
  never calls the function. The function is inert under it.
- The old `_verify_approval_still_valid`
  (`23d622d:apps/api/src/ap_invoice/services/erp_posting.py:44`) calls
  `repo.get_memberships(conn, row["decided_by"])` — a plain SELECT on
  `public.memberships` under the poster's RLS context. The memberships
  policy only shows a user their OWN rows, so when poster != decider the
  lookup returns nothing and posting fails 403 with "The original decider
  no longer has a membership in this tenant" even though the membership
  is intact. **The P6-01 bug REMAINS under the old backend** (an admin
  cannot post an approver-approved invoice; only the original decider can
  post). That is the known RC-3 behaviour, not a new defect from the
  rollback. The release fixes it via `repo.get_membership_for_user`
  (`4eab8b7:repo.py:28`), which calls the SECURITY DEFINER function.

**DROP statements (documented; NOT executed against any hosted DB):**

```sql
-- Run as the database owner (or a superuser) on the HOSTED database, only
-- on explicit founder order. Removes the function created by
-- 20261123120000 (the ...001 revokes vanish with the function; there is
-- nothing separate to undo for ...001).
DROP FUNCTION IF EXISTS public.membership_for_user(uuid, uuid);
-- Verify: SELECT count(*) FROM pg_proc WHERE proname = 'membership_for_user';  -- 0
```

**Local scratch-DB demonstration (evidence, log `05-db-rollback-note.md`):**
on the project cluster (5432), scratch database `gate_d_scratch`
(created and dropped in the run): minimal `memberships` table + one row,
both migration files applied verbatim from tree `4eab8b7`, function
verified present (`prosecdef = t`) and callable (returned
`approver | 500000`), then the DROP above removed it
(`pg_proc` count 0, subsequent call errors "No function matches…"),
scratch DB dropped. No hosted DB touched.

**schema_migrations trap (read `scripts/db-migrate.sh` lines 24–34):**
`db-migrate.sh` records each applied filename in
`public.schema_migrations` and SKIPS recorded files. A bare `DROP
FUNCTION` leaves the rows behind, so a LATER re-deploy of the new backend
would NOT re-create the function and every posting re-check would fail
with "function membership_for_user(uuid, uuid) does not exist". If a DB
rollback is ever ordered, the operator must ALSO decide the rows:

```sql
-- Option A (recommended if the release may ever be re-deployed): delete the
-- rows so a future deploy re-applies both migrations.
DELETE FROM public.schema_migrations
 WHERE filename IN ('20261123120000_decider_membership_lookup.sql',
                    '20261123120001_membership_lookup_revoke_anon.sql');
-- Option B (permanent removal): leave the rows AND record in PLAN.md that
-- the function was deliberately dropped; any future re-introduction needs
-- a NEW migration file, never a re-run of these two.
```

Neither option was executed anywhere. Rollback also does not recover data
(no hosted backup exists) and does not change environment variables.

## 8. Operator runbook (founder-approved rollback, in order)

Prerequisite: founder approval naming the rollback. Financial-action hold
stays in force throughout; no approvals, rejections, uploads, or postings
during verification.

1. **Confirm the targets.** Web: Netlify `6b01eda00da4112d6b93b5c8` @
   `23d622d`. API: Render `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`. Check
   the Netlify credit balance covers one 15-credit publish.
   *Verify: both IDs match `docs/operations/RELEASE_CHECKLIST.md` §5.*
2. **Git (source of truth for any rebuild):** in a scratch branch off the
   release head, run the 13 reverts of §3 in order (or `git revert` the
   release merge — the revert commits listed in §3 are the proven
   sequence). *Verify after the last revert:
   `git rev-parse 'HEAD^{tree}'` = `78316c03435ee1f3596e6d9688a68fbd1fe0e468`
   and `git diff 23d622d` empty. Do NOT merge the revert branch into
   `main` without a separate founder approval naming it.*
3. **API redeploy (Render first):** dashboard → service `payablefix` →
   Deploys → redeploy `dep-dc0jj5m1egvs7385fp1g`.
   *Verify: `GET /health` → `ok` / `up` / `v1+v2-applied` /
   `llm_provider: none` / `erp_adapter: mock` (allow cold-start retries).*
4. **Web redeploy (Netlify):** dashboard → site `payablefix` →
   Deployments → publish `6b01eda00da4112d6b93b5c8`.
   *Verify: Deploys page shows it published; `curl
   https://payablefix.netlify.app/login` → 200 with wordmark/tagline.*
5. **Smoke test §B and §C** (browser) before reopening the demo; verify
   counts by SELECT-only queries (24 invoices, 15 exceptions / 9 open,
   6 approvals, 2 memberships, 81 audit events; INV-2026-207 open) —
   identical before and after.
   *Verify: counts match; INV-2026-207 still open and undecided.*
6. **Database — decide, do not assume.** If the new migrations were
   applied to hosted Supabase, the function `membership_for_user`
   persists (see §7.2). By default, LEAVE it: it is inert under the old
   backend. If the founder orders its removal, run the DROP in §7.2 plus
   the Option A/B `schema_migrations` decision, as the database owner.
   *Verify: `SELECT count(*) FROM pg_proc WHERE proname =
   'membership_for_user';` = 0 if dropped; and record the
   `schema_migrations` choice in PLAN.md.*
7. **Record:** incident + rollback in `PLAN.md`; update
   `KNOWN_GOOD_DEPLOYMENTS.md` with the live deploy and the credit figure
   once the deduction has posted. Fix the cause in code, pass CI, and
   release through `RELEASE_CHECKLIST.md` — do not redeploy repeatedly.

## 9. Verdict

**ROLLBACK PROVEN (Git):** the full 13-step revert sequence reproduces the
pre-release main tree byte-for-byte (`78316c03…`, `git diff 23d622d`
empty), with zero conflicts, on the first attempt. The workflow/config
restoration and the migration-file removal are proven by the same empty
diff. The DB DROP was demonstrated on a local scratch database; the
hosted redeploy procedure is documented from the release tree's own
checklists and was NOT executed.

What would change the verdict: a different canonical head (any commit
added to `work/preflight-integration` after `4eab8b7` invalidates this
rehearsal — re-run it on the new head); a hosted migration applied by a
different path than the two files listed in §7.2; or a Netlify credit
balance of zero at rollback time (the Git rollback would still hold, but
the web redeploy step would be impossible until Dec 15).

---

## 10. Wave 4 addendum (FINALDOCS, 2026-11-24) — broader proof stands + Phase 16 hotfix RED→GREEN→RED→GREEN

**Branch:** `work/fr40-finaldocs`. §§1–9 are the Gate D record
(`4eab8b7`), unchanged. This section adds the two rollback proofs
that postdate it. No rollback was re-executed in Wave 4 (Rule B).

### 10.1 Broader-release Git proof `3e508b4` — STANDS

The Gate D delta proof for the broader release (`60e6e4e`) stands:
**15 first-parent reverts, zero conflicts, tree restored to
`78316c03…`** (proof HEAD `3e508b4`, `git diff 23d622d` empty;
`3e508b4`'s own tree IS `78316c03…`, re-verified in Wave 4).
The `60e6e4e` tree is unchanged, so the proof was not redone.
Hosted redeploys were NOT executed (deploy IDs preserved: Netlify
`6b01eda00da4112d6b93b5c8` @ `23d622d`, Render
`dep-dc0jj5m1egvs7385fp1g` @ `804e36f`). Migrations persist across
Git rollback; the DROP procedure is documented, never executed
hosted. The A-15 correction stands: the `60db429` tree is
`bbbbcceb…` (`bbbbccebe4cc50f91dae8bbf04141a3bd7dd33ab`), not
`bbbbccbe…` as transposed in the carried delta doc — the delta
doc itself is a carried verification record and is not edited;
its revert sequence uses commit SHAs and its proof is unaffected.

### 10.2 Hotfix rollback, Phase 16 — PASS (RED → GREEN → RED → GREEN)

Log `~/workspace/fr40-final-logs/final/09-phase16-rollback.log`;
full table in `FINAL_INTEGRATION_RECORD.md` §6. Scratch DB
`ap_invoice_fr40_rollback`, built from the **6 hosted migrations**
(v1, tenant_settings, fix_memberships_rls, explanation_source,
force_rls_app_role, fix_auth_uid_empty_claims) — the local-only auth
stub was applied as scaffolding only (v1 references `auth.users`)
and was NOT recorded in `schema_migrations`. Supabase platform
roles (`anon`, `authenticated`, `service_role`, NOLOGIN) were
created and EXECUTE on `auth_user_by_id` was granted to them to
simulate the hosted platform default privileges; a synthetic user
(`aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa`,
`rollback-synthetic@example.test`) was inserted into `auth.users`
so the oracle call had data to return. The function is owner
`postgres`, SECURITY DEFINER, `search_path=auth, public` — as
recorded hosted.

| Step | proacl (`auth_user_by_id`) | anon oracle call |
|---|---|---|
| **RED baseline** (pre-hotfix hosted state) | `{postgres=X/postgres,ap_invoice_app=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres}` — the exact 5-grantee set | **SUCCEEDS** — returns the synthetic email (vulnerability reproduced on synthetic data) |
| **Apply `20261123120002`** | `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}` — the exact 3-grantee set; `schema_migrations` = 7 rows | **REFUSED** — `ERROR: permission denied for function auth_user_by_id`, exit 1. Intended caller `ap_invoice_app` still succeeds (returns the synthetic email). |
| **Backout** = `DROP FUNCTION public.auth_user_by_id(uuid)` + `DELETE FROM schema_migrations WHERE filename = '20261123120002…'` (function count 0, `schema_migrations` back to 6), then re-create from the creating migration (`20261115130000`, MIG4-02: restore must re-apply the creating migration first) + re-grant the platform defaults | `{postgres=X/postgres,ap_invoice_app=X/postgres,anon=X/postgres,authenticated=X/postgres,service_role=X/postgres}` — the exact 5-grantee set again | **SUCCEEDS again** — returns the synthetic email. RED restored. |
| **Re-apply `20261123120002`** | `{postgres=X/postgres,ap_invoice_app=X/postgres,service_role=X/postgres}`; `schema_migrations` = 7 rows | **REFUSED again** — `permission denied`, exit 1. |

**Verdict: PASS — RED → GREEN → RED → GREEN, every proacl exact,
anon refused in both GREEN states, intended caller unaffected.**

Note: the runbook's operational backout (§H5) is the one-statement
re-grant (`GRANT EXECUTE … TO anon, authenticated` + DELETE row) and
reaches the same RED end state without dropping the function; the
DROP-function backout verified here is the Phase 16 procedure from
the task brief. Scratch DB and the three simulated platform roles
were dropped afterwards (nothing left behind).

### 10.3 What Wave 4 does not change

- The §9 verdict (ROLLBACK PROVEN (Git) for `4eab8b7`) stands and
  is extended by §10.1 to `60e6e4e` — the two proofs are for
  different trees; do not cite one as proof for the other.
- No hosted rollback was executed. A hosted rollback, if ever
  needed, follows the runbook (§H5 for Path H, §R9 for Path R):
  deploys first, then Git history — never the reverse when a
  release is already deployed.
