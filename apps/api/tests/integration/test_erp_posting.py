"""Integration tests: ERP mock-adapter contract (master prompt Phase 6).

Pins the adapter contract from docs/erp/CONTRACT_TEST_PLAN.md
against the merged reliability behavior (posting-time approval
re-check, on branch fix/matching-reliability). Helpers are shared
with test_reliability.py rather than duplicated.

Covered here: idempotency replay (same request, fresh client),
missing-key rejection, key mismatch 409, per-tenant key scoping,
second-post-with-new-key conflict, cross-tenant 404, RLS invisibility
of posting rows, and audit evidence for posts/replays/rejections.

Deliberately NOT covered (no such mechanism exists in the code, so
there is nothing to pin — see the plan §3–§5 and the ledger):
- failed-post recording (no invoice_post_failed event exists),
- adapter timeouts (the mock makes no network call and cannot time out),
- retry bounds (there is no retry loop; a failed post stays failed
  until a human retries it — see docs/erp/INTEGRATION_DESIGN.md §4).
The different-key concurrency race is already covered by
test_concurrency.py::test_concurrent_posts_different_keys_both_rejected_after_first
and is not duplicated here.

All tests use synthetic data only.
"""

from uuid import UUID, uuid4

import psycopg
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from ap_invoice.db import get_conn
from ap_invoice.main import app
from ap_invoice.services import audit_log

from .conftest import (
    APP_TEST_DSN,
    CLERK,
    DEMO_TENANT,
    OTHER_TENANT,
    OTHER_USER,
    TEST_DSN,
    auth_headers,
)
from .test_reliability import _approved_invoice, _erp_posting_count, _post


def _audit_event_count(event_type: str, entity_id: UUID) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = %s AND entity_id = %s",
            (DEMO_TENANT, event_type, entity_id),
        )
        return int(cur.fetchone()[0])


def _other_tenant_approved_invoice() -> str:
    """Fabricate an approved invoice in OTHER_TENANT via direct SQL.

    The uploader is the demo clerk (only the auth.users FK matters)
    and the decider is OTHER_USER (admin in OTHER_TENANT), so the
    posting re-check passes when OTHER_USER posts it. No exceptions
    flow is run — this is a contract fixture, not a matching test.

    Phase 4a (FR-38): the posting re-check applies the fail-closed
    approval-limit rule to admin deciders too, so the decider needs
    a finite limit — the seeded OTHER_USER admin has none, so this
    fixture sets one (PKR 10,000,000, the same as the demo admin).
    """
    invoice_id = uuid4()
    exception_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.memberships SET approval_limit = '10000000.00'"
            " WHERE user_id = %s AND tenant_id = %s",
            (OTHER_USER, OTHER_TENANT),
        )
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, invoice_number, currency, total, status,"
            "  file_sha256, uploaded_by)"
            " VALUES (%s, %s, %s, 'PKR', 1000.00, 'approved', %s, %s)",
            (
                invoice_id,
                OTHER_TENANT,
                "OTHER-1001",
                "a" * 64,
                CLERK,
            ),
        )
        cur.execute(
            "INSERT INTO public.exceptions"
            " (id, tenant_id, invoice_id, reason_code, status)"
            " VALUES (%s, %s, %s, 'PRICE_ABOVE_PO', 'approved')",
            (exception_id, OTHER_TENANT, invoice_id),
        )
        cur.execute(
            "INSERT INTO public.approvals"
            " (tenant_id, exception_id, decided_by, decision, reason)"
            " VALUES (%s, %s, %s, 'approve', 'Contract fixture.')",
            (OTHER_TENANT, exception_id, OTHER_USER),
        )
    return str(invoice_id)


# ---------------------------------------------------------------------------
# §1 — Idempotency replay
# ---------------------------------------------------------------------------


def test_post_replay_returns_stored_draft(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="erp-replay-1")
    assert first.status_code == 200, first.text
    assert first.json()["replayed"] is False
    draft_id = first.json()["draft_id"]

    second = _post(client, tokens, invoice_id, key="erp-replay-1")
    assert second.status_code == 200, second.text
    assert second.json()["replayed"] is True
    assert second.json()["draft_id"] == draft_id
    assert _erp_posting_count() == 1
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert detail.json()["status"] == "posted"


def test_post_replay_after_restart_keeps_one_draft(client, tokens, monkeypatch):
    """The replay must survive the request boundary, not just live in
    memory — so the second post goes through a fresh client."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="erp-replay-2")
    assert first.status_code == 200, first.text

    fresh = TestClient(app, raise_server_exceptions=False)
    second = fresh.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "erp-replay-2",
        },
    )
    assert second.status_code == 200, second.text
    assert second.json()["replayed"] is True
    assert second.json()["draft_id"] == first.json()["draft_id"]
    assert _erp_posting_count() == 1


def test_missing_idempotency_key_is_400(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _erp_posting_count() == 0


# ---------------------------------------------------------------------------
# §2 — Mismatch (409) and per-tenant key scoping
# ---------------------------------------------------------------------------


def test_same_key_different_invoice_is_409(client, tokens, monkeypatch):
    invoice_a = _approved_invoice(client, tokens, monkeypatch)
    # Invoice B is fabricated by direct SQL, not a second upload: the
    # upload helper's master data (vendor tax_id 'NTN-1000000', PO-1)
    # is fixed, so a second upload in the same test would collide on
    # the vendor unique constraint. The mismatch check fires before
    # any approval re-check, so B needs no approval row here.
    invoice_b = str(uuid4())
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, invoice_number, currency, total, status,"
            "  file_sha256, uploaded_by)"
            " VALUES (%s, %s, %s, 'PKR', 5000.00, 'approved', %s, %s)",
            (invoice_b, DEMO_TENANT, "INV-B-1", "b" * 64, CLERK),
        )
    first = _post(client, tokens, invoice_a, key="erp-mismatch-1")
    assert first.status_code == 200, first.text

    second = _post(client, tokens, invoice_b, key="erp-mismatch-1")
    assert second.status_code == 409, second.text
    assert second.json()["error"]["code"] == "IDEMPOTENCY_REPLAY_MISMATCH"
    detail = client.get(
        f"/api/v1/invoices/{invoice_b}",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert detail.json()["status"] == "approved"
    assert _erp_posting_count() == 1


def test_key_reuse_across_tenants_is_isolated(client, tokens, monkeypatch):
    """Keys are scoped per tenant: the same key in OTHER_TENANT posts
    its own draft and leaves the demo tenant's row untouched."""
    invoice_demo = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_demo, key="erp-shared-key")
    assert first.status_code == 200, first.text

    invoice_other = _other_tenant_approved_invoice()
    second = client.post(
        f"/api/v1/invoices/{invoice_other}/post",
        headers={
            **auth_headers(tokens["other@demo.test"]),
            "Idempotency-Key": "erp-shared-key",
        },
    )
    assert second.status_code == 200, second.text
    assert second.json()["replayed"] is False
    # The mock draft_id is sha256(idempotency_key) only, so the same
    # key yields the same draft_id in both tenants — that is expected
    # mock behavior, not a collision. What must differ is the posting
    # row: each tenant holds its own row for its own invoice.
    assert second.json()["draft_id"] == first.json()["draft_id"]
    assert _erp_posting_count() == 1
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT invoice_id FROM public.erp_postings WHERE tenant_id = %s",
            (OTHER_TENANT,),
        )
        assert str(cur.fetchone()[0]) == invoice_other
        cur.execute(
            "SELECT invoice_id FROM public.erp_postings WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert str(cur.fetchone()[0]) == invoice_demo


# ---------------------------------------------------------------------------
# §3 — Duplicate-posting prevention
# ---------------------------------------------------------------------------


def test_second_post_with_new_key_is_409_conflict(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="erp-dup-1")
    assert first.status_code == 200, first.text

    # A fresh key does not help: the status gate, not the key, refuses it.
    second = _post(client, tokens, invoice_id, key="erp-dup-2")
    assert second.status_code == 409, second.text
    assert second.json()["error"]["code"] == "CONFLICT"
    assert _erp_posting_count() == 1


# ---------------------------------------------------------------------------
# §6 — Tenant isolation
# ---------------------------------------------------------------------------


def test_post_other_tenants_invoice_is_404(client, tokens, monkeypatch):
    invoice_other = _other_tenant_approved_invoice()
    resp = _post(client, tokens, invoice_other, key="erp-xtenant-1")
    assert resp.status_code == 404, resp.text
    assert resp.json()["error"]["code"] == "NOT_FOUND"
    assert _erp_posting_count() == 0


def test_posting_row_is_invisible_across_tenants(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="erp-rls-1")
    assert first.status_code == 200, first.text

    # Read erp_postings as the app role with the OTHER_TENANT user's
    # claims: RLS must hide the demo tenant's row entirely.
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


# ---------------------------------------------------------------------------
# §7 — Audit evidence
# ---------------------------------------------------------------------------


def test_successful_post_writes_invoice_posted_event(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="erp-audit-1")
    assert first.status_code == 200, first.text

    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT payload FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = 'invoice_posted'"
            " AND entity_id = %s",
            (DEMO_TENANT, UUID(invoice_id)),
        )
        payload = cur.fetchone()[0]
    assert payload["draft_id"] == first.json()["draft_id"]
    assert payload["adapter"] == "mock"

    with get_conn() as conn:
        chain = audit_log.verify_chain(conn, DEMO_TENANT)
    assert chain["intact"] is True, chain


def test_replay_writes_no_second_post_event(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    first = _post(client, tokens, invoice_id, key="erp-audit-2")
    assert first.status_code == 200, first.text
    second = _post(client, tokens, invoice_id, key="erp-audit-2")
    assert second.status_code == 200 and second.json()["replayed"] is True
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 1


def test_post_by_non_approver_is_rejected_and_not_audited_as_post(client, tokens, monkeypatch):
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    resp = _post(client, tokens, invoice_id, poster="clerk@demo.test", key="erp-audit-3")
    assert resp.status_code == 403, resp.text
    assert _audit_event_count("invoice_posted", UUID(invoice_id)) == 0
    assert _erp_posting_count() == 0
