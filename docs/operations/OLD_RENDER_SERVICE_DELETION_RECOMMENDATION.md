# PayableFix — Old Render Service: Read-Only Deletion Recommendation

**Scope:** Render service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`).
**Status:** 2026-11-25 — checks 1+2 verified read-only (Phase 4b,
`work/final-p4b-ops`); **decision: PRESERVE pending founder authorization**
(see verification record below). **This document is a recommendation only. It deletes
nothing.** Deletion is a founder decision (gate C-10 in
`docs/project/REMAINING_GATES.md`). No agent may delete the service, and no
step in this document performs or authorises a deletion.

## What the service is

- **Name:** `ap-invoice-api` — the original Render service name, from before
  the service was renamed/recreated as `payablefix`.
- **Service ID:** `srv-dbt1s58ae00c739dvbdg`.
- **State:** failed, not running. It is not the live API. The live API is the
  separate service `payablefix` (`srv-dbt2h6mi0phs73egp68g`), Free, Oregon,
  Auto-Deploy Off, live deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`.
- **Why it still exists:** it was left in place when the four Render services
  were recreated on 2026-11-10 (the old services were deleted then, verified
  404s — this one survived as a failed, non-running service), and its fate has
  been a founder decision ever since. The repo's `render.yaml` still names
  `ap-invoice-api` in places and is stale as a live-configuration reference
  (it also says the frontend runs on Vercel; it runs on Netlify).

## Recommendation: delete it — after two checks

**Recommendation: the founder should delete `ap-invoice-api`
(`srv-dbt1s58ae00c739dvbdg`)**, because:

1. It serves no traffic, runs no code, and is not a rollback target (the
   rollback targets are the known-good deploys of the `payablefix` service —
   see `KNOWN_GOOD_DEPLOYMENTS.md`).
2. Its continued existence is a confusion risk: it shares the old service
   name that `render.yaml` still references, so a future operator (or an
   automated step) could mistake it for the live service, deploy to it, or
   read its settings as the live configuration.
3. It consumes no meaningful free-tier allowance while not running, so there
   is no cost urgency — but there is also no benefit in keeping it.

**Do not delete it until the founder has confirmed both checks:**

- [ ] **Check 1 — nothing points at it.** Confirm no dashboard, document,
      script, workflow, or environment variable references
      `srv-dbt1s58ae00c739dvbdg` or an `ap-invoice-api.onrender.com` URL as a
      live dependency. (Known references are historical: `render.yaml` as a
      blueprint reference, and the launch/phase reports that record the
      rename. Those are records, not dependencies — they do not block
      deletion, but they should not be rewritten to hide the history.)
- [ ] **Check 2 — no data lives only in it.** Confirm the service holds no
      environment-variable value, log, or deploy artifact that exists nowhere
      else and is still needed. The live service `payablefix` holds the
      current configuration; the repo holds the code and the migration
      history. If any value exists only on the old service and is still
      needed, copy it to the founder's secure store first — never into chat
      or a document.

## If the founder decides to keep it

That is a valid decision. If kept, record the reason and the review date in
this document (or in `PLAN.md`), and keep the weekly Render availability
check confirming it is still not running (`COLD_START_AND_RESOURCE_LIMITS.md`).
"Kept by default because nobody decided" is not a decision — the gate stays
open until the founder decides either way.

## If the founder decides to delete it (founder action, dashboard only)

1. Founder opens the Render dashboard → service `ap-invoice-api` →
   Settings → Delete service. (Exact dashboard wording may differ; the
   founder confirms the service ID `srv-dbt1s58ae00c739dvbdg` before
   confirming — deleting the live `payablefix` service by mistake would be a
   SEV-1 outage with no backup to restore from.)
2. Confirm afterwards: the service is gone from the dashboard; the live
   service `payablefix` is untouched (live deploy still
   `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`); `/health` still returns ok.
3. Record the deletion in `PLAN.md` and close gate C-10.
4. Do not rewrite history: the launch/phase reports that mention
   `ap-invoice-api` remain as records of what existed.

## Verification record — 2026-11-25 ~03:40 UTC (Phase 4b, read-only)

Both checks were executed via the Render API and a repo grep. No value
was read; no service was touched; the live `payablefix` service was
verified untouched afterwards (live deploy
`dep-dc2pc0jrjlhs73ddj880` @ `f6487d4`, `/health` ok).

- **Check 1 — nothing points at it: PASS.** Repo-wide grep for
  `srv-dbt1s58ae00c739dvbdg` and for `ap-invoice-api-ngrg` /
  `ap-invoice-api.onrender.com` finds references only in docs as
  historical records (`docs/PROGRESS.md`, `docs/operations/*`,
  `docs/project/*`, `MEMORY.md`) — no workflow, script, environment
  file, or config references the old service as a live dependency.
  `render.yaml` names `payablefix` and explicitly warns never to
  recreate `ap-invoice-api`. The old service is not a rollback target
  (rollback targets are the live service's deploys —
  `KNOWN_GOOD_DEPLOYMENTS.md`).
- **Check 2 — no data lives only in it: PASS on keys, VALUE-LEVEL
  UNCONFIRMED.** Environment-variable **keys** (values never read —
  the API returns them and they must not be exposed): the old service
  holds 10 keys (`DATABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`,
  `SUPABASE_URL`, `STORAGE_BACKEND`, `STORAGE_BUCKET`, `OCR_ENGINE`,
  `ERP_ADAPTER`, `LLM_PROVIDER`, `AUTH_PROVIDER`, `APP_ENV`); the live
  `payablefix` service holds all 10 of those plus `CORS_ORIGINS` (11
  keys). No key exists only on the old service. The live service is
  verified working (`/health` ok), so its configuration is complete by
  definition. What the API cannot establish without exposing secrets is
  whether any **value** on the old service differs from the live one
  and is still needed elsewhere — that half of the check needs the
  founder's dashboard confirmation (or a secure-store comparison),
  and is recorded as the one open sub-item.
- **No active traffic / no live deploy:** the old service's only deploy
  is `dep-dbt1s58ae00c739dvc2g` (2026-11-15, `blueprint_sync`, commit
  `0593fec`), status **`update_failed`**; the service record was last
  updated 2026-11-15 and shows `autoDeploy: off`,
  `suspended: not_suspended`. Its URL
  `https://ap-invoice-api-ngrg.onrender.com/health` does not answer
  (curl timeout, HTTP 000). Nothing serves traffic from it.

**Decision: PRESERVE (do not delete in this phase).** Both checks pass
at the level the API can verify, but deletion is not executed because:
(1) FR-23 reserves the delete authorization to the founder and no
founder delete authorization has been given — the governing decision
package records the recommendation as "(a) Delete after the two
checks", not as an executed order; (2) the value-level half of check 2
is unconfirmable from the API without exposing secrets. The founder's
remaining steps: confirm in the Render dashboard that no value on the
old service is needed elsewhere, then reply
`FR-23: delete ap-invoice-api after checks 1+2 confirmed` (or keep it
with a reason + review date). The deletion itself stays a founder
dashboard action (Settings → Delete service, confirming the service
ID `srv-dbt1s58ae00c739dvbdg` first) followed by the post-deletion
confirmation in the section below.

## Related documents

- `docs/project/REMAINING_GATES.md` — gate C-10 (founder decision).
- `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` — the live service and its
  rollback targets.
- `docs/operations/OPERATIONS.md` — the stale-`render.yaml` note.
