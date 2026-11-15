#!/usr/bin/env bash
# Validate a pilot environment file before it is entered in the
# Render/Netlify dashboards (docs/pilot-prep.md).
#
# Checks structure only — it never invents users, limits or secrets
# and it never prints a value, only the variable name and the rule
# that failed. A file that still holds the `<...>` placeholders from
# .env.pilot.example FAILS, which is the point: the template itself
# must not pass.
#
# Usage:
#   bash scripts/validate-pilot-env.sh [env-file]
#   (default: .env.pilot — the founder's filled-in copy; never commit it)
# Exit 0 when every check passes, 1 otherwise.
set -uo pipefail

FILE="${1:-.env.pilot}"
fail=0
warn=0

note() { printf '  FAIL %s: %s\n' "$1" "$2"; fail=1; }
warn_note() { printf '  WARN %s: %s\n' "$1" "$2"; warn=1; }

if [ ! -r "$FILE" ]; then
    echo "cannot read env file: $FILE (copy .env.pilot.example and fill it in)"
    exit 1
fi

# Read KEY=VALUE lines (skip blanks and comments) into an assoc array.
declare -A V
while IFS='=' read -r key value || [ -n "$key" ]; do
    case "$key" in ''|'#'*) continue ;; esac
    key="${key%%[[:space:]]*}"
    value="${value%%$'\r'}"
    # Strip surrounding quotes, if the founder quoted a value.
    value="${value%\"}"; value="${value#\"}"
    value="${value%\'}"; value="${value#\'}"
    V["$key"]="$value"
done < "$FILE"

required=(APP_ENV AUTH_PROVIDER DATABASE_URL SUPABASE_URL CORS_ORIGINS
          NEXT_PUBLIC_API_BASE_URL LLM_PROVIDER ERP_ADAPTER OCR_ENGINE
          STORAGE_BUCKET STORAGE_BACKEND SUPABASE_SERVICE_ROLE_KEY)
for key in "${required[@]}"; do
    val="${V[$key]:-}"
    if [ -z "$val" ]; then
        note "$key" "missing or empty"
        continue
    fi
    case "$val" in
        *'<'*|*'>'*|*placeholder*)
            note "$key" "still holds a placeholder in angle brackets — fill in the real value" ;;
    esac
done

[ "${V[APP_ENV]:-}" = "pilot" ] || note "APP_ENV" "must be exactly 'pilot'"
[ "${V[AUTH_PROVIDER]:-}" = "supabase" ] || note "AUTH_PROVIDER" "must be 'supabase' (the stub login is disabled in the pilot)"
case "${V[SUPABASE_URL]:-}" in
    https://*) ;;
    *) note "SUPABASE_URL" "must be an https:// URL of the hosted project" ;;
esac
case "${V[SUPABASE_URL]:-}" in
    *localhost*|*127.0.0.1*) note "SUPABASE_URL" "must not point at localhost" ;;
esac
case "${V[DATABASE_URL]:-}" in
    postgresql://ap_invoice_app:*@*|postgresql://ap_invoice_app@*) ;;
    postgresql://postgres@*|postgresql://postgres:*@*)
        note "DATABASE_URL" "must connect as ap_invoice_app, never as the superuser (bypasses RLS)" ;;
    *) note "DATABASE_URL" "must be postgresql://ap_invoice_app:PASSWORD@HOST:5432/DB" ;;
esac
[ "${V[LLM_PROVIDER]:-}" = "none" ] || note "LLM_PROVIDER" "must be 'none' for the pilot"
[ "${V[ERP_ADAPTER]:-}" = "mock" ] || note "ERP_ADAPTER" "must be 'mock' for the pilot"
[ "${V[OCR_ENGINE]:-}" = "text_layer" ] || note "OCR_ENGINE" "must be 'text_layer' for the first pilot (ADR-005)"
[ "${V[STORAGE_BACKEND]:-}" = "supabase" ] || note "STORAGE_BACKEND" "must be 'supabase' for the pilot (Render is ephemeral; local disk loses uploads on restart)"
case "${V[SUPABASE_SERVICE_ROLE_KEY]:-}" in
    '' ) note "SUPABASE_SERVICE_ROLE_KEY" "required when STORAGE_BACKEND=supabase — the API refuses to start without it (server-side Storage calls only, never in the client bundle)" ;;
    eyJ* ) ;;
    *) note "SUPABASE_SERVICE_ROLE_KEY" "must be the legacy service_role JWT (starts eyJ); the new-format sb_secret_ key is not verified for Storage" ;;
esac
case "${V[CORS_ORIGINS]:-}" in
    https://*) ;;
    *) note "CORS_ORIGINS" "must be the https:// pilot web URL only" ;;
esac
case "${V[CORS_ORIGINS]:-}" in
    *localhost*|*127.0.0.1*) note "CORS_ORIGINS" "must not contain localhost" ;;
esac
case "${V[NEXT_PUBLIC_API_BASE_URL]:-}" in
    https://*) ;;
    *) note "NEXT_PUBLIC_API_BASE_URL" "must be the https:// pilot API URL" ;;
esac
case "${V[SUPABASE_JWT_SECRET]:-}" in
    ''|*'<'*|*'>'*)
        [ -z "${V[SUPABASE_JWT_SECRET]:-}" ] || note "SUPABASE_JWT_SECRET" "still holds a placeholder — leave it empty unless the project is legacy HS256" ;;
esac
if [ -n "${V[JWT_SECRET]:-}" ]; then
    warn_note "JWT_SECRET" "present but unused in the pilot (Supabase Auth signs tokens); remove it to avoid confusion"
fi

if [ "$fail" -ne 0 ]; then
    echo "pilot env INVALID: $FILE — fix the failures above before entering values in the dashboards"
    exit 1
fi
[ "$warn" -ne 0 ] && echo "pilot env OK with warnings: $FILE" || echo "pilot env OK: $FILE"
exit 0
