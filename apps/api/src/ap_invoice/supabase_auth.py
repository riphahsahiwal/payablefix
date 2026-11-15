"""Verify Supabase Auth access tokens.

Supabase Auth signs access tokens in two modes, and both must verify:

* legacy projects — HS256 with the project's JWT secret
  (``SUPABASE_JWT_SECRET``);
* current projects — ES256 (RS256 is also accepted) with keys published
  at ``{SUPABASE_URL}/auth/v1/.well-known/jwks.json``.

The verifier checks the signature, ``exp``, ``aud == "authenticated"``
and ``iss == {SUPABASE_URL}/auth/v1``. Any failure is a 401 — a token
that cannot be verified is indistinguishable from a forged one, and
the API fails closed. The JWKS is cached (1 h) and a stale copy is
reused when the fetch fails, so a transient outage does not log out
every user at once; an unknown ``kid`` forces one refetch (key rotation).

The local stub (``auth.py``) is a different issuer with a different
secret: a stub token can never verify here, and a Supabase token can
never verify there.
"""

import json
import time
import urllib.error
import urllib.request
from typing import Any

import jwt
from fastapi import HTTPException, status

from ap_invoice.config import settings

AUDIENCE = "authenticated"
JWKS_TTL_SECONDS = 3600
_JWKS_TIMEOUT_SECONDS = 5

_jwks_keys: dict[str, Any] | None = None
_jwks_fetched_at: float = 0.0


class Unauthenticated(Exception):
    """Token verification failed (any cause)."""


def clear_jwks_cache() -> None:
    """Drop the cached JWKS (tests; key rotation can also call this)."""
    global _jwks_keys, _jwks_fetched_at
    _jwks_keys = None
    _jwks_fetched_at = 0.0


def _issuer() -> str:
    return f"{settings.supabase_url.rstrip('/')}/auth/v1"


def _jwks_url() -> str:
    return f"{_issuer()}/.well-known/jwks.json"


def _fetch_jwks() -> dict[str, Any]:
    """Fetch the key set from the Supabase project (stdlib only)."""
    request = urllib.request.Request(
        _jwks_url(), headers={"Accept": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=_JWKS_TIMEOUT_SECONDS) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise Unauthenticated("Supabase key set is unavailable.") from exc
    if not isinstance(data, dict):
        raise Unauthenticated("Supabase key set is malformed.")
    return data


def _get_jwks(*, force_refresh: bool = False) -> dict[str, Any]:
    """Cached JWKS; refreshes on expiry or unknown kid, and falls back
    to a stale copy when the fetch fails."""
    global _jwks_keys, _jwks_fetched_at
    now = time.time()
    cached = _jwks_keys
    if (
        cached is not None
        and not force_refresh
        and now - _jwks_fetched_at < JWKS_TTL_SECONDS
    ):
        return cached
    try:
        jwks = _fetch_jwks()
    except Exception:  # noqa: BLE001 -- any fetch failure means the key set is unavailable
        # Any fetch failure (network, malformed JSON, timeout) means
        # the key set is unavailable: reuse a stale copy if there is
        # one, otherwise fail closed.
        if cached is not None:
            return cached
        raise Unauthenticated("Supabase key set is unavailable.") from None
    _jwks_keys = jwks
    _jwks_fetched_at = now
    return jwks


def _key_for(kid: str | None, alg: str) -> Any:
    """Public key for ``kid`` from the JWKS (one refetch on rotation)."""
    jwks = _get_jwks()
    for jwk in jwks.get("keys", []):
        if jwk.get("kid") == kid:
            return _key_from_jwk(jwk, alg)
    # Unknown kid: the project may have rotated keys — refetch once.
    jwks = _get_jwks(force_refresh=True)
    for jwk in jwks.get("keys", []):
        if jwk.get("kid") == kid:
            return _key_from_jwk(jwk, alg)
    raise Unauthenticated("Unknown signing key.")


def _key_from_jwk(jwk: dict[str, Any], alg: str) -> Any:
    try:
        if alg.startswith("ES"):
            return jwt.algorithms.ECAlgorithm.from_jwk(json.dumps(jwk))
        if alg.startswith("RS"):
            return jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(jwk))
    except Exception as exc:  # malformed JWK / unsupported curve
        raise Unauthenticated("Invalid signing key.") from exc
    raise Unauthenticated(f"Unsupported signing algorithm: {alg}.")


def _unauthenticated() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"code": "UNAUTHENTICATED", "message": "Invalid or expired token."},
    )


def verify_supabase_token(token: str) -> dict[str, Any]:
    """Verify a Supabase access token; returns the claims on success.

    Raises ``Unauthenticated`` on any failure. ``decode_token`` in
    ``auth.py`` converts that to the standard 401 envelope.
    """
    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise Unauthenticated("Malformed token.") from exc
    alg = str(header.get("alg", ""))
    kid = header.get("kid")
    if alg == "HS256":
        secret = settings.supabase_jwt_secret
        if not secret:
            raise Unauthenticated(
                "HS256 verification is not configured (SUPABASE_JWT_SECRET)."
            )
        key: Any = secret
    elif alg.startswith(("ES", "RS")):
        key = _key_for(kid, alg)
    else:
        raise Unauthenticated(f"Unsupported signing algorithm: {alg or 'none'}.")
    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            key,
            algorithms=[alg],
            audience=AUDIENCE,
            issuer=_issuer(),
            options={"require": ["exp", "sub", "aud", "iss"]},
        )
    except jwt.PyJWTError as exc:
        raise Unauthenticated("Invalid or expired token.") from exc
    return payload
