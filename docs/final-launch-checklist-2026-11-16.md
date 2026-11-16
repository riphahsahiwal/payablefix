# PayableFix — Final launch checklist (2026-11-16)

**Status: the final hosted validation report is ACCEPTED
as a successful technical milestone (founder, 2026-11-16
23:21 PKT). The restricted demo is NOT yet approved to
open.** It opens only on the founder's explicit approval
of the launch decision, after all four items below pass.

## The four founder tasks

### 1. Separate strong passwords for the two pilot users

**Do (founder, in the Supabase dashboard):**
Authentication → Users → open each user → set a new
password. One password per user, each strong and
different from the other. **Never send a password in
chat** — not the old one, not the new ones.

**Verify (agent, after he confirms):** both users'
`updated_at` later than the baseline recorded tonight
(approver `2026-11-16 18:08:42.938792+00`, clerk
`2026-11-16 18:08:43.936156+00`), plus his confirmation.
**Honest limit:** separateness and strength cannot be
independently verified without the values, and the values
must never be shared — so this item rests on his
confirmation, with the timestamp advance as supporting
evidence. A sign-in also touches `updated_at`, so the
timestamp alone does not prove a password change.

**Why it matters:** both users still share the single
simple test password set on 2026-11-16 ~21:55.

### 2. Netlify Deploy Preview visibility back to Private

**Do (founder, in the Netlify dashboard):** Project
configuration → General → Visitor access → Edit
visibility → set **Deploy Preview: Private**.
Production stays **Public** — that is his confirmed
choice.

**Verify (agent, after he confirms):** read-only browser
check of the visibility settings — Production Public,
Deploy Preview Private.

**Why it matters:** previews are currently Public,
which contradicts his own "keep previews private"
instruction. A preview deploy must never expose the
app to anonymous visitors.

### 3. Approver web sign-in

### 3. Approver web sign-in — PARTIAL PASS (23:50 PKT)

**Done (founder, in the live browser):** signed in as
the approver, `abdullahshafique2019@gmail.com`, with the
new password. Dashboard loaded (24 invoices, 9 open
exceptions), refresh kept the session, sign-out returned
to the login page.

**Verified (agent):** the approver's `last_sign_in_at`
is `2026-11-16 18:49:48.45577+00`, past the baseline
`18:08:42.936942+00` — the sign-in really happened.

**Defect found: the dashboard's "Role:" line is blank**
— it does not show "Approver". Cause: the frontend
renders `Role: {user.role}` from a top-level `role`
field, but `/auth/me` returns the role nested under
`memberships[]`. The same defect hides the role for the
clerk too. Display only — role enforcement is
server-side and verified. **Fix proposed:** take the role
from the first membership in the web app + a regression
test with the real `/auth/me` shape + Netlify redeploy.
Redeploy needs the founder's approval. **This item is
not fully passed until the role displays.**

### 4. Real screen-reader walkthrough

**Do (founder or a pilot user, with a real screen
reader):** sign in as the clerk and walk through
dashboard → invoice list → invoice detail → exception
detail → the approve flow as the approver → sign out.
Note anything that cannot be reached, read, or operated,
and anything that is confusing.

**Verify (agent, after he confirms):** his confirmation
plus the walkthrough notes he provides. Any blocker he
finds goes into the launch decision as an open item, not
as a pass.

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

When all four items above pass verification, the agent
presents the **final restricted-demo launch decision**
for the founder's explicit approval: a short summary of
what passed, what is still open (if anything), and the
exact scope of the demo (the two pilot users only,
synthetic data only, no external users invited).
**No external users are invited automatically, and the
demo does not open until he explicitly approves.**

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
