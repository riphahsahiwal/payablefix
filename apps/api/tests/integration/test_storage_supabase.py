"""Integration tests: Supabase Storage backend for invoice originals.

The mocked-client tests run in the normal suite (no real network).
The live test at the bottom runs the local API against the REAL hosted
bucket and is skipped unless ``PAYABLEFIX_LIVE_STORAGE_TEST=1`` with
``SUPABASE_SERVICE_ROLE_KEY`` set in the environment — see
``_bootstrap-logs/tmp/run-live-storage-test.py`` (one-off runner, not
committed), which fetches the key transiently via the Management API.
"""

import hashlib
import os
import urllib.error
import urllib.request
from typing import ClassVar

import psycopg
import pytest

from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import invoices as invoice_service
from ap_invoice.storage import StorageError, SupabaseStorage

from .conftest import (
    ADMIN,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)

LIVE_SUPABASE_URL = "https://aizmwpvdherbyuznpzur.supabase.co"
LIVE_BUCKET = "invoice-originals"
LIVE_ENABLED = os.environ.get("PAYABLEFIX_LIVE_STORAGE_TEST") == "1"


class _FakeStorage:
    """In-memory bucket: one shared store across client instances,
    like the real bucket (every from_settings() is a fresh client
    onto the same objects)."""

    objects: ClassVar[dict[str, bytes]] = {}

    @classmethod
    def from_settings(cls) -> "_FakeStorage":
        return cls()

    @classmethod
    def reset(cls) -> None:
        cls.objects.clear()

    def upload(self, key: str, content: bytes, content_type: str) -> dict:
        if key in type(self).objects:
            raise StorageError(f"Storage object already exists: {key}")
        type(self).objects[key] = content
        return {"Id": "1", "Key": key}

    def download(self, key: str) -> bytes:
        try:
            return type(self).objects[key]
        except KeyError:
            raise StorageError(
                f"Storage object not found: {key}", not_found=True
            ) from None

    def delete(self, key: str) -> None:
        type(self).objects.pop(key, None)


class _FailingStorage(_FakeStorage):
    """Bucket that always fails the upload (outage simulation)."""

    def upload(self, key: str, content: bytes, content_type: str) -> dict:
        raise StorageError("Storage upload failed (HTTP 500).")


def _enable_supabase_backend(monkeypatch, fake_cls):
    """Point the app at the Supabase backend backed by ``fake_cls``."""
    monkeypatch.setattr(settings, "storage_backend", "supabase")
    monkeypatch.setattr(settings, "supabase_url", "https://test-ref.supabase.co")
    monkeypatch.setattr(settings, "supabase_service_role_key", "test-key")
    monkeypatch.setattr(invoice_service, "SupabaseStorage", fake_cls)
    import ap_invoice.api.invoices as api_invoices

    monkeypatch.setattr(api_invoices, "SupabaseStorage", fake_cls)


def _invoice_row(invoice_id):
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT storage_path, file_sha256 FROM public.invoices WHERE id = %s",
                (invoice_id,),
            )
            return cur.fetchone()


def _delete_invoice_rows(invoice_id):
    """Delete an invoice and its children as the superuser.

    The app role may DELETE only invoice_lines / exceptions /
    match_results (migration 20261115130000), so cleaning up
    extraction_runs, erp_postings and the invoice row itself needs
    the superuser DSN. Child rows first — all FKs are ON DELETE
    RESTRICT.
    """
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        for table in (
            "invoice_lines",
            "match_results",
            "exceptions",
            "extraction_runs",
            "erp_postings",
        ):
            cur.execute(
                f"DELETE FROM public.{table} WHERE invoice_id = %s",
                (invoice_id,),
            )
        cur.execute("DELETE FROM public.invoices WHERE id = %s", (invoice_id,))


def test_supabase_upload_stores_marker_and_downloads_bytes(
    client, tokens, monkeypatch, tmp_path
):
    """Upload with the Supabase backend: the row stores
    ``supabase:<tenant>/<invoice>/<sha>.txt``, the fake bucket holds
    the exact bytes, the local file is still written (extraction
    source), and the API download returns byte-identical content."""
    _FakeStorage.reset()
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    _enable_supabase_backend(monkeypatch, _FakeStorage)
    content = b"fake invoice text"
    resp = upload_invoice(client, tokens["clerk@demo.test"], content=content)
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    row = _invoice_row(invoice_id)
    assert row is not None
    key = f"{DEMO_TENANT}/{invoice_id}/{row['file_sha256']}.txt"
    assert row["storage_path"] == f"supabase:{key}"
    assert _FakeStorage.objects[key] == content
    # Extraction still ran off the local copy.
    assert (tmp_path / "storage" / f"{row['file_sha256']}.txt").is_file()
    dl = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert dl.status_code == 200
    assert dl.content == content
    assert dl.headers["content-type"].startswith("text/plain")


def test_supabase_upload_failure_leaves_no_invoice_and_audits(
    client, tokens, monkeypatch
):
    """A bucket failure aborts the whole upload: 502, no invoice row,
    and one ``invoice_upload_failed`` audit event recording the sha."""
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    _enable_supabase_backend(monkeypatch, _FailingStorage)
    content = b"fake invoice text"
    resp = upload_invoice(client, tokens["clerk@demo.test"], content=content)
    assert resp.status_code == 502, resp.text
    assert resp.json()["error"]["code"] == "STORAGE_UPLOAD_FAILED"
    sha = hashlib.sha256(content).hexdigest()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) AS n FROM public.invoices WHERE file_sha256 = %s",
                (sha,),
            )
            assert cur.fetchone()["n"] == 0
            cur.execute(
                "SELECT event_type, entity_type, payload FROM public.audit_events"
                " WHERE event_type = 'invoice_upload_failed'",
            )
            events = cur.fetchall()
    assert len(events) == 1
    assert events[0]["entity_type"] == "invoice"
    assert events[0]["payload"]["file_sha256"] == sha


def test_supabase_download_missing_object_404(client, tokens, monkeypatch):
    """An invoice whose bucket object is gone downloads as 404 (the
    row exists; the original does not)."""
    _FakeStorage.reset()
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    _enable_supabase_backend(monkeypatch, _FakeStorage)
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    row = _invoice_row(invoice_id)
    key = row["storage_path"][len("supabase:") :]
    _FakeStorage.from_settings().delete(key)
    dl = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert dl.status_code == 404
    assert dl.json()["error"]["code"] == "NOT_FOUND"


def test_supabase_download_other_tenant_404(client, tokens, monkeypatch):
    """Tenant scoping holds for bucket-backed files: another tenant's
    user gets 404 on the download, same as for local files."""
    _FakeStorage.reset()
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    _enable_supabase_backend(monkeypatch, _FakeStorage)
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    # The other tenant's user (membership in the other tenant only).
    dl = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["other@demo.test"]),
    )
    assert dl.status_code == 404


# --- live hosted-bucket test (skipped in the normal suite) -------------


@pytest.mark.skipif(
    not LIVE_ENABLED,
    reason="live hosted-bucket test; run via run-live-storage-test.py",
)
def test_live_supabase_upload_download(client, tokens, monkeypatch):
    """End to end against the REAL hosted bucket: upload through the
    local API, verify the object exists in the bucket, download
    through the API endpoint byte-identical, confirm the public URL
    does not serve it, confirm a tenant-B user cannot download tenant
    A's file, then delete the object and confirm it is gone from the
    bucket and the API download is 404 — then delete the invoice rows.
    The API has no delete endpoint, so the deletion here is a direct
    bucket delete with the service role key (the same call the API
    would make); the checks are what the bucket and the endpoint do
    after it."""
    service_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    assert service_key, "SUPABASE_SERVICE_ROLE_KEY must be set for the live test"
    monkeypatch.setattr(settings, "storage_backend", "supabase")
    monkeypatch.setattr(settings, "supabase_url", LIVE_SUPABASE_URL)
    monkeypatch.setattr(settings, "supabase_service_role_key", service_key)
    monkeypatch.setattr(settings, "storage_bucket", LIVE_BUCKET)
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    content = b"fake invoice text"
    resp = upload_invoice(client, tokens["clerk@demo.test"], content=content)
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    row = _invoice_row(invoice_id)
    assert row is not None and row["storage_path"].startswith("supabase:")
    key = row["storage_path"][len("supabase:") :]
    live = SupabaseStorage(LIVE_SUPABASE_URL, service_key, LIVE_BUCKET)
    try:
        # 1. The object exists in the real bucket, byte-identical.
        assert live.download(key) == content
        # 2. The public URL must NOT serve a private-bucket object.
        public_url = f"{LIVE_SUPABASE_URL}/storage/v1/object/public/{LIVE_BUCKET}/{key}"
        try:
            urllib.request.urlopen(public_url, timeout=30)
        except urllib.error.HTTPError as exc:
            assert exc.code in (400, 401, 403, 404), exc.code
        else:  # pragma: no cover - the bucket must stay private
            raise AssertionError("public URL served a private object")
        # 3. Download through the API endpoint is byte-identical (md5).
        dl = client.get(
            f"/api/v1/invoices/{invoice_id}/file",
            headers=auth_headers(tokens["clerk@demo.test"]),
        )
        assert dl.status_code == 200, dl.text
        assert dl.content == content
        assert hashlib.md5(dl.content).hexdigest() == hashlib.md5(content).hexdigest()
        # 4. Cross-tenant: a tenant-B user (other@demo.test, member of
        # the other tenant only) must NOT get tenant A's file — 403 or
        # 404, never the bytes.
        dl_other = client.get(
            f"/api/v1/invoices/{invoice_id}/file",
            headers=auth_headers(tokens["other@demo.test"]),
        )
        print(f"cross-tenant download status: {dl_other.status_code}")
        assert dl_other.status_code in (403, 404), dl_other.status_code
        assert dl_other.content != content
        # 5. Deletion: direct bucket delete (the API has no delete
        # endpoint), then the object must be gone from the bucket and
        # the API download must be 404.
        live.delete(key)
        with pytest.raises(StorageError) as excinfo:
            live.download(key)
        assert excinfo.value.not_found
        dl_gone = client.get(
            f"/api/v1/invoices/{invoice_id}/file",
            headers=auth_headers(tokens["clerk@demo.test"]),
        )
        assert dl_gone.status_code == 404, dl_gone.text
    finally:
        # Clean up: the bucket object (already deleted above; delete
        # tolerates a missing object) and the invoice rows.
        live.delete(key)
        _delete_invoice_rows(invoice_id)
