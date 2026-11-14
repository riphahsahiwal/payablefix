"""Application settings.

Defaults are the safe local mode: no LLM, mock ERP, synthetic data only.
Real values come from the repository-root ``.env`` (never committed).
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from environment / ``.env``."""

    model_config = SettingsConfigDict(env_file="../../.env", extra="ignore")

    app_env: str = "dev"
    llm_provider: str = "none"
    erp_adapter: str = "mock"
    supabase_url: str = "http://127.0.0.1:54321"
    database_url: str = "postgresql://postgres:postgres@127.0.0.1:54322/postgres"
    storage_bucket: str = "invoice-originals"


settings = Settings()
