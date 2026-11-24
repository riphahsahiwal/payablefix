"""Integration test: pool starvation (N-04 / R3).

P1 demonstrated it: concurrent uploads block every other request.
The mechanism is two-fold, and both halves live in the upload
path holding one transaction across extraction (up to 120 s):

1. the pooled DB connection is held through extraction (5 uploads
   in 5 tenants exhaust the 5-connection pool), and
2. the per-tenant audit advisory lock (``pg_advisory_xact_lock``
   in ``write_audit``) is held for the same transaction, so in the
   single-tenant demo every other audited write — e.g. a decision —
   queues behind the extracting upload even though pool connections
   sit idle (observed while reproducing: 5 slow uploads ran
   SEQUENTIALLY, pool idle, because the advisory lock serialized
   them first).

The fix: the upload path must not hold a connection — or the audit
lock — during extraction. It borrows a connection only for the
fast DB phases (insert, then record extraction + match). This test
pins the user-visible symptom: while one upload is 5 s into
extraction, a decision on another invoice must complete promptly
(< 3 s), not after the upload finishes.
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from ap_invoice.main import app
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def test_slow_upload_does_not_block_decision(client, tokens, monkeypatch):
    make_master_data(price="1000")
    # Invoice A: one price exception, ready to decide.
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150"),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    invoice_a = resp.json()["id"]
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()["items"]
    exc_a = next(e for e in exc_list if e["invoice_id"] == invoice_a)

    # Invoice B: same extraction, but slow (5 s inside extraction).
    started = threading.Event()

    def _slow_extract(path, ext):
        started.set()
        time.sleep(5)
        return extraction_dict(unit_price="1150", invoice_number="INV-N04-B")

    monkeypatch.setattr(invoice_service, "_extract_file", _slow_extract)

    def _upload_b() -> int:
        with TestClient(app, raise_server_exceptions=False) as c:
            resp = upload_invoice(
                c,
                tokens["clerk@demo.test"],
                content=b"invoice INV-N04-B",
                filename="INV-N04-B.txt",
            )
            return resp.status_code

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(_upload_b)
        assert started.wait(timeout=30), "upload B never reached extraction"
        # Upload B is inside extraction right now. Deciding invoice
        # A must not wait for B to finish.
        begin = time.monotonic()
        decide = client.post(
            f"/api/v1/exceptions/{exc_a['id']}/decision",
            json={"decision": "approve", "reason": "Agreed."},
            headers={
                **auth_headers(tokens["approver@demo.test"]),
                "Idempotency-Key": "n04-dec-1",
            },
        )
        elapsed = time.monotonic() - begin
        assert decide.status_code == 200, decide.text
        assert elapsed < 3.0, (
            f"decision took {elapsed:.1f}s while an upload was "
            "extracting — the upload path still holds the audit "
            "lock / connection through extraction"
        )
        assert future.result() == 202
