"""Integration tests: fail-closed decision guards (F1).

Founder decisions (2026-11-18 review of PR #4) — these replace the
two locked-in decisions of the first PR #4 version:

- APPROVE requires a valid positive PKR total. A missing total, a
  zero or negative total, a missing or unsupported currency, an
  unconfigured approver limit, or a total above the approver's limit
  all fail closed for APPROVE — for every role, including admin.
- Admin is NOT an escalation path for approving foreign-currency
  invoices: admin may investigate, defer or reject them, but cannot
  finalize approval. No currency conversion is performed anywhere.
- REJECT stays usable: it authorizes no payment, so an authorized
  decider (subject to role + segregation of duties) may still reject
  an invoice whose approval is blocked. Credit notes, adjustments
  and zero-value documents need a separately specified workflow,
  which is not authorized now.
"""

from uuid import uuid4

import psycopg

from ap_invoice.auth import hash_password
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    ADMIN,
    CLERK,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def _decide(client, token, exc_id, key, decision="approve"):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": decision, "reason": "Guard test."},
        headers={**auth_headers(token), "Idempotency-Key": key},
    )


def _insert_invoice_and_exception(vendor_id, *, currency, total, number):
    """One invoice + one open exception, inserted directly (app role)."""
    inv_id = uuid4()
    exc_id = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.invoices"
                " (id, tenant_id, vendor_id, invoice_number, currency,"
                "  total, status, file_sha256, uploaded_by)"
                " VALUES (%s, %s, %s, %s, %s, %s, 'exception', %s, %s)",
                (
                    inv_id,
                    DEMO_TENANT,
                    vendor_id,
                    number,
                    currency,
                    total,
                    "f1" * 32,
                    CLERK,
                ),
            )
            cur.execute(
                "INSERT INTO public.exceptions"
                " (id, tenant_id, invoice_id, reason_code, severity, status)"
                " VALUES (%s, %s, %s, 'PRICE_ABOVE_CONTRACT', 'high', 'open')",
                (exc_id, DEMO_TENANT, inv_id),
            )
    return exc_id


def _login(client, email):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "demo1234"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_approver_without_limit_cannot_approve_but_may_reject(client, monkeypatch):
    """F1a: an approver with a NULL limit is not silently unlimited
    for approval — but rejection authorizes no payment, so it stays
    usable for the same approver."""
    # No `tokens` fixture: it performs 5 logins and the login rate
    # limit is 5 per 60s per IP, so a 6th login would 429. Log in
    # only the two users this test needs.
    user_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
            (user_id, "nolimit@demo.test", hash_password("demo1234")),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role) VALUES (%s, %s, 'approver')",
            (user_id, DEMO_TENANT),
        )
    token = _login(client, "nolimit@demo.test")
    clerk_token = _login(client, "clerk@demo.test")
    make_master_data(price="10000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="11000"),
    )
    resp = upload_invoice(client, clerk_token)
    assert resp.json()["status"] == "exception", resp.text
    exc_list = client.get("/api/v1/exceptions", headers=auth_headers(clerk_token))
    exc = next(e for e in exc_list.json()["items"] if e["reason_code"] == "PRICE_ABOVE_CONTRACT")
    decide = _decide(client, token, exc["id"], "guard-nolimit")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"
    reject = _decide(client, token, exc["id"], "guard-nolimit-reject", "reject")
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_null_total_blocks_approval_but_not_rejection(client, tokens):
    """F1b: a missing invoice total must never authorize an approval
    (any role) — rejection stays usable, it authorizes nothing."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total=None, number="INV-G1"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-null-total")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_MISSING"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-null-total-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "INVOICE_TOTAL_MISSING"
    reject = _decide(
        client, tokens["approver@demo.test"], exc_id, "guard-null-total-reject", "reject"
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_foreign_currency_blocks_approval_for_everyone_but_not_rejection(
    client, tokens
):
    """F1c: a USD total must not be compared numerically to a PKR
    limit, and admin is not an approval escalation path for it —
    admin may reject (or defer by leaving it open), never approve."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="USD", total="400000.00", number="INV-G3"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-usd")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-usd-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"
    reject = _decide(
        client, tokens["admin@demo.test"], exc_id, "guard-usd-reject", "reject"
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_null_currency_blocks_approval_but_not_rejection(client, tokens):
    """A missing currency is treated like an unsupported one for
    approval; rejection stays usable."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency=None, total="1000.00", number="INV-G5"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-null-cur")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-null-cur-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"
    reject = _decide(
        client, tokens["approver@demo.test"], exc_id, "guard-null-cur-reject", "reject"
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_zero_total_blocks_approval_but_not_rejection(client, tokens):
    """Zero is not a valid payable-invoice total: approval fails
    closed for every role, including admin; rejection stays usable.
    Zero-value documents need a separately specified workflow."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="0.00", number="INV-G6"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-zero")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-zero-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    reject = _decide(
        client, tokens["approver@demo.test"], exc_id, "guard-zero-reject", "reject"
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_negative_total_blocks_approval_but_not_rejection(client, tokens):
    """A negative total is a credit note / adjustment, not an
    approvable payable invoice: approval fails closed for every
    role; rejection stays usable."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="-5000.00", number="INV-G7"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-neg")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-neg-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    reject = _decide(
        client, tokens["admin@demo.test"], exc_id, "guard-neg-reject", "reject"
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_over_limit_reject_stays_usable(client, tokens):
    """An invoice above the approver's limit cannot be approved by
    them — but rejecting it authorizes no payment, so the same
    approver may still reject it instead of leaving it stuck."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="1298000.00", number="INV-G8"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-over-limit")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"
    reject = _decide(
        client,
        tokens["approver@demo.test"],
        exc_id,
        "guard-over-limit-reject",
        "reject",
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"
