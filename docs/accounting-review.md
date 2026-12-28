# Accounting review for synthetic records

Open **Evidence review** in the [synthetic workspace](evidence-review.md) and choose **Accounting review**. The sample uses 21 December 2026. Start with Overview, then select a report and search for a reference or show held rows. Expand **Review CSV inputs** to edit any source. Changing a date or a row clears the old reports. Select **Recalculate** to check all sources together. Leaving the page discards the draft.

These calculations are independent of the live invoice workflow. They cannot issue a bill, change a balance, clear an exception, post a journal, choose an account for a user or send a reminder. Use only fictional references. Nothing here connects to a bank, processor, FX provider or hosted OCR service.

## Input contract

Use one authorized synthetic company per request. Use the supplied headers unchanged, with up to 200 data rows per source and 200,000 characters overall. Leave the header and remove the data rows for an empty source. Paste the entire replacement CSV, including its header. A dash denotes an optional unknown or absent item. Use ISO dates, quote fields containing commas and keep document-line IDs unique. Replace the related sample sources together. The server cannot prove that an uploaded export is complete or approved.

| Phase | Inputs and checks |
| --- | --- |
| 8 · Billing | Sales rows require a customer, contract, inclusive expiry date, rate, completeness (yes or no) and gross or net basis. Use D1:40+D2:20 for two delivery lines and a dash for no returns or prior bills. Give each allocation a unique line ID. A net export with separate returns stays on hold. S1 shows 60 − 5 − 40 = 15 units and PKR 3,750 before tax. |
| 9 · Receivables | Use issued gross amounts including posted adjustments. Credits and settled amounts are applied totals through the cutoff. The optional outstanding field is an independent comparison. Due dates use the company calendar. Set dispute to a reason or a dash. Positive open balances include disputes. Negative balances stay separate. Payments accept D+E for a combined reference or a dash for no references. Unreferenced proposals require one exact match. Conflicting references and competing proposals stay unresolved. Remaining amounts are hypothetical. |
| 10 · Settlement | Use one currency per processor batch. Enter gross collections and positive deductions for refunds, fees, withholding, reserve additions and tax. Link deposits by batch ID. The sample expects PKR 93,000 and reports a PKR 500 shortfall. Additional lines, missing deposits, mixed currencies, ambiguous combinations or more than ten candidates require review. FX transfers and reserve releases require separate evidence. |
| 11 · Ledger | Use a debit-positive chart, signed opening and closing balances and journal lines from the current month through the cutoff. Exactly one of debit and credit must be positive. Invalid journals contribute no movement. Blocked account residuals remain unknown. Supply approved active accounts, prior examples and new mapping requests. Word overlap ranks three distinct accounts in the same currency and cites example IDs. A tie across the cutoff or insufficient candidates produces no suggestion. |
| 12 · Language and currency | Keep raw Urdu and English fields alongside normalized decimals. Supported currencies are PKR, USD, EUR, GBP, AED, SAR, JPY, KWD and BHD. Use zero fractional digits for JPY, three for KWD and BHD, two otherwise. Rates are PKR per unit through the review date. Unknown rates remain unresolved. Totals stay separate by currency. |
| 12 · Scan review | Supply pre-extracted text, confidence from 0 to 100, document ID, positive page, left:top:right:bottom in thousandths and parser/version. Low confidence (below 90) or unreadable amounts stay on hold unless a correction and reviewer alias are provided together. Original text remains visible. The alias is a synthetic annotation, not a verified signature. This does not measure recognition accuracy on new images. |
| 13 · Reporting | Overview shows draft amounts, outstanding, overdue, unapplied and held rows by currency. Rows with no single currency remain in the journal report. Search, filter and compare reasons without editing a ledger. The preview uses the same server-side role and environment checks as the evidence queue. No new database objects or persistent caches. |

## Rehearsal

Run the unit and integration suites with the project test commands in disposable CI. The browser journey opens all ten reports at 320 CSS pixels, checks keyboard navigation and accessibility, rejects a bad header, then changes D1:60 to D1:61. The correct billing preview changes to PKR 4,000. Verify that fixtures stay synthetic, no financial buttons appear and the prior report disappears on edit. Recheck classifications, source completeness, tax rules and exchange-rate provenance with an authorized reviewer before using real data.

## Phases 14–19

See the [operator exercise and release checklist](synthetic-training.md). Exact Urdu labels and localized digits are parsed on a low-confidence copy. Retain original evidence. Bank subset suggestions stop at ambiguity and bound the search to ten candidates. PDF and Excel contain the complete selected table.

Run `make shadow-lab FRAPPE=/private/synthetic.json` for offline ERPNext replay. The packet pairs documents with an independently checked inventory of doctype, name and modified values. See scripts/tests/test_erpnext_review.py for the exact single-line fixture and custom fields. The mock models [Frappe list requests](https://docs.frappe.io/framework/user/en/guides/integration/rest_api/listing_documents). Hold drafts, cancellations and amendments for a fresh review. No live credentials or synchronization.

## Partial transfers and review controls

In the payments reference column, use an explicit split such as `D:3500+E:1000` for a transfer of PKR 4,500. Each positive portion must fit the open invoice, customer, currency and currency precision. The sum must equal the transfer. Do not mix portions and bare IDs. A missing portion, repeated ID, held invoice or competing proposal holds the transfer. A proposal never updates the source balances. The fixed bare-ID workflow remains available.

The review holds a sale if the amount rounds to zero at currency precision. Check the original journals for single-account offsets. A bank deposit matching two unlinked batches stays ambiguous. Amount searches accept Urdu, Arabic and Latin digits. Clearing filters returns keyboard focus to search. A search does not limit downloads.

The disconnected ERP reader compares the revision inventory again after reading the final document. Restart from an independently verified packet if the inventory moves. When a purchase order line supplies item_code, every receipt and invoice using it must supply the same code. Synthetic packets without any item codes still use exact order-line references. No external ERP site is contacted.

The single-line ERPNext replay checks the original item codes, parent references and named receipt balances before conversion. It stops on conflicting links, overclaimed receipt lines and supplier bill numbers that differ only by case or separators. Inspect the synthetic packet with the lifecycle review before retrying. An order with enough total deliveries can still overclaim one specific receipt.

## Reconciliation

Choose Reconciliation to compare incoming cash and proposed amounts with the original balances by currency. Check [the review instructions](c1-c2-review.md) before investigating a difference or a hold.
