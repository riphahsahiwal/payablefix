"""Integration tests: concurrency and idempotency.

Two threads racing the same operation must never create two of
anything: one duplicate upload, one decision, one ERP posting.
Repeated identical requests replay instead of duplicating.
Each thread gets its own TestClient (one client per thread); the
storage dir is shared via the settings monkeypatch.
"""

from concurrent.futures import ThreadPoolExecutor
import threading

import psycopg
from fastapi.testclient import TestClient

from ap_invoice.db import get_conn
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


def _thread_client() -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


def _upload_exception(client, tokens, monkeypatch) -> tuple[str, str]:
    """One price-fault invoice; returns (invoice_id, exception_id)."""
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
    exc = next(e for e in exc_list if e["invoice_id"] == invoice_id)
    return invoice_id, exc["id"]


def _count(table: str, where: str = "", params: tuple = ()) -> int:
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(f"SELECT count(*) FROM {table} {where}", params)
        row = cur.fetchone()
        assert row is not None
        return int(row[0])


def test_concurrent_approve_and_reject_invoice_ends_rejected(
    client, tokens, monkeypatch
):
    """N-03 / R1 reproduction attempt: concurrent approve + reject on
    DIFFERENT exceptions of the same invoice must end 'rejected',
    never 'approved'. The decide path locks the exception row AND
    the invoice row in one FOR UPDATE join, so the second decider
    must see the first's committed state. Run 10 rounds with a
    start barrier: if the race were real, at least one round would
    flip the invoice to 'approved' despite the rejection."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150", qty="90"),
    )
    def _invoice_status(invoice_id: str) -> str:
        resp = client.get(
            f"/api/v1/invoices/{invoice_id}",
            headers=auth_headers(tokens["approver@demo.test"]),
        )
        assert resp.status_code == 200, resp.text
        return resp.json()["status"]

    for round_no in range(10):
        number = f"INV-R1-{round_no}"
        monkeypatch.setattr(
            invoice_service,
            "_extract_file",
            lambda path, ext, n=number: extraction_dict(
                unit_price="1150", qty="90", invoice_number=n
            ),
        )
        resp = upload_invoice(
            client,
            tokens["clerk@demo.test"],
            content=f"invoice {number}".encode(),
            filename=f"{number}.txt",
        )
        assert resp.status_code == 202, resp.text
        invoice_id = resp.json()["id"]
        exc_list = client.get(
            "/api/v1/exceptions",
            headers=auth_headers(tokens["approver@demo.test"]),
        ).json()["items"]
        exc_ids = [
            e["id"] for e in exc_list if e["invoice_id"] == invoice_id
        ]
        assert len(exc_ids) == 2, (
            f"round {round_no}: expected 2 open exceptions, got "
            f"{len(exc_ids)}: {exc_list}"
        )

        # Barrier: both threads must be inside the decide call before
        # either proceeds, so the two transactions genuinely overlap
        # instead of one finishing before the other starts.
        barrier = threading.Barrier(2)

        def attempt(args: tuple[str, str]) -> int:
            exc_id, decision = args
            with _thread_client() as c:
                barrier.wait(timeout=30)
                resp = c.post(
                    f"/api/v1/exceptions/{exc_id}/decision",
                    json={"decision": decision, "reason": "R1 race probe."},
                    headers={
                        **auth_headers(tokens["approver@demo.test"]),
                        "Idempotency-Key": f"r1-{round_no}-{decision}",
                    },
                )
                return resp.status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(
                pool.map(attempt, [(exc_ids[0], "approve"), (exc_ids[1], "reject")])
            )
        assert sorted(codes) == [200, 200], f"round {round_no}: {codes}"
        assert _invoice_status(invoice_id) == "rejected", (
            f"round {round_no}: invoice ended "
            f"{_invoice_status(invoice_id)}, not 'rejected'"
        )
        assert _count(
            "public.exceptions",
            "WHERE invoice_id = %s AND status = 'open'",
            (invoice_id,),
        ) == 0


def test_concurrent_duplicate_upload_one_wins(client, tokens, monkeypatch):
    """Two simultaneous uploads of the same file: one 202, one 409,
    exactly one invoice row."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )

    def attempt() -> tuple[int, object]:
        with _thread_client() as c:
            resp = upload_invoice(c, tokens["clerk@demo.test"])
            return resp.status_code, resp.json()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    codes = sorted(r[0] for r in results)
    assert codes == [202, 409], results
    assert _count("public.invoices") == 1


def test_concurrent_different_invoices_both_process(client, tokens, monkeypatch):
    """Two different invoices uploaded at once both complete, each with
    its own match outcome and no cross-talk."""
    from pathlib import Path

    make_master_data(price="1000")

    def _extract_by_content(path, ext):
        # The stored file content carries the invoice number; each
        # upload's extraction reads its own file, so the two threads
        # cannot swap numbers through the shared monkeypatch.
        number = Path(path).read_text().strip().split()[-1]
        return extraction_dict(invoice_number=number)

    monkeypatch.setattr(invoice_service, "_extract_file", _extract_by_content)

    def attempt(number: str) -> tuple[int, str]:
        with _thread_client() as c:
            resp = upload_invoice(
                c,
                tokens["clerk@demo.test"],
                content=f"invoice {number}".encode(),
                filename=f"{number}.txt",
            )
            return resp.status_code, resp.json().get("status", "")

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, ["INV-A", "INV-B"]))
    assert [r[0] for r in results] == [202, 202], results
    assert _count("public.invoices") == 2
    # Verification read through the app's pool: the app role is
    # RLS-enforced, so the read needs a member's context (as every API
    # request sets before querying).
    from ap_invoice.db import set_rls_context

    from .conftest import ADMIN

    with get_conn() as conn, conn.cursor() as cur:
        set_rls_context(conn, ADMIN)
        cur.execute(
            "SELECT invoice_number FROM public.invoices WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert {r["invoice_number"] for r in cur.fetchall()} == {"INV-A", "INV-B"}


def test_concurrent_same_decision_one_replays(client, tokens, monkeypatch):
    """Two simultaneous identical decisions: one records, one replays;
    exactly one approval row and one exception_decided audit event."""
    _invoice_id, exc_id = _upload_exception(client, tokens, monkeypatch)

    def attempt() -> tuple[int, bool]:
        with _thread_client() as c:
            resp = c.post(
                f"/api/v1/exceptions/{exc_id}/decision",
                json={"decision": "approve", "reason": "Agreed."},
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": "conc-dec-1",
                },
            )
            return resp.status_code, resp.json().get("replayed", False)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    assert sorted(r[0] for r in results) == [200, 200], results
    assert sorted(r[1] for r in results) == [False, True], results
    assert _count(
        "public.approvals", "WHERE exception_id = %s", (exc_id,)
    ) == 1
    assert (
        _count(
            "public.audit_events",
            "WHERE event_type = 'exception_decided' AND entity_id = %s",
            (exc_id,),
        )
        == 1
    )


def test_concurrent_conflicting_decisions_one_wins(client, tokens, monkeypatch):
    """Two simultaneous different decisions: one records, the other
    gets 409 (the exception is no longer open)."""
    _invoice_id, exc_id = _upload_exception(client, tokens, monkeypatch)

    def attempt(decision: str) -> int:
        with _thread_client() as c:
            resp = c.post(
                f"/api/v1/exceptions/{exc_id}/decision",
                json={"decision": decision, "reason": "Decided."},
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": f"conc-dec-{decision}",
                },
            )
            return resp.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(attempt, ["approve", "reject"]))
    assert sorted(codes) == [200, 409], codes
    assert _count(
        "public.approvals", "WHERE exception_id = %s", (exc_id,)
    ) == 1


def test_repeated_approval_replays(client, tokens, monkeypatch):
    """Deciding the same exception twice with the same body replays
    instead of recording a second approval."""
    _invoice_id, exc_id = _upload_exception(client, tokens, monkeypatch)
    headers = {
        **auth_headers(tokens["approver@demo.test"]),
        "Idempotency-Key": "rep-dec-1",
    }
    first = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers=headers,
    )
    assert first.status_code == 200
    assert first.json()["replayed"] is False
    second = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers=headers,
    )
    assert second.status_code == 200
    assert second.json()["replayed"] is True
    assert _count(
        "public.approvals", "WHERE exception_id = %s", (exc_id,)
    ) == 1


def test_concurrent_same_key_erp_post_one_posting(client, tokens, monkeypatch):
    """Two simultaneous posts with the same idempotency key: one posts,
    one replays; exactly one erp_postings row and one invoice_posted
    audit event (no 500, no duplicate draft)."""
    invoice_id, _exc_id = _upload_exception(client, tokens, monkeypatch)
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
                "Idempotency-Key": f"conc-post-dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text

    def attempt() -> tuple[int, bool]:
        with _thread_client() as c:
            resp = c.post(
                f"/api/v1/invoices/{invoice_id}/post",
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": "conc-post-1",
                },
            )
            return resp.status_code, resp.json().get("replayed", False)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    assert sorted(r[0] for r in results) == [200, 200], results
    assert sorted(r[1] for r in results) == [False, True], results
    assert (
        _count(
            "public.erp_postings",
            "WHERE tenant_id = %s AND idempotency_key = 'conc-post-1'",
            (str(DEMO_TENANT),),
        )
        == 1
    )
    assert (
        _count(
            "public.audit_events",
            "WHERE event_type = 'invoice_posted' AND entity_id = %s",
            (invoice_id,),
        )
        == 1
    )


def test_concurrent_posts_different_keys_both_rejected_after_first(
    client, tokens, monkeypatch
):
    """Two simultaneous posts with DIFFERENT keys: the first posts, the
    second gets 409 (the invoice is no longer approved) — never two
    postings of the same invoice."""
    invoice_id, _exc_id = _upload_exception(client, tokens, monkeypatch)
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
                "Idempotency-Key": f"conc-post2-dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text

    def attempt(key: str) -> tuple[int, object]:
        with _thread_client() as c:
            resp = c.post(
                f"/api/v1/invoices/{invoice_id}/post",
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": key,
                },
            )
            return resp.status_code, resp.json()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, ["conc-post2-a", "conc-post2-b"]))
    codes = sorted(r[0] for r in results)
    assert codes == [200, 409], results
    assert (
        _count(
            "public.erp_postings",
            "WHERE tenant_id = %s AND invoice_id = %s",
            (str(DEMO_TENANT), invoice_id),
        )
        == 1
    )
