"""Phase B (final integration) — T22-F1: evaluation-operator authorization.

The hosted pilot has no Admin membership, so nobody on hosted can
issue an evaluation invite today. The fix is a dedicated,
least-privilege role `evaluation_operator`, held by a
founder-controlled user in a dedicated non-trial program tenant
(migration 20261130120000_evaluation_operator_role.sql). The operator
may ONLY run the program-admin surface (issue invites, list trials,
delete a trial, cross-trial feedback dashboard). It may NOT approve
or reject invoices, read pilot/trial invoices, set approval limits,
or touch the pilot tenant — and MFA is required for it in Supabase
mode, same as approver/admin.

TDD: written against the implementation on this branch (the role
value, PROGRAM_ADMIN_ROLES, and `_mfa_required_for` extension).
Uses the integration conftest fixtures (real local Postgres,
app-role TestClient). The program tenant + operator users are
created per test through the superuser connection, exactly like the
expiry setup in test_evaluation.py — never by direct app-role SQL
(the app role has no INSERT on tenants by design).
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
import psycopg
import pytest

from ap_invoice import supabase_auth
from ap_invoice.api.deps import rate_limiter
from ap_invoice.auth import hash_password
from ap_invoice.config import settings
from tests.integration.conftest import (
    TEST_DSN,
    auth_headers,
)

TRIAL_PASSWORD = "TrialPass123!"

PROGRAM_TENANT = UUID("44444444-4444-4444-8444-444444444444")
OPERATOR = UUID("33333333-3333-4333-8333-333333333336")
OPERATOR_NOLIMIT = UUID("33333333-3333-4333-8333-333333333337")

# Supabase-provider MFA tests (same test-only HS256 setup as
# test_auth_supabase.py — no live project, no network).
_SUPABASE_URL = "https://test-ref.supabase.co"
_ISSUER = f"{_SUPABASE_URL}/auth/v1"
_HS_SECRET = "test-only-hs256-secret-for-integration-tests"


@contextmanager
def super_conn():
    """Superuser connection for test setup/verification only."""
    with psycopg.connect(TEST_DSN, row_factory=psycopg.rows.dict_row) as conn:
        yield conn


@pytest.fixture()
def operator_setup():
    """Program tenant + two operator users (one with a finite
    approval limit, one without). Runs after the autouse DB reset,
    so the rows exist for exactly one test."""
    pw = hash_password("demo1234")
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.tenants (id, name, is_synthetic, is_trial)"
            " VALUES (%s, %s, true, false)",
            (PROGRAM_TENANT, "Evaluation Program"),
        )
        for user_id, email in (
            (OPERATOR, "operator@demo.test"),
            (OPERATOR_NOLIMIT, "operator-nolimit@demo.test"),
        ):
            cur.execute(
                "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
                (user_id, email, pw),
            )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)"
            " VALUES (%s, %s, 'evaluation_operator', '500000.00')",
            (OPERATOR, PROGRAM_TENANT),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)"
            " VALUES (%s, %s, 'evaluation_operator', NULL)",
            (OPERATOR_NOLIMIT, PROGRAM_TENANT),
        )
    return {"tenant_id": PROGRAM_TENANT, "operator": OPERATOR}


def _operator_login(client, email):
    """Log an operator in (clears the login limiter first: the
    tokens fixture already spent the 5/60s per-IP budget)."""
    rate_limiter._hits.clear()
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": "demo1234"})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def _trial_login(client, email):
    rate_limiter._hits.clear()
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": TRIAL_PASSWORD})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def _issue(client, token, company="Acme Corp", role="ap_clerk", limit=None, days=14):
    body: dict[str, object] = {"company_name": company, "role": role, "expires_in_days": days}
    if limit is not None:
        body["approval_limit"] = limit
    return client.post("/api/v1/evaluation/invites", json=body, headers=auth_headers(token))


def _redeem(client, code, email):
    return client.post(
        "/api/v1/evaluation/redeem",
        json={
            "code": code,
            "contact_name": "Trial User",
            "email": email,
            "password": TRIAL_PASSWORD,
        },
    )


def _make_trial(client, issuer_token, email, role="ap_clerk", limit=None):
    issued = _issue(client, issuer_token, role=role, limit=limit)
    assert issued.status_code == 201, issued.text
    redeemed = _redeem(client, issued.json()["code"], email)
    assert redeemed.status_code == 200, redeemed.text
    return UUID(redeemed.json()["tenant_id"])


def _mint_supabase_token(user_id, email, **overrides):
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "email": email,
        "aud": "authenticated",
        "role": "authenticated",
        "iss": _ISSUER,
        "iat": now,
        "exp": now + timedelta(hours=1),
    }
    payload.update(overrides)
    return jwt.encode(payload, _HS_SECRET, algorithm="HS256", headers={"kid": "hs-key"})


@pytest.fixture()
def supabase_provider(monkeypatch):
    """Switch the app under test to the Supabase provider (HS256)."""
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    monkeypatch.setattr(settings, "supabase_url", _SUPABASE_URL)
    monkeypatch.setattr(settings, "supabase_jwt_secret", _HS_SECRET)
    supabase_auth.clear_jwks_cache()
    yield
    supabase_auth.clear_jwks_cache()


# ---------------------------------------------------------------------------
# The operator can issue (T22-F1: the gap is closed)
# ---------------------------------------------------------------------------


def test_operator_can_issue_first_seat_invite(client, operator_setup):
    """An evaluation operator can issue a first-seat invite, and the
    issuance is written to the audit trail in the operator's tenant
    — without the plaintext code anywhere in the audit details."""
    token = _operator_login(client, "operator@demo.test")
    resp = _issue(client, token, company="Operator Corp")
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["code"].startswith("eval-") and len(body["code"]) > 20
    assert body["role"] == "ap_clerk"
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT actor_id, entity_type, payload FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = 'evaluation_invite_issued'",
            (PROGRAM_TENANT,),
        )
        rows = cur.fetchall()
    assert len(rows) == 1
    assert rows[0]["actor_id"] == OPERATOR
    assert rows[0]["entity_type"] == "evaluation_invite"
    assert rows[0]["payload"]["role"] == "ap_clerk"
    assert rows[0]["payload"]["company"] == "Operator Corp"
    assert "eval-" not in str(rows[0]["payload"])


def test_operator_approver_invite_bounded_by_own_limit(client, operator_setup):
    """The operator's own membership limit bounds the approver
    invites it may issue — exactly the admin discipline, and a NULL
    or exceeded limit grants nothing."""
    token = _operator_login(client, "operator@demo.test")
    ok = _issue(client, token, role="approver", limit="500000.00")
    assert ok.status_code == 201, ok.text
    over = _issue(client, token, role="approver", limit="500000.01")
    assert over.status_code == 403, over.text
    assert over.json()["error"]["code"] == "FORBIDDEN"


def test_operator_without_limit_cannot_issue_approver_invite(client, operator_setup):
    """An operator with no approval limit configured cannot grant
    one — a NULL limit is no authority, not unbounded authority."""
    token = _operator_login(client, "operator-nolimit@demo.test")
    resp = _issue(client, token, role="approver", limit="100.00")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED"
    # The same operator CAN still issue clerk invites (no limit needed).
    assert _issue(client, token, role="ap_clerk").status_code == 201


def test_operator_can_use_program_admin_surface(client, operator_setup, tokens):
    """The operator can list trials, read the cross-trial feedback
    dashboard, and delete a trial (retention) — the program-admin
    surface, all audited in the operator's own tenant."""
    operator_token = _operator_login(client, "operator@demo.test")
    admin = tokens["admin@demo.test"]
    trial_id = _make_trial(client, admin, "op-surface@trial.test")
    resp = client.get("/api/v1/evaluation/trials", headers=auth_headers(operator_token))
    assert resp.status_code == 200, resp.text
    listed = [t["id"] for t in resp.json()["items"]]
    assert str(trial_id) in listed
    # The operator's own program tenant is not a trial: never listed.
    assert str(PROGRAM_TENANT) not in listed
    resp = client.get("/api/v1/evaluation/feedback/all", headers=auth_headers(operator_token))
    assert resp.status_code == 200, resp.text
    assert (
        client.delete(
            f"/api/v1/evaluation/trials/{trial_id}", headers=auth_headers(operator_token)
        ).status_code
        == 409
    )
    with super_conn() as conn:
        conn.execute(
            "UPDATE tenants SET trial_expires_at = now() - interval '31 days' WHERE id = %s",
            (trial_id,),
        )
    resp = client.delete(
        f"/api/v1/evaluation/trials/{trial_id}", headers=auth_headers(operator_token)
    )
    assert resp.status_code == 200, resp.text
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM public.audit_events WHERE tenant_id = %s"
            " AND event_type = 'trial_deleted'",
            (PROGRAM_TENANT,),
        )
        assert cur.fetchone() is not None
        cur.execute("SELECT 1 FROM public.tenants WHERE id = %s", (trial_id,))
        assert cur.fetchone() is None


# ---------------------------------------------------------------------------
# The operator cannot do anything else (least privilege)
# ---------------------------------------------------------------------------


def test_operator_cannot_approve_or_post_or_set_limits(client, operator_setup, tokens):
    """The operator holds no approver/clerk/admin role: the approval
    gate, the ERP-posting gate, and the admin-only limit endpoint
    all refuse it — before any data is touched. (The invoice LIST
    is deliberately not one of them: it uses plain get_context, so
    any member may list their OWN tenant's invoices — the operator's
    program tenant holds none, and the list returns empty, not
    pilot data. See test_operator_cannot_read_another_trial_data
    for the cross-tenant proof.)"""
    token = _operator_login(client, "operator@demo.test")
    decide = client.post(
        "/api/v1/exceptions/00000000-0000-4000-8000-000000000000/decision",
        json={"decision": "approve", "reason": "operator trying to approve"},
        headers={**auth_headers(token), "Idempotency-Key": "op-decide-1"},
    )
    assert decide.status_code == 403, decide.text
    assert decide.json()["error"]["code"] == "FORBIDDEN"
    post = client.post(
        "/api/v1/invoices/00000000-0000-4000-8000-000000000000/post",
        headers=auth_headers(token),
    )
    assert post.status_code == 403, post.text
    assert post.json()["error"]["code"] == "FORBIDDEN"
    own_list = client.get("/api/v1/invoices", headers=auth_headers(token))
    assert own_list.status_code == 200, own_list.text
    assert own_list.json()["items"] == []
    limit = client.put(
        "/api/v1/memberships/00000000-0000-4000-8000-000000000000",
        json={"approval_limit": "1.00"},
        headers=auth_headers(token),
    )
    assert limit.status_code == 403, limit.text


def test_operator_cannot_read_another_trial_data(client, operator_setup, tokens):
    """Tenant isolation holds for the operator: it cannot read a
    trial's feedback, and a trial invoice is unreachable both with
    the trial's tenant header (not a member: 403) and without it
    (tenant-scoped lookup: 404)."""
    operator_token = _operator_login(client, "operator@demo.test")
    admin = tokens["admin@demo.test"]
    trial_id = _make_trial(client, admin, "op-isolation@trial.test")
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id FROM public.invoices WHERE tenant_id = %s LIMIT 1", (trial_id,))
        invoice_id = cur.fetchone()["id"]
    feedback = client.get("/api/v1/evaluation/feedback", headers=auth_headers(operator_token))
    assert feedback.status_code == 403, feedback.text
    assert feedback.json()["error"]["code"] == "NOT_A_TRIAL_TENANT"
    as_member = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers={**auth_headers(operator_token), "X-Tenant-ID": str(trial_id)},
    )
    assert as_member.status_code == 403, as_member.text
    scoped = client.get(f"/api/v1/invoices/{invoice_id}", headers=auth_headers(operator_token))
    assert scoped.status_code == 404, scoped.text


def test_operator_in_a_trial_tenant_cannot_issue(client, operator_setup, tokens):
    """Defense in depth: even a membership carrying the operator
    role INSIDE a trial tenant cannot issue — the non-trial guard
    fires regardless of role."""
    admin = tokens["admin@demo.test"]
    trial_id = _make_trial(client, admin, "op-trial@trial.test")
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)"
            " VALUES (%s, %s, 'evaluation_operator', '500000.00')",
            (OPERATOR, trial_id),
        )
    token = _operator_login(client, "operator@demo.test")
    resp = client.post(
        "/api/v1/evaluation/invites",
        json={"company_name": "Trial Tenant Co", "role": "ap_clerk", "expires_in_days": 14},
        headers={**auth_headers(token), "X-Tenant-ID": str(trial_id)},
    )
    assert resp.status_code == 403, resp.text


def test_unauthenticated_invite_issuance_rejected(client):
    """No public unauthenticated invitation endpoint exists:
    issuing without a token is a 401, not a 403 or a 201."""
    resp = client.post(
        "/api/v1/evaluation/invites",
        json={"company_name": "Nobody", "role": "ap_clerk", "expires_in_days": 14},
    )
    assert resp.status_code == 401, resp.text


def test_trial_user_still_cannot_issue(client, operator_setup, tokens):
    """A trial user cannot issue invites — the operator role changes
    nothing about trial tenants, which hold neither admin nor
    operator memberships."""
    admin = tokens["admin@demo.test"]
    _make_trial(client, admin, "op-trialuser@trial.test")
    trial_token = _trial_login(client, "op-trialuser@trial.test")
    assert _issue(client, trial_token).status_code == 403


# ---------------------------------------------------------------------------
# MFA is required for the operator (Supabase mode, FR-18)
# ---------------------------------------------------------------------------


def test_mfa_required_for_operator_at_aal1(client, operator_setup, supabase_provider):
    """An operator presenting an AAL1 Supabase token 403s as
    MFA_REQUIRED on every authenticated endpoint — the
    founder-controlled program identity carries the same strong-auth
    requirement as an admin."""
    token = _mint_supabase_token(OPERATOR, "operator@demo.test", aal="aal1")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "MFA_REQUIRED"


def test_mfa_passes_for_operator_at_aal2(client, operator_setup, supabase_provider):
    """An AAL2 operator token is a normal authenticated session."""
    token = _mint_supabase_token(OPERATOR, "operator@demo.test", aal="aal2")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text


def test_mfa_missing_aal_claim_fails_closed_for_operator(client, operator_setup, supabase_provider):
    """No aal claim at all is not aal2: fail closed for the operator."""
    token = _mint_supabase_token(OPERATOR, "operator@demo.test")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "MFA_REQUIRED"
