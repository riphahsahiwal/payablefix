# PayableFix — Founder Action Checklist

**Status:** 2026-11-28 (Stream E, Master Completion Mission). **This is the
complete list of founder-only items.** Nothing else in this file is a
founder action, and no item here authorizes spending, a deploy, a
merge, a database change, or customer contact by any agent. Each item
states what the agent needs back: reply with the exact confirmation
shown, in chat. Never paste a password, recovery code, secret, or
token into chat or into any document — confirmations only.

**Reading guide:** "What happens if not done" is the consequence of
inaction, not a threat. Items are independent unless the entry says
otherwise. The hold lift (item 11) and the Gate 5 publish (item 13)
are **separate decisions**: publishing code does not lift the hold,
and lifting the hold does not publish anything.

---

## 1. Enroll in MFA (TOTP authenticator) — Gate 5 is held on this

- **What:** Enroll your own account in Supabase TOTP MFA (authenticator app) for the approver/admin role, so your session reaches AAL2.
- **Why:** MFA enforcement is live in code (approvers/admins at AAL1 answer 403 `MFA_REQUIRED` on every authenticated request). Until you enroll, you cannot use the hosted demo as an approver/admin, and Gate 5 cannot publish — it is held until you confirm enrollment.
- **Exact action:** In your own browser, signed in to the pilot: `/mfa/enroll` → add the factor in your authenticator app → verify once. Store any recovery material offline, in your own secure store. Do not share it with any agent.
- **What happens if not done:** Gate 5 stays held; your approver/admin sessions keep answering 403 `MFA_REQUIRED`; no publish, no approval testing on the live site.
- **What the agent needs back:** Reply in chat: `MFA enrolled [date + time]`. The agent will then run the hosted `/me` AAL2 check and the reset-flow check and report the result. Nothing else is needed from you for this item.

## 2. Execute the S-01 credential rotation (live local credential C)

- **What:** Rotate the live local PostgreSQL superuser password ("credential C").
- **Why:** The S-01 literal is already removed from all operational scripts (closed 2026-11-25, Phase 4b), but the credential itself is REAL and has never been rotated — anything that saw the old literal value still knows the live password. Rotation is founder-only; no agent will do it.
- **Exact action:** Change the superuser password on the local cluster and update `LOCAL_PG_SUPERUSER_PASSWORD` in the repo-root `.env` (untracked) to match. Procedure: `SETUP.md` §4a. Do not paste the old or new password anywhere.
- **What happens if not done:** The old password value remains valid for the local superuser account indefinitely; the S-01 fix stays half-done (literal removed, credential unrotated).
- **What the agent needs back:** Reply in chat: `S-01 rotation done [date + time] — .env updated, local cluster verified up`. The agent will verify the cluster starts and the app role still connects; it will never ask for the value.

## 3. Enable GitHub 2FA before 2026-12-08

- **What:** Enable two-factor authentication on your GitHub account (`riphahsahiwal`, the account that owns the repo and approves every release), with an authenticator app (not SMS).
- **Why:** The account holds the whole product (code, migrations, monitoring workflow, deployment history) and approves every release. GitHub will restrict the account after the deadline if 2FA is not enabled. Full steps: `docs/operations/GITHUB_2FA_CHECKLIST.md` (FR-20).
- **Exact action:** In your own browser, signed in as `riphahsahiwal`: profile photo → **Settings** → **Password and authentication** → **Two-factor authentication** → **Enable two-factor authentication** (authenticator app). Store the recovery codes in your offline store and nowhere else.
- **What happens if not done:** After 2026-12-08 the GitHub account is restricted — no merges, no release approvals, no workflow management — until 2FA is enabled.
- **What the agent needs back:** Reply in chat: `GitHub 2FA enabled [date + time]`. Never send the recovery codes or any authenticator secret.

## 4. FR-01 decision (a) — authorize the restore drill (RPO/RTO/retention + target)

- **What:** Reply authorizing the hosted restore drill, stating the RPO/RTO/retention targets and the drill target (scratch project) you approve.
- **Why:** The FR-01 drill gates all real-data readiness (currently 0%). The runbook and drill procedure are prepared (Stream F); nothing can be executed without your authorization reply. Provisional targets on file are RPO 24 h, RTO 48 h — confirm them or set your own.
- **Exact action:** Reply in chat with the RPO, RTO, and retention you approve, and the scratch target the drill may restore into.
- **What happens if not done:** No drill, no restore evidence, real-data readiness stays 0%, and no real customer data can be accepted.
- **What the agent needs back:** Reply in chat: `FR-01 (a) authorized — RPO [__] / RTO [__] / retention [__] / target [scratch project name]`.

## 5. FR-01 decision (b) — approve the CaseThread pause for a named window

- **What:** Approve pausing the CaseThread project for a named window so the drill can use a scratch target without touching the live project.
- **Why:** The drill needs an isolated target. The pause is the $0 route to one (no second paid project). No pause, drill, or restore is executed without this approval.
- **Exact action:** Name the window (date + start/end time, PKT) in your reply.
- **What happens if not done:** The drill has no approved target and cannot run; FR-01 stays blocked.
- **What the agent needs back:** Reply in chat: `FR-01 (b) approved — CaseThread pause [date] [start]–[end] PKT`.

## 6. FR-01 decision (c) — fresh backup + daily schedule install

- **What:** Authorize a fresh backup of the hosted project and installation of the daily backup schedule.
- **Why:** The only hosted backup (2026-11-25) is already stale — it captured 9 migrations vs 13 live — and the daily schedule was never installed. The drill needs a fresh backup to restore from.
- **Exact action:** Reply authorizing the fresh backup and the daily schedule install.
- **What happens if not done:** The drill restores a stale backup (or nothing), and hosted data keeps aging without a current backup.
- **What the agent needs back:** Reply in chat: `FR-01 (c) authorized — fresh backup + daily schedule install`.

## 7. FR-01 decision (d) — §6 deviation + Auth/MFA procedure

- **What:** Approve the §6 deviation (the drill's documented deviation from the standard procedure) and the Auth/MFA procedure for the drill.
- **Why:** The drill touches Auth identities and MFA state; the procedure for handling them needs your explicit approval before anyone runs it.
- **Exact action:** Reply approving the deviation and the Auth/MFA procedure as prepared in the drill procedure (Stream F).
- **What happens if not done:** The drill cannot run its Auth steps; FR-01 stays blocked.
- **What the agent needs back:** Reply in chat: `FR-01 (d) approved — §6 deviation + Auth/MFA procedure`.

## 8. Decide the fates of the two Render services

- **What:** Decide, for each service, delete or keep: (i) the duplicate service `srv-dc2olfe8bjmc738avtsg`; (ii) the old failed service `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`, not running, not a rollback target).
- **Why:** Both are undecided (register M-13). The old service is a confusion risk — it shares the old service name that `render.yaml` still references — and the duplicate's purpose is unclear. Neither is the live API (`payablefix`, `srv-dbt2h6mi0phs73egp68g`); deleting either does not touch the live service. Recommendation for the old service (delete, after two checks) is in `docs/operations/OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`; no agent will delete anything.
- **Exact action:** In the Render dashboard, confirm the two checks for the old service (nothing points at it; no data lives only in it), then delete or keep each service as you decide.
- **What happens if not done:** Both services stay as they are — no cost, no outage, but the confusion risk stays and every future operator has to re-ask the question.
- **What the agent needs back:** Reply in chat: `Render: duplicate srv-dc2olfe8bjmc738avtsg [delete/keep]; ap-invoice-api srv-dbt1s58ae00c739dvbdg [delete/keep] [date + time]`.

## 9. Look at the Supabase PAT (Management API 403)

- **What:** Look at the Supabase personal access token (PAT) in the Supabase dashboard and check why the Management API returns 403.
- **Why:** The Management API 403 blocks API-based project checks (register M-11). Only you hold the PAT; no agent will work around the 403 or ask for the token.
- **Exact action:** In the Supabase dashboard, check the PAT's scope and expiry. Correct it if it is expired or under-scoped, or confirm it is as intended.
- **What happens if not done:** API-based hosted checks stay unavailable; the SQL Editor pattern stays the only route, and the audit-chain script stays manual.
- **What the agent needs back:** Reply in chat: `Supabase PAT checked [date + time] — [scope/expiry corrected / PAT is as intended]`. Never send the token.

## 10. Run the pricing interviews (10 + 5, founder-led)

- **What:** Run the customer pricing interviews — 10 + 5 founder-led interviews. No agent will contact anyone.
- **Why:** Customer validation is 0 interviews, 0 contacts (register M-08; items E-01–E-04, E-08). First paying-customer readiness cannot move without them. Interview materials are prepared (Stream G); the interviews themselves are yours.
- **Exact action:** Run the interviews and record the date, interviewee (no personal data in the repo beyond what they consent to), and outcome for each.
- **What happens if not done:** Customer validation stays at zero; no interview, agreement, or real-invoice validation exists; commercial readiness does not move.
- **What the agent needs back:** Reply in chat per interview (or in a batch): `Pricing interview [n] done [date] — [outcome: proceed / no / follow-up]`. The agent will record outcomes, not contact anyone.

## 11. Lift the financial-action hold (separate decision — FR-05)

- **What:** Explicitly lift (or keep) the hosted financial-action hold, in force since 2026-11-18.
- **Why:** The hold is what stops all approvals, rejections, and mock ERP postings on the hosted demo. It is a separate decision from publishing code: Gate 5 can publish `db3fd9a` while the hold stays in force, and the hold can only be lifted by your explicit reply.
- **Exact action:** Reply lifting the hold (or confirming it stays) with a date.
- **What happens if not done:** The hold stays in force — no financial action is performed on the hosted demo, including by you as approver, until you lift it. Nothing else is blocked by the hold alone.
- **What the agent needs back:** Reply in chat: `Hold lifted [date + time]` or `Hold stays in force`. No other wording lifts it.

## 12. Read the B-05 final verdict (after 2026-11-29 17:17 PKT)

- **What:** Read the B-05 final verdict once the observation window completes (2026-11-29 17:17 PKT, 28 decided slots) and acknowledge it.
- **Why:** The interim verdict is FAIL (2026-11-27: 10/20 decided slots, 4 success / 6 fail; zero successful probes since 2026-11-24 09:57 UTC). The final verdict decides whether the monitoring schedule is accepted or the D-11 remedy needs a founder decision. The agent produces the verdict; only you can accept it.
- **Exact action:** After 2026-11-29 17:17 PKT, read the final verdict the agent reports and reply with your acknowledgment.
- **What happens if not done:** B-05 stays at interim FAIL with no accepted verdict; the monitoring-schedule question stays open and Area 10 cannot move.
- **What the agent needs back:** Reply in chat: `B-05 final verdict read [date + time] — [accepted / D-11 remedy decision: ___]`.

## 13. Authorize the Gate 5 publish (after MFA — item 1)

- **What:** Authorize publishing `db3fd9a` to the live site, naming the exact commit.
- **Why:** The `db3fd9a` Netlify auto-build CANCELED (build completed, deploy phase skipped — no completed deploy, no preview URL). Gate 5 needs a manual build/retry. The fallback is publishing the Completed `b95c7c2` deploy (one merge behind `main`, identical frontend). This authorization is for the publish only — it does not lift the hold (item 11).
- **Exact action:** Reply authorizing the manual build/retry of `db3fd9a` (the agent will recheck the Netlify credit balance on the billing page first; one retry, ≤ 15 credits). **Stop rule (already in the runbook): if the retry also cancels, the agent stops and reports — it will not burn credits retrying blindly.** If you prefer the fallback instead, say so.
- **What happens if not done:** The published site stays on `f6487d4` (pre-Phase-4a frontend); the Phase 4a web surface (BFF, HttpOnly cookies, CSRF, self-service reset, MFA pages) stays unshipped.
- **What the agent needs back:** Reply in chat: `Gate 5: publish db3fd9a [date + time]` or `Gate 5: publish fallback b95c7c2 [date + time]`. Do not authorize any other commit in this reply.
