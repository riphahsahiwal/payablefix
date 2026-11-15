"""Integration tests for structured JSON logging (Phase 3, item 3).

Verifies, through the real TestClient, that every request logs one
JSON line carrying the request_id from the response header, that error
lines carry the code without details, and that no line ever contains
a password, an email, a vendor name, a money value, or free-text
decision reasons.
"""

import io
import json
import logging

import pytest

from ap_invoice.logging import JsonFormatter
from ap_invoice.services import invoices as invoice_service
from tests.integration.conftest import (
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


@pytest.fixture()
def captured_logs():
    """Capture JSON log lines emitted through the root logger."""
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.addHandler(handler)
    try:
        yield stream
    finally:
        root.removeHandler(handler)


def _lines(stream) -> list[dict]:
    out = []
    for raw in stream.getvalue().splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            out.append(json.loads(raw))
        except json.JSONDecodeError:
            continue  # non-JSON lines (uvicorn etc.) are not our log
    return out


def test_request_log_line_carries_response_request_id(client, tokens, captured_logs):
    resp = client.get(
        "/api/v1/auth/me",
        headers={**auth_headers(tokens["clerk@demo.test"]), "X-Request-ID": "req_test123"},
    )
    assert resp.status_code == 200
    assert resp.headers["X-Request-ID"] == "req_test123"
    lines = [
        line
        for line in _lines(captured_logs)
        if line.get("event") == "http_request"
        and line.get("request_id") == "req_test123"
    ]
    assert lines, "no http_request log line for the request"
    line = lines[-1]
    assert line["method"] == "GET"
    assert line["path"] == "/api/v1/auth/me"
    assert line["status"] == 200
    assert "duration_ms" in line


def test_health_is_not_logged(client, captured_logs):
    resp = client.get("/health", headers={"X-Request-ID": "req_health1"})
    assert resp.status_code == 200
    lines = [
        line
        for line in _lines(captured_logs)
        if line.get("request_id") == "req_health1"
    ]
    assert lines == []


def test_failed_login_logs_code_without_password_or_email(client, captured_logs):
    # No `tokens` fixture here: it spends the 5/60s per-IP login budget,
    # and this login must reach the credential check, not the limiter.
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "clerk@demo.test", "password": "WrongPass-987"},
        headers={"X-Request-ID": "req_login1"},
    )
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"
    lines = _lines(captured_logs)
    error_lines = [
        line
        for line in lines
        if line.get("event") == "api_error"
        and line.get("request_id") == "req_login1"
    ]
    assert error_lines, "no api_error log line for the failed login"
    assert error_lines[-1]["code"] == "UNAUTHENTICATED"
    assert error_lines[-1]["status"] == 401
    blob = "\n".join(json.dumps(line) for line in lines)
    assert "WrongPass-987" not in blob
    assert "clerk@demo.test" not in blob


def test_upload_logs_ids_only(client, tokens, captured_logs):
    content = b"Vendor: ZebraCorp Ltd\nInvoice: ZB-1\nTotal: 9876.54\n"
    resp = upload_invoice(
        client, tokens["clerk@demo.test"], content=content, filename="zb-1.txt"
    )
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    lines = [
        line
        for line in _lines(captured_logs)
        if line.get("event") == "invoice_uploaded"
    ]
    assert lines, "no invoice_uploaded log line"
    line = lines[-1]
    assert line["invoice_id"] == invoice_id
    assert line["file_bytes"] == len(content)
    blob = "\n".join(json.dumps(line) for line in _lines(captured_logs))
    assert "ZebraCorp" not in blob
    assert "9876.54" not in blob


def test_decision_logs_decision_not_reason(client, tokens, monkeypatch, captured_logs):
    # One price-fault invoice: an open exception inside the approver's
    # limit (same setup as test_concurrency._upload_exception).
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150"),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["clerk@demo.test"]),
    ).json()["items"]
    exception_id = next(e["id"] for e in exc_list if e["invoice_id"] == invoice_id)
    reason = "Approved after phoning the vendor about the short delivery"
    resp = client.post(
        f"/api/v1/exceptions/{exception_id}/decision",
        json={"decision": "approve", "reason": reason},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "log-test-1",
        },
    )
    assert resp.status_code == 200, resp.text
    lines = [
        line
        for line in _lines(captured_logs)
        if line.get("event") == "exception_decided"
    ]
    assert lines, "no exception_decided log line"
    line = lines[-1]
    assert line["exception_id"] == exception_id
    assert line["decision"] == "approve"
    blob = "\n".join(json.dumps(line) for line in _lines(captured_logs))
    assert reason not in blob
    assert "phoning the vendor" not in blob
