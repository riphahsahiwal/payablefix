# PayableFix synthetic pilot · Facilitator guide

**Rehearsal only. Invitations are on hold.** This exercise uses five synthetic documents. It creates no account, payment or invoice in a service. Keep this answer key and the session sheet private. Use a fresh copy of the blank sheet for each practice run. Store any future participant evidence in the owner's restricted storage outside Git and cloud sync.

## Before a session

1. For an offline rehearsal, open `participant/Start.html` and each case PDF from the same folder. Nothing needs to be uploaded. Share nothing externally at this stage.
2. Before any invitation, require the owner's release approval, verified recovery, restricted permissions, current monitoring coverage, protected rollback and confirmed free capacity. Verify the actual server holds financial actions, blocks trial uploads, isolates tenants, uses the mock ERP and keeps the model provider off. Stop if these checks are absent.
3. For a future approved trial, use one to three design partners. Invite only authorized test users through the approved channel. Record consent, role, expiry, owner and deletion date in a restricted register. Use a fresh synthetic workspace with the five original samples. Never collect login codes, record the screen by default or request client documents.
4. Use a separate interview tracker for the ten planned conversations. Ask how they handled their last invoice discrepancy, how long it took, and who could authorize a pilot. Keep evidence of repeat use and willingness to pay separate from satisfaction. Practice runs do not count toward interviews or adoption.

## A 25-minute rehearsal

- **3 minutes** · Explain the exercise. “This is practice data. Show how you check each case. Say what you would do next and why. Do not take a financial action. You can stop at any time.”
- **8 minutes** · Use the local packet for a manual review. Start timing each case when the original and references are available. Stop at the first proposed disposition with supporting evidence. Use whole elapsed seconds. Leave the tool columns blank when only rehearsing offline.
- **8 minutes** · Only in an approved synthetic workspace, open Invoices and use the five sample links below. Start timing when the original can be opened. Ask the user to point to the original, compare the order, receipt and contract, and explain the discrepancy. Do not read the answers aloud or count a label alone as a correct answer. Never submit a final decision.
- **6 minutes** · Ask what they would check again, which evidence was missing and whether they would come back. After approval, the feedback form may contain synthetic observations only. Sign out. Record interruptions, corrections, material errors and follow-up privately.

Rotate which method comes first across sessions. Use A before C within each method. The same cases appear twice, and the app labels identify the findings. Treat the time comparison as exploratory. Use unseen, comparable examples before claiming a business benefit.

## Answer key

| Case | Trial link | What the clerk should establish |
|---|---|---|
| A | Correct invoice | TRIAL-INV-001 totals PKR 12,500. Ten units at 1,000 plus five at 500 fit the receipt. Record a match only. |
| B | Contract overcharge | TRIAL-INV-002 totals PKR 14,500. Ten units at 1,200 exceed the order and contract by 200 each. Ask for review of PKR 2,000. |
| C | Duplicate invoice | The copy repeats A's supplier, number and PKR 12,500 amount despite a different PDF. Hold and compare the originals. |
| D | Split quantity | TRIAL-INV-005 claims 60 twice against 100 received. Hold the 20-unit excess and verify receipt evidence. |
| E | Unknown vendor | TRIAL-INV-003 totals PKR 2,000. The supplier is absent from the register and no order is shown. Verify both before proceeding. |

## Record the result

Use only the five rows of `session.csv`. The columns are case, manual seconds, PayableFix seconds, result and correction count. Enter `correct` only when both dispositions and evidence are correct without coaching. Use `assisted` if coached, `wrong` for an error, or `stopped` for an interruption. Corrections count participant changes to an initial reading. Record zero explicitly. No free text, identifiers, company details or names belong in the file.

From the repository, use `make pilot-score SESSION="/private/session.csv"` for one approved sheet. For a complete session, compare the five manual and five PayableFix median times. The exploratory time target is a reduction of at least 60%. Incomplete or incorrect pairs suppress the claim. Preserve all sessions and count failures separately. A calculator result cannot certify launch readiness.

## Stop and cleanup

Stop immediately on a real document, visible data from another workspace, an available financial action, a failed protection check or a request to stop. Restrict access and notify the owner through the approved channel. Do not paste customer data into a ticket.

The owner checks monitoring and expiry daily. After an approved trial, reconcile invitation revocation, trial rows, private originals, accounts and shared memberships, retained audit receipts and backup expiry. Verify cleanup receipts before retrying any action. Keep shared identities intact. Use the approved retention procedure. No deletion is authorized by this packet. A controlled real-data trial needs separate approval, accountant review and signed data terms.
