# Founder Launch Execution Plan — PayableFix controlled pilot

Prepared 2026-11-15 ~23:55 PKT. This is the single execution plan
for the launch. It consolidates the Phase 5 founder decision report
(`docs/phase5-founder-decision-report-2026-11-15.md`), the
onboarding guide, the backup/restore procedure, the screen-reader
checklist, and the rollback/incident-response document — read this
one document to launch, and use the others as the detailed
procedures it points to.

**Rules for the whole launch (founder's standing orders):** no
deployment, no publishing, no GitHub push, no paid resource, and no
secret exposure without your explicit approval. Synthetic data
only. Mock ERP adapter only. No LLM (`LLM_PROVIDER=none`). No OCR
on scans (text-layer only). No real supplier invoices, no real
customer data, no real ERP posting. Nothing in this plan weakens
RLS, financial rules, audit integrity, or evaluation thresholds.

## Status board

### VERIFIED (checked, with evidence — nothing for you to do)

- **Hosted project** — `ap-invoice-pilot` (ref
  `aizmwpvdherbyuznpzur`), Singapore, free Nano, `ACTIVE_HEALTHY`.
  Re-verified tonight (~23:55 PKT): project read 200, region
  ap-southeast-1, plan Free. JWKS answers (1 key, ES256).
- **Migrations** — exactly the 6 hosted migrations applied (auth
  stub correctly excluded); recorded in `public.schema_migrations`
  under `filename`. Re-verified tonight.
- **App role + FORCE RLS** — role `ap_invoice_app` exists, is not
  a superuser, cannot bypass RLS; FORCE RLS on 20 tables.
  Re-verified tonight.
- **DELETE grants** — exactly {exceptions, invoice_lines,
  match_results}. Re-verified tonight.
- **Seeded data** — 22 invoices, 66 audit events, 0 memberships,
  21 vendors. Unchanged since seeding; re-verified tonight.
- **Audit chain** — PASS on 66 events (Phase 5, 2026-11-15
  ~19:52, re-run with the app's own functions; append-only
  trigger re-verified). The chain is unchanged since: the event
  count is still 66 and the table is append-only, so no new event
  could have altered it.
- **Tenant isolation** — PASS with populated data (Phase 4).
- **Storage** — private bucket `invoice-originals`
  (public=false, re-verified tonight); live-verified in Phase 4
  (upload → byte-identical download, cross-tenant 404, deletion
  verified, bucket left empty).
- **Replacement credential** — the token submitted securely on
  2026-11-15 ~18:34 is functional: project read 200 tonight.
- **Secrets** — no Supabase tokens and no long JWTs in any
  tracked file; `.env` gitignored and untracked. Re-scanned
  tonight.
- **Code** — tree clean at commit `b3ab483` (Phase 5, local only,
  never pushed). Nothing changed since the verification battery.
- **Tests + evals (this evening, 2026-11-15)** — lint exit 0
  (ruff + mypy clean, eslint 0 errors, 1 pre-existing warning);
  API **252 passed / 2 skipped** (skips: live-storage test by
  design, PaddleOCR test — engine not installed here); web **45
  passed**; `pnpm build` exit 0; eval v1 all gates PASS (false
  auto-approval 0.0); eval real-world gates PASS (false
  auto-approval 0.0, reason checks pass) with overbilling recall
  0.5833 on scans — measured, not gated, OCR stays NOT
  production-ready; E2E **32 passed**.
- **Deployment blueprints** — `render.yaml` verified (free plan,
  `autoDeploy: false`, pilot values, health check `/health`);
  Netlify config is committed (`apps/web/netlify.toml` — Base
  directory `apps/web`, `pnpm build`, publish `.next`). Env
  validator requires the storage vars and rejects the wrong
  key format.
- **Operations documents** — onboarding guide, backup/restore
  procedure, screen-reader checklist, rollback/incident-response,
  hosted smoke test (backup section corrected for the free-tier
  truth), deploy values, membership template (corrected to the
  seeded tenant).

### NEEDS MY ACTION (yours — in priority order)

1. **Pilot user list** (§1) — one clerk, one approver, limit
   500,000 PKR to start. You create the Auth users; I run the
   memberships.
2. **Revoke the exposed token** (§2) — the token pasted in chat
   on 2026-11-15 ~18:23. Two minutes in the dashboard.
3. **Backup decision** (§3) — manual dumps (free) or Pro
   ($25/month).
4. **Web host decision** (§7) — Vercel is OUT (Hobby forbids
   commercial use; Pro is forbidden by your $0 rule). Netlify
   Free is the host ($0, commercial use allowed) — see
   `docs/zero-budget-launch-plan.md` §2. Your call.
5. **Deploy approval** (§4) — Render, then Netlify, then CORS +
   API redeploy. Only after 1–4 are settled. Includes the
   code-path decision (§4.1): the repo has no remote, so the
   deploy needs either a private GitHub repo (recommended) or
   the prebuilt-image + CLI path.
6. **RTO/RPO targets** (§5) — recommended RPO ≤ one pilot
   session, RTO 4 hours. Confirm or change the numbers.
7. **Screen-reader walkthrough** (§6) — a real NVDA/VoiceOver
   pass before the pilot opens.

### NOT READY (cannot be done yet — blocked on the items above)

- **Code path to Render/Netlify** — the repo has no remote (all
  37 commits local-only). The blueprint cannot be applied until
  you approve the private-GitHub-repo path or the
  prebuilt-image + CLI path (§4.1). This was found during the
  launch-plan recheck; earlier deploy prep assumed a repo was
  already connected.
- **Web login live verification** — the Supabase login flow is
  verified at the API level (real hosted JWT → `/auth/me` 200)
  and by unit tests, but the browser login against the live
  project can only be checked after deployment (founder decision,
  Option 2). Runs as the mandatory six-point check in the smoke
  test after deploy.
- **Hosted backup drill** — needs a deployed pilot plus a first
  manual dump to restore from. Procedure is written (§3); the
  drill itself is post-deploy.
- **The pilot itself** — nothing is deployed. The pilot opens
  only after the smoke test passes end to end post-deploy.

---

## 1. Pilot accounts — one AP clerk, one approver

No invented users. Every value below is a placeholder you replace
with a real person.

### 1.1 You create the Auth users (Supabase dashboard)

Project: `ap-invoice-pilot`
(https://supabase.com/dashboard/project/aizmwpvdherbyuznpzur).

1. Go to **Authentication > Users > Add user**.
2. **Clerk:** enter the clerk's email
   (`<pilot-clerk-email>`) and a strong password. Enable
   **auto-confirm** so no confirmation email is needed.
3. **Approver:** repeat with the approver's email
   (`<pilot-approver-email>`) and a strong password, auto-confirm
   on.
4. If the pilot has an admin, repeat once more
   (`<pilot-admin-email>`).

Done looks like: each user appears in **Authentication > Users**
with a confirmed email. If a user does not appear, they were not
created — do not move on.

**Rules:** never send a password through chat and never write one
into the repo. The user chooses a password they can change later.
The local demo accounts (password `demo1234`) must never be
created on hosted — they were never created there.

### 1.2 You send me the list

For each user: email (exactly as created in §1.1), role, and —
for the approver — the limit in PKR. Starting point, not a
decision: **one clerk, one approver, approver limit 500,000 PKR.**

| Role | What they can do | Approval limit |
|---|---|---|
| `ap_clerk` | Upload invoices, correct invoice fields | None — no approval authority |
| `approver` | Decide exceptions (approve / reject) | `<pilot-approver-limit>` (e.g. `500000.00` PKR). NULL means they may not approve anything. |
| `admin` | Settings, plus unlimited approval | Unlimited (limit column ignored; leave NULL) |
| `viewer` | Read-only | None |

### 1.3 I run the memberships (agent step, after your list)

The template is `scripts/pilot-users.template.sql`. It targets
the EXISTING seeded tenant **"PayableFix Pilot"** (looked up by
name) and fails loudly — the whole transaction rolls back — if
the tenant is missing or any listed email has no Auth user.
Re-running it is safe (`ON CONFLICT DO NOTHING`). The MCP
service-user row stays commented out and optional.

Filled form (what I will run — placeholders replaced with your
list, nothing else changed):

```sql
-- Pilot users for the PayableFix Pilot tenant.
-- Fill in the four placeholders, then run once against the hosted DB.
DO $$
DECLARE
  v_tenant_id uuid;
  v_clerk_id uuid;
  v_approver_id uuid;
  v_admin_id uuid;
BEGIN
  SELECT id INTO v_tenant_id FROM public.tenants
    WHERE name = 'PayableFix Pilot';
  IF v_tenant_id IS NULL THEN
    RAISE EXCEPTION 'tenant % not found — refusing to create memberships', 'PayableFix Pilot';
  END IF;

  SELECT id INTO v_clerk_id FROM auth.users
    WHERE email = '<pilot-clerk-email>';
  IF v_clerk_id IS NULL THEN
    RAISE EXCEPTION 'no Supabase Auth user for clerk email % — create it in Authentication > Users first', '<pilot-clerk-email>';
  END IF;

  SELECT id INTO v_approver_id FROM auth.users
    WHERE email = '<pilot-approver-email>';
  IF v_approver_id IS NULL THEN
    RAISE EXCEPTION 'no Supabase Auth user for approver email % — create it in Authentication > Users first', '<pilot-approver-email>';
  END IF;

  -- Admin row: delete this block if the pilot has no admin.
  SELECT id INTO v_admin_id FROM auth.users
    WHERE email = '<pilot-admin-email>';
  IF v_admin_id IS NULL THEN
    RAISE EXCEPTION 'no Supabase Auth user for admin email % — create it in Authentication > Users first', '<pilot-admin-email>';
  END IF;

  INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)
  VALUES
    (v_clerk_id, v_tenant_id, 'ap_clerk', NULL),
    (v_approver_id, v_tenant_id, 'approver', <pilot-approver-limit>),
    (v_admin_id, v_tenant_id, 'admin', NULL)
  ON CONFLICT (user_id, tenant_id) DO NOTHING;
END $$;
```

(The committed template carries the same guards and the same
placeholders; the form above is its filled shape. Delete the
membership rows for roles the pilot does not use.)

### 1.4 Verify (agent step)

```sql
SELECT u.email, m.role, m.approval_limit
FROM public.memberships m JOIN auth.users u ON u.id = m.user_id
JOIN public.tenants t ON t.id = m.tenant_id
WHERE t.name = 'PayableFix Pilot';
```

Done looks like: one row per pilot user, roles and limits match
your list, no demo accounts appear. Then each user signs in at
the pilot web URL and the dashboard shows the pilot tenant's
seeded data — that first login is also the first run of the
six-point login check (§4.6).

---

## 2. Credential security — revoke the exposed token

### 2.1 Which token to revoke

**The token pasted in chat on 2026-11-15 ~18:23 PKT.** It was a
Supabase personal access token, pasted directly in the chat
message. It was never used, never stored, and never repeated back
— but anything pasted in chat must be treated as exposed. That
is the token to revoke. Nothing else.

**Do NOT revoke the replacement.** The fresh token was submitted
through the secure connector link the same evening (~18:34) and
is the credential in use now. It was verified functional again
tonight (~23:55 PKT): project read returned HTTP 200 and the
project reports `ACTIVE_HEALTHY`. Revoking it would break the
agent's access to the project; revoking the exposed one does not.

Neither token value is printed anywhere in this plan, in any
document, or in chat. The values live only in Supabase's token
store and (for the replacement) in the secure connector storage.

### 2.2 Dashboard instructions

1. Open https://supabase.com/dashboard/account/tokens (Account
   > Access Tokens) while signed in to the account that owns the
   project.
2. Find the token that matches the one pasted in chat on
   2026-11-15 ~18:23. Identify it by its name and creation time
   — it is the token created that day for the pilot setup, not
   the replacement submitted later through the secure link. If
   two tokens look alike, check creation time: the exposed one
   predates the secure re-submission (~18:34 the same day).
3. Click **Revoke** on that token only. Confirm the revocation.
4. Tell me it is revoked. I will re-verify the replacement still
   works (project read 200) and record the revocation as done.

If you cannot tell the two tokens apart, stop and tell me —
do not guess. Revoking the wrong one breaks access; leaving the
exposed one open leaves a credential that was pasted in chat
valid.

### 2.3 Standing rule going forward

Credentials go through the secure connector flow only, never
through chat. Passwords and keys are never pasted, stored in the
repo, or written into a document. The database password and the
service-role key live in your password manager and in the Render
dashboard environment (server-side only), never in chat.

---

## 3. Backups — free-tier manual procedure

### 3.1 The correction (read this first)

**The Supabase free tier has NO automatic backups.** Daily
backups with 7-day retention are a Pro feature ($25/month). The
Phase 4 report, the founder checklist, and the smoke test
originally assumed daily hosted backups — that assumption was
wrong and is corrected here and in every document it touched.

Consequences: there is **no backup at all until the first manual
dump exists**. Recovery on free is either a manual dump or a
re-seed (which loses every pilot decision since seeding). Free
projects also **pause after 7 days without activity** (manual
resume from the dashboard).

### 3.2 What gets backed up

Two things, together, on the same day:

1. **The database** — a `pg_dump` custom-format dump of the
   whole `postgres` database (all schemas the pilot uses).
2. **The storage bucket** — every object in the private
   `invoice-originals` bucket (the pilot's uploaded invoice
   originals). The database backup alone does not cover files.

### 3.3 Database dump (founder-side — this VM cannot do it)

Direct `psql`/`pg_dump` from this VM is blocked by the egress
proxy, so the dump runs from a machine that can reach the
database: your own machine, or the Render service shell once the
API is deployed.

On your machine (PostgreSQL client tools installed):

```bash
# Password: the project's database password (set when the project
# was created). If you do not have it, reset it first in the
# dashboard: Database > Database settings > Reset database password.
# Never send the password through chat.
pg_dump -h db.aizmwpvdherbyuznpzur.supabase.co -p 5432 \
  -U postgres -d postgres -Fc \
  -f payablefix-pilot-YYYY-MM-DD.dump
```

From the Render shell (after the API deploys): open the
`ap-invoice-api` service > **Shell**, then run the same `pg_dump`
with the host above. The Render `DATABASE_URL` uses the app role,
which cannot dump the whole database — use the `postgres` user
and the database password, not `DATABASE_URL`.

Record after every dump: date, filename, file size, and the
row counts from §3.5. Keep the dump file somewhere safe (your
machine or your own storage) — not in the repo, not in chat.

### 3.4 Bucket backup (same day as the dump)

Simplest (pilot scale — a handful of files): in the dashboard,
**Storage > invoice-originals**, download each object and keep
the files with the dump. Record the object count.

Scripted (when the file count grows): list the objects and
download each with the Storage API using the legacy service-role
key (the same key set as `SUPABASE_SERVICE_ROLE_KEY` on Render;
take it from there or your password manager, never from chat):

```bash
# List objects (folder = tenant id; object names are tenant-scoped)
curl -s "https://aizmwpvdherbyuznpzur.supabase.co/storage/v1/object/list/invoice-originals" \
  -H "apikey: <service-role-key>" \
  -H "Authorization: Bearer <service-role-key>" \
  -H "Content-Type: application/json" \
  -d '{"prefix": "", "limit": 100}'
```

Keep the bucket copy with the same date as the database dump.

### 3.5 Integrity verification (every dump, before you trust it)

A dump you have not verified is not a backup. After each dump:

1. **Row counts** — connect to the dump's source (or list from
   the live DB) and record: invoices 22 (plus any pilot uploads
   since seeding), audit_events 66 (plus new events), vendors 21,
   memberships = number of pilot users.
2. **Audit chain** — from the repo, against the live project:
   ```bash
   cd apps/api && PYTHONPATH=src uv run python ../../scripts/verify-audit-chain.py
   ```
   Expected: `AUDIT VERIFICATION: PASS`. (Against a scratch
   project after a restore, add `--project-ref <scratch-ref>`.)
3. **Bucket spot check** — pick one downloaded file, compare its
   SHA-256 with the object in the bucket; confirm the object
   count matches the recorded count.
4. **Dump readability** — `pg_restore --list <file>` must list
   the tables without error. A dump that cannot be listed cannot
   be restored.

Write the four results down with the date (in `docs/PROGRESS.md`
or your own log). A backup with no written record did not happen.

### 3.6 Restore procedure (drill — and real recovery)

**Never restore over the pilot project.** Every restore goes to
a scratch project first.

1. Create a scratch Supabase project (free tier, any region).
2. Restore the dump into it:
   ```bash
   pg_restore -h db.<scratch-ref>.supabase.co -p 5432 \
     -U postgres -d postgres --clean --if-exists \
     payablefix-pilot-YYYY-MM-DD.dump
   ```
3. Verify the scratch project: row counts match the recorded
   counts; run the audit-chain verifier with
   `--project-ref <scratch-ref>` → `PASS`.
4. Only if the scratch restore verifies AND you have decided
   (founder decision) to roll the pilot back to that dump, repeat
   the restore against the pilot project. That step is never
   automatic and never done by the agent alone.
5. Time the drill end to end and record the wall-clock time —
   that measurement is your real RTO (§5).

If there is no manual dump at all, the only recovery is
re-running `scripts/seed-hosted.py` — which refuses to run while
invoices exist, so it needs a schema reset or a scratch project,
and it loses every pilot decision since seeding. That is the
cost of having no dump.

### 3.7 Cadence (recommendation)

- **After every pilot session with data changes** — a dump the
  same day. That is the recommended cadence: RPO is then one
  session's work.
- **At minimum weekly** — even in a quiet week, one dump per
  week. RPO is then one week's work.
- **Bucket copy every time the database is dumped** — same day,
  same record.
- **First dump:** the day the pilot opens, before any pilot user
  uploads or decides anything. Until that dump exists, RPO is
  "everything since seeding".

### 3.8 Paid alternative (your decision, §5 of the decision report)

Supabase Pro ($25/month): daily automated backups with 7-day
retention, no 7-day pausing, 8 GB database. Recommendation:
manual dumps to start; upgrade to Pro before the pilot holds any
decision you cannot afford to re-enter.

---

## 4. Deployment — Render API + Netlify web (prepare only, do not execute)

**Do not execute any step in this section until you explicitly
approve the deploy.** Applying the Render blueprint creates the
service; creating the Netlify site creates the deployment.
Everything below is preparation.

### 4.1 Prerequisite — the code must reach Render and Netlify first

**This is a real blocker the earlier deploy prep did not surface:
the repo has no remote.** `git remote -v` is empty — all 36
commits are local-only. Render Blueprints and Netlify site
imports both deploy from a connected Git repository, and there
is none to connect. The blueprint cannot be applied until the
code has somewhere to be pulled from.

**Options (your decision, part of the deploy approval):**

- **(a) Private GitHub repo (recommended).** Create a private
  repository, add it as a remote, and push the local history
  once. Both Render and Netlify then connect to it; the blueprint
  applies as written and future deploys can be Git-triggered.
  Pushing needs your explicit approval — it is banned without
  it — and the repo must be private (the code has never been
  public).
- **(b) Prebuilt image + CLI (no GitHub).** Build the API image
  with buildah (verified in Phase 2), push it to a container
  registry, and create the Render service from the image URL;
  deploy the web with the Netlify CLI from the local directory.
  More moving parts, no auto-deploys, and the registry needs an
  account and credentials.

**Recommendation: (a).** One private repo unlocks both
platforms the way the blueprint assumes. Do not approve the
deploy until you have also approved (a) or (b) — "deploy the
pilot" without a code path goes nowhere.

Prepared 2026-11-16 (`docs/github-repo-setup.md`): exact commands
for both paths, verification steps, and the name check — both
`payablefix` (recommended) and `ap-invoice-exception-agent` are
free under `riphahsahiwal` (checked read-only, HTTP 404 for
both). Nothing is created until you approve.

### 4.2 Render — API service

Blueprint: `render.yaml` in the repo root (verified
deploy-ready). It creates nothing until applied — and it can
only be applied once §4.1 is settled.

1. In the Render dashboard, **New > Blueprint**, connect the
   repo from §4.1. Service name: `ap-invoice-api`. Runtime:
   Docker (Dockerfile `apps/api/Dockerfile`, context repo root).
   Plan: **Free**. Region: **Oregon**. Health check path:
   `/health`. `autoDeploy: false` — no deploy happens without a
   founder action.
2. Set the environment variables (dashboard > service >
   Environment). Values from `docs/pilot-env-values.md`:

   | Variable | Value |
   |---|---|
   | `APP_ENV` | `pilot` |
   | `AUTH_PROVIDER` | `supabase` |
   | `LLM_PROVIDER` | `none` |
   | `ERP_ADAPTER` | `mock` |
   | `OCR_ENGINE` | `text_layer` |
   | `STORAGE_BACKEND` | `supabase` |
   | `STORAGE_BUCKET` | `invoice-originals` |
   | `DATABASE_URL` | `postgresql://ap_invoice_app:<app-role password>@db.aizmwpvdherbyuznpzur.supabase.co:5432/postgres` (password from your password manager — the file on this VM is not your copy; never send it through chat) |
   | `SUPABASE_URL` | `https://aizmwpvdherbyuznpzur.supabase.co` |
   | `SUPABASE_SERVICE_ROLE_KEY` | The legacy service_role JWT (dashboard > Settings > API > Legacy API keys — the long `eyJ…` value, NOT the new-format `sb_secret_…` key, which does not work for Storage/Admin). Secret — server-side only. |
   | `CORS_ORIGINS` | Set AFTER the web deploys (see §4.4). Leave unset until then. |
   | `SUPABASE_JWT_SECRET` | Leave **UNSET** (ES256 via JWKS — verified live). |

3. Before the first deploy, validate the filled environment file
   with the repo script (it checks the storage vars and rejects
   the wrong key format):
   ```bash
   bash scripts/validate-pilot-env.sh <filled-env-file>
   ```
   It must PASS. A failing validation stops the deploy.
4. Deploy the service. Wait for it to report healthy, then check
   `GET <render-url>/health` → 200, no auth required.

**Free-tier facts (Render):** 750 instance-hours/month per
workspace — one service running 24/7 is ~720–744h, so it fits,
barely; two services do not. The service spins down after 15 min
idle (cold start 30–60s). 512 MB RAM, no persistent disk (local
files are lost on restart — which is why Storage matters),
5 GB bandwidth, 500 build minutes/month. If hours run out, the
service is suspended for the rest of the month. Sources conflict
on whether a credit card is required to create a free web
service — verify at deploy time; no charge is made on the free
plan.

### 4.3 Netlify — web frontend

1. In the Netlify dashboard, **Add new site > Import an existing
   project**, import the repo from §4.1 (option (a)). Base
   directory `apps/web`, build command `pnpm build`, publish
   directory `.next` — all three are already in
   `apps/web/netlify.toml`, and Netlify auto-detects Next.js.
   Under option (b), deploy from the local directory with the
   Netlify CLI instead — no Git import, no auto-deploys.
2. Set the environment variables (all three are `NEXT_PUBLIC_*`,
   so they ship in the browser bundle — they are public-safe by
   design):

   | Variable | Value |
   |---|---|
   | `NEXT_PUBLIC_SUPABASE_URL` | `https://aizmwpvdherbyuznpzur.supabase.co` |
   | `NEXT_PUBLIC_SUPABASE_ANON_KEY` | The publishable key (`sb_publishable_…`, public-safe) |
   | `NEXT_PUBLIC_API_BASE_URL` | The Render API URL (only known after §4.2 deploys) |

3. Deploy. Note the deployed web origin
   (`https://<site>.netlify.app` or your domain).

### 4.4 CORS sequencing (the step people get wrong)

1. Deploy the API first (§4.2) — with `CORS_ORIGINS` unset, the
   web cannot call it yet. That is expected.
2. Deploy the web (§4.3) and note its origin.
3. Set `CORS_ORIGINS` on Render to exactly the deployed web
   origin (no trailing slash, no extra origins).
4. **Redeploy the API.** The variable only takes effect on a
   fresh deploy.
5. Verify in the browser: sign in works and the dashboard loads
   data. A CORS error at this point means the origin is wrong —
   check it character by character, fix the variable, redeploy.

### 4.5 Pre-deploy checks (run before you approve)

- [ ] Code path decided (§4.1) — private GitHub repo, or
      prebuilt image + CLI
- [ ] Pilot users created (§1.1) and memberships verified (§1.4)
- [ ] Exposed token revoked (§2)
- [ ] Backup decision made (§3.8) and first dump planned
- [ ] Netlify host decided (§7 / zero-budget plan §2)
- [ ] Filled env file passes `scripts/validate-pilot-env.sh`
- [ ] Hosted project healthy, counts 22/66/0/21, audit chain PASS
      (re-verified tonight — see Status board)

### 4.6 Post-deploy smoke test (agent step, after deploy)

`docs/hosted-smoke-test.md` sections B and C, end to end. The
mandatory **six-point login check**:

1. Supabase sign-in works.
2. Sign-out works.
3. Session persists after refresh.
4. Protected routes refuse unauthenticated access.
5. Expired-session handling works.
6. Tenant and role authorization hold (clerk cannot decide,
   approver cannot exceed their limit, cross-tenant data 404s).

Plus: upload → match → decide → post on a synthetic invoice;
structured logs present; rate limits hold. The pilot opens only
if the smoke test passes end to end. Any failure goes in
`docs/PROGRESS.md` with what was seen — never a claim that it
passed.

### 4.7 Rollback (if the deploy goes wrong)

Full procedure: `docs/pilot-rollback-incident-response.md`.
Short version:

- **Before deployment:** the rollback is "do not apply the
  blueprints". Nothing is deployed, nothing to roll back.
- **API (Render):** dashboard > `ap-invoice-api` > Deploys >
  redeploy the last known-good deployment (the one that passed
  the smoke test). Check `GET /health` → 200. Re-run smoke-test
  sections B and C before reopening.
- **Web (Netlify):** dashboard > Deploys > redeploy the last
  known-good deployment. Re-run smoke-test section C.
- **Fast offline:** pause (suspend) the Render service and
  unpublish the Netlify site. Do not touch the database.
  Pausing preserves the evidence for incident response.
- **Full teardown:** delete the Render service, the Netlify
  deployment, and the hosted Supabase project — or keep them
  stopped for the next round. Teardown is a founder decision,
  not an incident reflex.
- **Migrations are additive only.** A migration is rolled back
  by applying its documented inverse, never by editing the file.
  A migration rollback is a founder decision.
- **No rollback may weaken RLS, financial rules, or evaluation
  gates.** If the only fix that restores service weakens one of
  these, the pilot stays paused and you decide.

---

## 5. Recovery — RTO/RPO recommendations

### 5.1 Recommended targets (for you to confirm or change)

| Target | Recommended value | What it means |
|---|---|---|
| **RPO** (how much work may be lost) | **≤ one pilot session** | A dump is taken after every pilot session with data changes (§3.7). The worst case is re-entering one session's decisions. |
| **RTO** (how long a restore may take) | **4 hours** | From deciding to restore to the pilot reopening, including the scratch-project verification (§3.6). |

### 5.2 Why these numbers

- **RPO ≤ one session** is the only honest target on the free
  tier, because RPO is set by the dump cadence and the cadence is
  manual. A weekly minimum cadence would make RPO one week —
  acceptable only if a week's pilot decisions are cheap to
  re-enter. Per-session dumps cost minutes each and keep the
  loss small. If you choose Pro ($25/month), RPO becomes ≤ 24 h
  automatically, with no manual step.
- **RTO 4 hours** is deliberately generous. The mechanical
  restore at pilot size is minutes (local restore measured ~5 s
  at dev size; the hosted time is whatever the drill measures).
  The 4 hours cover the human parts: noticing the problem,
  deciding to restore, creating the scratch project, verifying
  counts and the audit chain, and reopening. A tighter RTO would
  need an automated restore path, which the pilot does not have
  and does not need.
- **What these targets do NOT cover:** the 7-day inactivity
  pause (the project resumes manually from the dashboard — that
  is minutes, not a restore), and a Netlify/Render free-tier
  suspension (waiting out the month, or upgrading — §6 of the
  decision report).

### 5.3 Operational implications

- **Dump cadence sets RPO.** Miss a session dump and RPO
  silently grows to the last dump. Whoever runs the pilot
  session owns the dump that day.
- **The drill sets RTO.** Until the restore drill has been timed
  (§3.6), the 4-hour RTO is an estimate, not a measurement.
  Time the first drill and adjust the number to what it
  measured.
- **No dump = no RPO.** Until the first manual dump exists,
  recovery is re-seeding, and every pilot decision since seeding
  is lost. The first dump happens the day the pilot opens.
- **Restores are founder decisions.** The agent never restores
  over the pilot project on its own. Scratch first, verify,
  then you decide.

---

## 6. Accessibility — final NVDA/VoiceOver walkthrough

Full checklist: `docs/screen-reader-checklist.md`. This section
is the plan for running it.

### 6.1 Setup

- **Tool:** NVDA on Windows, or VoiceOver on macOS — whichever
  the tester already uses. Do not install an unfamiliar screen
  reader for this pass. No screen reader exists on the agent's
  VM, so this cannot be done here.
- **Where:** the deployed pilot web URL, after deployment, against
  the real project — the login page's Supabase Auth mode still
  needs live verification, and the automated specs ran in stub
  mode.
- **Accounts:** a pilot clerk account and a pilot approver
  account (§1). Walk the clerk flow as the clerk and the decision
  flow as the approver.
- **How:** keyboard only (Tab / Shift+Tab, Enter, arrow keys in
  lists and tables). No mouse. Listen to everything the screen
  reader announces, including what it does *not* announce.

### 6.2 What is already covered (do not repeat it)

16 automated checks pass: screen-reader tree audit (8 tests —
every control has a non-empty accessible name, exactly one `main`
landmark, first heading `h1`, no skipped heading levels, Tab
order named); 200% zoom + 320px reflow (4 tests); axe (4 tests —
zero violations at any impact on login, dashboard, invoices,
exceptions). Four real reflow defects were fixed in that pass.
What automation cannot tell you is what the app *sounds like* —
that is what this pass is for.

### 6.3 The walk (page by page)

1. **Login** — Tab order email → password → sign in; fields
   announced by name; wrong-password error announced when it
   appears; the move to the dashboard announced.
2. **Dashboard** — single `<h1>` first; one main region; every
   card, link, and button named by what it does; numbers
   announced with their labels.
3. **Invoice list** — table announced as a table with headers;
   rows read against headers; file input announced with its full
   label; at 200% zoom nothing lost; at 320px the table scrolls
   inside its region.
4. **Invoice detail** — identity, then money, then status; the
   64-char hash announced as one string without breaking layout;
   correction form announced in order (inline, not a modal — no
   focus trap); after a correction, the result announced.
5. **Exception decide** — reason, amounts, and explanation
   announced in full and in order; approve/reject named; the
   approver's limit announced or visible near the controls;
   deciding announces the result. As the clerk, the decide
   controls must not be present at all.
6. **Upload** — control reachable and labelled with file types;
   outcome announced (success, duplicate 409, or failure with
   reason); a scanned PDF fails with "OCR is not enabled"
   announced, not silent.

### 6.4 Evidence checklist (record all of it)

For each finding, one row: page, step, what was announced
(exactly, or "nothing announced"), what it should have said,
severity.

- **Blocker** — the task cannot be completed with the screen
  reader. All blockers fixed before the pilot opens. No
  exceptions.
- **Major** — completable only with difficulty or guesswork.
  Fixed before opening if it touches the decide or login flow;
  otherwise logged with an owner and a date.
- **Minor** — annoyance only. Logged for the next round.

Record the result in `docs/PROGRESS.md`: date, tool used
(NVDA / VoiceOver), account roles walked, findings table, and
the pass/fail call. **A walkthrough with no written record did
not happen.**

---

## 7. Web host — Vercel is OUT, Netlify Free is the host (superseded 2026-11-16 by the $0 decision)

> **Update 2026-11-16:** the founder decided **$0/month until the
> first paying customer — non-negotiable.** Vercel Pro ($20/month)
> is forbidden by that rule, and Hobby is not appropriate for a
> commercial pilot, so **Vercel is out entirely**. The web host is
> now **Netlify Free** ($0, commercial use allowed, no card).
> The evidence below still stands as the finding that rules
> Vercel out; the recommendation is replaced by
> `docs/zero-budget-launch-plan.md` §2. Checklist decision 11
> (Vercel plan) is superseded; decision 12 is Netlify Free.

### 7.1 Verdict

**Do not run this commercial pilot on Vercel at all.** Hobby is
personal, non-commercial use only (evidence below), and Pro is
forbidden by the founder's $0 rule. The pilot's web host is
Netlify Free.

### 7.2 Evidence

Vercel's fair-use guidelines (quoted consistently across
multiple independent pricing reviews of Vercel's own docs,
September–November 2026):

> "Hobby teams are restricted to non-commercial personal use
> only. All commercial usage of the platform requires either a
> Pro or Enterprise plan."

Commercial usage is defined as any deployment "used for the
purpose of financial gain of anyone involved in any part of the
production of the project, including a paid employee or
consultant writing the code". Vercel's examples include
"receiving payment to create, update, or host the site". Asking
for donations does not count as commercial; a commercial product
pilot does.

Vercel's own pricing page states the same line: "Our Hobby plan
is for personal, non-commercial use."

### 7.3 What happens if you stay on Hobby anyway

- Vercel can pause the deployment for commercial use on a Hobby
  plan — the pilot would stop serving with no warning beyond
  their notice.
- Hobby caps are hard and cannot be bought past: 100 GB transfer,
  1M requests, 10 GB origin transfer, 4 CPU-hours, 1M function
  invocations per month. Past a cap, the feature pauses until
  30 days have passed. (The pilot's actual usage is far below
  these caps — the risk is the terms, not the usage.)
- Hobby is one seat: a second person who needs to deploy forces
  Pro anyway.

### 7.4 The Pro option

- **$20/month platform fee** (per deploying seat; viewer seats
  are free). Includes one deploying seat **plus $20 of monthly
  usage credit** (not an allowance on top — the $20 fee buys $20
  of metered usage). Additional deploying seats are $20 each.
- Commercial use allowed. Usage past the $20 credit is billed
  on demand instead of pausing the deployment.
- **Expected pilot cost on Pro: $20/month flat.** The pilot's
  usage (a handful of users, synthetic data, a few deployments)
  sits well inside the $20 credit, so the bill should be the
  platform fee alone. Confirm on the first invoice.
- Upgrade path: dashboard > team settings > change plan to Pro.
  No code change, no redeploy needed for the plan change itself.

### 7.5 Recommendation (superseded)

**Netlify Free ($0/month).** The only terms-compliant $0 option
for a commercial product — see `docs/zero-budget-launch-plan.md`
§2 for the comparison and the evidence. The Pro option below is
kept as a priced record only; it is NOT approved and NOT to be
bought while the $0 rule stands.
— say so explicitly, and do not treat a later pause as a surprise.
This is your decision (§7 in the checklist is new — see below).

---

## 8. Final readiness — recheck (2026-11-15 ~23:55 PKT)

Rechecked tonight for this plan. "Verified" means checked live
against the project, the repo, or the test run — not taken from
an earlier report.

| Area | Status | Evidence (when / how) |
|---|---|---|
| Code (latest) | VERIFIED | Tree clean at `b3ab483`; nothing changed since the Phase 5 battery. No uncommitted work. |
| Migrations | VERIFIED | 6/6 hosted migrations applied, auth stub excluded — re-checked via Management API SQL tonight. |
| Secrets handling | VERIFIED | No Supabase tokens, no long JWTs in tracked files (re-scanned tonight); `.env` gitignored, 0 tracked; service-role key server-side only; passwords never in chat or repo. |
| Tenant isolation | VERIFIED | PASS with populated data (Phase 4); seeded counts unchanged tonight (22/66/0/21). |
| Audit integrity | VERIFIED | Chain PASS on 66 events (Phase 5); count still 66 tonight and the table is append-only, so the chain is unchanged. |
| Storage security | VERIFIED | Bucket `invoice-originals` public=false (re-checked tonight); live-verified upload/download/delete + cross-tenant 404 (Phase 4). |
| Tests | VERIFIED | Lint 0; API 252/2; web 45; build 0; eval v1 PASS; eval-rw gates PASS (FAA 0.0); E2E 32 — all this evening. |
| Deployment config | VERIFIED | `render.yaml` free + autoDeploy off; env validator enforces storage vars + key format; Netlify config committed (`apps/web/netlify.toml`). |
| Code path to platforms | NEEDS MY ACTION | Repo has no remote (37 local-only commits). Blueprint/import cannot run until the §4.1 decision (private GitHub repo recommended, or image + CLI). Found in this recheck. |
| Pilot accounts | NEEDS MY ACTION | Template corrected + tested; awaiting your user list (§1). |
| Exposed credential | NEEDS MY ACTION | Replacement verified functional tonight; exposed token still to be revoked (§2). |
| Backups | NEEDS MY ACTION | Procedure written (§3); no manual dump exists yet; drill not run (needs deploy). |
| Web host (Netlify Free) | NEEDS MY ACTION | Vercel is out (§7, superseded by the $0 rule); Netlify Free decision yours (checklist decision 12). |
| Web login (live) | NOT READY | API-level verified; browser check needs the deployed pilot (§4.6). |
| Backup drill | NOT READY | Needs deploy + first dump (§3.6). |
| Screen-reader walkthrough | NOT READY | Needs deploy + a human with NVDA/VoiceOver (§6). |
| The pilot itself | NOT READY | Nothing deployed. Opens only after the smoke test passes. |

**Nothing in this recheck weakens a financial safety rule, RLS,
audit integrity, or an evaluation threshold.** The overbilling
recall on scans (0.5833) is measured, not gated, and the pilot
stays text-layer — no gate was loosened to reach any green number.

---

## Appendix A — cost summary

| Line | Cost |
|---|---|
| Supabase Free | $0/month (500 MB DB, 1 GB storage, 5 GB egress, 50k users; no backups; pauses after 7 days idle) |
| Render Free | $0/month (750 instance-hours; one 24/7 service fits barely; sleeps after 15 min idle) |
| Netlify Free | $0/month (300 credits/month; commercial use allowed; pauses at the cap instead of billing) |
| Vercel | OUT — Hobby forbids commercial use; Pro ($20/month) is forbidden by the $0 rule (§7) |
| **Total** | **$0/month** |
| Optional: Supabase Pro (backups + no pause) | +$25/month |
| Optional: Render Individual (no sleep) | +$7/month |

No overage billing on any free tier — limits return errors or
pause serving; nothing bills you without a payment method on file.

## Appendix B — file map (where each procedure lives)

- This plan: `docs/FOUNDER-LAUNCH-PLAN.md`
- Zero-budget plan (authoritative for the $0 launch):
  `docs/zero-budget-launch-plan.md`
- Netlify config: `apps/web/netlify.toml`
- GitHub repo setup: `docs/github-repo-setup.md`
- Founder decisions + status: `docs/founder-approval-checklist.md`
- Decision report: `docs/phase5-founder-decision-report-2026-11-15.md`
- Onboarding: `docs/pilot-onboarding-guide.md`
- Backup/restore: `docs/pilot-backup-restore.md`
- Screen reader: `docs/screen-reader-checklist.md`
- Rollback/incident: `docs/pilot-rollback-incident-response.md`
- Smoke test: `docs/hosted-smoke-test.md`
- Deploy values: `docs/pilot-env-values.md`
- Membership template: `scripts/pilot-users.template.sql`
- Env validator: `scripts/validate-pilot-env.sh`
- Audit verifier: `scripts/verify-audit-chain.py`
- Deploy blueprint: `render.yaml`

## Appendix C — decision log (this plan)

- Launch plan prepared 2026-11-15 ~23:55 PKT at the founder's
  order. No deploy, no publish, no push, no paid resource, no
  secret exposure.
- Vercel Hobby verdict verified against Vercel's fair-use
  guidelines via multiple independent November 2026 pricing
  reviews quoting Vercel's own docs (Hobby = personal,
  non-commercial only; Pro = $20/month, 1 seat + $20 credit).
- Readiness rechecked live tonight: replacement credential,
  project health, 6 migrations, app role, FORCE RLS 20, DELETE
  grants, counts 22/66/0/21, bucket privacy, JWKS (ES256), secret
  scan, clean tree at `b3ab483`.
- Two check-script mistakes found and fixed during the recheck
  (not product bugs): the hosted migration table records
  `filename`, not `migration_name`; the JWKS fetch needs retries
  because the egress proxy truncates responses. Both are recorded
  in the project memory.
