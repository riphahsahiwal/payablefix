"""Synthetic release fixture. Only run on the throwaway PostgreSQL service in Actions."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[2]
DB = "payablefix_release_ci"
RESTORED = "payablefix_restore_ci"
PSQL = [
    "psql",
    "-X",
    "-h",
    "127.0.0.1",
    "-p",
    "5432",
    "-U",
    "postgres",
    "-v",
    "ON_ERROR_STOP=1",
]
ROLES = ("anon", "authenticated", "service_role", "ap_invoice_app")
TABLES = {
    "tenants",
    "memberships",
    "vendors",
    "purchase_orders",
    "po_lines",
    "goods_receipts",
    "grn_lines",
    "contracts",
    "contract_prices",
    "invoices",
    "invoice_lines",
    "extraction_runs",
    "match_results",
    "exceptions",
    "approvals",
    "erp_postings",
    "audit_events",
    "llm_calls",
    "jobs",
    "tenant_settings",
    "revoked_tokens",
    "schema_migrations",
}
ROUTINES = {
    "auth_user_by_id",
    "membership_for_user",
    "set_approval_limit",
    "prevent_audit_mutation",
}
TRIAL = {
    "issue_evaluation_invite",
    "check_evaluation_invite",
    "redeem_evaluation_invite",
    "provision_trial_membership",
    "provision_trial_seat",
    "list_trial_tenants",
    "list_all_evaluation_feedback",
    "delete_trial_tenant",
}


def release_files():
    if os.getenv("GITHUB_ACTIONS") != "true" or sys.flags.optimize:
        sys.exit("Requires disposable GitHub Actions with assertions enabled")
    manifest = runpy.run_path(str(ROOT / "scripts/migrate-ci.py"))["MIGRATIONS"]
    assert manifest[0].endswith("_auth_stub.sql") and len(manifest) == 22
    return manifest[1:]


def apply_files(conn, names):
    if (
        conn.info.dbname != DB
        or conn.info.host != "127.0.0.1"
        or os.getenv("GITHUB_ACTIONS") != "true"
    ):
        sys.exit("Requires isolated release fixture")
    for name in names:
        conn.execute((ROOT / "supabase" / "migrations" / name).read_text())
        conn.execute(
            "INSERT INTO public.schema_migrations(filename) VALUES (%s)", (name,)
        )


def prepare(conn, names):
    # A hosted-shaped Auth schema, without the local password stub or any real users.
    conn.execute("""
        CREATE ROLE anon NOLOGIN;
        CREATE ROLE authenticated NOLOGIN;
        CREATE ROLE service_role NOLOGIN BYPASSRLS;
        CREATE ROLE ap_invoice_app LOGIN PASSWORD 'synthetic-release-ci-only';
        CREATE ROLE unintended_right NOLOGIN;
    """)
    platform_fixture(conn)
    conn.execute("""
        CREATE TABLE public.schema_migrations(filename text PRIMARY KEY, applied_at timestamptz DEFAULT now());
    """)
    apply_files(conn, names)
    seed(conn)


def platform_fixture(conn):
    conn.execute("""
        CREATE SCHEMA auth;
        CREATE TABLE auth.users (id uuid PRIMARY KEY, email text UNIQUE, encrypted_password text);
        CREATE FUNCTION auth.uid() RETURNS uuid LANGUAGE SQL STABLE AS $$
          SELECT (nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'sub')::uuid
        $$;
        ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO anon, authenticated, service_role;
        ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO anon, authenticated, service_role;
        ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT EXECUTE ON FUNCTIONS TO anon, authenticated, service_role;
    """)


def seed(conn):
    conn.execute("""
        GRANT USAGE ON SCHEMA public TO ap_invoice_app;
        GRANT SELECT, INSERT, UPDATE ON public.schema_migrations TO ap_invoice_app;
        GRANT ALL ON public.schema_migrations, public.invoices TO anon, authenticated, service_role;
        GRANT ALL ON SEQUENCE public.audit_events_id_seq TO anon, authenticated, service_role;
        GRANT MAINTAIN ON public.invoices TO unintended_right;
        GRANT unintended_right TO anon;
        CREATE TABLE public.unrelated(id int);
        INSERT INTO auth.users(id,email) VALUES
          ('10000000-0000-0000-0000-000000000001','owner@demo.test'),
          ('10000000-0000-0000-0000-000000000002','review@demo.test');
        INSERT INTO public.tenants(id,name) VALUES
          ('20000000-0000-0000-0000-000000000001','Synthetic A'),
          ('20000000-0000-0000-0000-000000000002','Synthetic B');
        INSERT INTO public.memberships(tenant_id, user_id, role) VALUES
          ('20000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','admin'),
          ('20000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000002','approver');
    """)


def policy(*, files, failure=None, apply=True, target=None, database=DB):
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or sys.flags.optimize
        or database not in (DB, RESTORED)
    ):
        sys.exit("Requires isolated release fixture")
    args = [*PSQL, "-d", database, "-q"]
    if apply:
        args.extend(["-v", f"commit_permissions_for={target or database}"])
        if files is not None:
            args.extend(["-v", f"commit_schema_files={files}"])
    args.extend(["-f", "scripts/db-release-permissions.sql"])
    result = subprocess.run(args, check=False, cwd=ROOT, capture_output=True, text=True)
    if failure:
        assert result.returncode != 0 and failure in result.stderr, result.stderr[-900:]
    elif result.returncode:
        raise AssertionError(result.stderr[-900:])


def check_access(conn, names):
    full = len(names) == 21
    tables = TABLES | ({"evaluation_invites", "evaluation_feedback"} if full else set())
    funcs = ROUTINES | (TRIAL if full else set())
    assert {
        row[0] for row in conn.execute("SELECT filename FROM public.schema_migrations")
    } == set(names)
    for role in ROLES:
        app = role == "ap_invoice_app"
        rows = conn.execute(
            """
            SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
                ARRAY(SELECT p FROM unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE',
                    'TRIGGER','REFERENCES','MAINTAIN']) AS p WHERE has_table_privilege(%s,c.oid,p))
            FROM pg_class c WHERE relnamespace='public'::regnamespace AND relname=ANY(%s)
        """,
            (role, list(tables)),
        ).fetchall()
        assert {row[0] for row in rows} == tables
        for name, enabled, forced, grants in rows:
            expected = {"SELECT", "INSERT", "UPDATE"}
            if name in ("invoice_lines", "exceptions", "match_results"):
                expected.add("DELETE")
            if name == "revoked_tokens":
                expected = {"SELECT", "INSERT", "DELETE"}
            if name == "evaluation_feedback":
                expected = {"SELECT", "INSERT"}
            if name == "schema_migrations":
                expected = {"SELECT"}
            if not app or name == "evaluation_invites":
                expected = set()
            assert set(grants) == expected, (name, role, grants)
            assert name == "schema_migrations" or (enabled and forced)
        functions = conn.execute(
            """
            SELECT proname,has_function_privilege(%s,oid,'EXECUTE') FROM pg_proc
            WHERE pronamespace='public'::regnamespace AND proname=ANY(%s)
        """,
            (role, list(funcs)),
        ).fetchall()
        assert len(functions) == len(funcs) and {x[0] for x in functions} == funcs
        for name, granted in functions:
            allowed = app and name not in (
                "prevent_audit_mutation",
                "redeem_evaluation_invite",
                "provision_trial_seat",
            )
            assert granted == allowed, (role, name)
        seq = conn.execute(
            """
            SELECT has_sequence_privilege(%s,'public.audit_events_id_seq','USAGE'),
                   has_sequence_privilege(%s,'public.audit_events_id_seq','SELECT'),
                   has_sequence_privilege(%s,'public.audit_events_id_seq','UPDATE')
        """,
            (role, role, role),
        ).fetchone()
        assert seq == (app, app, False), (role, seq)
    assert conn.execute(
        "SELECT has_table_privilege('anon','public.unrelated','SELECT')"
    ).fetchone()[0]
    print(
        f"PG17: {len(names)} files, {len(tables)} tables, {len(funcs)} routines, four roles verified"
    )


def main():
    if os.getenv("GITHUB_ACTIONS") != "true" or sys.flags.optimize:
        sys.exit("Requires disposable GitHub Actions with assertions enabled")
    count = int(sys.argv[1])
    assert count in (14, 21)
    names = release_files()[:count]
    with psycopg.connect(
        host="127.0.0.1", port=5432, user="postgres", dbname=DB, autocommit=True
    ) as conn:
        assert conn.info.server_version // 10000 == 17
        with conn.transaction():
            prepare(conn, names)
        policy(files=count, failure="Unexpected MAINTAIN")
        assert conn.execute(
            "SELECT has_table_privilege('anon','public.invoices','INSERT')"
        ).fetchone()[0]
        conn.execute("REVOKE unintended_right FROM anon")
        conn.execute("GRANT unintended_right TO ap_invoice_app")
        policy(files=count, failure="Unexpected MAINTAIN")
        conn.execute("REVOKE unintended_right FROM ap_invoice_app")
        # Same row count and latest version. A max-filename or count check would miss it.
        conn.execute(
            "UPDATE public.schema_migrations SET filename='0000.sql' WHERE filename=%s",
            (names[2],),
        )
        policy(files=count, failure="Migration ledger mismatch")
        conn.execute(
            "UPDATE public.schema_migrations SET filename=%s WHERE filename='0000.sql'",
            (names[2],),
        )
        conn.execute("ALTER TABLE public.invoices NO FORCE ROW LEVEL SECURITY")
        policy(files=count, failure="forced RLS mismatch")
        conn.execute("ALTER TABLE public.invoices FORCE ROW LEVEL SECURITY")
        conn.execute("GRANT UPDATE (name) ON public.vendors TO unintended_right")
        conn.execute("REVOKE MAINTAIN ON public.invoices FROM unintended_right")
        conn.execute("GRANT unintended_right TO authenticated")
        policy(files=count, failure="Unexpected inherited access")
        conn.execute("REVOKE unintended_right FROM authenticated")
        conn.execute(
            "GRANT UPDATE ON SEQUENCE public.audit_events_id_seq TO unintended_right"
        )
        conn.execute("GRANT unintended_right TO ap_invoice_app")
        policy(files=count, failure="Unexpected audit sequence privilege")
        conn.execute("REVOKE unintended_right FROM ap_invoice_app")
        policy(
            files=count, failure="Database confirmation mismatch", target="different_db"
        )
        policy(files=None, failure="Schema confirmation required")
        policy(files=21 if count == 14 else 14, failure="Schema confirmation mismatch")
        conn.execute("GRANT SELECT (name) ON public.vendors TO anon")
        policy(files=count, apply=False)
        assert conn.execute(
            "SELECT has_table_privilege('anon','public.invoices','INSERT')"
        ).fetchone()[0]
        for _ in range(2):
            policy(files=count)
            check_access(conn, names)
        assert not conn.execute(
            "SELECT has_any_column_privilege('anon', 'public.vendors', 'SELECT')"
        ).fetchone()[0]
        for role in ROLES:
            with conn.transaction(force_rollback=True):
                conn.execute(
                    psycopg.sql.SQL("SET LOCAL ROLE {}").format(
                        psycopg.sql.Identifier(role)
                    )
                )
                try:
                    with conn.transaction():
                        conn.execute(
                            "UPDATE public.schema_migrations SET applied_at=now() WHERE false"
                        )
                except psycopg.errors.InsufficientPrivilege:
                    pass
                else:
                    raise AssertionError(f"{role} unexpectedly wrote the ledger")
        if count == 21:
            conn.execute("""
                UPDATE public.tenants SET is_trial=true, trial_expires_at=now()+interval '1 day'
                WHERE name='Synthetic B'
            """)
        with conn.transaction(force_rollback=True):
            conn.execute("SET LOCAL ROLE ap_invoice_app")
            conn.execute(
                "SELECT set_config('request.jwt.claims',%s,true)",
                (json.dumps({"sub": "10000000-0000-0000-0000-000000000001"}),),
            )
            assert conn.execute("SELECT name FROM public.tenants").fetchall() == [
                ("Synthetic A",)
            ]
            assert (
                conn.execute("SELECT count(*) FROM public.memberships").fetchone()[0]
                == 1
            )
        print(
            "PASS: rejected inherited privileges, atomic rollback, dry run, repeat apply and tenant isolation"
        )


if __name__ == "__main__":
    main()
