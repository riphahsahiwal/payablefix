"""Integration tests: full invoice lifecycle against real Postgres.

Upload → extract → match → exception → decision → post → audit verify.
Extraction is monkeypatched (the Document AI module owns the real
extractor); everything else is the real service + real database.
"""

from pathlib import Path

import psycopg
import pytest
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import invoices as invoice_service

from .conftest import (
    ADMIN,
    APPROVER,
    DEMO_TENANT,
    ROOT,
    TEST_DSN,
    auth_headers,
    extraction_dict,
    make_master_data,
    upload_invoice,
)


def test_login_success_and_me(client, tokens):
    """Login returns a token; /auth/me shows the membership."""
    resp = client.get("/api/v1/auth/me", headers=auth_headers(tokens["clerk@demo.test"]))
    assert resp.status_code == 200
    body = resp.json()
    assert body["email"] == "clerk@demo.test"
    assert body["financial_action_hold"] is False
    assert body["memberships"][0]["role"] == "ap_clerk"


def test_login_wrong_password_unauthenticated(client):
    """Wrong password is a 401 with the standard envelope."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "clerk@demo.test", "password": "wrong"},
    )
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def test_unauthenticated_request_401(client):
    """No bearer token → 401."""
    assert client.get("/api/v1/invoices").status_code == 401


def test_upload_clean_invoice_matched(client, tokens, monkeypatch):
    """A clean invoice is extracted, matched and marked 'matched'."""
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "matched"
    detail = client.get(
        f"/api/v1/invoices/{resp.json()['id']}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert detail.status_code == 200
    assert detail.json()["match"]["outcome"] == "clear"
    assert detail.json()["exceptions"] == []


def test_upload_duplicate_file_409(client, tokens, monkeypatch):
    """The same file twice → 409 DUPLICATE_FILE linked to the original."""
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    first = upload_invoice(client, tokens["clerk@demo.test"])
    assert first.status_code == 202
    second = upload_invoice(client, tokens["clerk@demo.test"])
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "DUPLICATE_FILE"
    assert second.json()["error"]["details"]["duplicate_of"] == first.json()["id"]


def test_upload_unsupported_type_400(client, tokens):
    """A .exe upload is rejected with UNSUPPORTED_FILE_TYPE."""
    resp = upload_invoice(
        client,
        tokens["clerk@demo.test"],
        content=b"MZ...",
        filename="evil.exe",
    )
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"


def test_upload_oversize_400(client, tokens):
    """A file over 10 MB is rejected."""
    resp = upload_invoice(
        client,
        tokens["clerk@demo.test"],
        content=b"x" * (10 * 1024 * 1024 + 1),
        filename="big.txt",
    )
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_upload_extraction_failed_status(client, tokens, monkeypatch):
    """An unreadable file lands in status 'failed' (manual-entry path)."""

    def _boom(path, ext):
        raise RuntimeError("no usable text")

    monkeypatch.setattr(invoice_service, "_extract_file", _boom)
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202
    assert resp.json()["status"] == "failed"
    assert "no usable text" in resp.json()["error"]


def test_upload_scanned_pdf_text_layer_goes_to_manual_entry(client, tokens, monkeypatch, tmp_path):
    """Pilot fail-safe: a scanned (image-only) PDF under OCR_ENGINE=text_layer
    is stored as 'failed' with an extraction_failed audit event — never
    matched, never auto-approved, never a 500. The clerk then corrects the
    fields manually (PATCH /invoices/{id}/fields). Uses the real extractor
    (no _extract_file mock) on a generated image-only PDF."""
    import json
    import sys

    import pymupdf

    # tests/unit/conftest.py adds the repo root for unit tests; the
    # integration conftest does not, so add it here for the generator.
    sys.path.insert(0, str(ROOT))
    from eval.generator import generate_dataset

    dataset = tmp_path / "ds"
    generate_dataset(dataset, total=1, seed=7)
    case = json.loads((dataset / "labels.json").read_text())["cases"][0]
    scanned = tmp_path / "scanned.pdf"
    with pymupdf.open(dataset / case["file"]) as doc:
        new = pymupdf.open()
        for page in doc:
            pix = page.get_pixmap(dpi=150)
            p = new.new_page(width=page.rect.width, height=page.rect.height)
            p.insert_image(page.rect, pixmap=pix)
        new.save(scanned)
    with pymupdf.open(scanned) as doc:
        assert not any(page.get_text().strip() for page in doc)

    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "text_layer")
    resp = upload_invoice(
        client,
        tokens["clerk@demo.test"],
        content=scanned.read_bytes(),
        filename="scanned.pdf",
    )
    assert resp.status_code == 202, resp.text
    body = resp.json()
    assert body["status"] == "failed"
    assert "OCR is not enabled" in body["error"]
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT event_type FROM public.audit_events "
            "WHERE entity_id = %s AND event_type = 'extraction_failed'",
            (body["id"],),
        )
        assert cur.fetchone() is not None


def _upload_exception_invoice(client, tokens, monkeypatch, **kwargs):
    """Upload an invoice priced above contract; returns (invoice, exc)."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150", **kwargs),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    invoice_id = resp.json()["id"]
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert exc_list.status_code == 200
    exc = next(
        e
        for e in exc_list.json()["items"]
        if e["invoice_id"] == invoice_id and e["reason_code"] == "PRICE_ABOVE_CONTRACT"
    )
    return invoice_id, exc


@pytest.mark.parametrize(("synthetic", "trial"), [(True, True), (True, False), (False, True)])
def test_groq_scope_comes_from_tenant_and_preserves_decision(
    client, tokens, monkeypatch, synthetic, trial
):
    import httpx
    from pydantic import SecretStr

    from ap_invoice.config import settings
    from ap_invoice.integrations import groq

    # Create the fixture before activating trial restrictions. Trials can
    # re-match existing records but cannot import arbitrary documents.
    invoice_id, _ = _upload_exception_invoice(client, tokens, monkeypatch)
    with psycopg.connect(TEST_DSN) as conn:
        conn.execute(
            "UPDATE tenants SET is_synthetic=%s, is_trial=%s,"
            " trial_expires_at=now()+ interval '1 day' WHERE id=%s",
            (synthetic, trial, DEMO_TENANT),
        )
    calls = []

    def provider(request):
        import json

        payload = json.loads(request.content)
        code = payload["messages"][1]["content"]
        assert code in ("PRICE_ABOVE_CONTRACT", "PRICE_ABOVE_PO")
        assert "1150" not in str(payload) and "Alpha Steel" not in str(payload)
        calls.append(code)
        content = json.dumps({"summary": groq.HEADINGS[code][0]})
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    monkeypatch.setattr(groq, "groq", groq.GroqExplainer(httpx.MockTransport(provider)))
    monkeypatch.setattr(settings, "llm_provider", "groq")
    monkeypatch.setattr(settings, "groq_api_key", SecretStr("offline-key"))
    rematch = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch", headers=auth_headers(tokens["clerk@demo.test"])
    )
    assert rematch.status_code == 200, rematch.text
    detail = next(
        e for e in rematch.json()["exceptions"] if e["reason_code"] == "PRICE_ABOVE_CONTRACT"
    )
    assert bool(calls) is (synthetic and trial)
    assert detail["explanation_source"] == ("llm" if synthetic and trial else "template")
    assert detail["status"] == "open"
    assert "PKR 1,150.00" in detail["agent_explanation"]
    assert "credit note" in detail["proposed_action"].lower()


def test_exception_detail_has_evidence_and_explanation(client, tokens, monkeypatch):
    """Exceptions carry evidence, a template explanation and an action."""
    _invoice_id, exc = _upload_exception_invoice(client, tokens, monkeypatch)
    detail = client.get(
        f"/api/v1/exceptions/{exc['id']}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert detail.status_code == 200
    body = detail.json()
    assert body["evidence"]["contract_price"] == "1000.0000"
    assert body["evidence"]["contract_ref"] == "cl.5.1"
    # The explanation must come from the LangGraph graph (its sentence
    # format), not a local template: formatted money + clause citation.
    assert "PKR 1,150.00" in body["agent_explanation"]
    assert "exceeds contract price" in body["agent_explanation"]
    assert "(contract cl.5.1)" in body["agent_explanation"]
    assert "credit note" in body["proposed_action"].lower()
    assert body["status"] == "open"


def test_invoice_detail_shapes_for_frontend(client, tokens, monkeypatch):
    """Detail exposes match.findings + extraction field_bbox/raw_text."""
    invoice_id, _exc = _upload_exception_invoice(client, tokens, monkeypatch)
    detail = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert detail.status_code == 200
    body = detail.json()
    findings = body["match"]["findings"]
    assert sorted(f["reason_code"] for f in findings) == [
        "PRICE_ABOVE_CONTRACT",
        "PRICE_ABOVE_PO",
    ]
    assert isinstance(body["extraction"]["field_bbox"], dict)
    assert isinstance(body["extraction"]["raw_text"], str)
    assert "INV-1" in body["extraction"]["raw_text"]


def test_download_invoice_file(client, tokens, monkeypatch, tmp_path: Path):
    """GET /invoices/{id}/file returns the stored original PDF."""
    # Build the PDF inline (same reportlab pattern as test_extraction_pdf):
    # the file used to come from eval/datasets/samples/, which is
    # gitignored, so CI checkouts never had it and this test failed
    # there with FileNotFoundError. The download only round-trips the
    # stored bytes, so any valid PDF works.
    pdf = tmp_path / "sample-01.pdf"
    c = canvas.Canvas(str(pdf), pagesize=A4)
    c.setFont("Courier", 10)
    c.drawString(48, A4[1] - 48, "TAX INVOICE")
    c.drawString(48, A4[1] - 62, "Invoice No: INV-2026-100")
    c.drawString(48, A4[1] - 76, "Total: 12000.00")
    c.showPage()
    c.save()
    with pdf.open("rb") as fh:
        upload = client.post(
            "/api/v1/invoices",
            files={"file": ("sample-01.pdf", fh, "application/pdf")},
            headers=auth_headers(tokens["clerk@demo.test"]),
        )
    assert upload.status_code == 202, upload.text
    invoice_id = upload.json()["id"]
    got = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert got.status_code == 200
    assert got.headers["content-type"] == "application/pdf"
    assert got.content.startswith(b"%PDF")
    url = f"/api/v1/invoices/{invoice_id}/preview"
    headers = auth_headers(tokens["clerk@demo.test"])
    preview = client.get(url, params={"field": "total"}, headers=headers)
    assert preview.status_code == 200
    assert preview.content.startswith(b"\x89PNG")
    assert "no-store" in preview.headers["cache-control"]
    assert client.get(url, params={"field": "invalid"}, headers=headers).status_code == 404
    assert (
        client.get(
            url, params={"field": "total"}, headers=auth_headers(tokens["other@demo.test"])
        ).status_code
        == 404
    )
    # Cross-tenant: the other tenant's clerk cannot download it.
    other = client.get(
        f"/api/v1/invoices/{invoice_id}/file",
        headers=auth_headers(tokens["other@demo.test"]),
    )
    assert other.status_code == 404


def test_patch_po_number_clears_po_not_found(client, tokens, monkeypatch):
    """Correcting po_number via PATCH re-matches against the right PO."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(po_number="PO-999"),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.status_code == 202, resp.text
    assert resp.json()["status"] == "exception"
    invoice_id = resp.json()["id"]
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={
            "po_number": "PO-1",
            "subtotal": "100000.0000",
            "tax_total": "18000.0000",
            "total": "118000.0000",
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "1000",
                    "amount": "100000.0000",
                }
            ],
        },
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    assert patch.json()["status"] == "matched"
    assert patch.json()["match"]["outcome"] == "clear"
    assert patch.json()["po_number"] == "PO-1"


def _financial_snapshot():
    with psycopg.connect(TEST_DSN) as conn:
        return conn.execute(
            "SELECT (SELECT count(*) FROM public.approvals),"
            " (SELECT count(*) FROM public.erp_postings),"
            " (SELECT count(*) FROM public.audit_events),"
            " (SELECT array_agg(status ORDER BY id) FROM public.invoices),"
            " (SELECT array_agg(status ORDER BY id) FROM public.exceptions)"
        ).fetchone()


def _assert_held(response):
    assert response.status_code == 403, response.text
    assert response.json()["error"]["code"] == "FINANCIAL_ACTION_HOLD"


def test_hosted_hold_for_admin_and_approver(client, tokens, monkeypatch):
    from .test_auth_supabase import HS_SECRET, SUPABASE_URL, _supabase_token

    invoice_id, exc = _upload_exception_invoice(client, tokens, monkeypatch)
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    monkeypatch.setattr(settings, "supabase_url", SUPABASE_URL)
    monkeypatch.setattr(settings, "supabase_jwt_secret", HS_SECRET)
    monkeypatch.setattr(settings, "app_env", "pilot")
    monkeypatch.setattr(settings, "financial_action_hold", False)
    for actor, name in [(ADMIN, "admin"), (APPROVER, "approver")]:
        token = _supabase_token(actor, f"{name}@demo.test", aal="aal2")
        headers = {
            **auth_headers(token),
            "Idempotency-Key": "held",
            "X-Financial-Action-Hold": "false",
        }
        assert (
            client.get("/api/v1/auth/me", headers=headers).json()["financial_action_hold"] is True
        )
        assert client.get(f"/api/v1/exceptions/{exc['id']}", headers=headers).status_code == 200
        before = _financial_snapshot()
        for decision in ("approve", "reject"):
            _assert_held(
                client.post(
                    f"/api/v1/exceptions/{exc['id']}/decision",
                    json={"decision": decision, "reason": "Synthetic hold check."},
                    headers=headers,
                )
            )
        _assert_held(client.post(f"/api/v1/invoices/{invoice_id}/post", headers=headers))
        assert _financial_snapshot() == before


def test_decision_flow_approve_and_post(client, tokens, monkeypatch):
    """Approve all exceptions → invoice approved → post → replay same draft."""
    invoice_id, _exc = _upload_exception_invoice(client, tokens, monkeypatch)
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["approver@demo.test"]),
    ).json()["items"]
    open_exc = [e for e in exc_list if e["invoice_id"] == invoice_id]
    assert len(open_exc) == 2  # PRICE_ABOVE_CONTRACT + PRICE_ABOVE_PO
    for i, e in enumerate(open_exc):
        decide = client.post(
            f"/api/v1/exceptions/{e['id']}/decision",
            json={"decision": "approve", "reason": "Credit note agreed."},
            headers={
                **auth_headers(tokens["approver@demo.test"]),
                "Idempotency-Key": f"dec-{i}",
            },
        )
        assert decide.status_code == 200, decide.text
        assert decide.json()["audit_event_id"]
    invoice = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert invoice.json()["status"] == "approved"
    # Switch the hold on after approval. Block decision replay and even
    # a fully eligible post before contacting the adapter or writing history.
    with monkeypatch.context() as hold:
        hold.setattr(settings, "financial_action_hold", True)
        hold.setattr(
            "ap_invoice.integrations.erp.post_draft", lambda **kw: pytest.fail("ERP invoked")
        )
        before = _financial_snapshot()
        headers = auth_headers(tokens["approver@demo.test"])
        _assert_held(
            client.post(
                f"/api/v1/exceptions/{open_exc[0]['id']}/decision",
                json={"decision": "approve", "reason": "Credit note agreed."},
                headers={**headers, "Idempotency-Key": "dec-0"},
            )
        )
        _assert_held(
            client.post(
                f"/api/v1/invoices/{invoice_id}/post",
                headers={**headers, "Idempotency-Key": "post-1"},
            )
        )
        assert _financial_snapshot() == before
    post = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "post-1",
        },
    )
    assert post.status_code == 200, post.text
    assert post.json()["status"] == "posted"
    draft_id = post.json()["draft_id"]
    replay = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "post-1",
        },
    )
    assert replay.status_code == 200
    assert replay.json()["replayed"] is True
    assert replay.json()["draft_id"] == draft_id
    monkeypatch.setattr(settings, "financial_action_hold", True)
    _assert_held(
        client.post(
            f"/api/v1/invoices/{invoice_id}/post",
            headers={**auth_headers(tokens["approver@demo.test"]), "Idempotency-Key": "post-1"},
        )
    )
    with get_conn() as conn, conn.cursor() as cur:
        set_rls_context(conn, ADMIN)
        cur.execute(
            "SELECT count(*) AS n FROM public.erp_postings WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert cur.fetchone()["n"] == 1


def test_decision_segregation_of_duties(client, tokens, monkeypatch):
    """The uploader cannot decide their own invoice's exceptions."""
    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="1150"),
    )
    resp = upload_invoice(client, tokens["approver@demo.test"])
    assert resp.json()["status"] == "exception"
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    exc = exc_list.json()["items"][0]
    decide = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "Self-approval attempt."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "dec-sod",
        },
    )
    assert decide.status_code == 403
    assert decide.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"


def test_decision_approval_limit(client, tokens, monkeypatch):
    """An invoice above the approver's limit needs an admin."""
    make_master_data(price="10000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(unit_price="11000"),
    )
    resp = upload_invoice(client, tokens["clerk@demo.test"])
    assert resp.json()["status"] == "exception"
    exc_list = client.get(
        "/api/v1/exceptions",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    exc = next(e for e in exc_list.json()["items"] if e["reason_code"] == "PRICE_ABOVE_CONTRACT")
    decide = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "Over limit."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "dec-limit",
        },
    )
    assert decide.status_code == 403
    assert decide.json()["error"]["code"] == "APPROVAL_LIMIT_EXCEEDED"
    admin_decide = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "Admin override."},
        headers={
            **auth_headers(tokens["admin@demo.test"]),
            "Idempotency-Key": "dec-limit-admin",
        },
    )
    assert admin_decide.status_code == 200


def test_decision_idempotent_replay(client, tokens, monkeypatch):
    """Replaying the same decision returns the stored result."""
    _invoice_id, exc = _upload_exception_invoice(client, tokens, monkeypatch)
    headers = {
        **auth_headers(tokens["approver@demo.test"]),
        "Idempotency-Key": "dec-replay",
    }
    first = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "reject", "reason": "Vendor to re-issue."},
        headers=headers,
    )
    assert first.status_code == 200
    second = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "reject", "reason": "Vendor to re-issue."},
        headers=headers,
    )
    assert second.status_code == 200
    assert second.json()["replayed"] is True
    with get_conn() as conn, conn.cursor() as cur:
        set_rls_context(conn, ADMIN)
        cur.execute(
            "SELECT count(*) AS n FROM public.approvals WHERE exception_id = %s",
            (exc["id"],),
        )
        assert cur.fetchone()["n"] == 1


def test_decision_requires_reason_and_key(client, tokens, monkeypatch):
    """Missing reason or Idempotency-Key is a 400."""
    _invoice_id, exc = _upload_exception_invoice(client, tokens, monkeypatch)
    no_reason = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "   "},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "dec-x",
        },
    )
    assert no_reason.status_code == 400
    no_key = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "Fine."},
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert no_key.status_code == 400


def test_clerk_cannot_decide(client, tokens, monkeypatch):
    """A clerk (non-approver role) cannot decide exceptions."""
    _invoice_id, exc = _upload_exception_invoice(client, tokens, monkeypatch)
    resp = client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "Clerk attempt."},
        headers={
            **auth_headers(tokens["clerk@demo.test"]),
            "Idempotency-Key": "dec-clerk",
        },
    )
    assert resp.status_code == 403


def test_patch_fields_rematch_clears(client, tokens, monkeypatch):
    """Correcting the price to the contract rate clears the invoice."""
    invoice_id, _exc = _upload_exception_invoice(client, tokens, monkeypatch)
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={
            # Exact shape the frontend sends: flat header fields + lines
            # without description/tax_rate (both optional server-side).
            "invoice_number": "INV-1",
            "currency": "PKR",
            "subtotal": "100000.0000",
            "tax_total": "18000.0000",
            "total": "118000.0000",
            "lines": [
                {
                    "line_no": 1,
                    "sku": "RB-100",
                    "qty": "100",
                    "unit_price": "1000",
                    "amount": "100000.0000",
                }
            ],
        },
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    assert patch.json()["status"] == "matched"
    assert patch.json()["exceptions"] == []


def test_audit_verify_intact(client, tokens, monkeypatch):
    """The hash chain verifies after a full lifecycle."""
    _invoice_id, exc = _upload_exception_invoice(client, tokens, monkeypatch)
    client.post(
        f"/api/v1/exceptions/{exc['id']}/decision",
        json={"decision": "approve", "reason": "OK."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "dec-audit",
        },
    )
    verify = client.post(
        "/api/v1/audit/verify",
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert verify.status_code == 200
    assert verify.json()["intact"] is True
    assert verify.json()["checked"] > 0
    assert verify.json()["first_broken_id"] is None


def test_audit_verify_detects_tamper(client, tokens, monkeypatch):
    """Modifying an audit row breaks the chain at that row."""
    _invoice_id, _exc = _upload_exception_invoice(client, tokens, monkeypatch)
    # Tampering is a database-owner action (DROP/CREATE TRIGGER + direct
    # UPDATE): it runs on a superuser connection, never through the
    # app's pooled app-role connections.
    with psycopg.connect(TEST_DSN) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id FROM public.audit_events WHERE tenant_id = %s ORDER BY id LIMIT 1",
            (DEMO_TENANT,),
        )
        first_id = cur.fetchone()[0]
        cur.execute("DROP TRIGGER audit_events_no_update ON public.audit_events")
        cur.execute(
            "UPDATE public.audit_events SET payload = '{\"tampered\": true}' WHERE id = %s",
            (first_id,),
        )
        cur.execute(
            "CREATE TRIGGER audit_events_no_update BEFORE UPDATE OR DELETE"
            " ON public.audit_events FOR EACH ROW"
            " EXECUTE FUNCTION public.prevent_audit_mutation()"
        )
        conn.commit()
    verify = client.post(
        "/api/v1/audit/verify",
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert verify.json()["intact"] is False
    assert verify.json()["first_broken_id"] == first_id


def test_metrics_summary(client, tokens, monkeypatch):
    """Dashboard numbers reflect the seeded flows."""
    _invoice_id, _exc = _upload_exception_invoice(client, tokens, monkeypatch)
    resp = client.get(
        "/api/v1/metrics/summary",
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["invoices_total"] == 1
    assert body["counts_by_status"]["exception"] == 1
    assert body["open_by_reason"]["PRICE_ABOVE_CONTRACT"] == 1
    assert body["open_by_reason"]["PRICE_ABOVE_PO"] == 1
    # Variance: (1150-1000) * 100 = 15000 flagged savings.
    assert body["flagged_savings"] == "15000.0000"


def test_settings_admin_only(client, tokens):
    """Only admins can change tolerances; anyone can read them."""
    put = client.put(
        "/api/v1/settings",
        json={"qty_tolerance_pct": "0.05"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert put.status_code == 403
    admin_put = client.put(
        "/api/v1/settings",
        json={"qty_tolerance_pct": "0.05"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert admin_put.status_code == 200
    assert admin_put.json()["qty_tolerance_pct"] == "0.0500"
    get = client.get("/api/v1/settings", headers=auth_headers(tokens["viewer@demo.test"]))
    assert get.json()["qty_tolerance_pct"] == "0.0500"


def test_csv_export(client, tokens, monkeypatch):
    """CSV export returns one row per invoice with a header."""
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    upload_invoice(client, tokens["clerk@demo.test"])
    resp = client.get(
        "/api/v1/invoices/export?format=csv",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 200
    lines = resp.text.strip().splitlines()
    assert lines[0].startswith("invoice_number,invoice_date")
    assert len(lines) == 2
    assert "INV-1" in lines[1]


def test_master_data_lists(client, tokens):
    """Vendors, POs, GRNs and contracts are readable."""
    make_master_data()
    headers = auth_headers(tokens["viewer@demo.test"])
    assert client.get("/api/v1/vendors", headers=headers).json()["items"]
    pos = client.get("/api/v1/purchase-orders", headers=headers).json()
    assert pos["items"][0]["po_number"] == "PO-1"
    assert pos["items"][0]["lines"][0]["sku"] == "RB-100"
    grns = client.get("/api/v1/goods-receipts", headers=headers).json()
    assert grns["items"][0]["grn_number"] == "GRN-1"
    contracts = client.get("/api/v1/contracts", headers=headers).json()
    assert contracts["items"][0]["prices"][0]["agreed_unit_price"] == "1000.0000"


def test_viewer_cannot_upload(client, tokens):
    """Viewers are read-only."""
    resp = upload_invoice(client, tokens["viewer@demo.test"])
    assert resp.status_code == 403


def test_pagination_cursor(client, tokens, monkeypatch):
    """Cursor pagination walks the invoice list without overlap."""
    make_master_data()
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    for i in range(3):
        upload_invoice(
            client,
            tokens["clerk@demo.test"],
            content=f"file-{i}".encode(),
            filename=f"inv-{i}.txt",
        )
    headers = auth_headers(tokens["clerk@demo.test"])
    page1 = client.get("/api/v1/invoices?limit=2", headers=headers).json()
    assert len(page1["items"]) == 2
    assert page1["next_cursor"]
    page2 = client.get(
        f"/api/v1/invoices?limit=2&cursor={page1['next_cursor']}",
        headers=headers,
    ).json()
    assert len(page2["items"]) == 1
    assert page2["next_cursor"] is None
    ids = {i["id"] for i in page1["items"]} | {i["id"] for i in page2["items"]}
    assert len(ids) == 3


@pytest.mark.parametrize("bad_cursor", ["!!!", "aGVsbG8="])
def test_invalid_cursor_400(client, tokens, bad_cursor):
    """A malformed cursor is a 400, not a 500."""
    resp = client.get(
        f"/api/v1/invoices?cursor={bad_cursor}",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 400


def test_invoice_order_and_exception_search_across_pages(client, tokens, monkeypatch):
    """Both directions and filtered cursors must agree with the matching rows."""
    make_master_data()
    token = tokens["clerk@demo.test"]
    headers = auth_headers(token)
    for number in ("EARLY-001", "LATE-002"):
        monkeypatch.setattr(
            invoice_service,
            "_extract_file",
            lambda path, ext, n=number: extraction_dict(
                unit_price="1300", qty="20", invoice_number=n
            ),
        )
        assert upload_invoice(client, token, content=number.encode()).status_code == 202
    url = "/api/v1/invoices"
    for sort, number in (("created_at", "EARLY-001"), ("-created_at", "LATE-002")):
        response = client.get(url, headers=headers, params={"sort": sort, "limit": 1})
        assert response.json()["items"][0]["invoice_number"] == number
    assert client.get(url, headers=headers, params={"sort": "invalid"}).status_code == 422
    url = "/api/v1/exceptions"
    params = {"q": "early-001", "limit": 1}
    first = client.get(url, headers=headers, params=params).json()
    assert first["items"][0]["invoice_number"] == "EARLY-001"
    assert first["next_cursor"]
    second = client.get(
        url, headers=headers, params={**params, "cursor": first["next_cursor"]}
    ).json()
    assert second["items"][0]["id"] != first["items"][0]["id"]
    assert second["items"][0]["invoice_number"] == "EARLY-001"
    assert second["next_cursor"] is None
    assert not client.get(url, headers=headers, params={"q": "absent"}).json()["items"]
    result = client.get(url, headers=headers, params={"q": "price above contract"}).json()
    assert len(result["items"]) == 2
