"""Use only the integration suite's disposable database, under real application RLS."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from uuid import uuid4

import psycopg
import pytest

from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.domain.research import digest
from ap_invoice.services import invoices as lifecycle
from ap_invoice.services.audit_log import verify_chain

from .conftest import (
    ADMIN,
    DEMO_TENANT,
    OTHER_TENANT,
    OTHER_USER,
    ROOT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)

PREFIX = "/api/v1/research"
DEMO = str(DEMO_TENANT)
FILES = {
    "orders": "line,vendor,unit,currency,qty,rate,used\nPO9-1,S9,EA,PKR,100,1000,0",
    "invoices": "case,document,vendor,number,line,unit,currency,qty,rate,credit\nC009,D9,S9,Ref9,PO9-1,EA,PKR,100,1000,",
    "receipts": "event,line,unit,qty\nR9,PO9-1,EA,80",
    "history": "document,vendor,number\nOLD9,S9,Ref9",
}
DELTA = "event,line,unit,qty\nR10,PO9-1,EA,20"
START = "2026-12-11T02:00:00+00:00"
LATER = "2026-12-12T03:00:00+00:00"
NOTE = {"version": 2, "kind": "reviewed", "message": "Prior reference still requires review."}


@pytest.fixture(scope="module", autouse=True)
def schema(_db_schema):
    with psycopg.connect(TEST_DSN) as conn:
        conn.execute((ROOT / "apps/api/tests/fixtures/research.sql").read_text())
    yield
    # Release the fixture's policy dependencies before the rollback suite runs.
    with psycopg.connect(TEST_DSN) as conn:
        assert conn.info.dbname == "ap_invoice_test"
        conn.execute(
            "DROP TABLE pf_review.commands, pf_review.revisions, pf_review.sources, pf_review.batches"
        )
        conn.execute("DROP SCHEMA pf_review")


@pytest.fixture
def request_as(client, tokens, monkeypatch):
    monkeypatch.setattr(settings, "research_enabled", True)

    def send(path, body=None, *, who="admin", key=None, tenant=DEMO):
        headers = {
            **auth_headers(tokens[f"{who}@demo.test"]),
            "X-Company-ID": tenant,
            "X-Tenant-ID": tenant,
        }
        if key is not False:
            headers["Idempotency-Key"] = key or str(uuid4())
        if body is None:
            return client.get(PREFIX + path, headers=headers)
        return client.post(PREFIX + path, headers=headers, json=body)

    return send


def publish(send, files=FILES):
    body = {"files": files, "complete": True, "as_of": START}
    checked = send("/batches/check", body)
    assert checked.status_code == 200, checked.text
    command = {**body, "digest": checked.json()["digest"]}
    response = send("/batches", command, key="initial-import")
    assert response.status_code == 201, response.text
    assert response.json() == send("/batches", command, key="initial-import").json()
    batch = response.json()
    assert send("/batches/" + batch["id"]).json()["accepted"] == len(batch["cases"])
    return "/cases/" + batch["cases"][0]


def test_replay_and_separate_holds(request_as):
    send = request_as
    path = publish(send)
    initial = send(path).json()
    assert initial["version"] == 1 and initial["quantity_gap"] == "20000.00"
    assert initial["flags"] == ["DUPLICATE", "QUANTITY"]
    preview = send(path + "/history", who="clerk").json()["items"][-1]["hypothetical"]
    assert preview["remaining"] == ["DUPLICATE"] and preview["quantity_gap"] == "0.00"
    assert initial["source"]["as_of"] == START
    change = {"version": 1, "receipts": DELTA, "as_of": LATER}
    assert send(path + "/receipts/check", {**change, "as_of": START}).status_code == 422
    check = send(path + "/receipts/check", change)
    assert check.status_code == 200 and check.json()["flags"] == ["DUPLICATE"]
    assert send(path).json() == initial
    cmd = {**change, "digest": check.json()["digest"]}
    out = send(path + "/refresh", cmd, key="receive-again")
    assert out.status_code == 200, out.text
    assert out.json()["flags"] == ["DUPLICATE"] and out.json()["quantity_gap"] == "0.00"
    assert send(path + "/refresh", cmd, key="receive-again").json() == out.json()
    assert send(path + "/refresh", cmd).status_code == 409
    repeat = send(path + "/receipts/check", {**change, "version": 2}).json()
    assert not repeat["changed"]
    assert (
        send(path + "/refresh", {**cmd, "version": 2, "digest": repeat["digest"]}).json()["version"]
        == 2
    )
    assert (
        send(
            path + "/receipts/check",
            {**change, "version": 2, "receipts": DELTA.replace("20", "21")},
        ).status_code
        == 422
    )
    assert send(path + "/notes", NOTE, who="clerk", key=False).status_code == 400
    result = send(path + "/notes", NOTE, who="clerk", key="one-review")
    assert result.status_code == 201, result.text
    assert send(path + "/notes", NOTE, who="clerk", key="one-review").json() == result.json()
    assert (
        send(
            path + "/notes", {**NOTE, "message": "Second"}, who="clerk", key="one-review"
        ).status_code
        == 409
    )
    assert send(path + "/notes", NOTE, who="approver").status_code == 409
    timeline = send(path + "/history", who="approver").json()["items"]
    assert [e["version"] for e in timeline] == [1, 2, 3]
    assert timeline[1]["snapshot"] == timeline[2]["snapshot"]
    assert [i["source"]["as_of"] for i in timeline] == [START, LATER, LATER]
    assert timeline[2]["note"]["kind"] == "reviewed"
    assert timeline[1]["removed"] == ["QUANTITY"]
    assert send(path).json()["flags"] == ["DUPLICATE"]
    assert not send(path).json()["payment_authorized"]
    assert len(send("/cases?state=hold").json()["items"]) == 1
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        assert verify_chain(conn, DEMO_TENANT)["intact"]
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM public.invoices WHERE tenant_id=%s", (DEMO_TENANT,)
            ).fetchone()["n"]
            == 0
        )


def test_scoping_and_atomic_import(request_as):
    send = request_as
    body = {"files": FILES, "complete": True, "as_of": START}
    assert send("/batches/check", body, who="viewer").status_code == 403
    assert send("/batches/check", body, who="clerk").status_code == 200
    assert send("/batches", {**body, "digest": "a" * 64}, who="clerk").status_code == 403
    assert send("/batches", {**body, "digest": "a" * 64}).status_code == 409
    bad = {**FILES, "receipts": FILES["receipts"] + "\nR999,NO-LINE,EA,1"}
    assert send("/batches/check", {**body, "files": bad}).status_code == 422
    assert send("/cases").json()["items"] == []
    path = publish(send)
    assert send(path, who="viewer").status_code == 403
    assert send(path, who="other", tenant=str(OTHER_TENANT)).status_code == 404
    assert send(path, who="other").status_code == 403
    assert (
        send(
            path + "/refresh",
            {"version": 1, "as_of": LATER, "receipts": DELTA, "digest": "b" * 64},
            who="approver",
        ).status_code
        == 403
    )
    assert send("/cases", who="other", tenant=str(OTHER_TENANT)).json()["items"] == []
    assert send(path + "/notes", {**NOTE, "version": 1, "kind": "approve"}).status_code == 422
    assert send(path + "/notes", {**NOTE, "version": 1, "message": "  "}).status_code == 422
    with get_conn() as conn:
        set_rls_context(conn, OTHER_USER)
        for table in ("revisions", "batches", "commands", "sources"):
            found = conn.execute(
                psycopg.sql.SQL("SELECT count(*) AS n FROM pf_review.{} WHERE tenant_id=%s").format(
                    psycopg.sql.Identifier(table)
                ),
                (DEMO_TENANT,),
            ).fetchone()
            assert found["n"] == 0
        with pytest.raises(psycopg.errors.InsufficientPrivilege), conn.transaction():
            conn.execute("DELETE FROM pf_review.revisions WHERE tenant_id=%s", (OTHER_TENANT,))


def test_late_conflict_rolls_back_the_entire_batch_and_audit(request_as):
    send = request_as
    old = publish(send)
    original = send(old).json()
    combined = {
        **FILES,
        "orders": FILES["orders"] + "\nPO1-1,S1,EA,PKR,1,50,0",
        "invoices": FILES["invoices"] + "\nC001,D1,S1,Ref1,PO1-1,EA,PKR,1,50,",
        "receipts": FILES["receipts"] + "\nR1,PO1-1,EA,1",
    }

    def submit(files):
        body = {"files": files, "complete": True, "as_of": START}
        checked = send("/batches/check", body)
        assert checked.status_code == 200
        return send("/batches", {**body, "digest": checked.json()["digest"]})

    def counts():
        with get_conn() as conn:
            set_rls_context(conn, ADMIN)
            return [
                conn.execute(
                    psycopg.sql.SQL("SELECT count(*) AS n FROM {} WHERE tenant_id=%s").format(
                        psycopg.sql.Identifier(*name.split("."))
                    ),
                    (DEMO_TENANT,),
                ).fetchone()["n"]
                for name in (
                    "pf_review.batches",
                    "pf_review.sources",
                    "pf_review.revisions",
                    "pf_review.commands",
                    "public.audit_events",
                )
            ]

    snapshot = counts()
    # C001 sorts before C009. Its source claims and audit must roll back on the second case.
    assert submit(combined).status_code == 409
    assert counts() == snapshot
    assert send(old).json() == original
    assert submit(FILES).json()["cases"] == [original["id"]]
    fresh = {
        name: value.splitlines()[0] + "\n" + value.splitlines()[-1]
        for name, value in combined.items()
    }
    added = submit(fresh)
    assert added.status_code == 201
    first = send("/cases?limit=1").json()
    second = send("/cases?limit=1&cursor=" + first["next_cursor"]).json()
    assert second["next_cursor"] is None
    assert {r["case_ref"] for r in first["items"] + second["items"]} == {"C001", "C009"}
    assert send("/cases?state=no_line_flag").json()["items"][0]["case_ref"] == "C001"
    assert send("/cases?currency=USD").status_code == 422


def test_two_receipt_attempts_cannot_double_count(request_as):
    path = publish(request_as)
    body = {"version": 1, "receipts": DELTA, "as_of": LATER}
    check = request_as(path + "/receipts/check", body).json()
    cmd = {**body, "digest": check["digest"]}
    with ThreadPoolExecutor(2) as pool:
        codes = list(pool.map(lambda _: request_as(path + "/refresh", cmd).status_code, range(2)))
    assert sorted(codes) == [200, 409]
    assert len(request_as(path + "/history").json()["items"]) == 2
    item = request_as(path).json()
    assert item["lines"][0]["received"] == "100"
    assert item["flags"] == ["DUPLICATE"]
    assert (
        request_as(path + "/receipts/check", {**body, "version": 2, "as_of": START}).status_code
        == 422
    )


def test_concurrent_notes_do_not_overwrite(request_as):
    path = publish(request_as)
    with ThreadPoolExecutor(2) as pool:
        codes = list(
            pool.map(
                lambda who: (
                    request_as(path + "/notes", {**NOTE, "version": 1}, who=who).status_code
                ),
                ["clerk", "approver"],
            )
        )
    assert sorted(codes) == [201, 409]
    assert request_as(path).json()["version"] == 2


# Independent generated goods. A previous document uses an unrelated PO and
# the same synthetic gross total, information absent from a number-only export.
STARTERS = [*range(1, 92, 10), 2, 13, 22, 33, 42]


@pytest.mark.parametrize("seed", STARTERS, ids=lambda n: f"C{n:03d}")
def test_authenticated_comparator(seed, client, tokens, monkeypatch, request_as):
    from ap_invoice.domain.matching import Tolerances

    ref = f"C{seed:03d}"
    rate = str(1000 + 15 * (seed // 10))
    quantity = "80" if seed % 10 == 2 else "100"
    duplicate = seed % 10 == 3
    data = make_master_data(price=rate)
    if quantity != "100":
        with psycopg.connect(TEST_DSN) as db:
            db.execute(
                "UPDATE public.grn_lines SET qty_received=%s WHERE tenant_id=%s AND po_line_id=%s",
                (quantity, DEMO_TENANT, data["po_line_id"]),
            )
    clerk = tokens["clerk@demo.test"]

    def submit(po):
        monkeypatch.setattr(
            lifecycle,
            "_extract_file",
            lambda path, ext: extraction_dict(unit_price=rate, invoice_number=ref, po_number=po),
        )
        response = upload_invoice(client, clerk, content=(po + ref).encode())
        assert response.status_code == 202, response.text
        return response.json()["id"]

    if duplicate:
        submit("HISTORIC")
    inv = submit("PO-1")
    detail = client.get(f"/api/v1/invoices/{inv}", headers=auth_headers(clerk)).json()
    baseline = sorted(r["reason_code"] for r in detail["match"]["findings"])
    assert baseline == (
        {"2": ["QTY_EXCEEDS_GRN"], "3": ["DUPLICATE_INVOICE"]}.get(str(seed % 10), [])
    )
    vendor = f"SUP-{1 + seed // 10:02d}"
    files = {
        "orders": f"line,vendor,unit,currency,qty,rate,used\nPO-{ref}-1,{vendor},EA,PKR,100,{rate},0",
        "invoices": f"case,document,vendor,number,line,unit,currency,qty,rate,credit\n{ref},I-{ref},{vendor},B-{ref},PO-{ref}-1,EA,PKR,100,{rate},",
        "receipts": f"event,line,unit,qty\nG-{ref}-1,PO-{ref}-1,EA,{quantity}",
        "history": "document,vendor,number"
        + (f"\nOTHER-{ref},{vendor},B-{ref}" if duplicate else ""),
    }
    case = request_as(publish(request_as, files), who="clerk").json()
    assert case["flags"] == [
        {"QTY_EXCEEDS_GRN": "QUANTITY", "DUPLICATE_INVOICE": "DUPLICATE"}[c] for c in baseline
    ]
    assert Decimal(case["quantity_gap"]) == (100 - Decimal(quantity)) * Decimal(rate)
    assert case["price_delta"] == "0.00"
    assert not case["payment_authorized"]
    assert (
        client.get(f"/api/v1/invoices/{inv}", headers=auth_headers(clerk)).json()["match"]
        == detail["match"]
    )
    assert (
        digest(Tolerances().model_dump(mode="json"))
        == "25fbc6356f066eb4232b1ae07cd47bda1d2ec2d489288a489f6659ee598dab4e"
    )


def test_shadow_queue_and_feedback_permissions(request_as, monkeypatch):
    from time import perf_counter_ns

    send = request_as
    files = {k: text.splitlines()[0] for k, text in FILES.items()}
    for i in range(51):
        files["orders"] += f"\nPO{i}-1,S9,EA,PKR,100,1000,0"
        files["invoices"] += f"\nC{i},D{i},S9,Ref{i},PO{i}-1,EA,PKR,100,1000,"
        files["receipts"] += f"\nG{i},PO{i}-1,EA,80"
    path = publish(send, files)
    times = []
    for _ in range(20):
        start = perf_counter_ns()
        result = send("/cases?limit=50", who="clerk")
        times.append(perf_counter_ns() - start)
        assert result.status_code == 200
        assert len(result.json()["items"]) == 50
    assert sorted(times)[18] < 2_000_000_000
    last = send("/cases?cursor=" + result.json()["next_cursor"], who="clerk").json()["items"]
    assert len(last) == 1 and last[0]["id"] not in {i["id"] for i in result.json()["items"]}
    note = {"version": 1, "kind": "reviewed", "message": "v1 QUANTITY · helpful"}
    assert send(path + "/notes", note, who="other", tenant=str(OTHER_TENANT)).status_code == 404
    assert send(path + "/notes", note, who="viewer").status_code == 403
    assert send(path + "/notes", note, who="clerk").status_code == 201
    assert send(path + "/notes", note, who="approver").status_code == 409
    current = send(path, who="approver").json()
    assert current["flags"] == ["QUANTITY"] and current["payment_authorized"] is False
    monkeypatch.setattr(settings, "research_enabled", False)
    assert send(path + "/history", who="clerk").status_code == 404
    assert send(path + "/notes", {**note, "version": 2}, who="clerk").status_code == 404


def test_revoked_reviewer_cannot_read_or_rate(request_as, client, tokens):
    path = publish(request_as)
    assert request_as(path + "/history", who="clerk").status_code == 200
    logout = client.post("/api/v1/auth/logout", headers=auth_headers(tokens["clerk@demo.test"]))
    assert logout.status_code == 200 and logout.json()["revoked"]
    assert request_as(path + "/history", who="clerk").status_code == 401
    rating = {"version": 1, "kind": "reviewed", "message": "v1 QUANTITY helpful"}
    assert request_as(path + "/notes", rating, who="clerk").status_code == 401
    assert request_as(path).json()["version"] == 1


def test_accounting_permissions_and_no_state(request_as, client, tokens, monkeypatch):
    send = request_as
    path = "/accounting"
    sample = send(path, who="clerk")
    assert sample.status_code == 200 and "no-store" in sample.headers["cache-control"]
    payload = {k: sample.json()[k] for k in ("as_of", "files")}
    before = send("/cases").json()
    for role in ("admin", "approver", "clerk"):
        preview = send(path, payload, who=role, key=False)
        assert preview.status_code == 200
        assert preview.json() == sample.json()
        assert preview.json()["reports"]["billing"][0]["Before tax"] == "3750.00"
        totals = preview.json()["reports"]["reconciliation"][0]
        assert totals["AR difference"] == totals["Cash difference"] == "0.00"
        assert totals["Status"] == "Hold"
        assert "no-store" in preview.headers["cache-control"]
    for role in ("other", "viewer"):
        assert send(path, who=role).status_code == 403
        assert send(path, payload, who=role).status_code == 403
    assert send(path, {**payload, "post": True}).status_code == 422
    invalid = {**payload, "files": {**payload["files"], "sales": "PRIVATE_TEST_DATA"}}
    error = send(path, invalid)
    assert error.status_code == 422 and "PRIVATE_TEST_DATA" not in error.text
    assert send("/cases").json() == before
    assert (
        client.post(
            "/api/v1/auth/logout", headers=auth_headers(tokens["clerk@demo.test"])
        ).status_code
        == 200
    )
    assert send(path, payload, who="clerk").status_code == 401
    monkeypatch.setattr(settings, "research_enabled", False)
    assert send(path, payload).status_code == 404


def test_financial_downloads_are_scoped(request_as):
    from base64 import b64decode

    send = request_as
    packet = send("/accounting").json()
    payload = {k: packet[k] for k in ("as_of", "files")}
    path = "/accounting/export"
    for kind, signature in (("pdf", b"%PDF"), ("xlsx", b"PK")):
        body = {**payload, "report": "billing", "kind": kind}
        response = send(path, body, who="clerk", key=False)
        assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
        assert b64decode(response.json()["content"], validate=True).startswith(signature)
        for who in ("other", "viewer"):
            assert send(path, body, who=who).status_code == 403
        assert send(path, {**body, "report": "../../secret"}).status_code == 422
        assert send(path, {**body, "reports": {}}).status_code == 422
        for report in ("signals", "aging", "exposure", "reconciliation"):
            request = {**body, "report": report}
            for role in ("clerk", "admin", "approver"):
                denied = send(path, request, who=role, tenant=str(OTHER_TENANT))
                assert denied.status_code == 403 and "content" not in denied.json()
            assert send(path, request, who="other").status_code == 403
            assert send(path, request, who="viewer").status_code == 403
            assert send(path, request, who="approver", key=False).status_code == 200
