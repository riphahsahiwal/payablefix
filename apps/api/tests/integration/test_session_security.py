"""Session-security integration tests (§8): token expiry, role changes.

Verification tests for behaviour the implementation already provides —
they pin it so a regression cannot slip through silently:

* an expired stub token is rejected (401) and behaves as
  unauthenticated — the browser then clears it and redirects to /login
  (covered in the browser by e2e/session-security.spec.ts);
* a membership role change takes effect on the NEXT request with the
  SAME token — the API re-reads memberships per request
  (``deps._load_user``) and never caches a role in the token;
* removing a membership blocks the still-unexpired token (403).
"""

from uuid import uuid4

import psycopg

from ap_invoice.auth import create_token
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context

from .conftest import (
    ADMIN,
    CLERK,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    make_master_data,
)


def test_expired_stub_token_is_rejected(client, monkeypatch):
    """A stub token past its expiry is a 401, not a session."""
    valid = create_token(CLERK, "clerk@demo.test")
    with monkeypatch.context() as expiry:
        expiry.setattr(settings, "jwt_expiry_hours", -1)
        expired = create_token(CLERK, "clerk@demo.test")
    # Undoing all patches would also reset the signing key and the app-role DSN.
    assert client.get("/api/v1/auth/me", headers=auth_headers(valid)).status_code == 200
    resp = client.get("/api/v1/auth/me", headers=auth_headers(expired))
    assert resp.status_code == 401, resp.text
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def _insert_open_exception(vendor_id):
    """One invoice + one open exception, inserted as the app role.

    ``uploaded_by`` is ADMIN (not the clerk under test): segregation
    of duties forbids the uploader from deciding their own invoice's
    exceptions, and that guard must not mask the role change under
    test.
    """
    inv_id = uuid4()
    exc_id = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.invoices"
                " (id, tenant_id, vendor_id, invoice_number, currency,"
                "  total, status, file_sha256, uploaded_by)"
                " VALUES (%s, %s, %s, %s, 'PKR', '100.00', 'exception', %s, %s)",
                (inv_id, DEMO_TENANT, vendor_id, "ROLE-CHANGE-1", "f1" * 32, ADMIN),
            )
            cur.execute(
                "INSERT INTO public.exceptions"
                " (id, tenant_id, invoice_id, reason_code, severity, status)"
                " VALUES (%s, %s, %s, 'PRICE_ABOVE_CONTRACT', 'high', 'open')",
                (exc_id, DEMO_TENANT, inv_id),
            )
    return exc_id


def test_role_promotion_takes_effect_without_relogin(client, tokens):
    """Promoting clerk -> approver lets the SAME token decide.

    Proves the role is re-read from memberships on every request:
    the token carries no role claim, so a stale client session cannot
    keep old permissions — and a promotion does not need a re-login.
    """
    vendor = make_master_data()
    exc_id = _insert_open_exception(vendor["vendor_id"])
    clerk_token = tokens["clerk@demo.test"]

    me_before = client.get("/api/v1/auth/me", headers=auth_headers(clerk_token))
    assert me_before.status_code == 200, me_before.text
    assert me_before.json()["memberships"][0]["role"] == "ap_clerk"

    denied = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Role change test."},
        headers={**auth_headers(clerk_token), "Idempotency-Key": "role-promote-1"},
    )
    assert denied.status_code == 403, denied.text

    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.memberships SET role = 'approver', approval_limit = '500000'"
            " WHERE tenant_id = %s AND user_id = %s",
            (DEMO_TENANT, CLERK),
        )
        assert cur.rowcount == 1

    me_after = client.get("/api/v1/auth/me", headers=auth_headers(clerk_token))
    assert me_after.status_code == 200, me_after.text
    assert me_after.json()["memberships"][0]["role"] == "approver"

    allowed = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Role change test."},
        headers={**auth_headers(clerk_token), "Idempotency-Key": "role-promote-2"},
    )
    assert allowed.status_code == 200, allowed.text


def test_membership_removal_blocks_existing_token(client, tokens):
    """Deleting a membership 403s the still-unexpired token.

    The token is cryptographically valid, but authorization comes
    from memberships on every request — removing the membership
    revokes access immediately, with no waiting for token expiry.
    """
    approver_token = tokens["approver@demo.test"]
    me_before = client.get("/api/v1/auth/me", headers=auth_headers(approver_token))
    assert me_before.status_code == 200, me_before.text

    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "DELETE FROM public.memberships"
            " WHERE tenant_id = %s AND user_id = (SELECT id FROM auth.users"
            " WHERE email = 'approver@demo.test')",
            (DEMO_TENANT,),
        )
        assert cur.rowcount == 1

    me_after = client.get("/api/v1/auth/me", headers=auth_headers(approver_token))
    assert me_after.status_code == 403, me_after.text
    assert me_after.json()["error"]["code"] == "FORBIDDEN"
