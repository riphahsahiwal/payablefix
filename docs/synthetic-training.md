# PayableFix operator rehearsal

Use the synthetic research build in disposable CI. Keep the public demo separate. Never import customer files into research.

## Practice one review

1. As a test administrator, open Research and choose Accounting review. Read the cutoff and currency before comparing amounts. Open Billing and identify the PKR 3,750 draft. Change D1:60 to D1:61, rerun and check for PKR 4,000. If the old report stays visible after editing, stop and report stale data.
2. Reset to the sample. In Cash allocation, explain why an ambiguous match stays open. In Settlements, compare the bank and ledger identifiers against the original rows. A unique combination is a suggestion. Never release money or post entries from this screen.
3. In Scan review, locate “Inspect original”. Compare the source page and digits, including decimal separators. Record a correction only with a reviewer alias in the fixture. Urdu labels are normalized after recognition. Missing glyphs or unclear amounts require manual review.
4. Compare account balances and journals. A balanced entry still needs the correct account, source and independent reviewer. In Language and FX, find ۱۲٬۳۴۵٫۶۷ and check the value 12,345.67 before conversion. Keep currencies separate when rates are absent.
5. Download PDF and Excel. Compare the title, date, first and last source rows and holds with the full selected report. Filters affect the screen only. Reject missing rows, changed identifiers or spreadsheet formulas.

Score one point per step with an independent observer. Record only a test alias, date, step, pass or hold, elapsed time and issue category. Require five passes and zero unsafe decisions before supervised practice. Repeat failed steps after correction. A software test cannot certify a trainee.

## Customer handoff stays closed

- Before access, obtain signed scope, processing consent, retention and deletion rules, storage approval, professional review and an incident contact. Document data location, revocation, export and deletion owners. No invitations in this rehearsal.
- Proposed scope is one company for four weeks, one approver and up to two clerks using PKR text PDFs and a mock ERP. Process credit notes separately. Verify workspace isolation and denial of self-approval with synthetic accounts first. Keep financial actions disabled.
- Stop on cross-workspace visibility, a wrong amount, missing audit event or unexpected external request. Suspend intake, preserve only sanitized evidence, assign an incident owner and retest before resuming. At exit revoke access and verify retention or deletion against the signed terms.

## Release and recovery review

Keep evidence outside Git. Add candidate.json beside the inputs for make launch-review. Run `make rc-review EVIDENCE=/private/evidence` from a clean checkout. Supply exactly these fields.

| Fields | Evidence |
| --- | --- |
| candidate, ci, docker | Same full commit SHA from the checkout and two successful GitHub runs |
| tree, rollback_tree | Full Git tree IDs of the candidate and a distinct locally available, tested rollback build |
| checks, schema | Successful job counts [17, 4] and "verified" after schema compatibility checks |
| captured | Zoned ISO timestamp of the newest protected, verified backup, at most 24 hours old |
| destination_approved, isolated_restore, no_cost, financial_hold | Boolean attestations backed by independent records |

Verify the original records separately. The checker cannot authenticate attestations or restore data. Require 28 consecutive successful windows, seven daily and four weekly protected copies. Compare database counts, Auth mappings and private file fingerprints after isolated PostgreSQL 17 recovery with independent key custody. Record restore time against the 48-hour target. Missing evidence blocks release.

If a later authorized release fails, stop writes, preserve audit evidence and verify the prior build against the actual schema before reverting application traffic. If incompatible, keep intake closed and escalate to the database operator for a separately approved restore. Never reverse an applied migration automatically. Recheck isolation, audit continuity and financial holds before reopening. This command never grants release approval.
