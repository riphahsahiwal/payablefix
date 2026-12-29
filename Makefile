# AP Invoice Exception Agent — task runner.
# See AGENTS.md, SETUP.md and AGENT_BOOTSTRAP.md.
# Targets that depend on not-yet-implemented phases fail with a clear
# message instead of exiting successfully without doing work.
# Toolchain: Python 3.12 + uv, Node 24 + pnpm 9, Supabase CLI, Make.
# Local defaults: LLM_PROVIDER=none, ERP_ADAPTER=mock, synthetic data only.

SHELL := /bin/bash
.DEFAULT_GOAL := help
ROOT := $(CURDIR)
API := apps/api
WEB := apps/web
UV := uv
PNPM := pnpm

.PHONY: help setup check-env dev lint format test-api test-web e2e eval \
	db-migrate db-reset seed ci clean

.PHONY: client-review client-rehearsal client-score pilot-kit pilot-score test-pilot
client-score: ## Check one synthetic batch of anonymous counts
	@$(API)/.venv/bin/python scripts/client_review.py score-synthetic "$(SAMPLE)"

client-review: ## Read local aggregate evidence, optionally cross-check five launch files
	@$(API)/.venv/bin/python scripts/client_review.py review "$(EVIDENCE)" $(if $(INPUTS),--launch "$(INPUTS)")

client-rehearsal: ## Score invented 20-invoice scenarios with no hosted access
	@$(API)/.venv/bin/python scripts/client_review.py rehearse

pilot-kit: ## Build five synthetic exercises in a new private OUT folder
	$(API)/.venv/bin/python scripts/pilot_kit.py prepare "$(OUT)"

pilot-score: ## Validate one anonymous five-case timing sheet
	$(API)/.venv/bin/python scripts/pilot_kit.py score "$(SESSION)"

.PHONY: test-offline pilot-summary pilot-closeout check-ledger check-budget launch-review
launch-review: ## Read five private evidence files without changing any service
	@$(API)/.venv/bin/python scripts/launch_review.py "$(INPUTS)"

check-ledger: ## Compare an offline filename-only ledger against the review branch
	@$(API)/.venv/bin/python scripts/review_inventory.py ledger "$(LEDGER)"

check-budget: ## Check a private traffic and build estimate without network requests
	@$(API)/.venv/bin/python scripts/review_inventory.py budget "$(BUDGET)"

pilot-closeout: ## List missing trial cleanup attestations without taking action
	@$(API)/.venv/bin/python scripts/pilot_kit.py closeout "$(CLOSEOUT)"

.PHONY: test-research
test-research: ## Verify evidence arithmetic and the disabled-by-default API without a database
	cd $(API) && .venv/bin/python -m pytest -q tests/unit/test_research.py tests/unit/test_review_contract.py

test-offline: ## Unit tests without the database-backed MCP fixture
	cd $(API) && .venv/bin/python -m pytest -q tests/unit --ignore=tests/unit/test_mcp_server.py

pilot-summary: ## Aggregate all anonymous session CSVs in a private folder
	@$(API)/.venv/bin/python scripts/pilot_kit.py summary "$(SESSIONS)"

test-pilot: ## Test offline case packets and anonymous scoring
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_pilot_kit.py scripts/tests/test_client_review.py

.PHONY: monitor-check monitor-public backup-readiness test-readiness trial-browser recovery-build test-backup-set test-backup-encryption
.PHONY: rotation-drill
rotation-drill: ## Restore synthetic age generations only
	$(API)/.venv/bin/python scripts/rotation_drill.py

test-backup-encryption: ## Test synthetic recovery with age 1.4.0 in PAYABLEFIX_AGE_DIR
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_backup_encryption.py

backup-readiness: ## Check a non-secret evidence file without capturing or pruning backups
	@python3 scripts/backup_readiness.py "$(EVIDENCE)"

.PHONY: monitor-evidence
monitor-evidence: ## Verify actual probe jobs and steps in the last 28 closed windows
	@python3 scripts/monitor_evidence.py

monitor-public: ## Check public probe history without authentication
	@python3 scripts/monitor_windows.py --github

test-readiness: ## Verify monitoring and recovery readiness without touching hosted services
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_coverage_gate.py scripts/tests/test_review_inventory.py scripts/tests/test_launch_review.py
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_monitor_evidence.py
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_monitor_watch.py scripts/tests/test_monitor_transfer.py scripts/tests/test_monitor_silent.py scripts/tests/test_monitor_fallback.py scripts/tests/test_monitor_schedule.py scripts/tests/test_probe_safety.py scripts/tests/test_backup_readiness.py

test-backup-set: ## Check synthetic backup integrity and release command safeguards offline
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_backup_set.py scripts/tests/test_release_schema.py scripts/tests/test_backup_identities.py

recovery-build: ## Build the session-only recovery target without publishing it
	docker build --target recovery -f apps/api/Dockerfile --label org.opencontainers.image.revision="$(shell git rev-parse HEAD)" -t payablefix-recovery:$(shell git rev-parse HEAD) .

monitor-check: ## Check the latest 28 closed windows in a complete scheduled-run export
	@python3 scripts/monitor_windows.py "$(EXPORT)"

trial-browser: ## Verify two fresh synthetic trials without retries in one CI browser
	cd apps/web && pnpm exec playwright test evaluation.spec.ts --grep "evaluation: invite" --reporter=list --repeat-each=2 --retries=0

help: ## Show available targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sort | awk -F':.*##' '{printf "  %-12s %s\n", $$1, $$2}'

.PHONY: test-monitor
test-monitor: ## Exercise the scheduler, silent fallback and probe without contacting hosts
	$(API)/.venv/bin/python -m pytest -q scripts/tests/test_monitor_*.py scripts/tests/test_probe_safety.py scripts/tests/test_ocr_worker_budget.py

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
	cd $(API) && $(UV) run ruff check src tests && $(UV) run ruff format --check src tests && $(UV) run mypy src
	cd $(WEB) && $(PNPM) lint

format: ## ruff format (API) and prettier (web)
	cd $(API) && $(UV) run ruff format src tests
	cd $(WEB) && $(PNPM) exec prettier --write .

.PHONY: trial-performance
trial-performance: ## Measure three concurrent trials on a disposable CI database only
	@test "$(GITHUB_ACTIONS)" = true
	cd $(API) && $(UV) run pytest -qs tests/integration/test_evaluation.py::test_concurrent_trial_reviews_keep_files_feedback_and_revocation_separate

test-api: ## Backend unit + integration tests (pytest)
	cd $(API) && $(UV) run pytest -q

test-web: ## Frontend unit/component tests (vitest)
	cd $(WEB) && $(PNPM) test

e2e: ## Playwright E2E journeys (login, upload, exception, approval, reject, audit, errors, a11y)
	cd $(WEB) && $(PNPM) exec playwright test

eval: ## Run eval harness over the frozen synthetic set (generates reports)
	cd $(API) && PYTHONPATH=src $(UV) run python ../../eval/runner.py

eval-rw: ## Real-world eval: generate the variant set + run the harness (OCR/scan/rotation/missing-field cases)
	cd $(API) && PYTHONPATH=src $(UV) run python ../../eval/generator.py --rw --seed 43 --out ../../eval/datasets/frozen_test_rw
	cd $(API) && PYTHONPATH=src $(UV) run python ../../eval/runner.py --dataset ../../eval/datasets/frozen_test_rw --out-dir ../../eval/reports/rw

db-migrate: ## Apply pending supabase/migrations to the local apt Postgres (dev + test)
	@bash scripts/db-migrate.sh

db-reset: ## DEV ONLY: recreate local DBs and re-apply migrations + seed
	@echo "DEV ONLY — this wipes the LOCAL databases."
	@sudo -u postgres psql -q -c "DROP DATABASE IF EXISTS ap_invoice_dev;" -c "DROP DATABASE IF EXISTS ap_invoice_test;" \
	  -c "CREATE DATABASE ap_invoice_dev;" -c "CREATE DATABASE ap_invoice_test;"
	@$(MAKE) db-migrate
	@PW=$$(python3 -c "import re; m=re.search(r'DATABASE_URL=postgresql://ap_invoice_app:([^@]+)@', open('.env').read()); print(m.group(1) if m else '')"); \
	if [ -z "$$PW" ]; then echo "db-reset: could not read the app-role password from .env DATABASE_URL" >&2; exit 1; fi; \
	SUPERPASSWORD=$$(grep -E '^LOCAL_PG_SUPERUSER_PASSWORD=' .env | tail -n 1 | cut -d= -f2-); \
	if [ -z "$$SUPERPASSWORD" ]; then echo "db-reset: set LOCAL_PG_SUPERUSER_PASSWORD in .env (S-01)" >&2; exit 1; fi; \
	for db in ap_invoice_dev ap_invoice_test; do \
	  PGPASSWORD="$$SUPERPASSWORD" psql -h 127.0.0.1 -U postgres -d $$db -v app_password="$$PW" -q -v ON_ERROR_STOP=1 -f scripts/db-create-app-role.sql; \
	done
	@$(MAKE) seed

seed: ## Load synthetic seed data (DATABASE_URL from env or root .env)
	cd $(API) && PYTHONPATH=src $(UV) run python ../../scripts/seed.py

ci: lint test-api test-web ## Lint + backend + frontend tests (the implemented gates)
	@echo "CI gates passed (lint, API tests, web tests). Run 'make e2e' and 'make eval' separately — they need the live servers and DB."

clean: ## Remove build artefacts (never deletes source, .env, or data)
	rm -rf $(WEB)/.next $(WEB)/node_modules $(API)/.venv
	find . -name __pycache__ -type d -prune -exec rm -rf {} +

.PHONY: test-shadow shadow-lab
SHADOW_ENV = PYTHONPATH=apps/api/src:scripts DATABASE_URL=postgresql://localhost:46801/ap_invoice_test
test-shadow: ## Exercise synthetic ranking, ERP replay and reviewer controls offline
	$(SHADOW_ENV) $(API)/.venv/bin/python -m pytest -q scripts/tests/test_shadow.py scripts/tests/test_erpnext_review.py scripts/tests/test_rc_review.py scripts/tests/test_lifecycle.py scripts/tests/test_fields.py

shadow-lab: ## Synthetic performance rehearsal or a pinned fixture comparison
	$(SHADOW_ENV) $(API)/.venv/bin/python scripts/shadow_lab.py $(if $(FIXTURES),--fixtures "$(FIXTURES)") $(if $(STUDY),--study "$(STUDY)") $(if $(LIFECYCLE),--lifecycle "$(LIFECYCLE)") $(if $(FRAPPE),--frappe "$(FRAPPE)") $(if $(ERP),--erp "$(ERP)") $(if $(SCAN),--scan "$(SCAN)")

.PHONY: field-review
field-review: ## Synthetic amount crop only
	$(SHADOW_ENV) $(API)/.venv/bin/python scripts/field_review.py $(if $(CROP),--crop "$(CROP)") $(if $(PAGE),--page "$(PAGE)") $(if $(CORRECTION),--correction "$(CORRECTION)")

.PHONY: rc-review
rc-review: ## Check private release evidence without changing any service
	$(API)/.venv/bin/python scripts/rc_review.py "$(EVIDENCE)"

.PHONY: review-feedback review-recovery review-stops review-monitor
review-feedback: ## Aggregate anonymous closed-choice training outcomes
	@python3 scripts/readiness_report.py feedback "$(EVIDENCE)"
review-recovery: ## Compare offline release and independent restore evidence
	@python3 scripts/readiness_report.py recovery "$(EVIDENCE)"
review-stops: ## Rehearse every operator stop with synthetic evidence
	@python3 scripts/readiness_report.py stops
review-monitor: ## Classify a saved monitoring report without making requests
	@python3 scripts/readiness_report.py monitor "$(EVIDENCE)" $(if $(STEPS),--steps "$(STEPS)")

.PHONY: review-inventories
review-inventories: ## Compare source and restored fingerprint lists offline
	@python3 scripts/readiness_report.py inventories "$(SOURCE)" --restored "$(RESTORED)"

.PHONY: profile-review
profile-review: ## Cold and warm synthetic reconciliation including native peak memory
	$(SHADOW_ENV) $(API)/.venv/bin/python scripts/review_profile.py
