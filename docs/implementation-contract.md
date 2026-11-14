# Implementation Contract — AP Invoice Exception Agent (M1–M3)

**Status:** active 2026-11-14. This is the shared interface contract for the
seven-agent team. Every specialist builds against it; nobody changes it
without the Orchestrator (main agent). Specs (PRD/ARCHITECTURE/DATABASE/
API/RULES/DESIGN/TESTING) outrank this contract where they conflict.

## 0. Environment (already resolved)

- **Database:** local PostgreSQL 16.15 at `127.0.0.1:5432`
  (apt-installed; Docker daemon is blocked in this VM, no paid service).
  Databases `ap_invoice_dev` / `ap_invoice_test`, user `postgres`,
  password `postgres` (local dev only — see `.env`).
  `DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_dev`
  (root `.env`; test code overrides to `ap_invoice_test`).
- **Supabase Auth/Storage are NOT available locally.** Local-dev
  equivalents (documented deviations, Supabase-compatible schema):
  - Auth: local JWT (HS256, `JWT_SECRET` in `.env`, dev default
    `dev-only-secret-change-me`, 8 h expiry) + an `auth` schema stub —
    see §1. When real Supabase runs, drop the stub migration and use
    Supabase Auth; the tables and RLS policies are unchanged.
  - Storage: local disk `storage/invoice-originals/` (gitignored),
    file named `<sha256>.<ext>`, immutable (code never overwrites/deletes).
- **LLM:** `LLM_PROVIDER=none` (default). Explanations are templates.
- **Toolchain:** `uv` (API), `pnpm 9` (web), `PYTHONPATH=src` for the API
  (`[tool.uv] package = false` — editable builds fail in this VM).
  `TMPDIR` under the project for heavy commands (`/tmp` is a 512 MB tmpfs).
- **Money:** `Decimal` / `numeric(18,4)` only, constructed from strings.
  Never floats. Currency always travels with the amount.

## 1. Database & auth stub

- v1 migration `supabase/migrations/20261114120000_v1_core_schema.sql`
  already exists — **do not edit it**.
- New migration `20261114130000_auth_stub.sql` (Backend owner): creates
  schema `auth`, table `auth.users(id uuid pk, email text unique not null,
  password_hash text not null, created_at timestamptz default now())`, and
  function `auth.uid()` returning
  `(current_setting('request.jwt.claims', true)::jsonb ->> 'sub')::uuid`.
  Marked clearly as LOCAL-DEV ONLY (Supabase provides `auth` itself).
- New migration `20261114130001_tenant_settings.sql` (Backend owner):
  `tenant_settings(tenant_id uuid pk references tenants, price_tolerance_pct
  numeric(5,4) default 0, qty_tolerance_pct numeric(5,4) default 0.02,
  amount_tolerance numeric(18,4) default 0.01, confidence_threshold
  numeric(4,3) default 0.70, updated_at)`.
- DB layer `apps/api/src/ap_invoice/db.py` (Backend owner): psycopg pool,
  `get_conn()` context manager, `set_rls_context(conn, user_id)` which runs
  `SET LOCAL request.jwt.claims = '{"sub": "<uuid>"}'`. Every repository
  uses parameterised SQL and a tenant filter. Services own transactions.
- Auth `apps/api/src/ap_invoice/auth.py` (Backend owner): PBKDF2-HMAC-SHA256
  password hashing (stdlib `hashlib`, per-user salt), `POST /api/v1/auth/login`
  `{email, password}` → `{access_token, token_type: "bearer"}`, JWT payload
  `{sub: user_id, email}`. Seeded demo users (TESTING.md §6):
  `clerk@demo.test`, `approver@demo.test`, `admin@demo.test`,
  `viewer@demo.test`, password `demo1234` (local demo only), fixed UUIDs,
  all members of the demo tenant, roles `ap_clerk`, `approver`, `admin`,
  `viewer`; approver `approval_limit` 500000.00, admin unlimited (NULL).
- Seed `scripts/seed.py` (Backend owner): 1 tenant (`is_synthetic=true`,
  name "Demo Traders"), 20 vendors, 60 POs, 80 GRNs, 15 contracts, plus
  invoice rows with synthetic extracted data (no PDFs needed for seed).
  Deterministic (fixed seed). Run: `make seed` (wire it to
  `uv run python scripts/seed.py` — update the Makefile target).

## 2. Reason codes (canonical — PRD §7)

`DUPLICATE_INVOICE`, `VENDOR_UNKNOWN`, `PO_NOT_FOUND`, `PO_CLOSED`,
`QTY_EXCEEDS_GRN`, `PRICE_ABOVE_PO`, `PRICE_ABOVE_CONTRACT`,
`TAX_MISMATCH`, `TOTAL_MISMATCH`, `CURRENCY_MISMATCH`,
`LOW_CONFIDENCE_FIELD`. File-hash duplicate is a `409 DUPLICATE_FILE`
at upload (not a reason code). `EXTRACTION_FAILED` is an invoice status.

## 3. Match engine (Backend owner, pure domain)

`apps/api/src/ap_invoice/domain/matching.py` — pure functions, no I/O:

```python
class InvoiceInput(BaseModel):  # Pydantic
    vendor_id: UUID | None; invoice_number: str; invoice_date: date | None
    currency: str | None; subtotal, tax_total, total: Decimal | None
    lines: list[InvoiceLineInput]  # line_no, sku, description, qty, unit_price, amount, tax_rate
    field_confidence: dict[str, float] = {}
class POInput(BaseModel):
    id: UUID; po_number: str; vendor_id: UUID; currency: str; status: str
    lines: list[POLineInput]  # line_no, sku, qty, unit_price, tax_rate
class GRNInput(BaseModel):
    po_id: UUID; lines: list[GRNLineInput]  # po_line_id, qty_received
class ContractPriceInput(BaseModel):
    sku: str; agreed_unit_price: Decimal; valid_from, valid_to: date | None
    clause_ref: str | None; contract_no: str
class Tolerances(BaseModel):
    price_tolerance_pct: Decimal = 0; qty_tolerance_pct: Decimal = Decimal("0.02")
    amount_tolerance: Decimal = Decimal("0.01"); confidence_threshold: float = 0.70
class Finding(BaseModel):
    reason_code: str; severity: str  # low|medium|high
    variance_amount: Decimal | None = None
    evidence: dict = {}
class MatchResult(BaseModel):
    outcome: str  # "clear" | "exception"
    findings: list[Finding] = []
    engine_version: str = "0.3.0"; rules_version: str = "2026.11.1"

def match_invoice(invoice, po: POInput | None, grns: list[GRNInput],
                  contract_prices: list[ContractPriceInput],
                  duplicate_candidates: list[dict],
                  tolerances: Tolerances) -> MatchResult
```

Rules: duplicate candidates → `DUPLICATE_INVOICE` (high); vendor None →
`VENDOR_UNKNOWN`; no PO for invoice (po_number absent/unmatched) →
`PO_NOT_FOUND`; PO closed → `PO_CLOSED`; per line: qty vs GRN received
(+qty tolerance) → `QTY_EXCEEDS_GRN`; unit price vs PO line (+price
tolerance) → `PRICE_ABOVE_PO`; vs contract price valid on invoice date
(+price tolerance) → `PRICE_ABOVE_CONTRACT` (evidence must include
contract price, clause ref, valid dates, variance + %); currency vs PO
currency → `CURRENCY_MISMATCH`; recomputed line amounts / subtotal+tax
vs total beyond amount tolerance → `TOTAL_MISMATCH`; recomputed tax vs
tax_total beyond tolerance → `TAX_MISMATCH`; any required field
confidence < threshold → `LOW_CONFIDENCE_FIELD`. Clear only if zero
findings. Credit-note (negative total/lines) lines are matched by
absolute value rules and never auto-cleared if any finding exists.

Audit `apps/api/src/ap_invoice/domain/audit.py` (Backend owner, pure):
`canonical_json(payload: dict) -> str` (sorted keys, Decimal as string),
`chain_hash(prev_hash: str | None, canonical: str) -> str`
(SHA-256 of `(prev_hash or "") + canonical`). Service writes the
`audit_events` row in the same transaction as the state change.

## 4. Extraction (Document AI owner)

`apps/api/src/ap_invoice/extraction/schemas.py` (define FIRST, others
import it):

```python
class ExtractedLine(BaseModel):
    line_no: int; sku: str | None = None; description: str | None = None
    qty: Decimal | None = None; unit_price: Decimal | None = None
    amount: Decimal | None = None; tax_rate: Decimal | None = None
    bbox: dict | None = None  # {"page": n, "x0":..,"y0":..,"x1":..,"y1":..}
class InvoiceExtraction(BaseModel):
    vendor_name: str | None = None; invoice_number: str | None = None
    invoice_date: date | None = None; po_number: str | None = None
    currency: str | None = None; subtotal, tax_total, total: Decimal | None = None
    lines: list[ExtractedLine] = []
    field_confidence: dict[str, float] = {}
    field_bbox: dict[str, dict] = {}
    method: str  # "text_layer" | "ocr" | "manual"
    raw_text: str = ""
```

`extraction/pdf.py`: `extract_invoice_pdf(path: Path) -> InvoiceExtraction`
(pdfplumber text layer; PyMuPDF fallback; raise `ExtractionError` if no
usable text). `extraction/text.py`: same for `.txt` (test/dev path).
PNG/JPG: accepted at upload, extraction raises `ExtractionError` →
invoice status `failed`, clerk uses manual entry (PATCH fields).
Confidence: 0.99 exact-pattern matches, 0.85 fallback patterns, 0.5
guessed/missing (missing required → 0.0 and field None).

## 5. API (Backend owner)

FastAPI routers in `apps/api/src/ap_invoice/api/`, prefix `/api/v1`,
error envelope `{error: {code, message, details, request_id}}`
(API.md §6), cursor pagination (`limit` ≤ 100, opaque base64-offset
cursor, `{items, next_cursor}`). Endpoints exactly as API.md §4,
plus `POST /api/v1/auth/login` and `GET /api/v1/auth/me`.
Upload: `POST /invoices` multipart `file`, ≤ 10 MB, PDF/PNG/JPG/TXT
only (others → 400 `UNSUPPORTED_FILE_TYPE`); SHA-256 dedupe → 409
`DUPLICATE_FILE` with `duplicate_of`; store original, run extraction
synchronously (MVP: no background worker; `jobs` table unused for now),
validate, run match, create exceptions, run agent explanation
(§7, template when `LLM_PROVIDER=none`), set status
`matched` (clear) / `exception` / `failed`.
Decision `POST /exceptions/{id}/decision` requires `Idempotency-Key`,
body `{decision: approve|reject, reason}`; enforces: role approver/admin,
approver ≠ uploader/editor (403 `SEGREGATION_OF_DUTIES`), amount ≤
approval_limit (403 `APPROVAL_LIMIT_EXCEEDED`, admin exempt); writes
`approvals` + audit in one transaction; approving all open exceptions of
an invoice flips it to `approved`.
`POST /invoices/{id}/post` (approver+, `Idempotency-Key`): only from
`approved` invoices; mock ERP adapter `integrations/erp.py`
(`post_draft(invoice, idempotency_key)` → stores `erp_postings`,
idempotent replay returns the stored result, never double-posts).
`POST /audit/verify`: recomputes the chain, returns
`{intact: bool, first_broken_id: int | null, checked: int}`.
`GET /metrics/summary`: counts by status, exception rate, open
exceptions by reason, flagged savings (sum of `PRICE_ABOVE_CONTRACT`
variances on open exceptions).
`GET/PUT /settings` (admin): tolerances + confidence threshold.
CSV export: `GET /invoices/export?format=csv` (extra, PRD scope lists it).

## 6. Frontend (Frontend owner)

Next.js App Router, pages per DESIGN.md §6: Login, Dashboard, Invoices
(list + detail with PDF embed + field/confidence panel + match results),
Exceptions (queue + detail with evidence tabs + explanation + decision
form), Approvals (my pending), Master data (Vendors/POs/GRNs/Contracts,
read-only), Audit log (+ Verify chain button), Settings. API base
`NEXT_PUBLIC_API_BASE_URL` (default `http://localhost:8000`);
token in a `SameSite=Lax` cookie (demo only — document it; Supabase SSR
cookies replace it when Supabase Auth lands). Server state via
`@tanstack/react-query`; icons `lucide-react`; styling via
`app/globals.css` CSS variables from DESIGN.md §2 (light/dark via
`prefers-color-scheme`); keyboard shortcuts J/K, A, R, `/` on queue
pages. Poll invoice detail every 2 s while status is `extracting`.

## 7. Agent explanations + MCP (AI/MCP owner)

`apps/api/src/ap_invoice/agent/explainer.py`: LangGraph graph
(gather_evidence → draft_explanation → human checkpoint via
`interrupt()`), `explain_exception(exception_id, evidence) ->
{explanation, proposed_action, source}`. With `LLM_PROVIDER=none`,
`source="template"`: one sentence per finding citing only evidence
values + a proposed action per reason code (credit note for
`PRICE_ABOVE_CONTRACT`, corrected invoice for tax/total, etc.).
The graph must never change a verdict/amount/permission and has no
write tools. Called synchronously from the invoice service after
exceptions are created; explanation stored on the exception row.
`apps/api/src/ap_invoice/mcp_server/server.py`: FastMCP server, stdio,
six read-only tools exactly as API.md §10 (`get_invoice`,
`get_purchase_order`, `get_goods_receipts`, `get_contract_price`,
`check_duplicate`, `get_exception_evidence`). Tenant from env
`AP_TENANT_ID` (dev); every call writes an `audit_events` row
(`event_type="mcp_tool_call"`). Run:
`PYTHONPATH=src uv run python -m ap_invoice.mcp_server.server`.

## 8. Eval (Document AI owner)

`eval/generator.py`: deterministic synthetic PDFs (reportlab) + labels —
clean, duplicate, price-above-contract, qty-above-GRN, tax mismatch,
total mismatch, unknown vendor, missing PO (≥ 25 cases per fault, 200
total, seed 42) into `eval/datasets/frozen_test/` (generated, gitignored)
+ `labels.json`. `eval/runner.py`: runs extraction + match over the
frozen set, computes field F1, line-item accuracy, per-reason
precision/recall, duplicate recall, overbilling recall, **false
auto-approval rate (must be 0)**; writes `eval/reports/<date>.md` +
`.json`. `make eval` runs it (update the Makefile target).

## 9. Ownership (exclusive — do not touch another role's files)

- **Backend/Database:** `apps/api/src/ap_invoice/{db.py,auth.py,services/**,api/**,domain/matching.py,domain/audit.py,domain/settings.py,integrations/**}`,
  `apps/api/tests/{unit/test_matching*,unit/test_audit*,integration/**}`,
  `supabase/migrations/20261114130000_*`, `scripts/seed.py`,
  `.github/workflows/ci.yml`, `storage/` layout.
- **Document AI:** `apps/api/src/ap_invoice/extraction/**`,
  `eval/**`, `apps/api/tests/unit/test_extraction*.py`,
  `apps/api/tests/unit/test_eval*.py`.
- **Frontend:** `apps/web/**` except `package.json` / `pnpm-lock.yaml`
  (deps already installed: `@tanstack/react-query`, `lucide-react`).
- **AI/MCP:** `apps/api/src/ap_invoice/{agent/**,mcp_server/**}`,
  `apps/api/tests/unit/test_agent*.py`,
  `apps/api/tests/unit/test_mcp*.py`.
- **Shared / do not edit:** `apps/api/pyproject.toml`, `uv.lock`,
  `apps/web/package.json`, `Makefile`, root `.env.example`, `.env`,
  `supabase/migrations/20261114120000_v1_core_schema.sql`, spec docs
  (`PRD/ARCHITECTURE/DATABASE/API/RULES/DESIGN/TESTING/PLAN/MEMORY.md`,
  `AGENT_BOOTSTRAP.md`, `AGENTS.md`). If a shared file must change,
  say so in your report — do not edit it.

## 10. Rules for every agent

- Never fake a result. Run your tests and lint; report exact commands
  and outcomes (PASS/FAIL + counts). Mark unfinished work NOT
  IMPLEMENTED, never PASS.
- Financial safety (non-negotiable): deterministic code decides;
  AI explains only; no auto-approval; no write tools for the agent/MCP;
  human approval before ERP draft posting; audit row in the same
  transaction as every state change; synthetic data only.
- `Decimal` for money; parameterised SQL only; tenant filter in every
  query; never log document text, tokens, or personal data.
- Commit nothing; do not push; do not touch production; no paid services.
- When done, report: files created/changed, commands run with results,
  what is NOT done / blocked, and the exact next step for integration.
