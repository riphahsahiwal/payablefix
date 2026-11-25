# PRD: AP Invoice Exception Agent

**Version:** 0.1 · **Owner:** _you_ · **Last updated:** 2026-11-14

## 1. Problem statement & context
Small and mid-size businesses (construction, manufacturing, distribution, services) receive invoices in inconsistent formats. Clerks re-key data and manually check it against POs, delivery records and contract prices. Consequences: delays, **duplicate payments**, **overbilling that goes unnoticed**, and tax-field errors.

**Why now:** document-extraction models are cheap enough to read messy invoices, agent tooling (MCP) allows safe tool use, and Pakistani businesses face stricter digital-invoicing discipline, which makes clean invoice and master data more valuable.

**Hypothesis to validate:** an AP team will pay for software that auto-clears clean invoices and surfaces only evidence-backed exceptions, if it never auto-approves incorrectly.

## 2. Personas
**P1: AP Clerk "Sana" (primary user).** Processes 40-150 invoices/week in Excel + ERP. *Goals:* finish matching quickly, avoid blame for mistakes. *Frustrations:* retyping, hunting for the PO/GRN, vendor disputes. *Context:* desktop, mixed English/Urdu vendors, scanned PDFs.

**P2: Finance Manager "Imran" (approver/buyer).** Owns payment approval and budget. *Goals:* stop duplicate and inflated payments, audit readiness. *Frustrations:* no visibility into why an invoice is held. *Needs:* summary dashboard, approval limits.

**P3: Procurement Officer "Hina" (contributor).** Maintains POs and contract prices. *Goals:* vendors billed at agreed rates. *Needs:* see price-variance exceptions with the contract evidence.

**P4: External Auditor (read-only).** Needs traceable evidence per decision.

## 3. Goals & success metrics (KPIs)
| Goal | KPI | MVP target (synthetic benchmark) |
|---|---|---|
| Accurate reading | Field-level F1 (supplier, date, number, total, tax) | ≥ 0.95 |
| | Line-item extraction accuracy | ≥ 0.90 |
| Safe automation | **False auto-approval rate** (faulty invoice cleared) | 0 on frozen test set (hard gate) |
| Catch problems | Duplicate detection recall | ≥ 0.98 |
| | Overbilling (price-variance) detection recall | ≥ 0.95 |
| Efficiency | Median time per invoice to decision | ≥ 60% lower than manual baseline |
| Integrity | Audit-chain tamper detection | 100% |
| Economics | LLM cost per invoice | tracked; ≤ target set at M3 |
| Pilot (post-MVP) | Invoices processed without correction; repeat use; willingness to pay | measured with 1-3 design partners |

## 4. Scope
**MVP (in):** upload, dedupe, extraction, vendor/SKU normalisation, 4-leg match, exception queue, agent explanations, human approval with role limits, mock ERP draft posting, audit log, CSV export, eval harness, MCP server.
**Non-goals (not building):** autonomous payment, full ERP replacement, FBR/tax-authority transmission or acting as an integrator, bank/payment execution, email-inbox intake (v2), multi-currency FX (v2), mobile app, own fine-tuned LLM, marketplace features.

## 5. Feature list & priority
| ID | Feature | Priority |
|---|---|---|
| F1 | Invoice upload + SHA-256 dedupe + immutable original | MVP (P0) |
| F2 | Extraction to strict schema with per-field confidence & source coordinates | MVP (P0) |
| F3 | Deterministic 4-leg match with reason codes | MVP (P0) |
| F4 | Exception queue with evidence panel | MVP (P0) |
| F5 | Human approval, roles, approval limits, segregation of duties | MVP (P0) |
| F6 | Append-only hash-chained audit log + verify | MVP (P0) |
| F7 | Agent explanation + proposed resolution (LLM, with fallback) | MVP (P1) |
| F8 | MCP server exposing read-only tools | MVP (P1) |
| F9 | Mock ERP adapter with idempotent draft posting | MVP (P1) |
| F10 | Eval harness + synthetic data generator + metrics report | MVP (P0) |
| F11 | Dashboard (volume, exception rate, savings flagged) | MVP (P2) |
| F12 | Urdu/English OCR benchmark | v2 |
| F13 | ERPNext adapter | v2 |
| F14 | Email intake | v2 |
| F15 | FBR-ready SKU/master-data preflight (via licensed integrator) | later |
| F16 | Multi-tenant billing | later |

## 6. User stories & acceptance criteria
**US-1 (P0)** As an AP clerk, I want to upload an invoice so that its data is extracted without re-keying.
- AC: PDF/PNG/JPG up to 10 MB accepted; others rejected with a clear error.
- AC: identical file (same SHA-256) is rejected as duplicate and linked to the original.
- AC: each extracted field shows confidence and highlights its location on the document.

**US-2 (P0)** As an AP clerk, I want invoices that match cleanly to be marked "matched" so that I only handle exceptions.
- AC: match uses decimal arithmetic with configurable tolerances (default 0 for price, 2% for qty).
- AC: an invoice is auto-cleared only if all legs pass **and** all required fields ≥ confidence threshold.

**US-3 (P0)** As a finance manager, I want duplicate invoices flagged so that we never pay twice.
- AC: duplicates detected by file hash and by (vendor, invoice number, amount, date) fuzzy rule.

**US-4 (P0)** As procurement, I want invoice prices compared to contract prices so that overbilling is caught.
- AC: exception `PRICE_ABOVE_CONTRACT` shows contract line, valid dates, variance amount and %.

**US-5 (P0)** As an approver, I want to approve or reject an exception with a reason so that decisions are accountable.
- AC: approver cannot be the uploader; amount above role limit requires a higher role.
- AC: decision, user, time and reason are written to the audit log.

**US-6 (P1)** As a clerk, I want a plain-language explanation and suggested action for each exception so that I resolve faster.
- AC: explanation cites only facts present in stored evidence; if the LLM is down, a template explanation is shown.

**US-7 (P0)** As an auditor, I want to verify the audit log so that I can trust it.
- AC: "Verify chain" reports first broken link, or "intact".

**US-8 (P1)** As a developer/agent user, I want MCP tools so that an external agent can query PO/GRN/contract data read-only.

## 7. Functional requirements (key rules)
- **Validation:** invoice number, vendor, date, currency, line quantity/unit price/amount, tax, total required. Totals recomputed with `Decimal`; mismatch → `TOTAL_MISMATCH`.
- **Edge cases:** partial deliveries (GRN < invoice qty), multiple invoices per PO, credit notes (negative lines), PO closed/expired, unknown vendor, price valid-from/to windows, rounding, multi-page invoices, rotated scans.
- **Error states:** unreadable file → `EXTRACTION_FAILED` → manual entry path; LLM unavailable → fallback ladder; ERP adapter failure → retry queue, never double-post.
- **Reason codes:** `DUPLICATE_INVOICE`, `VENDOR_UNKNOWN`, `PO_NOT_FOUND`, `PO_CLOSED`, `QTY_EXCEEDS_GRN`, `PRICE_ABOVE_PO`, `PRICE_ABOVE_CONTRACT`, `TAX_MISMATCH`, `TOTAL_MISMATCH`, `CURRENCY_MISMATCH`, `LOW_CONFIDENCE_FIELD`, `VENDOR_MISMATCH` (Phase 5: PO vendor differs from invoice vendor), `CREDIT_NOTE_REVIEW` (Phase 5, service-emitted: a credit note that reconciles still needs the approver + admin chain, never auto-clears).

## 8. Non-functional requirements
- **Performance:** extraction + match p95 < 30 s per single-page invoice on demo infra; UI interactions < 200 ms; list pages < 2 s.
- **Security:** RLS tenant isolation, encrypted transit/at rest (provider-managed), private storage bucket, no secrets in repo, PII-free logs.
- **Accessibility:** WCAG 2.2 AA target.
- **Browsers:** latest two versions of Chrome, Edge, Firefox, Safari; responsive from 360 px.
- **Reliability:** system fully functional (rules-only) when LLM unavailable.
- **Scalability (MVP):** 1 tenant demo, ≤ 1,000 invoices; design for multi-tenant from day one.

## 9. User flow summary
Upload → Dedupe check → Extract → Validate → Match → (clean → Cleared) / (exceptions → Queue) → Agent explanation → Approver decision → Draft ERP post → Audit. Detailed diagrams: `docs/flows/` (TBD, Figma link in [DESIGN.md](DESIGN.md)).

## 10. Constraints
- **Budget:** free tiers only; avoid paid-only features.
- **Timeline:** 12 weeks solo (2026-11-16 → 2027-02-07).
- **Hardware:** dev machine ≈ 8 GB RAM, 2 GB VRAM → small models only locally.
- **Regulatory:** not an FBR integrator; confirm current e-invoicing rules with a tax professional before any real customer integration; no real client data on free LLM endpoints.
- **Platforms:** web.

## 11. Assumptions & dependencies
- Free-tier quotas (Netlify, Render, Supabase, Groq/Gemini free tiers) are sufficient for demo; **recheck current limits before launch**.
- Synthetic data is representative enough for benchmark v1; real samples need written permission.
- Dependencies: hosted Supabase (project `ap-invoice-pilot`), Netlify (web frontend), Render (API, Docker, free tier), RapidOCR (default OCR engine, local ONNX Runtime), Groq (primary LLM) with Gemini fallback. The LLM is disabled in production (`LLM_PROVIDER=none`). PaddleOCR's runtime is broken on this VM (kept as an engine value only for environments where PaddlePaddle works); Ollama is not used.

## 12. Open questions
| # | Question | Owner | Due |
|---|---|---|---|
| 1 | Where to host the FastAPI/OCR service for the public demo (Vercel Python functions may not fit PaddleOCR)? | — | Decided 2026-11-17: web on Netlify, API on Render (Docker, free tier), DB hosted Supabase; OCR is RapidOCR (local ONNX). Vercel is out (founder $0 decision). |
| 2 | Which free-tier LLM and model to use as primary? | — | Decided: Groq primary, Gemini fallback; disabled in production (`LLM_PROVIDER=none`). |
| 3 | Can 1-3 design partners supply approved sample invoices? | you | 2026-12-13 |
| 4 | Default match tolerances per customer type? | you + accountant | 2026-12-27 |
| 5 | Which accountant/tax professional reviews tax logic? | you | 2026-12-13 |
| 6 | SAD-MPATI finalisation: share infrastructure or keep separate? | you | before M3 |

## 13. Glossary
**AP:** accounts payable. **PO:** purchase order. **GRN:** goods receipt note. **Four-leg match:** invoice vs PO, GRN, contract price, tax/total rules. **Exception:** invoice that fails ≥1 check. **Idempotency key:** token ensuring a retried request posts only once. **RLS:** row-level security. **MCP:** Model Context Protocol. **HITL:** human-in-the-loop. **FBR/PRAL:** Pakistan's tax authority / a licensed integrator.
