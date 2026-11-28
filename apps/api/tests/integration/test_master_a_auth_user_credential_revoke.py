"""Master mission, stream A — corrective migration
``20261125120003_auth_user_credential_revoke_anon.sql``.

``public.auth_user_credential(text)`` is the fourth instance of the
G-B1 defect class (MIG4-03, FR-40 package — recorded as a latent
risk, never fixed): migration 20261115130000 created it SECURITY
DEFINER with only ``REVOKE ALL ... FROM PUBLIC``, so on a DB with
Supabase platform default grants it carries EXECUTE for anon +
authenticated. Unlike the three functions already revoked, this one
returns password hashes, so an unauthenticated PostgREST RPC call
with an arbitrary email would harvest a PBKDF2 hash for offline
cracking, with no audit event.

Scope, stated honestly: the function does NOT exist on the hosted
pilot (its creation is guarded on the stub-only
``auth.users.password_hash`` column), so there is no hosted exposure
today — the migration is a no-op there. These tests reproduce the
latent state in the test DB (transient NOLOGIN roles + explicit
grants, dropped in a finally), apply the corrective migration, and
assert the ACL is back to owner + ap_invoice_app + service_role
(service_role deliberately retained: it bypasses RLS by design and
can already read auth.users directly), the app role keeps EXECUTE,
the function still resolves a user, and the migration applies
cleanly when the function is absent (MIG4-02 lesson: the two
earlier revoke migrations fail 42883 on a missing target).
"""

import psycopg

from .conftest import APP_TEST_DSN, CLERK, MIGRATIONS, TEST_DSN

CORRECTIVE = "20261125120003_auth_user_credential_revoke_anon.sql"

_CREATE_FUNCTION = """
create or replace function public.auth_user_credential(p_email text)
returns table (id uuid, email text, password_hash text)
language sql stable security definer
set search_path = auth, public
as $func$
  select u.id, u.email, u.password_hash
  from auth.users u where lower(u.email) = lower(p_email);
$func$;
revoke all on function public.auth_user_credential(text) from public;
"""


def _function_grantees(cur):
    cur.execute(
        "SELECT proacl FROM pg_proc WHERE proname = 'auth_user_credential'"
        " AND pronamespace = 'public'::regnamespace"
    )
    row = cur.fetchone()
    assert row is not None, "auth_user_credential missing from test DB"
    (acl,) = row
    return {str(e).split("=", 1)[0] for e in acl}


def test_corrective_migration_revokes_platform_roles():
    """Simulated hosted state, then the corrective migration."""
    roles = ("anon", "authenticated", "service_role")
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        try:
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')
                cur.execute(f'CREATE ROLE "{role}" NOLOGIN')
            cur.execute(
                "GRANT EXECUTE ON FUNCTION public.auth_user_credential(text)"
                " TO anon, authenticated, service_role"
            )
            assert "anon" in _function_grantees(cur)
            cur.execute((MIGRATIONS / CORRECTIVE).read_text())
            grantees = _function_grantees(cur)
            assert grantees == {"postgres", "ap_invoice_app", "service_role"}, grantees
        finally:
            cur.execute(
                "REVOKE ALL ON FUNCTION public.auth_user_credential(text)"
                " FROM anon, authenticated, service_role"
            )
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')


def test_app_role_keeps_execute_and_function_still_resolves():
    """The correction must not break the login path: the app role
    keeps EXECUTE and the function still returns the row for a
    known email (id + email + password_hash)."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute((MIGRATIONS / CORRECTIVE).read_text())
        cur.execute(
            "SELECT privilege_type FROM information_schema.routine_privileges"
            " WHERE routine_schema = 'public'"
            " AND routine_name = 'auth_user_credential' AND grantee = 'ap_invoice_app'"
        )
        assert {row[0] for row in cur.fetchall()} == {"EXECUTE"}
    with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, email, password_hash FROM public.auth_user_credential(%s)",
            ("clerk@demo.test",),
        )
        row = cur.fetchone()
        assert row is not None
        assert str(row[0]) == str(CLERK)
        assert row[1] == "clerk@demo.test"
        assert row[2].startswith("pbkdf2_sha256$")


def test_migration_is_noop_when_function_absent():
    """Hosted shape: the function does not exist, so the migration
    must apply cleanly (no 42883) and change nothing. The function
    is restored afterwards so later tests keep working."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        try:
            cur.execute("DROP FUNCTION IF EXISTS public.auth_user_credential(text)")
            cur.execute((MIGRATIONS / CORRECTIVE).read_text())
            cur.execute(
                "SELECT 1 FROM pg_proc WHERE proname = 'auth_user_credential'"
                " AND pronamespace = 'public'::regnamespace"
            )
            assert cur.fetchone() is None
            # Idempotent on the absent shape too.
            cur.execute((MIGRATIONS / CORRECTIVE).read_text())
        finally:
            cur.execute(_CREATE_FUNCTION)
            cur.execute(
                "GRANT EXECUTE ON FUNCTION public.auth_user_credential(text) TO ap_invoice_app"
            )
