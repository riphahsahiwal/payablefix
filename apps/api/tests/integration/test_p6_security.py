"""Phase 6 (Final 21%) — 6.2 pinning tests for two paths the existing
suite never exercised directly.

* ERP posting by a viewer: only the clerk refusal was pinned
  (test_erp_posting); a viewer holds no posting power either and the
  attempt must leave no posting row and no ``invoice_posted`` event.
* Rematch of an approved invoice by an approver: clerk rematch and
  admin rematch were pinned (test_sec_option_a); the approver — the
  role that approved it — must refuse with the same 409
  ``INVOICE_TERMINAL`` and leave the invoice, its approvals and its
  posting ability exactly as before.
"""

from ap_invoice.main import app  # noqa: F401  (imported for TestClient parity)

from .conftest import auth_headers
from .test_erp_posting import _audit_event_count
from .test_p0_adversarial import _invoice_row, _invoice_status
from .test_reliability import _approved_invoice, _erp_posting_count, _post


def test_viewer_erp_post_is_403_and_writes_nothing(client, tokens, monkeypatch):
    """A viewer cannot post an approved invoice to ERP (403)."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    resp = _post(client, tokens, invoice_id, poster="viewer@demo.test", key="p6-viewer-post-1")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "FORBIDDEN"
    assert _erp_posting_count() == 0
    assert _audit_event_count("invoice_posted", invoice_id) == 0
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


def test_admin_posts_approver_approved_invoice(client, tokens, monkeypatch):
    """An admin can post an invoice the approver approved (P6 finding).

    The route allows approver+admin, and the posting re-check is
    documented as validating the *decider's* membership — not as
    requiring the poster to BE the decider. Before the fix this
    403d with the false message "The original decider no longer has
    a membership in this tenant": the decider lookup ran through
    repo.get_memberships under the poster's RLS context, and the
    memberships policy only ever shows a user their OWN rows, so a
    non-decider poster could never see the decider's membership.
    """
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    post = _post(client, tokens, invoice_id, poster="admin@demo.test", key="p6-admin-post-1")
    assert post.status_code == 200, post.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"
    assert _erp_posting_count() == 1


def test_approver_rematch_approved_invoice_is_409(client, tokens, monkeypatch):
    """An approver cannot rematch the invoice they approved (409)."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"
    # Posting ability survives the refused rematch.
    post = _post(client, tokens, invoice_id, key="p6-rematch-post-1")
    assert post.status_code == 200, post.text
