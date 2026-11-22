"""Auth router: local login + current-user info."""

import hashlib
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from ap_invoice.api.deps import (
    ApiError,
    client_ip,
    get_current_user,
    rate_limiter,
)
from ap_invoice.auth import AuthUser, create_token, hash_password, verify_password
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.logging import get_logger
from ap_invoice.services import audit_log, repo

logger = get_logger(__name__)

# O-2 dummy hash: see login(). Hashed once at import; never matches
# a real account (random salt, fixed dummy preimage).
_DUMMY_PASSWORD_HASH = hash_password("no-such-user-dummy-password")

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    """Login body."""

    email: str
    password: str


class LoginResponse(BaseModel):
    """Successful login."""

    access_token: str
    token_type: str = "bearer"


def _record_login_failure(user_id: UUID, email: str, request: Request) -> None:
    """Write one ``login_failed`` audit event per tenant (C-06).

    Own connection on purpose: the login route raises 401 after
    this call, and ``get_conn()`` rolls back on exception — an event
    written on the login connection would never persist (the same
    reason ``record_posting_failure`` uses its own connection).
    Payload: SHA-256 of the normalised email + the client IP — never
    the password or the raw email. Never raises: a failed audit
    write must not turn a 401 into a 500.
    """
    try:
        with get_conn() as conn:
            set_rls_context(conn, user_id)
            memberships = repo.get_memberships(conn, user_id)
            email_hash = hashlib.sha256(
                email.strip().lower().encode()
            ).hexdigest()
            for m in memberships:
                audit_log.write_audit(
                    conn,
                    m["tenant_id"],
                    user_id,
                    "login_failed",
                    "user",
                    user_id,
                    {
                        "email_sha256": email_hash,
                        "ip": client_ip(request),
                        "reason": "bad_password",
                    },
                )
    except Exception:  # noqa: BLE001 -- audit must never mask the 401
        logger.warning(
            "login failure audit failed",
            extra={"event": "login_failure_audit_failed"},
        )


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest, request: Request) -> LoginResponse:
    """Authenticate with email/password; returns a JWT (8 h).

    Stub provider only. In hosted environments (auth_provider
    ``supabase``) password login is Supabase Auth's job and this
    endpoint refuses before any credential is checked, so the stub
    password table is never consulted there.
    """
    if settings.auth_provider == "supabase":
        raise ApiError(
            "FORBIDDEN",
            "Password login is disabled: sign in through Supabase Auth.",
            403,
        )
    rate_limiter.check(f"login:{client_ip(request)}", 5, 60)
    # Per-account limit as well as per-IP: X-Forwarded-For is client
    # controlled, so an attacker rotating IPs could otherwise brute
    # force one account past the IP limit alone.
    rate_limiter.check(f"login-email:{body.email.strip().lower()}", 5, 60)
    with get_conn() as conn:
        with conn.cursor() as cur:
            # Credential lookup through the SECURITY DEFINER function
            # public.auth_user_credential (migration 20261115130000):
            # the app role has no SELECT on auth.users, so it can never
            # dump password hashes — it only gets the single row for
            # the email being verified. Stub-only: on real Supabase
            # Auth the function does not exist and this endpoint is
            # disabled (auth_provider=supabase).
            cur.execute(
                "SELECT id, email, password_hash "
                "FROM public.auth_user_credential(%s)",
                (body.email,),
            )
            row = cur.fetchone()
        # O-2: unknown emails must cost the same PBKDF2 work as known
        # ones, or response timing reveals whether an email exists.
        # The dummy hash is computed once at import; the row-is-None
        # check below still rejects unknown emails no matter what
        # verify_password returns, so a dummy match is impossible.
        password_ok = verify_password(
            body.password,
            row["password_hash"] if row is not None else _DUMMY_PASSWORD_HASH,
        )
        if row is None or not password_ok:
            if row is not None:
                # C-06: a failed login against a KNOWN account is an
                # audit event (one per tenant the user belongs to).
                # For an UNKNOWN email there is no tenant to scope
                # the event to (audit_events.tenant_id is NOT NULL
                # and the chain is per-tenant), so nothing is
                # written; the 401 is still in the server log.
                _record_login_failure(row["id"], body.email, request)
            raise ApiError("UNAUTHENTICATED", "Invalid email or password.", 401)
        set_rls_context(conn, row["id"])
        memberships = repo.get_memberships(conn, row["id"])
    if not memberships:
        raise ApiError("FORBIDDEN", "User has no tenant membership.", 403)
    # Log the user id only — never the email, and never the token.
    logger.info(
        "login succeeded",
        extra={"event": "login_succeeded", "user_id": str(row["id"])},
    )
    return LoginResponse(access_token=create_token(row["id"], row["email"]))


@router.get("/me")
def me(user: Annotated[AuthUser, Depends(get_current_user)]) -> dict[str, object]:
    """Current user with memberships."""
    return {
        "id": str(user.id),
        "email": user.email,
        "memberships": [
            {
                "tenant_id": str(m["tenant_id"]),
                "role": m["role"],
                "approval_limit": (
                    str(m["approval_limit"]) if m["approval_limit"] is not None else None
                ),
            }
            for m in user.memberships
        ],
    }
