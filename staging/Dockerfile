# Single, disposable staging process group. No external database or provider credentials.
FROM node:22-bookworm-slim AS frontend
WORKDIR /web
ENV NEXT_TELEMETRY_DISABLED=1 NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:9900 NEXT_PUBLIC_SUPABASE_ANON_KEY=staging-public-client
RUN npm install -g pnpm@9.15.9
COPY apps/web/package.json apps/web/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY apps/web/ ./
# Keep the release sources unchanged. Limit connections to same-origin routes in this build.
RUN sed -i -e '/reactStrictMode: true,/a\  output: "standalone", experimental: { cpus: 2 },' -e 's| https://payablefix.onrender.com||g' -e 's| https://\*.supabase.co||g' next.config.ts lib/csp.ts && \
    sed -i -e '/^import Link from/d' -e 's/Use your work email to continue./Synthetic testing only. Use your private staging account./' \
    -e '/<a href="\/forgot-password"/,/<\/small>/c\          <small>Use the five practice invoices. Changes can reset after inactivity.</small>' \
    -e 's/Pilot sign-in — use the account created for you in Supabase./Staging · Financial actions and file uploads are disabled./' app/login/page.tsx && \
    pnpm build

FROM python:3.12-slim-trixie AS deps
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:0.13.0 /uv /usr/local/bin/uv
COPY apps/api/pyproject.toml apps/api/uv.lock ./
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libjpeg62-turbo-dev zlib1g-dev libfreetype6-dev libwebp-dev liblcms2-dev libopenjp2-7-dev libtiff-dev && uv sync --frozen --no-dev

FROM python:3.12-slim-trixie
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends nginx postgresql-common libjpeg62-turbo zlib1g libfreetype6 libwebp7 libwebpmux3 libwebpdemux2 liblcms2-2 libopenjp2-7 libtiff6 libstdc++6 && \
    echo 'create_main_cluster = false' > /etc/postgresql-common/createcluster.conf && \
    apt-get install -y --no-install-recommends postgresql-17 && rm -rf /var/lib/apt/lists/* && \
    useradd -M -u 11001 apiworker && useradd -M -u 11002 webworker && useradd -M -u 11003 authworker
COPY --from=supabase/gotrue:v2.200.0@sha256:d802683e59043f37d2e08be01cdbdc496f0003d971b0baff6963060180cc601e /usr/local/bin/auth /usr/local/bin/auth
COPY --from=supabase/gotrue:v2.200.0@sha256:d802683e59043f37d2e08be01cdbdc496f0003d971b0baff6963060180cc601e /usr/local/etc/auth/migrations /usr/local/etc/auth/migrations
COPY --from=frontend /usr/local/bin/node /usr/local/bin/node
COPY --from=frontend /web/.next/standalone /web
COPY --from=frontend /web/.next/static /web/.next/static
COPY --from=deps /app/.venv ./.venv
COPY apps/api/src ./src
COPY scripts/migrate-ci.py scripts/db-create-app-role.sql scripts/db-apply-app-role-grants.sql ./scripts/
COPY supabase/migrations ./supabase/migrations/
COPY staging/ ./staging/
RUN mkdir -p /app/storage /web/.next/cache && chown apiworker /app/storage && chown webworker /web/.next/cache && \
    node -v && .venv/bin/python -c 'import httpx, psycopg, jwt, PIL' && test -f /web/server.js
EXPOSE 10000
CMD ["/app/.venv/bin/python","staging/boot.py"]
