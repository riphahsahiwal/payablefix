# PayableFix — Data Inventory

**Scope:** the hosted demo and the product as built (production `main` @
`23d622d`, RC-3). **Status:** 2026-11-22.
**The most important fact in this document:** all hosted data is
**synthetic test data**. No real customer data, no real invoices, no real
personal data of any customer exists in the system. This inventory describes
what the system *stores*, so that a future real-data use can be assessed —
it does not describe any real person's data.

## Data categories

| # | Category | Examples | Where stored | Personal data? |
|---|---|---|---|---|
| 1 | Invoice documents | Uploaded PDF / image files (synthetic invoices) | Supabase Storage bucket `invoice-originals` (private); file hash (SHA-256) in the database | No real personal data. Synthetic vendor names and synthetic tax IDs (e.g. test fixture `NTN-1000000`) only. A real invoice would contain supplier contact details — the system has never held one. |
| 2 | Extracted invoice fields | Invoice number, dates, line items (SKU, quantity, unit price), totals, tax, currency, vendor reference | Postgres (`ap-invoice-pilot`), tenant-scoped tables | As above — synthetic only. |
| 3 | Matching reference data | Purchase orders (PO lines: SKU + price), goods-received notes (quantities), contract prices | Postgres, tenant-scoped | No. Synthetic seed data (seed inserts 22 invoices — `scripts/seed.py`: 8 clean + 1 duplicate + 12 + 1 credit note; hosted count was 24 at the 2026-11-22 read. The +2 over seed is NOT evidenced from local data alone — do not cite a cause, e.g. "2 live uploads", without a fresh hosted read establishing it). |
| 4 | Exceptions | Exception records with reason codes: `DUPLICATE`, `PRICE_ABOVE_CONTRACT`, `PRICE_ABOVE_PO`, `PO_NOT_FOUND`, `LOW_CONFIDENCE`, `CURRENCY_MISMATCH`, overbilling | Postgres, tenant-scoped | No. |
| 5 | Decisions and approvals | Approve / reject decisions, decision reason, approver identity (membership), approval limit applied | Postgres + `audit_events` | Pilot-user identity only (see row 8). No customer approver data exists. |
| 6 | ERP postings (mock only) | Mock posting rows: `draft_id` (`"MOCK-" + sha256(idempotency_key)[:12]`), idempotency key, invoice reference, adapter `"mock"` | Postgres, tenant-scoped | No. No real ERP is connected; no posting ever leaves the system. |
| 7 | Audit events | Hash-chained `audit_events` rows: every state change, in the same transaction as the change; 81 events hosted | Postgres, append-only (BEFORE UPDATE OR DELETE trigger blocks edits) | Pilot-user identity only (actor membership). No customer data. |
| 8 | Users and memberships | 2 memberships (clerk, approver); approval limit PKR 500,000 (approver); Supabase Auth identities | Supabase Auth + Postgres membership tables | **Yes — the only real personal data in the system:** the two pilot users' email addresses and Auth identities. No other personal data is held. |
| 9 | Logs | Request logs with `request_id` (`req_<12 hex>`); redacted JSON logs (Bearer tokens and secrets redacted) | Render log stream; GitHub Actions logs | Must contain no invoice text, tokens, or personal data by design (`apps/api/src/ap_invoice/logging.py`). No log aggregation; no retention policy (see `docs/operations/LOG_REVIEW.md`). |
| 10 | Evaluation / test data | Frozen eval sets (200-case text-layer, 98-case realistic), E2E fixtures (13 rendered invoice files) | Repo (`eval/`, `e2e/` fixtures); local dev DB only | No. Synthetic. |

## What is NOT stored

- No payment card data, no bank account data, no payment execution records.
  The product does not execute payments and must never be described as doing so.
- No customer employee data beyond the pilot users' Auth identities.
- No real ERP credentials — no real ERP is connected.
- No LLM prompts or completions containing document text are stored as a
  product feature; the hosted configuration runs with `LLM_PROVIDER=none`
  (the explanation agent has no write tools and the LLM never decides
  approval, amounts, or permissions).
- No backups of hosted data exist (see `BACKUP_RESPONSIBILITIES.md`).

## Data volumes (hosted, read-only, 2026-11-22)

24 invoices, 15 exceptions (9 open), 6 approvals, 2 memberships, 81 audit
events, 3 postings (mock), 21 vendors, 3 stored invoice files in the private
bucket (per the 2026-11-18 check; file count not re-verified on 2026-11-22 —
do not quote a newer figure without a fresh check). Database size is
kilobytes against a 500 MB Supabase Free limit.

## Data classification (proposal, for founder approval)

| Class | Data | Handling |
|---|---|---|
| Public | Marketing copy, docs, demo narrative | May be published. |
| Internal | Repo code, deploy IDs, runbooks, this inventory | Internal only; deploy IDs are in this document because operators need them. |
| Confidential | Pilot-user credentials, Auth identities, Supabase/Render/Netlify dashboard access, PATs, connection strings | Founder's secure store only. Never in chat, the repo, or a document. |
| Customer confidential (future) | Real invoices, real supplier data, real approver identities | **Does not exist yet.** When it does, it is handled under `CUSTOMER_DATA_HANDLING_POLICY.md` and the (future, founder-approved) retention and deletion policies. Until then, do not claim any customer-data handling exists. |

## Related documents

- `DATA_FLOW_DIAGRAM.md` (this folder) — where each category moves.
- `TENANT_ISOLATION_MODEL.md` — how tenants are separated.
- `CUSTOMER_DATA_HANDLING_POLICY.md` — handling rules for future real data.
- `RETENTION_POLICY_PROPOSAL.md` — **DRAFT proposal**, not an approved policy.
- `DATA_DELETION_PROCEDURE_PROPOSAL.md` — **DRAFT proposal**, not an approved procedure.
