"""Unit tests: Supabase Auth token verification (Phase 2, Priority 2).

The verifier accepts the two signing modes Supabase Auth uses:
legacy HS256 (project JWT secret) and current ES256 (JWKS). Tokens are
signed in the test itself — no live Supabase project, no network
(the JWKS fetch is monkeypatched). The stub token must never verify
under the Supabase provider.
"""

import json
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from ap_invoice import supabase_auth
from ap_invoice.config import settings

SUPABASE_URL = "https://test-ref.supabase.co"
ISSUER = f"{SUPABASE_URL}/auth/v1"
HS_SECRET = "synthetic-hmac-fixture-" * 3


def _hs_token(**overrides):
    now = datetime.now(UTC)
    payload = {
        "sub": "33333333-3333-4333-8333-333333333333",
        "email": "clerk@demo.test",
        "aud": "authenticated",
        "role": "authenticated",
        "iss": ISSUER,
        "iat": now,
        "exp": now + timedelta(hours=1),
    }
    payload.update(overrides)
    return jwt.encode(payload, HS_SECRET, algorithm="HS256", headers={"kid": "hs-key"})


@pytest.fixture(autouse=True)
def _supabase_settings(monkeypatch):
    monkeypatch.setattr(settings, "supabase_url", SUPABASE_URL)
    monkeypatch.setattr(settings, "supabase_jwt_secret", HS_SECRET)
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    supabase_auth.clear_jwks_cache()
    yield
    supabase_auth.clear_jwks_cache()


def test_hs256_valid_token_verifies():
    payload = supabase_auth.verify_supabase_token(_hs_token())
    assert payload["sub"] == "33333333-3333-4333-8333-333333333333"
    assert payload["email"] == "clerk@demo.test"


def test_hs256_wrong_secret_rejected():
    token = jwt.encode(
        {
            "sub": "x",
            "aud": "authenticated",
            "iss": ISSUER,
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        "a-different-secret-that-is-also-long",
        algorithm="HS256",
    )
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)


def test_hs256_requires_configured_secret(monkeypatch):
    """No SUPABASE_JWT_SECRET configured: HS256 tokens fail closed."""
    monkeypatch.setattr(settings, "supabase_jwt_secret", "")
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(_hs_token())


def test_stub_token_does_not_verify_as_supabase(monkeypatch):
    """A token signed with the dev stub secret is not a Supabase token."""
    from uuid import UUID

    from ap_invoice.auth import create_token

    monkeypatch.setattr(settings, "jwt_secret", "synthetic-stub-signing-fixture-" * 2)
    stub_token = create_token(
        UUID("33333333-3333-4333-8333-333333333333"),
        "clerk@demo.test",
    )
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(stub_token)


def test_expired_token_rejected():
    token = _hs_token(exp=datetime.now(UTC) - timedelta(minutes=1))
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)


def test_wrong_audience_rejected():
    token = _hs_token(aud="someone-else")
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)


def test_wrong_issuer_rejected():
    token = _hs_token(iss="https://evil.example.co/auth/v1")
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)


def test_wrong_algorithm_rejected():
    """A token signed with HS512 must not pass the HS256 path."""
    token = jwt.encode(
        {
            "sub": "x",
            "aud": "authenticated",
            "iss": ISSUER,
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        HS_SECRET,
        algorithm="HS512",
    )
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)


def _es256_keypair():
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    jwk = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(public_key))
    jwk["kid"] = "es-key-1"
    jwk["alg"] = "ES256"
    jwk["use"] = "sig"
    return private_key, {"keys": [jwk]}


def _es256_token(private_key, **overrides):
    now = datetime.now(UTC)
    payload = {
        "sub": "33333333-3333-4333-8333-333333333333",
        "email": "clerk@demo.test",
        "aud": "authenticated",
        "role": "authenticated",
        "iss": ISSUER,
        "iat": now,
        "exp": now + timedelta(hours=1),
    }
    payload.update(overrides)
    return jwt.encode(payload, private_key, algorithm="ES256", headers={"kid": "es-key-1"})


def test_es256_jwks_valid_token_verifies(monkeypatch):
    private_key, jwks = _es256_keypair()
    monkeypatch.setattr(supabase_auth, "_fetch_jwks", lambda: jwks)
    payload = supabase_auth.verify_supabase_token(_es256_token(private_key))
    assert payload["email"] == "clerk@demo.test"


def test_es256_unknown_kid_rejected(monkeypatch):
    private_key, jwks = _es256_keypair()
    monkeypatch.setattr(supabase_auth, "_fetch_jwks", lambda: jwks)
    token = jwt.encode(
        {
            "sub": "x",
            "aud": "authenticated",
            "iss": ISSUER,
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        private_key,
        algorithm="ES256",
        headers={"kid": "no-such-key"},
    )
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)


def test_es256_tampered_token_rejected(monkeypatch):
    private_key, jwks = _es256_keypair()
    monkeypatch.setattr(supabase_auth, "_fetch_jwks", lambda: jwks)
    token = _es256_token(private_key)
    head, body, sig = token.split(".")
    tampered = f"{head}.{body[:-2]}AA.{sig}"
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(tampered)


def test_jwks_cached_and_refreshed_on_unknown_kid(monkeypatch):
    """A key rotation (unknown kid) triggers one JWKS refetch."""
    private_key, jwks = _es256_keypair()
    calls = {"n": 0}

    def _fetch():
        calls["n"] += 1
        return jwks

    monkeypatch.setattr(supabase_auth, "_fetch_jwks", _fetch)
    supabase_auth.verify_supabase_token(_es256_token(private_key))
    assert calls["n"] == 1
    # Second call reuses the cache.
    supabase_auth.verify_supabase_token(_es256_token(private_key))
    assert calls["n"] == 1
    # Unknown kid forces a refetch, then still fails.
    token = jwt.encode(
        {
            "sub": "x",
            "aud": "authenticated",
            "iss": ISSUER,
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        private_key,
        algorithm="ES256",
        headers={"kid": "rotated-key"},
    )
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(token)
    assert calls["n"] == 2


def test_jwks_fetch_failure_uses_stale_cache(monkeypatch):
    """A transient JWKS outage does not log out every user at once."""
    private_key, jwks = _es256_keypair()
    monkeypatch.setattr(supabase_auth, "_fetch_jwks", lambda: jwks)
    supabase_auth.verify_supabase_token(_es256_token(private_key))

    def _boom():
        raise RuntimeError("network down")

    monkeypatch.setattr(supabase_auth, "_fetch_jwks", _boom)
    # Cache is fresh, so verification still works.
    payload = supabase_auth.verify_supabase_token(_es256_token(private_key))
    assert payload["email"] == "clerk@demo.test"


def test_jwks_fetch_failure_without_cache_rejects(monkeypatch):
    def _boom():
        raise RuntimeError("network down")

    monkeypatch.setattr(supabase_auth, "_fetch_jwks", _boom)
    private_key, _jwks = _es256_keypair()
    with pytest.raises(supabase_auth.Unauthenticated):
        supabase_auth.verify_supabase_token(_es256_token(private_key))


def test_decode_token_routes_by_provider(monkeypatch):
    """decode_token uses the Supabase verifier when configured."""
    from fastapi import HTTPException

    from ap_invoice.auth import decode_token

    monkeypatch.setattr(settings, "auth_provider", "supabase")
    payload = decode_token(_hs_token())
    assert payload["email"] == "clerk@demo.test"
    monkeypatch.setattr(settings, "auth_provider", "stub")
    monkeypatch.setattr(settings, "jwt_secret", "synthetic-stub-signing-fixture-" * 2)
    with pytest.raises(HTTPException):
        # The Supabase-signed token is not a valid stub token.
        decode_token(_hs_token())
