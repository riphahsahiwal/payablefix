"""Integration tests: 422 responses must not echo submitted values (C-08).

FastAPI's default 422 body is `{"detail": [{..., "input": <the
submitted value>}]}` — the caller's own input echoed back, which
can leak data across tenant/context boundaries in edge cases. The
custom handler returns field names + generic messages only: `loc`,
`msg`, `type` — no `input`, no `ctx`.
"""

from uuid import uuid4

from .conftest import auth_headers


def test_422_does_not_echo_sentinel_value(client, tokens):
    sentinel = "SECRET-SENTINEL-7f3a9"
    resp = client.patch(
        f"/api/v1/invoices/{uuid4()}/fields",
        json={"total": sentinel},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 422, resp.text
    assert sentinel not in resp.text
    detail = resp.json()["detail"]
    assert isinstance(detail, list) and len(detail) >= 1
    assert "total" in str(detail[0]["loc"])
    assert "input" not in detail[0]
    assert "ctx" not in detail[0]


def test_422_invalid_enum_does_not_echo_sentinel(client, tokens):
    sentinel = "SENTINEL-DECISION-zz91"
    resp = client.post(
        f"/api/v1/exceptions/{uuid4()}/decision",
        json={"decision": sentinel, "reason": "x"},
        headers={
            **auth_headers(tokens["approver@demo.test"]),
            "Idempotency-Key": "c08-1",
        },
    )
    assert resp.status_code == 422, resp.text
    assert sentinel not in resp.text
    detail = resp.json()["detail"]
    assert any("decision" in str(e.get("loc", [])) for e in detail)


def test_422_still_names_the_field_and_message(client, tokens):
    resp = client.patch(
        f"/api/v1/invoices/{uuid4()}/fields",
        json={"total": "not-a-number"},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 422, resp.text
    detail = resp.json()["detail"]
    assert detail[0]["msg"]
    assert detail[0]["type"]
