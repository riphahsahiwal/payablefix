"""Gate 0 coverage additions (DRAFT — uncommitted, for coordinator review).

Targeted tests for fail-closed branches the 2026-11-25 API coverage
run (candidate b15e35e, 90% total) shows as uncovered. Every test
guards an authorization or financial-validation boundary that today
has NO test at all: a future refactor could silently open it and
nothing would catch it.

Groups (source line = the uncovered line each test hits):
- Auth/session: login with no membership (api/auth.py:148), bearer
  token with a non-UUID subject (api/deps.py:152-153), logout of a
  token without jti (api/auth.py:212), logout with an unparseable
  expiry (api/auth.py:220-221), pagination limit validation
  (api/deps.py:222), X-Tenant-ID validation (api/deps.py:190-191).
- Credit-note linking: terminal credit (services/invoices.py:1465),
  missing original (1478), original is itself a credit note (1482),
  currency mismatch (1515), missing credit note (1454).
- Credit-note approval re-validation (services/exceptions.py):
  non-negative total (159), foreign-currency credit (164), linked
  original deleted (176), original no longer approved (193),
  foreign-currency original (199).
- Service-level role check (services/exceptions.py:307) and the
  credit-note two-person rule (405).

Helpers are imported from the existing P4a/P5 modules, following the
repo precedent (test_p4a_session_auth imports from
test_auth_supabase / test_reliability). No new fixtures; incremental
runtime is ~40 s on top of the ~22 min full battery.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice.auth import hash_password
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services.exceptions import DecisionError, decide_exception

from .conftest import (
    ADMIN,
    APPROVER,
    CLERK,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
    make_master_data,
)
from .test_p4a_session_auth import _insert_open_exception, _login, _make_user
from .test_p5_financial_policy import (
    _decide,
    _insert_exception,
    _insert_invoice,
    _make_original_and_credit,
)


def _mint_stub_token(**claims):
    """HS256 stub token with explicit claims (mirrors create_token)."""
    payload = {
        "sub": str(CLERK),
        "email": "clerk@demo.test",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(hours=1),
    }
    payload.update(claims)
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


# ---------------------------------------------------------------------------
# Auth/session: fail-closed branches with no coverage
# ---------------------------------------------------------------------------


def test_login_user_without_membership_forbidden(client):
    """A user who authenticates but holds no membership gets 403, not
    a token (api/auth.py:148). Uses `client` only — no `tokens`
    fixture, so the login rate limit (5/60 s) is not touched."""
    user_id = uuid4()
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO auth.users (id, email, password_hash) VALUES (%s, %s, %s)",
            (user_id, "gate0-nomember@demo.test", hash_password("demo1234")),
        )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "gate0-nomember@demo.test", "password": "demo1234"},
    )
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "FORBIDDEN"


def test_bearer_token_with_non_uuid_subject_401(client):
    """A well-signed token whose `sub` is not a UUID 401s as
    UNAUTHENTICATED (api/deps.py:152-153) instead of 500ing on the
    UUID parse."""
    token = _mint_stub_token(sub="not-a-uuid")
    resp = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401, resp.text
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def test_logout_token_without_jti_is_noop(client):
    """Logging out a decodable token minted without `jti` is a noop
    200 with revoked=False (api/auth.py:212) — there is nothing to
    revoke, and the 1 h expiry still bounds the token."""
    token = _mint_stub_token()
    assert (
        jwt.decode(
            token, settings.jwt_secret, algorithms=["HS256"], options={"verify_exp": False}
        ).get("jti")
        is None
    )
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    assert resp.json()["revoked"] is False
    # The token itself still works: it was never revoked.
    me = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert me.status_code == 200, me.text


def test_logout_token_with_unparseable_expiry_still_revokes(client, tokens):
    """A token whose `exp` decodes but cannot become a timestamp
    (api/auth.py:220-221) still revokes, with the expiry falling back
    to now — logout must never 500 on a weird-but-valid token."""
    payload = {
        "sub": str(APPROVER),
        "email": "approver@demo.test",
        "jti": uuid4().hex,
        "iat": datetime.now(UTC),
        # Far-future int: PyJWT accepts it, datetime.fromtimestamp
        # raises OverflowError, and the fallback must catch it.
        "exp": 10**30,
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    resp = client.post("/api/v1/auth/logout", headers=auth_headers(token))
    assert resp.status_code == 200, resp.text
    assert resp.json()["revoked"] is True
    # NOTE: the revocation row itself does not stick — the fallback
    # expiry is now(), and logout's prune deletes expired rows in the
    # same transaction, so the row is inserted then immediately
    # pruned. Unreachable in practice (the server never mints such an
    # exp and nobody else can mint); follow-up hardening could fall
    # back to now() + jwt_expiry_hours instead.


def test_list_invoices_limit_out_of_range_400(client, tokens):
    """`limit` outside 1..100 is a 400 VALIDATION_ERROR
    (api/deps.py:222), on every paginated list."""
    for bad in (0, 101):
        resp = client.get(
            f"/api/v1/invoices?limit={bad}",
            headers=auth_headers(tokens["approver@demo.test"]),
        )
        assert resp.status_code == 400, resp.text
        assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_x_tenant_id_not_uuid_400(client, tokens):
    """A non-UUID X-Tenant-ID header is a 400 VALIDATION_ERROR
    (api/deps.py:190-191), not a 500 on the UUID parse."""
    resp = client.get(
        "/api/v1/invoices",
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "X-Tenant-ID": "not-a-uuid",
        },
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


# ---------------------------------------------------------------------------
# Credit-note linking: every fail-closed validation in link_credit_note
# ---------------------------------------------------------------------------


def _link(client, tokens, credit_id, original_id):
    return client.post(
        f"/api/v1/invoices/{credit_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )


def test_credit_note_link_terminal_credit_rejected(client, tokens):
    """An already-approved credit note cannot be (re-)linked
    (services/invoices.py:1465, INVOICE_TERMINAL 409)."""
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    _insert_invoice(
        vendor_id,
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="aa" * 32,
    )
    original_id = _insert_invoice(
        vendor_id,
        number="INV-ORIG2",
        total="118000",
        status="approved",
        file_sha="ab" * 32,
    )
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-TERM",
        total="-50000",
        status="approved",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    resp = _link(client, tokens, credit_id, original_id)
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TERMINAL"


def test_credit_note_link_original_not_found(client, tokens):
    """Linking to a nonexistent original is 404 ORIGINAL_NOT_FOUND
    (services/invoices.py:1478). The credit must be unlinked first:
    the already-linked check runs before the original lookup."""
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    _insert_invoice(
        vendor_id,
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="aa" * 32,
    )
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-NF",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    resp = _link(client, tokens, credit_id, uuid4())
    assert resp.status_code == 404, resp.text
    assert resp.json()["error"]["code"] == "ORIGINAL_NOT_FOUND"


def test_credit_note_link_original_is_credit_note(client, tokens):
    """A credit note cannot credit another credit note
    (services/invoices.py:1482, ORIGINAL_IS_CREDIT_NOTE 400)."""
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-A",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="aa" * 32,
    )
    other_credit_id = _insert_invoice(
        vendor_id,
        number="CN-B",
        total="-30000",
        status="approved",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    resp = _link(client, tokens, credit_id, other_credit_id)
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "ORIGINAL_IS_CREDIT_NOTE"


def test_credit_note_link_currency_mismatch(client, tokens):
    """Credit notes are PKR-only: a PKR credit against a USD original
    is 400 CURRENCY_NOT_SUPPORTED (services/invoices.py:1515)."""
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    original_id = _insert_invoice(
        vendor_id,
        number="INV-USD",
        total="118000",
        currency="USD",
        status="approved",
        file_sha="aa" * 32,
    )
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-USD",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    resp = _link(client, tokens, credit_id, original_id)
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"


def test_credit_note_link_missing_credit_404(client, tokens):
    """Linking a nonexistent credit note is 404 NOT_FOUND
    (services/invoices.py:1454 — the service returns None)."""
    resp = _link(client, tokens, uuid4(), uuid4())
    assert resp.status_code == 404, resp.text
    assert resp.json()["error"]["code"] == "NOT_FOUND"


# ---------------------------------------------------------------------------
# Credit-note approval: the re-validation guards in _validate_credit_note_approval
# ---------------------------------------------------------------------------


def _linked_credit_with_violation(
    client,
    tokens,
    *,
    credit_total,
    credit_currency="PKR",
    original_total="118000",
    original_currency="PKR",
    original_status="approved",
):
    """A linked credit note built by direct insert (bypassing the link
    service, as the existing over-amount test does), so the approve
    path re-validates a state the link endpoint would have refused."""
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    original_id = _insert_invoice(
        vendor_id,
        number="INV-ORIG",
        total=original_total,
        currency=original_currency,
        status=original_status,
        file_sha="aa" * 32,
    )
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-V",
        total=credit_total,
        currency=credit_currency,
        status="exception",
        document_type="credit_note",
        original_invoice_id=original_id,
        file_sha="bb" * 32,
    )
    exc_id = _insert_exception(credit_id)
    return credit_id, exc_id


def test_credit_note_approve_positive_total_rejected(client, tokens):
    """A linked credit note with a non-negative total cannot be
    approved (services/exceptions.py:159, INVOICE_TOTAL_INVALID)."""
    _, exc_id = _linked_credit_with_violation(client, tokens, credit_total="50000")
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "g0-pos-total")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "INVOICE_TOTAL_INVALID"


def test_credit_note_approve_foreign_currency_rejected(client, tokens):
    """A linked USD credit note cannot be approved
    (services/exceptions.py:164, CURRENCY_NOT_SUPPORTED)."""
    _, exc_id = _linked_credit_with_violation(
        client, tokens, credit_total="-50000", credit_currency="USD"
    )
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "g0-fx-credit")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"


def test_credit_note_approve_original_deleted_rejected(client, tokens):
    """If the linked original is deleted before approval, approval is
    refused (services/exceptions.py:176, CREDIT_NOTE_NOT_LINKED)."""
    _, original_id, _, exc_id = _make_original_and_credit(client, tokens)
    # The FK invoices_original_invoice_id_fkey forbids deleting a
    # linked original, so the guard is only reachable with the FK
    # disabled for this session (defense-in-depth: the state is
    # impossible today, but the guard must hold if the FK is ever
    # relaxed). session_replication_role applies to this connection
    # only; the decide call runs over HTTP on its own connection.
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("SET session_replication_role = replica")
        cur.execute("DELETE FROM public.invoices WHERE id = %s", (original_id,))
        cur.execute("SET session_replication_role = origin")
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "g0-orig-gone")
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_NOT_LINKED"


def test_credit_note_approve_original_unapproved_rejected(client, tokens):
    """If the linked original drops out of approved/posted before
    approval, approval is refused (services/exceptions.py:193)."""
    _, original_id, _, exc_id = _make_original_and_credit(client, tokens)
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.invoices SET status = 'exception' WHERE id = %s",
            (original_id,),
        )
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "g0-orig-unappr")
    assert resp.status_code == 409, resp.text
    assert resp.json()["error"]["code"] == "CREDIT_NOTE_ORIGINAL_NOT_APPROVED"


def test_credit_note_approve_foreign_original_currency_rejected(client, tokens):
    """A credit note linked to a USD original cannot be approved
    (services/exceptions.py:199, CURRENCY_NOT_SUPPORTED)."""
    _, exc_id = _linked_credit_with_violation(
        client, tokens, credit_total="-50000", original_currency="USD"
    )
    resp = _decide(client, tokens["approver@demo.test"], exc_id, "g0-fx-orig")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "CURRENCY_NOT_SUPPORTED"


# ---------------------------------------------------------------------------
# Service-level role check + the credit-note two-person rule
# ---------------------------------------------------------------------------


def test_decide_service_rejects_clerk_role(client):
    """decide_exception enforces the role itself
    (services/exceptions.py:307): a clerk calling the service
    directly gets FORBIDDEN. The HTTP layer also blocks clerks
    (APPROVER_ROLES), so this is the defense-in-depth proof."""
    master = make_master_data(price="1000")
    exc_id = _insert_open_exception(master["vendor_id"], uploaded_by=CLERK)
    with get_conn() as conn:
        set_rls_context(conn, ADMIN)
        with pytest.raises(DecisionError) as excinfo:
            decide_exception(
                conn,
                DEMO_TENANT,
                CLERK,
                "ap_clerk",
                None,
                exc_id,
                "approve",
                "Gate 0 test.",
            )
    assert excinfo.value.code == "FORBIDDEN"


def test_credit_note_admin_close_by_same_approver_blocked(client):
    """The admin closing a credit note cannot be the approver who
    approved it first (services/exceptions.py:405,
    SEGREGATION_OF_DUTIES). Same person, role changed between the
    two steps — the two-person rule is about people, not roles."""
    user_id, token = _make_user(client, "gate0-approver@demo.test", "approver", "500000.00")
    clerk_token = _login(client, "clerk@demo.test")
    master = make_master_data(price="1000")
    vendor_id = master["vendor_id"]
    original_id = _insert_invoice(
        vendor_id,
        number="INV-ORIG",
        total="118000",
        status="approved",
        file_sha="aa" * 32,
    )
    credit_id = _insert_invoice(
        vendor_id,
        number="CN-SOD",
        total="-50000",
        status="exception",
        document_type="credit_note",
        file_sha="bb" * 32,
    )
    exc_id = _insert_exception(credit_id)
    link = client.post(
        f"/api/v1/invoices/{credit_id}/link-original",
        json={"original_invoice_id": str(original_id)},
        headers=auth_headers(clerk_token),
    )
    assert link.status_code == 200, link.text
    first = _decide(client, token, exc_id, "g0-sod-1")
    assert first.status_code == 200, first.text
    assert first.json()["pending_admin"] is True
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.memberships SET role = 'admin' WHERE user_id = %s AND tenant_id = %s",
            (user_id, DEMO_TENANT),
        )
    second = _decide(client, token, exc_id, "g0-sod-2")
    assert second.status_code == 403, second.text
    assert second.json()["error"]["code"] == "SEGREGATION_OF_DUTIES"
    with (
        psycopg.connect(TEST_DSN, autocommit=True, row_factory=dict_row) as conn,
        conn.cursor() as cur,
    ):
        cur.execute(
            "SELECT count(*) AS n FROM public.approvals"
            " WHERE exception_id = %s AND decided_by = %s",
            (exc_id, user_id),
        )
        assert int((cur.fetchone() or {"n": 0})["n"]) == 1
