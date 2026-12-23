"""P0 adversarial tests: privilege escalation + inconsistent state transitions.

27% program, workstream P0-SECURITY. These tests attack the decision
and posting guards from the outside: forged/expired/tampered tokens,
cross-tenant access, revoked memberships, segregation-of-duties
bypasses, and state transitions the happy path never exercises
(reject-then-approve, posting over a rejected exception).

TDD status: tests 1, 2 and 6 below are written RED against the
23d622d baseline — each proves a genuine defect before any guard
code changes (see docs/security/AUDIT_27PCT.md §2). The rest are
guards: they pass on the baseline and pin behaviour that must not
regress (role-from-membership, token verification, replay/audit
accounting, terminal-state handling).

All tests use synthetic data only. Direct SQL is fixture setup
(the same pattern as test_decision_guards / test_reliability).
"""

from datetime import UTC, datetime, timedelta
from threading import Barrier, Thread
from uuid import UUID, uuid4

import jwt
import psycopg
from fastapi.testclient import TestClient

from ap_invoice.config import settings
from ap_invoice.main import app

from .conftest import (
    ADMIN,
    APP_TEST_DSN,
    APPROVER,
    CLERK,
    DEMO_TENANT,
    OTHER_TENANT,
    OTHER_USER,
    TEST_DSN,
    auth_headers,
)
from .test_reliability import (
    _approve_all,
    _approved_invoice,
    _post,
    _upload_exception_invoice,
)


def _invoice_row(invoice_id: UUID) -> dict:
    """Direct DB read-back of the invoice row (bypasses the API)."""
    columns = ("status", "invoice_number", "subtotal", "tax_total", "total", "currency")
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT status, invoice_number, subtotal, tax_total, total, currency"
            " FROM public.invoices WHERE tenant_id = %s AND id = %s",
            (DEMO_TENANT, invoice_id),
        )
        row = cur.fetchone()
        assert row is not None, "invoice row must exist"
        return dict(zip(columns, row))


def _audit_count(invoice_id: UUID, event_type: str) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND entity_id = %s AND event_type = %s",
            (DEMO_TENANT, invoice_id, event_type),
        )
        return int(cur.fetchone()[0])


def _approvals_for_invoice(invoice_id: UUID) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.approvals a"
            " JOIN public.exceptions e ON e.id = a.exception_id"
            " WHERE a.tenant_id = %s AND e.invoice_id = %s",
            (DEMO_TENANT, invoice_id),
        )
        return int(cur.fetchone()[0])


def _decide(client, token, exc_id, key, decision="approve", reason="P0 test."):
    return client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": decision, "reason": reason},
        headers={**auth_headers(token), "Idempotency-Key": key},
    )


def _open_exceptions(client, token, invoice_id):
    resp = client.get("/api/v1/exceptions?limit=100", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    return [
        e for e in resp.json()["items"] if e["invoice_id"] == invoice_id and e["status"] == "open"
    ]


def _invoice_status(client, token, invoice_id):
    resp = client.get(f"/api/v1/invoices/{invoice_id}", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    return resp.json()["status"]


def _audit_decision_count(exception_id: UUID) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND entity_id = %s"
            " AND event_type = 'exception_decided'",
            (DEMO_TENANT, exception_id),
        )
        return int(cur.fetchone()[0])


def _approvals_count(exception_id: UUID) -> int:
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.approvals WHERE tenant_id = %s AND exception_id = %s",
            (DEMO_TENANT, exception_id),
        )
        return int(cur.fetchone()[0])


def _craft_token(user_id: UUID, email: str, *, secret: str | None = None, **claims):
    """A stub-provider JWT built by hand (forgery / expiry tests)."""
    payload = {"sub": str(user_id), "email": email, "iat": datetime.now(UTC)}
    payload.update(claims)
    return jwt.encode(
        payload,
        secret if secret is not None else settings.jwt_secret,
        algorithm="HS256",
    )


# ---------------------------------------------------------------------------
# §1 — Rejected-invoice resurrection (DEFECTS: RED on the 23d622d baseline)
# ---------------------------------------------------------------------------


def test_reject_then_approve_second_exception_keeps_invoice_rejected(client, tokens, monkeypatch):
    """A rejection is final for the invoice: approving the remaining
    open exception records that decision but must NOT flip the
    invoice from 'rejected' back to 'approved' — and the invoice
    must stay unpostable. RED on baseline: the approve flips the
    invoice to 'approved' (any rejection is silently overridden)."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    assert len(exc) == 2
    rejected = _decide(
        client, tokens["approver@demo.test"], exc[0]["id"], "p0-rej-1", "reject", "Price wrong."
    )
    assert rejected.status_code == 200, rejected.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "rejected"
    approved = _decide(
        client,
        tokens["admin@demo.test"],
        exc[1]["id"],
        "p0-rej-2",
        "approve",
        "Second line agreed.",
    )
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "approved"
    # The invoice-level outcome must stay rejected: a human already
    # refused this invoice, and a single-exception approval cannot
    # override that refusal.
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "rejected"
    post = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={**auth_headers(tokens["approver@demo.test"]), "Idempotency-Key": "p0-rej-post"},
    )
    assert post.status_code == 409, post.text
    assert post.json()["error"]["code"] == "CONFLICT"


def test_posting_refused_when_any_exception_rejected(client, tokens):
    """Defense in depth for §1: even if the database ever holds the
    inconsistent state (invoice 'approved' with a rejected
    exception), posting must refuse — the posting re-check may not
    trust the invoice status plus the latest approval alone. RED on
    baseline: the post succeeds (200) with a draft created."""
    invoice_id = uuid4()
    exc_approved, exc_rejected = uuid4(), uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.invoices"
            " (id, tenant_id, invoice_number, currency, total, status,"
            "  file_sha256, uploaded_by)"
            " VALUES (%s, %s, 'INV-P0-2', 'PKR', 1000.00, 'approved', %s, %s)",
            (invoice_id, DEMO_TENANT, "a" * 64, CLERK),
        )
        for exc_id, status in ((exc_approved, "approved"), (exc_rejected, "rejected")):
            cur.execute(
                "INSERT INTO public.exceptions"
                " (id, tenant_id, invoice_id, reason_code, status)"
                " VALUES (%s, %s, %s, 'PRICE_ABOVE_PO', %s)",
                (exc_id, DEMO_TENANT, invoice_id, status),
            )
        cur.execute(
            "INSERT INTO public.approvals"
            " (tenant_id, exception_id, decided_by, decision, reason)"
            " VALUES (%s, %s, %s, 'approve', 'Agreed.')",
            (DEMO_TENANT, exc_approved, APPROVER),
        )
        cur.execute(
            "INSERT INTO public.approvals"
            " (tenant_id, exception_id, decided_by, decision, reason)"
            " VALUES (%s, %s, %s, 'reject', 'Not agreed.')",
            (DEMO_TENANT, exc_rejected, ADMIN),
        )
    post = client.post(
        f"/api/v1/invoices/{invoice_id}/post",
        headers={**auth_headers(tokens["approver@demo.test"]), "Idempotency-Key": "p0-rej-post-2"},
    )
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "EXCEPTION_REJECTED"
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS n FROM public.erp_postings WHERE tenant_id = %s AND invoice_id = %s",
            (DEMO_TENANT, invoice_id),
        )
        assert int(cur.fetchone()[0]) == 0
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND entity_id = %s AND event_type = 'invoice_posted'",
            (DEMO_TENANT, invoice_id),
        )
        assert int(cur.fetchone()[0]) == 0


# ---------------------------------------------------------------------------
# §2 — Privilege escalation
# ---------------------------------------------------------------------------


def test_viewer_cannot_decide(client, tokens, monkeypatch):
    """A viewer holds no decision power, even on a valid exception."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    decide = _decide(client, tokens["viewer@demo.test"], exc[0]["id"], "p0-viewer")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "FORBIDDEN"


def test_cross_tenant_decision_and_detail_are_404(client, tokens, monkeypatch):
    """Another tenant's admin gets 404 (not 403) on both the detail
    and the decision — the exception's existence must not leak."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    detail = client.get(
        f"/api/v1/exceptions/{exc[0]['id']}",
        headers=auth_headers(tokens["other@demo.test"]),
    )
    assert detail.status_code == 404, detail.text
    decide = _decide(client, tokens["other@demo.test"], exc[0]["id"], "p0-xtenant")
    assert decide.status_code == 404, decide.text
    assert decide.json()["error"]["code"] == "NOT_FOUND"


def test_forged_token_with_wrong_secret_is_401(client):
    """A JWT signed with any secret other than the server's is
    rejected — no crafted token reaches the API."""
    forged = _craft_token(
        APPROVER, "approver@demo.test", secret="wrong-signing-key-for-forged-token"
    )
    resp = client.get("/api/v1/auth/me", headers=auth_headers(forged))
    assert resp.status_code == 401, resp.text
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def test_token_without_expiry_is_rejected(client):
    """A stub token with no exp claim must not verify: PyJWT accepts
    exp-less tokens by default, so a token minted without an expiry
    would otherwise stay valid forever. RED on baseline (200)."""
    token = _craft_token(APPROVER, "approver@demo.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401, resp.text
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def test_expired_token_is_401(client):
    """An expired stub token is rejected, not treated as a session."""
    token = _craft_token(
        APPROVER,
        "approver@demo.test",
        exp=datetime.now(UTC) - timedelta(hours=1),
    )
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401, resp.text


def test_role_claim_in_token_is_ignored(client, tokens, monkeypatch):
    """Authorization comes from the memberships table, never from
    token claims: a clerk token carrying a forged 'role: admin'
    claim is still a clerk and cannot decide."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    forged = _craft_token(
        CLERK,
        "clerk@demo.test",
        role="admin",
        exp=datetime.now(UTC) + timedelta(hours=1),
    )
    decide = _decide(client, forged, exc[0]["id"], "p0-roleclaim")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "FORBIDDEN"


def test_decision_after_membership_revoked_is_403(client, tokens, monkeypatch):
    """Revoking a membership revokes decision power immediately: the
    token is still cryptographically valid, but authorization is
    re-read from memberships on every request."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "DELETE FROM public.memberships WHERE user_id = %s AND tenant_id = %s",
            (APPROVER, DEMO_TENANT),
        )
    decide = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "p0-revoked")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "FORBIDDEN"


def test_uploader_approver_cannot_decide_own_upload_but_admin_can(client, tokens, monkeypatch):
    """Segregation of duties binds the person, not the role: an
    approver who uploaded the invoice cannot decide its exceptions,
    while a different approver (admin) can."""
    invoice_id = _upload_exception_invoice(
        client, tokens, monkeypatch, uploader="approver@demo.test"
    )
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    decide = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "p0-sod-up")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"
    admin = _decide(client, tokens["admin@demo.test"], exc[0]["id"], "p0-sod-up-adm")
    assert admin.status_code == 200, admin.text


def test_last_field_editor_cannot_decide(client, tokens, monkeypatch):
    """An approver who corrected the invoice's fields last is barred
    from deciding — the correction re-runs the match, so the decider
    must decide the regenerated exceptions, and SoD still applies."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"invoice_number": "INV-1-CORRECTED"},
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    assert len(exc) == 2
    decide = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "p0-sod-ed")
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"
    admin = _decide(client, tokens["admin@demo.test"], exc[0]["id"], "p0-sod-ed-adm")
    assert admin.status_code == 200, admin.text


# ---------------------------------------------------------------------------
# §3 — Inconsistent transitions / request validation / replay accounting
# ---------------------------------------------------------------------------


def test_decision_without_idempotency_key_is_400(client, tokens, monkeypatch):
    """The Idempotency-Key header is mandatory on decisions."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    resp = client.post(
        f"/api/v1/exceptions/{exc[0]['id']}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_decision_with_whitespace_only_idempotency_key_is_400(client, tokens, monkeypatch):
    """A whitespace-only Idempotency-Key is blank, not a key (N-11).

    Same blank-key pattern P7 fixed on the post route
    (``api/invoices.py``); the decision endpoint accepted ``"   "``
    and decided the exception under it.
    """
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    resp = client.post(
        f"/api/v1/exceptions/{exc[0]['id']}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "   ",
        },
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_empty_reason_is_400_and_invalid_decision_is_422(client, tokens, monkeypatch):
    """A blank reason is rejected (400); an unknown decision value is
    rejected by the schema (422) — 'defer'/'escalate' are not
    decisions this endpoint accepts."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    blank = _decide(
        client, tokens["approver@demo.test"], exc[0]["id"], "p0-blank", "approve", "   "
    )
    assert blank.status_code == 400, blank.text
    assert blank.json()["error"]["code"] == "VALIDATION_ERROR"
    bogus = client.post(
        f"/api/v1/exceptions/{exc[0]['id']}/decision",
        json={"decision": "defer", "reason": "Later."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "p0-defer",
        },
    )
    assert bogus.status_code == 422, bogus.text


def test_decision_on_unknown_exception_is_404(client, tokens):
    """Deciding a nonexistent exception is a 404, not a 500."""
    decide = _decide(client, tokens["approver@demo.test"], uuid4(), "p0-unknown")
    assert decide.status_code == 404, decide.text
    assert decide.json()["error"]["code"] == "NOT_FOUND"


def test_concurrent_approve_and_reject_one_wins_one_audit_event(client, tokens, monkeypatch):
    """Two deciders racing with OPPOSITE decisions: exactly one
    lands (200), the other gets 409, and exactly one approval row
    and one audit event exist — no split-brain outcome."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    exc_id = UUID(exc[0]["id"])
    barrier = Barrier(2)
    results: dict[str, int] = {}

    def _attempt(name, token, decision):
        barrier.wait(timeout=30)
        with TestClient(app, raise_server_exceptions=False) as c:
            resp = _decide(c, token, exc_id, f"p0-race-{name}", decision)
            results[name] = resp.status_code

    t1 = Thread(target=_attempt, args=("approve", tokens["approver@demo.test"], "approve"))
    t2 = Thread(target=_attempt, args=("reject", tokens["admin@demo.test"], "reject"))
    t1.start()
    t2.start()
    t1.join(timeout=60)
    t2.join(timeout=60)
    assert sorted(results.values()) == [200, 409], results
    assert _approvals_count(exc_id) == 1
    assert _audit_decision_count(exc_id) == 1


def test_replay_writes_no_second_approval_or_audit_event(client, tokens, monkeypatch):
    """Replaying the exact same decision returns the stored approval
    without a second approvals row or a second audit event."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    exc_id = UUID(exc[0]["id"])
    first = _decide(
        client, tokens["approver@demo.test"], exc_id, "p0-replay-1", "approve", "Agreed."
    )
    assert first.status_code == 200, first.text
    assert first.json()["replayed"] is False
    replay = _decide(
        client, tokens["approver@demo.test"], exc_id, "p0-replay-2", "approve", "Agreed."
    )
    assert replay.status_code == 200, replay.text
    assert replay.json()["replayed"] is True
    assert _approvals_count(exc_id) == 1
    assert _audit_decision_count(exc_id) == 1


# ---------------------------------------------------------------------------
# §3b — OPEN-1, Option A (DECIDED 2026-11-22, ADR-0008): approved invoices
# are TERMINAL for direct correction. The P0 test below previously
# asserted the opposite (correction drops an approved invoice back to
# 'exception'); it was rewritten when the founder ruled Option A.
# Correcting an approved invoice is refused with 409 INVOICE_TERMINAL,
# the invoice keeps its approval, and a genuinely wrong approved
# invoice needs the separate un-approve / re-approval workflow (not
# yet specified — see ADR-0008). The rejected alternatives were
# (b) correctable-with-re-approval and (c) silent reopen.
# ---------------------------------------------------------------------------


def test_correcting_approved_invoice_is_refused_409_and_state_unchanged(
    client, tokens, monkeypatch
):
    """Option A: PATCH on an approved invoice is refused with 409
    INVOICE_TERMINAL — the approval is a point-in-time decision and
    the figures it authorised must not change underneath it. The
    invoice stays 'approved', its financial values are unchanged, no
    successful-correction audit event is written, the approval rows
    stay valid (the invoice still posts), and the blocked attempt
    leaves no trace in the invoice row."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    assert before["status"] == "approved"
    assert _approvals_for_invoice(invoice_id) == 2
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"total": "12000.00"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 409, patch.text
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"
    # Direct DB read-back: nothing about the invoice row moved.
    after = _invoice_row(invoice_id)
    assert after == before, f"blocked correction mutated the invoice row: {before} -> {after}"
    assert _approvals_for_invoice(invoice_id) == 2
    # No successful-correction audit event for the blocked attempt.
    assert _audit_count(invoice_id, "invoice_fields_updated") == 0
    # The approval is still valid: the invoice posts normally.
    post = _post(client, tokens, invoice_id, key="p0-corr-post-a")
    assert post.status_code == 200, post.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "posted"


def test_rematch_approved_invoice_is_refused_409(client, tokens, monkeypatch):
    """Option A, rematch path: re-matching an approved invoice is
    refused with the same 409 INVOICE_TERMINAL — rematch must not
    silently un-approve it either. (Pins the P1 rematch guard from
    the adversarial file; test_p1_reliability pins it too.)"""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/rematch",
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


def test_correcting_unapproved_invoice_still_succeeds_and_rematches(client, tokens, monkeypatch):
    """Regression guard for Option A: the terminal rule applies only
    to approved/posted/rejected invoices. Correcting a not-yet-
    approved (exception) invoice still succeeds and re-runs the
    match, regenerating its open exceptions."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "exception"
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"total": "12000.00"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert patch.status_code == 200, patch.text
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "exception"
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    # The re-match regenerates the open exceptions: the two original
    # price findings survive, and the changed total adds a
    # TOTAL_MISMATCH of its own — the point is the match re-ran, not
    # the exact count.
    assert {e["reason_code"] for e in exc} >= {"PRICE_ABOVE_CONTRACT", "PRICE_ABOVE_PO"}
    assert _audit_count(invoice_id, "invoice_fields_updated") == 1


def test_admin_correcting_approved_invoice_is_refused_409(client, tokens, monkeypatch):
    """Option A, no admin bypass: an admin holds no correction power
    over an approved invoice either — the terminal guard is a state
    rule, not a role rule, and the service layer takes no role."""
    invoice_id = _approved_invoice(client, tokens, monkeypatch)
    before = _invoice_row(invoice_id)
    patch = client.patch(
        f"/api/v1/invoices/{invoice_id}/fields",
        json={"total": "12000.00"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert patch.status_code == 409, patch.text
    assert patch.json()["error"]["code"] == "INVOICE_TERMINAL"
    assert _invoice_row(invoice_id) == before
    assert _invoice_status(client, tokens["approver@demo.test"], invoice_id) == "approved"


# ---------------------------------------------------------------------------
# §4 — Multi-tenancy proofs (app role, direct SQL)
# ---------------------------------------------------------------------------


def test_cross_tenant_approvals_and_audit_invisible_via_app_role(client, tokens, monkeypatch):
    """Through the app role with another tenant's context, this
    tenant's approvals and audit events simply do not exist."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    _approve_all(client, tokens, invoice_id)
    with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('request.jwt.claims', %s, false)",
            (f'{{"sub": "{OTHER_USER}"}}',),
        )
        cur.execute(
            "SELECT count(*) AS n FROM public.approvals WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert int(cur.fetchone()[0]) == 0
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert int(cur.fetchone()[0]) == 0


def test_audit_events_cannot_be_updated_by_app_role_and_chain_stays_intact(
    client, tokens, monkeypatch
):
    """The append-only audit trail resists tampering even by the app
    role: an UPDATE through the app role touches zero rows — there
    is no UPDATE policy on ``audit_events`` under FORCE RLS (the
    ``audit_events_no_update`` trigger is the backstop for any row
    that ever became visible) — and the hash chain still verifies
    afterwards. (Note: UPDATE is GRANTED to the app role by
    ``db-create-app-role.sql`` — the block is RLS, not the grant.)"""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    decided = _decide(client, tokens["approver@demo.test"], exc[0]["id"], "p0-audit-upd")
    assert decided.status_code == 200, decided.text
    with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('request.jwt.claims', %s, false)",
            (f'{{"sub": "{ADMIN}"}}',),
        )
        cur.execute(
            "SELECT id, payload FROM public.audit_events WHERE tenant_id = %s ORDER BY id",
            (DEMO_TENANT,),
        )
        before = cur.fetchall()
        assert before, "expected audit rows to exist before the tamper attempt"
        cur.execute(
            "UPDATE public.audit_events SET payload = '{}' WHERE tenant_id = %s",
            (DEMO_TENANT,),
        )
        assert cur.rowcount == 0, "app-role UPDATE must touch zero audit rows"
        cur.execute(
            "SELECT id, payload FROM public.audit_events WHERE tenant_id = %s ORDER BY id",
            (DEMO_TENANT,),
        )
        assert cur.fetchall() == before, "audit payloads must be unchanged"
    verify = client.post(
        "/api/v1/audit/verify",
        json={},
        headers=auth_headers(tokens["approver@demo.test"]),
    )
    assert verify.status_code == 200, verify.text
    assert verify.json()["intact"] is True


# ---------------------------------------------------------------------------
# §5 — Auth / session: enumeration, tenant-header escalation
# ---------------------------------------------------------------------------


def test_login_unknown_email_and_wrong_password_are_indistinguishable(client):
    """Login failures do not reveal whether the email exists: unknown
    email and wrong password return the identical 401 envelope.
    (Timing differs — PBKDF2 is skipped for unknown users — see
    AUDIT_27PCT.md observation O-2; the response body does not leak.)"""
    unknown = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@demo.test", "password": "demo1234"},
    )
    wrong = client.post(
        "/api/v1/auth/login",
        json={"email": "clerk@demo.test", "password": "not-the-password"},
    )
    assert unknown.status_code == 401, unknown.text
    assert wrong.status_code == 401, wrong.text

    # Identical envelope except request_id, which is per-request by
    # design (comparing the full bodies can never pass).
    def _envelope(resp):
        body = resp.json()["error"]
        assert body.get("request_id"), "error envelope must carry a request_id"
        return {k: v for k, v in body.items() if k != "request_id"}

    assert _envelope(unknown) == _envelope(wrong)


def test_decision_with_other_tenant_header_is_403(client, tokens, monkeypatch):
    """The X-Tenant-ID header cannot escalate a caller into a tenant
    they hold no membership in."""
    invoice_id = _upload_exception_invoice(client, tokens, monkeypatch)
    exc = _open_exceptions(client, tokens["approver@demo.test"], invoice_id)
    decide = client.post(
        f"/api/v1/exceptions/{exc[0]['id']}/decision",
        json={"decision": "approve", "reason": "Agreed."},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "p0-tenant-hdr",
            "X-Tenant-ID": str(OTHER_TENANT),
        },
    )
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "FORBIDDEN"


def test_unauthenticated_and_garbage_token_requests_are_401(client):
    """Every protected surface 401s without a valid token: no bearer
    at all, and a garbage bearer, on both reads and decisions."""
    for headers in ({}, {"Authorization": "Bearer garbage-token"}):
        resp = client.get("/api/v1/auth/me", headers=headers)
        assert resp.status_code == 401, resp.text
        resp = client.get("/api/v1/exceptions", headers=headers)
        assert resp.status_code == 401, resp.text
