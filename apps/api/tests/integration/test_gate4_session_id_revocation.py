"""Gate 4 logout fix, Option A: revocation keyed on ``session_id``.

Real Supabase GoTrue access tokens carry ``session_id``, NOT ``jti``.
Before this fix the revocation mechanism keyed ONLY on ``jti``, so a
GoTrue-shaped token could never be revoked: ``POST /auth/logout``
returned ``{"revoked": false}`` and the token kept authenticating
until its 1 h expiry. The fix (``revocation_key`` in
``ap_invoice/auth.py``) keys revocation on ``payload["jti"]`` when
present, else ``payload["session_id"]``; a token with NEITHER claim
still cannot be revoked (residual, documented in
``docs/security/SESSION_REVOCATION_LIMITS.md`` point 4).

Red-green: these tests FAIL on the pre-fix code (logout returns
revoked=False, no row, /me still 200 for the session_id token) and
pass with the fix.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice import supabase_auth
from ap_invoice.config import settings

from .conftest import (
    CLERK,
    TEST_DSN,
    auth_headers,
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


def _revoked_rows(session_key: str) -> list[dict]:
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT jti, user_id, expires_at FROM public.revoked_tokens WHERE jti = %s",
            (session_key,),
        )
        return cur.fetchall()


def _count_user_logged_out(user_id) -> int:
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE event_type = 'user_logged_out' AND actor_id = %s",
            (user_id,),
        )
        return int((cur.fetchone() or {"n": 0})["n"])


def test_supabase_logout_revokes_by_session_id(client, supabase_provider):
    """A GoTrue-shaped token (session_id, NO jti) revokes on logout:
    revoked=True, a row keyed on the session_id exists, the same token
    then 401s as TOKEN_REVOKED, and a second logout is idempotent
    (still revoked=True, no new row, no second audit event)."""
    session_id = str(uuid4())
    token = _supabase_token(CLERK, "clerk@demo.test", aal="aal1", session_id=session_id)
    audit_before = _count_user_logged_out(CLERK)

    assert client.get("/api/v1/auth/me", headers=auth_headers(token)).status_code == 200
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    assert resp.json()["revoked"] is True

    rows = _revoked_rows(session_id)
    assert len(rows) == 1
    assert str(rows[0]["user_id"]) == str(CLERK)

    after = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert after.status_code == 401, after.text
    assert after.json()["error"]["code"] == "TOKEN_REVOKED"

    second = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert second.status_code == 200
    assert second.json()["revoked"] is True
    assert len(_revoked_rows(session_id)) == 1
    assert _count_user_logged_out(CLERK) == audit_before + 1


def test_supabase_logout_with_neither_claim_is_noop(client, supabase_provider):
    """A token with NEITHER jti NOR session_id still cannot be revoked:
    logout is a 200 with revoked=False, no row is inserted, and the
    token keeps working (residual — only the 1 h expiry bounds it)."""
    token = _supabase_token(CLERK, "clerk@demo.test", aal="aal1")
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.revoked_tokens WHERE user_id = %s",
            (CLERK,),
        )
        rows_before = int((cur.fetchone() or {"n": 0})["n"])
    audit_before = _count_user_logged_out(CLERK)

    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    assert resp.json()["revoked"] is False

    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.revoked_tokens WHERE user_id = %s",
            (CLERK,),
        )
        assert int((cur.fetchone() or {"n": 0})["n"]) == rows_before
    assert _count_user_logged_out(CLERK) == audit_before
    me = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert me.status_code == 200, me.text


def test_refreshed_token_same_session_id_also_revoked(client, supabase_provider):
    """A refresh mints a NEW access token with the SAME session_id, so
    revoking the session kills the refreshed token too: after logging
    out with token 1, a freshly minted token 2 carrying the same
    session_id 401s as TOKEN_REVOKED."""
    session_id = str(uuid4())
    token1 = _supabase_token(CLERK, "clerk@demo.test", aal="aal1", session_id=session_id)
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token1))
    assert resp.json()["revoked"] is True

    # Simulate the refresh: a new access token, same session_id.
    token2 = _supabase_token(CLERK, "clerk@demo.test", aal="aal1", session_id=session_id)
    after = client.get("/api/v1/auth/me", headers=auth_headers(token2))
    assert after.status_code == 401, after.text
    assert after.json()["error"]["code"] == "TOKEN_REVOKED"


def test_stub_logout_revokes_by_session_id(client):
    """The same fallback applies under the stub provider: a hand-minted
    token carrying session_id but no jti revokes on logout."""
    session_id = uuid4().hex
    payload = {
        "sub": str(CLERK),
        "email": "clerk@demo.test",
        "session_id": session_id,
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(hours=1),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    assert client.get("/api/v1/auth/me", headers=auth_headers(token)).status_code == 200
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    assert resp.json()["revoked"] is True
    assert len(_revoked_rows(session_id)) == 1
    after = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert after.status_code == 401, after.text
    assert after.json()["error"]["code"] == "TOKEN_REVOKED"


def test_supabase_token_with_session_id_still_works_before_logout(client, supabase_provider):
    """A session_id token is a normal authenticated session until it
    is logged out — the revocation check must not reject it merely
    for carrying a session_id claim."""
    session_id = str(uuid4())
    token = _supabase_token(CLERK, "clerk@demo.test", aal="aal1", session_id=session_id)
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    # Clean up the row this test's logout leaves behind is unnecessary:
    # no logout happens here, so no row is created.
    assert _revoked_rows(session_id) == []
