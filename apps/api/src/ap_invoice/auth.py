"""Local JWT authentication (local-dev equivalent of Supabase Auth).

Passwords are PBKDF2-HMAC-SHA256 hashes (stdlib ``hashlib``, per-user
salt, 210k iterations). Tokens are HS256 JWTs, 1 h expiry, payload
``{sub: user_id, email}``. In hosted environments (``auth_provider``
``supabase``) this stub is disabled: ``decode_token`` verifies
Supabase-issued tokens via ``supabase_auth`` instead, and the login
endpoint refuses password logins. The ``auth.users`` table and
membership model are unchanged.
"""

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import jwt
from fastapi import HTTPException, status

from ap_invoice.config import settings

ALGORITHM = "HS256"
ITERATIONS = 210_000


@dataclass(frozen=True)
class AuthUser:
    """Authenticated user with their tenant memberships."""

    id: UUID
    email: str
    memberships: list[dict[str, Any]]  # {tenant_id, role, approval_limit}

    def membership(self, tenant_id: UUID | None = None) -> dict[str, Any] | None:
        """Membership for a tenant; default is the (single) membership."""
        if tenant_id is not None:
            for m in self.memberships:
                if m["tenant_id"] == tenant_id:
                    return m
            return None
        return self.memberships[0] if self.memberships else None


def hash_password(password: str) -> str:
    """Hash a password: ``pbkdf2_sha256$iterations$salt_hex$hash_hex``."""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Constant-time check of a password against a stored hash."""
    try:
        _algo, iterations, salt_hex, hash_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iterations),
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), hash_hex)


def create_token(user_id: UUID, email: str) -> str:
    """Issue an HS256 access token for a user (stub provider only).

    The ``jti`` claim is the token's revocation key: ``POST
    /auth/logout`` records it in ``public.revoked_tokens`` and
    ``get_current_user`` rejects it afterwards (Phase 4a, FR-16).
    Tokens without a ``jti`` fall back to ``session_id`` — see
    ``revocation_key``.
    """
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "email": email,
        "jti": secrets.token_hex(16),
        "iat": now,
        "exp": now + timedelta(hours=settings.jwt_expiry_hours),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def revocation_key(payload: dict[str, Any]) -> str | None:
    """Revocation key for a decoded token payload (FR-16 (a), Gate 4).

    Real Supabase GoTrue access tokens carry ``session_id``, NOT
    ``jti`` — so the revocation list keys on the JWT ID when present
    and falls back to the session id. A refresh mints a new access
    token with the SAME session_id, so revoking it kills the whole
    session's access tokens. Returns None when the token carries
    neither claim: such a token cannot be revoked (only its 1 h
    expiry bounds it).
    """
    for claim in ("jti", "session_id"):
        value = payload.get(claim)
        if isinstance(value, str) and value:
            return value
    return None


def decode_token(token: str) -> dict[str, Any]:
    """Decode and verify a token; raises 401 on any failure.

    The verifier is chosen by ``auth_provider``: the local stub HS256
    secret in dev/test, Supabase Auth (HS256 legacy or ES256/JWKS) in
    hosted environments. A token from one provider never verifies
    under the other — the secrets and issuers differ.
    """
    if settings.auth_provider == "supabase":
        from ap_invoice.supabase_auth import Unauthenticated, verify_supabase_token

        try:
            return verify_supabase_token(token)
        except Unauthenticated as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "UNAUTHENTICATED",
                    "message": "Invalid or expired token.",
                },
            ) from exc
    if settings.auth_provider != "stub":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHENTICATED", "message": "Invalid or expired token."},
        )
    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            # Require the claims create_token always sets: without
            # this, PyJWT accepts a token with no exp at all, and a
            # token minted without an expiry would stay valid forever
            # (P0). The Supabase path already requires exp/sub/aud/iss.
            options={"require": ["exp", "sub"]},
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHENTICATED", "message": "Invalid or expired token."},
        ) from exc
    return payload
