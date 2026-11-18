"""Integration tests: fail-closed decision guards (F1).

An ordinary approver must have an explicitly configured limit; a
missing invoice total must never bypass the check; a non-PKR
currency must never be compared numerically against a PKR limit.
Admin is exempt from the *limit* only — never from the missing-total
check — and is the escalation path for foreign-currency invoices
(see decide_exception's docstring).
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


def _decide(client, token, exc_id, key):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "Guard test."},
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


def test_approver_without_limit_cannot_decide(client, monkeypatch):
    """F1a: an approver with a NULL limit is not silently unlimited."""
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


def test_null_total_blocks_approver(client, tokens):
    """F1b: a missing invoice total must not bypass the limit check."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total=None, number="INV-G1"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-null-total")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_MISSING"


def test_null_total_blocks_admin(client, tokens):
    """F1b: admin is exempt from the limit, never from a missing total."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total=None, number="INV-G2"
    )
    decide = _decide(client, tokens["admin@demo.test"], exc_id, "guard-null-total-adm")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_MISSING"


def test_foreign_currency_blocks_approver(client, tokens):
    """F1c: a USD total must not be compared numerically to a PKR limit."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="USD", total="400000.00", number="INV-G3"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-usd")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"


def test_foreign_currency_admin_is_escalation_path(client, tokens):
    """F1c: admin may decide a foreign-currency invoice (no PKR limit
    to compare against); the currency is visible in the evidence."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="USD", total="400000.00", number="INV-G4"
    )
    decide = _decide(client, tokens["admin@demo.test"], exc_id, "guard-usd-adm")
    assert decide.status_code == 200, decide.text
    assert decide.json()["status"] == "approved"


def test_null_currency_blocks_approver(client, tokens):
    """A missing currency is treated like an unsupported one."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency=None, total="1000.00", number="INV-G5"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-null-cur")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"


def test_zero_total_pkr_is_approvable(client, tokens):
    """Zero is a valid amount, not a missing one."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="0.00", number="INV-G6"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-zero")
    assert decide.status_code == 200, decide.text


def test_negative_total_credit_note_is_approvable(client, tokens):
    """A negative total is a legitimate credit note, not a missing
    amount, and it is below any spending limit by construction."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="-5000.00", number="INV-G7"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-neg")
    assert decide.status_code == 200, decide.text
