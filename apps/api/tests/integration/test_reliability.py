"""Integration tests: reliability fixes (master prompt Phases 5 + 7).

- rematch refuses terminal invoices (approved / rejected / posted)
- CSV export is capped instead of unbounded
- ERP posting re-verifies the stored approval against the CURRENT
  total / currency / decider limit, and enforces poster SoD
- concurrent MCP tool calls keep the audit hash chain intact
- a hung extractor fails the upload fast instead of hanging the request

All tests use synthetic data only. Direct-SQL state mutations (the
approved invoice whose total/currency/limit changed after approval)
simulate a correction path that forgot to reset the invoice status —
the posting re-check must stay safe even then.
"""

import time
from threading import Barrier, Thread
from uuid import UUID

import psycopg
from psycopg.rows import dict_row

from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import audit_log
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    ADMIN,
    APPROVER,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _sql(sql: str, params: tuple = ()) -> None:
    """Direct superuser SQL (fixture setup, bypasses RLS)."""
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(sql, params)


def _upload_exception_invoice(client, tokens, monkeypatch, uploader="clerk@demo.test"):
    """Upload an invoice that matches with two open exceptions."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150"),
    )
    resp = upload_invoice(client, tokens[uploader])
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    return resp.json()["id"]


def _approve_all(client, tokens, invoice_id, decider="approver@demo.test"):
    """Approve every open exception on the invoice as the decider."""
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens[decider]),
    ).json()["items"]
    open_exc = [e for e in exc_list if e["invoice_id"] == invoice_id]
    assert len(open_exc) == 2  # PRICE_ABOVE_CONTRACT + PRICE_ABOVE_PO
    for i, e in enumerate(open_exc):
        decide = client.post(
            f"/api/v1/exceptions/{e['id']}/decision",
            json={"decision": "approve", "reason": "Agreed."},
            headers={
                **auth_headers(tokens[decider]),
                "Idempotency-Key": f"rel-dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text


def _reject_all(client, tokens, invoice_id, decider="approver@demo.test"):
    """Reject every open exception on the invoice as the decider."""
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens[decider]),
    ).json()["items"]
    open_exc = [e for e in exc_list if e["invoice_id"] == invoice_id]
    assert len(open_exc) == 2
    for i, e in enumerate(open_exc):
        decide = client.post(
            f"/api/v1/exceptions/{e['id']}/decision",
            json={"decision": "reject", "reason": "Not agreed."},
            headers={
                **auth_headers(tokens[decider]),
                "Idempotency-Key": f"rel-rej-{i}",
            },
        )
        assert decide.status_code == 200, decide.text


def _approved_invoice(
    client, tokens, monkeypatch, uploader="clerk@demo.test", decider="approver@demo.test"
):
    """Upload an exception invoice and approve all its exceptions."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch, uploader)
    _approve_all(client, tokens, invoice_id, decider)
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens[decider]),
    )
    assert detail.json()["status"] == "approved"
    return invoice_id


def _post(client, tokens, invoice_id, poster="approver@demo.test", key="rel-post-1"):
    return client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={**auth_headers(tokens[poster]), "Idempotency-Key": key},
    )


def _erp_posting_count():
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.erp_postings WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        return int(cur.fetchone()[0])


def _invoice_status(client, tokens, invoice_id):
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    return detail.json()["status"]


# ---------------------------------------------------------------------------
# Fix 1 — rematch refuses terminal invoices
# ---------------------------------------------------------------------------


def test_rematch_approved_invoice_refused_409(client, tokens, monkeypatch):
    """An approved invoice cannot be rematched back into the queue."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_status(client, tokens, invoice_id) == "approved"


def test_rematch_rejected_invoice_refused_409(client, tokens, monkeypatch):
    """A rejected invoice cannot be rematched either."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    _reject_all(client, tokens, invoice_id)
    assert _invoice_status(client, tokens, invoice_id) == "rejected"
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_status(client, tokens, invoice_id) == "rejected"


def test_rematch_posted_invoice_refused_409(client, tokens, monkeypatch):
    """A posted invoice cannot be rematched either."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 200, post.text
    assert _invoice_status(client, tokens, invoice_id) == "posted"
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_status(client, tokens, invoice_id) == "posted"


def test_rematch_open_exception_invoice_still_works(client, tokens, monkeypatch):
    """Control: rematch on a non-terminal invoice still succeeds."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    assert _invoice_status(client, tokens, invoice_id) == "exception"


# ---------------------------------------------------------------------------
# Fix 2 — CSV export is capped
# ---------------------------------------------------------------------------


def test_csv_export_capped_at_max_rows(client, tokens, monkeypatch):
    """Export returns at most CSV_EXPORT_MAX_ROWS data rows."""
    monkeypatch.setattr(invoice_service, "CSV_EXPORT_MAX_ROWS", 2)
    for i in range(1, 4):
        _sql(
            "INSERT INTO public.invoices"
            " (tenant_id, invoice_number, status, file_sha256, uploaded_by)"
            " VALUES (%s, %s, 'matched', %s, %s)",
            (DEMO_TENANT, f"INV-CAP-{i}", f"c{i}" + "0" * 62, ADMIN),
        )
    resp = client.get(
        "/api/v1/invoices/export?format=csv",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200
    lines = resp.text.strip().splitlines()
    assert lines[0].startswith("invoice_number,invoice_date")
    assert len(lines) == 3, lines  # header + 2 capped rows, not 3


# ---------------------------------------------------------------------------
# Fix 3 — ERP posting re-verifies the stored approval
# ---------------------------------------------------------------------------


def test_posting_happy_path_still_posts(client, tokens, monkeypatch):
    """Control: a still-valid approval posts exactly once."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 200, post.text
    assert post.json()["status"] == "posted"
    assert post.json()["replayed"] is False
    assert _erp_posting_count() == 1


def test_posting_refused_when_total_corrected_above_limit(client, tokens, monkeypatch):
    """Approval was valid at decision time; the total has since grown
    past the decider's PKR 500,000 limit — posting must refuse."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.invoices SET total = 900000 WHERE id = %s",
        (invoice_id,),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"
    assert _invoice_status(client, tokens, invoice_id) == "approved"
    assert _erp_posting_count() == 0


def test_posting_refused_when_currency_changed_to_usd(client, tokens, monkeypatch):
    """The invoice is now USD; a PKR limit must never be applied to it."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.invoices SET currency = 'USD' WHERE id = %s",
        (invoice_id,),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"
    assert _erp_posting_count() == 0


def test_posting_refused_when_decider_limit_lowered(client, tokens, monkeypatch):
    """The decider's limit has since been lowered below the total."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.memberships SET approval_limit = 100 WHERE tenant_id = %s AND user_id = %s",
        (DEMO_TENANT, APPROVER),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"
    assert _erp_posting_count() == 0


def test_posting_refused_when_total_missing(client, tokens, monkeypatch):
    """A NULL total cannot be posted: there is nothing valid to pay."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.invoices SET total = NULL WHERE id = %s",
        (invoice_id,),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "INVOICE_TOTAL_MISSING"
    assert _erp_posting_count() == 0


def test_posting_refused_when_total_zero(client, tokens, monkeypatch):
    """A zero total cannot be posted; it needs a separate workflow."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.invoices SET total = 0 WHERE id = %s",
        (invoice_id,),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    assert _erp_posting_count() == 0


def test_posting_refused_when_poster_is_uploader(client, tokens, monkeypatch):
    """The uploader cannot post their own invoice, even if an admin
    approved it — segregation of duties applies at posting too."""
    invoice_id = _approved_invoice(
        client,
        tokens,
        monkeypatch,
        uploader="approver@demo.test",
        decider="admin@demo.test",
    )
    post = _post(client, tokens, invoice_id, poster="approver@demo.test")
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"
    assert _erp_posting_count() == 0


def test_posting_refused_when_poster_edited_fields_last(client, tokens, monkeypatch):
    """The last field editor cannot post either: they could have
    changed the amount after approval. The audit event is appended
    through the real writer so the chain stays intact."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    # write_audit reads the previous hash as row["hash"], so this
    # connection needs the dict row factory like every other direct
    # connection in the suite (db.get_conn, test_rls, test_rls_app_role).
    with psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn:
        audit_log.write_audit(
            conn,
            DEMO_TENANT,
            ADMIN,
            "invoice_fields_updated",
            "invoice",
            UUID(invoice_id),
            {"fields": ["total"], "changes": []},
        )
    post = _post(client, tokens, invoice_id, poster="admin@demo.test")
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"
    assert _erp_posting_count() == 0


# ---------------------------------------------------------------------------
# Fix 4 — concurrent MCP tool calls keep the audit chain intact
# ---------------------------------------------------------------------------


def test_concurrent_mcp_tool_calls_keep_audit_chain_intact(client, tokens):
    """Twelve simultaneous MCP reads on one tenant: every audit row
    must chain onto its true predecessor (verify_chain intact)."""
    from ap_invoice.mcp_server import store

    resp = upload_invoice(
        client,
        tokens["clerk@demo.test"],
        content=b"mcp invoice",
        filename="mcp.txt",
    )
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]

    errors: list[BaseException] = []
    barrier = Barrier(12)

    def call() -> None:
        try:
            barrier.wait(timeout=30)
            store.get_invoice_data(invoice_id)
        except BaseException as exc:  # noqa: BLE001 — collected, asserted below
            errors.append(exc)

    threads = [Thread(target=call) for _ in range(12)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)
    assert not errors, errors
    assert all(not t.is_alive() for t in threads)

    with get_conn() as conn:
        chain = audit_log.verify_chain(conn, DEMO_TENANT)
    assert chain["intact"] is True, chain
    with get_conn() as conn, conn.cursor() as cur:
        set_rls_context(conn, ADMIN)
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = 'mcp_tool_call'",
            (DEMO_TENANT,),
        )
        assert int(cur.fetchone()["n"]) == 12


# ---------------------------------------------------------------------------
# Fix 5 — a hung extractor fails the upload fast
# ---------------------------------------------------------------------------


def test_upload_with_hung_extractor_fails_fast(client, tokens, monkeypatch):
    """A stuck extractor must not hang the request: the upload fails
    safe (status 'failed', manual-entry path) within the timeout."""
    make_master_data()

    def slow_extractor(path):
        time.sleep(10)
        return extraction_dict()

    monkeypatch.setattr("ap_invoice.extraction.text.extract_invoice_txt", slow_extractor)
    monkeypatch.setattr(invoice_service, "EXTRACTION_TIMEOUT_SECONDS", 0.5)
    started = time.monotonic()
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    elapsed = time.monotonic() - started
    assert elapsed < 5, f"upload took {elapsed:.1f}s — the timeout did not fire"
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "failed"
