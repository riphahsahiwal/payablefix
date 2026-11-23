# ERP Integration Design — PayableFix

> **Status 2026-11-22 (P1 workstream, branch `work/27pct-p1-reliability`):**
> this document was copied in from branch `docs/erp-design` and updated
> where the code has moved on. Two claims below are now stale and are
> corrected in place: the posting-time approval re-check (§1) HAS
> merged to `main` (RC-3, pinned by `test_reliability.py`), and
> failed-attempt recording (§4) IS implemented for the mock on this
> branch (`services/erp_posting.py::record_posting_failure`,
> `test_p1_reliability.py`; no migration was needed — `erp_postings.status`
> is unconstrained `text`). The "Retry posting" UI action (§3) is still
> missing — the web UI mints a fresh UUID per click, so a retry today
> uses a fresh key (which still posts, as a fresh action). No real ERP
> work is authorized — see §8.

Plain-English summary first. Today PayableFix talks to no real
accounting system at all. When an approver clicks "Post draft to
ERP", the app writes a row in its own database and calls that a
draft. Nothing leaves the system. This document describes what that
mock does, how a real provider would plug in later without touching
the approval rules, and what must be true before any real connection
is built. No real ERP work is authorized yet — see §8.

All claims about today's behavior were read from the code at `main`
(`f2ced52`). Where a project doc says something the code does not
do, this document says so plainly instead of repeating the doc.

## 1. What the mock adapter does today

The posting path is short. The route is `POST /invoices/{id}/post`
(`apps/api/src/ap_invoice/api/invoices.py`). Only approver roles may
call it, and the `Idempotency-Key` header is required — without it
the request fails with 400 `VALIDATION_ERROR`.

The service (`apps/api/src/ap_invoice/services/erp_posting.py`,
`post_invoice`) does four things, in one database transaction:

1. It locks the invoice row (`SELECT ... FOR UPDATE`), so two
   simultaneous posts on the same invoice take turns instead of
   racing.
2. It looks up the `(tenant_id, idempotency_key)` pair in the
   `erp_postings` table. If a row exists for a *different* invoice,
   it refuses with 409 `IDEMPOTENCY_REPLAY_MISMATCH`. If the row is
   for this invoice, it returns the stored draft and does nothing
   else — a replay never creates a second posting.
3. It refuses unless the invoice status is `approved`, with 409
   `CONFLICT`. (It re-checks for a concurrent completion first, so
   a post that finished a moment earlier is reported as a replay,
   not a conflict.)
4. It calls the mock adapter, marks the invoice `posted`, and
   writes an `invoice_posted` audit event in the same transaction.

The mock adapter (`apps/api/src/ap_invoice/integrations/erp.py`,
`post_draft`) writes one row in `erp_postings` with
`adapter = 'mock'`, `status = 'posted'`, and a draft id of
`MOCK-` plus the first 12 hex characters of the SHA-256 of the
idempotency key. Its insert uses `ON CONFLICT DO NOTHING`, so the
loser of a race re-reads the winner's row as a replay instead of
crashing with a unique-violation error.

The `erp_postings` table has a unique constraint on
`(tenant_id, idempotency_key)`, row-level security with FORCE RLS,
and a per-tenant policy. The web UI generates a fresh random UUID
per click (`crypto.randomUUID()` in `apps/web/lib/api.ts`) and sends
it as the `Idempotency-Key` header.

Configuration: `erp_adapter` defaults to `"mock"`
(`apps/api/src/ap_invoice/config.py`). Nothing in the code switches
on that value — it is only echoed in the `/health` response. There
is no provider selection today because there is only one adapter.

### What it is not

This is not a live integration. No request leaves the system, no
external draft exists, no money moves, and no payment is executed.
"Posted" means "we recorded a draft row in our own database". The
mock exists so the approval-to-posting flow, the idempotency rules,
and the audit trail can be tested end to end without any external
system.

### Two gaps in the project docs (read the code, not the doc)

- `ARCHITECTURE.md` §14.4 describes an adapter interface with
  `post_draft`, `get_po`, and `get_grn`. Only `post_draft` exists.
  Purchase orders and goods receipts are read from the local
  database by the matching code, not from any ERP. The interface as
  described is a design statement, not code.
- `ARCHITECTURE.md` says retries use exponential backoff with
  jitter and that circuit breakers exist on the ERP adapter. No
  retry queue and no circuit breaker exist anywhere in
  `apps/api/src/`. The mock needs neither — it makes no network
  call — but a real adapter would, and §4 specifies them. Do not
  quote those lines as implemented behavior.

### What posting does not check (on this branch)

On `main`, posting checks only that the invoice status is
`approved`. It does not re-verify that the approval is still
valid — the decider's limit, segregation of duties, currency, or
the invoice's current total are not re-checked at posting time.
That re-check is **in review on branch `fix/matching-reliability`
(commit `68bf43a`) and is not merged**. Until it lands, the
approval decision is the only guard, and the hosted
approval/rejection/posting hold stays in force. The contract test
plan names the tests that pin the re-check once it merges.

> **Correction 2026-11-22:** the re-check HAS merged to `main`
> (RC-3, `23d622d`) and is pinned by 8 tests in
> `apps/api/tests/integration/test_reliability.py` (total corrected
> above the limit, currency changed to USD, decider limit lowered,
> NULL total, zero total, poster-is-uploader, poster-is-last-editor,
> happy path). The paragraph above is kept as history; the live
> behaviour is the re-check.

## 2. Vendor-neutral integration architecture

One rule governs the design: **the approval core never knows which
ERP it is talking to.** Deterministic approval (limits, segregation
of duties, currency rules, audit) lives in the service layer and is
identical for every provider. Provider-specific code lives behind
one small interface and may only create drafts — never decide
anything, never finalize anything, never move money.

### The adapter interface

A real provider adapter implements these operations. The names are
proposed; the contract test plan pins the behavior, not the spelling.

- `post_draft(invoice, idempotency_key)` — create a draft bill in
  the provider, or return the existing draft for this key. Returns
  a normalized result: provider draft id, status, and whether the
  call was a replay. Never raises a duplicate on replay.
- `get_draft_status(provider_draft_id)` — ask the provider what it
  holds for a draft, for reconciliation (§5). Must distinguish
  "exists", "does not exist", and "unknown (could not reach the
  provider)".
- `void_draft(provider_draft_id)` — cancel a draft, *only if the
  provider supports it*. Optional; an adapter that cannot void
  says so, and the product never pretends otherwise.
- `health_check()` — a cheap, read-only probe (authentication +
  reachability) used by the monitoring workflow and by the
  provider-selection checklist. It must not create, modify, or
  read customer financial data.

What an adapter must never do: read or write approval state, touch
the audit chain directly, store credentials, log document text or
amounts, or call any other provider. All of that stays in the
service layer.

### How providers plug in

The service layer (`services/erp_posting.py`) keeps owning the
transaction, the idempotency record, the invoice status change,
and the audit event — exactly as it does for the mock today. The
adapter owns only the provider call and returns a normalized
result. Swapping providers means adding one module under
`integrations/` and one entry in per-tenant configuration. It must
never mean editing `decide_exception`, the matching engine, or the
audit code.

Configuration is per tenant, not global: each customer names its
provider and supplies its own credentials (§6). The default stays
`mock` for every tenant that has no provider configured. A tenant
with no provider configured cannot post to a real ERP — the route
refuses, and the CSV handoff (§5) is the fallback.

### The boundary, stated once

Approval decides whether money *may* be spent. Posting records
that an approved invoice was handed to an external system as a
draft. The adapter is a courier, not a decision-maker. If a
provider's API cannot express "create a draft, do not finalize",
that provider cannot be used — the product does not work around it
by finalizing on the customer's behalf.

## 3. Interface and idempotency requirements

Idempotency is the property that repeating a request has the same
effect as doing it once. It is the only thing standing between a
retried request and a double posting, so the rules are strict.

### Key lifecycle

- **Who generates the key.** Today the web UI generates a fresh
  random UUID per click. That is acceptable for the mock, and it
  stays acceptable for a real adapter — with one addition: a
  *retry* of a failed posting must reuse the original key (§4), so
  the UI needs a "Retry posting" action that reuses the stored key
  instead of minting a new one. A fresh "Post" action may mint a
  new key.
- **Where it is stored.** In `erp_postings`, under the unique
  constraint on `(tenant_id, idempotency_key)`. The key is scoped
  to its tenant: the same key string in another tenant is a
  different key and can never post another tenant's invoice, because
  every query in the path is tenant-scoped and the table enforces
  it.
- **Replay semantics.** A replay returns the stored response with
  `replayed: true` and writes no second audit event for the posting
  itself (the first post already wrote one). The invoice status
  does not change on replay — it is already `posted`.
- **Mismatch.** A key already used for a *different* invoice is a
  409 `IDEMPOTENCY_REPLAY_MISMATCH`. Never silently apply one
  invoice's key to another.
- **Retention.** Posting rows are kept indefinitely today. There is
  no retention rule and no deletion path. A retention rule (how
  long a key stays valid for replay) must be set before the first
  real provider, because a provider-side key may expire while ours
  does not — the design must decide which side wins. Until then,
  assume keys never expire.

### Exactly-once intent, at-least-once delivery

The system *intends* exactly one draft per `(tenant, key)`. The
network does not guarantee it: a request can reach the provider
and its response can be lost. So delivery to a real provider is
at-least-once, and safety comes from passing our key to the
provider and letting the provider deduplicate on it. **Provider
idempotency support is therefore a selection criterion (§7), not
a nice-to-have.** A provider that cannot deduplicate on a
caller-supplied key cannot be used for posting, full stop.

The second line of defense is the invoice status gate: once an
invoice is `posted`, a second attempt with a *new* key is refused
with 409 `CONFLICT`. That gate catches the case where the key was
lost (for example, the browser was refreshed after the first click)
but the first post actually landed.

### What the key must never be

The key must never be derived from the invoice total, the vendor,
or any other mutable field — if the field changes, the key would
change with it and the old attempt would become invisible. The
current random-UUID approach satisfies this. (An earlier doc line
suggests the key is `hash(tenant, invoice_id, version)`; that is
not what the code does — the code uses a client-generated random
UUID. If the key scheme ever changes to a derived key, the
derivation must use only immutable inputs: tenant, invoice id,
and a version counter that only moves when a human corrects the
invoice.)

## 4. Failure, retry, and timeout spec

The mock never fails, so this section specifies intended behavior
for a real adapter. Nothing here is implemented yet; the contract
test plan lists the tests that will pin it.

### Failure classes

- **Validation (do not retry).** Missing key (400), not authorized
  (403), invoice not found (404), key mismatch or wrong status
  (409). These are answers, not outages. The UI shows the message
  and the user decides what to do next.
- **Transient provider failure (retryable).** Timeouts, connection
  errors, provider 5xx, provider rate-limit responses (429). The
  provider may or may not have committed — see "unknown outcome"
  below.
- **Permanent provider failure (do not retry without a human).**
  Provider 4xx other than rate limiting, authentication failures,
  malformed requests, provider-side validation errors. Retrying
  the same request will fail the same way. A human must fix the
  cause (credentials, mapping, data) first.
- **Unknown outcome (reconcile before retrying).** The request
  timed out after the provider may have committed. **Never
  blind-retry an unknown outcome.** First call
  `get_draft_status` (or the provider's equivalent) with the same
  idempotency key: if the provider holds the draft, record it as a
  replay and stop; only if the provider holds nothing may the
  request be sent again, with the same key.

### Retry policy (bounded, always)

- At most **3 attempts** per posting action, including the first — **for automatic retries by the future background worker only** (see `ERP_INTEGRATION_REQUIREMENTS.md` §4: the bounded automatic retry belongs in a worker that holds neither the invoice row lock nor a pooled request connection; that worker does not exist yet and is not authorized here). Human manual retries are uncapped and audited, and there is no automatic in-request retry today — so ratifying this number must name that scope (FR-31 / C-07; the unscoped wording is D-ERP-1, fixed here).
- Exponential backoff with jitter between attempts (for example,
  1s, 2s, 4s with jitter). The exact delays are tuned per provider.
- Retries use the **same idempotency key** and only for transient
  failures.
- **No automatic retry on a non-idempotent request.** A request
  sent without a key is never retried automatically — that rule
  already exists in the project and stays.
- No background retry queue runs without a human seeing it. A
  failed posting stays visible in the UI as failed, with its
  error, until a human retries it or cancels it.

### Timeouts (proposed defaults)

- Connect timeout 5 seconds, read timeout 30 seconds, per attempt.
  These are starting values to be tuned per provider during
  selection, not guarantees. The mock has no HTTP calls and needs
  no timeouts.
- A timeout is a transient failure, not proof of failure — it lands
  in the "unknown outcome" class above.

### What happens to state on failure

> **Implemented 2026-11-22 (P1, this branch) for the mock adapter.**
> The bullets below are now behaviour, not spec — pinned by
> `apps/api/tests/integration/test_p1_reliability.py`. No migration
> was needed: `erp_postings.status` is unconstrained `text`, so
> `failed` required no schema change (the migration note in the
> third bullet is withdrawn for the mock; a real adapter re-checks
> it when it lands).

- The invoice stays `approved`. A failed posting never changes the
  invoice status and never writes a `posted` row.
- Every attempt writes an audit event — success, failure, and
  replay alike — so the chain shows what was tried, not just what
  worked. Successful posts write `invoice_posted`; failed attempts
  write `invoice_posting_failed` (implemented 2026-11-22). A replay
  writes no second posting event.
- A failed attempt is also recorded in `erp_postings` with status
  `failed` and the error, under the same key. A later retry with
  the same key updates that row to `posted` in the same transaction
  as the status change, preserving exactly-once per key. This
  needs a small migration when the first real adapter lands; it
  must not be added speculatively now.
- A human retries from the invoice page ("Retry posting", same
  key). The retry re-runs the approval re-check (§1) against the
  current total, currency, and decider limit before touching the
  provider — an approval that stopped being valid while the
  posting was failing must not go through on retry.

## 5. State transitions and reconciliation

### Invoice and posting states

Invoice: `matched` → `exception` → `approved` → `posted`, with
`rejected` as a terminal state. `posted` is terminal for matching:
the rematch guard (in review on `fix/matching-reliability`) refuses
to re-match approved, rejected, and posted invoices.

Posting rows (`erp_postings.status`): `posted` and `failed` are the
values used today (`failed` added 2026-11-22, P1 — see §4). Where
the provider supports it, `voided` (a draft the provider
cancelled) is a future value. A `failed` row is not a terminal
state for the invoice — the invoice stays `approved` and can be
retried.

### What "posted" means — and what it does not

"Posted" in our database means: we sent a request, the provider
(or the mock) answered, and we recorded its draft id. It does **not**
prove the provider still holds the draft, or that the draft matches
our invoice. Reconciliation is the check that closes that gap: a
`get_draft_status` call compares our record with the provider's,
and any mismatch — missing draft, different amount, different
vendor — raises an exception for a human to review. Reconciliation
runs on demand (from the invoice page) and, once a provider is
live, on a schedule the customer agrees to. There is no scheduled
reconciliation today because there is no provider to reconcile
with.

### Shadow mode (the safe first step with a real provider)

Before any real draft is created for a customer, the adapter runs
in shadow mode: approval proceeds normally, and posting attempts
are executed against the provider's sandbox — or recorded as
"observed" without executing — so the team can validate the field
mapping, the draft shape, and the idempotency behavior on real
provider responses without creating anything the customer has to
clean up. Shadow mode ends only when the customer confirms the
sandbox drafts look right. Shadow mode is the default for a new
provider; live posting is an explicit, per-tenant switch.

### Manual and file-export fallback

Not every customer has an ERP API, and that must not block them.
The CSV export of approved invoices is a legitimate first
integration: the finance team downloads the file and imports it
into their system by hand. It is slower and it has no idempotency
— a re-exported file must be reconciled by invoice number on the
customer's side, and the export must be treated as a batch, not as
individual postings. (On `main` the export is unbounded; the
10,000-row cap is in review on `fix/matching-reliability`.) The
fallback is not a lesser version of the product to be embarrassed
about; for many small finance teams it is the integration they
actually want first.

## 6. Security model

- **Credentials are the customer's.** A real adapter authenticates
  with credentials the customer issues (API key, OAuth token, or
  equivalent). They are stored as secrets outside the repository,
  scoped to that tenant, and never appear in code, logs, reports,
  or commits. There is no shared provider credential.
- **Least privilege.** The credential may create drafts and read
  draft status. It may not finalize, pay, delete, or modify
  anything else. If a provider cannot issue a draft-only
  credential, that is a finding against the provider (§7), and
  the integration does not proceed until it is resolved.
- **Draft-only, always.** Adapters create drafts. They never
  execute a payment, never finalize a bill, and never post to a
  live ledger. If a provider's API has no draft state, the
  provider cannot be used.
- **Tenant separation.** Every posting query is tenant-scoped, the
  idempotency key is scoped by tenant, and `erp_postings` enforces
  FORCE RLS with a per-tenant policy. A key or credential from one
  tenant can never post another tenant's invoice. The service-role
  key is never used in browser code and never reaches an adapter.
- **Audit evidence.** Every posting attempt — success, failure,
  replay — writes an audit event in the same transaction as its
  state change, with the draft id, the adapter name, and the
  outcome. The hash chain is the evidence that a posting happened
  (or was attempted); a provider-side record alone is not.
- **What is never logged.** Document text, amounts, vendor data,
  tokens, and credentials are never written to logs. The logging
  rules already in the codebase apply to adapters unchanged.

## 7. First-provider selection criteria

Customer demand decides the first real ERP target. The interviews
determine it; the engineering team does not pick it in advance.

### What the target must satisfy

- A documented API with a sandbox or test environment the team can
  use without touching the customer's live books.
- Idempotency support: the provider deduplicates on a
  caller-supplied key (§3), or provides an equivalent safe
  mechanism. Without this, the provider is disqualified.
- A draft (or equivalent not-yet-final) state for bills. No draft
  state, no integration.
- Credentials the customer can issue with least privilege (§6),
  and a way to revoke them without involving the vendor's support.
- A named customer contact who can answer mapping questions and
  confirm sandbox drafts, plus test data (a handful of real-shaped
  invoices, POs, and vendors) that the customer is willing to use
  in the sandbox.

### What not to assume

Do not assume the first target is SAP, Oracle, Odoo, QuickBooks,
Xero, or Dynamics. Those are examples of well-known systems, not a
shortlist — naming one in advance would be inventing customer
demand. The interviews pick the target; this document only sets
the bar it must clear.

### Customer prerequisites checklist

Before any provider work starts for a customer, all of these must
be true:

1. API access confirmed, with a sandbox the team can reach.
2. Credentials issued by the customer, with draft-only scope.
3. Idempotency support confirmed in writing (docs or a test).
4. A named contact and agreed mapping (which of our fields go to
   which of their fields, including currency and tax treatment).
5. Test invoices, POs, and vendors available in the sandbox.
6. A rollback/void procedure agreed (what happens to a draft
   created in error).
7. Data-retention and deletion expectations agreed.
8. Founder approval for that customer and that provider, recorded
   with the exact scope.

## 8. What is blocked

- **Any real external ERP connection.** Blocked until the founder
  approves it for a specific customer and provider, with customer
  requirements and authorized credentials in hand. No connection
  is attempted, tested, or "just tried out" before that.
- **Any real financial posting.** Blocked for the same reason.
  The mock is the only adapter that may run, and it posts to our
  own database only.
- **Provider-specific integration work.** Blocked until the first
  customer and the target ERP are identified through interviews.
  Building an adapter for a guessed provider would be work spent
  on a customer who may never exist.
- **The hosted approval/rejection/posting hold.** Unchanged by
  this document. It lifts only when the founder lifts it after the
  F1/F3 fixes are deployed and verified.

## Sources (code read for this document)

- `apps/api/src/ap_invoice/services/erp_posting.py` — `post_invoice`
  (row lock, replay/mismatch, status gate, audit).
- `apps/api/src/ap_invoice/integrations/erp.py` — mock `post_draft`
  (ON CONFLICT DO NOTHING, `MOCK-` draft id).
- `apps/api/src/ap_invoice/api/invoices.py` — `POST /{id}/post`
  (approver roles, `Idempotency-Key` required).
- `apps/api/src/ap_invoice/config.py` — `erp_adapter = "mock"`;
  `apps/api/src/ap_invoice/main.py` — value echoed in `/health`.
- `supabase/migrations/20261114120000_v1_core_schema.sql` —
  `erp_postings` table and unique constraint;
  `20261115130000_force_rls_app_role.sql` — FORCE RLS.
- `apps/web/lib/api.ts` — `postInvoiceToErp` (fresh random UUID
  per click); `apps/web/app/(app)/invoices/[id]/page.tsx` —
  "Post draft to ERP" button.
- `ARCHITECTURE.md` §14.4 and line 83, 98–99 — quoted where the
  doc and the code disagree (§1).
- Existing posting tests: `test_concurrency.py`
  (same-key race, different-key race),
  `test_invoice_flow.py::test_decision_flow_approve_and_post`,
  `test_security.py` (viewer/clerk cannot post, 403).
