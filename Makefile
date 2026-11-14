# AP Invoice Exception Agent — task runner.
# See AGENTS.md, SETUP.md and AGENT_BOOTSTRAP.md.
# Targets that depend on not-yet-implemented phases fail with a clear
# message instead of exiting successfully without doing work.
# Toolchain: Python 3.12 + uv, Node 24 + pnpm 9, Supabase CLI, Make.
# Local defaults: LLM_PROVIDER=none, ERP_ADAPTER=mock, synthetic data only.

SHELL := /bin/bash
ROOT := $(CURDIR)
API := apps/api
WEB := apps/web
UV := uv
PNPM := pnpm

.PHONY: help setup check-env dev lint format test-api test-web e2e eval \
	db-migrate db-reset seed ci clean

help: ## Show available targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sort | awk -F':.*##' '{printf "  %-12s %s\n", $$1, $$2}'

check-env: ## Print verified toolchain versions
	@echo "git:      $$(git --version)"
	@echo "node:     $$(node --version)"
	@echo "pnpm:     $$(pnpm --version)"
	@echo "python:   $$(python3 --version)"
	@echo "uv:       $$(uv --version)"
	@echo "supabase: $$(supabase --version)"
	@echo "make:     $$(make --version | head -1)"
	@echo "docker:   $$(docker --version 2>&1)"
	@echo "ollama:   $$(ollama --version 2>&1 || echo 'not installed (optional)')"

setup: ## Install backend + frontend dependencies; create .env from example if missing
	@test -f .env || cp .env.example .env
	@echo "NOTE: .env created from .env.example — fill in LOCAL values only."
	cd $(API) && $(UV) sync --all-extras
	cd $(WEB) && $(PNPM) install
	@echo "setup complete. Next: make check-env, then make dev (needs local Supabase for DB features)."

dev: ## Run API (:8000) and web (:3000) together
	@echo "Starting API on :8000 and web on :3000 (Ctrl-C stops both)..."
	@trap 'kill 0' INT TERM; \
	(cd $(API) && PYTHONPATH=src $(UV) run uvicorn ap_invoice.main:app --host 0.0.0.0 --port 8000 --reload) & \
	(cd $(WEB) && $(PNPM) dev) & \
	wait

lint: ## ruff + mypy (API) and eslint (web)
	cd $(API) && $(UV) run ruff check src tests && $(UV) run mypy src
	cd $(WEB) && $(PNPM) lint

format: ## ruff format (API) and prettier (web)
	cd $(API) && $(UV) run ruff format src tests
	cd $(WEB) && $(PNPM) exec prettier --write .

test-api: ## Backend unit + integration tests (pytest)
	cd $(API) && $(UV) run pytest -q

test-web: ## Frontend unit/component tests (vitest)
	cd $(WEB) && $(PNPM) test

e2e: ## Playwright E2E — NOT IMPLEMENTED (no journeys yet; see TESTING.md §10 / PLAN M2)
	@echo "NOT IMPLEMENTED: no Playwright journeys exist yet (Phase 2, M2)."
	@echo "Add apps/web/e2e/<journey>.spec.ts, then wire this target to 'pnpm exec playwright test'."
	@exit 1

eval: ## Eval harness — NOT IMPLEMENTED (frozen set + generator land in Phase 1, M1)
	@echo "NOT IMPLEMENTED: eval/ generator and frozen dataset do not exist yet (Phase 1, M1)."
	@echo "See TESTING.md §7 and PLAN.md Phase 1. Do not report eval results until this runs."
	@exit 1

db-migrate: ## Apply supabase/migrations to the LOCAL stack (requires Docker + supabase start)
	supabase migration up

db-reset: ## DEV ONLY: reset local DB and re-apply migrations + seed
	@echo "DEV ONLY — this wipes the LOCAL database."
	supabase db reset

seed: ## Load synthetic seed data — NOT IMPLEMENTED (seed script lands with migration v1, Phase 1)
	@echo "NOT IMPLEMENTED: make seed has no script yet. Seed data is defined in DATABASE.md §8"
	@echo "(1 tenant, 20 vendors, 60 POs, 80 GRNs, 15 contracts, 200-invoice labelled set)."
	@exit 1

ci: lint test-api test-web ## Lint + backend + frontend tests (the implemented gates)
	@echo "CI gates passed for implemented code. E2E/eval/seed are NOT IMPLEMENTED and are not silently skipped — see their targets."

clean: ## Remove build artefacts (never deletes source, .env, or data)
	rm -rf $(WEB)/.next $(WEB)/node_modules $(API)/.venv
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
