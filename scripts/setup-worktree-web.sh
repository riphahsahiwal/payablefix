#!/usr/bin/env bash
# Provision apps/web/node_modules for a worktree checkout.
#
# Why this script exists (2026-11-28, Stream H): worktree node_modules
# copies are unreliable. Two separate failures in one day — a plain
# copy missing @supabase/ssr (present in package.json + lockfile) and
# a copy whose symlinks pointed at ANOTHER worktree — both left the
# web server unable to start, and the failure only surfaced at E2E
# time. A symlink is not an option either: Turbopack rejects symlinked
# node_modules (PactScope Review B lesson, same VM).
#
# Usage: bash scripts/setup-worktree-web.sh [--from <dir>]
#   --from <dir>   copy node_modules from a known-complete tree
#                  (or set KNOWN_GOOD_NODE_MODULES). Faster than a
#                  fresh install; rsync -aH preserves the hardlinks
#                  pnpm relies on.
#   no --from      run a real `pnpm install --frozen-lockfile` in
#                  apps/web. On pnpm 12, build scripts are blocked by
#                  default, so esbuild is explicitly allowed (Stream D
#                  proved this command works on this VM).
#
# Sentinel check: @supabase/ssr + .bin/next + .bin/playwright must
# exist afterwards. The script exits non-zero and says so if any is
# missing — never silently leave a broken tree behind.
#
# Verification status: the --from (rsync) path and the no-op path
# (already-complete tree) were executed 2026-11-28. The pnpm-install
# fallback path is code-reviewed, not executed here — it is the same
# command Stream D already ran successfully on this VM.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$HOME/.local/share/pnpm/bin:$PATH"

FROM="${KNOWN_GOOD_NODE_MODULES:-}"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --from) FROM="$2"; shift 2 ;;
    *) echo "unknown argument: $1 (usage: $0 [--from <dir>])" >&2; exit 2 ;;
  esac
done

sentinels_ok() {
  [[ -f apps/web/node_modules/@supabase/ssr/package.json ]] \
    && [[ -x apps/web/node_modules/.bin/next ]] \
    && [[ -x apps/web/node_modules/.bin/playwright ]]
}

if sentinels_ok; then
  echo "apps/web/node_modules is complete (sentinels present) — nothing to do."
  exit 0
fi

if [[ -n "$FROM" ]]; then
  if [[ ! -f "$FROM/@supabase/ssr/package.json" ]] \
     || [[ ! -x "$FROM/.bin/next" ]] \
     || [[ ! -x "$FROM/.bin/playwright" ]]; then
    echo "source tree $FROM is not complete (sentinels missing) — refusing to copy" >&2
    exit 1
  fi
  echo "Copying node_modules from $FROM ..."
  mkdir -p apps/web/node_modules
  rsync -aH --delete "$FROM"/ apps/web/node_modules/
  if sentinels_ok; then
    echo "apps/web/node_modules provisioned from $FROM."
    exit 0
  fi
  echo "rsync finished but sentinels are still missing — tree is broken" >&2
  exit 1
fi

PNPM="$(command -v pnpm || true)"
if [[ -z "$PNPM" ]]; then
  echo "pnpm not found and no --from tree given — cannot provision apps/web/node_modules" >&2
  exit 1
fi
echo "Running pnpm install --frozen-lockfile in apps/web ..."
(cd apps/web && "$PNPM" install --frozen-lockfile --allow-build=esbuild)
if sentinels_ok; then
  echo "apps/web/node_modules provisioned by pnpm install."
  exit 0
fi
echo "pnpm install finished but sentinels are still missing — tree is broken" >&2
exit 1
