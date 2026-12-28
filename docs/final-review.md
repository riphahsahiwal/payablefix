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
