"""Phase 4a integration tests: session revocation (FR-16 (a)), MFA
gate (FR-18), and admin least privilege (FR-38).

Covers the API half of the session work:

* ``POST /auth/logout`` revokes the presented token: the same token
  401s as TOKEN_REVOKED on every later call, logout is idempotent,
  and a ``user_logged_out`` audit event is written per tenant.
* Tokens minted without a ``jti`` claim keep working (they predate
  revocation; the 1 h expiry still bounds them).
* The revocation migration ships the table with FORCE RLS, app-role
  grants SELECT/INSERT/DELETE only, and a delete policy that permits
  expired rows only — a live revocation cannot be deleted through
  the app role.
* Under the Supabase provider, an approver/admin token at AAL1 (or
  with no ``aal`` claim) 403s as MFA_REQUIRED, an AAL2 token passes,
  and a clerk token at AAL1 passes (MFA optional for clerks).
* FR-38: the approval limit binds admin deciders exactly as it
  binds approvers — a NULL-limit admin cannot approve, a total above
  the admin's limit is refused, and segregation of duties binds
  admin (an admin cannot decide an exception on their own upload).
  ``PUT /memberships/{user_id}`` lets an admin set another member's
  limit, never their own, never above their own, and audits the
  change.
"""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import jwt
import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice import supabase_auth
from ap_invoice.auth import hash_password
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context

from .conftest import (
    ADMIN,
    APP_TEST_DSN,
    APPROVER,
    CLERK,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    make_master_data,
)
from .test_auth_supabase import HS_SECRET, SUPABASE_URL, _supabase_token


@pytest.fixture()
def supabase_provider(monkeypatch):
    """Switch the app under test to the Supabase provider (HS256).

    Same fixture as test_auth_supabase.py, defined here so this
    module does not import a fixture (ruff F811)."""
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    monkeypatch.setattr(settings, "supabase_url", SUPABASE_URL)
    monkeypatch.setattr(settings, "supabase_jwt_secret", HS_SECRET)
    supabase_auth.clear_jwks_cache()
    yield
    supabase_auth.clear_jwks_cache()


def _login(client, email):
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": "demo1234"})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def _make_user(client, email, role, limit):
    """Insert a user + membership, log in once. Callers must not also
    use the ``tokens`` fixture in the same test (login rate limit)."""
    user_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
            (user_id, email, hash_password("demo1234")),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)"
            " VALUES (%s, %s, %s, %s)",
            (user_id, DEMO_TENANT, role, limit),
        )
    return user_id, _login(client, email)


def _insert_open_exception(vendor_id, *, uploaded_by, total="100000.00", currency="PKR"):
    inv_id = uuid4()
    exc_id = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.invoices"
                " (id, tenant_id, vendor_id, invoice_number, currency,"
                "  total, status, file_sha256, uploaded_by)"
                " VALUES (%s, %s, %s, %s, %s, %s, 'exception', %s, %s)",
                (
                    inv_id,
                    DEMO_TENANT,
                    vendor_id,
                    f"INV-P4A-{exc_id.hex[:8]}",
                    currency,
                    total,
                    "0" * 64,
                    uploaded_by,
                ),
            )
            cur.execute(
                "INSERT INTO public.exceptions"
                " (id, tenant_id, invoice_id, reason_code, status)"
                " VALUES (%s, %s, %s, 'PRICE_ABOVE_CONTRACT', 'open')",
                (exc_id, DEMO_TENANT, inv_id),
            )
    return exc_id


def _decide(client, token, exc_id, key, decision="approve"):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": decision, "reason": "Phase 4a test."},
        headers={**auth_headers(token), "Idempotency-Key": key},
    )


# ---------------------------------------------------------------------------
# FR-16 (a): revocation
# ---------------------------------------------------------------------------


def test_logout_revokes_token_immediately(client, tokens):
    """Sign out kills the issued access token: the next call 401s as
    TOKEN_REVOKED, not UNAUTHENTICATED (the token is well-formed
    and unexpired — it was revoked)."""
    token = tokens["clerk@demo.test"]
    assert client.get("/api/v1/auth/me", headers=auth_headers(token)).status_code == 200
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    assert resp.json()["revoked"] is True
    after = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert after.status_code == 401, after.text
    assert after.json()["error"]["code"] == "TOKEN_REVOKED"


def test_logout_is_idempotent_and_writes_audit(client, tokens):
    """Logging out twice revokes once; one user_logged_out audit
    event per tenant is written (the demo user has one tenant)."""
    token = tokens["approver@demo.test"]
    first = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert first.json()["revoked"] is True
    second = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert second.status_code == 200
    assert second.json()["revoked"] is True
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE event_type = 'user_logged_out' AND actor_id = %s",
            (APPROVER,),
        )
        assert int((cur.fetchone() or {"n": 0})["n"]) == 1


def test_logout_without_token_is_a_noop(client):
    """No bearer token: nothing to revoke, still a 200 (the caller
    clears its local session either way)."""
    resp = client.post("/api/v1/auth/logout")
    assert resp.status_code == 200
    assert resp.json()["revoked"] is False


def test_logout_with_garbage_token_is_a_noop(client):
    """An undecodable token cannot be revoked and must not 500."""
    resp = client.post("/api/v1/auth/logout", headers=auth_headers("not-a-token"))
    assert resp.status_code == 200
    assert resp.json()["revoked"] is False


def test_revoked_token_stays_revoked_after_membership_removal(client, tokens):
    """Revocation is checked before memberships are loaded: a token
    revoked and then orphaned (membership removed) still 401s as
    TOKEN_REVOKED rather than 403."""
    token = tokens["viewer@demo.test"]
    client.post("/api/v1/auth/logout", headers=auth_headers(token))
    viewer_id = UUID("33333333-3333-4333-8333-333333333334")
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "DELETE FROM public.memberships WHERE user_id = %s AND tenant_id = %s",
            (viewer_id, DEMO_TENANT),
        )
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "TOKEN_REVOKED"


def test_token_without_jti_still_works(client):
    """A token minted without a jti claim (pre-revocation mint, or a
    provider that omits it) cannot be looked up and is not treated
    as revoked — the 1 h expiry still bounds it."""
    payload = {
        "sub": str(CLERK),
        "email": "clerk@demo.test",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(hours=1),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text


def test_revocation_table_grants_and_delete_policy(client, tokens):
    """Migration shape, asserted against the live test schema: the
    table exists with FORCE RLS; the app role can SELECT/INSERT but
    not UPDATE; and the delete policy permits expired rows only —
    deleting a live revocation through the app role affects 0 rows,
    deleting an expired one works."""
    live_jti = f"live-{uuid4().hex}"
    expired_jti = f"expired-{uuid4().hex}"
    with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.revoked_tokens (jti, user_id, expires_at) VALUES (%s, %s, %s)",
            (live_jti, CLERK, datetime.now(UTC) + timedelta(hours=1)),
        )
        cur.execute(
            "INSERT INTO public.revoked_tokens (jti, user_id, expires_at) VALUES (%s, %s, %s)",
            (expired_jti, CLERK, datetime.now(UTC) - timedelta(hours=1)),
        )
        cur.execute("DELETE FROM public.revoked_tokens WHERE jti = %s", (live_jti,))
        assert cur.rowcount == 0, "live revocation must not be deletable"
        cur.execute("DELETE FROM public.revoked_tokens WHERE jti = %s", (expired_jti,))
        assert cur.rowcount == 1, "expired revocation must be prunable"
        cur.execute("SELECT relforcerowsecurity FROM pg_class WHERE relname = 'revoked_tokens'")
        assert (cur.fetchone() or [False])[0] is True
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            cur.execute(
                "UPDATE public.revoked_tokens SET expires_at = now() WHERE jti = %s",
                (live_jti,),
            )
        # The live row is still there (the UPDATE above failed, and
        # the delete was blocked by policy, not by an error).
        cur.execute("SELECT 1 FROM public.revoked_tokens WHERE jti = %s", (live_jti,))
        assert cur.fetchone() is not None


# ---------------------------------------------------------------------------
# FR-18: MFA gate (Supabase provider)
# ---------------------------------------------------------------------------


def test_mfa_required_for_approver_at_aal1(client, supabase_provider):
    """An approver presenting an AAL1 Supabase token 403s as
    MFA_REQUIRED on every authenticated endpoint."""
    token = _supabase_token(APPROVER, "approver@demo.test", aal="aal1")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "MFA_REQUIRED"


def test_mfa_passes_for_approver_at_aal2(client, supabase_provider):
    token = _supabase_token(APPROVER, "approver@demo.test", aal="aal2")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text


def test_mfa_not_required_for_clerk_at_aal1(client, supabase_provider):
    """MFA is optional for clerks: an AAL1 clerk token is a normal
    authenticated session."""
    token = _supabase_token(CLERK, "clerk@demo.test", aal="aal1")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text


def test_mfa_missing_aal_claim_fails_closed(client, supabase_provider):
    """No aal claim at all is not aal2: fail closed for approvers."""
    token = _supabase_token(APPROVER, "approver@demo.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "MFA_REQUIRED"


def test_mfa_admin_at_aal1_blocked(client, supabase_provider):
    """Admins carry the MFA requirement too."""
    token = _supabase_token(ADMIN, "admin@demo.test", aal="aal1")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "MFA_REQUIRED"


def test_supabase_logout_revokes_by_jti(client, supabase_provider):
    """A Supabase token's jti revokes through the same endpoint, and
    the revoked token then 401s as TOKEN_REVOKED (checked before
    the MFA gate — a revoked AAL1 token is a 401, not a 403)."""
    jti = str(uuid4())
    token = _supabase_token(CLERK, "clerk@demo.test", aal="aal1", jti=jti)
    assert client.get("/api/v1/auth/me", headers=auth_headers(token)).status_code == 200
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.json()["revoked"] is True
    after = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert after.status_code == 401
    assert after.json()["error"]["code"] == "TOKEN_REVOKED"


# ---------------------------------------------------------------------------
# FR-38: admin least privilege
# ---------------------------------------------------------------------------


def test_admin_without_limit_cannot_approve(client):
    """FR-38: an admin with no configured limit fails closed on
    APPROVE, exactly like an approver with no limit."""
    _, admin_token = _make_user(client, "admin-nolimit@demo.test", "admin", None)
    ids = make_master_data(price="1000")
    exc_id = _insert_open_exception(ids["vendor_id"], uploaded_by=CLERK)
    resp = _decide(client, admin_token, exc_id, "p4a-admin-nolimit")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"


def test_admin_above_limit_cannot_approve(client):
    """FR-38: an admin's limit is a real ceiling, not an escalation
    path — a total above it is refused with APPROVAL_LIMIT_EXCEEDED."""
    _, admin_token = _make_user(client, "admin-small@demo.test", "admin", Decimal("50000.00"))
    ids = make_master_data(price="1000")
    exc_id = _insert_open_exception(ids["vendor_id"], uploaded_by=CLERK)
    resp = _decide(client, admin_token, exc_id, "p4a-admin-above")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"


def test_admin_within_limit_can_approve(client):
    """FR-38: an admin inside a configured limit approves normally
    (the seeded admin's 10,000,000 limit covers the demo totals)."""
    _, admin_token = _make_user(client, "admin-ok@demo.test", "admin", Decimal("500000.00"))
    ids = make_master_data(price="1000")
    exc_id = _insert_open_exception(ids["vendor_id"], uploaded_by=CLERK)
    resp = _decide(client, admin_token, exc_id, "p4a-admin-ok")
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "approved"


def test_segregation_of_duties_binds_admin(client, tokens):
    """FR-38: admin status does not bypass self-approval — an admin
    who uploaded the invoice cannot decide its exceptions."""
    ids = make_master_data(price="1000")
    exc_id = _insert_open_exception(ids["vendor_id"], uploaded_by=ADMIN)
    resp = _decide(client, tokens["admin@demo.test"], exc_id, "p4a-sod-admin")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"


def test_admin_sets_approver_limit_and_it_binds(client, tokens):
    """PUT /memberships sets another member's limit; the new limit is
    enforced on the next approval, and the change is audited."""
    approver_id = APPROVER
    resp = client.put(
        f"/api/v1/memberships/{approver_id}",
        json={"approval_limit": "200000.00"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    # Money is a decimal string with 4 places everywhere in this API
    # (API.md §5) — numeric(18,4) stringifies as "200000.0000".
    assert resp.json()["approval_limit"] == "200000.0000"
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE event_type = 'approval_limit_changed' AND entity_id = %s",
            (approver_id,),
        )
        assert int((cur.fetchone() or {"n": 0})["n"]) == 1
    # The approver can no longer approve a 500,000 invoice.
    ids = make_master_data(price="1000")
    exc_id = _insert_open_exception(ids["vendor_id"], uploaded_by=CLERK, total="500000.00")
    denied = _decide(client, tokens["approver@demo.test"], exc_id, "p4a-limit-binds")
    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"


def test_admin_cannot_set_own_limit(client, tokens):
    """Self-grant is a bypass: an admin setting their own limit 403s."""
    resp = client.put(
        f"/api/v1/memberships/{ADMIN}",
        json={"approval_limit": "99999999.00"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "FORBIDDEN"


def test_admin_cannot_grant_above_own_limit(client, tokens):
    """An admin cannot grant more financial authority than they hold
    (seeded admin limit is 10,000,000)."""
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json={"approval_limit": "99999999.00"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "FORBIDDEN"


def test_non_admin_cannot_set_limits(client, tokens):
    """Only admins manage limits: an approver setting any limit 403s."""
    resp = client.put(
        f"/api/v1/memberships/{CLERK}",
        json={"approval_limit": "1000.00"},
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 403, resp.text


def test_admin_without_limit_cannot_grant_limits(client):
    """A setter with no limit of their own may grant nothing: the
    bootstrap admin's limit is set by another admin (or SQL), never
    by self-grant."""
    _, admin_token = _make_user(client, "admin-nolimit2@demo.test", "admin", None)
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json={"approval_limit": "1000.00"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"


def test_setting_limit_null_removes_it(client, tokens):
    """Null removes the limit: the member can no longer approve
    (fail-closed) until a limit is set again."""
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json={"approval_limit": None},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["approval_limit"] is None
    ids = make_master_data(price="1000")
    exc_id = _insert_open_exception(ids["vendor_id"], uploaded_by=CLERK)
    denied = _decide(client, tokens["approver@demo.test"], exc_id, "p4a-limit-null")
    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"


def test_set_limit_for_non_member_404s(client, tokens):
    """A user with no membership in the caller's tenant is a 404,
    not a 403 — the endpoint does not confirm or deny membership
    of other tenants' users beyond the pair lookup."""
    stranger = uuid4()
    resp = client.put(
        f"/api/v1/memberships/{stranger}",
        json={"approval_limit": "1000.00"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 404, resp.text


def test_admin_settings_change_is_audited(client, tokens):
    """FR-38: audit requirements bind admin — a settings change by
    an admin writes a settings_updated audit event."""
    resp = client.put(
        "/api/v1/settings",
        json={"price_tolerance_pct": 0.05},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE event_type = 'settings_updated' AND actor_id = %s",
            (ADMIN,),
        )
        assert int((cur.fetchone() or {"n": 0})["n"]) == 1
