# Evidence review for synthetic invoices

The review branch implements T01–08 in a separate test workspace. An administrator can publish synthetic records. Clerks and approvers can inspect evidence, preview exports and add notes. A note cannot clear a hold. The calculator cannot approve a payment, change an invoice or post to an ERP.

## What the comparison measures

The original application snapshot is `1ae7a6065f792d03e47d80ece5853096dc4e4ab5`. The reconciled tree at `3ab328d86d4c31e959a5f9682c53bcff66e49ed7` has the same contents. The unchanged matcher blob is `4720c40c048b6ff222e65a7c5d732533b2f4eaa0`.

Use the locked Python environment, stub authentication, mock ERP, rules only and disposable PostgreSQL 16 and 17. Default matching settings are 0% price tolerance, 2% quantity tolerance, 0.01 amount tolerance and 0.70 confidence. SHA-256 over the sorted compact JSON representation of the default matching settings is `25fbc6356f066eb4232b1ae07cd47bda1d2ec2d489288a489f6659ee598dab4e`.

The comparator submits synthetic evidence as a clerk through the real invoice API. It replaces extraction with fixed fields to isolate matching. The application uses its seeded vendor and PO identifiers. An administrator publishes the equivalent CSV rows with the source IDs. A clerk reads the result. Each test compares the baseline before and after the review action and verifies the original match is unchanged.

| Cases | Expected application findings | Review outcome |
| --- | --- | --- |
| C001, C011, C021, C031, C041, C051, C061, C071, C081, C091 | None | No line flags, zero price and quantity differences |
| C002, C022, C042 | QTY_EXCEEDS_GRN | 20 unsupported units, PKR 20,000, 20,600 and 21,200 respectively |
| C013, C033 | DUPLICATE_INVOICE | Duplicate hold, zero line differences |

The original contract price equals the invoice rate and the fixture uses matching tax and totals. The baseline checks those conditions. The new calculator covers receipt quantities, agreed rates, duplicate references and outstanding credit indicators. It reports gaps as separate values. It never labels an invoice payable. No OCR quality, customer accuracy or production safety claim follows from this test.

## Import an export

The feature is off by default. The CI browser job sets `RESEARCH_ENABLED=true` and `NEXT_PUBLIC_RESEARCH_ENABLED=true` for a disposable local service. The API requires dev or test mode, stub auth, mock ERP, a loopback `ap_invoice_test` connection and a non-trial synthetic membership. Do not install the fixture on a hosted database.

Choose **Evidence review** and then **Import CSV**. Select one PKR company and supply UTF-8 CSV files with these column names. A header with no data rows is valid for an empty receipt or history file. Each file can contain up to 1,000 data rows and 200 KB. Each batch supports up to 100 cases.

| File | Header | Example row |
| --- | --- | --- |
| Orders | `line,vendor,unit,currency,qty,rate,used` | `LOT9-1,S9,EA,PKR,100,1000,0` |
| Invoices | `case,document,vendor,number,line,unit,currency,qty,rate,credit` | `C009,BILL9,S9,009,LOT9-1,EA,PKR,100,1000,` |
| Receipts | `event,line,unit,qty` | `IN9,LOT9-1,EA,80` |
| Prior bills | `document,vendor,number` | `OLDER9,S9,009` |
| Optional allocations | `allocation,event,qty` | Omit for this example |

Use the same order prefix before the last hyphen for multiple lines in a case. Each line belongs to one case. Use signed receipt events for returns. Either record earlier use in `used` or link positive allocations to accepted receipt events for that line. Duplicate checks cover other documents in this export and the supplied prior bills. Include relevant prior bills from previous batches. Only linked history is retained in the case snapshot.

Enter the export cutoff in UTC and confirm completeness only when every receipt through that time is present. **Check export** shows the field mapping and counts. Correct invalid IDs, values or links before continuing. **Publish batch** commits the complete batch together. Reordering equivalent rows does not create a new case. Conflicting IDs cause rejection. The original sources stay immutable.

Use a later source cutoff to record new receipts. To cancel a positive receipt in full, supply `event,line,unit,qty,cancels` and a new event such as `VOID9,LOT9-1,EA,-80,IN9`. The targeted ID, line, unit and absolute quantity must match. A second independent reversal is invalid. Cancelling an allocated event requires review. ERP synchronization and remote cancellations are outside this CSV workflow.

The supported amount uses net receipts less prior use, capped at the billed quantity. The quantity gap is the unsupported quantity times the billed rate. The signed price difference applies only to supported units. Lines round half up to the nearest paisa before summing. An incomplete export, incompatible unit or inconsistent receipt balance makes the affected totals unknown.

## Walk through C009

1. In a fresh CI workspace, use **Load synthetic example**, **Check export** and **Publish batch**. Check the duplicate reference and 20 unsupported units at PKR 1,000 each.
2. Follow **View source rows** and inspect the receipt. In a second tab, open **Review C009** and type a note without saving it.
3. In the first tab, choose **Load receipt example**, **Check receipt** and **Apply receipt**. The quantity gap becomes zero. The separate duplicate hold remains. Replaying the receipt adds no quantity or revision.
4. Save the older draft in the second tab. The app must reject the stale version. Reload the case, check the new evidence and save the retained draft.
5. Compare the original version with the latest one. Check the rule, receipt snapshot, time, note and removed quantity hold. Historical versions allow no edits.

## Verification

`make test-research` runs the offline tests. It regenerates the full 100-case matrix and checks the canonical input and expected-output fingerprints against the supplied fixtures. It checks flags, both amounts and the absence of payment authority for every case. The manual CI workflow exercises the 15-case comparison through the real API, PostgreSQL transactions, forced row-level security, role boundaries, replay, simultaneous edits, rollback compatibility, a 320 px keyboard journey and an automated accessibility scan. See [API](../API.md) and [database fixture](../DATABASE.md).

Ranking evaluation, ERPNext integration, human trials and production activation require separate work. Keep invoice data synthetic throughout this review.
