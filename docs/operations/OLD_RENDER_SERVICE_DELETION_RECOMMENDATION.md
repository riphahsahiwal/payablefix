# PayableFix — Old Render Service: Read-Only Deletion Recommendation

**Scope:** Render service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`).
**Status:** 2026-11-22. **This document is a recommendation only. It deletes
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

## Related documents

- `docs/project/REMAINING_GATES.md` — gate C-10 (founder decision).
- `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md` — the live service and its
  rollback targets.
- `docs/operations/OPERATIONS.md` — the stale-`render.yaml` note.
