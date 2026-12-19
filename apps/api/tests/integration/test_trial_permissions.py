"""The same permissions must survive bootstrap, migration and restore."""

import psycopg
import pytest
from psycopg import sql

from .conftest import APP_TEST_DSN, MIGRATIONS, TEST_DSN

POLICY = MIGRATIONS / "20261218130000_trial_permissions.sql"
ROLE = "ap_invoice_app"
PLATFORM = ("anon", "authenticated", "service_role")
TRIAL = {
    "issue_evaluation_invite",
    "redeem_evaluation_invite",
    "check_evaluation_invite",
    "provision_trial_membership",
    "provision_trial_seat",
    "list_trial_tenants",
    "list_all_evaluation_feedback",
    "delete_trial_tenant",
}


def _check_permissions(conn, role, *, stub=True):
    app = role == ROLE
    functions = conn.execute(
        "SELECT proname, has_function_privilege(%s, oid, 'EXECUTE') "
        "FROM pg_proc WHERE pronamespace = 'public'::regnamespace AND proname = ANY(%s)",
        (role, list(TRIAL)),
    ).fetchall()
    assert len(functions) == len(TRIAL)
    assert {name for name, _ in functions} == TRIAL
    for name, execute in functions:
        allowed = (
            app and name != "provision_trial_seat" and (stub or name != "redeem_evaluation_invite")
        )
        assert execute == allowed, (role, name)
    for table, expected in {
        "evaluation_invites": set(),
        "evaluation_feedback": {"SELECT", "INSERT"},
        "revoked_tokens": {"SELECT", "INSERT", "DELETE"},
        "schema_migrations": {"SELECT"},
        "approvals": {"SELECT", "INSERT", "UPDATE"},
        "erp_postings": {"SELECT", "INSERT", "UPDATE"},
    }.items():
        privileges = {
            perm
            for perm in (
                "SELECT",
                "INSERT",
                "UPDATE",
                "DELETE",
                "TRUNCATE",
                "TRIGGER",
                "REFERENCES",
                *(("MAINTAIN",) if conn.info.server_version >= 170000 else ()),
            )
            if conn.execute(
                "SELECT has_table_privilege(%s, %s, %s)", (role, f"public.{table}", perm)
            ).fetchone()[0]
        }
        assert privileges == (expected if app else set()), (role, table, privileges)


def test_unexpected_inherited_grant_stops_upgrade():
    with psycopg.connect(TEST_DSN) as conn, conn.transaction(force_rollback=True):
        conn.execute("CREATE ROLE fixture_parent NOLOGIN")
        conn.execute("GRANT fixture_parent TO ap_invoice_app")
        conn.execute("GRANT SELECT ON public.evaluation_invites TO fixture_parent")
        with pytest.raises(psycopg.errors.RaiseException, match="Unexpected inherited app"):
            conn.execute(POLICY.read_text())


def test_fresh_role_cannot_use_internal_seat_helper_or_read_invites():
    with psycopg.connect(APP_TEST_DSN) as conn:
        _check_permissions(conn, ROLE)


def test_upgrade_removes_direct_and_public_grants_and_disables_stub_on_hosted_schema():
    # All role and grant changes are confined to a rolled-back synthetic fixture.
    with psycopg.connect(TEST_DSN) as conn, conn.transaction(force_rollback=True):
        for role in PLATFORM:
            if not conn.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,)).fetchone():
                conn.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(role)))
        # Emulate explicit platform defaults, an older broad app grant, and
        # pg_restore --no-privileges (PUBLIC gets EXECUTE by default).
        conn.execute(
            "GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public "
            "TO PUBLIC, anon, authenticated, service_role, ap_invoice_app"
        )
        conn.execute(
            "GRANT ALL ON public.evaluation_invites, public.evaluation_feedback, "
            "public.revoked_tokens, public.schema_migrations, public.approvals, public.erp_postings "
            "TO PUBLIC, anon, authenticated, service_role, ap_invoice_app"
        )
        conn.execute("ALTER TABLE auth.users RENAME COLUMN password_hash TO encrypted_password")
        for _ in range(2):
            conn.execute(POLICY.read_text())
            for role in (*PLATFORM, ROLE):
                _check_permissions(conn, role, stub=False)
            assert not conn.execute(
                "SELECT has_function_privilege('ap_invoice_app', "
                "'public.auth_user_credential(text)', 'EXECUTE')"
            ).fetchone()[0]
