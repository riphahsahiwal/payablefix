#!/usr/bin/env python3
"""Apply pending migrations to the database in DATABASE_URL.

This is the CI counterpart of scripts/db-migrate.sh: db-migrate.sh
targets the local apt Postgres (hardcoded 127.0.0.1, databases
ap_invoice_dev + ap_invoice_test, needs psql), which does not exist
on a CI runner. The E2E smoke job runs against a Postgres service
container whose database starts EMPTY, so global.setup.ts's
``make seed`` would fail on missing tables without this step.

Same order and tracking as db-migrate.sh (auth stub BEFORE v1 —
v1 references auth.users; alphabetical order would put v1 first).
Re-runs are safe: applied files are recorded in
public.schema_migrations and skipped.

Run: DATABASE_URL=... uv run python scripts/migrate-ci.py
(needs psycopg, which the API venv provides).
"""

import os
import sys
from pathlib import Path

import psycopg

MIGRATIONS = (
    "20261114130000_auth_stub.sql",
    "20261114120000_v1_core_schema.sql",
    "20261114130001_tenant_settings.sql",
    "20261114130002_fix_memberships_rls.sql",
    "20261114130003_explanation_source.sql",
    "20261115130000_force_rls_app_role.sql",
    "20261115130001_fix_auth_uid_empty_claims.sql",
    "20261123120000_decider_membership_lookup.sql",
    "20261123120001_membership_lookup_revoke_anon.sql",
    "20261123120002_auth_user_by_id_revoke_anon.sql",
    "20261125120000_p5_financial_policy.sql",
    "20261125120000_session_revocation.sql",
    "20261125120001_membership_limit_admin.sql",
    "20261125120002_set_approval_limit_revoke_anon.sql",
    "20261125120003_auth_user_credential_revoke_anon.sql",
    "20261129120001_evaluation_trials.sql",
    "20261129120002_evaluation_two_seats_supabase.sql",
    "20261129120003_evaluation_trial_seat_ambiguity_fix.sql",
    "20261129120004_evaluation_trial_seat_ambiguity_fix2.sql",
    "20261130120000_evaluation_operator_role.sql",
    "20261218120000_serialize_trial_seats.sql",
    "20261218130000_trial_permissions.sql",
)


def main() -> int:
    dsn = os.environ.get("DATABASE_URL")
    from psycopg.conninfo import conninfo_to_dict
    params = conninfo_to_dict(dsn or "")
    if (params.get("host") not in ("localhost", "127.0.0.1") or
            params.get("dbname") != "ap_invoice_test" or "hostaddr" in params):
        print("migrate-ci requires the local ap_invoice_test database", file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parents[1]
    if set(MIGRATIONS) != {p.name for p in (root / "supabase/migrations").glob("*.sql")}:
        raise RuntimeError("CI migration manifest is incomplete")
    baseline = MIGRATIONS.index("20261129120001_evaluation_trials.sql")
    files = MIGRATIONS[:baseline] if sys.argv[1:] == ["--pre-trial"] else MIGRATIONS
    with psycopg.connect(dsn, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')
        cur.execute(
            "CREATE TABLE IF NOT EXISTS public.schema_migrations"
            " (filename TEXT PRIMARY KEY,"
            "  applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
        for name in files:
            cur.execute(
                "SELECT 1 FROM public.schema_migrations WHERE filename = %s",
                (name,),
            )
            if cur.fetchone():
                print(f"already applied: {name}")
                continue
            print(f"applying: {name}")
            cur.execute((root / "supabase" / "migrations" / name).read_text())
            cur.execute(
                "INSERT INTO public.schema_migrations (filename) VALUES (%s)",
                (name,),
            )
    print("migrate-ci: migrations up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
