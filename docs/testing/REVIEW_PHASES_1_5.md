# PayableFix review checklist

**18 December 2026 · Review branch only**

Use the full commit ID to compare both manually dispatched workflows. Do not use a green result from another commit to approve the candidate. The branch has no authorization to merge, publish, migrate a hosted database, contact users, make a live provider call or spend money.

## 1. Matching

- A receipt of 100 units permits 60 plus 40. The default two percent tolerance applies once per order line, so 102 passes the quantity check and 103 requires review. Check a repeated 60 plus 60 invoice in the exception queue.
- A unique item code resolves to its order line. Repeated order codes need a corresponding line number. An unknown or ambiguous reference must reach review. Preserve price checks for each contributing line.
- Reservations include other invoices in the same tenant and exclude the current one. Rejection or voiding releases the reservation. Unapproved credits cannot create room for another invoice. Concurrent matches serialize reads of prior reservations through the same tenant transaction lock as the audit chain.
- Exact file duplicates remain separate from suspected business duplicates. Preserve exact invoice candidates across dates. Require the same vendor, total, currency and date for case and punctuation variants. Review candidates manually.

## 2. Extraction and evidence

The API returns raw text, original field confidences and zero-based locations in `extraction`. The web app requests a field by key. The API renders the stored page and highlights its source only after checking tenant access. Downloads and previews share the original access log. A preview failure leaves the manual path available.

Report the standard 200 text PDFs, 22 extra cases and six uncertain tax presentations separately. A faulty clearance blocks release. Require the PRD field, line and recall targets for standard text. Preserve warnings on rematch and until the affected field is reviewed.

Each scan job generates 34 synthetic cases using seed 27. Compare scored documents, correctly located values and lines, contract overcharges, clean reviews, peak memory and processing time per engine. Extraction refusals count against coverage. An invalid probe, broken worker, zero scored cases or a faulty clearance fails the job. The scan gate checks safe handling. Keep hosted OCR on `text_layer` and route scans to manual entry until an approved environment independently meets accuracy and resource targets.

## 3. Heading selection

Leave `LLM_PROVIDER=none` and the key empty. A model can choose a heading only for an active synthetic evaluation verified by the server. The integration accepts one allowed heading for a known reason. Extraction text, tenant identifiers and financial values stay local. Timeout, throttling, invalid JSON and an invalid choice retain the complete rule-based explanation. CI uses mock transports only. The process-local cap resets on restart. It is insufficient as a billing control.

## 4. Trial access and retention

Test separate clerk and approver invitations, role restrictions, expired sessions, MFA, revocation, cross-company denial and feedback. The first redemption starts the shared 14-day evaluation for standard invitations. The second invitation does not restart the clock. Two requests using one code or competing codes for one approver seat must create exactly one user and one approver membership. The tests force overlapping database transactions, roll back and repeat through the API.

The operator reviews the due list on the feedback dashboard daily. The UI requires the trial ID and the API checks the retention date again. No scheduled purge is installed. Rehearse only against disposable synthetic tenants in this phase.

1. Verify the company and exact trial ID, approval to delete, expiry plus 30 days, linked identities and stored originals. Record the cleanup inventory in the authorized private environment. Never commit the inventory or object paths.
2. Confirm the second tenant remains accessible. Confirm pending retention returns 409 and an unauthorized member gets 403.
3. For an authorized due trial, compare the deletion receipt with the inventory. Check operational rows and feedback are gone. The program audit retains the count receipt. The trial's own audit chain is purged. Check the original tenant cannot sign in through the trial membership.
4. Account for external identity records, first-seat invite records, storage objects and retained backups separately. Never delete a shared identity or a shared content-addressed file still in use. Provider cleanup requires an authorized operator. A failed or ambiguous operation needs reconciliation against the current ledger before a retry. Keep unresolved items open.

## 5. Release checks

- The CI API job runs formatting, lint, strict typing, database integration, synthetic matching and coverage. Record each skip. The deployment-dependent storage probe and machine-specific cluster check require their own environments. The Tesseract job reruns the rendered-scan test with the binary installed. Optional PaddleOCR needs its own runtime.
- The browser job runs the complete Chromium suite on manual dispatch, including accessible navigation and both evaluation seats. Push and PR checks retain the fast smoke subset. Browser timings are observations on the isolated runner. Compare initial and repeat list loads to two seconds, UI interaction to 200 ms and synthetic extraction plus match p95 to 30 seconds. Recheck hosted performance before promising an SLA.
- The web job measures frontend statements and builds the production bundle. The project coverage policy remains warning-only. Review the 79% frontend and 90% API floors alongside financial regression tests.
- Rehearse a fresh database and a pre-trial upgrade through the five November files, `20261218120000_serialize_trial_seats.sql` and `20261218130000_trial_permissions.sql`. Repeat application and compare full ledger filenames, including both files sharing a timestamp. Exclude the local auth stub from any hosted execution. Reconcile the earlier credential-revocation migration against the live ledger when authorized.

## 6. Release hold and permission review

- Verify `GET /api/v1/auth/me` reports the hold. Test direct approval, rejection, posting and replay requests with synthetic approver and administrator accounts. Expect HTTP 403 and `FINANCIAL_ACTION_HOLD`. Confirm review and feedback remain available. Check for unchanged decisions, posting records, audit history and invoice state.
- Only dev and test with stub authentication, local storage, mock ERP and a loopback or Docker host database URL can run financial simulations. Set `FINANCIAL_ACTION_HOLD=true` to rehearse the hold there. A false value cannot unlock hosted use.
- For any separately approved hosted rollout, plan one transaction for pending trial functions and the permission policy so temporary default grants never become visible. Verify effective access for platform and application roles and review inherited rights before commit. Keep Auth and Storage separate. Stop on ledger drift or failed checks.
- This branch authorizes no hosted change. Keep release paused pending credential rotation evidence, hosted project and backup checks, and explicit release approval.
- The independent recovery job restores the seeded CI database into a second disposable database, verifies file hashes, audit integrity, access restrictions and cleanup, and runs the manifest and monitoring tests. The separate Docker workflow builds and starts the API and checks the Render blueprint. Neither workflow deploys the branch.
- To rehearse missed-check detection, run `python -m pytest -q scripts/tests/test_monitor_windows.py`. An offline report can be generated with `python scripts/monitor_windows.py monitoring-runs.json --start 2026-12-01T00:17:00Z --count 28` using a complete export of the monitoring workflow for that period. Manual retries cannot fill missed scheduled windows. A gap is an unknown interval, not an outage measurement.

## Approval and rollback

Show the founder both run links, commit, diff, benchmark results, skips and any failed targets. Keep the hosted hold in effect. Before any later release, verify credential rotation, MFA, the actual hosted migration ledger, an approved backup, deploy triggers and the known-good application versions. Stop on drift. A rollback restores the previous compatible app versions under an approved plan. Never reset a live database. A hosted restore still requires a separate isolated target and all checks in the [recovery procedure](../operations/FR01_DRILL_PROCEDURE.md).
