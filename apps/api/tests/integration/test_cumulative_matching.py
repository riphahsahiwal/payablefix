"""Integration tests: cumulative PO/GRN matching across invoices.

Several invoices against the same PO line must not together exceed
what was received. The first invoice consumes quantity; the second is
checked against the remainder; rejecting the first releases its
quantity on re-match. Extraction is monkeypatched; everything else is
the real service + real database.
"""

from ap_invoice.services import invoices as invoice_service

from .conftest import (
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _upload(client, tokens, monkeypatch, number: str, qty: str, price: str = "1000"):
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(qty=qty, unit_price=price, invoice_number=number),
    )
    resp = upload_invoice(
        client,
        tokens["clerk@demo.test"],
        content=f"invoice {number}".encode(),
        filename=f"{number}.txt",
    )
    assert resp.status_code == 202, resp.text
    return resp.json()["id"]


def _detail(client, tokens, invoice_id: str) -> dict:
    return client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    ).json()


def _reason_codes(detail: dict) -> list[str]:
    return [e["reason_code"] for e in detail.get("exceptions", [])]


def test_split_overbill_reaches_approver_queue_once(client, tokens, monkeypatch):
    make_master_data(price="1000", qty="100")
    extraction = extraction_dict(qty="120", invoice_number="INV-SPLIT")
    line = extraction_dict(qty="60")["lines"][0]
    extraction["lines"] = [line, {**line, "line_no": 2}]
    monkeypatch.setattr(invoice_service, "_extract_file", lambda path, ext: extraction)
    upload = upload_invoice(client, tokens["clerk@demo.test"])
    assert upload.status_code == 202, upload.text
    detail = _detail(client, tokens, upload.json()["id"])
    assert detail["status"] == "exception"
    assert _reason_codes(detail) == ["QTY_EXCEEDS_GRN"]
    finding = detail["exceptions"][0]
    assert finding["evidence"]["invoice_lines"] == [1, 2]
    assert finding["evidence"]["cumulative_qty"] == "120"
    queue = client.get(
        "/api/v1/exceptions", headers=auth_headers(tokens["approver@demo.test"])
    ).json()["items"]
    assert [item["id"] for item in queue] == [finding["id"]]


def test_duplicate_number_variations_require_date_and_amount(client, tokens, monkeypatch):
    make_master_data(price="1000", qty="100")
    first = _upload(client, tokens, monkeypatch, "INV-2107", "10")
    second = _upload(client, tokens, monkeypatch, "inv2107", "10")
    detail = _detail(client, tokens, second)
    assert _reason_codes(detail) == ["DUPLICATE_INVOICE"]
    assert detail["exceptions"][0]["evidence"]["candidates"][0]["id"] == first
    unrelated = _upload(client, tokens, monkeypatch, "INV-2108", "10")
    assert _detail(client, tokens, unrelated)["status"] == "matched"
    changed = _upload(client, tokens, monkeypatch, "INV_2107", "11")
    assert _detail(client, tokens, changed)["status"] == "matched"
    data = extraction_dict(invoice_number="INV.2107", qty="10")
    data["invoice_date"] = "2026-11-03"
    monkeypatch.setattr(invoice_service, "_extract_file", lambda path, ext: data)
    upload = upload_invoice(client, tokens["clerk@demo.test"], content=b"different date")
    assert upload.json()["status"] == "matched"


def test_second_invoice_over_consumed_po_flagged(client, tokens, monkeypatch):
    """60 received-invoiced + 60 more = 120 > 100 received: the second
    invoice is an exception, with the prior quantity in evidence."""
    make_master_data(price="1000", qty="100")
    first = _upload(client, tokens, monkeypatch, "INV-A", "60")
    assert _detail(client, tokens, first)["status"] == "matched"
    second = _upload(client, tokens, monkeypatch, "INV-B", "60")
    detail = _detail(client, tokens, second)
    assert detail["status"] == "exception"
    assert "QTY_EXCEEDS_GRN" in _reason_codes(detail)
    finding = next(e for e in detail["exceptions"] if e["reason_code"] == "QTY_EXCEEDS_GRN")
    assert finding["evidence"]["prior_invoiced_qty"] == "60"
    assert finding["evidence"]["cumulative_qty"] == "120"
    assert finding["evidence"]["qty_received"] == "100"


def test_simultaneous_uploads_cannot_both_consume_the_same_units(client, tokens, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    make_master_data(price="1000", qty="100")
    barrier = Barrier(2, timeout=15)

    def extract(path, ext):
        n = barrier.wait()
        return extraction_dict(qty="60", invoice_number=f"INV-C{n}")

    monkeypatch.setattr(invoice_service, "_extract_file", extract)

    def submit(index):
        response = upload_invoice(
            client, tokens["clerk@demo.test"], content=f"file {index}".encode()
        )
        assert response.status_code == 202, response.text
        return response.json()["id"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = list(pool.map(submit, range(2)))
    results = [_detail(client, tokens, invoice_id) for invoice_id in ids]
    assert sorted(item["status"] for item in results) == ["exception", "matched"]
    assert [c for item in results for c in _reason_codes(item)] == ["QTY_EXCEEDS_GRN"]


def test_second_invoice_within_remaining_qty_clears(client, tokens, monkeypatch):
    """60 invoiced + 40 more = exactly 100 received: both clear."""
    make_master_data(price="1000", qty="100")
    first = _upload(client, tokens, monkeypatch, "INV-A", "60")
    assert _detail(client, tokens, first)["status"] == "matched"
    second = _upload(client, tokens, monkeypatch, "INV-B", "40")
    assert _detail(client, tokens, second)["status"] == "matched"
    assert _detail(client, tokens, second)["exceptions"] == []


def test_rejecting_first_invoice_releases_quantity(client, tokens, monkeypatch):
    """An open exception still reserves quantity (it may be approved),
    but once it is rejected a re-match of the second invoice clears."""
    make_master_data(price="1000", qty="100")
    first = _upload(client, tokens, monkeypatch, "INV-A", "60", price="1150")
    assert _detail(client, tokens, first)["status"] == "exception"
    second = _upload(client, tokens, monkeypatch, "INV-B", "60")
    assert "QTY_EXCEEDS_GRN" in _reason_codes(_detail(client, tokens, second))
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()["items"]
    for i, e in enumerate([e for e in exc_list if e["invoice_id"] == first]):
        decide = client.post(
            f"/api/v1/exceptions/{e['id']}/decision",
            json={"decision": "reject", "reason": "Price not agreed."},
            headers={
                **auth_headers(tokens["approver@demo.test"]),
                "Idempotency-Key": f"cum-rej-{i}",
            },
        )
        assert decide.status_code == 200, decide.text
    assert _detail(client, tokens, first)["status"] == "rejected"
    rematch = client.post(
        f"/api/v1/invoices/{second}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert rematch.status_code == 200, rematch.text
    assert rematch.json()["status"] == "matched"
    assert rematch.json()["exceptions"] == []


def test_cumulative_qty_within_tolerance_clears(client, tokens, monkeypatch):
    """The 2% quantity tolerance applies to the cumulative quantity:
    60 invoiced + 42 more = 102 against 100 received is within
    tolerance, so the second invoice clears; 43 would flag."""
    make_master_data(price="1000", qty="100")
    first = _upload(client, tokens, monkeypatch, "INV-A", "60")
    assert _detail(client, tokens, first)["status"] == "matched"
    second = _upload(client, tokens, monkeypatch, "INV-B", "42")
    detail = _detail(client, tokens, second)
    assert detail["status"] == "matched", detail["exceptions"]
    assert detail["exceptions"] == []


def test_unlinked_credit_does_not_increase_received_quantity(client, tokens, monkeypatch):
    make_master_data(price="1000", qty="100")
    _upload(client, tokens, monkeypatch, "INV-RESERVED", "100")
    credit = _upload(client, tokens, monkeypatch, "CREDIT-A", "-30")
    assert _detail(client, tokens, credit)["status"] == "exception"
    more = _upload(client, tokens, monkeypatch, "INV-OVER", "12")
    assert "QTY_EXCEEDS_GRN" in _reason_codes(_detail(client, tokens, more))
