"""Gate B (preflight) — adversarial tests for the SECURITY DEFINER
``public.membership_for_user`` lookup (migration
20261123120000_decider_membership_lookup.sql, P6-01 fix).

The function runs as its owner (postgres) and bypasses RLS by design,
so these tests pin, from the restricted application role
(``ap_invoice_app``), exactly what it can and cannot do:

* returns exactly one (user, tenant) pair's role + approval limit —
  nothing else, no enumeration surface (no wildcard, no listing);
* missing users / memberships / foreign pairs return no rows, so the
  caller fails closed (403) instead of guessing;
* repeated invocation is side-effect free;
* EXECUTE is granted only to the owner + ``ap_invoice_app`` — no
  PUBLIC / anon / authenticated grant, and a role without the grant
  cannot call it at all (``service_role`` keeps EXECUTE on hosted by
  design: it bypasses RLS anyway, so the function gives it nothing
  new — see the corrective-migration test);
* plain SELECTs on ``memberships`` still enforce RLS for the same
  caller — the function is the ONLY bypass, and it is narrow;
* malformed / injection-shaped arguments never reach SQL as text —
  the uuid-typed parameters reject them first.

Every test connects as the app role wherever the property is about
the app role's power; the superuser DSN is used only to read the
function's own catalog entry (proacl / volatility / config) and to
create + drop the throwaway no-grant role.
"""

from decimal import Decimal
from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice.db import set_rls_context
from ap_invoice.services import repo

from .conftest import (
    ADMIN,
    APP_TEST_DSN,
    APPROVER,
    CLERK,
    DEMO_TENANT,
    MIGRATIONS,
    OTHER_TENANT,
    OTHER_USER,
    TEST_DSN,
    VIEWER,
)
from .test_reliability import _approved_invoice, _post


def _app_conn(user_id: UUID):
    """App-role connection with the RLS context of ``user_id``."""
    conn = psycopg.connect(APP_TEST_DSN, row_factory=dict_row)
    set_rls_context(conn, user_id)
    return conn


def _call_as_app(caller: UUID, user_id, tenant_id):
    """One call of the SECURITY DEFINER function as the app role."""
    with _app_conn(caller) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT role, approval_limit FROM public.membership_for_user(%s, %s)",
            (user_id, tenant_id),
        )
        return cur.fetchall()


def _memberships_snapshot():
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT user_id, tenant_id, role, approval_limit FROM public.memberships"
            " ORDER BY user_id, tenant_id"
        )
        rows = cur.fetchall()
        cur.execute("SELECT count(*) FROM public.audit_events")
        audit_n = int(cur.fetchone()[0])
    return rows, audit_n


# ---------------------------------------------------------------------------
# 1. Correct pair, cross-user: the P6-01 behaviour, from a non-decider
# ---------------------------------------------------------------------------


def test_cross_user_lookup_returns_exact_role_and_limit():
    """A viewer-context caller can read the APPROVER's pair — and only it.

    This is the lookup the posting re-check needs: the caller is the
    poster (viewer here, standing in for any non-decider poster), the
    pair is the decider's. The result is exactly one row with exactly
    the two columns the function declares — no user_id, tenant_id,
    timestamps or other membership columns leak through it.
    """
    rows = _call_as_app(VIEWER, APPROVER, DEMO_TENANT)
    assert len(rows) == 1
    assert set(rows[0].keys()) == {"role", "approval_limit"}
    assert rows[0]["role"] == "approver"
    assert rows[0]["approval_limit"] == Decimal("500000.00")


def test_wrapper_returns_decider_membership_for_non_decider_poster():
    """repo.get_membership_for_user mirrors the function, pair for pair."""
    with _app_conn(ADMIN) as conn:
        got = repo.get_membership_for_user(conn, APPROVER, DEMO_TENANT)
    assert got is not None
    assert got["role"] == "approver"
    assert got["approval_limit"] == Decimal("500000.00")


def test_wrapper_returns_none_for_missing_membership():
    """No row for a user with no membership in that tenant."""
    with _app_conn(ADMIN) as conn:
        assert repo.get_membership_for_user(conn, APPROVER, OTHER_TENANT) is None
        assert repo.get_membership_for_user(conn, OTHER_USER, DEMO_TENANT) is None
        assert repo.get_membership_for_user(conn, uuid4(), DEMO_TENANT) is None
        assert repo.get_membership_for_user(conn, APPROVER, uuid4()) is None


# ---------------------------------------------------------------------------
# 2. No enumeration: the function answers only exact pairs it is asked
# ---------------------------------------------------------------------------


def test_foreign_tenant_pair_returns_only_that_pair():
    """OTHER_USER's other-tenant membership is readable; the demo pair is not.

    The function is an oracle for exact (user, tenant) pairs the caller
    already knows — it cannot list, wildcard or dump memberships: there
    is no argument shape that returns more than one row, and a pair
    that does not exist returns zero rows rather than a neighbour.
    """
    assert _call_as_app(VIEWER, OTHER_USER, OTHER_TENANT) == [
        {"role": "admin", "approval_limit": None}
    ]
    assert _call_as_app(VIEWER, OTHER_USER, DEMO_TENANT) == []
    assert _call_as_app(VIEWER, APPROVER, OTHER_TENANT) == []


def test_null_and_nonexistent_inputs_return_no_rows():
    """NULL / unknown ids fail closed with zero rows, never an error row."""
    assert _call_as_app(VIEWER, None, DEMO_TENANT) == []
    assert _call_as_app(VIEWER, APPROVER, None) == []
    assert _call_as_app(VIEWER, None, None) == []
    assert _call_as_app(VIEWER, uuid4(), uuid4()) == []


def test_malformed_and_injection_shaped_arguments_rejected():
    """Non-UUID input never reaches SQL as text: the typed parameter rejects it.

    Both a bare garbage string and a classic injection payload fail at
    parameter binding (invalid input syntax for type uuid) — the query
    is parameterised end to end, so there is no string-concatenation
    surface for an attacker-controlled id to escape through.
    """
    with pytest.raises(psycopg.Error, match="invalid input syntax for type uuid"):
        _call_as_app(VIEWER, "not-a-uuid", DEMO_TENANT)
    with pytest.raises(psycopg.Error, match="invalid input syntax for type uuid"):
        _call_as_app(VIEWER, APPROVER, "' OR '1'='1")


# ---------------------------------------------------------------------------
# 3. Side-effect free + stable under repetition
# ---------------------------------------------------------------------------


def test_repeated_invocation_is_stable_and_side_effect_free():
    """Five identical calls: same answer, no membership or audit change."""
    before_rows, before_audit = _memberships_snapshot()
    results = [_call_as_app(CLERK, APPROVER, DEMO_TENANT) for _ in range(5)]
    assert all(r == results[0] for r in results)
    assert len(results[0]) == 1
    after_rows, after_audit = _memberships_snapshot()
    assert after_rows == before_rows
    assert after_audit == before_audit


# ---------------------------------------------------------------------------
# 4. Privilege boundary: who can EXECUTE, who cannot
# ---------------------------------------------------------------------------


def test_function_catalog_entry_is_narrow():
    """Owner postgres, SECURITY DEFINER, STABLE, search_path pinned to public.

    proconfig must pin search_path (no attacker-controlled schema can
    shadow an unqualified name); provolatile 's' (STABLE — read-only,
    no writes); prosecdef true (runs as owner, which is what bypasses
    RLS for exactly this lookup).
    """
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT r.rolname AS owner, p.prosecdef, p.provolatile, p.proconfig"
            " FROM pg_proc p JOIN pg_roles r ON r.oid = p.proowner"
            " WHERE p.proname = 'membership_for_user'"
            " AND p.pronamespace = 'public'::regnamespace"
        )
        row = cur.fetchone()
    assert row is not None, "membership_for_user must exist in the test DB"
    owner, secdef, volatile, config = row
    assert owner == "postgres"
    assert secdef is True
    assert volatile == "s"
    assert config is not None and "search_path=public" in config


def test_execute_granted_only_to_owner_and_app_role():
    """proacl: EXECUTE for postgres + ap_invoice_app only — no PUBLIC grant.

    PUBLIC membership covers every role (including Supabase's anon /
    authenticated / service_role on hosted), so any PUBLIC entry here
    would expose the lookup to unauthenticated PostgREST RPC. The ACL
    must contain exactly the two expected grantees.
    """
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT p.proacl FROM pg_proc p"
            " WHERE p.proname = 'membership_for_user'"
            " AND p.pronamespace = 'public'::regnamespace"
        )
        (acl,) = cur.fetchone()
    assert acl is not None
    grantees = {str(entry).split("=", 1)[0] for entry in acl}
    assert grantees == {"postgres", "ap_invoice_app"}, acl
    assert not any(str(entry).startswith("PUBLIC=") for entry in acl)


def test_role_without_execute_cannot_call_function():
    """A live negative: a throwaway role with no grant gets permission denied.

    Creates a NOLOGIN role, SET ROLEs to it as superuser, and calls the
    function — Postgres must refuse with insufficient_privilege. The
    role is dropped again in a finally, so no cluster-level residue
    survives the test.
    """
    role = "gateb_noexec"
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(f'DROP ROLE IF EXISTS "{role}"')
        cur.execute(f'CREATE ROLE "{role}" NOLOGIN')
        # The test DB's public schema carries no PUBLIC USAGE grant
        # (conftest drops + recreates it; only postgres +
        # ap_invoice_app hold USAGE), so without this the role is
        # refused at the *schema* level before the function ACL is
        # ever consulted — that would pass the test while saying
        # nothing about the function's own grant. Grant USAGE so the
        # denial genuinely happens at the function.
        cur.execute(f'GRANT USAGE ON SCHEMA public TO "{role}"')
        try:
            cur.execute(f'SET ROLE "{role}"')
            with pytest.raises(
                psycopg.Error, match="permission denied for function membership_for_user"
            ):
                cur.execute(
                    "SELECT role, approval_limit FROM public.membership_for_user(%s, %s)",
                    (APPROVER, DEMO_TENANT),
                )
        finally:
            cur.execute("RESET ROLE")
            cur.execute(f'REVOKE ALL ON SCHEMA public FROM "{role}"')
            cur.execute(f'DROP ROLE "{role}"')


def test_supabase_default_grants_are_revoked_by_corrective_migration():
    """Simulated hosted state: platform grants appear, then are revoked.

    Hosted Supabase grants EXECUTE on a new public function to anon /
    authenticated / service_role (platform default privileges), and
    20261123120000's `REVOKE ... FROM PUBLIC` does not remove those
    per-role grants — the sibling auth_user_by_id carries exactly them
    on the hosted pilot today. This test reproduces that state in the
    test DB (transient NOLOGIN roles + explicit grants, dropped in a
    finally), applies the corrective migration
    20261123120001_membership_lookup_revoke_anon.sql, and asserts the
    ACL is back to owner + ap_invoice_app — plus service_role, which
    is deliberately retained: it bypasses RLS by design and can
    already SELECT memberships directly, so the function gives it
    nothing new.
    """
    roles = ("anon", "authenticated", "service_role")
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        try:
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')
                cur.execute(f'CREATE ROLE "{role}" NOLOGIN')
            cur.execute(
                "GRANT EXECUTE ON FUNCTION public.membership_for_user(uuid, uuid)"
                " TO anon, authenticated, service_role"
            )
            cur.execute(
                "SELECT proacl FROM pg_proc WHERE proname = 'membership_for_user'"
                " AND pronamespace = 'public'::regnamespace"
            )
            (acl_before,) = cur.fetchone()
            assert "anon=X/postgres" in str(acl_before), acl_before
            assert "authenticated=X/postgres" in str(acl_before), acl_before
            cur.execute(
                (MIGRATIONS / "20261123120001_membership_lookup_revoke_anon.sql").read_text()
            )
            cur.execute(
                "SELECT proacl FROM pg_proc WHERE proname = 'membership_for_user'"
                " AND pronamespace = 'public'::regnamespace"
            )
            (acl_after,) = cur.fetchone()
            grantees = {str(e).split("=", 1)[0] for e in acl_after}
            assert grantees == {"postgres", "ap_invoice_app", "service_role"}, acl_after
        finally:
            cur.execute(
                "REVOKE ALL ON FUNCTION public.membership_for_user(uuid, uuid)"
                " FROM anon, authenticated, service_role"
            )
            for role in roles:
                cur.execute(f'DROP ROLE IF EXISTS "{role}"')


def test_app_role_is_not_superuser_and_cannot_bypass_rls():
    """The only grantee is a plain role: no SUPERUSER, no BYPASSRLS."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'ap_invoice_app'")
        rolsuper, bypassrls = cur.fetchone()
    assert rolsuper is False
    assert bypassrls is False


# ---------------------------------------------------------------------------
# 5. RLS still applies to plain SELECTs — the function is the only bypass
# ---------------------------------------------------------------------------


def test_plain_select_still_enforces_rls_for_same_caller():
    """The same app-role caller sees only its OWN rows via plain SELECT.

    If RLS were weakened by the migration, a viewer-context plain
    SELECT would return the approver's row. It must return zero rows
    for another user and exactly one (its own) for itself — proving the
    SECURITY DEFINER function is the sole, narrow bypass.
    """
    with _app_conn(VIEWER) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT user_id FROM public.memberships WHERE user_id = %s",
            (APPROVER,),
        )
        assert cur.fetchall() == []
        cur.execute(
            "SELECT user_id, role FROM public.memberships WHERE user_id = %s",
            (VIEWER,),
        )
        own = cur.fetchall()
    assert len(own) == 1 and own[0]["role"] == "viewer"


# ---------------------------------------------------------------------------
# 6. End-to-end binding: the posting check uses the DECIDER's live limit
# ---------------------------------------------------------------------------


def test_post_uses_deciders_current_limit_not_posters(client, tokens, monkeypatch):
    """Lowering the decider's limit after approval blocks an admin post.

    The invoice is approved by the approver (limit 500000); the admin
    then posts. If the approver's limit is cut to 1.00 first, the post
    must 403 APPROVAL_LIMIT_EXCEEDED — proving the re-check binds the
    *decider's current* limit (via the function), not the poster's
    (admins have no limit) and not the stale approval-time value.
    """
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.memberships SET approval_limit = 1.00"
            " WHERE user_id = %s AND tenant_id = %s",
            (APPROVER, DEMO_TENANT),
        )
    resp = _post(client, tokens, invoice_id, poster="admin@demo.test", key="gateb-limit-1")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"
