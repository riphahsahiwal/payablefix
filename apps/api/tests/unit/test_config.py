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


def test_pilot_accepts_strong_jwt_secret():
    """A 32+ byte secret starts fine outside dev."""
    settings = Settings(app_env="pilot", jwt_secret="x" * 48)
    assert settings.app_env == "pilot"
