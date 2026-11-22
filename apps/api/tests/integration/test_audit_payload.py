"""Integration tests: audit-payload completeness (C-16 / B-08).

The `exception_decided` payload carried only decision/reason/
invoice_id/approval_id — in a dispute the trail could not answer
"what amount was approved, in what currency, under whose limit, at
that moment". The `invoice_posted` payload likewise omitted the
posted total/currency. Both now carry the decision/posting-time
figures. Backfill is impossible for the 6 hosted approvals already
recorded — noted, not attempted.
"""

import psycopg

from ap_invoice.services import invoices as invoice_service

from .conftest import (
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _payload(event_type: str, entity_id: str) -> dict:
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT payload FROM public.audit_events"
            " WHERE event_type = %s AND entity_id = %s"
            " ORDER BY id DESC LIMIT 1",
            (event_type, entity_id),
        )
        row = cur.fetchone()
        assert row is not None, f"no {event_type} event for {entity_id}"
        return dict(row[0])  # plain psycopg cursor: tuple rows


def _upload_exception(client, tokens, monkeypatch):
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
    exc = next(e for e in exc_list if e["invoice_id"] == invoice_id)
    return invoice_id, exc["id"]


def test_exception_decided_payload_carries_total_currency_limit(
    client, tokens, monkeypatch
):
    invoice_id, exc_id = _upload_exception(client, tokens, monkeypatch)
    invoice = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()
    decide = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "c16-approve-1",
        },
    )
    assert decide.status_code == 200, decide.text
    payload = _payload("exception_decided", exc_id)
    assert payload["decision"] == "approve"
    assert payload["invoice_total"] == invoice["total"]
    assert payload["invoice_currency"] == invoice["currency"] == "PKR"
    assert payload["approval_limit"] == "500000.0000"


def test_exception_rejected_payload_carries_total_currency(
    client, tokens, monkeypatch
):
    invoice_id, exc_id = _upload_exception(client, tokens, monkeypatch)
    invoice = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()
    decide = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "reject", "reason": "Wrong price."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "c16-reject-1",
        },
    )
    assert decide.status_code == 200, decide.text
    payload = _payload("exception_decided", exc_id)
    assert payload["decision"] == "reject"
    assert payload["invoice_total"] == invoice["total"]
    assert payload["invoice_currency"] == "PKR"


def test_invoice_posted_payload_carries_total_currency(
    client, tokens, monkeypatch
):
    invoice_id, _exc_id = _upload_exception(client, tokens, monkeypatch)
    # A price-1150 upload raises two exceptions (PO + contract legs);
    # approve every open exception so the invoice reaches 'approved'.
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
                "Idempotency-Key": f"c16-post-dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text
    invoice = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()
    post = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "c16-post-1",
        },
    )
    assert post.status_code == 200, post.text
    payload = _payload("invoice_posted", invoice_id)
    assert payload["invoice_total"] == invoice["total"]
    assert payload["invoice_currency"] == "PKR"
    assert payload["draft_id"] == post.json()["draft_id"]
