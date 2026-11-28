# PayableFix — AP Invoice Exception Agent

> An AI-assisted accounts-payable workflow that reads supplier invoices, matches them against purchase orders, goods receipts and contract prices, and sends only the *exceptions* to a human approver, with a tamper-evident audit trail.

**Product name:** PayableFix (named by the founder, 2026-11-15). The repository codename is "AP Invoice Exception Agent".

**Status:** **Live restricted demo** — not pre-MVP and not a planning project. The demo is open to exactly two pilot users, with synthetic data only and a mock ERP. It is not open to customers, real invoices, real ERP systems, or charges. See [docs/restricted-demo-operating-instructions-2026-11-17.md](docs/restricted-demo-operating-instructions-2026-11-17.md).

**Live demo:** https://payablefix.netlify.app · **API:** https://payablefix.onrender.com · **Production code:** `main` @ `db3fd9a` (merged 2026-11-27). Published frontend is Netlify deploy `f6487d4` (commit `f6487d4`, 2026-11-24 — it predates the Phase 4a auth change, so the live site still runs the pre-4a auth model until Gate 5 publishes `db3fd9a`); live API is Render deploy `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`. **The `db3fd9a` Netlify auto-build CANCELED** (build completed, deploy phase skipped — no completed deploy, no preview URL), so Gate 5 needs a manual build/retry of `db3fd9a`; if the retry also cancels, stop and report — do not burn credits retrying blindly. Fallback is the `b95c7c2` deploy (Completed, one merge behind `main`, identical frontend).

## What it does

1. Upload an invoice (PDF or image, ≤ 10 MB). The original is hashed (SHA-256) and stored immutably in a private bucket; a second upload of the same file is rejected as a duplicate.
2. Extract supplier, dates, line items, tax and totals into a strict schema with per-field confidence. Hosted extraction is text-layer only; scanned documents go to manual entry (see "Known limitations").
3. A **deterministic engine** runs the four-leg match: purchase order, goods receipt, contract price, tax/total rules, plus duplicate detection. The engine is pure code — no LLM, no randomness.
4. A **template explainer** writes an evidence-based explanation for each exception from the match findings. There is no live LLM in the loop: `LLM_PROVIDER=none` is the default, and the explainer returns template text even if another provider is configured. The LangGraph "human checkpoint" in the explainer is auto-confirmed by the service immediately; the real human gate is step 5.
5. A human approves or rejects. Approval requires the Approver or Admin role, respects segregation of duties (the uploader — or the last field editor — cannot decide), and respects the approver's PKR limit. Only then is a *draft* posted to the mock ERP with an idempotency key.
6. Every step is written to an append-only, hash-chained audit log.

> **Principle:** AI reads and explains. Deterministic code decides. Humans approve. The AI never decides whether money is paid.

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15 + React 19 + TypeScript, hosted on **Netlify Free** (`apps/web/netlify.toml`) |
| API | FastAPI + Pydantic (Python 3.12), hosted on **Render Free** as a Docker container |
| Database, auth, files | Supabase Free (Postgres 17, Auth, private Storage bucket `invoice-originals`) |
| OCR | PDF text layer first; locally RapidOCR (default) or Tesseract; **hosted runs `text_layer` only** |
| LLM | None. Explanations are templates (`LLM_PROVIDER=none`); no provider is wired in |
| Agent flow | LangGraph explainer (template-only) + read-only MCP server (`ap-agent-mcp`) |
| Money | Python `Decimal` / Postgres `numeric(18,4)` — never floats |
| Testing | pytest, Vitest, Playwright, custom eval harness |
| Monitoring | 6-hourly GitHub Actions probe (site, API health, auth-path 403) |

The frontend was previously planned for Vercel. It runs on Netlify Free instead, because Netlify's free plan allows commercial use and Vercel Hobby forbids it (founder decision 2026-11-16; see [docs/zero-budget-launch-plan.md](docs/zero-budget-launch-plan.md)).

## Quick start (local development)

```bash
git clone https://github.com/riphahsahiwal/payablefix.git ap-invoice-agent && cd ap-invoice-agent
cp .env.example .env            # fill in values; see SETUP.md
make setup                      # installs backend + frontend deps
make db-migrate                 # apply supabase/migrations to the local Postgres
make seed                       # loads synthetic vendors, POs, GRNs, contracts, invoices
make dev                        # API on :8000, web on :3000
```

Local development uses a local PostgreSQL 16 cluster (see `scripts/db-start.sh`), not the Supabase CLI/Docker stack. Full instructions, exact versions, and troubleshooting: [SETUP.md](SETUP.md).

**Auth modes.** Locally the API runs a stub password login (`AUTH_PROVIDER=stub`, JWT valid 8 h). Hosted, password login is disabled (the endpoint returns 403) and sign-in goes through Supabase Auth. There is no self-registration and no password-reset flow in the code.

**Coding-agent bootstrap:** give [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md) to a coding agent before asking it to install skills or configure development MCP servers. It distinguishes developer tooling from the product's own read-only MCP server.

## Documentation

| Doc | Purpose |
|---|---|
| [PRD.md](PRD.md) | Problem, users, scope, requirements, metrics |
| [DESIGN.md](DESIGN.md) | UI principles, tokens, components, states |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design, auth, integrations, ADRs |
| [DATABASE.md](DATABASE.md) | Schema, migrations, RLS, retention |
| [API.md](API.md) | REST endpoints and MCP tools |
| [RULES.md](RULES.md) | Engineering standards |
| [AGENTS.md](AGENTS.md) | Persistent instructions for AI coding assistants |
| [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md) | One-time agent skills, MCP and development-environment bootstrap |
| [MEMORY.md](MEMORY.md) | Decisions, lessons, gotchas |
| [SETUP.md](SETUP.md) | Environment and debugging |
| [TESTING.md](TESTING.md) | Test strategy and evaluation |
| [PLAN.md](PLAN.md) | Milestones and task tracking |
| [docs/operations/](docs/operations/) | Monitoring, incident runbook, recovery, release checklist for the live demo |
| Phase A assessment | `docs/completion/project-assessment.md` on branch `docs/project-assessment` (draft PR #3, unmerged) — the authoritative inventory of what is and is not done |

## The restricted demo (what is live)

- **Two pilot users only:** one AP Clerk (no approval authority) and one Approver (limit **PKR 500,000**). Accounts are created by the founder; there is no sign-up.
- **Synthetic data only.** The seed is 20 vendors, 60 POs, 80 GRNs, 15 contracts, 24 invoices. Never upload real client documents.
- **Mock ERP only.** Postings are deterministic `MOCK-<hash>` drafts; nothing reaches a real ERP.
- **Free hosting only.** Netlify Free, Render Free, Supabase Free. No payment method is on file anywhere; at a free-tier limit the services pause instead of billing.
- **Financial-action hold.** The F1/F2/F3 security fixes are merged and deployed (PR #4, merged 2026-11-19 as `e79a952`; live on `main` @ `db3fd9a` — backend Render deploy `dep-dc4r94lg1s2s73fheccg` @ `b95c7c2`, frontend Netlify deploy `f6487d4`), but **the hold is still in force** — no approvals, rejections, or mock ERP postings are performed on the hosted demo until the founder explicitly lifts it. The known at-risk invoice is INV-2026-207 (USD 342,694.42, open `CURRENCY_MISMATCH` exception) — it stays open and undecided, and under the fail-closed guards it could not be approved by anyone even after the hold lifts (non-PKR).

## Known limitations (honest list)

- **No hosted backup or restore that can be relied on.** One hosted backup was created 2026-11-25 (66 tables, 8 auth users, 23 storage files, 3.6 MB) — it is already **stale** (9 migrations captured vs 13 live) and the daily schedule was never installed. No restore of hosted data has ever been performed. Labelled **NOT VERIFIED** until an authorized restore succeeds. If the hosted database vanished, everything since that backup would be lost.
- **OCR is not production-ready.** Overbilling recall on the realistic eval set is 0.5833 against the project's own ≥ 0.95 gate (the frozen set scores 1.0 — the two sets measure different things; see ARCHITECTURE.md §14.3). Hosted extraction is text-layer only; scans fail extraction and need manual entry.
- **Security fixes merged; the published frontend still runs the pre-4a auth model.** The F1 fail-closed approval guards, F2 security headers + Secure cookies, and F3 sign-out fallback are merged and deployed (see ARCHITECTURE.md §11–§12). Phase 4a (SSR HttpOnly session cookies, BFF proxy, CSRF, token revocation, Supabase-native password reset, TOTP MFA) is merged to `main` (`1a3a9ee`) and its API half is live on Render (`b95c7c2` — logout revocation evidenced hosted 2026-11-27), but the published frontend `f6487d4` predates Phase 4a, so the live site still uses JavaScript-readable cookies and the browser Supabase client — and still has no self-service password reset — until Gate 5 publishes `db3fd9a`. The CSP is interim (`'unsafe-inline'`; `'unsafe-eval'` in development only).
- **Hosted session expiry is not independently verified.** Local stub-mode tests pass; a live browser check has not been performed.
- **No password-reset flow on the live site yet.** Reset exists on `main` (Supabase-native, ARCHITECTURE.md §11) but the published frontend `f6487d4` predates it; it reaches the live site only when Gate 5 publishes `db3fd9a`.
- **Coverage is measured; the full E2E suite and the eval harness still run locally only.** CI runs five jobs (API, web, secret scan, `pip-audit`, E2E smoke) plus a Docker-smoke gate; see [TESTING.md](TESTING.md) §11. Last CI on `main` @ `db3fd9a` (run `46044731539`): 7/7 jobs success (API 590 passed / 4 skipped). Web coverage floor is at WARN (68.43% < 79.0). The full E2E suite was last verified 57/57 on the frozen post-hotfix tree; 62 test calls exist in the spec files on `db3fd9a` — re-measure before citing a current pass figure.
- **No real customer validation.** Zero interviews, zero prospects, no price set. The validation kit exists on branch `docs/validation-kit` (unmerged).

## Important limits

- Not an FBR-licensed integrator. Tax-authority transmission is out of scope; partner with a licensed integrator later.
- Demo uses **synthetic data only**. Never upload real client documents.
- Not accounting, tax or legal advice.
- No `LICENSE` file exists in this repository yet, despite older references to one. Do not assume a licence until the founder adds it.
