# Cost and Free-Tier Review — PayableFix (Final 24% program, §21)

**Date:** 2026-11-22. **Agent:** DOCS workstream.
**Scope:** cost of the proposed releases (docs candidate `0b51182`, code
candidate A `8dcb9a9`, master-report updates), the free-tier position of
every service, OCR resource limits, CI cost, and first-customer
infrastructure cost estimates. All execution stayed $0: no merge, no
deploy, no publish, no setting changed, no preview created, no production
Supabase change, no hosted financial action.

## 1. Headline verdict

| Item | Verdict |
|---|---|
| Netlify balance | **NOT freshly verified in this task — 192.8/300 remaining is the last verified reading (2026-11-22 00:42 PKT).** See §2 for why it could not be re-read here and the exact re-check step. Gap B-10 stays OPEN. |
| Docs-candidate merge | **$0 / 0 credits** (merge commit with `[skip netlify]`). |
| Code-candidate-A merge + deploy | **15 credits + ~0.1–0.2 compute drift** (one Netlify production publish; Render redeploy $0). At the last verified balance: 192.8 → ~177.6 remaining. |
| Master-report updates | **$0 / 0 credits** (docs-only, `[skip netlify]`). |
| Total planned spend for the whole release sequence | **~15.2 credits, $0.** |
| Render-only release of the code candidate? | **No** — shipped web code changed; a Netlify publish is required for the web half (§4). |
| CI | **$0** — verified running green on this repo (§8). |
| First-customer infrastructure | **$0 at pilot scale**; first paid rungs total ~$61/mo worst case, estimates only (§9). |

## 2. Netlify credits — the balance was NOT re-verified (read this first)

**Last verified reading: 192.8/300 remaining (107.2 consumed, 7 production
deploys / 105 credits), verified 2026-11-22 00:42 PKT, billing period Nov 15
– Dec 14, 2026.** Source: `docs/operations/KNOWN_GOOD_DEPLOYMENTS.md`
(RC-3 record), restated consistently in `COLD_START_AND_RESOURCE_LIMITS.md`
and `INFRASTRUCTURE_AND_SUBPROCESSORS.md`. The 15-credit RC-3 deduction
posted after the release; the 0.1 difference from the expected 192.9 is
compute-usage drift. **This task does NOT assume that figure is current —
it reports it as the last verified reading and flags the gap.**

**Why it could not be re-read here (honest limitation, not a skip):**

- There is **no Netlify connector, CLI, or API token path in this
  environment**. `~/workspace/custom-connectors/` holds only
  `custom.legacy-render` and `custom.legacy-supabase`; `which netlify`
  finds no binary; there is no `netlify.toml` in the repo and no stored
  Netlify credential tooling. The 00:42 PKT reading came from the
  **Netlify dashboard billing page**, which needs a signed-in browser
  session — and this workstream (subagent) has no live-browser access.
- The execution report already records this as gap **B-10**: "Netlify
  credits need a post-RC-3 re-check — UNCHANGED. Nothing new — no fresh
  balance read in this program. The last verified reading remains
  192.8/300 (2026-11-22 00:42 PKT). Re-read the balance before any
  publish decision; treat a <30-min-old reading as provisional (billing
  lags ~15–30 min)."
- No credential was sought, read, or used. No Netlify setting was
  touched and no build or publish was triggered.

**Exact re-check step (for the coordinator / a browser-capable agent):**
Netlify dashboard → site `payablefix` → Billing → General; record credits
remaining, credits consumed, production-deploy count, and period dates;
re-read immediately before the step-2 publish and treat a reading less
than 30 minutes old as provisional. If the balance is below ~30 credits,
stop and tell the founder — do not publish (see §3).

**What WAS checked live in this task (read-only, no auth):**

- `curl https://payablefix.netlify.app/` timed out after 20 s (HTTP 000,
  0 bytes, 2026-11-22). `curl https://payablefix.onrender.com/health`
  also timed out after 20 s. Both are consistent with the Render free
  service sleeping (15-min idle spin-down; first request can take minutes
  — see §5) and a slow egress path; **neither proves an outage and
  neither says anything about the credit balance**. The monitoring
  workflow's probes succeed on schedule (§8), so the sites are up.
- `gh run list --repo riphahsahiwal/payablefix --branch main` (read-only):
  CI run `44939877740` (post-RC-3 merge) **success**; monitoring probes
  **success** as recently as 2026-11-22 06:53 UTC. See §8.

### Netlify rates (public pricing, verified against Netlify's docs 2026-11-22)

Source: Netlify credit-based pricing docs
(`docs.netlify.com` — credit-based pricing plans) and pricing page,
cross-checked against the project's own `COLD_START_AND_RESOURCE_LIMITS.md`
table, which matches on every line.

| Metered item | Cost | Notes |
|---|---|---|
| Production deploy (publish to the production branch) | **15 credits each** | Flat, per publish, whatever the change size. Only *published* production deploys cost; a failed build that never publishes costs nothing. |
| Bandwidth | 20 credits / GB | |
| Compute (functions, builds, preview server) | 10 credits / GB-hour | This is the drift source: the RC-3 publish posted 107.2 consumed against an expected 107.1. Budget ~0.1–0.2 credits of drift per publish. |
| Web requests | 2 credits / 10,000 | |
| Free-plan allotment | **300 credits / month, hard limit** | No payment method on file, no auto-recharge option on Free. At zero, **all sites pause until the next cycle**. There is no way to buy more on Free and no charge to dispute. |
| Billing period | Nov 15 – Dec 14, 2026; **reset Dec 15, 2026** | Per the RC-3 record. |
| Deploy Previews | **Cost nothing** (unlimited on Free) | Previews are built for pull requests. This program uses **no PRs** (standing rule), so **no preview has been created by any workstream** and none will be by the release merges (direct merges, not PRs). Branch pushes do not build unless branch deploys are enabled, and every workstream commit in this program carries `[skip netlify]`, which Netlify documents as skipping that push's build. |

**Headroom at the last verified balance:** 192.8 credits ≈ **12 more
production publishes** before the Dec 15 reset (192.8 / 15 ≈ 12.8, less
drift and ordinary bandwidth/request/compute use). One publish leaves
~177.6; a publish plus a rollback republish leaves ~162.4. The balance is
comfortable for the planned single publish but is not inexhaustible —
releases stay batched, never one commit at a time.

## 3. Expected cost of each proposed release

| Release | Netlify | Render | Supabase | CI | Total |
|---|---|---|---|---|---|
| Step 0 — precondition patch (C-1/C-2/C-4 docs fixes) | 0 (`[skip netlify]`) | 0 | 0 | 0 (no push to main / no PR) | **$0** |
| Step 1 — docs-candidate merge (`0b51182` + patch) | 0 (merge commit with `[skip netlify]`; docs-only changes do not get a publish — `RELEASE_CHECKLIST.md` §3) | 0 (no API change) | 0 | $0 (post-merge CI on main — see §8) | **$0** |
| Step 2 — code-candidate-A merge + deploy (`8dcb9a9`) | **15 credits + ~0.1–0.2 drift** (one production publish) | 0 (redeploy; no per-deploy charge) | 0 (no migration) | $0 | **~15.2 credits, $0** |
| Step 3 — master-report updates (7 docs files) | 0 (`[skip netlify]`) | 0 | 0 | 0 | **$0** |
| Step 4 — coverage/perf re-measurement | 0 | 0 | 0 | 0 | **$0** |
| **Whole sequence** | | | | | **~15.2 credits, $0** |

**Rollback cost if the step-2 publish fails verification:** one more
publish to restore the previous known-good deploy = **another 15
credits** (a published deploy that fails the smoke test costs 15 to
publish *and* 15 more to roll back — which is why the smoke test runs
*before* publishing, not after; `COLD_START_AND_RESOURCE_LIMITS.md` §4).
Rollback targets: Netlify `6b01eda00da4112d6b93b5c8` (@ `23d622d`),
Render `dep-dc0jj5m1egvs7385fp1g` (@ `804e36f`) — per
`KNOWN_GOOD_DEPLOYMENTS.md`. (Note: `RELEASE_CHECKLIST.md` §5 still names
the older 2026-11-17 targets; that is contradiction C-4 in the
reconciliation, fixed by the step-0 patch.)

**What does NOT cost credits:** failed builds that never publish; docs-only
merges with `[skip netlify]`; branch pushes (no branch-deploy builds in
this setup, and every workstream commit carries the marker); Deploy
Previews (none created — no PRs); CI runs (§8).

## 4. Is a Netlify production publish required for the code candidate? — YES. Is a Render-only release possible? — NO (not as the candidate).

Verified from the diff `23d622d → 8dcb9a9`:

- **Shipped web code changed — 4 files, +55/−8:**
  `apps/web/app/(app)/exceptions/[id]/page.tsx`,
  `apps/web/app/(app)/invoices/page.tsx`,
  `apps/web/app/(app)/page.tsx`, `apps/web/lib/api.ts` (incl. the
  exact-decimal money-formatting fix — digit-by-digit formatting, no
  float rounding — and invoice/exception page changes). These are
  user-facing; the RC-3 web bundle does not contain them.
- **API changed — 7 source files** (`services/invoices.py`,
  `services/erp_posting.py`, `services/exceptions.py`, `api/invoices.py`,
  `auth.py`, `integrations/erp.py`, `services/repo.py`) → a Render
  redeploy IS required (production backend is `804e36f`; the candidate's
  backend differs). No migrations.
- The remaining web changes are tests only (vitest/e2e specs) and need no
  publish by themselves.

A **Render-only** release would ship the API (new guards, terminal
approved-invoice behaviour, ERP/reliability fixes) while the web stayed
on the RC-3 bundle: users would keep the old money formatting and the old
invoice/exception pages, and the old web's approved-invoice correction
flow would meet the new 409 `INVOICE_TERMINAL` instead of the 200 it
expects. That is a partial release, not Candidate 1A, and it is not what
the founder would be approving. **The candidate needs both halves:**
Render redeploy first (verify `/health` + read-only smoke), then Netlify
publish, then hosted smoke checks — the deployment order in
`FINAL_RELEASE_CANDIDATE_PACKAGE.md` (Candidate 1A). Auto-publishing
stays LOCKED; the publish is a dashboard action after backend
verification, per the RC-2/RC-3 pattern.

## 5. Render — current tier and limits

| Item | Position |
|---|---|
| Service | `payablefix` (`srv-dbt2h6mi0phs73egp68g`), **Free tier**, Oregon, **Auto-Deploy Off**, live deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` (RC-2 recovery, 2026-11-21). Backend unchanged by RC-3, so no Render redeploy was needed for RC-3. |
| Free tier | **512 MB RAM, 0.1 CPU (less than 1 CPU), 750 instance-hours/month per workspace, 5 GB bandwidth, 500 build minutes.** |
| Sleep behaviour | Spins down after **~15 min idle**; first request after idle can take ~1 min (in this task the `/health` curl timed out at 20 s — consistent with a sleeping free service waking, not evidence of an outage). Spun-down services do not consume instance-hours. 750 hrs covers one always-on service (~730 hrs/month); a second always-on service would not fit. |
| What happens at the limit | Free services suspend for the rest of the month. |
| Redeploy cost | **$0** — no per-deploy charge; manual dashboard redeploy (Auto-Deploy Off means a push to main never silently deploys — if it is ever on, that is configuration drift to report, not to fix quietly). |
| Old service | `ap-invoice-api` (`srv-dbt1s58ae00c739dvbdg`) — old, failed, not running. Not a rollback target. Deletion is a founder decision (gate C-10 / D-13); see `OLD_RENDER_SERVICE_DELETION_RECOMMENDATION.md`. Do not delete it without that decision. |
| First paid step (estimate) | Starter $7/mo (0.5 CPU / 512 MB, always-on, no spin-down). Note: Starter buys continuity, not RAM — it is still 512 MB. Standard 1 CPU / 2 GB is $25/mo. (Public Render pricing, Nov 2026; marked as estimate.) |
| Verification status | Tier/deploy/Auto-Deploy state are **dashboard-only** — not re-verified in this task. The figures above are the RC-3 record (`KNOWN_GOOD_DEPLOYMENTS.md`) cross-checked against public Render free-tier documentation (512 MB, 750 hrs, 15-min sleep), which matches on every line. |

## 6. Supabase — Free-tier limits relevant to the pilot

Project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), ap-southeast-1,
**Free, `ACTIVE_HEALTHY`, spend cap on**, 7 migrations applied hosted
(6 per Gate B read-only check 2026-11-23 + `20261123120002` applied
2026-11-24, Path H),
schema `v1+v2-applied` (RC-3 record; pre-B-04 code). Limits below are Supabase's published Free
plan (pricing page, Nov 2026), cross-checked against the project's own
`COLD_START_AND_RESOURCE_LIMITS.md` / `INFRASTRUCTURE_AND_SUBPROCESSORS.md`
— matching on every line.

| Limit (Free) | Value | Pilot position |
|---|---|---|
| Database size | 500 MB per project | Data is kilobytes — far inside. At the limit the project turns read-only. |
| File storage | 1 GB (50 MB max file upload) | Invoice files in bucket `invoice-originals`; far inside. |
| Egress | 5 GB + 5 GB cached / month | Far inside at pilot scale. |
| Monthly active users (Auth) | 50,000 | Pilot is a handful of users. |
| API requests | Unlimited | — |
| Active projects | 2 per organization | This project is one of them; a scratch project for the hosted backup drill (D-16) would need one of the two slots or a pause. |
| Inactivity | **Pauses after 7 days without activity** | Data is preserved; the app goes dark until manually resumed from the dashboard. The monitoring probes (§8) keep activity up, but a quiet pilot week is the trip risk. |
| Automatic backups / PITR | **None on Free** (Pro: 7 days daily) | **This is the binary gate.** There is no hosted backup and no restore path today (gate G-3 / D-02). No real customer data until D-02 is authorized. See `BACKUP_RESPONSIBILITIES.md`. |
| Log retention | 1 day | — |
| Database compute | Shared CPU, 500 MB RAM | — |
| First paid step (estimate) | Pro $25/mo per org (8 GB disk, 100 GB storage, 250 GB egress, daily backups kept 7 days, never pauses) | (Public Supabase pricing, Nov 2026; marked as estimate.) |

No production Supabase change was made or is proposed in this release
sequence (no migration in either candidate). Usage-vs-limit figures are
dashboard-only and were not re-read here; the RC-3 record says "within
limits; data is kilobytes; spend cap on."

## 7. OCR resource limits

Measured, not estimated (ADR-0005, 2026-11-15; P2 eval, 2026-11-21):

| Engine | Peak RSS (measured) | Fits Render Free 512 MB? |
|---|---|---|
| RapidOCR (`rapidocr-onnxruntime` 1.4.4) | **652 MB bare / 693 MB in-app** (2026-11-15, single 200-DPI scan); **max ~766 MB** (2026-11-21, 17-case eval); ~680 MB in the cross-engine read | **No.** Bare floor already exceeds 512 MB; a combined API+OCR container needs ~850 MB. |
| Tesseract | **~139–148 MB** | **Yes, in principle** — the only engine that fits a 512 MB host. Needs a hosted smoke test before it is claimed (not yet done). |
| Text layer (pdfplumber/PyMuPDF) | Negligible | Yes — this is what hosted runs. |

**Consequences (all already decided, none new):**

- Hosted runs `OCR_ENGINE=text_layer` only (ADR-0005, decided
  2026-11-15). Scanned PDFs/images go to manual entry. The candidate's
  `ARCHITECTURE.md` §14.3 already corrects the old unsourced "~1.3 GB"
  figure for RapidOCR — the measured figures above are the sourced ones.
- PaddleOCR's runtime is broken on this VM (`NotImplementedError`, oneDNN
  / PIR) — RapidOCR is the working local engine; the `paddleocr` engine
  value stays in code for environments where PaddlePaddle works.
- An OCR-bearing worker needs **≥1 GB RAM** and is **deferred to a
  founder decision**. Candidate $0 hosts named in ADR-0005 (to evaluate,
  none created): Oracle Cloud Always Free (1 GB VM, needs a card for
  signup) or Hugging Face Spaces free CPU (2 vCPU / 16 GB, sleeps when
  idle). Both need a founder account decision; neither is promised in
  public copy. No cost is incurred by deferring.
- OCR runs synchronously in the upload request (seconds per page;
  extraction bounded by a 120 s request timeout, Tesseract by a 300 s
  subprocess timeout). P2 eval latencies: RapidOCR mean 18.7 s / max
  31.0 s; Tesseract mean 31.3 s (300 s timeout included). Both engines
  fail closed on `poor_scan`/`skew` (0 false auto-approvals).

## 8. CI costs — $0 (verified on this repo)

- **GitHub Actions standard runners are free on public repositories,
  with no minute cap** (GitHub billing docs, Nov 2026). On private
  repositories the Free plan includes $12/month of compute (~2,000
  standard Linux minutes at $0.006/min; the allowance is dollar-based
  since 28 Oct 2026). Either way this project's CI is $0 at its current
  volume.
- **Verified live in this task** (`gh run list --repo
  riphahsahiwal/payablefix --branch main`, read-only, 2026-11-22):
  post-RC-3-merge CI run `44939877740` **success** (3m22s); monitoring
  probes **success**, most recent 2026-11-22 06:53 UTC
  (`44995714142`, 32 s). Runs are completing — there is **no
  billing-blocked status on this repo**. (The billing-blocked note in
  the wider program memory concerns GitHub Actions on a *different*
  repo; it does not transfer to `riphahsahiwal/payablefix` and must not
  be cited for it.)
- **CI runs only on push to `main` + pull requests** (`ci.yml`
  `on: push: branches: [main]`, `pull_request:`). Branch pushes cost no
  minutes — which is why all workstream verification in this program is
  local-only and recorded as such. The monitoring workflow probes every
  6 h (00:17/06:17/12:17/18:17 UTC) — also $0 on the same terms.
- The Docker smoke job builds the production image on PRs touching
  `apps/api/**`; no PRs in this program, so no such builds ran here.

## 9. Potential first-customer infrastructure costs (estimates only)

All figures in this section are **estimates from public pricing pages
(Nov 2026), marked as such** — not quotes, not commitments, and not
spending. Nothing below is authorized or needed now.

| Trigger | First paid step (estimate) | When it bites |
|---|---|---|
| Netlify credits run out mid-cycle (300/mo hard limit) | Personal $9/mo (1,000 credits) or Pro $20/mo (3,000 credits). Extra credit packs: 500 for $5 (Personal), 1,500 for $10 (Pro). | Only if publish cadence + traffic outgrow 300/mo. One publish = 15 credits; ~12 fit in the current balance. |
| Render API must not sleep (demo reliability) | Starter $7/mo (always-on; still 512 MB). | First live demo / pilot where a 1-min cold start is unacceptable. |
| Render API needs >512 MB (e.g. in-service OCR) | Standard $25/mo (1 CPU / 2 GB). | Only if OCR moves into the API service — currently deferred by ADR-0005. |
| Supabase needs backups / no pause / >500 MB | Pro $25/mo (daily backups 7 days, 8 GB disk, never pauses). | **The hosted backup gate (D-02) is the first real cost conversation**: the backup decision may land on Pro, or on a founder-authorized manual process that stays $0. Not decided; do not pre-spend. |
| CI outgrows free allowance (only if the repo were private) | $0 on a public repo; $12/mo included compute on private Free. | Not applicable at current volume. |
| **Worst case, all first rungs at once** | **~$61/mo** (Netlify Personal $9 + Render Starter $7 + Supabase Pro $25 + Standard API $25 is $66; the realistic first step is Personal + Starter + Pro = **$41/mo**) | Illustrative only. The pilot is designed to stay $0 until the first paying customer; the $0 rule means none of this is spent without explicit founder approval. |

What stays $0 regardless: the docs, the code, the local test databases,
the eval harness, GitHub, and every step of the release sequence in §3
except the single 15-credit publish (credits, not money — and the Free
plan has a hard limit with no payment method on file, so no charge is
possible even if credits run out; the sites would pause instead).

## 10. What was NOT verified / open items

1. **B-10 — Netlify balance re-check (OPEN).** Last verified 192.8/300,
   2026-11-22 00:42 PKT. Re-read from the dashboard before the step-2
   publish (§2). No fresh balance exists anywhere in this program.
2. **Render dashboard state (tier / Auto-Deploy / live deploy /
   instance-hours used)** — dashboard-only; last verified in the RC-3
   record. The `/health` curl in this task timed out (sleeping free
   service), which is not a verification either way.
3. **Supabase dashboard state (usage vs limits, project health)** —
   dashboard-only; last verified `ACTIVE_HEALTHY` in the RC-3 record.
4. **Hosted counts** (24 invoices / 15 / 9 open / 6 / 2 / 81) — last
   verified in the RC-3 record, not re-read here (execution report
   §28.11).
5. **D-02 hosted backup** — the binary gate; no backup exists, no
   procedure has been executed against the hosted project. Founder
   decision owed; nothing in this review pre-empts it.
6. **PR #6 docs vehicle** — OPEN, DRAFT, head `docs/overhaul`
   (verified `gh pr view 6`, 2026-11-22). Decided at release step 1;
   it does not change any cost figure here.

## Sources

- Repo (verified revisions): `KNOWN_GOOD_DEPLOYMENTS.md`,
  `COLD_START_AND_RESOURCE_LIMITS.md`, `INFRASTRUCTURE_AND_SUBPROCESSORS.md`,
  `BACKUP_RESPONSIBILITIES.md`, `RELEASE_CHECKLIST.md` (candidate
  `0b51182`); ADR-0005 (main `23d622d`); ADR-0008 + `OCR_EVAL_27PCT.md`
  (code candidate A `8dcb9a9`); execution report §§28/31/32 + gap B-10
  (docs branch `9f695c8`); `ci.yml` triggers.
- Live read-only checks (2026-11-22): `gh run list` (CI + monitoring
  runs green); `curl` timeouts to `payablefix.netlify.app` and
  `payablefix.onrender.com/health` (20 s each — sleep/latency, not a
  verdict).
- Public pricing (Nov 2026, via web search 2026-11-22): Netlify
  credit-based pricing docs (300 credits Free, 15/production deploy,
  20/GB bandwidth, 10/GB-hour compute, 2/10k requests, deploy previews
  free); Supabase pricing (500 MB DB, 1 GB storage, 5 GB egress, 50k
  MAU, 2 projects, 7-day pause, no Free backups, Pro $25/mo); Render
  free tier (512 MB, 750 hrs, 15-min sleep, Starter $7/mo, Standard
  $25/mo); GitHub Actions billing (standard runners free on public
  repos; $12/mo included compute on private Free).
