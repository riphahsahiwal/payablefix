"""ERP posting verification, Final 24% workstream ERP (§10).

Covers what the earlier suites pin only indirectly or not at all,
all with synthetic data and the mock adapter only — no real ERP:

- V1 deadlock-fix re-verification: a failing adapter must complete
  promptly (not hang on the invoice row lock), once and under
  concurrent failures on the same key.
- Bounded lock waits: a post blocked on a held invoice-row lock
  fails fast with 503 instead of hanging forever (lock_timeout).
- R1 guard pin: even if a decision race ever left an invoice
  ``approved`` while one of its exceptions is ``rejected``, posting
  refuses it (the re-check reads the rejected count, not the status).
- R1 concurrent decide probe: approve + reject on different
  exceptions of the same invoice, repeated rounds — the invoice
  must never end ``approved`` despite a rejection.
- Failure classification: a non-ERPAdapterError (adapter bug) is
  recorded transient and retryable; repeated transient failures
  increment the attempt count and audit once per attempt; audit
  events sequence failed-before-posted with the hash chain intact.
- Reconcile-before-retry at the service level: a stored ``posted``
  row for the key replays without calling the adapter again.
- Tenant isolation of failed posting rows (RLS).
"""

import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID, uuid4

import psycopg
from psycopg.rows import dict_row

from ap_invoice.db import get_conn
from ap_invoice.integrations import erp as erp_module
from ap_invoice.services import audit_log

from .conftest import (
    APP_TEST_DSN,
    APPROVER,
    CLERK,
    DEMO_TENANT,
    OTHER_USER,
    TEST_DSN,
    auth_headers,
)
from .test_concurrency import _thread_client
from .test_p1_reliability import _audit_event_count, _posting_row
from .test_reliability import (
    _approved_invoice,
    _erp_posting_count,
    _invoice_status,
    _post,
)


def _audit_event_types(invoice_id: str) -> list[str]:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT event_type FROM public.audit_events"
            " WHERE tenant_id = %s AND entity_id = %s ORDER BY id",
            (DEMO_TENANT, UUID(invoice_id)),
        )
        return [r[0] for r in cur.fetchall()]


# ---------------------------------------------------------------------------
# V1 deadlock-fix re-verification
# ---------------------------------------------------------------------------


def test_failed_post_completes_promptly_deadlock_fix(client, tokens, monkeypatch):
    """V1 re-verification: if failure recording deadlocked on the
    invoice row lock (the pre-fix bug), this request would hang
    forever. It must complete promptly with 502 + a recorded failed
    row + a failed audit event, invoice still approved."""
    from .test_p1_reliability import _fail_then_delegate

    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate(calls, fail_times=99))
    started = time.monotonic()
    post = _post(client, tokens, invoice_id, key="erp24-fail-fast-1")
    elapsed = time.monotonic() - started
    assert post.status_code == 502, post.text
    assert elapsed < 20, f"failed post took {elapsed:.1f}s — possible lock hang"
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    row = _posting_row("erp24-fail-fast-1")
    assert row is not None and row["status"] == "failed", row
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 1
    with get_conn() as conn:
        assert audit_log.verify_chain(conn, DEMO_TENANT)["intact"] is True


def test_concurrent_failures_same_key_record_both_attempts_no_deadlock(client, tokens, monkeypatch):
    """Two simultaneous failing posts with the same key: both 502
    promptly (no deadlock, no hang), exactly one failed row with
    attempts == 2, two failed audit events, adapter called twice,
    invoice stays approved."""
    from .test_p1_reliability import _fail_then_delegate

    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate(calls, fail_times=99))
    barrier = Barrier(2)

    def attempt() -> tuple[int, float]:
        with _thread_client() as c:
            barrier.wait(timeout=30)
            started = time.monotonic()
            resp = c.post(
                f"/api/v1/invoices/{invoice_id}/post",
                headers={
                    **auth_headers(tokens["approver@demo.test"]),
                    "Idempotency-Key": "erp24-conc-fail-1",
                },
            )
            return resp.status_code, time.monotonic() - started

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    assert [r[0] for r in results] == [502, 502], results
    assert max(r[1] for r in results) < 20, results
    assert len(calls) == 2, calls
    assert _erp_posting_count() == 1
    row = _posting_row("erp24-conc-fail-1")
    assert row is not None and row["status"] == "failed", row
    assert row["response"]["attempts"] == 2, row
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 2
    assert _invoice_status(client, tokens, invoice_id) == "approved"


# ---------------------------------------------------------------------------
# Bounded lock waits (lock_timeout)
# ---------------------------------------------------------------------------


def test_post_fails_fast_when_invoice_row_locked(client, tokens, monkeypatch):
    """A post whose invoice row is locked by another transaction must
    fail fast (503 ERP_POSTING_LOCK_TIMEOUT) instead of waiting
    forever while holding a pooled connection. The invoice stays
    approved, no posting row is written, and a retry after the lock
    is released posts normally."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    holder = psycopg.connect(TEST_DSN, autocommit=False)
    try:
        with holder.cursor() as cur:
            cur.execute(
                "SELECT id FROM public.invoices WHERE id = %s FOR UPDATE",
                (UUID(invoice_id),),
            )

        def attempt() -> tuple[int, str]:
            with _thread_client() as c:
                resp = c.post(
                    f"/api/v1/invoices/{invoice_id}/post",
                    headers={
                        **auth_headers(tokens["approver@demo.test"]),
                        "Idempotency-Key": "erp24-lock-1",
                    },
                )
                body = resp.json()
                return resp.status_code, (body.get("error") or {}).get("code", "")

        started = time.monotonic()
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(attempt)
            try:
                status, code = future.result(timeout=15)
            except TimeoutError:
                # RED behaviour (no lock_timeout): the post is still
                # blocked on the row lock after 15 s. Release the
                # lock, join the thread, then fail the test.
                holder.rollback()
                status, code = future.result(timeout=20)
                raise AssertionError(
                    "post did not fail fast while the invoice row was locked"
                    f" (blocked >15s; joined result {status} {code})"
                ) from None
        elapsed = time.monotonic() - started
        assert (status, code) == (503, "ERP_POSTING_LOCK_TIMEOUT"), (status, code)
        assert elapsed < 15, f"lock-timeout post took {elapsed:.1f}s"
        assert _invoice_status(client, tokens, invoice_id) == "approved"
        assert _posting_row("erp24-lock-1") is None
        assert _erp_posting_count() == 0
    finally:
        holder.rollback()
        holder.close()
    # Retry after the lock is released posts normally with the same key.
    retry = _post(client, tokens, invoice_id, key="erp24-lock-1")
    assert retry.status_code == 200, retry.text
    assert retry.json()["replayed"] is False


# ---------------------------------------------------------------------------
# R1: posting must refuse an approved invoice with a rejected exception
# ---------------------------------------------------------------------------


def test_post_refused_when_invoice_approved_despite_rejected_exception(client, tokens, monkeypatch):
    """Fabricate the inconsistent state R1 describes (invoice
    ``approved`` while one exception is ``rejected``). The posting
    re-check reads the rejected count, not the status, so posting
    must refuse with 403 EXCEPTION_REJECTED and write no posting
    row — the race, if it ever occurred, cannot reach the ERP."""
    invoice_id = uuid4()
    exc_approved, exc_rejected = uuid4(), uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, invoice_number, currency, total, status,"
            "  file_sha256, uploaded_by)"
            " VALUES (%s, %s, 'R1-GUARD-1', 'PKR', 1000.00, 'approved', %s, %s)",
            (invoice_id, DEMO_TENANT, "c" * 64, CLERK),
        )
        cur.execute(
            "INSERT INTO public.exceptions"
            " (id, tenant_id, invoice_id, reason_code, status)"
            " VALUES (%s, %s, %s, 'PRICE_ABOVE_PO', 'approved'),"
            "        (%s, %s, %s, 'PRICE_ABOVE_CONTRACT', 'rejected')",
            (
                exc_approved,
                DEMO_TENANT,
                invoice_id,
                exc_rejected,
                DEMO_TENANT,
                invoice_id,
            ),
        )
        cur.execute(
            "INSERT INTO public.approvals"
            " (tenant_id, exception_id, decided_by, decision, reason)"
            " VALUES (%s, %s, %s, 'approve', 'Approved.'),"
            "        (%s, %s, %s, 'reject', 'Rejected.')",
            (
                DEMO_TENANT,
                exc_approved,
                APPROVER,
                DEMO_TENANT,
                exc_rejected,
                APPROVER,
            ),
        )
    resp = _post(client, tokens, str(invoice_id), key="erp24-r1-guard-1")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "EXCEPTION_REJECTED"
    assert _erp_posting_count() == 0
    assert _invoice_status(client, tokens, str(invoice_id)) == "approved"
    assert _audit_event_count("invoice_posted", invoice_id) == 0


def _fabricated_open_exception_invoice(round_no: int) -> str:
    """Direct-SQL invoice with two OPEN exceptions (no upload: the
    upload helper's master data collides on a second upload in one
    test). The decider is the seeded approver, total 1000 PKR, so
    both the approve and the reject decisions pass their guards."""
    invoice_id = uuid4()
    file_hash = hashlib.sha256(f"r1-probe-{round_no}".encode()).hexdigest()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, invoice_number, currency, total, status,"
            "  file_sha256, uploaded_by)"
            " VALUES (%s, %s, %s, 'PKR', 1000.00, 'exception', %s, %s)",
            (
                invoice_id,
                DEMO_TENANT,
                f"R1-PROBE-{round_no}",
                file_hash,
                CLERK,
            ),
        )
        cur.execute(
            "INSERT INTO public.exceptions"
            " (id, tenant_id, invoice_id, reason_code, status)"
            " VALUES (%s, %s, %s, 'PRICE_ABOVE_PO', 'open'),"
            "        (%s, %s, %s, 'PRICE_ABOVE_CONTRACT', 'open')",
            (
                uuid4(),
                DEMO_TENANT,
                invoice_id,
                uuid4(),
                DEMO_TENANT,
                invoice_id,
            ),
        )
    return str(invoice_id)


def test_concurrent_approve_and_reject_never_ends_approved(client, tokens, monkeypatch):
    """R1 probe, repeated rounds: approve one exception and reject
    the other concurrently. The invoice must end ``rejected`` every
    time — never ``approved`` despite a rejection. (decide locks
    the exception + invoice rows in one FOR UPDATE join, so the
    two decisions serialize; this probe is the live evidence.)"""
    for round_no in range(5):
        invoice_id = _fabricated_open_exception_invoice(round_no)
        exc_list = client.get(
            "/api/v1/exceptions",
            headers=auth_headers(tokens["approver@demo.test"]),
        ).json()["items"]
        open_exc = [e for e in exc_list if e["invoice_id"] == invoice_id]
        assert len(open_exc) == 2
        barrier = Barrier(2)

        def attempt(
            exc_id: str, decision: str, _barrier: Barrier = barrier, _round: int = round_no
        ) -> int:
            with _thread_client() as c:
                _barrier.wait(timeout=30)
                resp = c.post(
                    f"/api/v1/exceptions/{exc_id}/decision",
                    json={"decision": decision, "reason": "Decided."},
                    headers={
                        **auth_headers(tokens["approver@demo.test"]),
                        "Idempotency-Key": f"erp24-r1-{_round}-{decision}",
                    },
                )
                return resp.status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(
                pool.map(
                    lambda args: attempt(*args),
                    [(open_exc[0]["id"], "approve"), (open_exc[1]["id"], "reject")],
                )
            )
        assert sorted(codes) == [200, 200], (round_no, codes)
        assert _invoice_status(client, tokens, invoice_id) == "rejected", round_no
        detail = client.get(
            f"/api/v1/invoices/{invoice_id}",
            headers=auth_headers(tokens["approver@demo.test"]),
        )
        assert sorted(e["status"] for e in detail.json()["exceptions"]) == [
            "approved",
            "rejected",
        ], round_no


# ---------------------------------------------------------------------------
# Failure classification, attempt counting, audit sequencing
# ---------------------------------------------------------------------------


def test_generic_adapter_exception_recorded_transient_and_retry_posts(client, tokens, monkeypatch):
    """An adapter bug (a plain RuntimeError, not ERPAdapterError) is
    classified transient (ERP_ADAPTER_ERROR), recorded, and the
    retry with the same key posts. The adapter is called exactly
    twice — no automatic in-request retry."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    real_post_draft = erp_module.post_draft

    def fake(conn, tenant_id, invoice_id_, idempotency_key, invoice_number):
        calls.append(idempotency_key)
        if len(calls) == 1:
            raise RuntimeError("adapter bug: unexpected None")
        return real_post_draft(conn, tenant_id, invoice_id_, idempotency_key, invoice_number)

    monkeypatch.setattr(erp_module, "post_draft", fake)
    first = _post(client, tokens, invoice_id, key="erp24-generic-1")
    assert first.status_code == 502, first.text
    row = _posting_row("erp24-generic-1")
    assert row is not None and row["status"] == "failed", row
    assert row["response"]["adapter_error_code"] == "ERP_ADAPTER_ERROR", row
    assert row["response"]["transient"] is True, row
    assert row["response"]["attempts"] == 1, row
    second = _post(client, tokens, invoice_id, key="erp24-generic-1")
    assert second.status_code == 200, second.text
    assert len(calls) == 2, calls
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 1
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1


def test_repeated_transient_failures_increment_attempts_and_sequence_audit(
    client, tokens, monkeypatch
):
    """Three transient failures then success, same key: the failed
    row counts attempts 1→2→3, one invoice_posting_failed event is
    written per attempt, the adapter is called exactly four times
    (no automatic retry — each attempt is one deliberate POST), and
    the audit events sequence failed-before-posted with the hash
    chain intact."""
    from .test_p1_reliability import _fail_then_delegate

    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    calls: list[str] = []
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate(calls, fail_times=3))
    for i in range(3):
        resp = _post(client, tokens, invoice_id, key="erp24-attempts-1")
        assert resp.status_code == 502, resp.text
        row = _posting_row("erp24-attempts-1")
        assert row is not None and row["response"]["attempts"] == i + 1, row
    assert len(calls) == 3, calls
    assert _audit_event_count("invoice_posting_failed", UUID(invoice_id)) == 3
    final = _post(client, tokens, invoice_id, key="erp24-attempts-1")
    assert final.status_code == 200, final.text
    assert len(calls) == 4, calls
    assert _erp_posting_count() == 1
    assert _posting_row("erp24-attempts-1")["status"] == "posted"
    types = _audit_event_types(invoice_id)
    assert types.count("invoice_posting_failed") == 3
    assert types.index("invoice_posting_failed") < types.index("invoice_posted")
    with get_conn() as conn:
        assert audit_log.verify_chain(conn, DEMO_TENANT)["intact"] is True


# ---------------------------------------------------------------------------
# Reconcile-before-retry at the service level + tenant isolation
# ---------------------------------------------------------------------------


def test_replay_of_stored_posted_row_does_not_call_adapter(client, tokens, monkeypatch):
    """Reconcile-before-retry, service level: if a ``posted`` row
    already exists for the key (the provider holds the draft), the
    post replays it without calling the adapter again — no second
    draft, no second invoice_posted event. The adapter raising here
    would prove a blind re-send.

    Phase 7: the replay also reconciles the divergent state — the
    invoice was still ``approved`` when the stored row said
    ``posted``, so the replay flips it to ``posted`` and writes the
    one ``invoice_posted`` event (marked ``reconciled``) in the
    same transaction. A replay must never return "posted" while the
    invoice row still says "approved" (was §10.1 open gap in
    docs/erp/ERP_INTEGRATION_REQUIREMENTS.md).

    NOTE (mock boundary): the mock cannot produce a true
    unknown-outcome — its insert lives in the posting transaction,
    so a raised adapter rolls it back. This test inserts the posted
    row out-of-band to simulate the provider-held draft. A real
    adapter must implement get_draft_status + reconcile (see
    docs/erp/ERP_INTEGRATION_REQUIREMENTS.md); the service-level
    pre-check pinned here is the mock's equivalent."""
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
            " VALUES (%s, %s, 'mock', 'erp24-reconcile-1', 'posted',"
            '  \'{"posted": true, "draft_id": "MOCK-OUTOFBAND",'
            '   "adapter": "mock"}\'::jsonb)',
            (DEMO_TENANT, UUID(invoice_id)),
        )
    resp = _post(client, tokens, invoice_id, key="erp24-reconcile-1")
    assert resp.status_code == 200, resp.text
    assert resp.json()["replayed"] is True
    assert resp.json()["draft_id"] == "MOCK-OUTOFBAND"
    assert calls == [], calls
    # Reconcile: the stored draft existed but the invoice was still
    # 'approved' — the replay flips it and writes the one event.
    assert _invoice_status(client, tokens, invoice_id) == "posted"
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    assert _erp_posting_count() == 1


def test_failed_posting_row_is_invisible_across_tenants(client, tokens, monkeypatch):
    """A failed posting row is subject to the same RLS as a posted
    row: another tenant's user sees zero erp_postings rows."""
    from .test_p1_reliability import _fail_then_delegate

    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    monkeypatch.setattr(erp_module, "post_draft", _fail_then_delegate([], fail_times=99))
    post = _post(client, tokens, invoice_id, key="erp24-rls-fail-1")
    assert post.status_code == 502, post.text
    assert _posting_row("erp24-rls-fail-1")["status"] == "failed"
    conn = psycopg.connect(APP_TEST_DSN, autocommit=True, row_factory=dict_row)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('request.jwt.claims', %s, false)",
                (f'{{"sub": "{OTHER_USER}"}}',),
            )
            cur.execute("SELECT count(*) AS n FROM public.erp_postings")
            assert int(cur.fetchone()["n"]) == 0
    finally:
        conn.close()
