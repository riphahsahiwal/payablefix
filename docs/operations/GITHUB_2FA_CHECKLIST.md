# PayableFix — GitHub 2FA Checklist (Founder)

**Scope:** the private repo https://github.com/riphahsahiwal/payablefix and the
founder's GitHub account. **Status:** 2026-11-22.
**Deadline: 2026-12-08** (gate C-8 in `docs/project/REMAINING_GATES.md`).
**This is a founder-side checklist.** The agent cannot enable 2FA for the
founder, cannot see the founder's account settings, and must never ask for —
or handle — the founder's password, recovery codes, or authenticator secrets.

## Why this matters

The repo is private, but it holds the whole product: code, migrations, the
monitoring workflow, and the deployment history. The founder's GitHub account
is also the account that merged the monitoring workflow — so scheduled-run
failure emails go to it — and the account that approves every release. A
compromised account could merge, deploy, or disable monitoring. 2FA is the
cheapest control on that risk, and it costs $0.

## Checklist

- [ ] **1. Enable 2FA on the GitHub account** (`riphahsahiwal`, the account
      that owns the repo and merged the monitoring workflow).
      GitHub → Settings → Password and authentication → Two-factor
      authentication → Enable. Use an authenticator app (preferred) or a
      security key; SMS is the weakest option and should be avoided if an
      authenticator app is available.
- [ ] **2. Save the recovery codes — offline, not in the repo, not in chat.**
      Download/print the recovery codes GitHub shows at setup and store them
      where the founder stores other recovery material (e.g. the password
      manager / secure store he already uses). **Never paste recovery codes
      into chat, a document, or the repo.** If the codes are lost and the
      authenticator is lost, account recovery is a GitHub-support process,
      not something the agent can help with.
- [ ] **3. Confirm the notification email is one the founder reads.**
      GitHub → Settings → Notifications → notification email. This is the
      address scheduled-monitoring failure emails go to (verified 2026-11-18
      as the founder's GitHub notification email; the monitoring workflow's
      failure mail goes to the workflow's creator, not to every watcher).
      Confirm the address is current and that failure emails are not going to
      spam.
- [ ] **4. Check the repo's watch / notification state.** The repo's watch
      state ("Participating" only) does not block monitoring failure mail —
      but confirm the founder still receives failure notifications for the
      repo (Settings → Notifications → System → Actions: "Notify me: on
      GitHub, Email. (Failed workflows only)").
- [ ] **5. Verify a login still works after enabling 2FA.** Sign out and sign
      back in once (founder only, in his own browser) to confirm the second
      factor works before the deadline pressure. **Do not sign out of any
      other platform account to test this** — the standing sessions rule
      (never sign out of platform accounts) still applies elsewhere.
- [ ] **6. Record completion.** One line in `PLAN.md` (or the founder-action
      queue): date 2FA was enabled, method used (authenticator app / security
      key), and that recovery codes are stored. No codes, no secrets in the
      record.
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
- `docs/operations/NOTIFICATION_SETTINGS.md` (this folder) — notification
  settings to confirm alongside 2FA.
- `docs/operations/MONITOR_LIMITATIONS_AND_MANUAL_DISPATCH.md` — why the
  notification email matters.
