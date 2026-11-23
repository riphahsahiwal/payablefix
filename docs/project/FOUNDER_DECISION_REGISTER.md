# PayableFix — Founder Decision Register

**Date:** 2026-11-22. **Base:** `main` @ `23d622d` (RC-3, released
2026-11-22). **Scorecard baseline:** 79% complete, 21% remaining
(4 engineering / 12 founder / 3 customer evidence / 2
infrastructure — GAP-count approximation, see
`FINAL_COMPLETION_SCORECARD.md`). **Update (Final 24%):** 28 open
decisions (FR-25 closed — its engineering items finished, no
founder reply needed); FR-02 now names `d17a9c7`, FR-03 now names
`9b80d9f`; FR-26 evidence updated (N-07 residuals resolved,
Tesseract memory corrected).
**Status:** the single consolidated register of every decision only
the founder can make. It supersedes the decision lists in
`FOUNDER_ACTION_PLAN.md`, `REMAINING_GATES.md`, and
`GAP_MATRIX_27_PERCENT.md` (Class D) as the list of record — those
documents remain the evidence; this register is the checklist.
Nothing in this register is decided by the act of writing it.

**How to use it:** each entry is answerable in one reply. The
"Reply with" line at the end of each entry gives the exact words.
Decisions are ordered by business + security impact (§1). A
one-line answer per entry is enough; anything longer is welcome
but never required. **No entry here authorizes a merge, a deploy,
a payment, a hosted action, or customer contact by itself** — each
approval names its exact commit, amount, or scope, and the
engineering follow-up happens only after that approval.

**Standing rules that no entry overrides:** $0 unless the entry
says otherwise; the hosted financial-action hold stays in force
until FR-05 is explicitly answered; no real customer data, no
prospect contact by the agent, no secrets in chat or documents.

**Sources reconciled:** `FOUNDER_ACTION_PLAN.md` (12 items, 2026-11-22),
`REMAINING_GATES.md` (G/M/C/E/FD tables, 2026-11-22),
`GAP_MATRIX_27_PERCENT.md` (78 gaps, D-01–D-16, E-01–E-08),
`FINAL_RELEASE_CANDIDATE_PACKAGE.md` (candidates 1/1A/2),
`COMPLETION_SCORECARD.md` (76%), P0 `docs/security/AUDIT_27PCT.md`
(FD-P0-1–FD-P0-4, K-1/K-2), P1
`docs/project/27PCT_P1_RELIABILITY_REVIEW.md` (F1/F2, R1–R5) and
`docs/recovery/RECOVERY_SPEC.md`, P2
`docs/project/FINANCIAL_POLICY_OPTIONS.md` (8 decisions), P3
`docs/commercial/PRICING_MODELS_COMPARED.md`,
`docs/commercial/PAID_PILOT_PREPARATION.md`,
`docs/compliance/DATA_PROCESSING_AGREEMENT_STARTER.md`,
`RETENTION_POLICY_PROPOSAL.md`, `DATA_DELETION_PROCEDURE_PROPOSAL.md`,
`docs/operations/GITHUB_2FA_CHECKLIST.md`,
`NOTIFICATION_SETTINGS.md`,
`OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`,
`MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md`.

---

## §1 — Priority order (business + security impact)

| # | ID | Decision | Why it is here |
|---|---|---|---|
| 1 | FR-01 (D-02/G-3) | Hosted backup + restore authorization | Single biggest step to a real customer; without it real-data readiness is effectively 0 |
| 2 | FR-02 (D-07a/M-5) | Approve code candidate `d17a9c7` (merge + deploy) | Ships four verified security fixes + §16 fixes; production still runs pre-fix code |
| 3 | FR-04 (D-16/E-06) | Supabase Pro $25/mo (or alternative scratch target) | The unblocker for FR-01's restore drill — no free slot exists |
| 4 | FR-03 (D-07b/M-5) | Approve docs candidate `9b80d9f` (merge) | Makes the repo the source of truth; unblocks every later review |
| 5 | FR-05 (D-01/G-5) | Lift the hosted financial-action hold | The final permission rung; nothing real happens until it is lifted |
| 6 | FR-06 (D-03a/C-1) | Currency & foreign-exchange policy | Decides INV-2026-207 and whether USD-supplier customers can ever use the product |
| 7 | FR-07 (D-03b/FD-P0-4/C-2) | Credit-note & debit-note workflow | Zero/negative totals have no path at all today, for any role including admin |
| 8 | FR-10 (D-05/C-4) | Pilot terms: DPA / privacy / retention / deletion + counsel | No company can legally hand over real invoices without these |
| 9 | FR-11 (D-04/C-3) | Price + paid-pilot commercial terms | No price, no paying customer, by definition |
| 10 | FR-13 (E-01/C-5) | Lead the 10 + 5 discovery interviews | Every commercial claim stays a labelled guess until these happen |
| 11 | FR-12 (E-03/C-6) | First target ERP | Building the wrong adapter first wastes the largest engineering effort |
| 12 | FR-16 (FD-P0-2/D-10) | Session security: SSR vs revocation vs accept 1 h | A stolen token stays usable up to 1 h with no kill switch |
| 13 | FR-15 (FD-P0-1) | "Rejection is final" semantics | Ships on the next merge either way; the stricter alternative strands open exceptions |
| 14 | FR-08 (D-03c) | Pilot financial-policy bundle (5 decisions) | Multi-tax, approval levels, disputed/voided, reopening, retry, limits |
| 15 | FR-09 (OPEN-1 future) | Future approved-invoice correction / supersession workflow | Option A is decided; the future workflow still needs design + reauthorization |
| 16 | FR-19 (D-15/G-4) | Hosted session-expiry check | Sessions may never effectively expire on hosted |
| 17 | FR-18 (D-09) | Password-reset + MFA scope | A pilot user who forgets a password has no self-service recovery |
| 18 | FR-17 (FD-P0-3) | Nonce-CSP spike vs keep interim CSP | Interim CSP keeps `'unsafe-inline'`; no nonce protection |
| 19 | FR-27 | Real-data onboarding criteria + real-invoice validation protocol | The checklist that gates the first real invoice |
| 20 | FR-14 (D-06) | INV-2026-207 disposition | Untidy, not dangerous — but every open-exception audit must explain it |
| 21 | FR-20 (D-12/C-8) | GitHub 2FA by 2026-12-08 | Cheapest control on the account that can merge, deploy, and read config |
| 22 | FR-21 (D-14/C-7) | Notification settings (Netlify / Render / Supabase) | A failed deploy or down database can go unnoticed |
| 23 | FR-22 (D-11/C-9) | Monitoring-schedule remedy | "Monitored" stays overstated while slots keep missing |
| 24 | FR-26 (E-05) | Hosted OCR deployment option (Tesseract now fits the free tier) | A scanned invoice uploaded to the pilot extracts nothing today |
| 25 | FR-24 | Coverage-gate policy (stages 2–3) + S-01 + S-09 | Stops coverage decaying unnoticed; closes two doc/security loose ends |
| 26 | FR-25 | P1 follow-ups: R1 ownership, R3 design, R5 gate | One real race, one demonstrated starvation, one unguarded deploy input |
| 27 | FR-23 (D-13/C-10) | Old Render service `ap-invoice-api` fate | Stale failed service invites a misdirected redeploy |
| 28 | FR-28 | Security-disclosure contact route (approve before publishing) | The draft process cannot be published without it |
| 29 | FR-29 (C-14) | Explainer checkpoint: fix the doc or build the review step | The architecture doc and the product disagree about explanations |
| 30 | FR-30 (N-06/O-1) | Idempotency-key retention & retry policy for ERP posting | Keys persist indefinitely with no rule; UI retry mints fresh keys instead of reusing the stored one |
| 31 | FR-31 (N-09) | Vendor-consistency leg in matching | The matcher never compares the invoice vendor to the PO vendor; the wrong-PO residual is bounded but unclosed |
| 32 | FR-32 (N-10) | Surface the repaired-PO signal in match evidence | A repaired-PO clear is indistinguishable from a verbatim-PO clear in the match outcome |

**Decided items (§3) are not in this order — they are closed and
are not re-asked.**

---

## §2 — Open decisions

### FR-01 — Authorize the first hosted backup and restore drill (D-02 / G-3)

- **What you must decide:** (a) Authorize the first backup of the
  real hosted database (Supabase project `ap-invoice-pilot`) plus
  its Storage bucket and Auth identities, executed by the
  documented procedure — yes or no. (b) Confirm or replace the
  provisional targets: RPO 24 h (no more than 24 h of data lost)
  and RTO 48 h (recovered within 48 h). (c) Authorize the restore
  drill target (see FR-04 — there is no free Supabase slot today).
  (d) Confirm the backup retention: 7 daily + 4 weekly copies,
  proposed in `docs/recovery/RECOVERY_SPEC.md` §3.
- **Why it matters:** the product has never been backed up. If the
  hosted database were lost today, everything since seeding would
  be gone with no way back. The scorecard says this plainly:
  until this gate is met, real-customer readiness for real
  financial data is effectively **0**, whatever the 76% says. No
  company can hand over real invoices to a system with no
  recovery path. The local synthetic restore drill PASSED
  (2026-11-22, P1, exit 0, scratch DB dropped, audit chain
  intact) — but a local drill proves the backup file, not the
  hosted restore path.
- **Options:** (a) Authorize backup + drill on a scratch target
  with RPO 24 h / RTO 48 h and 7+4 retention. (b) Authorize the
  backup only, drill later. (c) Set tighter targets (e.g. RPO
  12 h / RTO 24 h — needs a more frequent schedule). (d) Set
  looser targets. (e) Decline — the pilot stays synthetic-only.
- **Recommended:** (a). The preparation is complete
  (`RECOVERY_SPEC.md`, `RESTORE_VERIFICATION.md` with 20 checks,
  `scripts/restore-drill.sh`, `scripts/backup-scheduled.sh`);
  the only missing piece is your authorization.
- **Tradeoffs:** authorizing touches the live system (a read of
  the hosted database and a scratch restore) — that is why it
  needs you, not why it should wait. Declining costs nothing
  today and blocks everything real tomorrow.
- **Cost:** $0 for the backup itself. The drill target is FR-04
  ($25/mo Pro, or the manual/local alternative with its honest
  limitation recorded).
- **Product impact:** none on the running product — backup is
  read-only; the drill runs only against the scratch target,
  never the live pilot project. After a passed drill, the
  recovery gate is met and real-data onboarding (FR-27) can
  proceed.
- **Recovery acceptance criteria (what "done" means):** the drill
  passes only if all of these hold on the scratch target: (1)
  DB dump + Storage copy + Auth export from the same window,
  paired by timestamp; (2) schema version matches the repo;
  (3) every stored file's SHA-256 matches its recorded
  `file_sha256`; (4) Auth identities restored with the same user
  IDs; (5) FORCE RLS on and app-role grants correct; (6) the
  audit hash chain verifies end to end; (7) smoke test as the
  pilot users shows only their own tenant's data, and pilot work
  done after seeding is present (if it is not, the restore
  recreated the seed, not the pilot's work — say so plainly);
  (8) measured restore time recorded, replacing the provisional
  RTO with a measured time; (9) the scratch target is destroyed
  afterwards and the result recorded (date, backup size, restore
  time, verification outcome). A restore that skips verification
  proves nothing.
- **Engineering follow-up:** install the daily 02:00 backup
  schedule (`scripts/backup-scheduled.sh` + cron, ~30 min once);
  run the first backup; run the hosted drill per §5 ordering of
  the spec; record the result in `PLAN.md`; re-check the
  deletion procedure against backups once they exist (a deletion
  must reach backup copies or age out within retention).
- **Exact next step:** reply with the RPO/RTO you accept (or
  "confirm 24 h / 48 h"), the retention you accept (or "confirm
  7 daily + 4 weekly"), and "authorize first backup + drill".
- **Reply with:** `FR-01: authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed` (or your own figures).

### FR-02 — Approve the code release: merge + deploy `work/24pct-c11e-po-normalization` @ `d17a9c7` (D-07a / M-5)

- **Update (Final 24%, 2026-11-22):** this decision now names Candidate A @ **`d17a9c7`** (tree `76ff91b1…`), which supersedes `8dcb9a9` (tree `7936da8c`). Since `8dcb9a9` it gained the SEC/AUTH/ERP/BACKUP/FRONT merges, the §16 engineering fixes (C-01, C-05, C-06, C-08, C-15, C-16/B-08, N-04, B-04, C-07 remainder, N-06 O-2/O-3, C-10, C-12+N-05, C-13, C-04, C-11 code parts, C-09 mechanism, C-03/#3, B-05 log half, D-15/E-08/C-03#9 prep) and the C-11(e) PO-normalization guard. Fresh battery on the combined tree `53c7d3b` (app code byte-identical to `d17a9c7`): API **463 passed / 2 skipped / 0 failed**, web 145/145, E2E **57/57** (single clean run), Docker gate green, ruff/mypy/scans clean. Do **not** approve `8dcb9a9` — it is superseded. The body below still describes `8dcb9a9`'s contents; read the head + numbers above as the current ones.

- **What you must decide:** approve merging branch
  `rc/27pct-code-candidate-a`, exact head `8dcb9a9` (full
  `8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`, tree `7936da8c`),
  and deploying it (Render redeploy first, then Netlify publish),
  as one decision naming that exact commit. Do **not** approve
  the parent `031c68d` — it is superseded and NOT GREEN.
- **Why it matters:** production still runs pre-fix code
  (`804e36f`). The candidate contains four verified security
  fixes: a rejected invoice could be resurrected to approved
  (D-1); a posting could go through over a rejection (D-2);
  tokens without expiry were accepted (D-3); correcting an
  approved invoice crashed with a 500 (D-4, now a controlled
  409). Plus failed-posting recording and retry, five frontend
  fixes, the new OCR evaluation, and the demo walkthrough.
  OPEN-1 is decided (Option A, §3) and the full battery is green
  on this exact head: API **346 passed / 3 skipped / 0 failed**,
  web 137/137, E2E **46/46** (single clean run), Docker gate
  green, ruff/mypy/scans clean. No migrations are added, so
  there is no schema rollback.
- **Options:** (a) Approve merge + deploy naming `8dcb9a9`.
  (b) Approve merge only, deploy later (a separate decision).
  (c) Decline / defer — the fixes stay on the branch.
- **Recommended:** (a). The battery is green on the exact head;
  splitting merge from deploy only delays the fixes reaching
  production.
- **Tradeoffs:** deploying costs 15 Netlify credits (balance
  last verified 192.8/300 on 2026-11-22 00:42 PKT → ~177.8
  after one publish; re-read the balance first). A merge that
  changes the tree (conflict resolution, rebase) voids this
  battery — it would need re-verification on the new head.
- **Cost:** $0 money; 15 Netlify credits for the publish.
- **Product impact:** the hosted pilot runs the fixed code. The
  hosted financial-action hold stays in force until FR-05 is
  separately answered — this approval does not lift it.
- **Engineering follow-up:** merge commit (NO `[skip netlify]`
  — a code release); post-merge CI on the exact new `main` head
  + tree-equality check (merged tree == candidate tree); Render
  redeploy, verify `/health` + read-only smoke; Netlify publish;
  hosted smoke checks, read-only, with SELECT-only count
  verification before and after.
- **Exact next step:** reply naming `d17a9c7` and "merge + deploy".
- **Reply with:** `FR-02: approve merge + deploy of d17a9c7`.

### FR-03 — Approve the documentation release: merge `work/24pct-docs-integration` @ `9b80d9f` (D-07b / M-5)

- **Update (Final 24%, 2026-11-22):** this decision now names Candidate B @ **`9b80d9f`** (tree `88fb973a…`), which supersedes `0b51182` (tree `4461c942`). Since `0b51182` it gained the precondition patch (C-1/C-2/C-4), the GAP/FOUNDER/CUSTOMER/DOCS/CI merges, and the CI gate + release sequence — 82 files, +19,871/−260, docs-only except 2 draft workflow files. The two further items in (c) below are DONE and are no longer separate approvals: PR #8's branch was merged into Candidate A (97a1983) and the session-expiry tests were merged into Candidate A (4f14287); the PRs themselves remain open drafts. Do **not** approve `0b51182` — it is superseded. The body below still describes `0b51182`'s contents; read the head above as the current one.

- **What you must decide:** (a) Approve merging branch
  `rc/27pct-docs-candidate`, exact head `0b51182` (full
  `0b5118291ebf779f14893921503268ae52e0d211`, tree `4461c942`),
  docs only — 65 files, +12,385/−249, no code, no config, no
  migrations (docs-only guard PASS). (b) Decide the docs vehicle:
  this candidate vs PR #6 `docs/overhaul` — they rewrite the same
  six core docs and will conflict; do not leave both live.
  (c) Decide the two further doc-branch merges bundled here or
  separately: PR #8 (OCR branch, C-01 — merge + re-verify, known
  `ocr.py` conflict, mechanical keep-both; acceptance RW recall
  ≥ 0.95, FAA 0.0 on the merged tree) and
  `chore/session-expiry-test` (C-04 — the 5 session-expiry
  regression tests, merge commit not squash, into the next
  justified release).
- **Why it matters:** the repo becomes the source of truth instead
  of scattered draft branches (commercial kit, compliance drafts,
  operations runbooks, core docs reconciled to RC-3). Every
  future review, operator, and first-customer check stops working
  from outdated docs. The battery is green and identical to
  `main`'s baseline (API 314/3/0, vitest 129/129, E2E 39/39,
  tsc/eslint/build clean, Docker PASS) because no code changed.
- **Options:** (a) Approve the merge naming `0b51182`, this
  candidate as the vehicle, PR #6 superseded. (b) Approve the
  merge but keep PR #6 as the vehicle instead (then this
  candidate is superseded). (c) Approve the docs merge and defer
  PR #8 / session-expiry tests to later releases. (d) Decline.
- **Recommended:** (a), with PR #8 and the session-expiry tests
  as separate later approvals (one decision at a time, per the
  standing rule — do not bundle them into this approval).
- **Tradeoffs:** merging docs costs nothing and deploys nothing;
  not merging means every future release re-derives decisions
  already made. The vehicle choice is either/or — approving both
  creates a conflict to resolve by hand.
- **Cost:** $0; 0 Netlify credits (merge message carries
  `[skip netlify]`).
- **Product impact:** none on the running product. Operators and
  reviewers work from current docs.
- **Engineering follow-up:** merge commit with `[skip netlify]`;
  post-merge CI on the exact new `main` head + tree-equality
  check; close or supersede the affected draft PRs (#3, #6, #7,
  #9, #10, #11, #14) per the vehicle decision.
- **Exact next step:** reply naming `9b80d9f` and the vehicle.
- **Reply with:** `FR-03: approve merge of 9b80d9f; vehicle = candidate (PR #6 superseded)`.

### FR-04 — Supabase Pro $25/month, or an alternative scratch target (D-16 / E-06)

- **What you must decide:** approve $25/month Supabase Pro, or
  direct the alternative: manual `pg_dump` backup + local-Postgres
  scratch restore — with its honest limitation recorded (a local
  restore proves the dump, not the hosted restore path).
- **Why it matters:** your org already holds 2 projects
  (CaseThread + this pilot) against the 2-project free allowance.
  There is no free slot for a scratch restore target, and
  Supabase Free has no automatic backups and no point-in-time
  recovery. Without Pro (or another slot), the FR-01 restore
  drill has nowhere to run and automatic backups do not exist.
  Pro also gives automatic backups.
- **Options:** (a) Approve Pro $25/mo (scratch project + automatic
  backups). (b) Manual backup + local scratch only (no hosted
  drill; limitation recorded). (c) Free a slot by pausing or
  deleting another project (not recommended — named here so the
  option is visible, not hidden). (d) Defer — FR-01 stays blocked.
- **Recommended:** (a) if the pilot is to take real data at all;
  (b) is honest and workable only while the pilot stays
  synthetic. The $0 rule forbids any paid tier until the first
  paying customer unless you explicitly approve — this entry is
  that approval ask, nothing is spent by deciding.
- **Tradeoffs:** $25/mo recurring for a pre-revenue product vs a
  restore drill that cannot run on hosted at all. Pausing
  CaseThread to free a slot trades one product's availability
  for another's drill.
- **Cost:** $25/month if (a); $0 otherwise.
- **Product impact:** (a) unlocks FR-01 and automatic backups.
  (b) leaves the hosted restore path unproven — the recovery
  gate stays unmet and real-data readiness stays 0.
- **Engineering follow-up:** if (a), create the scratch project,
  run the FR-01 drill on it, destroy it afterwards; record the
  Pro approval, project, and drill result in `PLAN.md`.
- **Exact next step:** reply "(a) approve Pro $25/mo" or
  "(b) manual + local only".
- **Reply with:** `FR-04: approve Pro $25/mo` (or `FR-04: manual backup + local scratch only`).

### FR-05 — Lift the hosted financial-action hold (D-01 / G-5)

- **What you must decide:** lift the hosted financial-action hold
  — an explicit statement from you, after verification — or keep
  it in force. This is a separate decision from FR-02: approving
  a merge/deploy does not lift the hold.
- **Why it matters:** the hold is the final permission rung. G-1
  (security release) passed 2026-11-19, but the hold is still in
  force. No percentage, no green battery, and no merge lifts it.
  Until it is lifted, no real financial action happens on hosted,
  whatever else is approved.
- **Options:** (a) Lift the hold (only after FR-01, FR-19, FR-06,
  FR-07, FR-10, FR-11 are met and verified — see FR-27).
  (b) Keep in force.
- **Recommended:** (b) for now — keep in force until the FR-27
  onboarding checklist is met and verified. Answering (a) early
  would be the one decision that cannot be undone by a revert.
- **Tradeoffs:** lifting enables the pilot to do real work; it
  also removes the last blanket protection. There is no partial
  lift defined — do not invent one here; if you want a scoped
  lift (e.g. one tenant, synthetic only), say so and it becomes
  a new specified decision.
- **Cost:** $0.
- **Product impact:** while in force, hosted stays synthetic-only
  with mock ERP. After lifting, real-data onboarding (FR-27)
  becomes possible.
- **Engineering follow-up:** record the lift (or the continued
  hold) in `PLAN.md` with the date; re-run the hosted smoke
  checks after any lift.
- **Exact next step:** reply "keep in force" — or, when the FR-27
  checklist is met, "lift the hold".
- **Reply with:** `FR-05: hold stays in force` (or, later, `FR-05: lift the hold`).

### FR-06 — Currency and foreign-exchange policy (D-03a / C-1)

- **What you must decide:** (a) Which currencies, if any, may ever
  be approved, and by whom (per-currency approver list, from you
  — not an engineering default). (b) Conversion: (i) no conversion
  ever — non-PKR invoices are rejected or paid outside the system;
  (ii) convert at the State Bank rate on the invoice date,
  recorded with rate + source in the audit event; (iii) convert
  at the payment-date rate. (c) Pilot approval limits per approver
  (the PKR 500,000 seed value is demo data, not policy — set real
  ones). (d) Multi-tax invoices (e.g. GST + WHT on one invoice):
  manual review with a `TAX_MISMATCH` explanation, or model
  multi-tax before the pilot?
- **Why it matters:** today any invoice not in PKR cannot be
  approved — by anyone, including you as admin. The same fail-closed
  rule is correct and safe, but it means INV-2026-207
  (USD 342,694.42, open since 2026-11-15) can never be decided,
  and a paying customer with USD suppliers could not use the
  product at all. No exchange rate is invented anywhere in the
  code — the choice is your finance policy, not a code default.
- **Options:** per (a)–(d) above. The options paper
  (`FINANCIAL_POLICY_OPTIONS.md` §21) proposes: no currency
  approved in the first pilot (fail-closed stands); no conversion
  for the first pilot; manual review for multi-tax.
- **Recommended:** accept the proposals for the first pilot:
  PKR only; no conversion; multi-tax goes to manual review.
  Revisit only with a real customer invoice in hand.
- **Tradeoffs:** PKR-only keeps the product safe and narrow — and
  keeps INV-2026-207 undecidable (see FR-14) and USD-supplier
  customers out. Any conversion option changes the payable amount,
  so it needs a rate source, a timestamp rule, rounding rules,
  and re-match tests after a rate change.
- **Cost:** $0 for the policy. Conversion, if ever chosen, is
  engineering effort (rate-source recording, rounding, re-match
  tests) — not priced here.
- **Product impact:** the fail-closed guards stay until you rule
  otherwise. If you approve a currency, decision-guard tests
  mirroring the 20 F1 tests must be written for the new path.
- **Engineering follow-up:** write the policy into the product
  docs and, if any currency is approved, implement the
  per-currency approver list + guard tests; record the pilot
  approval limits per approver in tenant settings (never present
  seed values as policy in the UI).
- **Exact next step:** reply with the currencies (or "PKR only for
  the first pilot"), the conversion choice, the pilot limits, and
  the multi-tax choice.
- **Reply with:** `FR-06: PKR only for first pilot; no conversion; manual review for multi-tax; pilot limits: [amounts]`.

### FR-07 — Credit-note and debit-note workflow (D-03b / FD-P0-4 / C-2)

- **What you must decide:** specify the workflow for zero/negative
  totals (credit notes, adjustments, zero-value documents) and
  for debit notes: (a) a credit note is its own document type with
  a separate approval chain (approver + admin), linked to the
  original invoice id in evidence; (b) net it against the original
  invoice and approve the net; or (c) keep blocking and handle
  credit notes outside the system. Debit notes: mirror the
  credit-note workflow (sign reversed), or defer.
- **Why it matters:** today a credit note (negative total) cannot
  be approved at all — the fail-closed guard blocks it for every
  role including admin. That is safe but leaves the clerk with no
  path. The legitimate hosted credit note CN-2026-001
  (PKR −201,231.30) has no approval path if one is ever needed.
  A customer who issues credit notes cannot use the product.
- **Options:** (a), (b), (c) above; debit notes mirror or defer.
  The options paper proposes (a), with SoD still applying and
  the audit showing the linkage.
- **Recommended:** (a) separate approval chain, credit note linked
  to the original invoice; debit notes deferred until a customer
  asks (same shape, sign reversed — revisit with the credit-note
  workflow to mirror).
- **Tradeoffs:** (a) needs a scoped exemption to the
  negative-total guard for the credit-note type only, plus
  decision-guard tests mirroring the F1 tests. (b) is simpler to
  explain but hides the credit note as a separate document.
  (c) costs nothing and keeps the gap.
- **Cost:** $0 for the decision; implementation is engineering
  effort after the decision (guard exemption + tests + UI).
- **Product impact:** until decided, zero/negative totals stay
  fail-closed for all roles. After (a), credit notes become
  approvable through their own chain; nothing else changes.
- **Engineering follow-up:** implement the chosen workflow
  (states, approvers, linkage, posting rule), with SoD and audit
  linkage, plus decision-guard tests for the new path.
- **Exact next step:** reply "(a)", "(b)", or "(c)", and "debit
  notes mirror" or "debit notes deferred".
- **Reply with:** `FR-07: (a) separate approval chain for credit notes, linked to original invoice; debit notes deferred`.

### FR-08 — Pilot financial-policy bundle: multi-tax, approval levels, disputed/voided, reopening, retry, limits (D-03c)

- **What you must decide:** five sub-decisions from the options
  paper (decisions 2–7; decision 1 is FR-07, decision 8 is
  FR-06): (1) Multi-tax invoices — manual review or modelled
  before the pilot? (folded into FR-06(d); answer it there or
  here, once). (2) Approval levels — single level for the pilot,
  or a second level above a threshold (e.g. > PKR 500,000 needs
  approver + admin)? (3) Disputed/voided states — add minimal
  `disputed`/`voided` states (voided releases reserved
  quantities, disputed blocks posting, both audited), or
  rejection-reason only? (4) Exception reopening — keep decisions
  final, or admin-only reopen with a mandatory reason and a new
  audit event referencing the original decision? (5) ERP posting
  retry — manual retry only, or automatic repost? (6) Pilot
  approval limits per approver (also FR-06(c) — answer once).
- **Why it matters:** each is a business rule the code either
  enforces or leaves open. A supplier dispute after approval
  currently has no representation, and a voided invoice still
  counts its quantities as reserved until rejected. Reopening
  rewrites an audited decision and weakens the audit trail.
  Automatic reposting risks double-posting into the customer's
  ERP. These are small individually; together they are the
  pilot's financial rulebook.
- **Options & proposals:** single level; add minimal
  disputed/voided states; keep decisions final; manual retry
  only. (Options paper proposals.)
- **Recommended:** accept all four proposals for the first pilot;
  revisit the second approval level before the second customer.
- **Tradeoffs:** keeping decisions final is the strongest audit
  position — a wrong decision is corrected by a new
  exception/credit note, not by editing history. Minimal states
  add a small state machine (quantity release on void, posting
  blocked while disputed) that needs tests.
- **Cost:** $0 for the decisions; implementation is engineering
  effort after the decision.
- **Product impact:** none until implemented; the current
  behaviour (single level, final decisions, manual retry) stays.
- **Engineering follow-up:** implement the approved states/rules
  with tests (quantity release on void, posting blocked while
  disputed, re-match behaviour; second-level state machine + SoD
  across levels if ever chosen).
- **Exact next step:** reply with one line per sub-decision, or
  "accept all four proposals".
- **Reply with:** `FR-08: accept all four proposals (single level; add minimal disputed/voided; decisions final; manual retry only)`.

- **Update (Final 21% — P10, 2026-11-23): the retry leg (5) is VERIFIED as implemented** by Phase 7 (`docs/erp/PHASE7_ERP_VERIFICATION.md` §1 rows 5–6, full API suite 470 passed / 2 skipped on `work/21pct-p7-erp`): failed posts are recorded durably with a `failed` row + `invoice_posting_failed` event, transient failures retry with the same key (approval re-check re-run), permanent failures never re-call the adapter, and there is NO automatic in-request retry (deliberate — holding the invoice row lock + a pooled connection through backoff sleeps would starve the 5-connection pool). What is still owed is the RATIFICATION: this decision's "manual retry only" proposal is the policy the code already implements, but no founder ruling has adopted it. Answering FR-08 ratifies it. No new decision is needed for retry.

### FR-09 — Future approved-invoice correction / supersession workflow: design + reauthorization (OPEN-1 future)

- **What you must decide:** whether a future workflow for
  correcting an approved invoice should be designed at all — and
  if so, its rules. (This is NOT a re-ask of OPEN-1: Option A is
  decided, §3. This is the future workflow OPEN-1 left open.)
- **Why it matters:** under Option A, an approved invoice is
  terminal for direct corrections (409 `INVOICE_TERMINAL`, state
  unchanged). If a figure is genuinely wrong after approval,
  there is currently no legitimate path to fix it — only a
  separate "un-approve" process that does not exist yet. A future
  workflow must explicitly cancel the old approval, keep the
  audit history, and require a fresh approval (recorded in
  ADR-0008). Posted-invoice corrections are a separate workflow
  again.
- **Options:** (a) Do not design one — approved stays terminal,
  corrections go through a new invoice / credit note (FR-07).
  (b) Design a supersession workflow: cancel approval (audited)
  → correct → re-match → fresh approval, with the old approval
  preserved in history. (c) Design it later, when a real case
  demands it.
- **Recommended:** (c) — defer design until a real wrong-after-
  approval case exists; (a) is the operating rule meanwhile.
  Do not build a bypass around Option A by another name.
- **Tradeoffs:** (b) is the most user-friendly and the most
  audit-sensitive: every step must preserve history and no path
  may silently mutate an approved invoice. (a)/(c) leave a real
  operational gap for a genuinely wrong approved figure.
- **Cost:** $0 for the decision; (b) is a design + implementation
  effort with fresh authorization and its own test battery.
- **Product impact:** none now. If (b) is ever approved, it ships
  as its own scoped change with re-verification — it does not
  reopen Option A.
- **Engineering follow-up:** only after your approval: design doc
  (cancel-approval semantics, audit preservation, re-approval
  gate, posted-invoice exclusion) + tests + ADR update.
- **Exact next step:** reply "(a)", "(b) design it", or
  "(c) defer until a real case".
- **Reply with:** `FR-09: (c) defer until a real case`.

### FR-10 — Pilot terms: DPA, privacy, retention, deletion — and whether counsel reviews them (D-05 / C-4)

- **What you must decide:** (a) Approve the four draft documents
  as the basis for pilot terms — DPA starter, privacy policy
  draft, retention proposal, deletion procedure proposal — after
  professional (legal) review, or direct changes. (b) Whether to
  engage professional counsel for the review (and who). (c) The
  retention proposal's 7-year audit placeholder — accept, change,
  or leave to counsel. (d) The audit-permanence vs deletion-rights
  tension: (i) keep audit events with actor identities
  pseudonymised; (ii) keep the events but delete the link to the
  person; (iii) treat audit retention as overriding deletion for
  the retention period, and say so in the contract. (e) The
  subprocessor DPA position: obtain DPAs from Netlify / Render /
  Supabase before real data, or have the customer explicitly
  accept the position on advice. (f) Incident-notification timing,
  content, and contact route for real data.
- **Why it matters:** without a DPA and a retention/deletion rule,
  no company can legally hand over real invoices — the pilot
  cannot start regardless of software readiness. All four
  documents are drafts, clearly marked, with no legal review.
  None should be shown to a customer as agreed terms until
  reviewed. Honest positions today: no DPA is in place with any
  subprocessor; no transfer assessment has been performed
  (Render: Oregon; Supabase: ap-southeast-1; Netlify: global CDN);
  no SOC 2 / ISO 27001 / pen test exists and none may be
  warranted. The audit log is append-only by trigger — a deletion
  request that reaches audit events cannot be honoured by editing
  the chain without destroying the evidence.
- **Options:** approve the drafts as the review basis (counsel
  rewrites) or reject/re-scope them; counsel or no counsel;
  retention figure per (c); tension option (i)/(ii)/(iii);
  subprocessor DPAs obtained or explicitly accepted; notification
  terms set per pilot agreement.
- **Recommended:** engage counsel (or a qualified adviser) for a
  review and rewrite; approve the drafts only as the review
  basis, never as agreed terms; leave the 7-year figure and the
  tension option to counsel's advice; require subprocessor DPAs
  (or explicit customer acceptance on advice) before real data.
- **Tradeoffs:** counsel costs time and possibly money (no fee is
  quoted anywhere — ask counsel, do not assume $0). Skipping
  review is faster and leaves the pilot legally exposed. The
  7-year placeholder is not a legal conclusion.
- **Cost:** $0 for the drafts. Counsel fees, if any, are a founder
  decision with a quoted fee — nothing is committed here.
- **Product impact:** none on code. The approved terms become the
  pilot agreement's data terms; the deletion procedure cannot
  promise a deletion the retention decision forbids.
- **Engineering follow-up:** record the approval (naming document
  + version + date) in `PLAN.md`; update the drafts to
  "APPROVED <date>" once approved; implement the approved
  deletion procedure's steps (founder-authorized deletions only,
  audit events preserved unless separately authorized).
- **Exact next step:** reply "engage counsel to review the four
  drafts" (or name your reviewer), plus your view on the 7-year
  figure and the tension option — or "leave both to counsel".
- **Reply with:** `FR-10: engage counsel to review the four drafts; 7-year figure and audit-vs-deletion tension left to counsel`.

### FR-11 — Price and paid-pilot commercial terms (D-04 / C-3)

- **What you must decide:** (a) The price: a paid-pilot fee (fixed
  fee, fixed term) and the recurring model it converts to.
  (b) The pilot's commercial terms: duration (4 weeks short /
  6–8 weeks standard, recommended / 12 weeks extended), what is
  included, success measures and acceptance thresholds (M-1–M-6),
  exit criteria, and the refund position (fees already paid are
  not refunded unless the pilot agreement says so — agreed
  before the pilot, not at the exit). (c) Whether a setup fee is
  charged (only if onboarding work is real and itemised — never
  a hidden fee).
- **Why it matters:** there is no price. By definition, there is
  no paying customer without one, and the ROI template cannot
  produce a number until a price exists. The team compared five
  pricing hypotheses and six models (flat per-organisation,
  per-invoice, per-exception, tiered, paid pilot, setup fee) —
  but naming a number is your call, ideally informed by the
  interviews in FR-13. Do not offer a free pilot to overcome an
  objection: pricing is your decision, and a free pilot removes
  the only honest signal of willingness to pay.
- **Options:** models — (i) paid pilot (fixed fee, fixed term),
  recommended for the first customer; conversion to (ii)
  per-organisation flat fee, recommended after the pilot, with
  tiers only once pilot data shows real volumes. Not recommended:
  per-exception pricing (the product earns more when the customer
  has more problems — structurally misaligned); per-invoice
  pricing before metering and counting are proven and agreed.
- **Recommended:** paid pilot at a founder-set fixed fee, then
  per-organisation flat fee on conversion; no per-exception
  pricing; setup fee only if itemised.
- **Tradeoffs:** a flat fee is predictable for the buyer and
  simple to sell, but a very small customer overpays relative to
  volume and a very large one underpays. Per-invoice scales with
  usage but charges for clean matches (no work saved) and invites
  counting disputes. Tiered needs volume data that does not exist
  yet. Discovery phases 1–4 (cost of the problem, what they pay
  today, budget, value anchors) come before naming the pilot fee.
- **Cost:** $0 to decide. The pilot fee itself is revenue, not
  spend — set by you after discovery, never invented on a call.
- **Product impact:** none on code. The price unblocks the pilot
  converting to paid, and the ROI template.
- **Engineering follow-up:** none, except: record the price and
  pilot terms per pilot in the pilot agreement; never publish a
  price list, rate card, or "starting at" figure from the
  analysis documents (their numbers are labelled hypothetical
  illustrations, never prices).
- **Exact next step:** after FR-13 discovery (or before, if you
  prefer), reply with the pilot fee, the duration, the recurring
  model, and the refund position.
- **Reply with:** `FR-11: paid pilot fee [amount], [4/6-8/12] weeks, converts to flat per-organisation fee; fees non-refundable unless the agreement says otherwise`.

### FR-12 — First target ERP (E-03 / C-6)

- **What you must decide:** which accounting/ERP system to
  connect to first — SAP, Oracle, Odoo, QuickBooks, Xero,
  Dynamics, or another — chosen from interview evidence (FR-13),
  never guessed.
- **Why it matters:** each system works differently, and building
  any real adapter first risks building the wrong one — the
  largest wasted engineering effort in the program. Posting stays
  mock-only (approvals produce a mock `draft_id`, not a real ERP
  draft) until a real adapter exists behind the existing
  interface, with sandbox contract tests and a reconciliation
  procedure.
- **Options:** any of the named systems (or another the interviews
  surface). The choice must cite the evidence behind it.
- **Recommended:** no recommendation until FR-13 returns evidence.
  Do not choose here.
- **Tradeoffs:** the most common system among prospects is the
  best first adapter; the easiest sandbox is the fastest to prove.
  Those two may not be the same system — say which criterion
  wins if they differ.
- **Cost:** $0 for the choice. Sandbox access and adapter effort
  (L–XL) follow the choice and need their own scoping.
- **Product impact:** none until built. The mock adapter stays
  until the real one is scoped, built, and contract-tested
  (replay, mismatch, timeout, reconcile).
- **Engineering follow-up:** after your choice: provider sandbox
  access; adapter behind the existing interface; sandbox contract
  tests; reconciliation procedure; no automatic reposting.
- **Exact next step:** reply with the system and the interview
  evidence behind it — after FR-13.
- **Reply with:** `FR-12: first ERP is [system], because [interview evidence]`.

### FR-13 — Lead the customer discovery interviews: 10 + 5 (E-01 / C-5)

- **What you must decide:** conduct the interviews yourself (you
  lead these personally; the team does not contact customers) —
  10 discovery interviews plus 5 follow-ups — and record the
  findings. This entry asks for your time and your network, not a
  yes/no on a document.
- **Why it matters:** zero interviews have happened; the evidence
  tracker is empty. Until they happen, every commercial claim
  stays a labelled guess: the price (FR-11 — what will they
  actually pay?), the first ERP (FR-12), and whether the
  product's weak spots even matter to buyers. Everything is
  prepared: interview guide, recruitment criteria (recruit R-1–R-7,
  do-not-recruit X-1–X-5), qualification scorecard (10 dimensions,
  0–3, out of 30; qualified is 24–30 with no disqualifier),
  workflow questionnaire, notes template, and the empty evidence
  tracker that stays empty until a real conversation happens.
- **Options:** (a) Run the 10 + 5 as prepared. (b) Run a smaller
  first batch (e.g. 3) and review. (c) Defer — commercial claims
  stay hypotheses.
- **Recommended:** (a), in order: recruit per the criteria, run
  the guide, score each prospect, record verbatim quotes and
  numbers in the notes template and the evidence tracker.
- **Tradeoffs:** your time is the cost; there is no substitute —
  nobody else can have these conversations for you. A smaller
  batch is faster but may not separate the hypotheses (five
  pricing hypotheses PH-1–PH-5 are tested in discovery).
- **Cost:** $0 money; your time.
- **Product impact:** none on code. The findings decide FR-11 and
  FR-12 and scope the pilot (FR-27).
- **Engineering follow-up:** none — the team records what you
  bring back (prospect IDs only, no invented evidence) and
  updates the scorecard's customer-validation area from it.
- **Exact next step:** reply with your first batch (names stay
  with you — the tracker records prospect IDs only) or "start
  with 3".
- **Reply with:** `FR-13: starting interviews, first batch of [10 / 3]`.

### FR-14 — Disposition of INV-2026-207 (D-06)

- **What you must decide:** the final disposition of the one live
  open exception: invoice INV-2026-207, USD 342,694.42,
  `CURRENCY_MISMATCH`, open since 2026-11-15. It cannot be
  approved under current rules, and the hosted financial-action
  hold covers it meanwhile.
- **Why it matters:** an undecided exception sits open on the
  hosted pilot indefinitely; every future audit of "open
  exceptions" must explain it; if a customer ever sees the pilot
  data, it looks like neglected work. It is untidy, not dangerous.
- **Options:** (a) Resolve it once the currency rules (FR-06)
  are set. (b) Close it as "will not fix" with a recorded reason.
  (c) Leave it open permanently as a standing test of the safety
  rules. (d) Defer explicitly to FR-06.
- **Recommended:** (a) or (d) — decide it under the FR-06 policy
  once set; do not close a real invoice as won't-fix without a
  policy to cite.
- **Tradeoffs:** (b) is cleanest for the audit trail but forecloses
  a real invoice. (c) is honest but permanent clutter. (a)/(d)
  keep it open until the policy exists.
- **Cost:** $0.
- **Product impact:** none — no live action on the invoice under
  any option. **Do not re-ask the live probe:** the live test on
  this invoice was declined 2026-11-19 (G-2 resolved, §3) and is
  not being re-asked; disposition is the only open question.
- **Engineering follow-up:** none, except recording the decision
  and reason in `PLAN.md` (and, for (b), the won't-fix reason on
  the record).
- **Exact next step:** reply "(a)", "(b)", "(c)", or
  "(d) defer to FR-06".
- **Reply with:** `FR-14: (d) defer to FR-06` (or your choice).

### FR-15 — "Rejection is final" semantics (FD-P0-1)

- **What you must decide:** approve the implemented behaviour, or
  the stricter alternative. Implemented (in `8dcb9a9` via P0's
  D-1/D-2 fixes): rejecting any exception flips the invoice to
  `rejected` and holds it there — a later approval of a remaining
  open exception is still recorded (audit-complete) but does not
  flip the invoice back to `approved`; posting re-verification
  refuses (403 `EXCEPTION_REJECTED`) when any exception is
  rejected. Stricter alternative: 409 on any decision for a
  terminal invoice's open exceptions.
- **Why it matters:** on the pre-fix code, a single approver could
  undo another approver's rejection — the invoice became payable
  again with no new approval of the rejected item and no marker.
  The implemented fix makes the refusal stick. The stricter
  alternative strands those open exceptions in the queue forever.
  Whichever you choose ships on the next merge; the decision must
  be recorded in the release package.
- **Options:** (a) Approve the implemented behaviour. (b) The
  stricter 409 alternative.
- **Recommended:** (a). It preserves the audit trail (the later
  decision is recorded, only the invoice-level outcome is held)
  and leaves no exception permanently undecidable.
- **Tradeoffs:** (a) leaves remaining exceptions decidable after
  a rejection — a reviewer must understand that the invoice
  outcome is held, not the decisions. (b) is simpler to explain
  ("terminal means terminal") at the cost of stranded queue items.
- **Cost:** $0. (a) is already implemented and tested (22
  adversarial tests; full API 336/3/0 on the P0 branch,
  346/3/0 on `8dcb9a9`). (b) would need a small change + re-test.
- **Product impact:** (a) is the behaviour in the candidate
  awaiting FR-02. (b) would change it before any merge.
- **Engineering follow-up:** record the decision in the release
  package; if (b), implement the 409 + re-run the affected tests.
- **Exact next step:** reply "(a) approve implemented behaviour"
  or "(b) stricter 409".
- **Reply with:** `FR-15: (a) approve implemented behaviour`.

### FR-16 — Session security architecture: SSR HttpOnly cookies vs revocation list vs accept the 1-hour window (FD-P0-2 / D-10 / K-1 / K-2)

- **What you must decide:** the architectural fix for the
  session-token exposure class — (a) a server-side JWT revocation
  list (sign-out instantly revokes issued tokens); (b) Supabase
  SSR with HttpOnly cookies (tokens never readable by JS); or
  (c) accept the risk with the 1-hour window documented.
- **Why it matters:** two known gaps, both documented not hidden.
  K-1: auth tokens are JS-readable cookies (`ap_token`,
  `SameSite=Lax`, session, not HttpOnly; the Supabase token holds
  the refresh token) — XSS can steal a live session. K-2: no
  token revocation — logout revokes the Supabase refresh token,
  but an already-issued access JWT (1 h Supabase hosted; 8 h
  stub, dev-only) still verifies until it expires; the API keeps
  no revocation list. A stolen token is usable for up to an hour
  with no kill switch. The interim F2 hardening (headers +
  Secure flag) mitigates but does not close the class.
- **Options:** (a) revocation list — storage, per-request lookup
  cost, cleanup. (b) SSR migration — middleware, cookie handling,
  E2E re-verification; also closes K-1. (c) Accept the 1 h window,
  documented. (a) and (b) can both be done, but that is two
  scoped changes, not one decision.
- **Recommended:** (b) SSR HttpOnly cookies as the scoped
  follow-up — it closes the larger class (JS-readable tokens)
  and the revocation gap becomes less urgent; revisit (a) after.
  If effort must be sequenced, (b) first.
- **Tradeoffs:** both (a) and (b) are L effort, design + E2E pass
  each. (c) costs nothing and leaves the exposure in place for
  the pilot — a customer security review will ask about it, and
  the honest answer is in `SECURITY_QUESTIONNAIRE_RESPONSES.md`.
- **Cost:** $0 now; L effort if approved.
- **Product impact:** none until implemented. After (b), sessions
  move to HttpOnly cookies; after (a), sign-out kills issued
  tokens immediately.
- **Engineering follow-up:** if approved, a scoped design + tests
  (revocation test: sign out → old token 401s; SSR test: no token
  in `document.cookie`, sign-out clears the HttpOnly cookie) +
  E2E re-verification. No broad auth rewrite without this
  decision.
- **Exact next step:** reply "(a)", "(b)", "(c)", or "(b) first,
  (a) later".
- **Reply with:** `FR-16: (b) SSR HttpOnly cookies`.

### FR-17 — Nonce-based CSP spike vs keep the interim CSP (FD-P0-3)

- **What you must decide:** approve the nonce-CSP spike (a scoped
  follow-up: middleware + `headers()` + Report-Only rollout +
  production-build E2E) or keep the interim CSP.
- **Why it matters:** the live production CSP (verified by curl
  2026-11-22 on Netlify deploy `6b01eda00da4112d6b93b5c8`) has no
  `unsafe-eval`, but keeps `script-src 'self' 'unsafe-inline'`
  (Next.js needs it for its own inline scripts without a nonce
  setup) and `connect-src` still lists `http://localhost:8000`
  (O-3 — a dev origin in a production policy). The interim policy
  pins `object-src`, `base-uri`, `frame-ancestors`, and exact
  `connect-src` origins, but does not stop XSS by itself. The
  nonce path is assessed feasible (per-request nonce in
  `middleware.ts`, `x-nonce` header, `script-src 'nonce-…' 'strict-dynamic'`,
  Report-Only first) — NOT implemented.
- **Options:** (a) Approve the spike. (b) Keep the interim CSP.
- **Recommended:** (a) as a spike (Report-Only first, so it cannot
  break the pilot), sequenced after FR-16 if both are approved —
  the two changes touch the same session/header surface.
- **Tradeoffs:** the spike costs a middleware + root-layout change
  and a production-build verification pass; reading the nonce with
  `headers()` opts every matched route out of static rendering
  (all pages dynamic). Keeping the interim CSP costs nothing and
  keeps `'unsafe-inline'`.
- **Cost:** $0 now; spike effort if approved.
- **Product impact:** none until implemented; Report-Only mode
  changes no enforcement.
- **Engineering follow-up:** if approved, a spike branch +
  production-build verification (`next build` + `next start` +
  full E2E); drop the `localhost:8000` origin in the same pass
  (O-3); record the spike outcome before any enforcement.
- **Exact next step:** reply "(a) approve the spike" or
  "(b) keep interim CSP".
- **Reply with:** `FR-17: (a) approve the nonce-CSP spike (Report-Only first)`.

### FR-18 — Password-reset and MFA scope (D-09)

- **What you must decide:** scope — password-reset flow yes or
  no; MFA required, optional, or not offered; and for whom
  (approvers, admins, clerks, all).
- **Why it matters:** no password-reset flow exists in code
  (verified by grep 2026-11-22 — no reset/MFA/TOTP code in
  `apps/api/src` or `apps/web`), despite an old architecture claim
  (removed in the docs overhaul). A pilot user who forgets a
  password has no self-service recovery — you must intervene via
  the Supabase dashboard. Accounts approving payments have only
  password + session-token protection. Supabase Auth supports
  both natively; the work is wiring + UI + email templates, not
  inventing auth. (Note the free-tier email limits for reset
  emails.)
- **Options:** reset flow — Supabase-native email link vs custom
  flow vs none. MFA — TOTP via Supabase, required for
  approvers/admins, optional for all, or not offered.
- **Recommended:** Supabase-native reset link for all users, and
  MFA required for approvers and admins, optional for clerks —
  approvers touch money, so they carry the stronger control.
- **Tradeoffs:** requiring MFA adds enrolment friction at pilot
  onboarding and a recovery path you must support (a locked-out
  approver blocks the queue). Optional MFA is weaker but
  frictionless. No reset flow keeps you as the single point of
  recovery.
- **Cost:** $0 now; M effort if approved.
- **Product impact:** none until implemented. After approval:
  reset journey + MFA enrol/verify pages.
- **Engineering follow-up:** scope note first (reset type, MFA
  options, email-sender implications); then implementation with
  E2E reset journey (request → link → new password → login) and
  MFA enrol + verify + reject-wrong-code tests. Supabase Auth
  config changes are dashboard, founder-only.
- **Exact next step:** reply "reset: yes (Supabase-native); MFA:
  required for approvers/admins, optional for clerks" (or your
  own scope).
- **Reply with:** `FR-18: reset yes (Supabase-native); MFA required for approvers/admins, optional for clerks`.

### FR-19 — Hosted session-expiry check (D-15 / G-4)

- **What you must decide:** perform the hosted session-expiry
  check yourself (in a real browser), or authorize an agent to
  run it in a DevTools-capable session you authorize. Either way,
  it needs your hands or your explicit authorization — the team
  cannot do it from its environment.
- **Why it matters:** sessions may never effectively expire on
  hosted (B-01, P0). Verified in a real browser before any
  real-data use. Local regression tests exist
  (`chore/session-expiry-test`, C-04, unmerged — see FR-03), but
  no hosted check has ever run. The cookie check and the CORS
  check (B-02, B-11) can ride in the same session.
- **Options:** (a) You run it: sign in → record token expiry →
  wait/force expiry → probe a protected route + the API → record
  results with timestamps. (b) You authorize an agent session to
  run it. (c) Defer — real-data use stays blocked.
- **Recommended:** (a) when the pilot is next in front of you —
  it is a 10-minute check with the step-by-step script the team
  will prepare; (b) is the fallback if your browser is not
  available.
- **Tradeoffs:** none material — the check is read-only and
  proves (or disproves) expiry. Deferring keeps G-4 open and
  blocks FR-27.
- **Cost:** $0; your time (or an authorized session).
- **Product impact:** none — the check observes, it does not
  change configuration.
- **Engineering follow-up:** prepare the step-by-step hosted check
  script as a doc under `docs/operations/`; record the check with
  timestamps; merge the 5 regression tests (C-04) into the next
  justified release.
- **Exact next step:** reply "(a) I will run it" or
  "(b) authorize an agent session", and when.
- **Reply with:** `FR-19: (a) I will run the hosted session-expiry check`.

### FR-20 — GitHub 2FA by 2026-12-08 (D-12 / C-8)

- **What you must decide:** enable two-factor authentication on
  your GitHub account (`riphahsahiwal` — the account that owns the
  repo, merged the monitoring workflow, and approves every
  release). Only you can do this — your account, your device.
  The team cannot do it and must never be asked for, or handle,
  your password, recovery codes, or authenticator secrets.
- **Why it matters:** the account that can merge code, run
  deployments, and read configuration has only a password
  protecting it. A compromised account is a compromised repo, CI,
  and deployment pipeline. 2FA is the cheapest control on that
  risk, and it costs $0. Deadline **2026-12-08**.
- **Options:** (a) Enable with an authenticator app (preferred)
  or a security key; save the recovery codes offline (password
  manager / secure store — never in the repo, a document, or
  chat); confirm the notification email is one you read; verify
  a login still works afterwards. (b) Do not enable — record the
  gate still open and the reason; do not silently drop the item.
- **Recommended:** (a), before the deadline. SMS is the weakest
  option — avoid it if an authenticator app is available.
- **Tradeoffs:** a few minutes of your time and a recovery-code
  discipline. If the codes and the authenticator are both lost,
  recovery is a GitHub-support process, not something the team
  can help with. Enabling 2FA does not back anything up, fix
  monitoring lateness, or authorize real-data use.
- **Cost:** $0.
- **Product impact:** none on the product. The repo and pipeline
  gain their cheapest account-takeover control.
- **Engineering follow-up:** none — record one line in `PLAN.md`
  (date enabled, method used, recovery codes stored — no codes,
  no secrets in the record). Do not sign out of any other
  platform account to test this (standing sessions rule).
- **Exact next step:** enable it, then reply with the date and
  method.
- **Reply with:** `FR-20: 2FA enabled [date], authenticator app, recovery codes stored offline`.

### FR-21 — Confirm Netlify / Render / Supabase notification settings (D-14 / C-7)

- **What you must decide:** confirm (or change) the alert settings
  on each dashboard yourself — the team cannot confirm dashboard
  settings from here and must not claim they are on.
- **Why it matters:** only GitHub's failure emails are confirmed
  working (verified 2026-11-18). A failed deploy, a down database,
  or a usage-limit warning on Netlify, Render, or Supabase could
  go unnoticed until a user reports it. The monitoring workflow
  only probes `/health` + login — it does not cover platform
  events.
- **Options:** per platform — Netlify (`payablefix` site: deploy
  success + failure notifications to your email); Render
  (`payablefix` service: failed-deploys + service-suspension
  notifications); Supabase (project `ap-invoice-pilot`:
  inactivity-pause warnings + usage alerts). Confirm each, or
  record that the free tier does not offer it and the consequence.
  Do not enable notifications for the old failed service
  `ap-invoice-api` (FR-23).
- **Recommended:** enable all three to the same email you use for
  GitHub, so failure mail does not scatter across inboxes; the
  Supabase pause warning is the most valuable (a pause warning
  also signals the probes have stopped).
- **Tradeoffs:** a few minutes across three dashboards. A
  notification that never fires is not proof the system is
  healthy — the weekly manual checks stay.
- **Cost:** $0.
- **Product impact:** none — settings only. The founder hears
  about failures from the platform instead of discovering them a
  week later.
- **Engineering follow-up:** none — record one line per platform
  (setting, date confirmed, email it goes to) in `PLAN.md` or in
  `NOTIFICATION_SETTINGS.md`, updated by your confirmation.
  Never record a setting as "on" until you have confirmed it.
- **Exact next step:** reply with one line per platform.
- **Reply with:** `FR-21: Netlify on [date], Render on [date], Supabase on [date] — all to [email]`.

### FR-22 — Monitoring-schedule remedy (D-11 / C-9 / E-07)

- **What you must decide:** choose the remedy for the scheduled
  monitor running late or not at all, and apply or approve it:
  (a) re-save the schedule file (`.github/workflows/monitoring.yml`)
  via a PR — needs your merge approval (no content change;
  re-saving re-registers the schedule); or (b) toggle the workflow
  off and on in the Actions tab — your step. Then a 1-week
  adherence log (next 6–12 slots) to judge whether it worked.
- **Why it matters:** the automated health check is supposed to run
  every 6 hours (17 */6 UTC) but often runs late or not at all —
  GitHub's scheduler is best-effort. As of 2026-11-20: the 06:17
  UTC slot was the 5th miss; of the last 6 slots, 4 missed and 2
  fired late and passed. A missed slot is not an outage — it is a
  gap in coverage — but a gap that coincides with an outage means
  nobody is told. Until the schedule is reliable or the fallback
  is formalized, "monitored" is overstated. Detection window is
  up to 6 hours even when it works; there is no paging, SMS, or
  on-call — you are the whole escalation path.
- **Options:** (a) PR re-save. (b) Actions toggle. (c) Accept
  best-effort + manual fallback (manual dispatch: Actions →
  "Monitoring (6-hourly probe)" → Run workflow; or the manual
  checks in `HEALTH_CHECK_RUNBOOK.md`). (d) Direct an external-cron
  alternative (E-07 — no code change can make GitHub's scheduler
  reliable).
- **Recommended:** (b) first (immediate, your step, no code) —
  if the pattern continues, (a); record the 1-week log either way.
  Do not "catch up" by firing the workflow repeatedly (burns
  minutes, wakes Render, risks the login rate limit).
- **Tradeoffs:** (a) needs a PR + merge; (b) is instant but the
  same lateness may recur — GitHub may simply be best-effort here.
  (d) is the only option that removes the dependence, at the cost
  of a new dependency to run.
- **Cost:** $0 (~240 GitHub Actions minutes/month, well under the
  2,000-minute free allowance; ~30 Render instance-hours/month of
  the 750-hour allowance).
- **Product impact:** none on the product — monitoring only.
  GitHub disables scheduled workflows after 60 days without repo
  activity; any push re-enables the schedule.
- **Engineering follow-up:** prepare the re-save PR if (a) is
  chosen; record each missed/late slot + fallback used + result
  (one line in `PLAN.md`); run the 1-week adherence observation
  after the remedy.
- **Exact next step:** reply "(b) toggle applied [date]" or
  "(a) prepare the re-save PR".
- **Reply with:** `FR-22: (b) toggle applied [date]; 1-week log running`.

### FR-23 — Fate of the old failed Render service `ap-invoice-api` (D-13 / C-10)

- **What you must decide:** delete the failed old Render service
  `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`), or keep it (and
  why). The live API is the separate service `payablefix`
  (`srv-dbt2h6mi0phs73egp68g`), Free, Oregon, Auto-Deploy Off,
  live deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f`.
- **Why it matters:** the old service is failed, not running, and
  serves no traffic — but its name still appears in the deployment
  docs and `render.yaml` still references it (stale: it also says
  the frontend runs on Vercel; it runs on Netlify). A stale failed
  service invites a misdirected redeploy and confuses every future
  operator. It is not a rollback target (those are the known-good
  deploys of `payablefix`).
- **Options:** (a) Delete it — after two checks: (1) nothing
  points at it as a live dependency (no dashboard, document,
  script, workflow, or env var references its ID or an
  `ap-invoice-api.onrender.com` URL as live); (2) no data lives
  only in it (no env-var value, log, or deploy artifact that
  exists nowhere else and is still needed — copy it to your secure
  store first, never into chat or a document). (b) Keep it, with
  a recorded reason and review date.
- **Recommended:** (a) delete after the two checks.
- **Tradeoffs:** deleting is irreversible for that service object,
  but it runs nothing and holds no unique value once the checks
  pass. Keeping costs nothing and keeps the confusion risk;
  "kept by default because nobody decided" is not a decision —
  the gate stays open until you decide either way.
- **Cost:** $0.
- **Product impact:** none — the live service is untouched.
  Verify afterwards: the service is gone, `payablefix` is
  untouched, `/health` still returns ok.
- **Engineering follow-up:** none by the team (Render dashboard,
  founder-only). Record the deletion (or the keep + reason +
  review date) in `PLAN.md` and close gate C-10. Do not rewrite
  history: launch/phase reports that mention `ap-invoice-api`
  remain as records.
- **Exact next step:** confirm the two checks, then delete in the
  dashboard (confirm the service ID before confirming — deleting
  the live `payablefix` service by mistake would be a SEV-1
  outage with no backup to restore from).
- **Reply with:** `FR-23: delete ap-invoice-api after checks 1+2 confirmed` (or `FR-23: keep, reason [reason], review [date]`).

### FR-24 — Coverage-gate policy (stages 2–3) + DOCS S-01 + DOCS S-09

- **What you must decide:** three sub-decisions. (a) Coverage
  floor policy: Stage 2 warn-only (API ≥ 85%, web app/lib/
  components statements ≥ 80%, per-module floors on
  `exceptions.py` / `invoices.py` / `audit_log.py`) and Stage 3
  fail CI — adopt, change the floors, or decline. (b) S-01:
  authorize moving the hardcoded superuser password literal out
  of the tracked repo into `.env` (touches `db-start.sh`,
  `db-migrate.sh`, Makefile, recovery docs), or accept it as
  local-only. (c) S-09: authorize validating the fresh-cluster
  `initdb` scratch procedure and writing it into `SETUP.md`, or
  accept the gap.
- **Why it matters:** (a) coverage is 89% API (3,039 stmts, 275
  missed) and 79.88/73.38/65.61 web — but flat across the program
  (suite grew 274 → 317 tests, total flat at 89%) with no gate,
  so it decays unnoticed and the figures go stale; the lowest
  module is `integrations/erp` at 61%. (b) A credential literal
  sits in the tracked repo (local-only cluster) — the only
  credential-shaped value in the repo. (c) A new developer cannot
  set up from the docs alone on a fresh machine.
- **Options:** (a) adopt the floors as stated / change them /
  decline. (b) Move the literal to `.env` / accept local-only.
  (c) Validate + document / accept the gap.
- **Recommended:** (a) adopt Stage 2 warn-only now, Stage 3 fail
  CI once a CI run proves it fails below the floor and passes at
  it; (b) move the literal to `.env` (cheap, removes the only
  tracked credential); (c) validate + document (a new developer's
  first hour is worth the effort).
- **Tradeoffs:** a failing gate blocks merges that drop coverage
  — that is the point, but it needs the proving CI run first.
  Moving the literal touches startup scripts and needs the
  recovery path re-verified.
- **Cost:** $0.
- **Product impact:** none on the running product (CI + docs +
  local scripts only).
- **Engineering follow-up:** implement `fail_under` + CI step +
  narrowed web include; prove fail-below / pass-at in CI; move
  the literal + update scripts/docs + re-verify recovery;
  validate the `initdb` procedure and write it into `SETUP.md`
  (or record the accepted gap).
- **Exact next step:** reply with one line per sub-decision.
- **Reply with:** `FR-24: (a) adopt stages 2-3 as stated; (b) move literal to .env; (c) validate + document initdb`.

- **Update (Final 21% — P10, 2026-11-23): (a) floors RE-CALIBRATED by Phase 8** (`docs/project/PHASE8_CI_COVERAGE_REPORT.md` §9.4–§9.5, fresh measurement on Candidate A `d17a9c7`: API 91.0% statements, web 84.3% app-only). The floors stated above (API ≥ 85%, per-module floors on `exceptions.py` / `invoices.py` / `audit_log.py`) are superseded as a proposal: Stage 2 warn when API statements < 90%, web app-only statements < 80%, or any security-critical file drops vs the previous release; Stage 3 block when API statements < 90% or web app-only statements < 80%. Per-file floors are NOT recommended — `supabase_auth.py` (76.7%) and `integrations/erp.py` (70.0%) would fail any uniform per-file bar today, and the fix is targeted tests, not a bar the tree cannot meet. **Stage 1 (report-only) is IMPLEMENTED** on `work/21pct-p10-code`: CI `api` job runs `pytest --cov` and uploads `coverage.xml`, CI `web` job runs `vitest --coverage` and uploads `coverage-final.json` (7-day retention), `permissions: contents: read` added to `ci.yml`, `pytest-cov` added to dev dependencies. No `--cov-fail-under` anywhere — the numbers cannot fail a run. Stages 2–3 still need this decision; until then Stage 1 applies. (b) and (c) unchanged — S-01 literal still present (re-verified by Phase 6: `scripts/db-start.sh:8`, `scripts/db-migrate.sh:8`), S-09 procedure still unvalidated.

### FR-25 — P1 reliability follow-ups: R1 ownership, R3 design, R5 gate — CLOSED (Final 24%)

- **Status: CLOSED, no founder reply needed.** All three items finished as engineering in this program: (a) R1 closed as NOT REPRODUCED / likely false finding (coordinator decision, 30 attempts, pre-existing FOR UPDATE guard + posting re-check pin; test c1d8eb9); (b) R3 pool-starvation restructure done (180c713: release the DB connection + audit lock during extraction; test green); (c) R5 `render.yaml` gate done (bddb947: blueprint corrected + gate test 2 passed; `render-blueprint` job drafted on Candidate B). R2 and R4 were already agent-owned and are also done (C-15, C-08). This entry is kept as the record; do not re-ask it.

- **What you must decide:** (a) R1 fix ownership: assign the
  invoice-row lock fix in `decide_exception` (P0's file,
  `services/exceptions.py`) — who fixes it, and when. (b) R3
  design review: approve restructuring the upload so the pooled
  connection is released during extraction (plus a
  `statement_timeout` in the same restructure), or direct a
  different remedy. (c) R5: provide a Render-access validation
  route for `render.yaml` (a gate that runs — CI or a founder
  check), or accept that no gate exists.
- **Why it matters:** (a) R1 (Medium): concurrent approve + reject
  on different exceptions of one invoice can end `approved`
  despite a rejection — needs two approvers at the same moment;
  the probe did not reproduce it, but the code trace shows the
  invoice row is not locked. (b) R3 (Medium): demonstrated by
  probe — 5 concurrent uploads starve the 5-connection pool and
  block every other request including `/health`. (c) R5 (Low): a
  bad `render.yaml` value breaks the deploy with no gate catching
  it — and `render.yaml` is already stale (FR-23).
- **Options:** (a) assign to the owner of `services/exceptions.py`
  (P0's file) with a deterministic concurrency test as
  acceptance. (b) Approve the R3 restructure design, or direct an
  alternative (e.g. raise the pool size — say so explicitly; it
  treats the symptom). (c) Provide a validation route, or accept
  no gate.
- **Recommended:** (a) assign now, test must reproduce the race
  deterministically; (b) approve the restructure design (release
  the connection during extraction) + `statement_timeout`; (c)
  accept no automated gate for now, with a founder check of
  `render.yaml` at each release — revisit if a bad value ever
  ships.
- **Tradeoffs:** R1's fix touches the decision path — it needs the
  concurrency test, not just a code change. R3's restructure is
  the only remedy that removes the starvation; raising the pool
  moves the cliff. R5's validation needs Render access the team
  does not have.
- **Cost:** $0.
- **Product impact:** (a) closes a real race in the decision path.
  (b) stops uploads from blocking health checks. (c) none until
  a bad value ships.
- **Engineering follow-up:** R1 fix + deterministic concurrency
  test; R3 restructure + probe re-run showing the 6th request no
  longer 500s; R5 founder check at release (or the validation
  step, if provided).
- **Exact next step:** reply with the R1 owner, the R3 design
  verdict, and the R5 verdict.
- **Reply with:** `FR-25: R1 owner [name]; R3 restructure approved; R5 accept no gate, founder checks render.yaml at release`.
- **Note:** R2 (upload buffering — chunked read / Content-Length
  pre-check) and R4 (422 envelope — `RequestValidationError`
  handler in `main.py`) need no founder decision; they are
  agent-owned engineering follow-ups, recorded in §6 so they are
  not re-asked as founder items.

### FR-26 — Hosted OCR deployment option (E-05)

- **What you must decide:** pick a deployment option for OCR on
  hosted: (a) accept text-layer-only hosted (scanned invoices
  extract nothing — the demo cannot show OCR quality to a
  prospect with paper scans); (b) a separate OCR worker; (c) a
  paid Render tier; (d) an OCR API.
- **Why it matters:** OCR quality is proven locally (Tesseract
  34/34, fields 0.903; RapidOCR 17/17 variant-1, fields 0.941;
  0 false auto-approvals both engines) — but hosted OCR is
  disabled. A scanned invoice uploaded to the pilot extracts
  nothing. **Update (Final 24%):** the eval residuals are now
  RESOLVED (N-07: RapidOCR variant-2 run, Tesseract
  `layout_standard-2` re-run, header fixed; V1 200/200 perfect,
  RW RapidOCR recall 1.0, 0 false auto-approvals both engines +
  variant-2), and the memory evidence is CORRECTED (E-05:
  Tesseract ~139–150 MB — it FITS the 512 MB Render free tier,
  so a Tesseract-on-free-tier option is now plausible and should
  be weighed against (a)–(d); RapidOCR ~652 MB floor does not
  fit). The decision itself — pick an option — is unchanged.
- **Options:** (a)–(d) above.
- **Recommended:** (a) for the first pilot (text-layer-only,
  stated honestly in the sales package) — the pilot's invoices
  can be required to be text PDFs; revisit (b)/(c)/(d) when a
  prospect's scans demand it. Do not pick (c)/(d) without a
  price, which needs your approval (FR-04 pattern — no spend by
  deciding).
- **Tradeoffs:** (a) is free and honest but narrows the pilot.
  (b) is engineering effort without a new bill. (c)/(d) cost
  money or a new dependency, and need scoping before any number
  is quoted.
- **Cost:** $0 for (a)/(b); (c)/(d) paid — not authorized here.
- **Product impact:** (a) keeps hosted OCR off; the demo and
  pilot use text PDFs. Any other option changes the deployment.
- **Engineering follow-up:** acceptance — hosted OCR smoke: one
  scanned synthetic invoice, recall spot-check — once the chosen
  option is implemented.
- **Exact next step:** reply "(a)", "(b)", "(c)", or "(d)".
- **Reply with:** `FR-26: (a) text-layer-only hosted for the first pilot`.

### FR-27 — Real-data onboarding criteria + real-invoice validation protocol (E-08)

- **What you must decide:** approve the real-data onboarding
  checklist as the gate for the first real invoice — the full
  permission ladder, in order — and the real-invoice validation
  protocol (consent, anonymization, labelled spot-check set) to
  run on the pilot's first N invoices.
- **Why it matters:** this is the checklist that turns "the
  software is 79% complete" into "it may touch a real invoice".
  Every quality number today is synthetic-fixture-only; real
  invoices will be messier. The ladder (from
  `COMPLETION_SCORECARD.md` "Readiness is not permission") is:
  (1) OPEN-1 ruled — DONE (§3); (2) release approved (FR-02,
  FR-03) and merged; (3) deployment + hosted verification
  (Render first, then Netlify; production smoke checks pass);
  (4) recovery gate met (FR-01 + FR-04 — binary; until met,
  real-data readiness is effectively 0); (5) hosted
  session-expiry verified (FR-19); (6) currency policy +
  credit-note workflow specified (FR-06, FR-07, FR-08);
  (7) pilot terms agreed (FR-10) and price set (FR-11);
  (8) first ERP chosen (FR-12); (9) hosted hold lifted (FR-05).
  The pilot itself is: one company, one approver, up to two
  clerks, four weeks (standard 6–8 weeks per
  `PAID_PILOT_PREPARATION.md` §3 if the prospect's month-end
  must be covered), mock ERP unless a real one is agreed, no
  payment execution, no auto-approval. The validation protocol
  (E-08) measures recall / false-auto-approval on the pilot's
  first real invoices against a labelled spot-check set — it
  must be drafted before the pilot, not improvised on real data.
- **Options:** (a) Approve the ladder as stated (all nine rungs
  in order, no rung skippable without a recorded exception you
  name). (b) Amend it (name the rung and the change). (c) Add a
  protocol detail (how many invoices in the first spot-check set,
  who labels them, what anonymization is applied before any
  invoice leaves the customer's system).
- **Recommended:** (a), plus a first spot-check set of the
  pilot's first 20 real invoices, labelled by the customer's
  approver, with no invoice text leaving the system (extraction
  runs in the pilot tenant; only counts and reason codes are
  reported out).
- **Tradeoffs:** the ladder is strict by design — skipping a rung
  (e.g. real data before the backup drill) trades the one
  protection that cannot be rebuilt after a loss. The protocol
  costs the customer's approver labelling time; without it, real
  quality is unmeasured.
- **Cost:** $0.
- **Product impact:** none until the ladder is walked. After it,
  the first real invoice can be accepted — in its own tenant
  (never reuse the two pilot-user demo tenant for a customer),
  with RLS verified for the new tenant before data loads.
- **Engineering follow-up:** draft the validation protocol
  (consent, anonymization, labelled spot-check set) for your
  approval before the pilot; run the onboarding checklist
  (`ONBOARDING_CHECKLIST.md` Parts A–F) at pilot start; verify
  the audit chain weekly for the pilot tenant.
- **Exact next step:** reply "(a) approve the ladder as stated"
  (or your amendments) + the spot-check size.
- **Reply with:** `FR-27: (a) approve the ladder as stated; first spot-check set 20 invoices`.

### FR-28 — Security-disclosure contact route (approve before publishing)

- **What you must decide:** approve the security-disclosure contact
  route in the draft `SECURITY_DISCLOSURE_PROCESS.md` before it is
  published anywhere — who receives disclosures, and how.
- **Why it matters:** the disclosure process is a draft: proposed
  contact route, no bounty, no response-time promise, no pen test.
  Publishing a contact route that goes nowhere (or to the wrong
  person) is worse than publishing none — a researcher who reports
  a real issue and hears nothing will disclose elsewhere.
- **Options:** (a) Approve the proposed route as written. (b) Name
  a different route. (c) Do not publish a disclosure process yet.
- **Recommended:** (c) until the first pilot — the product has no
  public security contact surface yet, and a published route is a
  commitment to respond. Revisit at pilot time.
- **Tradeoffs:** (c) leaves no public route; a researcher has no
  channel. (a)/(b) create a response obligation with no
  response-time promise — which is honest but thin.
- **Cost:** $0.
- **Product impact:** none.
- **Engineering follow-up:** if approved, publish the route as
  specified; record the approval in `PLAN.md`.
- **Exact next step:** reply "(a)", "(b) [route]", or "(c)".
- **Reply with:** `FR-28: (c) do not publish a disclosure process yet`.

### FR-29 — Explainer checkpoint: fix the doc or build the review step (C-14)

- **What you must decide:** (a) correct the architecture doc where
  it disagrees with the product about explanations, or (b) build a
  real explanation-review step (a pending-explanation state that
  is tested).
- **Why it matters:** the architecture documentation and the
  product disagree about how explanations are reviewed — one of
  them is wrong, and a first customer's technical reviewer will
  find the disagreement. The product rule is fixed: AI reads and
  explains; deterministic code decides; humans approve; the LLM
  never decides approval, amounts, or permissions and has no
  write tools.
- **Options:** (a) or (b) above.
- **Recommended:** (a) — correct the doc. A review step is a
  product change for a documentation disagreement; build it only
  if a customer asks for explanation review as a feature.
- **Tradeoffs:** (a) is a doc fix. (b) adds a state machine and
  tests for a gap that may be purely documentary.
- **Cost:** $0.
- **Product impact:** (a) none on code. (b) adds a
  pending-explanation state.
- **Engineering follow-up:** (a) the focused doc correction; (b)
  the review step with tests (pending-explanation state tested).
- **Exact next step:** reply "(a)" or "(b)".
- **Reply with:** `FR-29: (a) correct the architecture doc`.

### FR-30 — Idempotency-key retention & retry policy for ERP posting (N-06 / O-1)

- **What you must decide:** how long an idempotency key stays replayable, what happens when a real provider's key expires while ours does not, and how a retry reuses the stored key — for ERP posting (and, by extension, any future idempotent operation).
- **Why it matters:** keys are ALREADY persisted in `erp_postings` (unique `(tenant_id, idempotency_key)` + stored result payload; verified by Phase 7 — a replay returns the stored draft and never double-posts). No retention or expiry rule exists: posting rows (and therefore keys) are kept indefinitely. The web UI mints a fresh random UUID per click and has no "Retry posting" action that reuses the stored key, so a UI retry today is a fresh key (safe, but the failed row is not reused).
- **Options:** (1) **(Recommended) Keep keys in `erp_postings`, add policy only:** keys replayable indefinitely until a retention rule is set; no new table. Add a "Retry posting" UI action that reuses the stored key. Cost $0. (2) Dedicated `idempotency_keys` table with `expires_at`: keys replayable for a fixed window (e.g. 30/90 days, to be named in the decision), then expired; a replay after expiry is refused and the operator posts with a fresh key after reconciling via `get_draft_status`. Needs a migration, RLS, tests, and an expiry/retention job. Cost $0 (local work). (3) Client-held keys only (no server persistence): REJECTED — a lost key cannot be replayed and the ambiguous provider-committed/local-not-committed case can double-post.
- **Recommended:** Option 1 now; revisit Option 2 when a specific customer + provider is selected, with the window set from that provider's documented key lifetime.
- **Tradeoffs:** Option 1 keeps the verified guarantee (one row per key, replay never double-posts) and defers the expiry question until a real provider is chosen. Its risk is unbounded retention, and a provider that expires keys earlier than we do could accept a "fresh" post we believe is a replay. Option 2 bounds retention and gives the operator a clean rule, but adds a second source of truth that can diverge from the posting row, and its window cannot be chosen sensibly until a provider is selected.
- **Cost:** $0 for the decision; Option 1's UI action is engineering effort after the decision.
- **Product impact:** none until implemented; the current behaviour (keys persist indefinitely, UI mints fresh keys) stays.
- **Engineering follow-up:** Option 1: add the UI "Retry posting" action (reuses the stored key); record the retention question as open for the first real provider; no migration. Option 2: build the table + migration + RLS + expiry handling before any real posting. Deciding neither leaves the UI retry gap and indefinite retention open — both recorded as known gaps, not blockers for the mock.
- **Exact next step:** reply with one line.
- **Reply with:** `FR-P7-01: approve Option 1 — keys stay in erp_postings, no new table; add UI Retry-posting action reusing the stored key; retention window decided at first real provider selection.`

### FR-31 — Vendor-consistency leg in matching: compare the invoice's vendor to the PO's vendor (N-09)

- **What you must decide:** whether the deterministic matcher gains a fifth leg — a vendor-consistency check comparing `invoice.vendor_id` to the matched PO's `vendor_id` (new reason code, e.g. `VENDOR_MISMATCH`, raised when both are known and differ) — or whether the current four legs stand.
- **Why it matters:** Phase 6's six-check review of the OCR PO-number repair (`docs/project/21PCT_P6_SECURITY.md` §6) found the matcher has NO vendor-vs-PO check (`domain/matching.py` mentions `vendor_id` only where it records the invoice vendor and the PO vendor; the two are never compared). That widens the wrong-PO conjunction slightly: a PO number repaired from `P0-` to `PO-` that happens to match a real PO of a different vendor can clear if the other four legs agree, and the invoice then reserves quantity on the wrong PO's lines.
- **Options:** (a) Add the leg: both-known-and-differ raises a mismatch finding (invoice goes to exception review, never `clear`). (b) Decline: keep four legs; the residual is bounded by the repair's exact-lookup + all-legs-agree conjunction and by the absence of auto-approval (a wrong-PO clear alone cannot post a draft — posting needs human approval).
- **Recommended:** (b) for now — decline the leg for the first pilot; revisit if real-invoice validation (E-08) shows vendor/PO mismatches in practice. The wrong-PO scenario the leg guards requires a genuine external `P0-YYYY-NNNN` PO reference on a real document PLUS a `PO-YYYY-NNNN` PO with the same year+sequence in the tenant PLUS all four legs agreeing — and in the pilot, POs are system-issued `PO-…` only, so the first condition cannot arise from system data.
- **Tradeoffs:** (a) is a matching-behaviour change: it needs a full eval re-run (RW + V1) because every measured number (overbilling recall 1.0, 0 false auto-approvals) was measured WITHOUT a vendor leg, and it can newly flag invoices whose vendor is legitimately different from the PO vendor (e.g. group purchasing, vendor renames) — the false-exception rate is unmeasured. (b) accepts the bounded residual above.
- **Cost:** $0 for the decision; (a) is engineering + eval effort after the decision.
- **Product impact:** (b) none. (a) changes match outcomes — some invoices that clear today would go to exception review.
- **Engineering follow-up:** (a) implement the leg + reason code + tests, then re-run the full eval (RW + V1) and record the deltas before any release claim.
- **Exact next step:** reply "(a)" or "(b)".
- **Reply with:** `FR-31: (b) decline the vendor leg for the first pilot; revisit on real-invoice evidence`.

### FR-32 — Surface the repaired-PO signal in match evidence (N-10)

- **What you must decide:** whether a repaired PO number is surfaced in the match evidence (e.g. a `po_number_repaired` flag, or the `po_number` field confidence, on the exception/invoice detail) so a reviewer can tell a repaired-PO clear from a verbatim-PO clear — or whether the signal stays in the extraction record only.
- **Why it matters:** the OCR repair (`P0-YYYY-NNNN` → `PO-YYYY-NNNN`, extraction only, FALLBACK confidence 0.85) is recorded, but nothing in the match outcome distinguishes a repaired-PO clear from a verbatim one: `po_number` is NOT in the confidence gate's required set (`domain/matching.py` `_check_confidence`), 0.85 is above the 0.70 threshold anyway, and `confidence_min` is write-only. A reviewer looking at a `clear` invoice cannot see that its PO link was repaired.
- **Options:** (a) Surface it: plumb a repaired flag (or the PO field confidence) from extraction through match inputs into the match evidence shown on the invoice detail. Display-only — no decision changes. (b) Leave it: the signal stays recoverable in `extraction_runs.raw_output` (`field_confidence["po_number"] == 0.85`, `field_bbox["po_number"]` points at the printed misread token), surfaced on the invoice detail already.
- **Recommended:** (b) for now — the signal is already preserved and recoverable where a reviewer looks (the extraction record on the invoice detail); a match-evidence flag is reviewer-visibility polish, not a safety gap.
- **Tradeoffs:** (a) touches extraction → services → matching evidence → web display + tests, for visibility only. (b) costs nothing but leaves the match evidence silent about the repair.
- **Cost:** $0 for the decision; (a) is engineering effort after the decision.
- **Product impact:** (b) none. (a) display-only.
- **Engineering follow-up:** (a) implement the flag + tests (no match-outcome change; the flag must never affect a decision).
- **Exact next step:** reply "(a)" or "(b)".
- **Reply with:** `FR-32: (b) leave the repaired-PO signal in the extraction record only`.

---

## §3 — Decided (do not re-ask)

| # | Decision | Ruling | Evidence |
|---|---|---|---|
| D-01 | OPEN-1: approved-invoice correction semantics | **DECIDED 2026-11-22 — Option A: approved invoices are TERMINAL for direct corrections.** Corrections and rematching of approved invoices return a controlled 409 (`INVOICE_TERMINAL`); figures, approval, and audit trail stay exactly as they were; no Admin bypass. Corrections still work for unapproved invoices. Implemented on `rc/27pct-code-candidate-a` @ `8dcb9a9` (full `8dcb9a9cd210f3d0b760b20c09ec69ace02152c1`); full battery green (API 346/3/0, web 137/137, E2E 46/46, Docker green); 9-path mutation audit; ADR-0008. The (b) alternative (correctable with re-approval) is recorded as rejected in ADR-0008. The FUTURE workflow is FR-09 — a new decision, not a re-ask. | `FOUNDER_ACTION_PLAN.md` §1/§11; `REMAINING_GATES.md` OPEN-1; `FINAL_RELEASE_CANDIDATE_PACKAGE.md` Candidate 1A; `docs/adr/0008-approved-invoices-terminal.md` |
| D-02 | Live probe of INV-2026-207 | **DECIDED 2026-11-19 — live probe DECLINED.** Evidence instead: safe local reproduction with the exact hosted figures (403 for approver + admin) + read-only hosted inspection (still open/undecided, denominators unchanged). Do not re-ask the probe. The *disposition* of the invoice is still open — FR-14. | `REMAINING_GATES.md` G-2; `FOUNDER_ACTION_PLAN.md` §8/§11 |
| D-03 | GitHub upgrade for branch protection (D-08) | **DECIDED 2026-11-21 — upgrade DECLINED** (in the release approval). Branch protection / blocking required checks are unavailable on a free private repo (403). The procedural substitute is in force and worked for RC-2/RC-3: every release package must cite its check results. Revisit only if you re-open it (public repo vs Pro upgrade). | `REMAINING_GATES.md` M-6; `GAP_MATRIX_27_PERCENT.md` D-08; `FOUNDER_ACTION_PLAN.md` §11 |
| D-04 | Hosted financial-action hold | **DECIDED — hold is IN FORCE.** It is lifted only by your explicit statement, after verification (FR-05) — not by any percentage, battery, or merge. G-1 passed 2026-11-19; the hold did not lift with it. | `REMAINING_GATES.md` G-5; `FOUNDER_ACTION_PLAN.md` §11 |
| D-05 | `docs/validation-kit` branch | **DECIDED — stays unmerged.** The kit is used from its branch. Not a release candidate; do not merge it as part of FR-03. | `REMAINING_GATES.md` ("What is NOT a gate") |

---

## §4 — Duplicates merged into this register

| Source items | Merged into | Reason |
|---|---|---|
| D-03 (GAP) = C-1 + C-2 (gates) = policy-paper decisions 1–8 = FD-P0-4 | FR-06 (currency/FX + limits + multi-tax), FR-07 (credit/debit notes), FR-08 (remaining 5 policy decisions) | One GAP item covered three decision areas; split by answerability, not duplicated |
| D-10 (GAP) = FD-P0-2 = K-1 + K-2 (P0 audit) | FR-16 | Same session-token exposure class, one architecture decision |
| D-11 (GAP) = C-9 (gates) = E-07 (GitHub schedule reliability) | FR-22 | Same monitoring remedy, three labels |
| D-14 (GAP) = C-7 (gates) | FR-21 | Same notification confirmation |
| D-13 (GAP) = C-10 (gates) | FR-23 | Same old-service fate |
| D-12 (GAP) = C-8 (gates) | FR-20 | Same 2FA item |
| D-16 (GAP) = E-06 (scratch slot) | FR-04 (with FR-01 as its dependent) | Same slot/Pro question; kept separate from FR-01 because it is a spend decision |
| D-02 (GAP) = G-3 (gates) | FR-01 (recovery acceptance criteria folded in from `RECOVERY_SPEC.md` §5 + `RESTORE_VERIFICATION.md`) | Same backup gate; criteria were scattered across two docs |
| D-05 (GAP) = C-4 (gates) | FR-10 (DPA/privacy/retention/deletion/counsel/subprocessors/notification terms in one entry) | One pilot-terms gate with four documents + three cross-cutting choices |
| D-04 (GAP) = C-3 (gates) | FR-11 (price + paid-pilot commercial terms together) | Price and pilot terms are decided in the same conversation; the pricing comparison and the pilot preparation doc overlap |
| D-06 (GAP) = G-2 disposition half | FR-14 (disposition only — the probe half is decided, §3 D-02) | The GAP item conflated the probe (decided) with the disposition (open); split |
| D-07 (GAP) = M-5 (gates) | FR-02 (code `8dcb9a9`) + FR-03 (docs `0b51182` + vehicle + C-01 + C-04) | One approval item per candidate — never a bundled approval |
| D-01 (GAP) = G-5 (gates) | FR-05 (lift decision; the in-force status is decided, §3 D-04) | Same hold, two aspects (current state vs lift) |
| D-15 (GAP) = G-4 (gates) | FR-19 | Same hosted check |
| D-09 (GAP) | FR-18 | No duplicate found; carried over whole |
| FD-P0-1 | FR-15 | No duplicate found; carried over whole |
| FD-P0-3 | FR-17 | No duplicate found; carried over whole |
| Coverage gates (stages 2–3) = C-09 | FR-24 (with S-01 + S-09) | Same policy question; the two DOCS items are small founder calls bundled for one reply |
| P1 R1 / R3 / R5 | FR-25 | Three follow-ups needing founder/coordinator assignment in one entry |
| E-01 = C-5; E-03 = C-6 | FR-13; FR-12 | Same interview / ERP items under two labels |
| E-05; E-08 | FR-26; FR-27 (onboarding criteria added — no prior single owner) | Carried over whole; FR-27 is new as a consolidated checklist |
| Security-disclosure route (P3 log) | FR-28 | No prior register owner; added so it is not lost |
| C-14 explainer checkpoint | FR-29 | No prior register owner; added so it is not lost |
| P1 F1 follow-up | Closed with OPEN-1 (§3 D-01) | The follow-up was the OPEN-1 conflict itself |
| `rc/27pct-code-candidate` @ `031c68d` | Superseded by `8dcb9a9` — do not merge | Listed in §5 |

---

## §5 — Superseded / dropped (nothing dropped silently)

| Item | Status | Reason |
|---|---|---|
| Code candidate `rc/27pct-code-candidate` @ `031c68d` | **Superseded — do not merge** | OPEN-1 was resolved on the child branch `8dcb9a9`; merge that instead (FR-02) |
| OPEN-1 option (b): approved correctable with re-approval | **Rejected alternative** | Founder ruled (a) 2026-11-22; recorded in ADR-0008 |
| D-08 branch protection via GitHub upgrade | **Decided — declined** (§3 D-03) | Founder declined 2026-11-21; procedural substitute in force |
| `docs/validation-kit` merge | **Decided — stays unmerged** (§3 D-05) | Prior decision; used from its branch |
| `netlify.toml` ignore rule | Deferred as a future improvement | Must never suppress real app changes; not a founder decision |
| PR #3 (project assessment) | Stays open and separate | A record, not a release |
| "Re-save the monitoring workflow" as an agent action | Not dropped — moved to FR-22 | Needs founder merge approval (PR) or the founder's toggle |
| P2 OCR eval residuals (RapidOCR variant-2, Tesseract `layout_standard-2`, header n=2→n=1) | Agent follow-up (§6), not a founder decision | No founder call needed; the header mislabel is a doc fix |
| R2 upload buffering, R4 422 envelope | Agent follow-ups (§6), not founder decisions | Owners are named in the gates table; no founder call needed |

---

## §6 — Engineering follow-ups needing NO founder decision (recorded so they are not re-asked)

| Item | Owner / acceptance |
|---|---|
| R2 upload buffering (`api/invoices.py`): chunked read / Content-Length pre-check, service check as defence in depth | Owner of `api/invoices.py`; test: oversize rejected with bounded memory + existing oversize test still passes |
| R4 422 envelope (`main.py`): `RequestValidationError` handler mapping to the standard envelope (`VALIDATION_ERROR`) | Owner of `main.py`; test asserting envelope shape + no echoed sentinel values (also C-08) |
| C-05 settings tolerance validation | Agent; range-validate server-side + tests + API.md |
| C-06 audit logging (downloads/exports/failed logins) | Agent; three audit events via `write_audit`, no PII in payloads |
| C-10 ruff format drift (26 files) | Agent; one formatting-only commit + `ruff format --check` in `make lint`/CI; full API suite green after |
| C-11 OCR eval residuals | Agent; score subtotal/currency/PO as fields; duplicate recall on RW set; Tesseract PSM tuning; PRICE_ABOVE_PO recall from 0.5 |
| C-12 stale deploy/ops docs | Agent; fix `render.yaml` (service name, hosting note) + RELEASE_CHECKLIST §6 (API-first order) + release-sequence monitoring note |
| C-13 stale product docs | Agent; focused corrections: PRD/DESIGN hosting + OCR answers, RULES §10, PLAN.md item 1, PROGRESS.md status |
| C-15 upload size check ordering (with R2) | Agent; Content-Length pre-check / capped streaming reader |
| C-16 audit-payload completeness (with B-08) | Agent; add total + currency (+ limit) to `exception_decided` payloads; record that backfill is impossible for past events |
| C-17 `docker-smoke` trigger (web-only) | Agent; (a) run on every push to `main` regardless of paths, or (b) an image-identity check job; record the choice; a web-only test push/merge proves the job runs + CI green |
| P2 OCR residuals | Agent; run RapidOCR variant-2 (~6 min quiet VM); re-run Tesseract `layout_standard-2`; fix the RapidOCR report header ("n=2" → n=1) |
| O-1 `Idempotency-Key` never stored; O-2 login timing oracle (dummy-hash verify); O-3 production `connect-src` lists `http://localhost:8000` | Observations, not vulnerabilities; O-3 folds into FR-17's pass |
| C-01 / C-04 merges | Founder approvals, but filed under FR-03 (not separate register entries) |

---

## §7 — How to answer, and what happens next

1. Reply to each entry with its "Reply with" line (one line is
   enough). Answer in any order; the §1 priority order is the
   suggested order.
2. The coordinator records each ruling with its date in `PLAN.md`
   (and in this register's §3, moved from §2) and opens the
   engineering follow-up on the branch the ruling names.
3. Any approval that names a commit (FR-02, FR-03) is valid only
   for that exact commit — a changed tree needs re-verification
   on the new head before any green claim.
4. Anything you decline is recorded as declined with the date —
   not silently dropped, and not re-asked without new evidence.
5. This register lives at `docs/project/FOUNDER_DECISION_REGISTER.md`
   on branch `work/24pct-founder-register` (from
   `docs/master-completion-report` @ `9f695c8`). It is a
   coordinator-facing consolidation, not a customer document:
   it names internal SHAs, service IDs, and draft positions that
   must not be shared outside the team.

**Counts:** 28 open decisions (FR-01–FR-29, FR-25 closed) · 5 decided (§3) ·
25 reconciliation rows (§4) · 9 superseded/dropped with reason (§5).
