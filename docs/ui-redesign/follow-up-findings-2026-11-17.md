# PayableFix follow-up findings — 2026-11-17

Founder order 18:11 PKT: investigate the Netlify credit drop, add an
expired-session regression test, record the "Invoice total —" issue, keep
the demo unchanged and $0. No production deployment, billing change, new
service, or demo change was made.

## Summary

- **The 15.2-credit drop is explained:** Netlify charges a flat 15 credits
  per production deploy, and the drop was the 15:37 PKT publish itself
  (15 credits) plus ~0.2 credits of fractional usage. The docs deploys
  cost nothing.
- **The expired-session regression test exists and passes** (5 tests), on a
  branch — not merged, not deployed, because merging to `main` would
  trigger a production deploy.
- **The "Invoice total —" issue is recorded** in the UI backlog (B1).
- **The demo is unchanged and $0 holds.**

## 1. Netlify credits — the drop, explained

- **Period usage (Nov 15 – Dec 14, 2026), 76.3 credits used of 300:**
  5 production deploys × 15 credits = 75, web requests 0.3, functions
  compute 0.8, bandwidth 0.2. There is **no separate build-minutes
  credit line** — builds are metered but not charged in credits.
- **The 238.9 → 223.7 drop (15.2):** the 238.9 reading was taken just
  before the 15:37 PKT publish's charge posted. The drop is that publish
  (15 credits) plus ~0.2 credits of Nov 17 fractional usage (bandwidth
  3.5 MB, ~679 requests, 0.012 GB-Hrs functions).
- **The docs deploys are exonerated:** 4:54 PM (`52abd48`) and 4:56 PM
  (`145bfd0`) both ended Canceled with the build skipped (2.3 s and
  2.5 s), never published, no 15-credit charge. Only 5 production
  deploys exist in the period, all identified.
- **Balance:** 223.7 / 300 remaining, Free plan, $0.00, no card saved,
  "no overage charges ever".

### Prevention — recommendations only, nothing changed

1. **`netlify.toml` ignore rule for docs-only changes — recommended.**
   Skips the build when a push touches only docs, so a docs push can
   never cost a 15-credit publish. Caveat: the commit that adds the rule
   itself triggers one more production build/publish (15 credits) unless
   it is canceled in the dashboard before publishing, as the two docs
   pushes were. Needs founder approval — it changes build behaviour.
2. **Disable deploy previews — not recommended.** Previews do not incur
   the 15-credit production fee (they only use build minutes), and they
   are useful. Would have avoided five morning preview builds on Nov 17,
   but that saves minutes, not credits.
3. **Lock auto-publishing — optional.** Stops new publishes from `main`
   until unlocked; adds a manual step to every real release.
4. **Restrict deployment methods to Git only — minor hardening**, no
   cost effect.
5. **Batch doc-only changes and cancel their deploys in the dashboard**
   — the process that already happened twice at $0 cost. No config
   change needed.

## 2. Expired-session regression test — added and passing

- **File:** `apps/web/e2e/session-expiry.spec.ts` — 5 tests, all passing
  locally (6 passed including setup, 1.8 m): expired token, garbage
  token, every protected route (`/`, `/invoices`, `/exceptions`), a valid
  session invalidated mid-session, and a 401 on revalidation
  (`GET /auth/me`). Each asserts the redirect to `/login` with no app
  content, and the expired-token test also asserts the rejected token is
  cleared.
- **One false start, fixed in the test, not the app:** the first run
  failed 5/5 because my helper asserted `clerk@demo.test` must be absent
  after the redirect — but the local login page itself lists the demo
  accounts, so that address is present while signed out. The helper now
  asserts the sign-in form is visible instead; the re-run is green.
- **Scope note:** the suite runs in stub mode, so the Supabase refresh
  path itself is only reachable with a Supabase project configured. The
  test pins the shared outcome — "no usable session → token cleared →
  redirect to /login" — which is the same code path
  (`AuthProvider`, `lib/auth.tsx`).
- **Status:** committed on branch `chore/session-expiry-test`, **not
  merged, not deployed**. Merging to `main` would trigger a production
  deploy (15 credits) and needs the founder's approval. No production
  credentials were touched (local demo accounts only).

## 3. UI backlog

- `docs/ui-redesign/backlog.md` created. **B1 — "Invoice total —" flash
  on the exception detail page** (open, minor): cause, evidence, and
  suggested fix recorded. It is the only entry.

## 4. Demo and $0 — unchanged

- Live deploy is still `6afc2e54` (commit `658e8b7`). No production
  deploy, billing change, new service, or demo-access change.
  Netlify 223.7/300 ($0.00); Render Free and Supabase Free as verified
  in the production verification report.

## Founder decision — 2026-11-18 (report accepted)

- The UI redesign milestone is **complete**. No production deployment
  now; no paid upgrade or scope expansion without authorization.
- **`[skip netlify]`** in commit messages is the standing procedure for
  documentation-only commits (Netlify-documented: skips that push's
  build; the changes ride on the next unmarked deploy).
- The **`netlify.toml` ignore rule is NOT implemented** — kept as a
  future improvement. Any eventual rule must not suppress real
  application changes.
- The session-expiry tests stay on branch `chore/session-expiry-test`
  and go into the next justified release after review — never a deploy
  solely for test additions.
- B1 stays in the UI backlog. Hosted Supabase session expiration remains
  **not independently verified** — the new tests run in local stub mode
  only.
- **Priority shift:** collect useful pilot feedback and validate
  commercial demand before building additional features.
