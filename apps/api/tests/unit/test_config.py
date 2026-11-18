"""Unit tests for the production safety guards in config."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from ap_invoice import config as config_module
from ap_invoice.config import Settings


def test_config_root_is_the_repository_root():
    """The .env path is resolved from this file's location: config.py
    lives at apps/api/src/ap_invoice/config.py, so the repo root is
    four parents up, not three. With parents[3] the root resolved to
    apps/ (which has no .env), so every local server silently ran on
    the built-in defaults — including the superuser DATABASE_URL —
    and never read the repo-root .env at all. That meant the local
    dev/E2E server connected as the Postgres superuser, bypassing
    RLS, while the API test suite (which builds its DSNs from .env
    directly) correctly used the app role."""
    root = config_module._ROOT
    assert (root / "Makefile").is_file()
    assert (root / "supabase" / "migrations").is_dir()
    assert (root / "apps" / "api").is_dir()
    assert root == Path(config_module.__file__).resolve().parents[4]


def test_settings_loads_values_from_an_env_file(tmp_path, monkeypatch):
    """Settings must honour an env file: a DATABASE_URL written to
    one is what the server connects with. (Uses a throwaway file, not
    the repo .env — tests must not read gitignored files.) The test
    conftest sets DATABASE_URL in the environment, and environment
    beats env files in pydantic-settings, so it is cleared first."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://ap_invoice_app:marker-pw@127.0.0.1:5432/ap_invoice_dev\n"
        "APP_ENV=dev\n"
    )
    settings = Settings(_env_file=env_file)
    assert "ap_invoice_app" in settings.database_url
    assert "marker-pw" in settings.database_url


def test_dev_refuses_missing_env_silently_selecting_superuser(tmp_path, monkeypatch):
    """No .env and no DATABASE_URL env var must not silently start
    the server on the built-in superuser DSN — the superuser bypasses
    RLS, so that silent default ran every local/E2E server with no
    tenant isolation at all. The guard reads the module-level _ROOT,
    so point it at an empty directory for this test."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr(config_module, "_ROOT", tmp_path)
    empty = tmp_path / "empty.env"
    empty.write_text("")
    with pytest.raises(ValidationError, match="superuser"):
        Settings(_env_file=empty, app_env="dev")


def test_dev_starts_when_env_file_provides_app_role_dsn(tmp_path, monkeypatch):
    """With a .env that sets the restricted role's DSN, the server
    starts and uses it — this is the normal local path."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://ap_invoice_app:pw@127.0.0.1:5432/ap_invoice_dev\n"
        "APP_ENV=dev\n"
    )
    monkeypatch.setattr(config_module, "_ROOT", tmp_path)
    settings = Settings(_env_file=env_file)
    assert "ap_invoice_app" in settings.database_url


def test_explicit_superuser_dsn_in_env_is_allowed(tmp_path, monkeypatch):
    """The guard fires only on the SILENT default. An explicitly set
    DATABASE_URL — even the superuser DSN, which the test harness
    and CI use for migrations — is a deliberate choice and starts."""
    monkeypatch.setattr(config_module, "_ROOT", tmp_path)
    empty = tmp_path / "empty.env"
    empty.write_text("")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test",
    )
    settings = Settings(_env_file=empty, app_env="dev")
    assert "postgres" in settings.database_url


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
