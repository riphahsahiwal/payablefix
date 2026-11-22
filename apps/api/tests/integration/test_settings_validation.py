"""Integration tests: settings tolerance range validation (C-05).

PUT /settings range-checked ONLY confidence_threshold (0-1); the
three matching tolerances accepted any Decimal and stored it, so an
admin (or a bad request) could set a negative or absurd tolerance
and silently change what counts as 'matched' for the whole tenant.
Bounds (fractions, matching domain/matching.py semantics):
- price_tolerance_pct, qty_tolerance_pct: 0 to 1 inclusive (1 = 100%)
- amount_tolerance: 0 to 1,000,000 inclusive (absolute amount)
Non-finite values are rejected, never 500.
"""

from .conftest import auth_headers


def _put(client, tokens, body):
    return client.put(
        "/api/v1/settings",
        json=body,
        headers=auth_headers(tokens["admin@demo.test"]),
    )


def _get(client, tokens):
    return client.get(
        "/api/v1/settings", headers=auth_headers(tokens["admin@demo.test"])
    ).json()


def test_negative_price_tolerance_is_400(client, tokens):
    resp = _put(client, tokens, {"price_tolerance_pct": "-0.5"})
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _get(client, tokens)["price_tolerance_pct"] == "0"


def test_negative_qty_tolerance_is_400(client, tokens):
    resp = _put(client, tokens, {"qty_tolerance_pct": "-0.02"})
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _get(client, tokens)["qty_tolerance_pct"] == "0.02"


def test_negative_amount_tolerance_is_400(client, tokens):
    resp = _put(client, tokens, {"amount_tolerance": "-1"})
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _get(client, tokens)["amount_tolerance"] == "0.01"


def test_price_tolerance_above_one_is_400(client, tokens):
    # 100 as a fraction = 10,000%: matches everything; also exceeds
    # the numeric(5,4) column, which used to 500 on the upsert.
    resp = _put(client, tokens, {"price_tolerance_pct": "100"})
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _get(client, tokens)["price_tolerance_pct"] == "0"


def test_qty_tolerance_above_one_is_400(client, tokens):
    resp = _put(client, tokens, {"qty_tolerance_pct": "1.5"})
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_amount_tolerance_above_cap_is_400(client, tokens):
    resp = _put(client, tokens, {"amount_tolerance": "1000001"})
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _get(client, tokens)["amount_tolerance"] == "0.01"


def test_non_finite_tolerance_is_rejected_not_500(client, tokens):
    # Pydantic's Decimal field rejects non-finite numbers at the
    # schema level (422 finite_number) before the handler runs; the
    # requirement is rejection without a 500 and without storing.
    # (The 422 body still echoes the input today — C-08 owns that.)
    before = _get(client, tokens)
    for body in (
        {"price_tolerance_pct": "NaN"},
        {"qty_tolerance_pct": "Infinity"},
        {"amount_tolerance": "-Infinity"},
    ):
        resp = _put(client, tokens, body)
        assert resp.status_code in (400, 422), (body, resp.text)
    assert _get(client, tokens) == before


def test_boundary_tolerances_are_accepted(client, tokens):
    resp = _put(
        client,
        tokens,
        {
            "price_tolerance_pct": "0",
            "qty_tolerance_pct": "1",
            "amount_tolerance": "1000000",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["price_tolerance_pct"] == "0.0000"
    assert body["qty_tolerance_pct"] == "1.0000"
    assert body["amount_tolerance"] == "1000000.0000"


def test_rejected_update_leaves_all_settings_unchanged(client, tokens):
    before = _get(client, tokens)
    resp = _put(
        client,
        tokens,
        {"price_tolerance_pct": "0.1", "qty_tolerance_pct": "-1"},
    )
    assert resp.status_code == 400, resp.text
    assert _get(client, tokens) == before
