"""SEC workstream (24% program, Task A — Option A hardening).

Every invoice mutation path is attacked against an APPROVED invoice,
for every role: field correction (each correctable field), rematch,
re-upload of the same file, and decisions on a phantom open
exception. Approved is TERMINAL (founder decision, ADR-0008):
each path must refuse with a controlled 409 INVOICE_TERMINAL — no
DB crash, no 500, no admin override, no silent reopen, no approval
reuse after a material change — and the invoice, its approvals and
its posting ability must be exactly as before the attempt.

TDD status: the phantom-exception decision tests (§5) were written
RED against the 8dcb9a9 baseline — decide_exception had no
terminal-invoice guard, so a reject on a phantom open exception
flipped an approved invoice to 'rejected' — and are GREEN after the
guard was added (see services/exceptions.py). The rest pin
behaviour that must not regress.
"""

from threading import Barrier, Thread
from uuid import UUID, uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient

from ap_invoice.main import app

from .conftest import (
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
)
from .test_p0_adversarial import (
    _approvals_for_invoice,
    _audit_count,
    _invoice_row,
    _invoice_status,
    _open_exceptions,
)
from .test_reliability import (
    _approved_invoice,
    _post,
    _reject_all,
    _upload_exception_invoice,
)


def _patch(client, token, invoice_id, body):
    return client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json=body,
        headers=auth_headers(token),
    )


def _posted_invoice(client, tokens, monkeypatch):
    """An approved invoice that has been posted to ERP."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 200, post.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"
    return invoice_id


def _insert_phantom_open_exception(invoice_id: UUID) -> UUID:
    """An open exception on an already-approved invoice.

    Unreachable through the API (correction/rematch refuse terminal
    invoices, so no new exception can be created after approval) —
    constructed by direct SQL to test the decision guard's
    defense in depth, the same way test_posting_refused_when_any_
    exception_rejected constructs its inconsistent state.
    """
    exc_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.exceptions"
            " (id, tenant_id, invoice_id, reason_code, severity, status)"
            " VALUES (%s, %s, %s, 'TOTAL_MISMATCH', 'high', 'open')",
            (exc_id, DEMO_TENANT, invoice_id),
        )
    return exc_id


# ---------------------------------------------------------------------------
# §1 — Correction of an approved invoice, every role
# ---------------------------------------------------------------------------


def test_approver_correcting_approved_invoice_is_refused_409(client, tokens, monkeypatch):
    """Option A, approver role: the terminal guard is a state rule,
    not a role rule — an approver holds no correction power over an
    approved invoice either (clerk + admin pinned in
    test_p0_adversarial)."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["approver@demo.test"], invoice_id, {"total": "12000.00"})
    assert patch.status_code == 409, patch.text
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


def test_viewer_cannot_patch_approved_invoice(client, tokens, monkeypatch):
    """A viewer holds no correction power at all: the role gate
    refuses with 403 FORBIDDEN (not the terminal 409) and the
    invoice is untouched."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["viewer@demo.test"], invoice_id, {"total": "12000.00"})
    assert patch.status_code == 403, patch.text
    assert patch.json()["error"]["code"] == "FORBIDDEN"
    assert _invoice_row(invoice_id) == before


@pytest.mark.parametrize(
    "fields",
    [
        {"currency": "USD"},
        {"tax_total": "1.00"},
        {"subtotal": "1.00"},
        {"total": "1.00"},
        {"invoice_number": "INV-SEC-X"},
        {"po_number": "PO-1"},
        {"vendor_id": str(uuid4())},
        {
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "1",
                    "unit_price": "1",
                    "amount": "1.0000",
                }
            ]
        },
    ],
    ids=[
        "currency",
        "tax_total",
        "subtotal",
        "total",
        "invoice_number",
        "po_number",
        "vendor_id",
        "lines",
    ],
)
def test_correcting_approved_invoice_refused_for_every_field_route(
    client, tokens, monkeypatch, fields
):
    """Option A, every mutation route: each correctable field —
    total, tax, subtotal, currency, vendor, invoice number, PO
    reference, lines — is refused with 409 INVOICE_TERMINAL on an
    approved invoice. No route is a back door around the guard."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    assert _approvals_for_invoice(invoice_id) == 2
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, fields)
    assert patch.status_code == 409, patch.text
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _approvals_for_invoice(invoice_id) == 2
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0


# ---------------------------------------------------------------------------
# §2 — Repeated + concurrent attempts on an approved invoice
# ---------------------------------------------------------------------------


def test_repeated_correction_attempts_on_approved_all_refused_no_audit(client, tokens, monkeypatch):
    """Five blocked attempts (clerk, approver, admin, mixed fields)
    all refuse with 409; none writes a correction audit event, none
    moves the row, and the approvals stay valid."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    attempts = [
        (tokens["clerk@demo.test"], {"total": "12000.00"}),
        (tokens["approver@demo.test"], {"currency": "USD"}),
        (tokens["admin@demo.test"], {"tax_total": "1.00"}),
        (tokens["clerk@demo.test"], {"invoice_number": "INV-SEC-REPEAT"}),
        (
            tokens["admin@demo.test"],
            {"lines": [{"line_no": 1, "qty": "1", "unit_price": "1", "amount": "1.0000"}]},
        ),
    ]
    for token, fields in attempts:
        patch = _patch(client, token, invoice_id, fields)
        assert patch.status_code == 409, patch.text
        assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _approvals_for_invoice(invoice_id) == 2
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


def test_concurrent_corrections_on_approved_all_refused_state_unchanged(
    client, tokens, monkeypatch
):
    """Two clerks correcting the same approved invoice at once: the
    FOR UPDATE lock serializes them and both get 409 — no interleaved
    line DELETE + INSERT, no partial write, no audit event."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    barrier = Barrier(2)
    results: dict[str, int] = {}

    def _attempt(name, fields):
        barrier.wait(timeout=30)
        with TestClient(app, raise_server_exceptions=False) as c:
            resp = _patch(c, tokens["clerk@demo.test"], invoice_id, fields)
            results[name] = resp.status_code

    t1 = Thread(target=_attempt, args=("total", {"total": "12000.00"}))
    t2 = Thread(
        target=_attempt,
        args=(
            "lines",
            {"lines": [{"line_no": 1, "qty": "1", "unit_price": "1", "amount": "1.0000"}]},
        ),
    )
    t1.start()
    t2.start()
    t1.join(timeout=60)
    t2.join(timeout=60)
    assert sorted(results.values()) == [409, 409], results
    assert _invoice_row(invoice_id) == before
    assert _approvals_for_invoice(invoice_id) == 2
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0


def test_concurrent_rematches_on_approved_all_refused(client, tokens, monkeypatch):
    """Two concurrent rematches of an approved invoice both refuse
    with 409 and leave the invoice approved."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    barrier = Barrier(2)
    results: dict[str, int] = {}

    def _attempt(name):
        barrier.wait(timeout=30)
        with TestClient(app, raise_server_exceptions=False) as c:
            resp = c.post(
                f"/api/v1/invoices/{invoice_id}/rematch",
                headers=auth_headers(tokens["clerk@demo.test"]),
            )
            results[name] = resp.status_code

    t1 = Thread(target=_attempt, args=("a",))
    t2 = Thread(target=_attempt, args=("b",))
    t1.start()
    t2.start()
    t1.join(timeout=60)
    t2.join(timeout=60)
    assert sorted(results.values()) == [409, 409], results
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


# ---------------------------------------------------------------------------
# §3 — Rejected / posted invoices: same terminal rule, all roles
# ---------------------------------------------------------------------------


def test_correcting_rejected_invoice_is_refused_409(client, tokens, monkeypatch):
    """A rejected invoice is terminal for correction too (posted was
    pinned in test_corrections, approved in test_p0_adversarial):
    the refusal keeps the rejection final."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    _reject_all(client, tokens, invoice_id)
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "rejected"
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"total": "12000.00"})
    assert patch.status_code == 409, patch.text
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "rejected"


def test_correcting_posted_invoice_refused_for_approver_and_admin(client, tokens, monkeypatch):
    """A posted invoice is terminal for every role — approver and
    admin attempts refuse just like the clerk attempt pinned in
    test_corrections, and the posted state is preserved."""
    invoice_id = _posted_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    for email in ("approver@demo.test", "admin@demo.test"):
        patch = _patch(client, tokens[email], invoice_id, {"total": "1.00"})
        assert patch.status_code == 409, patch.text
        assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"


def test_rematch_approved_invoice_refused_for_admin(client, tokens, monkeypatch):
    """Rematch of an approved invoice refuses for admin too (clerk
    pinned in test_p0_adversarial / test_reliability)."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before


# ---------------------------------------------------------------------------
# §4 — Upload replacement: the same file cannot replace an approved invoice
# ---------------------------------------------------------------------------


def test_reupload_same_file_after_approval_is_duplicate_and_approved_unchanged(
    client, tokens, monkeypatch
):
    """Re-uploading the exact file of an approved invoice is a 409
    DUPLICATE_FILE, not an upload replacement: the approved invoice
    keeps its status and values, and no second invoice row appears."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert int(cur.fetchone()[0]) == 1
    from .conftest import upload_invoice

    again = upload_invoice(client, tokens["clerk@demo.test"])
    assert again.status_code == 409, again.text
    assert again.json()["error"]["code"] == "DUPLICATE_FILE"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert int(cur.fetchone()[0]) == 1


# ---------------------------------------------------------------------------
# §5 — Decisions on a phantom open exception (defense in depth; RED)
# ---------------------------------------------------------------------------


def test_reject_on_phantom_open_exception_of_approved_invoice_is_refused(
    client, tokens, monkeypatch
):
    """RED on the 8dcb9a9 baseline: an open exception on an approved
    invoice is inconsistent state (no API path can create one), and
    rejecting it must NOT silently un-approve the invoice. The
    decision is refused with 409 INVOICE_TERMINAL and the invoice
    stays approved with both approvals intact."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    exc_id = _insert_phantom_open_exception(UUID(invoice_id))
    before = _invoice_row(invoice_id)
    decide = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "reject", "reason": "Not agreed after all."},
        headers={
            **auth_headers(tokens["admin@demo.test"]),
            "Idempotency-Key": "sec-phantom-rej",
        },
    )
    assert decide.status_code == 409, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"
    assert _approvals_for_invoice(invoice_id) == 2


def test_approve_on_phantom_open_exception_of_approved_invoice_is_refused(
    client, tokens, monkeypatch
):
    """Same inconsistent state, approve side: no new approval may be
    recorded against an already-approved invoice. Refused 409."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    exc_id = _insert_phantom_open_exception(UUID(invoice_id))
    before = _invoice_row(invoice_id)
    decide = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "sec-phantom-appr",
        },
    )
    assert decide.status_code == 409, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _approvals_for_invoice(invoice_id) == 2


def test_decide_on_phantom_open_exception_of_posted_invoice_is_refused(client, tokens, monkeypatch):
    """A posted invoice is terminal for decisions too: a phantom open
    exception on it cannot be approved or rejected back into the
    queue. The invoice stays posted."""
    invoice_id = _posted_invoice(client, tokens, monkeypatch)
    exc_id = _insert_phantom_open_exception(UUID(invoice_id))
    decide = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "reject", "reason": "Not agreed after all."},
        headers={
            **auth_headers(tokens["admin@demo.test"]),
            "Idempotency-Key": "sec-phantom-posted",
        },
    )
    assert decide.status_code == 409, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"


def test_decide_on_open_exception_of_rejected_invoice_still_allowed(client, tokens, monkeypatch):
    """Control for §5: the terminal-decision guard must NOT cover
    'rejected' invoices — deciding the remaining open exceptions
    of a rejected invoice is the P0 test-1 flow (the decisions are
    recorded, the invoice stays rejected)."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    assert len(exc) == 2
    first = client.post(
        f"/api/v1/exceptions/{exc[0]['id']}/decision",
        json={"decision": "reject", "reason": "Price wrong."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "sec-rej-ctl-1",
        },
    )
    assert first.status_code == 200, first.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "rejected"
    second = client.post(
        f"/api/v1/exceptions/{exc[1]['id']}/decision",
        json={"decision": "approve", "reason": "Second line agreed."},
        headers={
            **auth_headers(tokens["admin@demo.test"]),
            "Idempotency-Key": "sec-rej-ctl-2",
        },
    )
    assert second.status_code == 200, second.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "rejected"


# ---------------------------------------------------------------------------
# §6 — Cross-tenant attempts + audit integrity + posting preservation
# ---------------------------------------------------------------------------


def test_cross_tenant_patch_and_rematch_on_approved_invoice_are_404(client, tokens, monkeypatch):
    """Another tenant's admin sees nothing: PATCH and rematch on an
    approved invoice are 404 (not 403), and the invoice is untouched."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["other@demo.test"], invoice_id, {"total": "12000.00"})
    assert patch.status_code == 404, patch.text
    assert patch.json()["error"]["code"] == "NOT_FOUND"
    rematch = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["other@demo.test"]),
    )
    assert rematch.status_code == 404, rematch.text
    assert _invoice_row(invoice_id) == before


def test_audit_chain_intact_after_blocked_attempts(client, tokens, monkeypatch):
    """Blocked 409 attempts write no audit rows of their own and
    must not disturb the hash chain: verify still reports intact."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    for fields in ({"total": "12000.00"}, {"currency": "USD"}):
        patch = _patch(client, tokens["clerk@demo.test"], invoice_id, fields)
        assert patch.status_code == 409, patch.text
    rematch = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert rematch.status_code == 409, rematch.text
    verify = client.post(
        "/api/v1/audit/verify",
        json={},
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert verify.status_code == 200, verify.text
    assert verify.json()["intact"] is True


def test_posting_still_works_after_blocked_correction_and_rematch(client, tokens, monkeypatch):
    """Approval preservation end to end: blocked correction +
    blocked rematch leave the approval valid, and the invoice posts
    normally afterwards (status 'posted', one draft)."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"total": "12000.00"})
    assert patch.status_code == 409, patch.text
    rematch = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert rematch.status_code == 409, rematch.text
    post = _post(client, tokens, invoice_id, key="sec-post-after-block")
    assert post.status_code == 200, post.text
    assert post.json()["status"] == "posted"
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"
