"""Gate 4 (release 2) — adversarial tests for the corrective migration
``20261125120002_set_approval_limit_revoke_anon.sql``.

Gate 4's effective-privilege check found the release-2 migration
``20261125120001_membership_limit_admin.sql`` repeats the G-B1 defect
class: its ``REVOKE ALL ... FROM PUBLIC`` does not remove the
Supabase platform default grants, so on the hosted pilot
``set_approval_limit`` carries EXECUTE for anon + authenticated
(proacl ``{postgres, anon, authenticated, service_role,
ap_invoice_app}``) although the migration says EXECUTE is "granted
only to ap_invoice_app". The function is SECURITY DEFINER and
validates nothing itself, so an unauthenticated caller with the
public anon key could invoke it through PostgREST RPC with arbitrary
(user, tenant, limit) and change any member's approval limit,
bypassing the API's admin-only / downward-only / own-limit rules
and writing no audit event. The same file's ``REVOKE ALL ... FROM
PUBLIC`` on ``revoked_tokens`` likewise left the full default table
grants to anon / authenticated in place (RLS policies were the only
control).

These tests reproduce that hosted state in the test DB (transient
NOLOGIN roles + explicit grants, dropped in a finally), apply the
corrective migration, and assert:
* the function ACL is back to owner + ap_invoice_app + service_role
  (service_role deliberately retained: it bypasses RLS by design and
  can already write memberships directly);
* anon / authenticated hold NO grant of any kind on revoked_tokens;
* ap_invoice_app still holds EXECUTE on the function and
  SELECT/INSERT/DELETE (no UPDATE) on revoked_tokens — the
  correction must not break the legitimate logout path.
"""
import psycopg

from .conftest import MIGRATIONS, TEST_DSN

CORRECTIVE = "20261125120002_set_approval_limit_revoke_anon.sql"


def _function_grantees(cur):
    cur.execute(
        "SELECT proacl FROM pg_proc WHERE proname = 'set_approval_limit'"
        " AND pronamespace = 'public'::regnamespace"
    )
    (acl,) = cur.fetchone()
    return {str(e).split("=", 1)[0] for e in acl}


def _table_grants(cur, role):
    cur.execute(
        "SELECT privilege_type FROM information_schema.role_table_grants"
        " WHERE table_schema = 'public' AND table_name = 'revoked_tokens'"
        " AND grantee = %s",
        (role,),
    )
    return {row[0] for row in cur.fetchall()}


def test_corrective_migration_revokes_platform_roles():
    """Simulated hosted state, then the corrective migration."""
    roles = ("anon", "authenticated", "service_role")
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        try:
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')
                cur.execute(f'CREATE ROLE "{role}" NOLOGIN')
            cur.execute(
                "GRANT EXECUTE ON FUNCTION"
                " public.set_approval_limit(uuid, uuid, numeric)"
                " TO anon, authenticated, service_role"
            )
            cur.execute(
                "GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE"
                " public.revoked_tokens TO anon, authenticated"
            )
            assert "anon=X/postgres" in str(
                cur.execute(
                    "SELECT proacl FROM pg_proc WHERE proname = 'set_approval_limit'"
                    " AND pronamespace = 'public'::regnamespace"
                ).fetchone()
            )
            assert _table_grants(cur, "anon"), "anon grants not simulated"
            cur.execute((MIGRATIONS / CORRECTIVE).read_text())
            grantees = _function_grantees(cur)
            assert grantees == {"postgres", "ap_invoice_app", "service_role"}, grantees
            assert _table_grants(cur, "anon") == set()
            assert _table_grants(cur, "authenticated") == set()
        finally:
            cur.execute(
                "REVOKE ALL ON FUNCTION"
                " public.set_approval_limit(uuid, uuid, numeric)"
                " FROM anon, authenticated, service_role"
            )
            cur.execute(
                "REVOKE ALL ON TABLE public.revoked_tokens"
                " FROM anon, authenticated, service_role"
            )
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')


def test_app_role_keeps_legitimate_grants_after_correction():
    """The correction must not break the API's own access."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute((MIGRATIONS / CORRECTIVE).read_text())
        cur.execute(
            "SELECT privilege_type FROM information_schema.routine_privileges"
            " WHERE routine_schema = 'public'"
            " AND routine_name = 'set_approval_limit' AND grantee = 'ap_invoice_app'"
        )
        assert {row[0] for row in cur.fetchall()} == {"EXECUTE"}
        assert _table_grants(cur, "ap_invoice_app") == {"SELECT", "INSERT", "DELETE"}
