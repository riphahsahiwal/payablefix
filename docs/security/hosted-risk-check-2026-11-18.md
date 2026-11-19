# Hosted risk check — PayableFix pilot (2026-11-18)

Read-only exposure assessment for the F1 approval-limit finding, run
under the founder's 2026-11-18 authorization. SELECT-only queries
against the hosted Supabase project `ap-invoice-pilot`
(`aizmwpvdherbyuznpzur`, ap-southeast-1) via the authorized
`custom.supabase` connection. No writes, no stored procedures, no
verification routines, no credential or record changes. Audit rows
were read, not modified.

## Result in one paragraph

**No completed approval bypassed the PKR 500,000 limit, and no
approver holds a NULL limit on hosted.** The live exposure is exactly
one open exception: `CURRENCY_MISMATCH` on invoice `INV-2026-207`, a
USD invoice totalling 342,694.42 — numerically under the PKR 500,000
limit, so the ordinary approver could approve it today under the
current code. There are zero NULL-total invoices on hosted.

## Counts (denominators)

| Scope | Count |
|---|---|
| Invoices | 24 |
| Open exceptions | 9 of 15 total |
| Completed approvals (approve + reject) | 6 |
| Memberships | 2 |
| Audit events | 81 |

## At-risk invoices (2 of 24)

| Invoice | Currency | Total | Status | Risk |
|---|---|---|---|---|
| `INV-2026-207` | USD | 342,694.42 | exception | non-PKR currency |
| `CN-2026-001` | PKR | −201,231.30 | matched | negative total (credit note) |

Zero invoices have a NULL total, a NULL currency, or a zero total.
`CN-2026-001` is a credit note (negative totals are legitimate for
credit notes) and is `matched`, so it has no open exception and
cannot be decided. It was reviewed, not flagged as an exposure.

## Open exceptions on at-risk invoices (1)

| Exception | Invoice | Reason | Status |
|---|---|---|---|
| `3e5a80f2-f0fb-424d-959f-c317b1b1a1d4` | `INV-2026-207` (USD 342,694.42) | `CURRENCY_MISMATCH` | open |

This is the live exposure. The F1 fix in this PR makes an approver
decision on it fail closed (`CURRENCY_NOT_SUPPORTED`); admin remains
the escalation path.

## Approver memberships

| Role | Approval limit |
|---|---|
| approver (pilot approver) | 500,000.00 |
| ap_clerk (pilot clerk) | NULL (correct — a clerk cannot decide) |

Zero approver memberships have a NULL limit. The F1a latent risk
(a NULL-limit approver being silently unlimited) is not present on
hosted; the regression test guards it anyway.

## Completed approvals (6) — none bypassed

| Invoice | Currency | Total | Decision | Decided by |
|---|---|---|---|---|
| `INV-2026-200` | PKR | 213,247.00 | approve | seed (see below) |
| `INV-2026-200` | PKR | 213,247.00 | approve | seed |
| `INV-2026-201` | PKR | 578,743.98 | reject | seed |
| `INV-2026-201` | PKR | 578,743.98 | reject | seed |
| `INV-2026-202` | PKR | 448,993.00 | approve | pilot approver |
| `INV-2026-203` | PKR | 286,970.98 | approve | pilot approver |

Both live approvals are PKR and under the 500,000 limit. The two
rejects have no financial effect (a rejection authorizes nothing),
and their totals are shown only for completeness.

## Audit evidence

All six decisions have matching `exception_decided` audit events
(ids 59, 60, 62, 64, 70, 79). Each payload records the decision,
reason, invoice id, and approval id — but not the invoice total or
currency at decision time.

## Uncertainties (what this check cannot establish)

- **Decision-time values:** invoice totals and currencies are
  *current* values. A total corrected after a decision would change
  the stored value, so a past decision's amount can only be bounded
  by the current state, not proven. No historical total/currency
  snapshot exists in the audit payload.
- **Seeded decisions:** the four seeded approvals carry
  `decided_by = NULL` in the `approvals` table; their audit events
  name the seed admin UUID (`33333333-3333-4333-8333-333333333333`)
  as actor. Attribution for those four rests on the audit payload,
  not on the approvals table.
- **Membership limits:** the approver limit shown is the current
  value; a limit changed after a decision would not be visible here.
  Both live approvals are dated 2026-11-16 and the limit has not
  been reported changed since.

## Queries used (reproducible, SELECT-only)

- Denominators: counts of invoices, open/total exceptions,
  approvals, memberships, audit events.
- At-risk invoices: `total IS NULL OR currency IS NULL OR
  currency <> 'PKR' OR total <= 0`.
- Open exceptions joined to at-risk invoices.
- All memberships, with and without the `auth.users` email join.
- All approvals joined to their invoice's current currency/total
  and the decider's current role/limit.
- All `exception_decided` audit events with payloads.
