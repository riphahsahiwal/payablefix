"""Auth router: local login + current-user info."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from ap_invoice.api.deps import (
    ApiError,
    client_ip,
    get_current_user,
    rate_limiter,
)
from ap_invoice.auth import AuthUser, create_token, verify_password
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.logging import get_logger
from ap_invoice.services import repo

logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    """Login body."""

    email: str
    password: str


class LoginResponse(BaseModel):
    """Successful login."""

    access_token: str
    token_type: str = "bearer"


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
        if row is None or not verify_password(body.password, row["password_hash"]):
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
