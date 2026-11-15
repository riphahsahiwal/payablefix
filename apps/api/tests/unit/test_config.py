"""Unit tests for the production safety guards in config."""

import pytest
from pydantic import ValidationError

from ap_invoice.config import Settings


def test_dev_allows_default_jwt_secret():
    """Local dev keeps working on the default secret."""
    settings = Settings(app_env="dev")
    assert settings.jwt_secret == "dev-only-secret-change-me"


def test_pilot_refuses_default_jwt_secret():
    """A hosted environment must never start on the public dev secret."""
    with pytest.raises(ValidationError, match="JWT_SECRET is the default"):
        Settings(app_env="pilot")


def test_production_refuses_short_jwt_secret():
    """A short custom secret is refused outside dev too (HS256 needs
    at least 32 bytes)."""
    with pytest.raises(ValidationError, match="at least 32 bytes"):
        Settings(app_env="production", jwt_secret="too-short")


def test_pilot_refuses_stub_even_with_strong_secret():
    """Phase 2 (Priority 2): a hosted environment must use Supabase
    Auth — even a strong stub secret no longer starts a pilot. The
    stub is dev/test only."""
    with pytest.raises(ValidationError, match="AUTH_PROVIDER must be 'supabase'"):
        Settings(app_env="pilot", jwt_secret="x" * 48)


def test_pilot_accepts_supabase_provider():
    """A pilot on Supabase Auth (ES256/JWKS path, no JWT secret needed)
    starts fine with a real project URL."""
    settings = Settings(
        app_env="pilot",
        auth_provider="supabase",
        supabase_url="https://test-ref.supabase.co",
    )
    assert settings.app_env == "pilot"
    assert settings.auth_provider == "supabase"


def test_pilot_supabase_requires_real_project_url():
    """A hosted Supabase run pointing at the local default URL fails."""
    with pytest.raises(ValidationError, match="SUPABASE_URL must point at a real"):
        Settings(
            app_env="pilot",
            auth_provider="supabase",
            supabase_url="http://127.0.0.1:54321",
        )


def test_unknown_auth_provider_rejected():
    with pytest.raises(ValidationError, match="AUTH_PROVIDER must be"):
        Settings(app_env="dev", auth_provider="magic")


def test_prod_is_a_hosted_alias():
    """Phase 3 (item 2): APP_ENV=prod must trigger the hosted guards.
    Before this fix, the render.yaml blueprint itself carried `prod`,
    which the guard silently treated as non-hosted — a hosted run on
    the stub provider and the public dev secret would have started.
    `prod` is now an alias of `production`."""
    with pytest.raises(ValidationError, match="AUTH_PROVIDER must be 'supabase'"):
        Settings(app_env="prod", jwt_secret="x" * 48)


def test_prod_supabase_requires_real_project_url():
    """The `prod` alias enforces the real-project-URL rule too."""
    with pytest.raises(ValidationError, match="SUPABASE_URL must point at a real"):
        Settings(
            app_env="prod",
            auth_provider="supabase",
            supabase_url="http://localhost:54321",
        )


def test_prod_accepts_supabase_provider_with_real_url():
    """A `prod` run on Supabase Auth with a real project URL starts."""
    settings = Settings(
        app_env="prod",
        auth_provider="supabase",
        supabase_url="https://test-ref.supabase.co",
    )
    assert settings.app_env == "prod"
    assert settings.auth_provider == "supabase"
