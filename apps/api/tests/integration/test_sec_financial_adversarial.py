"""SEC workstream (24% program, Task B — financial security audit).

Adversarial pass over the combined candidate for the paths the
earlier guard files do not cover: non-finite / negative / oversized
correction values (a correction must fail closed with 400, never
store a poisoned amount and never 500 inside the match), failed-
transaction rollback, posting re-verification against NaN totals
and NaN limits, settings as an indirect mutation route, and the
decision idempotency-key contract.

TDD status: the correction-validation tests (§1) were written RED
against the 8dcb9a9 baseline — patch_invoice_fields validated only
line qty / unit price / tax rate, so a negative, oversized or
over-long invoice total (or a negative line amount, an out-of-range
tax rate, or an unknown vendor) was accepted and either stored or
crashed the request with a 500 — and are GREEN after the validation
was added (see services/invoices.py::_validate_correction_amount).
Non-finite header/line values are already fail-closed at the schema
layer (Pydantic 422 ``finite_number``); those tests pin that
behaviour, and the service-level validation is defense in depth for
non-HTTP callers. The §2–§4 tests pin behaviour that must not
regress.
"""

from decimal import Decimal
from uuid import UUID

import psycopg

from ap_invoice.services import invoices as invoice_service

from .conftest import (
    APPROVER,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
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
    _sql,
    _upload_exception_invoice,
)


def _patch(client, token, invoice_id, body):
    return client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json=body,
        headers=auth_headers(token),
    )


def _decide(client, token, exc_id, key, decision="approve", reason="SEC test."):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": decision, "reason": reason},
        headers={**auth_headers(token), "Idempotency-Key": key},
    )


def _line_qty(invoice_id: UUID):
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT qty, unit_price, amount FROM public.invoice_lines"
            " WHERE tenant_id = %s AND invoice_id = %s ORDER BY line_no",
            (DEMO_TENANT, invoice_id),
        )
        return [tuple(r) for r in cur.fetchall()]


# ---------------------------------------------------------------------------
# §1 — Correction input validation (RED: unvalidated values reach the DB)
# ---------------------------------------------------------------------------


def test_patch_total_nan_is_400_and_invoice_unchanged(client, tokens, monkeypatch):
    """A NaN total is refused at the schema layer: Pydantic's
    Decimal validation rejects non-finite numbers with 422
    (``finite_number``) — the same precedent as an invalid decision
    value — so no poisoned amount ever reaches the service. The row
    is untouched and no audit event is written. (The service-level
    validation in ``patch_invoice_fields`` is defense in depth for
    non-HTTP callers; HTTP never reaches it for NaN.)"""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"total": "NaN"})
    assert patch.status_code == 422, patch.text
    assert patch.json()["detail"][0]["type"] == "finite_number"
    assert _invoice_row(invoice_id) == before
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "exception"


def test_patch_total_infinity_is_400(client, tokens, monkeypatch):
    """An infinite total is refused the same way: 422
    ``finite_number`` at the schema layer, row untouched."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"total": "Infinity"})
    assert patch.status_code == 422, patch.text
    assert patch.json()["detail"][0]["type"] == "finite_number"
    assert _invoice_row(invoice_id) == before


def test_patch_total_negative_is_400(client, tokens, monkeypatch):
    """A negative total is a credit note / adjustment, not a payable
    correction: refused 400 at correction time (the decision guard
    would also block approval, but a negative amount must never be
    stored as the invoice total in the first place)."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"total": "-1.00"})
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _invoice_row(invoice_id) == before
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0


def test_patch_subtotal_and_tax_total_negative_are_400(client, tokens, monkeypatch):
    """The same rule covers the other header money fields: a
    negative subtotal or tax total is refused 400, row untouched."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    for fields in ({"subtotal": "-100.00"}, {"tax_total": "-5.00"}):
        patch = _patch(client, tokens["clerk@demo.test"], invoice_id, fields)
        assert patch.status_code == 400, patch.text
        assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _invoice_row(invoice_id) == before
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0


def test_patch_total_oversized_is_400_not_500(client, tokens, monkeypatch):
    """A total wider than numeric(18,4) must be a 400, not an
    unhandled NumericValueOutOfRange 500 from the database."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {"total": "99999999999999999999"},
    )
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _invoice_row(invoice_id) == before


def test_patch_currency_too_long_is_400_not_500(client, tokens, monkeypatch):
    """Currency is char(3): a longer value must be a 400, not an
    unhandled 'value too long' 500 from the database."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"currency": "USDD"})
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _invoice_row(invoice_id) == before


def test_patch_line_amount_negative_is_400(client, tokens, monkeypatch):
    """A negative line amount with a positive quantity is incoherent
    (only qty / unit price / tax rate were validated): refused 400,
    lines untouched."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before_lines = _line_qty(UUID(invoice_id))
    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "1000",
                    "amount": "-5000.0000",
                }
            ]
        },
    )
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _line_qty(UUID(invoice_id)) == before_lines
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0


def test_patch_line_qty_nan_is_400(client, tokens, monkeypatch):
    """A NaN line quantity is refused at the schema layer (422
    ``finite_number``), lines untouched."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before_lines = _line_qty(UUID(invoice_id))
    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "NaN",
                    "unit_price": "1000",
                    "amount": "100000.0000",
                }
            ]
        },
    )
    assert patch.status_code == 422, patch.text
    assert patch.json()["detail"][0]["type"] == "finite_number"
    assert _line_qty(UUID(invoice_id)) == before_lines


def test_patch_line_unit_price_nan_is_400(client, tokens, monkeypatch):
    """A NaN line unit price is refused at the schema layer (422
    ``finite_number``), lines untouched."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before_lines = _line_qty(UUID(invoice_id))
    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "NaN",
                    "amount": "100000.0000",
                }
            ]
        },
    )
    assert patch.status_code == 422, patch.text
    assert patch.json()["detail"][0]["type"] == "finite_number"
    assert _line_qty(UUID(invoice_id)) == before_lines


def test_patch_line_tax_rate_above_column_range_is_400(client, tokens, monkeypatch):
    """A line tax rate is a fraction (0.18), stored in numeric(5,4)
    (max < 10) — but the service allowed 0..100, so a rate of 50 is
    an unhandled DB-overflow 500. Refused 400, lines untouched."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before_lines = _line_qty(UUID(invoice_id))
    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "1000",
                    "amount": "100000.0000",
                    "tax_rate": "50",
                }
            ]
        },
    )
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _line_qty(UUID(invoice_id)) == before_lines


def test_patch_vendor_unknown_is_400_not_500(client, tokens, monkeypatch):
    """Correcting an invoice to a vendor that does not exist in this
    tenant must be a 400, not an unhandled foreign-key-violation
    500 from the database."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    from uuid import uuid4

    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {"vendor_id": str(uuid4())},
    )
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _invoice_row(invoice_id) == before
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0


def test_failed_patch_rolls_back_entirely(client, tokens, monkeypatch):
    """A correction that mixes a valid header change with an invalid
    line fails atomically: 400, the header total is unchanged, the
    lines are unchanged, no audit event, status unchanged — no
    partial write survives a failed correction."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    before_lines = _line_qty(UUID(invoice_id))
    patch = _patch(
        client,
        tokens["clerk@demo.test"],
        invoice_id,
        {
            "total": "12000.00",
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "-5",
                    "unit_price": "1000",
                    "amount": "-5000.0000",
                }
            ],
        },
    )
    assert patch.status_code == 400, patch.text
    assert patch.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _invoice_row(invoice_id) == before
    assert _line_qty(UUID(invoice_id)) == before_lines
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "exception"


def test_patch_total_zero_stores_but_approval_still_blocked(client, tokens, monkeypatch):
    """Control: correcting a total to zero is stored (zero is a
    representable amount, not a poisoned one) — but approval stays
    fail-closed at the decision guard, and rejection stays usable.
    Zero-value documents still need their separate workflow."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"total": "0.00"})
    assert patch.status_code == 200, patch.text
    assert _invoice_row(invoice_id)["total"] == Decimal(0)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    assert exc, "a zero total must still leave an open exception to decide"
    decide = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "sec-zero-appr")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    reject = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "sec-zero-rej", "reject")
    assert reject.status_code == 200, reject.text


def test_currency_corrected_to_pkr_then_approves(client, tokens, monkeypatch):
    """Permitted flow control: a USD invoice is corrected to PKR
    (the escalation path, not an approval bypass) and then approves
    normally — currency correction is a data fix, approval is the
    guarded step."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: {**extraction_dict(unit_price="1150"), "currency": "USD"},
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    invoice_id = resp.json()["id"]
    assert _invoice_row(UUID(invoice_id))["currency"] == "USD"
    patch = _patch(client, tokens["clerk@demo.test"], invoice_id, {"currency": "PKR"})
    assert patch.status_code == 200, patch.text
    assert _invoice_row(UUID(invoice_id))["currency"] == "PKR"
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    assert len(exc) == 2
    for i, e in enumerate(exc):
        decide = _decide(client, tokens["approver@demo.test"], e["id"], f"sec-cur-ok-{i}")
        assert decide.status_code == 200, decide.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


# ---------------------------------------------------------------------------
# §2 — Posting re-verification: non-finite state after approval
# ---------------------------------------------------------------------------


def test_posting_refused_when_total_nan_after_approval(client, tokens, monkeypatch):
    """A NaN total smuggled in after approval (direct SQL, the way a
    forgotten correction path would leave it) must fail closed at
    posting with INVOICE_TOTAL_INVALID — never compared, never
    posted, no draft created."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql("UPDATE public.invoices SET total = 'NaN' WHERE id = %s", (invoice_id,))
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.erp_postings WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert int(cur.fetchone()[0]) == 0


def test_posting_refused_when_total_negative_after_approval(client, tokens, monkeypatch):
    """A negative total after approval fails closed at posting."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql("UPDATE public.invoices SET total = -5000 WHERE id = %s", (invoice_id,))
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


def test_posting_refused_when_decider_limit_nan_after_approval(client, tokens, monkeypatch):
    """A NaN approval limit on the decider after approval is 'not
    configured', not unlimited: posting refuses with
    APPROVAL_LIMIT_NOT_CONFIGURED."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.memberships SET approval_limit = 'NaN'"
        " WHERE tenant_id = %s AND user_id = %s",
        (DEMO_TENANT, APPROVER),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


def test_posting_refused_when_decider_limit_missing_after_approval(client, tokens, monkeypatch):
    """A NULL limit on the decider after approval refuses posting
    the same way (the decider no longer holds a configured limit)."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    _sql(
        "UPDATE public.memberships SET approval_limit = NULL WHERE tenant_id = %s AND user_id = %s",
        (DEMO_TENANT, APPROVER),
    )
    post = _post(client, tokens, invoice_id)
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"


# ---------------------------------------------------------------------------
# §3 — Duplicate financial requests: the decision key contract
# ---------------------------------------------------------------------------


def test_same_idempotency_key_on_two_exceptions_both_decide(client, tokens, monkeypatch):
    """Contract pin: the decision Idempotency-Key is required but is
    NOT a stored global dedup — replay protection comes from the
    decided state of each exception. The same key on two different
    open exceptions decides both (200/200). A retried decision on
    the SAME exception replays (200, replayed) or conflicts (409)
    instead — see test_decision_guards."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    assert len(exc) == 2
    first = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "sec-same-key")
    assert first.status_code == 200, first.text
    second = _decide(client, tokens["approver@demo.test"], exc[1]["id"], "sec-same-key")
    assert second.status_code == 200, second.text
    assert _approvals_for_invoice(UUID(invoice_id)) == 2
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


# ---------------------------------------------------------------------------
# §4 — Indirect mutation: tenant settings (tolerances) cannot move
# approved values
# ---------------------------------------------------------------------------


def test_settings_put_requires_admin_and_does_not_move_approved_values(client, tokens, monkeypatch):
    """Tolerances are admin-only, and changing them is not an invoice
    mutation: a clerk PUT is 403, an admin PUT succeeds, and an
    approved invoice keeps its exact values and still posts."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    # 0.05 = 5%: tolerances are fractions (domain/matching.py
    # `_within`: value <= limit * (1 + tol)). "5.00" would be 500%
    # and is rejected by the C-05 range validation.
    clerk_put = client.put(
        "/api/v1/settings",
        json={"price_tolerance_pct": "0.05"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert clerk_put.status_code == 403, clerk_put.text
    admin_put = client.put(
        "/api/v1/settings",
        json={"price_tolerance_pct": "0.05"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert admin_put.status_code == 200, admin_put.text
    assert _invoice_row(invoice_id) == before
    assert _approvals_for_invoice(UUID(invoice_id)) == 2
    post = _post(client, tokens, invoice_id, key="sec-settings-post")
    assert post.status_code == 200, post.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"
