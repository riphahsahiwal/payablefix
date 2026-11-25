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

from decimal import Decimal
from threading import Barrier, Thread
from uuid import uuid4

import psycopg
import pytest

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


def _decide(client, token, exc_id, key, decision="approve", reason="Guard test."):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": decision, "reason": reason},
        headers={**auth_headers(token), "Idempotency-Key": key},
    )


def _make_approver_with_limit(client, email, limit):
    """An approver user whose membership carries the given limit
    (may be NaN, zero or negative). Returns the bearer token.
    Logs in once; callers must not also use the `tokens` fixture
    in the same test (login rate limit is 5 per 60s)."""
    user_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
            (user_id, email, hash_password("demo1234")),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)"
            " VALUES (%s, %s, 'approver', %s)",
            (user_id, DEMO_TENANT, limit),
        )
    return _login(client, email)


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


def test_foreign_currency_blocks_approval_for_everyone_but_not_rejection(client, tokens):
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
    reject = _decide(client, tokens["admin@demo.test"], exc_id, "guard-usd-reject", "reject")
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
    reject = _decide(client, tokens["approver@demo.test"], exc_id, "guard-zero-reject", "reject")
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
    reject = _decide(client, tokens["admin@demo.test"], exc_id, "guard-neg-reject", "reject")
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


# --- Master-execution edge cases (Phase 1, §5.6) --------------------
# These extend the seven PR #4 guard tests: non-finite totals and
# limits (Postgres numeric accepts NaN/Infinity, and Python Decimal
# comparisons on them raise InvalidOperation — a 500, not a fail-
# closed 403, unless the guards check finiteness explicitly), invalid
# limits, exact-limit and happy-path approvals, role checks, the
# USD-above-limit case, post-correction totals, and repeat/concurrent
# decision attempts. Direct API calls throughout: the guards live at
# the service boundary, so there is no UI path that bypasses them.


def test_nan_total_blocks_approval_but_not_rejection(client, tokens):
    """A NaN total is not a valid payable amount: approval fails
    closed for every role; rejection stays usable."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total=Decimal("NaN"), number="INV-G9"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-nan-total")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-nan-total-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    reject = _decide(
        client, tokens["approver@demo.test"], exc_id, "guard-nan-total-reject", "reject"
    )
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_infinity_total_is_rejected_by_the_schema(client, tokens):
    """Infinity cannot exist in the database at all: `total` is
    `numeric(18,4)`, and Postgres rejects infinite values for a
    precision-constrained numeric (while NaN, which it accepts, is
    covered by the guard test above). This pins the schema
    guarantee the guard relies on — if the column is ever widened
    to unconstrained numeric, this test fails loudly and the
    `is_finite()` check in `decide_exception` becomes load-bearing
    for Infinity too."""
    ids = make_master_data(price="1000")
    with pytest.raises(psycopg.errors.NumericValueOutOfRange):
        _insert_invoice_and_exception(
            ids["vendor_id"], currency="PKR", total=Decimal("Infinity"), number="INV-G10"
        )


def test_nan_limit_blocks_approval_but_not_rejection(client):
    """A NaN approval limit is not a configured limit: approval fails
    closed; rejection stays usable."""
    token = _make_approver_with_limit(client, "nanlimit@demo.test", Decimal("NaN"))
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="1000.00", number="INV-G11"
    )
    decide = _decide(client, token, exc_id, "guard-nan-limit")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"
    reject = _decide(client, token, exc_id, "guard-nan-limit-reject", "reject")
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_negative_limit_blocks_approval(client):
    """A negative limit is a misconfiguration, not a bypass: every
    positive total exceeds it, so approval fails closed."""
    token = _make_approver_with_limit(client, "neglimit@demo.test", Decimal(-1000))
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="1000.00", number="INV-G12"
    )
    decide = _decide(client, token, exc_id, "guard-neg-limit")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"
    reject = _decide(client, token, exc_id, "guard-neg-limit-reject", "reject")
    assert reject.status_code == 200, reject.text
    assert reject.json()["status"] == "rejected"


def test_zero_limit_blocks_approval(client):
    """A zero limit authorizes no positive amount."""
    token = _make_approver_with_limit(client, "zerolimit@demo.test", Decimal(0))
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="1000.00", number="INV-G13"
    )
    decide = _decide(client, token, exc_id, "guard-zero-limit")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"


def test_at_limit_approves(client, tokens):
    """Boundary: a total exactly equal to the limit is inside it
    (the check is a strict greater-than). Seeded approver limit is
    PKR 500,000."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="500000.00", number="INV-G14"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-at-limit")
    assert decide.status_code == 200, decide.text
    assert decide.json()["status"] == "approved"


def test_under_limit_valid_pkr_approves(client, tokens):
    """Happy path in the guard file itself: a valid positive PKR
    total inside the limit approves normally."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="100000.00", number="INV-G15"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-under-limit")
    assert decide.status_code == 200, decide.text
    assert decide.json()["status"] == "approved"


def test_admin_approves_supported_pkr(client, tokens):
    """Admin approval of a supported PKR invoice works inside the
    admin's configured limit — the limit binds admin exactly as it
    binds approvers (Phase 4a, FR-38); the seeded admin limit
    (10,000,000) covers this invoice. Total/currency checks still
    apply on top of the limit."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="100000.00", number="INV-G16"
    )
    decide = _decide(client, tokens["admin@demo.test"], exc_id, "guard-admin-pkr")
    assert decide.status_code == 200, decide.text
    assert decide.json()["status"] == "approved"


def test_clerk_cannot_decide(client, tokens):
    """Role check at the service boundary: a clerk may not decide
    exceptions at all, even a perfectly valid one."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="100000.00", number="INV-G17"
    )
    decide = _decide(client, tokens["clerk@demo.test"], exc_id, "guard-clerk")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "FORBIDDEN"


def test_usd_above_limit_blocks_approval(client, tokens):
    """A USD total above the numeric PKR limit must still fail as
    unsupported currency — never as over-limit, and never by
    comparing the foreign amount to the PKR limit."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="USD", total="600000.00", number="INV-G18"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-usd-above")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"
    admin = _decide(client, tokens["admin@demo.test"], exc_id, "guard-usd-above-adm")
    assert admin.status_code == 403, admin.text
    assert admin.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"


def test_post_correction_total_unblocks_approval(client, tokens):
    """The guards read the total at decision time: an invoice whose
    total is corrected from NULL to a valid PKR amount after the
    exception was created can then be approved."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total=None, number="INV-G19"
    )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-correct-1")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_MISSING"
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE public.invoices SET total = %s WHERE id ="
                " (SELECT invoice_id FROM public.exceptions WHERE id = %s)",
                (Decimal("100000.00"), exc_id),
            )
    decide = _decide(client, tokens["approver@demo.test"], exc_id, "guard-correct-2")
    assert decide.status_code == 200, decide.text
    assert decide.json()["status"] == "approved"


def test_repeated_decision_conflicts_and_replays(client, tokens):
    """A second, different decision on a decided exception is a
    409; replaying the exact same decision by the same decider
    returns the stored approval instead of erroring."""
    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="100000.00", number="INV-G20"
    )
    first = _decide(
        client,
        tokens["approver@demo.test"],
        exc_id,
        "guard-repeat-1",
        reason="Approve it.",
    )
    assert first.status_code == 200, first.text
    assert first.json()["replayed"] is False
    conflict = _decide(
        client,
        tokens["approver@demo.test"],
        exc_id,
        "guard-repeat-2",
        reason="A different reason.",
    )
    assert conflict.status_code == 409, conflict.text
    assert conflict.json()["error"]["code"] == "CONFLICT"
    replay = _decide(
        client,
        tokens["approver@demo.test"],
        exc_id,
        "guard-repeat-3",
        reason="Approve it.",
    )
    assert replay.status_code == 200, replay.text
    assert replay.json()["replayed"] is True


def test_concurrent_decisions_exactly_one_succeeds(client, tokens):
    """Two deciders racing the same open exception: the row lock
    (SELECT ... FOR UPDATE) serializes them, so exactly one
    approval lands and the other gets a 409 — no duplicate
    approvals, no duplicate audit events."""
    from starlette.testclient import TestClient

    from ap_invoice.main import app

    ids = make_master_data(price="1000")
    exc_id = _insert_invoice_and_exception(
        ids["vendor_id"], currency="PKR", total="100000.00", number="INV-G21"
    )
    barrier = Barrier(2)
    results: dict[str, int] = {}

    def _attempt(name, token):
        barrier.wait(timeout=30)
        with TestClient(app, raise_server_exceptions=False) as c:
            resp = _decide(c, token, exc_id, f"guard-race-{name}")
            results[name] = resp.status_code

    t1 = Thread(target=_attempt, args=("approver", tokens["approver@demo.test"]))
    t2 = Thread(target=_attempt, args=("admin", tokens["admin@demo.test"]))
    t1.start()
    t2.start()
    t1.join(timeout=60)
    t2.join(timeout=60)
    assert sorted(results.values()) == [200, 409], results
