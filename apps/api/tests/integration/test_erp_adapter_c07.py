"""Integration tests: ERP adapter reconcile + timeouts (C-07 remainder).

Mock-side failure recording is done; what remained was the adapter
interface half: `get_draft_status` (reconcile before retrying an
unknown outcome), `health_check`, and adapter timeout config. The
mock answers `get_draft_status` from its own `erp_postings` store
(a real adapter must ask the provider); the timeouts are config
the mock ignores (it makes no network call) and a real adapter
must honor. What ONLY a real adapter can do is recorded in
docs/erp/ADAPTER_CONTRACT.md, not faked here.
"""

import psycopg
from psycopg.rows import dict_row

from ap_invoice.config import settings
from ap_invoice.integrations import erp
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _post_draft_via_api(client, tokens, monkeypatch) -> str:
    """Approve + post one invoice; return the draft_id."""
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
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()["items"]
    for i, e in enumerate(
        [e for e in exc_list if e["invoice_id"] == invoice_id]
    ):
        decide = client.post(
            f"/api/v1/exceptions/{e['id']}/decision",
            json={"decision": "approve", "reason": "Agreed."},
            headers={
                **auth_headers(tokens["approver@demo.test"]),
                "Idempotency-Key": f"c07-dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text
    post = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "c07-post-1",
        },
    )
    assert post.status_code == 200, post.text
    return post.json()["draft_id"]


def test_get_draft_status_reports_posted_draft(client, tokens, monkeypatch):
    draft_id = _post_draft_via_api(client, tokens, monkeypatch)
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:
        status = erp.get_draft_status(conn, DEMO_TENANT, draft_id)
    assert status is not None
    assert status["draft_id"] == draft_id
    assert status["status"] == "posted"
    assert status["adapter"] == "mock"


def test_get_draft_status_unknown_draft_returns_none(client, tokens):
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:
        assert erp.get_draft_status(conn, DEMO_TENANT, "MOCK-DOESNOTEXIST") is None


def test_health_check_reports_ok(client, tokens):
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:
        health = erp.health_check(conn)
    assert health == {"adapter": "mock", "ok": True}


def test_adapter_timeout_defaults():
    # Contract §5 proposed defaults: connect 5 s, read 30 s.
    assert settings.erp_connect_timeout_seconds == 5.0
    assert settings.erp_read_timeout_seconds == 30.0
