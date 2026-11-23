# Admin least-privilege proposal — PayableFix (FR-40 security-first final completion, Phase 9)

- **Tree:** `work/preflight-gate-g` @ `60e6e4e`, tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`
  (verified in code on this tree; all file:line references are to this tree).
- **Date:** 2026-11-23. **Status:** proposal only — no permissions were removed, no Admin
  user was created, no code was changed. The founder decides (FR-38); engineering acts
  only after that decision.
- **Companion:** `FINANCIAL_SECURITY_REVIEW.md` §1 F-01–F-17 (the controls that bind Admin
  today) and §6 (residual risks). The financial review's fresh evidence (217 passed /
  0 failed on this tree) is the evidence base for the "bound that applies" column below.
- **What this proposal does:** separates the current Admin scope into eight capability
  areas, verifies each against the code, compares three options, recommends one, and
  lists the exact implementation tasks for the recommended option and for the
  narrowing option if the founder later chooses it. **No permission is changed by
  this document.**

## §1 — Verified current Admin scope (code truth, not prior reports)

Route/role matrix verified by grep on `60e6e4e` (complete — these are the only
`require_roles` uses in `apps/api/src/ap_invoice/api/`):

| Route | Role gate | File:line |
|---|---|---|
| `POST /exceptions/{id}/decision` (approve / reject) | approver + admin | `api/exceptions.py:26` |
| `POST /invoices` (upload) | ap_clerk + approver + admin | `api/invoices.py:47` |
| `PATCH /invoices/{id}` (correct fields) | ap_clerk + approver + admin | `api/invoices.py:47` |
| `POST /invoices/{id}/rematch` | ap_clerk + approver + admin | `api/invoices.py:47` |
| `POST /invoices/{id}/post` (ERP posting) | approver + admin | `api/invoices.py:48` |
| `PUT /settings` (matching tolerances) | admin only | `api/readonly.py:137` |
| Read / download / export / audit / master data | all authenticated roles (`get_context`) | `api/invoices.py:167,235`, `api/readonly.py:27-97` |

An Admin membership on this tree may therefore do all of the following, with the bounds
shown (bounds verified in `FINANCIAL_SECURITY_REVIEW.md` §1):

| # | Capability area | Admin power | Bound that applies to Admin |
|---|---|---|---|
| 1 | Organization administration | None via API. Memberships can only be created by SQL (no endpoint; `memberships` has no INSERT policy — migration `20261115130000:39-41`); the pilot template's Admin block (`scripts/pilot-users.template.sql:73-79`) is the provisioning path. | Provisioning is a human SQL act, not an API power. Nothing in code limits who may hold Admin once created. |
| 2 | Financial approval | Approve **any PKR total** (no limit) — `services/exceptions.py:274`, limit check is `role != "admin"`. | F1 total/currency guards bind Admin (missing / non-finite / ≤ 0 total, missing/non-PKR currency all block APPROVE — `:237-280`); SoD binds Admin (uploader / last field editor cannot decide — `:217-230`); terminal guard binds Admin (409 `INVOICE_TERMINAL` on approved/posted — `:199-212`). |
| 3 | Exception rejection | Reject any exception. Guards gate APPROVE only, so rejection stays usable even where approval is blocked. | Role + SoD + terminal guard (same as above). |
| 4 | ERP posting | Post an approved invoice — `api/invoices.py:364`, `APPROVER_ROLES`. | Posting-time re-verification binds Admin (`services/erp_posting.py:_verify_approval_still_valid`, `:104-227` — approval record, no rejected exception, decider still a member, F1 on current total/currency/limit; SoD on poster). |
| 5 | Matching-policy configuration | Change matching tolerances — admin-only `PUT /settings` (`api/readonly.py:137`). | Range-validated (C-05): pcts 0–1, amount 0–1,000,000, confidence 0–1, all finite; rejected update leaves settings unchanged; every change audited (`settings_updated`). Tolerance changes touch no invoice rows and do not re-run matches. |
| 6 | Audit viewing | Read the audit log (`GET /audit`) and verify the chain (`POST /audit/verify`) — but so can **every** authenticated role (`get_context`, `api/readonly.py:82,96`). Audit viewing is not an Admin-exclusive power today. | Tenant scoping (RLS); append-only trigger. |
| 7 | Invoice correction | Upload invoices, correct fields, rematch — `CLERK_ROLES` (`api/invoices.py:47`). | Correction/rematch terminal guard binds Admin exactly (`services/invoices.py:1012-1040`, `:1234-1262` — service takes no role). |
| 8 | Vendor administration | **No API surface exists.** Vendors are read-only (`list_vendors`, `api/readonly.py:27`, `get_context`); there is no vendor create/update/delete endpoint. Vendor data comes from seed/data loads. | Nothing to bind; a future vendor-write endpoint would need its own role gate. |

**The one limit that does NOT bind Admin is the approval limit.** The one power Admin
does **not** have is approving a foreign-currency invoice. Admin is otherwise the
single most powerful role in the system: one membership holds financial approval
(unlimited), posting, data mutation, and the configuration that decides what counts
as a match.

Three structural facts matter for every option below:

1. **No Admin membership exists on hosted today** (verified: 2 memberships hosted —
   clerk + approver; P13). The scope is latent until the first Admin is created.
2. **Memberships can only be created by SQL.** There is no API endpoint that creates
   memberships, and `memberships` has no INSERT policy ("The API cannot create them —
   by design", migration `20261115130000:39-41`). Provisioning an Admin means running
   the Admin block of `scripts/pilot-users.template.sql` (or an equivalent
   `INSERT … role='admin'`) against the hosted project. Deferring Admin provisioning
   is therefore a process gate, not a code change.
3. **The role set is a database CHECK constraint:**
   `memberships.role text not null check (role in ('admin', 'ap_clerk', 'approver',
   'viewer'))` (migration `20261114120000:20`). Any new role value needs a migration.
   The seed (`scripts/seed.py:72,74`) creates two local admin users
   (`admin@demo.test`, `other@demo.test`, limit NULL) and uses the admin to decide +
   post seed invoices (`:592-619`) — local dev/E2E only, never hosted.

### FR-38 wording (verbatim, from the founder register on
`work/24pct-final-deliverables` @ `0e3322a`, §2 entry — the code tree's register does
not yet carry FR-38; see `FINANCIAL_SECURITY_REVIEW.md` §6 D-FIN-2)

> **FR-38 — Admin-role scope: intended policy or over-permissive? (P13 legal review)**
>
> - **What you must decide:** is the admin role's current scope the intended policy, or
>   is it over-permissive and in need of narrowing? The API truth (verified in candidate
>   code, `services/exceptions.py:147-148, :214`): an admin may approve any PKR total
>   (the approval-limit check is `role != "admin"`), reject any exception (the guards
>   gate APPROVE only), upload / correct / rematch / read / download / export, post an
>   invoice, and change matching tolerances (admin-only `PUT /settings`). The one limit
>   that DOES bind admin: an admin cannot approve a foreign-currency invoice. Earlier
>   docs overstated admin as "review-only" — that was wrong and is corrected in the
>   Phase 13 legal review.
> - **Why it matters:** if the breadth is intended, nothing changes and the docs now
>   state it honestly. If it is over-permissive, the next admin membership created
>   inherits the full scope — including approving any PKR total and changing the
>   matching tolerances that decide what counts as a match. No admin membership exists
>   on hosted today, so nothing is exercised there yet; the decision is about the scope
>   that will apply when the first admin is created.
> - **Options:** (a) Intended policy — admin keeps the current scope; docs state it.
>   (b) Narrow it — say which powers to remove (e.g. approval above a limit, tolerance
>   changes, or posting), and whether narrowing applies to all admins or a new
>   restricted admin role is needed. (c) Defer — keep the scope, revisit before the
>   first admin membership is created.
> - **Recommended:** (a) or (c) — the scope is coherent for a two-person pilot (the
>   founder is the admin), and narrowing before any admin exists is speculative. Do not
>   pick (b) without naming the powers to remove.
> - **Tradeoffs:** (a) accepts that one role holds every power except foreign-currency
>   approval; (b) is a code + test change with its own verification gate.
> - **Cost:** $0 for the decision; (b) is a scoped engineering change + full-suite
>   re-run.
> - **Product impact:** none until the first admin membership is created; then the
>   decided scope applies.
> - **Engineering follow-up:** if (a)/(c), record the decision in `PLAN.md` and keep
>   the corrected docs. If (b), implement the narrowing with tests on a branch — it
>   rides a later release, not this one.
> - **Exact next step:** reply "(a) intended", "(b) narrow: <powers to remove>", or
>   "(c) defer until first admin".
> - **Reply with:** `FR-38: (a) admin scope intended as-is` (or `FR-38: (b) narrow
>   admin: <powers>` / `FR-38: (c) defer until first admin`).

## §2 — Option (A): retain the current scope

**What changes:** nothing in code, migration, seed, or template. The docs now state
the scope honestly (this proposal + the corrected P13 legal review + the financial
review's §1 table); `PLAN.md` records the founder's (a) ruling when given.

**What stays working:** everything — the seed Admin decides/posts seed invoices, the
E2E fixtures that log in as admin keep passing, the pilot's escalation path works
(above-limit and foreign-currency invoices can be rejected/deferred by Admin; above-limit
PKR invoices can be approved by Admin).

**What breaks:** nothing.

**Migration / rollback implications:** none — no migration, nothing to roll back.

**Risk accepted:** one role holds unlimited financial approval + posting + mutation +
tolerance configuration. The risk is bounded in the pilot only if the Admin is the
founder himself: then "Admin" is just the founder's own account with the powers he
already holds as the person who can change anything. The risk becomes real the moment
a second person holds Admin — at that point (A) means that person can approve any PKR
amount and silently widen tolerances to make anything "match".

**When (A) is right:** the pilot stays two people (clerk + approver) plus the founder
as Admin, and no non-founder Admin is ever created. That is the current shape.

## §3 — Option (B): narrow the scope; separate operational administration from financial approval

**Design (not implemented):** split the role in two, along the eight capability areas
in §1. The exact split is the founder's call; the coherent minimal split, recommended
if (B) is chosen, is:

| New role | Powers (from §1 areas) | Does NOT have |
|---|---|---|
| `admin_ops` (new) — operational administration | 5 matching-policy configuration, 6 audit viewing, 7 invoice correction (upload/correct/rematch), 1 organization administration (membership provisioning by SQL, once created — see note below) | 2 financial approval, 3 exception rejection, 4 ERP posting |
| `admin` (kept, narrowed) — financial administration | 2 financial approval and 3 exception rejection and 4 ERP posting, *within an explicit approval limit* (i.e. remove the `role != "admin"` limit exemption; Admin becomes an approver with a configured limit, possibly a high one) | 5 tolerance changes (move to `admin_ops`); uncapped approval |
| `approver` (unchanged) | 2 up to its limit; 3; 4 | — |
| `viewer` / `ap_clerk` (unchanged) | As today | — |

Notes on the split:

- **Area 6 (audit viewing)** is already universal (`get_context`), so it needs no
  change in either new role — it is listed here only so the separation is complete
  and nobody later "fixes" it by restricting it.
- **Area 8 (vendor administration)** has no API surface today, so it appears in
  neither new role. If a vendor-write endpoint is ever added, its role gate must be
  decided then (natural home: `admin_ops`).
- **Area 1 (organization administration)** is not an API power: memberships are
  created by SQL by whoever holds the database credentials. Splitting the *role*
  does not split *provisioning* — the person who can run the SQL can create either
  role. (B) narrows what a membership can *do*, not who can *create* one; the
  provisioning gate (C) is still needed as a process rule.
- An alternative within (B), if the founder wants a single Admin but capped: keep one
  `admin` role, remove only the limit exemption (Admin approves up to a configured
  limit like any approver) and/or remove tolerance changes from Admin (move `PUT
  /settings` to a new `admin_ops` role). The founder must name the powers to remove —
  (B) without named powers is not implementable, as the register already says.

**What changes (engineering):**
1. Migration: alter the `memberships.role` CHECK constraint to admit the new role
   value(s) (e.g. `'admin_ops'`); decide the fate of existing `admin` rows (keep as
   financial admin, or downgrade — a data decision, not just DDL).
2. Code: `require_roles` on the decision route (`api/exceptions.py:26`) and post route
   (`api/invoices.py:364`) drop `admin` (or keep a narrowed admin);
   `PUT /settings` (`api/readonly.py:137`) moves to the new role;
   `services/exceptions.py:274` and `services/erp_posting.py:223` lose the
   `role != "admin"` exemption (or gain a limit lookup for admin);
   `decide_exception`'s role check (`:214`) updated.
3. Seed + template: `scripts/seed.py` admin users and `scripts/pilot-users.template.sql`
   Admin block updated to the new role(s); E2E fixtures that log in as admin to
   decide/post reworked (seed currently decides + posts as admin, `:592-619`).
4. Tests (TDD, failing first): admin-can-no-longer-decide/post tests, `admin_ops`
   can-change-tolerances / cannot-decide tests, limit-applies-to-admin tests,
   migration test; then the full API suite + E2E security specs re-run.
5. Docs: `ARCHITECTURE.md` §11, `API.md` role matrix, `ACCESS_CONTROL_MATRIX.md`,
   founder register FR-38 closed as (b) with the named powers.

**What breaks / stays working:** the seed Admin can no longer decide/post seed
invoices (seed + E2E need the rework in step 3 — that is the main breakage surface,
and it is test-visible, which is good). Approver/clerk/viewer flows are untouched.
Above-limit PKR invoices lose their escalation path unless a narrowed Admin holds a
high enough limit — the founder must set that limit explicitly, or those invoices
stay undecidable until a higher-limit approver exists. Tolerance changes become
impossible for the financial admin — by design.

**Migration / rollback implications:** the CHECK-constraint migration is forward-only
by project rule (never edit applied migrations). Rollback = a new migration restoring
the old CHECK + a code revert; **but** any `admin_ops` membership rows created in the
meantime violate the restored CHECK, so rollback requires a data step first
(re-assign or delete those rows). That ordering must be written into the rollback
procedure — it is the one genuinely fiddly part of (B). No hosted Admin exists today,
so the data step is currently trivial (zero rows); it gets harder with every Admin
created, which is an argument for deciding (B) *before* the first Admin, not after.

**Cost:** $0 (engineering time only); one scoped change + full-suite re-run + E2E
security specs. Rides a later release, not this one (per the register).

**When (B) is right:** a non-founder Admin is needed (e.g. an operations person who
should configure tolerances but never touch money, or a finance lead who should approve
only up to a stated limit). Until that need exists, (B) is speculative engineering on
a role nobody holds.

## §4 — Option (C): defer new Admin memberships until the founder chooses a policy (FR-38)

**What changes:** nothing in code, migration, seed, or template. The change is a
process gate: **do not run the Admin block of `scripts/pilot-users.template.sql`
(or any `INSERT INTO public.memberships … role='admin'`) until FR-38 is decided.**
The gate is enforceable by inspection — the hosted memberships list (2 rows today)
is the check, and any future Admin row is visible in the same query.

**What stays working:** the clerk + approver pilot flows work exactly as today
(approver limit PKR 500,000; SoD; F1 guards; posting). Local dev/E2E are unaffected
(the seed Admin is local-only and is not a hosted membership).

**What breaks / is unavailable:** the escalation path. Until an Admin exists, an
above-limit PKR invoice cannot be approved by anyone (the approver's limit binds),
and a foreign-currency invoice cannot be approved by anyone at all (it can only be
rejected/deferred). That is the accepted cost of (C) — and it is also the current
state, since no Admin exists hosted today: (C) changes nothing about what works now,
it only forbids changing it without a decision.

**Migration / rollback implications:** none.

**Cost:** $0.

**When (C) is right:** right now. It is the only option that costs nothing, breaks
nothing, and preserves the founder's freedom to pick (A) or (B) later with full
information — including after the first real Admin need appears.

## §5 — Comparison

| Criterion | (A) Retain | (B) Narrow + split | (C) Defer (interim) |
|---|---|---|---|
| Code / migration change | None | CHECK migration + 4 route/service edits + seed/E2E rework | None |
| Risk while no Admin exists | Latent only | Latent only (same) | Latent only (same) |
| Risk once a non-founder Admin exists | Full: unlimited approval + tolerances + posting in one person | Contained: ops cannot touch money; finance capped by a limit | Depends on the later (A)/(B) choice — the gate forces the choice first |
| Escalation path (above-limit PKR) | Works (Admin approves) | Works only if narrowed Admin's limit covers it | Unavailable until an Admin exists |
| Foreign-currency approval | Nobody (Admin cannot either) | Nobody (unchanged) | Nobody (unchanged) |
| Breaks seed / E2E | No | Yes (seed Admin decide/post rework) | No |
| Rollback complexity | None | CHECK restore + data step for `admin_ops` rows | None |
| Reversibility of the decision | Reversible by a later (B) | Harder to undo once `admin_ops` rows exist | Fully reversible — it *is* the deferral |
| Cost | $0 | $0 + engineering + full-suite re-run | $0 |

## §6 — Recommendation (with reasoning)

**Adopt (C) now as the interim rule; expect FR-38 to settle as (A) for the pilot.**

Reasoning:

1. **No Admin exists, so narrowing now protects against a hypothetical.** (B) is real
   engineering (migration + route/service changes + seed/E2E rework + full re-run)
   whose entire benefit accrues only when a non-founder Admin is created. Building
   it before that need exists violates the project's own discipline (no speculative
   changes on the release path) and would delay the release for a role nobody holds.
2. **(A) is coherent for the actual pilot shape.** The pilot is two users plus the
   founder. If the founder is the Admin, the Admin's breadth is the founder's own
   breadth — there is no separation-of-duties gain from splitting a role held by the
   person who can already change the code, the seed, and the database. The honest
   statement is: Admin = founder, and the controls that matter (terminal guards, F1
   total/currency guards, SoD, audit) already bind Admin exactly like everyone else.
   The one place (A) is genuinely weak — unlimited approval — is mitigated in practice
   by the same audit trail that records every decision with its amount, currency, and
   limit, and by the fact that the founder is the only holder.
3. **(C) is the only option that is free, reversible, and decision-preserving.** It
   forbids exactly one act (creating the first Admin membership) until the founder
   speaks, and it can be lifted by a one-line reply. If the founder later wants (B),
   (B) is strictly easier to build *before* any Admin rows exist (rollback data step
   is trivial at zero rows) — (C) preserves that.
4. **The failure mode (C) guards against is concrete, not theoretical.** Without (C),
   the next person who provisions the pilot (following the template, which contains a
   ready-to-run Admin block) creates a full-scope Admin by default. The template's
   Admin block is the trap: it looks like a normal setup step. (C) names it as gated.
5. **The separation in §1 is the durable part of this proposal.** Even under (C) or
   (A), the eight-area split is now written down with verified code locations — so
   when the founder does choose (B), the implementation tasks in §3 are ready and no
   re-verification of the scope is needed.

**Interim safety rule (stated explicitly, as briefed): avoid provisioning Admin
memberships until the founder explicitly decides FR-38.** The founder's one-line
reply closes this: `FR-38: (a) admin scope intended as-is`, `FR-38: (b) narrow admin:
<powers>`, or `FR-38: (c) defer until first admin`. If the reply is (b), the powers
to remove must be named in the same reply — otherwise (b) is not implementable and
the workstream must ask once, not guess.

## §7 — Exact implementation tasks

### If the founder adopts (C) now (recommended interim)

No engineering tasks. Process tasks only:

1. Record the (C) rule in `PLAN.md` and in the founder register (FR-38 entry):
   "No Admin membership is created (no Admin block of
   `scripts/pilot-users.template.sql`, no `INSERT … role='admin'`) until FR-38 is
   decided."
2. Add the same one-line gate as a comment at the top of the Admin block in
   `scripts/pilot-users.template.sql` (`:73-79`) so the next person provisioning
   the pilot sees it in place. (Comment-only change; no behaviour change.)
3. Verification of the gate at any future provisioning step: query the hosted
   memberships list and confirm it still has exactly the 2 pilot rows (clerk +
   approver) before running any membership SQL.

### If the founder later adopts (A)

1. Record the (a) ruling in `PLAN.md` and close FR-38 as (a).
2. No code, migration, seed, or template change. Keep this proposal and the
   financial review as the honest scope record.

### If the founder later adopts (B) — exact tasks, in order

1. **Founder names the powers to remove** (in the FR-38 reply; without this, stop
   — (B) is not implementable).
2. **Migration (TDD):** new migration altering the `memberships.role` CHECK to admit
   the new role value(s) (e.g. `'admin_ops'`); decide the fate of existing `admin`
   rows in the migration's comment. Register it in all four lists
   (`scripts/db-migrate.sh`, `scripts/migrate-ci.py`,
   `scripts/validate-hosted-supabase.sh`, `tests/integration/conftest.py`).
3. **Failing tests first:** admin-can-no-longer-decide/post (as narrowed),
   `admin_ops` can-change-tolerances / cannot-decide / cannot-post,
   limit-applies-to-admin, migration-applies-cleanly. Watch each fail.
4. **Code (minimal, to green):** decision route (`api/exceptions.py:26`) and post
   route (`api/invoices.py:364`) role lists; `PUT /settings`
   (`api/readonly.py:137`) role; remove/adjust the `role != "admin"` exemption in
   `services/exceptions.py:274` and `services/erp_posting.py:223`; role check in
   `decide_exception` (`services/exceptions.py:214`).
5. **Seed + template:** `scripts/seed.py` admin users (`:72,74`) and decide/post
   (`:592-619`) updated to the new role(s); `scripts/pilot-users.template.sql`
   Admin block updated.
6. **Verification gate:** full API suite + E2E security specs re-run green on the
   branch; rollback procedure written (CHECK restore + data step for `admin_ops`
   rows, §3).
7. **Docs:** `ARCHITECTURE.md` §11, `API.md` role matrix,
   `ACCESS_CONTROL_MATRIX.md`; FR-38 closed as (b) with the named powers.

## §8 — What this proposal does NOT do

- It does not remove any permission from production (nothing was removed; nothing
  can be removed from a role nobody holds).
- It does not create an Admin user (none was created, locally or hosted).
- It does not change any code, migration, seed, or template.
- It does not decide FR-38 — only the founder does that. **FR-38 remains open and
  pending.**
- It does not cover the HttpOnly migration (FR-16), JWT revocation, or the F-1/F-2
  matching follow-ups — those are in `FINANCIAL_SECURITY_REVIEW.md` §4/§6.
