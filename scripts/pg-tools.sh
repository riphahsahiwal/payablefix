#!/usr/bin/env bash
# Shared helpers for the backup / restore drill scripts.
#
# Source it from a drill script; do not run it directly:
#   . "$ROOT/scripts/pg-tools.sh"
#
# Why this file exists (2026-11-22, 24% backup workstream):
# 1. pg_dump / pg_restore / psql move after VM replacements (apt
#    PostgreSQL wiped, pgserver pginstall fallback, /usr/bin shims).
#    resolve_pg_bin searches PATH, then the Debian postgresql-16 dir,
#    then the pgserver pginstall dir, and fails loudly when the tool
#    is nowhere — instead of a bare "command not found" halfway
#    through a drill.
# 2. The old drill scripts piped pg_restore through
#    `grep -v warning || true`, which swallowed a nonzero pg_restore
#    exit code: a failed restore looked like a passed one.
#    pg_restore_checked preserves the exit code and also fails on a
#    "pg_restore: error" line even if the exit code is 0.
# 3. insert_drill_fixture gives the document verifier a guaranteed
#    in-scope invoice<->file link in the DRILL database (the P1 drill
#    covered 0 documents because every dev invoice had
#    storage_path NULL, and the 2026-11-22 baseline failed 13/13
#    because the shared dev DB holds storage_paths from other
#    worktrees). The fixture lives in the drill DB only — the source
#    database stays read-only — and the drill DB is dropped by the
#    caller's cleanup trap.

# Candidate directories for the pg tools, in search order after PATH.
PG_TOOL_DIRS=(
    "$HOME/.local/bin"
    "/usr/lib/postgresql/16/bin"
    "$HOME/.local/lib/python3.12/site-packages/pgserver/pginstall/bin"
)

# resolve_pg_bin <tool>: print the full path of a pg tool, or fail.
resolve_pg_bin() {
    local tool="$1" dir path
    path="$(command -v "$tool" 2>/dev/null || true)"
    if [ -n "$path" ]; then
        echo "$path"
        return 0
    fi
    for dir in "${PG_TOOL_DIRS[@]}"; do
        if [ -x "$dir/$tool" ]; then
            echo "$dir/$tool"
            return 0
        fi
    done
    echo "ERROR: $tool not found (PATH, /usr/lib/postgresql/16/bin, pgserver pginstall)" >&2
    echo "ERROR: recover PostgreSQL binaries per AGENTS.md, then re-run the drill" >&2
    return 1
}

# pg_restore_checked <db_url> <dump>: restore, printing pg_restore's
# non-warning output; fail when pg_restore fails OR reports an error.
pg_restore_checked() {
    local db_url="$1" dump="$2" tmp rc restore_bin
    restore_bin="$(resolve_pg_bin pg_restore)" || return 1
    tmp="$(mktemp)"
    # `|| rc=$?` (not `; rc=$?`): under `set -e` a bare failing
    # command exits the calling shell before rc is read, and the
    # drill dies with no diagnostic. The OR-list form is exempt.
    rc=0
    "$restore_bin" -d "$db_url" --no-owner --no-privileges "$dump" >"$tmp" 2>&1 || rc=$?
    grep -v "^pg_restore: warning:" "$tmp" || true
    if grep -q "^pg_restore: error" "$tmp"; then
        echo "ERROR: pg_restore reported an error restoring $dump" >&2
        rm -f "$tmp"
        return 1
    fi
    rm -f "$tmp"
    if [ "$rc" -ne 0 ]; then
        echo "ERROR: pg_restore failed (exit $rc) restoring $dump" >&2
        return 1
    fi
    return 0
}

# apply_app_role_grants <db_url>: re-apply the app-role grants to a
# restored database (Phase 9, 2026-11-23). pg_restore
# --no-owner --no-privileges does not restore GRANTs, so a restored
# DB has zero table ACLs and the app role gets `permission denied`
# on every query. Run right after pg_restore_checked, before any
# app-role check. Idempotent (the SQL is grants-only, no role
# creation, no password); fails loudly when the role does not exist.
apply_app_role_grants() {
    local db_url="$1" psql_bin tools_root
    psql_bin="$(resolve_pg_bin psql)" || return 1
    tools_root="${ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
    "$psql_bin" "$db_url" -v ON_ERROR_STOP=1 \
        -f "$tools_root/scripts/db-apply-app-role-grants.sql" || return 1
    echo "app-role grants applied to $db_url"
    return 0
}

# insert_drill_fixture <db_url> <drill_storage> <source_storage> <stamp>:
# write one deterministic synthetic PDF into the drill storage copy and
# insert one invoice row into the DRILL database pointing at it. The
# recorded storage_path is under <source_storage> (the dir that was
# backed up); the verifier resolves it relative to that root and reads
# the file from the drill copy. Prints the fixture invoice number.
# Fails loudly when the drill DB has no tenant/vendor to attach to —
# without a fixture the document check can pass with 0 documents
# checked, which proves nothing (the P1 gap).
insert_drill_fixture() {
    local db_url="$1" drill_storage="$2" source_storage="$3" stamp="$4"
    local psql_bin fixture_dir fixture_file fixture_sha tenant_id vendor_id
    psql_bin="$(resolve_pg_bin psql)" || return 1
    fixture_dir="$drill_storage/invoice-originals"
    mkdir -p "$fixture_dir"
    fixture_file="$fixture_dir/drill-fixture-$stamp.pdf"
    printf '%s\n' '%PDF-1.4' \
        '1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj' \
        '2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj' \
        '3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >> endobj' \
        'trailer << /Root 1 0 R >>' '%%EOF' > "$fixture_file"
    fixture_sha="$(sha256sum "$fixture_file" | cut -d' ' -f1)"
    tenant_id="$("$psql_bin" "$db_url" -t -A -v ON_ERROR_STOP=1 \
        -c "SELECT id FROM public.tenants ORDER BY id LIMIT 1;")"
    if [ -z "$tenant_id" ]; then
        echo "ERROR: drill DB has no tenant; cannot insert the drill fixture" >&2
        return 1
    fi
    vendor_id="$("$psql_bin" "$db_url" -t -A -v ON_ERROR_STOP=1 \
        -c "SELECT id FROM public.vendors WHERE tenant_id = '$tenant_id' ORDER BY id LIMIT 1;")"
    if [ -z "$vendor_id" ]; then
        echo "ERROR: drill DB tenant $tenant_id has no vendor; cannot insert the drill fixture" >&2
        return 1
    fi
    "$psql_bin" "$db_url" -v ON_ERROR_STOP=1 \
        -v tenant_id="$tenant_id" -v vendor_id="$vendor_id" \
        -v fixture_number="DRILL-FIXTURE-$stamp" \
        -v fixture_sha="$fixture_sha" \
        -v fixture_path="$source_storage/invoice-originals/drill-fixture-$stamp.pdf" <<'SQL'
INSERT INTO public.invoices
    (tenant_id, vendor_id, invoice_number, invoice_date, currency,
     subtotal, tax_total, total, status, file_sha256, storage_path,
     uploaded_by, confidence_min)
VALUES (:'tenant_id', :'vendor_id', :'fixture_number', CURRENT_DATE, 'PKR',
        0, 0, 0, 'uploaded', :'fixture_sha', :'fixture_path', NULL, NULL);
SQL
    echo "drill fixture: DRILL-FIXTURE-$stamp (sha256 $fixture_sha)"
    return 0
}
