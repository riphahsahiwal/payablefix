# PayableFix — GitHub 2FA Checklist (Founder) — FR-20

**Scope:** the private repo https://github.com/riphahsahiwal/payablefix and the
founder's GitHub account (`riphahsahiwal`, the account that owns the repo and
merged the monitoring workflow).
**Deadline: 2026-12-08.** As of 2026-11-25, **13 days remain**.
**Status:** refreshed 2026-11-25 (Phase 4b, `work/final-p4b-ops`). Substance
unchanged from the 2026-11-22 version; steps made exact, authenticator-first.
**This is a founder-side checklist.** The agent cannot enable 2FA for the
founder, cannot see the founder's account settings, and must never ask for —
or handle — the founder's password, recovery codes, or authenticator secrets.
The founder personally authenticates and personally stores the recovery codes.

## Why this matters

The repo is private, but it holds the whole product: code, migrations, the
monitoring workflow, and the deployment history. The founder's GitHub account
is also the account that merged the monitoring workflow — so scheduled-run
failure emails go to it — and the account that approves every release. A
compromised account could merge, deploy, or disable monitoring. 2FA is the
cheapest control on that risk, and it costs $0.

## Before you start (2 minutes)

- [ ] **0a. Know your GitHub password.** GitHub asks for it before enabling
      2FA. If it is not at hand, recover it first — do not start the flow
      without it.
- [ ] **0b. Install an authenticator app** on your phone if you do not
      already have one (any standard TOTP app — e.g. Google Authenticator,
      Microsoft Authenticator, 1Password, Aegis). This is the method to use.
- [ ] **0c. Have your offline store ready** — the place you keep other
      recovery material (password manager / secure store). The recovery
      codes GitHub shows at setup go there and nowhere else.

## Checklist

- [ ] **1. Enable 2FA with an authenticator app (not SMS).** In your own
      browser, signed in as `riphahsahiwal`: profile photo (top right) →
      **Settings** → **Password and authentication** → **Two-factor
      authentication** → **Enable two-factor authentication**. When GitHub
      offers methods, choose **Authenticator app** (TOTP). A security key /
      passkey is an acceptable alternative. **Do not choose SMS** — it is
      the weakest option and the register explicitly rules it out when an
      authenticator app is available. Scan the QR code with the
      authenticator app, enter the 6-digit code GitHub asks for, and
      confirm. Do not share the QR code, setup key, or any code with the
      agent or anyone else.
- [ ] **2. Save the recovery codes — offline, not in the repo, not in chat.**
      On the screen GitHub shows right after enabling 2FA, download or
      print the recovery codes and store them in the offline store from
      step 0c. **Never paste recovery codes into chat, a document, or the
      repo.** If the codes are lost and the authenticator is lost, account
      recovery is a GitHub-support process, not something the agent can
      help with. Check the codes are actually saved (open the store entry)
      before closing the GitHub tab.
- [ ] **3. Confirm the notification email is one you read.** GitHub →
      Settings → **Notifications** → notification email. This is the
      address scheduled-monitoring failure emails go to (the workflow's
      failure mail goes to the workflow's creator, not to every watcher).
      **Check the address itself:** older docs record
      `abdullahmughal1749@gmail.com` as the GitHub notification email, but
      that address stopped being the primary on the Google account on
      2026-11-04 — if it is still listed, confirm it is still read, or
      switch it to the confirmed account email
      `abdullahhshafiquee@gmail.com` (the public contact / account email
      on brand accounts). Also confirm failure mail is not going to spam.
- [ ] **4. Check the repo's notification state.** Settings →
      Notifications → **System → Actions**: "Notify me: on GitHub, Email.
      (Failed workflows only)". The repo's watch state ("Participating"
      only) does not block monitoring failure mail — but confirm you still
      receive failure notifications for the repo.
- [ ] **5. Verify a login still works after enabling 2FA.** Sign out of
      **GitHub only** and sign back in once (in your own browser) to
      confirm the second factor works before the deadline pressure. **Do
      not sign out of any other platform account to test this** — the
      standing sessions rule (never sign out of platform accounts) still
      applies elsewhere.
- [ ] **6. Record completion.** Reply with exactly one line (no codes, no
      secrets in the record):

      `FR-20: 2FA enabled [date], authenticator app, recovery codes stored offline`

      The agent records it in the decision register and closes gate C-8.
- [ ] **7. After 2026-12-08, confirm the gate is closed.** If 2FA is not
      enabled by the deadline, record that the gate is still open and the
      reason — do not silently drop the item.

## What not to do

- Do not share the authenticator setup (QR code, setup key, recovery codes)
  with the agent or anyone else.
- Do not store 2FA secrets in the repo, in a document, or in chat.
- Do not enable 2FA on a shared or team account as a substitute — the account
  that owns the repo is the account that needs it.
- Do not treat enabling 2FA as a substitute for the other gates: it does not
  back anything up, does not fix the monitoring lateness (C-9), and does not
  authorise real-data use.

## Related documents

- `docs/project/REMAINING_GATES.md` — gate C-8.
- `docs/project/FOUNDER_DECISION_REGISTER.md` — FR-20 (§2 + §1A C-12).
- `docs/operations/NOTIFICATION_SETTINGS.md` (this folder) — notification
  settings to confirm alongside 2FA (FR-21).
- `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` — why the
  notification email matters.
