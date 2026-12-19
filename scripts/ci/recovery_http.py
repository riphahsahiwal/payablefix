"""Exercise the recovery image over loopback using disposable identities."""

import os
import sys
import time
from uuid import uuid4

import httpx
import jwt
import psycopg
from release_backup import rehearse
from release_schema import apply_files, check_access, release_files


def bearer(seat, assurance="aal2"):
    token = jwt.encode(
        {
            "sub": f"10000000-0000-0000-0000-00000000000{seat}",
            "email": f"member{seat}@demo.test",
            "aud": "authenticated",
            "role": "authenticated",
            "iss": "https://synthetic.invalid/auth/v1",
            "jti": str(uuid4()),
            "exp": int(time.time()) + 600,
            "aal": assurance,
        },
        os.environ["SUPABASE_JWT_SECRET"],
        algorithm="HS256",
    )
    return {"Authorization": "Bearer " + token}


def snapshot(conn):
    return conn.execute("""
        SELECT (SELECT count(*) FROM public.approvals),
               (SELECT count(*) FROM public.erp_postings),
               (SELECT count(*) FROM public.invoices),
               (SELECT count(*) FROM public.exceptions),
               (SELECT count(*) FROM public.audit_events)
    """).fetchone()


def check(client, conn, count):
    marker = {
        14: "20261125120003_auth_user_credential_revoke_anon.sql",
        21: "20261218130000_trial_permissions.sql",
    }[count]
    health = client.get("/health")
    assert health.status_code == 200
    data = health.json()
    assert data.get("mode") == "recovery", "Normal business API is not a recovery build"
    assert data["db"] == "up" and data["schema_version"] == marker
    assert data["financial_action_hold"] is True
    assert data["llm_provider"] == "none" and data["erp_adapter"] == "mock"
    me = "/api/v1/auth/me"
    assert client.get(me).status_code == 401
    assert client.get(me, headers=bearer(1, "aal1")).status_code == 403
    assert client.get(me, headers=bearer(3)).status_code == 403
    for seat, role in [(1, "admin"), (2, "approver")]:
        headers = bearer(seat)
        subject = client.get(me, headers=headers)
        assert subject.status_code == 200
        body = subject.json()
        assert body["financial_action_hold"] is True
        assert len(body["memberships"]) == 1
        member = body["memberships"][0]
        assert member["role"] == role
        assert member["tenant_id"] == f"20000000-0000-0000-0000-00000000000{seat}"
        assert member["is_trial"] == (seat == 2 and count == 21)
        before = snapshot(conn)
        oid = uuid4()
        for path, payload in [
            (f"/api/v1/exceptions/{oid}/decision", {"decision": "approve"}),
            (f"/api/v1/exceptions/{oid}/decision", {"decision": "reject"}),
            (f"/api/v1/invoices/{oid}/post", {}),
        ]:
            request_headers = {
                **headers,
                "Idempotency-Key": str(uuid4()),
                "X-Financial-Action-Hold": "false",
            }
            for _ in range(2):
                response = client.post(path, headers=request_headers, json=payload)
                assert response.status_code == 403
                assert response.json()["error"]["code"] == "FINANCIAL_ACTION_HOLD"
        for method, path in [
            ("GET", "/api/v1/invoices"),
            ("GET", "/openapi.json"),
            ("GET", "/docs"),
            ("POST", "/api/v1/auth/login"),
            ("POST", "/api/v1/evaluation/redeem"),
            ("PATCH", f"/api/v1/invoices/{oid}/fields"),
            ("DELETE", "/api/v1/evaluation/trials"),
            ("GET", "/api/v1/unknown"),
            ("POST", "/api/v1/auth/me"),
        ]:
            assert client.request(method, path, headers=headers).status_code == 403
        assert (
            client.post(
                "/api/v1/invoices",
                headers=headers,
                files={"file": ("scan.pdf", b"%PDF-1.7")},
            ).status_code
            == 403
        )
        assert before == snapshot(conn)
        logout = client.post("/api/v1/auth/logout", headers=headers)
        assert logout.status_code == 200 and logout.json()["revoked"] is True
        assert client.get(me, headers=headers).status_code == 401
        assert snapshot(conn)[-1] == before[-1] + 1
        assert (
            client.post("/api/v1/auth/logout", headers=headers).json()["revoked"]
            is True
        )
        assert snapshot(conn)[-1] == before[-1] + 1
    print(
        f"PASS: recovery on {count} files, MFA, two tenants, financial hold and replay, blocked uploads, audited revocation"
    )
    return headers


def upgrade(client, conn, revoked):
    """A single running image must handle a rolled-back upgrade and a committed one."""
    names = release_files()
    active = bearer(2)
    me = "/api/v1/auth/me"
    assert client.get(me, headers=active).status_code == 200
    evidence = (
        "SELECT id,hash,prev_hash,event_type FROM public.audit_events ORDER BY id"
    )
    before = conn.execute(evidence).fetchall()
    assert [e[3] for e in before] == ["user_logged_out"] * 2 + ["invoice_uploaded"] * 2
    for abort in (True, False):
        with conn.transaction(force_rollback=abort):
            apply_files(conn, names[14:])
            check_access(conn, names)
            conn.execute("""
                UPDATE public.tenants SET is_trial=true, trial_expires_at=now()+interval '1 day'
                WHERE name='Synthetic B'
            """)
        check_access(conn, names[:14] if abort else names)
        session = client.get(me, headers=active)
        assert session.status_code == 200
        assert session.json()["memberships"][0]["is_trial"] == (not abort)
        assert client.get(me, headers=revoked).status_code == 401
        assert conn.execute(evidence).fetchall() == before
        assert (
            conn.execute("SELECT count(*) FROM public.revoked_tokens").fetchone()[0]
            == 2
        )
    check(client, conn, 21)
    print(
        "PASS: one running image across 14 -> rollback -> 14 -> 21 with intact sessions and audit evidence"
    )


if __name__ == "__main__":
    if os.getenv("GITHUB_ACTIONS") != "true" or sys.flags.optimize:
        sys.exit("Requires disposable GitHub Actions with assertions enabled")
    with (
        psycopg.connect(
            host="127.0.0.1",
            port=5432,
            user="postgres",
            dbname="payablefix_release_ci",
            autocommit=True,
        ) as db,
        httpx.Client(base_url="http://127.0.0.1:8088", trust_env=False) as http,
    ):
        files = int(sys.argv[1])
        revoked = check(http, db, files)
        rehearse(db, release_files()[:files])
        if files == 14:
            upgrade(http, db, revoked)
