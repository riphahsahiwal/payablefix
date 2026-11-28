"""Master mission, stream A — PUT /memberships/{user_id} edge values.

The happy path and the policy rules (admin-only, never-self,
never-above-setter, null removes, audit) are covered by
test_p4a_session_auth.py. This file pins the value edge cases the
brief requires: missing / malformed / non-finite / negative / zero /
oversized limits must all fail safe — the target member's limit is
unchanged and no ``approval_limit_changed`` audit event is written —
and the ceiling check must run before the value can reach the
``numeric(18,4)`` column (so an oversized value 403s instead of
500ing on overflow).

It also pins, as a documentation test, the one deliberate hole in
the design: ``public.set_approval_limit`` itself validates nothing —
all policy lives in the API layer. A caller holding app-role
credentials can call the RPC directly with any limit and it
succeeds, writing no audit event. That is by design (the app role
is the trusted server identity; the RPC is never exposed to
browsers), and the grant revokes (migration 20261125120002 +
20261125120003) are what keep it out of unauthenticated reach.
"""

from uuid import uuid4

import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice.auth import hash_password

from .conftest import (
    APP_TEST_DSN,
    APPROVER,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
)


def _approver_limit(client, token):
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    (m,) = [m for m in resp.json()["memberships"] if m["role"] == "approver"]
    return m["approval_limit"]


def _audit_count(user_id):
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE event_type = 'approval_limit_changed' AND entity_id = %s",
            (user_id,),
        )
        return int((cur.fetchone() or {"n": 0})["n"])


@pytest.mark.parametrize(
    "body",
    [
        {"approval_limit": "-1"},
        {"approval_limit": "0"},
        {"approval_limit": "-0.0001"},
    ],
)
def test_rejected_limit_values_fail_safe(client, tokens, body):
    """Negative and zero limits are refused by the API's explicit
    finiteness/positivity check (400 VALIDATION_ERROR) and the
    member's limit is unchanged, with no audit event."""
    before = _approver_limit(client, tokens["approver@demo.test"])
    assert before == "500000.0000"
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json=body,
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _approver_limit(client, tokens["approver@demo.test"]) == "500000.0000"
    assert _audit_count(APPROVER) == 0


@pytest.mark.parametrize(
    "body",
    [
        {"approval_limit": "NaN"},
        {"approval_limit": "Infinity"},
        {"approval_limit": "-Infinity"},
    ],
)
def test_non_finite_limit_strings_are_422(client, tokens, body):
    """Non-finite limits never reach the API's explicit check:
    Pydantic's Decimal validation rejects them first (422). The
    ``is_finite()`` check in the endpoint is defense-in-depth for
    non-HTTP callers. Either way the member's limit is unchanged
    and no audit event is written."""
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json=body,
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 422, resp.text
    assert _approver_limit(client, tokens["approver@demo.test"]) == "500000.0000"
    assert _audit_count(APPROVER) == 0


def test_json_nan_literal_fails_safe(client, tokens):
    """A bare JSON NaN literal (not the string) is refused by
    Pydantic's Decimal validation (422). Sent as raw content because
    httpx's ``json=`` refuses non-compliant floats client-side
    (``allow_nan=False``) — a real non-compliant client sending NaN
    gets the same 422 from the server, which parses it via
    ``json.loads``."""
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        content=b'{"approval_limit": NaN}',
        headers={
            **auth_headers(tokens["admin@demo.test"]),
            "Content-Type": "application/json",
        },
    )
    assert resp.status_code == 422, resp.text
    assert _approver_limit(client, tokens["approver@demo.test"]) == "500000.0000"
    assert _audit_count(APPROVER) == 0


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"approval_limit": "abc"},
        {"approval_limit": True},
        {"approval_limit": []},
    ],
)
def test_malformed_limit_bodies_are_422(client, tokens, body):
    """Missing / non-numeric / boolean / array limits are schema
    errors (422); the member's limit is unchanged."""
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json=body,
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 422, resp.text
    assert _approver_limit(client, tokens["approver@demo.test"]) == "500000.0000"
    assert _audit_count(APPROVER) == 0


def test_oversized_limit_403s_before_the_db(client, tokens):
    """A value above the setter's own limit 403s on the ceiling
    check — it never reaches the numeric(18,4) column, so it cannot
    500 on overflow either."""
    resp = client.put(
        f"/api/v1/memberships/{APPROVER}",
        json={"approval_limit": "99999999999999999999"},
        headers=auth_headers(tokens["admin@demo.test"]),
    )
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "FORBIDDEN"
    assert _approver_limit(client, tokens["approver@demo.test"]) == "500000.0000"
    assert _audit_count(APPROVER) == 0


def test_direct_rpc_as_app_role_bypasses_api_policy(client, tokens):
    """DOCUMENTATION: the SECURITY DEFINER function validates
    nothing — called directly with app-role credentials it sets any
    limit, with no audit event. The policy lives in the API layer
    and the grant revokes are the only thing keeping the RPC out of
    unauthenticated reach. This test uses a scratch user so no demo
    member's limit is touched."""
    user_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
            (user_id, "scratch-limit@demo.test", hash_password("demo1234")),
        )
        cur.execute(
            "INSERT INTO public.memberships (user_id, tenant_id, role, approval_limit)"
            " VALUES (%s, %s, 'approver', '1000.00')",
            (user_id, DEMO_TENANT),
        )
    try:
        with psycopg.connect(APP_TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT approval_limit FROM public.set_approval_limit(%s, %s, %s)",
                (user_id, DEMO_TENANT, "999999999.00"),
            )
            row = cur.fetchone()
        assert row is not None
        assert str(row[0]) == "999999999.0000"
        # No audit event: only the API layer writes one.
        assert _audit_count(user_id) == 0
    finally:
        with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM public.memberships WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM auth.users WHERE id = %s", (user_id,))
