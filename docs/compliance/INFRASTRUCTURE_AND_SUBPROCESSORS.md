# PayableFix — Infrastructure and Subprocessors Inventory

**Scope:** every service that stores, processes, or serves PayableFix data or
code. **Status:** 2026-11-22.
**Important distinction:** this is an *inventory*, not a subprocessor
agreement. Listing a provider here does not mean a data-processing agreement
(DPA) is in place with them. **No DPA is in place with any provider listed
below.** That must be addressed before real customer data (gate C-4).

## Inventory

| Provider / service | What it does for PayableFix | Data it holds | Plan / cost | DPA in place? |
|---|---|---|---|---|
| Netlify | Hosts the web app (Next.js static site); deploy pipeline | The web app's static assets; deploy logs; billing/usage data. No invoice data. | Free; $0.00; no payment method; 192.8/300 credits remaining (verified 2026-11-22 00:42 PKT; period Nov 15 – Dec 14, 2026) | **No** |
| Render | Hosts the API (FastAPI); deploy pipeline; log stream | API request logs (redacted); no invoice data at rest beyond what the API holds in memory while serving. The API connects to Supabase; Render does not store the database. | Free; Oregon; Auto-Deploy Off; live deploy `dep-dc0jj5m1egvs7385fp1g` @ `804e36f` | **No** |
| Supabase | Database (Postgres), Auth, private Storage | All application data: invoices, extracted fields, POs/GRNs/contract prices, exceptions, decisions, postings, audit events, memberships, Auth identities, invoice files (bucket `invoice-originals`) | Free; project `ap-invoice-pilot` (`aizmwpvdherbyuznpzur`), ap-southeast-1; spend cap on; **no automatic backups** | **No** |
| GitHub | Repo hosting (private), CI (Actions), scheduled monitoring probes | Source code, docs, workflow logs; monitoring probes fetch public URLs only | Free (private repo); Actions ~240 min/month monitoring + ~80–190 min/month CI, under the published 2,000-minute allowance | **No** |
| (No LLM provider) | None in the hosted configuration (`LLM_PROVIDER=none`) | — | — | — |
| (No real ERP) | None connected; mock adapter only | — | — | — |
| (No payment provider) | None. No payments are executed. | — | — | — |
| (No analytics) | None. | — | — | — |

## What this inventory does NOT contain

- No CDN beyond what Netlify/Render/Supabase provide by default — no
  separate CDN, error-tracking, or analytics subprocessor is in use.
- No backup provider — there is no hosted backup.
- No email provider for the product (no product emails are sent; platform
  notification emails go to the founder).

## Before real customer data — subprocessor actions (founder)

- [ ] Decide, for each provider above, whether a DPA (or equivalent) is
      required and obtain it — or record why it is not required, on
      professional advice. Do not assume a provider's standard terms cover
      the customer's requirements.
- [ ] Confirm data residency per provider against what the customer was told
      (Render: Oregon; Supabase: ap-southeast-1; Netlify: global CDN by
      default — **do not promise a residency the CDN does not provide**).
- [ ] Record the providers in the pilot agreement / DPA starter
      (`DATA_PROCESSING_AGREEMENT_STARTER.md`, **DRAFT**).
- [ ] Re-check this inventory on every infrastructure change. A new provider
      is a new subprocessor and needs the same treatment.

## Honest statements to a prospect (use these, not stronger ones)

- "We host on Netlify (web), Render (API, Oregon), and Supabase
  (database/Auth/storage, ap-southeast-1), all on free tiers. No DPA is in
  place with any of them yet; obtaining them is part of the pilot agreement
  before any real data is processed."
- "No LLM provider, no real ERP, and no payment provider touches your data —
  the hosted configuration runs with no LLM and a mock ERP adapter."
- "There is no automatic backup on the free tiers; backup and restore terms
  are agreed before the pilot, not assumed."

## Related documents

- `DATA_INVENTORY.md`, `DATA_FLOW_DIAGRAM.md`.
- `DATA_PROCESSING_AGREEMENT_STARTER.md` (DRAFT).
- `BACKUP_RESPONSIBILITIES.md`.
- `docs/commercial/PROCUREMENT_SECURITY_QUESTIONNAIRE.md` (on the
  `docs/commercial-readiness` branch, unmerged) — §2 covers hosting and
  subprocessors from the buyer's side.
