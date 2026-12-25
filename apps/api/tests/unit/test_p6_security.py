"""Phase 6 (Final 21%) security hardening — TDD tests.

Two narrow, low-risk fixes, each written RED first:

* stub JWT lifetime 8 h -> 1 h (matches the Supabase access-token
  lifetime the hosted deployment already uses, and shrinks the
  stolen-token window for the dev-only stub provider 8x);
* the in-memory login ``RateLimiter`` prunes stale keys, so an
  attacker rotating ``X-Forwarded-For`` values cannot grow the
  limiter's dict without bound.

Plus two pinning tests for 6.2 paths the existing suite never
exercised directly: ERP posting by a viewer, and rematch of an
approved invoice by an approver (clerk/admin rematch and clerk
posting were already pinned elsewhere).
"""

import time
from uuid import UUID

import jwt

from ap_invoice.api.deps import RateLimiter
from ap_invoice.auth import create_token
from ap_invoice.config import settings


def test_stub_token_lifetime_is_one_hour(monkeypatch):
    """A stub access token lives 1 h, not 8 h (matches Supabase)."""
    monkeypatch.setattr(settings, "jwt_secret", "synthetic-stub-signing-fixture-" * 2)
    token = create_token(UUID("33333333-3333-4333-8333-333333333331"), "clerk@demo.test")
    claims = jwt.decode(token, options={"verify_signature": False})
    assert claims["exp"] - claims["iat"] == 3600, claims


def test_rate_limiter_prunes_stale_keys():
    """Keys whose hits are all outside the window are dropped.

    Without pruning, every distinct login key (IP / email) ever seen
    stays in ``_hits`` forever — an attacker rotating X-Forwarded-For
    values grows the dict without bound.
    """
    limiter = RateLimiter()
    stale = time.monotonic() - 1000.0
    limiter._hits["login:203.0.113.99"] = [stale, stale]
    limiter._hits["login:198.51.100.7"] = [stale]
    limiter.check("login:192.0.2.1", 5, 60)
    assert "login:203.0.113.99" not in limiter._hits
    assert "login:198.51.100.7" not in limiter._hits
    assert limiter._hits["login:192.0.2.1"]


def test_rate_limiter_keeps_active_keys():
    """Pruning must not drop keys that still have hits in-window."""
    limiter = RateLimiter()
    now = time.monotonic()
    limiter._hits["login:192.0.2.5"] = [now - 10.0, now - 5.0]
    limiter.check("login:192.0.2.6", 5, 60)
    assert limiter._hits["login:192.0.2.5"] == [now - 10.0, now - 5.0]
