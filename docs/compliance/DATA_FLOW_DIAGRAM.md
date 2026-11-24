# PayableFix — Data-Flow Diagram

**Scope:** the hosted demo (production `main` @ `23d622d`, RC-3;
candidate `work/21pct-final-combined` @ `df333b8` where noted).
**Status:** 2026-11-23 (reconciled Phase 13 — see
`docs/compliance/FIRST_CUSTOMER_COMPLIANCE_ADDENDUM.md` §21). Text
diagram — no external diagram tool, no data leaves this document. All
hosted data is synthetic test data.

## System map (text)

```
                    ┌─────────────────────────┐
                    │  Pilot user (browser)   │
                    │  clerk / approver only  │
                    └──────┬──────────────────┘
                           │ HTTPS
                           ▼
              ┌────────────────────────────┐
              │  Netlify — web (Next.js)   │
              │  payablefix.netlify.app    │
              │  deploy 6b01eda0 @ 23d622d │
              └──────┬─────────────────────┘
                     │ HTTPS, API calls
                     ▼
        ┌──────────────────────────────────┐
        │  Render — API (FastAPI)          │
        │  payablefix.onrender.com         │
        │  deploy dep-dc0jj5m1 @ 804e36f   │
        │  /health: ok / up / mock / none  │
        │  (schema_version: `v1+v2-applied` on production; the candidate
        │   returns the latest migration filename — B-04, see
        │   `docs/operations/MONITORING.md` §2 item 2)          │
        └──────┬───────────────┬───────────┘
               │               │
      SQL (app role)   Storage API (signed URLs)
               │               │
               ▼               ▼
┌────────────────────────────┐  ┌───────────────────────────┐
│  Supabase — Postgres       │  │  Supabase — Storage       │
│  ap-invoice-pilot          │  │  bucket invoice-originals │
│  20 tenant tables, RLS +   │  │  (private by design)      │
│  FORCE RLS; audit_events   │  └───────────────────────────┘
│  append-only, hash-chained │
└──────────────┬─────────────┘
               │ Auth (JWT verification)
               ▼
        ┌──────────────────┐
        │  Supabase Auth   │
        │  (JWTs; password │
        │  login disabled  │
        │  on hosted API)  │
        └──────────────────┘

  Supporting, no customer data flows through them:
    GitHub (repo + CI + 6-hourly monitoring probes — public URLs only,
            one bogus-login probe expecting 403)
    Netlify / Render / Supabase dashboards (founder only)
```

## Flows, step by step

### F1 — Upload an invoice (clerk)

1. Browser → Netlify web → Render API: upload request with the Supabase Auth
   JWT (Supabase Auth session cookie, Secure flag on `https:`).
2. API (as restricted role `ap_invoice_app`, tenant-scoped) stores the file in
   the private bucket `invoice-originals` via a signed URL; the file is never
   exposed via a public URL.
3. API extracts fields (hosted OCR is **disabled** — the pilot runs on the
   text layer; a scanned PDF fails to manual entry, never to a guess).
   Measured OCR accuracy on scans is far below the production gate, so
   this is a capability limit, not a configuration choice: on the 98-case
   realistic scan set, overbilling recall is **0.75 (Tesseract) /
   0.5833 (RapidOCR)** against the 0.95 gate (`PRICE_ABOVE_PO` recall
   0.4167 / 0.25). The "1.0" figure sometimes quoted is the **text-layer**
   V1 set (200/200, all gates passing) — that set has no OCR in it, so it
   says nothing about scan accuracy. Hosting: neither engine fits the
   512 MB Render free tier (RapidOCR peak RSS 783 MB and growing,
   realistic single-worker budget ≥ 1 GB; Tesseract ~600 MB) — keep the
   pilot on the text layer. Source: `docs/ocr/OCR_FINAL_VERIFICATION_REPORT.md`
   (2026-11-23, on `8dcb9a9` + the F-1 fix, merged into the candidate).
4. API runs the deterministic four-leg match (PO, GRN, contract price,
   tax/total) and creates exception records where the rules fire.
5. Every state change writes an `audit_events` row in the same transaction.

### F2 — Review an exception (clerk / approver)

Browser → API: tenant-scoped reads only. A user can only read their own
tenant's invoices, exceptions, and files (RLS + `FORCE RLS`; cross-tenant
reads return 403/404). The explanation agent reads and explains; the LLM
never decides approval, amounts, or permissions, has no write tools, and is
`none` in the hosted configuration.

### F3 — Decide (approve / reject) — approver only

1. Browser → API decision endpoint. The API — not the UI — enforces:
   segregation of duties (approver cannot decide an exception on an invoice
   he uploaded or last edited), the PKR 500,000 approval limit (approvers
   only — **admin is exempt from the limit**; admin can approve any PKR
   total, SoD permitting), and the currency rules (admin cannot finalise
   approval of unsupported non-PKR; ordinary approvers cannot approve
   non-PKR; zero/negative totals cannot be **approved** — reject is not
   gated by the total/currency/limit guards, so an authorised decider may
   still reject such an invoice). See `ACCESS_CONTROL_MATRIX.md` for the
   full approve-vs-reject split, verified against the candidate code.
2. Terminal invoices (approved / rejected / posted) refuse rematch with 409;
   a decision on an already-decided exception returns 409 CONFLICT (or 200
   `replayed=True` for the identical decision + reason).
3. The decision and its audit event are written in the same transaction.

### F4 — Post to ERP (mock only)

Approved invoice → mock ERP adapter (`integrations/erp.py::post_draft`):
writes an `erp_postings` row idempotently on `(tenant_id, idempotency_key)`,
returns a deterministic `draft_id` (`"MOCK-" + sha256(key)[:12]`), and **never
calls any external system**. Re-posting with a different key is blocked (409).
No real ERP is connected. Adapter timeouts exist in configuration
(`erp_connect_timeout_seconds` 5 s / `erp_read_timeout_seconds` 30 s,
C-07) but the mock makes no network call and cannot time out; no retry
loop or circuit breaker exists on the mock adapter (the old architecture
doc claimed otherwise; corrected in the docs overhaul). **Candidate
note (P7, `work/21pct-p7-erp`, pending integration):** a replay whose
stored row says posted while the invoice still says approved is now
reconciled (invoice flipped to posted + `invoice_posted` audit event, in
the same transaction, marked reconciled) instead of answering "posted"
while the row says "approved"; a whitespace-only `Idempotency-Key` is
rejected with 400. A posting is a financial action and is never performed merely
to test — the hosted financial-action hold is in force.

### F5 — Audit verification

`scripts/verify-audit-chain.py` (read-only, founder-run, needs the Supabase
PAT from the secure connector) recomputes the hash chain; `POST
/api/v1/audit/verify` checks it via the API. Last verified 2026-11-18: PASS,
81 events. A failure is SEV-1.

### F6 — Monitoring probes (no customer data)

Every 6 hours, a GitHub Actions workflow fetches public URLs (`/login`,
`/health`) and performs one bogus-login probe (nonexistent email, wrong
password, expects 403). It logs only URLs, status codes, and the health JSON.
It cannot read, modify, or delete anything and never touches production data.
**The probe writes no hosted audit event** (the email is nonexistent, so
C-06's `login_failed` event — candidate only, known accounts only — does
not fire); its only hosted side effects are two ephemeral Render log lines
(P5, `docs/project/RELEASE_PROCEDURE_21PCT.md` §3.1, on
`work/21pct-p5-release`).

## Trust boundaries

| Boundary | What crosses it | Control |
|---|---|---|
| Browser ↔ Netlify / Render | JWT, invoice files, decisions | HTTPS; Secure cookies; F2 security headers; CSP (production `script-src 'self' 'unsafe-inline'`, no `unsafe-eval`) |
| API ↔ Postgres | SQL as `ap_invoice_app` | RLS + FORCE RLS on all 20 tenant tables; every repo query tenant-scoped; never the superuser |
| API ↔ Storage | Signed URLs | Private bucket; files served only through authenticated, tenant-scoped requests |
| API ↔ Supabase Auth | JWT verification | Password login disabled on hosted API; login rate limit 5 per 60 s per IP/email |
| Repo/CI ↔ hosted services | Monitoring probes (public URLs only) | No secret, no credential, `contents: read` only |

## What does NOT flow anywhere

- No invoice data flows to any LLM provider in the hosted configuration
  (`LLM_PROVIDER=none`). Do not call free-tier LLMs with real or client
  documents (repo rule).
- No data flows to any real ERP, payment provider, or third-party analytics.
- No data flows to a backup (none exists).

## Related documents

- `DATA_INVENTORY.md` — what is stored.
- `TENANT_ISOLATION_MODEL.md` — the isolation controls on these flows.
- `ACCESS_CONTROL_MATRIX.md` — who may perform each flow.
- `AUTHENTICATION_MODEL.md` — the auth controls on these flows.
