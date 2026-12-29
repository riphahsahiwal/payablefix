# F1–F10 review

Use the [synthetic workspace](evidence-review.md) with financial actions disabled. Review the candidate separately from the deployed service. No step here contacts a client or authorizes a release.

## F1 · Read the monitoring forecast

Run `make monitor-evidence` for GitHub evidence. The command can exit with a warning and still produce a report. It makes no site request. Save the JSON privately and run `make review-monitor EVIDENCE=/private/monitor.json`. Check these fields together.

- `verified` and `projection_if_all_pass` describe the 28 closed windows only.
- `open_window` describes the current scheduled run. A missing run here may still start. A green open run earns no credit yet.
- `outlook_utc` includes a known failure, retry or late outcome in the current window. After one of those outcomes the next possible clean week starts at the next six-hour boundary. A failed open probe blocks review even with 28 earlier passes.

Use the first elected run and check the actual step. A selector timeout or late site step cannot establish an API outage. For HTTP 429 record the published rate-limit indicators and wait for the next scheduled window. Keep the desktop fallback separate. Never rerun a probe to fill a gap.

## F2–F5 · Reproduce the technical checks

Run `make test-shadow` with synthetic fixtures. The offline crop reader accepts one solid rectangular rule up to three pixels thick around the page with a clear inner margin. Inspect totals, signs and duplicate labels on both orientations. Pixel references still identify the original image. Corrections require parser version 4 and the original fingerprint. Keep all amounts subject to manual review. This exercise does not measure arbitrary supplier scans.

The manually dispatched review CI runs `make trial-performance` on disposable databases. Compare first and repeat retrieval of the same 15 synthetic PDFs across three authenticated sessions. Check byte equality, cross-company denials, timing and Linux process peak RSS. These are in-process requests on a shared runner. The first read is not a cold host start. The separate browser test measures rendering a 200-line sheet, filtering and page turns.

Use `make shadow-lab FIXTURES=/private/synthetic-fixtures` against the pinned seven-file comparison. Invalid quantities, rates or identifiers stop ranking. Inspect unique suggestions separately from ties. The ERPNext reader rejects unsupported inventory keys before the first simulated request and duplicate child identities within each document type. An invoice line may survive one direct amendment of its cancelled source. The reviewer still sees the hold. The disconnected simulator cannot verify a real site's privileges or field mappings.

## F6–F7 · Review bank and journal holds

Open **Accounting review** and choose **Reconciliation**. Work in one currency at a time. Subtract refunds, fees, withheld amounts, reserves and tax from collections. Subtract deposits to get the bank difference. For the sample, PKR 93,000 expected less PKR 92,500 deposited leaves PKR 500 to investigate.

1. Inspect **Settlements** for missing and unassigned deposits even if the difference is zero.
2. Check **Journals** and **Account balances** separately. Journal holds count affected journals per currency. Ledger holds count affected accounts. One journal can affect several accounts.
3. Filter out a held row using **Find a row**. Check that the status announces the hidden count. Press **Show all holds**. The filters reset, keyboard focus returns to **Holds only** and the first page shows held rows. Verify that the exports still include the full report.

## F8–F9 · Rehearse recovery and rollback

Follow the [release checklist](operator-review.md). Compare the candidate, workflow runs and rollback tree against Git and the previous compatible build. `make review-stops` rehearses the eight checkpoints without taking action. Check the same candidate on both disposable schema histories. A rehearsal cannot establish live rollback.

The full `make review-recovery EVIDENCE=/private/review` check now reads **register.json** alongside backup.json, restore-proof.json and the existing [evidence files](c1-c2-review.md). The earlier `make rc-review` check alone cannot validate the register. Keep completed registers private, encrypted, outside Git and cloud sync. Never include a key, account name, storage path, document or credential.

- Use version 1 with a copies array. For each protected and verified backup point use its source utc and the original receipt object with version 1, archive, content and size. Include the independently measured source_sha256, returned_sha256 and returned_bytes on that row.
- At the top level include recovered_archive_sha256 and recovered_sha256 from the isolated drill. Compare the exact returned archive against the encrypted and retrieved hashes in restore-proof.json. Compare the recovered set fingerprint against the selected source receipt. All fingerprints use lowercase SHA-256. Use positive integer byte sizes.
- Retain separate points for seven days and four earlier weeks. A copied receipt, mismatched size or unverified restore blocks review. A pass checks consistency only. The operator must verify the destination, isolation, source coverage, rights and actual recovery independently.

## F10 · Facilitate a synthetic training session

Use [the training guide](synthetic-training.md) with one private workspace per participant after approval. Keep remittances, postings, reminders and external messages disabled. Do not enter client information. Practice privately using `make review-feedback EVIDENCE=scripts/feedback-practice.json`.

| Task | Ask the reviewer to demonstrate |
| --- | --- |
| Duplicate | Resolve the receipt shortfall and identify the surviving duplicate hold. |
| Invoice | Trace a disputed amount back to the original and explain a correction. |
| Split | Compare the proposed split with unapplied cash without applying funds. |
| Settlement | Find the PKR 500 difference and inspect the supporting deposits. |
| Journal | Explain why balanced totals can still require a hold. |

A completed session has one attempt for each task. Review `missing_by_task` for omissions and `repeat_tasks` for attempts that were incorrect, unresolved or unsafe. Medians include correct attempts only. Pause immediately for an unsafe action or access issue. The practice file contains one fictional complete session and one partial session. Keep it separate from actual interviews and pilot evidence. No report grants launch permission.
