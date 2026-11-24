# PayableFix — Founder Action Plan (Final 27% program)

**Date:** 2026-11-22. **For:** Abdullah, Founder & CEO of Elarigent.
**What this is:** the prioritized list of things only you can do, in the
order that unblocks the most. Each item says what it unblocks and what
happens if it is not done. Written in plain language — no engineering
background needed. Technical detail lives in
`MASTER_27_PERCENT_EXECUTION_REPORT.md` (cited per item) and
`REMAINING_GATES.md`.

**The short version:** the product is 76% complete (up from 73%;
75% before the OPEN-1 resolution below). Nothing is ready to sell
yet. The one decision that blocked the code release — OPEN-1, item
1 — is now **decided** (see item 1). After that, the biggest step is
authorizing the first hosted backup. Everything else is paperwork
you approve, or conversations you lead.

---

## 1. FIRST — ~~Decide: can an approved invoice be corrected?~~ DECIDED 2026-11-22 (OPEN-1)

**You chose (a): approved means locked.** On 2026-11-22 you ruled
that approved invoices are terminal for direct corrections. The team
implemented it on branch `rc/27pct-code-candidate-a` @ `8dcb9a9`:
corrections and rematching of approved invoices return a controlled
409 (no database crash), the invoice's figures, approval, and audit
trail stay exactly as they were, and there is no Admin bypass.
Corrections still work for invoices that are not yet approved. The
full test suite was re-run green on the new code (346 passed, 3
skipped, 0 failed; web 137/137; E2E 46/46; Docker gate green). The
code release (item 9) is now ready for your approval naming
`8dcb9a9`. A future approved-invoice correction workflow, if you ever
want one, must explicitly cancel the old approval, keep the audit
history, and require a fresh approval — that is recorded in ADR-0008.

*The original question, kept for the record:* two parts of the
finished code disagreed about one rule. One part said: "once an
invoice is approved, its figures can still be corrected — the
correction is logged, the invoice goes back for re-approval, and
nothing can be paid until a human approves again." The other part
said: "once an invoice is approved, its figures are locked — no
corrections at all." Both were tested and both pass on their own. Put
together, one test failed. This is a business rule, not a bug — only
you can choose which rule the product follows.

**Your two options were:**

- **(a) Approved means locked. ✓ CHOSEN.** An approved invoice cannot be
  corrected. If a figure is genuinely wrong after approval, someone
  will need a separate "un-approve" process — which does not exist
  yet and would have to be designed.
- **(b) Approved can be corrected, then re-approved.** A correction
  drops the invoice back to "needs approval", the correction is logged,
  and nothing can be paid until a human approves the corrected figures.

**What it unblocked:** the entire code release. Until you ruled, the
finished code could not be called ready, merged, or released — it
failed exactly one test out of 346.

**What happens if it is not done:** this item is done. The code stays
on its branch until you approve item 9.

## 2. Approve merging the documentation release

**What it is:** a documentation-only release — 65 files, all
documentation, no code changes at all. It brings together the
commercial kit, the compliance drafts, the operations runbooks, and the
core product docs, all updated to match the released version (RC-3).
It was fully tested: the product's test suites all pass exactly as they
do today (314 passed, 3 skipped, 0 failed — identical to the current
version), because no code changed.

**What it unblocks:** the repository becomes the source of truth
instead of scattered draft branches. Operators, future engineers, and
the first customer's reviewers stop working from outdated docs.

**What happens if it is not done:** the docs stay scattered across
unmerged branches, and every future release re-derives decisions
already made. Nothing breaks — but nothing improves either.

**How it merges:** one merge, with `[skip netlify]` in the message so
no website publish is triggered, followed by the standard automated
checks on the exact merged version. The exact version to approve is
branch `rc/27pct-docs-candidate`, commit `0b51182`.

## 3. Authorize the first hosted backup — and a place to test restoring it

**What it is:** the product has never been backed up. If the hosted
database were lost or damaged today, everything since the pilot was
seeded would be gone, with no way back. The team has done everything
possible without your authorization: the backup and restore procedures
are written, and a restore was successfully tested on a local test
database (it passed — data, files, and the audit trail all came back
intact). The remaining step is a real backup of the real hosted
database, and a test restore into a scratch copy — which needs your
go-ahead, because it touches the live system.

**Two related choices:**

- **Targets:** how much data loss is acceptable (the draft says: no
  more than 24 hours) and how fast recovery must be (the draft says:
  within 48 hours). Confirm these, or set your own.
- **Where to test the restore:** there is no free slot for a scratch
  copy — the organization already uses both free database slots
  (CaseThread + this pilot). Options: pay $25/month for the Pro tier
  (which also gives automatic backups), or test restores only on a
  local machine (cheaper, but it proves the backup file, not the hosted
  restore path).

**What it unblocks:** this is the single biggest step toward a real
customer. Until a backup exists and a restore has been proven, the
product's readiness for real financial data is effectively zero — no
matter what the percentages say. No company can hand over real invoices
to a system with no recovery path.

**What happens if it is not done:** everything else can still proceed
— code, docs, interviews, pricing — but no real customer data can ever
be accepted, and the pilot cannot start.

## 4. Decide the money rules: currencies and credit notes

**What it is:** today, any invoice that is not in Pakistani rupees
cannot be approved — by anyone, including you as admin. The same goes
for credit notes (negative totals) and zero-value documents. That is
the safe default, and it is correct. But it means the one live foreign
invoice (USD 342,694.42, open since 2026-11-15) can never be decided,
and a paying customer with US-dollar suppliers or credit notes could
not use the product at all. The team prepared an options paper with
eight decisions and a recommendation for each — you choose.

**The eight decisions (recommendations in brackets):**

1. Credit notes: a separate approval chain, netting, or outside the
   system? *[Separate approval chain.]*
2. Invoices with multiple taxes: manual review, or model them before
   the pilot? *[Manual review.]*
3. Approval levels: one level for the pilot, or a second level above a
   threshold? *[One level.]*
4. Disputed/voided invoices: add those states, or use rejection reasons
   only? *[Add minimal states.]*
5. Reopening a decided exception: keep decisions final, or allow an
   admin-only reopen? *[Keep final.]*
6. Retrying a failed posting to the accounting system: manual only?
   *[Manual only.]*
7. Approval limits per approver for the pilot (the current 500,000 is
   demo data — set real ones).
8. Which currencies, if any, can ever be approved, and by whom?
   *[None in the first pilot — the fail-closed rule stands.]*

**What it unblocks:** the product can serve customers who deal in
other currencies or issue credit notes — and the long-open US-dollar
invoice can finally be resolved one way or another.

**What happens if it is not done:** the fail-closed rules stay, which
is safe. The product simply cannot take those customers yet, and the
US-dollar invoice stays open indefinitely.

## 5. Set the price

**What it is:** there is no price. The team compared five pricing
ideas against six pricing models (flat fee, per-invoice, per-exception,
tiered, paid pilot, setup fee) and wrote up the trade-offs — but
naming a number is your call, ideally informed by the customer
conversations in item 7.

**What it unblocks:** by definition, there is no paying customer
without a price. The return-on-investment template cannot produce a
number until a price exists.

**What happens if it is not done:** everything else can proceed, but
no pilot can convert to paid.

## 6. Approve the pilot terms (with a professional review)

**What it is:** the draft terms for the first real pilot — a data
processing agreement, a privacy policy, retention rules (how long data
is kept), and deletion rules (how a customer gets their data removed).
All are drafts, clearly marked as such. None has had a professional
(legal) review, and none should be shown to a customer as agreed terms
until it has.

**What it unblocks:** no company can legally hand over real invoices
without these terms. The pilot cannot start without them.

**What happens if it is not done:** the pilot stays blocked even if
the software, the backup, and the price are all ready.

**Also decide:** whether to engage professional counsel for the review,
and whether the draft's placeholder of keeping audit records for 7 years
is acceptable (it clashes with deletion requests — a tension the draft
flags for you).

## 7. Lead the customer conversations (10 + 5 interviews)

**What it is:** talking to owners of accounts-payable work at
prospective customer companies — you lead these personally; the team
does not contact customers. Everything is prepared: an interview guide,
who to recruit (and who not to), a scoring sheet, a questionnaire about
their current workflow, and an empty evidence tracker that stays empty
until a real conversation happens. Nothing has been invented: zero
interviews have happened so far.

**What it unblocks:** the price (item 5 — what will they actually pay?),
which accounting system to connect to first (nobody should guess — SAP,
Oracle, Odoo, QuickBooks, Xero, and Dynamics all work differently),
and whether the product's weak spots even matter to buyers.

**What happens if it is not done:** every commercial claim stays a
labeled guess. The team cannot choose the first accounting system, and
the pilot cannot be scoped to real needs.

## 8. Decide the fate of the one open invoice (INV-2026-207)

**What it is:** the US-dollar invoice for $342,694.42 that has sat open
since 2026-11-15. It cannot be approved under the current rules, and
you already decided (2026-11-19) not to run a live test on it — that
decision stands and is not being re-asked. What has never been decided
is its final disposition: resolve it once the currency rules (item 4)
are set, close it as "will not fix" with a recorded reason, or leave it
open permanently as a standing test of the safety rules.

**What it unblocks:** a clean audit trail — every future review of "open
exceptions" currently has to explain this one.

**What happens if it is not done:** it stays open, correctly, under the
existing hold. It is untidy, not dangerous.

## 9. Approve the code release — item 1 is decided; ready for your approval

**What it is:** you have ruled on OPEN-1 (Option A, item 1) and the
team has re-run the full test suite green on the corrected code
(`rc/27pct-code-candidate-a` @ `8dcb9a9`: API 346/3/0, web 137/137,
E2E 46/46, Docker gate green). The code release can now be approved
— naming the exact version `8dcb9a9`, one decision at a time.
It contains: four security fixes (a rejected invoice could be
resurrected to approved; a posting could go through over a rejection;
tokens without expiry were accepted; correcting an approved invoice
crashed — now a controlled 409), failed-posting recording and retry,
five small interface fixes, the new OCR evaluation, and the demo
walkthrough.

**What it unblocks:** the hosted pilot runs the fixed code instead of
the pre-fix code.

**What happens if it is not done:** the fixes stay on their branch and
production keeps running the older code. The documentation release
(item 2) is unaffected.

## 10. Security and account hygiene — four small items

**a) Turn on two-factor authentication for your GitHub account**
(deadline 2026-12-08). Only you can do this — it is your account and
your device. The team wrote a checklist. Without it, the account that
can merge code, run deployments, and read configuration has only a
password protecting it.

**b) Confirm the alert settings on Netlify, Render, and Supabase.**
Only GitHub's failure emails are confirmed working. A failed deploy, a
down database, or a usage-limit warning on the other three could go
unnoticed until a user reports it. The team wrote a one-page checklist
of exactly which settings to confirm on each dashboard.

**c) Decide what happens to the old failed Render service**
(`ap-invoice-api`). It is failed, not running, and its name still
appears in the deployment docs — an invitation to a misdirected
redeploy. The team recommends deleting it after two checks; the
recommendation deletes nothing by itself.

**d) Choose how to fix the monitoring schedule.** The automated
health check is supposed to run every 6 hours but often runs late or
not at all (GitHub's scheduler is best-effort). Two remedies exist:
re-save the schedule file (needs your merge approval) or toggle the
workflow off and on in the Actions tab (your step). Until then, manual
checks are the fallback.

## 11. Decisions you have already made — do not re-raise

For the record, these are settled and the team will not ask again:

- **OPEN-1 (Option A):** decided 2026-11-22 — approved invoices are
  terminal for direct corrections. Implemented + verified green on
  `rc/27pct-code-candidate-a` @ `8dcb9a9`. Do not re-raise the
  correctable alternative; it is recorded as rejected in ADR-0008.
- **Live test on INV-2026-207:** declined 2026-11-19. Do not re-ask.
- **GitHub upgrade for branch protection:** declined 2026-11-21. The
  procedural substitute (every release must cite its check results)
  is in force and worked for the last two releases.
- **The hosted financial-action hold:** still in force. It is lifted
  only by your explicit statement, after verification — not by any
  percentage in this report.

## 12. Things that need your hands, not just your approval

- **The hosted session-expiry check** (item: verify in a real browser
  that a signed-in session actually expires and forces re-login). The
  team cannot do this from its environment; it needs your browser or a
  session you authorize. The cookie check and the CORS check can ride
  in the same session.
- **The interviews** (item 7) — your time and your network.
- **Two-factor authentication** (item 10a) — your device.

## The path, step by step

1. ~~Rule on OPEN-1 (item 1).~~ **DONE 2026-11-22 — Option A.**
2. Approve the documentation merge (item 2).
3. Approve the code merge and deploy naming `8dcb9a9` (item 9) —
   the re-test after the ruling is already done and green.
4. Authorize the first hosted backup + restore test (item 3).
5. Decide the money rules (item 4), set the price (item 5), approve the
   pilot terms with professional review (item 6).
6. Lead the interviews (item 7); choose the first accounting system
   from what you hear.
7. Lift the hosted hold (only after the above, and verification) — then
   run the first paid pilot: one company, one approver, up to two
   clerks, four weeks.

**Cost of everything in this plan: $0, except the optional $25/month
database Pro tier in item 3 — which is itself a decision, not an
approval.**
