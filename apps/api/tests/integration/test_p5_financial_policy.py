"""Phase 5 financial-policy integration tests (FR-06/FR-07/FR-08/FR-30/FR-32/FR-33).

Real local Postgres (ap_invoice_test), real API via TestClient, synthetic
data only. Covers, end to end through the HTTP routes:

- FR-06 PKR-only: a USD invoice never clears, even against a USD PO
  (domain) and via upload against a PKR PO (API); multi-tax invoices
  route to manual review with TAX_MISMATCH.
- FR-07 credit notes: link validation (amount, vendor, original
  status, duplicate, immutability), the approver + admin two-step
  approval chain, and the never-auto-clear rule on upload.
- FR-08 disputed/voided: dispute blocks decisions, void is terminal
  and releases reserved quantities.
- FR-30: the invoice detail exposes the stored idempotency key after
  a failed post, so the UI can retry with the same key.
- FR-32/FR-33: vendor-mismatch flagging via upload; the repaired-PO
  flag survives a rematch into match evidence.
"""

from decimal import Decimal
from uuid import UUID, uuid4

import psycopg

from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.integrations import erp as erp_module
from ap_invoice.integrations.erp import ERPAdapterError

from .conftest import (
    ADMIN,
    CLERK,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    make_master_data,
    upload_invoice,
)
from .test_reliability import _approved_invoice, _post


def _insert_invoice(
    vendor_id: UUID,
    *,
    number: str,
    total: str,
    currency: str = "PKR",
    status: str = "exception",
    document_type: str = "invoice",
    original_invoice_id: UUID | None = None,
    file_sha: str | None = None,
) -> UUID:
    inv_id = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.invoices"
                " (id, tenant_id, vendor_id, invoice_number, currency,"
                "  total, status, file_sha256, uploaded_by, document_type,"
                "  original_invoice_id)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    inv_id,
                    DEMO_TENANT,
                    vendor_id,
                    number,
                    currency,
                    Decimal(total),
                    status,
                    file_sha or ("ab" * 32),
                    CLERK,
                    document_type,
                    original_invoice_id,
                ),
            )
    return inv_id


def _insert_exception(invoice_id: UUID, reason: str = "CREDIT_NOTE_REVIEW") -> UUID:
    exc_id = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.exceptions"
                " (id, tenant_id, invoice_id, reason_code, severity, status)"
                " VALUES (%s, %s, %s, %s, 'medium', 'open')",
                (exc_id, DEMO_TENANT, invoice_id, reason),
            )
    return exc_id


def _decide(client, token, exc_id, key, decision="approve", reason="Phase 5 test."):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": decision, "reason": reason},
        headers={**auth_headers(token), "Idempotency-Key": key},
    )


def _audit_count(event_type: str, entity_id: UUID) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = %s AND entity_id = %s",
            (DEMO_TENANT, event_type, entity_id),
        )
        return int(cur.fetchone()[0])


def _detail(client, tokens, invoice_id):
    resp = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def _txt_invoice(*, number, vendor, po, currency="PKR", lines, subtotal, tax_lines, total):
    tax_block = "\n".join(f"Tax ({rate}%): {amount}" for rate, amount in tax_lines)
    return (
        "TAX INVOICE\n"
        f"Vendor: {vendor}\n"
        f"Invoice Number: {number}\n"
        "Invoice Date: 2026-11-02\n"
        f"PO Number: {po}\n"
        f"Currency: {currency}\n"
        "SKU | Description | Qty | Unit Price | Amount | Tax%\n"
        + "\n".join(lines)
        + f"\nSubtotal: {subtotal}\n{tax_block}\nTotal: {total}\n"
    ).encode()


def _upload_txt(client, tokens, content: bytes, filename: str):
    return client.post(
        "/api/v1/invoices",
        files={"file": (filename, content, "text/plain")},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )


def _make_original_and_credit(client, tokens, *, credit_total="-50000"):
    """An approved PKR original (118000) + a linked credit note."""
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    original_id = _insert_invoice(
        vendor_id, number="INV-ORIG", total="118000", status="approved", file_sha="aa" * 32
    )
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-1",
        total=credit_total,
        status="exception",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    exc_id = _insert_exception(credit_id)
    link = client.post(
        f"/api/v1/invoices/{credit_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert link.status_code == 200, link.text
    return vendor_id, original_id, credit_id, exc_id


# ---------------------------------------------------------------------------
# FR-07 — credit-note linking
# ---------------------------------------------------------------------------


def test_credit_note_link_validates_and_audits(client, tokens):
    _, original_id, credit_id, _ = _make_original_and_credit(client, tokens)
    detail = _detail(client, tokens, credit_id)
    assert detail["original_invoice_id"] == str(original_id)
    assert detail["document_type"] == "credit_note"
    assert _audit_count("credit_note_linked", credit_id) == 1


def test_credit_note_link_rejects_amount_above_original(client, tokens):
    master = make_master_data(price="1000")
    original_id = _insert_invoice(
        master["vendor_id"],
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="aa" * 32,
    )
    credit_id = _insert_invoice(
        master["vendor_id"],
        number="CN-1",
        total="-200000",
        status="exception",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    resp = client.post(
        f"/api/v1/invoices/{credit_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_AMOUNT_EXCEEDS_ORIGINAL"


def test_credit_note_link_rejects_wrong_vendor_and_unapproved_original(client, tokens):
    master = make_master_data(price="1000")
    other_vendor = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name) VALUES (%s, %s, 'Beta')",
                (other_vendor, DEMO_TENANT),
            )
    original_id = _insert_invoice(
        master["vendor_id"],
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="aa" * 32,
    )
    credit_id = _insert_invoice(
        other_vendor,
        number="CN-1",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    resp = client.post(
        f"/api/v1/invoices/{credit_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VENDOR_MISMATCH"

    pending_id = _insert_invoice(
        master["vendor_id"],
        number="INV-PEND",
        total="118000",
        status="exception",
        file_sha="cc" * 32,
    )
    credit2_id = _insert_invoice(
        master["vendor_id"],
        number="CN-2",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="dd" * 32,
    )
    resp = client.post(
        f"/api/v1/invoices/{credit2_id}/link-original",
        json={"original_invoice_id": str(pending_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "ORIGINAL_NOT_APPROVED"


def test_credit_note_link_is_immutable_and_duplicate_number_rejected(client, tokens):
    vendor_id, original_id, credit_id, _ = _make_original_and_credit(client, tokens)
    # Re-linking the same credit note is refused.
    resp = client.post(
        f"/api/v1/invoices/{credit_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_ALREADY_LINKED"
    # A second credit note with the same number against the same
    # original is a duplicate, even though the numbers differ per row.
    credit2_id = _insert_invoice(
        vendor_id,
        number="CN-1",
        total="-10000",
        status="exception",
        document_type="credit_note",
        file_sha="ee" * 32,
    )
    resp = client.post(
        f"/api/v1/invoices/{credit2_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_DUPLICATE"


def test_credit_note_link_rejects_non_credit_note(client, tokens):
    master = make_master_data(price="1000")
    original_id = _insert_invoice(
        master["vendor_id"],
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="aa" * 32,
    )
    plain_id = _insert_invoice(
        master["vendor_id"],
        number="INV-2",
        total="10000",
        status="exception",
        file_sha="bb" * 32,
    )
    resp = client.post(
        f"/api/v1/invoices/{plain_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "NOT_A_CREDIT_NOTE"


# ---------------------------------------------------------------------------
# FR-07 — the approver + admin chain, and never-auto-clear on upload
# ---------------------------------------------------------------------------


def test_credit_note_chain_approver_then_admin(client, tokens):
    _, _, credit_id, exc_id = _make_original_and_credit(client, tokens)
    # Admin alone cannot close the chain.
    resp = _decide(client, tokens["admin@demo.test"], exc_id, "cn-admin-first")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_REQUIRES_APPROVER"
    # Approver records approval; the exception stays open.
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "cn-approver-1")
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "open"
    assert resp.json()["pending_admin"] is True
    assert _detail(client, tokens, credit_id)["status"] == "exception"
    # Replay of the same approver decision is idempotent.
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "cn-approver-1")
    assert resp.status_code == 200, resp.text
    assert resp.json()["replayed"] is True
    # Admin closes it; the invoice is approved, never posted (a credit
    # note has a negative total, so posting stays blocked).
    resp = _decide(client, tokens["admin@demo.test"], exc_id, "cn-admin-1")
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "approved"
    assert _detail(client, tokens, credit_id)["status"] == "approved"
    assert _audit_count("credit_note_approver_approved", exc_id) == 1


def test_credit_note_approve_requires_link_and_amount(client, tokens):
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    # Unlinked credit note: approval is refused, rejection still works.
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-9",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="aa" * 32,
    )
    exc_id = _insert_exception(credit_id)
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "cn-unlinked")
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_NOT_LINKED"
    # Linked but over-amount (inserted directly, bypassing the link
    # service): the decision re-validates the amount.
    original_id = _insert_invoice(
        vendor_id,
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="bb" * 32,
    )
    big_id = _insert_invoice(
        vendor_id,
        number="CN-10",
        total="-200000",
        status="exception",
        document_type="credit_note",
        original_invoice_id=original_id,
        file_sha="cc" * 32,
    )
    exc2_id = _insert_exception(big_id)
    resp = _decide(client, tokens["approver@demo.test"], exc2_id, "cn-over")
    # Decision rejections default to 403 (the link endpoint reports
    # the same code as 400 — validation vs decision rejection).
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_AMOUNT_EXCEEDS_ORIGINAL"


def test_credit_note_upload_never_auto_clears(client, tokens):
    """A credit note whose arithmetic reconciles exactly still lands
    in exception with CREDIT_NOTE_REVIEW — it must never clear."""
    make_master_data(price="1000")
    content = _txt_invoice(
        number="CN-2026-001",
        vendor="Alpha Steel Ltd",
        po="PO-1",
        lines=["RB-100 | Rebar 12mm | -100 | 1000.00 | -100000.00 | 18%"],
        subtotal="-100000.00",
        tax_lines=[("18", "-18000.00")],
        total="-118000.00",
    )
    resp = _upload_txt(client, tokens, content, "cn-1.txt")
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    detail = _detail(client, tokens, resp.json()["id"])
    assert detail["document_type"] == "credit_note"
    codes = [f["reason_code"] for f in detail["match"]["findings"]]
    assert codes == ["CREDIT_NOTE_REVIEW"]


# ---------------------------------------------------------------------------
# FR-06 — PKR-only + multi-tax via upload
# ---------------------------------------------------------------------------


def test_usd_invoice_upload_routes_to_currency_mismatch(client, tokens):
    make_master_data(price="1000")
    content = _txt_invoice(
        number="INV-USD-1",
        vendor="Alpha Steel Ltd",
        po="PO-1",
        currency="USD",
        lines=["RB-100 | Rebar 12mm | 100 | 1000.00 | 100000.00 | 18%"],
        subtotal="100000.00",
        tax_lines=[("18", "18000.00")],
        total="118000.00",
    )
    resp = _upload_txt(client, tokens, content, "usd-1.txt")
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    detail = _detail(client, tokens, resp.json()["id"])
    codes = [f["reason_code"] for f in detail["match"]["findings"]]
    assert codes == ["CURRENCY_MISMATCH"]
    assert detail["match"]["findings"][0]["evidence"]["invoice_currency"] == "USD"


def test_multi_tax_invoice_upload_routes_to_manual_review(client, tokens):
    make_master_data(price="1000")
    content = _txt_invoice(
        number="INV-MT-1",
        vendor="Alpha Steel Ltd",
        po="PO-1",
        lines=["RB-100 | Rebar 12mm | 100 | 1000.00 | 100000.00 | 18%"],
        subtotal="100000.00",
        tax_lines=[("18", "18000.00"), ("5", "5000.00")],
        total="118000.00",
    )
    resp = _upload_txt(client, tokens, content, "mt-1.txt")
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    detail = _detail(client, tokens, resp.json()["id"])
    codes = [f["reason_code"] for f in detail["match"]["findings"]]
    assert codes == ["TAX_MISMATCH"]


# ---------------------------------------------------------------------------
# FR-32 — vendor consistency via upload
# ---------------------------------------------------------------------------


def test_invoice_claiming_another_vendors_po_flags_vendor_mismatch(client, tokens):
    make_master_data(price="1000")
    vendor_b = uuid4()
    po_b = uuid4()
    po_line_b = uuid4()
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.vendors (id, tenant_id, name) VALUES (%s, %s, 'Beta Traders')",
                (vendor_b, DEMO_TENANT),
            )
            cur.execute(
                "INSERT INTO public.purchase_orders"
                " (id, tenant_id, vendor_id, po_number, currency, status)"
                " VALUES (%s, %s, %s, 'PO-2', 'PKR', 'open')",
                (po_b, DEMO_TENANT, vendor_b),
            )
            cur.execute(
                "INSERT INTO public.po_lines"
                " (id, tenant_id, po_id, line_no, sku, qty, unit_price, tax_rate)"
                " VALUES (%s, %s, %s, 1, 'RB-100', 100, 1000, 0.18)",
                (po_line_b, DEMO_TENANT, po_b),
            )
            grn_id = uuid4()
            cur.execute(
                "INSERT INTO public.goods_receipts (id, tenant_id, po_id, grn_number)"
                " VALUES (%s, %s, %s, 'GRN-2')",
                (grn_id, DEMO_TENANT, po_b),
            )
            cur.execute(
                "INSERT INTO public.grn_lines (id, tenant_id, grn_id, po_line_id, qty_received)"
                " VALUES (%s, %s, %s, %s, 100)",
                (uuid4(), DEMO_TENANT, grn_id, po_line_b),
            )
    content = _txt_invoice(
        number="INV-VM-1",
        vendor="Alpha Steel Ltd",
        po="PO-2",
        lines=["RB-100 | Rebar 12mm | 100 | 1000.00 | 100000.00 | 18%"],
        subtotal="100000.00",
        tax_lines=[("18", "18000.00")],
        total="118000.00",
    )
    resp = _upload_txt(client, tokens, content, "vm-1.txt")
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    detail = _detail(client, tokens, resp.json()["id"])
    codes = [f["reason_code"] for f in detail["match"]["findings"]]
    assert codes == ["VENDOR_MISMATCH"]
    assert detail["match"]["findings"][0]["evidence"]["po_vendor_id"] == str(vendor_b)


# ---------------------------------------------------------------------------
# FR-08 — disputed / voided
# ---------------------------------------------------------------------------


def test_dispute_blocks_decisions(client, tokens):
    master = make_master_data(price="1000")
    inv_id = _insert_invoice(
        master["vendor_id"],
        number="INV-D1",
        total="118000",
        status="exception",
        file_sha="aa" * 32,
    )
    exc_id = _insert_exception(inv_id, reason="PRICE_ABOVE_CONTRACT")
    resp = client.post(
        f"/api/v1/invoices/{inv_id}/dispute",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "disputed"
    assert _audit_count("invoice_disputed", inv_id) == 1
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "disp-1")
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_DISPUTED"
    # Disputing again is refused; voiding a disputed invoice works.
    resp = client.post(
        f"/api/v1/invoices/{inv_id}/dispute",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    resp = client.post(
        f"/api/v1/invoices/{inv_id}/void",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "voided"


def test_void_is_terminal_and_releases_reserved_quantities(client, tokens, monkeypatch):
    """Invoice A (100 units, GRN 100) reserves the PO line; invoice B
    (100 more) then exceeds the receipts. Voiding A releases the
    reservation, so B re-matches clean."""
    from ap_invoice.services import invoices as invoice_service

    from .conftest import extraction_dict

    make_master_data(price="1000", qty="100")
    # Two DIFFERENT invoice numbers (same PO/amount): B must not trip
    # the duplicate leg, only the quantity leg. The canned extraction
    # is otherwise identical, so the mock hands out a fresh number
    # per upload.
    extractions = iter(
        [
            extraction_dict(invoice_number="INV-A"),
            extraction_dict(invoice_number="INV-B"),
        ]
    )
    monkeypatch.setattr(invoice_service, "_extract_file", lambda path, ext: next(extractions))
    resp_a = upload_invoice(
        client, tokens["clerk@demo.test"], content=b"invoice A", filename="a.txt"
    )
    assert resp_a.status_code == 202, resp_a.text
    inv_a = resp_a.json()["id"]
    assert _detail(client, tokens, inv_a)["status"] == "matched"
    resp_b = upload_invoice(
        client, tokens["clerk@demo.test"], content=b"invoice B", filename="b.txt"
    )
    assert resp_b.status_code == 202, resp_b.text
    inv_b = resp_b.json()["id"]
    codes_b = [f["reason_code"] for f in _detail(client, tokens, inv_b)["match"]["findings"]]
    assert codes_b == ["QTY_EXCEEDS_GRN"]
    # Void A: terminal, and its exception/decision paths close.
    resp = client.post(
        f"/api/v1/invoices/{inv_a}/void",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    assert _audit_count("invoice_voided", UUID(inv_a)) == 1
    resp = client.post(
        f"/api/v1/invoices/{inv_a}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    # B re-matches clean now that A's quantity is released.
    resp = client.post(
        f"/api/v1/invoices/{inv_b}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "matched"


def test_void_posted_invoice_refused(client, tokens, monkeypatch):
    inv_id = _approved_invoice(client, tokens, monkeypatch)
    post = _post(client, tokens, inv_id)
    assert post.status_code == 200, post.text
    resp = client.post(
        f"/api/v1/invoices/{inv_id}/void",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_STATUS_TRANSITION"


# ---------------------------------------------------------------------------
# FR-30 — stored key exposed for same-key retry; FR-33 — repaired flag
# ---------------------------------------------------------------------------


def test_failed_posting_exposes_stored_key_on_detail(client, tokens, monkeypatch):
    """After a transient adapter failure, the detail carries the
    stored key + transient flag — the UI retry reuses exactly it."""
    inv_id = _approved_invoice(client, tokens, monkeypatch)
    monkeypatch.setattr(
        erp_module,
        "post_draft",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            ERPAdapterError("ERP_TIMEOUT", "ERP timeout", transient=True)
        ),
    )
    post = _post(client, tokens, inv_id, key="p5-retry-key")
    assert post.status_code == 502, post.text
    detail = _detail(client, tokens, inv_id)
    assert detail["latest_posting"]["status"] == "failed"
    assert detail["latest_posting"]["idempotency_key"] == "p5-retry-key"
    assert detail["latest_posting"]["transient"] is True
    assert detail["latest_posting"]["attempts"] == 1


def test_repaired_po_flag_survives_rematch_into_match_evidence(client, tokens, monkeypatch):
    """FR-33: the extraction's repaired-PO flag is re-derived on
    rematch and lands in the stored match result (details), so the
    repaired clear stays auditable."""
    from ap_invoice.services import invoices as invoice_service

    from .conftest import extraction_dict

    make_master_data(price="1000", qty="100")
    monkeypatch.setattr(invoice_service, "_extract_file", lambda path, ext: extraction_dict())
    resp = upload_invoice(client, tokens["clerk@demo.test"], filename="r.txt")
    assert resp.status_code == 202, resp.text
    inv_id = resp.json()["id"]
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.extraction_runs SET raw_output = raw_output"
            ' || \'{"po_number_repaired": true, "po_number_raw": "P0-1"}\'::jsonb'
            " WHERE tenant_id = %s AND invoice_id = %s",
            (DEMO_TENANT, inv_id),
        )
    resp = client.post(
        f"/api/v1/invoices/{inv_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200, resp.text
    detail = _detail(client, tokens, inv_id)
    assert detail["match"]["details"]["po_number_repaired"] is True
    assert detail["extraction"]["po_number_repaired"] is True
    assert detail["extraction"]["po_number_raw"] == "P0-1"
