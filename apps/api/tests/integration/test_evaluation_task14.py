"""Integration tests: Task 14 evaluation completion.

Covers what Task 7 left open: two seats per company (AP Clerk +
Approver, with SoD holding across the seats), the 14-day trial
length, the retention date (expiry + 30 days) and retention-driven
deletion, the program-admin feedback dashboard, and — the single
most important fix — redemption in Supabase mode through the GoTrue
Auth Admin API.

The Supabase-mode tests run against an in-test fake GoTrue server
(stdlib http.server): it implements the two Admin API calls the API
uses (POST /auth/v1/admin/users, DELETE /auth/v1/admin/users/{id})
and, like the real GoTrue, writes the auth.users row in the same
Postgres database. The API's HTTP client, token verification
(HS256, real verify_supabase_token path), and DB provisioning are
all real code; only the server behind the HTTP call is a double.
What is NOT tested here: a live Supabase project (no network, no
hosted account) — the hosted redemption path still needs its founder
decision (D-3) and a hosted check.
"""

import json
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import UUID, uuid4

import jwt
import psycopg
import pytest
from psycopg.rows import dict_row

from ap_invoice import supabase_auth
from ap_invoice.api.deps import rate_limiter
from ap_invoice.api.evaluation import _hash_code
from ap_invoice.config import settings

from .conftest import (
    ADMIN,
    APP_TEST_DSN,
    DEMO_TENANT,
    TEST_DSN,
    auth_headers,
)

TRIAL_PASSWORD = "TrialPass123!x"
HS_SECRET = "test-supabase-jwt-secret-for-evaluation-fixtures"
SERVICE_KEY = "test-service-role-key"


# ------------------------------------------------------------------ helpers
def _issue(client, admin_token, email_company, *, role="ap_clerk", limit=None, tenant_id=None):
    body = {"company_name": email_company, "role": role, "expires_in_days": 14}
    if limit is not None:
        body["approval_limit"] = limit
    if tenant_id is not None:
        body["tenant_id"] = str(tenant_id)
    return client.post(
        "/api/v1/evaluation/invites",
        json=body,
        headers=auth_headers(admin_token),
    )


def _redeem(client, code, email, password=TRIAL_PASSWORD, contact="Trial User"):
    return client.post(
        "/api/v1/evaluation/redeem",
        json={
            "code": code,
            "contact_name": contact,
            "email": email,
            "password": password,
        },
    )


def _trial_login(client, email, password=TRIAL_PASSWORD):
    """Log a trial user in (clears the login limiter first: the tokens
    fixture already spent the 5/60s per-IP budget — same helper as
    Task 7's test_evaluation.py)."""
    rate_limiter._hits.clear()
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def _sb_token(base_url, user_id, email, *, aal=None):
    """Mint a Supabase-mode HS256 token the real verifier accepts."""
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "email": email,
        "aud": "authenticated",
        "role": "authenticated",
        "iss": f"{base_url}/auth/v1",
        "iat": now,
        "exp": now + timedelta(hours=1),
    }
    if aal is not None:
        payload["aal"] = aal
    return jwt.encode(payload, HS_SECRET, algorithm="HS256", headers={"kid": "hs-key"})


@pytest.fixture()
def super_conn():
    conn = psycopg.connect(TEST_DSN, autocommit=True)
    yield conn
    conn.close()


def _user_id(super_conn, email):
    with super_conn.cursor() as cur:
        cur.execute("SELECT id FROM auth.users WHERE email = %s", (email,))
        row = cur.fetchone()
        return row[0] if row else None


def _trial_expires(super_conn, tenant_id):
    with super_conn.cursor() as cur:
        cur.execute(
            "SELECT trial_expires_at, trial_retention_until FROM public.tenants WHERE id = %s",
            (tenant_id,),
        )
        return cur.fetchone()


# ------------------------------------------------------------ fake GoTrue
class _FakeGoTrueHandler(BaseHTTPRequestHandler):
    """Minimal GoTrue Admin API double.

    POST /auth/v1/admin/users — checks the service-role key, 422s on
    a duplicate email, and (like the real GoTrue) writes the
    auth.users row in the same Postgres. password_hash is a
    placeholder: GoTrue owns the credential, and the stub table's
    NOT NULL column needs a value; Supabase-mode auth never reads
    it (login goes through GoTrue, not the stub credential check).
    ``fail_db_write`` fault-injects a GoTrue that returns a user id
    without writing the row (Task 14 cleanup-path test).
    DELETE /auth/v1/admin/users/{id} — deletes the row; 404 when
    already gone.
    """

    protocol_version = "HTTP/1.1"
    store = None  # set per server instance (dict with conn + counters)

    def log_message(self, *args):  # keep test output quiet
        pass

    def _auth_ok(self):
        return (
            self.headers.get("apikey") == SERVICE_KEY
            and self.headers.get("Authorization") == f"Bearer {SERVICE_KEY}"
        )

    def _send(self, status, payload):
        raw = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        if self.path != "/auth/v1/admin/users" or not self._auth_ok():
            return self._send(401, {"msg": "unauthorized"})
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        email = (body.get("email") or "").strip().lower()
        if not email or not body.get("password"):
            return self._send(422, {"msg": "email and password are required"})
        store = self.store
        store["created"] += 1
        with store["conn"].cursor() as cur:
            cur.execute("SELECT 1 FROM auth.users WHERE email = %s", (email,))
            if cur.fetchone() is not None:
                return self._send(422, {"msg": "User already registered"})
            user_id = uuid4()
            if not store.get("fail_db_write"):
                cur.execute(
                    "INSERT INTO auth.users (id, email, password_hash)"
                    " VALUES (%s, %s, 'gotrue-managed')",
                    (user_id, email),
                )
            store["users"][str(user_id)] = email
        return self._send(
            201,
            {"id": str(user_id), "email": email, "email_confirmed_at": "2026-11-29T00:00:00Z"},
        )

    def do_DELETE(self):
        # Path: /auth/v1/admin/users/{id}
        parts = self.path.strip("/").split("/")
        if len(parts) != 5 or parts[:4] != ["auth", "v1", "admin", "users"]:
            return self._send(404, {"msg": "not found"})
        if not self._auth_ok():
            return self._send(401, {"msg": "unauthorized"})
        user_id = parts[4]
        store = self.store
        store["deleted"].append(user_id)
        with store["conn"].cursor() as cur:
            cur.execute("DELETE FROM auth.users WHERE id = %s", (user_id,))
            gone = cur.rowcount == 0
        store["users"].pop(user_id, None)
        if gone:
            return self._send(404, {"msg": "User not found"})
        return self._send(200, {})


@pytest.fixture()
def fake_gotrue(super_conn):
    """A fake GoTrue Admin API server on a loopback port."""
    store = {"conn": super_conn, "created": 0, "deleted": [], "users": {}}
    handler = type("Handler", (_FakeGoTrueHandler,), {"store": store})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    yield {"base_url": base_url, "store": store}
    server.shutdown()
    server.server_close()


@pytest.fixture()
def supabase_mode(monkeypatch, fake_gotrue):
    """Switch the app under test to Supabase auth against the fake
    GoTrue (HS256 token verification, real code path)."""
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    monkeypatch.setattr(settings, "supabase_url", fake_gotrue["base_url"])
    monkeypatch.setattr(settings, "supabase_jwt_secret", HS_SECRET)
    monkeypatch.setattr(settings, "supabase_service_role_key", SERVICE_KEY)
    supabase_auth.clear_jwks_cache()
    yield fake_gotrue
    supabase_auth.clear_jwks_cache()


# --------------------------------------------------------------- two seats
def test_two_seats_clerk_first_approver_can_decide(client, tokens, super_conn):
    """Clerk redeems first (uploads the seeded invoices); the
    approver's second seat joins the SAME trial, shares its expiry,
    does not re-seed, and CAN decide — SoD binds per user, not per
    tenant. The audit chain carries trial_created + trial_seat_added."""
    admin = tokens["admin@demo.test"]
    code1 = _issue(client, admin, "Two Seat Co", role="ap_clerk").json()["code"]
    r1 = _redeem(client, code1, "t14-clerk@trial.test")
    assert r1.status_code == 200, r1.text
    tenant_id = UUID(r1.json()["tenant_id"])
    expires1 = r1.json()["trial_expires_at"]

    code2 = _issue(
        client, admin, "Two Seat Co", role="approver", limit="500000", tenant_id=tenant_id
    ).json()["code"]
    r2 = _redeem(client, code2, "t14-approver@trial.test")
    assert r2.status_code == 200, r2.text
    assert UUID(r2.json()["tenant_id"]) == tenant_id
    assert r2.json()["trial_expires_at"] == expires1
    assert r2.json()["role"] == "approver"

    approver_token = _redeem(client, code2, "t14-approver@trial.test")  # already used
    assert approver_token.status_code == 400  # single-use still holds

    # No re-seed: still 5 invoices, 6 exception rows.
    clerk_token = _trial_login(client, "t14-clerk@trial.test")
    invoices = client.get("/api/v1/invoices", headers=auth_headers(clerk_token)).json()
    assert len(invoices["items"]) == 5
    exceptions = client.get("/api/v1/exceptions", headers=auth_headers(clerk_token)).json()
    assert len(exceptions["items"]) == 6

    approver_token = _trial_login(client, "t14-approver@trial.test")
    exc_id = exceptions["items"][0]["id"]
    resp = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "verified against PO"},
        headers={**auth_headers(approver_token), "Idempotency-Key": "t14-approve-1"},
    )
    assert resp.status_code == 200, resp.text

    with super_conn.cursor() as cur:
        cur.execute(
            "SELECT event_type FROM public.audit_events WHERE tenant_id = %s ORDER BY occurred_at",
            (tenant_id,),
        )
        events = [r[0] for r in cur.fetchall()]
    assert "trial_created" in events
    assert "trial_seat_added" in events


def test_two_seats_approver_first_sod_still_binds(client, tokens, super_conn):
    """Approver redeems first, so THEY uploaded the seeded invoices:
    SoD still bars them from deciding those — but the clerk's second
    seat can upload new work, which the approver CAN decide. SoD is
    per user across seats, not bypassed by the second seat."""
    admin = tokens["admin@demo.test"]
    code1 = _issue(client, admin, "Sod Co", role="approver", limit="500000").json()["code"]
    r1 = _redeem(client, code1, "t14-sod-appr@trial.test")
    assert r1.status_code == 200, r1.text
    tenant_id = UUID(r1.json()["tenant_id"])

    code2 = _issue(client, admin, "Sod Co", role="ap_clerk", tenant_id=tenant_id).json()["code"]
    r2 = _redeem(client, code2, "t14-sod-clerk@trial.test")
    assert r2.status_code == 200, r2.text

    approver_token = _trial_login(client, "t14-sod-appr@trial.test")
    exc_id = client.get("/api/v1/exceptions", headers=auth_headers(approver_token)).json()["items"][
        0
    ]["id"]
    resp = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "looks fine"},
        headers={**auth_headers(approver_token), "Idempotency-Key": "t14-sod-1"},
    )
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] in ("FORBIDDEN", "SOD_VIOLATION", "SEGREGATION_OF_DUTIES")

    # Clerk uploads new work (via the real seed path, uploaded_by =
    # the clerk); the approver CAN decide that.
    from ap_invoice.services.trial_seed import _insert_trial_invoice, _line

    clerk_id = _user_id(super_conn, "t14-sod-clerk@trial.test")
    # _insert_trial_invoice -> write_audit reads row["hash"], so the
    # connection must use dict_row — exactly what the production seed
    # path gets from get_conn() (db.py). A plain tuple cursor 500s
    # here with TypeError, not a product bug.
    conn = psycopg.connect(TEST_DSN, autocommit=False, row_factory=dict_row)
    try:
        _insert_trial_invoice(
            conn,
            tenant_id,
            clerk_id,
            number="TRIAL-INV-004",
            vendor_id=None,
            po_number=None,
            lines=[_line("2", "1000", "SKU-TRIAL-1", 1)],
        )
        conn.commit()
    finally:
        conn.close()
    new_exc = client.get("/api/v1/exceptions", headers=auth_headers(approver_token)).json()["items"]
    target = [e for e in new_exc if e.get("invoice_number") == "TRIAL-INV-004"]
    assert len(target) >= 1
    resp = client.post(
        f"/api/v1/exceptions/{target[0]['id']}/decision",
        json={"decision": "approve", "reason": "clerk upload, verified"},
        headers={**auth_headers(approver_token), "Idempotency-Key": "t14-sod-2"},
    )
    assert resp.status_code == 200, resp.text


def test_issue_second_seat_validations(client, tokens):
    """Second-seat issue is validated: unknown tenant 404,
    non-trial tenant 400, role already seated 400; redeeming a
    second invite for the same role 400s too (function P0007)."""
    admin = tokens["admin@demo.test"]
    assert _issue(client, admin, "Nope Co", role="ap_clerk", tenant_id=uuid4()).status_code == 404
    assert (
        _issue(client, admin, "Nope Co", role="ap_clerk", tenant_id=DEMO_TENANT).status_code == 400
    )
    code1 = _issue(client, admin, "Seat Co", role="ap_clerk").json()["code"]
    tenant_id = UUID(_redeem(client, code1, "t14-seat@trial.test").json()["tenant_id"])
    assert _issue(client, admin, "Seat Co", role="ap_clerk", tenant_id=tenant_id).status_code == 400
    # Redeem-time P0007: two approver invites issued while the seat
    # is empty both pass issue; the second redemption 400s.
    code_a = _issue(client, admin, "Race Co", role="ap_clerk").json()["code"]
    tenant_b = UUID(_redeem(client, code_a, "t14-race-a@trial.test").json()["tenant_id"])
    code_b1 = _issue(
        client, admin, "Race Co", role="approver", limit="100000", tenant_id=tenant_b
    ).json()["code"]
    code_b2 = _issue(
        client, admin, "Race Co", role="approver", limit="100000", tenant_id=tenant_b
    ).json()["code"]
    assert _redeem(client, code_b1, "t14-race-b1@trial.test").status_code == 200
    resp = _redeem(client, code_b2, "t14-race-b2@trial.test")
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize("same_code", [True, False])
def test_simultaneous_seat_redemption(client, tokens, super_conn, same_code):
    """Two outstanding codes for one role must serialize just like two uses of one code."""
    admin = tokens["admin@demo.test"]
    first = _issue(client, admin, "Overlap").json()["code"]
    trial = UUID(_redeem(client, first, "owner@trial.test").json()["tenant_id"])

    def issue():
        return _issue(
            client, admin, "Overlap", role="approver", limit="10000", tenant_id=trial
        ).json()["code"]

    left = issue()
    right = left if same_code else issue()
    sql = "SELECT * FROM public.redeem_evaluation_invite(%s,%s,%s,%s)"
    # Force overlap. The second transaction must wait until the first ends.
    # Roll both back before exercising the public route with the same codes.
    with psycopg.connect(APP_TEST_DSN) as a, psycopg.connect(APP_TEST_DSN) as b:
        a.execute(sql, (_hash_code(left), "left@trial.test", "fixture", "Left"))
        b.execute("SET LOCAL lock_timeout = '250ms'")
        with pytest.raises(psycopg.errors.LockNotAvailable):
            b.execute(sql, (_hash_code(right), "right@trial.test", "fixture", "Right"))
        b.rollback()
        a.rollback()

    barrier = threading.Barrier(2)

    def join(code, email):
        barrier.wait(timeout=10)
        return _redeem(client, code, email)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(join, left, "left@trial.test"),
            pool.submit(join, right, "right@trial.test"),
        ]
        responses = [f.result(timeout=20) for f in futures]
    assert sorted(r.status_code for r in responses) == [200, 400]
    assert (
        sum(
            _user_id(super_conn, email) is not None
            for email in ("left@trial.test", "right@trial.test")
        )
        == 1
    )
    assert super_conn.execute(
        "SELECT count(*) FROM public.memberships WHERE tenant_id=%s AND role='approver'", (trial,)
    ).fetchone() == (1,)


def test_trial_length_is_fourteen_days(client, tokens):
    """The proposed 14-day period, measured from redemption (R-2):
    a default invite buys ~14 days, not 14 days from issuance."""
    admin = tokens["admin@demo.test"]
    code = _issue(client, admin, "Fourteen Co", role="ap_clerk").json()["code"]
    resp = _redeem(client, code, "t14-14d@trial.test")
    assert resp.status_code == 200, resp.text
    expires = datetime.fromisoformat(resp.json()["trial_expires_at"])
    delta = expires - datetime.now(UTC)
    assert timedelta(days=13, hours=23) < delta < timedelta(days=14, hours=1)


# --------------------------------------------------------------- retention
def test_retention_date_computed_and_surfaced(client, tokens, super_conn):
    """list_trials surfaces trial_retention_until = expiry + 30d
    and retention_due; backdating the expiry past retention flips
    the marker."""
    admin = tokens["admin@demo.test"]
    code = _issue(client, admin, "Retain Co", role="ap_clerk").json()["code"]
    tenant_id = UUID(_redeem(client, code, "t14-ret@trial.test").json()["tenant_id"])
    trials = client.get("/api/v1/evaluation/trials", headers=auth_headers(admin)).json()["items"]
    trial = next(t for t in trials if t["id"] == str(tenant_id))
    expires = datetime.fromisoformat(trial["trial_expires_at"])
    retention = datetime.fromisoformat(trial["trial_retention_until"])
    assert retention - expires == timedelta(days=30)
    assert trial["retention_due"] is False

    with super_conn.cursor() as cur:
        cur.execute(
            "UPDATE public.tenants SET trial_expires_at = now() - interval '31 days' WHERE id = %s",
            (tenant_id,),
        )
    trials = client.get("/api/v1/evaluation/trials", headers=auth_headers(admin)).json()["items"]
    trial = next(t for t in trials if t["id"] == str(tenant_id))
    assert trial["retention_due"] is True
    retention = datetime.fromisoformat(trial["trial_retention_until"])
    expires = datetime.fromisoformat(trial["trial_expires_at"])
    assert retention - expires == timedelta(days=30)


def test_retention_delete_removes_trial_completely(client, tokens, super_conn):
    """Retention-driven deletion purges the trial: tenant,
    memberships, feedback, second-seat invite rows. First-seat
    invite rows survive (tenant_id NULL — the §3.6 lesson); the
    trial users' auth rows survive too (documented post-delete
    cleanup step, not the API's job)."""
    admin = tokens["admin@demo.test"]
    code1 = _issue(client, admin, "Delete Co", role="ap_clerk").json()["code"]
    tenant_id = UUID(_redeem(client, code1, "t14-del-clerk@trial.test").json()["tenant_id"])
    code2 = _issue(
        client, admin, "Delete Co", role="approver", limit="100000", tenant_id=tenant_id
    ).json()["code"]
    assert _redeem(client, code2, "t14-del-appr@trial.test").status_code == 200

    clerk_token = _trial_login(client, "t14-del-clerk@trial.test")
    fb = client.post(
        "/api/v1/evaluation/feedback",
        json={"usability_notes": "delete me with the trial"},
        headers=auth_headers(clerk_token),
    )
    assert fb.status_code == 201, fb.text

    super_conn.execute(
        "UPDATE tenants SET trial_expires_at = now() - interval '31 days' WHERE id = %s",
        (tenant_id,),
    )
    resp = client.delete(f"/api/v1/evaluation/trials/{tenant_id}", headers=auth_headers(admin))
    assert resp.status_code == 200, resp.text
    counts = resp.json()["deleted_counts"]
    assert counts["evaluation_feedback"] == 1
    assert counts["evaluation_invites"] == 1  # the second-seat invite
    assert counts["memberships"] == 2

    with super_conn.cursor() as cur:
        cur.execute("SELECT 1 FROM public.tenants WHERE id = %s", (tenant_id,))
        assert cur.fetchone() is None
        cur.execute("SELECT 1 FROM public.evaluation_feedback WHERE tenant_id = %s", (tenant_id,))
        assert cur.fetchone() is None
        cur.execute("SELECT 1 FROM public.memberships WHERE tenant_id = %s", (tenant_id,))
        assert cur.fetchone() is None
        # First-seat invite row survives (tenant_id NULL). code_prefix
        # is code[:8] ("eval-" + 3 hex chars), never the bare "eval-".
        cur.execute(
            "SELECT tenant_id FROM public.evaluation_invites WHERE code_prefix LIKE 'eval-%%'"
            " AND used_by_user_id = %s",
            (_user_id(super_conn, "t14-del-clerk@trial.test"),),
        )
        row = cur.fetchone()
        assert row is not None and row[0] is None
        # Trial users' auth rows survive (post-delete cleanup step).
        assert _user_id(super_conn, "t14-del-clerk@trial.test") is not None
        assert _user_id(super_conn, "t14-del-appr@trial.test") is not None


# -------------------------------------------------------- feedback dashboard
def test_feedback_dashboard_admin_only(client, tokens, super_conn):
    """GET /evaluation/feedback/all lists feedback across trials
    with tenant + expiry + retention — admin of a non-trial tenant
    only. Trial users and non-admin pilot users are refused."""
    admin = tokens["admin@demo.test"]
    for company, email in (
        ("Dash A", "t14-dash-a@trial.test"),
        ("Dash B", "t14-dash-b@trial.test"),
    ):
        code = _issue(client, admin, company, role="ap_clerk").json()["code"]
        assert _redeem(client, code, email).status_code == 200
        token = _trial_login(client, email)
        fb = client.post(
            "/api/v1/evaluation/feedback",
            json={"usability_notes": f"notes from {company}", "current_erp": "Tally"},
            headers=auth_headers(token),
        )
        assert fb.status_code == 201, fb.text

    resp = client.get("/api/v1/evaluation/feedback/all", headers=auth_headers(admin))
    assert resp.status_code == 200, resp.text
    items = resp.json()["items"]
    assert len(items) == 2
    names = {i["tenant_name"] for i in items}
    assert names == {"Dash A", "Dash B"}
    for item in items:
        assert item["trial_expires_at"] is not None
        assert item["trial_retention_until"] is not None
        assert item["current_erp"] == "Tally"

    clerk_token = _trial_login(client, "t14-dash-a@trial.test")
    assert (
        client.get("/api/v1/evaluation/feedback/all", headers=auth_headers(clerk_token)).status_code
        == 403
    )
    assert (
        client.get(
            "/api/v1/evaluation/feedback/all",
            headers=auth_headers(tokens["clerk@demo.test"]),
        ).status_code
        == 403
    )


# --------------------------------------------------- Supabase-mode redemption
def test_supabase_redeem_end_to_end(client, supabase_mode, fake_gotrue, super_conn):
    """Redemption in Supabase mode, end to end: the API creates the
    GoTrue user (fake server), provisions the seat for that GoTrue
    id, seeds the trial, and the user signs in with a real
    Supabase-verified token (HS256 through verify_supabase_token)."""
    base_url = fake_gotrue["base_url"]
    admin_token = _sb_token(base_url, ADMIN, "admin@demo.test", aal="aal2")
    code = _issue(client, admin_token, "SB Co", role="ap_clerk").json()["code"]
    resp = _redeem(client, code, "t14-sb@trial.test")
    assert resp.status_code == 200, resp.text
    assert fake_gotrue["store"]["created"] == 1
    assert _user_id(super_conn, "t14-sb@trial.test") is not None

    user_id = _user_id(super_conn, "t14-sb@trial.test")
    token = _sb_token(base_url, user_id, "t14-sb@trial.test")
    me = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert me.status_code == 200, me.text
    assert me.json()["memberships"][0]["role"] == "ap_clerk"
    invoices = client.get("/api/v1/invoices", headers=auth_headers(token)).json()
    assert len(invoices["items"]) == 5


def test_supabase_redeem_second_seat_joins(client, supabase_mode, fake_gotrue, super_conn):
    """Both seats share one trial. FR-05 permits review and feedback
    while holding decisions even for a verified AAL2 approver."""
    base_url = fake_gotrue["base_url"]
    admin_token = _sb_token(base_url, ADMIN, "admin@demo.test", aal="aal2")
    code1 = _issue(client, admin_token, "SB Two Co", role="ap_clerk").json()["code"]
    r1 = _redeem(client, code1, "t14-sb2-clerk@trial.test")
    assert r1.status_code == 200, r1.text
    tenant_id = UUID(r1.json()["tenant_id"])
    code2 = _issue(
        client,
        admin_token,
        "SB Two Co",
        role="approver",
        limit="500000",
        tenant_id=tenant_id,
    ).json()["code"]
    r2 = _redeem(client, code2, "t14-sb2-appr@trial.test")
    assert r2.status_code == 200, r2.text
    assert UUID(r2.json()["tenant_id"]) == tenant_id
    assert r2.json()["trial_expires_at"] == r1.json()["trial_expires_at"]
    assert fake_gotrue["store"]["created"] == 2

    approver_id = _user_id(super_conn, "t14-sb2-appr@trial.test")
    token = _sb_token(base_url, approver_id, "t14-sb2-appr@trial.test", aal="aal2")
    headers = auth_headers(token)
    me = client.get("/api/v1/auth/me", headers=headers).json()
    assert me["memberships"][0]["role"] == "approver"
    assert me["financial_action_hold"] is True
    assert len(client.get("/api/v1/invoices", headers=headers).json()["items"]) == 5
    exceptions = client.get("/api/v1/exceptions", headers=headers).json()["items"]
    assert len(exceptions) == 6
    detail = f"/api/v1/exceptions/{exceptions[0]['id']}"
    for decision in ("approve", "reject"):
        resp = client.post(
            f"{detail}/decision",
            json={"decision": decision, "reason": "verified"},
            headers={**headers, "Idempotency-Key": f"t14-sb2-{decision}"},
        )
        assert resp.status_code == 403, resp.text
        assert resp.json()["error"]["code"] == "FINANCIAL_ACTION_HOLD"
    assert client.get(detail, headers=headers).json()["status"] == "open"
    feedback = client.post(
        "/api/v1/evaluation/feedback",
        json={"usability_notes": "Reviewed the synthetic invoice evidence."},
        headers=headers,
    )
    assert feedback.status_code == 201, feedback.text


def test_supabase_redeem_invalid_code_creates_no_gotrue_user(client, supabase_mode, fake_gotrue):
    """The pre-check runs before any GoTrue call: an invalid code
    400s and no auth user is created."""
    resp = _redeem(client, "eval-" + "0" * 32, "t14-sb-bad@trial.test")
    assert resp.status_code == 400
    assert fake_gotrue["store"]["created"] == 0


def test_supabase_redeem_unconfigured_service_key_503(
    client, supabase_mode, fake_gotrue, monkeypatch
):
    """Supabase mode without a service-role key fails closed with
    503 — never silently stubbed, never a 501 anymore."""
    monkeypatch.setattr(settings, "supabase_service_role_key", "")
    base_url = fake_gotrue["base_url"]
    admin_token = _sb_token(base_url, ADMIN, "admin@demo.test", aal="aal2")
    code = _issue(client, admin_token, "SB NoKey Co", role="ap_clerk").json()["code"]
    resp = _redeem(client, code, "t14-sb-nokey@trial.test")
    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "AUTH_ADMIN_UNAVAILABLE"
    assert fake_gotrue["store"]["created"] == 0


def test_supabase_redeem_duplicate_email_409(client, supabase_mode, fake_gotrue, super_conn):
    """A taken email is a 409 from GoTrue's 422, and no second auth
    user (or second trial) is created for it."""
    base_url = fake_gotrue["base_url"]
    admin_token = _sb_token(base_url, ADMIN, "admin@demo.test", aal="aal2")
    code1 = _issue(client, admin_token, "SB Dup Co", role="ap_clerk").json()["code"]
    assert _redeem(client, code1, "t14-sb-dup@trial.test").status_code == 200
    code2 = _issue(client, admin_token, "SB Dup Co", role="ap_clerk").json()["code"]
    resp = _redeem(client, code2, "t14-sb-dup@trial.test")
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "EMAIL_TAKEN"
    assert fake_gotrue["store"]["created"] == 2  # second create attempted, 422'd
    with super_conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM auth.users WHERE email = 't14-sb-dup@trial.test'")
        assert cur.fetchone()[0] == 1


def test_supabase_redeem_provision_failure_cleans_up_gotrue_user(
    client, supabase_mode, fake_gotrue, super_conn
):
    """Fault injection: the fake GoTrue returns a user id WITHOUT
    writing the auth.users row (a GoTrue/DB disagreement). The
    provision fails (P0003 → 502), the API deletes the just-created
    GoTrue user best-effort, and the invite stays unused so the
    prospect can retry."""
    base_url = fake_gotrue["base_url"]
    admin_token = _sb_token(base_url, ADMIN, "admin@demo.test", aal="aal2")
    code = _issue(client, admin_token, "SB Fail Co", role="ap_clerk").json()["code"]
    fake_gotrue["store"]["fail_db_write"] = True
    resp = _redeem(client, code, "t14-sb-fail@trial.test")
    assert resp.status_code == 502, resp.text
    assert resp.json()["error"]["code"] == "AUTH_ADMIN_ERROR"
    assert len(fake_gotrue["store"]["deleted"]) == 1
    assert _user_id(super_conn, "t14-sb-fail@trial.test") is None
    # The invite was never marked used: a retry is possible.
    fake_gotrue["store"]["fail_db_write"] = False
    resp = _redeem(client, code, "t14-sb-fail@trial.test")
    assert resp.status_code == 200, resp.text
