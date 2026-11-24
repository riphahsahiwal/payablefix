# PayableFix — Executive Summary (Final 27% program)

**Date:** 2026-11-22. Full evidence in
`MASTER_27_PERCENT_EXECUTION_REPORT.md` (33 sections) and
`COMPLETION_SCORECARD.md` (same weights and method as the 2026-11-18
scorecard).

## The numbers, exactly

- **% at start: 73%.**
- **% now: 76%.** (75% at the end of the 27% program; +1 after the
  OPEN-1 resolution below.)
- **% remaining: 24%.**
- **The remainder splits into: implementable engineering 13 points /
  founder authorization 7 points / real customer evidence 4 points.**
  (GAP-count basis: of the 51 actionable gaps, engineering is 28,
  founder authorization 15, customer evidence 8. Class F — 11 gaps —
  is deferred by design and is not part of the 24%. OPEN-1, a founder
  gap, is now closed.)

The supporting figures moved with it: core software 81% → **83%**;
real-customer readiness 62% → **65%** (software completeness only —
see the caveat below); path to the first paying customer 55% →
**58%**.

**Caveat that matters more than any of these numbers:** real-customer
readiness for real financial data is effectively **0** until the
hosted backup gate is met (no hosted backup exists). The 65% measures
how much of the software exists, never whether it may touch real
invoices.

## What happened

The founder ordered the final 27% closed in one program, on 2026-11-22,
locally, on isolated branches, with nothing merged, deployed, or
charged without his separate approval. That is what happened. Five
workstreams ran (P0 security, P1 reliability/ERP/recovery/CI, P2
OCR/frontend/demo/policy, P3 commercial/ops/compliance, DOCS
metrics/perf/sweep), a 78-gap matrix classified the whole remainder
(A15/B11/C17/D16/E8/F11), and two release candidates were built and
fully verified locally — one for code, one for docs.

## The three things that matter most

1. **The code is finished and the last decision is made.** Four security
   defects were found and fixed with test proof (a rejected invoice
   could be resurrected to approved; a posting could go through over a
   rejection; tokens without expiry were accepted; correcting an
   approved invoice crashed). Failed postings are now recorded,
   audited, and retryable. The one open rule — whether an approved
   invoice may be corrected — was decided by the founder on
   2026-11-22: **approved means locked (Option A)**. The corrected
   code (`rc/27pct-code-candidate-a` @ `8dcb9a9`) passes the full
   test suite green (346/3/0 API, 137/137 web, 46/46 E2E) and needs
   only the founder's approval naming `8dcb9a9` to merge and deploy.
2. **The documentation release is ready now.** A documentation-only
   candidate (65 files, no code changes at all) passed every check —
   the product's test suites return exactly today's numbers
   (314 passed, 3 skipped, 0 failed) because nothing in the code
   changed. It needs only the founder's approval naming commit
   `0b51182`.
3. **The backup gap narrowed but did not close.** A restore was
   successfully tested on a local test database (data, files, and the
   audit trail all came back intact). The hosted backup itself — the
   binary gate for any real customer data — still needs the founder's
   authorization, and there is no free slot to test a restore into
   (the $25/month Pro tier, or an alternative, is a founder decision).

## Numbers

- API: **336 passed / 3 skipped / 0 failed** (P0 branch);
  **322 / 1 / 3** (P1 branch — the 1 is a deleted scratch probe);
  **342 / 1 / 3** (code candidate — the 1 was OPEN-1, now resolved);
  **314 / 3 / 0** (docs candidate — exactly the current version's
  numbers); **346 / 3 / 0** (Option A candidate @ `8dcb9a9` — green).
  Coverage 89% (3,039 statements), suite grown 274 → 321 tests.
- Web: 129–137 passed depending on the branch (137/137 on the code
  and Option A candidates); coverage 79.88% statements.
- E2E: **46 / 46** (code and Option A candidates); **39 / 39** (docs candidate).
- OCR: Tesseract 34/34 (fields 0.903), RapidOCR 17/17 (fields 0.941),
  **0 false auto-approvals on both engines**.
- Spend: **$0**. Nothing merged, nothing deployed, nothing published.
  Netlify credits still 192.8/300 (last verified 2026-11-22 00:42 PKT;
  not re-read during this program).
- Completion (recalculated, arithmetic in the scorecard): full product
  **76%**, core software **83%**, real-customer readiness **65%**
  (software only; effectively 0 for real data until the backup gate
  is met), path to first paying customer **58%**.

## The exact actions to the first paying customer

1. **OPEN-1 — DECIDED 2026-11-22 (Option A):** approved invoices are
   locked for direct corrections. Implemented + verified green on
   `rc/27pct-code-candidate-a` @ `8dcb9a9`.
2. **Approve the documentation merge** (branch `rc/27pct-docs-candidate`,
   commit `0b51182`) — green now, docs-only.
3. **Approve the code merge and deploy** naming `8dcb9a9` (branch
   `rc/27pct-code-candidate-a`) — the re-test after the ruling is
   already done and green (346/3/0 API, 137/137 web, 46/46 E2E).
4. **Authorize the first hosted backup + restore test** and set the
   recovery targets (draft: no more than 24 hours of data lost, back
   within 48 hours) — the binary gate.
5. **Decide the money rules** (currencies, credit notes), **set the
   price**, and **approve the pilot terms** (with a professional
   review of the drafts).
6. **Lead the customer interviews** (10 + 5) and **choose the first
   accounting system** from what you hear.
7. **Lift the hosted hold** — only after the above, and verification —
   then run the first paid pilot: one company, one approver, up to two
   clerks, four weeks.

## What stays prohibited until the mandatory gates are met

- **Real customer data, real invoices, real postings to an accounting
  system, real money.** The hosted pilot stays synthetic-only (two
  pilot users, mock system only). The financial-action hold stays in
  force until you explicitly lift it.
- **Merging or deploying either release candidate** without your
  approval naming the exact version — the code candidate needs
  approval naming `8dcb9a9`; the docs candidate needs approval
  naming `0b51182`.
- **Running a hosted backup, restore, or test** without your
  authorization.
- **Approving any non-Pakistani-rupee invoice or any zero/negative
  invoice** — the safety rules block these for everyone, including
  admin, until the money rules (item 5 above) are decided. The
  US-dollar invoice INV-2026-207 (USD 342,694.42) stays open and
  undecided.
- **Any spending** — the $0 rule stands until the first paying
  customer, unless you explicitly approve it (the $25/month database
  tier in step 4 is a decision, not an approval).
- **Any customer contact by the team** — you lead all prospect
  conversations.
- **Presenting the compliance drafts as policy** — the data-processing,
  privacy, retention, and deletion documents are drafts needing
  professional review; they must not be shown to a customer as agreed
  terms.

OPEN-1 is decided and the code candidate is green and ready for your
approval naming `8dcb9a9`. Until you approve a merge, the code stays
on its branch, the hosted pilot keeps running the released version
(RC-3), the hold stays in force, and the open US-dollar invoice stays
open.
