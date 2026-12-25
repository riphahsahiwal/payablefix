# PayableFix pilot checks

Use synthetic data only. Keep financial actions on hold and the model provider off. A green review build alone does not authorize a release.

## A · Practice invoices and cleanup

Before invitations, build a [private rehearsal packet](../validation/SYNTHETIC_PILOT.md) with `make pilot-kit OUT="/private/new-folder"`. Use an existing private parent outside Git. Only the participant folder contains the neutral exercise. Keep the guide and blank timing worksheet separate. CI compares each original with the trial download and checks the scoring rules. Offline practice cannot count as pilot adoption.

1. Use a newly redeemed invitation in a disposable test environment. Sign in as a clerk. Open Invoices and check the five links. Try a keyboard at a narrow width. Confirm there is no trial upload control. Direct file submissions, including renamed files, must return 403 without creating an invoice.
2. Open the clean invoice, the price discrepancy, the unknown supplier, the duplicate with a different PDF and the second receipt claim. Compare the PDF, total highlight and findings. Two claims of 60 against 100 received exceed the receipt by 20. Keep final decisions on hold. Check that another workspace cannot retrieve the originals.
3. The generated PDF belongs to its trial extraction record. Old trials have no backfill. Record each trial ID, expiry, original locations, identity references, shared memberships, program invitation, backup expiry, authorization and operator in a restricted inventory before cleanup. Never copy invoice content or credentials into the inventory.
4. For an expired synthetic fixture, cancel once and check that it remains. Confirm the inventory, type the exact ID and submit once. Verify row counts against the program audit receipt. If the response is lost, check the receipt and refresh the due list before any retry. Escalate discrepancies.
5. The deletion receipt covers the reported database rows only. Separately reconcile external files, provider accounts, shared identities, first-seat invitations, retained program receipts and backup expiry under the owner's retention policy. Never delete a shared identity as part of this process. Record evidence and unresolved items. Require approved retention terms and a rehearsed cleanup before accepting real data.

## B · Quality and operations

* Compare both OCR engines on the original synthetic scans (seed 27) and a second set with new values and noise (seed 8191). Both use the same layout families. Report the sets separately. Record line recovery, overbilling and unsafe clearances by engine. Count unread fields as misses, incorrect values as both a miss and a false positive, and correct absence as neither. Inspect the five field F1 scores separately. Test angle, contrast and source coordinates separately. A scan stays on manual review in the hosted text-layer configuration. Treat a failed target as open.
* Run the full Chromium suite. On disposable CI, run the invitation journey with `TRIAL_BROWSER=firefox`, `webkit` and `msedge` using `make trial-browser`. Each additional browser runs twice with fresh accounts and no retries. Check keyboard navigation, small-screen layout, automated accessibility checks and original evidence. Record actual browser coverage. WebKit alone does not certify Safari.
* Export scheduled runs of `monitoring.yml` for at least the last nine days with the complete GitHub response count and each event, created_at and conclusion. Run `make monitor-check EXPORT=/path/to/runs.json` from an independent host. Investigate nonzero exit status, incomplete history, missing windows or any failed run. Recheck the next closed UTC window and record recovery. Keep the seven-day gap visible until it ages out.
* The watchdog on the default branch would use the same scheduler as the probes. Assign an owner and independent check, verify notifications and rehearse failure and recovery before relying on it. Do not place secrets, customer information or endpoint responses in public logs.

## C · Release preparation only

Pin the review SHA and both workflows. Check differences from main, hosting configuration, exact migration inventory, capacity at zero cost, recovery evidence, rollback plan, MFA and password rotation status. Keep preflight SQL offline until separately approved. Record unknowns as blockers. Require a verified restore and explicit owner approval before release actions. Plan an invite-only synthetic pilot first. Require documented feedback, retention and signed data terms, plus separate approval for a controlled real-data pilot.
