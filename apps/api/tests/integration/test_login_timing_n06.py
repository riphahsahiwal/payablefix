"""N-06 O-2: unknown-email logins must cost the same PBKDF2 work as
known ones, or response timing reveals whether an email exists.

No reliable automated timing test exists (per the gap register), so
this file pins the BEHAVIOUR the fix must preserve instead: unknown
emails are still 401, and the dummy-hash edge is closed — even the
dummy password literal itself must not authenticate an unknown
email. The timing equality itself is a manual check: time a batch
of unknown-email logins against known-email/wrong-password logins
(distinct X-Forwarded-For IPs to stay under the 5/60s limits) and
compare medians; before the fix the unknown path skipped ~100 ms of
PBKDF2 (210k iterations) and was measurably faster.
"""

# The dummy password literal lives in api/auth.py as
# _DUMMY_PASSWORD_HASH's preimage. It must never authenticate
# anything — the row-is-None check rejects unknown emails no matter
# what verify_password returns.
DUMMY_PASSWORD = "no-such-user-dummy-password"


def test_unknown_email_login_is_401(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@demo.test", "password": "whatever-123"},
        headers={"X-Forwarded-For": "203.0.113.21"},
    )
    assert resp.status_code == 401, resp.text
    assert resp.json()["error"]["code"] == "UNAUTHENTICATED"


def test_unknown_email_with_dummy_password_is_still_401(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody-else@demo.test", "password": DUMMY_PASSWORD},
        headers={"X-Forwarded-For": "203.0.113.22"},
    )
    assert resp.status_code == 401, resp.text
