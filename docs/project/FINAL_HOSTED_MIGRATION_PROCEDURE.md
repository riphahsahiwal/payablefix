# Final Hosted Migration Procedure — `membership_for_user` + revoke (Gate B)

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION, Gate B.
**Status:** PROCEDURE ONLY — the migration has **NOT** been executed
against hosted. No hosted change is authorized by this document alone.
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-b`,
branch `work/preflight-gate-b`, from final candidate `ae0e757`.

## 0. What this procedure applies, and what it does not

Two migration files, in this exact order, to the hosted pilot database:

| # | File | sha256 | Purpose |
|---|---|---|---|
| 1 | `supabase/migrations/20261123120000_decider_membership_lookup.sql` | `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a` | Creates SECURITY DEFINER function `public.membership_for_user(uuid, uuid)` (P6-01 fix: lets the ERP posting re-check read the *decider's* membership). 44 lines. |
| 2 | `supabase/migrations/20261123120001_membership_lookup_revoke_anon.sql` | `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294` | Revokes EXECUTE on that function from Supabase's `anon` and `authenticated` roles (Gate B fix G-B1 — without this file the function would be invocable by unauthenticated callers via PostgREST RPC). |

Nothing else is applied by this procedure: no table changes, no policy
changes, no role creation, no seed data, no backend deploy, no
frontend change. **Both files must be applied; file 2 must never be
applied before file 1** (its REVOKE errors if the function does not
exist yet). The later release approval must name **both files by name
and checksum**, not hide them in a generic "deploy" instruction —
suggested approval wording is in §11.

## 1. Exact database project (verified read-only 2026-11-23)

| Field | Verified value |
|---|---|
| Project name | `ap-invoice-pilot` |
| Project ref | `aizmwpvdherbyuznpzur` |
| Region | `ap-southeast-1` |
| Status | `ACTIVE_HEALTHY` |
| Database host | `db.aizmwpvdherbyuznpzur.supabase.co` |
| Plan | Free, spend cap on (per `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md`) |

Verification method: Supabase Management API `GET
/v1/projects/aizmwpvdherbyuznpzur` (HTTP 200) + read-only SQL
`SELECT filename, applied_at FROM public.schema_migrations`
(log: `~/workspace/preflight-final-logs/gate-b/01-hosted-readonly-check.log`).
**Before applying, re-run the §5 preflight checks against this ref;
if any value differs, STOP — do not apply to a different project.**

Hosted migration state at verification time (read-only):

- Applied (6): `20261114120000_v1_core_schema.sql`,
  `20261114130001_tenant_settings.sql`,
  `20261114130002_fix_memberships_rls.sql`,
  `20261114130003_explanation_source.sql`,
  `20261115130000_force_rls_app_role.sql`,
  `20261115130001_fix_auth_uid_empty_claims.sql`
  (all applied 2026-11-15 13:16–13:17 UTC).
- **Not applied:** `20261114130000_auth_stub.sql` (correct — it is
  LOCAL-DEV ONLY; hosted uses real Supabase Auth, see §4.3) and the
  two files in §0.
- `membership_for_user` does **not** exist hosted yet (verified:
  `pg_proc` lookup returns zero rows).
- `ap_invoice_app` role exists hosted (not superuser, no BYPASSRLS,
  can login); `memberships` has FORCE RLS.

## 2. Required permissions

- The applying session must run as the **`postgres` role** (the
  database owner): it must be able to `CREATE FUNCTION` in schema
  `public`, `GRANT`/`REVOKE EXECUTE`, and `INSERT` into
  `public.schema_migrations`. In the SQL Editor this is the default
  session role. Over a direct Postgres connection it is the
  `postgres` user in `HOSTED_DATABASE_URL`.
- The **`ap_invoice_app` role cannot apply this migration** (it has no
  CREATE privilege) — do not attempt it as the app role.
- **No other permission is needed.** The migration creates no tables,
  alters no policies, and touches no Storage/Auth configuration.
- Operator: the founder (only he holds the dashboard / postgres
  credentials under the program's standing rules). Agents do not hold
  hosted credentials and must not apply this migration.

## 3. Execution method — D-9: the channel choice is a separate founder decision

**D-9 (UNRESOLVED): the hosted migration application channel is not
decided.** Two methods are specified below with exact steps. The
founder must pick one explicitly; this procedure does not pick for
him. **Do NOT use `scripts/db-migrate.sh` against hosted** — it is
designed only for local PostgreSQL (hardcoded `127.0.0.1`, local
databases `ap_invoice_dev`/`ap_invoice_test`, local superuser
password). Running it "against hosted" would target the local cluster,
not the pilot.

### Option A — Supabase SQL Editor (RECOMMENDED: the only channel that works as written today)

1. Open the Supabase dashboard → project `ap-invoice-pilot` →
   SQL Editor → New query.
2. Paste the **entire contents** of file 1
   (`20261123120000_decider_membership_lookup.sql`) exactly as it is
   in the release tree — verify the sha256 in §0 before pasting
   (`sha256sum supabase/migrations/20261123120000_decider_membership_lookup.sql`
   in the release worktree must print `3964d3cf…`).
   Both files are pure SQL (no `psql` meta-commands), so they run
   unchanged in the editor.
3. Run. Confirm success (no error) and note the result.
4. In a **new** query, paste the entire contents of file 2
   (`20261123120001_membership_lookup_revoke_anon.sql`) — verify
   sha256 `7c865b01…` first — and run. Confirm success.
5. Record both files in the tracking table (the editor does not do
   this automatically). In a new query, run:
   ```sql
   INSERT INTO public.schema_migrations (filename) VALUES
     ('20261123120000_decider_membership_lookup.sql'),
     ('20261123120001_membership_lookup_revoke_anon.sql')
   ON CONFLICT DO NOTHING;
   ```
   This is the same convention `db-migrate.sh` and
   `validate-hosted-supabase.sh` use locally; without it, later
   validator runs will report the files as MISSING and may try to
   re-apply them.
6. Run the §6 post-application checks in the editor before closing
   the session.

### Option B — `scripts/validate-hosted-supabase.sh` apply mode (BLOCKED as written — do not use until fixed)

The script *would* be the scripted channel: it applies missing
migrations in `db-migrate.sh` order, creates the app role if absent,
then verifies. **It cannot be used for this migration as written:**
its list starts with `20261114130000_auth_stub.sql`, which hosted
reports as MISSING, and the stub is LOCAL-DEV ONLY — an unguarded
`CREATE TABLE auth.users` that fails on hosted (GoTrue already owns
`auth.users`). The script would stop at the stub
("`$m failed to apply — stop here, do not continue`", exit 1) before
ever reaching the two new files. The script's `--check-only` mode
**is** usable now (read-only; its drift guard passes after the Gate B
fix) and should be used for the §5/§6 checks — but apply mode needs a
separate fix (skip the stub on hosted, or pre-record it) and a
separate founder decision before it becomes a channel. Do **not**
work around this by inserting a false `schema_migrations` row for the
stub without recording that it was never applied.

### What neither option does

Neither option touches Supabase's own migration history (dashboard →
Database → Migrations): these files are applied as raw SQL, not via
the Supabase CLI, so they appear only in `public.schema_migrations`
(the repo's convention). That is expected and matches how the existing
6 hosted migrations were applied.

## 4. Preflight checks (run BEFORE applying anything)

Run these read-only checks and record the output. Any failure is a
STOP — do not apply.

1. **Project identity:** confirm ref `aizmwpvdherbyuznpzur`, name
   `ap-invoice-pilot`, status `ACTIVE_HEALTHY` (dashboard, or
   Management API `GET /v1/projects/{ref}`).
2. **Migration state:** `SELECT filename FROM public.schema_migrations
   ORDER BY filename;` must show exactly the 6 files in §1 — plus, after
   Path H executed 2026-11-24, `20261123120002_auth_user_by_id_revoke_anon.sql`
   (7 rows total) — and must **not** contain either file from §0. (Or run
   `bash scripts/validate-hosted-supabase.sh --check-only` with
   `HOSTED_DATABASE_URL`, `SUPABASE_URL`,
   `HOSTED_SUPABASE_CONFIRM=yes` — it reports both new files as
   MISSING and the drift guard must pass.) Any other row count is a STOP.
   Note: Path R as written must NOT run after Path H (runbook §R11) —
   this procedure's `00`/`01` application needs the new integrated tree.
3. **Function absent:** `SELECT count(*) FROM pg_proc WHERE
   proname = 'membership_for_user' AND pronamespace =
   'public'::regnamespace;` must return `0`. If it returns `1`, the
   migration was already applied by another route — stop and reconcile
   (check §6, do not re-apply blindly; `CREATE OR REPLACE` makes
   re-application safe, but an unexplained prior application must be
   understood first).
4. **App role present:** `SELECT 1 FROM pg_roles WHERE rolname =
   'ap_invoice_app';` must return a row (verified present 2026-11-23).
   If it is missing, create it first with
   `scripts/db-create-app-role.sql` (the validator's apply mode does
   this; in the SQL Editor path the founder runs it separately) —
   otherwise the migration's grant has no grantee and the new backend
   cannot call the function.
5. **File integrity:** sha256 of both files matches §0, computed from
   the release tree (`ae0e757` + Gate B branch), not from memory.
6. **Backup status (OPEN, FR-01):** there is **no hosted backup or
   restore ever performed** for this project and no PITR (Pro + PITR
   ≈ $125–130/mo; PITR is a $100/mo add-on, not in Pro $25/mo). This
   migration is purely additive (one function + grants), so its
   standalone risk is minimal and its rollback is a single DROP (see
   §8) — but the absence of a rehearsed hosted restore remains an
   open founder decision (FR-01) that this procedure does not close.
   The founder accepts that residual by approving this migration.
7. **Production state:** confirm the currently deployed backend is
   still the RC-3 backend (`804e36f`) and the frontend is still
   `6b01eda00da4112d6b93b5c8` @ `23d622d` — the migration must not be
   applied as part of, or confused with, a deploy.

## 5. Compatibility with the old deployed backend (`804e36f`)

**Fully compatible; behaviour unchanged.** Verified: `git grep` on
main `23d622d` finds **no reference** to `membership_for_user` or
`get_membership_for_user` anywhere in `apps/` — the old backend calls
`repo.get_memberships` (plain SELECT) at
`erp_posting.py:95`. The migration adds one function and two grants;
it changes no table, column, policy, or existing function. Under the
old backend:

- All endpoints behave exactly as before the migration.
- The P6-01 bug **remains**: an admin posting an approver-approved
  invoice still gets the false 403 ("decider no longer has a
  membership"). The fix only takes effect with the new backend (§6 of
  the companion review).
- The migration can therefore be applied **before** the new backend
  deploys — that ordering is recommended (§7).

## 6. Compatibility with the new backend (final candidate `ae0e757`)

**Required, and order-sensitive.** The new backend calls
`repo.get_membership_for_user` inside `_verify_approval_still_valid`
on **every** ERP post (`erp_posting.py:177`). If the new backend is
deployed **before** this migration, every ERP post fails with HTTP 500
(`UndefinedFunction`, 42883, `function
public.membership_for_user(uuid, uuid) does not exist`) until the
migration is applied. No other endpoint uses the function, so the rest
of the API is unaffected either way. **Required order: migration first,
then new-backend deploy** (or apply both in the same maintenance
window with the migration first). After the migration, the new
backend's posting path works as tested locally (P6 test
`test_admin_posts_approver_approved_invoice`, Gate B adversarial
suite).

## 7. Post-application checks (run immediately after applying)

Run in the SQL Editor (Option A) or via the validator `--check-only`
(Option B's read-only mode). All must pass before the migration is
declared applied.

1. **Tracking:** `SELECT filename FROM public.schema_migrations WHERE
   filename LIKE '2026112312%';` returns both files.
2. **Function exists with the exact signature:**
   ```sql
   SELECT proname, pg_get_function_identity_arguments(oid) AS args,
          prosecdef, provolatile
   FROM pg_proc WHERE proname = 'membership_for_user'
     AND pronamespace = 'public'::regnamespace;
   ```
   Expected: one row, args `p_user_id uuid, p_tenant_id uuid`,
   `prosecdef = true`, `provolatile = 's'` (STABLE).
3. **ACL is exactly the intended set (the G-B1 check):**
   ```sql
   SELECT proacl FROM pg_proc WHERE proname = 'membership_for_user'
     AND pronamespace = 'public'::regnamespace;
   ```
   Expected: `{postgres=X/postgres, ap_invoice_app=X/postgres,
   service_role=X/postgres}`. **It must NOT contain `anon`,
   `authenticated`, or a PUBLIC (`=X`) entry.** If `anon` or
   `authenticated` is present, file 2 did not take effect — STOP,
   re-apply file 2 (it is idempotent), re-check; if it still fails,
   roll back per §8 and report. `service_role` present is expected
   and intended (it bypasses RLS by design; see the companion review
   §5.1).
4. **Sibling ACL re-check (G-B2 monitoring):**
   ```sql
   SELECT proacl FROM pg_proc WHERE proname = 'auth_user_by_id'
     AND pronamespace = 'public'::regnamespace;
   ```
   Record the result. Before 2026-11-24 it was expected to still show
   `anon`/`authenticated` until the separate G-B2 corrective migration
   was approved and applied; that migration (`02`) was applied hosted
   2026-11-24 (Path H, FR-41 (a) + FR-39 (Path H scope)), so the proacl
   should now be the 3-grantee set `{postgres, ap_invoice_app,
   service_role}` — if `anon`/`authenticated` is present, the G-B2 fix
   has regressed; STOP and report. This check monitors the fix, it does
   not block this migration.
5. **Owner:** the function owner must be `postgres` (the applying
   role). If it is anything else, the SECURITY DEFINER bypass runs as
   that role — stop and report.
6. **Smoke (functional, pilot data only):** after the new backend is
   deployed, run the hosted smoke path — approve an exception as the
   pilot approver and post it as the pilot admin (the same flow as
   `e2e/exception-approve.spec.ts`). The post must succeed (200,
   draft posted). This is the end-to-end proof the function works
   under the real app role. Do **not** probe the function directly
   with invented UUIDs against pilot data; the smoke test uses the
   pilot's own approval flow.
7. **Old-backend sanity (if the migration was applied before the
   new-backend deploy):** the hosted `/health` endpoint still reports
   `db: up`, and the existing pilot invoices/exceptions are unchanged
   (counts: 24 invoices, 15 exceptions / 9 open, 6 approvals,
   2 memberships, 81 audit events at last verification — re-read
   before the window; any change during the window must be explained).

## 8. Error-handling procedure

| Situation | Action |
|---|---|
| File 1 fails in the editor / psql | **Stop. Do not apply file 2.** Read the error. `CREATE OR REPLACE FUNCTION` makes re-application safe, so fix the cause (usually a pasted/truncated file — re-verify sha256) and re-run file 1 from the start. **After any re-run of file 1, always re-run file 2 and re-check the ACL (§7.3)** — a re-created function can pick up the platform's default EXECUTE grants again. If the error is `permission denied`, the session is not `postgres` — re-open as `postgres`. |
| File 1 applied, file 2 fails | **Do not leave the database in this state:** the function exists with `anon`/`authenticated` EXECUTE (the G-B1 exposure). First re-run file 2 — it is idempotent. If it still fails, roll back immediately: `DROP FUNCTION IF EXISTS public.membership_for_user(uuid, uuid);` + delete the file-1 tracking row (see §9), then report the error to the coordinator before any further attempt. |
| File 2 applied but the §7.3 ACL check shows `anon`/`authenticated` | Same as above: re-apply file 2, re-check; if it persists, roll back and report. Do not deploy the new backend while the ACL is wrong. |
| Either file applied twice | Harmless: file 1 is `CREATE OR REPLACE`, file 2's revokes are idempotent, and the tracking insert uses `ON CONFLICT DO NOTHING`. |
| File 2 applied before file 1 | File 2's DO block raises (`function ... does not exist`) and nothing is revoked. Apply file 1, then file 2. |
| Wrong project / wrong database | Stop immediately. If file 1 was already run against the wrong project, roll it back there (`DROP FUNCTION ...`) and report; then restart this procedure against `aizmwpvdherbyuznpzur`. |
| Any error mentioning `auth.users` / the stub | You are on the wrong path — the stub must never be applied hosted. Stop and use Option A (§3). |

In every error case: keep the exact error text, the file, and the
step; report it to the preflight coordinator; do not improvise a
different fix on the live database.

## 9. Security and rollback consequences

**Security consequences of applying (post-fix state):** the function
is executable only by its owner (`postgres`), the application role
(`ap_invoice_app`), and `service_role` (by design, RLS-bypassing).
`anon` and `authenticated` cannot invoke it via PostgREST RPC. The
function bypasses RLS for exactly one `(user, tenant)` pair's `role`
+ `approval_limit` and nothing else; it cannot list or enumerate
memberships, modify any row, or return any other column. The app
role gains no privilege it does not already hold (companion review
§4.1–§4.2).

**Rollback** (if the release is abandoned or the migration must be
undone). Run as `postgres` in the SQL Editor:
```sql
DROP FUNCTION IF EXISTS public.membership_for_user(uuid, uuid);
DELETE FROM public.schema_migrations
 WHERE filename IN ('20261123120000_decider_membership_lookup.sql',
                    '20261123120001_membership_lookup_revoke_anon.sql');
```
Consequences of rolling back:
- The database returns exactly to its pre-migration state (no table
  or policy was changed, so there is nothing else to undo).
- The **new backend must not be running** when the function is
  dropped: every ERP post would 500 (`UndefinedFunction`) until the
  function is re-applied. Roll back the backend to `804e36f` first
  (or at the same time), or re-apply the migration.
- The **old backend is unaffected** by the rollback (it never calls
  the function).
- Rollback does not delete any data: no invoice, approval, exception,
  or audit row is touched by either migration.
- There is no "partial" rollback state to get stuck in: the migration
  is one function + grants; dropping the function removes all of it.

## 10. What this procedure deliberately does not cover

- **G-B2** (`auth_user_by_id` anon/authenticated EXECUTE): monitored
  in §7.4; fixed 2026-11-24 by the separate corrective migration `02`
  (Path H, FR-41 (a) + FR-39 (Path H scope) — see
  `FR40_POSTHOTFIX_MILESTONE_RECORD.md`). §7.4 now verifies the fix holds.
- **FR-01 hosted backup/restore:** no hosted backup exists; see §4.6.
- **The new-backend deploy itself:** this procedure covers the
  database migration only. The deploy has its own release approval.
- **The CI smoke gate:** `migrate-ci.py` now includes both files
  (Gate B fix G-B3), so CI's E2E smoke DB gets the function; hosted
  CI itself was never run (standing open item).

## 11. Release-approval wording (copy verbatim into the approval)

> Approved: apply Supabase migrations
> `20261123120000_decider_membership_lookup.sql` (sha256
> `3964d3cfdc0bca141e98ec7f550d9cc15e027deb23f67bfb149f861766ccfc8a`)
> and `20261123120001_membership_lookup_revoke_anon.sql` (sha256
> `7c865b016aac43cabdd3e399cc05b460efd8a784c888745d6725acd76d642294`)
> to project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), in that
> order, via the founder-chosen channel (SQL Editor per
> `FINAL_HOSTED_MIGRATION_PROCEDURE.md` §3 Option A, or the
> validator apply mode per §3 Option B once its stub block is fixed),
> with the §7 post-application checks (including the ACL check)
> passing before the new backend deploys.

**D-9 remains open:** the channel choice itself (Option A vs Option B)
is a separate founder decision, recorded here and in the coordinator
state — not decided by this procedure.
