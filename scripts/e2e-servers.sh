#!/usr/bin/env bash
# Start API + web for Playwright and wait until BOTH answer before
# returning control. Playwright only probes the `url` (web :3000);
# without this, tests can start while the API (:8000) is still booting
# and logins fail with "Check the API is running".
#
# NOTE (2026-11-28, Stream H): this script deliberately does NOT use
# `make dev` or `pnpm dev`. The repo targets pnpm 9 (Makefile header);
# the VM carries pnpm 12, which refuses `pnpm dev` / `pnpm exec` with
# ERR_PNPM_VERIFY_DEPS_BEFORE_RUN (it wants to drop `pnpm.overrides`
# from the lockfile). Both servers are started with their binaries
# directly, so the E2E stack works on any pnpm version — or none.
# API start is the same command `make dev` uses (uvicorn via uv,
# PYTHONPATH=src); web is the Next.js dev binary directly.
# If ./node_modules/.bin/next is missing, run
# scripts/setup-worktree-web.sh first (or `pnpm install` in apps/web).
set -u
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH"

# API (:8000). `uv run` needs uv on PATH (see export above).
(cd apps/api && PYTHONPATH=src uv run uvicorn ap_invoice.main:app --host 0.0.0.0 --port 8000 --reload) &
API_PID=$!

# Web (:3000). Direct binary — never `pnpm dev`.
if [[ ! -x apps/web/node_modules/.bin/next ]]; then
  echo "apps/web/node_modules/.bin/next not found — run scripts/setup-worktree-web.sh (or pnpm install in apps/web) first" >&2
  kill $API_PID 2>/dev/null; exit 1
fi
(cd apps/web && ./node_modules/.bin/next dev -p 3000) &
WEB_PID=$!

trap 'kill $API_PID $WEB_PID 2>/dev/null; wait $API_PID $WEB_PID 2>/dev/null' INT TERM EXIT
for i in $(seq 1 60); do
  if curl -sf -m 2 http://127.0.0.1:8000/health >/dev/null 2>&1 \
     && curl -sf -m 2 http://127.0.0.1:3000/ >/dev/null 2>&1; then
    echo "e2e servers ready (API :8000 + web :3000)"
    break
  fi
  sleep 2
done
curl -sf -m 2 http://127.0.0.1:8000/health >/dev/null \
  || { echo "API :8000 never came up" >&2; exit 1; }
curl -sf -m 2 http://127.0.0.1:3000/ >/dev/null \
  || { echo "Web :3000 never came up" >&2; exit 1; }
wait $API_PID $WEB_PID
