"""Integration tests: audit logging for downloads, exports, failed
logins (C-06).

Invoice data could leave the system (file download, CSV export)
with no trace, and failed-login patterns were invisible in the
audit trail. Now: `invoice_downloaded` (invoice id, actor — no file
content, no filename), `invoices_exported` (row count, actor),
`login_failed` (email SHA-256 + actor id when the user is known, IP
— never the password or the raw email). A failed login for an
UNKNOWN email writes no event: there is no tenant to scope it to
(audit_events.tenant_id is NOT NULL and the chain is per-tenant);
the server error log still records the 401.
"""

import hashlib
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from ap_invoice.main import app
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _events(event_type: str) -> list[dict]:
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT entity_id, actor_id, payload FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = %s ORDER BY id",
            (DEMO_TENANT, event_type),
        )
        return [
            {"entity_id": str(r[0]), "actor_id": str(r[1]) if r[1] else None,
             "payload": dict(r[2])}
            for r in cur.fetchall()
        ]


def _upload(client, tokens, monkeypatch) -> str:
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150"),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    return resp.json()["id"]


def test_download_writes_invoice_downloaded(client, tokens, monkeypatch):
    invoice_id = _upload(client, tokens, monkeypatch)
    resp = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    events = _events("invoice_downloaded")
    assert len(events) == 1
    assert events[0]["entity_id"] == invoice_id
    assert events[0]["payload"] == {"invoice_id": invoice_id}
    assert "filename" not in events[0]["payload"]
    assert "content" not in events[0]["payload"]


def test_download_404_writes_no_event(client, tokens):
    resp = client.get(
        f"/api/v1/invoices/{uuid4()}/file",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 404
    assert _events("invoice_downloaded") == []


def test_export_writes_invoices_exported(client, tokens, monkeypatch):
    _upload(client, tokens, monkeypatch)
    resp = client.get(
        "/api/v1/invoices/export?format=csv",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    events = _events("invoices_exported")
    assert len(events) == 1
    assert events[0]["payload"]["row_count"] == 1
    assert events[0]["payload"]["format"] == "csv"


def test_export_empty_writes_zero_row_event(client, tokens):
    resp = client.get(
        "/api/v1/invoices/export?format=csv",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    events = _events("invoices_exported")
    assert len(events) == 1
    assert events[0]["payload"]["row_count"] == 0


def test_failed_login_known_user_writes_event(client, tokens):
    email = "approver@demo.test"
    # Distinct X-Forwarded-For: the tokens fixture already spent the
    # 5/60s per-IP login budget for the default test IP.
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "wrong-password"},
        headers={"X-Forwarded-For": "203.0.113.11"},
    )
    assert resp.status_code == 401, resp.text
    events = _events("login_failed")
    assert len(events) == 1
    assert events[0]["payload"]["email_sha256"] == hashlib.sha256(
        email.encode()
    ).hexdigest()
    assert "email" not in events[0]["payload"]
    assert "password" not in events[0]["payload"]
    assert events[0]["payload"]["reason"] == "bad_password"


def test_failed_login_unknown_user_writes_no_event(client, tokens):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.test", "password": "wrong-password"},
        headers={"X-Forwarded-For": "203.0.113.12"},
    )
    assert resp.status_code == 401, resp.text
    assert _events("login_failed") == []


def test_concurrent_downloads_chain_intact(client, tokens, monkeypatch):
    invoice_id = _upload(client, tokens, monkeypatch)

    def attempt() -> int:
        with TestClient(app, raise_server_exceptions=False) as c:
            resp = c.get(
                f"/api/v1/invoices/{invoice_id}/file",
                headers=auth_headers(tokens["clerk@demo.test"]),
            )
            return resp.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(lambda _: attempt(), range(2)))
    assert codes == [200, 200], codes
    assert len(_events("invoice_downloaded")) == 2
    verify = client.post(
        "/api/v1/audit/verify",
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert verify.status_code == 200
    assert verify.json()["intact"] is True
    assert verify.json()["first_broken_id"] is None
