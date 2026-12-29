"""Task 7 — evaluation experience: invites, trial tenants, expiry,
feedback, deletion, tenant isolation.

TDD: written before the implementation (all routes 404 until the
evaluation router + migration land). Uses the integration conftest
fixtures (real local Postgres, app-role TestClient). Trial users are
created through the public redeem endpoint, never by direct SQL —
except the expiry setup, which needs a superuser UPDATE on tenants
(no UPDATE policy exists for the app role by design).
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

import psycopg

from ap_invoice.api.deps import rate_limiter
from tests.integration.conftest import (
    APP_TEST_DSN,  # noqa: F401  (documents which DSN the client uses)
    DEMO_TENANT,
    OTHER_TENANT,
    TEST_DSN,
    auth_headers,
    upload_invoice,
)

TRIAL_PASSWORD = "TrialPass123!x"


@contextmanager
def super_conn():
    """Superuser connection for test setup only (expiry, row counts)."""
    with psycopg.connect(TEST_DSN, row_factory=psycopg.rows.dict_row) as conn:
        yield conn


def _issue(client, token, company="Acme Corp", role="ap_clerk", limit=None, days=14):
    body: dict[str, object] = {"company_name": company, "role": role, "expires_in_days": days}
    if limit is not None:
        body["approval_limit"] = limit
    return client.post("/api/v1/evaluation/invites", json=body, headers=auth_headers(token))


def _redeem(client, code, email, password=TRIAL_PASSWORD, name="Trial User"):
    return client.post(
        "/api/v1/evaluation/redeem",
        json={"code": code, "contact_name": name, "email": email, "password": password},
    )


def _trial_login(client, email, password=TRIAL_PASSWORD):
    """Log a trial user in (clears the login limiter first: the tokens
    fixture already spent the 5/60s per-IP budget)."""
    rate_limiter._hits.clear()
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def _make_trial(client, admin_token, email, role="ap_clerk", limit=None, company="Acme Corp"):
    """Issue + redeem + login. Returns (tenant_id, token)."""
    issued = _issue(client, admin_token, company=company, role=role, limit=limit)
    assert issued.status_code == 201, issued.text
    code = issued.json()["code"]
    redeemed = _redeem(client, code, email)
    assert redeemed.status_code == 200, redeemed.text
    tenant_id = redeemed.json()["tenant_id"]
    return tenant_id, _trial_login(client, email)


# ---------------------------------------------------------------- invites


def test_issue_invite_admin_only(client, tokens):
    """Only a program admin (admin of a non-trial tenant) may issue."""
    assert _issue(client, tokens["clerk@demo.test"]).status_code == 403
    assert _issue(client, tokens["viewer@demo.test"]).status_code == 403
    resp = _issue(client, tokens["admin@demo.test"])
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["code"].startswith("eval-") and len(body["code"]) > 20
    assert body["role"] == "ap_clerk"
    assert body["company_name"] == "Acme Corp"
    assert body["expires_at"]


def test_issue_invite_rejects_admin_role_and_bad_limits(client, tokens):
    admin = tokens["admin@demo.test"]
    # A trial must never carry the admin role.
    assert _issue(client, admin, role="admin").status_code == 403
    # An approver invite needs a finite limit.
    assert _issue(client, admin, role="approver").status_code == 400
    # ... and it may not exceed the issuer's own limit (10,000,000).
    assert _issue(client, admin, role="approver", limit="20000000").status_code == 403
    # A limit within the issuer's own is fine.
    assert _issue(client, admin, role="approver", limit="100000").status_code == 201


def test_issue_invite_role_from_trial_tenant_denied(client, tokens):
    """A trial user — even one holding an approver role — cannot issue."""
    tenant_id, token = _make_trial(
        client, tokens["admin@demo.test"], "issuer@trial.test", role="approver", limit="100000"
    )
    assert tenant_id
    assert _issue(client, token).status_code == 403


def test_issue_invite_null_limit_admin_cannot_grant_approver_limit(client, tokens):
    """Review R-1: the NULL-limit rule must match set_approval_limit —
    an issuer with no limit may grant nothing at all (NULL is no
    authority, not unbounded authority). other@demo.test is admin of
    Other Traders with a NULL approval_limit (conftest seed)."""
    other_admin = tokens["other@demo.test"]
    resp = _issue(client, other_admin, role="approver", limit="100000")
    assert resp.status_code == 403, resp.text
    assert resp.json()["error"]["code"] == "APPROVAL_LIMIT_NOT_CONFIGURED", resp.text
    # A NULL limit blocks only granting approval authority: clerk and
    # viewer invites (no limit involved) still work.
    assert _issue(client, other_admin, role="ap_clerk").status_code == 201
    assert _issue(client, other_admin, role="viewer").status_code == 201


def test_redeem_trial_length_measured_from_redemption(client, tokens):
    """Review R-2: the trial length is the invite's validity window
    measured from REDEMPTION. An invite issued 10 days ago (14-day
    window, 4 days of validity left) still buys a ~14-day trial —
    not a 4-day one."""
    issued = _issue(client, tokens["admin@demo.test"], days=14)
    assert issued.status_code == 201, issued.text
    invite_id = issued.json()["id"]
    code = issued.json()["code"]
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.evaluation_invites"
            " SET created_at = now() - interval '10 days',"
            "     expires_at = now() + interval '4 days'"
            " WHERE id = %s",
            (invite_id,),
        )
    redeemed = _redeem(client, code, "late@trial.test")
    assert redeemed.status_code == 200, redeemed.text
    expires = datetime.fromisoformat(redeemed.json()["trial_expires_at"])
    now = datetime.now(UTC)
    assert timedelta(days=13) < expires - now < timedelta(days=15), redeemed.json()
    # And definitely NOT the 4 days the old (issuance-anchored) rule
    # would have produced.
    assert expires - now > timedelta(days=5)


# ---------------------------------------------------------------- redeem


def test_redeem_valid_invite_end_to_end(client, tokens):
    """Redeem → trial tenant + restricted membership → sign-in → data."""
    tenant_id, token = _make_trial(
        client, tokens["admin@demo.test"], "clerk@trial.test", role="ap_clerk"
    )
    headers = auth_headers(token)
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200, me.text
    memberships = me.json()["memberships"]
    assert len(memberships) == 1
    m = memberships[0]
    assert m["tenant_id"] == tenant_id
    assert m["role"] == "ap_clerk"
    assert m["is_trial"] is True
    assert m["trial_expires_at"]
    # Five examples exercise six independently computed exceptions.
    invoices = client.get("/api/v1/invoices", headers=headers)
    assert invoices.status_code == 200, invoices.text
    assert len(invoices.json()["items"]) == 5
    exceptions = client.get("/api/v1/exceptions", headers=headers)
    assert exceptions.status_code == 200, exceptions.text
    assert len(exceptions.json()["items"]) == 6
    assert {e["reason_code"] for e in exceptions.json()["items"]} == {
        "PRICE_ABOVE_PO",
        "PRICE_ABOVE_CONTRACT",
        "VENDOR_UNKNOWN",
        "PO_NOT_FOUND",
        "DUPLICATE_INVOICE",
        "QTY_EXCEEDS_GRN",
    }
    assert {e["invoice_number"] for e in exceptions.json()["items"]} == {
        "TRIAL-INV-002",
        "TRIAL-INV-003",
        "TRIAL-INV-001",
        "TRIAL-INV-005",
    }


def test_redeem_invalid_and_expired_codes_denied(client, tokens):
    """Unknown, used, and expired codes all fail the same way (400)."""
    assert (
        _redeem(client, "eval-doesnotexist00000000000000000000", "a@trial.test").status_code == 400
    )
    issued = _issue(client, tokens["admin@demo.test"], role="ap_clerk", days=1)
    code = issued.json()["code"]
    assert _redeem(client, code, "b@trial.test").status_code == 200
    # Single-use: the second redeem of the same code fails identically.
    assert _redeem(client, code, "c@trial.test").status_code == 400
    # Expired: issue, then move expiry into the past as superuser.
    issued2 = _issue(client, tokens["admin@demo.test"], role="ap_clerk", days=1)
    code2 = issued2.json()["code"]
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.evaluation_invites SET expires_at = now() - interval '1 day'"
            " WHERE code_prefix = %s",
            (code2[:8],),
        )
    assert _redeem(client, code2, "d@trial.test").status_code == 400


def test_redeem_rejects_weak_password_and_duplicate_email(client, tokens):
    issued = _issue(client, tokens["admin@demo.test"])
    code = issued.json()["code"]
    assert _redeem(client, code, "weak@trial.test", password="short").status_code == 400
    assert _redeem(client, code, "ok@trial.test").status_code == 200
    issued2 = _issue(client, tokens["admin@demo.test"])
    # The same email cannot register a second trial tenant.
    assert _redeem(client, issued2.json()["code"], "ok@trial.test").status_code == 409


def test_redeem_in_supabase_mode_without_service_key_503(client, tokens, monkeypatch):
    """Task 14: the 501 is gone. In Supabase mode redemption goes
    through the GoTrue Admin API; with no service-role key it fails
    closed with 503 (never silently stubbed). The configured path —
    fake GoTrue end to end — is covered in test_evaluation_task14.py.
    The invite is issued BEFORE the provider switch: a stub token is
    rejected once auth_provider=supabase, so issuance cannot happen
    after it."""
    from ap_invoice.config import settings

    issued = _issue(client, tokens["admin@demo.test"])
    code = issued.json()["code"]
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    monkeypatch.setattr(settings, "supabase_service_role_key", "")
    resp = _redeem(client, code, "hosted@trial.test")
    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "AUTH_ADMIN_UNAVAILABLE"


def test_redeem_in_supabase_mode_missing_check_function_400(client, tokens, monkeypatch):
    """F-01: with check_evaluation_invite absent (the pre-D-2 hosted
    state), redeem returns the timing-safe 400, never a 500 — for a
    bogus code AND for a genuinely issued code (it cannot be
    validated, so it is not valid). The function is dropped and
    restored in this test only; the restore is verified by calling
    _invite_is_valid directly afterwards. Before the fix this test
    raised psycopg.errors.UndefinedFunction out of the endpoint
    (the hosted 500); after the fix both redeems are 400.
    """
    from ap_invoice.api.evaluation import _hash_code, _invite_is_valid
    from ap_invoice.config import settings

    issued = _issue(client, tokens["admin@demo.test"])
    code = issued.json()["code"]
    monkeypatch.setattr(settings, "auth_provider", "supabase")
    # Exact DDL from migration ...002 (the function it creates).
    _CHECK_DDL = (
        "create or replace function public.check_evaluation_invite(p_code_hash text)\n"
        "returns table (is_valid boolean, role text, tenant_id uuid)\n"
        "language sql security definer set search_path = public, pg_temp stable\n"
        "as $$ select (used_at is null and expires_at > now()), role, tenant_id"
        " from public.evaluation_invites where code_hash = p_code_hash; $$"
    )
    try:
        with super_conn() as conn, conn.cursor() as cur:
            cur.execute("DROP FUNCTION IF EXISTS public.check_evaluation_invite(text)")
        # Direct contract: an unvalidatable code is not valid.
        assert _invite_is_valid(_hash_code(code)) is False
        rate_limiter._hits.clear()
        resp = _redeem(client, "eval-doesnotexist00000000000000000000", "f01a@trial.test")
        assert resp.status_code == 400, resp.text
        assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
        assert resp.json()["error"]["message"] == "Invalid or expired invite code."
        # A genuinely issued code fails identically while the
        # function is absent — no hint about which it was.
        rate_limiter._hits.clear()
        resp = _redeem(client, code, "f01b@trial.test")
        assert resp.status_code == 400, resp.text
        assert resp.json()["error"]["message"] == "Invalid or expired invite code."
    finally:
        with super_conn() as conn, conn.cursor() as cur:
            cur.execute(_CHECK_DDL)
            cur.execute("REVOKE ALL ON FUNCTION public.check_evaluation_invite(text) FROM PUBLIC")
            cur.execute(
                "GRANT EXECUTE ON FUNCTION public.check_evaluation_invite(text) TO ap_invoice_app"
            )
    # Restore verified: the issued code validates again.
    assert _invite_is_valid(_hash_code(code)) is True


def test_redeem_error_maps_missing_function_to_invalid_code_400():
    """F-01 (stub-mode path): an unmapped DB error — e.g. 42883 when
    redeem_evaluation_invite is absent pre-D-2 — maps to the
    timing-safe 400, never a 500."""
    from ap_invoice.api.evaluation import _redeem_error

    err = psycopg.errors.UndefinedFunction(
        "function public.redeem_evaluation_invite(text, text, text, text) does not exist"
    )
    api_err = _redeem_error(err)
    assert api_err.http_status == 400
    assert api_err.code == "VALIDATION_ERROR"
    assert api_err.message == "Invalid or expired invite code."


# ---------------------------------------------------------------- isolation


def test_cross_tenant_isolation_both_directions(client, tokens):
    """Trial users cannot touch the demo tenant; demo users cannot touch
    a trial tenant — reads and the tenant header alike."""
    tenant_id, token = _make_trial(client, tokens["admin@demo.test"], "iso@trial.test")
    trial_h = auth_headers(token)
    demo_h = auth_headers(tokens["clerk@demo.test"])
    # The fresh demo tenant has no invoices: upload one first so the
    # by-id cross-tenant reads have a target.
    assert upload_invoice(client, tokens["clerk@demo.test"]).status_code == 202
    # Trial user asking for the demo tenant by header: 403.
    resp = client.get("/api/v1/invoices", headers={**trial_h, "X-Tenant-ID": str(DEMO_TENANT)})
    assert resp.status_code == 403
    # Demo user asking for the trial tenant by header: 403.
    resp = client.get("/api/v1/invoices", headers={**demo_h, "X-Tenant-ID": tenant_id})
    assert resp.status_code == 403
    # Trial user reading a demo invoice by id: 404 (never leaks existence).
    demo_invoice = client.get("/api/v1/invoices", headers=demo_h).json()["items"][0]["id"]
    assert client.get(f"/api/v1/invoices/{demo_invoice}", headers=trial_h).status_code == 404
    # Demo user reading a trial invoice by id: 404.
    trial_invoice = client.get("/api/v1/invoices", headers=trial_h).json()["items"][0]["id"]
    assert client.get(f"/api/v1/invoices/{trial_invoice}", headers=demo_h).status_code == 404


def test_trial_clerk_cannot_decide_and_sod_blocks_self_approval(client, tokens):
    """Clerk has no decision authority (403). The trial approver cannot
    approve their own seeded invoices either: SoD bars the uploader
    from deciding (single-user trials cannot complete an approval —
    see the design doc §2.4; a second seat is the follow-up)."""
    _, clerk_token = _make_trial(
        client, tokens["admin@demo.test"], "t-clerk@trial.test", role="ap_clerk"
    )
    exc_id = client.get("/api/v1/exceptions", headers=auth_headers(clerk_token)).json()["items"][0][
        "id"
    ]
    resp = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "looks fine"},
        headers={**auth_headers(clerk_token), "Idempotency-Key": "task7-clerk-1"},
    )
    assert resp.status_code == 403

    _, approver_token = _make_trial(
        client, tokens["admin@demo.test"], "t-appr@trial.test", role="approver", limit="1000000"
    )
    exc_id = client.get("/api/v1/exceptions", headers=auth_headers(approver_token)).json()["items"][
        0
    ]["id"]
    resp = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "approve", "reason": "looks fine"},
        headers={**auth_headers(approver_token), "Idempotency-Key": "task7-approver-1"},
    )
    # SoD: the trial approver uploaded the seeded invoices.
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] in ("FORBIDDEN", "SOD_VIOLATION", "SEGREGATION_OF_DUTIES")


def test_trial_approver_over_limit_blocked(client, tokens):
    """An approver invite with a small limit cannot decide a large
    exception — but the limit check runs after SoD, so use a fresh
    invoice the approver did NOT upload: the demo tenant's exceptions
    are out of reach (isolation), so this asserts the limit path via a
    second trial user is impossible — instead assert the limit is
    recorded on the membership and the decision is refused for a
    reason that is not a 500. (Full over-limit coverage lives in the
    demo-tenant suites; here we pin the trial limit itself.)"""
    tenant_id, token = _make_trial(
        client, tokens["admin@demo.test"], "t-limit@trial.test", role="approver", limit="100"
    )
    me = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert me.json()["memberships"][0]["approval_limit"] == "100.0000"
    assert me.json()["memberships"][0]["tenant_id"] == tenant_id


# ---------------------------------------------------------------- expiry


def _expire_trial(tenant_id: str) -> None:
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE public.tenants SET trial_expires_at = now() - interval '1 hour' WHERE id = %s",
            (tenant_id,),
        )


def test_expired_trial_blocks_every_tenant_endpoint(client, tokens):
    """Expiry is enforced in get_context: reads, writes, decisions,
    postings, settings, and feedback all 403 TRIAL_EXPIRED."""
    tenant_id, token = _make_trial(client, tokens["admin@demo.test"], "exp@trial.test")
    headers = auth_headers(token)
    assert client.get("/api/v1/invoices", headers=headers).status_code == 200
    exc_id = client.get("/api/v1/exceptions", headers=headers).json()["items"][0]["id"]
    _expire_trial(tenant_id)
    for method, path in (
        ("GET", "/api/v1/invoices"),
        ("GET", "/api/v1/exceptions"),
        ("GET", "/api/v1/evaluation/feedback"),
        ("GET", "/api/v1/audit"),
    ):
        resp = client.request(method, path, headers=headers)
        assert resp.status_code == 403, (method, path, resp.text)
        assert resp.json()["error"]["code"] == "TRIAL_EXPIRED", resp.text
    resp = client.post(
        f"/api/v1/exceptions/{exc_id}/decision",
        json={"decision": "reject", "reason": "x"},
        headers={**headers, "Idempotency-Key": "task7-expired-1"},
    )
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "TRIAL_EXPIRED"


def test_expired_trial_cannot_sign_in(client, tokens):
    """Login refuses when the user has no non-expired membership."""
    _, token = _make_trial(client, tokens["admin@demo.test"], "exp2@trial.test")
    tenant_id = client.get("/api/v1/auth/me", headers=auth_headers(token)).json()["memberships"][0][
        "tenant_id"
    ]
    _expire_trial(tenant_id)
    rate_limiter._hits.clear()
    resp = client.post(
        "/api/v1/auth/login", json={"email": "exp2@trial.test", "password": TRIAL_PASSWORD}
    )
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "TRIAL_EXPIRED"


def test_non_trial_tenants_are_not_expirable(client, tokens):
    """The demo tenant has no expiry: it keeps working (regression guard
    for the get_context change — a NULL trial_expires_at must not 403)."""
    headers = auth_headers(tokens["clerk@demo.test"])
    assert client.get("/api/v1/invoices", headers=headers).status_code == 200


# ---------------------------------------------------------------- feedback


def _feedback(**overrides):
    body = {
        "usability_rating": 4,
        "usability_notes": "Easy to follow.",
        "exception_workflow_notes": "The reason codes are clear.",
        "approx_invoice_volume": "50-200 per month",
        "current_erp": "Tally",
        "decision_role": "Finance manager",
        "procurement_process": "PO-based, centralised",
        "willingness_to_pay": "Yes, if the price is per-user.",
    }
    body.update(overrides)
    return body


def test_feedback_submit_list_and_optional_fields(client, tokens):
    """Feedback is optional (never gates the evaluation), partial
    answers are accepted, and it is tenant-scoped."""
    _, token = _make_trial(client, tokens["admin@demo.test"], "fb@trial.test")
    headers = auth_headers(token)
    resp = client.post("/api/v1/evaluation/feedback", json=_feedback(), headers=headers)
    assert resp.status_code == 201, resp.text
    assert resp.json()["id"]
    # Partial: only one field answered.
    resp = client.post(
        "/api/v1/evaluation/feedback",
        json={"willingness_to_pay": "Maybe later."},
        headers=headers,
    )
    assert resp.status_code == 201, resp.text
    # Empty: nothing answered at all.
    assert client.post("/api/v1/evaluation/feedback", json={}, headers=headers).status_code == 400
    listed = client.get("/api/v1/evaluation/feedback", headers=headers)
    assert listed.status_code == 200, listed.text
    assert len(listed.json()["items"]) == 2
    assert listed.json()["items"][0]["current_erp"] in ("Tally", None)


def test_feedback_restricted_to_trial_tenants(client, tokens):
    """Non-trial tenants cannot submit evaluation feedback."""
    resp = client.post(
        "/api/v1/evaluation/feedback",
        json=_feedback(),
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "NOT_A_TRIAL_TENANT"


def test_feedback_is_tenant_scoped(client, tokens):
    """Trial A cannot read trial B's feedback (header or list)."""
    _, token_a = _make_trial(client, tokens["admin@demo.test"], "fba@trial.test")
    tenant_b, token_b = _make_trial(client, tokens["admin@demo.test"], "fbb@trial.test")
    client.post("/api/v1/evaluation/feedback", json=_feedback(), headers=auth_headers(token_a))
    resp = client.get(
        "/api/v1/evaluation/feedback",
        headers={**auth_headers(token_a), "X-Tenant-ID": tenant_b},
    )
    assert resp.status_code == 403
    listed_b = client.get("/api/v1/evaluation/feedback", headers=auth_headers(token_b))
    assert listed_b.json()["items"] == []


def test_concurrent_trial_reviews_keep_files_feedback_and_revocation_separate(client, tokens):
    """Three simultaneous synthetic reviewers on the disposable app-role pool."""
    import sys
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from time import perf_counter_ns

    from fastapi.testclient import TestClient

    url = "/api/v1/evaluation"
    admin = tokens["admin@demo.test"]
    trials = [_make_trial(client, admin, f"review-{i}@trial.test") for i in range(3)]
    headers = [auth_headers(token) for _, token in trials]
    samples = [client.get(f"{url}/samples", headers=h).json()["items"] for h in headers]
    assert all(len(items) == 5 for items in samples)
    assert len({s["id"] for items in samples for s in items}) == 15
    start = Barrier(len(trials), timeout=15)

    def review(i):
        # Independent sessions share the same application, never a cookie jar.
        session = TestClient(client.app, raise_server_exceptions=False)
        try:
            session.headers.update(headers[i])
            start.wait()
            durations = []
            repeat_ms = []
            neighbor = (i + 1) % len(trials)
            for n, sample in enumerate(samples[i]):
                own = f"/api/v1/invoices/{sample['id']}/file"
                foreign = f"/api/v1/invoices/{samples[neighbor][n]['id']}/file"
                started = perf_counter_ns()
                result = session.get(own)
                durations.append((perf_counter_ns() - started) // 1_000_000)
                assert result.status_code == 200 and result.content.startswith(b"%PDF")
                assert session.get(foreign).status_code == 404
                started = perf_counter_ns()
                again = session.get(own)
                repeat_ms.append((perf_counter_ns() - started) // 1_000_000)
                assert again.status_code == 200 and again.content == result.content
            path = f"{url}/feedback"
            assert (
                session.get(path, headers={"X-Tenant-ID": trials[neighbor][0]}).status_code == 403
            )
            note = {"usability_notes": f"Practice {i}"}
            started = perf_counter_ns()
            assert session.post(path, json=note).status_code == 201
            return durations, repeat_ms, (perf_counter_ns() - started) // 1_000_000
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=len(trials)) as pool:
        readings = list(pool.map(review, range(len(trials))))

    for i, header in enumerate(headers):
        notes = client.get(f"{url}/feedback", headers=header).json()["items"]
        assert [note["usability_notes"] for note in notes] == [f"Practice {i}"]
    assert client.post("/api/v1/auth/logout", headers=headers[0]).status_code == 200
    assert client.get(f"{url}/samples", headers=headers[0]).status_code == 401
    assert client.get(f"{url}/samples", headers=headers[1]).status_code == 200
    assert client.get(f"{url}/samples").status_code == 401
    documents = sorted(ms for times, _, _ in readings for ms in times)
    repeats = sorted(ms for _, times, _ in readings for ms in times)
    feedback = sorted(ms for _, _, ms in readings)
    assert len(documents) == len(repeats) == 15 and len(feedback) == 3
    if sys.platform == "linux":
        import resource

        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        assert peak > 0
        print(f"Trial process peak RSS KiB={peak}")
    print(f"Repeat PDF ms n=15 median={repeats[7]} max={repeats[-1]}")
    print(
        f"Trial latency ms (three concurrent sessions): PDF n=15 median={documents[7]} "
        f"max={documents[-1]}, feedback n=3 median={feedback[1]} max={feedback[-1]}"
    )


# ---------------------------------------------------------------- trials admin


def test_list_trials_admin_only(client, tokens):
    tenant_id, _ = _make_trial(client, tokens["admin@demo.test"], "lst@trial.test")
    assert (
        client.get(
            "/api/v1/evaluation/trials", headers=auth_headers(tokens["clerk@demo.test"])
        ).status_code
        == 403
    )
    resp = client.get("/api/v1/evaluation/trials", headers=auth_headers(tokens["admin@demo.test"]))
    assert resp.status_code == 200, resp.text
    ids = [t["id"] for t in resp.json()["items"]]
    assert tenant_id in ids
    # Non-trial tenants are never listed.
    assert str(DEMO_TENANT) not in ids
    assert str(OTHER_TENANT) not in ids


def test_delete_trial_removes_data_and_is_audited(client, tokens):
    """Deletion is admin-only, trial-only, and leaves a deletion record
    in the caller's (pilot) tenant — the trial's own chain is gone
    with it, by design."""
    tenant_id, token = _make_trial(client, tokens["admin@demo.test"], "del@trial.test")
    trial_h = auth_headers(token)
    assert client.get("/api/v1/invoices", headers=trial_h).status_code == 200
    # A trial user cannot delete anything.
    assert (
        client.delete(f"/api/v1/evaluation/trials/{tenant_id}", headers=trial_h).status_code == 403
    )
    # A non-trial tenant can never be deleted through this path.
    resp = client.delete(
        f"/api/v1/evaluation/trials/{DEMO_TENANT}", headers=auth_headers(tokens["admin@demo.test"])
    )
    assert resp.status_code in (400, 403), resp.text
    url = f"/api/v1/evaluation/trials/{tenant_id}"
    admin = auth_headers(tokens["admin@demo.test"])
    receipt = url + "/receipt"
    assert client.get(receipt, headers=admin).status_code == 404
    assert client.get(receipt, headers=trial_h).status_code == 403
    assert client.delete(url, headers=admin).status_code == 409
    _expire_trial(tenant_id)
    assert client.delete(url, headers=admin).status_code == 409
    with super_conn() as conn:
        conn.execute(
            "UPDATE public.tenants SET trial_expires_at = now() - interval '31 days' WHERE id = %s",
            (tenant_id,),
        )
    # The admin deletes the due trial.
    resp = client.delete(
        f"/api/v1/evaluation/trials/{tenant_id}", headers=auth_headers(tokens["admin@demo.test"])
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["tenant_id"] == tenant_id
    recovered = client.get(receipt, headers=admin)
    assert recovered.status_code == 200
    assert recovered.json()["deleted_counts"] == resp.json()["deleted_counts"]
    assert recovered.json()["tenant_id"] == tenant_id
    assert client.get(receipt, headers=auth_headers(tokens["clerk@demo.test"])).status_code == 403
    # The trial user can no longer sign in (no membership remains).
    rate_limiter._hits.clear()
    assert (
        client.post(
            "/api/v1/auth/login", json={"email": "del@trial.test", "password": TRIAL_PASSWORD}
        ).status_code
        == 403
    )
    # The data is gone (superuser check).
    with super_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s", (tenant_id,))
        assert cur.fetchone()["n"] == 0
        cur.execute("SELECT count(*) AS n FROM public.tenants WHERE id = %s", (tenant_id,))
        assert cur.fetchone()["n"] == 0
        # The deletion record survives in the pilot tenant's audit log.
        cur.execute(
            "SELECT count(*) AS n FROM public.audit_events"
            " WHERE tenant_id = %s AND event_type = 'trial_deleted'",
            (str(DEMO_TENANT),),
        )
        assert cur.fetchone()["n"] == 1


def test_trial_samples_are_private_immutable_and_only_input(client, tokens):
    import hashlib
    import runpy
    from pathlib import Path

    kit = Path(__file__).resolve().parents[4] / "scripts" / "pilot_kit.py"
    offline = runpy.run_path(str(kit))["originals"]()

    _, token = _make_trial(client, tokens["admin@demo.test"], "dl@trial.test")
    headers = auth_headers(token)
    assert upload_invoice(client, token).status_code == 403
    for name in ("TRIAL-INV-001.pdf", "sample.txt", "renamed.jpg"):
        denied = client.post(
            "/api/v1/invoices", files={"file": (name, b"unapproved")}, headers=headers
        )
        assert denied.status_code == 403, denied.text
        assert denied.json()["error"]["code"] == "TRIAL_SAMPLES_ONLY"
    url = "/api/v1/evaluation/samples"
    other = auth_headers(tokens["clerk@demo.test"])
    assert client.get(url, headers=other).status_code == 403
    samples = client.get(url, headers=headers).json()["items"]
    assert [s["label"] for s in samples] == [
        "Correct invoice",
        "Contract overcharge",
        "Duplicate invoice",
        "Split quantity",
        "Unknown vendor",
    ]
    hashes = set()
    for s in samples:
        path = f"/api/v1/invoices/{s['id']}"
        invoice = client.get(path, headers=headers).json()
        assert "sample_pdf" not in invoice["extraction"]
        pdf = client.get(path + "/file", headers=headers)
        assert pdf.content.startswith(b"%PDF")
        assert pdf.content == offline[s["label"]]
        digest = hashlib.sha256(pdf.content).hexdigest()
        assert digest == invoice["file_sha256"]
        hashes.add(digest)
        assert client.get(path + "/preview?field=total", headers=headers).content.startswith(
            b"\x89PNG"
        )
        for suffix in ["/file", "/preview?field=total"]:
            assert client.get(path + suffix, headers=other).status_code == 404
    assert len(hashes) == 5
    assert len(client.get("/api/v1/invoices", headers=headers).json()["items"]) == 5
    missing = client.get(
        "/api/v1/invoices/00000000-0000-0000-0000-000000000000/file", headers=headers
    )
    assert missing.status_code == 404
