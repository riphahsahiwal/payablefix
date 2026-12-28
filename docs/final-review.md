# Review checklist for phases 30–37

Use the [synthetic workspace](release-review-20-29.md). Keep financial actions disabled. The checks do not enable product features in production.

## Scan review

Run `make field-review` to reproduce a calibrated alternative to the full-page RapidOCR test. It reads a selected rectangle from a synthetic Urdu total, then evaluates 120 generated Persian-digit amounts in one typeface at three scales. Report exact, abstained and wrong separately. The test gate requires at least 108 exact and zero wrong suggestions.

Use `make field-review CROP=synthetic.png` for a locally selected grayscale or RGB amount region. Select the complete unsigned two-decimal amount, including separators. Reject clipped edges, missing signs, extra labels, other typefaces and handwriting before using this exercise. The local reader detects irregular or joined strokes and abstains when uncertain. It cannot identify handwriting reliably or supply authoritative invoice data. Confirm every candidate against the original. Keep customer files out of this tool.

The text parser also handles an isolated Urdu total label followed immediately by a value, a single table divider and reversed colon order. Review translated fields even when they look exact.

## Purchase, cash and credit review

Run the offline purchase rehearsal with pr_detail on a purchase invoice line. Supply purchase_receipt and purchase_order only when the parent names agree with the exported child rows. Reuse of a receipt above its quantity holds every claimant. Aggregate over-receipt also requires review.

In Accounting review, open Credit exposure. Compare each currency against positive open invoices. Unknown due dates contribute to open balances. Only dated overdue balances contribute to overdue percentages. The largest share is the biggest single customer balance divided by the currency total. A hold or missing date flags the currency for inspection. The signals report also compares complete journal lines independent of order. Equal patterns can be legitimate.

Payment allocation reuses calculations only within a single request for identical customer, currency and amount. Verify that 200 competing transfers still produce no applied cash. Compare exports with filters cleared and check denial for a different company.

## Operations

For the full weekly GitHub history the second request can wait up to 50 seconds after a failed 25-second attempt. The election timeout, probe budget and rate-limit handling stay unchanged. Updating a review branch cannot change the installed desktop copy. Verify actual site, API and access-check steps and preserve missing windows.

Run `make rc-review EVIDENCE=/private/evidence` on [verified inputs](synthetic-training.md#release-and-recovery-review). The read-only planner lists checkpoints only after all prerequisites pass. Simulate a checkpoint failure with `python scripts/rc_review.py /private/evidence --simulate-stop browser_smoke`. Expect a nonzero exit and frozen intake. Require the operator to confirm schema compatibility and the previous build before any traffic change. Exercise every stop with `make test-shadow`. No action invokes provider tools, changes a database or grants release permission.

Review both GitHub runs at the exact commit. Keep release on hold pending live recovery, monitoring continuity, real ERP and scan validation and customer consent.

## Stage A engineering freeze

Run `make field-review PAGE=synthetic.png` on an opaque grayscale or RGB synthetic PNG up to 2 MB and 2400 by 3200 pixels. The offline reader searches for one calibrated printed Urdu total label in an upright or upside-down page and checks the adjacent numeric region. Only the calibrated layout is supported. Conflicting rows, irregular ink or an absent label require inspection. Verify signs and decimal marks against the original. A manual review flag is mandatory even with an exact read. Full-page RapidOCR remains a separate measurement.

In the purchase rehearsal, check that a receipt-specific return names a receipt used by its source bill. Bill references that differ only in case or separators can hold both records. Preserve originals when investigating. In Review signals check repeated transfer instructions and possible reversed journals. Legitimate repeats and adjustments are possible. These signals do not post, settle or cancel anything. Clear filters resets search, currency and holds without changing the selected report.

For `make rc-review`, include runs.json with the private evidence. Supply a JSON array of two objects with id (positive run ID), head (full candidate SHA), workflow (ci.yml or docker-smoke.yml) and jobs. Each job has name, head and result. Copy names exactly, use the full SHA on each job and require success for all 17 CI and four Docker jobs. The checker rejects duplicate, missing, skipped, unrelated or mismatched entries. Compare receipts with GitHub directly. The offline check does not authenticate files, authorize a release or verify the customer environment.

Keep live recovery, independent key custody, hosted permissions, migration, deployment and customer access on hold until their respective gates pass.
