"""Unit tests: Supabase Storage backend for invoice originals.

Local disk stays the default; the Supabase backend uploads the same
bytes to the private ``invoice-originals`` bucket under a tenant-scoped
key. Storage HTTP calls are mocked here (no real network in unit
tests); the live-bucket test lives in
``tests/integration/test_storage_supabase.py``.
"""

import io
import urllib.error
from typing import Self
from uuid import UUID

import pytest
from pydantic import ValidationError

from ap_invoice import storage
from ap_invoice.config import Settings
from ap_invoice.storage import StorageError, SupabaseStorage

TENANT = UUID("11111111-1111-4111-8111-111111111111")
INVOICE = UUID("99999999-9999-4999-8999-999999999999")
SHA = "a" * 64
BASE_URL = "https://aizmwpvdherbyuznpzur.supabase.co"
KEY = "service-role-key-for-tests-only"


class _FakeResponse:
    """Minimal urlopen response: context manager + read() + status."""

    def __init__(self, body: bytes = b"", status: int = 200) -> None:
        self._body = body
        self.status = status

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> bool:
        return False


def _http_error(url: str, code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, code, "error", None, io.BytesIO(b"{}"))


def _client() -> SupabaseStorage:
    return SupabaseStorage(BASE_URL, KEY, "invoice-originals")


# --- object keys ---------------------------------------------------------


def test_object_key_is_tenant_scoped():
    """The key carries tenant, invoice and file hash — no bare filename."""
    key = storage.object_key(TENANT, INVOICE, SHA, ".pdf")
    assert key == f"{TENANT}/{INVOICE}/{SHA}.pdf"


def test_supabase_path_marker_round_trip():
    """storage_path stores ``supabase:<key>``; the key comes back out."""
    path = storage.supabase_storage_path(TENANT, INVOICE, SHA, ".txt")
    assert storage.is_supabase_path(path)
    assert storage.key_from_storage_path(path) == f"{TENANT}/{INVOICE}/{SHA}.txt"
    assert not storage.is_supabase_path("/some/local/path.txt")
    with pytest.raises(ValueError, match="not a Supabase storage path"):
        storage.key_from_storage_path("/some/local/path.txt")


# --- upload --------------------------------------------------------------


def test_upload_posts_bytes_with_service_role_auth(monkeypatch):
    """Upload is a POST to the Storage object endpoint with the service
    role key as apikey + Bearer, x-upsert false, and the file bytes."""
    seen: list = []

    def _fake(request, timeout=None):
        seen.append(request)
        return _FakeResponse(b'{"Id": "1", "Key": "k"}', 200)

    monkeypatch.setattr(storage, "urlopen", _fake)
    _client().upload(f"{TENANT}/{INVOICE}/{SHA}.txt", b"fake invoice text", "text/plain")
    assert len(seen) == 1
    req = seen[0]
    assert req.full_url == (
        f"{BASE_URL}/storage/v1/object/invoice-originals/{TENANT}/{INVOICE}/{SHA}.txt"
    )
    assert req.get_method() == "POST"
    assert req.get_header("Apikey") == KEY
    assert req.get_header("Authorization") == f"Bearer {KEY}"
    assert req.get_header("X-upsert") == "false"
    assert req.get_header("Content-type") == "text/plain"
    assert req.data == b"fake invoice text"


def test_upload_conflict_is_a_storage_error(monkeypatch):
    """A 409 (object already exists) fails loudly — never silently reuse
    a stale object for a new invoice."""

    def _fake(request, timeout=None):
        raise _http_error(request.full_url, 409)

    monkeypatch.setattr(storage, "urlopen", _fake)
    with pytest.raises(StorageError, match="already exists"):
        _client().upload("k", b"x", "text/plain")


def test_upload_server_error_is_a_storage_error(monkeypatch):
    """Any non-2xx upload (here a 500) raises StorageError."""

    def _fake(request, timeout=None):
        raise _http_error(request.full_url, 500)

    monkeypatch.setattr(storage, "urlopen", _fake)
    with pytest.raises(StorageError, match="failed"):
        _client().upload("k", b"x", "text/plain")


def test_upload_without_service_role_key_fails_closed():
    """The client refuses to build without a key (no anonymous writes)."""
    with pytest.raises(StorageError, match="SUPABASE_SERVICE_ROLE_KEY"):
        SupabaseStorage(BASE_URL, "", "invoice-originals")


# --- download / delete ---------------------------------------------------


def test_download_returns_bytes(monkeypatch):
    def _fake(request, timeout=None):
        assert request.get_method() == "GET"
        return _FakeResponse(b"fake invoice text", 200)

    monkeypatch.setattr(storage, "urlopen", _fake)
    assert _client().download("k") == b"fake invoice text"


def test_download_missing_object_is_not_found(monkeypatch):
    """A 404 download is a not-found StorageError (the API maps it to
    the existing 404 download response)."""

    def _fake(request, timeout=None):
        raise _http_error(request.full_url, 404)

    monkeypatch.setattr(storage, "urlopen", _fake)
    with pytest.raises(StorageError) as exc:
        _client().download("k")
    assert exc.value.not_found


def test_download_missing_object_400_with_404_body_is_not_found(monkeypatch):
    """Supabase reports a missing object as HTTP 400 with a JSON body
    carrying statusCode "404" — that is still a not-found, not a
    generic failure (verified live 2026-11-15)."""

    body = (
        b'{"statusCode":"404","error":"not_found","message":"Object not found","code":"NoSuchKey"}'
    )

    def _fake(request, timeout=None):
        raise urllib.error.HTTPError(request.full_url, 400, "Bad Request", None, io.BytesIO(body))

    monkeypatch.setattr(storage, "urlopen", _fake)
    with pytest.raises(StorageError) as exc:
        _client().download("k")
    assert exc.value.not_found


def test_delete_tolerates_missing_object(monkeypatch):
    """Delete is best-effort cleanup: a 404 means already gone."""

    def _fake(request, timeout=None):
        assert request.get_method() == "DELETE"
        raise _http_error(request.full_url, 404)

    monkeypatch.setattr(storage, "urlopen", _fake)
    _client().delete("k")  # must not raise


def test_delete_missing_object_400_with_404_body_tolerated(monkeypatch):
    """Delete of a missing object also comes back HTTP 400 with the
    404 body — tolerated, like a plain 404."""

    body = (
        b'{"statusCode":"404","error":"not_found","message":"Object not found","code":"NoSuchKey"}'
    )

    def _fake(request, timeout=None):
        assert request.get_method() == "DELETE"
        raise urllib.error.HTTPError(request.full_url, 400, "Bad Request", None, io.BytesIO(body))

    monkeypatch.setattr(storage, "urlopen", _fake)
    _client().delete("k")  # must not raise


# --- config --------------------------------------------------------------


def test_local_backend_is_the_default(tmp_path, monkeypatch):
    """Dev/E2E behaviour is unchanged: local disk, no key needed.
    Isolated from the ambient .env (which sets STORAGE_BUCKET and
    the Supabase keys) so the asserted defaults are the code's own.
    The explicit database_url also satisfies the startup guard,
    which refuses a silent superuser default when no .env and no
    DATABASE_URL env var exist (CI has neither)."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    empty = tmp_path / "empty.env"
    empty.write_text("")
    settings = Settings(
        _env_file=empty,
        app_env="dev",
        database_url="postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test",
    )
    assert settings.storage_backend == "local"
    assert settings.storage_bucket == "invoice-originals"


def test_supabase_backend_requires_service_role_key(tmp_path, monkeypatch):
    """STORAGE_BACKEND=supabase without a key fails at startup, before
    serving a single request. Isolated from the ambient .env, which
    carries a real service role key — without isolation the key
    leaks in and the expected failure never happens."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)
    empty = tmp_path / "empty.env"
    empty.write_text("")
    with pytest.raises(ValidationError, match="SUPABASE_SERVICE_ROLE_KEY"):
        Settings(
            _env_file=empty,
            app_env="dev",
            # Explicit, so the startup guard (which refuses a silent
            # superuser default when no .env and no DATABASE_URL env
            # var exist — CI has neither) does not fire first and
            # mask the service-role error this test asserts on.
            database_url="postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test",
            storage_backend="supabase",
            supabase_url="https://test-ref.supabase.co",
        )


def test_supabase_backend_requires_real_project_url():
    """STORAGE_BACKEND=supabase pointing at the local placeholder URL
    fails at startup."""
    with pytest.raises(ValidationError, match="SUPABASE_URL must point at a real"):
        Settings(
            app_env="dev",
            storage_backend="supabase",
            supabase_service_role_key="k",
            supabase_url="http://127.0.0.1:54321",
        )


def test_supabase_backend_accepts_key_and_real_url():
    """A supabase backend with a key and a real project URL starts."""
    settings = Settings(
        app_env="dev",
        storage_backend="supabase",
        supabase_service_role_key="k",
        supabase_url="https://test-ref.supabase.co",
    )
    assert settings.storage_backend == "supabase"


def test_unknown_storage_backend_rejected():
    with pytest.raises(ValidationError, match="STORAGE_BACKEND must be"):
        Settings(app_env="dev", storage_backend="s3")
