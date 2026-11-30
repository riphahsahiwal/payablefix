"""GoTrue Auth Admin API client (Task 14 — evaluation completion).

The hosted auth provider is Supabase GoTrue, which owns ``auth.users``.
Redemption in Supabase mode therefore cannot insert the user row the
way the stub redeem does (``redeem_evaluation_invite`` inserts into
``auth.users`` — only the stub owns that table locally). Instead the
API creates the user through GoTrue's Admin API and then provisions
the trial seat for that existing GoTrue user id via the SECURITY
DEFINER function ``provision_trial_membership`` (migration
20261129120002).

Design notes (same precedents as ``storage.py`` / ``supabase_auth.py``):
* stdlib ``urllib`` — no new dependency; ``httpx`` is available but
  the Supabase-facing code in this codebase already uses urllib.
* The service role key authenticates (``apikey`` + ``Authorization:
  Bearer`` headers). It is server-side only and never reaches the
  browser; a missing key fails closed at client construction.
* ``email_confirm=True``: the invite code IS the verification — the
  redeemer proved possession of a founder-issued code, so no
  confirmation email is sent and the account is usable immediately.
* No retries: a failed create must surface, never silently retry
  into a duplicate (the API's error mapping handles GoTrue's 422
  "already registered" as a 409 EMAIL_TAKEN).
* ``delete_user`` treats a 404 as already-gone (best-effort cleanup
  after a failed provision); every other failure raises.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from ap_invoice.config import settings

_ADMIN_TIMEOUT_SECONDS = 10


class SupabaseAdminError(Exception):
    """A GoTrue Admin API call failed (or the client is unconfigured)."""

    def __init__(self, message: str, *, code: str, http_status: int) -> None:
        super().__init__(message)
        self.code = code
        self.http_status = http_status


class SupabaseAdminClient:
    """Minimal client for the GoTrue Admin API (user create/delete)."""

    def __init__(
        self,
        base_url: str,
        service_role_key: str,
        timeout: int = _ADMIN_TIMEOUT_SECONDS,
    ) -> None:
        if not service_role_key:
            raise SupabaseAdminError(
                "SUPABASE_SERVICE_ROLE_KEY is not configured.",
                code="AUTH_ADMIN_UNAVAILABLE",
                http_status=503,
            )
        self._base_url = base_url.rstrip("/")
        self._service_role_key = service_role_key
        self._timeout = timeout

    @classmethod
    def from_settings(cls) -> "SupabaseAdminClient":
        """Client for the configured project (fail closed)."""
        return cls(
            settings.supabase_url,
            settings.supabase_service_role_key,
        )

    def _request(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        url = f"{self._base_url}/auth/v1/admin/users{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = urllib.request.Request(
            url,
            data=data,
            headers={
                "apikey": self._service_role_key,
                "Authorization": f"Bearer {self._service_role_key}",
                "Content-Type": "application/json",
            },
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            detail = _gotrue_message(body)
            if exc.code == 422:
                # GoTrue reports a duplicate email as 422
                # ("User already registered").
                raise SupabaseAdminError(
                    f"GoTrue rejected the user: {detail}",
                    code="EMAIL_TAKEN",
                    http_status=409,
                ) from exc
            raise SupabaseAdminError(
                f"GoTrue Admin API failed (HTTP {exc.code}): {detail}",
                code="AUTH_ADMIN_ERROR",
                http_status=502,
            ) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise SupabaseAdminError(
                f"GoTrue Admin API unreachable: {exc}.",
                code="AUTH_ADMIN_ERROR",
                http_status=502,
            ) from exc

    def create_user(
        self, email: str, password: str, *, contact_name: str | None = None
    ) -> dict[str, Any]:
        """Create a GoTrue user (email pre-confirmed — the invite code
        is the verification). Returns the GoTrue user object; the
        caller needs its ``id``. Raises SupabaseAdminError."""
        body = self._request(
            "POST",
            "",
            {
                "email": email,
                "password": password,
                "email_confirm": True,
                "user_metadata": {"contact_name": contact_name}
                if contact_name
                else {},
            },
        )
        if not isinstance(body, dict) or not body.get("id"):
            raise SupabaseAdminError(
                "GoTrue Admin API returned a malformed response.",
                code="AUTH_ADMIN_ERROR",
                http_status=502,
            )
        return body

    def delete_user(self, user_id: str) -> None:
        """Delete a GoTrue user. A 404 is already-gone (no error) —
        this is the best-effort cleanup path after a failed provision."""
        url = f"{self._base_url}/auth/v1/admin/users/{user_id}"
        request = urllib.request.Request(
            url,
            headers={
                "apikey": self._service_role_key,
                "Authorization": f"Bearer {self._service_role_key}",
            },
            method="DELETE",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as resp:
                resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return
            body = exc.read().decode("utf-8", errors="replace")
            raise SupabaseAdminError(
                f"GoTrue Admin API failed (HTTP {exc.code}): {_gotrue_message(body)}",
                code="AUTH_ADMIN_ERROR",
                http_status=502,
            ) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise SupabaseAdminError(
                f"GoTrue Admin API unreachable: {exc}.",
                code="AUTH_ADMIN_ERROR",
                http_status=502,
            ) from exc


def _gotrue_message(body: str) -> str:
    """Best-effort extraction of GoTrue's ``msg``/``message`` field."""
    try:
        parsed = json.loads(body)
    except (json.JSONDecodeError, TypeError):
        return body[:200] or "unknown error"
    if isinstance(parsed, dict):
        for key in ("msg", "message", "error_description"):
            value = parsed.get(key)
            if isinstance(value, str) and value:
                return value[:200]
    return body[:200] or "unknown error"
