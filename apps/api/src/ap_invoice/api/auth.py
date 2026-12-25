"""Auth router: local login + current-user info + logout/revocation."""

import hashlib
from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from ap_invoice.api.deps import (
    ApiError,
    client_ip,
    get_current_user,
    is_trial_expired,
    rate_limiter,
)
from ap_invoice.auth import (
    AuthUser,
    create_token,
    decode_token,
    hash_password,
    revocation_key,
    verify_password,
)
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.logging import get_logger
from ap_invoice.services import audit_log, repo

logger = get_logger(__name__)

# Logout reads the bearer token itself instead of Depends(get_current_user):
# sign-out must stay possible for a token whose membership was removed,
# or an approver/admin token below AAL2 (MFA gate) — refusing logout
# would strand the session. A missing/undecodable token is not an
# error here: there is nothing to revoke, and the caller clears its
# local session either way.
_logout_bearer = HTTPBearer(auto_error=False)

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
            email_hash = hashlib.sha256(email.strip().lower().encode()).hexdigest()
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
    """Authenticate with email/password; returns a JWT (1 h).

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
                "SELECT id, email, password_hash FROM public.auth_user_credential(%s)",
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
    # Task 7 (evaluation): an expired trial cannot sign in at all —
    # every data call would 403 in get_context anyway, and a session
    # that looks alive but can do nothing is worse than a clear
    # refusal. A user with another valid membership signs in normally.
    if all(is_trial_expired(m.get("is_trial"), m.get("trial_expires_at")) for m in memberships):
        raise ApiError(
            "TRIAL_EXPIRED",
            "This evaluation has expired. Contact us if you need more time.",
            403,
        )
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
        "financial_action_hold": settings.financial_actions_held,
        "memberships": [
            {
                "tenant_id": str(m["tenant_id"]),
                "role": m["role"],
                "approval_limit": (
                    str(m["approval_limit"]) if m["approval_limit"] is not None else None
                ),
                # Task 7: the UI renders the trial banner + expiry
                # date from these; the server remains the enforcer.
                "is_trial": bool(m.get("is_trial")),
                "trial_expires_at": (
                    m["trial_expires_at"].isoformat()
                    if m.get("trial_expires_at") is not None
                    else None
                ),
            }
            for m in user.memberships
        ],
    }


class LogoutResponse(BaseModel):
    """Logout outcome — ``revoked`` is false when there was no
    usable token to revoke (already expired, undecodable, or no
    ``jti`` or ``session_id`` claim); the caller clears its local
    session either way."""

    revoked: bool


@router.post("/logout", response_model=LogoutResponse)
def logout(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_logout_bearer)],
    request: Request,
) -> LogoutResponse:
    """Revoke the presented access token (FR-16 (a)).

    Records the token's revocation key — its ``jti`` when present,
    else its ``session_id`` (real GoTrue tokens carry ``session_id``,
    not ``jti``; see ``ap_invoice.auth.revocation_key``) — in
    ``public.revoked_tokens`` so every later API call with it 401s
    as TOKEN_REVOKED, and writes one ``user_logged_out`` audit event
    per tenant (best-effort — a failed audit write never turns a
    logout into a 500). Also prunes revocation rows whose token
    already expired (the delete policy permits expired rows only).
    This revokes the access token for THIS API; in Supabase mode the
    web logout route additionally calls Supabase signOut (global
    scope), which revokes the refresh token — see
    docs/security/SESSION_REVOCATION_LIMITS.md. Idempotent: logging
    out twice revokes once (ON CONFLICT DO NOTHING) and still
    returns revoked=true when the token decodes.
    """
    if credentials is None:
        return LogoutResponse(revoked=False)
    try:
        payload = decode_token(credentials.credentials)
        user_id = UUID(str(payload["sub"]))
    except Exception:  # noqa: BLE001 -- undecodable token: nothing to revoke
        return LogoutResponse(revoked=False)
    key = revocation_key(payload)
    if key is None:
        return LogoutResponse(revoked=False)
    exp = payload.get("exp")
    try:
        expires_at = (
            datetime.fromtimestamp(int(exp), tz=UTC)
            if isinstance(exp, (int, float))
            else datetime.now(UTC)
        )
    except (ValueError, OverflowError, OSError):
        expires_at = datetime.now(UTC)
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.revoked_tokens (jti, user_id, expires_at)"
                " VALUES (%s, %s, %s) ON CONFLICT (jti) DO NOTHING",
                (key, user_id, expires_at),
            )
            inserted = cur.rowcount == 1
            # Best-effort prune of expired rows (delete policy:
            # expired rows only — a live revocation can never be
            # removed through this path).
            cur.execute("DELETE FROM public.revoked_tokens WHERE expires_at < now()")
    except Exception:  # noqa: BLE001 -- logout must never 500
        logger.warning(
            "logout revocation failed",
            extra={"event": "logout_revocation_failed", "user_id": str(user_id)},
        )
        return LogoutResponse(revoked=False)
    if not inserted:
        # Already revoked (idempotent re-logout): nothing changed,
        # so no audit event — the first logout recorded it.
        return LogoutResponse(revoked=True)
    # Audit on its own connection, after the revocation committed:
    # a failed audit write must not roll the revocation back (the
    # same own-connection reason as _record_login_failure above).
    try:
        with get_conn() as conn:
            set_rls_context(conn, user_id)
            for m in repo.get_memberships(conn, user_id):
                audit_log.write_audit(
                    conn,
                    m["tenant_id"],
                    user_id,
                    "user_logged_out",
                    "user",
                    user_id,
                    {"ip": client_ip(request)},
                )
    except Exception:  # noqa: BLE001 -- audit must never mask the logout
        logger.warning(
            "logout audit failed",
            extra={"event": "logout_audit_failed", "user_id": str(user_id)},
        )
    logger.info(
        "logout succeeded",
        extra={"event": "logout_succeeded", "user_id": str(user_id)},
    )
    return LogoutResponse(revoked=True)
