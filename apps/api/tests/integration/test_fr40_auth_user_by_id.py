"""FR-40 — adversarial tests for the SECURITY DEFINER
``public.auth_user_by_id`` lookup (migration 20261115130000).

Hosted finding (G-B2, verified fresh 2026-11-23 via the Supabase
Management API, read-only metadata): the function's proacl is
``{postgres, anon, authenticated, service_role, ap_invoice_app}`` —
the 20261115130000 ``REVOKE ALL ... FROM PUBLIC`` removed only the
PUBLIC grant, while Supabase's platform default privileges grant
EXECUTE per-role to anon / authenticated / service_role (same
mechanism as Gate B's G-B1 for ``membership_for_user``). The function
is SECURITY DEFINER as owner postgres in the ``public`` schema (the
schema PostgREST exposes by default), and it returns ``(id, email)``
for an exact UUID — a known-ID → email oracle reachable by any
unauthenticated caller holding the published anon key, and by any
signed-in user for any UUID they know. The end-to-end anonymous RPC
call was NOT executed in this workstream (no authorization for a
live-function invocation through unauthenticated endpoints), so
exploitability is NOT claimed as demonstrated — the grant itself is
the verified HIGH-confidence finding.

These tests pin, from the restricted application role
(``ap_invoice_app``), exactly what the function can and cannot do
after the corrective migration
20261123120002_auth_user_by_id_revoke_anon.sql:

* the only legitimate caller is the app role, on the stub-provider
  path only (``api/deps.py::_load_user`` calls it when the verified
  token carries no email; with ``auth_provider=supabase`` — the
  hosted Render setting — the email comes from the token and the
  function is never called);
* EXECUTE is granted only to the owner + ``ap_invoice_app`` (+
  ``service_role`` where that role exists, retained by design: it
  bypasses RLS anyway, its key is never shipped to a browser, and the
  function gives it nothing it cannot already read — same reasoning
  as Gate B's 20261123120001 migration);
* a role without the grant cannot call it at all (live negative);
* the simulated hosted grant state (transient anon / authenticated /
  service_role roles + explicit grants) is revoked by the corrective
  migration — RED proacl → GREEN proacl, Gate B log-08 pattern;
* the lookup still works for the app role, stub login still works,
  and authenticated requests still resolve memberships;
* the function answers only exact UUIDs it is asked about (no
  listing, no wildcard, at most one row); unknown / NULL /
  malformed ids fail closed;
* re-applying the migration does not weaken privileges (idempotent).

Every test connects as the app role wherever the property is about
the app role's power; the superuser DSN is used only to read the
function's own catalog entry (proacl / volatility / config) and to
create + drop the throwaway roles.
"""

from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice.db import set_rls_context

from .conftest import (
    ADMIN,
    APP_TEST_DSN,
    APPROVER,
    CLERK,
    MIGRATIONS,
    TEST_DSN,
    VIEWER,
    auth_headers,
)

FR40_MIGRATION = "20261123120002_auth_user_by_id_revoke_anon.sql"


def _app_conn(user_id: UUID):
    """App-role connection with the RLS context of ``user_id``."""
    conn = psycopg.connect(APP_TEST_DSN, row_factory=dict_row)
    set_rls_context(conn, user_id)
    return conn


def _call_as_app(caller: UUID, user_id):
    """One call of the SECURITY DEFINER function as the app role."""
    with _app_conn(caller) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, email FROM public.auth_user_by_id(%s)",
            (user_id,),
        )
        return cur.fetchall()


def _proacl_grantees():
    """Current EXECUTE grantees of public.auth_user_by_id, as a set."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT p.proacl FROM pg_proc p"
            " WHERE p.proname = 'auth_user_by_id'"
            " AND p.pronamespace = 'public'::regnamespace"
        )
        (acl,) = cur.fetchone()
    assert acl is not None
    return {str(entry).split("=", 1)[0] for entry in acl}, acl


# ---------------------------------------------------------------------------
# 1. Catalog entry: owner, SECURITY DEFINER, STABLE, pinned search_path
# ---------------------------------------------------------------------------


def test_function_catalog_entry_is_narrow():
    """Owner postgres, SECURITY DEFINER, STABLE, search_path pinned.

    proconfig must pin search_path to ``auth, public`` (no
    attacker-controlled schema can shadow an unqualified name);
    provolatile 's' (STABLE — read-only, no writes); prosecdef true
    (runs as owner, which is what bypasses RLS for exactly this
    lookup). The body is fully qualified (``auth.users``) as well.
    """
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT r.rolname AS owner, p.prosecdef, p.provolatile, p.proconfig,"
            " pg_get_function_result(p.oid) AS returns"
            " FROM pg_proc p JOIN pg_roles r ON r.oid = p.proowner"
            " WHERE p.proname = 'auth_user_by_id'"
            " AND p.pronamespace = 'public'::regnamespace"
        )
        row = cur.fetchone()
    assert row is not None, "auth_user_by_id must exist in the test DB"
    owner, secdef, volatile, config, returns = row
    assert owner == "postgres"
    assert secdef is True
    assert volatile == "s"
    assert config is not None and "search_path=auth, public" in config
    assert returns == "TABLE(id uuid, email text)"


# ---------------------------------------------------------------------------
# 2. Privilege boundary: who can EXECUTE, who cannot
# ---------------------------------------------------------------------------


def test_execute_granted_only_to_owner_and_app_role():
    """proacl: EXECUTE for postgres + ap_invoice_app only — no PUBLIC.

    PUBLIC membership covers every role (including Supabase's anon /
    authenticated / service_role on hosted), so any PUBLIC entry here
    would expose the lookup to unauthenticated PostgREST RPC. The
    plain test DB has no anon / authenticated / service_role roles,
    so the local set is exactly the two expected grantees; the
    simulated-hosted test below covers the platform roles.
    """
    grantees, acl = _proacl_grantees()
    assert grantees == {"postgres", "ap_invoice_app"}, acl
    assert not any(str(entry).startswith("PUBLIC=") for entry in acl)
    assert "anon" not in grantees
    assert "authenticated" not in grantees


def test_role_without_execute_cannot_call_function():
    """A live negative: a throwaway role with no grant gets denied.

    Creates a NOLOGIN role, SET ROLEs to it as superuser, and calls
    the function — Postgres must refuse with insufficient_privilege.
    The role is dropped again in a finally, so no cluster-level
    residue survives the test. USAGE on public is granted first so
    the denial genuinely happens at the function, not the schema.
    """
    role = "fr40_noexec"
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(f'DROP ROLE IF EXISTS "{role}"')
        cur.execute(f'CREATE ROLE "{role}" NOLOGIN')
        cur.execute(f'GRANT USAGE ON SCHEMA public TO "{role}"')
        try:
            cur.execute(f'SET ROLE "{role}"')
            with pytest.raises(
                psycopg.Error, match="permission denied for function auth_user_by_id"
            ):
                cur.execute(
                    "SELECT id, email FROM public.auth_user_by_id(%s)",
                    (ADMIN,),
                )
        finally:
            cur.execute("RESET ROLE")
            cur.execute(f'REVOKE ALL ON SCHEMA public FROM "{role}"')
            cur.execute(f'DROP ROLE "{role}"')


def test_supabase_default_grants_are_revoked_by_corrective_migration():
    """Simulated hosted state: platform grants appear, then are revoked.

    Hosted Supabase grants EXECUTE on a new public function to anon /
    authenticated / service_role (platform default privileges — see
    pg_default_acl for schema public), and 20261115130000's
    ``REVOKE ... FROM PUBLIC`` does not remove those per-role grants:
    the hosted proacl is {postgres, anon, authenticated, service_role,
    ap_invoice_app} (verified fresh 2026-11-23, Management API
    read-only metadata). This test reproduces that state in the test
    DB (transient NOLOGIN roles + explicit grants, dropped in a
    finally), applies the corrective migration
    20261123120002_auth_user_by_id_revoke_anon.sql, and asserts the
    ACL is back to owner + ap_invoice_app — plus service_role, which
    is deliberately retained: it bypasses RLS by design, its key is
    never shipped to a browser, and the function gives it nothing it
    cannot already read (same reasoning as Gate B's 20261123120001).
    It then proves the revoked roles are refused live.
    """
    roles = ("anon", "authenticated", "service_role")
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        try:
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')
                cur.execute(f'CREATE ROLE "{role}" NOLOGIN')
                cur.execute(f'GRANT USAGE ON SCHEMA public TO "{role}"')
            cur.execute(
                "GRANT EXECUTE ON FUNCTION public.auth_user_by_id(uuid)"
                " TO anon, authenticated, service_role"
            )
            cur.execute(
                "SELECT proacl FROM pg_proc WHERE proname = 'auth_user_by_id'"
                " AND pronamespace = 'public'::regnamespace"
            )
            (acl_before,) = cur.fetchone()
            # RED: the hosted exposure, reproduced locally.
            assert "anon=X/postgres" in str(acl_before), acl_before
            assert "authenticated=X/postgres" in str(acl_before), acl_before
            # Live RED proof: the simulated anon role CAN call it.
            cur.execute('SET ROLE "anon"')
            cur.execute(
                "SELECT id, email FROM public.auth_user_by_id(%s)",
                (ADMIN,),
            )
            assert cur.fetchone() is not None
            cur.execute("RESET ROLE")
            # GREEN: apply the corrective migration.
            cur.execute((MIGRATIONS / FR40_MIGRATION).read_text())
            cur.execute(
                "SELECT proacl FROM pg_proc WHERE proname = 'auth_user_by_id'"
                " AND pronamespace = 'public'::regnamespace"
            )
            (acl_after,) = cur.fetchone()
            grantees = {str(e).split("=", 1)[0] for e in acl_after}
            assert grantees == {"postgres", "ap_invoice_app", "service_role"}, acl_after
            # Live GREEN proof: anon and authenticated are refused now.
            for role in ("anon", "authenticated"):
                cur.execute(f'SET ROLE "{role}"')
                try:
                    with pytest.raises(
                        psycopg.Error,
                        match="permission denied for function auth_user_by_id",
                    ):
                        cur.execute(
                            "SELECT id, email FROM public.auth_user_by_id(%s)",
                            (ADMIN,),
                        )
                finally:
                    cur.execute("RESET ROLE")
        finally:
            cur.execute("RESET ROLE")
            cur.execute(
                "REVOKE ALL ON FUNCTION public.auth_user_by_id(uuid)"
                " FROM anon, authenticated, service_role"
            )
            for role in roles:
                cur.execute(f'REVOKE ALL ON SCHEMA public FROM "{role}"')
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')


def test_migration_is_idempotent_and_never_weakens_privileges():
    """Re-applying the migration leaves the ACL exactly as narrow.

    The revoke is a no-op when the grant is already gone; applying
    the file twice must not re-add anything and must not fail.
    """
    before, _ = _proacl_grantees()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute((MIGRATIONS / FR40_MIGRATION).read_text())
        cur.execute((MIGRATIONS / FR40_MIGRATION).read_text())
    after, _ = _proacl_grantees()
    assert after == before == {"postgres", "ap_invoice_app"}


# ---------------------------------------------------------------------------
# 3. The lookup still works for its one legitimate caller (the app role)
# ---------------------------------------------------------------------------


def test_app_role_lookup_still_works_after_correction():
    """The app role resolves a known user; unknown ids return no rows.

    This is the stub-provider path in api/deps.py::_load_user — the
    only production caller. The migration must not break it.
    """
    rows = _call_as_app(ADMIN, ADMIN)
    assert len(rows) == 1
    assert set(rows[0].keys()) == {"id", "email"}
    assert str(rows[0]["id"]) == str(ADMIN)
    assert rows[0]["email"] == "admin@demo.test"
    # A different caller resolves a different user (cross-user, by id).
    assert _call_as_app(VIEWER, APPROVER)[0]["email"] == "approver@demo.test"
    # Unknown / NULL ids fail closed with zero rows, never an error row.
    assert _call_as_app(VIEWER, uuid4()) == []
    assert _call_as_app(VIEWER, None) == []


def test_function_returns_at_most_one_row_and_cannot_list_users():
    """Exact-UUID oracle only: no argument shape returns more than one row.

    The WHERE clause is ``u.id = p_id`` on a primary key, so the
    function can never dump or list the user table — it answers only
    the single id it is asked about, or nothing.
    """
    for user_id in (ADMIN, APPROVER, CLERK, uuid4()):
        rows = _call_as_app(VIEWER, user_id)
        assert len(rows) <= 1


def test_malformed_and_injection_shaped_arguments_rejected():
    """Non-UUID input never reaches SQL as text: the typed parameter rejects it."""
    with pytest.raises(psycopg.Error, match="invalid input syntax for type uuid"):
        _call_as_app(VIEWER, "not-a-uuid")
    with pytest.raises(psycopg.Error, match="invalid input syntax for type uuid"):
        _call_as_app(VIEWER, "' OR '1'='1")


# ---------------------------------------------------------------------------
# 4. End-to-end binding: stub login + authenticated request still work
# ---------------------------------------------------------------------------


def test_stub_login_and_authenticated_request_still_work(client, tokens):
    """Login issues a token; /auth/me resolves the user + memberships.

    Every authenticated request runs _load_user, which calls
    auth_user_by_id on the stub path — so a green /auth/me after the
    migration proves login, user resolution and membership lookup all
    still work. The tokens fixture itself logs all five demo users in
    first (each login exercises the stub credential lookup).
    """
    assert tokens["admin@demo.test"]
    resp = client.get("/api/v1/auth/me", headers=auth_headers(tokens["admin@demo.test"]))
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert str(body["id"]) == str(ADMIN)
    assert body["email"] == "admin@demo.test"
    assert body["memberships"], "admin must still resolve memberships"
    # No token at all still 401s — auth is not weakened by the fix.
    assert client.get("/api/v1/auth/me").status_code == 401


def test_unknown_user_token_still_401s(client):
    """A well-formed token for a user that does not exist fails closed.

    _load_user raises 401 when auth_user_by_id returns no row — the
    correction must preserve that fail-closed behaviour.
    """
    from ap_invoice.auth import create_token

    token = create_token(uuid4(), "ghost@demo.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401, resp.text
