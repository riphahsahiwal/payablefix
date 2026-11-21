# PayableFix — Remaining Gates

**Date:** 2026-11-18. Every gate below needs the founder or a
hosted action; none can be cleared by the agent alone.

## Gates that block real-data use (P0)

| Gate | What clears it | Who | Cost |
|---|---|---|---|
| G-1 Security release | **DONE 2026-11-19:** PR #4 approved naming `76254bf`, merged (merge commit `e79a952`), Render redeploy `dep-dbvgqaks728c73e54bb0` live, Netlify deploy `6aff0d15` published, hosted smoke tests passed (approver login, limit PKR 500,000.00, 24/9 counts, INV-2026-207 still open, dialog closed without submitting, no financial action) | Founder | 15 Netlify credits (spent; 208.3/300 remaining) |
| G-2 INV-2026-207 guard probe | **RESOLVED 2026-11-19 by founder decision: live probe DECLINED.** Evidence instead: safe local reproduction with the exact hosted figures (403 for approver + admin) + read-only hosted inspection (still open/undecided, denominators unchanged). Do not re-ask. | Founder | $0 |
| G-3 Hosted backup + restore | Founder authorises the first backup and a restore drill; RPO/RTO targets set 2026-11-19 (provisional: RPO 24h, RTO 48h) | Founder | $0–25/mo (may need Supabase Pro for a scratch slot) |
| G-4 Hosted session expiry | Verified in a real browser before any real-data use | Founder | $0 |
| G-5 Hosted hold lifted | Only after G-1 passes and the founder explicitly lifts it. G-1 passed 2026-11-19; **the hold is still in force — NOT lifted.** | Founder | $0 |

## Gates that block merges (P1)

| Gate | What clears it | Who |
|---|---|---|
| M-1 Reliability branch E2E | **Satisfied** — 39/39 on `fix/matching-reliability` (superuser caveat); superseded by the clean confirmation: **39/39 on the local integration candidate as the app role** (2026-11-19, log `e2e-candidate-run1.log`) | Agent (local) |
| M-2 `SUPPORTED_CURRENCY` unification | **Satisfied on the integration candidate** — `erp_posting` imports the constant from `services.exceptions` (`77c2cd2`, identity verified); the same cleanup applies at merge time | Agent (at merge) |
| M-3 CI smoke-job validation | **Satisfied in CI** — run 4 (44390399428) GREEN: approve/reject 4/4, login 5/5. **Local smoke re-run also DONE** (2026-11-19): approve/reject 4/4 + login 5/5 after one contention-flake re-run | CI (done); local re-run agent |
| M-4 B1 E2E verification | **CLOSED 2026-11-21:** the RC-3 candidate `release/rc-3` @ `90ea8ac` verifies the B1 fix at E2E level — full local E2E 38/39 + login 5/5 re-run + retry-proof 5/5 (effectively 39/39 as `ap_invoice_app`), including the approve flow rendering the exception detail with the total; CI E2E smoke 9/9 on the exact head (run 44930425865). Evidence in `RELEASE_APPROVAL_PACKAGE_RC3.md` §6. The RC-3 release itself still needs the founder's separate merge/deployment approval. | Agent (done); Founder (release approval) |
| M-5 Merge approvals | Founder approves each branch merge (PR #4 first, then reliability, F2, B1, CI, docs). **CLOSED 2026-11-21 for PR #17:** merged as `804e36f` and deployed to Render (deploy `dep-dc0jj5m1egvs7385fp1g`, live) — see `RELEASE_APPROVAL_PACKAGE_RC2_RECOVERY.md` §12. Next release still needs a separate founder approval. | Founder |
| M-6 Docker-layout startup verification | **SATISFIED 2026-11-21:** the RC-2 `_ROOT` Docker-layout bug is fixed on PR #17 (`deadc91`); full API 315/2/0, E2E 39/39 as `ap_invoice_app`, production image built + started locally with `/health` ok and the restricted role confirmed; the new `docker-smoke` CI gate is GREEN on the PR (run 44813285251) and runs on every PR touching `apps/api/**` and every push to `main`. **RELEASED 2026-11-21:** PR #17 merged as `804e36f` (tree == `deadc91` tree, exact); post-merge CI green on both workflows (CI 44875341925, Docker smoke 44875341913); Render deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` live, `/health` ok. **Limitation:** making it a *blocking* required check needs GitHub branch protection, unavailable on a free private repo (403) — founder decision (Pro upgrade or public repo); founder declined a GitHub upgrade in the 2026-11-21 release approval. Until then it is mandatory by release procedure: every release package must cite its run ID and conclusion. | Agent (done); Founder (branch-protection decision) |

## Gates that block the first paid pilot (P2/P3)

| Gate | What clears it | Who |
|---|---|---|
| C-1 Currency policy | Formal policy: which currencies, who converts, at what rate, who approves | Founder |
| C-2 Credit-note workflow | Separately specified workflow for zero/negative totals | Founder |
| C-3 Price | Founder sets a price (discovery framework ready; none exists) | Founder |
| C-4 Pilot terms | DPA / privacy / retention / deletion terms; pilot agreement | Founder |
| C-5 Customer evidence | Founder leads discovery interviews; findings recorded in the scorecard | Founder |
| C-6 First target ERP | Chosen from interview evidence (no vendor assumed) | Founder |
| C-7 Notification settings | Netlify / Render / Supabase alerts confirmed (only GitHub's are verified) | Founder |
| C-8 GitHub 2FA | Enabled before 2026-12-08 | Founder |
| C-9 Monitoring lateness | 18:17 UTC slot observed; remedy applied if the pattern continues | Founder (PR route) or agent (toggle) |
| C-10 Old Render service | Fate of failed `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) decided | Founder |

## What is NOT a gate

- The `chore/session-expiry-test` merge (next justified
  release, merge commit not squash) — deferred by decision,
  not blocking.
- The `netlify.toml` ignore rule — deferred as a future
  improvement; must never suppress real app changes.
- PR #3 (project assessment) — stays open and separate; it is
  a record, not a release.
- The `docs/validation-kit` merge — stays unmerged; the kit is
  used from its branch.
