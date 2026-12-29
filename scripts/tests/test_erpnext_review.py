import httpx
import pytest
from ap_invoice.domain.research import evaluate, parse_export
from ap_invoice.integrations.erpnext import Reader, Stopped
from shadow import Replay, erp_events, sample


def fixture():
    docs = {}
    for i in range(1, 16):
        ref = f"PO{i}-1"
        for dt, name, row, more in [
            (
                "Purchase Order",
                f"O{i}",
                {"name": ref, "rate": "15", "custom_prior_qty": "0"},
                {},
            ),
            (
                "Purchase Receipt",
                f"G{i}",
                {"name": f"REC{i}", "purchase_order_item": ref},
                {},
            ),
            (
                "Purchase Invoice",
                f"D{i}",
                {"name": f"I{i}", "po_detail": ref, "rate": "15"},
                {"custom_case": f"C{i}", "bill_no": f"N{i}", "update_stock": 0},
            ),
        ]:
            docs[dt, name] = {
                "doctype": dt,
                "name": name,
                "company": "DEMO",
                "currency": "PKR",
                "supplier": "S1",
                "docstatus": 1,
                "modified": "2026-12-01 11:00:00",
                "items": [{"qty": "10", "uom": "EA", **row}],
                **more,
            }
    return docs


def server(docs, requests):
    def reply(request):
        requests.append(request)
        path = request.url.path.split("/")[3:]
        if len(path) == 1:
            assert "DEMO" in request.url.params["filters"]
            start = int(request.url.params["limit_start"])
            rows = [
                {"name": k, "modified": v["modified"]}
                for (dt, k), v in sorted(docs.items())
                if dt == path[0]
            ]
            return httpx.Response(
                200,
                json={
                    "data": rows[
                        start : start + int(request.url.params["limit_page_length"])
                    ]
                },
            )
        return httpx.Response(200, json={"data": docs[tuple(path)]})

    return reply


def test_scoped_paging():
    docs = fixture()
    requests = []
    reader = Reader(httpx.MockTransport(server(docs, requests)))
    rows = reader.read({key: d["modified"] for key, d in docs.items()})
    assert (
        len(rows) == 45
        and len(requests) > 48
        and {r.method for r in requests} == {"GET"}
    )
    engine = Replay("DEMO")
    engine.page(erp_events(rows, "DEMO"), final=True)
    assert engine.results() == {
        k: evaluate(v) for k, v in parse_export(sample(15)[1], True).items()
    }
    assert rows == reader.read({key: d["modified"] for key, d in docs.items()})


@pytest.mark.parametrize("status", [403, 429, 302, 503])
def test_errors(status):
    calls = []

    def fail(req):
        calls.append(req)
        return httpx.Response(status)

    reader = Reader(httpx.MockTransport(fail))
    with pytest.raises(Stopped):
        reader.read({("Purchase Order", "O1"): "t"})
    assert len(calls) == (2 if status == 503 else 1)
    with pytest.raises(Stopped):
        reader.read({("Purchase Order", "O1"): "t"})
    assert len(calls) == (2 if status == 503 else 1)


@pytest.mark.parametrize(
    "bad",
    [
        {"supplier": "S2"},
        {"company": "other"},
        {"docstatus": 0},
        {"docstatus": 2},
        {"update_stock": 1},
        {"items": []},
        {"currency": "USD"},
    ],
)
def test_erp_rejects_unsafe_records(bad):
    docs = fixture()
    docs["Purchase Invoice", "D1"].update(bad)
    with pytest.raises(Stopped):
        Reader(httpx.MockTransport(server(docs, []))).read(
            {key: d["modified"] for key, d in docs.items()}
        )


def test_expired_inventory():
    docs = fixture()
    with pytest.raises(Stopped):
        Reader(httpx.MockTransport(server(docs, []))).read({key: "old" for key in docs})


def test_import_from_local_packet():
    from shadow_lab import frappe

    docs = fixture()
    packet = {
        "documents": list(docs.values()),
        "inventory": [
            {"doctype": k, "name": name, "modified": row["modified"]}
            for (k, name), row in docs.items()
        ],
    }
    assert frappe(packet) == {"cases": 15, "held": 0}
    with pytest.raises(ValueError):
        frappe({**packet, "credentials": "forbidden"})
    with pytest.raises(ValueError):
        frappe({**packet, "documents": packet["documents"][:-1]})
    packet["documents"][0]["items"][0]["custom_prior_qty"] = "3"
    assert frappe(packet) == {"cases": 15, "held": 1}


def test_mid_snapshot_revision_change_stops_reader():
    docs = fixture()
    manifest = {k: d["modified"] for k, d in docs.items()}
    serve = server(docs, [])

    def change(req):
        response = serve(req)
        if req.url.path.endswith("/Purchase Invoice/D9"):
            docs["Purchase Order", "O1"]["modified"] = "changed"
        return response

    reader = Reader(httpx.MockTransport(change))
    with pytest.raises(Stopped):
        reader.snapshot(manifest)
    assert reader.stopped


def test_reject_duplicate_resource_fields():
    reader = Reader(
        httpx.MockTransport(
            lambda req: httpx.Response(200, content=b'{"data":[],"data":[]}')
        )
    )
    with (
        httpx.Client(
            base_url="https://sandbox.invalid", transport=reader.transport
        ) as client,
        pytest.raises(Stopped),
    ):
        reader._get(client, "Purchase Receipt")


@pytest.mark.parametrize(
    "body",
    [
        b'{"data":[],"data":[]}',
        b'{"data":{"value":NaN}}',
        b'{"data":{"value":Infinity}}',
        b'{"data":{"value":-Infinity}}',
        b'{"data":{"value":1e999}}',
    ],
)
def test_invalid_json_numbers_never_reach_review(body):
    reader = Reader(httpx.MockTransport(lambda _: httpx.Response(200, content=body)))
    with (
        httpx.Client(
            transport=reader.transport, base_url="https://sandbox.invalid"
        ) as client,
        pytest.raises(Stopped),
    ):
        reader._get(client, "Purchase Order")


def test_erp_respects_retry_after_on_transient_error():
    calls = []

    def fail(request):
        calls.append(request.method)
        return httpx.Response(503, headers={"Retry-After": "120"})

    reader = Reader(httpx.MockTransport(fail))
    with pytest.raises(Stopped):
        reader.read({("Purchase Order", "O1"): "t"})
    assert calls == ["GET"]


@pytest.mark.parametrize("issue", ["unknown_kind", "unpaired_key", "empty_name"])
def test_invalid_manifest_rejected_before_first_request(issue):
    docs = fixture()
    requests = []
    manifest = {k: d["modified"] for k, d in docs.items()}
    extra = {
        "unknown_kind": ("Sales Order", "O"),
        "unpaired_key": "PO",
        "empty_name": ("Purchase Order", ""),
    }[issue]
    manifest[extra] = "rev"
    reader = Reader(httpx.MockTransport(server(docs, requests)))
    with pytest.raises(Stopped):
        reader.snapshot(manifest)
    assert reader.stopped and not requests


def test_snapshot_rejects_duplicate_child_even_between_parents():
    docs = fixture()
    docs["Purchase Receipt", "G2"]["items"][0]["name"] = "REC1"
    reader = Reader(httpx.MockTransport(server(docs, [])))
    with pytest.raises(Stopped):
        reader.snapshot({k: d["modified"] for k, d in docs.items()})
    assert reader.stopped


@pytest.mark.parametrize("old_first", [True, False])
def test_invoice_rows_can_survive_exactly_one_direct_amendment(old_first):
    from copy import deepcopy

    docs = fixture()
    old = docs["Purchase Invoice", "D1"]
    new = deepcopy(old)
    old["docstatus"] = 2
    name = "V2" if old_first else "A1"
    new.update(name=name, amended_from="D1")
    docs["Purchase Invoice", name] = new

    def snapshot():
        return Reader(httpx.MockTransport(server(docs, []))).snapshot(
            {k: d["modified"] for k, d in docs.items()}
        )

    assert len(snapshot()) == 46
    new["amended_from"] = "D2"
    with pytest.raises(Stopped):
        snapshot()
    new["amended_from"] = "D1"
    docs["Purchase Invoice", "V3"] = dict(new, name="V3")
    with pytest.raises(Stopped):
        snapshot()


@pytest.mark.parametrize("across_pages", [False, True])
@pytest.mark.parametrize("recheck", [False, True])
def test_snapshot_requires_stable_order_even_with_exact_manifest(across_pages, recheck):
    docs = fixture()
    serve = server(docs, [])
    pages = set()

    def disordered(request):
        response = serve(request)
        if "limit_start" not in request.url.params:
            return response
        if recheck and str(request.url) not in pages:
            pages.add(str(request.url))
            return response
        page = response.json()["data"]
        if not page:
            return response
        start = int(request.url.params["limit_start"])
        if not across_pages:
            page.reverse()
        else:
            kind = request.url.path.split("/")[3]
            names = sorted(k for dt, k in docs if dt == kind)
            # Each page is still sorted, but the two pages overlap in key range.
            page[-1 if not start else 0]["name"] = names[9 if start else 10]
        return httpx.Response(200, json={"data": page})

    reader = Reader(httpx.MockTransport(disordered))
    with pytest.raises(Stopped):
        reader.snapshot({k: d["modified"] for k, d in docs.items()})
    assert reader.stopped


def test_stream_stops_before_reading_an_oversized_reply():
    consumed = []

    def chunks():
        for n in range(20):
            consumed.append(n)
            yield b"x" * 64000

    def reply(request):
        return httpx.Response(
            200, headers={"Content-Type": "application/json"}, content=chunks()
        )

    reader = Reader(httpx.MockTransport(reply))
    with pytest.raises(Stopped):
        reader.snapshot({("Purchase Order", "O1"): "t"})
    assert reader.stopped
    assert len(consumed) == 5


def test_wrong_content_type_cannot_supply_a_complete_snapshot():
    docs = fixture()
    serve = server(docs, [])

    def reply(req):
        response = serve(req)
        response.headers["content-type"] = "text/html"
        return response

    reader = Reader(httpx.MockTransport(reply))
    with pytest.raises(Stopped):
        reader.snapshot({k: d["modified"] for k, d in docs.items()})
