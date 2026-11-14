"""Unit tests for the audit hash chain (pure domain)."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

from ap_invoice.domain.audit import canonical_json, chain_hash, to_jsonable


def test_canonical_json_sorted_keys_and_decimal_as_string():
    """Canonical JSON sorts keys and renders Decimal exactly."""
    payload = {"b": Decimal("12500.0000"), "a": 1, "c": {"z": Decimal("0.1")}}
    assert canonical_json(payload) == '{"a":1,"b":"12500.0000","c":{"z":"0.1"}}'


def test_canonical_json_dates_and_uuids():
    """Dates become ISO strings, UUIDs become strings."""
    uid = uuid4()
    out = canonical_json({"d": date(2026, 11, 2), "u": uid})
    assert out == f'{{"d":"2026-11-02","u":"{uid}"}}'


def test_canonical_json_deterministic():
    """Same payload (any key order) gives the same canonical string."""
    a = {"x": 1, "y": {"b": 2, "a": 3}}
    b = {"y": {"a": 3, "b": 2}, "x": 1}
    assert canonical_json(a) == canonical_json(b)


def test_chain_hash_known_vector():
    """SHA-256 of (prev + canonical) matches hashlib directly."""
    import hashlib

    assert chain_hash(None, '{"a":1}') == hashlib.sha256(b'{"a":1}').hexdigest()
    assert chain_hash("abc", '{"a":1}') == hashlib.sha256(b'abc{"a":1}').hexdigest()


def test_chain_hash_prev_changes_result():
    """A different predecessor gives a different hash."""
    assert chain_hash("aaa", "x") != chain_hash("bbb", "x")
    assert chain_hash(None, "x") != chain_hash("aaa", "x")


def test_to_jsonable_passthrough():
    """Plain values pass through unchanged."""
    assert to_jsonable({"n": None, "s": "a", "i": 3, "f": 1.5}) == {
        "n": None,
        "s": "a",
        "i": 3,
        "f": 1.5,
    }
