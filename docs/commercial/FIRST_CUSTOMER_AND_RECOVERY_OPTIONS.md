# First-customer and recovery options — PayableFix (post-hotfix, §8)

**Workstream:** W8, Post-Hotfix Release Completion program. **Branch:**
`work/posthotfix-commercial`, from `work/fr40-pathh-corrections` @ `d6170fa`.
**Date:** 2026-11-24. **Status:** options only — no implementation, no spending,
no hosted work, no customer outreach, no decision made here.

**Verified baseline (use as given, not re-argued here):** main `23d622d`; the
FR-40 hotfix was applied hosted 2026-11-24; the broader release candidate
`60e6e4e` is SUPERSEDED and a new integrated candidate is being built in
parallel. STRICT $0: no paid tiers/APIs, no payment method on any service.
Financial-action hold ACTIVE. Synthetic data only; mock ERP only. No merge to
main, no hosted SQL, no deploy, no spending, no real-data onboarding, no new
Admin memberships, no lifting the hold.

**Customer evidence: zero.** 0 discovery interviews, 0 validation interviews,
0 qualified prospects, 0 pilot commitments, 0 paying customers. Nothing in
this document is commercial progress and nothing invents interviews, feedback,
demand, or willingness-to-pay. The validation kit (branch
`docs/validation-kit` @ `2f87084`, 7 docs-only files under `docs/validation/`,
founder-accepted for research use 2026-11-18) exists; the founder leads initial
prospect conversations personally. The kit is **not** on this branch — §10
below carries the first-five-interview checklist into this document so the
founder can use it from here.

**How to read each section:** one recommendation, its cost, what it unblocks,
and the exact decision it needs. Reply wordings are lifted verbatim from the
Founder Decision Register (`docs/project/FOUNDER_DECISION_REGISTER.md`) where
one exists; where none exists, the wording is proposed and marked as such.
Every price is from a repo doc cited in-line; nothing new was priced here.

## 1. Hosted backup and restore — FR-01

**Status (known):** no hosted backup exists, no hosted restore has ever run
(`docs/recovery/GAP_REGISTER.md` G-01/G-02; `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md`).
Local drills pass on synthetic data only (backup + restore drills re-verified
2026-11-23 on the final tree `ae0e757`; per-invoice linkage coverage is the
fixture only). Real-data readiness stays effectively 0 until the hosted gate
passes. Provisional targets RPO 24 h / RTO 48 h are planning targets, not
commitments; the founder sets them.

**Recommendation — Option A (recommended): manual $0 scheduled backup +
authorised hosted drill.** Approve the daily 02:00 schedule with 7 daily + 4
weekly retention, name the backup location + credential holder, and authorise
one hosted restore drill on a founder-named scratch target against the ten
acceptance criteria in `HOSTED_RECOVERY_PROPOSAL.md` §1 (manifest SHA,
`pg_restore`, schema version, row counts, FORCE RLS + policy count, storage
SHA-256, audit hash chain, pilot sign-in, hosted smoke test, data-is-not-seed).
The drill must re-apply app-role grants AFTER `pg_restore`
(`scripts/db-apply-app-role-grants.sql`) — `pg_restore --no-privileges` drops
them, and a restore without them 500s every query while all superuser-only
checks still pass (found 2026-11-23, GAP_REGISTER G-15). Auth identities are
not in `pg_dump`: the Auth export procedure + holder must be decided with the
schedule (G-04/G-13), and the storage bucket copy is part of the backup, not
an afterthought (G-11). No second backup copy and no failure alerting exist
yet (G-07/G-12) — decide those with the schedule, not after a loss.

**Cost:** $0 cash (cron + `pg_dump -Fc` + storage copy on the pilot host's
existing volume; ~1 h operator time per monthly drill). The one $0 blocker is
the restore target: the org already holds two projects against the two-project
free allowance — **no free slot exists today** (G-03), so the drill target
needs FR-04 (see §2).

**Paid option (verified pricing only, NOT authorised):** Supabase Pro
**$25/mo per organisation** includes daily database backups kept 7 days —
database only, not Storage objects and not Auth identities. PITR is a separate
per-project add-on at **$100/mo for a 7-day window** ($200/14 days, $400/28
days), on top of Pro — so Pro + 7-day PITR is **~$125–130/mo for one project**
(Micro vs Small compute; re-verified 2026-11-23 against Supabase's own docs,
`HOSTED_RECOVERY_PROPOSAL.md` §5). Pro does NOT include PITR. Figures are
estimates, not quotes; re-check the pricing page before any purchase.

**What it unblocks:** the binary recovery gate (FR-01 + FR-04); nothing else
unblocks real-data use without it. **Decision needed:** FR-01, reply
``FR-01: authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed``
(or the founder's own figures) — plus the eight sub-decisions F-01–F-08 in
`HOSTED_RECOVERY_PROPOSAL.md` §7, each separate.

## 2. Recovery infrastructure cost — FR-04

**Status (known):** no paid tier is authorised; the $0 rule forbids any paid
tier until the first paying customer. First-customer infrastructure estimates
(public pricing, Nov 2026, `docs/project/COST_AND_FREE_TIER_REVIEW.md` §9):
Netlify Personal $9/mo (1,000 credits) or Pro $20/mo; Render Starter $7/mo
(always-on, still 512 MB) or Standard $25/mo (1 CPU / 2 GB); Supabase Pro
$25/mo. Worst case all first rungs at once ~$61/mo; realistic first step
(Personal + Starter + Pro) **$41/mo**. The pilot is designed to stay $0 until
the first paying customer. Netlify balance was last verified 192.8/300 credits
(2026-11-22 00:42 PKT) — not freshly re-read here; re-read from the dashboard
before any publish (gap B-10).

**Recommendation — Option A (recommended): decide FR-04 as "manual backup +
local scratch target, $0" for the synthetic pilot, and defer the Pro decision
until a real-data pilot is actually agreed.** That keeps the $0 rule intact
while FR-01's backup schedule can still start. Option B (approve Pro $25/mo
now) buys managed daily backups and a scratch slot, but spends before any
paying customer exists and still does not cover Storage or Auth — the manual
steps in §1 remain. Option C (Pro + 7-day PITR, ~$125–130/mo) buys
point-in-time recovery nobody has shown a need for: no RPO/RTO targets are
set, so no one can say daily backups are insufficient.

**Cost:** $0 under Option A; $25/mo under B; ~$125–130/mo under C. **What it
unblocks:** A unblocks the FR-01 drill target question only if a local scratch
target is accepted as the drill target (its honest limits must be recorded);
B/C unblock a hosted scratch target and managed backups. **Decision needed:**
FR-04, reply ``FR-04: approve Pro $25/mo`` (B) or the manual/local alternative
(A) — a founder spend decision, not an engineering default. PITR, if ever
wanted, is a separate explicit decision; it is not inside Pro.

## 3. Session security — FR-16 and residuals

Each item is stated as known; options follow. Sources:
`docs/project/FINAL_SECURITY_FINANCIAL_REVIEW.md` §3 (A-01/A-03/A-04/A-06/A-12)
and `docs/project/21PCT_P6_SECURITY.md`.

| Item | Status (known) |
|---|---|
| `ap_token` not HttpOnly (FR-16) | **Designed, not implemented** — JS-readable cookie (`apps/web/lib/api.ts`, `lib/supabase.ts`); architectural migration, founder decision required. Mitigations verified: no tokens in `localStorage`; membership re-checked per request; token carries no role claim; membership removal 403s a live token immediately; CSP pins `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`, no `unsafe-eval` in production. E2E pins the current behaviour. Design in §4.1 of the review (HttpOnly `Secure; SameSite=Lax` cookies via Supabase SSR, remove the `ap_token` mirror). |
| No JWT revocation | **Residual, accepted** — no revocation store exists; window is 1 h. Refresh-token revocation on sign-out exists (global scope); membership/role changes take effect on the next request. Building a revocation list is server-side session state on the hot auth path: out of scope without a founder decision. |
| Client-side-only route protection | **No fix needed — premise wrong.** No `middleware.ts` exists, but every data route requires auth (`get_context` / `require_roles`); the API 401s without a valid token. The client redirect is UX, not the boundary. |
| Timing oracle (O-2) | **Fixed** (24% program, re-verified): `hmac.compare_digest`, dummy hash for unknown emails; `test_login_timing_n06.py` green. No action. |
| S-01 password literal | **Documented only — founder decision owed.** Literal present in `scripts/db-start.sh:8` and `scripts/db-migrate.sh:8` (value deliberately not reproduced anywhere). Local-only cluster; never printed/logged. Moving it changes every provisioning script + Makefile + the documented recovery path. |

**Recommendation:** (a) keep the current session posture for the synthetic
pilot — the mitigations bound the window to 1 h + per-request membership
re-check; (b) decide FR-16 (HttpOnly migration) **before the first real-data
pilot**, not before the synthetic pilot — it is an architectural change with
its own E2E verification gate and must not ride a release as a side change;
(c) decide S-01 (move the literal to `.env`) in the same pre-real-data batch;
(d) close the route-protection item as no-fix-needed on the evidence above;
(e) no revocation list unless the founder explicitly orders it.

**Cost:** $0 for the decisions; FR-16 is a scoped engineering change + full
re-verification when done. **What it unblocks:** (b)+(c) unblock honest
security answers in the pilot agreement (the questionnaire currently answers
these gaps as stated gaps — see `PAID_PILOT_PREPARATION.md` §7). **Decision
needed:** FR-16 (approve / defer until first real-data pilot / reject, with
the migration design as the scope); S-01 (move to `.env` / keep documented).
No reply wording exists in the register for S-01 — proposed: ``S-01: move superuser password literal to .env``.

## 4. Admin permissions — FR-38

**Status (known):** no Admin membership exists hosted today (2 memberships:
clerk + approver). Memberships can only be created by SQL (no API endpoint, no
INSERT policy) — deferring Admin is a process gate, not a code change. Admin
scope, verified in code (`docs/project/ADMIN_LEAST_PRIVILEGE_PROPOSAL.md` §1):
approve any PKR total (no limit), reject any exception, upload/correct/rematch,
read/download/export (10,000-row cap, audited), post an approved invoice,
change matching tolerances (admin-only `PUT /settings`, range-validated,
audited). The one limit that binds Admin is foreign-currency approval. F1
total/currency guards, SoD, and the terminal guard bind Admin.

**Recommendation — Option (c) defer (the proposal's own recommendation,
shared here):** keep the scope, revisit before the first Admin membership is
created. The scope is coherent for a two-person pilot (the founder is the
admin); narrowing before any Admin exists is speculative. Option (a) intended
policy is equally acceptable and costs the same — the difference is only
whether the scope is ratified now or at first use. Option (b) narrow must name
the powers to remove (e.g. approval above a limit, tolerance changes, posting)
and whether a new restricted role is needed (a new role value needs a
migration — the role set is a DB CHECK constraint); do not pick (b) without
naming them.

**Cost:** $0 for (a)/(c); (b) is a scoped code + test change with its own
verification gate. **What it unblocks:** (a)/(c) unblock nothing by
themselves — Admin provisioning stays gated until the decision is recorded;
the interim step is: do not run the Admin block of
`scripts/pilot-users.template.sql` until FR-38 is decided (accepted cost:
above-limit / foreign-currency invoices have no escalation path until an Admin
exists). **Decision needed:** FR-38, reply ``FR-38: (a) admin scope intended as-is``
/ ``FR-38: (b) narrow admin: <powers>`` / ``FR-38: (c) defer until first admin``.

## 5. Pricing — existing ladder + Solo $49

**Status (known):** **no price exists for PayableFix.** The Paddle sandbox
price map (Student $25 / Starter $50 / Team $120 / Business $200 / Enterprise
$500/mo) and the founder-ruled flat $49 "Solo" plan (Option A, 2026-10-24;
lateral plan, allowlist = heuristic base + chatbot + email_marketer +
faq_generator) exist as *platform* pricing context, not as PayableFix pricing
(`docs/project/GAP_MATRIX_27_PERCENT.md` D-04). Economics work shows the
product loses money at every interview test point including PKR 10,000 — no
price is approved. Pricing discovery framework is ready
(`docs/commercial-readiness` branch, PR #7): cost of the problem first, what
they pay today, budget, value anchors, pilot fee only after phases 1–4; never
name a price first. `docs/commercial/PRICING_MODELS_COMPARED.md` recommends:
first customer = paid pilot, fixed fee, fixed term (fee set by the founder
after discovery); conversion = per-organisation flat fee, tiers only once
pilot data shows real volume; do NOT use per-exception pricing (misaligned
incentives) or per-invoice pricing before metering is proven; setup fee only
if onboarding work is real and itemised. Do not offer a free pilot to overcome
an objection — it removes the only honest signal of willingness to pay.

**Recommendation:** keep the ladder + Solo exactly as context; set no
PayableFix price in this document. Run pricing discovery (phases 1–4) in the
first interviews, then the founder sets the pilot fee (gate C-3). The Solo $49
figure must not be quoted to a PayableFix prospect as a price — it is a
platform plan, not this product's price.

**Cost:** $0. **What it unblocks:** C-3 (price set) unblocks the paid pilot
proposal; nothing here unblocks it. **Decision needed:** C-3 — founder sets
the price after discovery. No price is proposed here and none should be
inferred from the ladder.

## 6. Pilot duration and legal terms

**Status (known):** duration options exist (`docs/commercial/PAID_PILOT_PREPARATION.md`
§3): Short 4 weeks (too short to see month-end); **Standard 6–8 weeks
(recommended — covers at least one month-end)**; Extended 12 weeks (two
month-ends; attention fades, scope creeps). Duration is agreed before the
pilot starts; an extension is a new agreement. Success metrics M-1–M-6 and
acceptance criteria are agreed in writing before the pilot starts; a pilot
that "felt good" but measured nothing is not accepted. Exit: accepted →
convert to the agreed recurring model; not accepted → prospect walks away with
no further fee; stopped early → written notice (e.g. one week), fees paid not
refunded unless the agreement says so; data returned (export, 10,000-row cap
noted) and/or deleted per agreed terms, audit events preserved unless a
separately authorised deletion is agreed.

Legal terms: **no ToS exists; DPA, privacy policy, retention and deletion are
all drafts** (`docs/compliance/TERMS_OF_SERVICE_ISSUES.md` — checklist only,
pending professional review, not legal advice; `PRIVACY_POLICY_DRAFT.md`,
`DATA_PROCESSING_AGREEMENT_STARTER.md`). No DPA is in place with any
subprocessor (Netlify / Render / Supabase). No uptime SLA, no backup guarantee,
no support response-time promise, and no OCR accuracy guarantee can be made on
free tiers. Governing law / jurisdiction, liability cap, contracting entity,
and data residency are all undecided — founder + professional advice; nothing
is assumed (the founder being in Pakistan does not decide governing law).
Order of work: decide currency (C-1), credit-note workflow (C-2), price (C-3),
pilot terms (C-4), first ERP (C-6) → approve retention + deletion → professional
review of privacy policy + DPA → complete the ToS checklist → only then draft
a ToS, by or with a professional. Do not show the checklist to a customer as
if it were terms.

**Recommendation:** Standard 6–8 week paid pilot, terms agreed before it
starts, using the contractual questions in `PAID_PILOT_PREPARATION.md` §9
(contracting entities, fee + refundability, term + extension, success measures
+ acceptance rule, data at exit, incident-notification terms, liability,
governing law, exclusions). No pilot is proposed until the §0 preconditions
are met (hosted backup/restore, session-expiry verification, hold lifted,
currency policy, credit-note workflow, price set, terms agreed, first ERP
chosen, one qualified prospect with a named buyer and budget signal).

**Cost:** $0 (founder + professional-review time only; no figure is proposed
for the professional review — TBD). **What it unblocks:** C-4 (pilot terms)
unblocks proposing a real-data pilot. **Decision needed:** C-4 (approve the
retention/deletion proposals and the DPA/privacy drafts, or reject and rewrite)
plus the per-pilot agreement terms; and the pilot duration (6–8 weeks
recommended) agreed with the prospect.

## 7. First ERP selection

**Status (known):** mock ERP only. No real ERP is connected, no vendor is
named anywhere in the repo docs (no QuickBooks / Xero / Sage / SAP / NetSuite /
Zoho / Tally mention as a candidate — verified by search over `docs/erp/` and
`docs/commercial/`), and no vendor may be assumed. The provider-neutral
contract is ready (`docs/erp/PHASE12_ERP_POLICY.md` §4, from
`docs/erp/ADAPTER_CONTRACT.md` §9 and `ERP_INTEGRATION_REQUIREMENTS.md`):
a provider is disqualified on any MUST miss — documented API with a sandbox
reachable without touching live books; idempotency support (caller-supplied
key, confirmed in writing or sandbox test); a draft (not-yet-final) state,
drafts only, never finalise/pay/post to a live ledger; draft-only-scope
credentials, revocable without vendor support, stored as secrets outside the
repo, scoped to that tenant; `get_draft_status` implementable; founder approval
for that customer + provider, exact scope recorded, per-tenant switch off
until then. First target ERP is gate C-6: chosen **from interview evidence**,
not from a shortlist — `PAID_PILOT_PREPARATION.md` §0 precondition 8 is
currently "Not met — no vendor assumed".

**Recommendation:** select from the first interviews: ask each prospect which
ERP/accounting package holds their live books, then apply the MUST list to the
most-mentioned one and record the decision per customer + provider. Do not
pre-select a vendor, do not "just try out" a connection, and do not build an
adapter before the founder decision names the exact scope (tenant, provider,
draft-only). Shadow mode (sandbox drafts validated before any live posting)
with explicit criteria for flipping the per-tenant live switch.

**Cost:** $0 (selection is a decision; sandbox use must itself be free — if a
vendor's sandbox needs a paid tier, that is a new founder spend decision).
**What it unblocks:** C-6 unblocks the first real adapter design; the adapter
itself is a separate build + verification gate. **Decision needed:** C-6 —
founder names the first ERP per customer, after interview evidence. TBD until
the first interviews: no vendor, no mapping, no sandbox confirmation exists
yet.

## 8. Currency and FX rules

**Status (known):** the product is PKR-only by code, fail-closed
(`FINAL_SECURITY_FINANCIAL_REVIEW.md` F-08): `SUPPORTED_CURRENCY = "PKR"`;
approve + post both refuse NULL/non-PKR with `CURRENCY_NOT_SUPPORTED`; **no
exchange rate exists anywhere**; Admin cannot approve a foreign-currency
invoice (may reject/defer); a foreign-currency invoice corrected to PKR then
approves. Currency policy itself is gate C-1, **undecided**; the credit-note
workflow is gate C-2, also undecided (`GAP_MATRIX_27_PERCENT.md` D-03 — an
options paper is the required preparation, blocked on E-01 customer evidence:
which currencies customers actually use). The ToS must not be written before
C-1 (`TERMS_OF_SERVICE_ISSUES.md`).

**Recommendation — Option A (recommended): keep PKR-only, no conversion, for
the first pilot.** It matches the code, the ICP hypothesis (Pakistan first,
money in PKR — `docs/validation/IDEAL_CUSTOMER_PROFILE.md`), and the
fail-closed guards. Option B (accept foreign currency for display/matching but
never approve) needs a policy for what "accept" means and new decision-guard
tests — do not adopt it without a customer asking for it. Option C (convert
at a stated rate) is not available: there is no rate source, no rounding rule,
and no test for it; inventing one would silently change approval amounts.

**Cost:** $0 under A; B/C are policy + code + test work, uncosted until a
customer need is evidenced. **What it unblocks:** C-1 unblocks the ToS
(§6) and any prospect whose invoices are not PKR-only. **Decision needed:**
C-1 — founder states the currency policy (recommended: PKR-only, no
conversion, for the first pilot). FX rate source, conversion rules, rounding,
and multi-currency approval limits are all **TBD** — no source exists in the
repo and none is assumed here.

## 9. ERP retry policy — FR-30 / FR-31

**Status (known, verified on the final tree `ae0e757`):**
`docs/erp/PHASE12_ERP_POLICY.md` §§5–7. Keys are already persisted in
`erp_postings` (unique `(tenant_id, idempotency_key)`); a replay returns the
stored response with `replayed: true`; a `failed` row is updated in place to
`posted` on a successful retry — exactly one row per key, ever. No separate key
table, no server-side key generation, no retention/expiry rule; keys are kept
indefinitely. The UI has no "Retry posting" action — a UI retry today mints a
fresh key (safe, but the failed row is not reused). Timeouts: connect 5 s,
read 30 s per attempt (config-only today; the mock makes no network call). No
`statement_timeout` exists anywhere in the API or migrations (defence-in-depth
item for the first real adapter, value set from a measured slowest legitimate
posting statement, which does not exist yet). Human retries with the same key
are currently **uncapped** (attempts increment without a bound) — safe against
double-posting, cost is provider load and noise only. No automatic retry
worker exists.

**Recommendation — ratify as verified (FR-31 option (a)) and adopt FR-30
Option 1:** manual retry only; transient failures retry with the same
idempotency key (approval re-check re-run first); permanent failures are never
re-called by the adapter; no automatic in-request retry; no automatic /
background retry worker; a failed post leaves the invoice `approved` with a
durable `failed` row + `invoice_posting_failed` audit event, audit sequence
correct (failed before posted). FR-30 Option 1: keys stay in `erp_postings`,
policy only, no new table; add a UI "Retry posting" action reusing the stored
key; retention window decided at first real provider selection (set from that
provider's documented key lifetime). Ambiguous outcomes (timeout after the
provider may have committed — the mock cannot produce one): recommended
default is **Option A, operator-resolved, fail-closed** — record as a distinct
outcome (not plain `failed`), invoice stays `approved`, **no retry with any
key until an operator resolves it** (check the provider; draft exists →
reconcile; absent → retry same key); a fresh-key post while an unknown outcome
is open is blocked. Option B (automatic reconcile-then-retry via
`get_draft_status`) needs the provider to implement MUST item 5 and a sandbox
contract test — not ratified here.

**Cost:** $0 for the decisions; the UI Retry action is a small scoped change
when built. **What it unblocks:** FR-30/FR-31 unblock the first real adapter's
retry behaviour; they do not authorise a retry worker (option (b) needs a
worker design + double-posting risk analysis — the worker would hold the
invoice row lock + a pooled connection through backoff sleeps and starve the
5-connection pool). **Decision needed:** FR-31, reply
``FR-31: (a) ratify retry policy as verified — manual retry only, same-key transient retry, permanent never re-called, no automatic retry``;
FR-30 / FR-P7-01 (same decision, two labels; FR-30 authoritative), reply
``FR-P7-01: approve Option 1 — keys stay in erp_postings, no new table; add UI Retry-posting action reusing the stored key; retention window decided at first real provider selection``.
The unknown-outcome default (Option A) needs its own founder confirmation
before the first real provider posts anything — proposed wording:
``FR-31b: unknown ERP outcomes are operator-resolved, fail-closed; no retry with any key until resolved``.

## 10. First-five-interview founder checklist

No single "first five interviews" checklist exists in the repo — this section
compiles it from the sources cited, so the founder can run the first five
calls from this document alone. It is a checklist, not evidence: every box
below is unchecked until a real interview happens.

**Sources:** validation kit `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md`,
`IDEAL_CUSTOMER_PROFILE.md`, `VALIDATION_SCORECARD.md` (blank P-01–P-05 rows),
`OUTREACH_MESSAGES.md` (branch `docs/validation-kit` @ `2f87084` — not on this
branch); `docs/commercial/RECRUITMENT_CRITERIA.md`,
`DISCOVERY_INTERVIEW_GUIDE.md`, `INTERVIEW_NOTES_TEMPLATE.md`,
`EVIDENCE_TRACKER.md` (this branch).

### Before recruiting (once)

- [ ] Recruit only people who handle or approve supplier invoices weekly or
      more often, at PO-based-buying companies (20+ invoices/month minimum for
      an interview; ICP hypothesis 50–500/month, 20–200 employees / finance
      team 2–10, Pakistan first). A separate approver must exist (or be a real
      concern) — otherwise SoD has no value there.
- [ ] Do NOT recruit: companies with no PO-based buying; a handful of invoices
      a month; people who do not touch AP; anyone promised a free product,
      payment, or discount; anyone contacted by the agent (founder only).
- [ ] **For the first five interviews: no friends or family of the team** —
      politeness corrupts the answers (`CUSTOMER_INTERVIEW_GUIDE.md`).
- [ ] Exclude employees of a competing AP/invoicing product, and anyone
      interviewed for PayableFix in the last 6 months.
- [ ] Target the first round to test each segment hypothesis at least twice
      (two manufacturers, two wholesalers, two distributors, across clerk and
      manager roles). Prioritise teams where month-end is the pain point,
      duplicates are frequent, clerk + buyer are both reachable, and the cost
      of the problem can be named in time or money.
- [ ] Source through the founder's own network only. No bought lists, no
      scraped contacts, no mass outreach. Use the kit's approved outreach
      messages; never send a deck, a price, or a demo link before the call.

### Before each call (P-01 … P-05)

- [ ] Confirm the person matches the criteria; prepare one blank
      `INTERVIEW_NOTES_TEMPLATE.md` per interviewee; have `EVIDENCE_TRACKER.md`
      open (it stays empty until a real interview exists).
- [ ] Send the purpose in advance, in one sentence: "We are learning how
      finance teams handle supplier-invoice exceptions; we are not selling
      anything on this call."
- [ ] Confirm the demo is awake if one may be shown afterwards (Render sleeps
      after ~15 min idle) — never show the demo before the discovery questions
      are done.
- [ ] Decide who is on the call and why. Founder leads; one note-taker at
      most; no unintroduced observers.

### On the call (20 minutes — one person, one role per call)

- [ ] Read the consent script (research, not sales; may I take notes / record;
      anonymised notes only; nothing quoted publicly without explicit
      permission; they can stop or skip any question). If they decline
      recording, do not record; if they decline note-taking, do not take notes.
- [ ] Keep the structure: Introduction 2 min · Warm-up 3 · Current process 5 ·
      Pain and cost 5 · Current solutions and money 3 · Close and next step 2.
      Ask about their last real problem, last month-end, and what they actually
      did — not hypothetical features. If it is going well, ask for 10 more
      minutes at minute 18; do not just run over.
- [ ] Roles, in priority order: (1) AP Clerk — what goes wrong, how long it
      takes; (2) Finance Manager / Controller — cost, volume, what "good"
      looks like; (3) CFO / budget owner — whether anyone will pay, what a
      pilot must prove.

### After each call (same day)

- [ ] Write up notes immediately (from memory, marked as such, if note-taking
      was declined). One row in `VALIDATION_SCORECARD.md` per prospect
      (P-01…P-05): role, industry, invoices/month (their number or "could not
      say"), primary problem **in their words** (or "no problem named"),
      current workaround, interview date, evidence/example (a quote beats a
      summary), buying authority (the role that decides, not "yes"/"no"),
      commercial interest (only `none` / `curious` / `wants demo` /
      `wants paid pilot discussion`), agreed next step with a date (or "none
      agreed" — "stay in touch" is not a step).
- [ ] Never count a recruited-but-not-interviewed person as evidence; never
      count a polite "sounds interesting" as willingness to pay. A demo request
      is not a pilot; a pilot is not a paying customer.
- [ ] Stop recruiting a segment when two consecutive interviews in it produce
      no evidence of the problem (no exceptions, no cost, no urgency) — that
      is a finding against the segment, not a reason to keep looking for a
      friendlier interviewee.

### After the fifth interview

- [ ] Apply the scorecard's decision framework (keep going / narrow the focus /
      fix a workflow / rethink the idea) on the five rows — numbers only from
      completed interviews. The eight paid-pilot questions
      (`PAID_PILOT_CRITERIA.md`) are then tested per prospect: a pilot counts
      only with a named person, a named problem with a named cost, a budget
      owner who has agreed to discuss terms, and a concrete next step with a
      date.

## 11. What could not be sourced (TBD — never assumed)

- **First ERP vendor:** no vendor is named in any repo doc; selection waits
  on interview evidence (C-6). No mapping, sandbox confirmation, rate limits,
  or key lifetime exists yet.
- **FX rules:** no rate source, conversion rule, rounding rule, or
  multi-currency approval limit exists in the repo (C-1 open).
- **Pilot fee / price:** none exists; set by the founder after discovery
  (C-3). The Paddle ladder + Solo $49 are platform context, not PayableFix
  pricing — no figure here is a price.
- **Professional-review cost** for the DPA / privacy policy / ToS: no figure
  exists in the repo.
- **Retention period for real customer data:** the retention proposal is a
  draft; the founder sets the period (also open for the backup story).
- **Netlify credit balance:** last verified 192.8/300 (2026-11-22 00:42 PKT);
  no fresh reading exists — re-read from the dashboard before any publish.
- **RPO / RTO targets:** provisional 24 h / 48 h only; the founder sets them
  (FR-01).
- **Second backup copy provider / cost:** no provider is named or costed
  (G-07); $0 only if the founder provides existing storage.
- **A single pre-existing "first five interviews" checklist:** does not exist
  as one doc — §10 compiles it from the cited sources.

## Sources (all read for this document)

- `docs/recovery/HOSTED_RECOVERY_PROPOSAL.md` §§1–9; `docs/recovery/GAP_REGISTER.md`
  (G-01–G-15); `docs/backup-restore.md` (local drills 2026-11-15 / 2026-11-23).
- `docs/project/COST_AND_FREE_TIER_REVIEW.md` §§2, 5, 6, 9, 10 (Netlify /
  Render / Supabase tiers and first-customer estimates, Nov 2026).
- `docs/project/FOUNDER_DECISION_REGISTER.md` (FR-01, FR-04, FR-30, FR-31,
  FR-38 wordings; 41 open decisions, FR-25 closed).
- `docs/project/FINAL_SECURITY_FINANCIAL_REVIEW.md` §3 + §4.1;
  `docs/project/21PCT_P6_SECURITY.md` §§1–2; `docs/project/ADMIN_LEAST_PRIVILEGE_PROPOSAL.md` §§1–2.
- `docs/erp/PHASE12_ERP_POLICY.md` §§2–9 (safeguards, MUST/SHOULD, FR-30,
  FR-31, unknown outcomes).
- `docs/commercial/PRICING_MODELS_COMPARED.md`; `PAID_PILOT_PREPARATION.md`
  §§0–9; `RECRUITMENT_CRITERIA.md`; `DISCOVERY_INTERVIEW_GUIDE.md`.
- `docs/compliance/TERMS_OF_SERVICE_ISSUES.md` (2026-11-23).
- `docs/project/GAP_MATRIX_27_PERCENT.md` D-03 (currency), D-04 (price),
  D-05 (pilot terms).
- Validation kit, branch `docs/validation-kit` @ `2f87084`:
  `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md`,
  `IDEAL_CUSTOMER_PROFILE.md`, `VALIDATION_SCORECARD.md`,
  `PAID_PILOT_CRITERIA.md`, `DEMO_SCRIPT.md`, `OUTREACH_MESSAGES.md`,
  `USABILITY_TEST_PLAN.md`.
- Baseline facts as given in the §8 directive (main `23d622d`; FR-40 hotfix
  2026-11-24; candidate `60e6e4e` superseded; $0 rule; hold active; 0
  customer evidence). No hosted checks, no test runs, no new prices were
  produced in this workstream.
