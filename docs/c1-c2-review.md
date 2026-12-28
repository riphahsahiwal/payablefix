# C1 and C2 review guide

Use synthetic data only. Financial actions remain disabled. No step in this guide contacts a customer, changes a database or authorizes deployment.

## Check the accounting preview

Open the [synthetic workspace](evidence-review.md), choose Accounting review and open Reconciliation. Each currency has its own row. Check two independent comparisons.

- Subtract credits and settlements from gross invoices. Compare the result with positive outstanding balances less excess credits. Excess credits stay visible even when another customer has an outstanding balance.
- Subtract the proposed and unapplied amounts from incoming transfers. A held transfer contributes its entire amount to unapplied cash. A proposal leaves the original balance unchanged.

Investigate both differences and held records. The example has zero differences with outstanding holds. A zero difference cannot establish that every transaction was supplied. Inspect the underlying invoice, cash and aging reports. PDF and Excel include all currencies even when the screen is filtered. Changing reports or editing an input cancels pending downloads. An empty report offers no download.

For a synthetic ERPNext packet, use [the offline import](accounting-review.md). When supplied, each child record's parent, document type and field must identify the enclosing document and its items. A credit with no receipt reference can reverse only unlinked quantities for its source invoice, order line and rate. Keep credits with a named receipt on that receipt. Correct invalid evidence at source. Duplicate JSON keys and nonfinite constants invalidate the packet.

## Verify a synthetic scan

Run `make field-review PAGE=sample.png` on one generated grayscale or RGB PNG. The reader expects one calibrated label and an unsigned amount with two decimal places. Maximum dimensions are 2,400 by 3,200 pixels and maximum size is 2,000,000 bytes. A single detected region includes a SHA-256 fingerprint of the exact PNG, page 1, parser version, pixel bounds and a counterclockwise rotation. Crop the unrotated original first. Left and top are inclusive. Right and bottom are exclusive.

Compare the region with the original. A missing or competing region stays on hold. When a unique region exists, create a private correction JSON object using the returned `source_sha256`, `pixels` and `parser`. Add a `reviewer` alias R1 through R99, an `amount` string such as `3210.50` and one `reason`. Use `confirmed` for agreement, `transcription` to correct a reading or `unreadable` for a manually checked value when recognition failed. Keep the reviewer record separate from the original.

Run `make field-review PAGE=sample.png CORRECTION=correction.json`. Keep both original and reviewed reports privately. The correction changes the snapshot fingerprint and preserves the original candidate. Manual review remains required. This tool never writes into invoice records. In the accounting CSV a repeated source, page and box holds all affected rows even if the text agrees.

## Compare recovery evidence privately

These checks use existing, independent inventories. They cannot perform or prove a restore on their own. Obtain written approval and protected space first. Follow [the recovery checklist](operator-review.md) before considering a live procedure.

For a synthetic rehearsal prepare two small JSON objects outside Git. Each must contain only the following fields.

| Field | Contents |
|---|---|
| role | `source` or `restore` |
| source_utc | The same timezone-aware capture timestamp in both files |
| archive_sha256 | SHA-256 of the encrypted archive at capture or after retrieval respectively |
| database | One digest for each expected logical row |
| auth | One digest for each identity mapping |
| files | One digest for each original file and its storage key |

Use the same canonical representation and stable scoped key on each side. Compute each lowercase SHA-256 independently over the scoped key and content using an agreed unambiguous encoding. Never compare physical database dumps as a substitute for row comparison. Exclude passwords, tokens, personal details and raw records. Treat the lists as private. Each list must be nonempty with no duplicate entries. An empty population or an input larger than 1 MiB requires operator review.

Run `make review-inventories SOURCE=source.json RESTORED=restored.json` in a private terminal. Only a match produces a draft restore proof. Confirm the source inventory was complete and collected independently. Use the draft for `restore-proof.json` alongside the existing [release evidence](final-review.md). Leave the PostgreSQL version and every control unset until actually verified. Run `make review-recovery EVIDENCE=/private/evidence`. Missing fingerprints, a newer unverified copy or a gap longer than 24 hours between protected verified copies in the seven daily dates blocks the review. Keep seven daily and four separate weekly copies. Never delete an older copy to silence a warning.

## Diagnose monitoring gaps

Run `make review-monitor EVIDENCE=monitor.json` on a saved report. Optionally append `STEPS=failure-stages.json` to classify the failing steps. Use a JSON array of records with the exact failed window's `start`, positive scheduled run `id`, whole `minutes` from window opening to run creation and `failed` array of GitHub step names. Check the first attempt. A site step created three hours or more after opening is late for the desktop handoff. Inspect the run before attributing an outage. Unknown evidence stays unclassified. Neither local fallback nor later retries repair a missed scheduled window.

Run `make test-shadow test-readiness test-backup-set` for offline regression checks in the configured test environment. Run the full API and browser suites only in authorized disposable CI.
