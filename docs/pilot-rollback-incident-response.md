# Rollback and incident response — PayableFix controlled pilot

Prepared 2026-11-15 (Phase 5). The pilot runs on synthetic data
only, with the mock ERP adapter and no LLM. Nothing here deploys
anything or touches real financial data.

Related documents: `docs/pilot-prep.md` (§Rollback),
`docs/DEPLOYMENT.md` §6 (rollback), `docs/hosted-smoke-test.md`
(the checks that must pass again before the pilot reopens),
`docs/pilot-backup-restore.md` (restore procedure).

## Part A — Rollback

### Before deployment: the rollback is "do not apply the blueprints"

The pilot is not yet deployed. Until the founder approves the
deploy, there is nothing to roll back: `render.yaml` is a blueprint
that creates nothing until it is applied, and the Vercel project
does not exist yet. If anything in preparation turns out wrong, the
rollback is to stop, fix the preparation, and re-verify — never to
apply a blueprint in order to test whether it works.

### After deployment: rolling back the API (Render)

The API service is `ap-invoice-api`, built from a commit, with
`autoDeploy: false` — no deploy happens without a founder action.

1. In the Render dashboard, open the `ap-invoice-api` service.
2. Open **Deploys** (or **Events**) and find the last known-good
   deployment — the one that passed the hosted smoke test
   (`docs/hosted-smoke-test.md`).
3. Redeploy that deployment (Render keeps the previous working
   deploy). If the bad deploy came from a new commit, redeploy the
   previous commit instead.
4. Wait for the service to report healthy, then check `GET /health`
   on the API URL (200, no auth required).
5. Re-run the hosted smoke test sections B and C before the pilot
   reopens. A rolled-back API that has not passed the smoke test
   stays closed.

Do not change environment variables as part of a rollback unless
the bad deploy itself changed them. If a variable is wrong, fix the
value in the dashboard and redeploy — do not edit `render.yaml` in
a hurry and apply it unreviewed.

### After deployment: rolling back the web (Vercel)

1. In the Vercel dashboard, open the pilot web project.
2. Open **Deployments** and find the last known-good deployment.
3. Redeploy that deployment (Vercel keeps previous deployments
   available for redeploy).
4. Re-run the hosted smoke test section C (the six login checks)
   before the pilot reopens.

### Taking the pilot offline fast

If something is wrong and the cause is not yet known, stop serving
traffic first and diagnose second. Do not touch the database.

1. **API:** in the Render dashboard, pause (suspend) the
   `ap-invoice-api` service. Browser calls then fail closed; no
   upload, decision or posting can happen while it is paused.
2. **Web:** in the Vercel dashboard, suspend (or pause) the pilot
   deployment. The login page stops answering.
3. Tell the pilot users the pilot is paused and why, in plain
   language. Do not leave them guessing whether their last action
   went through.
4. Do not delete anything yet. Pausing preserves the evidence
   (logs, audit events, the database) for the incident response
   below. Deletion is a separate, founder-only decision.

### Full teardown (pilot rollback, `docs/pilot-prep.md`)

There is no production data to protect: rollback can be teardown.
Delete the Render service, the Vercel deployment and the hosted
Supabase project — or keep them stopped for the next round. Nothing
in the pilot can affect local development: the local cluster and
`.env` are untouched. Teardown is a founder decision, not an
incident reflex.

### Migrations

Migrations are additive only. Never edit an applied migration.
A migration is rolled back by applying its documented inverse,
never by editing the file — the FORCE RLS migration
(`20261115130000`) carries its rollback (NO FORCE + DROP
FUNCTIONs + DELETE service user) in its header
(`docs/DEPLOYMENT.md` §6). A migration rollback is a founder
decision, done as the database owner, and the hosted smoke test
runs again afterwards.

## Part B — Incident response

### What counts as an incident

Any one of these is an incident. Do not downgrade one to "a bug to
look at later" — stop the affected flow first.

1. **Cross-tenant data visible** — a pilot user sees another
   tenant's invoices, vendors, exceptions or audit events.
2. **An invoice auto-approved** — an invoice reaches an approved
   or posted state without a human decision. (False auto-approval
   is 0.0 in every evaluation run; any occurrence in the pilot is
   an incident, not a statistic.)
3. **A payment posted** — anything that looks like a real payment
   or a real ERP posting. The pilot uses the mock adapter only, so
   any real posting is an incident by definition.
4. **Audit chain fails verification** — `POST /api/v1/audit/verify` or
   `scripts/verify-audit-chain.py` reports anything other than
   PASS.
5. **Auth bypass suspected** — a user reaches data or actions
   without signing in, without a membership, or with another
   user's session; or a login that should have failed succeeded.

### First three actions — for every incident

The same three, in order, whatever the type:

1. **Stop the affected flow.** Pause the Render service (and the
   Vercel deployment if the web is involved) as in Part A. Do not
   keep serving traffic while diagnosing. Do not delete anything.
2. **Preserve evidence.** Before any fix, capture:
   - the audit events for the affected tenant (export via the
     Management API SQL endpoint, or run
     `scripts/verify-audit-chain.py` and keep its output);
   - the Render logs for the affected window (structured JSON
     lines: request_id, method, path, status — no tokens,
     filenames or document text should be in them; if they are,
     that is itself a finding);
   - the exact time, the user and tenant involved, the URL or API
     call, and what was seen. Screenshots help; the audit events
     are the record that matters.
3. **Notify the founder.** Plain language, immediately: what
   happened, what is stopped, what evidence is preserved, and what
   is needed next. Do not wait until the cause is understood.

Then, per incident type:

| Incident | After the first three actions |
|---|---|
| Cross-tenant data visible | Do not let the affected user keep using the pilot. Re-run the populated isolation check (the Phase 4 procedure) and the audit verification before anything reopens. |
| Invoice auto-approved | Freeze decisions on that invoice. Check the audit chain for how it reached its state; check whether the matcher or the decision path changed. |
| Payment posted | Confirm it was the mock adapter (`MOCK-…` draft id) or a real posting. If real, treat the ERP connection as compromised and keep the pilot paused until the founder decides. |
| Audit chain fails | Do not write anything to the audit table. Run the verifier again to rule out a transient read; if it still fails, the pilot stays paused until the chain is explained. |
| Auth bypass suspected | Revoke the affected sessions in the Supabase dashboard (Authentication > Users > the user > delete sessions). Do not rotate any credential until the founder approves the rotation. |

### Who decides what

- **Founder only:** any production data change, any deploy or
  redeploy, any credential rotation, any teardown, any migration
  rollback, and reopening the pilot after an incident.
- **First responder (agent or pilot admin):** stopping the
  affected flow, preserving evidence, and notifying the founder.
  Nothing else. In particular, nobody fixes an incident by
  changing data by hand in the database — that is a production
  data change and needs the founder.

### The rule no incident fix may break

**No incident fix weakens RLS, financial rules, or evaluation
gates.** Not temporarily, not "just until the pilot reopens":

- Do not turn off FORCE RLS, drop a policy, or widen a grant to
  make something work again.
- Do not lower an approval limit check, skip the human decision,
  or auto-approve anything to clear a queue.
- Do not loosen an evaluation gate (for example the overbilling
  recall or the reason-checks gate) to make a failing check pass.
- Do not bypass the login rate limit or the membership check.

If the only fix that restores service weakens one of these, the
pilot stays paused and the founder decides. A paused pilot is a
delay; a weakened control is a different product.

### Reopening after an incident

The pilot reopens only when all of these are true:

1. The cause is understood and written down (what happened, why,
   what changed).
2. The fix is in place and does not weaken any control above.
3. The hosted smoke test (`docs/hosted-smoke-test.md` sections B
   and C) passes end to end on the deployed pilot.
4. The audit chain verifies PASS (`scripts/verify-audit-chain.py`
   or `POST /api/v1/audit/verify`).
5. The founder approves reopening.

Record the incident in `docs/PROGRESS.md`: date, type, what was
seen, what was stopped, what evidence was preserved, the cause,
the fix, and the reopening checks. An incident with no written
record did not happen — and will happen again.
