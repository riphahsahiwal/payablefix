**Addendum 2026-11-24 (post-Path H):** FR-40 has since been applied hosted and verified — see `FR40_POSTHOTFIX_MILESTONE_RECORD.md`. This report is preserved as written as historical evidence; its pre-application verdicts are not reworded. The G-B2 HIGH is since remediated live: `02` applied hosted 2026-11-24; proacl is now `{postgres, service_role, ap_invoice_app}`.

---

# FR-40 Function Privilege Audit (§2.4)

**Workstream:** FR-40, PayableFix security-first final completion.
**Branch:** `work/fr40-hotfix` (from `60e6e4e`). **Date:** 2026-11-23.
**Wave 4 (FINALDOCS, 2026-11-24):** updated in place on
`work/fr40-finaldocs` — MIG4 §2.4 cross-check + MIG4-03 note added
as §7. No new finding; no hosted action.
**Method:** HIGH-confidence findings only (security-review skill).
Sources: fresh read-only hosted metadata (Supabase Management API,
`02-hosted-metadata.log`); repo migration files; local dev/test DB
catalogs after the VM-replacement recovery.

## 1. Inventory — every function in an exposed schema

Supabase's Data API (PostgREST) exposes the `public` schema by
default. Hosted `public` contains exactly **two** functions:

| Function | SECURITY DEFINER | Owner | search_path | proacl (hosted, verified) | Verdict |
|---|---|---|---|---|---|
| `public.auth_user_by_id(p_id uuid)` → `TABLE(id uuid, email text)` | yes | `postgres` | `auth, public` (pinned) | `{postgres, anon, authenticated, service_role, ap_invoice_app}` | **HIGH — G-B2** (this workstream; corrective migration `20261123120002`) |
| `public.prevent_audit_mutation()` → `trigger` | no | `postgres` | none | `{PUBLIC, postgres, anon, authenticated, service_role, ap_invoice_app}` | Not a finding (see §2.1) |

Local test/dev DBs additionally contain (same repo, stub-only):

| Function | SECURITY DEFINER | Owner | search_path | proacl (local) | Verdict |
|---|---|---|---|---|---|
| `public.auth_user_credential(p_email text)` → `TABLE(id uuid, email text, password_hash text)` | yes | `postgres` | `auth, public` (pinned) | `{postgres, ap_invoice_app}` | Not a finding hosted (does not exist there — verified count 0); latent note §2.2 |
| `public.membership_for_user(p_user_id uuid, p_tenant_id uuid)` → `TABLE(role text, approval_limit numeric)` | yes | `postgres` | `public` (pinned) | `{postgres, ap_invoice_app}` locally; hosted corrected by `20261123120001` to `{postgres, ap_invoice_app, service_role}` | Fixed by Gate B (G-B1); verified in this workstream's regression runs (§4) |
| `auth.uid()` → `uuid` (stub, `auth` schema — NOT public, NOT Data-API-exposed) | no (invoker) | `postgres` | none | `ap_invoice_app` EXECUTE (via `scripts/db-create-app-role.sql:87`) | Not a finding (§2.3) |

No other functions exist in any repo migration. Verified by grep over
`supabase/migrations/` (`CREATE FUNCTION` hits: v1 `prevent_audit_mutation`,
auth stub `auth.uid`, 20261115130000 `auth_user_by_id` +
`auth_user_credential`, 20261115130001 `auth.uid` redefinition,
20261123120000 `membership_for_user`) and by the hosted catalog query
(08: exactly the two `public` functions above).

## 2. Per-function analysis

### 2.1 `prevent_audit_mutation` — NOT a finding

* Trigger function (`RETURNS trigger`, plpgsql): it only raises
  `'audit_events is append-only'` and is invoked by the
  `audit_events_no_update` trigger. It reads no data, writes no data,
  references no unqualified names, and takes no arguments.
* Its PUBLIC/anon/authenticated EXECUTE entries are inert for a
  trigger function: PostgREST RPC cannot usefully invoke a function
  returning `trigger` (it raises on every call), and the function
  discloses nothing. No correction needed; no correction prepared.
  (Noting the ACL here so a future auditor does not re-flag it.)

### 2.2 `auth_user_credential` — NOT a finding (latent note only)

* Returns `(id, email, password_hash)` for an exact email — a
  credential oracle if it ever carried anon/authenticated EXECUTE.
  **It does not exist hosted** (fresh metadata query 09: count 0),
  because its creation is guarded on the stub-only `password_hash`
  column, which real Supabase Auth does not have. Locally its proacl
  is `{postgres, ap_invoice_app}` only.
* The only production caller is the stub login endpoint
  (`api/auth.py:112`), which is disabled entirely when
  `auth_provider=supabase`. The stub login path is dev/test only.
* **No correction prepared or needed.** Latent-risk note for the
  future: if this function were ever created on a hosted project
  (it cannot be, by the column guard), it would receive the same
  platform default grants as its sibling, and the same two-role
  revoke would be required before any anon exposure. The FR-40
  migration deliberately does NOT bundle a guarded revoke for it
  (no genuine exposure exists to fix; bundling would widen the
  change without a finding). The recommended standing validator
  check (§5) would catch such a future exposure generically.

### 2.3 `auth.uid()` (stub) — NOT a finding

* Lives in the `auth` schema, not `public`: not exposed through the
  Data API by default. SECURITY INVOKER (runs as caller), STABLE,
  returns only the JWT `sub` from the request-local setting
  (`current_setting('request.jwt.claims', true)`); it cannot read any
  other user's data. No search_path pin, but the body references
  only the built-in `current_setting` (pg_catalog is always
  resolved first). On hosted, the stub is never applied (hosted
  `schema_migrations` has no `20261114130000_auth_stub.sql` row) and
  Supabase's native `auth.uid()` is used instead.
* The app role's EXECUTE grant on it (`db-create-app-role.sql:87`)
  is required by RLS policies and is correct.

### 2.4 `membership_for_user` — already fixed (Gate B G-B1)

* Same defect class as G-B2, fixed in-branch by Gate B's
  `20261123120001_membership_lookup_revoke_anon.sql` (revoke anon +
  authenticated; service_role retained by design). This workstream
  re-verified it only as a regression (its test file still passes —
  see the test report); no new correction was needed or made.

## 3. Default privileges (recurrence mechanism)

Fresh hosted `pg_default_acl` (query 06) shows, for `defaclobjtype='f'`:

* schema `public`, `defaclrole=postgres` →
  `{postgres=X,anon=X,authenticated=X,service_role=X}`
* schema `public`, `defaclrole=supabase_admin` →
  `{postgres=X,anon=X,authenticated=X,service_role=X}`

**Every future function created in `public` by either role will
automatically carry EXECUTE for anon/authenticated/service_role
unless the creating migration revokes them.** This is the recurrence
mechanism behind both G-B1 and G-B2. It is a platform default, not
an app misconfiguration, and it cannot be fixed by editing one
function.

Decision (reviewed, §2.2 of the task): **do NOT alter default
privileges.** Reasons: (1) the repo deliberately leaves
`ALTER DEFAULT PRIVILEGES` out (`scripts/db-create-app-role.sql:92`:
"so a migration never silently widens access" — the same caution
applies in reverse: a global default change is hard to audit and
could silently narrow a future function that legitimately needs
anon EXECUTE, failing closed in a confusing way); (2) altering
`postgres`'s defaults would not cover functions created as
`supabase_admin`; (3) the durable, reviewable control is
per-function revocation in the creating/corrective migration plus a
standing check (§5).

## 4. Other surfaces checked (no findings)

* **Function owners:** all app functions are owned by `postgres`;
  no function is owned by `ap_invoice_app`, `anon`,
  `authenticated`, or any login-capable application role.
* **Search paths:** all three SECURITY DEFINER functions pin
  `search_path` at creation (`auth, public` / `public`); none relies
  on the caller-supplied search_path.
* **Tables/views in exposed schemas:** no views were found in the
  migrations that expose identity/membership/audit/financial data
  outside RLS (all tenant tables are `FORCE RLS`; verified by the
  existing RLS suites, re-run in this workstream — see test report).
* **Grants to anon/authenticated elsewhere in the repo:** grep over
  `supabase/`, `scripts/`, `apps/api/src/` finds such grants only in
  `20261123120001` (the revokes themselves). No other grant to those
  roles exists in code.
* **No `ALTER DEFAULT PRIVILEGES` anywhere in the repo** (grep:
  zero hits outside the deliberate-opt-out comment).

## 5. Findings summary (HIGH confidence only)

| ID | Finding | Severity | Status |
|---|---|---|---|
| FR40-01 (G-B2) | `auth_user_by_id` EXECUTE for `anon` + `authenticated` (hosted) | HIGH | Corrective migration `20261123120002` prepared in this workstream (local only; hosted application NOT authorized) |
| — | `membership_for_user` same class | HIGH | Already fixed by Gate B (`20261123120001`); regression-verified here |
| — | `prevent_audit_mutation`, `auth_user_credential` (local only), `auth.uid()` stub | — | Not findings (reasons in §2) |

No other genuine exposure was found. No finding was invented to
increase the count.

## 6. Recommendations (not in the FR-40 migration)

1. **Standing validator check (recommended):** add a §7 to
   `scripts/validate-hosted-supabase.sh` asserting that no function
   in the `public` schema carries EXECUTE for `anon` or
   `authenticated` (read-only Management API query, same route as
   the existing checks). This is the durable guard against
   recurrence, since platform defaults re-grant them to every new
   public function. Specified here, not implemented in this
   workstream (validator change + hosted read-only verification
   belong with the FR-39 channel decision, not inside a hotfix
   migration).
2. **Migration-author checklist:** every future migration creating a
   function in `public` must include the anon/authenticated revoke
   (guarded, Gate B pattern) and a test in the Gate B / FR-40 style.
   The two existing corrective migrations are the templates.
3. **Re-check after any hosted migration:** the post-migration
   verification step (package doc §9) should include the proacl
   query for every public function, not just the one changed.

---

## 7. Wave 4 cross-check — MIG4 §2.4 + MIG4-03 (FINALDOCS, 2026-11-24)

**Source:** `FINAL_MIGRATION_INVENTORY.md` (MIG4, `work/fr40-mig4` @
`e171eb9`), §3 sequence verification (82 checks, 82 PASS, log
`~/workspace/fr40-final-logs/mig4/02-sequence.log`) + §8 findings.
No test was re-run in Wave 4 (Rule B).

### 7.1 MIG4 §2.4 cross-check — the two revoked functions, re-verified

MIG4 rebuilt the hosted state from scratch (6 hosted migrations +
auth stub, platform default privileges set per-database before any
migration ran, so the RED grants arose at CREATE time from
`pg_default_acl` exactly as on hosted) and confirmed, by live
proacl read-back at every stage:

| Function | RED (as created) | GREEN (after its revoke migration) |
|---|---|---|
| `public.membership_for_user(uuid, uuid)` | `{postgres, anon, authenticated, service_role, ap_invoice_app}` — live `anon` AND `authenticated` calls returned the decider's `(approver, 500000)` | `{postgres, ap_invoice_app, service_role}` after `20261123120001`; live `anon`/`authenticated` → `42501 permission denied`; app-role + `service_role` still work |
| `public.auth_user_by_id(uuid)` | `{postgres, anon, authenticated, service_role, ap_invoice_app}` — byte-identical to the fresh hosted value; live `anon` call returned the synthetic user's email | `{postgres, ap_invoice_app, service_role}` after `20261123120002`; live `anon`/`authenticated` → `42501`; app-role + `service_role` still work |

Both findings in §5 above are therefore confirmed by an independent
sequence test, not only by this workstream's own demos. Idempotency
(re-apply 00/01/02: both proacls unchanged) and the
`schema_migrations` trap (bare DROP leaves tracker rows, so a
re-run of `db-migrate.sh` would SKIP re-applying — correct rollback
is DROP **plus** `DELETE FROM public.schema_migrations`) were also
proven live in MIG4 §3. No discrepancy with this audit was found.

### 7.2 MIG4-03 — `auth_user_credential` (observation, not a hosted finding)

On the MIG4 sequence DB, `auth_user_credential(p_email text)` —
created by `20261115130000` only where the stub `password_hash`
column exists — carries proacl
`{postgres, anon, authenticated, service_role, ap_invoice_app}`
under the simulated hosted defaults. It **does not exist hosted**
(hosted `pg_proc` lists only `auth_user_by_id` and
`prevent_audit_mutation`), so there is no hosted exposure today —
§2.2's verdict ("not a finding") stands unchanged.

The note is strengthened by measurement, not changed in verdict:
because this function returns **password hashes**, its stakes exceed
the two revoked functions. If it were ever created hosted (e.g. by
applying `20261115130000` to a DB with a `password_hash` column)
without a matching revoke migration, it would inherit the same
anonymous-execute defect with credential data behind it. Wave 4
carries forward the MIG4 recommendation: the standing validator
check proposed in §6 of this audit must cover this function **by
name**, and any future migration creating a `public` function must
ship its revoke in the same file or the immediately following one.
No correction is prepared or bundled here (no genuine exposure
exists to fix).

### 7.3 What Wave 4 does not change in this audit

- §5 findings table is unchanged: FR40-01 (G-B2) corrective
  migration prepared locally, hosted application NOT authorized;
  `membership_for_user` fixed by Gate B; `prevent_audit_mutation`,
  `auth_user_credential` (local only), `auth.uid()` stub — not
  findings.
- No other genuine exposure was found by MIG4 (§8: "No other
  HIGH-confidence findings"). The validator check (§6.1) and the
  migration-author checklist (§6.2) remain recommendations, not
  implemented changes — implementing the validator check belongs
  with the FR-39 channel decision, not inside this docs workstream.
