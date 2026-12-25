# Private pilot review

After the synthetic review, use the [first-client checklist](CLIENT_REVIEW.md)
to separate observed demand, signed terms and later trial outcomes.

Keep this file, the timing sheets and the facilitator answers out of the participant folder.
The exercise uses five practice invoices and makes no financial decision. No invitations
or provider actions are part of this packet. Record only observed outcomes after approval.
Use a new restricted local folder for each session, outside Git and cloud sync.

## Two minute walkthrough

| Time | Show | Explain |
| --- | --- | --- |
| 0–25 seconds | Case A and its original | Compare the supplier, invoice number and order. Point to the source amount. |
| 25–55 seconds | Case B and the contract | Compare 1,200 with 1,000 for ten units. Ask who should review the PKR 2,000 difference. |
| 55–80 seconds | Cases A and C | Check the business reference even though the PDF bytes differ. |
| 80–105 seconds | Case D and the receipt | Combine the two quantities of 60 before comparing them with 100 received. |
| 105–120 seconds | Case E and sign out | An unknown vendor needs human review. Leave payment, approval and posting on hold. |

Show this explanation only after the timed exercise. For an offline walkthrough use
the practice PDFs and the reference sheet. Do not record an assisted time offline.

## Collect comparable results

Use the facilitator timing rules. Keep one anonymous CSV per real session in a dedicated
folder. Include incomplete attempts. Never put names, email addresses or invoice text in
file names or fields. A correction count of zero means you observed no correction.
Leave unobserved values blank. Do not duplicate sheets or include practice runs.

Run `make pilot-summary SESSIONS="/private/sheets"` from the project. It counts outcomes
and recorded corrections by case. A single wrong, assisted, stopped or incomplete
pair suppresses the group time claim. For a complete set, the summary says how many
sessions reduced median time by at least 60%. The group flag requires every session
to reach that threshold. Report individual results and the denominator alongside it.
This conservative summary does not certify adoption or readiness.

## Case study draft

| Question | Evidence to enter after the session |
| --- | --- |
| What was the previous workflow? | Anonymous role, comparison method and task boundaries |
| Did the participant finish? | All attempts, correct pairs, stops and material corrections |
| How long did it take? | Median manual and assisted seconds per complete session |
| Which evidence was hard to find? | Case letter, observed difficulty and proposed fix |
| Did anyone come back? | Separately observed repeat use and explicit interest in a paid pilot |
| What should change? | Owner decision, unresolved risks and review date |

## Trial cleanup

Keep a separate copy of closeout.json for each authorized trial. Each field starts
false. Set it true only after checking the corresponding evidence. Never put identifiers
or evidence itself in the file. Run `make pilot-closeout CLOSEOUT="/private/closeout.json"`.
The checker lists unresolved items. It never removes anything. A completed checklist
reports what the operator attested. It cannot prove deletion.

Before cleanup, confirm retention terms, inventory, expiry and authority. Then verify
revocation, denied access and the database receipt against the inventory. Reconcile
private objects, external accounts and retained backups separately. Preserve shared
accounts and files. If a response is lost, check the receipt before retrying.
Record the outcome in the restricted operator record.

## Commercial discussion draft

Discuss an invite-only, synthetic, time-limited evaluation with a named sponsor.
Record the intended seats, duration, support contact, decision date, success criteria,
proposed scope and any pricing discussion separately. No price or engagement is agreed
by this packet. Obtain permission before recording or publishing results.

Before a real-data trial, require a separate decision on tenant isolation, allowed data,
access, retention, export, incident response, deletion and backup expiry. Obtain
accountant review of tolerances and tax rules, qualified review of proposed terms,
a signed agreement and explicit owner approval. Do not send real invoices to a free model.
