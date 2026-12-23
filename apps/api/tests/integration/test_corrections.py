"""Integration tests: the complete correction interface.

Correcting the PO number, line prices, quantities and header fields
re-runs the deterministic match; every change lands in the audit
trail with its old → new value; posted/rejected invoices are terminal.
Extraction is monkeypatched (the Document AI module owns the real
extractor); everything else is the real service + real database.
"""

import psycopg

from ap_invoice.services import invoices as invoice_service

from .conftest import (
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _upload(client, tokens, monkeypatch, **kwargs):
    """Upload one invoice with the given extraction overrides."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(**kwargs),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    return resp.json()["id"]


def _audit_changes(invoice_id: str) -> list[dict]:
    """Payloads of the invoice_fields_updated events for this invoice."""
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT payload FROM public.audit_events"
            " WHERE tenant_id = %s AND entity_id = %s"
            " AND event_type = 'invoice_fields_updated' ORDER BY id",
            (str(DEMO_TENANT), invoice_id),
        )
        return [row[0] for row in cur.fetchall()]


def test_rematch_preserves_uncertainty_until_actual_fields_are_reviewed(
    client, tokens, monkeypatch
):
    make_master_data(price="1000", qty="100")
    data = extraction_dict(qty="10")
    data["field_confidence"] = {"tax_total": 0.5, "lines.1.qty": 0.3}
    monkeypatch.setattr(invoice_service, "_extract_file", lambda path, ext: data)
    uploaded = upload_invoice(client, tokens["clerk@demo.test"])
    url = f"/api/v1/invoices/{uploaded.json()['id']}"
    headers = auth_headers(tokens["clerk@demo.test"])

    def review_fields(detail):
        return {
            e["evidence"]["field"]
            for e in detail["exceptions"]
            if e["reason_code"] == "LOW_CONFIDENCE_FIELD"
        }

    assert review_fields(client.get(url, headers=headers).json()) == {"tax_total", "lines.1.qty"}
    assert review_fields(client.post(url + "/rematch", headers=headers).json()) == {
        "tax_total",
        "lines.1.qty",
    }
    header = client.patch(url + "/fields", headers=headers, json={"tax_total": data["tax_total"]})
    assert review_fields(header.json()) == {"lines.1.qty"}
    checked = client.patch(url + "/fields", headers=headers, json={"lines": data["lines"]})
    assert checked.json()["status"] == "matched"
    assert client.post(url + "/rematch", headers=headers).json()["status"] == "matched"


def _approve_and_post(client, tokens, invoice_id: str) -> None:
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()["items"]
    for i, e in enumerate([e for e in exc_list if e["invoice_id"] == invoice_id]):
        decide = client.post(
            f"/api/v1/exceptions/{e['id']}/decision",
            json={"decision": "approve", "reason": "Agreed."},
            headers={
                **auth_headers(tokens["approver@demo.test"]),
                "Idempotency-Key": f"corr-dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text
    post = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "corr-post-1",
        },
    )
    assert post.status_code == 200, post.text
    assert post.json()["status"] == "posted"


def test_correct_po_number_clears_po_not_found(client, tokens, monkeypatch):
    """A misread PO (the common OCR failure) is fixable in the UI.

    Upload with PO-NOPE → PO_NOT_FOUND exception; correct the PO
    number to PO-1 → matched, exception gone, audit shows old → new.
    """
    invoice_id = _upload(client, tokens, monkeypatch, po_number="PO-NOPE")
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    ).json()
    assert detail["status"] == "exception"
    assert any(e["reason_code"] == "PO_NOT_FOUND" for e in detail["exceptions"]), detail[
        "exceptions"
    ]
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"po_number": "PO-1"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    assert patch.json()["status"] == "matched"
    assert patch.json()["match"]["outcome"] == "clear"
    assert patch.json()["exceptions"] == []
    assert patch.json()["po_number"] == "PO-1"
    changes = _audit_changes(invoice_id)
    assert len(changes) == 1
    po_change = next(c for c in changes[0]["changes"] if c["field"] == "po_number")
    assert po_change["old"] == "PO-NOPE"
    assert po_change["new"] == "PO-1"


def test_correct_line_price_clears_price_exception(client, tokens, monkeypatch):
    """Correcting a line's unit price to the PO rate clears the invoice,
    and the audit trail records the line change."""
    invoice_id = _upload(client, tokens, monkeypatch, unit_price="1150")
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={
            "subtotal": "100000.0000",
            "tax_total": "18000.0000",
            "total": "118000.0000",
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "1000",
                    "amount": "100000.0000",
                }
            ],
        },
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    assert patch.json()["status"] == "matched"
    assert patch.json()["exceptions"] == []
    changes = _audit_changes(invoice_id)[0]["changes"]
    price_change = next(c for c in changes if c["field"] == "lines[1].unit_price")
    assert price_change["old"] == "1150"
    assert price_change["new"] == "1000"


def test_correct_quantity_re_evaluates_grn(client, tokens, monkeypatch):
    """Lowering a line quantity below the received quantity clears a
    QTY_EXCEEDS_GRN exception (re-evaluation after correction)."""
    invoice_id = _upload(client, tokens, monkeypatch, qty="150")
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    ).json()
    assert any(e["reason_code"] == "QTY_EXCEEDS_GRN" for e in detail["exceptions"]), detail[
        "exceptions"
    ]
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={
            "subtotal": "100000.0000",
            "tax_total": "18000.0000",
            "total": "118000.0000",
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "1000",
                    "amount": "100000.0000",
                }
            ],
        },
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    assert patch.json()["status"] == "matched"
    assert patch.json()["exceptions"] == []


def test_correct_posted_invoice_rejected(client, tokens, monkeypatch):
    """A posted invoice is terminal: corrections are refused with 409."""
    invoice_id = _upload(client, tokens, monkeypatch, unit_price="1150")
    _approve_and_post(client, tokens, invoice_id)
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"total": "1.0000"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 409
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"


def test_correct_negative_quantity_rejected(client, tokens, monkeypatch):
    """A negative line quantity is a validation error, not a match input."""
    invoice_id = _upload(client, tokens, monkeypatch)
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "-5",
                    "unit_price": "1000",
                    "amount": "-5000.0000",
                }
            ]
        },
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 400
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"


def test_unchanged_fields_not_audited_as_changes(client, tokens, monkeypatch):
    """Re-saving the same values writes the event but no change rows:
    the audit trail shows what actually changed, not what was opened."""
    invoice_id = _upload(client, tokens, monkeypatch)
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"invoice_number": "INV-1", "currency": "PKR"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    changes = _audit_changes(invoice_id)
    assert len(changes) == 1
    assert changes[0]["changes"] == []
