"""Exercise only the disposable PayableFix staging service, using a private test account."""

import os
import ssl
import sys
from urllib.parse import urlparse

import httpx

ORIGIN = sys.argv[1]
url = urlparse(ORIGIN)
assert ORIGIN == "https://127.0.0.1:10000" or (
    url.scheme == "https"
    and url.netloc == "payablefix-sandbox-12d1943.onrender.com"
    and not url.path
    and not url.query
    and not url.fragment
)
email = "tester@payablefix.example"
with httpx.Client(
    base_url=ORIGIN,
    verify=ssl.create_default_context(cafile="/ci/server.crt")
    if url.hostname == "127.0.0.1"
    else True,
    timeout=45,
    trust_env=False,
    follow_redirects=False,
) as client:

    def verify(response, code, check):
        if response.status_code != code:
            raise RuntimeError(f"{check} expected {code}, got {response.status_code}")
        print("PASS", check, flush=True)
        return response

    ready = verify(client.get("/stage-ready"), 200, "staging readiness")
    assert ready.headers.get("x-payablefix-stage") == "synthetic-12d1943"
    health = ready.json()
    assert (
        health["db"] == "up"
        and health["status"] == "ok"
        and health["llm_provider"] == "none"
    )
    assert (
        health["erp_adapter"] == "mock"
        and health["schema_version"] == "20261218130000_trial_permissions.sql"
    )
    login = verify(client.get("/login"), 200, "staging login")
    assert "Synthetic testing only" in login.text
    assert "payablefix.onrender.com" not in login.headers["content-security-policy"]
    assert "demo1234" not in login.text
    for path in [
        "/auth/v1/admin/users",
        "/api/v1/invoices",
        "/api/auth/reset-request",
        "/api/bff/evaluation/redeem",
    ]:
        verify(client.post(path), 404, "closed external path " + path)
    verify(client.get("/api/bff/evaluation/samples"), 401, "anonymous denied")
    creds = {"email": email, "password": os.environ["PF_STAGE_PASSWORD"]}
    result = verify(client.post("/api/auth/login", json=creds), 200, "test account")
    assert "user" in result.json() and "access_token" not in result.text
    assert any(
        "httponly" in x.lower() and "secure" in x.lower()
        for x in result.headers.get_list("set-cookie")
    )
    token = client.cookies.get("ap_csrf")
    assert token
    headers = {"X-CSRF-Token": token, "Origin": ORIGIN}
    samples = verify(
        client.get("/api/bff/evaluation/samples"), 200, "trial sample list"
    ).json()["items"]
    assert len(samples) == 5
    for i, item in enumerate(samples):
        path = "/api/bff/invoices/" + item["id"]
        verify(client.get(path), 200, f"case {i + 1} details")
        content = verify(client.get(path + "/file"), 200, f"case {i + 1} PDF").content
        assert content.startswith(b"%PDF") and len(content) > 1000
    verify(client.get("/api/bff/invoices"), 200, "invoice list")
    verify(client.get("/api/bff/exceptions"), 200, "exceptions")
    payload = {"file": ("example.pdf", content, "application/pdf")}
    verify(client.post("/api/bff/invoices", files=payload), 403, "CSRF rejection")
    denied = verify(
        client.post("/api/bff/invoices", headers=headers, files=payload),
        403,
        "trial upload rejection",
    )
    assert "TRIAL_SAMPLES_ONLY" in denied.text
    verify(client.post("/api/auth/logout", headers=headers), 200, "sign out")
    verify(client.get("/api/bff/evaluation/samples"), 401, "signed-out session denied")
    print("PASS synthetic staging session", flush=True)
