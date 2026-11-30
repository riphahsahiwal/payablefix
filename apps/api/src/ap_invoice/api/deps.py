"""API dependencies: auth, tenant resolution, pagination, errors.

Error envelope (API.md §6): ``{error: {code, message, details,
request_id}}``. Domain/service errors are raised as ``ApiError`` and
converted by the handler in ``main.py``.
"""

import base64
import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated, Any
from uuid import UUID

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ap_invoice.auth import AuthUser, decode_token, revocation_key
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import repo

_bearer = HTTPBearer(auto_error=False)


class ApiError(Exception):
    """An error that maps to the standard envelope."""

    def __init__(
        self,
        code: str,
        message: str,
        http_status: int = 400,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status
        self.details = details or {}


@dataclass(frozen=True)
class RequestContext:
    """Authenticated caller + the tenant they are acting in."""

    user: AuthUser
    tenant_id: UUID
    role: str
    approval_limit: Decimal | None
    # Task 7 (evaluation): trial flags of the acting tenant, loaded by
    # get_context so endpoints and the UI can tell a trial from a
    # regular tenant (and so expiry is enforced in exactly one place).
    is_trial: bool = False
    trial_expires_at: datetime | None = None


def is_trial_expired(
    is_trial: bool | None, trial_expires_at: datetime | None, now: datetime | None = None
) -> bool:
    """True when a trial tenant's expiry has passed. Non-trials and
    trials without an expiry never expire (the migration CHECK
    requires an expiry for trials, so the None case is defensive)."""
    if not is_trial or trial_expires_at is None:
        return False
    return trial_expires_at <= (now or datetime.now(UTC))


def _load_user(
    user_id: UUID, email: str | None = None, revocation_key: str | None = None
) -> AuthUser:
    """Load a user + their memberships.

    With ``email`` (Supabase provider) the email comes from the
    verified token — the app never reads ``auth.users`` on a hosted
    Supabase project, where GoTrue owns that table. Without it (stub
    provider) the lookup goes through the SECURITY DEFINER function
    public.auth_user_by_id: the app role has no SELECT on auth.users
    (migration 20261115130000), so it can never dump the user table.
    Memberships are always read from this project's own DB, with the
    caller's RLS context set — a token alone grants no tenant access.
    With a revocation key the revocation list is checked first
    (FR-16 (a)): a revoked token raises 401 TOKEN_REVOKED before any
    membership is loaded.
    """
    with get_conn() as conn:
        if _is_revoked(conn, revocation_key):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "TOKEN_REVOKED",
                    "message": "This session was signed out.",
                },
            )
        set_rls_context(conn, user_id)
        if email is None:
            with conn.cursor() as cur:
                cur.execute("SELECT id, email FROM public.auth_user_by_id(%s)", (user_id,))
                row = cur.fetchone()
                if row is None:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail={"code": "UNAUTHENTICATED", "message": "Unknown user."},
                    )
                email = row["email"]
        memberships = repo.get_memberships(conn, user_id)
    return AuthUser(id=user_id, email=email, memberships=memberships)


def _is_revoked(conn: Any, key: str | None) -> bool:
    """True when the token's revocation key is on the revocation
    list (FR-16 (a)).

    Runs on the caller's connection (``_load_user``'s): one indexed
    lookup, before any membership is loaded, so a revoked token 401s
    even for a user whose membership was since removed. No key (a
    token carrying neither ``jti`` nor ``session_id``) cannot be
    looked up and is not treated as revoked — the 1 h expiry still
    bounds it.
    """
    if not key:
        return False
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM public.revoked_tokens WHERE jti = %s", (key,))
        return cur.fetchone() is not None


def _mfa_required_for(payload: dict[str, Any], memberships: list[dict[str, Any]]) -> bool:
    """True when an approver/admin/evaluation-operator is presenting
    a non-AAL2 token.

    FR-18: MFA is required for approvers, administrators, and
    evaluation operators, optional for clerks. (Phase B, T22-F1: the
    operator is a founder-controlled program identity with the power
    to issue evaluation invites, so it carries the same strong-auth
    requirement as an admin.) Supabase Auth puts the assurance level
    in the access-token ``aal`` claim (``aal1`` = password only,
    ``aal2`` = password + a verified factor). The stub provider
    mints no ``aal`` claim, so this gate only fires in Supabase
    mode — local stub logins are dev/test only and carry no MFA. The
    gate lives here, in the one place every authenticated endpoint
    passes through, so it binds the BFF proxy and direct API calls
    alike; the web login route reads the 403 code to steer the user
    to enrol/verify.
    """
    if settings.auth_provider != "supabase":
        return False
    if not any(m.get("role") in ("approver", "admin", "evaluation_operator") for m in memberships):
        return False
    return payload.get("aal") != "aal2"


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> AuthUser:
    """Bearer-token authentication.

    The token's issuer depends on ``auth_provider`` (local stub JWT in
    dev/test, Supabase Auth in hosted environments — see
    ``auth.decode_token``). Identity comes from the verified token;
    authorization always comes from this project's memberships.
    A revoked token 401s as TOKEN_REVOKED; an approver/admin/
    evaluation-operator token below AAL2 403s as MFA_REQUIRED
    (FR-18).
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHENTICATED", "message": "Missing bearer token."},
        )
    payload = decode_token(credentials.credentials)
    key = revocation_key(payload)
    try:
        user_id = UUID(str(payload["sub"]))
    except (KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHENTICATED", "message": "Invalid token subject."},
        ) from exc
    # A Supabase token carries the verified email; the stub path looks
    # the user up in auth.users instead (and 401s on an unknown id).
    email = payload.get("email") if settings.auth_provider == "supabase" else None
    user = _load_user(
        user_id,
        email=email if isinstance(email, str) else None,
        revocation_key=key,
    )
    if not user.memberships:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "User has no tenant membership."},
        )
    if _mfa_required_for(payload, user.memberships):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "MFA_REQUIRED",
                "message": "Multi-factor authentication is required for this role.",
            },
        )
    return user


def get_context(
    user: Annotated[AuthUser, Depends(get_current_user)],
    x_tenant_id: Annotated[str | None, Header(alias="X-Tenant-ID")] = None,
) -> RequestContext:
    """Resolve the acting tenant from the membership (or X-Tenant-ID)."""
    tenant_id = None
    if x_tenant_id:
        try:
            tenant_id = UUID(x_tenant_id)
        except ValueError as exc:
            raise ApiError("VALIDATION_ERROR", "X-Tenant-ID is not a UUID.") from exc
    membership = user.membership(tenant_id)
    if membership is None:
        raise ApiError("FORBIDDEN", "User is not a member of the requested tenant.", 403)
    # Task 7 (evaluation): trial expiry is enforced HERE, in the one
    # place every tenant endpoint passes through — never UI-only.
    # Non-trials are unaffected: is_trial is False and the check is a
    # no-op. (A deleted trial's memberships are gone with the tenant,
    # so a deleted trial's user has no membership at all.)
    trial_expires_at = membership.get("trial_expires_at")
    if is_trial_expired(membership.get("is_trial"), trial_expires_at):
        raise ApiError(
            "TRIAL_EXPIRED",
            "This evaluation has expired. Contact us if you need more time.",
            403,
        )
    limit = membership.get("approval_limit")
    return RequestContext(
        user=user,
        tenant_id=membership["tenant_id"],
        role=membership["role"],
        approval_limit=Decimal(str(limit)) if limit is not None else None,
        is_trial=bool(membership.get("is_trial")),
        trial_expires_at=trial_expires_at,
    )


def require_roles(*roles: str) -> Callable[..., RequestContext]:
    """Dependency factory: caller must hold one of the given roles."""

    def _check(ctx: Annotated[RequestContext, Depends(get_context)]) -> RequestContext:
        if ctx.role not in roles:
            raise ApiError(
                "FORBIDDEN",
                f"Role {ctx.role} cannot perform this action.",
                403,
            )
        return ctx

    return _check


def parse_pagination(limit: int = 25, cursor: str | None = None) -> tuple[int, int]:
    """Validate limit (≤100) and decode the opaque offset cursor."""
    if limit < 1 or limit > 100:
        raise ApiError("VALIDATION_ERROR", "limit must be between 1 and 100.")
    offset = 0
    if cursor:
        try:
            decoded = base64.urlsafe_b64decode(cursor.encode("utf-8")).decode("utf-8")
            offset = int(json.loads(decoded)["o"])
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            raise ApiError("VALIDATION_ERROR", "Invalid pagination cursor.") from exc
    return limit, offset


def make_cursor(offset: int) -> str:
    """Encode an offset as an opaque cursor."""
    raw = json.dumps({"o": offset}).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("utf-8")


def page_response(
    items: list[dict[str, Any]], total: int, limit: int, offset: int
) -> dict[str, Any]:
    """Cursor page envelope (API.md §7)."""
    next_cursor = None
    if offset + len(items) < total:
        next_cursor = make_cursor(offset + len(items))
    return {"items": items, "next_cursor": next_cursor}


class RateLimiter:
    """Tiny in-memory sliding-window limiter (single process, MVP)."""

    def __init__(self) -> None:
        self._hits: dict[str, list[float]] = {}

    def check(self, key: str, limit: int, window_seconds: int) -> None:
        """Raise 429 when ``key`` exceeded ``limit`` in the window.

        Stale keys are pruned on every call: without this, every
        distinct key ever seen stays in ``_hits`` forever, so an
        attacker rotating ``X-Forwarded-For`` values (or login
        emails) grows the dict without bound (Phase 6).
        """
        now = time.monotonic()
        hits = [t for t in self._hits.get(key, []) if now - t < window_seconds]
        if len(hits) >= limit:
            raise ApiError(
                "RATE_LIMITED",
                f"Rate limit exceeded ({limit} per {window_seconds}s).",
                429,
                details={"retry_after_seconds": int(window_seconds - (now - hits[0]))},
            )
        hits.append(now)
        self._hits[key] = hits
        # Drop keys with no in-window hits left (cheap bounded sweep:
        # the dict only ever holds keys seen since the last prune).
        for other in [
            k
            for k, v in self._hits.items()
            if k != key and not any(t > now - window_seconds for t in v)
        ]:
            del self._hits[other]


rate_limiter = RateLimiter()


def client_ip(request: Request) -> str:
    """Best-effort client IP for the login rate limit."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
