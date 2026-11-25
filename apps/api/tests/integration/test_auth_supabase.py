"""Integration tests: the API under auth_provider=supabase (Phase 2, P2).

Tokens are minted in the test (HS256 with a test project secret, or
ES256 with a test keypair behind a monkeypatched JWKS fetch). No live
Supabase project and no network are involved; what is verified is the
API's behaviour once a Supabase-issued token arrives: session expiry,
audience/issuer checks, role enforcement, account isolation, and the
disabled stub login.
"""

import json
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from ap_invoice import supabase_auth
from ap_invoice.config import settings

from .conftest import ADMIN, APPROVER, CLERK, DEMO_TENANT, OTHER_TENANT, auth_headers

SUPABASE_URL = "https://test-ref.supabase.co"
ISSUER = f"{SUPABASE_URL}/auth/v1"
HS_SECRET = "test-supabase-jwt-secret-that-is-long-enough"


def _supabase_token(user_id, email, secret=HS_SECRET, **overrides):
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "email": email,
        "aud": "authenticated",
        "role": "authenticated",
        "iss": ISSUER,
        "iat": now,
        "exp": now + timedelta(hours=1),
    }
    payload.update(overrides)
    return jwt.encode(payload, secret, algorithm="HS256", headers={"kid": "hs-key"})


@pytest.fixture()
def supabase_provider(monkeypatch):
    """Switch the app under test to the Supabase provider (HS256)."""
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    monkeypatch.setattr(settings, "supabase_url", SUPABASE_URL)
    monkeypatch.setattr(settings, "supabase_jwt_secret", HS_SECRET)
    supabase_auth.clear_jwks_cache()
    yield
    supabase_auth.clear_jwks_cache()


def test_me_with_supabase_token(client, supabase_provider):
    token = _supabase_token(CLERK, "clerk@demo.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["email"] == "clerk@demo.test"
    assert body["memberships"][0]["role"] == "ap_clerk"


def test_supabase_token_expired(client, supabase_provider):
    token = _supabase_token(CLERK, "clerk@demo.test", exp=datetime.now(UTC) - timedelta(minutes=1))
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def test_supabase_token_wrong_audience(client, supabase_provider):
    token = _supabase_token(CLERK, "clerk@demo.test", aud="someone-else")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401


def test_supabase_token_wrong_issuer(client, supabase_provider):
    token = _supabase_token(CLERK, "clerk@demo.test", iss="https://evil.example.co/auth/v1")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401


def test_stub_token_rejected_under_supabase(client, supabase_provider):
    """A token minted by the dev stub login is not a Supabase token."""
    from ap_invoice.auth import create_token

    stub_token = create_token(CLERK, "clerk@demo.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(stub_token))
    assert resp.status_code == 401


def test_supabase_user_without_membership_forbidden(client, supabase_provider):
    """A valid Supabase token for a user with no membership is a 403,
    not a 200 with an empty tenant — account isolation holds."""
    stranger = UUID("44444444-4444-4444-8444-444444444444")
    token = _supabase_token(stranger, "stranger@example.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "FORBIDDEN"


def test_login_endpoint_disabled_under_supabase(client, supabase_provider):
    """Password login is Supabase Auth's job in hosted environments;
    the stub endpoint must not even look at credentials."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "clerk@demo.test", "password": "demo1234"},
    )
    assert resp.status_code == 403
    assert "Supabase" in resp.json()["error"]["message"]


def test_role_enforcement_under_supabase(client, supabase_provider, monkeypatch):
    """A viewer token cannot upload, even though the token is valid."""
    from ap_invoice.services import invoices as invoice_service

    monkeypatch.setattr(
        invoice_service, "_extract_file", lambda *a, **k: {"fields": {}, "lines": []}
    )
    viewer_token = _supabase_token(UUID("33333333-3333-4333-8333-333333333334"), "viewer@demo.test")
    resp = client.post(
        "/api/v1/invoices",
        files={"file": ("inv.pdf", b"%PDF-1.4 fake", "application/pdf")},
        headers=auth_headers(viewer_token),
    )
    assert resp.status_code == 403


def test_cross_tenant_isolation_under_supabase(client, supabase_provider):
    """A clerk's Supabase token cannot act in a tenant they are not a
    member of, via X-Tenant-ID or otherwise."""
    token = _supabase_token(CLERK, "clerk@demo.test")
    resp = client.get(
        "/api/v1/invoices",
        headers={**auth_headers(token), "X-Tenant-ID": str(OTHER_TENANT)},
    )
    assert resp.status_code == 403
    # And their own tenant still works.
    resp = client.get(
        "/api/v1/invoices",
        headers={**auth_headers(token), "X-Tenant-ID": str(DEMO_TENANT)},
    )
    assert resp.status_code == 200


def test_approver_limit_enforced_under_supabase(client, supabase_provider):
    """Role + approval-limit enforcement reads memberships from the DB,
    not from the token: the token carries identity only."""
    # aal2: this test is about the limit rendering, not the MFA gate —
    # an approver token without an aal claim 403s as MFA_REQUIRED
    # (Phase 4a, FR-18), which is covered by test_p4a_session_auth.py.
    token = _supabase_token(APPROVER, "approver@demo.test", aal="aal2")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200
    assert resp.json()["memberships"][0]["role"] == "approver"
    # numeric(?,4) in the DB renders with four decimals.
    assert resp.json()["memberships"][0]["approval_limit"] == "500000.0000"


def _es256_setup(monkeypatch):
    private_key = ec.generate_private_key(ec.SECP256R1())
    jwk = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(private_key.public_key()))
    jwk.update({"kid": "es-key-1", "alg": "ES256", "use": "sig"})
    monkeypatch.setattr(supabase_auth, "_fetch_jwks", lambda: {"keys": [jwk]})
    return private_key


def test_me_with_es256_jwks_token(client, supabase_provider, monkeypatch):
    """The current Supabase signing mode (ES256 via JWKS) verifies."""
    private_key = _es256_setup(monkeypatch)
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": str(ADMIN),
            "email": "admin@demo.test",
            "aud": "authenticated",
            "role": "authenticated",
            "aal": "aal2",
            "iss": ISSUER,
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        private_key,
        algorithm="ES256",
        headers={"kid": "es-key-1"},
    )
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200
    assert resp.json()["email"] == "admin@demo.test"


def test_es256_unknown_kid_rejected(client, supabase_provider, monkeypatch):
    private_key = _es256_setup(monkeypatch)
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": str(ADMIN),
            "email": "admin@demo.test",
            "aud": "authenticated",
            "iss": ISSUER,
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        private_key,
        algorithm="ES256",
        headers={"kid": "rotated-key"},
    )
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401
