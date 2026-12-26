"""Task 22 targeted check (folded into the final integration branch,
Phase B — was uncommitted in the Task 22 worktree).

Property (i): retention cleanup cannot delete another company's records.
Creates two trials A and B, deletes A as admin, and asserts B's tenant,
memberships, invoices, and feedback all survive while A's rows are gone.
"""

from uuid import UUID

import psycopg
import pytest

from ap_invoice.api.deps import rate_limiter

from .conftest import TEST_DSN, auth_headers

TRIAL_PASSWORD = "TrialPass123!x"


def _issue(client, admin_token, company, *, role="ap_clerk", limit=None, tenant_id=None):
    body = {"company_name": company, "role": role, "expires_in_days": 14}
    if limit is not None:
        body["approval_limit"] = limit
    if tenant_id is not None:
        body["tenant_id"] = str(tenant_id)
    return client.post(
        "/api/v1/evaluation/invites",
        json=body,
        headers=auth_headers(admin_token),
    )


def _redeem(client, code, email, password=TRIAL_PASSWORD):
    return client.post(
        "/api/v1/evaluation/redeem",
        json={"code": code, "contact_name": "Trial User", "email": email, "password": password},
    )


def _trial_login(client, email, password=TRIAL_PASSWORD):
    rate_limiter._hits.clear()
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def super_conn():
    conn = psycopg.connect(TEST_DSN, autocommit=True)
    yield conn
    conn.close()


def test_retention_delete_leaves_sibling_trial_intact(client, tokens, super_conn):
    admin = tokens["admin@demo.test"]
    code_a = _issue(client, admin, "Sibling A Co", role="ap_clerk").json()["code"]
    tenant_a = UUID(_redeem(client, code_a, "t22-sib-a@trial.test").json()["tenant_id"])
    code_b = _issue(client, admin, "Sibling B Co", role="ap_clerk").json()["code"]
    tenant_b = UUID(_redeem(client, code_b, "t22-sib-b@trial.test").json()["tenant_id"])
    assert tenant_a != tenant_b

    token_b = _trial_login(client, "t22-sib-b@trial.test")
    fb = client.post(
        "/api/v1/evaluation/feedback",
        json={"usability_notes": "sibling B feedback must survive"},
        headers=auth_headers(token_b),
    )
    assert fb.status_code == 201, fb.text

    super_conn.execute(
        "UPDATE tenants SET trial_expires_at = now() - interval '31 days' WHERE id = %s",
        (tenant_a,),
    )
    resp = client.delete(f"/api/v1/evaluation/trials/{tenant_a}", headers=auth_headers(admin))
    assert resp.status_code == 200, resp.text
    assert (
        client.delete(
            f"/api/v1/evaluation/trials/{tenant_a}", headers=auth_headers(admin)
        ).status_code
        == 404
    )

    with super_conn.cursor() as cur:
        # A is gone.
        cur.execute("SELECT 1 FROM public.tenants WHERE id = %s", (tenant_a,))
        assert cur.fetchone() is None
        cur.execute("SELECT count(*) FROM public.invoices WHERE tenant_id = %s", (tenant_a,))
        assert cur.fetchone()[0] == 0
        # B survives whole: tenant, membership, five PDFs and one feedback row.
        cur.execute("SELECT 1 FROM public.tenants WHERE id = %s", (tenant_b,))
        assert cur.fetchone() is not None
        cur.execute("SELECT count(*) FROM public.memberships WHERE tenant_id = %s", (tenant_b,))
        assert cur.fetchone()[0] == 1
        cur.execute("SELECT count(*) FROM public.invoices WHERE tenant_id = %s", (tenant_b,))
        assert cur.fetchone()[0] == 5
        cur.execute(
            "SELECT count(*) FROM public.extraction_runs WHERE tenant_id=%s AND raw_output ? 'sample_pdf'",
            (tenant_b,),
        )
        assert cur.fetchone()[0] == 5
        cur.execute("SELECT count(*) FROM public.extraction_runs WHERE tenant_id=%s", (tenant_a,))
        assert cur.fetchone()[0] == 0
        cur.execute(
            "SELECT count(*) FROM public.evaluation_feedback WHERE tenant_id = %s", (tenant_b,)
        )
        assert cur.fetchone()[0] == 1
    # B's user can still sign in.
    assert _trial_login(client, "t22-sib-b@trial.test")
