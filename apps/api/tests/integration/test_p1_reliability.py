"""P1 reliability tests (Final 27% workstream P1).

Two groups, both written test-first against the pre-fix code:

1. Field correction must not silently un-approve an invoice
   (``patch_invoice_fields`` accepted approved invoices while
   ``rematch_invoice`` refused them), and concurrent corrections
   must serialize on the invoice row.
2. ERP posting failures must be recorded, audited, and retryable
   (the contract test plan on ``docs/erp-design`` §3/§5/§7 specifies
   this behaviour as "written only once failed-attempt recording
   exists" — this file is that recording).

All tests use synthetic data only. The adapter is the mock, made to
fail by monkeypatching ``erp.post_draft``; no real ERP is involved.
"""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID

import psycopg
from psycopg.rows import dict_row

from ap_invoice.db import get_conn
from ap_invoice.integrations import erp as erp_module
from ap_invoice.integrations.erp import ERPAdapterError
from ap_invoice.services import audit_log

from .conftest import (
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
)
from .test_concurrency import _thread_client
from .test_reliability import (
    _approved_invoice,
    _erp_posting_count,
    _invoice_status,
    _post,
    _upload_exception_invoice,
)


def _posting_row(key: str) -> dict | None:
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT status, response FROM public.erp_postings"
            " WHERE tenant_id = %s AND idempotency_key = %s",
            (DEMO_TENANT, key),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def _audit_event_count(event_type: str, entity_id: UUID) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = %s AND entity_id = %s",
            (DEMO_TENANT, event_type, entity_id),
        )
        return int(cur.fetchone()[0])


def _exception_statuses(client, tokens, invoice_id: str) -> list[str]:
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert detail.status_code == 200, detail.text
    return [e["status"] for e in detail.json()["exceptions"]]


# ---------------------------------------------------------------------------
# 1 — Correcting an approved invoice must not silently un-approve it
# ---------------------------------------------------------------------------


def test_patch_approved_invoice_refused_409(client, tokens, monkeypatch):
    """An approved invoice cannot be corrected: the approval is a
    point-in-time decision, and re-matching would silently overwrite
    the approved status while the approval rows stayed."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    assert _exception_statuses(client, tokens, invoice_id) == [
        "approved",
        "approved",
    ]
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"total": "999.0000"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 409, patch.text
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    assert _exception_statuses(client, tokens, invoice_id) == [
        "approved",
        "approved",
    ]


def test_concurrent_patches_serialize_lines(client, tokens, monkeypatch):
    """Two simultaneous corrections on the same invoice: the row lock
    serializes them, so the final lines are exactly one of the two
    patches — never a mixture of both (DELETE + INSERT interleaved)."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    barrier = Barrier(2)

    def attempt(total: str, qty: str) -> int:
        with _thread_client() as c:
            barrier.wait(timeout=30)
            resp = c.patch(
                f"/api/v1/invoices/{invoice_id}/fields",
                json={
                    "total": total,
                    "lines": [
                        {
                            "line_no": 1,
                            "sku": "RB-100",
                            "qty": qty,
                            "unit_price": "1150",
                            "amount": total,
                        }
                    ],
                },
                headers=auth_headers(tokens["clerk@demo.test"]),
            )
            return resp.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(
            pool.map(
                lambda args: attempt(*args),
                [("1150.0000", "1"), ("2300.0000", "2")],
            )
        )
    assert codes == [200, 200], codes
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    lines = detail.json()["lines"]
    assert len(lines) == 1, lines
    # The two patches are (qty 1, amount 1150) and (qty 2, amount 2300):
    # the stored pair must be one of them, never mixed.
    from decimal import Decimal

    pair = (Decimal(lines[0]["qty"]), Decimal(lines[0]["amount"]))
    assert pair in {(Decimal(1), Decimal(1150)), (Decimal(2), Decimal(2300))}, lines
    assert _audit_event_count("invoice_fields_updated", UUID(invoice_id)) == 2


# ---------------------------------------------------------------------------
# 2 — ERP posting failure recording, audit, and retry
# ---------------------------------------------------------------------------


def _fail_then_delegate(calls: list, fail_times: int, transient: bool = True):
    """Fake adapter: raise ERPAdapterError for the first ``fail_times``
    calls, then delegate to the real mock ``post_draft``."""
    real_post_draft = erp_module.post_draft

    def fake(conn, tenant_id, invoice_id, idempotency_key, invoice_number):
        calls.append(idempotency_key)
        if len(calls) <= fail_times:
            raise ERPAdapterError(
                "ERP_TIMEOUT",
                "mock provider timed out",
                transient=transient,
            )
        return real_post_draft(conn, tenant_id, invoice_id, idempotency_key, invoice_number)

    return fake


def test_failed_post_records_failed_attempt_and_keeps_invoice_approved(client, tokens, monkeypatch):
    """A transient adapter failure: 502 ERP_POSTING_FAILED, the
    invoice stays approved, one failed posting row is recorded, and
    one invoice_posting_failed audit event exists. No posted row."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate(calls, fail_times=99))
    post = _post(client, tokens, invoice_id, key="p1-fail-1")
    assert post.status_code == 502, post.text
    assert post.json()["error"]["code"] == "ERP_POSTING_FAILED"
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    assert _erp_posting_count() == 1
    row = _posting_row("p1-fail-1")
    assert row is not None and row["status"] == "failed", row
    assert row["response"]["transient"] is True
    assert row["response"]["attempts"] == 1
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 1
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 0
    with get_conn() as conn:
        chain = audit_log.verify_chain(conn, DEMO_TENANT)
    assert chain["intact"] is True, chain


def test_retry_after_transient_failure_posts_with_same_key(client, tokens, monkeypatch):
    """The adapter fails once, then succeeds. A retry with the SAME
    key posts: exactly one erp_postings row (now posted), one failed
    attempt event and one posted event, and the adapter saw the key
    twice."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate(calls, fail_times=1))
    first = _post(client, tokens, invoice_id, key="p1-retry-1")
    assert first.status_code == 502, first.text
    second = _post(client, tokens, invoice_id, key="p1-retry-1")
    assert second.status_code == 200, second.text
    assert second.json()["status"] == "posted"
    assert second.json()["replayed"] is False
    assert calls == ["p1-retry-1", "p1-retry-1"]
    assert _erp_posting_count() == 1
    row = _posting_row("p1-retry-1")
    assert row is not None and row["status"] == "posted", row
    assert row["response"]["draft_id"].startswith("MOCK-")
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 1
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    assert _invoice_status(client, tokens, invoice_id) == "posted"
    with get_conn() as conn:
        chain = audit_log.verify_chain(conn, DEMO_TENANT)
    assert chain["intact"] is True, chain


def test_permanent_failure_is_not_retried(client, tokens, monkeypatch):
    """A permanent adapter failure (e.g. provider 4xx): a retry with
    the same key returns 502 WITHOUT calling the adapter again —
    retrying the same request would fail the same way."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(
        erp_module,
        "post_draft",
        _fail_then_delegate(calls, fail_times=99, transient=False),
    )
    first = _post(client, tokens, invoice_id, key="p1-perm-1")
    assert first.status_code == 502, first.text
    second = _post(client, tokens, invoice_id, key="p1-perm-1")
    assert second.status_code == 502, second.text
    assert second.json()["error"]["code"] == "ERP_POSTING_FAILED"
    assert len(calls) == 1, calls
    assert _erp_posting_count() == 1
    row = _posting_row("p1-perm-1")
    assert row is not None and row["status"] == "failed", row
    assert row["response"]["transient"] is False
    assert row["response"]["permanent"] is True
    assert _invoice_status(client, tokens, invoice_id) == "approved"


def test_failed_post_then_fresh_key_posts(client, tokens, monkeypatch):
    """A failed attempt does not poison the invoice: a fresh key (a
    fresh posting action) posts normally."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate(calls, fail_times=1))
    first = _post(client, tokens, invoice_id, key="p1-fresh-1")
    assert first.status_code == 502, first.text
    second = _post(client, tokens, invoice_id, key="p1-fresh-2")
    assert second.status_code == 200, second.text
    assert second.json()["status"] == "posted"
    assert _erp_posting_count() == 2
    assert _posting_row("p1-fresh-1")["status"] == "failed"
    assert _posting_row("p1-fresh-2")["status"] == "posted"


def test_adapter_raise_after_insert_retries_to_posted(client, tokens, monkeypatch):
    """The adapter inserts its row and then raises (the response is
    lost). The insert lived in the request transaction, so it rolls
    back with it: the retry is an ordinary transient retry, not a
    second draft — exactly one posting row exists at the end."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    real_post_draft = erp_module.post_draft

    def fake(conn, tenant_id, invoice_id_, idempotency_key, invoice_number):
        calls.append(idempotency_key)
        if len(calls) == 1:
            real_post_draft(conn, tenant_id, invoice_id_, idempotency_key, invoice_number)
            raise ERPAdapterError("ERP_TIMEOUT", "response lost after commit", transient=True)
        return real_post_draft(conn, tenant_id, invoice_id_, idempotency_key, invoice_number)

    monkeypatch.setattr(erp_module, "post_draft", fake)
    first = _post(client, tokens, invoice_id, key="p1-lost-1")
    assert first.status_code == 502, first.text
    second = _post(client, tokens, invoice_id, key="p1-lost-1")
    assert second.status_code == 200, second.text
    assert second.json()["replayed"] is False
    assert _erp_posting_count() == 1
    assert _posting_row("p1-lost-1")["status"] == "posted"
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
