# PayableFix — Final launch checklist (2026-11-16)

**Status: all four items PASS (2026-11-17 ~00:37 PKT). The final
GO/NO-GO report is `docs/final-go-no-go-report-2026-11-17.md` — verdict
GO. The restricted demo is NOT yet approved to open.** It opens only on
the founder's explicit approval of that GO decision.

## The four founder tasks

### 1. Separate strong passwords for the two pilot users — PASS (2026-11-17 ~00:05 PKT)

**Done (founder):** confirmed — both pilot users have separate, strong
passwords, without sharing the values.

**Verified (agent):** both users' `updated_at` is past the baseline
(approver `2026-11-16 19:08:53.086342+00`, clerk `2026-11-16
18:41:59.884577+00`), and both users have signed in with the new
passwords since (clerk 23:40 PKT, approver 23:49 and 00:08 PKT).
**Honest limit:** separateness and strength cannot be
independently verified without the values, and the values
must never be shared — so this item rests on his
confirmation, with the timestamp advance as supporting
evidence. A sign-in also touches `updated_at`, so the
timestamp alone does not prove a password change.

### 2. Netlify Deploy Preview visibility back to Private — PASS (2026-11-17 ~00:19 PKT)

**Done (founder):** changed the visibility himself — Production Public,
Deploy Preview Private.

**Verified (agent):** read-only browser check of the dashboard —
Production Public, Deploy Preview Private. Free plan, 239.5 of 300
credits remaining.

### 3. Approver web sign-in — PASS (2026-11-17 ~00:37 PKT)

**Done (founder, in the live browser):** signed in as
the approver, `abdullahshafique2019@gmail.com`, with the
new password. Dashboard loaded (24 invoices, 9 open
exceptions), refresh kept the session, sign-out returned
to the login page.

**Verified (agent):** the approver's `last_sign_in_at`
is `2026-11-16 18:49:48.45577+00`, past the baseline
`18:08:42.936942+00` — the sign-in really happened.

**The role-display defect is FIXED and verified live.**
Commit `9799b28` reads the role from the user's membership for the
active tenant; Netlify deploy `6afb534d90896e485e34b2f8` is Published.
Approver live check 00:08 PKT: "Role: Approver" + "Approval limit:
500000.0000". Clerk live check 00:37 PKT: "Role: AP Clerk", no
approval-limit line. Both sign-outs returned to the login page.
Web suite 59 passed, lint 0 errors, build exit 0.

### 4. Real screen-reader walkthrough — PASS (2026-11-17 ~00:16 PKT)

**Done (founder, with real Windows Narrator):** the walkthrough PASSED.
He found no blocking accessibility issues.

**Verify:** his confirmation (above). Any blocker he finds goes into
the launch decision as an open item, not as a pass — none was found.

**Why it matters:** the automated a11y checks (16) pass,
but no real screen-reader pass has been done. This is
checklist item 9, founder-side since Phase 3.

## Standing conditions (preserved, not re-decided)

- **$0 budget.** All three services on free plans, $0
  this month. No paid tier, no payment method added by
  the agent, no automatic upgrade.
- **Synthetic data only.** No real customer invoices or
  sensitive business data.
- **Mock ERP.** No real ERP integration, no real
  payments. Postings are mock-only.
- **Text-layer OCR only.** Scanned invoices go to manual
  review; scan OCR stays disabled.
- **RLS, audit integrity, human approval.** Unchanged
  and verified (final validation report, 2026-11-16).
- **Backup and restore remain DEFERRED BY FOUNDER.**
  No backup exists and no recovery readiness is claimed.
  If the pilot data is lost, it is re-seeded and every
  decision since seeding is lost. That is the accepted
  risk.

## Final step — the launch decision

**APPROVED by the founder 2026-11-17 ~00:42 PKT.** PayableFix is open
as a **restricted, synthetic-data-only internal demo** for the two
pilot users only. The GO/NO-GO report is
`docs/final-go-no-go-report-2026-11-17.md` (verdict GO, approval
recorded in §10). Operating instructions:
`docs/restricted-demo-operating-instructions-2026-11-17.md`.
**This is NOT approval to onboard customers, process real invoices,
connect a real ERP, or incur charges. Do not expand the scope without
his explicit authorization.** The protected-route and expired-session
browser outcomes remain *checked, not passed* — their verification
must be completed before any real-data use.

## Baselines (recorded 2026-11-16 ~23:22 PKT)

- Approver `abdullahshafique2019@gmail.com`:
  `updated_at 2026-11-16 18:08:42.938792+00`,
  `last_sign_in_at 2026-11-16 18:08:42.936942+00`.
- Clerk `abdullahshafique9d16363@gmail.com`:
  `updated_at 2026-11-16 18:08:43.936156+00`,
  `last_sign_in_at 2026-11-16 18:08:40.721174+00`.
- Both timestamps are from the agent's 23:08 PKT
  verification-battery session mint, not from a founder
  sign-in. Any advance after that point means a real
  sign-in or record change happened.
