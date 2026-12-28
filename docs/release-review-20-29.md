# Operator handoff for the synthetic candidate

Keep research disabled on the public site. All examples use fictional data. The operator can review evidence. No report permits a payment, posting, message or production change.

## Rehearse the workflow

1. Follow the [test workspace guide](synthetic-training.md). Open Accounting review, then Customer aging. Check that C2 has PKR 24,000 in 31–60 days. Held positive amounts appear in their age column and again under On hold. Count them once. Negative balances require separate review.
2. Open Review signals. Compare B and C with the source invoices. They have the same customer, currency, gross amount and due date. This warrants inspection. Never infer a duplicate solely from this signal. Filter to holds and confirm that ambiguous transfer R2 remains visible.
3. In the synthetic payments input replace D+E with a dash. The unique exact combination still proposes D and E. Add another eligible invoice for the same total to see the ambiguity hold. Competing transfers remain unresolved. Above ten eligible candidates that fit the amount, request references. A deposit without a matching batch can appear as a possible orphan by currency and net amount. Never apply it automatically.
4. Download both reports in PDF and Excel. Compare full results with filters cleared. Change one input and confirm stale reports disappear. Use a keyboard at 320 px and repeat on a larger screen.
5. For an Urdu scan, inspect the original image and decimal separator. Test normalized text independently of the image-only RapidOCR measurement. A correct parse of supplied characters does not establish recognition accuracy. Conflicting translated totals require manual entry.

## Reconcile a synthetic purchase

Run `make shadow-lab LIFECYCLE=/private/mock.json` with the same inventory and documents as [the offline sandbox](accounting-review.md). Use the test fixture in scripts/tests/test_lifecycle.py. Ordered rows must precede receipts in the mock reader. Every invoice line needs a unique name, exact po_detail, uom, qty and rate as strings. Use submitted documents for DEMO, supplier S1 and PKR. Set update_stock to zero.

The reconciliation counts active documents and lines. It compares cumulative claims plus prior quantities with receipts and orders. A mismatch holds every affected invoice. Returns need is_return set to 1, a return_against invoice and negative quantities at the original rate. The returns count is separate from held ordinary invoices. Never free quantity from a credit without review. Link one submitted amendment to one cancelled predecessor via amended_from. Missing history, chained amendments and unsupported stock movements stop the comparison. The original single-line replay remains available separately.

## Verify the release candidate

- Use the exact branch commit for CI and Docker. Inspect skipped checks, both PostgreSQL versions, permission denials, browser journeys, dependency audit, scan outcomes and rollback builds. Repeat on changes. Test synthetic concurrency with the 32-snapshot unit test and the existing disposable queue suite.
- With age 1.4.0 in PAYABLEFIX_AGE_DIR, run `make test-backup-encryption` and `make rotation-drill`. The drill simulates 35 days, recovers 11 retained slots, rejects a truncated archive and falls back to the prior day. Temporary keys and fixture files expire with the process and temporary directory. Database bytes are a placeholder. CI separately tests actual disposable database recovery.
- Follow [the release evidence checklist](synthetic-training.md#release-and-recovery-review). Verify 28 closed monitoring windows and current free capacity. A skipped probe or an unavailable history is insufficient. Require actual approved storage, independent key recovery, complete protected generations and an isolated restore before production. Keep the release closed if any check fails.

## Supervised onboarding

Have the operator and an independent reviewer rehearse the five steps. Record issue category, reference alias, decision, elapsed time and reviewer outcome without identifiers. Stop at wrong totals, access failures or unexpected data movement. Escalate to the designated operator. A human reviewer must adjudicate discrepancies. Obtain written scope, consent and retention terms before any real trial. No customer access or contact is part of this candidate.
