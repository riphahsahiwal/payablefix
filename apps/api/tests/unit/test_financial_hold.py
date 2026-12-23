"""FR-05 keeps financial actions closed outside local synthetic runs."""

import pytest

from ap_invoice.config import Settings


@pytest.mark.parametrize(
    ("env", "auth", "storage", "adapter", "force", "held"),
    [
        ("dev", "stub", "local", "mock", False, False),
        ("test", "stub", "local", "mock", False, False),
        ("dev", "stub", "local", "mock", True, True),
        ("pilot", "supabase", "supabase", "mock", False, True),
        (" PRODUCTION ", "supabase", "local", "mock", False, True),
        ("staging", "supabase", "local", "mock", False, True),
        ("preview", "stub", "local", "mock", False, True),
        ("", "stub", "local", "mock", False, True),
        ("dev", "supabase", "local", "mock", False, True),
        ("dev", "stub", "supabase", "mock", False, True),
        ("dev", "stub", "local", "other", False, True),
    ],
)
def test_financial_actions_held(env, auth, storage, adapter, force, held):
    config = Settings(
        _env_file=None,
        app_env=env,
        auth_provider=auth,
        storage_backend=storage,
        erp_adapter=adapter,
        financial_action_hold=force,
        database_url="postgresql://localhost/ap_invoice_test",
        supabase_url="https://example.invalid",
        supabase_service_role_key="synthetic",
    )
    assert config.financial_actions_held is held


@pytest.mark.parametrize(
    "dsn",
    [
        "postgresql://db.example.invalid/pilot",
        "postgresql://localhost/pilot?host=db.example.invalid",
        "postgresql://localhost/pilot?hostaddr=192.0.2.1",
        "host=db.example.invalid dbname=pilot",
        "postgresql://[bad",
        "postgresql://localhost:invalid/test",
        "postgresql://localhost:65536/test",
        "postgresql://localhost:0/test",
        "postgresql://localhost/test#fragment",
        "postgresql://localhost/test?%73ervice=other",
        "postgresql://localhost/test?host=",
        "postgresql://localhost/test?hostaddr=127.0.0.1&hostaddr=192.0.2.1",
        "postgresql://localhost,db.example.invalid/test",
    ],
)
def test_dev_defaults_do_not_unlock_remote_or_unrecognised_databases(dsn):
    assert Settings(_env_file=None, database_url=dsn).financial_actions_held is True
