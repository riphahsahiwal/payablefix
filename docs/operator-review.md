# B2–B4 operator review

Keep synthetic work in the gated workspace. Do not enter customer data, send reminders, issue invoices, pay, post, change production or invite anyone during this exercise.

## B2 · Scans and monitoring

Run `make test-shadow` and `make field-review`. For an individual synthetic PNG use `make field-review PAGE=sample.png`. The page search accepts one calibrated printed Total label on the left or کل رقم on the right, with the amount on the same line. It reads upright, sideways and upside-down bands. See [the scan trace and inventory instructions](c1-c2-review.md). A missing result means inspect the original. A result always needs manual review. Check signs, digit grouping, total versus subtotal, currency, decimal places and competing labels. Other fonts, handwriting, arbitrary layouts and real scan quality remain unverified. Do not infer general OCR accuracy from this fixture.

The application parser also accepts supported totals in adjacent lines and reversed single-divider rows. It retains original words, caps confidence for normalized layouts and rejects conflicting totals. The offline image reader does not replace the application's OCR engine.

Run `make review-monitor EVIDENCE=/private/monitor.json` on the output of monitor_evidence.py. Inspect the current closed week, the UTC openings with gaps and the original GitHub jobs.

| Evidence | Next check |
|---|---|
| Missing scheduled start | Check Actions scheduling and enabled state. Record the missing window even when a Windows receipt exists. |
| Failed selector | Check whether the history read timed out, returned partial data or was rate limited. Keep election closed when uncertain. |
| Failed first site step | Compare job timing to the three-hour cutoff before declaring a site incident. A late runner can stop before any request. |
| Health 429 | Respect the retry interval. Record only the status and timing. Do not manually repeat the probe. |
| Auth refusal differs | Stop intake. Verify the approved auth configuration without testing a real login. |

The desktop task is supplemental. Check [the monitoring guide](operations/MONITORING.md) for its limits. Never dispatch a substitute for a missed slot. A full week means 28 consecutive verified slots.

## B3 · Training with synthetic invoices

Start in the [synthetic workspace](accounting-review.md). Keep each participant in an isolated workspace. Use the keyboard to switch reports and to clear filters. Do not show facilitator answers before observing the task.

| Task | Operator prompt | Facilitator check |
|---|---|---|
| duplicate | Open C009. Replay the late receipt. Which hold survives? | The quantity difference clears. The duplicate remains. |
| invoice | Review S1 and locate the delivery, return and prior bill. | 60 − 5 − 40 = 15 units. Check PKR 3,750 before tax. |
| split | Change R3 to a PKR 4,500 transfer using D:3500+E:1000. What remains? | Proposed remainders are 3,500 for D and 4,000 for E. Source balances stay unchanged. |
| settlement | Compare P1 to its bank deposit. | Expected 93,000 less 92,500 leaves a 500 shortfall. Check the statement. |
| journal | Compare J1 with the closing balances. Try the same account on both sides. | A single-account offset needs inspection even if the amounts balance. |

For each observed task record one anonymous session code R1–R99, a task from the table, an outcome (correct, incorrect, unresolved or unsafe), elapsed whole seconds from 1 to 3600 and a single issue (none, access, amount, missing_source, language, navigation or speed). Use [the fictional example](../scripts/pilot-feedback.example.json) to check the format. Store real feedback privately outside Git. No free text, names or invoice identifiers. Run `make review-feedback EVIDENCE=/private/session.json`. An unsafe action or access problem stops the exercise. Report unresolved tasks separately. The median includes only correct attempts. Do not use training results to claim buyer interest or productivity gains. Use the [two-batch comparison](shadow-review.md) for that separate review.

## B4 · Private preflight and rollback

Follow the [release evidence guide](synthetic-training.md) and [exact candidate check](final-review.md). Place a private copy of [restore-proof.example.json](../scripts/restore-proof.example.json) named restore-proof.json beside the existing evidence. Use a timezone-aware source timestamp for the actual restored generation. Record three independently counted positive integers in order for database rows, Auth mappings and original files at source and after restoration. Empty populations require separate operator review. Include [the independent fingerprint comparison](c1-c2-review.md) as well. Counts do not replace hashes, completeness or row checks.

- Check the dedicated export role is read-only, runtime roles lack elevated privileges and anonymous access fails. Verify private files and cross-company denial with authorized synthetic identities on isolated systems. Record both positive and negative controls. Keep the financial hold enabled.
- Require a protected empty PostgreSQL 17 target isolated from production, external traffic and notifications. Verify document hashes, audit continuity, roles, MFA and trial-seat behavior. Compare both tested schema configurations and the exact recovery image. Record only observed checks. Unknowns remain false.
- Run `make review-recovery EVIDENCE=/private/evidence`. The restored generation, newest protected copy and captured timestamp must agree. Check the retention and clock limits as well as approval, space and transfer budget. Do not put any evidence or credentials in the repository.
- Run `make review-stops` to inspect all eight simulated failures. Freeze intake on a failed checkpoint. Before a traffic change require operator review. After a change first verify that the previous application build works with the current schema. Follow [rollback instructions](operations/ROLLBACK_CHECKLIST.md). Never reset a hosted database.

A nonzero result requires investigation. Passing an offline review does not authenticate evidence, permit a transfer or authorize a release.

## Two-tab note check

If a note conflicts with a newer revision, keep the draft and reload the case. Verify the latest cutoff and hold before saving. If the same old version returns, the note must remain locked. After saving, confirm the text in revision history and reopen the case. Saving a note never clears the duplicate hold.
