# Check readiness for a first client

Use this owner checklist after the [synthetic pilot review](PILOT_REVIEW.md).
It links the existing discovery, protection and evaluation records. **Keep live
invoices, financial actions and outreach on hold.** The tool has no release,
contact, upload or account controls.

## 1. Separate interviews from practice

Use the [interview guide](CUSTOMER_INTERVIEW_GUIDE.md) and
[scorecard](VALIDATION_SCORECARD.md) after separate outreach approval. Count
one completed interview per distinct prospect. Exclude rehearsals, repeat
interviews and internal testers. Keep the private notes separate.

Make a private copy of [the blank checklist](../../scripts/client-review.example.json)
outside Git and cloud sync. Record counts and booleans only. Leave unverified
checks false. Zero means no documented observations so far.

| Field | What to count |
| --- | --- |
| completed, roles | Distinct completed prospects and represented role groups among clerk, manager or controller, and budget owner |
| costly_incidents, recurring | Prospects reporting a specific incident with time or money lost, and those reporting weekly or monthly problems |
| demo_or_pilot_requests, buyer_identified | Prospects requesting a demo or pilot discussion, and those identifying who approves spending |
| erp_required, auto_approval_required | Prospects requiring each capability before a trial |

These groups may overlap. The proposed scorecard needs five interviews covering
two roles, three costly incidents, three recurring problems, two requests and
one identified buyer. A majority requiring either integration or automatic
approval triggers a review of fit. These signals support a discussion only.
Keep any research price separate from an agreed quote.

## 2. Review evidence for one organization

Keep a separate checklist per prospective client. Keep actual signatures,
terms, contact information, invoices and evidence references out of the file.
Reopen affected checks whenever terms, deployment, people or access change.

| Area | Evidence to inspect before marking true |
| --- | --- |
| Operations | [Release evidence](../operations/PILOT_HANDOFF.md) for the exact build, hosted session expiry, protected isolated recovery, trial feedback and revocation, server rejection of financial actions and fresh free-capacity checks |
| Commercial | [Pilot criteria](PAID_PILOT_CRITERIA.md), identified buyer and budget, agreed scope, duration, fees, exit, currency and credit handling, integration limits, accountant review, [qualified terms review](../commercial/FR10_PILOT_TERMS_REVIEW_PACKAGE.md) and signed terms |
| Protection | [Security checklist](../compliance/CUSTOMER_ONBOARDING_SECURITY_CHECKLIST.md), signed processing terms, written consent, permitted fields, providers and locations, expiry including backups, withdrawal and incident procedures, fresh isolated tenant, individual accounts, MFA, private files and external models off |
| Validation | [FR-27](../commercial/FR27_REAL_DATA_ONBOARDING_LADDER.md) decision, named approver, label procedure, exclusions, stop rules, closeout and explicit owner review of the protocol |
| Outcomes | Actual authorization, independent labels, reviewed metrics, incident resolution, withdrawals, access removal, verified retention or deletion, and customer decision. Leave these open before the trial. |

FR-27 requires a separate founder decision on the hosted financial hold.
This checklist cannot change that policy or lift the hold. Resolve any
conflict with a proposed review-only trial before handling customer data.
Keep the demo tenant separate. A backup route for the demo does not establish
permission to copy a customer's data.

Run from the repository with Python 3.12 and make.

~~~sh
make client-review EVIDENCE="/private/client-review.json" INPUTS="/private/launch"
~~~

The optional INPUTS directory holds the five files from the
[launch review](../operations/PILOT_HANDOFF.md). The checker recomputes
monitoring freshness, recovery, budget, capacity and ledger status. Omitting
that directory leaves launch evidence missing. The checker never reads the
live database or verifies a signature.

- **preparation** excludes future trial outcomes. **status** also requires
  evidence of the completed trial.
- **hold** lists missing evidence. **owner_review_only** means the submitted
  records warrant a human review. Neither result gives permission.
- Exit 1 means a hold, exit 2 means invalid inputs, and exit 0 means the
  supplied checks have no remaining gaps. Make can wrap nonzero exit codes.
  Both authorization flags always remain false.

## 3. Rehearse the stop rules

Use invented counts only. Never place a client invoice or label in this tool.
Run the five scenarios, then score a copy of the supplied synthetic example.

~~~sh
make client-rehearsal
make client-score SAMPLE="scripts/client-sample.synthetic.json"
~~~

Follow the [validation protocol](../evaluation/REAL_DATA_VALIDATION_PROTOCOL.md).
Count each retained invoice once. Classify it as overbilled first, otherwise
wrong for another reason, otherwise clean. Split each group by whether the
system raised any exception or cleared it. Exclude sensitive and withdrawn
items from every metric. Track those counts separately. Replace an exclusion
with the next eligible arrival. Record original label disagreements even
when the approver resolves them.

The input reason pairs are **[true cases, exact detections]**. A case may
have several true reasons. The output uses **[hits, denominator]** for all
ratios. Missing denominators produce null. A flag for a different reason
counts toward overbilling detection but misses the exact reason.

| Synthetic result | Interpretation |
| --- | --- |
| stop | Any wrong invoice cleared. Stop immediately, even at 19 of 20 overbillings caught. Preserve the incident for review. |
| inconclusive | The sample lacks 20 retained cases, a positive overbilling example or final labels, or includes a manual scan outside the exercise. No expansion. |
| review_only | The complete sample has no wrong clearances. Review the workload on clean invoices and missed reasons separately. |

The recall test compares exact counts against 95 percent. Zero wrong
clearances remains a separate, stricter requirement. Never tune on the
evaluation set. An invalid sample also blocks any claim. Keep the report
labelled synthetic. Rehearsal success means the tool recognized expected
failures, including the deliberate unsafe case.

## 4. Close the review

Keep a private record of the customer's decision, the person responsible
and the evidence date. Resolve access, shared accounts, files, backups and
audit obligations separately under the agreed terms. Use the
[deletion procedure proposal](../compliance/DATA_DELETION_PROCEDURE_PROPOSAL.md)
for review. Do not infer deletion from a disabled login. Do not publish
a case study without separate permission.
