# AP Invoice Exception Agent

> An AI-assisted accounts-payable workflow that reads supplier invoices, matches them against purchase orders, goods receipts and contract prices, and sends only the *exceptions* to a human approver, with a tamper-evident audit trail.

**Status:** `alpha` (pre-MVP, planning phase; see [PLAN.md](PLAN.md))
**Demo:** _TBD (link + 2-minute video added at Milestone M5)_
**Screenshot:** _TBD (`docs/img/dashboard.png`)_

## What it does
1. Upload an invoice (PDF/image). The original is hashed and stored immutably.
2. Extract supplier, dates, line items, tax and totals into a strict schema with per-field confidence.
3. A **deterministic engine** runs the four-leg match: PO, goods receipt, contract price, tax/total rules, plus duplicate detection.
4. An **agent** explains each exception and proposes a resolution, using tools exposed through an MCP server.
5. A human approves or rejects. Only then is a *draft* posted to a (mock) ERP with an idempotency key.
6. Every step is written to an append-only, hash-chained audit log.

> **Principle:** AI reads and explains. Deterministic code decides. Humans approve. The AI never decides whether money is paid.

## Tech stack
| Layer | Choice |
|---|---|
| Frontend | Next.js + React + TypeScript (Vercel) |
| API / workers | FastAPI + Pydantic (Python) |
| Database, auth, files | Supabase free tier (Postgres, Auth, Storage) |
| OCR | PDF text layer first, PaddleOCR fallback |
| LLM | Free-tier hosted API (synthetic data only) → local Ollama small model → rules-only fallback |
| Agent flow | LangGraph (approval checkpoint only), MCP server for tools |
| Testing | pytest, Playwright, custom eval harness |

## Quick start
```bash
git clone <repo-url> ap-invoice-agent && cd ap-invoice-agent
cp .env.example .env            # fill in values; see SETUP.md
make setup                      # installs backend + frontend deps
make seed                       # loads synthetic vendors, POs, GRNs, contracts, invoices
make dev                        # API on :8000, web on :3000
```
Full instructions and exact versions: [SETUP.md](SETUP.md).

**Coding-agent bootstrap:** Give [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md) to the coding agent before asking it to install skills, configure development MCP servers, or prepare this repository. It distinguishes developer tooling from the product's own read-only MCP server and includes verification requirements.

**Bootstrap status (2026-11-14):** the bootstrap was run. 14/14 project
skills installed and verified; FastAPI + Next.js scaffold passes
`make ci`; v1 core-schema migration written (not yet applied — local
Supabase needs working Docker, blocked on this machine). Full report:
[docs/agent-setup-report.md](docs/agent-setup-report.md).

## Documentation
| Doc | Purpose |
|---|---|
| [PRD.md](PRD.md) | Problem, users, scope, requirements, metrics |
| [DESIGN.md](DESIGN.md) | UI principles, tokens, components, states |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design, auth, integrations, ADRs |
| [DATABASE.md](DATABASE.md) | Schema, migrations, retention |
| [API.md](API.md) | REST endpoints and MCP tools |
| [RULES.md](RULES.md) | Engineering standards |
| [AGENTS.md](AGENTS.md) | Persistent instructions for AI coding assistants |
| [AGENT_BOOTSTRAP.md](AGENT_BOOTSTRAP.md) | One-time agent skills, MCP and development-environment bootstrap |
| [MEMORY.md](MEMORY.md) | Decisions, lessons, gotchas |
| [SETUP.md](SETUP.md) | Environment and debugging |
| [TESTING.md](TESTING.md) | Test strategy and evaluation |
| [PLAN.md](PLAN.md) | Milestones and task tracking |

## Important limits
- Not an FBR-licensed integrator. Tax-authority transmission is out of scope; partner with a licensed integrator later.
- Demo uses **synthetic data only**. Never upload real client documents to free-tier AI endpoints.
- Not accounting, tax or legal advice.

## License & contact
MIT (see `LICENSE`). Contact: _your-name_ · _your-email_ · _LinkedIn/GitHub_
