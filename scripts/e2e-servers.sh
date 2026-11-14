#!/usr/bin/env bash
# Start API + web for Playwright and wait until BOTH answer before
# returning control. Playwright only probes the `url` (web :3000);
# without this, tests can start while the API (:8000) is still booting
# and logins fail with "Check the API is running".
set -u
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$HOME/.local/share/pnpm/bin:$PATH"
make dev &
DEV_PID=$!
trap 'kill $DEV_PID 2>/dev/null; wait $DEV_PID 2>/dev/null' INT TERM EXIT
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
wait $DEV_PID
