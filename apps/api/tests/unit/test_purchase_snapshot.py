"""Exercise the API package's disconnected ERPNext adapter and both purchase views."""

from copy import deepcopy

import httpx
import pytest

from ap_invoice.domain.purchase_review import review_purchases
from ap_invoice.integrations.erpnext import KINDS, Reader, Stopped


def documents():
    def doc(index, name, items, **extra):
        return {
            "company": "DEMO",
            "supplier": "S1",
            "currency": "PKR",
            "docstatus": 1,
            "doctype": KINDS[index],
            "name": name,
            "modified": "v1",
            "items": items,
            **extra,
        }

    base = {"item_code": "A", "uom": "EA"}
    link = {"purchase_order": "PO", **base}
    return [
        doc(0, "PO", [dict(base, name="L", qty="10", rate="0.15", custom_prior_qty="0")]),
        doc(
            1,
            "GR",
            [
                dict(link, name="R1", purchase_order_item="L", qty="4"),
                dict(link, name="R2", purchase_order_item="L", qty="6"),
            ],
        ),
        doc(
            2,
            "PI",
            [
                dict(
                    link,
                    name="I",
                    qty="4",
                    rate="0.15",
                    po_detail="L",
                    purchase_receipt="GR",
                    pr_detail="R1",
                )
            ],
            bill_no="Bill-1",
            custom_case="C1",
            update_stock=0,
        ),
    ]


def adapter(docs):
    inventory = {(d["doctype"], d["name"]): d["modified"] for d in docs}

    def reply(request):
        assert request.method == "GET" and request.url.host == "sandbox.invalid"
        assert "authorization" not in request.headers
        kind, *names = request.url.path.split("/")[3:]
        if names:
            data = next(d for d in docs if (d["doctype"], d["name"]) == (kind, names[0]))
        else:
            start = int(request.url.params["limit_start"])
            data = [
                {"name": d["name"], "modified": d["modified"]} for d in docs if d["doctype"] == kind
            ][start : start + 10]
        return httpx.Response(200, json={"data": data})

    return Reader(httpx.MockTransport(reply)), inventory


def test_replay_preserves_valid_order_and_receipt_events():
    docs = documents()
    original = deepcopy(docs)
    reader, ids = adapter(docs)
    rows = reader.read(ids)
    assert [r["name"] for r in rows] == ["L", "R1", "R2", "PI"]
    assert [r["qty"] for r in rows] == ["10", "4", "6", "4"]
    assert rows[-1]["po_detail"] == "L"
    assert all(r["permissions"] == ["read"] for r in rows)
    assert docs == original and not reader.stopped


@pytest.mark.parametrize(
    "index,change",
    [
        (1, {"item_code": "B"}),
        (2, {"item_code": "B"}),
        (1, {"purchase_order": "OTHER"}),
        (2, {"purchase_receipt": "OTHER"}),
        (2, {"pr_detail": "UNKNOWN"}),
        (2, {"qty": "4.0001"}),
    ],
)
def test_replay_cannot_drop_conflicting_purchase_evidence(index, change):
    docs = documents()
    docs[index]["items"][0].update(change)
    reader, ids = adapter(docs)
    with pytest.raises(Stopped):
        reader.read(ids)
    assert reader.stopped
    with pytest.raises(Stopped):
        reader.snapshot(ids)


def test_duplicate_bill_format_cannot_disappear_in_replay():
    docs = documents()
    second = deepcopy(docs[-1])
    second.update(name="PI2", bill_no="bill_1", custom_case="C2")
    second["items"][0].update(name="I2", pr_detail="R2")
    docs.append(second)
    reader, ids = adapter(docs)
    assert review_purchases(reader.snapshot(ids))["held"] == 2
    with pytest.raises(Stopped):
        reader.read(ids)


def test_return_applies_only_to_its_billed_receipt_at_the_original_rate():
    docs = documents()
    credit = deepcopy(docs[-1])
    credit.update(name="Credit", bill_no="CR", is_return=1, return_against="PI")
    line = credit["items"][0]
    line.update(name="I2", qty="-3.99")
    docs.append(credit)
    assert review_purchases(docs) == {
        "invoices": 2,
        "lines": 2,
        "held": 1,
        "returns": 1,
        "amendments": 0,
    }
    for patch in ({"rate": "0.16"}, {"qty": "-4.0001"}, {"pr_detail": "R2"}):
        changed = deepcopy(docs)
        changed[-1]["items"][0].update(patch)
        with pytest.raises(ValueError):
            review_purchases(changed)


def test_transport_retry_is_bounded_and_a_stopped_reader_stays_closed():
    calls = []

    def timeout(request):
        calls.append(request.method)
        raise httpx.ReadTimeout("synthetic timeout")

    reader = Reader(httpx.MockTransport(timeout))
    for _ in range(2):
        with pytest.raises(Stopped):
            reader.read({("Purchase Order", "PO"): "v1"})
    assert calls == ["GET", "GET"]


@pytest.mark.parametrize("parent_field", ["parent", "parenttype", "parentfield"])
def test_declared_child_parent_must_match_container(parent_field):
    docs = documents()
    docs[1]["items"][1][parent_field] = "other"
    reader, ids = adapter(docs)
    with pytest.raises(Stopped):
        reader.snapshot(ids)


def test_credit_cannot_drop_the_original_receipt_reference():
    docs = documents()
    credit = deepcopy(docs[2])
    credit.update(name="CR1", is_return=1, return_against="PI", bill_no="CN1")
    line = credit["items"][0]
    line.update(name="C", qty="-1")
    del line["pr_detail"], line["purchase_receipt"]
    docs.append(credit)
    with pytest.raises(ValueError):
        review_purchases(docs)
    # An unlinked portion may be reversed only up to its own quantity.
    docs[2]["items"].append(dict(line, name="I2", qty="1"))
    assert review_purchases(docs)["returns"] == 1
    line.update(qty="-1.01")
    with pytest.raises(ValueError):
        review_purchases(docs)


def test_reader_stops_on_conflicting_nested_fields_and_requires_fresh_inventory():
    reader = Reader(
        httpx.MockTransport(
            lambda req: httpx.Response(
                200, content=b'{"data":[{"name":"PO","name":"PO","modified":"v1"}]}'
            )
        )
    )
    with pytest.raises(Stopped):
        reader.snapshot({("Purchase Order", "PO"): "v1"})
    assert reader.stopped
