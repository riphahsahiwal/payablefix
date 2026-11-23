# ARCHITECTURE: AP Invoice Exception Agent

## 1. Design principles & constraints
1. **AI reads; deterministic code decides** (money, tax, permissions, verdicts).
2. **Works without the LLM** (fallback ladder).
3. **Evidence for every output** (file, page, field, coordinates, rule, version).
4. **Human approval** before any posting.
5. **Append-only audit** for all state changes.
6. **Free-tier first**, with no lock-in beyond Postgres.
7. **Contract-first APIs** (OpenAPI is source of truth).

## 2. System overview
```mermaid
flowchart LR
  U[User - Next.js on Vercel] -->|JWT| API[FastAPI service]
  API --> DB[(Supabase Postgres + RLS)]
  API --> ST[(Supabase Storage - originals)]
  API --> OCR[OCR/Extraction worker]
  OCR --> LLM1[Free-tier hosted LLM]
  OCR --> LLM2[Ollama local small model]
  API --> ENG[Deterministic match engine]
  API --> AG[Agent - LangGraph checkpoint]
  AG --> MCP[MCP server - read-only tools]
  MCP --> DB
  API --> ERP[ERP adapter - mock, ERPNext v2]
  API --> AUD[(Audit hash chain)]
```

## 3. Tech stack & rationale
| Concern | Choice | Why |
|---|---|---|
| Frontend | Next.js + TypeScript | Vercel-native, typed, SSR for fast lists |
| API | FastAPI + Pydantic | Strict schemas, OpenAPI generated, Python ML ecosystem |
| DB/Auth/Storage | Supabase (Postgres) | One free service for three needs; RLS; plain Postgres so portable |
| OCR | pdfplumber/PyMuPDF text layer → PaddleOCR | Cheap path first, OCR only when needed |
| LLM | Hosted free tier → Ollama → rules | Free, resilient; never blocks workflow |
| Agent | LangGraph | Only for state + human checkpoint |
| Tools protocol | MCP | Standard tool interface, strong portfolio signal |
| Money | Python `Decimal` / Postgres `numeric` | No float rounding errors |
| Jobs | Postgres-backed queue table (`SELECT ... FOR UPDATE SKIP LOCKED`) | No extra infra |
| Observability | structured JSON logs + Langfuse (free/self-host option) | Trace agent steps and cost |

## 4. Folder structure
```
ap-invoice-agent/
├─ apps/
│  ├─ web/                 # Next.js app
│  └─ api/                 # FastAPI app
│     └─ src/
│        ├─ api/           # routers, request/response models (HTTP layer)
│        ├─ domain/        # pure business logic: matching, rules, money, audit
│        ├─ services/      # use-cases orchestrating domain + data
│        ├─ data/          # repositories, SQL, migrations access
│        ├─ extraction/    # OCR, LLM extractors, schemas
│        ├─ agent/         # LangGraph flow, prompts
│        ├─ integrations/  # llm/, erp/
│        └─ mcp_server/    # MCP tools
├─ supabase/migrations/    # SQL migrations
├─ eval/                   # synthetic generator, frozen sets, metrics
├─ docs/                   # flows, images, ADRs
└─ *.md
```

## 5. Layers & rules
| Layer | Responsibility | Rules |
|---|---|---|
| UI (`apps/web`) | Render, input, optimistic UX | No business rules; calls API only |
| API (`api/`) | Validate, authenticate, map errors | No SQL, no business logic |
| Services | Use-case orchestration, transactions | May call domain, data, integrations |
| Domain | Match engine, tolerances, reason codes, audit chain | **Pure functions, no I/O, no LLM**; 100% unit-tested |
| Data | Repos, queries | Parameterised SQL only; tenant filter always applied |
| Integrations | LLM, ERP, OCR wrappers | Behind interfaces; swappable; timeouts + retries |
Dependency direction: UI → API → services → domain/data/integrations. Domain imports nothing from other layers.

## 6. Processing pipeline & data flow (critical path)
1. `POST /invoices` → validate type/size → SHA-256 → dedupe → store original (private bucket) → insert `invoices(status=uploaded)` → enqueue job → audit.
2. Worker: text-layer extract → if poor, OCR → LLM structured extraction into `InvoiceExtraction` schema (per-field confidence + bbox) → schema validation → on failure, retry once → else `EXTRACTION_FAILED` (manual entry).
3. Normalise vendor/SKU (exact → fuzzy → human mapping).
4. Match engine (pure): returns `MatchResult` + list of `ExceptionFinding(reason_code, evidence_refs, variance)`.
5. Clean + confidence ≥ thresholds → `cleared`; else create exceptions → agent step.
6. Agent: for each exception, gather evidence through tools → draft explanation/proposed action → **interrupt for human**.
7. Approver decision (RBAC, limits, segregation) → audit.
8. ERP adapter posts **draft** with idempotency key = hash(tenant, invoice_id, version) → record `erp_postings`.

## 7. LLM fallback ladder
1. Primary: free-tier hosted model (**synthetic data only**; check provider data-use terms; never real client data).
2. Secondary: Ollama small quantised model (CPU/low-VRAM; narrow tasks only; slow).
3. Tertiary: rules-only. Template explanations from reason code + evidence; extraction limited to text-layer regex + manual entry.
Router enforces: per-request timeout, circuit breaker (open after N failures), per-tenant daily call cap, response cache keyed by (prompt hash, document hash), and logs model + tokens + latency.
**Prompt-injection stance:** invoice text is untrusted data. The LLM output is parsed into schemas only; it cannot call write tools; instructions inside documents are ignored.

## 8. State management
- Frontend: server state via TanStack Query; local UI state via React state; URL holds filters. No global store unless needed (ADR to add one).
- Backend: stateless API; workflow state in Postgres (`invoices.status`, `agent_runs`, LangGraph checkpoints).

## 9. Networking & error handling
- JSON over HTTPS; typed error envelope (see [API.md](API.md)); correlation ID on every request and log line.
- Retries: exponential backoff + jitter for LLM/ERP; **no automatic retry on non-idempotent POST without idempotency key**.
- Circuit breakers on LLM and ERP adapters; graceful degradation to fallback ladder.
- UI shows safe-state message ("Nothing was posted").

## 10. Caching & offline
Web app is online-only for MVP. Cache: TanStack Query for lists; LLM response cache in Postgres; static assets via Vercel CDN.

## 11. Auth (Supabase Auth)
- **Methods (MVP):** email + password; magic link optional. Google sign-in v2. No biometrics (web).
- **Flows:** sign-up (invite-only for demo) → email verify → login → logout (revoke refresh token).
- **Tokens:** short-lived access JWT + refresh token (rotation on, managed by Supabase). **Token storage (corrected 2026-11-23, Phase 6): the frontend does NOT use HttpOnly SSR cookies today.** The access token lives in a JavaScript-readable `SameSite=Lax`, session-lifetime cookie named `ap_token` (`apps/web/lib/api.ts`), and the Supabase session JSON (access + refresh tokens) lives in a second JavaScript-readable cookie (`sb-ap-invoice-auth-token`, `apps/web/lib/supabase.ts`); tokens are never in `localStorage`. That means any XSS that executes in the app origin can read a live token — the mitigation is the strict CSP, React output encoding, and the fact that every API call re-checks memberships server-side (see `docs/project/21PCT_P6_SECURITY.md`). Moving to HttpOnly SSR cookies is a documented architectural migration (same doc, §2), not yet implemented; it needs a founder decision.
- **Session persistence:** refresh via supabase-js auto-refresh (Supabase mode) or re-login after the 1 h stub-token expiry (stub mode); auto-logout on refresh failure.
- **Roles:** `admin`, `ap_clerk`, `approver`, `viewer` stored in `memberships`; claims enforced in API **and** RLS.
- **Permissions matrix:**
| Action | clerk | approver | admin | viewer |
|---|---|---|---|---|
| Upload invoice | ✔ | ✔ | ✔ | ✘ |
| Edit extracted fields | ✔ | ✔ | ✔ | ✘ |
| Approve/reject exception | ✘ | ✔ (≤ limit) | ✔ | ✘ |
| Change settings/roles | ✘ | ✘ | ✔ | ✘ |
| View audit | ✔ | ✔ | ✔ | ✔ |
- **Segregation of duties:** approver ≠ uploader/editor of that invoice.
- **Password reset / recovery:** Supabase email reset flow; enforce strong password policy.
- **Account deletion:** admin-initiated or self-request → soft-delete user, anonymise actor name in non-audit tables, **retain audit rows with pseudonymous actor id** (documented legal-basis note).
- **Security rules:** rate limit login endpoints, lockout/backoff after repeated failures, CAPTCHA if abused, no device binding in MVP.

## 12. Security architecture
- **Threats considered:** cross-tenant access, malicious PDFs, prompt injection in documents, secret leakage, audit tampering, duplicate/replay posting, supply-chain deps.
- RLS on every tenant table; service-role key only on the server, never in the browser.
- Upload hardening: allow-list MIME + magic bytes, size limit, no execution, AV scan optional (v2), render PDFs in sandboxed worker.
- Encryption: TLS in transit; at-rest via provider; hash chain for audit integrity.
- Web: strict CSP, `X-Content-Type-Options`, CSRF protection for cookie auth, output encoding, input validation via Pydantic/Zod.
- Secrets: env vars only; `.env.example` has names, not values; secret scanning in CI.
- Certificate pinning: **not applicable** (web).

## 13. Environments & deployment
| Env | Web | API | DB |
|---|---|---|---|
| dev | localhost:3000 | localhost:8000 (Docker) | Supabase local CLI or dev project |
| staging | Vercel preview | container host (free) | separate Supabase project |
| prod (demo) | Vercel prod | container host | separate Supabase project |
CI/CD: GitHub Actions → lint, type-check, unit, integration, eval smoke → deploy previews. Migrations applied via CI to staging before prod.
**Hosting note (ADR-005 pending):** Vercel Python functions may not fit PaddleOCR/model weights; plan to run OCR/extraction worker as a Docker container on a free container host, or use text-layer extraction only in the public demo. Verify current limits.

## 14. Integrations
### 14.1 Supabase
Purpose: Postgres, Auth, Storage. Library: `supabase-py`, `@supabase/ssr` (pin at setup). Env: `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `DATABASE_URL`. Code: `apps/api/src/data/`, `apps/web/lib/supabase/`. Data: all app data. Sandbox: separate dev project. Failure: API returns `503 DEPENDENCY_UNAVAILABLE`; no partial writes (transactions). Privacy: synthetic data only in free tier.
### 14.2 LLM providers
Purpose: extraction + explanations. Interface: `LLMClient` (`extract()`, `explain()`). Env: `LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`. Code: `integrations/llm/`. Data sent: invoice text/images (synthetic only). Failure: ladder in §7. Compliance: confirm provider data-use terms before any non-synthetic use.
### 14.3 OCR (PaddleOCR / pdfplumber)
Purpose: text and layout. Env: `OCR_ENGINE`, `OCR_LANGS`. Code: `extraction/`. Failure: fall back to manual entry. Benchmark Urdu-English separately (v2).
### 14.4 ERP adapter (mock → ERPNext v2)
Interface: `ErpAdapter.post_draft(invoice, idempotency_key)`, `get_po()`, `get_grn()`. Mock stores to `erp_postings`. ERPNext (v2): test instance, API key/secret env vars, licensing review first. Failure: retry queue; idempotency prevents duplicates.
### 14.5 Observability
Langfuse (or structured logs only). Env: `LANGFUSE_*` (optional). Never send document contents or PII in traces; send hashes and metrics.
### 14.6 Not integrated (by design)
FBR/PRAL: out of scope; future integration through a licensed integrator only.

## 15. Testing strategy (summary)
Pyramid: many domain unit tests → service/integration tests with test DB → few Playwright E2E → eval harness on frozen synthetic set. Details in [TESTING.md](TESTING.md).

## 16. Technical risks & mitigations
| Risk | Mitigation |
|---|---|
| Free-tier quotas/pausing | Rules-only fallback; seed script; keep demo video |
| OCR heavy for serverless | Separate worker container; text-layer-first |
| LLM mis-extraction | Per-field confidence, schema validation, human review of low confidence |
| Data leakage to free LLM | Synthetic-only policy, env guard that blocks non-synthetic tenant |
| Duplicate posting | Idempotency keys + unique constraint |
| Single point of failure (one worker) | Queue with retries; documented manual path |

## 17. Key decisions (ADR index)
| ID | Decision | Status |
|---|---|---|
| ADR-001 | AI reads, deterministic code decides | Accepted |
| ADR-002 | Supabase + Vercel for free-tier MVP | Accepted |
| ADR-003 | Hybrid LLM ladder (hosted free → Ollama → rules) | Accepted |
| ADR-004 | Mock ERP first, ERPNext v2 | Accepted |
| ADR-005 | OCR/API worker hosting | Open |
| ADR-006 | Postgres queue instead of Redis/Celery | Accepted |
Each ADR lives in `docs/adr/NNN-title.md` (context, decision, consequences).

## 18. Migration path
Greenfield. v2 migration: swap mock adapter for ERPNext without changing domain code.

## 19. Developer agent tooling vs product MCP

The project uses two distinct groups of tools. They must not share credentials or permissions by default.

### 19.1 Developer tooling

These tools help coding agents build and verify the repository:

- **Context7 MCP:** current framework/library documentation.
- **Supabase MCP:** local or explicitly read-only development database/schema inspection.
- **Playwright MCP:** browser inspection and testing against local/test environments.
- **GitHub MCP (optional):** issues, pull requests and CI, with least-privilege authorization.
- **Figma MCP (optional):** design context and design-system inspection.

Configure them in the coding-agent host's native MCP settings. Never commit credentials. Never point development MCP servers at production. Full setup and current official links are maintained in [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md) and [SETUP.md](SETUP.md).

### 19.2 Product MCP server

`ap-agent-mcp` is a product component implemented in `apps/api/src/mcp_server/`. Its MVP tools are the six read-only queries in [API.md](API.md): invoice, PO, GRN, contract price, duplicate candidates and exception evidence. Every call must be tenant-scoped and audited. It must not expose write operations or administrative database access.

The invoice explanation agent may use only the approved product MCP tools. It must not inherit developer credentials, Supabase administration tools, service-role keys, GitHub permissions or Figma access. Approval and ERP draft posting remain application API workflows protected by human authorization and idempotency.
