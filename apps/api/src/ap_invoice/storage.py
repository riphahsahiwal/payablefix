"""Invoice-original storage: local disk (default) or Supabase Storage.

Local disk is the dev/E2E default and never changes. The Supabase
backend uploads the same bytes to the private ``invoice-originals``
bucket under a tenant-scoped key
``{tenant_id}/{invoice_id}/{file_sha256}{ext}`` — the bucket is never
public and originals are never served from a public URL; downloads
always go through the API download endpoint, which enforces tenant
scoping. The service role key is server-side only (token verification
still uses JWKS; see ``supabase_auth.py``).

The client is stdlib-only (urllib), mirroring ``supabase_auth.py``:
no new dependency. ``urlopen`` is imported at module level so tests
can monkeypatch ``ap_invoice.storage.urlopen``.
"""

import json
import urllib.error
import urllib.request
from typing import Any
from urllib.request import Request, urlopen
from uuid import UUID

from ap_invoice.config import settings

SUPABASE_PREFIX = "supabase:"
_STORAGE_TIMEOUT_SECONDS = 30

MEDIA_TYPES: dict[str, str] = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".txt": "text/plain",
}


def media_type_for(ext: str) -> str:
    """Content type for an upload/download extension."""
    return MEDIA_TYPES.get(ext.lower(), "application/octet-stream")


def _http_not_found(exc: urllib.error.HTTPError) -> bool:
    """True when a Storage error means "object does not exist".

    Supabase Storage reports a missing object as HTTP 400 with a JSON
    body carrying ``statusCode: "404"`` (``error: "not_found"``, code
    ``"NoSuchKey"``) — a plain HTTP 404 means the same thing.
    """
    if exc.code == 404:
        return True
    if exc.code != 400:
        return False
    try:
        body = json.loads(exc.read().decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return False
    return isinstance(body, dict) and str(body.get("statusCode")) == "404"


class StorageError(Exception):
    """A Supabase Storage call failed (or the client is misconfigured)."""

    def __init__(self, message: str, *, not_found: bool = False) -> None:
        super().__init__(message)
        self.message = message
        self.not_found = not_found


def object_key(tenant_id: UUID, invoice_id: UUID, file_sha: str, ext: str) -> str:
    """Tenant-scoped bucket key for one invoice original."""
    return f"{tenant_id}/{invoice_id}/{file_sha}{ext.lower()}"


def supabase_storage_path(tenant_id: UUID, invoice_id: UUID, file_sha: str, ext: str) -> str:
    """The ``storage_path`` value stored for a bucket-backed original."""
    return SUPABASE_PREFIX + object_key(tenant_id, invoice_id, file_sha, ext)


def is_supabase_path(value: str) -> bool:
    """True when a stored path points at the bucket, not local disk."""
    return value.startswith(SUPABASE_PREFIX)


def key_from_storage_path(value: str) -> str:
    """Bucket key for a ``supabase:`` storage path (ValueError otherwise)."""
    if not is_supabase_path(value):
        raise ValueError(f"not a Supabase storage path: {value!r}")
    return value[len(SUPABASE_PREFIX) :]


class SupabaseStorage:
    """Minimal Supabase Storage client (upload / download / delete).

    Uses the service role key, which bypasses bucket RLS server-side —
    that is the point: the API, not the browser, owns the objects, and
    every access is gated by the API's own tenant checks. The bucket
    stays private; no signed or public URL is ever minted here.
    """

    def __init__(
        self,
        base_url: str,
        service_role_key: str,
        bucket: str,
        timeout: int = _STORAGE_TIMEOUT_SECONDS,
    ) -> None:
        if not service_role_key:
            raise StorageError("SUPABASE_SERVICE_ROLE_KEY is not configured.")
        self._base_url = base_url.rstrip("/")
        self._service_role_key = service_role_key
        self._bucket = bucket
        self._timeout = timeout

    @classmethod
    def from_settings(cls) -> "SupabaseStorage":
        """Client for the configured project/bucket (fail closed)."""
        return cls(
            settings.supabase_url,
            settings.supabase_service_role_key,
            settings.storage_bucket,
        )

    def _object_url(self, key: str) -> str:
        return f"{self._base_url}/storage/v1/object/{self._bucket}/{key}"

    def _request(self, method: str, key: str, data: bytes | None = None) -> Request:
        headers = {
            "apikey": self._service_role_key,
            "Authorization": f"Bearer {self._service_role_key}",
        }
        return Request(self._object_url(key), data=data, headers=headers, method=method)

    def upload(self, key: str, content: bytes, content_type: str) -> dict[str, Any]:
        """Store ``content`` at ``key``; fails (never silently reuses)
        when the object already exists or the call errors."""
        request = self._request("POST", key, data=content)
        request.add_header("Content-Type", content_type)
        request.add_header("x-upsert", "false")
        try:
            with urlopen(request, timeout=self._timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 409:
                raise StorageError(
                    f"Storage object already exists: {key}"
                ) from exc
            raise StorageError(
                f"Storage upload failed (HTTP {exc.code})."
            ) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise StorageError(f"Storage upload failed: {exc}.") from exc
        if not isinstance(body, dict):
            raise StorageError("Storage upload returned a malformed response.")
        return body

    def download(self, key: str) -> bytes:
        """Fetch the object bytes; a missing object is a not-found error."""
        try:
            with urlopen(
                self._request("GET", key), timeout=self._timeout
            ) as resp:
                return bytes(resp.read())
        except urllib.error.HTTPError as exc:
            if _http_not_found(exc):
                raise StorageError(
                    f"Storage object not found: {key}", not_found=True
                ) from exc
            raise StorageError(
                f"Storage download failed (HTTP {exc.code})."
            ) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise StorageError(f"Storage download failed: {exc}.") from exc

    def delete(self, key: str) -> None:
        """Delete the object; a missing object is already gone (no error)."""
        try:
            with urlopen(
                self._request("DELETE", key), timeout=self._timeout
            ) as resp:
                resp.read()
        except urllib.error.HTTPError as exc:
            if _http_not_found(exc):
                return
            raise StorageError(
                f"Storage delete failed (HTTP {exc.code})."
            ) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise StorageError(f"Storage delete failed: {exc}.") from exc
