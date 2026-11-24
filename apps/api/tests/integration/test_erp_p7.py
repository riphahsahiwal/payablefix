"""Phase 7 (Final 21%) ERP verification — mock ERP safeguards, reproduced.

New coverage over the 24% ERP suites (``test_erp_posting.py``,
``test_erp_24pct.py``, ``test_p1_reliability.py``, ``test_concurrency.py``),
all with synthetic data and the mock adapter only — no real ERP:

- Concurrent postings of *different* invoices (not covered before:
  the concurrency suite races posts on the *same* invoice only).
- Concurrent post + final approval decision on the *same* invoice
  (post locks the invoice row; deciding locks exception + invoice
  rows in one join — the race must serialize, never deadlock, and
  never leave both a posting and a rejected/approved-but-unposted
  inconsistency).
- Divergent replay state (``docs/erp/ERP_INTEGRATION_REQUIREMENTS.md``
  §10.1, open gap): a ``posted`` row exists while the invoice is
  still ``approved`` — only producible out-of-band for the mock
  (same-transaction commit), the real-adapter crash-between-commit-
  and-response case. A replay must reconcile it: flip the invoice
  to ``posted`` and write the ``invoice_posted`` audit event in the
  same transaction, instead of returning "posted" while the invoice
  row still says "approved".
- Whitespace-only ``Idempotency-Key`` header is rejected (the route
  only checked truthiness, so ``"   "`` was accepted as a key).
- Failed-post record queryability: the failed row + its audit event
  carry error code, transient flag, and attempt count, retrievable
  by ``(tenant_id, idempotency_key)``.
"""

import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID

import psycopg
from psycopg.rows import dict_row

from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.integrations import erp as erp_module
from ap_invoice.services import audit_log
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    ADMIN,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    upload_invoice,
)
from .test_concurrency import _thread_client
from .test_erp_24pct import _audit_event_types
from .test_p1_reliability import _audit_event_count, _posting_row
from .test_reliability import (
    _approve_all,
    _approved_invoice,
    _erp_posting_count,
    _invoice_status,
    _post,
    _upload_exception_invoice,
)


def _approved_invoice_distinct(client, tokens, monkeypatch, tag: str) -> str:
    """Like ``_approved_invoice`` but fully independent per invoice:
    distinct file bytes, invoice number, vendor, PO, GRN, and
    contract. Sharing any of those across two invoices in one test
    breaks setup instead of the code under test (same bytes → 409
    DUPLICATE_FILE; same vendor tax id → vendors unique violation;
    same PO line → the second invoice exceeds the GRN quantity and
    gains a third, QTY_EXCEEDS_GRN, exception)."""
    from uuid import uuid4

    vendor_id, po_id, po_line_id, contract_id = uuid4(), uuid4(), uuid4(), uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name, tax_id) VALUES (%s, %s, %s, %s)",
                (
                    vendor_id,
                    DEMO_TENANT,
                    f"Alpha Steel {tag} Ltd",
                    f"NTN-1000000-{tag}",
                ),
            )
            cur.execute(
                "INSERT INTO public.purchase_orders"
                " (id, tenant_id, vendor_id, po_number, currency, status)"
                " VALUES (%s, %s, %s, %s, 'PKR', 'open')",
                (po_id, DEMO_TENANT, vendor_id, f"PO-{tag}"),
            )
            cur.execute(
                "INSERT INTO public.po_lines"
                " (id, tenant_id, po_id, line_no, sku, description, qty,"
                "  unit_price, tax_rate)"
                " VALUES (%s, %s, %s, 1, 'RB-100', 'RB-100 supply', 100, 1000, 0.18)",
                (po_line_id, DEMO_TENANT, po_id),
            )
            grn_id = uuid4()
            cur.execute(
                "INSERT INTO public.goods_receipts"
                " (id, tenant_id, po_id, grn_number) VALUES (%s, %s, %s, %s)",
                (grn_id, DEMO_TENANT, po_id, f"GRN-{tag}"),
            )
            cur.execute(
                "INSERT INTO public.grn_lines"
                " (id, tenant_id, grn_id, po_line_id, qty_received)"
                " VALUES (%s, %s, %s, %s, 100)",
                (uuid4(), DEMO_TENANT, grn_id, po_line_id),
            )
            cur.execute(
                "INSERT INTO public.contracts"
                " (id, tenant_id, vendor_id, contract_no, valid_from, valid_to)"
                " VALUES (%s, %s, %s, %s, '2026-01-01', '2026-12-31')",
                (contract_id, DEMO_TENANT, vendor_id, f"C-{tag}"),
            )
            cur.execute(
                "INSERT INTO public.contract_prices"
                " (id, tenant_id, contract_id, sku, agreed_unit_price,"
                "  valid_from, valid_to, clause_ref)"
                " VALUES (%s, %s, %s, 'RB-100', 1000, '2026-01-01',"
                "  '2026-12-31', 'cl.5.1')",
                (uuid4(), DEMO_TENANT, contract_id),
            )
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(
            unit_price="1150",
            vendor_name=f"Alpha Steel {tag} Ltd",
            po_number=f"PO-{tag}",
            invoice_number=f"INV-P7-{tag}",
        ),
    )
    resp = upload_invoice(
        client,
        tokens["clerk@demo.test"],
        content=f"p7 distinct invoice {tag}".encode(),
        filename=f"inv-p7-{tag}.txt",
    )
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    invoice_id = resp.json()["id"]
    _approve_all(client, tokens, invoice_id)
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    return invoice_id


def _decide_one(client, tokens, exception_id, decision, key):
    return client.post(
        f"/api/v1/exceptions/{exception_id}/decision",
        json={"decision": decision, "reason": "Phase 7 race probe."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": key,
        },
    )


def _open_exceptions(client, tokens, invoice_id):
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()["items"]
    return [e for e in exc_list if e["invoice_id"] == invoice_id]


# ---------------------------------------------------------------------------
# Deadlock prevention: concurrent postings of different invoices
# ---------------------------------------------------------------------------


def test_concurrent_posts_different_invoices_both_post_no_deadlock(client, tokens, monkeypatch):
    """Two approved invoices posted at the same instant: both 200,
    exactly one posting row each, both invoices ``posted`` — no
    shared lock between them, so neither may block or deadlock the
    other. (Previously only same-invoice post races were pinned.)"""
    inv_a = _approved_invoice_distinct(client, tokens, monkeypatch, "A")
    inv_b = _approved_invoice_distinct(client, tokens, monkeypatch, "B")
    barrier = Barrier(2)
    started = time.monotonic()

    def attempt(args):
        invoice_id, key = args
        with _thread_client() as c:
            barrier.wait(timeout=30)
            return c.post(
                f"/api/v1/invoices/{invoice_id}/post",
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": key,
                },
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(attempt, [(inv_a, "p7-diff-a"), (inv_b, "p7-diff-b")]))
    elapsed = time.monotonic() - started
    assert sorted(codes) == [200, 200], codes
    assert elapsed < 20, f"concurrent posts took {elapsed:.1f}s — possible lock hang"
    assert _invoice_status(client, tokens, inv_a) == "posted"
    assert _invoice_status(client, tokens, inv_b) == "posted"
    assert _erp_posting_count() == 2
    assert _audit_event_count("invoice_posted", UUID(inv_a)) == 1
    assert _audit_event_count("invoice_posted", UUID(inv_b)) == 1
    with get_conn() as conn:
        assert audit_log.verify_chain(conn, DEMO_TENANT)["intact"] is True


# ---------------------------------------------------------------------------
# Deadlock prevention: concurrent post + decision on the same invoice
# ---------------------------------------------------------------------------


def test_concurrent_post_and_decision_same_invoice_no_deadlock(client, tokens, monkeypatch):
    """Race the final approval decision against a post of the same
    invoice. Posting locks the invoice row; deciding locks
    exception + invoice rows in one FOR UPDATE join; posting never
    locks exception rows — so there is no lock cycle and the race
    must serialize: either the decision lands first (invoice
    approved, then the post succeeds) or the post lands first (409
    not-approved, then the decision approves). Either way both
    requests complete promptly, at most one posting exists, and the
    final state is consistent (posted, or approved with no posting)."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    open_exc = _open_exceptions(client, tokens, invoice_id)
    assert len(open_exc) == 2
    first = _decide_one(client, tokens, open_exc[0]["id"], "approve", "p7-race-dec-0")
    assert first.status_code == 200, first.text
    barrier = Barrier(2)
    started = time.monotonic()

    def decide():
        with _thread_client() as c:
            barrier.wait(timeout=30)
            return _decide_one(c, tokens, open_exc[1]["id"], "approve", "p7-race-dec-1").status_code

    def post():
        with _thread_client() as c:
            barrier.wait(timeout=30)
            return c.post(
                f"/api/v1/invoices/{invoice_id}/post",
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": "p7-race-post-1",
                },
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_decide = pool.submit(decide)
        fut_post = pool.submit(post)
        decide_code = fut_decide.result(timeout=60)
        post_code = fut_post.result(timeout=60)
    elapsed = time.monotonic() - started
    assert elapsed < 20, f"post+decision race took {elapsed:.1f}s — possible deadlock"
    assert decide_code == 200, f"decision failed with {decide_code}"
    assert post_code in (200, 409), f"unexpected post status {post_code}"
    final = _invoice_status(client, tokens, invoice_id)
    if post_code == 200:
        assert final == "posted"
        assert _erp_posting_count() == 1
        assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    else:
        # Post ran before the approval landed; invoice stays approved.
        assert final == "approved", final
        assert _erp_posting_count() == 0
    with get_conn() as conn:
        assert audit_log.verify_chain(conn, DEMO_TENANT)["intact"] is True


# ---------------------------------------------------------------------------
# Divergent replay state: posted row, invoice still approved (§10.1)
# ---------------------------------------------------------------------------


def test_replay_of_divergent_posted_row_reconciles_invoice_status(client, tokens, monkeypatch):
    """A ``posted`` row exists while the invoice is still ``approved``
    (out-of-band here; the real-adapter crash-between-commit-and-
    response case). The replay must reconcile, not just report:
    the invoice flips to ``posted`` and exactly one
    ``invoice_posted`` audit event is written, atomically with the
    replay — a replay must never return "posted" while the invoice
    row still says "approved". The adapter is not called again."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []

    def never_call(conn, tenant_id, invoice_id_, idempotency_key, invoice_number):
        calls.append(idempotency_key)
        raise AssertionError("adapter called on a replay — blind re-send")

    monkeypatch.setattr(erp_module, "post_draft", never_call)
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.erp_postings"
            " (tenant_id, invoice_id, adapter, idempotency_key, status, response)"
            " VALUES (%s, %s, 'mock', 'p7-divergent-1', 'posted',"
            '  \'{"posted": true, "draft_id": "MOCK-DIVERGENT",'
            '   "adapter": "mock"}\'::jsonb)',
            (DEMO_TENANT, UUID(invoice_id)),
        )
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    resp = _post(client, tokens, invoice_id, key="p7-divergent-1")
    assert resp.status_code == 200, resp.text
    assert resp.json()["replayed"] is True
    assert resp.json()["draft_id"] == "MOCK-DIVERGENT"
    assert calls == [], calls
    assert _invoice_status(client, tokens, invoice_id) == "posted"
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    assert _erp_posting_count() == 1
    types = _audit_event_types(invoice_id)
    assert types.count("invoice_posted") == 1
    with get_conn() as conn:
        assert audit_log.verify_chain(conn, DEMO_TENANT)["intact"] is True


def test_replay_of_posted_row_on_posted_invoice_writes_no_second_event(client, tokens, monkeypatch):
    """Guard: when the invoice is already ``posted``, a replay stays
    a pure replay — no status change, no second audit event."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="p7-divergent-2")
    assert first.status_code == 200, first.text
    assert first.json()["replayed"] is False
    second = _post(client, tokens, invoice_id, key="p7-divergent-2")
    assert second.status_code == 200, second.text
    assert second.json()["replayed"] is True
    assert _invoice_status(client, tokens, invoice_id) == "posted"
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    assert _erp_posting_count() == 1


def test_adapter_level_replay_also_reconciles_invoice_status(client, tokens, monkeypatch):
    """The reconcile must also fire on the adapter-call replay path:
    if a ``posted`` row appears between the service pre-check and
    the adapter call (provider-held draft discovered mid-request),
    the adapter returns a replay — and the invoice must still flip
    to ``posted`` with its audit event, not stay ``approved``."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    real_post_draft = erp_module.post_draft

    def fake(conn, tenant_id, invoice_id_, idempotency_key, invoice_number):
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.erp_postings"
                " (tenant_id, invoice_id, adapter, idempotency_key, status, response)"
                " VALUES (%s, %s, 'mock', %s, 'posted',"
                '  \'{"posted": true, "draft_id": "MOCK-MIDREQUEST",'
                '   "adapter": "mock"}\'::jsonb)',
                (tenant_id, invoice_id_, idempotency_key),
            )
        return real_post_draft(conn, tenant_id, invoice_id_, idempotency_key, invoice_number)

    monkeypatch.setattr(erp_module, "post_draft", fake)
    resp = _post(client, tokens, invoice_id, key="p7-divergent-3")
    assert resp.status_code == 200, resp.text
    assert resp.json()["replayed"] is True
    assert resp.json()["draft_id"] == "MOCK-MIDREQUEST"
    assert _invoice_status(client, tokens, invoice_id) == "posted"
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    assert _erp_posting_count() == 1
    with get_conn() as conn:
        assert audit_log.verify_chain(conn, DEMO_TENANT)["intact"] is True


# ---------------------------------------------------------------------------
# Idempotency-key validation: blank / whitespace-only keys
# ---------------------------------------------------------------------------


def test_whitespace_only_idempotency_key_is_400(client, tokens, monkeypatch):
    """A whitespace-only Idempotency-Key is not a key: 400
    VALIDATION_ERROR, no posting row, invoice stays approved."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "   ",
        },
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _erp_posting_count() == 0
    assert _invoice_status(client, tokens, invoice_id) == "approved"


# ---------------------------------------------------------------------------
# Failed-post record: durable, queryable, visible without a re-post
# ---------------------------------------------------------------------------


def test_failed_post_record_is_queryable_by_key(client, tokens, monkeypatch):
    """A failed post writes a durable record retrievable by
    (tenant_id, idempotency_key) — status 'failed', error code,
    transient flag, attempt count — plus an invoice_posting_failed
    audit event, all without performing (or scheduling) any repeat
    financial action: the invoice stays approved and no draft
    exists."""
    from .test_p1_reliability import _fail_then_delegate

    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate([], fail_times=99))
    resp = _post(client, tokens, invoice_id, key="p7-failed-visible-1")
    assert resp.status_code == 502, resp.text
    row = _posting_row("p7-failed-visible-1")
    assert row is not None, "failed posting row missing"
    assert row["status"] == "failed"
    assert row["response"]["posted"] is False
    assert row["response"]["adapter_error_code"] == "ERP_TIMEOUT"
    assert row["response"]["transient"] is True
    assert row["response"]["attempts"] == 1
    assert "error" in row["response"]
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 1
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    # Visibility is read-only: re-reading the record changes nothing.
    assert _posting_row("p7-failed-visible-1")["status"] == "failed"
    assert _erp_posting_count() == 1
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT status FROM public.erp_postings WHERE tenant_id = %s AND idempotency_key = %s",
            (DEMO_TENANT, "p7-failed-visible-1"),
        )
        assert cur.fetchone()["status"] == "failed"
